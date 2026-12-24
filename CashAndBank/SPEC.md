---
module_id: CSB
module_name: Cash and Bank
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL]
  optional: [MCR, ACP, ACR, PYR, PDC, BANKFEED]
provides_to: [GNL, ACP, ACR, PYR, PDC, MCR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Cash and Bank — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial draft of the Cash and Bank module specification. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the Cash and Bank (CSB) module. CSB is the
organization's record of where its money is held, what the bank says about it, and whether the two
agree. It maintains banks, bank accounts, cash accounts, petty-cash floats, bank statements, bank
transactions, transfers, payment and receipt execution records, bank reconciliations, cash positions,
and cash forecasts.

CSB is the **bank-side** module. It executes and confirms movements of money, but it does not decide
whether an invoice should be paid or a receivable collected. The peer modules that own liabilities,
receivables, payroll obligations, and cheque instruments request execution and receive confirmation;
CSB confirms what the bank did. This boundary is defined in §7.1 and restated in every interface.

The module is independently implementable. Every external entity, interface, event, code value, and
shared convention it relies on is defined in this document. A team building CSB needs this document
and the stubs and test doubles defined in §7.8, and nothing else.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Every bank and cash account is known, owned by a legal entity, mapped to the ledger, and has controlled signatories and limits. | 100% of accounts have an active owner, GNL mapping, and approved signatory list. |
| Every movement on a bank or cash account is recorded, authorized, and traceable to a source. | No unexplained movement older than the configured investigation period. |
| Bank statements are imported or entered completely and without duplication. | Statements reconcile to their own opening and closing balances 100% of the time. |
| Every bank account is reconciled to its statement each statement cycle and signed off with segregation of duties. | 100% of accounts signed off before period close; zero unexplained difference at sign-off. |
| Outstanding cheques, deposits in transit, bank errors, and unrecorded bank items are visible, aged, owned, and escalated. | No reconciling item older than the escalation threshold without an owner and a resolution date. |
| Cash position and available balance are accurate by account, currency, and legal entity. | Position available by the start of the next business day; variance to bank report explained. |
| Cash forecasts use open receivables, payables, payroll, and cheques without double counting. | Forecast variance reported weekly; linked items counted once. |
| Petty cash and cash counts are controlled by imprest, vouchers, counts, and independent approval. | Float restored to imprest after every replenishment; every variance approved and posted. |
| Suspense and unidentified items are investigated and cleared within policy. | No suspense item older than the jurisdiction's unclaimed-property period remains unidentified. |
| Payment execution is authorized, dual-controlled where required, and confirmed or returned. | 100% of payment batches have approval evidence and a settlement or return outcome. |

### 1.3 In Scope

- Bank master data: institution identity, country, clearing identifiers, status.
- Bank accounts and cash accounts: account identity, IBAN or masked number, currency, legal entity,
  account type, GNL mapping, signatories, limits, opening balance, status, and lifecycle.
- Bank transactions: deposits, withdrawals, transfers, bank charges, interest income and expense,
  standing orders, direct debits, cheque issuance and deposit records, card settlements, returned
  items, and adjustments.
- Payment execution for peer requests from Accounts Payable, Payroll, and Post-Dated Cheques:
  instruction acceptance, validation, approval, submission, settlement confirmation, partial
  settlement, rejection, return, stop, recall, and remittance reference.
- Receipt and deposit processing for Accounts Receivable, Post-Dated Cheques, and direct cash or
  cheque deposits: deposit batches, clearing confirmation, card settlement and fee, unidentified
  receipts, and suspense.
- Bank statement management: import from a bank feed or statement file, manual entry, validation,
  duplicate and superseding detection, statement line classification, and balance continuity.
- Bank reconciliation: start, auto-match, group match, manual match and unmatch, missing-entry
  creation, outstanding items, deposits in transit, bank errors, charges and interest, difference
  calculation, sign-off, reopen, lock, and evidence.
- Reconciliation aging, ownership, escalation, and write-off or adjustment authority.
- Cash position and available balance by account, currency, and legal entity, including holds,
  minimum balances, and consolidated reporting.
- Cash flow forecasting from receivables, payables, payroll, post-dated cheques, standing orders,
  direct debits, and manual commitments, with scenario and actual-versus-forecast comparison.
- Petty cash: imprest float, custodian, vouchers, disbursement categories, replenishment, count,
  variance, handover, and closure.
- Cash counts: denomination count, expected versus counted, variance, approval, posting, surprise
  count, evidence, and movement freeze.
- Transfers and intercompany funding: bank-to-bank, cash-to-bank, cross-currency, in-transit
  accounting, FX result, and intercompany principal.
- Bank fees and interest: recognition, allocation, reconciliation, and accrual input.
- Multi-currency bank and cash accounts: rate selection, FX on transfers, reconciliation in account
  currency, and revaluation input to the currency module.
- Suspense and unidentified items: holding, investigation, reclassification, refund, aging,
  unclaimed-property treatment, and write-off.
- Reconciliation certification: preparer and reviewer segregation, sign-off evidence, period-close
  gate, reopen authority, and audit trail.
- Reports and inquiries listed in §8.
- Controls, segregation of duties, approval thresholds, audit evidence, retention, and period
  controls listed in §9.

### 1.4 Out of Scope

- Bank connectivity technology, message transport, file parsing implementation, API protocols,
  cryptography, and network security. CSB defines the **business content** it needs from a statement
  or sends in a payment instruction; the technical format is an implementation concern.
- Screen layout, navigation, visual design, and user-interface behavior.
- Database design, table structures, indexes, and storage technology.
- Decision of whether a supplier invoice is payable, whether a customer invoice is collectible,
  whether a payroll amount is correct, or whether a cheque should be issued. Those decisions belong
  to the peer modules named in §7.1.
- Calculation of supplier or customer settlement, discounts, withholding tax, payroll gross-to-net,
  or cheque maturity. CSB receives the resulting amounts and payment references.
- Tax, payroll, and statutory calculations. Jurisdiction-specific retention and unclaimed-property
  periods are configuration parameters with stated jurisdiction and effective date (§10).
- Unrealized revaluation and financial-statement translation. CSB supplies account-currency balances
  and rate evidence to the currency module and does not post revaluation.
- Investment, debt, and treasury-dealing functionality beyond bank and cash account management.
- Physical security, cash-handling equipment, and insurance arrangements.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| Cash Manager / Treasurer | Owns bank and cash account structure, liquidity policy, bank relationships, and forecast review. Approves account changes and high-value payments. |
| Bank Reconciliation Accountant | Prepares reconciliations, matches statement lines, investigates differences, and submits the reconciliation for review. |
| Reconciliation Reviewer | Reviews and signs off a reconciliation prepared by another actor; may reopen with authority. |
| Cashier | Records deposits, withdrawals, cash movements, and petty-cash disbursements; prepares bank deposits; confirms cash received. |
| Petty Cash Custodian | Holds and safeguards a petty-cash float, issues vouchers, obtains receipts, requests replenishment, and presents the float for count. |
| Payment Approver | Approves payment batches and releases them for submission under the approval matrix. |
| Payment Operator | Submits approved payment batches to the bank channel and records acknowledgements and returns. |
| Accounts Payable Specialist (counterparty actor) | Requests supplier payment execution, supplies payee and remittance data, and receives settlement or return confirmation. |
| Accounts Receivable Specialist (counterparty actor) | Supplies customer receipt and deposit data and receives clearing or return confirmation. |
| Payroll Specialist (counterparty actor) | Supplies net-pay instructions and receives payroll payment settlement or return confirmation. |
| Post-Dated Cheque Administrator (counterparty actor) | Supplies cheque deposit and clearing instructions and receives cheque clearing, bounce, or return confirmation. |
| Auditor | Reads reconciliation evidence, sign-offs, statement history, counts, and audit trail; does not transact. |
| Bank (external party) | Provides statements, acknowledges payment instructions, settles or returns payments, and reports charges and interest. |
| Bank Statement Interface (automated actor) | Receives a statement feed or file on behalf of the bank and presents it to CSB for validation. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| Bank account | An account held at a financial institution, identified by an IBAN or bank account number, belonging to one legal entity, in one currency. |
| Cash account | A physical cash holding point, such as a cash office or a petty-cash float, belonging to one legal entity and one currency. In this specification bank accounts and cash accounts share the `BankAccount` entity and are distinguished by `account_type`; the cash-specific attributes are in `cash_profile`. |
| Ledger balance | The balance of the bank or cash account in its own currency, derived from posted journal lines tagged to that account. It is debit-positive: a positive value means money is held. |
| Statement balance | The closing balance reported by the bank for a statement period, in the account currency. It is credit-positive from the bank's perspective: a positive value means money is held. |
| Adjusted bank balance | The statement balance corrected for deposits in transit, outstanding cheques, and bank errors (CALC-001). |
| Adjusted book balance | The ledger balance corrected for bank credits and debits not yet recorded (CALC-001). |
| Deposit in transit (DIT) | A receipt already recorded and posted to the bank account but not yet credited on the bank statement. |
| Outstanding cheque (OC) | A cheque or payment already recorded and posted to the bank account but not yet presented and debited on the bank statement. |
| Bank error | A statement entry that the bank has recorded incorrectly, such as a duplicate debit or a wrong amount. It is a reconciling item and not a ledger posting until the bank corrects it. |
| Reconciliation | The controlled comparison of a bank account's ledger balance and statement balance for a period, ending in a signed-off statement that the two agree after reconciling items. |
| Reconciling item | A difference between the ledger and the statement that explains why the two balances are not equal before adjustment: DIT, OC, unrecorded bank credit or debit, bank error, or suspense. |
| Match | A confirmed link between one or more statement lines and one or more CSB or peer records that represent the same money movement. |
| Group match | A match of one statement line to several records (one-to-many), several statement lines to one record (many-to-one), or several to several (many-to-many). |
| Sign-off | The controlled act by which a reviewer certifies that a reconciliation is complete, that every difference is explained, and that the adjusted balances agree. |
| Lock | The state after sign-off in which the statement, matches, and reconciliation can no longer change except through an authorized reopen. |
| Value date | The date on which funds become available to the account holder (credit) or cease to be available (debit), as reported by the bank. |
| Booking date | The date on which the bank posts an entry to its own books. It may differ from the value date. |
| Available balance | The amount the organization can use from an account after holds, minimum balances, and conservative treatment of unreconciled timing differences (CALC-002). |
| Hold | An amount the bank or the organization reserves within the reported balance, such as a lien, a minimum compensating balance, or a card reserve. Uncollected deposits are explained by DIT, not by a hold. |
| Suspense item | Money received or paid for which the correct business counterparty or classification is not yet known, held in the `BANK_UNRECONCILED` account purpose until identified. |
| Imprest | A fixed petty-cash float amount. Cash on hand plus approved vouchers should equal the imprest at all times; replenishment restores the cash to the imprest. |
| Petty-cash voucher | The approved evidence of a small cash disbursement from a petty-cash float, with payee, category, amount, and supporting receipt. |
| Cash count | A controlled denomination count of a cash account, compared with the expected book balance, with any variance approved and posted. |
| Transfer | A movement of money between two bank or cash accounts, either same-currency or cross-currency, including the in-transit state. |
| Intercompany funding | A transfer of principal between bank accounts of two legal entities, recorded as an intercompany receivable by the payer and an intercompany payable by the receiver. |
| Payment instruction | A request from a peer module to CSB to execute one or more payments from a named bank account on a value date. |
| Payment execution | CSB's controlled batch record of an accepted payment instruction, from creation through approval, submission, acknowledgement, settlement, partial settlement, failure, return, or cancellation. |
| Receipt deposit | A batch of customer or other receipts presented to a bank account for clearing, including cash, cheques, card settlements, and transfers. |
| Returned item | A payment or receipt that the bank reverses after settlement, for example a rejected credit transfer, a bounced cheque, or a card chargeback. |
| Standing order | A recurring payment instruction held by the bank, initiated by the organization on a fixed schedule. |
| Direct debit | A recurring collection authorized by the organization, initiated by the beneficiary through the bank. |
| Bank statement | The bank's record of entries and balances for an account and period, whether received electronically or entered manually. |
| Statement line | A single credit or debit entry on a bank statement, with value date, booking date, amount, reference, counterparty, and bank transaction code. |
| Bank transaction code | A code used by a bank to classify a statement line, such as a transfer, fee, cheque, card settlement, or return. CSB maps it to a local transaction type. |
| BAI2, MT940, CAMT.053, CSV | Public bank-statement content families. This specification defines the business fields CSB requires; it does not define their technical encoding. |
| Post-dated cheque (PDC) | A cheque dated in the future, held and presented through the cheque module and deposited or cleared through CSB. |
| Cash position | A point-in-time view of book balance, bank-reported balance, holds, minimum balances, and available balance by account, currency, and legal entity. |
| Cash forecast | A projected view of expected receipts and payments by date bucket, with opening available balance and closing balance, built from peer open items, scheduled payments, and manual commitments. |
| Forecast item | A single expected inflow or outflow in a cash forecast, linked to its source document and subject to double-count exclusion rules. |
| Counterparty purpose | A configured GNL account purpose selected when a CSB-owned deposit, withdrawal, standing order, or direct debit needs a business classification (for example, rent expense or other income). |
| Transit | The `BANK_TRANSIT` account purpose used to bridge the bank-side leg and the peer-side leg of a return, suspense reclassification, or transfer while the two legs are posted separately. |

**Money, date, and rate conventions** *(shared definition, locally restated).* Amounts are exact
decimal strings with an ISO 4217 currency code; binary floating point is never used. The default
currency scale is the ISO 4217 minor-unit scale (USD 2, JPY 0, KWD 3). Dates are ISO 8601 calendar
dates (`YYYY-MM-DD`); timestamps carry an offset. A rate is quoted as **1 unit of `from_currency` =
`rate` units of `to_currency`**, with rate type and effective date; inversion is rounded to 12
decimal places before use; direct conversion rounds once at the target currency's minor units. The
default rounding mode is half-up (ties away from zero). Amounts in different currencies are never
added or compared without conversion; comparisons use the ledger's functional currency. Debit and
credit values are non-negative and exactly one of them is greater than zero on a journal line.

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


CSB owns the entities below. Other modules may read them through the interfaces in §7 and may store
the identifiers they need; they may not change them. Physical cash is modelled with the same
`BankAccount` aggregate as bank accounts because both share identity, legal-entity ownership,
currency, GNL mapping, limits, and lifecycle, and because transfers, cash position, and reconciliation
must reference either uniformly. Cash-specific attributes are grouped in `cash_profile`. The
`CashAccount` concept is therefore represented by a `BankAccount` with `account_type` `CASH` or
`PETTY_CASH`; this is a deliberate consolidation, recorded as CSB-OQ-006.

#### Bank

```json
{
  "name": "Bank",
  "kind": "reference_entity",
  "description": "A financial institution at which the organization holds accounts.",
  "identity": ["bank_id"],
  "fields": [
    {"name": "bank_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true, "description": "ISO 3166-1 alpha-2."},
    {"name": "swift_bic", "type": "string(11)", "required": false, "description": "8 or 11 characters."},
    {"name": "national_clearing_code", "type": "string(35)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "notes", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "country_code is an ISO 3166-1 alpha-2 code.",
    "swift_bic, when present, has 8 or 11 characters.",
    "An Inactive bank cannot be selected for a new bank account or a new payment execution."
  ],
  "lifecycle": "Active and Inactive only; records are never deleted. Reactivation requires the same approval as creation."
}
```

#### BankAccount

```json
{
  "name": "BankAccount",
  "kind": "aggregate_root",
  "description": "A bank account or a physical cash holding point owned by one legal entity in one currency.",
  "identity": ["bank_account_id"],
  "fields": [
    {"name": "bank_account_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "bank_id", "type": "ref(Bank)", "required": false, "description": "Required when account_type = BANK."},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "account_name", "type": "string(120)", "required": true},
    {"name": "account_type", "type": "enum(BANK|CASH|PETTY_CASH|TRANSIT)", "required": true, "immutable": true},
    {"name": "masked_number", "type": "string(34)", "required": false, "description": "Masked account number for display and matching."},
    {"name": "iban", "type": "string(34)", "required": false},
    {"name": "currency", "type": "string(3)", "required": true, "immutable": true, "description": "ISO 4217 code."},
    {"name": "gl_account_purpose", "type": "enum(BANK_MAIN|CASH_MAIN|PETTY_CASH|BANK_TRANSIT)", "required": true},
    {"name": "gl_account_code", "type": "string(20)", "required": true, "description": "The specific ledger account in the mapped chart."},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Closed)", "required": true},
    {"name": "signatories", "type": "array(object{name, role, authority_limit, effective_from, effective_to})", "required": false},
    {"name": "overdraft_limit", "type": "money", "required": false, "description": "Zero or positive; a facility, not a balance."},
    {"name": "minimum_balance", "type": "money", "required": false, "description": "Policy reserve excluded from available balance."},
    {"name": "opening_balance", "type": "money", "required": false},
    {"name": "opening_date", "type": "date", "required": false},
    {"name": "statement_profile", "type": "object{source, format_family, code_map_id, continuity_required}", "required": false},
    {"name": "cash_profile", "type": "object{custodian_id, location, imprest_amount, replenishment_threshold_percent, voucher_limit, count_frequency, denomination_set[]}", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "version", "type": "int", "required": true}
  ],
  "invariants": [
    "bank_id is present if and only if account_type = BANK.",
    "cash_profile is present if and only if account_type IN (CASH, PETTY_CASH).",
    "currency is an active ISO 4217 code.",
    "iban, when present, is unique within legal_entity_id across all non-closed accounts.",
    "For account_type = BANK, at least one of iban or masked_number is present.",
    "status = Active requires gl_account_code and at least one effective signatory for account_type = BANK.",
    "A posted balance is never edited by changing opening_balance; corrections are journals.",
    "An account with any unreconciled statement line cannot be closed."
  ],
  "lifecycle": "CSB-SM-001"
}
```

#### BankStatement

```json
{
  "name": "BankStatement",
  "kind": "aggregate_root",
  "description": "A bank's statement for one account and one period, with header balances and lines.",
  "identity": ["statement_id"],
  "fields": [
    {"name": "statement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "ref(BankAccount)", "required": true, "immutable": true},
    {"name": "statement_number", "type": "string(35)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "opening_balance", "type": "money", "required": true},
    {"name": "closing_balance", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "source", "type": "enum(FEED|FILE|MANUAL)", "required": true},
    {"name": "line_count", "type": "int", "required": true},
    {"name": "total_credits", "type": "money", "required": true},
    {"name": "total_debits", "type": "money", "required": true},
    {"name": "status", "type": "enum(Imported|Validated|Reconciling|Reconciled|SignedOff|Superseded|Rejected)", "required": true},
    {"name": "fingerprint", "type": "string(64)", "required": true, "immutable": true, "description": "Canonical hash of account, period, balances, and line content."},
    {"name": "supersedes_statement_id", "type": "ref(BankStatement)", "required": false},
    {"name": "imported_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "imported_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "validated_at", "type": "datetime", "required": false},
    {"name": "validated_by", "type": "uuid", "required": false},
    {"name": "version", "type": "int", "required": true}
  ],
  "invariants": [
    "currency = BankAccount.currency.",
    "period_start <= period_end.",
    "opening_balance + total_credits - total_debits = closing_balance to the currency minor unit.",
    "At most one non-superseded statement exists per bank_account_id and period_start/period_end.",
    "A statement in status SignedOff is immutable; a Superseded statement is read-only."
  ],
  "lifecycle": "CSB-SM-002"
}
```

#### StatementLine

```json
{
  "name": "StatementLine",
  "kind": "entity",
  "description": "One credit or debit entry reported on a bank statement.",
  "identity": ["line_id"],
  "fields": [
    {"name": "line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "statement_id", "type": "ref(BankStatement)", "required": true, "immutable": true},
    {"name": "sequence_no", "type": "int", "required": true, "description": "Statement order; preserved from the source."},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "booking_date", "type": "date", "required": true},
    {"name": "direction", "type": "enum(CREDIT|DEBIT)", "required": true},
    {"name": "amount", "type": "money", "required": true, "description": "Positive magnitude."},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "bank_reference", "type": "string(35)", "required": false},
    {"name": "end_to_end_reference", "type": "string(35)", "required": false},
    {"name": "counterparty_name", "type": "string(140)", "required": false},
    {"name": "counterparty_reference", "type": "string(35)", "required": false},
    {"name": "bank_transaction_code", "type": "string(35)", "required": false},
    {"name": "mapped_transaction_type", "type": "enum(DEPOSIT|WITHDRAWAL|CHEQUE|TRANSFER|BANK_CHARGE|INTEREST|CARD|RETURN|DIRECT_DEBIT|STANDING_ORDER|UNKNOWN)", "required": true},
    {"name": "cheque_number", "type": "string(20)", "required": false},
    {"name": "narrative", "type": "string(500)", "required": false},
    {"name": "balance_after", "type": "money", "required": false},
    {"name": "status", "type": "enum(Unmatched|Suggested|Matched|GroupMatched|PostedAsNew|Suspense|Excluded)", "required": true},
    {"name": "match_id", "type": "uuid", "required": false},
    {"name": "reconciliation_id", "type": "uuid", "required": false},
    {"name": "classification_confidence", "type": "decimal(5,2)", "required": false}
  ],
  "invariants": [
    "amount.amount > 0.",
    "currency = parent statement currency.",
    "booking_date lies between the statement period_start and period_end.",
    "A line in Matched or GroupMatched status has a match_id; no line belongs to more than one active match.",
    "A line in PostedAsNew status references exactly one created BankTransaction."
  ],
  "lifecycle": "Unmatched -> Suggested -> Matched or GroupMatched; Unmatched -> PostedAsNew or Suspense or Excluded; a match can be released back to Unmatched before sign-off."
}
```

#### BankTransaction

```json
{
  "name": "BankTransaction",
  "kind": "aggregate_root",
  "description": "A CSB-owned movement on a bank or cash account that CSB records and posts directly.",
  "identity": ["transaction_id"],
  "fields": [
    {"name": "transaction_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "ref(BankAccount)", "required": true, "immutable": true},
    {"name": "transaction_type", "type": "enum(DEPOSIT|WITHDRAWAL|BANK_CHARGE|INTEREST_INCOME|INTEREST_EXPENSE|RETURNED_PAYMENT|RETURNED_RECEIPT|ADJUSTMENT|CASH_COUNT_VARIANCE|PETTY_CASH_VOUCHER|PETTY_CASH_REPLENISHMENT)", "required": true},
    {"name": "transaction_date", "type": "date", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "direction", "type": "enum(INFLOW|OUTFLOW)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "counterparty_name", "type": "string(140)", "required": false},
    {"name": "counterparty_purpose", "type": "string(40)", "required": false, "description": "Configured GNL purpose for CSB-owned classification."},
    {"name": "reference", "type": "string(70)", "required": false},
    {"name": "source", "type": "enum(MANUAL|PETTY_CASH|CASH_COUNT|RECONCILIATION|STANDING_ORDER|DIRECT_DEBIT)", "required": true},
    {"name": "source_ref", "type": "string(70)", "required": false},
    {"name": "status", "type": "enum(Draft|Approved|Posted|Reconciled|Reversed)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "reconciliation_id", "type": "uuid", "required": false},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "reversed_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "amount.amount > 0.",
    "currency = BankAccount.currency.",
    "status IN (Posted, Reconciled) requires journal_id.",
    "status Reversed requires a reversal journal and a reversed_by reference.",
    "A transaction in Posted or Reconciled status is immutable.",
    "CASH_COUNT_VARIANCE and PETTY_CASH_* transactions can only reference a CASH or PETTY_CASH account."
  ],
  "lifecycle": "CSB-SM-003"
}
```

#### Transfer

```json
{
  "name": "Transfer",
  "kind": "aggregate_root",
  "description": "A movement of money between two bank or cash accounts, in one or two currencies.",
  "identity": ["transfer_id"],
  "fields": [
    {"name": "transfer_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "from_account_id", "type": "ref(BankAccount)", "required": true, "immutable": true},
    {"name": "to_account_id", "type": "ref(BankAccount)", "required": true, "immutable": true},
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "source_amount", "type": "money", "required": true},
    {"name": "destination_amount", "type": "money", "required": true},
    {"name": "bank_rate", "type": "decimal(18,12)", "required": false, "description": "1 from_currency = bank_rate to_currency, as applied by the bank."},
    {"name": "spot_rate", "type": "decimal(18,12)", "required": false, "description": "1 to_currency = spot_rate functional currency, used to value the destination leg."},
    {"name": "fx_result", "type": "money", "required": false, "description": "Functional-currency result; positive is a loss."},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "in_transit", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|InTransit|Completed|Failed|Reversed)", "required": true},
    {"name": "out_journal_id", "type": "uuid", "required": false},
    {"name": "in_journal_id", "type": "uuid", "required": false},
    {"name": "fx_journal_id", "type": "uuid", "required": false},
    {"name": "idempotency_key", "type": "string(80)", "required": true, "immutable": true},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "completed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "from_account_id <> to_account_id and both accounts are Active.",
    "source_amount.amount > 0 and destination_amount.amount > 0.",
    "from_currency = from account currency; to_currency = to account currency.",
    "When from_currency = to_currency, bank_rate = 1 and no FX journal exists.",
    "status Completed requires in_transit = false and out_journal_id and in_journal_id present.",
    "At completion the BANK_TRANSIT purpose nets to zero across the transfer journals."
  ],
  "lifecycle": "CSB-SM-004"
}
```

#### PaymentInstruction

```json
{
  "name": "PaymentInstruction",
  "kind": "aggregate_root",
  "description": "A peer module's request to CSB to execute payments from a named bank account.",
  "identity": ["instruction_id"],
  "fields": [
    {"name": "instruction_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "source_module", "type": "enum(ACP|PYR|PDC|MANUAL)", "required": true, "immutable": true},
    {"name": "source_document_ref", "type": "string(70)", "required": true, "description": "Peer batch, run, or file reference."},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "bank_account_id", "type": "ref(BankAccount)", "required": true},
    {"name": "payment_method", "type": "enum(CREDIT_TRANSFER|CHEQUE|DIRECT_DEBIT|CARD|CASH)", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "item_count", "type": "int", "required": true},
    {"name": "items", "type": "array(object{peer_item_ref, payee_name, beneficiary_account_masked, amount, currency, remittance_info, cheque_number})", "required": true, "min_items": 1, "description": "Snapshot of peer items; CSB stores them but does not change peer amounts."},
    {"name": "status", "type": "enum(Received|Validated|Rejected|Executing|Executed|Cancelled)", "required": true},
    {"name": "idempotency_key", "type": "string(80)", "required": true, "immutable": true},
    {"name": "received_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "peer_approval_ref", "type": "string(70)", "required": false},
    {"name": "rejection_reason", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "total_amount.amount = SUM(items.amount.amount).",
    "item_count = COUNT(items).",
    "currency = BankAccount.currency and every item currency = instruction currency.",
    "idempotency_key is unique per source_module.",
    "value_date is not earlier than the acceptance date unless a Cash Manager approved a past value date."
  ],
  "lifecycle": "Received -> Validated -> Executing -> Executed; Received -> Rejected; Received or Validated -> Cancelled."
}
```

#### PaymentExecution

```json
{
  "name": "PaymentExecution",
  "kind": "aggregate_root",
  "description": "CSB's controlled execution batch for one payment instruction.",
  "identity": ["execution_id"],
  "fields": [
    {"name": "execution_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "instruction_id", "type": "ref(PaymentInstruction)", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "ref(BankAccount)", "required": true},
    {"name": "execution_date", "type": "date", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "settled_amount", "type": "money", "required": true, "description": "Net of returns; returned amounts are tracked separately."},
    {"name": "returned_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Created|Approved|SentToBank|Acknowledged|Settled|PartiallySettled|Failed|Returned|Cancelled)", "required": true},
    {"name": "bank_batch_reference", "type": "string(35)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "submitted_by", "type": "uuid", "required": false},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "acknowledged_at", "type": "datetime", "required": false},
    {"name": "settled_at", "type": "datetime", "required": false},
    {"name": "item_count", "type": "int", "required": true},
    {"name": "items", "type": "array(PaymentItem)", "required": true, "min_items": 1},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "settled_amount.amount + returned_amount.amount <= total_amount.amount.",
    "status Settled requires settled_amount = total_amount and no item in Pending or Submitted.",
    "status PartiallySettled requires 0 < settled_amount < total_amount and at least one item Settled and one Returned or Failed.",
    "status Returned requires returned_amount.amount > 0, at least one item previously Settled, and a published return advice.",
    "status SentToBank requires bank_batch_reference and submitted_by.",
    "status Approved requires approved_by and that approver is not the submitting actor."
  ],
  "lifecycle": "CSB-SM-005"
}
```

#### PaymentItem

```json
{
  "name": "PaymentItem",
  "kind": "entity",
  "description": "One payee payment inside an execution; snapshots the peer's payment data.",
  "identity": ["item_id"],
  "fields": [
    {"name": "item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "execution_id", "type": "ref(PaymentExecution)", "required": true, "immutable": true},
    {"name": "peer_item_ref", "type": "string(70)", "required": true},
    {"name": "payee_name", "type": "string(140)", "required": true},
    {"name": "payee_reference", "type": "string(35)", "required": false},
    {"name": "beneficiary_account_masked", "type": "string(34)", "required": false},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "remittance_info", "type": "string(140)", "required": false},
    {"name": "cheque_number", "type": "string(20)", "required": false, "description": "Present when the payment method is CHEQUE."},
    {"name": "status", "type": "enum(Pending|Submitted|Settled|Returned|Failed|Cancelled)", "required": true},
    {"name": "bank_reference", "type": "string(35)", "required": false},
    {"name": "return_reason_code", "type": "string(20)", "required": false},
    {"name": "settled_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "amount.amount > 0 and currency = execution currency.",
    "SUM(items.amount.amount) = PaymentExecution.total_amount.amount.",
    "A returned item has bank_reference and return_reason_code.",
    "Once Settled or Returned, an item is not edited."
  ],
  "lifecycle": "Pending -> Submitted -> Settled; Submitted -> Returned or Failed; Pending -> Cancelled."
}
```

#### ReceiptDeposit

```json
{
  "name": "ReceiptDeposit",
  "kind": "aggregate_root",
  "description": "A batch of receipts presented to a bank account, or cash received into a cash account.",
  "identity": ["deposit_id"],
  "fields": [
    {"name": "deposit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "source_module", "type": "enum(ACR|PDC|MANUAL)", "required": true, "immutable": true},
    {"name": "source_batch_ref", "type": "string(70)", "required": false},
    {"name": "bank_account_id", "type": "ref(BankAccount)", "required": true},
    {"name": "deposit_date", "type": "date", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "method", "type": "enum(CASH|CHEQUE|CARD|CREDIT_TRANSFER)", "required": true},
    {"name": "item_count", "type": "int", "required": true},
    {"name": "items", "type": "array(object{receipt_id, cheque_id, counterparty_name, amount, reference, cheque_number, method})", "required": true, "min_items": 1},
    {"name": "merchant_fee", "type": "money", "required": false},
    {"name": "status", "type": "enum(Recorded|Deposited|Cleared|PartiallyCleared|Returned|Cancelled)", "required": true},
    {"name": "bank_reference", "type": "string(35)", "required": false},
    {"name": "cleared_amount", "type": "money", "required": true},
    {"name": "returned_amount", "type": "money", "required": true},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "total_amount.amount = SUM(items.amount.amount).",
    "item_count = COUNT(items).",
    "currency = BankAccount.currency and every item currency = deposit currency.",
    "cleared_amount.amount + returned_amount.amount <= total_amount.amount.",
    "merchant_fee.amount <= total_amount.amount and is present only when method = CARD.",
    "status = Cleared requires cleared_amount = total_amount."
  ],
  "lifecycle": "Recorded -> Deposited -> Cleared or PartiallyCleared or Returned; Recorded or Deposited -> Cancelled."
}
```

#### Reconciliation

```json
{
  "name": "Reconciliation",
  "kind": "aggregate_root",
  "description": "The controlled comparison of a bank account's ledger balance and statement balance for a period.",
  "identity": ["reconciliation_id"],
  "fields": [
    {"name": "reconciliation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "ref(BankAccount)", "required": true, "immutable": true},
    {"name": "statement_id", "type": "ref(BankStatement)", "required": true, "immutable": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "statement_balance", "type": "money", "required": true},
    {"name": "ledger_balance", "type": "money", "required": true},
    {"name": "total_dit", "type": "money", "required": true},
    {"name": "total_oc", "type": "money", "required": true},
    {"name": "total_bcr", "type": "money", "required": true},
    {"name": "total_bdr", "type": "money", "required": true},
    {"name": "total_bee", "type": "money", "required": true, "description": "Signed bank-error effect; positive when the statement understates the correct balance."},
    {"name": "adjusted_bank_balance", "type": "money", "required": true},
    {"name": "adjusted_book_balance", "type": "money", "required": true},
    {"name": "difference", "type": "money", "required": true},
    {"name": "status", "type": "enum(NotStarted|InProgress|Prepared|Reviewed|SignedOff|Reopened|Locked)", "required": true},
    {"name": "prepared_by", "type": "uuid", "required": false},
    {"name": "prepared_at", "type": "datetime", "required": false},
    {"name": "reviewed_by", "type": "uuid", "required": false},
    {"name": "reviewed_at", "type": "datetime", "required": false},
    {"name": "sign_off_id", "type": "ref(SignOff)", "required": false},
    {"name": "reopen_reason", "type": "string(500)", "required": false},
    {"name": "locked_at", "type": "datetime", "required": false},
    {"name": "version", "type": "int", "required": true}
  ],
  "invariants": [
    "currency = BankAccount.currency = BankStatement.currency.",
    "difference.amount = adjusted_bank_balance.amount - adjusted_book_balance.amount.",
    "adjusted_bank_balance = statement_balance + total_dit - total_oc + total_bee (CALC-001).",
    "adjusted_book_balance = ledger_balance + total_bcr - total_bdr (CALC-001).",
    "status SignedOff requires ABS(difference) <= configured tolerance, total_bcr = total_bdr = 0, every statement line Matched, GroupMatched, PostedAsNew, Suspense, or Excluded, and reviewed_by <> prepared_by.",
    "status Locked is immutable; only an authorized reopen changes it."
  ],
  "lifecycle": "CSB-SM-006"
}
```

#### ReconciliationItem

```json
{
  "name": "ReconciliationItem",
  "kind": "entity",
  "description": "A single reconciling difference carried by a reconciliation, with owner and aging.",
  "identity": ["recon_item_id"],
  "fields": [
    {"name": "recon_item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "reconciliation_id", "type": "ref(Reconciliation)", "required": true},
    {"name": "item_type", "type": "enum(OUTSTANDING_CHEQUE|DEPOSIT_IN_TRANSIT|BANK_CREDIT_UNRECORDED|BANK_DEBIT_UNRECORDED|BANK_ERROR|SUSPENSE|OTHER)", "required": true},
    {"name": "statement_line_id", "type": "ref(StatementLine)", "required": false},
    {"name": "bank_transaction_id", "type": "ref(BankTransaction)", "required": false},
    {"name": "payment_execution_id", "type": "ref(PaymentExecution)", "required": false},
    {"name": "receipt_deposit_id", "type": "ref(ReceiptDeposit)", "required": false},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "age_days", "type": "int", "required": true},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "expected_resolution_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Open|Cleared|Adjusted|WrittenOff|CarriedForward)", "required": true},
    {"name": "resolution_note", "type": "string(500)", "required": false},
    {"name": "resolved_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "amount.amount > 0 and currency = reconciliation currency.",
    "OUTSTANDING_CHEQUE requires payment_execution_id or bank_transaction_id.",
    "DEPOSIT_IN_TRANSIT requires receipt_deposit_id or bank_transaction_id.",
    "BANK_ERROR requires statement_line_id.",
    "A CarriedForward item is reproduced exactly once in the next reconciliation with a new recon_item_id."
  ],
  "lifecycle": "Open -> Cleared, Adjusted, WrittenOff, or CarriedForward; CarriedForward is terminal for this reconciliation."
}
```

#### MatchingRule

```json
{
  "name": "MatchingRule",
  "kind": "configuration_entity",
  "description": "A business rule that scores and selects candidate matches for a bank account.",
  "identity": ["rule_id"],
  "fields": [
    {"name": "rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(80)", "required": true},
    {"name": "priority", "type": "int", "required": true, "description": "Lower number runs first."},
    {"name": "scope", "type": "object{bank_account_id, currency, transaction_type}", "required": false},
    {"name": "match_type", "type": "enum(ONE_TO_ONE|ONE_TO_MANY|MANY_TO_ONE|MANY_TO_MANY|NET_GROUP)", "required": true},
    {"name": "amount_tolerance", "type": "money", "required": true},
    {"name": "date_window_days", "type": "int", "required": true},
    {"name": "reference_match_mode", "type": "enum(EXACT|NORMALIZED|TOKEN|NONE)", "required": true},
    {"name": "require_cheque_number_match", "type": "bool", "required": true},
    {"name": "require_counterparty_match", "type": "bool", "required": true},
    {"name": "max_group_size", "type": "int", "required": true},
    {"name": "auto_confirm_score", "type": "decimal(5,2)", "required": true},
    {"name": "active", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "amount_tolerance.amount >= 0 and date_window_days >= 0.",
    "max_group_size is between 2 and the configured group maximum.",
    "auto_confirm_score is between 0 and 100.",
    "Rules for the same scope do not overlap in effective dates."
  ],
  "lifecycle": "Draft -> Active -> Inactive; an Active rule is versioned, never edited in place."
}
```

#### OutstandingItem

```json
{
  "name": "OutstandingItem",
  "kind": "business_record",
  "description": "An aged reconciling item that remains open across statement cycles, with ownership and escalation.",
  "identity": ["outstanding_item_id"],
  "fields": [
    {"name": "outstanding_item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "ref(BankAccount)", "required": true},
    {"name": "first_reconciliation_id", "type": "ref(Reconciliation)", "required": true},
    {"name": "current_reconciliation_id", "type": "ref(Reconciliation)", "required": false},
    {"name": "item_type", "type": "enum(OUTSTANDING_CHEQUE|DEPOSIT_IN_TRANSIT|BANK_CREDIT_UNRECORDED|BANK_DEBIT_UNRECORDED|BANK_ERROR|SUSPENSE|OTHER)", "required": true},
    {"name": "source_reference", "type": "string(70)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "age_days", "type": "int", "required": true},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "expected_resolution_date", "type": "date", "required": false},
    {"name": "escalation_level", "type": "enum(NONE|LEVEL_1|LEVEL_2|LEVEL_3)", "required": true},
    {"name": "status", "type": "enum(Open|Aged|Escalated|Cleared|WrittenOff)", "required": true},
    {"name": "last_reconciled_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "amount.amount > 0 and currency = account currency.",
    "age_days is recalculated at each reconciliation from the value date.",
    "Expected resolution date is present once age_days exceeds the first escalation threshold.",
    "A Cleared or WrittenOff item is not carried into a later reconciliation."
  ],
  "lifecycle": "Open -> Aged -> Escalated -> Cleared or WrittenOff; an item may move back to Open if a cleared assumption is reversed before sign-off."
}
```

#### CashPosition

```json
{
  "name": "CashPosition",
  "kind": "business_record",
  "description": "A point-in-time liquidity view across accounts, currencies, and legal entities.",
  "identity": ["position_id"],
  "fields": [
    {"name": "position_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "policy", "type": "enum(CONSERVATIVE|BANK_REPORTED|BOOK)", "required": true},
    {"name": "lines", "type": "array(object{bank_account_id, currency, book_balance, bank_reported_balance, holds, minimum_balance, available_balance, rate, functional_available})", "required": true, "min_items": 1},
    {"name": "total_book_balance", "type": "money", "required": true},
    {"name": "total_bank_reported_balance", "type": "money", "required": true},
    {"name": "total_holds", "type": "money", "required": true},
    {"name": "total_minimum_balance", "type": "money", "required": true},
    {"name": "total_available_balance", "type": "money", "required": true},
    {"name": "total_undrawn_overdraft", "type": "money", "required": true},
    {"name": "total_available_liquidity", "type": "money", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "rate_snapshot", "type": "object{rate_ids[], as_of_date, rate_type}", "required": false}
  ],
  "invariants": [
    "Every line currency equals the line account currency.",
    "SUM(lines.functional_available) = total_available_balance in functional currency.",
    "total_available_liquidity = total_available_balance + total_undrawn_overdraft.",
    "Amounts in different currencies are never summed without the line rate.",
    "A final position is immutable; a later position supersedes it without editing it."
  ],
  "lifecycle": "Draft -> Final -> Superseded. Final positions are retained for comparison and audit."
}
```

#### CashForecast

```json
{
  "name": "CashForecast",
  "kind": "business_record",
  "description": "A projected cash flow by date bucket, with opening available balance, items, and closing balances.",
  "identity": ["forecast_id"],
  "fields": [
    {"name": "forecast_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "bank_account_ids", "type": "array(uuid)", "required": true, "description": "Accounts included; cash accounts may be included for book visibility."},
    {"name": "horizon_type", "type": "enum(DAILY_13W|WEEKLY_26W|MONTHLY_12M|CUSTOM)", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "scenario", "type": "enum(BASE|BEST|WORST|CUSTOM)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "opening_available_balance", "type": "money", "required": true},
    {"name": "items", "type": "array(ForecastItem)", "required": true},
    {"name": "buckets", "type": "array(object{bucket_start, bucket_end, inflows, outflows, net, closing_balance})", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Archived)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "version", "type": "int", "required": true}
  ],
  "invariants": [
    "opening_available_balance.amount >= 0 unless the included accounts have an approved overdraft position.",
    "Every bucket closing_balance = previous closing_balance + bucket net, with the first bucket starting from opening_available_balance.",
    "Every ForecastItem has a unique settlement_link when it is linked, so a linked event contributes once.",
    "The sum of item amounts equals the sum of bucket inflows minus outflows."
  ],
  "lifecycle": "Draft -> Approved -> Archived; an Approved forecast is versioned, not edited."
}
```

#### ForecastItem

```json
{
  "name": "ForecastItem",
  "kind": "entity",
  "description": "One expected inflow or outflow in a forecast, linked to its source and subject to deduplication.",
  "identity": ["forecast_item_id"],
  "fields": [
    {"name": "forecast_item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "forecast_id", "type": "ref(CashForecast)", "required": true, "immutable": true},
    {"name": "source", "type": "enum(ACR|ACP|PYR|PDC|STANDING_ORDER|DIRECT_DEBIT|MANUAL_COMMITMENT|RECURRING)", "required": true},
    {"name": "source_ref", "type": "string(70)", "required": true},
    {"name": "expected_date", "type": "date", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "direction", "type": "enum(INFLOW|OUTFLOW)", "required": true},
    {"name": "confidence_percent", "type": "decimal(5,2)", "required": true},
    {"name": "settlement_link", "type": "string(70)", "required": false, "description": "Stable key shared by events that represent the same cash movement."},
    {"name": "included", "type": "bool", "required": true},
    {"name": "exclusion_reason", "type": "enum(SETTLED|LINKED_DUPLICATE|INTERNAL_TRANSFER|OUT_OF_HORIZON|DISPUTED|WRITTEN_OFF)", "required": false}
  ],
  "invariants": [
    "amount.amount > 0.",
    "confidence_percent is between 0 and 100.",
    "included = false requires exclusion_reason.",
    "A forecast item is never counted in two forecasts for the same legal entity and date bucket with the same settlement_link."
  ],
  "lifecycle": "Created with the forecast; excluded items remain visible with a reason; archived with the forecast."
}
```

#### PettyCashFloat

```json
{
  "name": "PettyCashFloat",
  "kind": "aggregate_root",
  "description": "The controlled imprest float held by a custodian in a petty-cash account.",
  "identity": ["float_id"],
  "fields": [
    {"name": "float_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cash_account_id", "type": "ref(BankAccount)", "required": true, "description": "Must have account_type = PETTY_CASH."},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "custodian_id", "type": "uuid", "required": true},
    {"name": "imprest_amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "replenishment_threshold_percent", "type": "decimal(5,2)", "required": true},
    {"name": "voucher_limit", "type": "money", "required": true},
    {"name": "current_book_balance", "type": "money", "required": true},
    {"name": "status", "type": "enum(Active|Suspended|Replenishing|Closed|Handover)", "required": true},
    {"name": "opened_at", "type": "datetime", "required": true},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "cash_account_id.currency = currency and account_type = PETTY_CASH.",
    "imprest_amount.amount > 0 and voucher_limit.amount <= imprest_amount.amount.",
    "current_book_balance.amount = cash funded to the float - SUM(approved vouchers not yet replenished) +/- posted variances, and is never negative or above the imprest.",
    "Only one Active float exists per cash account.",
    "Closing a float requires a final count, zero unreimbursed vouchers, and return of cash to a bank account."
  ],
  "lifecycle": "Active <-> Suspended; Active -> Replenishing -> Active; Active -> Handover -> Active; Active -> Closed."
}
```

#### PettyCashVoucher

```json
{
  "name": "PettyCashVoucher",
  "kind": "entity",
  "description": "Approved evidence of a small cash disbursement from a petty-cash float.",
  "identity": ["voucher_id"],
  "fields": [
    {"name": "voucher_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "voucher_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "float_id", "type": "ref(PettyCashFloat)", "required": true, "immutable": true},
    {"name": "voucher_date", "type": "date", "required": true},
    {"name": "category", "type": "string(40)", "required": true},
    {"name": "payee_name", "type": "string(140)", "required": true},
    {"name": "description", "type": "string(300)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "receipt_attached", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Paid|Posted|Rejected|Reversed)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "posted_journal_id", "type": "uuid", "required": false},
    {"name": "bank_transaction_id", "type": "ref(BankTransaction)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "amount.amount > 0 and amount <= float.voucher_limit.",
    "currency = float.currency.",
    "Approved or later requires approved_by and receipt_attached = true.",
    "status Posted requires posted_journal_id.",
    "A voucher is paid only once; reversal creates a new compensating voucher, never an edit."
  ],
  "lifecycle": "CSB-SM-007"
}
```

#### CashCount

```json
{
  "name": "CashCount",
  "kind": "aggregate_root",
  "description": "A controlled count of a cash account, with denominations, expected balance, variance, and evidence.",
  "identity": ["count_id"],
  "fields": [
    {"name": "count_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "count_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "cash_account_id", "type": "ref(BankAccount)", "required": true, "immutable": true},
    {"name": "float_id", "type": "ref(PettyCashFloat)", "required": false},
    {"name": "count_type", "type": "enum(SCHEDULED|SURPRISE|HANDOVER|PERIOD_END)", "required": true},
    {"name": "count_datetime", "type": "datetime", "required": true},
    {"name": "counted_by", "type": "uuid", "required": true},
    {"name": "witnessed_by", "type": "uuid", "required": true},
    {"name": "expected_balance", "type": "money", "required": true},
    {"name": "counted_amount", "type": "money", "required": true},
    {"name": "variance", "type": "money", "required": true},
    {"name": "variance_direction", "type": "enum(OVER|SHORT|NONE)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Rejected)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "bank_transaction_id", "type": "ref(BankTransaction)", "required": false},
    {"name": "evidence_ref", "type": "string(70)", "required": false},
    {"name": "recount_of_count_id", "type": "ref(CashCount)", "required": false}
  ],
  "invariants": [
    "cash_account_id.account_type IN (CASH, PETTY_CASH).",
    "counted_by <> witnessed_by and counted_by <> approved_by.",
    "counted_amount.amount = SUM(denominations.extended_amount).",
    "variance.amount = counted_amount.amount - expected_balance.amount.",
    "status Posted requires journal_id when variance <> 0, and requires approved_by.",
    "A cash account cannot have two Draft or Submitted counts at the same time."
  ],
  "lifecycle": "CSB-SM-008"
}
```

#### CashCountDenomination

```json
{
  "name": "CashCountDenomination",
  "kind": "entity",
  "description": "The count of one note or coin denomination in a cash count.",
  "identity": ["denomination_id"],
  "fields": [
    {"name": "denomination_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "count_id", "type": "ref(CashCount)", "required": true, "immutable": true},
    {"name": "denomination_value", "type": "money", "required": true},
    {"name": "denomination_type", "type": "enum(NOTE|COIN|OTHER)", "required": true},
    {"name": "count", "type": "int", "required": true},
    {"name": "extended_amount", "type": "money", "required": true}
  ],
  "invariants": [
    "denomination_value.amount > 0 and count >= 0.",
    "extended_amount.amount = denomination_value.amount * count.",
    "denomination currency = count cash account currency."
  ],
  "lifecycle": "Created with the count; immutable once the count is Submitted."
}
```

#### BankCharge

```json
{
  "name": "BankCharge",
  "kind": "entity",
  "description": "A bank fee or charge, with its allocation and posting evidence.",
  "identity": ["charge_id"],
  "fields": [
    {"name": "charge_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "ref(BankAccount)", "required": true},
    {"name": "charge_type", "type": "enum(ACCOUNT_FEE|TRANSACTION_FEE|CARD_FEE|RETURN_FEE|OVERDRAFT_FEE|OTHER)", "required": true},
    {"name": "charge_date", "type": "date", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "statement_line_id", "type": "ref(StatementLine)", "required": false},
    {"name": "bank_transaction_id", "type": "ref(BankTransaction)", "required": false},
    {"name": "allocations", "type": "array(object{cost_center_id, percent, amount})", "required": true, "min_items": 1},
    {"name": "status", "type": "enum(Recorded|Posted|Allocated|Reversed)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "amount.amount > 0 and currency = account currency.",
    "SUM(allocations.percent) = 100.00 and SUM(allocations.amount.amount) = amount.amount.",
    "status Posted or Allocated requires journal_id."
  ],
  "lifecycle": "Recorded -> Posted -> Allocated; Posted -> Reversed."
}
```

#### SuspenseItem

```json
{
  "name": "SuspenseItem",
  "kind": "aggregate_root",
  "description": "Money received or paid whose business counterparty or classification is not yet known.",
  "identity": ["suspense_id"],
  "fields": [
    {"name": "suspense_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "ref(BankAccount)", "required": true},
    {"name": "statement_line_id", "type": "ref(StatementLine)", "required": false},
    {"name": "bank_transaction_id", "type": "ref(BankTransaction)", "required": false},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "received_date", "type": "date", "required": true},
    {"name": "reason", "type": "enum(UNIDENTIFIED_RECEIPT|UNIDENTIFIED_PAYMENT|RETURNED_ITEM|BANK_ERROR|FX_DIFFERENCE|OTHER)", "required": true},
    {"name": "status", "type": "enum(Open|UnderInvestigation|Reclassified|Refunded|TransferredToUnclaimed|WrittenOff)", "required": true},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "age_days", "type": "int", "required": true},
    {"name": "resolution_journal_id", "type": "uuid", "required": false},
    {"name": "resolution_note", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "amount.amount > 0 and currency = account currency.",
    "Exactly one of statement_line_id or bank_transaction_id is present.",
    "Reclassified, Refunded, TransferredToUnclaimed, or WrittenOff requires resolution_journal_id and resolution_note.",
    "An item cannot be TransferredToUnclaimed before the jurisdiction's unclaimed period has elapsed."
  ],
  "lifecycle": "CSB-SM-009"
}
```

#### SignOff

```json
{
  "name": "SignOff",
  "kind": "evidence_record",
  "description": "Immutable evidence that an actor certified or approved a controlled CSB object.",
  "identity": ["sign_off_id"],
  "fields": [
    {"name": "sign_off_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "object_type", "type": "enum(RECONCILIATION|CASH_COUNT|PETTY_CASH_REPLENISHMENT|BANK_ACCOUNT_CHANGE|PAYMENT_BATCH)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "role", "type": "enum(PREPARER|REVIEWER|APPROVER|WITNESS)", "required": true},
    {"name": "actor_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "signed_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "statement_balance", "type": "money", "required": false},
    {"name": "ledger_balance", "type": "money", "required": false},
    {"name": "difference", "type": "money", "required": false},
    {"name": "evidence_ref", "type": "string(70)", "required": false},
    {"name": "comments", "type": "string(500)", "required": false},
    {"name": "status", "type": "enum(Valid|Revoked)", "required": true},
    {"name": "revoked_by", "type": "uuid", "required": false},
    {"name": "revoked_reason", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "actor_id, role, and signed_at are immutable.",
    "A reconciliation sign-off in status Valid cannot be revoked without an authorized reopen.",
    "For object_type RECONCILIATION, role REVIEWER requires that actor_id <> Reconciliation.prepared_by."
  ],
  "lifecycle": "Valid -> Revoked. A revoked SignOff remains readable as audit evidence."
}
```

### 2.2 External Entity Views

Each view below is a local, minimal definition of data owned elsewhere. CSB stores identifiers and
snapshots where stated; it does not write the owner's data.

#### LegalEntityView

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master data (external to CSB)",
  "purpose": "Identify the legal entity that owns an account, a statement, or a funding transaction.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when an account, statement, or intercompany transfer is created; the identifier is retained, the name is not re-read for posting.",
  "fallback": "If the legal-entity service is unavailable, existing accounts remain usable and new account creation is blocked."
}
```

#### LedgerAccountView

```json
{
  "name": "LedgerAccountView",
  "owner": "General Ledger module",
  "purpose": "Resolve CSB account purposes to valid ledger accounts and confirm that a period accepts postings.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "chart_of_accounts_id", "type": "uuid", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "account_purpose", "type": "string(40)", "required": true},
    {"name": "account_type", "type": "enum(ASSET|LIABILITY|EQUITY|INCOME|EXPENSE)", "required": true},
    {"name": "dimensions_required", "type": "array(string(40))", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Validated at configuration and at each posting; the journal request carries the purpose and the resolved account code.",
  "fallback": "If GNL validation is unavailable, CSB queues the journal in a pending state and does not mark the source document Posted."
}
```

#### BankLedgerView

```json
{
  "name": "BankLedgerView",
  "owner": "General Ledger module",
  "purpose": "Provide the posted lines and account-currency balance of a bank or cash ledger account for reconciliation.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "opening_balance", "type": "money", "required": true},
    {"name": "closing_balance", "type": "money", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "lines", "type": "array(object{journal_id, posting_date, source_module, source_document_id, debit, credit, transaction_currency, transaction_amount, exchange_rate, dimensions, peer_journal_reference})", "required": true}
  ],
  "freshness": "Read at reconciliation start; the reconciliation retains the returned balance and line snapshot as evidence.",
  "fallback": "If the ledger inquiry is unavailable, reconciliation cannot start; the statement remains validated and the reconciliation is retried."
}
```

#### DimensionView

```json
{
  "name": "DimensionView",
  "owner": "General Ledger module",
  "purpose": "Know which analytical dimensions a bank-charge, petty-cash, cash-count, or transfer journal must carry.",
  "fields": [
    {"name": "dimension_id", "type": "uuid", "required": true},
    {"name": "name", "type": "string(80)", "required": true},
    {"name": "values", "type": "array(string(80))", "required": false},
    {"name": "required_for_account_types", "type": "array(string(40))", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when a purpose or account mapping is configured; each journal line carries the dimension code values.",
  "fallback": "If the dimension service is unavailable, only dimensions already configured on the purpose map are used; a missing mandatory dimension blocks the posting (CSB-E-003)."
}
```

#### PeriodView

```json
{
  "name": "PeriodView",
  "owner": "General Ledger module",
  "purpose": "Determine whether a posting date falls in a period that accepts CSB journals.",
  "fields": [
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Future|Open|SoftClosed|Closed|PermanentlyClosed)", "required": true},
    {"name": "adjustment_allowed", "type": "bool", "required": true}
  ],
  "freshness": "Checked at posting and refreshed from the period-status event; a cached status is never older than the last accepted journal.",
  "fallback": "If the period service is unavailable, CSB does not post; it retains the request and retries. It may accept the transaction in Approved status."
}
```

#### CurrencyView and ExchangeRateView

```json
{
  "name": "CurrencyView",
  "owner": "MultiCurrency module",
  "purpose": "Validate currencies and know their minor-unit scale and rounding mode.",
  "fields": [
    {"name": "code", "type": "string(3)", "required": true},
    {"name": "minor_units", "type": "int", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "active", "type": "bool", "required": true}
  ],
  "freshness": "Read when an account or transaction is created; minor units and rounding mode are snapshotted on the journal request.",
  "fallback": "Without the currency service, only the ledger functional currency and currencies pre-configured in CSB are accepted, with ISO 4217 minor units."
}
```

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency module",
  "purpose": "Obtain the rate used to value a foreign-currency transfer, charge, or revaluation input.",
  "fields": [
    {"name": "rate_id", "type": "uuid", "required": true},
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|CONTRACT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "decimal(18,12)", "required": true},
    {"name": "status", "type": "enum(Published|Provisional|Withdrawn)", "required": true}
  ],
  "freshness": "Read at the value date or posting date of the transaction; the rate_id and rate are snapshotted on the journal request.",
  "fallback": "Without the rate service, foreign-currency transfers are blocked. A manually approved rate may be entered as configuration with an expiry and an approver; it is marked Manual in the journal evidence."
}
```

#### BusinessPartnerView

```json
{
  "name": "BusinessPartnerView",
  "owner": "Business partner master data (external to CSB)",
  "purpose": "Identify the payee or payer on a bank transaction or statement line for matching and remittance.",
  "fields": [
    {"name": "partner_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "display_name", "type": "string(120)", "required": false},
    {"name": "default_currency", "type": "string(3)", "required": false},
    {"name": "bank_account_masked", "type": "string(34)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read when a payment or receipt is recorded; the payee name and masked account are snapshotted on the payment item or deposition item.",
  "fallback": "If the partner service is unavailable, existing snapshots are used and free-text payee names are accepted with a warning that master-data linkage is missing."
}
```

#### ApPaymentInstructionView

```json
{
  "name": "ApPaymentInstructionView",
  "owner": "Accounts Payable module",
  "purpose": "Receive the supplier payment batch that CSB is asked to execute.",
  "fields": [
    {"name": "instruction_id", "type": "uuid", "required": true},
    {"name": "payment_run_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "items", "type": "array(object{payment_id, supplier_id, payee_name, beneficiary_account, amount, remittance_info, cheque_number})", "required": true},
    {"name": "approval_reference", "type": "string(70)", "required": true},
    {"name": "idempotency_key", "type": "string(80)", "required": true}
  ],
  "freshness": "Received at execution request; CSB snapshots the items and never changes ACP's amounts.",
  "fallback": "If ACP is absent, supplier payments are recorded through manual payment confirmation (CSB-FR-022) to `BANK_UNRECONCILED` and classified later."
}
```

#### ArReceiptDepositView

```json
{
  "name": "ArReceiptDepositView",
  "owner": "Accounts Receivable module",
  "purpose": "Receive the customer receipt and deposit batch that CSB is asked to clear.",
  "fields": [
    {"name": "advice_id", "type": "uuid", "required": true},
    {"name": "receipt_batch_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "deposit_date", "type": "date", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "method", "type": "enum(CASH|CHEQUE|CARD|CREDIT_TRANSFER)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "items", "type": "array(object{receipt_id, customer_id, customer_name, amount, reference, cheque_number})", "required": true},
    {"name": "idempotency_key", "type": "string(80)", "required": true}
  ],
  "freshness": "Received when the deposit is presented; CSB snapshots the batch total and item references.",
  "fallback": "If ACR is absent, receipts are recorded through manual deposit entry or unidentified receipts and reclassified when the counterparty is known."
}
```

#### PayrollPaymentView

```json
{
  "name": "PayrollPaymentView",
  "owner": "Payroll module",
  "purpose": "Receive the net-pay payment instruction for a committed payroll run.",
  "fields": [
    {"name": "instruction_id", "type": "uuid", "required": true},
    {"name": "payroll_run_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "pay_group_id", "type": "uuid", "required": true},
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "pay_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "net_total", "type": "money", "required": true},
    {"name": "items", "type": "array(object{employee_id, employee_name, bank_account_masked, amount, reference})", "required": true},
    {"name": "approval_reference", "type": "string(70)", "required": true},
    {"name": "idempotency_key", "type": "string(80)", "required": true}
  ],
  "freshness": "Received at pay date; CSB snapshots the batch and does not recalculate net pay.",
  "fallback": "If PYR is absent, payroll payments are confirmed manually and classified to the configured payroll clearing purpose."
}
```

#### PdcChequeView

```json
{
  "name": "PdcChequeView",
  "owner": "Post-Dated Cheques module",
  "purpose": "Receive cheque deposit, clearing, and bounce instructions and confirm their bank outcome.",
  "fields": [
    {"name": "cheque_id", "type": "uuid", "required": true},
    {"name": "direction", "type": "enum(RECEIVED|ISSUED)", "required": true},
    {"name": "party_id", "type": "uuid", "required": true},
    {"name": "cheque_number", "type": "string(20)", "required": true},
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "cheque_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Registered|Held|Endorsed|Deposited|Cleared|Bounced|Replaced|Discounted|Cancelled|Returned)", "required": true},
    {"name": "maturity_date", "type": "date", "required": true}
  ],
  "freshness": "Read at deposit or clearing instruction; the cheque amount, number, and party are snapshotted on the CSB deposit or match record.",
  "fallback": "If PDC is absent, cheque clearing is matched manually against the statement line and CSB records the clearing outcome as a reconciliation classification."
}
```

#### BankFeedView

```json
{
  "name": "BankFeedView",
  "owner": "External bank or statement service (not an ERP module)",
  "purpose": "Deliver statement headers and lines, and accept payment submissions, in a business-content form.",
  "fields": [
    {"name": "source_id", "type": "uuid", "required": true},
    {"name": "bank_account_identifier", "type": "string(34)", "required": true},
    {"name": "statement_number", "type": "string(35)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "opening_balance", "type": "money", "required": true},
    {"name": "closing_balance", "type": "money", "required": true},
    {"name": "lines", "type": "array(object{value_date, booking_date, direction, amount, currency, bank_reference, counterparty_name, bank_transaction_code, cheque_number, narrative, balance_after})", "required": true}
  ],
  "freshness": "Delivered per statement cycle or intraday; CSB validates and imports a complete statement, not a partial line set.",
  "fallback": "Without a feed, statements are entered manually or a file is supplied by the bank and imported as a statement source. Manual entry requires independent review before sign-off."
}
```

### 2.3 Entity Relationships

- `Bank` 1..* `BankAccount`; a cash account has no bank.
- `BankAccount` 1..* `BankStatement`; 1..* `BankTransaction`; 1..* `Transfer` (as source or destination);
  1..* `PaymentExecution`; 1..* `ReceiptDeposit`; 1..* `Reconciliation`.
- `BankStatement` 1..* `StatementLine`; 0..1 `Reconciliation`.
- `Reconciliation` 1..* `ReconciliationItem`; 0..1 `SignOff` for the reviewer; 1..* `SignOff` for the
  preparer and reviewer roles combined. An `OutstandingItem` spans reconciliations and references the
  first and current one.
- `PaymentInstruction` 1..1 `PaymentExecution` (a re-issued execution creates a new execution for the
  same instruction only after the prior execution is Cancelled); `PaymentExecution` 1..* `PaymentItem`.
- `ReceiptDeposit` belongs to one `BankAccount`; its items are snapshots and do not create peer
  receivables.
- `PettyCashFloat` 1..1 `BankAccount` (type PETTY_CASH); 1..* `PettyCashVoucher`; 1..* `CashCount`.
- `CashCount` 1..* `CashCountDenomination`; 0..1 `CashCount` as recount reference.
- `SuspenseItem` 0..1 `StatementLine` or 0..1 `BankTransaction`.
- `CashForecast` 1..* `ForecastItem`; a `ForecastItem` may reference a peer document by
  `source_ref` and `settlement_link` but never owns it.
- `BankCharge` 0..1 `StatementLine`; 1..* allocation lines; 1..1 journal when posted.

### 2.4 State Machines and Lifecycles

#### CSB-SM-001 — BankAccount lifecycle

| State | Meaning |
|---|---|
| Draft | Account data is being captured; no transactions are allowed. |
| Active | Account accepts transactions, statements, and reconciliation. |
| Suspended | Account is temporarily blocked; existing transactions remain readable, new ones are rejected. |
| Closed | Account is permanently closed; no new transactions; history retained. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Approve account | GNL mapping valid; signatories present for BANK; duplicate check passed | Active | Opening balance, if any, posted; account available for selection |
| Active | Suspend | Cash Manager authority; reason recorded | Suspended | Open payment instructions are held; statement import continues |
| Suspended | Reactivate | Cash Manager authority; reason resolved | Active | Account selectable again |
| Active | Close | Zero unreconciled items; zero book balance; no open execution | Closed | Final statement reconciled; account locked |
| Suspended | Close | Same as Active close | Closed | Same as Active close |

#### CSB-SM-002 — BankStatement lifecycle

| State | Meaning |
|---|---|
| Imported | Header and lines accepted; not yet validated. |
| Validated | Balance continuity and line totals verified. |
| Reconciling | A reconciliation is in progress. |
| Reconciled | Reconciliation prepared but not signed off. |
| SignedOff | Reconciliation reviewed and signed off; immutable. |
| Superseded | Replaced by a corrected statement; read-only. |
| Rejected | Failed validation or duplicate check; not usable. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Imported | Validate | Continuity and totals pass; currency matches | Validated | Lines available for matching |
| Imported | Reject | Validation fails | Rejected | Error recorded; no matching |
| Validated | Start reconciliation | No open reconciliation for the period | Reconciling | Statement and lines locked for edits |
| Reconciling | Prepare | All lines matched or explained; difference zero | Reconciled | Reconciliation prepared |
| Reconciled | Sign off | Reviewer authorized; SoD satisfied | SignedOff | Statement locked; event published |
| Validated or Reconciling | Supersede | Corrected statement accepted | Superseded | New statement linked; matches carried forward by fingerprint |
| SignedOff | Reopen | Authorized reopen of the reconciliation | Reconciling | Sign-off revoked; version incremented |

#### CSB-SM-003 — BankTransaction lifecycle

| State | Meaning |
|---|---|
| Draft | Captured, not approved. |
| Approved | Authorized, journal not yet accepted. |
| Posted | Journal accepted by GNL; immutable. |
| Reconciled | Matched to a statement line and included in a signed-off reconciliation. |
| Reversed | Compensating transaction posted; original retained. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Approve | Actor authorized; account active; period open | Approved | Approval evidence stored |
| Approved | Post | Journal accepted by GNL | Posted | journal_id stored; event published if applicable |
| Posted | Match | Matched in a reconciliation | Reconciled | reconciliation_id stored |
| Posted or Reconciled | Reverse | Reversal authority; period open | Reversed | Reversal journal; original immutable |

#### CSB-SM-004 — Transfer lifecycle

| State | Meaning |
|---|---|
| Draft | Transfer captured; no money moved. |
| Approved | Authorized for execution. |
| InTransit | Outflow posted; inflow not yet confirmed. |
| Completed | Both legs posted; transit cleared; FX result recognized. |
| Failed | Inflow not confirmed within the allowed window; outflow reversed or held in transit. |
| Reversed | Completed transfer reversed by compensating journals. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Approve | Accounts active; currency and limits valid | Approved | Approval evidence |
| Approved | Release outflow | Period open; instruction complete | InTransit | Outflow journal; transit debit |
| InTransit | Confirm inflow | Destination credit confirmed | Completed | Inflow journal; FX journal; transit zero |
| InTransit | Fail | Inflow not confirmed by the cutoff | Failed | Outflow reversed or held; incident recorded |
| Completed | Reverse | Authority; both legs reversible | Reversed | Compensating journals |

#### CSB-SM-005 — PaymentExecution lifecycle

| State | Meaning |
|---|---|
| Created | Execution created from an accepted instruction. |
| Approved | Authorized for submission. |
| SentToBank | Sent to the bank channel. |
| Acknowledged | Bank acknowledged the batch. |
| Settled | All items settled. |
| PartiallySettled | Some items settled, some failed or returned. |
| Failed | No item settled. |
| Returned | One or more settled items returned after settlement. |
| Cancelled | Cancelled before submission. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Created | Approve | Approval matrix satisfied; SoD satisfied | Approved | Approval evidence |
| Approved | Submit | Bank channel available; value date valid | SentToBank | bank_batch_reference; submission evidence |
| SentToBank | Acknowledge | Bank accepts batch | Acknowledged | acknowledged_at |
| SentToBank | Reject | Bank rejects the batch before acknowledgement | Failed | failure reason; no item settled; peer advised |
| Acknowledged | Settle all | All items settled | Settled | settled_amount = total; event |
| Acknowledged | Settle part | At least one settled and one failed/returned | PartiallySettled | settlement advice per item |
| Acknowledged | Fail all | No item settled | Failed | failure reason |
| Settled or PartiallySettled | Return | Bank returns a settled item | Returned | return advice; transit journal; event |
| Created or Approved | Cancel | Not submitted | Cancelled | Instruction released |

#### CSB-SM-006 — Reconciliation lifecycle

| State | Meaning |
|---|---|
| NotStarted | Statement validated; reconciliation not opened. |
| InProgress | Matching and investigation in progress. |
| Prepared | Preparer asserts the reconciliation is complete. |
| Reviewed | Reviewer has examined the evidence. |
| SignedOff | Certified; statement and matches locked. |
| Reopened | Sign-off revoked with authority and reason. |
| Locked | Permanently locked after the period close or retention trigger. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| NotStarted | Start | No open reconciliation for account/period | InProgress | statement locked for edits |
| InProgress | Prepare | Difference zero; all lines classified; no unposted BCR/BDR | Prepared | prepared_by/at; totals frozen |
| Prepared | Review | Reviewer authorized; reviewer <> preparer | Reviewed | review evidence |
| Reviewed | Sign off | SoD; difference within tolerance | SignedOff | SignOff record; event; period-close gate satisfied |
| SignedOff | Reopen | Reopen authority; reason and evidence | Reopened | sign-off revoked; version incremented |
| Reopened | Re-prepare | Corrections complete | Prepared | new prepared_by/at |
| SignedOff | Lock | Period closed or lock policy met | Locked | immutable |

#### CSB-SM-007 — PettyCashVoucher lifecycle

| State | Meaning |
|---|---|
| Draft | Voucher captured; not approved. |
| Approved | Authorized for payment. |
| Paid | Cash handed to payee. |
| Posted | Expense journal accepted. |
| Rejected | Refused; no cash paid. |
| Reversed | Compensating voucher posted. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Approve | Receipt attached; within limit; approver authorized | Approved | Approval evidence |
| Approved | Pay | Custodian confirms cash paid | Paid | Cash on hand reduced |
| Paid | Post | Journal accepted | Posted | Expense recognized; journal_id |
| Draft | Reject | Invalid evidence or limit exceeded | Rejected | Reason recorded |
| Posted | Reverse | Authority; receipt not valid | Reversed | Compensating journal and voucher |

#### CSB-SM-008 — CashCount lifecycle

| State | Meaning |
|---|---|
| Draft | Count being entered; account movements frozen. |
| Submitted | Count and denominations submitted for approval. |
| Approved | Variance approved within authority. |
| Posted | Variance journal accepted; count complete. |
| Rejected | Count refused; recount required. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Denominations total; counted_by <> witnessed_by | Submitted | Movements remain frozen |
| Submitted | Approve | Variance within tolerance or higher approval present | Approved | Approval evidence |
| Approved | Post | Journal accepted, or zero variance | Posted | Variance journal; account unfrozen |
| Submitted | Reject | Evidence insufficient or recount required | Rejected | Recount linked; account unfrozen |

#### CSB-SM-009 — SuspenseItem lifecycle

| State | Meaning |
|---|---|
| Open | Money held without classification. |
| UnderInvestigation | Owner assigned; evidence being gathered. |
| Reclassified | Linked to a peer document or CSB purpose. |
| Refunded | Returned to the payer. |
| TransferredToUnclaimed | Moved to the unclaimed-receipts liability under jurisdiction rules. |
| WrittenOff | Removed with authority and evidence. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Open | Investigate | Owner assigned | UnderInvestigation | Investigation record |
| UnderInvestigation | Reclassify | Counterparty or purpose identified | Reclassified | Reclassification journal |
| UnderInvestigation | Refund | Payer verified | Refunded | Refund journal and payment |
| UnderInvestigation | Transfer to unclaimed | Jurisdiction period elapsed; approval | TransferredToUnclaimed | Liability journal |
| UnderInvestigation | Write off | Authority; evidence; amount within threshold | WrittenOff | Write-off journal |

### 2.5 Key Invariants

1. **Account integrity.** Every posted bank or cash movement references exactly one Active (or
   Suspended for historical) `BankAccount`, and the movement currency equals the account currency.
2. **Single GNL account.** One `BankAccount` maps to exactly one ledger account per ledger; a change
   is effective from a date and never rewrites posted history.
3. **Journal uniqueness.** One business event produces at most one CSB journal per ledger, identified
   by `source_event_id`.
4. **Balance evidence.** The ledger balance used in reconciliation is the sum of posted lines tagged
   to the account in account currency, not a manually maintained figure.
5. **Statement completeness.** For every validated statement,
   `opening_balance + total_credits − total_debits = closing_balance` to the currency minor unit.
6. **Statement continuity.** A validated statement's opening balance equals the prior non-superseded
   statement's closing balance for the same account, unless continuity enforcement is deliberately
   waived with a recorded reason.
7. **Match uniqueness.** A statement line belongs to at most one active match; a CSB or peer record
   belongs to at most one active match per account and period.
8. **Reconciliation identity.** `difference = adjusted_bank_balance − adjusted_book_balance` and both
   adjusted balances are derived by CALC-001, never entered directly.
9. **Sign-off quality.** A signed-off reconciliation has zero difference (within the configured
   tolerance), no unposted bank credit or debit, no unmatched statement line, and a reviewer who is
   not the preparer.
10. **Immutability.** Signed-off reconciliations, posted bank transactions, posted journals, and
    submitted cash counts are not edited; corrections are reversals, reclassifications, or a new
    reconciliation version.
11. **Return conservation.** `settled_amount + returned_amount <= execution total`; every settled
    or returned item is supported by a bank advice, and each returned item references exactly one
    original settlement. The remainder is unexecuted, failed, or cancelled.
12. **Petty-cash conservation.** For a funded float, `counted cash + approved unreimbursed vouchers
    + posted variance effect = imprest` at any time.
13. **Count integrity.** `counted_amount = SUM(denomination value × count)` and
    `variance = counted_amount − expected_balance`.
14. **Forecast single count.** A cash movement linked by `settlement_link` contributes to at most one
    forecast item; settled or internally transferred items are excluded.
15. **Suspense ownership.** Every suspense item has an owner, an age, and an expected resolution or a
    documented unclaimed-property path.
16. **Snapshot stability.** Payee name, beneficiary account, cheque number, statement balances, and
    rates used for a posting are retained as evidence and not rewritten by later master-data changes.
17. **Event idempotency.** Replaying an interface request or event never creates a second business
    effect; the original result is returned.

## 3. Functional Requirements

### 3.1 Bank and Cash Account Master

#### CSB-FR-001 — Create a bank

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer
- **Statement:** The module shall record a financial institution with legal name, country, SWIFT
  BIC or national clearing code, and status before any bank account can reference it.
- **Preconditions:** The actor holds bank-master maintenance authority.
- **Trigger:** Onboarding a new banking relationship.
- **Inputs:** Bank name, country, SWIFT BIC, national clearing code, status.
- **Outcome:** A `Bank` record exists with a unique identifier and status `Active` or `Inactive`.
- **Rules:** CSB-BR-002, CSB-BR-003
- **Acceptance criteria:**
  1. Given a valid country code and no duplicate institution, when a bank is created with an
     8-character SWIFT BIC, then the bank exists and is selectable for a new account.
  2. Given an existing bank with the same legal name and country, when a duplicate is created, then
     the module rejects it with CSB-E-002 and preserves the existing record.
  3. Given a SWIFT BIC of 9 or 10 characters, when the bank is saved, then the module rejects it
     with CSB-E-003 and states the 8-or-11-character rule.

#### CSB-FR-002 — Open a bank account

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer, Payment Approver
- **Statement:** The module shall open a bank account for one legal entity and one currency with a
  unique account identity, an approved GNL account mapping, at least one effective signatory, and an
  approved status change from `Draft` to `Active`.
- **Preconditions:** The bank is `Active`; the legal entity is `Active`; the currency is enabled.
- **Trigger:** Approval of a new bank account request.
- **Inputs:** Bank, legal entity, account name, masked number or IBAN, currency, account type, GNL
  account code and purpose, signatories and limits, overdraft facility, minimum balance, statement
  profile, opening date.
- **Outcome:** A `BankAccount` exists in `Active` status with a versioned master-data record and an
  approval `SignOff`.
- **Rules:** CSB-BR-001, CSB-BR-003, CSB-BR-004, CSB-BR-005
- **Interfaces:** EXT-CSB-GNL-01 (mapping validation and opening balance)
- **Acceptance criteria:**
  1. Given a valid IBAN, an active bank, and a mapped `BANK_MAIN` GNL account, when the account is
     approved, then it is `Active` and selectable for payments, receipts, and statements.
  2. Given the same IBAN for the same legal entity, when a second account is opened, then the
     module rejects it with CSB-E-002.
  3. Given no effective signatory, when approval is attempted, then the module rejects it with
     CSB-E-003 and leaves the account in `Draft`.

#### CSB-FR-003 — Open a cash or petty-cash account

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer, Petty Cash Custodian
- **Statement:** The module shall open a cash account or petty-cash account for one legal entity and
  one currency with a cash profile that states the custodian, location, imprest amount where
  applicable, replenishment threshold, voucher limit, count frequency, and permitted denominations.
- **Preconditions:** The legal entity is `Active`; the cash location is approved; the custodian is
  an active actor.
- **Trigger:** Establishing a cash office or a petty-cash float.
- **Inputs:** Account name, legal entity, currency, account type (`CASH` or `PETTY_CASH`), GNL account
  and purpose (`CASH_MAIN` or `PETTY_CASH`), cash profile, approver.
- **Outcome:** A `BankAccount` of type `CASH` or `PETTY_CASH` exists in `Active` status; for
  `PETTY_CASH`, one `PettyCashFloat` exists in `Active` status with the stated imprest.
- **Rules:** CSB-BR-001, CSB-BR-003, CSB-BR-023
- **Acceptance criteria:**
  1. Given an imprest of 3,000.00 USD and a custodian, when a petty-cash account is opened, then a
     float exists with `imprest_amount = 3,000.00 USD` and `current_book_balance = 0.00`.
  2. Given an imprest of zero for account type `PETTY_CASH`, when the account is saved, then the
     module rejects it with CSB-E-018.
  3. Given a second `Active` float for the same cash account, when another float is opened, then the
     module rejects it with CSB-E-019.

#### CSB-FR-004 — Change bank or cash account master data

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer, Payment Approver
- **Statement:** The module shall require approval and an effective date for every change to a bank
  or cash account's IBAN or masked number, GNL account, signatories, limits, statement profile, or
  cash profile, and shall retain the prior values as an immutable snapshot.
- **Preconditions:** The account exists; the change is not to an immutable field.
- **Trigger:** A bank notification, a signatory change, a GNL remapping, or a limit review.
- **Inputs:** Account, changed fields, effective date, reason for change, supporting evidence.
- **Outcome:** A new account version is effective from the stated date; prior postings and
  reconciliations retain the prior values.
- **Rules:** CSB-BR-003, CSB-BR-030
- **Acceptance criteria:**
  1. Given a signatory change effective 2027-01-01, when it is approved on 2026-12-15, then
     transactions before 2027-01-01 use the old signatory list and those from 2027-01-01 use the new
     list.
  2. Given a change to the account currency, when it is submitted, then the module rejects it with
     CSB-E-004 because currency is immutable.
  3. Given a GNL account change, when it is approved, then the new mapping applies only to postings
     dated on or after the effective date and no posted journal is rewritten.

#### CSB-FR-005 — Suspend or close an account

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer
- **Statement:** The module shall suspend an account to block new transactions while preserving
  statements and reconciliation, and shall close an account only when its book balance is zero, it
  has no unreconciled statement line, and it has no open payment execution.
- **Preconditions:** The account is `Active` or `Suspended`; closure evidence is available.
- **Trigger:** A bank relationship change, a fraud hold, a merger, or a closure instruction.
- **Inputs:** Account, action (`Suspend`, `Reactivate`, `Close`), reason, effective date, evidence.
- **Outcome:** The account status changes; a closure is permanent and the account remains readable.
- **Rules:** CSB-BR-001, CSB-BR-016
- **Acceptance criteria:**
  1. Given an account with an unreconciled statement line, when closure is attempted, then the
     module rejects it with CSB-E-001 and lists the open item.
  2. Given a zero-balance, fully reconciled account with no open execution, when closure is
     approved, then the account is `Closed` and cannot be selected for a new transaction.
  3. Given a suspended account, when a payment instruction names it, then the module rejects the
     instruction with CSB-E-001 while statement import remains available.

#### CSB-FR-006 — Record an account opening balance

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer, Reconciliation Reviewer
- **Statement:** The module shall record a bank or cash account opening balance exactly once as of
  its opening date, post it against the configured opening-balance purpose, and refuse a second
  opening balance for the same account.
- **Preconditions:** The account is `Active`; the opening date is in an open period; the bank
  confirmation or cash count evidence is attached.
- **Trigger:** Cutover or first-time account activation.
- **Inputs:** Account, opening date, amount, currency, evidence reference, approver.
- **Outcome:** A `BankTransaction` of type `DEPOSIT` or `WITHDRAWAL` with source `MANUAL` and a
  posted journal; the account's ledger balance equals the approved opening amount.
- **Rules:** CSB-BR-005, CSB-BR-032
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given an approved opening balance of 79,100.00 USD on 2026-11-01, when it is posted, then the
     bank account ledger balance is 79,100.00 USD and journal CSB-2026-000101 has equal debits and
     credits (T-01).
  2. Given an opening balance already posted, when a second one is submitted, then the module
     rejects it with CSB-E-013.
  3. Given an opening date in a closed period, when posting is attempted, then the module rejects it
     with CSB-E-024 and leaves the transaction unposted.

### 3.2 Bank Transactions

#### CSB-FR-007 — Record a deposit

- **Priority:** Must
- **Actors:** Cashier, Cash Manager / Treasurer
- **Statement:** The module shall record a CSB-owned deposit into a bank or cash account with date,
  amount, currency, counterparty, reference, and a configured counterparty purpose, and shall post
  it only after approval.
- **Preconditions:** The account is `Active`; the deposit date is in an open period; the counterparty
  purpose is configured for the legal entity.
- **Trigger:** Cash banked, a miscellaneous receipt, a refund, or an owner contribution that is not
  owned by a peer subledger.
- **Inputs:** Account, deposit date, value date, amount, currency, counterparty, reference, purpose,
  evidence.
- **Outcome:** An approved `BankTransaction` of type `DEPOSIT` and a posted journal (T-02).
- **Rules:** CSB-BR-001, CSB-BR-004, CSB-BR-005, CSB-BR-006
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given an approved deposit of 12,500.00 USD to a USD account, when posted, then the bank account
     is debited 12,500.00 USD and the configured income purpose is credited 12,500.00 USD.
  2. Given a deposit in EUR to a USD account, when saved, then the module rejects it with CSB-E-004.
  3. Given a deposit whose approval is missing, when posting is attempted, then the transaction
     remains `Approved` and no journal is emitted.

#### CSB-FR-008 — Record a withdrawal

- **Priority:** Must
- **Actors:** Cashier, Cash Manager / Treasurer
- **Statement:** The module shall record a CSB-owned withdrawal from a bank or cash account with
  payee, purpose, amount, value date, and evidence, and shall post it only after approval.
- **Preconditions:** The account is `Active`; available balance or approved overdraft covers the
  withdrawal or an override is recorded; the period is open.
- **Trigger:** A bank-initiated payment, a cash expense, or a transfer that is not a peer payment.
- **Inputs:** Account, withdrawal date, value date, amount, currency, payee, reference, purpose,
  evidence, override reference if applicable.
- **Outcome:** An approved `BankTransaction` of type `WITHDRAWAL` and a posted journal (T-03).
- **Rules:** CSB-BR-001, CSB-BR-004, CSB-BR-005, CSB-BR-021
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given an approved withdrawal of 8,000.00 USD for rent, when posted, then rent expense is
     debited 8,000.00 USD and the bank account is credited 8,000.00 USD.
  2. Given a withdrawal that exceeds available balance and no approved overdraft, when approved,
     then the module rejects it with CSB-E-015.
  3. Given a withdrawal in a closed period, when posted, then the module rejects it with CSB-E-024.

#### CSB-FR-009 — Record a bank charge

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant, Cash Manager / Treasurer
- **Statement:** The module shall record a bank charge from a statement line or manual evidence with
  charge type, amount, currency, and cost-center allocation, and shall post it to the bank-charges
  purpose with a credit to the bank account.
- **Preconditions:** The account is `Active`; the charge is not already posted; allocation percentages
  total 100.
- **Trigger:** A fee, transaction charge, card fee, return fee, or overdraft fee on a statement.
- **Inputs:** Account, charge date, type, amount, currency, statement line reference, allocation.
- **Outcome:** A `BankCharge` in `Allocated` status, a linked `BankTransaction` of type `BANK_CHARGE`, and a posted journal (T-10).
- **Rules:** CSB-BR-005, CSB-BR-018
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given an annual fee of 1,200.00 USD allocated 60% to CC-100 and 40% to CC-200, when posted,
     then 720.00 USD and 480.00 USD are debited to bank charges and 1,200.00 USD is credited to the
     bank account.
  2. Given allocations that total 99.50%, when saved, then the module rejects the charge with
     CSB-E-003.
  3. Given a statement line already used by a posted charge, when a second charge is created from
     it, then the module rejects it with CSB-E-013.

#### CSB-FR-010 — Record bank interest

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant
- **Statement:** The module shall record interest credited or debited by the bank with the rate
  evidence, period, amount, and currency, and shall post interest income to
  `BANK_INTEREST_INCOME` or interest expense to `BANK_INTEREST_EXPENSE` against the bank account.
  Where the bank has not advised an amount by period end, the module shall supply the interest basis
  to the ledger accrual process and shall not post an estimated bank credit or debit.
- **Preconditions:** The account is `Active`; the interest period is not already posted; the rate or
  bank advice is attached.
- **Trigger:** A periodic bank interest advice or statement line.
- **Inputs:** Account, period start and end, rate, base amount, interest amount, currency, evidence.
- **Outcome:** A `BankTransaction` of type `INTEREST_INCOME` or `INTEREST_EXPENSE` and a posted
  journal (T-11 for income, T-12 for expense).
- **Rules:** CSB-BR-005, CSB-BR-018
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given interest income of 38.50 USD for November, when posted, then the bank account is debited
     38.50 USD and interest income is credited 38.50 USD.
  2. Given an overdraft interest charge of 125.00 USD, when posted, then interest expense is debited
     125.00 USD and the bank account is credited 125.00 USD.
  3. Given the same account and interest period already posted, when a duplicate is submitted, then
     the module rejects it with CSB-E-013.
  4. Given a period end before the bank interest advice, when the interest basis is supplied to the
     accrual process, then no bank interest transaction is posted and the accrual is reversed when
     the actual advice is recorded.

#### CSB-FR-011 — Record a returned item

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant, Payment Operator
- **Statement:** The module shall record a returned payment or receipt against its original
  settlement, post the bank-side leg through `BANK_TRANSIT`, publish the return event, and leave the
  peer's liability or receivable reopening to the peer that owns it.
- **Preconditions:** The original execution or deposit exists and is settled; the return is within
  the bank's permitted return window; the amount does not exceed the original settled amount.
- **Trigger:** A bank return advice, a bounced cheque, a rejected credit transfer, or a card
  chargeback.
- **Inputs:** Original settlement reference, return date, amount, currency, reason code, bank
  reference.
- **Outcome:** A return `BankTransaction` and posted journal (T-13 for a returned payment, T-14 for a returned receipt); `evt.csb.payment.returned` or `evt.csb.receipt.settled` with status `RETURNED`;
  the peer reopens its item.
- **Rules:** CSB-BR-022
- **Interfaces:** EXT-CSB-GNL-01, EXT-CSB-ACP-01, EXT-CSB-ACR-01, EXT-CSB-PDC-01
- **Acceptance criteria:**
  1. Given a settled supplier payment of 2,500.00 USD returned in full, when recorded, then the bank
     account is debited 2,500.00 USD, transit is credited 2,500.00 USD, and ACP is advised to reopen
     the supplier item.
  2. Given a returned amount of 2,700.00 USD against a 2,500.00 USD settlement, when recorded, then
     the module rejects it with CSB-E-017.
  3. Given a return with no original settlement reference, when recorded, then the module creates a
     `SuspenseItem` and posts the bank leg to `BANK_UNRECONCILED` instead of transit.

#### CSB-FR-012 — Maintain standing orders and direct debits

- **Priority:** Should
- **Actors:** Cash Manager / Treasurer, Payment Approver
- **Statement:** The module shall maintain a standing order or direct debit with payer account,
  payee, amount or amount rule, frequency, start and end dates, counterparty purpose, and limit, and
  shall generate the due bank transaction on each scheduled date.
- **Preconditions:** The account is `Active`; the counterparty purpose is configured; the mandate or
  standing-order instruction is attached.
- **Trigger:** A new recurring commitment or a scheduled due date.
- **Inputs:** Account, payee, amount, currency, frequency, schedule, purpose, limit, start and end
  dates, mandate reference.
- **Outcome:** A schedule exists; each due occurrence creates a `BankTransaction` with source
  `STANDING_ORDER` or `DIRECT_DEBIT` for approval and posting.
- **Rules:** CSB-BR-005, CSB-BR-021
- **Acceptance criteria:**
  1. Given a monthly rent standing order of 8,000.00 USD on the first day, when 2026-12-01 is
     reached, then one draft transaction for 8,000.00 USD is created and the next due date is
     2027-01-01.
  2. Given an amount above the standing-order limit, when the due transaction is generated, then the
     module holds it for approval and raises CSB-E-015.
  3. Given a stopped schedule, when the next due date is reached, then no transaction is generated
     and the stop is recorded with actor, time, and reason.

#### CSB-FR-013 — Reverse a posted bank transaction

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer
- **Statement:** The module shall reverse a posted bank transaction only by creating a compensating
  transaction and journal that reference the original, with a reason and an authorized actor, and
  shall never edit or delete the original.
- **Preconditions:** The original is `Posted` or `Reconciled`; the reversal date is in an open period;
  the actor has reversal authority and is not the original approver where segregation is required.
- **Trigger:** A wrong amount, wrong account, duplicate entry, or returned internal transfer.
- **Inputs:** Original transaction, reversal date, reason, evidence.
- **Outcome:** A reversal `BankTransaction` in `Posted` status, a reversal journal referencing the
  original, and the original marked `Reversed`.
- **Rules:** CSB-BR-007, CSB-BR-016
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given a posted charge of 1,200.00 USD that should have been 1,000.00 USD, when the full charge
     is reversed and a corrected 1,000.00 USD charge is posted, then the net bank effect is a
     1,000.00 USD credit and both journals are balanced.
  2. Given a reconciled transaction in a signed-off reconciliation, when reversal is attempted,
     then the module rejects it with CSB-E-012 until the reconciliation is reopened.
  3. Given the same actor who approved the original, when reversal approval is attempted without a
     second approver, then the module rejects it with CSB-E-011.

### 3.3 Transfers and Intercompany Funding

#### CSB-FR-014 — Transfer between accounts in the same currency

- **Priority:** Must
- **Actors:** Cashier, Cash Manager / Treasurer
- **Statement:** The module shall transfer an amount between two accounts in the same currency by
  debiting the source account, crediting the destination account through `BANK_TRANSIT`, and
  confirming completion only when both legs are posted.
- **Preconditions:** Both accounts are `Active`; currencies are equal; the source has sufficient
  available balance or approved overdraft; the transfer is approved.
- **Trigger:** Funding a disbursement account, banking cash, or moving a float.
- **Inputs:** Source account, destination account, amount, currency, value date, reference, reason.
- **Outcome:** A `Transfer` in `Completed` status with two posted journals and zero transit balance.
- **Rules:** CSB-BR-005, CSB-BR-021
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given a 5,000.00 USD transfer from account A to account B, when completed, then A is credited
     5,000.00 USD, B is debited 5,000.00 USD, and `BANK_TRANSIT` is zero.
  2. Given a destination account in EUR, when a same-currency transfer is requested, then the module
     requires the cross-currency path and rejects the instruction with CSB-E-004.
  3. Given an unapproved transfer, when release is attempted, then no journal is posted and the
     transfer remains `Draft`.

#### CSB-FR-015 — Transfer between accounts in different currencies

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer
- **Statement:** The module shall execute a cross-currency transfer using the bank's conversion
  rate for the destination amount and the approved spot rate for functional-currency valuation, and
  shall recognize the difference as a realized FX gain or loss through `BANK_TRANSIT`.
- **Preconditions:** Both accounts are `Active`; the rate service or an approved manual rate is
  available; the source has sufficient available balance; the transfer is approved.
- **Trigger:** Funding a foreign-currency account or paying a foreign-currency obligation from a
  domestic account.
- **Inputs:** Source account, destination account, source amount, bank conversion rate, spot rate,
  value date, reason.
- **Outcome:** A `Transfer` in `Completed` status with outflow, inflow, and FX journals; transit is
  zero; `fx_result` is recorded.
- **Rules:** CSB-BR-005, CSB-BR-031
- **Interfaces:** EXT-CSB-GNL-01, EXT-CSB-MCR-01
- **Acceptance criteria:**
  1. Given 10,000.00 USD converted at 1 USD = 0.91 EUR and a spot rate of 1 EUR = 1.095 USD, when
     completed, then the destination receives 9,100.00 EUR, the inflow is valued at 9,964.50 USD,
     and a realized loss of 35.50 USD is posted (CALC-006).
  2. Given no published spot rate and no approved manual rate, when the transfer is submitted, then
     the module rejects it with CSB-E-023.
  3. Given the same transfer replayed with the same source reference, when completion is requested
     again, then the module returns the original transfer and posts no second journal.

#### CSB-FR-016 — Record intercompany funding

- **Priority:** Should
- **Actors:** Cash Manager / Treasurer, Payment Approver
- **Statement:** The module shall record intercompany funding between two legal entities as a
  principal transfer, posting an intercompany receivable in the payer's ledger and an intercompany
  payable in the receiver's ledger, linked by one funding group identifier.
- **Preconditions:** Both legal entities are `Active`; both bank accounts are `Active`; the funding
  agreement and approver are recorded; each ledger has its own period open.
- **Trigger:** Short-term liquidity support, a loan drawdown between group entities, or a treasury
  sweep.
- **Inputs:** Payer legal entity and account, receiver legal entity and account, principal, currency,
  value date, interest terms reference, funding group reference.
- **Outcome:** Two linked posted journals, one per ledger, and a `Transfer` in `Completed` status.
- **Rules:** CSB-BR-005, CSB-BR-021
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given a 250,000.00 USD funding from LE-100 to LE-200, when completed, then LE-100 debits
     intercompany receivable 250,000.00 USD and credits bank 250,000.00 USD, and LE-200 debits bank
     250,000.00 USD and credits intercompany payable 250,000.00 USD.
  2. Given only one ledger accepts the posting, when completion is attempted, then the transfer
     remains `InTransit`, the accepted leg is retained, and an incident is raised.
  3. Given a cross-currency intercompany transfer, when completed, then each entity values its leg at
     its own spot rate and the funding group retains both rate references.

### 3.4 Payment Execution

#### CSB-FR-017 — Accept a payment instruction

- **Priority:** Must
- **Actors:** Payment Operator, Accounts Payable Specialist, Payroll Specialist, Post-Dated Cheque Administrator
- **Statement:** The module shall accept a payment instruction from a peer module only when its
  idempotency key is new, its account is active, its currency matches the account, its items sum to
  its total, and its value date is acceptable, and shall create one `PaymentInstruction` and one
  `PaymentExecution` in `Created` status.
- **Preconditions:** The peer supplies a complete instruction with an approval reference where the
  peer's policy requires it.
- **Trigger:** Receipt of `EXT-ACP-CSB-01`, `EXT-PYR-CSB-01`, or `EXT-PDC-CSB-01`.
- **Inputs:** Instruction identifier, source module, legal entity, bank account, payment method,
  value date, currency, items, total, approval reference, idempotency key.
- **Outcome:** An accepted instruction and a `PaymentExecution` in `Created` status; a replay returns
  the original execution.
- **Rules:** CSB-BR-001, CSB-BR-004, CSB-BR-005, CSB-BR-019
- **Interfaces:** EXT-ACP-CSB-01, EXT-PYR-CSB-01, EXT-PDC-CSB-01
- **Acceptance criteria:**
  1. Given a new ACP instruction for 12,800.00 USD with three items summing to 12,800.00 USD, when
     accepted, then one execution exists in `Created` status with three items.
  2. Given the same idempotency key replayed, when accepted, then the module returns the original
     execution identifier and creates nothing.
  3. Given items summing to 12,750.00 USD against a stated total of 12,800.00 USD, when accepted,
     then the module rejects the instruction with CSB-E-014.

#### CSB-FR-018 — Validate and approve a payment batch

- **Priority:** Must
- **Actors:** Payment Approver, Cash Manager / Treasurer
- **Statement:** The module shall validate a payment execution against account state, currency,
  available balance, beneficiary data completeness, and the approval matrix, and shall not release
  it until the required approvers, who are not the submitting actor, have approved.
- **Preconditions:** The execution is `Created`; the instruction is `Validated`.
- **Trigger:** Submission of a payment batch for approval.
- **Inputs:** Execution, approval decisions, override reference where policy permits.
- **Outcome:** The execution is `Approved` with `SignOff` evidence or remains `Created` with a
  rejection reason.
- **Rules:** CSB-BR-016, CSB-BR-020, CSB-BR-021
- **Interfaces:** EXT-CSB-GNL-01 (no posting at this step)
- **Acceptance criteria:**
  1. Given a batch of 12,800.00 USD below the dual-control threshold with one authorized approver,
     when approved, then the execution is `Approved` and ready for submission.
  2. Given a batch of 75,000.00 USD above the dual-control threshold with only one approval, when
     release is attempted, then the module rejects it with CSB-E-016.
  3. Given available balance of 10,000.00 USD and an approved batch of 12,800.00 USD with no
     overdraft, when release is attempted, then the module rejects it with CSB-E-015.

#### CSB-FR-019 — Submit a payment batch to the bank

- **Priority:** Must
- **Actors:** Payment Operator
- **Statement:** The module shall submit an approved payment execution to the bank channel as one
  batch, record the bank batch reference and submission evidence, and prevent a second submission of
  the same execution.
- **Preconditions:** The execution is `Approved`; the value date is not earlier than the bank's
  cut-off for the selected channel; the bank channel or manual file path is available.
- **Trigger:** Release of an approved execution.
- **Inputs:** Execution, channel, submission timestamp, bank batch reference, file or message
  evidence.
- **Outcome:** The execution is `SentToBank`, then `Acknowledged` when the bank accepts it.
- **Rules:** CSB-BR-020
- **Interfaces:** EXT-CSB-BANKFEED-02
- **Acceptance criteria:**
  1. Given an approved execution, when submitted and acknowledged with batch reference
     `BNK-2026-8841`, then the execution is `Acknowledged` with the reference and submission actor.
  2. Given a second submission request for the same execution, when attempted, then the module
     rejects it with CSB-E-013 and preserves the first bank reference.
  3. Given a bank rejection of the whole batch before acknowledgement, when recorded, then the
     execution becomes `Failed`, no payment is treated as settled, and the instruction returns to
     `Validated` for correction.

#### CSB-FR-020 — Confirm payment settlement

- **Priority:** Must
- **Actors:** Payment Operator, Bank Reconciliation Accountant
- **Statement:** The module shall confirm settlement of each payment item from a bank settlement
  advice or a matched statement line, record settled amount, value date, and bank reference, and
  publish the settlement event without changing the peer's liability or posting the peer's principal
  journal.
- **Preconditions:** The execution is `SentToBank` or `Acknowledged`; the settlement evidence is
  available.
- **Trigger:** Bank settlement advice, statement line, or manual bank confirmation.
- **Inputs:** Execution, settled items, amounts, value date, bank references, fees.
- **Outcome:** Items become `Settled`; execution becomes `Settled` or `PartiallySettled`;
  `evt.csb.payment.settled` is published; the peer receives `EXT-CSB-ACP-01`, `EXT-CSB-PYR-01`, or
  `EXT-CSB-PDC-01`.
- **Rules:** CSB-BR-020, CSB-BR-022
- **Interfaces:** EXT-CSB-ACP-01, EXT-CSB-PYR-01, EXT-CSB-PDC-01
- **Acceptance criteria:**
  1. Given a 12,800.00 USD batch with all three items confirmed, when settlement is recorded, then
     the execution is `Settled`, settled amount is 12,800.00 USD, and ACP receives one settlement
     advice with three item references.
  2. Given one item of 1,250.00 USD returned and two items totalling 11,550.00 USD settled, when
     recorded, then the execution is `PartiallySettled`, settled amount is 11,550.00 USD, and the
     returned item is linked to its return record.
  3. Given a settlement amount above the execution total, when recorded, then the module rejects it
     with CSB-E-017.

#### CSB-FR-021 — Handle rejection, return, stop, or recall

- **Priority:** Must
- **Actors:** Payment Operator, Cash Manager / Treasurer
- **Statement:** The module shall handle a bank rejection before settlement, a return after
  settlement, and a stop or recall request, recording the outcome, reversing the bank-side effect
  through `BANK_TRANSIT` where money has moved, and advising the peer that owns the liability.
- **Preconditions:** The execution or item is in a state that permits the requested action; a return
  is within the bank's return window; a stop request is made before the bank's cut-off.
- **Trigger:** Bank rejection, return advice, stop confirmation, recall request, or a fraud incident.
- **Inputs:** Execution or item, action, reason code, effective date, bank reference, evidence.
- **Outcome:** Updated execution or item status, a return transaction and journal where applicable,
  an advice to the peer, and an audit record.
- **Rules:** CSB-BR-022, CSB-BR-016
- **Interfaces:** EXT-CSB-ACP-01, EXT-CSB-ACR-01, EXT-CSB-PYR-01, EXT-CSB-PDC-01, EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given a payment of 2,500.00 USD returned after settlement, when the return is recorded, then
     the bank account is debited 2,500.00 USD, transit is credited 2,500.00 USD, ACP is advised, and
     `evt.csb.payment.returned` is published.
  2. Given a stop request accepted by the bank before settlement, when confirmed, then the item is
     `Cancelled`, no bank movement is posted, and the peer is advised to release its payment.
  3. Given a recall request for an item already settled, when the bank cannot recall it, then the
     module records the refusal and leaves the item `Settled` with the refusal evidence.

#### CSB-FR-022 — Confirm a payment manually

- **Priority:** Must
- **Actors:** Cashier, Cash Manager / Treasurer
- **Statement:** The module shall record a manual payment confirmation when no peer payment
  instruction exists, posting the bank-side movement to `BANK_UNRECONCILED` and requiring later
  classification, without treating the payment as a settled invoice.
- **Preconditions:** The account is `Active`; the payment is supported by a bank advice, cheque, or
  cash voucher; a second actor reviews the confirmation above the configured threshold.
- **Trigger:** Standalone operation, a manual bank payment, or a peer module that is not available.
- **Inputs:** Account, payment date, amount, currency, payee, reference, evidence, reviewer.
- **Outcome:** A `BankTransaction` of type `WITHDRAWAL` in `Posted` status, a journal to
  `BANK_UNRECONCILED` (T-27), and a `SuspenseItem` in `Open` status for classification.
- **Rules:** CSB-BR-006, CSB-BR-016
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given a manual payment of 4,000.00 USD with bank evidence, when confirmed and posted, then the
     bank account is credited 4,000.00 USD, `BANK_UNRECONCILED` is debited 4,000.00 USD, and one
     suspense item is open.
  2. Given the same actor confirms and reviews the manual payment above threshold, when approval is
     attempted, then the module rejects it with CSB-E-011.
  3. Given a manual confirmation later matched to a supplier payment instruction, when reclassified,
     then the suspense item is closed and the peer's settlement is linked without a second bank
     posting.

### 3.5 Receipt and Deposit Processing

#### CSB-FR-023 — Record a receipt or deposit batch

- **Priority:** Must
- **Actors:** Cashier, Accounts Receivable Specialist, Post-Dated Cheque Administrator
- **Statement:** The module shall record a receipt or deposit batch with method, deposit date, value
  date, account, currency, items, and total, and shall post a principal journal only when CSB is the
  economic owner of the receipt.
- **Preconditions:** The account is `Active`; the deposit items sum to the total; the method is
  permitted for the account; card settlements carry the merchant fee.
- **Trigger:** `EXT-ACR-CSB-01`, `EXT-PDC-CSB-01`, cash banked, or a manual deposit.
- **Inputs:** Batch reference, account, deposit date, value date, currency, method, items, total,
  merchant fee for card.
- **Outcome:** A `ReceiptDeposit` in `Recorded` status. For a peer-owned batch, no CSB principal
  journal is posted; the peer posts `Dr BANK_MAIN / Cr AR_TRADE` or its cheque clearing entry and CSB
  holds the bank confirmation. For a CSB-owned batch, T-02 is posted.
- **Rules:** CSB-BR-004, CSB-BR-006
- **Interfaces:** EXT-ACR-CSB-01, EXT-PDC-CSB-01, EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given an ACR deposit batch of 5,200.00 USD with two receipts of 3,700.00 USD and 1,500.00 USD,
     when recorded, then one deposit exists with two items and no duplicate CSB principal journal.
  2. Given a card deposit of 10,000.00 USD with a 150.00 USD merchant fee, when cleared, then the
     bank credit is 9,850.00 USD and the fee is posted to `BANK_CHARGES`.
  3. Given items summing to 5,100.00 USD against a stated total of 5,200.00 USD, when recorded, then
     the module rejects the batch with CSB-E-014.

#### CSB-FR-024 — Confirm receipt clearing

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant
- **Statement:** The module shall confirm clearing of a receipt or deposit batch from a bank credit
  or statement match, record the cleared and returned amounts, publish the clearing event, and advise
  the peer that owns the receivable.
- **Preconditions:** The deposit is `Deposited` or `Recorded`; the bank credit or return advice is
  available.
- **Trigger:** Bank credit advice or a matched statement line.
- **Inputs:** Deposit, cleared items, returned items, value date, bank reference, charges.
- **Outcome:** The deposit is `Cleared` or `PartiallyCleared`; `evt.csb.receipt.settled` is published;
  `EXT-CSB-ACR-01` or `EXT-CSB-PDC-01` is sent; returned items follow CSB-FR-011.
- **Rules:** CSB-BR-022
- **Interfaces:** EXT-CSB-ACR-01, EXT-CSB-PDC-01
- **Acceptance criteria:**
  1. Given a 5,200.00 USD deposit fully credited, when cleared, then the deposit is `Cleared` with
     cleared amount 5,200.00 USD and ACR receives one advice.
  2. Given one cheque of 1,500.00 USD returned and 3,700.00 USD cleared, when recorded, then the
     deposit is `PartiallyCleared`, cleared amount is 3,700.00 USD, and the return is linked.
  3. Given a clearing amount above the deposit total, when recorded, then the module rejects it with
     CSB-E-017.

#### CSB-FR-025 — Record an unidentified receipt

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant, Cash Manager / Treasurer
- **Statement:** The module shall place an unmatched receipt into `BANK_UNRECONCILED` as a
  `SuspenseItem` with an owner and an age, and shall not recognize it as revenue or as a settled
  receivable until it is identified.
- **Preconditions:** The receipt is a bank credit with no matching peer or CSB record after the
  configured investigation window; the account is active.
- **Trigger:** An unmatched statement credit, a receipt with unknown payer, or a return without
  original settlement.
- **Inputs:** Statement line or bank transaction, amount, value date, reference, narrative, owner.
- **Outcome:** A posted transaction (T-16) and a `SuspenseItem` in `Open` status.
- **Rules:** CSB-BR-006, CSB-BR-027
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given a 7,400.00 USD credit with no reference, when classified as unidentified, then the bank
     account is debited 7,400.00 USD, `BANK_UNRECONCILED` is credited 7,400.00 USD, and a suspense
     item is open with an owner.
  2. Given the payer is later identified as a customer, when reclassified, then the suspense item
     closes and the peer receipt is linked through `BANK_TRANSIT` without a second bank posting.
  3. Given an unidentified receipt with no owner after the configured window, when reviewed, then
     the module escalates it with CSB-E-022 and prevents reconciliation sign-off.

### 3.6 Bank Statement Management

Statements are accepted in the public content families below. CSB maps each family to the same local
business fields; the technical encoding, transport, and parser are out of scope. The business content
CSB requires is the header account, statement number and period, opening balance, closing balance,
currency, and a complete line set with value date, booking date, direction, amount, references,
counterparty, transaction code, and narrative.

| Family | Header business content | Line business content | Balance evidence |
|---|---|---|---|
| MT940 | Statement reference, account identification, statement number and sequence, period, opening balance, closing balance, available balance. | Value date, entry date, debit/credit mark, amount, transaction type, bank reference, narrative to account owner. | Opening and closing balances are mandatory; an available balance is corroborative. |
| BAI2 | File, group, and account identifiers; statement date; opening and closing balances; trailer totals. | Bank reference, amount, funds type, customer reference, text, and detail totals. | Ledger and available balances where supplied; trailer totals must agree with details. |
| CAMT.053 | Statement identification and creation date, account (IBAN or other identifier), from and to dates, opening, closing, and available balances. | Credit/debit indicator, booking and value dates, amount and currency, bank transaction code (domain/family/subfamily), account-servicer and end-to-end references, counterparty, remittance information, reversal indicator, return reason. | Opening, closing, and available balances; a balance after each entry is corroborative. |
| CSV | Configured columns for account, statement number, period start and end, opening and closing balances, currency. | Configured columns for value date, booking date, direction, amount, currency, reference, counterparty, transaction code, cheque number, narrative. | Opening and closing balances are mandatory; line count and totals must agree. |

A family that does not supply a required business field is accepted only when the missing field does
not prevent validation from proving completeness; otherwise the statement is completed manually and
independently reviewed. A bank transaction code that is not mapped is flagged as `UNKNOWN` and must be
classified before reconciliation preparation.

#### CSB-FR-026 — Import a bank statement

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant, Bank Statement Interface
- **Statement:** The module shall import a complete bank statement from a bank feed or statement
  file with account, statement number, period, opening and closing balances, currency, and lines,
  and shall retain the source evidence and a content fingerprint.
- **Preconditions:** The bank account is `Active`; the statement belongs to that account; the source
  is configured for the account.
- **Trigger:** A feed delivery, a statement file, or a scheduled statement pull.
- **Inputs:** Source, account identifier, statement number, period, opening and closing balances,
  currency, lines with value date, booking date, direction, amount, references, transaction code,
  narrative, and balance after where supplied.
- **Outcome:** A `BankStatement` in `Imported` status with all lines and a fingerprint; validation
  follows CSB-FR-028.
- **Rules:** CSB-BR-008, CSB-BR-009, CSB-BR-010
- **Interfaces:** EXT-CSB-BANKFEED-01
- **Acceptance criteria:**
  1. Given a statement for account BA-USD-001 with 14 lines, opening 79,100.00 USD and closing
     83,457.15 USD, when imported, then the header and lines are stored and the statement is
     `Imported`.
  2. Given a statement whose account identifier does not belong to the configured account, when
     imported, then the module rejects it with CSB-E-005.
  3. Given a statement with a line currency different from the account currency, when imported, then
     the module rejects it with CSB-E-004.

#### CSB-FR-027 — Enter a bank statement manually

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant, Reconciliation Reviewer
- **Statement:** The module shall allow a complete bank statement to be entered manually when no
  feed or file is available, applying the same validation as an imported statement and requiring an
  independent review before the statement can be signed off.
- **Preconditions:** The account has no validated statement for the same period; the source document
  is available.
- **Trigger:** No bank feed, a failed file, or a small-volume account.
- **Inputs:** Header and lines as in CSB-FR-026, plus entry evidence and reviewer.
- **Outcome:** A `BankStatement` with source `MANUAL`, status `Imported`, and a review requirement
  recorded on the reconciliation.
- **Rules:** CSB-BR-008, CSB-BR-009, CSB-BR-010
- **Acceptance criteria:**
  1. Given a manually entered statement whose opening plus credits minus debits equals its closing
     balance, when validated and reviewed, then it is usable for reconciliation.
  2. Given a manual statement with no independent review, when sign-off is attempted, then the
     module rejects it with CSB-E-011.
  3. Given a manual statement that duplicates an existing statement period and balance, when saved,
     then the module rejects it with CSB-E-005.

#### CSB-FR-028 — Validate a bank statement

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant
- **Statement:** The module shall validate a statement's currency, period, opening-balance
  continuity, line total, line dates, and transaction-code mapping before any line can be matched.
- **Preconditions:** The statement is `Imported`.
- **Trigger:** Import completion or manual statement submission.
- **Inputs:** Statement header and lines, prior statement, configured code map.
- **Outcome:** The statement is `Validated` with totals and mapped transaction types, or `Rejected`
  with the failing rule.
- **Rules:** CSB-BR-008, CSB-BR-009, CSB-BR-010
- **Acceptance criteria:**
  1. Given opening 79,100.00 USD, credits 26,300.00 USD, debits 21,942.85 USD, and closing
     83,457.15 USD, when validated, then the statement is `Validated` and the line count and totals
     agree.
  2. Given a closing balance of 83,457.16 USD against the computed 83,457.15 USD, when validated,
     then the module rejects it with CSB-E-007.
  3. Given an opening balance that differs from the prior statement's closing balance, when
     validated, then the module rejects it with CSB-E-006 unless continuity is deliberately waived
     with an approved reason.

#### CSB-FR-029 — Detect duplicate and superseding statements

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant
- **Statement:** The module shall reject an exact duplicate statement and shall treat a statement for
  the same account and period with different content as a superseding version that links to the
  prior statement, carries forward matches by line fingerprint, and requires an authorized reopen
  where the prior statement was reconciled or signed off.
- **Preconditions:** The statement has been imported or entered; the prior statement history is
  available.
- **Trigger:** A repeated feed delivery, a corrected bank statement, or a manual re-entry.
- **Inputs:** New statement, fingerprint, prior statement, match fingerprints.
- **Outcome:** Exact duplicate rejected; superseding statement linked with prior marked `Superseded`;
  prior matches re-established or flagged for review.
- **Rules:** CSB-BR-008, CSB-BR-010
- **Acceptance criteria:**
  1. Given the same account, period, balances, and line content as an existing statement, when
     imported again, then the module rejects it with CSB-E-005 and leaves the existing statement
     unchanged.
  2. Given the same account and period with a corrected line, when imported, then a new version is
     created, the prior statement is `Superseded`, and the correction is visible in the audit trail.
  3. Given a signed-off prior statement, when a superseding statement is imported, then the
     reconciliation must be reopened with CSB-E-012 before the new statement can be reconciled.

### 3.7 Bank Reconciliation

#### CSB-FR-030 — Start a reconciliation

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant
- **Statement:** The module shall start a reconciliation for one validated statement by snapshotting
  the statement closing balance and the account-currency ledger balance at the period end, locking
  the statement lines against edit, and carrying forward every open item from the prior
  reconciliation exactly once.
- **Preconditions:** The statement is `Validated`; no other reconciliation for the same account and
  period is open; the prior reconciliation for the account is signed off or has no open items that
  would duplicate.
- **Trigger:** A validated statement ready for reconciliation.
- **Inputs:** Account, statement, period, preparer.
- **Outcome:** A `Reconciliation` in `InProgress` status with statement balance, ledger balance, and
  carried-forward items; statement status `Reconciling`.
- **Rules:** CSB-BR-010, CSB-BR-013
- **Interfaces:** EXT-CSB-GNL-02
- **Acceptance criteria:**
  1. Given statement closing 83,457.15 USD and ledger balance 84,215.40 USD, when reconciliation
     starts, then the reconciliation shows both balances and a difference before adjustments.
  2. Given a statement that is not `Validated`, when start is attempted, then the module rejects it
     with CSB-E-008.
  3. Given a prior open item of 7,800.00 USD, when the next reconciliation starts, then exactly one
     carried-forward item for 7,800.00 USD exists in the new reconciliation.

#### CSB-FR-031 — Auto-match statement lines

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant
- **Statement:** The module shall evaluate each unmatched statement line against eligible CSB and
  peer records using the active matching rules, automatically confirm matches at or above the
  configured score, present matches between the suggestion and confirmation thresholds for manual
  decision, and leave the remainder unmatched.
- **Preconditions:** The reconciliation is `InProgress`; matching rules are active for the account;
  candidate records are posted or settled.
- **Trigger:** Start of reconciliation, a new statement line, or an explicit auto-match run.
- **Inputs:** Statement lines, candidate records, rules, thresholds, account currency.
- **Outcome:** Matched lines, suggested matches, and unmatched lines with scores and reasons.
- **Rules:** CSB-BR-011, CSB-BR-033
- **Interfaces:** None; peer records are read from snapshots and settlement advice.
- **Acceptance criteria:**
  1. Given a debit of 1,250.00 USD with cheque number 1041 and an exact payment record for the same
     amount, cheque, and within the date window, when auto-matched, then the line scores 100 and is
     `Matched` (CALC-008).
  2. Given a candidate scoring 65 and a confirmation threshold of 90, when auto-match runs, then the
     line becomes `Suggested` and no match is confirmed.
  3. Given two candidates scoring 92 and 91 for one line, when auto-match runs, then the module
     does not auto-confirm and raises CSB-E-025.

#### CSB-FR-032 — Match groups

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant
- **Statement:** The module shall match one statement line to several records (one-to-many),
  several statement lines to one record (many-to-one), and several statement lines to several
  records (many-to-many) when the grouped amounts agree within tolerance, the records share the
  rule's grouping attributes, and the group size is within the configured maximum. A net group of
  inflows and outflows is permitted only for a card settlement reported net of merchant fee.
- **Preconditions:** The reconciliation is `InProgress`; the rule permits the match type; all
  candidates are unmatched and in the same account and currency.
- **Trigger:** Auto-match or a manual group-match request.
- **Inputs:** Statement lines, candidate records, grouping attributes, amount tolerance, maximum
  group size.
- **Outcome:** A group match with a deterministic identifier, group total, member references, and
  score; all members marked matched.
- **Rules:** CSB-BR-012
- **Acceptance criteria:**
  1. Given one credit of 5,200.00 USD and two receipts of 3,700.00 USD and 1,500.00 USD within the
     date window, when group matching runs, then the three are matched as one group of 5,200.00 USD.
  2. Given one payment of 10,000.00 USD split by the bank into debits of 6,000.00 USD and
     4,000.00 USD, when many-to-one matching runs, then the two statement lines are matched to the
     one payment.
  3. Given a group whose members sum to 5,199.50 USD against a statement line of 5,200.00 USD with
     a zero tolerance, when group matching runs, then no group is created and the line remains
     unmatched.
  4. Given a card settlement credit of 9,850.00 USD and a gross receipt of 10,000.00 USD plus a
     150.00 USD merchant fee, when net-group matching runs, then the three are matched as one net
     group of 9,850.00 USD.

#### CSB-FR-033 — Match and unmatch manually

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant
- **Statement:** The module shall allow an authorized actor to match selected statement lines to
  selected CSB or peer records, or to unmatch an existing match before sign-off, validating account,
  currency, direction, total, and double-match constraints and recording the actor, time, and
  reason.
- **Preconditions:** The reconciliation is `InProgress` or `Prepared`; the actor has match
  authority; the selected items are not locked by another match.
- **Trigger:** A manual match decision or a correction of an incorrect match.
- **Inputs:** Statement lines, records, match type, reason for unmatch, actor.
- **Outcome:** A confirmed or released match with audit evidence; totals and difference recalculated.
- **Rules:** CSB-BR-011, CSB-BR-012
- **Acceptance criteria:**
  1. Given an unmatched line and one eligible record of the same amount and direction, when matched
     manually, then both are linked and the difference is recalculated immediately.
  2. Given a line already in a confirmed match, when it is selected for a second match, then the
     module rejects it with CSB-E-025.
  3. Given a match released after the reconciliation was prepared, when unmatch is confirmed, then
     the reconciliation returns to `InProgress` and the reviewer evidence is cleared.

#### CSB-FR-034 — Create a missing entry from a statement line

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant, Cash Manager / Treasurer
- **Statement:** The module shall create a missing CSB entry from an unmatched statement line when
  the line represents a CSB-owned movement, selecting the transaction type and configured
  counterparty purpose, posting the journal, and matching the new record to the line in one
  controlled action.
- **Preconditions:** The line is unmatched and not excluded; the transaction type is permitted for
  the account; the posting period is open; the actor has posting authority.
- **Trigger:** A bank charge, interest, direct debit, standing order, or other CSB-owned movement
  that was not recorded before the statement.
- **Inputs:** Statement line, transaction type, counterparty purpose, dimensions, posting date,
  approval.
- **Outcome:** A posted `BankTransaction` linked to the line; the line becomes `PostedAsNew`; the
  reconciliation difference is recalculated.
- **Rules:** CSB-BR-005, CSB-BR-018
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given an unrecorded fee of 12.00 USD, when a charge is created and posted, then bank charges are
     debited 12.00 USD, the bank account is credited 12.00 USD, and the line is matched.
  2. Given an unrecorded interest credit of 38.50 USD, when interest income is created and posted,
     then the bank account is debited 38.50 USD and interest income is credited 38.50 USD.
  3. Given a line that represents a supplier payment owned by ACP, when missing-entry creation is
     attempted, then the module rejects it with CSB-E-014 and requests a peer settlement link instead
     of posting a CSB principal journal.

#### CSB-FR-035 — Reconcile outstanding items

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant
- **Statement:** The module shall compute deposits in transit, outstanding cheques, unrecorded bank
  credits and debits, bank errors, and suspense items from their source records, present them as
  reconciling items with age and owner, and refuse a prepared reconciliation while any statement line
  is neither matched nor deliberately excluded.
- **Preconditions:** The reconciliation is `InProgress`; all source records and statement lines are
  available.
- **Trigger:** Preparation of the reconciliation.
- **Inputs:** Posted records, statement lines, prior open items, matching results.
- **Outcome:** A complete reconciling-item set and adjusted bank and book balances per CALC-001.
- **Rules:** CSB-BR-013, CSB-BR-017, CSB-BR-018
- **Acceptance criteria:**
  1. Given outstanding cheques of 1,250.00, 3,400.00, and 265.25 USD and deposits in transit of
     3,700.00 and 1,500.00 USD, when reconciling items are computed, then OC totals 4,915.25 USD and
     DIT totals 5,200.00 USD.
  2. Given an unmatched statement line with no classification, when preparation is attempted, then
     the module rejects it with CSB-E-009 and lists the line.
  3. Given a prior outstanding cheque that appears on this statement, when the line is matched, then
     the item is `Cleared` and is not carried forward.

#### CSB-FR-036 — Sign off a reconciliation

- **Priority:** Must
- **Actors:** Reconciliation Reviewer
- **Statement:** The module shall sign off a prepared reconciliation only when the adjusted bank and
  book balances agree within the configured tolerance, no unrecorded bank credit or debit remains,
  every line is matched or deliberately excluded, all suspense and stale items are within policy, and
  the reviewer is not the preparer.
- **Preconditions:** The reconciliation is `Prepared`; the reviewer has sign-off authority; all
  evidence is attached.
- **Trigger:** Reviewer acceptance of the prepared reconciliation.
- **Inputs:** Reconciliation, reviewer decision, comments, evidence reference.
- **Outcome:** A valid `SignOff`, status `SignedOff`, statement status `SignedOff`, statement and
  matches locked, `evt.csb.reconciliation.completed` published, and the period-close gate satisfied.
- **Rules:** CSB-BR-013, CSB-BR-014, CSB-BR-015, CSB-BR-016
- **Interfaces:** None; period status is consumed as `evt.gnl.period.status_changed` (§7.5).
- **Acceptance criteria:**
  1. Given adjusted bank 84,241.90 USD and adjusted book 84,241.90 USD, no unposted bank items, all
     lines classified, and a different reviewer, when signed off, then the reconciliation is
     `SignedOff` and the difference is 0.00 USD.
  2. Given a difference of 0.01 USD and a tolerance of 0.00 USD, when sign-off is attempted, then the
     module rejects it with CSB-E-010.
  3. Given the preparer attempts to sign off their own reconciliation, when sign-off is attempted,
     then the module rejects it with CSB-E-011.

#### CSB-FR-037 — Reopen and relock a reconciliation

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer, Reconciliation Reviewer
- **Statement:** The module shall reopen a signed-off reconciliation only with an authorized actor, a
  reason, and supporting evidence, shall revoke the prior sign-off while retaining it as audit
  history, and shall relock the reconciliation after correction and a new review.
- **Preconditions:** The reconciliation is `SignedOff`; the period is not permanently locked; the
  actor has reopen authority and is not the sole prior reviewer where dual control applies.
- **Trigger:** A late bank correction, an identified error, an audit finding, or a superseding
  statement.
- **Inputs:** Reconciliation, reason, evidence, corrections.
- **Outcome:** Status `Reopened`, prior sign-off `Revoked`, version incremented; after correction a
  new `Prepared` and `SignedOff` cycle; `evt.csb.reconciliation.reopened` published.
- **Rules:** CSB-BR-015, CSB-BR-016
- **Acceptance criteria:**
  1. Given a signed-off reconciliation with a late fee of 45.00 USD, when reopened with reason and
     evidence, then the prior sign-off is revoked, the fee is added, and a new sign-off is required.
  2. Given a reopen request without a reason, when submitted, then the module rejects it with
     CSB-E-012.
  3. Given a period that is permanently locked, when reopen is attempted, then the module rejects it
     with CSB-E-012 and directs the correction to an authorized adjustment path.

### 3.8 Reconciliation Aging and Escalation

#### CSB-FR-038 — Age and escalate open reconciling items

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant, Cash Manager / Treasurer
- **Statement:** The module shall calculate the age of every open reconciling item from its value
  date to the reconciliation date, assign it to 0–30, 31–60, 61–90, or over-90-day buckets, require
  an owner and an expected resolution date beyond the first threshold, and escalate it through the
  configured levels.
- **Preconditions:** The item is open or carried forward; the reconciliation has an as-of date.
- **Trigger:** Each reconciliation preparation and each daily aging refresh.
- **Inputs:** Item value date, as-of date, owner, thresholds, escalation matrix.
- **Outcome:** Updated `age_days`, bucket, `escalation_level`, and an `OutstandingItem` record visible
  to the owner and the Cash Manager.
- **Rules:** CSB-BR-017
- **Acceptance criteria:**
  1. Given an outstanding cheque valued 2026-10-15 and an as-of date of 2026-11-30, when aged, then
     `age_days = 46` and the item is in the 31–60 bucket (CALC-009).
  2. Given a 46-day item with the first escalation threshold at 30 days, when aged, then the item is
     `LEVEL_1` and requires an owner and expected resolution date.
  3. Given an item over 90 days with no owner, when the reconciliation is prepared, then the module
     raises CSB-E-022 and blocks sign-off.

#### CSB-FR-039 — Write off or adjust a stale reconciling item

- **Priority:** Should
- **Actors:** Cash Manager / Treasurer, Reconciliation Reviewer
- **Statement:** The module shall write off or adjust a stale reconciling item only with authority,
  evidence, and a posting to `BANK_TRANSIT` for a peer-owned item or to the configured write-off
  purpose for a CSB-owned item, and shall retain the original item and the write-off journal as audit
  evidence.
- **Preconditions:** The item exceeds the stale-item threshold; the bank has confirmed a stale
  cheque, a lost deposit, or an uncorrected bank error; the approver is not the preparer.
- **Trigger:** A stale cheque, a lost deposit in transit, an uncorrected bank error, or a management
  decision to clear an immaterial item.
- **Inputs:** Item, reason, evidence, write-off amount, approval, posting date.
- **Outcome:** The item is `WrittenOff` or `Adjusted`, a journal is posted, the peer is advised where
  the item is peer-owned, and the reconciliation difference is recalculated.
- **Rules:** CSB-BR-016, CSB-BR-017
- **Interfaces:** EXT-CSB-GNL-01, EXT-CSB-ACP-01, EXT-CSB-ACR-01
- **Acceptance criteria:**
  1. Given a stale cheque of 7,800.00 USD confirmed uncashed, when written off, then the bank account
     is debited 7,800.00 USD, transit is credited 7,800.00 USD, and ACP is advised to reopen the
     supplier liability.
  2. Given a write-off above the approver's limit, when approved by that actor alone, then the module
     rejects it with CSB-E-022.
  3. Given a bank error that the bank has confirmed it will correct, when write-off is attempted,
     then the module refuses and keeps the item as a bank-error reconciling item.

### 3.9 Cash Position and Available Balance

#### CSB-FR-040 — Report the cash position

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer, Auditor
- **Statement:** The module shall report, for each bank and cash account at a chosen date, the
  account-currency book balance, the latest bank-reported balance, holds, minimum balance, and
  available balance, with the source and as-of time of each figure.
- **Preconditions:** The account is `Active` or `Suspended`; balances are available or the position
  is explicitly marked incomplete.
- **Trigger:** Daily liquidity review, a payment decision, or an inquiry.
- **Inputs:** Account, as-of date and time, ledger balances, latest statement balances, holds, minimum
  balances, policy.
- **Outcome:** A `CashPosition` snapshot per account and legal entity, with account-level detail and
  a clear indication where a bank-reported balance is stale.
- **Rules:** CSB-BR-021
- **Interfaces:** EXT-CSB-GNL-02
- **Acceptance criteria:**
  1. Given book balance 84,241.90 USD, bank-reported balance 83,457.15 USD, holds 2,000.00 USD, and
     minimum balance 10,000.00 USD, when reported, then available balance is 71,457.15 USD under the
     conservative policy (CALC-002).
  2. Given a bank-reported balance older than the freshness threshold (24 hours by default), when
     reported, then the position marks it stale and does not present it as confirmed.
  3. Given a cash account with no statement, when reported, then the book balance is used and the
     bank-reported field states "not applicable".

#### CSB-FR-041 — Calculate available balance

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer, Payment Approver
- **Statement:** The module shall calculate available balance as the lower of the book basis and the
  bank-reported basis after holds and minimum balance, shall keep undrawn overdraft separate from
  cash, and shall use the result to test payment and withdrawal capacity.
- **Preconditions:** The account is `Active`; holds and minimum balance are current; the policy is
  configured.
- **Trigger:** Payment approval, withdrawal, transfer, or liquidity inquiry.
- **Inputs:** Book balance, bank-reported balance, holds, minimum balance, overdraft limit, policy.
- **Outcome:** An `available_balance` and an `available_liquidity` figure, with the calculation
  evidence retained on the payment approval.
- **Rules:** CSB-BR-021
- **Interfaces:** EXT-CSB-GNL-02
- **Acceptance criteria:**
  1. Given book 84,241.90 USD, bank 83,457.15 USD, holds 2,000.00 USD, minimum 10,000.00 USD, and a
     50,000.00 USD overdraft, when calculated, then available balance is 71,457.15 USD and available
     liquidity is 121,457.15 USD.
  2. Given a payment of 72,000.00 USD against available balance of 71,457.15 USD with no override,
     when approved, then the module rejects it with CSB-E-015.
  3. Given an approved override by the Cash Manager, when the payment is released, then the override
     actor, reason, and limit are recorded and the payment proceeds.

#### CSB-FR-042 — Consolidate a multi-currency cash position

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer
- **Statement:** The module shall consolidate account positions by legal entity and functional
  currency using a rate snapshot for the position date, shall present original-currency and
  functional-currency totals, and shall never add different currencies without conversion.
- **Preconditions:** The positions are available; rates are published for every non-functional
  currency; the rate snapshot is recorded.
- **Trigger:** Daily or period-end liquidity reporting for a legal entity or group.
- **Inputs:** Account positions, functional currency, rates, rate type, as-of date, legal entity.
- **Outcome:** A consolidated `CashPosition` with account lines, converted amounts, totals, and a
  rate snapshot; the position is reproducible from the snapshot.
- **Rules:** CSB-BR-021, CSB-BR-031
- **Interfaces:** EXT-CSB-MCR-01
- **Acceptance criteria:**
  1. Given USD available 71,457.15, EUR available 45,000.00 at 1.0850, GBP available 11,000.00 at
     1.2650, petty cash available 0.00, and cash office available 1,250.00, when consolidated, then
     total available is 135,447.15 USD (CALC-003).
  2. Given a missing EUR rate, when consolidation is requested, then the module rejects it with
     CSB-E-023 and identifies the affected accounts.
  3. Given a rate snapshot, when the same position is re-run for the same date, then the totals are
     identical.

### 3.10 Cash Flow Forecasting

#### CSB-FR-043 — Generate a cash forecast

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer
- **Statement:** The module shall generate a cash forecast for a legal entity and horizon from open
  receivables, open payables, committed payroll, maturing post-dated cheques, standing orders, direct
  debits, and manual commitments, with an opening available balance, dated items, confidence, and
  closing balance per bucket.
- **Preconditions:** The opening available balance is available; source data from each enabled peer
  is current; the horizon and scenario are selected.
- **Trigger:** Weekly forecast cycle, a liquidity event, or an ad hoc request.
- **Inputs:** Legal entity, accounts, horizon, scenario, source open items and due dates, collection
  factors, payment lag, manual commitments, opening available balance.
- **Outcome:** A `CashForecast` in `Draft` status with `ForecastItem` records and bucket closing
  balances; items are excluded with a reason where they are not eligible.
- **Rules:** CSB-BR-026
- **Interfaces:** EXT-CSB-ACP-01 (read), EXT-CSB-ACR-01 (read), EXT-CSB-PYR-01 (read), EXT-CSB-PDC-01
  (read); consumed events supply updates between runs.
- **Acceptance criteria:**
  1. Given opening available 135,447.15 USD and the four-week items in CALC-007, when generated,
     then the closing balances are 128,447.15, 114,827.15, 126,527.15, and 112,487.15 USD.
  2. Given no opening available balance because a bank feed is missing, when generation is
     attempted, then the module requires a manually confirmed opening balance before producing the
     forecast.
  3. Given a source item due after the horizon end, when generated, then it is excluded with reason
     `OUT_OF_HORIZON` and does not affect any bucket.

#### CSB-FR-044 — Exclude double-counted forecast items

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer
- **Statement:** The module shall count each expected cash movement once by replacing a linked
  invoice or payment with its settlement instrument, excluding settled, written-off, disputed, and
  internal-transfer items, and retaining every excluded item with an exclusion reason.
- **Preconditions:** Forecast items carry source references and settlement links; peer statuses are
  current.
- **Trigger:** Forecast generation or refresh.
- **Inputs:** Forecast items, settlement links, peer statuses, internal transfer pairs.
- **Outcome:** Eligible items included; linked duplicates, settled items, internal transfers, and
  out-of-horizon items excluded and visible with reasons.
- **Rules:** CSB-BR-026
- **Acceptance criteria:**
  1. Given an ACR invoice of 12,000.00 USD settled by a post-dated cheque maturing in week 1, when the
     forecast is generated, then the cheque maturity is included once and the invoice is excluded as
     `LINKED_DUPLICATE`.
  2. Given a payroll commitment of 22,000.00 USD and a separate net-pay instruction already
     submitted, when the forecast is generated, then only the instruction is counted and the
     commitment is excluded as `LINKED_DUPLICATE`.
  3. Given a transfer between two accounts both included in the forecast, when generated, then the
     inflow and outflow are both excluded as `INTERNAL_TRANSFER` and the closing balance is unchanged.

#### CSB-FR-045 — Maintain forecast scenarios and manual commitments

- **Priority:** Should
- **Actors:** Cash Manager / Treasurer
- **Statement:** The module shall maintain base, best, worst, and custom scenarios with explicit
  collection and payment multipliers, allow manual commitments with owner, date, amount, and
  supporting note, and version an approved forecast without editing it.
- **Preconditions:** A draft forecast exists; the scenario parameters are authorized.
- **Trigger:** Liquidity planning, a covenant test, or a change in expected collections or payments.
- **Inputs:** Scenario, multipliers, manual commitment, approver, effective date.
- **Outcome:** A scenario forecast in `Draft` or `Approved` status with visible assumptions; the prior
  approved version remains readable.
- **Rules:** CSB-BR-026
- **Acceptance criteria:**
  1. Given a base case and a worst case with a 70% receipts multiplier, when the worst case is
     generated, then each ACR inflow is reduced to 70% and ACP, payroll, and cheque outflows are
     unchanged.
  2. Given a manual tax payment of 40,000.00 USD due 2026-12-15 with an owner, when added, then it
     appears once in the 2026-12-15 bucket.
  3. Given an approved forecast, when a scenario is changed, then a new version is created and the
     approved version is unchanged.

#### CSB-FR-046 — Compare forecast with actual cash

- **Priority:** Should
- **Actors:** Cash Manager / Treasurer, Auditor
- **Statement:** The module shall compare a saved forecast bucket with the actual available balance at
  the bucket end, calculate the variance and explained amount, and require an explanation for each
  variance above the configured threshold.
- **Preconditions:** The forecast version is saved; the actual position at the bucket end is
  available.
- **Trigger:** Weekly forecast review or period close.
- **Inputs:** Saved forecast, actual position, variance threshold, explanations.
- **Outcome:** A variance record by bucket and source, with accuracy measure and explanations; the
  saved forecast is not overwritten.
- **Rules:** CSB-BR-026
- **Interfaces:** EXT-CSB-MCR-01 for conversion of actual balances
- **Acceptance criteria:**
  1. Given a week-1 closing forecast of 128,447.15 USD and an actual available balance of
     126,947.15 USD, when compared, then the variance is −1,500.00 USD and the accuracy is 98.83%
     of forecast.
  2. Given a variance above the configured threshold with no explanation, when the review is
     submitted, then the module rejects it and names the unexplained bucket.
  3. Given a re-run of the same comparison after the saved forecast is archived, then the original
     variance result is reproduced.

### 3.11 Petty Cash Management

#### CSB-FR-047 — Issue a petty-cash voucher

- **Priority:** Must
- **Actors:** Petty Cash Custodian, Cash Manager / Treasurer
- **Statement:** The module shall record a petty-cash voucher with payee, category, amount, receipt,
  and description, approve it within the float's voucher limit, post the expense against the
  category's configured account, and reduce the float's cash balance.
- **Preconditions:** The float is `Active`; the amount is within the voucher limit; a receipt is
  attached; the category maps to a configured expense purpose.
- **Trigger:** A small cash disbursement from a petty-cash float.
- **Inputs:** Float, voucher date, category, payee, amount, description, receipt, approver.
- **Outcome:** A `PettyCashVoucher` in `Posted` status, a linked `BankTransaction` of type
  `PETTY_CASH_VOUCHER`, and a journal (T-21); the float's book balance is reduced by the amount.
- **Rules:** CSB-BR-023
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given a travel voucher of 620.00 USD with a receipt, when approved and paid, then travel expense
     is debited 620.00 USD, petty cash is credited 620.00 USD, and the float balance falls by
     620.00 USD.
  2. Given a voucher of 2,000.00 USD against a 1,000.00 USD voucher limit, when saved, then the
     module rejects it with CSB-E-018.
  3. Given a voucher with no receipt, when approval is attempted, then the module rejects it with
     CSB-E-018.

#### CSB-FR-048 — Replenish a petty-cash float

- **Priority:** Must
- **Actors:** Petty Cash Custodian, Cash Manager / Treasurer, Cashier
- **Statement:** The module shall replenish an active float when the spent amount reaches the
  configured threshold, after a count and variance posting, by transferring exactly
  `imprest − counted cash` from the funding bank account, and shall not replenish above the imprest.
- **Preconditions:** The float is `Active` or `Replenishing`; a current count is approved; the
  funding bank account is active; the threshold is met or a period-end replenishment is required.
- **Trigger:** The float reaches its replenishment threshold, period end, or a custodian request.
- **Inputs:** Float, count, unreimbursed vouchers, funding account, approver.
- **Outcome:** A replenishment `BankTransaction` of type `PETTY_CASH_REPLENISHMENT` for the calculated amount
  (T-22), float cash restored to the imprest, and status back to `Active`.
- **Rules:** CSB-BR-023, CSB-BR-024
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given an imprest of 3,000.00 USD, approved vouchers of 2,450.00 USD, counted cash of 540.00 USD,
     and a posted shortage of 10.00 USD, when replenished, then the transfer is 2,460.00 USD and the
     float returns to 3,000.00 USD (CALC-004).
  2. Given counted cash of 3,100.00 USD, when replenishment is requested, then the module posts the
     100.00 USD overage, replenishes nothing, and returns the excess to the bank.
  3. Given a proposed replenishment of 3,100.00 USD against a 3,000.00 USD imprest, when approved,
     then the module rejects it with CSB-E-019.

#### CSB-FR-049 — Change the petty-cash custodian

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer, outgoing and incoming custodians
- **Statement:** The module shall change a petty-cash custodian only after a joint count of the float,
  a variance resolution, and a signed handover that states the cash, vouchers, and outstanding
  obligations transferred to the incoming custodian.
- **Preconditions:** The float is `Active`; both custodians are active actors; a count is submitted.
- **Trigger:** Staff change, leave, relocation, or a control review.
- **Inputs:** Float, outgoing custodian, incoming custodian, count, handover statement, approver.
- **Outcome:** A new custodian on the float, a handover `SignOff` by both actors, and status `Active`
  after a `Handover` period.
- **Rules:** CSB-BR-023
- **Acceptance criteria:**
  1. Given a joint count of 3,000.00 USD with no variance, when the handover is signed by both
     custodians, then the incoming custodian owns the float and the outgoing custodian has no active
     float.
  2. Given a handover without the outgoing custodian's signature, when approved, then the module
     rejects it with CSB-E-018.
  3. Given a variance at handover, when the count is not approved, then the handover remains
     `Handover` and no new custodian is activated.

#### CSB-FR-050 — Close a petty-cash float

- **Priority:** Should
- **Actors:** Cash Manager / Treasurer, Petty Cash Custodian
- **Statement:** The module shall close a petty-cash float only after a final count, settlement of all
  vouchers, return of remaining cash to a bank account, and confirmation that the float's book
  balance is zero.
- **Preconditions:** The float is `Active` or `Suspended`; no unreimbursed voucher remains; the bank
  deposit for the remaining cash is confirmed.
- **Trigger:** Closure of a cash office, relocation, or a decision to stop petty-cash operations.
- **Inputs:** Float, final count, returned cash deposit, approver, closure reason.
- **Outcome:** Float status `Closed`; cash account closed or zero; audit evidence retained.
- **Rules:** CSB-BR-023, CSB-BR-024
- **Acceptance criteria:**
  1. Given a final count of 450.00 USD and no unreimbursed vouchers, when 450.00 USD is deposited to
     the bank, then the float is `Closed` with zero book balance.
  2. Given an unreimbursed voucher of 75.00 USD, when closure is attempted, then the module rejects it
     with CSB-E-018.
  3. Given a closed float, when a new voucher is recorded, then the module rejects it with CSB-E-001.

### 3.12 Cash Counts

#### CSB-FR-051 — Perform a cash count

- **Priority:** Must
- **Actors:** Cashier, Petty Cash Custodian, Cash Manager / Treasurer, witness
- **Statement:** The module shall perform a scheduled, surprise, handover, or period-end count of a
  cash account by recording each denomination and count, calculating the counted total, comparing it
  with the expected book balance at the count cut-off, and freezing account movements until the count
  is approved or rejected.
- **Preconditions:** The cash account is `Active`; no other count is open; a witness is present and
  is not the counter.
- **Trigger:** Count schedule, custodian handover, period end, or a surprise instruction.
- **Inputs:** Account, count type, date and time, denominations and counts, expected balance,
  counted_by, witnessed_by, evidence.
- **Outcome:** A `CashCount` in `Submitted` status with denomination lines, counted amount, and
  variance; account movements blocked.
- **Rules:** CSB-BR-025, CSB-BR-028
- **Interfaces:** EXT-CSB-GNL-01 (at posting)
- **Acceptance criteria:**
  1. Given notes of 8×100, 6×50, 4×20, 5×10, 6×5, and 12×1 USD, when counted, then the counted
     amount is 1,272.00 USD (CALC-005).
  2. Given an expected balance of 1,250.00 USD and a counted amount of 1,272.00 USD, when submitted,
     then the variance is 22.00 USD over.
  3. Given a cash movement posted to the account while the count is `Submitted`, when the movement is
     attempted, then the module rejects it with CSB-E-021.

#### CSB-FR-052 — Approve and post a cash-count variance

- **Priority:** Must
- **Actors:** Cash Manager / Treasurer, Finance Manager (above tolerance)
- **Statement:** The module shall approve a cash-count variance within the configured tolerance or
  require a higher approver and an investigation above it, and shall post an overage or shortage to
  `CASH_OVER_SHORT` with the cash account as the balancing line.
- **Preconditions:** The count is `Submitted`; the approver is not the counter or witness; the
  evidence is attached.
- **Trigger:** Submission of a count with a non-zero variance or a zero-variance count.
- **Inputs:** Count, variance, approval, investigation note, posting date.
- **Outcome:** Count status `Approved` then `Posted`; a variance `BankTransaction` and journal where variance is
  non-zero (T-19 for an overage, T-20 for a shortage); account movements unfrozen; recount linked
  where required.
- **Rules:** CSB-BR-025
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given an overage of 22.00 USD below the 25.00 USD tolerance, when approved, then cash is debited
     22.00 USD and `CASH_OVER_SHORT` is credited 22.00 USD.
  2. Given a shortage of 40.00 USD above tolerance, when approved without a Finance Manager, then the
     module rejects it with CSB-E-020.
  3. Given a zero variance, when approved, then no journal is posted and the count is `Posted`.

#### CSB-FR-053 — Perform a surprise count and freeze movements

- **Priority:** Should
- **Actors:** Cash Manager / Treasurer, internal auditor, witness
- **Statement:** The module shall perform an unannounced count of a cash account, freeze movements
  from the moment the count starts, refuse a custodian's request to delay or alter the count, and
  escalate a refused or obstructed count as a control incident.
- **Preconditions:** The actor has surprise-count authority; the cash account is active; a witness is
  present.
- **Trigger:** A control review, a risk indicator, or a random schedule.
- **Inputs:** Account, count start time, counter, witness, denominations.
- **Outcome:** A `CashCount` of type `SURPRISE`, frozen account, and either a completed count or an
  incident record when access is refused.
- **Rules:** CSB-BR-025, CSB-BR-028
- **Acceptance criteria:**
  1. Given a surprise count starts at 14:30, when a cash movement is attempted at 14:31, then it is
     rejected with CSB-E-021 and the count evidence records the attempt.
  2. Given the custodian refuses access, when the refusal is recorded, then a control incident is
     raised and the Cash Manager and auditor are notified.
  3. Given a completed surprise count with zero variance, when approved, then no journal is posted
     and the account is unfrozen.

### 3.13 Suspense and Adjustments

#### CSB-FR-054 — Investigate and reclassify a suspense item

- **Priority:** Must
- **Actors:** Bank Reconciliation Accountant, Cash Manager / Treasurer
- **Statement:** The module shall assign an owner and expected resolution date to every suspense item,
  record investigation evidence, and reclassify it to a peer receipt or payment through
  `BANK_TRANSIT`, to a configured CSB purpose, or to a refund, with a posted journal and an audit
  trail.
- **Preconditions:** The item is `Open` or `UnderInvestigation`; the counterparty or purpose is
  identified; the reclassification period is open.
- **Trigger:** Customer identification, remittance advice, peer confirmation, or a management
  decision.
- **Inputs:** Suspense item, resolution type, peer reference or counterparty purpose, evidence,
  approver.
- **Outcome:** Item status `Reclassified` or `Refunded`; a journal (T-17 or T-18); the peer receives
  the link through `EXT-CSB-ACP-01` or `EXT-CSB-ACR-01`.
- **Rules:** CSB-BR-027
- **Interfaces:** EXT-CSB-GNL-01, EXT-CSB-ACP-01, EXT-CSB-ACR-01
- **Acceptance criteria:**
  1. Given an unidentified receipt of 7,400.00 USD later identified as a customer receipt, when
     reclassified, then suspense is debited 7,400.00 USD, transit is credited 7,400.00 USD, and ACR
     receives the link.
  2. Given reclassification without an owner or evidence, when submitted, then the module rejects it
     with CSB-E-022.
  3. Given a refund to the payer of 7,400.00 USD, when paid, then suspense is debited 7,400.00 USD,
     the bank account is credited 7,400.00 USD, and the item is `Refunded`.

#### CSB-FR-055 — Age, escheat, or write off a suspense item

- **Priority:** Should
- **Actors:** Cash Manager / Treasurer, Compliance Officer
- **Statement:** The module shall age every suspense item, transfer an unclaimed receipt to an
  unclaimed-receipts liability when the jurisdiction's period elapses, and write off an item only
  with authority, evidence, and the configured write-off purpose, never as revenue by default.
- **Preconditions:** The item exceeds the jurisdiction's unclaimed period or the stale-item threshold;
  the approval matrix is satisfied; the jurisdiction and effective date are recorded.
- **Trigger:** Aging review, annual escheatment cycle, or a management write-off decision.
- **Inputs:** Item, jurisdiction, period elapsed, approval, posting date, evidence.
- **Outcome:** Item status `TransferredToUnclaimed` or `WrittenOff`; journal to the unclaimed liability
  or write-off purpose; audit evidence; no revenue recognition.
- **Rules:** CSB-BR-027, CSB-BR-029
- **Interfaces:** EXT-CSB-GNL-01
- **Acceptance criteria:**
  1. Given an unidentified receipt older than the jurisdiction's three-year period, when escheated,
     then suspense is debited and the unclaimed-receipts liability is credited for the full amount.
  2. Given a write-off below the jurisdiction's unclaimed period, when attempted as revenue, then the
     module rejects it with CSB-E-022.
  3. Given a written-off item later claimed by the payer, when a valid claim is approved, then a new
     payment is recorded and the original write-off remains in the audit trail.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| CSB-BR-001 | A transaction requires an account whose status permits the action: `Active` for new movements, `Suspended` for statement import and reconciliation only, `Closed` for read-only history. | All accounts | Entry and posting | CSB-E-001 |
| CSB-BR-002 | A bank legal name and country combination, and an IBAN within a legal entity, are unique across non-closed records. | Bank and account master | Creation and change | CSB-E-002 |
| CSB-BR-003 | Required master data, the GNL account mapping, at least one effective signatory for a bank account, and a 100% allocation are present and valid before the record can be used. | Account, charge, payment, statement | Entry, approval, posting | CSB-E-003 |
| CSB-BR-004 | A transaction, statement, payment, deposit, or count is in the account's currency; only the two legs of a cross-currency transfer may differ. | All monetary records | Entry and posting | CSB-E-004 |
| CSB-BR-005 | A posting date must fall in a period that is `Open`, or `SoftClosed` with adjustment authority; otherwise the posting is rejected. | All journals | Posting | CSB-E-024 |
| CSB-BR-006 | CSB posts the principal journal only for a movement it economically owns; a peer-owned payment, receipt, payroll payment, or cheque clearing is posted by the peer and CSB records only the bank confirmation and any CSB-owned ancillary effect. | All bank and cash movements | Posting | CSB-E-014 |
| CSB-BR-007 | A posted transaction, journal, statement line, or signed-off reconciliation is immutable; correction is by reversal, reclassification, or a new version. | All posted records | Any change | CSB-E-012 |
| CSB-BR-008 | A statement is complete only when its line count and total credits and debits are present and its header and line currencies equal the account currency. | Statements | Validation | CSB-E-007 |
| CSB-BR-009 | A statement's opening balance equals the prior non-superseded statement's closing balance, unless continuity is deliberately waived with an approved reason. | Statements | Validation | CSB-E-006 |
| CSB-BR-010 | At most one non-superseded statement exists per account and period; a corrected statement supersedes the prior version and links to it. | Statements | Import and validation | CSB-E-005 |
| CSB-BR-011 | A statement line or a source record participates in at most one active match; a match is same account, same currency, same direction, and within the rule's amount and date tolerance. | Matching | Match and rematch | CSB-E-025 |
| CSB-BR-012 | A group match requires the grouped amounts to agree within tolerance, every member to share the rule's grouping attributes, and the group size to be at most the configured maximum; a `NET_GROUP` may include inflows and outflows only when the signed net equals the statement line, and only for a card settlement reported net of merchant fee. | Matching | Match | CSB-E-025 |
| CSB-BR-013 | A reconciliation is prepared only when every statement line is matched or deliberately excluded and every unrecorded bank credit or debit is posted or classified. | Reconciliation | Preparation | CSB-E-009 |
| CSB-BR-014 | A reconciliation is signed off only when the adjusted bank and book balances agree within tolerance and the reviewer is not the preparer. | Reconciliation | Sign-off | CSB-E-010, CSB-E-011 |
| CSB-BR-015 | A signed-off reconciliation, its statement, and its matches are locked; a reopen requires authority, a reason, evidence, and a new review. | Reconciliation | Sign-off, reopen, lock | CSB-E-012 |
| CSB-BR-016 | Suspension, closure, reversal, write-off, manual override, and reopen require an authorized actor, a reason, and retained evidence; the actor may not be the sole original approver where segregation applies. | Controlled actions | Action | CSB-E-011, CSB-E-012 |
| CSB-BR-017 | Every open reconciling item has an owner, an age, and an escalation level; beyond the first threshold it also has an expected resolution date. | Reconciling items | Each preparation and daily refresh | CSB-E-022 |
| CSB-BR-018 | Before preparation, every unrecorded bank charge, interest item, or other statement-only item is posted to a CSB-owned purpose or deliberately classified as a bank error or suspense item. | Reconciliation | Preparation | CSB-E-009 |
| CSB-BR-019 | A payment instruction is accepted once per idempotency key and must state a total equal to the sum of its items, one currency, and one active account. | Payment execution | Acceptance | CSB-E-013, CSB-E-014 |
| CSB-BR-020 | A payment batch is submitted only after the approval matrix is satisfied; above the dual-control threshold two distinct approvers are required, and the submitter cannot be the sole approver. | Payment execution | Approval and submission | CSB-E-016 |
| CSB-BR-021 | A payment, withdrawal, or transfer is released only when available balance plus approved undrawn overdraft covers it, or a recorded override by the Cash Manager permits it. | Payments and withdrawals | Approval and release | CSB-E-015 |
| CSB-BR-022 | A return or clearing reversal references an original settled item, does not exceed its settled amount, posts the bank side through `BANK_TRANSIT`, and leaves the peer's item reopening to the peer. | Returns and clearing | Recording | CSB-E-017 |
| CSB-BR-023 | A petty-cash voucher has a receipt, is within the float's voucher limit, maps to a configured expense purpose, and cannot make the float negative; a float has one active custodian. | Petty cash | Voucher and float | CSB-E-018 |
| CSB-BR-024 | Replenishment restores the float to its imprest exactly; an overage is posted and returned to the bank, never used to increase the imprest without an approved float change. | Petty cash | Replenishment | CSB-E-019 |
| CSB-BR-025 | A cash-count variance within tolerance is approved by the Cash Manager; above tolerance it requires a Finance Manager and an investigation; the counter, witness, and approver are distinct actors. | Cash counts | Approval | CSB-E-020 |
| CSB-BR-026 | A cash forecast counts each linked movement once, excludes settled, written-off, disputed, internal-transfer, and out-of-horizon items, and retains the exclusion reason. | Forecasting | Generation and refresh | None; item excluded |
| CSB-BR-027 | Every suspense item has an owner, an age, an investigation record, and a resolution path; it is never recognized as revenue by default. | Suspense | Investigation and resolution | CSB-E-022 |
| CSB-BR-028 | Cash movements on an account are blocked from the start of a count until the count is approved, rejected, or cancelled. | Cash counts | Count lifecycle | CSB-E-021 |
| CSB-BR-029 | An unclaimed receipt is transferred to the unclaimed-receipts liability when the jurisdiction's period elapses; a write-off before that period requires compliance authority. | Suspense and compliance | Escheatment or write-off | CSB-E-022 |
| CSB-BR-030 | A change to an account's IBAN or number, GNL mapping, signatories, limits, statement profile, or cash profile requires approval, an effective date, and retention of the prior values. | Account master | Change | CSB-E-011 |
| CSB-BR-031 | A foreign-currency transfer or journal uses a published spot rate for the value date, or an approved manual rate with an expiry and approver; a missing or stale rate blocks the movement. | Foreign currency | Valuation and posting | CSB-E-023 |
| CSB-BR-032 | An account opening balance is posted once, as of the opening date, and is never edited; a correction is an approved adjustment journal. | Opening balances | Activation and correction | CSB-E-013 |
| CSB-BR-033 | A one-to-one match is auto-confirmed only when the top score is at or above the confirmation threshold and is at least two points ahead of the next candidate. | Matching | Auto-match | CSB-E-025 |

### 4.2 Calculation Rules

#### CSB-CALC-001 — Reconciliation adjusted balances and difference

- **Inputs:** `S` statement closing balance (account currency, credit-positive); `L` ledger balance
  (account currency, debit-positive); `DIT` deposits in transit (positive magnitude); `OC`
  outstanding cheques (positive magnitude); `BCR` bank credits not yet recorded (positive
  magnitude); `BDR` bank debits not yet recorded (positive magnitude); `BEE` bank-error effect
  (signed).
- **Sign convention:** All terms are positive magnitudes except `BEE`. `BEE` is positive when the
  statement understates the correct bank balance (for example, a duplicate bank debit or an omitted
  bank credit) and negative when it overstates it. `S` is credit-positive and `L` is debit-positive;
  for a bank account both are positive when money is held, so they are directly comparable.
- **Formula:**
  `adjusted_bank_balance = S + DIT − OC + BEE`
  `adjusted_book_balance = L + BCR − BDR`
  `difference = adjusted_bank_balance − adjusted_book_balance`
- **Solving identity:** `S = L + OC − DIT + BCR − BDR − BEE`. A common shorthand
  `ledger_balance + deposits_in_transit − outstanding_cheques ± bank_errors ± unrecorded_items =
  statement_balance` is correct only when `deposits_in_transit` carries a negative statement effect
  and `outstanding_cheques` a positive one. This specification defines positive magnitudes and the
  explicit signs above, and that explicit form is authoritative.
- **Rounding:** Each term is in account-currency minor units; the difference is rounded half-up to
  the account currency's minor units.
- **Edge cases:** If `BEE` is negative, it reduces the adjusted bank balance. If a deposit in transit
  is later returned rather than credited, it is removed from DIT and the return is recorded under
  CSB-FR-011. If the ledger balance includes a posting after the statement period end, the
  reconciliation uses the ledger balance as of the period end, not the current balance.
- **Worked example:** `S = 83,457.15`, `L = 84,215.40`, `DIT = 3,700.00 + 1,500.00 = 5,200.00`,
  `OC = 1,250.00 + 3,400.00 + 265.25 = 4,915.25`, `BCR = 38.50`, `BDR = 12.00`,
  `BEE = +500.00`.
  Solving identity: `84,215.40 + 4,915.25 − 5,200.00 + 38.50 − 12.00 − 500.00 = 83,457.15`.
  Adjusted bank: `83,457.15 + 5,200.00 − 4,915.25 + 500.00 = 84,241.90`.
  Adjusted book: `84,215.40 + 38.50 − 12.00 = 84,241.90`. Difference: `0.00`.
  After posting the 38.50 interest and 12.00 fee, `L` becomes `84,241.90` and `BCR = BDR = 0.00`;
  the adjusted balances remain `84,241.90` and the difference remains `0.00`.

#### CSB-CALC-002 — Available balance and available liquidity

- **Inputs:** `L` book balance; `B` latest bank-reported balance (may be absent); `H` holds (positive
  magnitude, included in `B`); `M` minimum balance policy; `O` approved overdraft limit; `P` policy
  (`CONSERVATIVE`, `BANK_REPORTED`, `BOOK`).
- **Formula:**
  `book_basis = L − H − M`
  `bank_basis = B − H − M` when `B` is present, otherwise `book_basis`
  `available_balance = MIN(book_basis, bank_basis)` for `CONSERVATIVE`; `bank_basis` for
  `BANK_REPORTED`; `book_basis` for `BOOK`
  `net_position = MIN(L, B)` when `B` is present, otherwise `L`
  `undrawn_overdraft = MAX(0, O − MAX(0, −net_position))`
  `available_liquidity = available_balance + undrawn_overdraft`
- **Rounding:** Half-up to the account currency's minor units at each published figure; calculations
  may retain higher internal precision.
- **Sign convention:** A negative available balance means the account is overdrawn or fully reserved;
  it is reported, not hidden. Undrawn overdraft is liquidity, not cash, and is reported separately.
- **Edge cases:** `B` absent (cash account or missing statement) uses the book basis and marks the
  bank-reported figure "not applicable". `H` greater than `B` produces a negative available balance
  and a data-quality warning. A cash account whose minimum balance equals its imprest reports
  available balance `0.00`.
- **Worked example:** `L = 84,241.90`, `B = 83,457.15`, `H = 2,000.00`, `M = 10,000.00`,
  `O = 50,000.00`, `P = CONSERVATIVE`.
  `book_basis = 84,241.90 − 2,000.00 − 10,000.00 = 72,241.90`.
  `bank_basis = 83,457.15 − 2,000.00 − 10,000.00 = 71,457.15`.
  `available_balance = 71,457.15`; `available_liquidity = 71,457.15 + 50,000.00 = 121,457.15`.

#### CSB-CALC-003 — Consolidated multi-currency cash position

- **Inputs:** For each account `i`: `available_i` in account currency; `rate_i` quoted as
  1 unit of account currency = `rate_i` units of functional currency; functional currency.
- **Formula:** `functional_i = ROUND_HALF_UP(available_i × rate_i, MINOR_UNITS(functional))`;
  `total_available = SUM(functional_i)`.
- **Rounding:** Each account is converted and rounded once; the total is the sum of the rounded
  functional amounts.
- **Sign convention:** Available balances are signed; a negative account reduces the total.
- **Edge cases:** A missing rate blocks consolidation (CSB-E-023). Accounts in the functional currency
  use rate `1`. A rate snapshot is retained so the position is reproducible. Original-currency totals
  are reported per currency and never summed across currencies.
- **Worked example:**

  | Account | Currency | Book | Bank-reported | Holds | Minimum | Available (acct ccy) | Rate to USD | Available (USD) |
  |---|---|---:|---:|---:|---:|---:|---:|---:|
  | BA-USD-001 | USD | 84,241.90 | 83,457.15 | 2,000.00 | 10,000.00 | 71,457.15 | 1.0000 | 71,457.15 |
  | BA-EUR-002 | EUR | 50,000.00 | 50,120.00 | 0.00 | 5,000.00 | 45,000.00 | 1.0850 | 48,825.00 |
  | BA-GBP-003 | GBP | 12,500.00 | 12,500.00 | 1,500.00 | 0.00 | 11,000.00 | 1.2650 | 13,915.00 |
  | CA-USD-004 (petty) | USD | 3,000.00 | n/a | 0.00 | 3,000.00 | 0.00 | 1.0000 | 0.00 |
  | CA-USD-005 (cash office) | USD | 1,250.00 | n/a | 0.00 | 0.00 | 1,250.00 | 1.0000 | 1,250.00 |
  | **Total (USD, converted)** | | | | | | | | **135,447.15** |

  Functional-currency totals are computed per account and then summed: book
  `84,241.90 + 50,000.00 × 1.0850 + 12,500.00 × 1.2650 + 3,000.00 + 1,250.00 = 158,554.40`;
  bank-reported `83,457.15 + 50,120.00 × 1.0850 + 12,500.00 × 1.2650 + 3,000.00 + 1,250.00 = 157,899.85`;
  holds `2,000.00 + 1,500.00 × 1.2650 = 3,897.50`; minimum
  `10,000.00 + 5,000.00 × 1.0850 + 3,000.00 = 18,425.00`.
  Proof of the available total: `158,554.40 − 3,897.50 − 18,425.00 − 784.75 = 135,447.15`, where
  `784.75` is the conservative reduction on BA-USD-001 (`72,241.90 − 71,457.15`).

#### CSB-CALC-004 — Petty-cash replenishment

- **Inputs:** `I` imprest amount; `C` counted cash after the count variance has been posted; `V`
  approved unreimbursed vouchers; `T` replenishment threshold percent.
- **Formula:** `expected_cash = I − V`; `count_variance = C − expected_cash`;
  `spent = I − C`; replenish when `spent >= ROUND_HALF_UP(I × T / 100, minor)` or at period end;
  `replenishment = MAX(0, I − C)`; if `C > I`, `excess = C − I` is returned to the bank and
  `replenishment = 0`.
- **Rounding:** Half-up to the currency's minor units; the replenishment is rounded once, after the
  variance is posted.
- **Sign convention:** `C` and `I` are positive magnitudes; `replenishment` is a transfer from the
  funding bank account to petty cash, never an expense.
- **Edge cases:** A count not yet approved blocks replenishment. A shortage is posted to
  `CASH_OVER_SHORT` before the replenishment calculation, so the replenishment restores the actual
  cash, not the theoretical float. Vouchers not yet approved are excluded from `V` but must be
  resolved before float closure.
- **Worked example:** `I = 3,000.00`, approved vouchers `V = 620.00 + 845.50 + 310.25 + 674.25 =
  2,450.00`, expected cash `550.00`, counted `C = 540.00`, shortage `10.00`, threshold 30% of
  `3,000.00 = 900.00`. `spent = 3,000.00 − 540.00 = 2,460.00 >= 900.00`.
  Replenishment `= 3,000.00 − 540.00 = 2,460.00`. After posting: `540.00 + 2,460.00 = 3,000.00`.
  Expense recognized `2,450.00` plus shortage `10.00 = 2,460.00`, which equals the bank outflow.

#### CSB-CALC-005 — Cash-count variance

- **Inputs:** Denomination value `d_j`, count `n_j`, expected book balance `E` at the count cut-off.
- **Formula:** `counted = SUM(d_j × n_j)`; `variance = counted − E`;
  `direction = OVER` if `variance > 0`, `SHORT` if `variance < 0`, `NONE` if zero.
- **Rounding:** Each extended amount is exact in currency minor units; the total is the exact sum,
  rounded half-up to minor units if a denomination has a fractional value.
- **Sign convention:** Positive variance is an overage (cash is debited, `CASH_OVER_SHORT` is
  credited); negative variance is a shortage (cash is credited, `CASH_OVER_SHORT` is debited).
- **Edge cases:** A zero variance posts no journal. A count with an unapproved variance cannot post.
  A recount uses the same expected balance only if no movement occurred between counts; otherwise a
  new expected balance is calculated at the new cut-off.
- **Worked example (cash office):** `8×100 = 800.00`, `6×50 = 300.00`, `4×20 = 80.00`,
  `5×10 = 50.00`, `6×5 = 30.00`, `12×1 = 12.00`; `counted = 1,272.00`; `E = 1,250.00`;
  `variance = +22.00` (over). Journal: debit `CASH_MAIN` 22.00, credit `CASH_OVER_SHORT` 22.00.
- **Worked example (petty cash):** `counted = 540.00`, `E = 550.00`, `variance = −10.00` (short).
  Journal: debit `CASH_OVER_SHORT` 10.00, credit `PETTY_CASH` 10.00.

#### CSB-CALC-006 — Cross-currency transfer FX result

- **Inputs:** `S` source amount in source currency; `R` bank conversion rate quoted as 1 source
  currency = `R` destination currency; `P` spot rate quoted as 1 destination currency = `P` units of
  functional currency; `F_s` source-to-functional rate when the source currency is not the functional
  currency.
- **Formula:** `D = ROUND_HALF_UP(S × R, MINOR_UNITS(destination))`;
  `F = ROUND_HALF_UP(D × P, MINOR_UNITS(functional))`;
  `source_functional = ROUND_HALF_UP(S × F_s, MINOR_UNITS(functional))`;
  `fx_result = source_functional − F` (positive = realized loss, negative = realized gain);
  `transit_residual = source_functional − F − fx_result = 0`.
- **Rounding:** Destination amount rounds once at destination minor units; functional amounts round
  once at functional minor units; any residual smaller than one minor unit is posted to `ROUNDING`.
- **Sign convention:** A positive `fx_result` is a loss (debit `FX_LOSS_REALIZED`, credit
  `BANK_TRANSIT`); a negative result is a gain (debit `BANK_TRANSIT`, credit `FX_GAIN_REALIZED`).
- **Edge cases:** Same-currency transfers use `R = 1`, `P = 1`, and no FX journal. A missing or stale
  rate blocks the transfer (CSB-E-023). The bank's conversion rate and the accounting spot rate are
  retained separately as evidence.
- **Worked example:** `S = 10,000.00 USD`, `R = 0.910000` EUR per USD, `P = 1.095000` USD per EUR,
  source currency = functional currency so `F_s = 1`. `D = 9,100.00 EUR`;
  `F = 9,100.00 × 1.095000 = 9,964.50 USD`; `fx_result = 10,000.00 − 9,964.50 = 35.50 USD` loss.
  Transit: `10,000.00 − 9,964.50 − 35.50 = 0.00`.

#### CSB-CALC-007 — Forecast bucket and closing balance

- **Inputs:** `O` opening available balance; forecast items with `expected_date`, `direction`,
  `amount`, `confidence_percent`, `included`, `settlement_link`; bucket boundaries; scenario
  multiplier `m_in` for inflows and `m_out` for outflows.
- **Formula:** For each bucket `b`:
  `inflows_b = SUM(ROUND_HALF_UP(amount × confidence_percent / 100 × m_in, minor))` for included
  inflow items dated in `b`;
  `outflows_b = SUM(ROUND_HALF_UP(amount × m_out, minor))` for included outflow items dated in `b`;
  `net_b = inflows_b − outflows_b`; `closing_b = closing_(b−1) + net_b`, with
  `closing_0 = O`.
  Forecast accuracy for a reviewed bucket is
  `accuracy_b = MAX(0, 1 − ABS(actual_b − closing_b) / ABS(closing_b)) × 100`, rounded to two
  decimals; when `closing_b = 0`, accuracy is 100.00 when `actual_b = 0` and 0.00 otherwise.
- **Rounding:** Each item is rounded once to functional-currency minor units before bucket totals;
  bucket totals are exact sums of rounded items.
- **Sign convention:** Inflows positive, outflows positive, net and closing signed.
- **Edge cases:** An item dated on a bucket boundary belongs to the bucket whose start date is on or
  before the date and whose end date is on or after it. An item outside the horizon is excluded with
  `OUT_OF_HORIZON`. A missing opening balance blocks generation.
- **Worked example (four weeks, base case, USD):** `O = 135,447.15`.
  Week 1 inflows `18,000.00 + 12,000.00 + 7,500.00 × 0.90 = 36,750.00`; outflows
  `9,500.00 + 4,250.00 + 22,000.00 + 8,000.00 = 43,750.00`; net `−7,000.00`; closing `128,447.15`.
  Week 2 inflows `9,200.00 × 0.90 = 8,280.00`; outflows `15,600.00 + 6,300.00 = 21,900.00`; net
  `−13,620.00`; closing `114,827.15`.
  Week 3 inflows `31,000.00 × 0.90 = 27,900.00`; outflows `5,000.00 + 11,200.00 = 16,200.00`; net
  `+11,700.00`; closing `126,527.15`.
  Week 4 inflows `6,400.00 × 0.90 = 5,760.00`; outflows `19,800.00`; net `−14,040.00`; closing
  `112,487.15`. If week 1 actual available is `126,947.15`, accuracy is
  `1 − 1,500.00 / 128,447.15 = 98.8322%`, reported as `98.83%`.

#### CSB-CALC-008 — Auto-match score

- **Inputs:** Candidate record and statement line; amount exactness within tolerance; direction;
  reference match mode; cheque number presence; value-date difference; counterparty name similarity.
- **Formula:** Score out of 100:
  amount exact `40`, amount within tolerance but not exact `25`; direction match `10`; reference
  exact or normalized `20`, token overlap `10`, none `0`; cheque number exact `15`; value date same
  `10`, within window `5`, outside window candidate disqualified; counterparty similarity `>= 0.90`
  `5`, `>= 0.70` `3`, otherwise `0`.
- **Rounding:** Score is a decimal with two places; thresholds are compared exactly.
- **Sign convention:** Not applicable; score is a confidence measure.
- **Edge cases:** Hard filters (account, currency, direction, amount tolerance, date window,
  transaction code where required) are applied before scoring. If the top two candidates are within
  two points, neither is auto-confirmed and CSB-E-025 is raised. A score below 60 is not suggested.
- **Worked example:** Candidate A exact amount, matching direction and reference, exact cheque, same
  value date, counterparty similarity 0.95: `40 + 10 + 20 + 15 + 10 + 5 = 100`, auto-confirmed.
  Candidate B exact amount and direction, no reference or cheque, same date, counterparty 0.95:
  `40 + 10 + 0 + 0 + 10 + 5 = 65`, suggested only. Candidate C exact amount and direction, no
  reference or cheque, date within window, counterparty 0.75: `40 + 10 + 0 + 0 + 5 + 3 = 58`, not
  suggested.

#### CSB-CALC-009 — Open item aging

- **Inputs:** Item value date `d`; reconciliation or report as-of date `a`; bucket boundaries.
- **Formula:** `age_days = a − d` in calendar days; bucket `0–30` if `age_days <= 30`, `31–60` if
  `31 <= age_days <= 60`, `61–90` if `61 <= age_days <= 90`, otherwise `>90`.
- **Rounding:** Whole calendar days; no business-day adjustment.
- **Sign convention:** Age is non-negative; a value date after the as-of date is a data error.
- **Edge cases:** A future-dated item is rejected with CSB-E-003. An item cleared during the current
  reconciliation is removed before the aging report. Escalation level is derived from age against
  the configured thresholds, not from the bucket label.
- **Worked example:** As of 2026-11-30: CHQ-0988 value 2026-10-15 is 46 days (31–60); CHQ-1041 value
  2026-11-26 is 4 days (0–30); DEP-1102 value 2026-10-28 is 33 days (31–60); ERR-500 value
  2026-11-27 is 3 days (0–30). Bucket totals: `0–30 = 1,250.00 + 500.00 = 1,750.00`;
  `31–60 = 7,800.00 + 2,300.00 = 10,100.00`; total `11,850.00`.

#### CSB-CALC-010 — Statement balance continuity

- **Inputs:** Opening balance `OB`; statement credits `CR`; statement debits `DR`; closing balance
  `CSB`; prior statement closing balance `PB`.
- **Formula:** `computed_closing = OB + CR − DR`; continuity holds when `OB = PB`; completeness holds
  when `computed_closing = CSB`.
- **Rounding:** Half-up to the statement currency's minor units; all four amounts are in the same
  currency.
- **Sign convention:** `OB` and `CSB` are credit-positive; `CR` and `DR` are positive magnitudes.
- **Edge cases:** A missing prior statement waives continuity only with an approved reason. A
  superseding statement uses the prior non-superseded closing balance. A zero-line statement is
  valid only when `OB = CSB`.
- **Worked example:** `OB = 79,100.00`, `CR = 26,300.00`, `DR = 21,942.85`;
  `computed_closing = 79,100.00 + 26,300.00 − 21,942.85 = 83,457.15 = CSB`; continuity with prior
  closing `79,100.00` holds.

### 4.3 Validation Rules

| ID | Validation | Applies to | Failure |
|---|---|---|---|
| CSB-VAL-001 | Account exists, belongs to the stated legal entity, and its status permits the action. | Every transaction, statement, payment, deposit, count | CSB-E-001 |
| CSB-VAL-002 | Amount is a positive decimal in a supported currency and matches the account currency, except the two legs of a cross-currency transfer. | Every monetary record | CSB-E-004 |
| CSB-VAL-003 | Payment item sum equals the instruction total and item count; beneficiary and remittance reference are present where the payment method requires them. | Payment instruction | CSB-E-014 |
| CSB-VAL-004 | Deposit item sum equals the deposit total; card fee is not negative and does not exceed the total. | Receipt deposit | CSB-E-014 |
| CSB-VAL-005 | Statement header has account, statement number, period, currency, opening balance, and closing balance; period start is not after period end. | Statement | CSB-E-007 |
| CSB-VAL-006 | Statement line has value date, booking date, direction, positive amount, and currency; booking date lies within the statement period. | Statement line | CSB-E-007 |
| CSB-VAL-007 | Match candidates share account, currency, and direction; statement line does not exceed the record tolerance; no candidate is already matched. | Match | CSB-E-025 |
| CSB-VAL-008 | Petty-cash voucher has a receipt, a configured category, an amount within the voucher limit, and an approver different from the custodian where required. | Voucher | CSB-E-018 |
| CSB-VAL-009 | Cash count has at least one denomination, all counts non-negative, a witness different from the counter, and an expected balance at a defined cut-off. | Cash count | CSB-E-020 |
| CSB-VAL-010 | Forecast item date lies within the horizon, source reference is present, and confidence is between 0 and 100. | Forecast item | CSB-E-003 |
| CSB-VAL-011 | Reversal references a posted original, uses the same account and currency, and falls in an open period. | Reversal | CSB-E-012 |
| CSB-VAL-012 | Account master change has an approval, an effective date not before the last reconciled date, and a complete set of new values. | Account change | CSB-E-011 |

### 4.4 Error Catalog

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| CSB-E-001 | POLICY | Account is not in a state that permits the action. | "This account is not open for that action." | Select an active account or complete the account lifecycle step. |
| CSB-E-002 | DUPLICATE | Bank or account identity already exists. | "This bank or account already exists for the legal entity." | Open the existing record or correct the identity. |
| CSB-E-003 | VALIDATION | Required master data, identifier, GNL mapping, signatory, allocation, or forecast parameter is missing or invalid. | "Required master data or a related value is incomplete or invalid." | Complete or correct the missing value. |
| CSB-E-004 | VALIDATION | Currency mismatch, or an attempt to change an immutable currency. | "The currency does not match the account or cannot be changed." | Use the account currency or open a new account. |
| CSB-E-005 | DUPLICATE | Statement duplicates an existing statement or does not belong to the account. | "This statement already exists or belongs to another account." | Open the existing statement or correct the account. |
| CSB-E-006 | RECONCILIATION | Statement opening balance does not equal the prior closing balance. | "This statement does not continue from the prior statement." | Import the missing statement or record an approved continuity waiver. |
| CSB-E-007 | VALIDATION | Statement line count or totals do not agree with the header. | "The statement lines do not add up to the reported closing balance." | Correct the statement or obtain a corrected bank statement. |
| CSB-E-008 | POLICY | Statement is not validated, or its period is already open or locked. | "This statement cannot be reconciled in its current state." | Validate the statement or close the open reconciliation. |
| CSB-E-009 | RECONCILIATION | Unmatched line or unposted bank item remains at preparation. | "A statement line is still unexplained." | Match it, create a missing entry, or exclude it with evidence. |
| CSB-E-010 | RECONCILIATION | Adjusted balances differ beyond tolerance. | "The reconciliation does not balance." | Investigate the remaining difference before sign-off. |
| CSB-E-011 | APPROVAL | Segregation or approval requirement is not satisfied. | "The required independent approval is missing." | Obtain approval from an eligible actor. |
| CSB-E-012 | IMMUTABLE | Record is locked, immutable, or reopen is not authorized. | "This record is locked or cannot be reopened." | Use an authorized reopen or post a new adjustment. |
| CSB-E-013 | DUPLICATE | Duplicate business document or posting. | "This document has already been recorded." | Open the existing document or correct the reference. |
| CSB-E-014 | VALIDATION | Instruction, deposit, or entry data is inconsistent, or the movement belongs to a peer module. | "The data is inconsistent or the movement must be settled by its owner." | Correct the total or items, or request the peer settlement link. |
| CSB-E-015 | FUNDS | Available balance and approved overdraft do not cover the payment. | "Insufficient available balance for this payment." | Fund the account, reduce the payment, or record an authorized override. |
| CSB-E-016 | APPROVAL | Payment batch lacks the required approval or dual control. | "This payment batch is not fully approved." | Obtain the missing approval from a distinct approver. |
| CSB-E-017 | MATCH | Return or clearing amount is not linked, exceeds the original, or is in the wrong state. | "The return or clearing does not match a settled item." | Link the correct original or correct the amount. |
| CSB-E-018 | POLICY | Petty-cash float, voucher, or handover violates configuration or evidence rules. | "The petty-cash voucher, float, or handover does not meet policy." | Attach the receipt or handover signature, reduce the amount, or correct the float. |
| CSB-E-019 | FUNDS | Replenishment would exceed the imprest or a second active float exists. | "The replenishment exceeds the imprest or the float already exists." | Change the imprest with approval or use the existing float. |
| CSB-E-020 | APPROVAL | Cash-count variance lacks the required approval or investigation. | "The cash-count variance needs a higher approval." | Obtain the Finance Manager approval and record the investigation. |
| CSB-E-021 | POLICY | Cash movement attempted while a count is open. | "Cash movements are frozen while a count is in progress." | Complete or reject the count before posting. |
| CSB-E-022 | COMPLIANCE | Suspense or stale item lacks an owner, evidence, or write-off authority. | "This item cannot be cleared without an owner and authority." | Assign an owner, attach evidence, or obtain approval. |
| CSB-E-023 | RATE | Required exchange rate is missing or stale. | "The exchange rate is not available for this date." | Publish or approve a rate, or use the permitted fallback. |
| CSB-E-024 | PERIOD | Posting date is in a period that does not accept the journal, or the ledger rejected it. | "The accounting period does not accept this posting." | Change the date, reopen with authority, or correct the journal. |
| CSB-E-025 | MATCH | Match is ambiguous, conflicting, or already active. | "The match is ambiguous or already in use." | Resolve the competing candidates or unmatch first. |

## 5. Algorithms

The algorithms below are normative business procedures. They use the pseudocode conventions of this
specification: `LET`, `IF/THEN/ELSE`, `FOR EACH`, `RETURN`, `RAISE`; money keeps its currency and is
rounded only at the stated point with `ROUND_HALF_UP`.

### 5.1 CSB-ALG-001 — Validate a bank statement

```text
ALGORITHM CSB-ALG-001 — Validate a bank statement

INPUT:
  statement: BankStatement with header and lines
  prior_statement: BankStatement or NULL      // latest non-superseded for the account
  code_map: map<bank_transaction_code, mapped_transaction_type>
  continuity_required: bool
OUTPUT:
  validated_statement: BankStatement in Validated status
  line_classifications: list<{line_id, mapped_transaction_type, unknown_code}>

PRECONDITIONS:
  - statement.account exists and is Active or Suspended
  - statement.currency is a supported currency
POSTCONDITIONS:
  - statement.status = Validated OR the algorithm raises a business error
  - SUM(line.amount) for credits and debits is recorded on the header
  - every line has a mapped_transaction_type, UNKNOWN when the code is not mapped

STEPS:
  1. IF statement.currency <> statement.account.currency THEN RAISE CSB-E-004
  2. IF statement.period_start > statement.period_end THEN RAISE CSB-E-007
  3. LET credits := SUM(line.amount WHERE line.direction = CREDIT)
     LET debits  := SUM(line.amount WHERE line.direction = DEBIT)
     LET computed_closing := statement.opening_balance + credits - debits
  4. IF computed_closing <> statement.closing_balance THEN RAISE CSB-E-007
  5. IF continuity_required AND prior_statement IS NOT NULL
       AND statement.opening_balance <> prior_statement.closing_balance
     THEN RAISE CSB-E-006
  6. LET duplicate := EXISTS existing statement
       WHERE existing.bank_account_id = statement.bank_account_id
         AND existing.fingerprint = statement.fingerprint
         AND existing.status <> Rejected
     IF duplicate THEN RAISE CSB-E-005
  7. FOR EACH line IN statement.lines:
       IF line.amount <= 0 THEN RAISE CSB-E-007
       IF line.booking_date < statement.period_start
          OR line.booking_date > statement.period_end THEN RAISE CSB-E-007
       LET classification := code_map[line.bank_transaction_code]
       IF classification IS NULL THEN
         classification := UNKNOWN
         APPEND {line.line_id, UNKNOWN, true} TO line_classifications
       ELSE
         APPEND {line.line_id, classification, false} TO line_classifications
  8. LET statement.total_credits := credits
     LET statement.total_debits := debits
     LET statement.line_count := COUNT(statement.lines)
     LET statement.status := Validated
  9. RETURN statement, line_classifications

ERRORS:
  - CSB-E-004 if the statement or a line currency differs from the account
  - CSB-E-005 if an exact duplicate statement exists
  - CSB-E-006 if opening balance does not continue from the prior statement
  - CSB-E-007 if the header, line totals, line dates, or line amounts are invalid
  - CSB-E-008 if the statement period is already open in another reconciliation

EXAMPLE:
  Statement ST-2026-011 for BA-USD-001, 2026-11-01..2026-11-30:
  opening 79,100.00, credits 26,300.00, debits 21,942.85, closing 83,457.15.
  79,100.00 + 26,300.00 - 21,942.85 = 83,457.15, so step 4 passes; prior closing is
  79,100.00, so step 5 passes; 14 lines are classified and the statement becomes Validated.
  A statement whose closing is 83,457.16 is rejected with CSB-E-007 and remains Imported.
```

### 5.2 CSB-ALG-002 — Select and confirm a one-to-one match

```text
ALGORITHM CSB-ALG-002 — Select and confirm a one-to-one match

INPUT:
  line: StatementLine
  candidates: list<CBRecord or PeerSettlement>   // same account, unmatched
  rules: list<MatchingRule> ordered by priority
  confirm_threshold, suggest_threshold: decimal
OUTPUT:
  decision: {MATCHED, SUGGESTED, NONE} with selected candidate and score
  ranked: list<{candidate_id, score, reasons}>

PRECONDITIONS:
  - line.status IN (Unmatched, Suggested)
  - reconciliation is InProgress
POSTCONDITIONS:
  - if MATCHED, the line and candidate reference one active match
  - if SUGGESTED or NONE, no match is written
  - ranking is deterministic for identical inputs

STEPS:
  0. LET rule := first rule IN rules WHERE rule.active = true AND applies_to(rule, line)
     IF rule IS NULL THEN RETURN {NONE}
  1. LET eligible := candidates WHERE candidate.currency = line.currency
       AND candidate.direction = line.direction
       AND candidate.account_id = line.account_id
       AND ABS(candidate.amount - line.amount) <= rule.amount_tolerance
       AND ABS(candidate.value_date - line.value_date) <= rule.date_window_days
       AND candidate.status IN (Posted, Settled, Cleared)
  2. FOR EACH candidate IN eligible:
       LET score := 0
       IF candidate.amount = line.amount THEN score := score + 40
         ELSE score := score + 25
       score := score + 10                                  // direction already matched
       IF reference_matches(candidate, line, rule.reference_match_mode) THEN
         score := score + 20
       ELSE IF token_overlap(candidate, line) THEN
         score := score + 10
       IF candidate.cheque_number IS NOT NULL
          AND candidate.cheque_number = line.cheque_number THEN score := score + 15
       IF candidate.value_date = line.value_date THEN score := score + 10
         ELSE score := score + 5
       LET similarity := name_similarity(candidate.counterparty, line.counterparty)
       IF similarity >= 0.90 THEN score := score + 5
         ELSE IF similarity >= 0.70 THEN score := score + 3
       APPEND {candidate.id, score, score_reasons} TO ranked
  3. ORDER ranked BY score DESC, ABS(candidate.value_date - line.value_date) ASC,
       candidate.document_number ASC
  4. IF COUNT(ranked) = 0 THEN RETURN {NONE}
  5. LET top := ranked[1]
     LET second := ranked[2] IF EXISTS ELSE NULL
  6. IF top.score >= confirm_threshold
        AND (second IS NULL OR top.score - second.score >= 2) THEN
       LET match := create_match(line, top.candidate, ONE_TO_ONE, top.score)
       RETURN {MATCHED, match}
  7. IF top.score >= suggest_threshold THEN
       RETURN {SUGGESTED, top}
  8. RETURN {NONE}

ERRORS:
  - CSB-E-025 if the top two candidates are within two points (ambiguous)
  - CSB-E-025 if a candidate is already in another active match

EXAMPLE:
  Line: debit 1,250.00 USD, value 2026-11-28, cheque 1041, reference "CHQ 1041",
  counterparty "Northwind Supplies".
  Candidate A: 1,250.00 USD, same date, cheque 1041, exact reference, counterparty 0.95
  -> 40 + 10 + 20 + 15 + 10 + 5 = 100 -> MATCHED.
  Candidate B: 1,250.00 USD, same date, no reference, no cheque, counterparty 0.95
  -> 40 + 10 + 0 + 0 + 10 + 5 = 65 -> SUGGESTED (threshold 60, confirm 90).
  Candidate C: 1,250.00 USD, date +3 days, no reference, counterparty 0.75
  -> 40 + 10 + 0 + 0 + 5 + 3 = 58 -> NONE.
```

### 5.3 CSB-ALG-003 — Build a group match

```text
ALGORITHM CSB-ALG-003 — Build a group match

INPUT:
  statement_group: list<StatementLine>          // same account, currency, direction
  record_pool: list<CBRecord or PeerSettlement>
  rule: MatchingRule                            // match type and grouping attributes
  max_group_size: int                           // configured, 2..10
  amount_tolerance: money
OUTPUT:
  group_match: {members, total, confidence, type} or NONE
  alternatives: list<group candidate>

PRECONDITIONS:
  - every statement line and record is unmatched
  - rule.match_type IN (ONE_TO_MANY, MANY_TO_ONE, MANY_TO_MANY, NET_GROUP)
POSTCONDITIONS:
  - every member is in exactly one active match
  - ABS(group_total - statement_total) <= amount_tolerance
  - group size <= max_group_size

STEPS:
  1. LET S := SUM(statement_group.amount)
  2. IF rule.match_type = ONE_TO_MANY THEN
       LET pool := record_pool WHERE matches_grouping_attributes(rule)
       LET candidates := BOUNDED_SUBSET_SUM(pool, S, amount_tolerance, max_group_size)
       // subsets are searched from 1 to max_group_size members, deterministic order:
       // fewest members first, then earliest value date, then lowest document number
  3. ELSE IF rule.match_type = MANY_TO_ONE THEN
       LET groups := GROUP statement_group BY rule.grouping_attributes
       LET candidates := []
       FOR EACH g IN groups:
         LET record := record_pool WHERE amount within tolerance of SUM(g.amount)
         IF record EXISTS THEN APPEND {g, record} TO candidates
  4. ELSE IF rule.match_type = NET_GROUP THEN
       LET pool := record_pool WHERE matches_grouping_attributes(rule)
       // signed amounts: inflow positive, outflow negative; used for a card settlement
       // reported net of merchant fee; fewest members first, then earliest value date,
       // then lowest document number
       LET candidates := BOUNDED_NET_SUBSET(pool, S, amount_tolerance, max_group_size)
  5. ELSE  // MANY_TO_MANY
       LET groups := GROUP statement_group BY rule.grouping_attributes
       FOR EACH g IN groups:
         LET pool := record_pool WHERE matches_grouping_attributes(rule)
         APPEND BOUNDED_SUBSET_SUM(pool, SUM(g.amount), tolerance, max_group_size)
           TO candidates WITH statement members g
  6. REMOVE candidates whose members are already matched or duplicated
  7. IF COUNT(candidates) = 1 THEN
       LET confidence := 100 IF exact sum ELSE 90
       RETURN {create_group_match(candidates[1]), confidence}
  8. IF COUNT(candidates) > 1 THEN
       RETURN {NONE, alternatives=candidates} AND RAISE CSB-E-025
  9. RETURN {NONE}

ERRORS:
  - CSB-E-025 if more than one candidate group fits, or a member is already matched
  - CSB-E-012 if a statement line belongs to a locked reconciliation

EXAMPLE:
  One statement credit 5,200.00 USD; receipts 3,700.00 and 1,500.00 USD within the date window:
  3,700.00 + 1,500.00 = 5,200.00 -> one group of two, confidence 100.
  One payment 10,000.00 USD; statement debits 6,000.00 and 4,000.00 USD:
  6,000.00 + 4,000.00 = 10,000.00 -> many-to-one group, confidence 100.
  A statement credit 5,200.00 USD with candidates 3,700.00 + 1,499.50 USD and zero tolerance
  produces no group and the line stays unmatched.
```

### 5.4 CSB-ALG-004 — Compute a reconciliation and test sign-off readiness

```text
ALGORITHM CSB-ALG-004 — Compute a reconciliation and test sign-off readiness

INPUT:
  reconciliation: Reconciliation
  statement_lines: list<StatementLine>
  posted_records: list<BankTransaction or PeerSettlement>
  prior_items: list<OutstandingItem>
  tolerance: money
OUTPUT:
  adjusted_bank_balance, adjusted_book_balance, difference, readiness
  blocking_reasons: list

PRECONDITIONS:
  - statement.status = Validated or Reconciling
  - ledger balance is computed in account currency, not functional currency
POSTCONDITIONS:
  - difference = adjusted_bank_balance - adjusted_book_balance
  - readiness = true only if every blocking condition is false

STEPS:
  1. LET L := SUM(posted line.amount WHERE line.bank_account_id = account
       AND line.posting_date <= period_end AND line.status = Posted)
  2. LET S := reconciliation.statement_balance
  3. LET DIT := 0; LET OC := 0
     FOR EACH record IN posted_records WHERE record.status IN (Posted, Reconciled, Settled, Cleared)
         AND record has no active statement match:
       IF record.direction = INFLOW THEN DIT := DIT + record.amount
       ELSE OC := OC + record.amount
  4. LET BCR := 0; LET BDR := 0; LET BEE := 0
     FOR EACH line IN statement_lines WHERE line has no active record match:
       IF line.status = Excluded THEN CONTINUE
       IF line.status = Suspense THEN CONTINUE          // already in BANK_UNRECONCILED
       IF line.classification = BANK_ERROR THEN
         BEE := BEE + line.amount IF line.direction = DEBIT ELSE BEE - line.amount
       ELSE IF line.direction = CREDIT THEN BCR := BCR + line.amount
       ELSE BDR := BDR + line.amount
  5. LET adjusted_bank := S + DIT - OC + BEE
     LET adjusted_book := L + BCR - BDR
     LET difference := adjusted_bank - adjusted_book
  6. LET blocking := []
     IF EXISTS statement line with status Unmatched or Suggested THEN
       APPEND CSB-E-009 TO blocking
     IF BCR <> 0 OR BDR <> 0 THEN APPEND CSB-E-009 TO blocking
     IF ABS(difference) > tolerance THEN APPEND CSB-E-010 TO blocking
     IF EXISTS prior item with no owner OR (age_days > first_threshold AND
        expected_resolution_date IS NULL) THEN APPEND CSB-E-022 TO blocking
     IF EXISTS suspense item above policy threshold THEN APPEND CSB-E-022 TO blocking
  7. RETURN adjusted_bank, adjusted_book, difference, COUNT(blocking) = 0, blocking

ERRORS:
  - CSB-E-009 if a line is unexplained or an unrecorded bank item remains
  - CSB-E-010 if the difference exceeds tolerance
  - CSB-E-022 if an open item lacks ownership or policy compliance

EXAMPLE:
  L = 84,215.40; S = 83,457.15; DIT = 5,200.00; OC = 4,915.25; BCR = 38.50;
  BDR = 12.00; BEE = +500.00.
  adjusted_bank = 83,457.15 + 5,200.00 - 4,915.25 + 500.00 = 84,241.90.
  adjusted_book = 84,215.40 + 38.50 - 12.00 = 84,241.90.
  difference = 0.00, but BCR and BDR are non-zero, so readiness is false with CSB-E-009.
  After posting the 38.50 interest and 12.00 fee, L = 84,241.90, BCR = BDR = 0,
  difference = 0.00, and readiness is true.
```

### 5.5 CSB-ALG-005 — Create a missing entry from a statement line

```text
ALGORITHM CSB-ALG-005 — Create a missing entry from a statement line

INPUT:
  line: StatementLine
  transaction_type: enum(DEPOSIT|WITHDRAWAL|BANK_CHARGE|INTEREST_INCOME|INTEREST_EXPENSE|
                          DIRECT_DEBIT|STANDING_ORDER|SUSPENSE|BANK_ERROR)
  counterparty_purpose: configured purpose or NULL
  posting_date: date
  approver: actor
OUTPUT:
  transaction: BankTransaction
  journal_id: uuid or NULL
  line_status: enum(PostedAsNew|Suspense|Excluded)

PRECONDITIONS:
  - line.status = Unmatched or Suggested
  - line is not owned by a peer settlement
  - posting period accepts CSB journals
POSTCONDITIONS:
  - transaction is Posted and linked to the line, OR the line is Suspense/Excluded
  - no principal journal is posted for a peer-owned movement
  - the reconciliation difference is recalculated

STEPS:
  1. IF line has a peer settlement reference (ACP, ACR, PYR, PDC) THEN
       RAISE CSB-E-014   // ask the peer to post its principal journal
  2. IF transaction_type = BANK_ERROR THEN
       LET line_status := Excluded
       LET transaction := NULL
       RETURN NULL, NULL, Excluded      // memo item only; no journal
  3. IF transaction_type = SUSPENSE THEN
       LET txn := create BankTransaction(DEPOSIT or WITHDRAWAL, source=RECONCILIATION,
                   counterparty_purpose=BANK_UNRECONCILED)
       LET journal := post_journal(txn, T-16 if DEPOSIT else T-27)
       LET line_status := Suspense
       RETURN txn, journal, Suspense
  4. LET txn := create BankTransaction(transaction_type, source=RECONCILIATION,
                amount=line.amount, currency=line.currency, value_date=line.value_date,
                posting_date=posting_date, counterparty_purpose=counterparty_purpose)
  5. approve(txn, approver)
  6. LET journal := post_journal(txn, template_for(transaction_type))
       // if GNL rejects, the transaction remains Approved and the line remains unmatched
  7. create_match(line, txn, ONE_TO_ONE, 100)
  8. RETURN txn, journal, PostedAsNew

ERRORS:
  - CSB-E-014 if the movement is peer-owned
  - CSB-E-024 if the posting period is closed or GNL rejects the journal
  - CSB-E-025 if the line is already matched

EXAMPLE:
  Fee line 12.00 USD: transaction BANK_CHARGE, debit BANK_CHARGES 12.00,
  credit BANK_MAIN 12.00; line becomes PostedAsNew and matched.
  Interest line 38.50 USD: transaction INTEREST_INCOME, debit BANK_MAIN 38.50,
  credit BANK_INTEREST_INCOME 38.50; line becomes PostedAsNew and matched.
  Supplier-payment line: CSB-E-014; ACP is asked to post Dr AP_TRADE / Cr BANK_MAIN and
  return the journal reference for matching.
```

### 5.6 CSB-ALG-006 — Build the cash position and available balance

```text
ALGORITHM CSB-ALG-006 — Build the cash position and available balance

INPUT:
  accounts: list<BankAccount> for the legal entity
  as_of: datetime
  policy: enum(CONSERVATIVE|BANK_REPORTED|BOOK)
  holds[account], minimum[account], overdraft[account]
  rates: map<currency, 1 account currency = rate functional>
  balance_freshness_hours: int                // default 24
OUTPUT:
  position: CashPosition with lines and totals
  stale_flags: list<{account_id, reason}>

PRECONDITIONS:
  - every account has a book balance in account currency
  - every non-functional currency has a published rate or the algorithm raises
POSTCONDITIONS:
  - total_available = SUM(ROUND_HALF_UP(line.available * line.rate, minor(functional)))
  - no two currencies are added without conversion

STEPS:
  1. FOR EACH account IN accounts:
       LET L := book_balance(account)
       LET B := latest_statement_balance(account)       // NULL for cash accounts
       LET H := holds[account] DEFAULT 0
       LET M := minimum[account] DEFAULT 0
       LET O := overdraft[account] DEFAULT 0
       LET book_basis := L - H - M
       LET bank_basis := B - H - M IF B IS NOT NULL ELSE book_basis
       LET available :=
         MIN(book_basis, bank_basis) IF policy = CONSERVATIVE
         ELSE bank_basis IF policy = BANK_REPORTED
         ELSE book_basis
       LET net := MIN(L, B) IF B IS NOT NULL ELSE L
       LET undrawn := MAX(0, O - MAX(0, -net))
       LET rate := rates[account.currency] IF EXISTS ELSE RAISE CSB-E-023
       APPEND {account, L, B, H, M, available, rate,
               functional_available=ROUND_HALF_UP(available * rate, minor(functional)),
               functional_book=ROUND_HALF_UP(L * rate, minor(functional)),
               functional_bank=ROUND_HALF_UP(B * rate, minor(functional)) IF B IS NOT NULL,
               liquidity=available + undrawn} TO lines
       IF B IS NULL THEN APPEND {account, "no bank statement"} TO stale_flags
       ELSE IF B.reported_at < as_of - balance_freshness_hours THEN
         APPEND {account, "bank balance older than freshness"} TO stale_flags
  2. LET total_book := SUM(line.functional_book)
     LET total_bank := SUM(line.functional_bank WHERE line.functional_bank IS NOT NULL)
     LET total_holds := SUM(ROUND_HALF_UP(line.H * line.rate, minor(functional)))
     LET total_min := SUM(ROUND_HALF_UP(line.M * line.rate, minor(functional)))
     LET total_available := SUM(line.functional_available)
     LET total_liquidity := SUM(line.liquidity)
  3. RETURN position, stale_flags

ERRORS:
  - CSB-E-023 if a required rate is missing or stale
  - CSB-E-015 if a caller uses the available balance for a payment that exceeds it

EXAMPLE:
  USD account: L 84,241.90, B 83,457.15, H 2,000.00, M 10,000.00, O 50,000.00
  -> available 71,457.15, liquidity 121,457.15.
  EUR account: L 50,000.00, B 50,120.00, M 5,000.00, rate 1.0850
  -> available 45,000.00, functional 48,825.00.
  GBP account: L 12,500.00, B 12,500.00, H 1,500.00, rate 1.2650
  -> available 11,000.00, functional 13,915.00.
  Petty cash: L 3,000.00, M 3,000.00 -> available 0.00.
  Cash office: L 1,250.00 -> available 1,250.00.
  Totals in functional USD: book 158,554.40, bank 157,899.85, holds 3,897.50, minimum 18,425.00,
  available 135,447.15.
```

### 5.7 CSB-ALG-007 — Generate and deduplicate a cash forecast

```text
ALGORITHM CSB-ALG-007 — Generate and deduplicate a cash forecast

INPUT:
  legal_entity, horizon_start, horizon_end, scenario
  opening_available: money in functional currency
  ar_open_items, ap_open_items, pr_commitments, pdc_items, standing_orders,
  direct_debits, manual_commitments
  collection_factor[aging_bucket], payment_lag_days
  scenario_multipliers {inflow, outflow}
OUTPUT:
  forecast: CashForecast with items and buckets
  exclusions: list<{source_ref, reason}>

PRECONDITIONS:
  - opening_available is provided from a confirmed cash position or an approved manual balance
  - horizon_start <= horizon_end
POSTCONDITIONS:
  - every included settlement_link contributes at most one item
  - SUM(item.amount) equals SUM(bucket.inflows) - SUM(bucket.outflows)
  - every excluded item has a reason

STEPS:
  1. LET candidates := []
  2. FOR EACH ar IN ar_open_items:
       IF ar.status = Settled THEN exclude(SETTLED)
       IF ar.status = WrittenOff THEN exclude(WRITTEN_OFF)
       IF ar.status = Disputed THEN exclude(DISPUTED)
       LET date := ar.promised_date IF EXISTS ELSE ar.due_date
       LET factor := collection_factor[age_bucket(ar.due_date, horizon_start)]
       APPEND {source=ACR, source_ref=ar.id, date, direction=INFLOW,
               amount=ROUND_HALF_UP(ar.outstanding * factor, minor), confidence=factor,
               settlement_link=ar.id, priority=50} TO candidates
  3. FOR EACH ap IN ap_open_items:
       LET date := ap.scheduled_pay_date IF EXISTS ELSE ap.due_date + payment_lag_days
       APPEND {source=ACP, source_ref=ap.id, date, direction=OUTFLOW,
               amount=ap.outstanding, confidence=100, settlement_link=ap.id, priority=50}
  4. FOR EACH pr IN pr_commitments:
       APPEND {source=PYR, source_ref=pr.run_id, date=pr.pay_date, direction=OUTFLOW,
               amount=pr.net_total, confidence=100, settlement_link=pr.run_id, priority=50}
  5. FOR EACH pdc IN pdc_items:
       APPEND {source=PDC, source_ref=pdc.cheque_id,
               date=pdc.maturity_date, direction=IF pdc.direction=RECEIVED THEN INFLOW ELSE OUTFLOW,
               amount=pdc.amount, confidence=100, settlement_link=pdc.settlement_link,
               priority=100}
  6. FOR EACH schedule IN standing_orders + direct_debits:
       APPEND each occurrence inside the horizon with source and settlement_link,
       confidence=100, priority=100
  7. FOR EACH manual IN manual_commitments:
       APPEND with confidence, settlement_link=manual.id, priority=80
  8. FOR EACH item IN candidates:
       IF item.date < horizon_start OR item.date > horizon_end THEN
         exclude(OUT_OF_HORIZON)
       ELSE IF item.settlement_link IS NOT NULL THEN
         LET winner := candidate with the same settlement_link and highest priority
           (tie: earliest date, then lowest source_ref)
         IF item <> winner THEN exclude(LINKED_DUPLICATE)
  9. FOR EACH internal transfer between two included accounts:
       exclude both legs with INTERNAL_TRANSFER
 10. FOR EACH included item:
       LET amount := ROUND_HALF_UP(item.amount * multiplier(item.direction), minor)
       APPEND ForecastItem with included=true
 11. FOR EACH bucket IN horizon buckets:
       LET inflows := SUM(included INFLOW items dated in bucket)
       LET outflows := SUM(included OUTFLOW items dated in bucket)
       LET closing := previous closing + inflows - outflows
       APPEND {bucket, inflows, outflows, net, closing}
 12. RETURN forecast, exclusions

ERRORS:
  - CSB-E-023 if a foreign-currency source amount cannot be converted
  - CSB-E-003 if an item has no source reference or an invalid date

EXAMPLE:
  Opening 135,447.15 USD. Week 1: ACR 18,000.00 (100%), PDC 12,000.00, ACR 7,500.00 (90%)
  -> inflows 36,750.00; ACP 9,500.00 + 4,250.00, PYR 22,000.00, standing order 8,000.00
  -> outflows 43,750.00; net -7,000.00; closing 128,447.15.
  The 12,000.00 ACR invoice settled by the PDC is excluded as LINKED_DUPLICATE; the cheque
  maturity is included once. Week 2 closes at 114,827.15, week 3 at 126,527.15, week 4 at
  112,487.15.
```

### 5.8 CSB-ALG-008 — Replenish a petty-cash float

```text
ALGORITHM CSB-ALG-008 — Replenish a petty-cash float

INPUT:
  float: PettyCashFloat
  count: CashCount in Approved or Posted status
  vouchers: list<PettyCashVoucher> approved and unreimbursed
  funding_account: BankAccount
  postings: journal poster
OUTPUT:
  replenishment: Transfer or NONE
  variance_journal: journal_id or NULL
  float_status: Active

PRECONDITIONS:
  - float.status IN (Active, Replenishing)
  - count.cash_account_id = float.cash_account_id
  - count.variance is already approved and posted (or is zero)
POSTCONDITIONS:
  - float.current_book_balance = float.imprest_amount
  - replenishment amount = imprest - counted cash, or 0 when counted >= imprest
  - expenses are recognized once (at voucher posting), never again at replenishment

STEPS:
  1. IF count.status NOT IN (Approved, Posted) THEN RAISE CSB-E-018
  2. IF count.variance <> 0 AND count.journal_id IS NULL THEN RAISE CSB-E-020
  3. LET counted := count.counted_amount
     LET spent := float.imprest_amount - counted
     LET threshold := ROUND_HALF_UP(float.imprest_amount
                       * float.replenishment_threshold_percent / 100, minor)
  4. IF counted > float.imprest_amount THEN
       LET excess := counted - float.imprest_amount
       post_transfer(from=float.cash_account, to=funding_account, amount=excess)
       LET replenishment := NONE
  5. ELSE IF spent >= threshold OR period_end_replenishment_due() THEN
       LET amount := float.imprest_amount - counted
       IF amount > float.imprest_amount THEN RAISE CSB-E-019
       approve(replenishment)
       post_journal(T-22: debit PETTY_CASH, credit BANK_MAIN, amount)
       LET replenishment := transfer record
  6. ELSE
       LET replenishment := NONE
  7. LET float.current_book_balance := float.imprest_amount
     LET float.status := Active
  8. RETURN replenishment, variance_journal, float.status

ERRORS:
  - CSB-E-018 if the count is not approved or the float is not active
  - CSB-E-019 if the replenishment would exceed the imprest or the funding account is invalid
  - CSB-E-020 if a variance is not approved

EXAMPLE:
  Imprest 3,000.00; vouchers 2,450.00; expected cash 550.00; counted 540.00;
  shortage 10.00 posted (Dr CASH_OVER_SHORT / Cr PETTY_CASH); threshold 30% = 900.00;
  spent = 3,000.00 - 540.00 = 2,460.00 >= 900.00; replenishment 2,460.00
  (Dr PETTY_CASH / Cr BANK_MAIN); float returns to 3,000.00.
  Expense recognized: 2,450.00 vouchers + 10.00 shortage = 2,460.00 = bank outflow.
```

### 5.9 CSB-ALG-009 — Count cash and post the variance

```text
ALGORITHM CSB-ALG-009 — Count cash and post the variance

INPUT:
  account: BankAccount type CASH or PETTY_CASH
  count_type, count_datetime, counted_by, witnessed_by
  denominations: list<{value, type, count}>
  expected_balance: money at the count cut-off
  tolerance: money
  approver: actor
OUTPUT:
  count: CashCount
  journal_id: uuid or NULL
  account_frozen: bool

PRECONDITIONS:
  - no other Draft or Submitted count exists for the account
  - counted_by <> witnessed_by
POSTCONDITIONS:
  - counted_amount = SUM(value * count)
  - variance = counted_amount - expected_balance
  - account is frozen while status IN (Draft, Submitted)
  - variance is posted before the account is unfrozen

STEPS:
  1. freeze_movements(account)
  2. LET counted := 0
     FOR EACH d IN denominations:
       IF d.count < 0 OR d.value <= 0 THEN RAISE CSB-E-020
       LET extended := d.value * d.count
       APPEND denomination line
       counted := counted + extended
  3. LET variance := counted - expected_balance
     LET direction := OVER IF variance > 0 ELSE SHORT IF variance < 0 ELSE NONE
  4. create CashCount(status=Submitted)
  5. IF approver IS NULL THEN RAISE CSB-E-020
     IF ABS(variance) > tolerance THEN
       require a Finance Manager, Controller, or CFO approver and an investigation note
       IF approver.role NOT IN (Finance Manager, Controller, CFO) THEN RAISE CSB-E-020
  6. LET count.status := Approved
  7. IF variance > 0 THEN
       journal := post(T-19 over: debit CASH_MAIN, credit CASH_OVER_SHORT, variance)
     ELSE IF variance < 0 THEN
       journal := post(T-20 short: debit CASH_OVER_SHORT, credit CASH_MAIN, ABS(variance))
     ELSE journal := NULL
  8. LET count.status := Posted
     unfreeze_movements(account)
  9. RETURN count, journal, false

ERRORS:
  - CSB-E-020 if denominations are invalid or the variance lacks approval
  - CSB-E-021 if a movement is attempted while the count is open
  - CSB-E-024 if the variance journal is rejected by GNL

EXAMPLE:
  Expected 1,250.00; denominations 8x100 + 6x50 + 4x20 + 5x10 + 6x5 + 12x1 = 1,272.00;
  variance +22.00; tolerance 25.00 -> approved by Cash Manager;
  Dr CASH_MAIN 22.00 / Cr CASH_OVER_SHORT 22.00; count Posted; account unfrozen.
  Petty cash: expected 550.00, counted 540.00, variance -10.00 ->
  Dr CASH_OVER_SHORT 10.00 / Cr PETTY_CASH 10.00.
```

### 5.10 CSB-ALG-010 — Execute a payment batch and handle returns

```text
ALGORITHM CSB-ALG-010 — Execute a payment batch and handle returns

INPUT:
  instruction: PaymentInstruction
  execution: PaymentExecution
  approval_policy
  bank_channel or manual file path
  settlement_advices: list<{item_ref, status, amount, value_date, bank_reference, reason}>
OUTPUT:
  execution_status
  peer_advices: list
  events: list

PRECONDITIONS:
  - instruction.idempotency_key is new
  - instruction.total = SUM(instruction.items.amount)
  - execution.status = Created
POSTCONDITIONS:
  - no item is settled more than once
  - settled_amount + returned_amount <= total_amount
  - a return posts a bank-side transit journal and advises the peer
  - CSB posts no principal journal for the peer-owned payment

STEPS:
  1. validate_instruction(instruction)
     IF invalid THEN RAISE CSB-E-014
  2. create execution.items from instruction.items (status Pending)
  3. approve(execution) per policy
     IF approval incomplete THEN RAISE CSB-E-016
  4. LET batch := submit(execution, bank_channel)
     IF batch rejected THEN
       execution.status := Failed
       instruction.status := Validated
       advise peer FAILED
       RETURN
  5. execution.status := Acknowledged; execution.bank_batch_reference := batch.reference
  6. FOR EACH advice IN settlement_advices:
       LET item := execution.items[advice.item_ref]
       IF advice.status = SETTLED THEN
         item.status := Settled; item.bank_reference := advice.bank_reference
         execution.settled_amount := execution.settled_amount + advice.amount
       ELSE IF advice.status = RETURNED THEN
         item.status := Returned; item.return_reason_code := advice.reason
         execution.returned_amount := execution.returned_amount + advice.amount
         create return BankTransaction and post T-13
       ELSE IF advice.status = FAILED THEN
         item.status := Failed
  7. IF all items Settled THEN execution.status := Settled
     ELSE IF some Settled AND some Returned/Failed THEN execution.status := PartiallySettled
     ELSE IF none Settled THEN execution.status := Failed
  8. publish evt.csb.payment.settled with per-item outcomes
  9. advise peer through EXT-CSB-ACP-01 / EXT-CSB-PYR-01 / EXT-CSB-PDC-01
 10. RETURN execution.status, peer_advices, events

ERRORS:
  - CSB-E-013 if the instruction is a replay or the execution was already submitted
  - CSB-E-014 if the instruction data is inconsistent
  - CSB-E-016 if approval or dual control is missing
  - CSB-E-017 if a return does not link to a settled item or exceeds it
  - CSB-E-024 if the return journal period is closed

EXAMPLE:
  Batch 12,800.00 USD: items 1,250.00, 8,400.00, 3,150.00.
  All submitted; advice settles 8,400.00 and 3,150.00 and returns 1,250.00 (reason
  "ACCOUNT_CLOSED"). execution.settled_amount = 11,550.00; returned_amount = 1,250.00;
  status PartiallySettled; return journal Dr BANK_MAIN 1,250.00 / Cr BANK_TRANSIT 1,250.00;
  ACP receives one advice with two settled references and one return, and reopens the
  1,250.00 supplier item.
```

## 6. End-to-End Processes

### 6.1 CSB-PROC-001 — Monthly bank reconciliation and sign-off

| Element | Definition |
|---|---|
| Purpose | Prove that each bank account's ledger balance agrees with the bank statement after timing items, and certify the result before period close. |
| Actors | Bank Reconciliation Accountant (preparer), Reconciliation Reviewer, Cash Manager / Treasurer (escalation and reopen). |
| Trigger | A complete statement for the period, or the period-end reconciliation calendar. |
| Inputs | Validated statement, posted bank transactions and peer settlements, prior open items, matching rules, suspense items. |

**Steps**

1. Import or enter the statement (CSB-FR-026, CSB-FR-027) and validate it (CSB-FR-028). A
   failed continuity or total check stops the process.
2. Confirm that every peer settlement expected in the period has a peer journal reference. Missing
   peer journals are requested through the settlement advice before reconciliation preparation.
3. Start the reconciliation (CSB-FR-030). The statement and lines lock against edit, and prior open
   items are carried forward once.
4. Run auto-match (CSB-FR-031), then group match (CSB-FR-032), then manual match for the remainder
   (CSB-FR-033). Every match records actor, time, rule, score, and members.
5. Create missing entries for CSB-owned bank items (CSB-FR-034): charges, interest, direct debits,
   standing orders, and unidentified items. Peer-owned movements are sent back to the peer; CSB does
   not post a principal journal for them.
6. Reconcile outstanding items (CSB-FR-035). Deposits in transit, outstanding cheques, unrecorded
   bank credits and debits, bank errors, and suspense items are computed from their sources and
   aged.
7. Investigate every difference. A bank error remains a memo item until the bank corrects it; a
   stale item follows CSB-FR-039; an unidentified item follows CSB-FR-054 or CSB-FR-055.
8. Prepare the reconciliation. Preparation is blocked while any line is unexplained, any unposted
   bank credit or debit remains, the difference exceeds tolerance, or an open item lacks an owner
   or expected resolution date.
9. The reviewer independently examines the statement, matches, journals, open items, and evidence,
   then signs off (CSB-FR-036). The preparer cannot sign off.
10. On sign-off, the statement and reconciliation lock, `evt.csb.reconciliation.completed` is
    published, and the period-close gate for the account is satisfied.

**Controls:** preparer and reviewer segregation; dual review of manual statements; zero-difference
tolerance; stale-item escalation; sign-off evidence retained with statement balance, ledger balance,
difference, and reviewer identity.

**Outputs:** signed-off reconciliation, locked statement, updated open-item aging, reconciliation
event, and audit evidence.

**Exceptions:** statement not received (manual entry with independent review); bank correction
(reopen and re-sign); peer journal missing (request peer, keep item open); unreconciled difference
(reject sign-off and escalate); account closure attempted with open items (blocked).

### 6.2 CSB-PROC-002 — Payment run execution

| Element | Definition |
|---|---|
| Purpose | Execute an approved peer payment run, confirm what the bank did, and advise the peer without taking over the peer's settlement decision. |
| Actors | Accounts Payable Specialist or Payroll Specialist (requester), Payment Approver, Payment Operator, Cash Manager / Treasurer (override). |
| Trigger | A peer payment proposal or payroll commitment ready for payment. |
| Inputs | Payment instruction, bank account, value date, items, approval reference, available balance. |

**Steps**

1. The peer sends a payment instruction through `EXT-ACP-CSB-01` or `EXT-PYR-CSB-01` with a unique
   idempotency key and its approval reference.
2. CSB accepts the instruction (CSB-FR-017), validates account, currency, total, and item count, and
   creates an execution in `Created` status. A replay returns the original execution.
3. CSB validates the batch (CSB-FR-018): account active, beneficiary data complete, available balance
   or approved overdraft sufficient, approval matrix satisfied, and submitter not the sole approver
   above the dual-control threshold.
4. The Payment Operator submits the batch (CSB-FR-019) through the bank channel or a manual file and
   records the bank batch reference and submission evidence.
5. The bank acknowledges the batch; CSB records `Acknowledged`.
6. Settlement advices or statement lines are matched to items (CSB-FR-020). Full settlement,
   partial settlement, failure, and return are recorded per item.
7. Returns follow CSB-FR-021: the bank-side leg posts through `BANK_TRANSIT`, the peer is advised,
   and the peer reopens its liability. CSB posts no principal journal.
8. `evt.csb.payment.settled` is published with per-item outcomes, and the peer receives the
   settlement advice.

**Controls:** dual control above threshold; submitter cannot be sole approver; idempotent
instruction; available-balance test before release; bank reference retained; return reason retained;
no duplicate settlement.

**Outputs:** settled, partially settled, failed, or returned execution; peer advice; settlement event;
audit trail.

**Exceptions:** insufficient available balance (hold, fund, or override); bank rejection (execution
`Failed`, instruction returned for correction); duplicate instruction (original returned); return
after settlement (transit journal and peer advice); bank acknowledgement missing (execution remains
`SentToBank` and is investigated, never resubmitted blindly).

### 6.3 CSB-PROC-003 — Receipt, deposit, and clearing

| Element | Definition |
|---|---|
| Purpose | Move customer and cheque receipts from the business into the bank, confirm clearing, and advise the receivable owner. |
| Actors | Cashier, Accounts Receivable Specialist, Post-Dated Cheque Administrator, Bank Reconciliation Accountant. |
| Trigger | Cash or cheques received, a card settlement, or a PDC maturity. |
| Inputs | Receipt batch, deposit slip, bank account, method, items, merchant fee where applicable. |

**Steps**

1. The peer or cashier supplies the deposit batch through `EXT-ACR-CSB-01`, `EXT-PDC-CSB-01`, or manual
   entry.
2. CSB records the batch (CSB-FR-023), checks item sum and currency, and stores the method, deposit
   date, value date, and references. A peer-owned batch receives no CSB principal journal.
3. The cashier banks the funds and records the deposit evidence; the batch moves to `Deposited`.
4. The bank credit is matched to the batch and clearing is confirmed (CSB-FR-024). A partial clearing
   records cleared and returned items separately.
5. A returned cheque or chargeback follows CSB-FR-011: the bank-side leg posts through
   `BANK_TRANSIT`, the peer is advised, and the peer reopens the receivable or cheque.
6. `evt.csb.receipt.settled` is published and the peer receives `EXT-CSB-ACR-01` or `EXT-CSB-PDC-01`.
7. Card settlements post the merchant fee to `BANK_CHARGES` against the bank account; the gross
   receipt remains the peer's posting.

**Controls:** deposit batch totals; dual review of manual deposits; clearing evidence; returned-item
aging; no revenue recognition before clearing where policy requires it.

**Outputs:** cleared or partially cleared deposit, peer advice, receipt event, fee journal, audit
evidence.

**Exceptions:** deposit not credited (in transit, investigate); partial clearing (split cleared and
returned); card fee mismatch (investigate before posting); unidentified credit (CSB-FR-025).

### 6.4 CSB-PROC-004 — Petty-cash replenishment

| Element | Definition |
|---|---|
| Purpose | Restore a petty-cash float to its imprest after approved disbursements, with expense recognition and variance control. |
| Actors | Petty Cash Custodian, Cash Manager / Treasurer, Cashier. |
| Trigger | The float reaches its replenishment threshold, period end, or a custodian request. |
| Inputs | Approved vouchers, current count, funding bank account, imprest, threshold. |

**Steps**

1. The custodian presents the float for a count (CSB-FR-051); the count is witnessed and records every
   denomination.
2. The count is compared with the expected balance. A variance is approved and posted (CSB-FR-052)
   before replenishment.
3. CSB computes replenishment as `imprest − counted cash` (CSB-CALC-004) and checks that it does not
   exceed the imprest.
4. The Cash Manager approves the replenishment; the cashier transfers the amount from the funding
   bank account to the petty-cash account (CSB-FR-048, T-22).
5. The float balance returns to the imprest and status returns to `Active`. Vouchers remain attached
   to the float as expense evidence.
6. If counted cash exceeds the imprest, the overage is posted and the excess is returned to the bank;
   the imprest is not increased without an approved float change.

**Controls:** receipt per voucher; voucher limit; custodian and approver separation; count before
replenishment; variance approval; imprest conservation; no expense posting at replenishment.

**Outputs:** replenishment transfer, variance journal, restored float, updated voucher register.

**Exceptions:** missing receipt (voucher rejected); count variance above tolerance (Finance Manager
approval and investigation); over-replenishment attempt (CSB-E-019); custodian absent (handover
count).

### 6.5 CSB-PROC-005 — Cash count and variance

| Element | Definition |
|---|---|
| Purpose | Verify physical cash, explain differences, post the overage or shortage, and restore control of the account. |
| Actors | Counter, witness, Cash Manager / Treasurer, Finance Manager above tolerance. |
| Trigger | Schedule, period end, handover, surprise instruction, or a risk indicator. |
| Inputs | Cash account, count type, denominations, expected book balance at cut-off, evidence. |

**Steps**

1. Freeze cash movements on the account at the count start (CSB-FR-051).
2. Count every denomination and record the count; the witness confirms the physical count.
3. Calculate the counted total and variance (CSB-CALC-005). A variance within tolerance is approved by
   the Cash Manager; above tolerance it requires a Finance Manager and an investigation note
   (CSB-FR-052).
4. Post the variance (T-19 for an overage, T-20 for a shortage): an overage debits cash and credits
   `CASH_OVER_SHORT`; a shortage debits
   `CASH_OVER_SHORT` and credits cash.
5. A zero variance posts no journal. A rejected count requires a recount with a new expected balance
   if movements occurred.
6. The count is `Posted`, movements are unfrozen, and evidence is retained.

**Controls:** counter, witness, and approver are distinct; surprise counts are unannounced; movements
frozen; variance tolerance and escalation; recount evidence.

**Outputs:** posted count, variance journal where applicable, control incident where access was
refused.

**Exceptions:** refused access (incident and escalation); unexplained large variance (investigation,
possible fraud case); count during a system outage (manual evidence, posted after service restoration
with dual approval).

### 6.6 CSB-PROC-006 — Weekly cash forecast

| Element | Definition |
|---|---|
| Purpose | Give management a reliable short-term view of liquidity from open receivables, payables, payroll, cheques, and known commitments. |
| Actors | Cash Manager / Treasurer, Accounts Receivable and Accounts Payable specialists (inputs), Auditor (read). |
| Trigger | Weekly forecast cycle or a liquidity event. |
| Inputs | Opening available balance, ACR and ACP open items, PYR commitments, PDC maturities, standing orders, direct debits, manual commitments, collection factors. |

**Steps**

1. Confirm the opening available balance from a current cash position; a stale or missing bank balance
   must be resolved or explicitly marked.
2. Build candidate forecast items from each enabled source and assign a settlement link (CSB-FR-043).
3. Remove double counts (CSB-FR-044): a PDC replaces its linked invoice; a payment instruction
   replaces its linked payable; a payroll net-pay instruction replaces the payroll commitment;
   internal transfers are removed; settled, written-off, and disputed items are excluded.
4. Apply collection factors to receivables and payment lag to payables; apply the scenario
   multiplier (CSB-FR-045).
5. Bucket by week or month and calculate closing balances (CSB-CALC-007).
6. Review the top variances against the prior forecast, save the version, and approve the forecast.
7. Publish the forecast and the variance explanations; the prior approved version is not overwritten.

**Controls:** opening balance confirmed; every exclusion has a reason; scenario assumptions visible;
saved versions; variance threshold and explanation.

**Outputs:** approved or draft forecast, exclusion list, variance report, liquidity view.

**Exceptions:** missing peer data (use last confirmed snapshot and mark the forecast partial); missing
rate (block consolidation); large variance (owner and explanation required).

### 6.7 CSB-PROC-007 — Intercompany funding

| Element | Definition |
|---|---|
| Purpose | Move principal between legal entities, record the intercompany receivable and payable, and keep the bank movement and intercompany evidence linked. |
| Actors | Cash Manager / Treasurer, Payment Approver, entity controllers (confirmation). |
| Trigger | Treasury funding decision, cash sweep, or an intercompany loan drawdown. |
| Inputs | Payer and receiver legal entities, accounts, principal, currencies, value date, funding agreement, interest terms reference. |

**Steps**

1. Confirm that both legal entities and accounts are active and that the funding agreement and
   approval are recorded.
2. Create the funding transfer (CSB-FR-016) with one funding group identifier.
3. Post the payer leg: debit `INTERCOMPANY_RECEIVABLE`, credit bank (T-24 out).
4. Post the receiver leg: debit bank, credit `INTERCOMPANY_PAYABLE` (T-25 in). Each ledger uses its
   own period and its own spot rate where currencies differ.
5. Confirm both legs posted. If one leg fails, the transfer remains `InTransit`, the posted leg is
   retained, and an incident is raised; do not post a second receiver leg manually.
6. Publish the completion event and send confirmations to both entity controllers.
7. Reconcile the intercompany balances at period end; interest accrual and elimination are outside CSB.

**Controls:** dual approval above threshold; both-leg confirmation; funding group linkage; FX rate
evidence per entity; no one-sided completion.

**Outputs:** completed transfer, two linked journals, intercompany evidence, confirmation.

**Exceptions:** one ledger closed (hold, complete next period); rate missing (block); receiver account
inactive (reject before outflow); partial posting (incident and manual review, never duplicate).

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: GNL; its outbound journal contract is defined in §7.3 and §7.6, and its
inbound posted-balance inquiry is defined in §7.2, with local stubs in §7.7 and conformance scenarios
in §7.8. Optional peers: MCR, ACP, ACR, PYR, PDC, and external bank feeds/statement sources;
their local contracts are in §7.2 and §7.3, and every degraded mode is defined in §7.7. No normative
statement in this document depends on reading another module's specification or a project-internal guidance document.

**What CSB owns.** Banks, bank and cash accounts, account signatories and limits, bank statements and
statement lines, CSB-owned bank and cash transactions, transfers, payment execution records, receipt
deposit records, reconciliations, reconciling and outstanding items, matching rules, cash positions,
cash forecasts, petty-cash floats and vouchers, cash counts, bank charges, suspense items, and
sign-offs. CSB writes only these records.

**What CSB reads or snapshots.** Legal entities and ledgers, chart of accounts and account purposes,
periods, currencies and exchange rates, business-partner identity, posted bank-account lines and
balances, peer payment and receipt instructions, peer settlement links, payroll net-pay instructions,
and cheque details. CSB stores the
identifiers and the values needed as evidence; it never writes the peer's records.

**Boundary rules.**

1. CSB owns **bank and cash accounts, statements, reconciliation, and cash execution records**.
2. ACP, ACR, PYR, and PDC own their **liabilities, receivables, payroll obligations, and cheque
   instruments**, and they request execution or confirmation. They decide whether an invoice is paid
   or a receipt is applied; CSB does not.
3. CSB **confirms bank settlement**; it does not decide invoice settlement, discount, withholding, or
   payroll correctness.
4. The peer that owns a settlement posts its **principal journal** (for example ACP posts
   `Dr AP_TRADE / Cr BANK_MAIN` for a supplier payment). CSB records the bank movement, confirms it,
   and posts only CSB-owned ancillary effects (charges, interest, FX on CSB transfers, returns through
   `BANK_TRANSIT`, cash counts, petty cash, suspense, reconciliation adjustments).
5. A return, bounce, or recall posts the **bank side** through `BANK_TRANSIT`; the peer clears transit
   when it reopens its item. CSB never posts to a peer's trade control account.
6. A peer may read CSB's account, statement, and settlement data through the contracts in §7.3; it may
   not change CSB's records directly.

| Peer | Classification | What CSB needs | What CSB provides | Degraded mode |
|---|---|---|---|---|
| GNL | Required | Journal acceptance, account-purpose resolution, period status, posted bank-account lines and balance | Balanced journal requests; CSB source event identifiers; reconciliation balance inquiry | §7.7.1 |
| MCR | Optional | Currency metadata, spot rates, rate evidence | FX exposure and account-currency balances for revaluation input | §7.7.2 |
| ACP | Optional | Supplier payment instruction and approval reference | Settlement, partial settlement, failure, and return advice | §7.7.3 |
| ACR | Optional | Customer receipt and deposit advice | Clearing, partial clearing, and return advice | §7.7.4 |
| PYR | Optional | Net-pay instruction | Payroll payment settlement and return advice | §7.7.5 |
| PDC | Optional | Cheque deposit, clearing, and bounce instruction | Cheque deposit, clearing, bounce, and return advice | §7.7.6 |
| BANKFEED | Optional | Statement content and payment submission acknowledgement | Import result and payment submission | §7.7.7 |

### 7.2 Required Inbound Interfaces

This module has one Required inbound interface, `EXT-CSB-GNL-02`, which reads the posted lines and
account-currency balance of a bank or cash ledger account for the reconciliation snapshot. The
remaining inbound interfaces are Optional. Each has a local contract and a stub, so CSB can be accepted
with the GNL stub and no optional peer present. A peer request is a business request; it does not
transfer ownership of the peer's document.

#### EXT-CSB-GNL-02 — Read posted bank-account lines and balance (v1.0.0)

- **Direction:** Inbound response to a CSB inquiry (GNL → CSB); CSB requests the posted lines and balance.
- **Dependency:** Required.
- **Owner:** GNL owns the journal lines and the account balance; CSB takes a reconciliation snapshot.
- **Purpose:** Supply the account-currency posted lines and closing balance of the bank or cash ledger
  account at the reconciliation date.
- **Trigger:** Start of a reconciliation or an explicit balance refresh before preparation.
- **Request:**

```json
{
  "inquiry_id": "uuid",
  "ledger_id": "uuid",
  "bank_account_id": "uuid",
  "from_date": "2026-11-01",
  "to_date": "2026-11-30",
  "currency": "USD"
}
```

- **Response:**

```json
{
  "inquiry_id": "uuid",
  "ledger_id": "uuid",
  "bank_account_id": "uuid",
  "currency": "USD",
  "opening_balance": {"amount": "0.00", "currency": "USD"},
  "closing_balance": {"amount": "84215.40", "currency": "USD"},
  "as_of_date": "2026-11-30",
  "lines": [
    {"journal_id": "uuid", "posting_date": "2026-11-01", "source_module": "CSB",
     "source_document_id": "uuid", "debit": "79100.00", "credit": "0.00",
     "transaction_currency": "USD", "transaction_amount": "79100.00",
     "exchange_rate": "1.000000", "dimensions": {}, "peer_journal_reference": null}
  ]
}
```

*The `lines` array is abbreviated; a conforming response carries every posted line, and the closing
balance equals the opening balance plus debits minus credits in account currency.*

- **Business errors:** CSB-E-003 account is not mapped in the ledger; CSB-E-024 the requested period or
  ledger is not available; CSB-E-001 the account is invalid. The error is returned with the inquiry
  identifier and no partial line set.
- **Idempotency:** Read-only. A repeated `inquiry_id` returns the same snapshot and creates no side
  effect; `inquiry_id` is retained as evidence.
- **Timing:** At reconciliation start; if the inquiry is unavailable, the reconciliation cannot start
  and the statement remains `Validated`.
- **Standalone stub:** Derive the lines and balance from the journals the GNL stub has accepted for
  the account, including fixture lines that represent peer-posted settlements. Return a deterministic
  balance for the same request; reject an unmapped account and an unknown period.
- **Data ownership:** GNL owns the lines and balance. CSB stores the returned snapshot with the
  reconciliation and may not alter it; a later ledger change is a new inquiry and a new reconciliation
  version.
- **Conformance scenarios:**
  1. Request for BA-USD-001 ending 2026-11-30 → closing balance 84,215.40 USD and all posted lines,
     including a peer settlement line with its journal reference.
  2. Account not mapped in the ledger → CSB-E-003; reconciliation remains `NotStarted`.
  3. Replay of the same `inquiry_id` → identical snapshot, no new journal or side effect.

#### EXT-ACP-CSB-01 — Request supplier payment execution (v1.0.0)

- **Direction:** Inbound request (ACP → CSB); CSB responds with an execution result.
- **Dependency:** Optional.
- **Owner:** ACP owns the payment proposal and supplier liability; CSB owns the execution record and
  the bank confirmation.
- **Purpose:** Ask CSB to execute an approved supplier payment batch from a named bank account.
- **Trigger:** ACP releases an approved payment run for execution.
- **Request:**

```json
{
  "instruction_id": "uuid",
  "source_module": "ACP",
  "payment_run_id": "uuid",
  "legal_entity_id": "uuid",
  "bank_account_id": "uuid",
  "payment_method": "CREDIT_TRANSFER",
  "value_date": "2026-12-05",
  "currency": "USD",
  "total_amount": {"amount": "12800.00", "currency": "USD"},
  "items": [
    {"payment_id": "uuid", "supplier_id": "uuid", "payee_name": "Northwind Supplies",
     "beneficiary_account": "****8841", "amount": {"amount": "1250.00", "currency": "USD"},
     "remittance_info": "INV-8841", "cheque_number": null}
  ],
  "approval_reference": "ACP-APR-2026-0912",
  "idempotency_key": "ACP:RUN-2026-112:1"
}
```

*The `items` array is abbreviated; a conforming request carries every item and the stated total equals the sum of all items.*

- **Response:** `{"instruction_id": "uuid", "execution_id": "uuid", "status": "Accepted",
  "rejected_items": []}` or a business error.
- **Business errors:** CSB-E-001 inactive account; CSB-E-004 currency mismatch; CSB-E-013 duplicate
  instruction; CSB-E-014 total or item mismatch.
- **Idempotency:** `instruction_id` plus `idempotency_key` is unique. A replay returns the original
  `execution_id` and creates nothing.
- **Timing:** Accepted synchronously before the value date; a value date before the acceptance date is
  rejected unless a Cash Manager approves the past value date.
- **Standalone stub:** A fixture generator produces a three-item instruction totalling 12,800.00 USD
  (1,250.00, 8,400.00, 3,150.00) for CSB acceptance testing. When ACP is absent, CSB uses manual payment
  confirmation (CSB-FR-022).
- **Data ownership:** CSB stores an immutable snapshot of the instruction and items. It may read the
  ACP payment identifier but must not change ACP's payment, supplier, or liability data.
- **Conformance scenarios:**
  1. New instruction with valid total → execution created in `Created` status; one item per payment.
  2. Replay of the same instruction → same `execution_id`, no second execution.
  3. Stated total 12,800.00 with items summing to 12,750.00 → CSB-E-014, nothing created.

#### EXT-ACR-CSB-01 — Advise customer receipts and deposits (v1.0.0)

- **Direction:** Inbound advice (ACR → CSB); CSB responds with a deposit identifier.
- **Dependency:** Optional.
- **Owner:** ACR owns the customer receipt and receivable; CSB owns the deposit record and bank
  clearing confirmation.
- **Purpose:** Present a receipt batch for deposit and clearing and provide the references needed to
  match the bank credit.
- **Trigger:** ACR records and releases a receipt batch for deposit.
- **Request:**

```json
{
  "advice_id": "uuid",
  "source_module": "ACR",
  "receipt_batch_id": "uuid",
  "legal_entity_id": "uuid",
  "bank_account_id": "uuid",
  "deposit_date": "2026-11-29",
  "value_date": "2026-11-29",
  "currency": "USD",
  "method": "CHEQUE",
  "total_amount": {"amount": "5200.00", "currency": "USD"},
  "items": [
    {"receipt_id": "uuid", "customer_id": "uuid", "customer_name": "Contoso",
     "amount": {"amount": "3700.00", "currency": "USD"}, "reference": "INV-9001",
     "cheque_number": "778812"}
  ],
  "idempotency_key": "ACR:BATCH-2026-1188:1"
}
```

*The `items` array is abbreviated; a conforming request carries every item and the stated total equals the sum of all items.*

- **Response:** `{"advice_id": "uuid", "deposit_id": "uuid", "status": "Recorded",
  "rejected_items": []}` or a business error.
- **Business errors:** CSB-E-001, CSB-E-004, CSB-E-013, CSB-E-014.
- **Idempotency:** `advice_id` plus `idempotency_key`; a replay returns the original `deposit_id`.
- **Timing:** Accepted before or on the deposit date; clearing is confirmed later from the bank.
- **Standalone stub:** A fixture batch of 5,200.00 USD with receipts of 3,700.00 and 1,500.00 USD,
  matching the statement-line group example. When ACR is absent, CSB records manual deposits or
  unidentified receipts.
- **Data ownership:** CSB stores a snapshot of the batch and item references; ACR retains ownership of
  the receipt and its application to invoices.
- **Conformance scenarios:**
  1. Valid batch → deposit `Recorded` with two items and no CSB principal journal.
  2. Replay → original deposit returned, no duplicate.
  3. Item sum 5,100.00 against total 5,200.00 → CSB-E-014.

#### EXT-PYR-CSB-01 — Request payroll net-pay execution (v1.0.0)

- **Direction:** Inbound request (PYR → CSB); CSB responds with an execution result.
- **Dependency:** Optional.
- **Owner:** PYR owns the payroll run and its net-pay liability; CSB owns the execution and bank
  confirmation.
- **Purpose:** Ask CSB to pay employees the committed net pay on the pay date.
- **Trigger:** A payroll run reaches `Committed` and is released for payment.
- **Request:**

```json
{
  "instruction_id": "uuid",
  "source_module": "PYR",
  "payroll_run_id": "uuid",
  "pay_group_id": "uuid",
  "legal_entity_id": "uuid",
  "bank_account_id": "uuid",
  "pay_date": "2026-12-05",
  "currency": "USD",
  "net_total": {"amount": "220000.00", "currency": "USD"},
  "items": [
    {"employee_id": "uuid", "employee_name": "A. Rivera",
     "bank_account_masked": "****5512", "amount": {"amount": "4200.00", "currency": "USD"},
     "reference": "PYR-2026-12"}
  ],
  "approval_reference": "PYR-APR-2026-012",
  "idempotency_key": "PYR:RUN-2026-12:1"
}
```

*The `items` array is abbreviated; a conforming request carries every item and the stated total equals the sum of all items.*

- **Response:** `{"instruction_id": "uuid", "execution_id": "uuid", "status": "Accepted"}`.
- **Business errors:** CSB-E-001, CSB-E-004, CSB-E-013, CSB-E-014, CSB-E-015 (at approval, not
  acceptance).
- **Idempotency:** `instruction_id` plus `idempotency_key`; replay returns the original execution.
- **Timing:** Accepted at least one banking day before the pay date; a late instruction is accepted
  only with an approved same-day channel.
- **Standalone stub:** A fixture payroll instruction with three employees totalling 22,000.00 USD.
  When PYR is absent, CSB confirms payroll payments manually and classifies them to the configured
  payroll clearing purpose.
- **Data ownership:** CSB snapshots employee payment lines; it does not recalculate gross-to-net,
  deductions, or statutory amounts.
- **Conformance scenarios:**
  1. Valid instruction → execution created with three items.
  2. Replay → original execution, no second payment.
  3. Currency EUR against a USD account → CSB-E-004.

#### EXT-PDC-CSB-01 — Instruct cheque deposit or clearing (v1.0.0)

- **Direction:** Inbound instruction (PDC → CSB); CSB responds with a deposit or clearing reference.
- **Dependency:** Optional.
- **Owner:** PDC owns the cheque register and cheque lifecycle; CSB owns the deposit and bank clearing
  record.
- **Purpose:** Present received cheques for deposit or issued cheques for clearing and receive the
  bank outcome.
- **Trigger:** A cheque reaches `Deposited` or a clearing instruction is issued.
- **Request:**

```json
{
  "instruction_id": "uuid",
  "source_module": "PDC",
  "direction": "RECEIVED",
  "bank_account_id": "uuid",
  "deposit_date": "2026-12-01",
  "currency": "USD",
  "total_amount": {"amount": "12000.00", "currency": "USD"},
  "items": [
    {"cheque_id": "uuid", "cheque_number": "445120", "party_name": "Fabrikam",
     "amount": {"amount": "12000.00", "currency": "USD"}, "cheque_date": "2026-12-04",
     "maturity_date": "2026-12-04"}
  ],
  "idempotency_key": "PDC:DEP-2026-044:1"
}
```

- **Response:** `{"instruction_id": "uuid", "deposit_id": "uuid", "status": "Recorded",
  "cheque_ids": ["uuid"]}`.
- **Business errors:** CSB-E-001, CSB-E-004, CSB-E-013, CSB-E-014, CSB-E-017 (return not linked).
- **Idempotency:** `instruction_id` plus `idempotency_key`; a replay returns the original deposit or
  clearing record.
- **Timing:** Deposit instruction before the bank's deposit cut-off; clearing outcomes are advised
  when the bank reports them.
- **Standalone stub:** A fixture received-cheque deposit of 12,000.00 USD and an issued-cheque
  clearing of 5,000.00 USD. When PDC is absent, CSB matches cheque lines manually and records the
  clearing outcome against the statement line.
- **Data ownership:** CSB snapshots cheque number, amount, party, and maturity; PDC remains the owner
  of the cheque status and the clearing journal.
- **Conformance scenarios:**
  1. Valid received-cheque instruction → deposit `Recorded`, cheque linked.
  2. Bank reports bounce → CSB advises PDC with reason and posts the bank-side transit journal.
  3. Duplicate instruction → original deposit returned, no duplicate.

#### EXT-CSB-BANKFEED-01 — Receive a bank statement (v1.0.0)

- **Direction:** Inbound (external bank or statement service → CSB); CSB responds with an import and
  validation result.
- **Dependency:** Optional.
- **Owner:** The bank owns the statement; CSB owns the imported statement record and its validation.
- **Purpose:** Deliver a complete statement header and lines in business-content form.
- **Trigger:** Statement cycle, intraday delivery, or a statement file made available by the bank.
- **Request:**

```json
{
  "source_id": "uuid",
  "bank_account_identifier": "AE070331234567890123456",
  "statement_number": "ST-2026-011",
  "period_start": "2026-11-01",
  "period_end": "2026-11-30",
  "opening_balance": {"amount": "79100.00", "currency": "USD"},
  "closing_balance": {"amount": "83457.15", "currency": "USD"},
  "lines": [
    {"sequence_no": 1, "value_date": "2026-11-03", "booking_date": "2026-11-03",
     "direction": "CREDIT", "amount": {"amount": "12400.00", "currency": "USD"},
     "bank_reference": "FT2611A01", "counterparty_name": "Contoso",
     "bank_transaction_code": "TRF", "cheque_number": null,
     "narrative": "Collection INV-9001", "balance_after": {"amount": "91500.00", "currency": "USD"}}
  ]
}
```

*The `lines` array is abbreviated; a conforming statement carries every line and the header totals equal the sum of all lines.*

- **Response:** `{"statement_id": "uuid", "status": "Imported|Validated|Rejected",
  "line_count": 14, "errors": []}`.
- **Business errors:** CSB-E-004 currency; CSB-E-005 duplicate or wrong account; CSB-E-006 continuity;
  CSB-E-007 totals; CSB-E-008 period conflict.
- **Idempotency:** The statement fingerprint (account, period, balances, canonical line content)
  identifies the delivery. An exact replay is rejected as a duplicate and returns the existing
  statement identifier.
- **Timing:** Imported before the reconciliation cut-off; validation may be immediate.
- **Standalone stub:** A sample 14-line statement for BA-USD-001 with opening 79,100.00 and closing
  83,457.15 USD, plus a deliberately broken total (83,457.16) for failure testing. When no feed
  exists, CSB uses manual statement entry (CSB-FR-027).
- **Data ownership:** CSB stores the statement and lines as received evidence; it does not modify the
  bank's content, and it records corrections as a superseding statement.
- **Conformance scenarios:**
  1. Valid 14-line statement → `Validated`, totals agree, lines available for matching.
  2. Exact replay → CSB-E-005 duplicate, existing statement unchanged.
  3. Closing balance off by 0.01 → CSB-E-007, statement `Rejected`.

### 7.3 Provided Outbound Interfaces

#### EXT-CSB-GNL-01 — Post a journal entry to the general ledger (v1.0.0)

- **Direction:** Outbound request (CSB → GNL); GNL accepts, validates, and posts.
- **Dependency:** Required.
- **Owner:** GNL owns journal acceptance, the chart of accounts, and period control; CSB owns the
  business event and the journal request.
- **Purpose:** Record the accounting consequence of every CSB-owned event and every reversal,
  reclassification, cash-count variance, petty-cash movement, bank charge, interest, transfer, and
  reconciliation adjustment described in §7.6.
- **Trigger:** A CSB source document reaches its posting point (CSB-FR-006 through CSB-FR-016,
  CSB-FR-034, CSB-FR-039, CSB-FR-047, CSB-FR-048, CSB-FR-052, CSB-FR-054, CSB-FR-055).
- **Request:** `JournalRequest` per §7.6.1, including `source_event_id` and `source_document_id`.
- **Response:** `{"journal_id": "uuid", "status": "Posted", "posted_at": "datetime"}`.
- **Business errors:** CSB-E-024 period closed or journal rejected; GNL may return a more specific
  reason in `rejection_detail` (closed period, invalid account, unbalanced, duplicate source event,
  missing dimension). CSB maps the rejection to CSB-E-024 and keeps the source document unposted.
- **Idempotency:** `source_event_id` is unique per ledger. A replay returns the original `journal_id`
  and posts nothing new.
- **Timing:** Synchronous before the source document is reported as `Posted`. If GNL rejects, the
  source document remains `Approved` and the error is shown to the business actor.
- **Standalone stub:** Accept any balanced journal whose account purposes resolve to a stub chart;
  store the journal; return a deterministic `journal_id`; reject a duplicate `source_event_id`,
  a closed period, an unbalanced journal, and a missing mandatory dimension. The stub must expose
  the accepted journals by `source_event_id` for CSB acceptance tests.
- **Data ownership:** GNL stores the journal and its lines. CSB stores the returned `journal_id` as a
  reference and may not alter a posted journal.
- **Conformance scenarios:**
  1. Balanced 12.00 USD charge journal with an open period → accepted once with a journal ID.
  2. Replay with the same `source_event_id` → same journal ID, no second journal.
  3. Closed period → rejected with CSB-E-024; the charge remains unposted.

#### EXT-CSB-MCR-01 — Obtain an exchange rate (v1.0.0)

- **Direction:** Outbound request (CSB → MCR); MCR returns a published rate.
- **Dependency:** Optional.
- **Owner:** MCR owns currencies, rate types, rate sources, and publication.
- **Purpose:** Value a cross-currency transfer, a foreign-currency charge, or a revaluation input.
- **Trigger:** A cross-currency transfer, a foreign-currency bank charge or interest item, or a
  revaluation input request.
- **Request:** `{"from_currency": "USD", "to_currency": "EUR", "rate_type": "SPOT",
  "effective_date": "2026-12-01", "purpose": "FX_TRANSFER"}`.
- **Response:** `{"rate_id": "uuid", "from_currency": "USD", "to_currency": "EUR",
  "rate_type": "SPOT", "effective_date": "2026-12-01", "rate": "0.910000", "status": "Published"}`.
- **Business errors:** CSB-E-023 no published rate, stale rate, or unsupported currency pair.
- **Idempotency:** Read-only; the returned `rate_id` and rate are snapshotted on the journal request.
- **Timing:** Before the transfer or journal is valued; a rate older than the configured freshness is
  stale and rejected.
- **Standalone stub:** Return a configured rate table keyed by pair, type, and date. If no rate is
  configured, return CSB-E-023. The stub must return rate `0.910000` for USD→EUR and `1.095000` for
  EUR→USD on 2026-12-01 for the CALC-006 example.
- **Data ownership:** CSB stores the rate evidence; MCR retains ownership of the rate.
- **Conformance scenarios:**
  1. Published SPOT rate exists → returned and used once, with `rate_id` retained.
  2. No rate for the date → CSB-E-023, transfer not released.
  3. Rate older than freshness → CSB-E-023, transfer not released unless an approved manual rate is
     recorded and marked Manual.

#### EXT-CSB-MCR-02 — Provide foreign-currency balances for revaluation (v1.0.0)

- **Direction:** Outbound request (CSB → MCR); MCR accepts the exposure snapshot.
- **Dependency:** Optional.
- **Owner:** MCR owns revaluation; CSB owns the account balances and rate evidence it supplies.
- **Purpose:** Give MCR the period-end foreign-currency bank and cash balances and rate references so
  MCR can revalue them.
- **Trigger:** An MCR revaluation run request or a CSB period-end schedule.
- **Request:**

```json
{
  "request_id": "uuid",
  "legal_entity_id": "uuid",
  "as_of_date": "2026-11-30",
  "accounts": [
    {"bank_account_id": "uuid", "currency": "EUR",
     "account_currency_balance": {"amount": "50000.00", "currency": "EUR"},
     "functional_balance": {"amount": "54250.00", "currency": "USD"},
     "rate_id": "uuid", "rate": "1.085000"}
  ]
}
```

- **Response:** `{"request_id": "uuid", "status": "Accepted", "account_count": 1}`.
- **Business errors:** CSB-E-023 missing or stale rate for a foreign-currency account; CSB-E-003 an
  account is invalid or not foreign-currency. MCR may reject a duplicate or malformed request.
- **Idempotency:** `request_id` is unique; a replay returns the original acceptance and does not
  create a second exposure snapshot.
- **Timing:** Before the revaluation run; a snapshot is as of the stated date and is not restated by a
  later rate.
- **Standalone stub:** Accept the request, store it, return a deterministic acceptance, and expose the
  snapshot by `request_id`; reject a missing rate and a duplicate with the original result.
- **Data ownership:** MCR owns the revaluation and its journals. CSB supplies balances and rate
  evidence only; it does not post an unrealized revaluation.
- **Conformance scenarios:**
  1. EUR account balance 50,000.00 at 1.085000 with functional balance 54,250.00 USD → accepted with
     one account.
  2. A foreign-currency account with no rate → CSB-E-023; no snapshot is accepted.
  3. Replay of the same `request_id` → original acceptance, no duplicate snapshot.

#### EXT-CSB-ACP-01 — Advise supplier payment settlement or return (v1.0.0)

- **Direction:** Outbound advice (CSB → ACP); ACP acknowledges.
- **Dependency:** Optional.
- **Owner:** CSB owns the bank outcome; ACP owns the payment and supplier liability.
- **Purpose:** Tell ACP what the bank did with each supplier payment so ACP can settle, partially
  settle, fail, or reopen its item.
- **Trigger:** Settlement, partial settlement, failure, rejection, or return of a payment item.
- **Request:**

```json
{
  "advice_id": "uuid",
  "execution_id": "uuid",
  "instruction_id": "uuid",
  "source_module": "ACP",
  "bank_account_id": "uuid",
  "value_date": "2026-12-05",
  "currency": "USD",
  "items": [
    {"payment_id": "uuid", "status": "SETTLED", "settled_amount": {"amount": "8400.00",
     "currency": "USD"}, "bank_reference": "BNK-8841-02", "return_reason": null,
     "peer_journal_reference": "ACP-JE-2026-4412"}
  ],
  "idempotency_key": "CSB:EXEC-2026-0912:ACP:1"
}
```

- **Response:** `{"advice_id": "uuid", "status": "Acknowledged"}`.
- **Business errors:** ACP returns its own unknown-payment or closed-period error; CSB retains the
  advice and retries without a second effect. A duplicate advice is acknowledged without a second effect.
- **Idempotency:** `advice_id` and `idempotency_key`; each item carries its own payment identifier.
- **Timing:** Within the same business day as the bank outcome; before ACP's period close.
- **Standalone stub:** Record the advice and expose it by `execution_id`; acknowledge duplicates
  idempotently. When ACP is absent, CSB does not send this advice and uses the manual classification
  path.
- **Data ownership:** CSB sends bank outcome data; ACP may store it but may not change CSB's execution.
- **Conformance scenarios:**
  1. Fully settled execution → one advice, all items `SETTLED`; ACP settles its payments.
  2. Returned item → advice with `RETURNED` and reason; ACP reopens the supplier item.
  3. Replay → acknowledged, no second settlement effect.

#### EXT-CSB-ACR-01 — Advise receipt clearing or return (v1.0.0)

- **Direction:** Outbound advice (CSB → ACR); ACR acknowledges.
- **Dependency:** Optional.
- **Owner:** CSB owns the bank clearing outcome; ACR owns the receipt and receivable.
- **Purpose:** Tell ACR which receipts cleared, which were returned, and the bank reference for
  application and matching.
- **Trigger:** Clearing, partial clearing, or return of a receipt deposit.
- **Request:** `{"advice_id": "uuid", "deposit_id": "uuid", "receipt_batch_id": "uuid",
  "bank_account_id": "uuid", "value_date": "2026-11-30", "currency": "USD",
  "items": [{"receipt_id": "uuid", "status": "CLEARED", "cleared_amount": {"amount": "3700.00",
  "currency": "USD"}, "bank_reference": "CR-7712", "return_reason": null}],
  "idempotency_key": "CSB:DEP-2026-1188:ACR:1"}`.
- **Response:** `{"advice_id": "uuid", "status": "Acknowledged"}`.
- **Business errors:** ACR returns unknown receipt or duplicate application; CSB retains and retries.
- **Idempotency:** `advice_id`; replay acknowledged without a second effect.
- **Timing:** Same business day as the bank credit or return.
- **Standalone stub:** Record and expose by `deposit_id`; acknowledge duplicates.
- **Data ownership:** CSB sends clearing evidence; ACR owns application and unapplied cash.
- **Conformance scenarios:**
  1. Full clearing → one advice, receipt `CLEARED`.
  2. Partial clearing → cleared and returned lines in one advice.
  3. Replay → acknowledged, no duplicate application.

#### EXT-CSB-PYR-01 — Advise payroll payment settlement or return (v1.0.0)

- **Direction:** Outbound advice (CSB → PYR); PYR acknowledges.
- **Dependency:** Optional.
- **Owner:** CSB owns the bank outcome; PYR owns the payroll run and net-pay liability.
- **Purpose:** Tell PYR the paid and returned net-pay amounts by employee reference.
- **Trigger:** Payroll payment settlement, partial settlement, failure, or return.
- **Request:** `{"advice_id": "uuid", "execution_id": "uuid", "payroll_run_id": "uuid",
  "bank_account_id": "uuid", "value_date": "2026-12-05", "currency": "USD",
  "items": [{"employee_id": "uuid", "status": "SETTLED", "amount": {"amount": "4200.00",
  "currency": "USD"}, "bank_reference": "PYR-5512", "return_reason": null}],
  "idempotency_key": "CSB:EXEC-2026-1201:PYR:1"}`.
- **Response:** `{"advice_id": "uuid", "status": "Acknowledged"}`.
- **Business errors:** PYR returns unknown employee or run; CSB retains and retries.
- **Idempotency:** `advice_id`; replay acknowledged without a second effect.
- **Timing:** Same business day as the bank outcome.
- **Standalone stub:** Record and expose by `payroll_run_id`; acknowledge duplicates.
- **Data ownership:** CSB sends bank outcomes; PYR owns payroll settlement and employee balances.
- **Conformance scenarios:**
  1. All employees settled → one advice.
  2. One employee returned → advice with `RETURNED` and reason.
  3. Replay → acknowledged, no duplicate settlement.

#### EXT-CSB-PDC-01 — Advise cheque clearing or bounce (v1.0.0)

- **Direction:** Outbound advice (CSB → PDC); PDC acknowledges.
- **Dependency:** Optional.
- **Owner:** CSB owns the bank clearing outcome; PDC owns the cheque register and cheque status.
- **Purpose:** Tell PDC whether a deposited or issued cheque cleared, bounced, or was returned, with
  the bank reference and any charge.
- **Trigger:** Cheque clearing, bounce, return, or deposit confirmation.
- **Request:** `{"advice_id": "uuid", "deposit_id": "uuid", "bank_account_id": "uuid",
  "cheque_id": "uuid", "cheque_number": "445120", "status": "BOUNCED",
  "clearing_date": "2026-12-04", "amount": {"amount": "12000.00", "currency": "USD"},
  "bank_reference": "CHQ-445120-R", "return_reason": "INSUFFICIENT_FUNDS",
  "bank_charge": {"amount": "25.00", "currency": "USD"}, "idempotency_key": "CSB:CHQ-445120:PDC:1"}`.
- **Response:** `{"advice_id": "uuid", "status": "Acknowledged"}`.
- **Business errors:** PDC returns unknown cheque or invalid status transition; CSB retains and
  retries.
- **Idempotency:** `advice_id` plus `cheque_id`; replay acknowledged without a second effect.
- **Timing:** Same business day as the bank outcome; before the cheque's next lifecycle step.
- **Standalone stub:** Record and expose by `cheque_id`; acknowledge duplicates.
- **Data ownership:** CSB sends bank clearing evidence; PDC owns the cheque status and clearing
  journal.
- **Conformance scenarios:**
  1. Cheque cleared → advice `CLEARED`, PDC clears the cheque.
  2. Cheque bounced → advice `BOUNCED` with reason and charge; PDC reopens the item.
  3. Replay → acknowledged, no duplicate status change.

#### EXT-CSB-BANKFEED-02 — Submit a payment batch to the bank (v1.0.0)

- **Direction:** Outbound request (CSB → bank channel); the bank or channel acknowledges.
- **Dependency:** Optional.
- **Owner:** The bank owns execution of the payment; CSB owns the submission record.
- **Purpose:** Send an approved payment execution to the bank and obtain a batch reference and
  acknowledgement.
- **Trigger:** Release of an approved payment execution.
- **Request:**

```json
{
  "submission_id": "uuid",
  "execution_id": "uuid",
  "bank_account_identifier": "AE070331234567890123456",
  "bank_batch_reference": "CSB-2026-0912",
  "value_date": "2026-12-05",
  "currency": "USD",
  "total_amount": {"amount": "12800.00", "currency": "USD"},
  "items": [
    {"item_id": "uuid", "payee_name": "Northwind Supplies",
     "beneficiary_account": "****8841", "amount": {"amount": "1250.00", "currency": "USD"},
     "remittance_info": "INV-8841"}
  ]
}
```

*The `items` array is abbreviated; a conforming submission carries every item and the stated total equals the sum of all items.*

- **Response:** `{"bank_batch_reference": "BNK-2026-8841", "status": "Accepted",
  "rejected_items": []}`.
- **Business errors:** CSB-E-016 batch not approved; CSB-E-013 duplicate submission; CSB-E-024 value
  date not accepted. A bank rejection before acknowledgement sets the execution to `Failed`.
- **Idempotency:** `submission_id`; a replay returns the original bank reference and does not submit a
  second batch.
- **Timing:** After approval and before the bank cut-off; acknowledgement is recorded when received.
- **Standalone stub:** Accept a batch, return a deterministic bank reference, reject a missing
  approval or duplicate submission, and expose submissions for test assertion.
- **Data ownership:** CSB sends payment content; the bank owns settlement. CSB stores the bank batch
  reference and acknowledgement.
- **Conformance scenarios:**
  1. Approved batch → accepted with bank reference, execution `Acknowledged`.
  2. Duplicate submission → original reference returned, no second submission.
  3. Bank rejects the batch → execution `Failed`, no item settled, peer advised.

### 7.4 Published Events

Events are business facts in the past tense. Each event carries `event_id`, `event`, `version`,
`occurred_at`, `producer`, `ordering_key`, and `payload`. Consumers must be idempotent by `event_id`;
duplicates are ignored, and out-of-order delivery is resolved by the consumer using `occurred_at` and
the ordering key. All payload amounts use the `money` form.

#### evt.csb.statement.imported v1.0.0

```json
{
  "event": "evt.csb.statement.imported",
  "version": "1.0.0",
  "trigger": "A bank statement is imported and validated",
  "ordering_key": "bank_account_id",
  "idempotency_key": "statement_id",
  "payload": {
    "statement_id": "uuid", "bank_account_id": "uuid", "legal_entity_id": "uuid",
    "statement_number": "ST-2026-011", "period_start": "2026-11-01",
    "period_end": "2026-11-30", "currency": "USD",
    "opening_balance": {"amount": "79100.00", "currency": "USD"},
    "closing_balance": {"amount": "83457.15", "currency": "USD"},
    "line_count": 14, "status": "Validated", "imported_at": "2026-12-01T09:15:00+04:00"
  },
  "consumers": ["Reconciliation", "Cash position", "Audit and reporting"]
}
```

Duplicate delivery is ignored by `statement_id`. A superseding statement publishes a new event with
the new `statement_id` and the same ordering key; consumers replace their view if the new statement's
`version` is higher.

#### evt.csb.reconciliation.completed v1.0.0

```json
{
  "event": "evt.csb.reconciliation.completed",
  "version": "1.0.0",
  "trigger": "A reconciliation is reviewed and signed off",
  "ordering_key": "bank_account_id",
  "idempotency_key": "reconciliation_id + version",
  "payload": {
    "reconciliation_id": "uuid", "bank_account_id": "uuid", "legal_entity_id": "uuid",
    "period_start": "2026-11-01", "period_end": "2026-11-30", "currency": "USD",
    "statement_balance": {"amount": "83457.15", "currency": "USD"},
    "ledger_balance": {"amount": "84241.90", "currency": "USD"},
    "adjusted_bank_balance": {"amount": "84241.90", "currency": "USD"},
    "adjusted_book_balance": {"amount": "84241.90", "currency": "USD"},
    "difference": {"amount": "0.00", "currency": "USD"},
    "reviewed_by": "uuid", "signed_off_at": "2026-12-02T16:40:00+04:00"
  },
  "consumers": ["GNL period-close gate", "ACP", "ACR", "Audit"]
}
```

**Duplicate/out-of-order:** Duplicate delivery is ignored by `reconciliation_id` plus `version`; a later reopen produces `evt.csb.reconciliation.reopened`, and the next completion carries a higher version that supersedes the earlier event.

#### evt.csb.reconciliation.reopened v1.0.0

```json
{
  "event": "evt.csb.reconciliation.reopened",
  "version": "1.0.0",
  "trigger": "A signed-off reconciliation is reopened with authority",
  "ordering_key": "bank_account_id",
  "idempotency_key": "reconciliation_id + version",
  "payload": {
    "reconciliation_id": "uuid", "bank_account_id": "uuid",
    "reason": "Late bank fee correction", "reopened_by": "uuid",
    "reopened_at": "2026-12-08T10:05:00+04:00", "previous_version": 1, "new_version": 2
  },
  "consumers": ["GNL period-close gate", "Audit"]
}
```

**Duplicate/out-of-order:** Duplicate delivery is ignored by `reconciliation_id` plus `new_version`; an older reopen event does not override a newer completion.

#### evt.csb.payment.settled v1.0.0

```json
{
  "event": "evt.csb.payment.settled",
  "version": "1.0.0",
  "trigger": "A payment execution receives a settlement outcome",
  "ordering_key": "bank_account_id",
  "idempotency_key": "execution_id + item_id + status",
  "payload": {
    "execution_id": "uuid", "instruction_id": "uuid", "source_module": "ACP",
    "bank_account_id": "uuid", "value_date": "2026-12-05", "currency": "USD",
    "status": "PartiallySettled",
    "total_amount": {"amount": "12800.00", "currency": "USD"},
    "settled_amount": {"amount": "11550.00", "currency": "USD"},
    "returned_amount": {"amount": "1250.00", "currency": "USD"},
    "items": [{"item_id": "uuid", "status": "SETTLED",
               "amount": {"amount": "8400.00", "currency": "USD"},
               "bank_reference": "BNK-8841-02"}]
  },
  "consumers": ["ACP", "PYR", "PDC", "GNL", "Cash forecast", "Cash position"]
}
```

**Duplicate/out-of-order:** Duplicate delivery is ignored by `execution_id` plus item and status; a later settlement or return outcome for the same execution carries the same ordering key and a later `occurred_at`, and the latest outcome wins for cash-position purposes.

#### evt.csb.payment.returned v1.0.0

```json
{
  "event": "evt.csb.payment.returned",
  "version": "1.0.0",
  "trigger": "A settled payment is returned by the bank",
  "ordering_key": "bank_account_id",
  "idempotency_key": "execution_id + item_id + return_reference",
  "payload": {
    "execution_id": "uuid", "instruction_id": "uuid", "source_module": "ACP",
    "bank_account_id": "uuid", "item_id": "uuid", "return_date": "2026-12-06",
    "amount": {"amount": "1250.00", "currency": "USD"},
    "reason_code": "ACCOUNT_CLOSED", "bank_reference": "RET-99201",
    "transit_journal_id": "uuid", "transit_amount": {"amount": "1250.00", "currency": "USD"}
  },
  "consumers": ["ACP", "PDC", "GNL", "Audit"]
}
```

Duplicate delivery is ignored by `return_reference`. A return for an item already returned is
rejected by the producer and not republished.

#### evt.csb.receipt.settled v1.0.0

```json
{
  "event": "evt.csb.receipt.settled",
  "version": "1.0.0",
  "trigger": "A receipt or deposit is cleared, partially cleared, or returned",
  "ordering_key": "bank_account_id",
  "idempotency_key": "deposit_id + status",
  "payload": {
    "deposit_id": "uuid", "receipt_batch_id": "uuid", "source_module": "ACR",
    "bank_account_id": "uuid", "value_date": "2026-11-30", "currency": "USD",
    "status": "CLEARED",
    "total_amount": {"amount": "5200.00", "currency": "USD"},
    "cleared_amount": {"amount": "5200.00", "currency": "USD"},
    "returned_amount": {"amount": "0.00", "currency": "USD"},
    "items": [{"receipt_id": "uuid", "status": "CLEARED",
               "amount": {"amount": "3700.00", "currency": "USD"},
               "bank_reference": "CR-7712"}]
  },
  "consumers": ["ACR", "PDC", "GNL", "Cash forecast", "Cash position"]
}
```

**Duplicate/out-of-order:** Duplicate delivery is ignored by `deposit_id` plus status; a later partial or return outcome carries the same ordering key and a later `occurred_at`, and the latest outcome wins for cash-position purposes.

#### evt.csb.transfer.completed v1.0.0

```json
{
  "event": "evt.csb.transfer.completed",
  "version": "1.0.0",
  "trigger": "Both legs of a transfer are posted and transit is zero",
  "ordering_key": "from_account_id",
  "idempotency_key": "transfer_id",
  "payload": {
    "transfer_id": "uuid", "from_account_id": "uuid", "to_account_id": "uuid",
    "from_currency": "USD", "to_currency": "EUR",
    "source_amount": {"amount": "10000.00", "currency": "USD"},
    "destination_amount": {"amount": "9100.00", "currency": "EUR"},
    "fx_result": {"amount": "35.50", "currency": "USD"},
    "value_date": "2026-12-01", "out_journal_id": "uuid", "in_journal_id": "uuid",
    "fx_journal_id": "uuid"
  },
  "consumers": ["GNL", "MCR", "Treasury reporting"]
}
```

**Duplicate/out-of-order:** Duplicate delivery is ignored by `transfer_id`; an out-of-order completion is ignored when a later reversal of the same transfer exists.

#### evt.csb.cash_count.posted v1.0.0

```json
{
  "event": "evt.csb.cash_count.posted",
  "version": "1.0.0",
  "trigger": "A cash count and its variance are posted",
  "ordering_key": "legal_entity_id",
  "idempotency_key": "count_id",
  "payload": {
    "count_id": "uuid", "cash_account_id": "uuid", "legal_entity_id": "uuid",
    "count_type": "SCHEDULED", "counted_amount": {"amount": "1272.00", "currency": "USD"},
    "expected_balance": {"amount": "1250.00", "currency": "USD"},
    "variance": {"amount": "22.00", "currency": "USD"},
    "variance_direction": "OVER", "journal_id": "uuid",
    "posted_at": "2026-11-30T18:20:00+04:00"
  },
  "consumers": ["GNL", "Audit", "Cash position"]
}
```

**Duplicate/out-of-order:** Duplicate delivery is ignored by `count_id`; a recount publishes a new `count_id` and never overwrites the earlier count.

### 7.5 Consumed Events

CSB consumes the events below for rate, period, forecast, and peer-status updates. Every consumer
ignores an unknown or malformed event, logs it, and continues; a duplicate is ignored by `event_id`;
an out-of-order event is resolved by the stated ordering rule. Consumed payloads are defined by the
field list below; CSB stores only the snapshot it needs.

| Event | Producer | Ordering key | Fields CSB uses | Duplicate and out-of-order behavior |
|---|---|---|---|---|
| `evt.gnl.period.status_changed` v1.0.0 | GNL | `ledger_id` | `ledger_id`, `period_id`, `from_status`, `to_status`, `effective_at` | Duplicate ignored by `event_id`. If an older status arrives after a newer one for the same period, the newer `effective_at` wins; CSB rechecks posting eligibility. |
| `evt.mcr.rate.published` v1.0.0 | MCR | `from_currency + to_currency + rate_type` | `rate_id`, `from_currency`, `to_currency`, `rate_type`, `effective_date`, `rate`, `status` | Duplicate ignored by `event_id`. A later `effective_date` replaces the cached rate; a Withdrawn rate blocks new conversions but does not rewrite snapshotted journals. |
| `evt.mcr.revaluation.completed` v1.0.0 | MCR | `ledger_id` | `run_id`, `ledger_id`, `as_of_date`, `journal_ids[]`, `total_gain`, `total_loss` | Duplicate ignored by `run_id`. CSB uses it to confirm that revaluation input was consumed; it does not post a revaluation journal. |
| `evt.acp.invoice.posted` v1.0.0 | ACP | `legal_entity_id` | `invoice_id`, `supplier_id`, `gross_amount`, `due_date`, `journal_id` | Duplicate ignored by `event_id`. Out-of-order updates replace the forecast source by `due_date` and `gross_amount`; a reversed invoice is removed from the next forecast. |
| `evt.acr.invoice.posted` v1.0.0 | ACR | `legal_entity_id` | `invoice_id`, `customer_id`, `gross_amount`, `due_date`, `journal_id` | Same as ACP; a reversed invoice is excluded from the next forecast. |
| `evt.pyr.run.committed` v1.0.0 | PYR | `legal_entity_id` | `payroll_run_id`, `journal_id`, `pay_date`, `net_total` | Duplicate ignored by `event_id`. A later `pay_date` for the same run replaces the forecast item; a reversed run removes it. |
| `evt.pdc.cheque.registered` v1.0.0 | PDC | `legal_entity_id` | `cheque_id`, `direction`, `party_id`, `amount`, `cheque_date`, `maturity_date` | Duplicate ignored by `event_id`. A replacement cheque creates a new `cheque_id` and supersedes the old forecast link. |

A consumed event never changes a posted bank transaction, journal, statement, or signed-off
reconciliation. It only updates future forecast items, cached rate or period state, and matching
candidates. A rate or period event that conflicts with a postings decision is resolved by CSB's posted
evidence, and the conflict is raised as an incident.

### 7.6 General Ledger Posting Contract

This section is the complete contract for journals CSB emits. It defines the request schema, the
account-purpose mapping, the posting template for every CSB business event, the worked examples, and
the period, reversal, rounding, idempotency, and rejection rules. Every journal example below balances
in functional currency: total debits equal total credits.

#### 7.6.1 Journal request schema

```json
{
  "journal_request_id": "uuid",
  "source_event_id": "uuid",
  "ledger_id": "uuid",
  "legal_entity_id": "uuid",
  "entry_type": "STANDARD",
  "posting_date": "2026-11-30",
  "document_date": "2026-11-30",
  "source_module": "CSB",
  "source_document_type": "BANK_TRANSACTION",
  "source_document_id": "uuid",
  "description": "Bank charge FB-2026-11-30",
  "transaction_currency": "USD",
  "lines": [
    {
      "line_no": 1,
      "account_purpose": "BANK_CHARGES",
      "account_code": "631000",
      "debit": "12.00",
      "credit": "0.00",
      "currency": "USD",
      "transaction_amount": "12.00",
      "exchange_rate": "1.000000",
      "dimensions": {"cost_center": "CC-100"},
      "bank_account_id": null,
      "partner_id": null,
      "memo": "Monthly account fee"
    },
    {
      "line_no": 2,
      "account_purpose": "BANK_MAIN",
      "account_code": "101200",
      "debit": "0.00",
      "credit": "12.00",
      "currency": "USD",
      "transaction_amount": "12.00",
      "exchange_rate": "1.000000",
      "dimensions": {},
      "bank_account_id": "uuid",
      "partner_id": null,
      "memo": "First Meridian USD account"
    }
  ],
  "reverses_journal_id": null
}
```

| Field | Type | Required | Rule |
|---|---|---|---|
| `journal_request_id` | uuid | Yes | Unique per request; a retry may reuse it. |
| `source_event_id` | uuid | Yes | Immutable business event identity; unique per ledger. |
| `ledger_id`, `legal_entity_id` | uuid | Yes | Must match the account's legal entity and ledger. |
| `entry_type` | enum(STANDARD, REVERSAL, OPENING, ADJUSTMENT) | Yes | `REVERSAL` requires `reverses_journal_id`. |
| `posting_date` | date | Yes | Selects the accounting period. |
| `document_date` | date | Yes | Business date of the source document. |
| `source_module` | string(10) | Yes | `CSB`. |
| `source_document_type` | enum | Yes | `BANK_TRANSACTION`, `TRANSFER`, `CASH_COUNT`, `PETTY_CASH_VOUCHER`, `PETTY_CASH_REPLENISHMENT`, `RECONCILIATION_ADJUSTMENT`, `SUSPENSE_RECLASSIFICATION`, `OPENING_BALANCE`. |
| `source_document_id` | uuid | Yes | The CSB document identifier. |
| `description` | string(200) | Yes | Business-readable description, no sensitive bank numbers. |
| `transaction_currency` | string(3) | Yes | Currency of the business document. |
| `lines` | array(JournalLine) | Yes | At least two lines. |
| `reverses_journal_id` | uuid | No | Required for a reversal. |

**Journal line rules.**

1. `debit` and `credit` are non-negative decimal strings in the ledger functional currency; exactly
   one is greater than zero. `currency`, `transaction_amount`, and `exchange_rate` retain the
   line-currency evidence.
2. `currency` is the line's currency; `transaction_amount` is in that currency; `exchange_rate` is
   quoted as 1 unit of `currency` = `exchange_rate` units of the ledger functional currency.
3. The functional amount is `ROUND_HALF_UP(transaction_amount × exchange_rate, MINOR_UNITS(functional))`.
   For a journal whose lines carry more than one currency (a cross-currency transfer),
   `transaction_currency` is the ledger functional currency and each line carries its own currency
   and rate; the functional debits must still equal the functional credits.
4. The sum of functional debits equals the sum of functional credits, to the functional currency minor
   unit, before the journal is sent.
5. `account_purpose` maps to `account_code` through the purpose map; for `BANK_MAIN`, `CASH_MAIN`,
   `PETTY_CASH`, and `BANK_TRANSIT`, the `bank_account_id` resolves the specific account and takes
   precedence over the generic purpose map.
6. Dimensions required by the mapped account are present; a missing mandatory dimension is rejected
   before sending.
7. `bank_account_id` is present on every line that represents a bank or cash account; `partner_id` is
   present where the counterparty is a known business partner.
8. No line references a peer trade control account (`AP_TRADE`, `AR_TRADE`, `PAYROLL_PAYABLE`, or a
   PDC clearing account). Settlement of those balances is the peer's journal.
9. A journal is immutable after acceptance; a correction is a reversal plus a new journal.
10. A journal rejected by GNL posts nothing; the source document remains unposted and can be corrected
    and retried.

#### 7.6.2 Account-purpose catalog and mapping

| Purpose | Meaning | Normal side | Required dimensions | Source |
|---|---|---|---|---|
| `BANK_MAIN` | The specific bank account in the ledger. | Debit (asset) | None beyond account | Shared, locally restated |
| `CASH_MAIN` | The specific cash office account. | Debit (asset) | None beyond account | Shared, locally restated |
| `PETTY_CASH` | The specific petty-cash float account. | Debit (asset) | None beyond account | Shared, locally restated |
| `BANK_TRANSIT` | Bridge for a transfer, return, or suspense reclassification before the other leg is posted. Must net to zero at completion. | Debit or credit | None | Shared, locally restated |
| `BANK_CHARGES` | Bank fees, transaction charges, card fees, return fees, overdraft fees. | Debit (expense) | Cost center where configured | Shared, locally restated |
| `BANK_INTEREST_INCOME` | Interest credited by the bank. | Credit (income) | Cost center where configured | Shared, locally restated |
| `BANK_INTEREST_EXPENSE` | Interest charged by the bank, including overdraft interest. | Debit (expense) | Cost center where configured | Shared, locally restated |
| `BANK_UNRECONCILED` | Unidentified receipts and payments awaiting classification. | Debit or credit | None | Shared, locally restated |
| `INTERCOMPANY_RECEIVABLE` | Principal due from a group legal entity. | Debit (asset) | Counterparty legal entity | Shared, locally restated |
| `INTERCOMPANY_PAYABLE` | Principal due to a group legal entity. | Credit (liability) | Counterparty legal entity | Shared, locally restated |
| `FX_GAIN_REALIZED` | Realized FX gain on a completed transfer or settlement. | Credit (income) | None | Shared, locally restated |
| `FX_LOSS_REALIZED` | Realized FX loss on a completed transfer or settlement. | Debit (expense) | None | Shared, locally restated |
| `ROUNDING` | Residual smaller than one functional minor unit. | Debit or credit | None | Shared, locally restated |
| `SUSPENSE` | General suspense when a bank-specific suspense account is not configured. | Debit or credit | None | Shared, locally restated |
| `CASH_OVER_SHORT` | Cash-count and petty-cash overage or shortage. | Debit or credit | Cost center where configured | Local addition |
| `PETTY_CASH_EXPENSE` | Petty-cash disbursement, mapped by voucher category to a specific expense account. | Debit (expense) | Category and cost center where configured | Local addition |
| `OPENING_BALANCE_EQUITY` | Counterpart for an account opening balance at cutover. | Credit (equity) | None | Local addition |
| `UNCLAIMED_RECEIPTS` | Liability for receipts transferred under unclaimed-property rules. | Credit (liability) | Jurisdiction | Local addition |
| `BANK_ERROR_WRITE_OFF` | Approved write-off of an uncorrected bank error that the bank will not reverse. | Debit or credit | None | Local addition |

**Mapping.** Each ledger has a purpose map from every purpose above to a default active account.
`BANK_MAIN`, `CASH_MAIN`, `PETTY_CASH`, and `BANK_TRANSIT` are overridden per
`BankAccount.gl_account_code`; `PETTY_CASH_EXPENSE` is overridden by voucher category. A missing or inactive mapping blocks the posting (CSB-E-003).
Counterparty purposes for CSB-owned deposits, withdrawals, standing orders, direct debits, and
suspense reclassifications are configured as a named set per ledger (for example `OTHER_INCOME`,
`RENT_EXPENSE`, `INSURANCE_EXPENSE`, `PAYROLL_CLEARING`); they are selected at the transaction and
carry the dimensions required by their account. A counterparty purpose may not be `AP_TRADE`,
`AR_TRADE`, or any peer trade control purpose.

#### 7.6.3 Posting templates

| Template | Business event | Debit purpose | Credit purpose | Amount basis | Dimensions | Timing and reversal |
|---|---|---|---|---|---|---|
| T-01 | Account opening balance | `BANK_MAIN` / `CASH_MAIN` / `PETTY_CASH` | `OPENING_BALANCE_EQUITY` | Opening amount | None | Once at activation; reversed only by an approved opening correction. |
| T-02 | CSB-owned deposit | `BANK_MAIN` / `CASH_MAIN` | Selected counterparty purpose | Deposit amount | From deposit | On approval and posting; reversal T-03-like. |
| T-03 | CSB-owned withdrawal | Selected counterparty purpose | `BANK_MAIN` / `CASH_MAIN` | Withdrawal amount | From withdrawal | On approval and posting; reversal T-02-like. |
| T-04 | Cash office banking | `BANK_MAIN` | `CASH_MAIN` | Amount banked | None | On transfer completion; reverse on failure. |
| T-05 | Same-currency transfer out | `BANK_TRANSIT` | Source `BANK_MAIN` | Source amount | None | On release; reversed if the inflow fails. |
| T-06 | Same-currency transfer in | Destination `BANK_MAIN` | `BANK_TRANSIT` | Destination amount | None | On inflow confirmation; transit must reach zero. |
| T-07 | Cross-currency transfer out | `BANK_TRANSIT` | Source `BANK_MAIN` | Source functional amount | None | On release. |
| T-08 | Cross-currency transfer in | Destination `BANK_MAIN` | `BANK_TRANSIT` | Destination amount × spot rate | None | On inflow confirmation. |
| T-09 | FX result on transfer | `FX_LOSS_REALIZED` | `BANK_TRANSIT` | Source functional − inflow functional (loss) | None | With T-08; reverse for a gain. |
| T-10 | Bank charge | `BANK_CHARGES` | `BANK_MAIN` | Charge amount | Cost center | On posting; reverse with Dr `BANK_MAIN`, Cr `BANK_CHARGES`. |
| T-11 | Interest income | `BANK_MAIN` | `BANK_INTEREST_INCOME` | Interest amount | Cost center | On posting; reverse on correction. |
| T-12 | Interest expense | `BANK_INTEREST_EXPENSE` | `BANK_MAIN` | Interest amount | Cost center | On posting; reverse on correction. |
| T-13 | Returned outgoing payment | `BANK_MAIN` | `BANK_TRANSIT` | Returned amount | None | On return; peer clears transit. |
| T-14 | Returned incoming receipt | `BANK_TRANSIT` | `BANK_MAIN` | Returned amount | None | On return; peer clears transit. |
| T-15 | Return or chargeback fee | `BANK_CHARGES` | `BANK_MAIN` | Fee amount | Cost center | On posting. |
| T-16 | Unidentified receipt | `BANK_MAIN` | `BANK_UNRECONCILED` | Receipt amount | None | On suspense creation. |
| T-17 | Suspense reclassified to peer | Receipt: `BANK_UNRECONCILED`; payment: `BANK_TRANSIT` | Receipt: `BANK_TRANSIT`; payment: `BANK_UNRECONCILED` | Identified amount | None | Peer posts the opposite transit leg. |
| T-18 | Suspense reclassified to CSB purpose | Receipt: `BANK_UNRECONCILED`; payment: selected counterparty purpose | Receipt: selected counterparty purpose; payment: `BANK_UNRECONCILED` | Identified amount | From purpose | On reclassification. |
| T-19 | Cash count overage | `CASH_MAIN` | `CASH_OVER_SHORT` | Overage | Cost center | On count approval; reverse for shortage. |
| T-20 | Cash count shortage | `CASH_OVER_SHORT` | `CASH_MAIN` | Shortage | Cost center | On count approval; reverse for overage. |
| T-21 | Petty-cash voucher | `PETTY_CASH_EXPENSE` (category account) | `PETTY_CASH` | Voucher amount | Category, cost center | On voucher posting. |
| T-22 | Petty-cash replenishment | `PETTY_CASH` | `BANK_MAIN` | Imprest − counted cash | None | On replenishment; no expense. |
| T-23 | Petty-cash float change | `PETTY_CASH` | `BANK_MAIN` | Change amount | None | On approved imprest change; reverse for decrease. |
| T-24 | Intercompany funding out | `INTERCOMPANY_RECEIVABLE` | `BANK_MAIN` | Principal | Counterparty entity | Payer ledger; reverse on repayment. |
| T-25 | Intercompany funding in | `BANK_MAIN` | `INTERCOMPANY_PAYABLE` | Principal | Counterparty entity | Receiver ledger; reverse on repayment. |
| T-26 | Card merchant fee | `BANK_CHARGES` | `BANK_MAIN` | Fee amount | Cost center | Peer posts the gross receipt; CSB posts the fee. |
| T-27 | Manual payment (standalone) | `BANK_UNRECONCILED` | `BANK_MAIN` | Payment amount | None | On manual confirmation; reclassify by T-17 or T-18 in the payment direction. |
| T-28 | Manual receipt (standalone) | `BANK_MAIN` | `BANK_UNRECONCILED` | Receipt amount | None | On manual confirmation; reclassify by T-17 or T-18 in the receipt direction. |
| T-29 | Suspense refund | `BANK_UNRECONCILED` | `BANK_MAIN` | Refund amount | None | On refund payment. |
| T-30 | Unclaimed receipt transfer | `BANK_UNRECONCILED` | `UNCLAIMED_RECEIPTS` | Item amount | Jurisdiction | When the jurisdiction period elapses. |
| T-31 | Stale cheque write-off | `BANK_MAIN` | `BANK_TRANSIT` | Cheque amount | None | Peer reopens its item; CSB never credits `AP_TRADE`. |
| T-32 | Stale deposit write-off | `BANK_TRANSIT` | `BANK_MAIN` | Deposit amount | None | Peer reopens its receivable. |
| T-33 | Suspense write-off | Receipt: `BANK_ERROR_WRITE_OFF`; payment: `BANK_UNRECONCILED` | Receipt: `BANK_UNRECONCILED`; payment: `BANK_ERROR_WRITE_OFF` | Approved amount | None | With write-off authority; never revenue by default. |
| T-34 | Bank error | No journal | No journal | — | — | Memo reconciling item until the bank corrects; no CSB posting. |
| T-35 | Reconciliation rounding residual | `ROUNDING` | `BANK_UNRECONCILED` (or reverse) | Residual ≤ 0.05 | None | Only with approval and only when no other explanation exists. |
| T-36 | Bank error accepted as final | Accepted bank debit: `BANK_ERROR_WRITE_OFF`; accepted bank credit: `BANK_MAIN` | Accepted bank debit: `BANK_MAIN`; accepted bank credit: `BANK_ERROR_WRITE_OFF` | Confirmed error amount | None | Only when the bank confirms it will not correct; approval required. |

**Peer-posted events and the CSB journal position.** The following events produce **no CSB principal
journal**. CSB records the bank confirmation and the peer posts the principal and its trade control
leg. This is the ownership boundary in operation, not an omission.

| Event | Peer principal journal (expected) | CSB record | CSB journal |
|---|---|---|---|
| Supplier payment settled | ACP: Dr `AP_TRADE`, Cr `BANK_MAIN` | `PaymentExecution` item `Settled` | None |
| Customer receipt cleared | ACR: Dr `BANK_MAIN`, Cr `AR_TRADE` | `ReceiptDeposit` `Cleared` | None; fee only if card |
| Payroll net pay settled | PYR: Dr `PAYROLL_PAYABLE`, Cr `BANK_MAIN` | `PaymentExecution` item `Settled` | None |
| Cheque deposited or cleared | PDC: its cheque clearing journal | `ReceiptDeposit` or cheque match | None |
| Supplier payment returned | ACP: Dr `BANK_TRANSIT`, Cr `AP_TRADE` | Return transaction T-13 | Dr `BANK_MAIN`, Cr `BANK_TRANSIT` |
| Customer receipt returned | ACR: Dr `AR_TRADE`, Cr `BANK_TRANSIT` | Return transaction T-14 | Dr `BANK_TRANSIT`, Cr `BANK_MAIN` |

#### 7.6.4 Worked journal examples

Every example states debits and credits in functional currency and proves the total.

**E1 — Opening balance 79,100.00 USD (T-01).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `BANK_MAIN` (BA-USD-001) | 79,100.00 | 0.00 |
| 2 | `OPENING_BALANCE_EQUITY` | 0.00 | 79,100.00 |
| **Total** | | **79,100.00** | **79,100.00** |

**E2 — CSB-owned deposit 12,500.00 USD (T-02).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `BANK_MAIN` | 12,500.00 | 0.00 |
| 2 | `OTHER_INCOME` (configured counterparty purpose) | 0.00 | 12,500.00 |
| **Total** | | **12,500.00** | **12,500.00** |

**E3 — CSB-owned withdrawal 8,000.00 USD for rent (T-03).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `RENT_EXPENSE` (configured counterparty purpose) | 8,000.00 | 0.00 |
| 2 | `BANK_MAIN` | 0.00 | 8,000.00 |
| **Total** | | **8,000.00** | **8,000.00** |

**E4 — Bank charge 12.00 USD (T-10).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `BANK_CHARGES` | 12.00 | 0.00 |
| 2 | `BANK_MAIN` | 0.00 | 12.00 |
| **Total** | | **12.00** | **12.00** |

**E5 — Interest income 38.50 USD (T-11).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `BANK_MAIN` | 38.50 | 0.00 |
| 2 | `BANK_INTEREST_INCOME` | 0.00 | 38.50 |
| **Total** | | **38.50** | **38.50** |

**E6 — Same-currency transfer 5,000.00 USD from BA-USD-001 to BA-USD-002 (T-05, T-06).**

| Journal | Line | Account purpose | Debit | Credit |
|---|---|---|---:|---:|
| J1 outflow | 1 | `BANK_TRANSIT` | 5,000.00 | 0.00 |
| J1 outflow | 2 | `BANK_MAIN` (BA-USD-001) | 0.00 | 5,000.00 |
| **J1 total** | | | **5,000.00** | **5,000.00** |
| J2 inflow | 1 | `BANK_MAIN` (BA-USD-002) | 5,000.00 | 0.00 |
| J2 inflow | 2 | `BANK_TRANSIT` | 0.00 | 5,000.00 |
| **J2 total** | | | **5,000.00** | **5,000.00** |

`BANK_TRANSIT` nets to `5,000.00 debit − 5,000.00 credit = 0.00`.

**E7 — Cross-currency transfer 10,000.00 USD to 9,100.00 EUR (T-07, T-08, T-09).**

Bank rate: 1 USD = 0.910000 EUR. Spot rate: 1 EUR = 1.095000 USD. Destination functional value:
`9,100.00 × 1.095000 = 9,964.50 USD`. FX loss: `10,000.00 − 9,964.50 = 35.50 USD`.

| Journal | Line | Account purpose | Currency | Transaction amount | Rate | Debit (USD) | Credit (USD) |
|---|---|---|---:|---:|---:|---:|---:|
| J1 outflow | 1 | `BANK_TRANSIT` | USD | 10,000.00 | 1.000000 | 10,000.00 | 0.00 |
| J1 outflow | 2 | `BANK_MAIN` (USD) | USD | 10,000.00 | 1.000000 | 0.00 | 10,000.00 |
| **J1 total** | | | | | | **10,000.00** | **10,000.00** |
| J2 inflow | 1 | `BANK_MAIN` (EUR) | EUR | 9,100.00 | 1.095000 | 9,964.50 | 0.00 |
| J2 inflow | 2 | `BANK_TRANSIT` | USD | 9,964.50 | 1.000000 | 0.00 | 9,964.50 |
| **J2 total** | | | | | | **9,964.50** | **9,964.50** |
| J3 FX loss | 1 | `FX_LOSS_REALIZED` | USD | 35.50 | 1.000000 | 35.50 | 0.00 |
| J3 FX loss | 2 | `BANK_TRANSIT` | USD | 35.50 | 1.000000 | 0.00 | 35.50 |
| **J3 total** | | | | | | **35.50** | **35.50** |

`BANK_TRANSIT`: `10,000.00 debit − 9,964.50 credit − 35.50 credit = 0.00`.

**E8 — Returned supplier payment 2,500.00 USD (T-13).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `BANK_MAIN` | 2,500.00 | 0.00 |
| 2 | `BANK_TRANSIT` | 0.00 | 2,500.00 |
| **Total** | | **2,500.00** | **2,500.00** |

ACP posts `Dr BANK_TRANSIT 2,500.00 / Cr AP_TRADE 2,500.00`; together the transit account nets to
zero and the bank account is restored by CSB. CSB does not credit `AP_TRADE`.

**E9 — Returned customer receipt 1,800.00 USD (T-14).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `BANK_TRANSIT` | 1,800.00 | 0.00 |
| 2 | `BANK_MAIN` | 0.00 | 1,800.00 |
| **Total** | | **1,800.00** | **1,800.00** |

ACR posts `Dr AR_TRADE 1,800.00 / Cr BANK_TRANSIT 1,800.00`; transit nets to zero.

**E10 — Cash-count overage 22.00 USD (T-19).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `CASH_MAIN` (CA-USD-005) | 22.00 | 0.00 |
| 2 | `CASH_OVER_SHORT` | 0.00 | 22.00 |
| **Total** | | **22.00** | **22.00** |

A shortage reverses the sides: `Dr CASH_OVER_SHORT / Cr CASH_MAIN`.

**E11 — Petty-cash voucher 620.00 USD travel (T-21).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `PETTY_CASH_EXPENSE` (travel category account) | 620.00 | 0.00 |
| 2 | `PETTY_CASH` (CA-USD-004) | 0.00 | 620.00 |
| **Total** | | **620.00** | **620.00** |

**E12 — Petty-cash replenishment 2,460.00 USD (T-22).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `PETTY_CASH` | 2,460.00 | 0.00 |
| 2 | `BANK_MAIN` | 0.00 | 2,460.00 |
| **Total** | | **2,460.00** | **2,460.00** |

No expense is posted at replenishment: the 2,450.00 vouchers and the 10.00 shortage were already
recognized, and `2,450.00 + 10.00 = 2,460.00` equals the bank outflow.

**E13 — Unidentified receipt 7,400.00 USD (T-16).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `BANK_MAIN` | 7,400.00 | 0.00 |
| 2 | `BANK_UNRECONCILED` | 0.00 | 7,400.00 |
| **Total** | | **7,400.00** | **7,400.00** |

**E14 — Suspense reclassified to a customer receipt 7,400.00 USD (T-17).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `BANK_UNRECONCILED` | 7,400.00 | 0.00 |
| 2 | `BANK_TRANSIT` | 0.00 | 7,400.00 |
| **Total** | | **7,400.00** | **7,400.00** |

ACR posts `Dr BANK_TRANSIT 7,400.00 / Cr AR_TRADE 7,400.00`; transit nets to zero and the bank account
is not posted twice.

**E15 — Intercompany funding 250,000.00 USD (T-24, T-25).**

| Ledger | Line | Account purpose | Debit | Credit |
|---|---|---|---:|---:|
| LE-100 | 1 | `INTERCOMPANY_RECEIVABLE` (LE-200) | 250,000.00 | 0.00 |
| LE-100 | 2 | `BANK_MAIN` | 0.00 | 250,000.00 |
| **LE-100 total** | | | **250,000.00** | **250,000.00** |
| LE-200 | 1 | `BANK_MAIN` | 250,000.00 | 0.00 |
| LE-200 | 2 | `INTERCOMPANY_PAYABLE` (LE-100) | 0.00 | 250,000.00 |
| **LE-200 total** | | | **250,000.00** | **250,000.00** |

**E16 — Bank charge 1,200.00 USD allocated 60% / 40% (T-10).**

| Line | Account purpose | Cost center | Debit | Credit |
|---|---|---|---:|---:|
| 1 | `BANK_CHARGES` | CC-100 | 720.00 | 0.00 |
| 2 | `BANK_CHARGES` | CC-200 | 480.00 | 0.00 |
| 3 | `BANK_MAIN` | — | 0.00 | 1,200.00 |
| **Total** | | | **1,200.00** | **1,200.00** |

**E17 — Card settlement 10,000.00 USD with 150.00 USD merchant fee (T-26).**

| Module | Line | Account purpose | Debit | Credit |
|---|---|---|---:|---:|
| ACR (peer) | 1 | `BANK_MAIN` | 10,000.00 | 0.00 |
| ACR (peer) | 2 | `AR_TRADE` | 0.00 | 10,000.00 |
| CSB | 1 | `BANK_CHARGES` | 150.00 | 0.00 |
| CSB | 2 | `BANK_MAIN` | 0.00 | 150.00 |
| **Net bank effect** | | | **9,850.00** | |

CSB's own journal balances at 150.00 debit and 150.00 credit. The bank account net movement is
`10,000.00 debit − 150.00 credit = 9,850.00`, equal to the bank credit.

**E18 — Stale cheque write-off 7,800.00 USD (T-31).**

| Line | Account purpose | Debit | Credit |
|---|---|---:|---:|
| 1 | `BANK_MAIN` | 7,800.00 | 0.00 |
| 2 | `BANK_TRANSIT` | 0.00 | 7,800.00 |
| **Total** | | **7,800.00** | **7,800.00** |

ACP posts `Dr BANK_TRANSIT / Cr AP_TRADE 7,800.00` to reopen the supplier liability. CSB does not post
to `AP_TRADE`.

#### 7.6.5 Period, reversal, rounding, idempotency, and rejection rules

1. **Period.** The `posting_date` selects the period. CSB posts only when the period is `Open`, or
   `SoftClosed` with adjustment authority. A rejected period returns CSB-E-024 and leaves the source
   document unposted.
2. **Reversal.** A reversal mirrors every line with debit and credit exchanged, sets
   `entry_type = REVERSAL`, and references `reverses_journal_id`. The reversal date follows the
   configured rule: same period when still open, otherwise the next open period or a specified
   adjustment date. The original journal remains readable.
3. **Rounding.** Each line's functional amount is rounded once to the functional minor unit. If the
   sum of rounded lines differs from the rounded document total, the residual goes to `ROUNDING`; it
   is never absorbed silently into an unrelated line. For a cross-currency transfer, the residual
   flows through `BANK_TRANSIT` and is cleared by the FX journal, so transit is exactly zero at
   completion.
4. **Dimensions.** The mapped account's required dimensions are validated before sending. A missing
   dimension is a local validation failure (CSB-E-003), not a GNL rejection.
5. **Idempotency.** `source_event_id` is unique per ledger. A replay returns the original `journal_id`
   and does not post. CSB stores the request and result together so a retry after a timeout is safe.
6. **Rejection.** A GNL rejection posts nothing. CSB keeps the source document unposted, records the
   rejection reason against it, and allows correction and retry. It never marks a document `Posted`
   before the journal is accepted.
7. **Control-account equality.** The bank GNL account's functional balance equals the translated
   account-currency ledger balance plus cumulative unrealized revaluation. CSB reconciles in account
   currency; MCR owns revaluation and supplies the revaluation result through
   `evt.mcr.revaluation.completed`.
8. **No peer control accounts.** CSB never posts to `AP_TRADE`, `AR_TRADE`, `PAYROLL_PAYABLE`, or a
   PDC clearing account. A CSB journal that would need such a line is a boundary defect and is
   rejected before sending.

#### 7.6.6 FX and revaluation input

- CSB recognizes **realized** FX only on a CSB-owned cross-currency transfer (T-09), using the bank
  conversion rate for the destination amount and the approved spot rate for functional valuation.
- CSB does **not** post unrealized revaluation. It supplies MCR, through `EXT-CSB-MCR-02`, with per
  foreign-currency bank and cash account: account currency, account-currency ledger balance,
  functional ledger balance, period-end date, and the latest rate reference.
- A foreign-currency bank charge or interest item is translated at the transaction-date spot rate;
  the rate and `rate_id` are retained on the journal line.
- If MCR is absent, foreign-currency accounts are not enabled in standalone mode; single-currency
  operation uses the functional currency only.

#### 7.6.7 Reconciliation adjustments

- A missing bank charge or interest item found during reconciliation is posted through T-10, T-11, or
  T-12 and matched to the statement line. A missing direct debit or standing order is posted through a
  CSB-owned withdrawal (T-03-like) to its configured counterparty purpose and matched in the same way.
- An unidentified receipt is posted through T-16; reclassification follows T-17 or T-18; a refund
  follows T-29.
- A bank error is **not** posted. It is a memo `ReconciliationItem` with a signed `BEE` and clears
  when the bank corrects the statement. Only an uncorrected error that the bank confirms it will not
  reverse may be written off through T-36 with authority.
- A stale cheque or deposit is written off through T-31 or T-32, with the peer clearing transit by
the next reconciliation. If the peer is absent, CSB reclassifies the remaining transit balance to
`BANK_UNRECONCILED` with an owner rather than leaving it indefinitely.
- A card settlement reported net of merchant fee is matched as a `NET_GROUP` of the gross receipt
  and the fee; the bank account then nets to the reported credit.
- A residual difference no larger than 0.05 in functional currency may be posted to `ROUNDING`
  through T-35 only with approval and only after every other explanation has been exhausted. The
  default reconciliation tolerance remains 0.00.

### 7.7 Standalone and Degraded Modes

**Standalone definition.** CSB is standalone when it runs with the GNL stub, manual statement entry, manual payment and receipt confirmation, a single currency (the ledger functional currency), and ACP, ACR, PYR, PDC, MCR, and bank-feed integrations disabled. In that mode CSB still performs account setup, opening balances, manual bank and cash transactions, statement entry and validation, reconciliation with matching and sign-off, cash position, petty cash, cash counts, suspense, and forecasts from manual commitments. The only Required peer remains GNL; its stub is defined in §7.7.1.

#### 7.7.1 GNL (Required)

- **What is lost without the real GNL:** no production ledger, no statutory reporting, no period close
  by the real chart, and no real account balances outside CSB.
- **What still works with the stub:** every CSB function that emits a journal works against the stub,
  which accepts balanced journals, resolves the purpose map to a stub chart, rejects duplicate
  `source_event_id`, rejects a closed period, rejects an unbalanced journal, and returns a
  deterministic `journal_id`. The same stub answers `EXT-CSB-GNL-02` from the journals it has accepted,
  returns the posted lines and account-currency balance, and rejects an unmapped account or an
  unknown period.
- **How the actor is informed:** the stub is labelled "Ledger stub — not statutory" in business
  status reporting; a document posted only to the stub is shown with `ledger_mode = STUB`.
- **What is retained:** the full journal request and the stub response, keyed by `source_event_id`,
  so the journal can be replayed to the real GNL after cutover.
- **Production allowed:** No. The GNL stub is for development, acceptance, and controlled cutover
  testing only. Production requires a real GNL.

#### 7.7.2 MCR (Optional)

- **What is lost:** foreign-currency accounts, cross-currency transfers, and FX valuation; the rate
  lookup and revaluation input are unavailable.
- **What still works:** single-currency accounts in the functional currency; all reconciliation,
  cash position, petty cash, counts, and forecasts in that currency; reporting in the functional
  currency.
- **How the actor is informed:** an attempt to open a foreign-currency account or execute a
  cross-currency transfer is rejected with CSB-E-023 and the message "Multi-currency is not enabled;
  only the functional currency is available."
- **What is retained:** no foreign-currency transaction is half-created. A request that needs a rate
  is held in `Draft` with the missing-rate reason, so it can be completed when MCR is enabled.
- **Production allowed:** Yes for a genuinely single-currency legal entity; the limitation is
  recorded in the configuration baseline. A multi-currency legal entity must enable MCR.

#### 7.7.3 ACP (Optional)

- **What is lost:** automatic supplier payment instructions, ACP settlement confirmation, ACP return
  re-opening, and ACP open items in the forecast.
- **What still works:** manual payment confirmation (CSB-FR-022) posts the bank side to
  `BANK_UNRECONCILED`; reconciliation matches the bank movement; the payment is classified later by
  a CSB adjustment; forecasts use manual commitments and the other enabled sources.
- **How the actor is informed:** a manual payment is labelled "Unclassified — ACP not connected" and
  a `SuspenseItem` requires an owner and resolution date.
- **What is retained:** the manual payment, its bank evidence, and the classification path, so ACP can
  link the payment when it becomes available. No ACP liability is created or settled by CSB.
- **Production allowed:** Yes, with a documented manual classification control and a reconciliation
  review of unclassified payments at each period end.

#### 7.7.4 ACR (Optional)

- **What is lost:** customer receipt and deposit advices, clearing confirmation to ACR, and ACR open
  items in the forecast.
- **What still works:** manual deposit entry, statement matching, clearing confirmation, unidentified
  receipt and suspense handling, and cash position.
- **How the actor is informed:** a manual deposit or unidentified credit is labelled "ACR not
  connected" and requires a counterparty purpose or a suspense owner before sign-off.
- **What is retained:** deposit and clearing evidence, and the link to the bank line, so ACR can be
  reconciled later.
- **Production allowed:** Yes, with a documented deposit-review control and suspense aging.

#### 7.7.5 PYR (Optional)

- **What is lost:** automatic net-pay execution, payroll payment advice, and payroll items in the
  forecast.
- **What still works:** manual payroll payment confirmation, reconciliation of the bank movement,
  and forecast of payroll from manual commitments.
- **How the actor is informed:** a payroll payment is labelled "Payroll not connected" and posts to
  `BANK_UNRECONCILED` or a configured payroll clearing purpose.
- **What is retained:** employee payment references and bank evidence, so the payroll module can link
  them later. CSB never recalculates net pay.
- **Production allowed:** Yes, with a documented payroll payment review and a reconciliation of the
  payroll clearing account.

#### 7.7.6 PDC (Optional)

- **What is lost:** cheque deposit and clearing instructions, automatic cheque status advice, and
  PDC maturities in the forecast.
- **What still works:** cheque lines are matched manually to statement lines; deposit and clearing are
  recorded as CSB classifications; a bounce is recorded as a returned item with a memo reason.
- **How the actor is informed:** a cheque line without a PDC link is labelled "Cheque register not
  connected" and requires a manual match or a suspense classification.
- **What is retained:** cheque number, amount, party, and clearing evidence, so PDC can link the
  cheque later.
- **Production allowed:** Yes, with a manual cheque-control log reviewed at each reconciliation.

#### 7.7.7 BANKFEED (Optional)

- **What is lost:** automatic statement delivery and automatic payment submission; statement import
  from a feed and bank acknowledgement are unavailable.
- **What still works:** manual statement entry with independent review, file-based statement import
  prepared by the bank (treated as a statement source), manual payment file submission, and manual
  confirmation of settlement.
- **How the actor is informed:** the account is marked "Manual statement entry" and the
  reconciliation shows the manual-source control requirement; a payment is marked "Manual
  submission" with the operator and evidence.
- **What is retained:** the entered statement, the review evidence, the submission file reference, and
  the bank acknowledgement, so the record is auditable without the feed.
- **Production allowed:** Yes, with dual review of manual statements and a documented bank
  acknowledgement procedure. It is the normal mode for low-volume accounts.

#### 7.7.8 All optional peers absent

With GNL stub only, CSB passes its acceptance suite: account and cash-account setup, opening balances,
manual deposits and withdrawals, manual statement entry, statement validation and duplicate
detection, one-to-one and group matching, missing-entry creation, reconciliation and sign-off with
SoD, cash position and available balance, petty-cash voucher and replenishment, cash count and
variance, suspense and write-off, and forecasts from manual commitments. The standalone kit and the
exact test doubles are listed in Appendix C.

### 7.8 Contract Test Scenarios

Each scenario is acceptable using only this specification plus the stubs in §7.7. The `CTS` identifier
is local to this section and is used in acceptance evidence.

| ID | Interface or feature | Setup | Expected result |
|---|---|---|---|
| CTS-001 | EXT-CSB-GNL-01 | Balanced charge journal, open period | Accepted once; `journal_id` stored; charge `Posted`. |
| CTS-002 | EXT-CSB-GNL-01 | Replay same `source_event_id` | Same journal returned; no second posting. |
| CTS-003 | EXT-CSB-GNL-01 | Closed period | CSB-E-024; charge remains unposted; no partial journal. |
| CTS-004 | EXT-CSB-GNL-01 | Unbalanced journal built by fault injection | Rejected; nothing posted; source remains `Approved`. |
| CTS-005 | EXT-CSB-MCR-01 | USD→EUR SPOT rate 0.910000 on 2026-12-01 | Rate returned and snapshotted. |
| CTS-006 | EXT-CSB-MCR-01 | No rate for date | CSB-E-023; transfer not released. |
| CTS-007 | EXT-CSB-MCR-01 | Stale rate | CSB-E-023 unless an approved manual rate is recorded. |
| CTS-008 | EXT-ACP-CSB-01 | Three-item instruction totalling 12,800.00 USD | Execution `Created`; three items. |
| CTS-009 | EXT-ACP-CSB-01 | Replay same instruction | Original `execution_id`; no duplicate. |
| CTS-010 | EXT-ACP-CSB-01 | Item sum 12,750.00 against 12,800.00 total | CSB-E-014; nothing created. |
| CTS-011 | EXT-ACP-CSB-01 | Inactive bank account | CSB-E-001; instruction rejected. |
| CTS-012 | EXT-ACR-CSB-01 | Deposit 5,200.00 with two receipts | Deposit `Recorded`; no CSB principal journal. |
| CTS-013 | EXT-ACR-CSB-01 | Replay same advice | Original `deposit_id`; no duplicate. |
| CTS-014 | EXT-ACR-CSB-01 | Item sum mismatch | CSB-E-014. |
| CTS-015 | EXT-PYR-CSB-01 | Net-pay instruction 22,000.00 USD | Execution created; three items. |
| CTS-016 | EXT-PYR-CSB-01 | Currency EUR against USD account | CSB-E-004. |
| CTS-017 | EXT-PYR-CSB-01 | Replay same instruction | Original execution; no duplicate. |
| CTS-018 | EXT-PDC-CSB-01 | Received cheque 12,000.00 USD | Deposit `Recorded`; cheque linked. |
| CTS-019 | EXT-PDC-CSB-01 | Bank reports bounce | CSB advises PDC; transit journal balances. |
| CTS-020 | EXT-PDC-CSB-01 | Duplicate instruction | Original deposit returned; no duplicate. |
| CTS-021 | EXT-CSB-BANKFEED-01 | 14-line statement, opening 79,100.00, closing 83,457.15 | `Validated`; totals agree. |
| CTS-022 | EXT-CSB-BANKFEED-01 | Exact replay | CSB-E-005; existing statement unchanged. |
| CTS-023 | EXT-CSB-BANKFEED-01 | Closing 83,457.16 | CSB-E-007; statement `Rejected`. |
| CTS-024 | EXT-CSB-BANKFEED-01 | Opening differs from prior closing | CSB-E-006 unless an approved waiver exists. |
| CTS-025 | EXT-CSB-ACP-01 | Fully settled execution | One advice; all items `SETTLED`; ACP settles. |
| CTS-026 | EXT-CSB-ACP-01 | Returned item | Advice `RETURNED`; ACP reopens; no CSB `AP_TRADE` line. |
| CTS-027 | EXT-CSB-ACP-01 | Replay advice | Acknowledged; no second settlement. |
| CTS-028 | EXT-CSB-ACR-01 | Partial clearing | One advice with cleared and returned items. |
| CTS-029 | EXT-CSB-ACR-01 | Replay advice | Acknowledged; no duplicate application. |
| CTS-030 | EXT-CSB-PYR-01 | One employee returned | Advice `RETURNED` for that employee; others settled. |
| CTS-031 | EXT-CSB-PDC-01 | Cheque cleared | Advice `CLEARED`; PDC clears cheque. |
| CTS-032 | EXT-CSB-PDC-01 | Cheque bounced | Advice `BOUNCED` with reason and charge. |
| CTS-033 | EXT-CSB-BANKFEED-02 | Approved batch submitted | Bank reference stored; execution `Acknowledged`. |
| CTS-034 | EXT-CSB-BANKFEED-02 | Duplicate submission | Original reference returned; no second batch. |
| CTS-035 | EXT-CSB-BANKFEED-02 | Bank rejects batch | Execution `Failed`; no item settled; peer advised. |
| CTS-036 | Auto-match | Debit 1,250.00, cheque 1041, exact candidate | Score 100; matched. |
| CTS-037 | Auto-match | Candidate score 65 | Suggested; not auto-confirmed. |
| CTS-038 | Auto-match | Two candidates 92 and 91 | CSB-E-025; no auto-match. |
| CTS-039 | Group match | 5,200.00 = 3,700.00 + 1,500.00 | One group; matched. |
| CTS-040 | Group match | 10,000.00 split into 6,000.00 + 4,000.00 | Many-to-one matched. |
| CTS-041 | Manual match | Match two eligible items | Difference recalculated; audit stored. |
| CTS-042 | Unmatch | Release a prepared match | Reconciliation returns to `InProgress`. |
| CTS-043 | Missing entry | Unrecorded fee 12.00 | Charge posted; line matched; difference recalculated. |
| CTS-044 | Missing entry | Peer-owned supplier payment | CSB-E-014; peer requested; no CSB principal journal. |
| CTS-045 | Reconciliation | CALC-001 example | Adjusted bank 84,241.90 = adjusted book 84,241.90; difference 0.00. |
| CTS-046 | Reconciliation | Difference 0.01 with 0.00 tolerance | CSB-E-010; sign-off blocked. |
| CTS-047 | Sign-off | Preparer attempts to review | CSB-E-011; blocked. |
| CTS-048 | Reopen | Signed-off reconciliation with a late fee | Prior sign-off revoked; new version; new review required. |
| CTS-049 | Cash position | CALC-003 five-account example | Total available 135,447.15 USD. |
| CTS-050 | Available balance | CALC-002 example | Available 71,457.15; liquidity 121,457.15 USD. |
| CTS-051 | Petty cash | Imprest 3,000.00, counted 540.00 | Replenishment 2,460.00; float 3,000.00; expense 2,460.00. |
| CTS-052 | Cash count | 1,272.00 counted vs 1,250.00 expected | Overage 22.00; journal balances; account unfrozen. |
| CTS-053 | Cash count | Movement during `Submitted` count | CSB-E-021; movement rejected. |
| CTS-054 | Forecast | CALC-007 four-week example | Closings 128,447.15, 114,827.15, 126,527.15, 112,487.15 USD. |
| CTS-055 | Forecast dedupe | PDC linked to ACR invoice | Cheque counted once; invoice excluded `LINKED_DUPLICATE`. |
| CTS-056 | Suspense | 7,400.00 unidentified receipt reclassified to ACR | Transit nets to zero; bank posted once. |
| CTS-057 | FX transfer | 10,000.00 USD → 9,100.00 EUR at spot 1.095 | Loss 35.50 USD; transit zero. |
| CTS-058 | Intercompany | 250,000.00 USD funding | Two balanced ledgers; linked funding group. |
| CTS-059 | Standalone | GNL stub only, all optional peers off | Account setup, manual statement, reconciliation, position, petty cash, count, forecast all pass. |
| CTS-060 | Degraded mode | ACP off, manual payment 4,000.00 | Posted to `BANK_UNRECONCILED`; suspense item open; classification required. |
| CTS-061 | EXT-CSB-GNL-02 | Balance inquiry for BA-USD-001 to 2026-11-30 | Closing balance 84,215.40 USD; all posted lines returned, including a peer journal. |
| CTS-062 | EXT-CSB-GNL-02 | Account not mapped in the ledger | CSB-E-003; reconciliation remains `NotStarted`. |
| CTS-063 | EXT-CSB-GNL-02 | Replay of the same `inquiry_id` | Identical snapshot; no side effect. |
| CTS-064 | EXT-CSB-MCR-02 | EUR account 50,000.00 at 1.085000 | Snapshot accepted; MCR revalues; CSB posts nothing. |
| CTS-065 | EXT-CSB-MCR-02 | Foreign-currency account without a rate | CSB-E-023; no snapshot accepted. |
| CTS-066 | EXT-CSB-MCR-02 | Replay of the same `request_id` | Original acceptance; no duplicate snapshot. |

## 8. Reports and Inquiries

Every report states the business question, grain, parameters, columns, totals, drill-down target,
typical recipients, and reconciliation purpose. Formats and layouts are out of scope.

#### CSB-RPT-001 — Cash position by account

- **Question:** How much cash does each account hold, and how much is available?
- **Grain:** One row per bank or cash account, with a total per currency and per legal entity.
- **Parameters:** Legal entity, account type, currency, as-of date and time, balance policy, freshness threshold (24 hours by default).
- **Columns:** Account, bank, currency, book balance, bank-reported balance and its as-of time, holds,
  minimum balance, available balance, undrawn overdraft, available liquidity, stale flag.
- **Totals:** Per currency and per legal entity; consolidated functional total only after conversion.
- **Drill-down:** Account, then ledger lines or latest statement.
- **Recipients:** Cash Manager / Treasurer, controllers, auditors.
- **Reconciliation purpose:** Detect stale or missing bank balances and explain book-to-bank
  differences before payment decisions.

#### CSB-RPT-002 — Consolidated cash position

- **Question:** What is the group or legal-entity liquidity by currency and account?
- **Grain:** One row per legal entity and currency, then per account.
- **Parameters:** Legal entity or group, as-of date, rate type, rate snapshot, include cash accounts.
- **Columns:** Legal entity, currency, book total, bank-reported total, holds, minimum, available,
  rate, functional available, share of total.
- **Totals:** Functional-currency grand total; original-currency subtotals.
- **Drill-down:** Account position, then statement or ledger.
- **Recipients:** Treasury, CFO, group reporting.
- **Reconciliation purpose:** Prove that consolidated liquidity is built from reconciled account
  positions and a reproducible rate snapshot.

#### CSB-RPT-003 — Available balance and liquidity

- **Question:** How much can be paid from an account today without breaching policy?
- **Grain:** One row per account and currency.
- **Parameters:** Legal entity, account, as-of date, policy, include undrawn overdraft.
- **Columns:** Book basis, bank basis, holds, minimum, available, undrawn overdraft, available
  liquidity, limiting factor.
- **Totals:** Per legal entity and currency.
- **Drill-down:** Holds and minimum-balance components.
- **Recipients:** Payment approvers, Cash Manager.
- **Reconciliation purpose:** Explain why a payment was held or released.

#### CSB-RPT-004 — Bank reconciliation statement

- **Question:** Does the ledger agree with the bank statement after all timing items?
- **Grain:** One row per reconciling item, grouped by reconciliation.
- **Parameters:** Account, period, reconciliation, include cleared items.
- **Columns:** Statement balance, deposits in transit, outstanding cheques, unrecorded credits,
  unrecorded debits, bank errors, adjusted bank balance, ledger balance, adjusted book balance,
  difference, status, preparer, reviewer.
- **Totals:** Adjusted bank and adjusted book, with the difference.
- **Drill-down:** Statement line, bank transaction, peer settlement, suspense item.
- **Recipients:** Controller, auditor, Cash Manager.
- **Reconciliation purpose:** The formal evidence of reconciliation and sign-off.

#### CSB-RPT-005 — Reconciliation status and sign-off register

- **Question:** Which accounts are reconciled, by whom, and which are overdue?
- **Grain:** One row per account and period.
- **Parameters:** Legal entity, period, status, preparer, reviewer, overdue flag.
- **Columns:** Account, period, statement status, reconciliation status, prepared by/at, reviewed
  by/at, difference, open items, oldest item age, sign-off status.
- **Totals:** Count of signed-off, prepared, and not-started accounts; overdue count.
- **Drill-down:** Reconciliation and sign-off evidence.
- **Recipients:** Controller, Cash Manager, auditor.
- **Reconciliation purpose:** Period-close gate and segregation-of-duties evidence.

#### CSB-RPT-006 — Outstanding cheques and deposits in transit

- **Question:** Which cheques and deposits are still timing differences, and how old are they?
- **Grain:** One row per outstanding cheque or deposit in transit.
- **Parameters:** Account, as-of date, item type, minimum age.
- **Columns:** Item type, reference, payer/payee, amount, currency, value date, age, owner, expected
  resolution, status, first-seen reconciliation.
- **Totals:** By type, account, and aging bucket.
- **Drill-down:** Payment execution, deposit, statement line.
- **Recipients:** Reconciliation team, ACP, ACR, PDC.
- **Reconciliation purpose:** Explain the timing difference and drive clearing or escalation.

#### CSB-RPT-007 — Reconciling item aging

- **Question:** Which reconciling items are aging beyond policy?
- **Grain:** One row per open item.
- **Parameters:** Legal entity, account, as-of date, bucket, owner, escalation level.
- **Columns:** Item, type, amount, currency, value date, age, bucket, owner, expected resolution,
  escalation level, status.
- **Totals:** By bucket and by owner.
- **Drill-down:** Item and its source record.
- **Recipients:** Cash Manager, controller, auditor.
- **Reconciliation purpose:** Escalation evidence and stale-item prevention.

#### CSB-RPT-008 — Unmatched statement lines

- **Question:** Which bank entries are still unexplained?
- **Grain:** One row per statement line.
- **Parameters:** Account, statement, period, direction, minimum amount, status.
- **Columns:** Statement, line, value date, direction, amount, reference, counterparty, transaction
  code, status, suggested candidate, score.
- **Totals:** Count and amount by direction and status.
- **Drill-down:** Statement line and candidate records.
- **Recipients:** Reconciliation team.
- **Reconciliation purpose:** Work queue for matching and missing-entry creation.

#### CSB-RPT-009 — Bank statement register

- **Question:** Which statements were received, validated, superseded, or rejected?
- **Grain:** One row per statement version.
- **Parameters:** Account, period, source, status.
- **Columns:** Statement number, account, period, source, opening, closing, line count, status,
  imported by/at, validated by/at, supersedes, version.
- **Totals:** Count and amount by status.
- **Drill-down:** Statement header and lines.
- **Recipients:** Reconciliation team, auditor.
- **Reconciliation purpose:** Completeness and duplicate-control evidence.

#### CSB-RPT-010 — Receipts and deposits register

- **Question:** What receipts were deposited, cleared, or returned?
- **Grain:** One row per deposit batch, with item detail.
- **Parameters:** Legal entity, account, date range, source, method, status.
- **Columns:** Deposit, date, account, source, method, total, cleared, returned, fee, status, bank
  reference, item count.
- **Totals:** By method, source, and status.
- **Drill-down:** Deposit items and bank line.
- **Recipients:** ACR, PDC, Cash Manager.
- **Reconciliation purpose:** Confirm that every deposit reached the bank and every return is
  explained.

#### CSB-RPT-011 — Payments and execution status

- **Question:** What payments were instructed, approved, submitted, settled, failed, or returned?
- **Grain:** One row per payment execution, with item detail.
- **Parameters:** Legal entity, account, date range, source, status, value date.
- **Columns:** Execution, source, instruction, account, value date, total, settled, returned,
  status, bank batch reference, approver, submitter.
- **Totals:** By source and status.
- **Drill-down:** Execution items and settlement advice.
- **Recipients:** ACP, PYR, PDC, treasury.
- **Reconciliation purpose:** Payment completeness and return follow-up.

#### CSB-RPT-012 — Returned items register

- **Question:** Which payments or receipts were returned, why, and what is outstanding?
- **Grain:** One row per returned item.
- **Parameters:** Account, date range, source, reason, status.
- **Columns:** Original settlement, return date, amount, currency, reason, bank reference, transit
  journal, peer advice status, reopened item.
- **Totals:** By reason and source.
- **Drill-down:** Original execution or deposit and the transit journal.
- **Recipients:** ACP, ACR, PDC, Cash Manager.
- **Reconciliation purpose:** Ensure every return is reflected in the bank and in the peer's item.

#### CSB-RPT-013 — Bank charges and interest analysis

- **Question:** What did the bank charge or pay in fees and interest, and how was it allocated?
- **Grain:** One row per charge or interest item.
- **Parameters:** Legal entity, account, date range, charge type, cost center.
- **Columns:** Date, account, type, amount, currency, allocation, cost center, statement line,
  journal, status.
- **Totals:** By type, account, and cost center.
- **Drill-down:** Charge and journal.
- **Recipients:** Treasury, controllers, procurement.
- **Reconciliation purpose:** Confirm that fees and interest on the statement are recorded and
  allocated.

#### CSB-RPT-014 — Cash forecast

- **Question:** What cash is expected by week or month, and what is the closing position?
- **Grain:** One row per forecast item and one row per bucket.
- **Parameters:** Legal entity, accounts, horizon, scenario, start date, include confidence.
- **Columns:** Source, reference, expected date, direction, amount, confidence, included, exclusion
  reason; bucket inflows, outflows, net, closing.
- **Totals:** Total inflows, outflows, net, closing by bucket.
- **Drill-down:** Source document and settlement link.
- **Recipients:** Treasury, CFO, lenders where required.
- **Reconciliation purpose:** Show that opening cash plus forecast flows explains each closing
  balance.

#### CSB-RPT-015 — Forecast versus actual

- **Question:** How accurate was the forecast, and what explains the variance?
- **Grain:** One row per bucket and source.
- **Parameters:** Forecast version, actual position date, variance threshold.
- **Columns:** Bucket, forecast closing, actual available, variance, variance percent, explained
  amount, explanation, owner.
- **Totals:** Absolute variance and accuracy by horizon.
- **Drill-down:** Forecast items and actual cash position.
- **Recipients:** Treasury, CFO, auditor.
- **Reconciliation purpose:** Learning loop and evidence that the forecast is reviewed, not
  overwritten.

#### CSB-RPT-016 — Petty-cash float and voucher register

- **Question:** What is in each float, what was spent, and when must it be replenished?
- **Grain:** One row per float and one row per voucher.
- **Parameters:** Legal entity, custodian, float, date range, category, status.
- **Columns:** Float, custodian, imprest, current balance, spent since last replenishment, threshold,
  vouchers by category, last count, last replenishment, status.
- **Totals:** By float and category.
- **Drill-down:** Voucher, receipt, count, replenishment.
- **Recipients:** Cash Manager, custodian, auditor.
- **Reconciliation purpose:** Prove imprest conservation and expense recognition.

#### CSB-RPT-017 — Cash count and variance register

- **Question:** Which counts were performed, what variances arose, and who approved them?
- **Grain:** One row per count, with denomination detail.
- **Parameters:** Legal entity, account, count type, date range, variance direction.
- **Columns:** Count, account, type, date/time, counter, witness, expected, counted, variance,
  direction, approval, journal, status, evidence.
- **Totals:** Count and variance by account and type.
- **Drill-down:** Denomination lines and variance journal.
- **Recipients:** Cash Manager, auditor.
- **Reconciliation purpose:** Cash-control evidence and variance trend.

#### CSB-RPT-018 — Suspense and unclaimed items

- **Question:** What money is unidentified, who owns it, and is it near escheatment?
- **Grain:** One row per suspense item.
- **Parameters:** Legal entity, account, reason, age, status, jurisdiction.
- **Columns:** Item, account, amount, received date, age, reason, owner, investigation status,
  expected resolution, unclaimed date, resolution.
- **Totals:** By reason and age bucket.
- **Drill-down:** Statement line or bank transaction and resolution journal.
- **Recipients:** Cash Manager, compliance, auditor.
- **Reconciliation purpose:** Prevent unrecognized revenue and unclaimed-property breaches.

#### CSB-RPT-019 — Bank account and signatory master

- **Question:** Which accounts exist, who can act on them, and are the mandates current?
- **Grain:** One row per account, with signatory detail.
- **Parameters:** Legal entity, bank, status, signatory expiry.
- **Columns:** Account, bank, IBAN or masked number, currency, type, GNL account, status, signatories,
  limits, overdraft, minimum, effective dates, last change approval.
- **Totals:** Count of active, suspended, and closed accounts; expiring mandates.
- **Drill-down:** Account version history and approval evidence.
- **Recipients:** Treasury, internal audit, compliance.
- **Reconciliation purpose:** Master-data control and bank-mandate review.

#### CSB-RPT-020 — Transfer and intercompany funding register

- **Question:** What transfers and intercompany fundings occurred, and are both legs complete?
- **Grain:** One row per transfer or funding group.
- **Parameters:** Legal entity, date range, currency, status, counterparty entity.
- **Columns:** Transfer, from account, to account, source amount, destination amount, rate, FX
  result, value date, status, out journal, in journal, funding group.
- **Totals:** By currency, status, and counterparty.
- **Drill-down:** Transfer journals and intercompany evidence.
- **Recipients:** Treasury, controllers, auditor.
- **Reconciliation purpose:** Prove both legs posted and transit is zero.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The same actor may not hold both capabilities in each pair. Where an actor holds conflicting roles,
the system prevents the second action and requires another eligible actor.

| Capability A | Capability B | Reason |
|---|---|---|
| Create or change a bank account, signatory, or limit | Execute or release a payment from that account | Prevents self-granted payment authority. |
| Approve a payment batch | Submit the same batch to the bank | The approver must not also release. |
| Submit or release a payment | Reconcile the same bank account for the period | The payer must not certify the payer's own bank activity. |
| Prepare a reconciliation | Review or sign off the same reconciliation | Independent review is the core reconciliation control. |
| Import or manually enter a statement | Review or sign off the reconciliation that uses that manual statement | Manual statement content must be independently accepted. |
| Custody of a petty-cash float | Approve that float's vouchers or replenishment | Custodian must not self-approve. |
| Perform a cash count | Approve its variance | Counter must not approve the result. |
| Investigate a suspense item | Approve its write-off or escheatment | Investigation and disposal are separate decisions. |
| Change a bank account's GNL mapping | Reconcile that account | Mapping changes affect the reconciliation. |

### 9.2 Approval Matrix

| Action | Threshold | Required approvers | Dual control | Delegation |
|---|---|---|---|---|
| Create or change a bank account, signatory, limit, or GNL mapping | Any | Cash Manager / Treasurer, plus a second approver for a signatory or limit change | Yes for signatory and limit changes | Delegation allowed to a named deputy with the same authority and an expiry. |
| Approve a payment batch | Below the configured dual-control threshold | One Payment Approver | No | Delegation allowed with an expiry. |
| Approve a payment batch | At or above the configured dual-control threshold | Two distinct Payment Approvers, one of whom may be the Cash Manager | Yes | No delegation of both steps to the same person. |
| Release a payment to the bank | Any approved batch | Payment Operator | The approver and operator must differ | No. |
| Reconcile and sign off | Any | Preparer and Reconciliation Reviewer | Yes | Reviewer delegation allowed only to an actor with review authority and not the preparer. |
| Reopen a signed-off reconciliation | Any | Cash Manager / Treasurer, plus the reviewer for a signed-off period | Yes | No. |
| Write off a stale item or suspense item | At or below the write-off limit | Cash Manager / Treasurer | No | Delegation allowed to a controller. |
| Write off a stale item or suspense item | Above the write-off limit | Cash Manager / Treasurer and Controller or CFO | Yes | No. |
| Approve a cash-count variance | At or below tolerance | Cash Manager / Treasurer | No | Delegation allowed. |
| Approve a cash-count variance | Above tolerance | Cash Manager / Treasurer and Finance Manager, with investigation | Yes | No. |
| Change a petty-cash imprest | Any | Cash Manager / Treasurer and Controller | Yes | No. |
| Escheat an unclaimed receipt | Jurisdiction period elapsed | Compliance Officer and Controller | Yes | No. |

### 9.3 Audit Trail

Every controlled action records: actor, role, timestamp, object type and identifier, before and after
summary, reason, approval reference, and source. The following are immutable or evidence-retained:

- Bank and cash account version history, including prior IBAN, GNL mapping, signatories, limits, and
  effective dates.
- Statement header, lines, source, fingerprint, validation result, supersession chain, and import
  evidence.
- Every match, unmatch, missing-entry creation, and reconciliation item, with rule, score, and actor.
- Reconciliation totals, difference, preparer, reviewer, sign-off, reopen reason, and evidence.
- Payment instruction snapshot, approval decisions, submission evidence, bank reference, settlement
  advice, return reason, and peer acknowledgement.
- Receipt deposit snapshot, clearing and return advice, merchant fee, and peer acknowledgement.
- Petty-cash vouchers, receipts, replenishment, counts, variances, approvals, and handover signatures.
- Cash-count denominations, expected balance, counted amount, variance, approval, journal, and
  evidence.
- Suspense owner, investigation notes, resolution, and escheatment or write-off approval.
- Forecast version, assumptions, exclusions, approvals, and variance explanations.

Audit access is read-only and includes auditors. A posted or signed-off record is never deleted; a
retention expiry is a controlled archival action, not a deletion of audit evidence.

### 9.4 Reconciliation and Period Controls

| Control | Rule |
|---|---|
| Reconciliation frequency | Every bank account is reconciled for every statement cycle; every cash account is counted at least at the configured frequency and at period end. |
| Tolerance at sign-off | Zero difference by default; a configured tolerance above zero requires Cash Manager approval and is reported separately. |
| Unposted bank items | No sign-off while an unrecorded bank credit or debit remains; it must be posted, classified as a bank error, or placed in suspense with an owner. |
| Open-item aging | Items are aged at each reconciliation; beyond the first threshold they need an expected resolution date; beyond the second they escalate. |
| Review and sign-off | The preparer and reviewer are different actors; the reviewer examines statement, matches, journals, and open items. |
| Lock | Sign-off locks the statement and reconciliation. A reopen needs authority, reason, and evidence, and creates a new version. |
| Period-close gate | A period cannot close for a legal entity while a bank account with activity in the period has no signed-off reconciliation, unless an approved exception is recorded by the Controller. |
| Adjustment path | After a period is permanently locked, corrections go to an authorized adjustment period with disclosure; the original reconciliation remains intact. |
| Cash count freeze | No cash movement is posted while a count is open; a count variance is posted before the account is unfrozen. |
| Petty-cash control | Imprest is fixed; replenishment restores it; a change requires dual approval; a handover requires a joint count. |

### 9.5 Compliance and Retention

- **Bank mandates.** Signatory and limit changes are effective-dated, approved, and evidenced by a
  bank mandate or board resolution reference. The prior mandate is retained.
- **Statements and reconciliations.** Statements, reconciliations, sign-offs, and supporting matches
  are retained for the jurisdiction's statutory period. The default is seven years from the end of
  the fiscal year, parameterized by jurisdiction and effective date.
- **Payment evidence.** Payment instructions, approvals, submission files, bank references,
  settlement advices, and return reasons are retained for the same period.
- **Petty cash and counts.** Vouchers, receipts, counts, variances, and approvals are retained for the
  statutory period and are available to auditors.
- **Unclaimed property.** Receipts that remain unidentified beyond the jurisdiction's period are
  transferred to `UNCLAIMED_RECEIPTS` and reported under the applicable unclaimed-property regime.
  The period and reporting calendar are configuration, not a universal rule.
- **Legal hold.** A legal hold suspends retention expiry for the named accounts, periods, or
  documents; the hold, its scope, and its release are audited.
- **Data privacy.** Payment files contain payee data; access is limited to payment, reconciliation,
  audit, and compliance roles, and reports avoid full account numbers where a masked number suffices.

## 10. Configuration Parameters

Configuration is business policy. Each parameter is scoped to a legal entity, ledger, bank account,
or module, and changes are effective-dated where they affect evidence or approvals.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective |
|---|---|---|---|---|---|---|---|
| CSB-CFG-001 | Auto-match amount tolerance | money | 0.00 | 0.00–1.00 | Bank account | Amounts differing by no more than this can still match; a non-zero tolerance is reported. | Immediate |
| CSB-CFG-002 | Auto-match date window | int (days) | 5 | 0–30 | Bank account | Maximum value-date difference for a candidate match. | Immediate |
| CSB-CFG-003 | Auto-match confirmation threshold | decimal(5,2) | 90.00 | 60.00–100.00 | Bank account | Score at or above which a unique top candidate is auto-confirmed; 60–89 is a suggestion. | Immediate |
| CSB-CFG-004 | Group-match maximum size | int | 5 | 2–10 | Bank account | Maximum members in a one-to-many or many-to-many group. | Immediate |
| CSB-CFG-005 | Reconciliation difference tolerance | money | 0.00 | 0.00–0.05 | Legal entity | Difference permitted at sign-off; above zero requires Cash Manager approval and separate reporting. | From date |
| CSB-CFG-006 | Reviewer sign-off required | bool | true | true (production); false (test only) | Legal entity | Independent review is mandatory in production; the false value is permitted only in a non-production test environment and is rejected by the production configuration check. | From date |
| CSB-CFG-007 | Reopen authority | role | Cash Manager / Treasurer | Cash Manager, Controller, CFO | Legal entity | Minimum role that may reopen a signed-off reconciliation. | Immediate |
| CSB-CFG-008 | Statement continuity enforcement | bool | true | true, false | Bank account | Whether opening balance must equal the prior closing balance; false requires an approved waiver per statement. | Immediate |
| CSB-CFG-009 | Payment dual-control threshold | money | 50,000.00 USD equivalent | 0.00–unbounded | Legal entity | At or above this amount, two distinct approvers are required. | From date |
| CSB-CFG-010 | Payment cut-off time | time | 15:00 local | 00:00–23:59 | Bank channel / account | Latest time a batch is accepted for the value date; a later batch moves to the next banking day. | Immediate |
| CSB-CFG-011 | Available-balance policy | enum | CONSERVATIVE | CONSERVATIVE, BANK_REPORTED, BOOK | Legal entity | Which balance basis limits payments; conservative uses the lower of book and bank. | From date |
| CSB-CFG-012 | Open-item escalation days | array(int) | [30, 60, 90] | 1–365 ascending | Bank account / legal entity | Ages at which an open item moves to escalation levels 1, 2, and 3. | From date |
| CSB-CFG-013 | Stale-item write-off threshold | money | 5,000.00 USD equivalent | 0.00–unbounded | Legal entity | Maximum amount a single actor may write off; above it requires dual approval. | From date |
| CSB-CFG-014 | Cash-count variance tolerance | money | 25.00 | 0.00–unbounded | Cash account | Variance within tolerance is approved by the Cash Manager; above it requires a Finance Manager. | From date |
| CSB-CFG-015 | Petty-cash replenishment threshold | decimal(5,2) percent | 30.00 | 0.00–100.00 | Petty-cash float | Spent percentage of the imprest at which replenishment is triggered. | From date |
| CSB-CFG-016 | Petty-cash voucher limit | money | 1,000.00 | 0.00–imprest | Petty-cash float | Maximum single voucher amount; also capped by the imprest. | From date |
| CSB-CFG-017 | Forecast collection factors | table | 0–30: 100%, 31–60: 90%, 61–90: 75%, >90: 50% | 0–100% per bucket | Legal entity | Expected collection percentage applied to receivables by aging bucket. | From date |
| CSB-CFG-018 | Forecast payment lag | int (days) | 3 | 0–30 | Legal entity | Days after the due date used to schedule payable outflows when no payment date is known. | Immediate |
| CSB-CFG-019 | Manual counterparty purposes | list of purposes | `OTHER_INCOME`, `RENT_EXPENSE` | Active non-trade purposes | Ledger | Purposes selectable for CSB-owned deposits, withdrawals, standing orders, and suspense reclassification. | From date |
| CSB-CFG-020 | Unclaimed-property period | int (months) | 36 | 12–120 | Jurisdiction | Period after which an unidentified receipt is transferred to `UNCLAIMED_RECEIPTS`; jurisdiction and effective date are mandatory. | From date |

## 11. Edge Cases and Error Handling

1. **Statement arrives after the period is closed.** CSB imports and validates it, but does not post
   into the closed period. The reconciliation is prepared for the statement period, and any adjusting
   journal is posted to the next open period with a reference to the closed-period statement. The
   closed-period reconciliation remains signed off; the correction is disclosed.
2. **The bank reverses its own error.** The erroneous statement line is reclassified as a bank error;
   when the correcting line appears, both clear as a pair. No journal is posted for the bank error
   itself. If the bank confirms it will not correct, T-36 applies with authority.
3. **A payment file is submitted twice.** The second submission is rejected by `submission_id`
   idempotency and the original bank reference is returned. If the bank nevertheless debits twice,
   the duplicate debit is a bank error until the bank reverses it.
4. **A payment settles net of a deduction.** The bank advises the gross item and a separate charge.
   CSB records the item as settled for the gross amount and the charge through T-10; it does not
   reduce the peer's settled amount unless the peer advises a partial settlement.
5. **A return arrives after reconciliation sign-off.** CSB records the return, posts the bank-side
   transit journal, and advises the peer. The signed-off reconciliation remains valid for its period;
   the return is a reconciling item in the next period, and the prior reconciliation is reopened only
   if the return belongs to the signed-off period and the policy requires restatement.
6. **A cheque remains outstanding beyond the stale threshold.** CSB investigates with ACP or PDC,
   confirms with the bank that it has not cleared, and writes it off through T-31 with authority. ACP
   reopens or replaces the liability; CSB does not credit `AP_TRADE`.
7. **A deposit in transit is lost.** CSB investigates with the bank and the depositor. If the deposit
   will never clear, T-32 removes the overstated bank balance and the peer reopens the receivable.
8. **A card chargeback occurs after clearing.** CSB records a returned receipt through T-14 and
   advises ACR; the merchant fee for the chargeback is posted through T-15. The original clearing
   remains in history.
9. **No exchange rate is available.** The cross-currency transfer or foreign-currency journal is
   blocked with CSB-E-023. A manually approved rate may be used with an expiry and approver, marked
   `Manual` in the journal evidence; it is not presented as a market rate.
10. **Petty cash would go negative.** The voucher is rejected with CSB-E-018. The custodian must
    replenish or correct the float; a negative float is never posted.
11. **A cash count cannot be completed because of a system outage.** The count is documented on paper
    with counter and witness signatures, movements remain frozen at the last recorded cut-off, and the
    count is entered later with dual approval. The paper evidence is retained.
12. **A custodian leaves without a handover.** The Cash Manager suspends the float, performs a
    surprise count with a witness, and appoints an interim custodian. The missing handover is a
    control incident; the float is not reactivated until reconciled.
13. **An unidentified receipt is never claimed.** It is aged, investigated, and transferred to
    `UNCLAIMED_RECEIPTS` when the jurisdiction period elapses. It is never recognized as revenue by
    default and is never paid out to an unverified claimant.
14. **The second intercompany leg fails.** The transfer remains `InTransit`, the first leg is retained,
    and an incident is raised. The receiver leg is retried only after confirming that no duplicate
    exists; a one-sided completion is never accepted.
15. **The bank changes the account IBAN.** The account master change is effective-dated and approved;
    the old IBAN remains on historical statements and matches. New payments use the new IBAN after
    the effective date.
16. **A manual statement entry is wrong.** Before validation, the preparer corrects it. After
    validation but before reconciliation, it is rejected and re-entered. After sign-off, the
    reconciliation is reopened and a superseding statement is used; the erroneous statement is
    retained as `Superseded`.
17. **An account is overdrawn.** Available balance is negative and reported; payments are blocked
    unless the approved overdraft covers them. The overdraft is a facility, not a cash balance, and is
    reported separately.
18. **A zero-amount statement line appears.** It is rejected by validation (CSB-E-007) unless the bank
    supplies it as an informational correction with a non-zero related line; it is never matched to a
    payment.
19. **A foreign-currency account is closed with a residual balance.** Closure is blocked until the
    balance is transferred or written off with authority. The final transfer uses the closing-date
    rate and the FX result is posted before closure.
20. **A suspense item turns out to duplicate an already posted receipt.** The duplicate is not
    re-posted. CSB reverses the suspense entry through T-29 or reclassifies it to the correct peer
    link, and the duplicate bank line is marked `Excluded` with evidence.

## 12. Assumptions and Open Questions

### 12.1 Assumptions

- **A-1.** Each legal entity has one primary ledger and one functional currency for CSB postings.
  Secondary ledgers, if any, receive CSB journals through the same GNL contract.
- **A-2.** The bank statement is the authoritative record of what the bank did. The ledger is the
  authoritative record of what the organization recorded. Reconciliation explains the difference; it
  does not make one record overwrite the other.
- **A-3.** A peer that requests payment or deposit execution has already approved the business
  transaction under its own policy. CSB validates execution-specific controls, not invoice correctness.
- **A-4.** A bank return or chargeback is a bank fact, not a reversal of the peer's business decision.
  The peer decides whether to reattempt, replace, or write off its item.
- **A-5.** Cash accounts are physically controlled and counted; their book balances are supported by
  counts and vouchers, not by bank statements.
- **A-6.** The organization may hold accounts in multiple currencies, but a single account holds one
  currency. Cross-currency movement happens through a transfer or a conversion, never by posting a
  different currency to the account.
- **A-7.** Bank connectivity and file formats are implementation concerns. CSB requires the business
  fields defined in §7.2 and §7.3, not a specific encoding.
- **A-8.** Retention and unclaimed-property periods are jurisdiction-specific and are configured with
  a jurisdiction and effective date; the seven-year and 36-month defaults are illustrative, not
  universal law.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| CSB-OQ-001 | Does the peer or CSB post the principal settlement journal for a payment or receipt? The working rule is that the peer owning the transaction posts the principal and bank leg (for example `Dr AP_TRADE / Cr BANK_MAIN`), while CSB posts only its own charges, interest, transfers, counts, and return legs through `BANK_TRANSIT`. | Affects the boundary, the transit clearing process, and the timing of the bank GNL balance. | Confirm the rule at project level. If CSB is later made to post the principal, the peer contract and the control-account prohibition must change together. |
| CSB-OQ-002 | Should card acquiring be modelled gross with a separate merchant fee, or net with the fee embedded in the bank credit? This specification uses gross receipt plus CSB fee. | Affects ACR receipt amount, bank reconciliation, and fee analysis. | Confirm with the card acquirer and ACR; if net, ACR posts the net receipt and CSB does not post the fee separately. |
| CSB-OQ-003 | Is intercompany funding a CSB responsibility or a separate treasury/GNL responsibility? This specification records principal in CSB and leaves interest and elimination outside. | Affects intercompany loan accounting and consolidation. | Confirm treasury ownership; if moved, CSB keeps only the bank transfer and the intercompany journals move to GNL. |
| CSB-OQ-004 | Which jurisdictions and effective dates apply to unclaimed property, and what reporting calendar is required? | Affects suspense aging, liability recognition, and escheatment filing. | Legal and compliance to supply a jurisdiction matrix as configuration. |
| CSB-OQ-005 | How much statement-format variation must CSB accept beyond the business fields defined here (for example, bank-specific narrative structures)? | Affects import configuration and mapping effort, not the business model. | Treat as implementation configuration; require at minimum the fields in §7.2 EXT-CSB-BANKFEED-01. |
| CSB-OQ-006 | Is the consolidation of bank and cash accounts into one `BankAccount` aggregate acceptable, or is a separate `CashAccount` entity required? This specification consolidates them and groups cash-specific fields in `cash_profile`. | Affects entity naming, interfaces, and reports, not the business rules. | Confirm with the data architecture review; if separated, preserve the shared identity, currency, GNL mapping, and lifecycle contract. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources were opened and read on 2026-12-06. Only sources actually consulted are listed; no source
code, repository, database schema, private API, or vendor internal design document was used.

| ID | Source | Publisher | URL | What it informed |
|---|---|---|---|---|
| S1 | Reconciliation Matching Rules (Oracle Fusion Cash Management) | Oracle | https://docs.oracle.com/en/cloud/saas/financials/25d/fairp/reconciliation-matching-rules.html | One-to-one, one-to-many, many-to-one, many-to-many and zero-amount matching; grouping attributes; amount, date, reference, and transaction-type criteria; transaction sources. |
| S2 | Integrating BAI, SWIFT MT940, and CAMT.053 Format Bank File Transactions | Oracle | https://docs.oracle.com/en/cloud/saas/enterprise-performance-management-common/diepm/integrations_bai_adding_source_104x758c3e29_106x758c5280.html | Business fields of bank statements: statement identification, account, period, opening and closing balances, value and booking dates, credit/debit indicator, bank transaction code, references, return reason, counterparty, remittance information. |
| S3 | Advanced bank reconciliation setup process | Microsoft Learn (Dynamics 365 Finance) | https://learn.microsoft.com/en-us/dynamics365/finance/cash-bank-management/configure-advanced-bank-reconciliation | Bank transaction types and transaction-code mapping; matching rules and rule sets; allowed penny difference; BAI2, MT940, CAMT.053, and CSV as statement sources; using the statement as confirmation of an electronic payment. |
| S4 | Imprest Petty Cash | Double Entry Bookkeeping | https://www.double-entry-bookkeeping.com/bank-cash/imprest-petty-cash/ | Imprest conservation (`cash held + vouchers = imprest`), replenishment as `imprest − cash held`, and treatment of an unexplained difference. |
| S5 | Bank Reconciliation: In-Depth Explanation with Examples | AccountingCoach | https://www.accountingcoach.com/bank-reconciliation/explanation | Adjusted bank and book balances; outstanding cheques; deposits in transit; bank fees and returned items; independent preparation of the reconciliation. |
| S6 | 13 Week Cash Flow Forecast: Build One You Can Trust | Upflow | https://upflow.io/blog/cfo-reads/13-week-cash-flow-forecast | Direct-method weekly forecast; opening reconciled cash; invoice-level receipts; scheduled disbursements; rolling variance review; double-count pitfalls such as unapplied cash and disputed invoices. |

Two further pages were attempted but returned unavailable or truncated content at access time (a
SWIFT market-practice page and a Xero reconciliation guide). They are not cited and no statement in
this specification relies on them.

### 13.2 Derivation Notes

**Sourced (S).** The following statements are informed by the sources above and restated in this
specification's own terms: statement business fields and balance continuity (S2, S3); matching types,
grouping attributes, and amount/date/reference criteria (S1, S3); transaction-code mapping and
allowed difference in matching (S3); imprest conservation and replenishment arithmetic (S4); adjusted
bank and book balance concepts, outstanding cheques, deposits in transit, bank fees, and returned
items (S5); direct-method forecast structure and the risk of double counting unapplied cash or
disputed invoices (S6).

**Derived (D).** The following are the project's own business analysis and carry no third-party
claim: the CSB ownership boundary and the peer-posts-principal / CSB-posts-bank-side rule; the
`BANK_TRANSIT` bridge for returns, suspense, stale items, and intercompany; the exact reconciliation
sign convention and the `BEE` treatment of bank errors; the available-balance formula with holds,
minimum balance, conservative policy, and undrawn overdraft; the auto-match scoring weights and
deterministic tie-breaks; the group-match bounded search and ambiguity rule; the forecast
deduplication rules and settlement-link priority; the petty-cash posting-timing choice (expense at
voucher, transfer at replenishment); the cash-count variance treatment; the suspense and
unclaimed-property path; the GNL posting templates and the prohibition on CSB posting to peer trade
control accounts; the approval matrix, segregation pairs, and configuration defaults.

**Jurisdiction and currency.** Retention, unclaimed-property periods, and bank-mandate requirements
are marked as jurisdiction configuration. Amounts use ISO 4217 currency codes and minor units. The
worked examples use USD, EUR, and GBP for illustration only.

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| CSB-FR-001 | Create a bank | Must | 3.1 |
| CSB-FR-002 | Open a bank account | Must | 3.1 |
| CSB-FR-003 | Open a cash or petty-cash account | Must | 3.1 |
| CSB-FR-004 | Change bank or cash account master data | Must | 3.1 |
| CSB-FR-005 | Suspend or close an account | Must | 3.1 |
| CSB-FR-006 | Record an account opening balance | Must | 3.1 |
| CSB-FR-007 | Record a deposit | Must | 3.2 |
| CSB-FR-008 | Record a withdrawal | Must | 3.2 |
| CSB-FR-009 | Record a bank charge | Must | 3.2 |
| CSB-FR-010 | Record bank interest | Must | 3.2 |
| CSB-FR-011 | Record a returned item | Must | 3.2 |
| CSB-FR-012 | Maintain standing orders and direct debits | Should | 3.2 |
| CSB-FR-013 | Reverse a posted bank transaction | Must | 3.2 |
| CSB-FR-014 | Transfer between accounts in the same currency | Must | 3.3 |
| CSB-FR-015 | Transfer between accounts in different currencies | Must | 3.3 |
| CSB-FR-016 | Record intercompany funding | Should | 3.3 |
| CSB-FR-017 | Accept a payment instruction | Must | 3.4 |
| CSB-FR-018 | Validate and approve a payment batch | Must | 3.4 |
| CSB-FR-019 | Submit a payment batch to the bank | Must | 3.4 |
| CSB-FR-020 | Confirm payment settlement | Must | 3.4 |
| CSB-FR-021 | Handle rejection, return, stop, or recall | Must | 3.4 |
| CSB-FR-022 | Confirm a payment manually | Must | 3.4 |
| CSB-FR-023 | Record a receipt or deposit batch | Must | 3.5 |
| CSB-FR-024 | Confirm receipt clearing | Must | 3.5 |
| CSB-FR-025 | Record an unidentified receipt | Must | 3.5 |
| CSB-FR-026 | Import a bank statement | Must | 3.6 |
| CSB-FR-027 | Enter a bank statement manually | Must | 3.6 |
| CSB-FR-028 | Validate a bank statement | Must | 3.6 |
| CSB-FR-029 | Detect duplicate and superseding statements | Must | 3.6 |
| CSB-FR-030 | Start a reconciliation | Must | 3.7 |
| CSB-FR-031 | Auto-match statement lines | Must | 3.7 |
| CSB-FR-032 | Match groups | Must | 3.7 |
| CSB-FR-033 | Match and unmatch manually | Must | 3.7 |
| CSB-FR-034 | Create a missing entry from a statement line | Must | 3.7 |
| CSB-FR-035 | Reconcile outstanding items | Must | 3.7 |
| CSB-FR-036 | Sign off a reconciliation | Must | 3.7 |
| CSB-FR-037 | Reopen and relock a reconciliation | Must | 3.7 |
| CSB-FR-038 | Age and escalate open reconciling items | Should | 3.8 |
| CSB-FR-039 | Write off or adjust a stale reconciling item | Should | 3.8 |
| CSB-FR-040 | Report the cash position | Must | 3.9 |
| CSB-FR-041 | Calculate available balance | Must | 3.9 |
| CSB-FR-042 | Consolidate a multi-currency cash position | Must | 3.9 |
| CSB-FR-043 | Generate a cash forecast | Must | 3.10 |
| CSB-FR-044 | Exclude double-counted forecast items | Must | 3.10 |
| CSB-FR-045 | Maintain forecast scenarios and manual commitments | Should | 3.10 |
| CSB-FR-046 | Compare forecast with actual cash | Should | 3.10 |
| CSB-FR-047 | Issue a petty-cash voucher | Must | 3.11 |
| CSB-FR-048 | Replenish a petty-cash float | Must | 3.11 |
| CSB-FR-049 | Change the petty-cash custodian | Must | 3.11 |
| CSB-FR-050 | Close a petty-cash float | Should | 3.11 |
| CSB-FR-051 | Perform a cash count | Must | 3.12 |
| CSB-FR-052 | Approve and post a cash-count variance | Must | 3.12 |
| CSB-FR-053 | Perform a surprise count and freeze movements | Should | 3.12 |
| CSB-FR-054 | Investigate and reclassify a suspense item | Must | 3.13 |
| CSB-FR-055 | Age, escheat, or write off a suspense item | Should | 3.13 |

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Adjusted bank balance | The statement closing balance plus deposits in transit, minus outstanding cheques, plus the signed bank-error effect. |
| Adjusted book balance | The ledger balance plus bank credits not yet recorded, minus bank debits not yet recorded. |
| Available balance | The usable cash in an account: the lower of the book basis and the bank-reported basis after holds and minimum balance, under the configured policy. |
| Available liquidity | Available balance plus undrawn approved overdraft. Reported separately from cash. |
| BAI2 | A public bank-statement content family. CSB defines the business fields it needs; encoding is an implementation concern. |
| Bank account | An account held at a financial institution for one legal entity in one currency. |
| Bank error | A statement entry the bank recorded incorrectly. It is a memo reconciling item until corrected; CSB does not post it. |
| Bank statement | The bank's record of entries and balances for an account and period, imported, entered manually, or received from a feed. |
| Bank transaction code | A bank's code classifying a statement line. CSB maps it to a local transaction type and flags unknown codes. |
| BANK_TRANSIT | The account purpose that bridges a bank-side leg and a peer-side leg for transfers, returns, stale items, and suspense reclassifications. It must net to zero at completion. |
| BCR / BDR | Bank credits or debits on the statement not yet recorded in the ledger (positive magnitudes). |
| BEE | The signed bank-error effect used in CALC-001; positive when the statement understates the correct bank balance. |
| Booking date | The date the bank posts an entry to its own books. |
| CAMT.053 | An ISO 20022 bank-to-customer statement content family. CSB uses its business fields, not its technical encoding. |
| Cash account | A physical cash holding point, modelled as a `BankAccount` with `account_type` `CASH` or `PETTY_CASH`. |
| Cash count | A controlled denomination count of a cash account compared with the expected book balance. |
| Cash forecast | A projected view of expected receipts and payments by date bucket, with opening and closing balances. |
| Cash position | A point-in-time view of book balance, bank-reported balance, holds, minimum balance, and available balance. |
| Counterparty purpose | A configured GNL purpose selected for a CSB-owned deposit, withdrawal, standing order, direct debit, or suspense reclassification. |
| Deposit in transit (DIT) | A receipt already recorded and posted to the bank account but not yet credited on the statement. |
| Direct debit | A recurring collection initiated by the beneficiary under a mandate held by the bank. |
| Functional currency | The currency of the ledger in which CSB journals are balanced. |
| Group match | A match of one statement line to several records, several lines to one record, or several to several. |
| Hold | An amount reserved within a reported balance, such as a lien, a compensating balance, or a card reserve. Uncollected deposits are explained by DIT, not by a hold. |
| Imprest | The fixed amount of a petty-cash float. Cash on hand plus approved vouchers should equal the imprest. |
| Intercompany funding | A principal transfer between legal entities, recorded as an intercompany receivable by the payer and a payable by the receiver. |
| Ledger balance | The account-currency balance of the bank or cash account derived from posted journal lines; debit-positive. |
| Lock | The state after sign-off in which a statement and reconciliation cannot change without an authorized reopen. |
| Many-to-one | A group match of several statement lines to one record. |
| Matching rule | A configured rule with amount tolerance, date window, reference mode, grouping attributes, and score threshold. |
| MT940 | A public bank-statement content family. CSB defines the business fields it needs; encoding is an implementation concern. |
| One-to-many | A group match of one statement line to several records. |
| Outstanding cheque (OC) | A cheque or payment already recorded and posted to the bank account but not yet presented and debited on the statement. |
| Payment execution | CSB's controlled batch record of an accepted payment instruction. |
| Payment instruction | A peer module's request to CSB to execute payments from a named account. |
| Petty-cash voucher | Approved evidence of a small cash disbursement, with payee, category, amount, and receipt. |
| Post-dated cheque (PDC) | A cheque dated in the future, held and presented through the cheque module and deposited or cleared through CSB. |
| Reconciling item | A difference explaining why the ledger and statement balances are not equal before adjustment. |
| Reconciliation | The controlled comparison of an account's ledger balance and statement balance for a period, ending in sign-off. |
| Reconciliation difference | Adjusted bank balance minus adjusted book balance; zero at sign-off. |
| Returned item | A payment or receipt the bank reverses after settlement, such as a rejected transfer, bounced cheque, or chargeback. |
| Sign-off | The reviewer's certification that a reconciliation is complete, every difference is explained, and the adjusted balances agree. |
| Standing order | A recurring payment instruction held by the bank on a fixed schedule. |
| Statement line | One credit or debit entry on a bank statement. |
| Suspense item | Money received or paid without a known counterparty or classification, held in `BANK_UNRECONCILED`. |
| Transit | See `BANK_TRANSIT`. |
| Unclaimed receipts | The liability for unidentified receipts transferred under the jurisdiction's unclaimed-property rules. |
| Value date | The date funds become available to the account holder (credit) or cease to be available (debit). |
| Zero-amount match | A matching type for zero-amount system records that do not appear on the statement, used only where the rule permits it. |

## Appendix C. Standalone Build Checklist

A team can build and accept CSB using this specification and the following kit. The kit is derived
from §7.7 and §7.8 and is sufficient for acceptance without any peer module.

### C.1 Contract test doubles

- [ ] **GNL stub** that accepts a `JournalRequest`, resolves the purpose map to a stub chart, validates
      debit and credit equality in functional currency, rejects a duplicate `source_event_id`, rejects
      a closed period, rejects an unbalanced journal, and returns a deterministic `journal_id`; the
      same stub exposes posted lines and the account-currency balance for `EXT-CSB-GNL-02`.
- [ ] **Period stub** with at least one open, one soft-closed, and one closed period, and a period
      status event feed.
- [ ] **Chart and purpose map stub** covering every purpose in §7.6.2, including a deliberate missing
      mapping for the CSB-E-003 test.
- [ ] **MCR rate stub** with USD→EUR 0.910000 and EUR→USD 1.095000 on 2026-12-01, plus a missing-rate
      case and a stale-rate case.
- [ ] **ACP, ACR, PYR, and PDC request fixtures** for the inbound interfaces, including the 12,800.00 USD
      supplier batch, the 5,200.00 USD receipt batch, the 22,000.00 USD payroll batch, and the
      12,000.00 USD cheque deposit.
- [ ] **Bank-feed fixture** for the 14-line statement with opening 79,100.00 and closing 83,457.15 USD,
      plus a broken-total version and an exact duplicate.
- [ ] **Bank submission stub** that returns a deterministic batch reference and rejects a duplicate
      submission.

### C.2 Seed data

- [ ] Legal entity LE-100 with functional currency USD, open period 2026-11, and soft-closed period
      2026-10.
- [ ] Bank "First Meridian Bank" and bank account BA-USD-001 with opening balance 79,100.00 USD,
      minimum balance 10,000.00, holds 2,000.00, and a 50,000.00 overdraft facility.
- [ ] EUR account BA-EUR-002 and GBP account BA-GBP-003 with the balances in CALC-003.
- [ ] Petty-cash account CA-USD-004 with a 3,000.00 imprest, threshold 30%, and voucher limit
      1,000.00.
- [ ] Cash office CA-USD-005 with a 1,250.00 book balance.
- [ ] Statement lines, cheques, deposits in transit, bank error, fee, and interest from CALC-001.
- [ ] Petty-cash vouchers of 620.00, 845.50, 310.25, and 674.25; cash count denominations from
      CALC-005.

### C.3 Functional acceptance

- [ ] Account setup, approval, suspension, and closure guards (CSB-FR-001 to CSB-FR-005).
- [ ] Opening balance posted once and rejected twice (CSB-FR-006).
- [ ] Deposit, withdrawal, charge, interest, return, standing order, and reversal with balanced
      journals (CSB-FR-007 to CSB-FR-013).
- [ ] Same-currency and cross-currency transfer with transit zero and FX result (CSB-FR-014,
      CSB-FR-015; CALC-006).
- [ ] Payment instruction accept, replay, validate, approve, submit, settle, return, and manual
      confirmation (CSB-FR-017 to CSB-FR-022).
- [ ] Deposit, clearing, partial clearing, and unidentified receipt (CSB-FR-023 to CSB-FR-025).
- [ ] Statement import, manual entry, validation, duplicate, superseding, and code mapping
      (CSB-FR-026 to CSB-FR-029).
- [ ] Reconciliation start, auto-match, group match, manual match, missing entry, outstanding items,
      sign-off, reopen, and lock (CSB-FR-030 to CSB-FR-037).
- [ ] Aging, escalation, and stale-item write-off (CSB-FR-038, CSB-FR-039).
- [ ] Cash position, available balance, and consolidation (CSB-FR-040 to CSB-FR-042).
- [ ] Forecast generation, deduplication, scenarios, and variance (CSB-FR-043 to CSB-FR-046).
- [ ] Petty-cash voucher, replenishment, custodian handover, and closure (CSB-FR-047 to CSB-FR-050).
- [ ] Cash count, variance approval, posting, surprise count, and movement freeze (CSB-FR-051 to
      CSB-FR-053).
- [ ] Suspense investigation, reclassification, escheatment, and write-off (CSB-FR-054, CSB-FR-055).

### C.4 Controls acceptance

- [ ] Preparer cannot sign off, and the submitter cannot be the sole approver of the same batch.
- [ ] Signed-off reconciliation and statement are locked; reopen requires reason and authority and
      creates a new version.
- [ ] Cash movements are blocked while a count is open.
- [ ] Petty-cash custodian cannot approve their own voucher or replenishment.
- [ ] Manual statement entry and manual payment confirmation require independent review.
- [ ] Audit trail shows actor, role, timestamp, before/after, reason, and evidence for every
      controlled action.

### C.5 Evidence and sign-off

- [ ] Every journal example in §7.6.4 balances and is reproducible by the stub.
- [ ] Every calculation in §4.2 and every algorithm in §5 reproduces its stated worked result.
- [ ] All 66 contract test scenarios in §7.8 pass against the stubs.
- [ ] The standalone mode in §7.7.8 runs with ACP, ACR, PYR, PDC, MCR, and BANKFEED disabled and the GNL
      stub enabled.
- [ ] No acceptance test requires reading another module's specification or a project-internal guidance document.

### C.6 Definition of standalone done

CSB is standalone-acceptable when the stub kit is in place, every checklist item above passes, every
worked example is reproduced to the minor unit, and a reader with only this specification can answer
the five self-containment questions: what CSB owns, what each external call sends and returns and how
it fails, what journals and events leave CSB, what happens with no peers, and how each requirement is
accepted with stubs.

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

**Global data in this module:** the bank directory may be global reference data; bank accounts, statements, reconciliations, and cash records are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| BankAccount | `(tenant_id, legal_entity_id, account_code)` |
| BankStatement | `(tenant_id, bank_account_id, statement_number)` |
| Reconciliation | `(tenant_id, bank_account_id, period_end_date)` |
| CashCount | `(tenant_id, bank_account_id, count_number)` |
| Transfer | `(tenant_id, legal_entity_id, transfer_number)` |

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

