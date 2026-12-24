---
module_id: PDC
module_name: Post-Dated Cheques
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL]
  optional: [ACR, ACP, CSB, MCR]
provides_to: [GNL, ACR, ACP, CSB, MCR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Post-Dated Cheques — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial specification of the Post-Dated Cheques module. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business behavior required to manage post-dated cheques (PDCs) as
controlled instruments rather than as immediate cash. A PDC is a cheque whose stated date is later
than the date on which it is received or issued; it may not be presented for payment before its
stated date in many jurisdictions, and it can be returned unpaid after presentation. The module
therefore owns the instrument, its physical or digital custody, its lifecycle, its maturity and
deposit scheduling, its presentation for clearing, and the clearing, dishonour, endorsement,
discounting, pledging, replacement, cancellation, and return events that follow.

The module records the accounting consequence of the instrument separately from the receivable or
payable that the cheque is intended to settle. Accounts Receivable (ACR) and Accounts Payable (ACP) own
the invoice, the liability, and the application of value to open items. Cash and Bank (CSB) owns the
bank account, the bank statement, and bank reconciliation. The General Ledger (GNL) owns the chart of
accounts, the accounting periods, and the journals. This module works with those peers through local
contracts and also works without them by keeping local open-item snapshots and external document
references.

### 1.2 Business Outcomes

1. Every cheque the business holds or issues is recorded once, in one register, with a unique
   identity and an unbroken custody and lifecycle history.
2. No cheque is deposited, endorsed, discounted, released, or cancelled without the required
   authority and without an auditable record of who did it and when.
3. The receivable or payable is settled at the accounting policy point the business has chosen —
   receipt, deposit, or clearance — and that choice is applied consistently and reversed correctly
   when a cheque is dishonoured.
4. Maturing cheques are presented on time, taking banking days, cut-offs, and holidays into account,
   so that avoidable delays and stale cheques are eliminated.
5. A bounced cheque reinstates the original receivable or payable, records the bank's reason and
   charges, notifies the party, and starts the collection response within the configured deadline.
6. The cheque register, the PDC clearing accounts, and the bank statements reconcile at every period
   end, and every difference is explained by a named instrument or an approved adjustment.
7. The business can measure its cheque exposure by party, direction, currency, and maturity, and can
   block or limit parties whose cheque behavior is unacceptable.

### 1.3 In Scope

- Registration of received (customer and third-party) and issued (supplier and other) cheques,
  including current-dated cheques handled through the same register.
- Instrument validation: cheque date, maturity, duplicate detection, party and bank checks,
  blacklist and exposure limits, jurisdiction rules, and cheque stock control.
- Custody and safekeeping: custody locations, custodians, movement log, acknowledgements, physical
  counts, lost-cheque procedure, and release.
- Lifecycle: `Registered`, `Held`, `Endorsed`, `Deposited`, `Cleared`, `Bounced`, `Replaced`,
  `Discounted`, `Cancelled`, and `Returned`, including permitted transitions and evidence.
- Maturity and deposit scheduling with banking days, holiday calendars, deposit lead time, cut-off,
  and re-presentation.
- Application to ACR and ACP open items, partial application, unapplied amounts, application timing
  policy, and reversal on dishonour.
- Accounting: the recognition policy (receipt, deposit, or clearance), consistent postings and
  reversals, clearing and dishonour entries, discounting liability, bank charges, and realized
  exchange differences.
- Deposit batches, bank presentation, clearing outcomes, partial clearing, and uncleared aging.
- Dishonour: reason codes, fees, reinstatement, party notification, dunning or collection referral,
  and party profile update.
- Replacement, cancellation, return to the party, and stop payment for issued cheques.
- Endorsement of received cheques, with recourse and endorsement-chain tracking.
- Discounting and pledging of received cheques, with recourse and non-recourse treatment.
- Issued PDC scheduling, funding visibility, signatory and stock control, and clearing.
- Party cheque profile, cheque exposure, and blacklist.
- Reconciliation of the register to clearing accounts and to bank statements, and period-end
  certification.
- Reporting and inquiries for register, maturity, custody, clearing, dishonour, exposure,
  discounting, and reconciliation.
- Controls: segregation of duties, approval matrix, audit trail, period controls, jurisdiction
  configuration, and retention.

### 1.4 Out of Scope

- Invoice, credit-note, liability, or open-item creation and credit control. Those belong to ACR and
  ACP; this module references them or keeps local snapshots.
- Customer or supplier master data maintenance, credit limits owned by ACR, and payment-term
  calculation owned by ACR or ACP.
- Bank account master data, bank statement import, bank reconciliation sign-off, bank interest, and
  treasury cash positioning. Those belong to CSB; this module requests deposit and clearing and
  consumes the outcome.
- Exchange-rate publication, revaluation of open monetary items, and translation. Those belong to
  MultiCurrency (MCR); this module snapshots rates and reports exposure.
- Chart of accounts, period definition, journal acceptance, and financial statements. Those belong
  to GNL; this module emits journals and consumes acceptance.
- Legal advice on cheque enforceability, criminal liability, or debt recovery. Jurisdiction rules are
  configuration with a jurisdiction and an effective date; they are not legal conclusions.
- Printing layout, signature-card design, bank connectivity, scanner hardware, and user-interface
  design.
- Cheque fraud investigation, criminal complaints, and litigation management, except for the
  business evidence the module must preserve.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| PDC Administrator | Maintains cheque sequences, custody locations, jurisdiction rules, recognition policy, and holiday calendars; runs period-end certification. |
| Cheque Registration Clerk | Captures received and issued cheques, validates instrument details, and requests custody acceptance. |
| Cheque Custodian | Accepts and releases instruments, records custody movements, performs counts, and controls physical access to the safe or vault. |
| Treasury Cashier | Prepares deposit batches, presents cheques to the bank, records bank confirmations, and manages discounting and pledging requests. |
| Treasurer | Owns funding, bank relationships, and the discounting or pledge policy. |
| Compliance Officer | Maintains jurisdiction rules and retention policy, and reviews legal-hold requests. |
| Collections Analyst | Follows up maturing and bounced cheques, issues party notices, and refers cases to dunning or collection. |
| Credit Controller | Maintains the party cheque profile, decides blacklist and exposure exceptions, and approves releases where policy allows. |
| ACR Specialist | Decides which customer open items a received cheque applies to and records the application instruction. |
| ACP Specialist | Requests issued cheques for approved payments and decides which supplier open items they settle. |
| Finance Approver | Approves cancellation, replacement, write-off of cheque costs, discounting, pledging, limit overrides, and custody count adjustments. |
| Internal Auditor | Inspects the register, lifecycle history, custody evidence, and reconciliations; witnesses counts where required. |
| Bank (external) | Presents, pays, partially pays, returns, or dishonours cheques and supplies clearing references and reason codes. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| Post-dated cheque (PDC) | A cheque whose stated date is later than the date it is received or issued, held until its stated date or a contractually agreed later date before presentation. |
| Cheque date | The date written on the cheque as its date of issue. The cheque is not payable before this date unless a jurisdiction rule permits early presentation. |
| Maturity date | The date on which the cheque becomes payable and may be presented. By default it equals the cheque date; a contractual holding period or a banking-day adjustment may move it. |
| Deposit date | The business date on which a received cheque is included in a deposit batch and presented to the bank. |
| Drawer | The person or entity that signs the cheque and orders the bank to pay. |
| Drawee | The bank on which the cheque is drawn and which is ordered to pay. |
| Payee | The person or entity to whose order the cheque is payable. |
| Custody | Business control over the physical or digital instrument, expressed as a location, a custodian, and a movement history. |
| Deposit batch | A group of received cheques presented to one bank account on one deposit date under one deposit slip. |
| Clearing | The bank process that presents a cheque to the drawee bank and returns a paid, partially paid, or unpaid result. |
| Partial clearing | A clearing outcome in which the bank pays part of the cheque amount and returns the remainder. |
| Dishonour (bounce) | A bank's refusal to pay a cheque in full, with a reason code and usually a bank charge. |
| Return | The physical or recorded release of an instrument back to the party, either after dishonour or by agreement before presentation. |
| Replacement | A new cheque issued in place of an existing cheque, linked to the original instrument and carrying the same or a renegotiated obligation. |
| Cancellation | The business decision to void an instrument before it is presented or before it clears, with custody release and accounting reversal. |
| Stop payment | An instruction to the drawee bank not to pay an issued cheque, subject to the bank's acknowledgement and the jurisdiction's rules. |
| Endorsement | The transfer of a received cheque to a third party by signing it over, with or without recourse. |
| Discounting | The sale or financing of a received cheque to a bank before maturity in exchange for net proceeds, with or without recourse. |
| Pledging | The use of a cheque as security for an obligation without transferring ownership or presenting it for clearing. |
| Recourse | The right of a bank or endorsee to recover the cheque amount from the business if the drawer does not pay. |
| Application basis / recognition point | The point at which the receivable or payable is settled: at receipt, at deposit, or at clearance. The two terms are used interchangeably in this specification; the stored field is `recognition_point`. |
| Open item | An unpaid invoice, credit note, liability, or other balance in ACR, ACP, or a local PDC snapshot to which a cheque is applied. |
| Local open item | A PDC-owned snapshot of an external document and its outstanding amount, used when ACR or ACP is absent. |
| Clearing account | A PDC-controlled GNL account that holds the value of cheques between recognition and bank settlement, or between endorsement and the third party's settlement. |
| Stale cheque | A cheque presented after the jurisdiction's presentation window from its cheque date; it may be paid or returned at the bank's discretion and is reported as stale. |
| Security cheque | A cheque held as security or a guarantee rather than for immediate settlement; it is not deposited until the underlying obligation becomes due and the parties agree. |
| Banking day | A day on which the relevant bank and clearing system process cheques, excluding weekends and configured holidays. |
| Cut-off | The latest time on a banking day at which a deposit is accepted for that day's clearing cycle. |
| Cheque exposure | The total face value of a party's un-cleared cheques plus discounted cheques with recourse, expressed in functional currency. |
| Blacklist | A party-level status that blocks new cheque acceptance or issuance, or requires an approved override. |

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


The module owns the following entities. A field marked `immutable` is written once and never changed;
corrections are made by a new event or document. Money fields use the money convention of §7.6.1.

#### 2.1.1 Cheque

```json
{
  "name": "Cheque",
  "kind": "aggregate_root",
  "description": "A received or issued cheque instrument and its current lifecycle state.",
  "identity": ["cheque_id"],
  "fields": [
    {"name": "cheque_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true,
     "description": "Register number from the PDC sequence, unique per legal entity and fiscal year."},
    {"name": "direction", "type": "enum(RECEIVED|ISSUED)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "party_id", "type": "uuid", "required": true,
     "description": "Customer for a received cheque, supplier or other payee for an issued cheque."},
    {"name": "party_role", "type": "enum(CUSTOMER|SUPPLIER|OTHER)", "required": true},
    {"name": "drawer_name", "type": "string(200)", "required": true},
    {"name": "drawee_bank_id", "type": "uuid", "required": false},
    {"name": "drawee_bank_name", "type": "string(200)", "required": true},
    {"name": "drawee_branch", "type": "string(120)", "required": false},
    {"name": "drawer_account_masked", "type": "string(40)", "required": false,
     "description": "Masked drawer account or IBAN used for duplicate detection and evidence."},
    {"name": "cheque_number", "type": "string(32)", "required": true},
    {"name": "cheque_book_id", "type": "ref(ChequeBook)", "required": false,
     "description": "Present for issued cheques drawn from controlled stock."},
    {"name": "cheque_date", "type": "date", "required": true},
    {"name": "maturity_date", "type": "date", "required": true},
    {"name": "deposit_due_date", "type": "date", "required": false},
    {"name": "amount", "type": "money", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "initial_rate", "type": "rate", "required": false,
     "description": "Rate from cheque currency to functional currency at registration."},
    {"name": "initial_functional_amount", "type": "money", "required": false},
    {"name": "status", "type": "enum(Registered|Held|Endorsed|Deposited|Cleared|Bounced|Replaced|Discounted|Cancelled|Returned)",
     "required": true},
    {"name": "recognition_point", "type": "enum(AT_RECEIPT|AT_DEPOSIT|AT_CLEARANCE)", "required": true,
     "description": "Snapshotted accounting policy for this instrument."},
    {"name": "is_security_cheque", "type": "bool", "required": true},
    {"name": "custody_location_id", "type": "string(40)", "required": false},
    {"name": "custodian_id", "type": "uuid", "required": false},
    {"name": "received_date", "type": "date", "required": true},
    {"name": "registered_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "registered_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "source_type", "type": "enum(AR_REQUEST|AP_REQUEST|MANUAL|IMPORT)", "required": true},
    {"name": "source_request_id", "type": "uuid", "required": false},
    {"name": "external_document_refs", "type": "array(string(64))", "required": false},
    {"name": "purpose", "type": "string(200)", "required": false},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "jurisdiction_rule_id", "type": "ref(JurisdictionRule)", "required": false},
    {"name": "replacement_of_cheque_id", "type": "ref(Cheque)", "required": false, "immutable": true},
    {"name": "replaced_by_cheque_id", "type": "ref(Cheque)", "required": false},
    {"name": "bounce_count", "type": "int", "required": true},
    {"name": "representation_count", "type": "int", "required": true},
    {"name": "hold_reason", "type": "string(200)", "required": false},
    {"name": "last_status_change_at", "type": "datetime", "required": true},
    {"name": "version", "type": "int", "required": true}
  ],
  "invariants": [
    "amount.amount > 0",
    "amount.currency is the cheque currency; a non-functional currency cheque requires initial_rate and initial_functional_amount",
    "initial_functional_amount.currency = functional_currency when initial_rate is present",
    "maturity_date >= cheque_date",
    "direction = RECEIVED implies party_role IN (CUSTOMER, OTHER)",
    "direction = ISSUED implies party_role IN (SUPPLIER, OTHER)",
    "status = Replaced implies replaced_by_cheque_id IS NOT NULL",
    "status IN (Cleared, Replaced, Cancelled, Returned) implies no active DepositBatchLine",
    "is_security_cheque = true implies status IN (Registered, Held, Returned, Cancelled)",
    "recognition_point is copied from the policy effective on the registration date and never changes"
  ],
  "lifecycle": "PDC-SM-001 for RECEIVED; PDC-SM-002 for ISSUED"
}
```

#### 2.1.2 ChequeBook

```json
{
  "name": "ChequeBook",
  "kind": "entity",
  "description": "A controlled book or series of issued cheque stock.",
  "identity": ["cheque_book_id"],
  "fields": [
    {"name": "cheque_book_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "series_prefix", "type": "string(12)", "required": true},
    {"name": "first_number", "type": "string(32)", "required": true},
    {"name": "last_number", "type": "string(32)", "required": true},
    {"name": "next_number", "type": "string(32)", "required": true},
    {"name": "custodian_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Exhausted|Cancelled|Lost)", "required": true},
    {"name": "issued_on", "type": "date", "required": true},
    {"name": "exhausted_on", "type": "date", "required": false},
    {"name": "cancelled_on", "type": "date", "required": false},
    {"name": "cancel_reason", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "first_number <= next_number <= last_number while status = Active",
    "issued cheque numbers are unique within legal_entity_id, bank_account_id, and cheque_book_id",
    "status = Lost implies all remaining numbers are blocked and reported"
  ],
  "lifecycle": "PDC-SM-006"
}
```

#### 2.1.3 ChequeLifecycleEvent

```json
{
  "name": "ChequeLifecycleEvent",
  "kind": "event_record",
  "description": "An immutable record of one state-changing business event on a cheque.",
  "identity": ["event_id"],
  "fields": [
    {"name": "event_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "sequence_no", "type": "int", "required": true, "immutable": true},
    {"name": "event_type", "type": "string(40)", "required": true, "immutable": true},
    {"name": "from_status", "type": "string(20)", "required": true, "immutable": true},
    {"name": "to_status", "type": "string(20)", "required": true, "immutable": true},
    {"name": "occurred_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "actor_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "actor_role", "type": "string(40)", "required": true, "immutable": true},
    {"name": "reason_code", "type": "string(30)", "required": false, "immutable": true},
    {"name": "reason_text", "type": "string(500)", "required": false, "immutable": true},
    {"name": "evidence_ref", "type": "string(120)", "required": false, "immutable": true},
    {"name": "journal_id", "type": "uuid", "required": false, "immutable": true},
    {"name": "payload", "type": "object", "required": false, "immutable": true}
  ],
  "invariants": [
    "sequence_no is strictly increasing per cheque_id with no gaps",
    "from_status equals the previous event's to_status, or the initial state for sequence_no = 1",
    "no event is updated or deleted after commit"
  ]
}
```

#### 2.1.4 ChequeAllocation

```json
{
  "name": "ChequeAllocation",
  "kind": "entity",
  "description": "The application of part or all of a cheque to one open item.",
  "identity": ["allocation_id"],
  "fields": [
    {"name": "allocation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "open_item_source", "type": "enum(ACR|ACP|LOCAL)", "required": true},
    {"name": "open_item_id", "type": "uuid", "required": true},
    {"name": "document_reference", "type": "string(64)", "required": true},
    {"name": "document_date", "type": "date", "required": false},
    {"name": "due_date", "type": "date", "required": false},
    {"name": "allocated_amount", "type": "money", "required": true},
    {"name": "functional_amount", "type": "money", "required": true},
    {"name": "exchange_rate", "type": "rate", "required": false},
    {"name": "status", "type": "enum(Proposed|Applied|Reversed|Reinstated)", "required": true},
    {"name": "applied_at", "type": "datetime", "required": false},
    {"name": "reversed_at", "type": "datetime", "required": false},
    {"name": "reversal_reason", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "allocated_amount.amount > 0 and allocated_amount.currency = cheque.amount.currency",
    "SUM(allocated_amount.amount for status IN (Proposed, Applied)) <= cheque.amount.amount",
    "at most one active allocation per (cheque_id, open_item_source, open_item_id)",
    "status = Reversed implies reversed_at IS NOT NULL and reversal_reason IS NOT NULL"
  ]
}
```

#### 2.1.5 CustodyMovement

```json
{
  "name": "CustodyMovement",
  "kind": "event_record",
  "description": "A record of an instrument entering, moving between, or leaving custody.",
  "identity": ["movement_id"],
  "fields": [
    {"name": "movement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "movement_type", "type": "enum(IN|TRANSFER|OUT|COUNT|RELEASE|RETURN)", "required": true, "immutable": true},
    {"name": "from_location_id", "type": "string(40)", "required": false, "immutable": true},
    {"name": "to_location_id", "type": "string(40)", "required": false, "immutable": true},
    {"name": "from_custodian_id", "type": "uuid", "required": false, "immutable": true},
    {"name": "to_custodian_id", "type": "uuid", "required": false, "immutable": true},
    {"name": "moved_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "moved_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "received_by", "type": "uuid", "required": false, "immutable": true},
    {"name": "seal_number", "type": "string(40)", "required": false, "immutable": true},
    {"name": "count_id", "type": "ref(ChequeCount)", "required": false, "immutable": true},
    {"name": "evidence_ref", "type": "string(120)", "required": false, "immutable": true}
  ],
  "invariants": [
    "movement_type IN (IN, TRANSFER, RETURN) implies to_location_id IS NOT NULL",
    "movement_type IN (OUT, RELEASE, RETURN) implies from_location_id IS NOT NULL",
    "the movement's from_location_id equals the cheque's custody_location_id before the movement",
    "no movement is updated or deleted after commit"
  ]
}
```

#### 2.1.6 DepositBatch

```json
{
  "name": "DepositBatch",
  "kind": "aggregate_root",
  "description": "A group of received cheques deposited to one bank account on one date.",
  "identity": ["batch_id"],
  "fields": [
    {"name": "batch_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "deposit_date", "type": "date", "required": true},
    {"name": "value_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "cheque_count", "type": "int", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Deposited|PartiallyCleared|Cleared|Returned|Cancelled)", "required": true},
    {"name": "slip_reference", "type": "string(64)", "required": false},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "bank_reference", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "total_amount.amount = SUM(lines.amount.amount)",
    "cheque_count = COUNT(lines)",
    "every line currency = batch currency and every cheque drawee bank is compatible with bank_account_id",
    "deposit_date >= MAX(lines.cheque.cheque_date) unless a jurisdiction rule permits early presentation",
    "status = Cleared implies every line status IN (Cleared, Removed)"
  ],
  "lifecycle": "PDC-SM-003"
}
```

#### 2.1.7 DepositBatchLine

```json
{
  "name": "DepositBatchLine",
  "kind": "entity",
  "description": "One cheque included in a deposit batch.",
  "identity": ["line_id"],
  "fields": [
    {"name": "line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "batch_id", "type": "ref(DepositBatch)", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Included|Cleared|Bounced|Removed)", "required": true},
    {"name": "clearing_id", "type": "ref(ClearingEvent)", "required": false},
    {"name": "removal_reason", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "amount.amount <= cheque.amount.amount",
    "amount.amount = cheque.amount.amount for a first presentation; amount.amount = the unpaid amount for a re-presentation",
    "status = Removed implies removal_reason IS NOT NULL and no clearing event exists"
  ]
}
```

#### 2.1.8 ClearingEvent

```json
{
  "name": "ClearingEvent",
  "kind": "entity",
  "description": "The bank's presentation and settlement result for a deposited cheque.",
  "identity": ["clearing_id"],
  "fields": [
    {"name": "clearing_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "batch_id", "type": "ref(DepositBatch)", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "presentation_date", "type": "date", "required": true},
    {"name": "clearing_date", "type": "date", "required": false},
    {"name": "value_date", "type": "date", "required": false},
    {"name": "cleared_amount", "type": "money", "required": true},
    {"name": "functional_amount", "type": "money", "required": false},
    {"name": "fx_rate", "type": "rate", "required": false},
    {"name": "bank_reference", "type": "string(64)", "required": false},
    {"name": "status", "type": "enum(Presented|PartiallyCleared|Cleared|Returned|Uncleared)", "required": true},
    {"name": "difference_reason", "type": "string(200)", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "cleared_amount.currency = cheque.amount.currency",
    "0 <= cleared_amount.amount <= cheque.amount.amount",
    "SUM(cleared_amount.amount for all clearing events of a cheque) <= cheque.amount.amount",
    "status = Cleared implies cleared_amount.amount = cheque.amount.amount",
    "status = PartiallyCleared implies 0 < cleared_amount.amount < cheque.amount.amount"
  ]
}
```

#### 2.1.9 BounceEvent

```json
{
  "name": "BounceEvent",
  "kind": "entity",
  "description": "A bank dishonour of a cheque, its reason, charges, and recovery state.",
  "identity": ["bounce_id"],
  "fields": [
    {"name": "bounce_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "clearing_id", "type": "ref(ClearingEvent)", "required": false, "immutable": true},
    {"name": "bounce_date", "type": "date", "required": true, "immutable": true},
    {"name": "unpaid_amount", "type": "money", "required": true},
    {"name": "reason_code", "type": "enum(INSUFFICIENT_FUNDS|SIGNATURE_MISMATCH|ACCOUNT_CLOSED|STOP_PAYMENT|STALE_DATE|AMOUNT_MISMATCH|ALTERATION|TECHNICAL|OTHER)", "required": true},
    {"name": "reason_text", "type": "string(300)", "required": false},
    {"name": "bank_charge", "type": "money", "required": false},
    {"name": "admin_fee", "type": "money", "required": false},
    {"name": "charge_treatment", "type": "enum(RECOVERABLE|BORNE)", "required": true},
    {"name": "notice_date", "type": "date", "required": false},
    {"name": "notification_status", "type": "enum(NotSent|Sent|Acknowledged|Failed)", "required": true},
    {"name": "reinstatement_status", "type": "enum(Pending|Instructed|Confirmed|NotRequired|Failed)", "required": true},
    {"name": "replacement_cheque_id", "type": "ref(Cheque)", "required": false},
    {"name": "dunning_referral_id", "type": "uuid", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "bounce_date >= cheque.cheque_date",
    "at most one BounceEvent per cheque per presentation cycle",
    "charge_treatment = RECOVERABLE implies bank_charge.amount > 0",
    "reinstatement_status = Confirmed implies the linked open items are Open or PartiallySettled again"
  ]
}
```

#### 2.1.10 Replacement

```json
{
  "name": "Replacement",
  "kind": "entity",
  "description": "The approved substitution of one cheque by another.",
  "identity": ["replacement_id"],
  "fields": [
    {"name": "replacement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "old_cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "new_cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "reason_code", "type": "enum(BOUNCED|STALE|LOST|DAMAGED|AMOUNT_CHANGE|DATE_CHANGE|PARTY_REQUEST|OTHER)", "required": true},
    {"name": "reason_text", "type": "string(300)", "required": false},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "replacement_date", "type": "date", "required": true},
    {"name": "fee_amount", "type": "money", "required": false},
    {"name": "fee_treatment", "type": "enum(RECOVERABLE|BORNE|NONE)", "required": true},
    {"name": "cash_difference", "type": "money", "required": false},
    {"name": "application_transfer_status", "type": "enum(Pending|Transferred|NotRequired|Failed)", "required": true},
    {"name": "approval_ref", "type": "uuid", "required": false}
  ],
  "invariants": [
    "new_cheque_id <> old_cheque_id",
    "old cheque status = Replaced after approval and new cheque status IN (Registered, Held)",
    "old.amount.amount = new.amount.amount + cash_difference.amount when cash_difference is present",
    "SUM(allocations transferred) <= new.amount.amount"
  ]
}
```

#### 2.1.11 Endorsement

```json
{
  "name": "Endorsement",
  "kind": "entity",
  "description": "The transfer of a received cheque to a third party by endorsement.",
  "identity": ["endorsement_id"],
  "fields": [
    {"name": "endorsement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "endorsee_party_id", "type": "uuid", "required": true},
    {"name": "endorsee_name", "type": "string(200)", "required": true},
    {"name": "endorsement_date", "type": "date", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "recourse", "type": "enum(WITH_RECOURSE|WITHOUT_RECOURSE)", "required": true},
    {"name": "endorsement_chain", "type": "array(string(200))", "required": true},
    {"name": "ap_settlement_ref", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Draft|Approved|Endorsed|Cleared|Bounced|Cancelled)", "required": true},
    {"name": "approval_ref", "type": "uuid", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "amount.amount = cheque.amount.amount unless partial endorsement is enabled by configuration",
    "cheque.direction = RECEIVED and cheque.status = Held before endorsement",
    "endorsement_chain is not empty and ends with the current endorsee",
    "recourse = WITH_RECOURSE implies a contingent obligation is disclosed until the endorsee confirms collection"
  ],
  "lifecycle": "PDC-SM-004"
}
```

#### 2.1.12 Discounting

```json
{
  "name": "Discounting",
  "kind": "entity",
  "description": "The financing or sale of a received cheque to a bank before maturity.",
  "identity": ["discounting_id"],
  "fields": [
    {"name": "discounting_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "bank_party_id", "type": "uuid", "required": true},
    {"name": "discount_date", "type": "date", "required": true, "immutable": true},
    {"name": "face_amount", "type": "money", "required": true},
    {"name": "discount_rate", "type": "rate", "required": true},
    {"name": "day_count_basis", "type": "enum(ACTUAL_360|ACTUAL_365)", "required": true},
    {"name": "discount_days", "type": "int", "required": true},
    {"name": "discount_charge", "type": "money", "required": true},
    {"name": "net_proceeds", "type": "money", "required": true},
    {"name": "recourse", "type": "enum(WITH_RECOURSE|WITHOUT_RECOURSE)", "required": true},
    {"name": "maturity_date", "type": "date", "required": true},
    {"name": "liability_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Approved|Discounted|Settled|RecourseCalled|Cancelled)", "required": true},
    {"name": "approval_ref", "type": "uuid", "required": false},
    {"name": "journal_ids", "type": "array(uuid)", "required": false}
  ],
  "invariants": [
    "face_amount.amount = cheque.amount.amount",
    "discount_charge.amount = ROUND_HALF_UP(face_amount.amount * discount_rate * discount_days / basis, MINOR_UNITS)",
    "net_proceeds.amount = face_amount.amount - discount_charge.amount",
    "recourse = WITH_RECOURSE implies liability_amount.amount = face_amount.amount",
    "recourse = WITHOUT_RECOURSE implies liability_amount.amount = 0",
    "status = Settled implies liability_amount.amount = 0"
  ],
  "lifecycle": "PDC-SM-005"
}
```

#### 2.1.13 StopPayment

```json
{
  "name": "StopPayment",
  "kind": "entity",
  "description": "A request to the drawee bank not to pay an issued cheque.",
  "identity": ["stop_id"],
  "fields": [
    {"name": "stop_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "reason_code", "type": "enum(LOST|STOLEN|FRAUD|SUPPLIER_REQUEST|DISPUTE|DUPLICATE_ISSUE|OTHER)", "required": true},
    {"name": "reason_text", "type": "string(300)", "required": false},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "bank_ack_ref", "type": "string(64)", "required": false},
    {"name": "status", "type": "enum(Requested|Acknowledged|Rejected|Lifted|Expired)", "required": true},
    {"name": "lifted_at", "type": "datetime", "required": false},
    {"name": "lift_reason", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "cheque.direction = ISSUED",
    "cheque.status NOT IN (Cleared, Replaced, Cancelled) while status IN (Requested, Acknowledged)",
    "at most one active stop payment per cheque"
  ]
}
```

#### 2.1.14 Cancellation

```json
{
  "name": "Cancellation",
  "kind": "entity",
  "description": "The approved voiding of a cheque before presentation or before clearing.",
  "identity": ["cancellation_id"],
  "fields": [
    {"name": "cancellation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "reason_code", "type": "enum(PARTY_REQUEST|DUPLICATE|ERROR|STOP_PAYMENT|DISPUTE|LOST|OTHER)", "required": true},
    {"name": "reason_text", "type": "string(300)", "required": false},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "cancelled_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "custody_release_ref", "type": "string(64)", "required": false},
    {"name": "accounting_release_status", "type": "enum(Pending|Posted|Failed|NotRequired)", "required": true},
    {"name": "fee_amount", "type": "money", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "cheque.status IN (Registered, Held) at cancellation",
    "custody_release_ref is required when the cheque is physically held",
    "accounting_release_status = Posted implies the instrument's recognized balance is reversed"
  ]
}
```

#### 2.1.15 PartyChequeProfile

```json
{
  "name": "PartyChequeProfile",
  "kind": "entity",
  "description": "The cheque behavior, limits, and blacklist status of a party in one direction.",
  "identity": ["profile_id"],
  "fields": [
    {"name": "profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "party_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "direction", "type": "enum(RECEIVED|ISSUED)", "required": true, "immutable": true},
    {"name": "bounce_count_12m", "type": "int", "required": true},
    {"name": "bounce_count_total", "type": "int", "required": true},
    {"name": "last_bounce_date", "type": "date", "required": false},
    {"name": "replacement_count", "type": "int", "required": true},
    {"name": "blacklist_status", "type": "enum(Clear|Watch|Blocked)", "required": true},
    {"name": "blacklist_reason", "type": "string(300)", "required": false},
    {"name": "max_cheque_amount", "type": "money", "required": false},
    {"name": "max_exposure", "type": "money", "required": false},
    {"name": "current_exposure", "type": "money", "required": true},
    {"name": "review_date", "type": "date", "required": false},
    {"name": "reviewed_by", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Active|Suspended|Closed)", "required": true}
  ],
  "invariants": [
    "bounce_count_12m <= bounce_count_total",
    "blacklist_status = Blocked implies blacklist_reason IS NOT NULL",
    "current_exposure.amount = SUM(face value of cheques in Held, Deposited, Endorsed, Discounted status for the party and direction)",
    "max_exposure.amount >= current_exposure.amount unless an approved exposure override exists"
  ]
}
```

#### 2.1.16 MaturitySchedule

```json
{
  "name": "MaturitySchedule",
  "kind": "entity",
  "description": "The planned deposit date and reminders for a received cheque.",
  "identity": ["schedule_id"],
  "fields": [
    {"name": "schedule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cheque_id", "type": "ref(Cheque)", "required": true, "immutable": true},
    {"name": "scheduled_deposit_date", "type": "date", "required": true},
    {"name": "adjusted_deposit_date", "type": "date", "required": true},
    {"name": "adjustment_reason", "type": "string(200)", "required": false},
    {"name": "reminder_date", "type": "date", "required": false},
    {"name": "banking_days_used", "type": "int", "required": true},
    {"name": "holiday_calendar_id", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(Planned|Due|Overdue|Deposited|Cancelled)", "required": true}
  ],
  "invariants": [
    "adjusted_deposit_date is a banking day",
    "adjusted_deposit_date >= cheque.cheque_date unless early presentation is allowed",
    "one active schedule per cheque"
  ]
}
```

#### 2.1.17 PDCReconciliation

```json
{
  "name": "PDCReconciliation",
  "kind": "entity",
  "description": "The period reconciliation of the cheque register, clearing accounts, and bank statements.",
  "identity": ["reconciliation_id"],
  "fields": [
    {"name": "reconciliation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "bank_account_id", "type": "uuid", "required": false},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "register_held_total", "type": "money", "required": true},
    {"name": "register_deposited_total", "type": "money", "required": true},
    {"name": "clearing_account_balance", "type": "money", "required": true},
    {"name": "bank_statement_total", "type": "money", "required": false},
    {"name": "difference", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|InProgress|Reconciled|SignedOff|Reopened)", "required": true},
    {"name": "prepared_by", "type": "uuid", "required": true},
    {"name": "reviewed_by", "type": "uuid", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "difference.amount = register_deposited_total.amount - clearing_account_balance.amount",
    "status = SignedOff implies ABS(difference.amount) <= configured tolerance",
    "status = SignedOff implies reviewed_by IS NOT NULL and reviewed_by <> prepared_by"
  ],
  "lifecycle": "PDC-SM-007"
}
```

#### 2.1.18 ChequeCount

```json
{
  "name": "ChequeCount",
  "kind": "entity",
  "description": "A physical or digital count of instruments in a custody location.",
  "identity": ["count_id"],
  "fields": [
    {"name": "count_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "location_id", "type": "string(40)", "required": true},
    {"name": "count_date", "type": "date", "required": true},
    {"name": "counted_by", "type": "uuid", "required": true},
    {"name": "witnessed_by", "type": "uuid", "required": false},
    {"name": "expected_count", "type": "int", "required": true},
    {"name": "counted_count", "type": "int", "required": true},
    {"name": "expected_amount", "type": "money", "required": true},
    {"name": "counted_amount", "type": "money", "required": true},
    {"name": "variance_count", "type": "int", "required": true},
    {"name": "variance_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Balanced|Variance|SignedOff)", "required": true},
    {"name": "adjustment_ref", "type": "uuid", "required": false}
  ],
  "invariants": [
    "variance_count = counted_count - expected_count",
    "variance_amount.amount = counted_amount.amount - expected_amount.amount",
    "status = SignedOff implies witnessed_by IS NOT NULL when the variance exceeds the configured threshold"
  ]
}
```

#### 2.1.19 LocalOpenItem

```json
{
  "name": "LocalOpenItem",
  "kind": "entity",
  "description": "A PDC-owned snapshot of an external document used when ACR or ACP is absent.",
  "identity": ["local_open_item_id"],
  "fields": [
    {"name": "local_open_item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "party_id", "type": "uuid", "required": true},
    {"name": "direction", "type": "enum(RECEIVABLE|PAYABLE)", "required": true},
    {"name": "external_document_type", "type": "string(40)", "required": true},
    {"name": "external_document_number", "type": "string(64)", "required": true},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "due_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "original_amount", "type": "money", "required": true},
    {"name": "settled_amount", "type": "money", "required": true},
    {"name": "outstanding_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Open|PartiallySettled|Settled|Disputed|Closed)", "required": true},
    {"name": "source", "type": "enum(MANUAL|IMPORTED|AR_EVENT|AP_EVENT)", "required": true},
    {"name": "last_synced_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "outstanding_amount.amount = original_amount.amount - settled_amount.amount",
    "0 <= settled_amount.amount <= original_amount.amount",
    "original_amount.currency = settled_amount.currency = outstanding_amount.currency"
  ]
}
```

#### 2.1.20 JurisdictionRule

```json
{
  "name": "JurisdictionRule",
  "kind": "configuration_entity",
  "description": "A dated business rule for cheque holding and presentation in one jurisdiction.",
  "identity": ["rule_id"],
  "fields": [
    {"name": "rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "rule_type", "type": "enum(PDC_HOLDING_ALLOWED|MAX_HOLDING_DAYS|MAX_PRESENTATION_DAYS|EARLY_PRESENTATION_ALLOWED|STALE_DATE_DAYS|SECURITY_CHEQUE_ALLOWED|BOUNCE_NOTICE_DAYS|RETENTION_YEARS)", "required": true},
    {"name": "value", "type": "string(40)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(200)", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Superseded)", "required": true}
  ],
  "invariants": [
    "no two Active rules of the same rule_type for one jurisdiction have overlapping effective dates",
    "effective_to IS NULL or effective_to >= effective_from",
    "a rule used by a cheque is the one active on the cheque's cheque_date"
  ]
}
```

### 2.2 External Entity Views

Each view is the minimum data this module needs. The owner remains responsible for the data; PDC stores
a snapshot only where the specification says so.

#### 2.2.1 LegalEntityView

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master data (external to this module)",
  "purpose": "Identify the reporting entity, functional currency, and fiscal calendar.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "fiscal_calendar_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read at registration; the cheque stores the legal entity and functional currency.",
  "fallback": "If unavailable, registration is blocked; existing cheques remain usable."
}
```

#### 2.2.2 LedgerView

```json
{
  "name": "LedgerView",
  "owner": "General Ledger",
  "purpose": "Select the ledger that receives cheque journals and the account-purpose mapping.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "chart_of_accounts_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read at registration and at each posting.",
  "fallback": "If unavailable, posting is blocked and the cheque remains in its current state."
}
```

#### 2.2.3 AccountingPeriodView

```json
{
  "name": "AccountingPeriodView",
  "owner": "General Ledger",
  "purpose": "Confirm that a posting date falls in an open period.",
  "fields": [
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "fiscal_year", "type": "integer", "required": true},
    {"name": "period_number", "type": "integer", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Future|Open|SoftClosed|Closed|PermanentlyClosed)", "required": true},
    {"name": "adjustment_allowed", "type": "bool", "required": true}
  ],
  "freshness": "Queried before each journal request.",
  "fallback": "If unavailable, the journal is not sent and the cheque remains unposted."
}
```

#### 2.2.4 PartyView

```json
{
  "name": "PartyView",
  "owner": "Business partner master data (external to this module)",
  "purpose": "Identify and validate the customer, supplier, or other party and its status.",
  "fields": [
    {"name": "party_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "party_type", "type": "enum(CUSTOMER|SUPPLIER|BOTH|OTHER)", "required": true},
    {"name": "default_currency", "type": "string(3)", "required": false},
    {"name": "tax_registration_number", "type": "string(40)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read at registration; the cheque snapshots the legal name and party role.",
  "fallback": "If unavailable, registration may proceed with a manually entered party reference only when the configuration allows it, and the cheque is marked for review."
}
```

#### 2.2.5 BankView

```json
{
  "name": "BankView",
  "owner": "Cash and Bank",
  "purpose": "Identify the drawee bank and its clearing code.",
  "fields": [
    {"name": "bank_id", "type": "uuid", "required": true},
    {"name": "name", "type": "string(200)", "required": true},
    {"name": "country", "type": "string(2)", "required": true},
    {"name": "national_clearing_code", "type": "string(20)", "required": false},
    {"name": "swift_bic", "type": "string(11)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read at registration and at deposit batch creation.",
  "fallback": "If unavailable, the bank name and clearing code may be entered manually and are marked as unverified."
}
```

#### 2.2.6 BankAccountView

```json
{
  "name": "BankAccountView",
  "owner": "Cash and Bank",
  "purpose": "Identify the bank account that receives deposits or pays issued cheques.",
  "fields": [
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "bank_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "account_name", "type": "string(200)", "required": true},
    {"name": "masked_number", "type": "string(40)", "required": true},
    {"name": "iban", "type": "string(34)", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Active|Closed|Blocked)", "required": true}
  ],
  "freshness": "Read at deposit batch submission and issued cheque registration.",
  "fallback": "If unavailable, deposit submission is blocked; existing batches remain readable."
}
```

#### 2.2.7 OpenItemView

```json
{
  "name": "OpenItemView",
  "owner": "Accounts Receivable or Accounts Payable",
  "purpose": "Supply candidate open items and their outstanding amounts for cheque application.",
  "fields": [
    {"name": "open_item_id", "type": "uuid", "required": true},
    {"name": "owner_module", "type": "enum(ACR|ACP)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "party_id", "type": "uuid", "required": true},
    {"name": "document_type", "type": "string(40)", "required": true},
    {"name": "document_id", "type": "uuid", "required": true},
    {"name": "document_number", "type": "string(64)", "required": true},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "due_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "outstanding_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Open|PartiallySettled|Settled|Disputed|Closed)", "required": true}
  ],
  "freshness": "Queried at application and re-read immediately before the application instruction is sent.",
  "fallback": "If the peer is absent, PDC uses its LocalOpenItem records and reports that the application is local."
}
```

#### 2.2.8 CurrencyView

```json
{
  "name": "CurrencyView",
  "owner": "MultiCurrency",
  "purpose": "Confirm that a cheque currency is supported and its minor units.",
  "fields": [
    {"name": "code", "type": "string(3)", "required": true},
    {"name": "minor_units", "type": "int", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN)", "required": true},
    {"name": "active", "type": "bool", "required": true}
  ],
  "freshness": "Read at registration and posting.",
  "fallback": "If unavailable, only the functional currency is accepted and foreign-currency cheques are blocked."
}
```

#### 2.2.9 ExchangeRateView

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency",
  "purpose": "Supply the rate from the cheque currency to the functional currency.",
  "fields": [
    {"name": "rate_id", "type": "uuid", "required": true},
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|CONTRACT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "source", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(Published|Unpublished|Withdrawn)", "required": true}
  ],
  "freshness": "Read at registration and at each posting; the applied rate is snapshotted.",
  "fallback": "If unavailable, a manual rate approved by the Finance Approver may be used and is marked `MANUAL`."
}
```

#### 2.2.10 DocumentSequenceView

```json
{
  "name": "DocumentSequenceView",
  "owner": "Document numbering configuration (external to this module)",
  "purpose": "Allocate the next PDC document number, cheque batch number, or deposit batch number.",
  "fields": [
    {"name": "sequence_id", "type": "uuid", "required": true},
    {"name": "document_type", "type": "string(40)", "required": true},
    {"name": "scope", "type": "string(120)", "required": true},
    {"name": "next_value", "type": "integer", "required": true},
    {"name": "reset_policy", "type": "enum(NEVER|ANNUAL|MONTHLY)", "required": true}
  ],
  "freshness": "Requested at document creation; the number is consumed once.",
  "fallback": "If unavailable, document creation is blocked; numbers are never reused or guessed."
}
```

#### 2.2.11 ApprovalPolicyView

```json
{
  "name": "ApprovalPolicyView",
  "owner": "Governance configuration (external to this module)",
  "purpose": "Determine required approvals for cancellations, replacements, overrides, and discounts.",
  "fields": [
    {"name": "policy_id", "type": "uuid", "required": true},
    {"name": "object_type", "type": "string(40)", "required": true},
    {"name": "threshold_min", "type": "money", "required": false},
    {"name": "threshold_max", "type": "money", "required": false},
    {"name": "steps", "type": "array(object)", "required": true},
    {"name": "dual_control", "type": "bool", "required": true},
    {"name": "delegation_allowed", "type": "bool", "required": true}
  ],
  "freshness": "Read when an approval is requested; the policy version is snapshotted on the request.",
  "fallback": "If unavailable, the action is blocked; no approval is implied."
}
```

#### 2.2.12 BankingCalendarView

```json
{
  "name": "BankingCalendarView",
  "owner": "Cash and Bank, or the configured holiday calendar owner",
  "purpose": "Supply banking days and holidays for the bank and jurisdiction.",
  "fields": [
    {"name": "calendar_id", "type": "string(40)", "required": true},
    {"name": "country", "type": "string(2)", "required": true},
    {"name": "bank_id", "type": "uuid", "required": false},
    {"name": "weekend_days", "type": "array(string(3))", "required": true},
    {"name": "holidays", "type": "array(date)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "freshness": "Read when a maturity or deposit date is calculated; the calendar version is recorded on the schedule.",
  "fallback": "If unavailable, a local PDC holiday calendar is used and the schedule is marked `LOCAL_CALENDAR`."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Business meaning |
|---|---|---|
| `Cheque` → `ChequeLifecycleEvent` | 1 : 0..* | Every state change has an immutable event. |
| `Cheque` → `ChequeAllocation` | 1 : 0..* | A cheque may settle one or many open items. |
| `Cheque` → `CustodyMovement` | 1 : 0..* | Every physical or digital movement is recorded. |
| `Cheque` → `DepositBatchLine` | 1 : 0..1 active | A cheque is in at most one active deposit batch. |
| `DepositBatch` → `DepositBatchLine` | 1 : 1..* | A batch contains at least one cheque. |
| `Cheque` → `ClearingEvent` | 1 : 0..* | Re-presentation creates additional clearing events. |
| `Cheque` → `BounceEvent` | 1 : 0..* | Each presentation may be dishonoured once. |
| `Cheque` → `Replacement` | 1 : 0..1 as old; 1 : 0..1 as new | A replacement links exactly one old and one new cheque. |
| `Cheque` → `Endorsement` | 1 : 0..1 | A cheque is endorsed once; the chain records later transfers. |
| `Cheque` → `Discounting` | 1 : 0..1 | A cheque is discounted once with one bank. |
| `Cheque` → `StopPayment` | 1 : 0..* | A stop may be placed, lifted, and replaced by a new stop. |
| `Cheque` → `Cancellation` | 1 : 0..1 | A cheque is cancelled once. |
| `Cheque` → `MaturitySchedule` | 1 : 1 | Every received cheque has one active schedule. |
| `PartyChequeProfile` → `Cheque` | 1 : 0..* | The profile aggregates the party's cheques in one direction. |
| `ChequeCount` → `CustodyMovement` | 1 : 0..* | A count may create movement evidence. |
| `PDCReconciliation` → `ClearingEvent` | 1 : 0..* | The reconciliation explains clearing balances by instrument. |
| `LocalOpenItem` → `ChequeAllocation` | 1 : 0..* | Local open items are settled by local allocations. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 PDC-SM-001 — Received cheque lifecycle

| State | Business meaning |
|---|---|
| `Registered` | Instrument captured and validated; custody acceptance is pending. |
| `Held` | Custody accepted; the instrument is in a controlled location and not yet presented. |
| `Deposited` | Included in a submitted deposit batch and awaiting the bank's clearing result. |
| `Endorsed` | Transferred to a third party by endorsement and awaiting that party's collection result. |
| `Discounted` | Financed or sold to a bank before maturity and awaiting maturity settlement. |
| `Cleared` | The bank paid the cheque in full. Terminal unless a late return is accepted. |
| `Bounced` | The bank returned the cheque unpaid; reinstatement and collection are in progress. |
| `Replaced` | Superseded by a new cheque. Terminal for the old instrument. |
| `Cancelled` | Voided by the business before presentation or clearing. Terminal. |
| `Returned` | Physically or recorded as returned to the party. Terminal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Register | Validation passes; approval if override | `Registered` | Lifecycle event; schedule created; `evt.pdc.cheque.registered`. |
| `Registered` | Accept custody | Custodian assigned; location valid | `Held` | Custody movement IN; `evt.pdc.cheque.held`. |
| `Registered` | Cancel | Cancellation approved; no deposit line | `Cancelled` | Release; `evt.pdc.cheque.cancelled`. |
| `Held` | Deposit | Batch submitted; bank acceptance received or manual deposit confirmed; date valid; not security cheque | `Deposited` | Batch line; recognition posting if AT_DEPOSIT; `evt.pdc.cheque.deposited`. |
| `Held` | Endorse | Endorsement approved; payee exists | `Endorsed` | Endorsement record; instrument posting under `AT_RECEIPT`; `evt.pdc.cheque.endorsed`. |
| `Held` | Discount | Discount approved; bank accepts | `Discounted` | Discounting record; proceeds posting; `evt.pdc.cheque.discounted`. |
| `Held` | Replace | Replacement approved; new cheque registered | `Replaced` | Old/new link; application transfer; `evt.pdc.cheque.replaced`. |
| `Held` | Return to party | Return approved; custody release | `Returned` | Custody movement OUT; `evt.pdc.cheque.returned`. |
| `Held` | Cancel | Cancellation approved | `Cancelled` | Custody release; accounting release; `evt.pdc.cheque.cancelled`. |
| `Deposited` | Clear | Bank confirms full payment | `Cleared` | Clearing event; bank posting; `evt.pdc.cheque.cleared`. |
| `Deposited` | Partial clear | Bank pays part and returns the rest | `Bounced` | Partial clearing and bounce; reinstatement of the unpaid part. |
| `Deposited` | Bounce | Bank returns unpaid | `Bounced` | Bounce record; reversal and reinstatement; `evt.pdc.cheque.bounced`. |
| `Deposited` | Return | Bank returns the instrument without a dishonour reason | `Returned` | Clearing event `Returned`; custody release. |
| `Bounced` | Re-present | Re-presentation approved; within limit; the unpaid amount is known | `Deposited` | New batch line for the unpaid amount; `representation_count` increments. |
| `Bounced` | Replace | Replacement approved | `Replaced` | Replacement link; `evt.pdc.cheque.replaced`. |
| `Bounced` | Return to party | Return approved | `Returned` | Custody release; `evt.pdc.cheque.returned`. |
| `Endorsed` | Clear | Endorsee confirms collection | `Cleared` | Endorsement status `Cleared`; clearing of endorsement account. |
| `Endorsed` | Bounce | Endorsee reports dishonour | `Bounced` | Recourse record; ACP reinstatement; `evt.pdc.cheque.bounced`. |
| `Discounted` | Settle | Bank collects at maturity | `Cleared` | Liability extinguished; `evt.pdc.cheque.discounting_settled`. |
| `Discounted` | Recourse | Bank calls recourse | `Bounced` | Liability paid; dishonour claim; `evt.pdc.cheque.bounced`. |
| `Cleared` | Late return | Bank returns after clearing within the late-return window; approved | `Bounced` | Reversal of clearing; reinstatement; exception evidence. |

Terminal states: `Cleared` (except the late-return exception), `Replaced`, `Cancelled`, `Returned`.

#### 2.4.2 PDC-SM-002 — Issued cheque lifecycle

| State | Business meaning |
|---|---|
| `Registered` | Cheque prepared, signed, and recorded; not yet handed over or due. |
| `Held` | Issued and recorded but not yet presented; the business is monitoring funding and maturity. |
| `Cleared` | The bank paid the cheque; the payable is settled. |
| `Bounced` | The bank returned the cheque unpaid; the payable is reinstated. |
| `Replaced` | Superseded by a new cheque. Terminal. |
| `Cancelled` | Stop payment or cancellation completed. Terminal. |
| `Returned` | The payee returned the instrument before presentation. Terminal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Register | Stock available; signatory; approval | `Registered` | Stock number consumed; ACP reclass posting if configured; `evt.pdc.cheque.registered`. |
| `Registered` | Hand over / hold | Delivery recorded | `Held` | `evt.pdc.cheque.held`. |
| `Registered` | Cancel | Approval; bank not presented | `Cancelled` | Stock voided; `evt.pdc.cheque.cancelled`. |
| `Held` | Clear | Bank confirms payment | `Cleared` | Clearing posting; `evt.pdc.cheque.cleared`. |
| `Held` | Bounce | Bank returns unpaid | `Bounced` | ACP reinstatement; `evt.pdc.cheque.bounced`. |
| `Held` | Stop payment | Bank acknowledges; approval | `Cancelled` | Stop record; ACP reinstatement; `evt.pdc.cheque.cancelled`. |
| `Held` | Replace | Replacement approved | `Replaced` | Link to new cheque; `evt.pdc.cheque.replaced`. |
| `Held` | Return | Payee returns the instrument | `Returned` | Stock voided; ACP reinstatement; `evt.pdc.cheque.returned`. |
| `Bounced` | Replace | Replacement approved | `Replaced` | New cheque linked. |
| `Bounced` | Cancel | Approval | `Cancelled` | Stock voided. |
| `Cleared` | Late return | Bank returns after clearing within the window; approved | `Bounced` | Reversal; ACP reinstatement. |

Terminal states: `Cleared` (except the late-return exception), `Replaced`, `Cancelled`, `Returned`.

#### 2.4.3 PDC-SM-003 — Deposit batch lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | At least one eligible cheque | `Draft` | Lines added; totals calculated. |
| `Draft` | Submit | Approval; cut-off; bank account active | `Submitted` | Batch sent to CSB or recorded manually; cheques remain `Held` until the bank accepts. |
| `Submitted` | Bank accept | Bank reference received | `Deposited` | Presentation date recorded; cheques `Deposited`. |
| `Deposited` | Partial result | Some lines cleared, some returned | `PartiallyCleared` | Line statuses updated. |
| `PartiallyCleared` | All resolved | All lines cleared or removed | `Cleared` | Batch closed. |
| `Deposited` | All cleared | Every line cleared | `Cleared` | Batch closed. |
| `Deposited` | All returned | Every line returned | `Returned` | Batch closed; bounce records. |
| `Draft` | Cancel | No line submitted | `Cancelled` | Lines released to `Held`. |

#### 2.4.4 PDC-SM-004 — Endorsement lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Cheque `Held`; endorsee valid | `Draft` | Chain initialized. |
| `Draft` | Approve | Approval policy satisfied | `Approved` | Approval evidence stored. |
| `Approved` | Endorse | Custody release; ACP settlement linked | `Endorsed` | Instrument posting under `AT_RECEIPT`; `evt.pdc.cheque.endorsed`. |
| `Endorsed` | Clear | Endorsee confirms collection | `Cleared` | Endorsement clearing closed. |
| `Endorsed` | Bounce | Endorsee reports dishonour | `Bounced` | Recourse; ACP reinstatement. |
| `Draft`/`Approved` | Cancel | Not yet released | `Cancelled` | Cheque remains `Held`. |

#### 2.4.5 PDC-SM-005 — Discounting lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Approve | Bank offer; approval; recourse decision | `Approved` | Terms stored. |
| `Approved` | Discount | Cheque `Held`; proceeds received | `Discounted` | Proceeds posting; liability if recourse. |
| `Discounted` | Settle | Bank collects at maturity | `Settled` | Liability extinguished; cheque `Cleared`. |
| `Discounted` | Recourse | Bank calls recourse | `RecourseCalled` | Liability paid; cheque `Bounced`; claim raised. |
| `Approved` | Cancel | Before proceeds | `Cancelled` | Cheque remains `Held`. |

#### 2.4.6 PDC-SM-006 — Cheque book lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Issue stock | Approval; custodian assigned | `Active` | First number available. |
| `Active` | Exhaust | Last number used | `Exhausted` | No further issue. |
| `Active` | Cancel | Unused stock returned or destroyed | `Cancelled` | Remaining numbers blocked; evidence stored. |
| `Active` | Report lost | Custodian report; approval | `Lost` | All remaining numbers blocked; incident record. |

#### 2.4.7 PDC-SM-007 — Reconciliation lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Start | Period and bank account selected | `Draft` | Totals initialized. |
| `Draft` | Begin | Register and ledger extracts available | `InProgress` | Differences listed. |
| `InProgress` | Reconcile | Every difference explained or adjusted | `Reconciled` | Evidence stored. |
| `Reconciled` | Sign off | Reviewer independent; tolerance met | `SignedOff` | Certification recorded. |
| `SignedOff` | Reopen | New evidence; approval | `Reopened` | Reason recorded; status returns to `InProgress`. |

### 2.5 Key Invariants

1. **One instrument, one register record.** A cheque number is unique within a legal entity, direction,
   drawee bank, and drawer account for the duplicate-detection window in PDC-BR-004.
2. **Status follows possession and presentation.** A cheque in `Held` is in a custody location; a cheque
   in `Deposited` is in an active deposit batch line; a cheque in `Endorsed`, `Discounted`, `Replaced`,
   `Cancelled`, or `Returned` is not in an active deposit batch.
3. **Allocation conservation.** For every cheque,
   `SUM(active allocations) + unapplied amount = cheque amount` when the application is complete.
4. **Clearing conservation.** For every cheque,
   `SUM(cleared amounts across clearing events) + unpaid amount = cheque amount`.
5. **Replacement conservation.** When a cheque is replaced,
   `old amount = new amount + cash difference` and the old cheque is terminal.
6. **Terminal immutability.** A cheque in `Cleared`, `Replaced`, `Cancelled`, or `Returned` is not edited;
   a late return is a new controlled event with approval and evidence.
7. **Clearing-account identity.** The `PDC_RECEIVED_CLEARING` balance equals the carrying amount of
   cheques recognized and deposited but not yet cleared or dishonoured, at their original functional
   carrying amount.
8. **Every event has evidence.** Every status change has a `ChequeLifecycleEvent` with actor, role,
   timestamp, and reason where the transition requires one.
9. **Custody completeness.** Every physical movement has a `CustodyMovement` whose `from_location_id`
   equals the previous location and whose `to_location_id` equals the new location.
10. **No negative outstanding.** A `LocalOpenItem` outstanding amount is never negative, and an
    allocation never exceeds the open item's outstanding amount at application time.
11. **FX symmetry.** For a foreign-currency cheque, the sum of realized gains and losses between
    recognition and clearing equals the functional-currency difference between the recognized amount
    and the bank amount.
12. **One journal per event per ledger.** Every posting carries a unique `source_event_id`; a replay
    returns the original journal and posts nothing new.
13. **Exposure identity.** A party's cheque exposure equals the sum of the functional-currency face
    values of its `Held`, `Deposited`, and `Endorsed` cheques, plus its `Discounted` cheques with
    recourse; discounted cheques without recourse are excluded.
14. **Policy stability.** A cheque's `recognition_point` is snapshotted at registration and does not
    change when configuration changes.
15. **Balance proof.** Every journal emitted by this module balances in the ledger's functional
    currency to the minor unit.

## 3. Functional Requirements

The requirements are grouped by capability. Each requirement states one business decision. Priorities
use MoSCoW. Acceptance criteria are business-observable and include a positive path and the most
important failure path; calculations carry worked numbers.

### 3.1 Cheque Registration and Instrument Validation

#### PDC-FR-001 — Register a received cheque

- **Priority:** Must
- **Actors:** Cheque Registration Clerk, ACR Specialist
- **Statement:** The module shall register a received cheque with its drawer, drawee bank, cheque
  number, cheque date, amount, currency, party, purpose, custody location, and external document
  references, and shall assign a unique cheque identifier and register number before custody is
  accepted.
- **Preconditions:** The legal entity and ledger are active; the party is active; the cheque currency
  is supported; a jurisdiction rule exists when required by configuration.
- **Trigger:** Receipt of a customer or third-party cheque, or an accepted registration request from
  ACR.
- **Inputs:** Instrument details, party, bank, amount, dates, external document references, custody
  location, attachments metadata.
- **Outcome:** A `Cheque` in status `Registered` with a unique `cheque_id` and `document_number`; no
  bank or clearing journal has been posted, and a PDC-led standalone registration posts only the
  in-hand entry defined in §7.6.3.
- **Rules:** PDC-BR-001, PDC-BR-004, PDC-BR-006, PDC-BR-007, PDC-BR-041, PDC-CALC-001
- **Interfaces:** EXT-ACR-PDC-01 (optional)
- **Acceptance criteria:**
  1. Given an active customer, a supported currency, and a cheque dated 2027-01-15 for 15,000.00 USD,
     when the cheque is registered on 2026-12-20, then a `Registered` cheque exists with maturity
     2027-01-15 and no bank or clearing journal has been posted.
  2. Given a cheque dated 2026-12-01 registered on 2026-12-20 when backdating is not permitted, then
     the module rejects it with PDC-E-005 and creates no cheque.
  3. Given a duplicate cheque number for the same drawer account and bank, when registration is
     attempted, then the module rejects it with PDC-E-001 and preserves the existing cheque.

#### PDC-FR-002 — Register an issued cheque

- **Priority:** Must
- **Actors:** ACP Specialist, Cheque Registration Clerk
- **Statement:** The module shall register an issued cheque against an approved payment request or a
  manual instruction, shall consume the next number from controlled cheque stock, and shall record the
  signatory, payee, bank account, cheque date, amount, currency, and funding expectation.
- **Preconditions:** The payment is approved; the bank account is active; cheque stock is available;
  the supplier or payee is eligible.
- **Trigger:** Approval of a payment with method `PDC`, or a manual issued-cheque instruction.
- **Outcome:** A `Cheque` in status `Registered` with `direction = ISSUED`, a stock number, and a link
  to the ACP payment request when one exists.
- **Rules:** PDC-BR-001, PDC-BR-004, PDC-BR-006, PDC-BR-018, PDC-BR-040, PDC-BR-041
- **Interfaces:** EXT-ACP-PDC-01 (optional)
- **Acceptance criteria:**
  1. Given an approved payment of 25,000.00 USD and available stock, when the cheque is registered
     for 2027-02-10, then a `Registered` issued cheque exists and the next stock number is consumed.
  2. Given no stock in the active book, when registration is attempted, then the module rejects it
     with PDC-E-004 and leaves the payment approved.
  3. Given the same payment request repeated with the same request identifier, when registration is
     requested again, then the original cheque is returned and no second cheque is created.

#### PDC-FR-003 — Validate cheque date, maturity, and deposit date

- **Priority:** Must
- **Actors:** Cheque Registration Clerk
- **Statement:** The module shall validate that the cheque date is not earlier than the registration
  date unless an approved backdating exception exists, that the maturity date is on or after the
  cheque date, and that the deposit date is a banking day computed from the maturity date, the deposit
  lead time, the cut-off, and the banking calendar.
- **Preconditions:** The banking calendar for the bank and jurisdiction is available.
- **Trigger:** Registration and any change to the cheque date, maturity date, or deposit policy.
- **Outcome:** Validated `cheque_date`, `maturity_date`, and `deposit_due_date` stored on the cheque;
  a `MaturitySchedule` in status `Planned`.
- **Rules:** PDC-BR-001, PDC-BR-002, PDC-BR-003, PDC-CALC-001, PDC-CALC-002
- **Acceptance criteria:**
  1. Given a cheque dated Saturday 2027-01-16 and a forward banking-day convention, when registered,
     then maturity is 2027-01-18 and the deposit date is 2027-01-18.
  2. Given a cheque dated 2027-02-08 with early presentation permitted, a two-banking-day deposit
     lead, and a bank holiday on 2027-02-04, when registered, then the deposit date is 2027-02-05 and
     the adjustment reason is recorded.
  3. Given a maturity date earlier than the cheque date, when registration is attempted, then the
     module rejects it with PDC-E-002.

#### PDC-FR-004 — Detect duplicate cheques

- **Priority:** Must
- **Actors:** Cheque Registration Clerk, Internal Auditor
- **Statement:** The module shall detect a duplicate cheque by comparing the cheque number, drawee
  bank, drawer account, direction, and legal entity against all cheques registered within the
  configured duplicate window, and shall block the duplicate unless an approved override with a
  reason is recorded.
- **Preconditions:** The cheque number, bank, and drawer account are captured.
- **Trigger:** Registration and re-registration after a rejected request.
- **Outcome:** A duplicate warning with the existing cheque reference, or a blocked registration with
  PDC-E-001.
- **Rules:** PDC-BR-004, PDC-BR-005
- **Acceptance criteria:**
  1. Given cheque 004512 from Emirates NBD, account ending 4412, registered on 2026-11-01, when the
     same combination is registered again on 2026-12-20, then the module rejects it with PDC-E-001
     and shows the existing cheque.
  2. Given a replacement cheque that references the old cheque, when the new number differs but the
     replacement link is valid, then the module accepts it as a replacement and does not raise a
     duplicate.
  3. Given an approved duplicate override with reason "bank re-issued instrument", when registration
     is completed, then the new cheque is stored with the override reference and the duplicate remains
     visible in the audit trail.

#### PDC-FR-005 — Validate party, bank, and drawer account

- **Priority:** Must
- **Actors:** Cheque Registration Clerk
- **Statement:** The module shall validate that the party is active and eligible for the cheque
  direction, that the drawee bank exists and is active, and that the drawer account or IBAN is present
  and consistent with the bank, or shall require a documented manual verification when the master data
  is unavailable.
- **Preconditions:** Party and bank views are available or the manual-verification configuration is
  enabled.
- **Trigger:** Registration.
- **Outcome:** A validated party, bank, and drawer-account snapshot, or a rejection.
- **Rules:** PDC-BR-006, PDC-BR-007
- **Interfaces:** PartyView and BankView (§2.2); no peer interface is required.
- **Acceptance criteria:**
  1. Given an active customer and an active drawee bank, when registered, then the cheque stores the
     party and bank snapshots and proceeds to custody.
  2. Given an inactive or blocked party, when registered, then the module rejects it with PDC-E-003.
  3. Given an unavailable bank master, when manual verification is enabled and the clerk records the
     verifying actor and reference, then the cheque is accepted with a `MANUAL_VERIFIED` marker.

#### PDC-FR-006 — Enforce cheque limits, exposure, and blacklist

- **Priority:** Must
- **Actors:** Cheque Registration Clerk, Credit Controller, Finance Approver
- **Statement:** The module shall enforce the configured maximum single-cheque amount, the party's
  maximum cheque exposure, and the party's blacklist status before accepting a cheque, and shall
  require the configured approval when an override is permitted.
- **Preconditions:** The party cheque profile exists; limits are configured.
- **Trigger:** Registration.
- **Outcome:** Acceptance, rejection with a specific limit error, or acceptance with an approved
  override reference.
- **Rules:** PDC-BR-008, PDC-BR-009, PDC-BR-010, PDC-CALC-003
- **Acceptance criteria:**
  1. Given a party with a 50,000.00 USD exposure limit and 40,000.00 USD current exposure, when a
     15,000.00 USD cheque is registered, then it is rejected with PDC-E-008.
  2. Given the same party with a 10,000.00 USD cheque and an approved 60,000.00 USD temporary limit,
     when registered, then the cheque is accepted with the override reference.
  3. Given a party with blacklist status `Blocked`, when a cheque is registered without override,
     then the module rejects it with PDC-E-003.

#### PDC-FR-007 — Apply jurisdiction rules at registration

- **Priority:** Must
- **Actors:** PDC Administrator, Cheque Registration Clerk
- **Statement:** The module shall select the jurisdiction rule active on the cheque date and shall
  apply its holding, presentation, early-presentation, security-cheque, and notice settings, and shall
  block registration when a required rule is missing or expired.
- **Preconditions:** The jurisdiction code is known; the rule set is configured.
- **Trigger:** Registration and jurisdiction change.
- **Outcome:** A `jurisdiction_rule_id` snapshot and a compliance decision.
- **Rules:** PDC-BR-011, PDC-BR-012, PDC-BR-013
- **Acceptance criteria:**
  1. Given a UAE cheque dated 2027-01-15 and an active rule that prohibits presentation before the
     cheque date, when registered, then the earliest deposit date is 2027-01-15.
  2. Given the same cheque with a rule that permits early presentation by two banking days, when
     registered, then the deposit date may be 2027-01-13 and the rule reference is stored.
  3. Given no active rule for the jurisdiction when configuration requires one, when registration is
     attempted, then the module rejects it with PDC-E-009.

### 3.2 Custody and Safekeeping

#### PDC-FR-008 — Accept a cheque into custody

- **Priority:** Must
- **Actors:** Cheque Custodian
- **Statement:** The module shall require a named custodian and a valid custody location before a
  registered cheque becomes `Held`, and shall record the acceptance time, the custodian, the location,
  and the seal or evidence reference.
- **Preconditions:** The cheque is `Registered`; the custodian is authorized for the location.
- **Trigger:** Physical or digital handover of the instrument to the custodian.
- **Outcome:** Status `Held`; a `CustodyMovement` of type `IN`; a lifecycle event.
- **Rules:** PDC-BR-014, PDC-BR-015
- **Acceptance criteria:**
  1. Given a registered cheque and an authorized custodian, when custody is accepted, then the cheque
     is `Held` with a custody location and an `IN` movement.
  2. Given no custodian is assigned, when custody acceptance is attempted, then the module rejects it
     with PDC-E-012 and the cheque remains `Registered`.
  3. Given a location that requires dual control and only one custodian present, when acceptance is
     attempted, then the module rejects it with PDC-E-012 unless the second custodian is recorded.

#### PDC-FR-009 — Record custody movements and acknowledgements

- **Priority:** Must
- **Actors:** Cheque Custodian, Treasury Cashier
- **Statement:** The module shall record every movement of a cheque between locations or custodians,
  including the actor releasing it, the actor receiving it, the time, the seal number where used, and
  the evidence reference, and shall not allow a status change that implies possession without a
  movement record.
- **Preconditions:** The cheque is in a custody state.
- **Trigger:** Transfer to another location, release for deposit, release for endorsement, release for
  discounting, return, cancellation, or count.
- **Outcome:** An immutable `CustodyMovement` and an updated `custody_location_id`.
- **Rules:** PDC-BR-015, PDC-BR-016
- **Acceptance criteria:**
  1. Given a `Held` cheque in vault A, when it is transferred to vault B, then an `IN`/`OUT` pair or a
     `TRANSFER` movement records both locations and both custodians.
  2. Given a release for deposit without a movement record, when the deposit batch is submitted, then
     the module blocks the submission with PDC-E-012.
  3. Given a movement without a receiving actor, when recorded, then the module rejects it with
     PDC-E-012.

#### PDC-FR-010 — Perform a physical cheque count

- **Priority:** Should
- **Actors:** Cheque Custodian, Internal Auditor
- **Statement:** The module shall support a scheduled or surprise count of the cheques in a custody
  location, shall compare the counted instruments and amounts with the register, shall calculate the
  count and amount variances, and shall require independent sign-off when the variance exceeds the
  configured threshold.
- **Preconditions:** The location is active; the register extract is frozen at the count start.
- **Trigger:** Scheduled count, surprise count, custodian change, or period-end.
- **Outcome:** A `ChequeCount` in status `Balanced`, `Variance`, or `SignedOff`; adjustment evidence
  when a variance is accepted.
- **Rules:** PDC-BR-016, PDC-BR-048, PDC-CALC-010
- **Acceptance criteria:**
  1. Given 14 cheques totaling 82,500.00 USD in the register and 14 cheques totaling 82,500.00 USD
     counted, when the count is submitted, then the status is `Balanced` with zero variance.
  2. Given 14 cheques in the register and 13 counted, when the count is submitted, then the variance is
     one cheque and the status is `Variance` until an approved adjustment is recorded.
  3. Given a variance above 1,000.00 USD, when sign-off is attempted by the counter alone, then the
     module rejects it with PDC-E-025.

#### PDC-FR-011 — Handle a lost or missing cheque

- **Priority:** Must
- **Actors:** Cheque Custodian, Finance Approver, Credit Controller
- **Statement:** The module shall record a lost or missing cheque, block it from deposit and
  endorsement, notify the bank and the party where required, preserve the incident evidence, and
  require either a replacement or a cancellation with the appropriate approvals.
- **Preconditions:** The cheque is `Held` or `Deposited`; a custodian or auditor reports the loss.
- **Trigger:** Discovery of a missing instrument or a bank notice of a lost instrument.
- **Outcome:** The cheque is blocked; a lost-cheque incident is recorded; the resolution is a
  replacement, cancellation, or return.
- **Rules:** PDC-BR-017
- **Acceptance criteria:**
  1. Given a `Held` cheque reported lost, when the incident is recorded, then the cheque cannot be
     deposited, endorsed, or discounted and a stop instruction is prepared.
  2. Given a lost issued cheque, when a stop payment is acknowledged by the bank, then the cheque may
     be cancelled or replaced with approval.
  3. Given a lost cheque later found, when the incident is closed, then the cheque returns to its
     previous state only with Finance Approver approval and a new custody acceptance.

#### PDC-FR-012 — Control issued cheque stock and sequences

- **Priority:** Must
- **Actors:** PDC Administrator, Cheque Custodian
- **Statement:** The module shall maintain issued cheque books with a first and last number, shall
  issue numbers sequentially without gaps, shall record the signatory and the delivery of each
  instrument, and shall block all remaining numbers when a book is lost, cancelled, or exhausted.
- **Preconditions:** The cheque book is registered with the bank account and custodian.
- **Trigger:** Cheque book issue, cheque registration, book exhaustion, or book loss.
- **Outcome:** A controlled stock record; each issued cheque traces to one book and one number.
- **Rules:** PDC-BR-018
- **Acceptance criteria:**
  1. Given an active book numbered 100001–100050 and 100001 used, when the next cheque is registered,
     then it receives 100002 and the book's next number becomes 100003.
  2. Given an attempt to issue 100010 before 100009, when registration is attempted, then the module
     rejects it with PDC-E-004.
  3. Given a lost book with numbers 100020–100050 unused, when the loss is recorded, then all remaining
     numbers are blocked and a replacement book is required.

### 3.3 Maturity and Deposit Scheduling

#### PDC-FR-013 — Calculate maturity and deposit dates

- **Priority:** Must
- **Actors:** Cheque Registration Clerk, Treasury Cashier
- **Statement:** The module shall calculate the maturity date from the cheque date and the configured
  holding period, shall adjust it to a banking day using the banking calendar and the configured
  forward or backward convention, and shall calculate the deposit due date from the deposit lead time,
  the cut-off, and the earliest permitted presentation date.
- **Preconditions:** The banking calendar and deposit policy are available.
- **Trigger:** Registration and any change to the cheque date or deposit policy.
- **Outcome:** Stored `maturity_date` and `deposit_due_date`; the calculation basis is recorded.
- **Rules:** PDC-BR-002, PDC-BR-003, PDC-CALC-001, PDC-CALC-002
- **Acceptance criteria:**
  1. Given cheque date 2027-01-05 and a 30-day holding period, when calculated, then maturity is
     2027-02-04.
  2. Given maturity 2027-02-04, a two-banking-day deposit lead, and a holiday on 2027-02-02, when
     calculated, then the deposit date is 2027-02-01.
  3. Given cheque date 2027-01-16 and no early presentation, when calculated, then maturity and deposit
     date are 2027-01-18 and the adjustment reason is "weekend".

#### PDC-FR-014 — Maintain the maturity schedule and reminders

- **Priority:** Must
- **Actors:** Treasury Cashier, Collections Analyst
- **Statement:** The module shall maintain a maturity schedule for every received cheque, shall
  generate reminders at the configured lead days, shall flag cheques that reach their deposit date
  without a deposit, and shall carry the schedule forward when a bounce is re-presented.
- **Preconditions:** A maturity schedule exists for the cheque.
- **Trigger:** Daily scheduling run, deposit, bounce, or replacement.
- **Outcome:** Schedule status `Due`, `Overdue`, `Deposited`, or `Cancelled`; reminders issued to the
  responsible role.
- **Rules:** PDC-BR-003, PDC-CALC-002
- **Acceptance criteria:**
  1. Given a cheque due on 2027-02-01 and a three-day reminder, when the daily run executes on
     2027-01-29, then a reminder is issued and the schedule remains `Planned`.
  2. Given a cheque still `Held` on 2027-02-02, when the daily run executes, then the schedule is
     `Overdue` and the cheque appears in the overdue report.
  3. Given a bounced cheque re-presented for 2027-03-01, when the new deposit is scheduled, then the
     original schedule is superseded and a new schedule is `Planned`.

#### PDC-FR-015 — Re-present a bounced cheque

- **Priority:** Should
- **Actors:** Collections Analyst, Treasury Cashier, Finance Approver
- **Statement:** The module shall allow a bounced cheque to be re-presented only when the
  re-presentation policy and the jurisdiction permit it, shall increment the re-presentation count,
  shall create a new deposit batch line, and shall retain the prior bounce and clearing history.
- **Preconditions:** The cheque is `Bounced`; the re-presentation limit is not exhausted.
- **Trigger:** A party request or a collections decision to re-present.
- **Outcome:** Status `Deposited` with a new clearing event; the prior bounce remains in the history.
- **Rules:** PDC-BR-024, PDC-BR-026
- **Acceptance criteria:**
  1. Given a bounced cheque with no prior re-presentation and a limit of two, when re-presented, then
     the count becomes one and a new deposit line exists for the unpaid amount.
  2. Given a cheque that has reached the re-presentation limit, when re-presentation is attempted,
     then the module rejects it with PDC-E-015.
  3. Given a re-presented cheque that clears, then the prior bounce remains visible and the cheque is
     `Cleared`.

#### PDC-FR-016 — Identify overdue and stale cheques

- **Priority:** Must
- **Actors:** Collections Analyst, Treasury Cashier, Internal Auditor
- **Statement:** The module shall identify cheques that are past their deposit date without a deposit,
  cheques approaching the jurisdiction's presentation deadline, and cheques that are stale, and shall
  report them with the age, the party, the amount, and the required action.
- **Preconditions:** The jurisdiction rule for the presentation window is active.
- **Trigger:** Daily aging run and period-end.
- **Outcome:** Overdue and stale listings; escalation tasks; a stale cheque cannot be deposited without
  an approved exception.
- **Rules:** PDC-CALC-012, PDC-BR-012
- **Acceptance criteria:**
  1. Given a cheque dated 2027-01-05 and a six-month presentation window, when the aging run executes
     on 2027-07-06, then the cheque is `Stale` and appears in the stale report.
  2. Given a stale cheque and no approved exception, when deposit is attempted, then the module rejects
     it with PDC-E-010.
  3. Given a stale cheque with an approved bank-acceptance exception, when deposited, then the
     exception reference and the bank acknowledgement are stored.

### 3.4 Application to Open Items

#### PDC-FR-017 — Apply a received cheque to ACR open items

- **Priority:** Must
- **Actors:** ACR Specialist, Collections Analyst
- **Statement:** The module shall record the ACR open items a received cheque is intended to settle,
  shall validate that each item belongs to the same party, legal entity, and currency, and shall send
  the application instruction to ACR at the recognition point or record a local application when ACR is
  absent.
- **Preconditions:** The cheque is registered; the open items are open or partially settled.
- **Trigger:** Registration, deposit, or clearing, according to the recognition point.
- **Outcome:** One or more `ChequeAllocation` records; ACR applies them or PDC records a local
  application; the invoice remains open until the recognition point.
- **Rules:** PDC-BR-042, PDC-ALG-004
- **Interfaces:** EXT-PDC-ACR-01 (optional)
- **Acceptance criteria:**
  1. Given a 15,000.00 USD cheque and two invoices of 9,000.00 USD and 8,000.00 USD, when applied in
     due-date order, then 9,000.00 USD and 6,000.00 USD are allocated and 2,000.00 USD remains
     outstanding on the second invoice.
  2. Given an open item in EUR and a cheque in USD, when application is attempted, then the module
     rejects it with PDC-E-030.
  3. Given ACR is unavailable, when the application is recorded locally, then the allocation source is
     `LOCAL` and the cheque is flagged for later export.

#### PDC-FR-018 — Apply an issued cheque to ACP open items

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall record the supplier open items an issued cheque settles, shall
  validate the party, legal entity, and currency, and shall notify ACP so that ACP can reclassify the
  payable at the configured recognition point.
- **Preconditions:** The cheque is registered; the supplier open items are open.
- **Trigger:** Issued cheque registration or ACP request.
- **Outcome:** A `ChequeAllocation` set and an ACP notification; ACP posts the payable reclass.
- **Rules:** PDC-BR-041, PDC-BR-042
- **Interfaces:** EXT-PDC-ACP-01 (optional)
- **Acceptance criteria:**
  1. Given a 25,000.00 USD issued cheque and two supplier invoices of 20,000.00 USD and 10,000.00 USD,
     when applied, then 20,000.00 USD and 5,000.00 USD are allocated.
  2. Given an issued cheque for a party that is not the invoice supplier, when application is
     attempted, then the module rejects it with PDC-E-030.
  3. Given ACP is absent, when the application is recorded locally, then a `LocalOpenItem` payable is
     reduced and the export contains the application.

#### PDC-FR-019 — Apply at the configured recognition point

- **Priority:** Must
- **Actors:** PDC Administrator, ACR Specialist, ACP Specialist
- **Statement:** The module shall snapshot the recognition point configured for the legal entity and
  direction at registration and shall trigger the open-item settlement and the corresponding posting
  only at that point: receipt, deposit, or clearance.
- **Preconditions:** A recognition policy is configured and effective.
- **Trigger:** Registration, deposit, or clearing.
- **Outcome:** Consistent settlement timing; the `recognition_point` on the cheque never changes.
- **Rules:** PDC-BR-041, PDC-CFG-001, PDC-CFG-002
- **Interfaces:** EXT-PDC-GNL-01 (required)
- **Acceptance criteria:**
  1. Given `AT_CLEARANCE`, when the cheque is registered and deposited, then no receivable is settled
     and no bank posting occurs until the clearing event.
  2. Given `AT_RECEIPT`, when the cheque is registered, then ACR is instructed to settle the invoice
     immediately and the cheque is recognized in the PDC in-hand account.
  3. Given a configuration change from `AT_DEPOSIT` to `AT_CLEARANCE` effective 2027-02-01, when a
     cheque registered on 2027-01-15 is deposited on 2027-02-05, then it keeps `AT_DEPOSIT`.

#### PDC-FR-020 — Handle partial application and unapplied amounts

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist
- **Statement:** The module shall allow a cheque to be applied to one or more open items up to its
  face amount, shall record partial application, and shall keep the unapplied amount on the cheque
  until it is applied, refunded, or written off by the owning subledger.
- **Preconditions:** The cheque is recognized or scheduled for recognition.
- **Trigger:** Application or reapplication.
- **Outcome:** Allocations plus an unapplied amount; the sum equals the cheque amount.
- **Rules:** PDC-BR-042, PDC-CALC-004
- **Acceptance criteria:**
  1. Given a 10,000.00 USD cheque and a 6,000.00 USD invoice, when applied, then 6,000.00 USD is
     allocated and 4,000.00 USD is unapplied.
  2. Given the 4,000.00 USD unapplied amount later applied to a second invoice of 4,000.00 USD, then
     the unapplied amount becomes zero.
  3. Given an allocation that exceeds the cheque amount, when submitted, then the module rejects it
     with PDC-E-030.

### 3.5 Deposit and Clearing

#### PDC-FR-021 — Build a deposit batch

- **Priority:** Must
- **Actors:** Treasury Cashier
- **Statement:** The module shall build a deposit batch from eligible `Held` cheques for one bank
  account, legal entity, and currency, shall exclude security cheques and cheques that are not yet
  presentable, shall use the cheque amount for a first presentation and the unpaid amount for a
  re-presentation, and shall calculate the batch total, count, and value date.
- **Preconditions:** At least one eligible cheque exists; the bank account is active.
- **Trigger:** Deposit run or manual batch creation.
- **Outcome:** A `DepositBatch` in `Draft` with lines summing to the total.
- **Rules:** PDC-BR-019, PDC-BR-020, PDC-BR-021, PDC-BR-022, PDC-ALG-003
- **Acceptance criteria:**
  1. Given three held cheques of 5,000.00, 7,500.00, and 2,500.00 USD for the same bank, when batched,
     then the total is 15,000.00 USD and the count is three.
  2. Given a security cheque and a cheque dated after the deposit date, when the batch is built, then
     both are excluded with reasons.
  3. Given cheques in USD and EUR, when one batch is requested, then the module rejects the mixed
     currency with PDC-E-013.

#### PDC-FR-022 — Submit a deposit batch and record bank acceptance

- **Priority:** Must
- **Actors:** Treasury Cashier, Finance Approver
- **Statement:** The module shall submit an approved deposit batch to the bank through the deposit
  instruction, shall record the bank reference and acceptance, and shall move every included cheque to
  `Deposited` only after the batch is accepted or the manual deposit is confirmed.
- **Preconditions:** The batch is balanced and approved; the cut-off has not passed or an override is
  approved.
- **Trigger:** Batch approval and submission.
- **Outcome:** Batch status `Submitted` or `Deposited`; cheques `Deposited`; `evt.pdc.cheque.deposited`.
- **Rules:** PDC-BR-021, PDC-BR-022
- **Interfaces:** EXT-PDC-CSB-01 (optional)
- **Acceptance criteria:**
  1. Given an approved batch of 15,000.00 USD, when the bank accepts it, then the batch is `Deposited`
     and all three cheques are `Deposited`.
  2. Given a submission after the cut-off without override, when submitted, then the module rejects it
     with PDC-E-014.
  3. Given a duplicate submission with the same batch reference, then the original bank reference is
     returned and no second deposit is recorded.

#### PDC-FR-023 — Record clearing outcomes, including partial clearing

- **Priority:** Must
- **Actors:** Treasury Cashier
- **Statement:** The module shall record the bank's clearing outcome for each cheque, including the
  clearing date, value date, cleared amount, bank reference, and status, and shall support partial
  clearing where the bank pays part of the amount and returns the remainder.
- **Preconditions:** The cheque is `Deposited`; the bank advice is available.
- **Trigger:** Bank clearing advice or manual confirmation.
- **Outcome:** A `ClearingEvent`; the cheque becomes `Cleared` when fully paid or `Bounced` when the
  unpaid remainder is dishonoured; the clearing posting is emitted.
- **Rules:** PDC-BR-023, PDC-BR-024, PDC-BR-025, PDC-CALC-008
- **Interfaces:** EXT-PDC-CSB-01 (optional), EXT-PDC-GNL-01 (required)
- **Acceptance criteria:**
  1. Given a deposited cheque of 12,000.00 USD and a bank advice of full payment, when recorded, then
     the cheque is `Cleared`, the clearing event amount is 12,000.00 USD, and the bank posting debits
     `BANK_MAIN` and credits `PDC_RECEIVED_CLEARING` for 12,000.00 USD.
  2. Given a bank advice of 7,000.00 USD paid and 5,000.00 USD returned, when recorded, then the
     cheque is `Bounced` for 5,000.00 USD and the clearing history shows both amounts.
  3. Given a clearing amount greater than the cheque amount, when recorded, then the module rejects it
     with PDC-E-015.

#### PDC-FR-024 — Manage uncleared and returned items

- **Priority:** Should
- **Actors:** Treasury Cashier, Collections Analyst
- **Statement:** The module shall age deposited but uncleared cheques, shall record a bank return that
  is not a dishonour, and shall release the cheque to `Returned` or re-present it according to the
  approved instruction.
- **Preconditions:** The cheque is `Deposited`; the bank reports no clearing after the expected cycle.
- **Trigger:** Aging threshold or bank return advice.
- **Outcome:** An uncleared aging entry; a return record; a status change with evidence.
- **Rules:** PDC-BR-023, PDC-BR-025
- **Acceptance criteria:**
  1. Given a cheque deposited on 2027-02-01 and still uncleared on 2027-02-08, when the aging run
     executes, then it appears in the 5–10 day bucket.
  2. Given a bank return without a dishonour reason, when recorded, then the cheque is `Returned` and
     the custody release is recorded.
  3. Given a return that is later corrected by the bank as cleared, when the correction is recorded,
     then a new clearing event is created and the original return remains in the history.

#### PDC-FR-025 — Record bank charges and recoverable costs

- **Priority:** Should
- **Actors:** Treasury Cashier, Finance Approver
- **Statement:** The module shall record the bank charges associated with a deposit, clearing, bounce,
  stop payment, or discounting, shall classify each charge as recoverable from the party or borne by
  the legal entity, and shall post the charge accordingly.
- **Preconditions:** The charge is supported by a bank advice or statement line.
- **Trigger:** Bank advice, clearing event, bounce event, stop payment, or discounting.
- **Outcome:** A charge record with treatment; a balanced journal; the charge is included in party
  exposure when recoverable.
- **Rules:** PDC-BR-028, PDC-CALC-005
- **Acceptance criteria:**
  1. Given a bounce charge of 150.00 USD classified as recoverable, when recorded, then the charge is
     debited to `PDC_DISHONOURED` and included in the party's recoverable balance.
  2. Given a charge of 25.00 USD classified as borne, when recorded, then it is debited to
     `BANK_CHARGES` and does not increase party exposure.
  3. Given a charge without a bank reference, when recorded, then the module blocks it with PDC-E-016
     until evidence is attached.

### 3.6 Dishonour and Reinstatement

#### PDC-FR-026 — Record a bounce with reason and evidence

- **Priority:** Must
- **Actors:** Treasury Cashier, Collections Analyst
- **Statement:** The module shall record a bounce with the bank's reason code, reason text, bounce
  date, bank reference, charge, and evidence, shall link it to the clearing event, and shall change the
  cheque to `Bounced` only when the reason and evidence are complete.
- **Preconditions:** The cheque is `Deposited` or the bank has returned it after clearing.
- **Trigger:** Bank dishonour advice or manual confirmation.
- **Outcome:** A `BounceEvent`; status `Bounced`; `evt.pdc.cheque.bounced`.
- **Rules:** PDC-BR-026, PDC-BR-029
- **Acceptance criteria:**
  1. Given a deposited cheque returned for insufficient funds on 2027-01-22, when recorded with the
     bank reference, then the cheque is `Bounced` and the reason is `INSUFFICIENT_FUNDS`.
  2. Given a bounce without a clearing event or bank reference, when recorded, then the module rejects
     it with PDC-E-017.
  3. Given a late return after a cleared status and an approval, when recorded, then the cheque returns
     to `Bounced` with the late-return reason and the original clearing remains in the history.

#### PDC-FR-027 — Reinstate the open item and reverse the application

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist, Collections Analyst
- **Statement:** The module shall instruct ACR or ACP to reverse the application, where one was made, and
  reinstate the original receivable or payable when a cheque bounces, shall reverse the instrument's own
  recognized balance where one exists, and shall not close the bounce until the reinstatement is
  confirmed, recorded locally, or marked not required because no application was recognized.
- **Preconditions:** The bounce is recorded; the original allocations are known.
- **Trigger:** Bounce event.
- **Outcome:** Allocations reversed; open items reinstated; `reinstatement_status = Confirmed`; the
  cheque remains `Bounced` until replaced, returned, or re-presented.
- **Rules:** PDC-BR-027, PDC-BR-042
- **Interfaces:** EXT-PDC-ACR-01 (optional), EXT-PDC-ACP-01 (optional), EXT-PDC-GNL-01 (required)
- **Acceptance criteria:**
  1. Given a cleared cheque of 15,000.00 USD applied to one invoice, when the bounce is processed, then
     the invoice outstanding returns to 15,000.00 USD and the reinstatement is confirmed.
  2. Given ACR is unavailable, when the bounce is processed, then the local open item is reinstated,
     the status is `Instructed` with a pending export, and the actor is informed.
  3. Given a second bounce for the same cheque before reinstatement, when recorded, then the module
     rejects it with PDC-E-018.

#### PDC-FR-028 — Record bounce fees and recoverable charges

- **Priority:** Should
- **Actors:** Treasury Cashier, Finance Approver
- **Statement:** The module shall calculate and record the bounce administration fee and the bank
  charge, shall determine whether each is recoverable from the party or borne by the entity, and shall
  post the recoverable amount to the party's dishonour balance.
- **Preconditions:** The bounce is recorded; the fee schedule is effective.
- **Trigger:** Bounce event.
- **Outcome:** A fee record with a balanced journal; the recoverable balance is visible in the party
  profile and reports.
- **Rules:** PDC-BR-028, PDC-CALC-005
- **Acceptance criteria:**
  1. Given a contract fee of 100.00 USD and a bank charge of 150.00 USD, both recoverable, when the
     bounce is processed, then 250.00 USD is debited to `PDC_DISHONOURED` and credited to the bank or
     fee income as configured.
  2. Given a fee waived by an approver, when recorded, then the fee is zero, the waiver reason is
     stored, and no receivable is created.
  3. Given a fee schedule that is not effective on the bounce date, when calculated, then the module
     uses the prior effective schedule and records the version.

#### PDC-FR-029 — Notify the party and refer to dunning or collection

- **Priority:** Must
- **Actors:** Collections Analyst, Credit Controller
- **Statement:** The module shall issue a bounce notice to the party within the configured notice
  period, shall record the delivery outcome, and shall refer the case to dunning or collection with
  the cheque, bounce, and reinstated open-item references.
- **Preconditions:** The bounce and reinstatement are recorded; the party contact is available.
- **Trigger:** Bounce event.
- **Outcome:** A notice record with status `Sent`, `Acknowledged`, or `Failed`; a referral reference.
- **Rules:** PDC-BR-029
- **Acceptance criteria:**
  1. Given a bounce on 2027-01-22 and a two-day notice rule, when the notice is issued on
     2027-01-23, then it is within the deadline and the status is `Sent`.
  2. Given a notice that cannot be delivered, when the failure is recorded, then the case is escalated
     to the Credit Controller and the failed attempt is retained.
  3. Given a referral, when the collections case is opened, then it references the cheque, the bounce,
     and the reinstated invoice.

#### PDC-FR-030 — Update the party cheque profile after a bounce

- **Priority:** Should
- **Actors:** Credit Controller
- **Statement:** The module shall update the party's bounce counts, last bounce date, replacement
  count, and blacklist status after a bounce, and shall apply the configured threshold to move the
  party to `Watch` or `Blocked`.
- **Preconditions:** The bounce is recorded; the party profile exists.
- **Trigger:** Bounce event and periodic profile review.
- **Outcome:** Updated `PartyChequeProfile`; the next registration is limited or blocked according to
  the new status.
- **Rules:** PDC-BR-010, PDC-CALC-003
- **Acceptance criteria:**
  1. Given a threshold of three bounces in twelve months and a party with two, when the third bounce is
     recorded, then the status becomes `Blocked` and new registration requires an override.
  2. Given a party with one bounce and a threshold of three, when the bounce is recorded, then the
     status becomes `Watch` and registration continues with a warning.
  3. Given a profile review that clears the block, when the review is approved, then the status becomes
     `Clear` and the review evidence is stored.

### 3.7 Replacement, Cancellation, Return, and Stop Payment

#### PDC-FR-031 — Replace a cheque

- **Priority:** Must
- **Actors:** Cheque Registration Clerk, Finance Approver
- **Statement:** The module shall replace an existing cheque with a new cheque, shall link the old and
  new instruments, shall record the reason, fee, and any cash difference, shall transfer the
  application to the new cheque where the amount permits, and shall make the old cheque terminal as
  `Replaced`.
- **Preconditions:** The old cheque is `Held`, `Bounced`, or `Registered`; the new cheque passes
  registration; the replacement is approved.
- **Trigger:** Party request, bounce, lost instrument, stale cheque, or amount/date change.
- **Outcome:** A `Replacement` record; old cheque `Replaced`; new cheque `Registered`; allocations
  transferred or reinstated.
- **Rules:** PDC-BR-030, PDC-BR-031, PDC-CALC-007, PDC-ALG-008
- **Acceptance criteria:**
  1. Given an old cheque of 10,000.00 USD, a replacement of 9,500.00 USD, and a 500.00 USD cash
     payment, when replaced, then the old cheque is `Replaced`, the new cheque is `Registered` for
     9,500.00 USD, and the 500.00 USD is applied to the dishonoured balance.
  2. Given a replacement fee of 100.00 USD charged to the party, when approved, then the fee is
     recorded and the new cheque amount is not reduced by the fee.
  3. Given a new cheque amount that exceeds the old amount without an approved cash difference, when
     replacement is attempted, then the module rejects it with PDC-E-019.

#### PDC-FR-032 — Cancel a cheque

- **Priority:** Must
- **Actors:** Finance Approver, Cheque Custodian, PDC Administrator
- **Statement:** The module shall cancel a cheque that has not been deposited or cleared, shall record
  the reason and approval, shall release the instrument from custody, and shall reverse any
  recognized instrument balance so that the party's obligation is restored.
- **Preconditions:** The cheque is `Registered` or `Held`; no active deposit batch line; approval is
  obtained.
- **Trigger:** Party request, duplicate, error, dispute, loss, or stop payment.
- **Outcome:** Status `Cancelled`; a `Cancellation` record; custody release; accounting release.
- **Rules:** PDC-BR-032
- **Acceptance criteria:**
  1. Given a `Held` cheque of 5,000.00 USD under `AT_RECEIPT`, when cancelled with approval, then the
     cheque is `Cancelled`, the in-hand balance is reversed, and the invoice is reinstated.
  2. Given a cheque already `Deposited`, when cancellation is attempted, then the module rejects it
     with PDC-E-020 and requires a bounce or return process.
  3. Given a cancellation without Finance Approver approval, when submitted, then the module rejects
     it with PDC-E-020.

#### PDC-FR-033 — Return a cheque to the party

- **Priority:** Must
- **Actors:** Cheque Custodian, Finance Approver
- **Statement:** The module shall return a cheque to the party when it is cancelled, replaced, or
  dishonoured, shall record the handover, the receiving party representative, the date, and the
  evidence, and shall make the cheque terminal as `Returned`.
- **Preconditions:** The cheque is `Held` or `Bounced`; the return is approved; the party acknowledges.
- **Trigger:** Party request, cancellation, replacement, or bounce resolution.
- **Outcome:** Status `Returned`; custody movement `RETURN`; accounting release if the cheque was
  recognized.
- **Rules:** PDC-BR-033
- **Acceptance criteria:**
  1. Given a bounced cheque of 8,000.00 USD and an approved return, when handed to the party's
     representative, then the cheque is `Returned` and the handover evidence is stored.
  2. Given a cheque in `Deposited` status, when return is attempted, then the module rejects it with
     PDC-E-020 until the bank returns or clears it.
  3. Given a return with no receiving representative, when recorded, then the module rejects it with
     PDC-E-012.

#### PDC-FR-034 — Place a stop payment on an issued cheque

- **Priority:** Must
- **Actors:** ACP Specialist, Finance Approver
- **Statement:** The module shall request a stop payment on an issued cheque that has not cleared,
  shall record the bank acknowledgement and effective date, and shall prevent the cheque from being
  treated as paid while the stop is active.
- **Preconditions:** The cheque is `Registered` or `Held`; the bank account is active; approval is
  obtained.
- **Trigger:** Lost, stolen, fraudulent, disputed, duplicated, or supplier-requested stop.
- **Outcome:** A `StopPayment` in `Requested` or `Acknowledged`; the cheque may be cancelled or
  replaced after acknowledgement.
- **Rules:** PDC-BR-034
- **Acceptance criteria:**
  1. Given an issued cheque of 25,000.00 USD reported lost before presentation, when the bank
     acknowledges the stop, then the stop is `Acknowledged` and the cheque cannot be marked cleared.
  2. Given a stop request without Finance Approver approval, when submitted, then the module rejects it
     with PDC-E-021.
  3. Given a stop on a cheque that has already cleared, when requested, then the module rejects it with
     PDC-E-021 and reports the cleared status.

#### PDC-FR-035 — Lift or expire a stop payment

- **Priority:** Should
- **Actors:** Finance Approver, ACP Specialist
- **Statement:** The module shall lift a stop payment when the reason no longer applies, or mark it
  expired at the configured expiry date, and shall record the approval, the reason, and the bank
  confirmation before the cheque can return to normal processing.
- **Preconditions:** The stop is `Requested` or `Acknowledged`; the cheque has not cleared.
- **Trigger:** Party settlement, error correction, or expiry.
- **Outcome:** Stop status `Lifted` or `Expired`; the cheque returns to `Held` or is cancelled.
- **Rules:** PDC-BR-034
- **Acceptance criteria:**
  1. Given an acknowledged stop and an approved lift, when the bank confirms the lift, then the stop is
     `Lifted` and the cheque remains `Held`.
  2. Given a stop with an expiry date of 2027-03-31, when the date passes, then the stop is `Expired`
     and the cheque is reported for review.
  3. Given an attempt to lift a stop without bank confirmation, when recorded, then the module keeps
     the stop `Acknowledged` and flags the gap.

### 3.8 Endorsement

#### PDC-FR-036 — Endorse a received cheque

- **Priority:** Should
- **Actors:** Finance Approver, Treasury Cashier, ACP Specialist
- **Statement:** The module shall endorse a received cheque to a supplier or other third party,
  shall record the endorsee, the amount, the endorsement date, the recourse terms, and the endorsement
  chain, and shall release the instrument from custody only after approval.
- **Preconditions:** The cheque is `Held` and received; the endorsee is a valid party; the endorsement
  is approved; the payable to the endorsee is identified.
- **Trigger:** A decision to settle a payable with a received cheque.
- **Outcome:** An `Endorsement` in `Endorsed`; status `Endorsed`; under `AT_RECEIPT` PDC posts the
  instrument movement, and ACP posts the payable movement; under `AT_DEPOSIT` or `AT_CLEARANCE` PDC
  posts no instrument movement and the endorsement clearing is closed by ACR at collection.
- **Rules:** PDC-BR-035, PDC-BR-036, PDC-CFG-027
- **Interfaces:** EXT-PDC-ACP-01 (optional), EXT-PDC-GNL-01 (required)
- **Acceptance criteria:**
  1. Given a held cheque of 8,000.00 USD recognized at `AT_RECEIPT` and an 8,000.00 USD supplier
     payable, when endorsed with recourse, then the cheque is `Endorsed`, the custody is released, and
     the endorsement clearing account nets to zero after ACP posts its side.
  2. Given an endorsee that is not a valid party, when endorsement is attempted, then the module
     rejects it with PDC-E-022.
  3. Given a partial endorsement when partial endorsement is disabled, when requested, then the module
     rejects it with PDC-E-022.

#### PDC-FR-037 — Manage the endorsed cheque lifecycle

- **Priority:** Should
- **Actors:** Collections Analyst, ACP Specialist
- **Statement:** The module shall record the endorsee's collection or dishonour outcome, shall
  preserve the endorsement chain, and shall raise recourse against the original party when the
  endorsement is with recourse and the cheque bounces.
- **Preconditions:** The cheque is `Endorsed`.
- **Trigger:** Endorsee notice of collection or dishonour.
- **Outcome:** Status `Cleared` or `Bounced`; endorsement status updated; recourse recorded.
- **Rules:** PDC-BR-036
- **Acceptance criteria:**
  1. Given an endorsed cheque collected by the endorsee, when confirmed, then the cheque is `Cleared`
     and the endorsement is `Cleared`.
  2. Given an endorsed cheque dishonoured, when the endorsee reports it, then the cheque is `Bounced`,
     ACP reinstates the payable, and the recourse is recorded.
  3. Given a dishonour under a without-recourse endorsement, when recorded, then PDC does not raise a
     party claim but records the loss and the evidence.

### 3.9 Discounting and Pledging

#### PDC-FR-038 — Discount a received cheque

- **Priority:** Should
- **Actors:** Treasury Cashier, Finance Approver
- **Statement:** The module shall discount a received cheque that is recognized at receipt with a bank,
  shall calculate the discount charge and net proceeds, shall record the recourse terms, and shall
  recognize a liability for the face amount when the discount is with recourse.
- **Preconditions:** The cheque is `Held` and received; its recognition point is `AT_RECEIPT` so that
  the cheque is on PDC's balance sheet; the maturity date is after the discount date; the bank accepts;
  approval is obtained.
- **Trigger:** A treasury decision to obtain early funds against a cheque.
- **Outcome:** A `Discounting` in `Discounted`; proceeds posted; liability recorded when recourse
  applies; the cheque remains in custody or is marked as pledged to the bank.
- **Rules:** PDC-BR-037, PDC-BR-038, PDC-CALC-006, PDC-ALG-007
- **Interfaces:** EXT-PDC-GNL-01 (required)
- **Acceptance criteria:**
  1. Given a 20,000.00 USD cheque, a 9.5% discount rate, 62 days, and an actual/360 basis, when
     discounted, then the charge is 327.22 USD, net proceeds are 19,672.78 USD, and the liability is
     20,000.00 USD.
  2. Given a non-recourse discount of the same cheque, when discounted, then the instrument is
     derecognized and no liability is recorded.
  3. Given a maturity date earlier than the discount date, when discounting is attempted, then the
     module rejects it with PDC-E-023.
  4. Given a cheque recognized at `AT_DEPOSIT`, when discounting is attempted, then the module rejects
     it with PDC-E-023 and offers pledging or a bank facility instead.

#### PDC-FR-039 — Settle the discounting liability at maturity

- **Priority:** Should
- **Actors:** Treasury Cashier
- **Statement:** The module shall settle a discounted cheque at maturity by extinguishing the
  recourse liability against the instrument's carrying amount when the bank collects, or by recording
  the bank's debit and a new party claim when the bank calls recourse; a non-recourse discount has no
  liability and is settled as a memo event because the instrument was derecognized at discount.
- **Preconditions:** The cheque is `Discounted`; the bank reports collection or recourse.
- **Trigger:** Bank maturity advice.
- **Outcome:** `Discounting` status `Settled` or `RecourseCalled`; cheque `Cleared` or `Bounced`;
  liability reduced to zero.
- **Rules:** PDC-BR-038
- **Acceptance criteria:**
  1. Given a discounted cheque of 20,000.00 USD collected by the bank, when settled, then the liability
     is debited 20,000.00 USD and the cheque-in-hand balance is credited 20,000.00 USD.
  2. Given a bank debit for the same cheque on recourse, when recorded, then the liability is debited
     and the bank account credited for 20,000.00 USD.
  3. Given a settlement without a bank reference, when recorded, then the module keeps the discounting
     `Discounted` with a pending evidence flag.

#### PDC-FR-040 — Handle recourse on a discounted cheque

- **Priority:** Should
- **Actors:** Collections Analyst, Finance Approver
- **Statement:** The module shall record a recourse call, shall reinstate the party receivable through
  ACR or the local open item, shall preserve the original discounting terms and bank evidence, and shall
  support collection or legal referral.
- **Preconditions:** The cheque is `Discounted` with recourse; the bank calls recourse.
- **Trigger:** Bank recourse advice.
- **Outcome:** `Discounting` status `RecourseCalled`; cheque `Bounced`; party claim recorded; ACR or
  local open item reinstated.
- **Rules:** PDC-BR-038
- **Interfaces:** EXT-PDC-ACR-01 (optional)
- **Acceptance criteria:**
  1. Given a discounted cheque of 20,000.00 USD returned unpaid, when recourse is recorded, then the
     party claim is 20,000.00 USD and the invoice is reinstated.
  2. Given a non-recourse discount, when the bank reports a dishonour, then no party claim is raised
     and the loss is recorded as a memo event.
  3. Given a recourse call with an unresolved application, when recorded, then the reinstatement status
     is `Instructed` and the case is listed in the pending export.

#### PDC-FR-041 — Pledge a cheque as security

- **Priority:** Could
- **Actors:** Treasury Cashier, Finance Approver
- **Statement:** The module shall record a cheque pledged as security for a financing or other
  obligation, shall identify the pledgee, the obligation, the pledge date, and the release conditions,
  and shall prevent the pledged cheque from being deposited, endorsed, or discounted until released.
- **Preconditions:** The cheque is `Held`; the pledge is approved; the pledgee is identified.
- **Trigger:** A financing arrangement or a security requirement.
- **Outcome:** A pledge record; the cheque remains `Held` with a pledge marker; release evidence when
  the obligation ends.
- **Rules:** PDC-BR-039
- **Acceptance criteria:**
  1. Given a held cheque of 50,000.00 USD pledged to a bank, when the pledge is recorded, then deposit
     and endorsement are blocked with PDC-E-024.
  2. Given a release after the loan is repaid, when approved, then the pledge is closed and the cheque
     can be deposited.
  3. Given a pledge without a named obligation, when recorded, then the module rejects it with PDC-E-024.

### 3.10 Issued Cheque Management and Funding

#### PDC-FR-042 — Monitor issued cheque funding

- **Priority:** Should
- **Actors:** Treasury Cashier, ACP Specialist
- **Statement:** The module shall calculate, for each bank account and currency, the funding gap
  between the available bank balance plus confirmed inflows and the issued cheques expected to clear
  in the funding horizon, and shall alert the responsible role when the gap is negative.
- **Preconditions:** Bank balance and expected inflow data are available; issued cheques have maturity
  dates.
- **Trigger:** Daily funding run, new issued cheque, or change in expected inflows.
- **Outcome:** A funding forecast; an alert when the gap is negative; a recommended action.
- **Rules:** PDC-BR-040, PDC-CALC-011, PDC-CFG-028
- **Acceptance criteria:**
  1. Given an available balance of 100,000.00 USD, confirmed inflows of 20,000.00 USD, and issued
     cheques of 130,000.00 USD due in the horizon, when the forecast runs, then the gap is
     −10,000.00 USD and an alert is raised.
  2. Given the same balances and issued cheques of 90,000.00 USD, when the forecast runs, then the gap
     is 30,000.00 USD and no alert is raised.
  3. Given a missing bank balance, when the forecast runs, then the result is marked incomplete and the
     actor is informed.

#### PDC-FR-043 — Record issued cheque clearing and partial payment

- **Priority:** Must
- **Actors:** Treasury Cashier, ACP Specialist
- **Statement:** The module shall record the bank's clearing of an issued cheque, including partial
  payment, shall notify ACP to settle or reinstate the payable, and shall post the clearing entry
  against the issued-cheque clearing liability.
- **Preconditions:** The cheque is `Held`; the bank advice is available.
- **Trigger:** Bank clearing advice for an issued cheque.
- **Outcome:** Cheque `Cleared` or `Bounced`; ACP settlement or reinstatement; clearing posting.
- **Rules:** PDC-BR-023, PDC-BR-024
- **Interfaces:** EXT-PDC-ACP-01 (optional), EXT-PDC-GNL-01 (required)
- **Acceptance criteria:**
  1. Given an issued cheque of 25,000.00 USD paid in full, when recorded, then the cheque is `Cleared`
     and the journal debits `PDC_ISSUED_CLEARING` and credits `BANK_MAIN` for 25,000.00 USD.
  2. Given a partial payment of 10,000.00 USD on a 25,000.00 USD cheque, when recorded, then ACP is
     instructed to reinstate 15,000.00 USD and the cheque is `Bounced` for the unpaid part.
  3. Given a clearing advice for an unknown cheque number, when recorded, then the module rejects it
     with PDC-E-031 and creates no posting.

### 3.11 Party Cheque Profile and Exposure

#### PDC-FR-044 — Maintain the party cheque profile

- **Priority:** Should
- **Actors:** Credit Controller
- **Statement:** The module shall maintain a party cheque profile per legal entity and direction with
  bounce counts, last bounce date, replacement count, limits, blacklist status, exposure, and review
  date, and shall update it from cheque events.
- **Preconditions:** The party exists; the profile is created on first use or by manual setup.
- **Trigger:** Registration, bounce, replacement, periodic review.
- **Outcome:** An up-to-date `PartyChequeProfile` used by registration and reporting.
- **Rules:** PDC-BR-010, PDC-CALC-003
- **Acceptance criteria:**
  1. Given a first cheque for a party, when registered, then a profile is created with zero bounces and
     the cheque added to exposure.
  2. Given a bounce, when recorded, then the profile's 12-month and total bounce counts increase by one
     and the last bounce date is updated.
  3. Given a review that changes the maximum exposure from 50,000.00 to 75,000.00 USD, when approved,
     then the next registration uses the new limit and the review evidence is stored.

#### PDC-FR-045 — Calculate and report party cheque exposure

- **Priority:** Must
- **Actors:** Credit Controller, Collections Analyst
- **Statement:** The module shall calculate a party's cheque exposure as the functional-currency value
  of its held, deposited, and endorsed cheques, plus its discounted cheques with recourse, and shall
  exclude discounted cheques without recourse and every cleared, cancelled, replaced, or returned
  cheque; it shall report the figure by party, direction, currency, and maturity bucket.
- **Preconditions:** Cheques have amounts, currencies, and applicable rates.
- **Trigger:** Registration, status change, daily run, and on-demand inquiry.
- **Outcome:** An exposure figure per party and direction; a report; the figure is used by the limits
  check.
- **Rules:** PDC-BR-009, PDC-CALC-003
- **Acceptance criteria:**
  1. Given held cheques of 10,000.00 USD and 5,000.00 EUR at 1.0850, when exposure is calculated, then
     it is 15,425.00 USD.
  2. Given a cleared cheque, when exposure is recalculated, then the cleared amount is removed.
  3. Given a discounted cheque with recourse of 20,000.00 USD, when exposure is calculated, then it is
     included once and not double-counted with the held balance.

#### PDC-FR-046 — Block or unblock a party for cheque acceptance

- **Priority:** Must
- **Actors:** Credit Controller, Finance Approver
- **Statement:** The module shall block a party from new cheque acceptance or issuance when the
  blacklist status is `Blocked`, shall allow an override only with the configured dual approval, and
  shall unblock only through an approved review with a reason and an effective date.
- **Preconditions:** The party profile exists; the actor has the authority.
- **Trigger:** Threshold breach, fraud indication, repeated dishonour, or a successful review.
- **Outcome:** `blacklist_status` changed; new registrations blocked or allowed with an override; the
  change is audited.
- **Rules:** PDC-BR-010
- **Acceptance criteria:**
  1. Given a party moved to `Blocked`, when a new cheque is registered, then the module rejects it with
     PDC-E-003.
  2. Given a blocked party and a dual-approved one-time override of 5,000.00 USD, when registered, then
     the cheque is accepted with the override reference and the block remains.
  3. Given an approved review that clears the block effective 2027-03-01, when a cheque is registered on
     2027-03-01, then it is accepted and the review evidence is stored.

### 3.12 Reconciliation and Period Control

#### PDC-FR-047 — Reconcile the cheque register to clearing accounts

- **Priority:** Must
- **Actors:** Treasury Cashier, PDC Administrator, Internal Auditor
- **Statement:** The module shall reconcile, for each legal entity and bank account, the register's
  held and deposited totals to the PDC clearing-account balances, shall explain every difference by
  instrument, and shall not sign off while an unexplained difference exists.
- **Preconditions:** The register and ledger extracts are available for the same period end.
- **Trigger:** Daily, period-end, or on-demand reconciliation.
- **Outcome:** A `PDCReconciliation` with `Reconciled` or `SignedOff` status; difference evidence.
- **Rules:** PDC-BR-043, PDC-ALG-010
- **Interfaces:** EXT-PDC-GNL-02 (required)
- **Acceptance criteria:**
  1. Given held cheques of 40,000.00 USD, deposited cheques of 15,000.00 USD, and a clearing balance of
     15,000.00 USD, when reconciled, then the difference is zero.
  2. Given a clearing balance of 15,500.00 USD and deposited cheques of 15,000.00 USD, when reconciled,
     then the 500.00 USD difference is unexplained and sign-off is blocked with PDC-E-026.
  3. Given a difference traced to a bank charge not yet recorded, when the charge is recorded, then the
     reconciliation can be signed off with the adjusting reference.

#### PDC-FR-048 — Certify the PDC subledger at period close

- **Priority:** Must
- **Actors:** PDC Administrator, Finance Approver
- **Statement:** The module shall certify, for each ledger and period, the number of posted cheque
  events and the closing balances of the PDC clearing and discounting purposes, and shall send the
  certification to GNL before the period is closed.
- **Preconditions:** All cheque events for the period are posted or explicitly deferred; the
  reconciliation is signed off.
- **Trigger:** Period-end close.
- **Outcome:** A certification record; GNL receives the control balances; a rejected certification
  leaves the period open.
- **Rules:** PDC-BR-043, PDC-BR-044
- **Interfaces:** EXT-PDC-GNL-03 (required)
- **Acceptance criteria:**
  1. Given 42 posted cheque events and control balances of 15,000.00 USD clearing and 20,000.00 USD
     discounting liability, when certified, then GNL receives the counts and balances and the period can
     close.
  2. Given an unposted bounce event, when certification is attempted, then the module rejects it with
     PDC-E-027 and lists the event.
  3. Given a certification for a closed period, when submitted, then the module rejects it with
     PDC-E-027.

### 3.13 Multi-Currency

#### PDC-FR-049 — Recognise realized exchange differences on clearing and dishonour

- **Priority:** Should
- **Actors:** Treasury Cashier, Finance Approver
- **Statement:** The module shall snapshot the exchange rate at registration and at each posting, shall
  calculate the realized exchange difference between the recognized functional amount and the bank
  settlement amount, and shall post the gain or loss to the configured realized FX purposes.
- **Preconditions:** The cheque currency differs from the functional currency; a published rate exists
  or a manual rate is approved.
- **Trigger:** Clearing, bounce, discounting settlement, or cancellation with a foreign-currency
  instrument.
- **Outcome:** A realized FX gain or loss posting; the rate and source are stored on the event.
- **Rules:** PDC-BR-046, PDC-CALC-009
- **Interfaces:** EXT-PDC-MCR-01 (optional), EXT-PDC-GNL-01 (required)
- **Acceptance criteria:**
  1. Given a EUR 10,000.00 cheque recognized at 1.0850 (10,850.00 USD) and cleared at 1.0950
     (10,950.00 USD), when cleared, then a gain of 100.00 USD is posted to `FX_GAIN_REALIZED`.
  2. Given the same cheque cleared at 1.0750 (10,750.00 USD), when cleared, then a loss of 100.00 USD
     is posted to `FX_LOSS_REALIZED`.
  3. Given no published rate and no approved manual rate, when posting is attempted, then the module
     rejects it with PDC-E-029 and keeps the cheque in its prior state.

### 3.14 Standalone Operation

#### PDC-FR-050 — Maintain local open-item snapshots

- **Priority:** Must
- **Actors:** Cheque Registration Clerk, Collections Analyst
- **Statement:** The module shall create and maintain local open-item snapshots from external document
  references when ACR or ACP is absent, shall apply cheques to those snapshots, and shall preserve the
  external document number, date, original amount, outstanding amount, and status.
- **Preconditions:** ACR or ACP is not available or the local-snapshot mode is configured.
- **Trigger:** Manual entry or import of an external document reference.
- **Outcome:** A `LocalOpenItem` with a conserved outstanding amount; local allocations.
- **Rules:** PDC-BR-049
- **Acceptance criteria:**
  1. Given an external invoice reference INV-9001 for 9,000.00 USD, when a 6,000.00 USD cheque is
     applied locally, then the local open item shows 3,000.00 USD outstanding.
  2. Given a local open item with 3,000.00 USD outstanding, when a 4,000.00 USD allocation is attempted,
     then the module rejects it with PDC-E-030.
  3. Given a local open item fully settled, when a further allocation is attempted, then the module
     rejects it with PDC-E-030.

#### PDC-FR-051 — Export application and lifecycle instructions for later completion

- **Priority:** Must
- **Actors:** PDC Administrator, ACR Specialist, ACP Specialist
- **Statement:** The module shall export a complete, idempotent instruction set for registrations,
  applications, reversals, and lifecycle events that were recorded locally while a peer was absent, so
  that ACR or ACP can complete them when the peer becomes available without duplicating a posting.
- **Preconditions:** At least one local instruction exists; the export format and identifier scheme are
  configured.
- **Trigger:** Peer restoration, period close, or manual export request.
- **Outcome:** An export file with instruction identifiers, cheque references, document references,
  amounts, dates, and statuses; an import acknowledgement closes the loop.
- **Rules:** PDC-BR-050
- **Acceptance criteria:**
  1. Given two local applications and one local reinstatement, when exported, then the file contains
     three instructions with unique identifiers and conserved amounts.
  2. Given an export replayed after a successful import, when imported, then the peer returns the same
     results and creates no duplicates.
  3. Given an export that omits a required document reference, when validated, then the module rejects
     the export with PDC-E-030 and lists the incomplete instruction.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PDC-BR-001 | A cheque date may not be earlier than the registration date unless an approved backdating exception with a reason is recorded. | All cheques | Registration | PDC-E-005 |
| PDC-BR-002 | The maturity date is the cheque date plus the configured holding period, and is never earlier than the cheque date. | All cheques | Registration and date change | PDC-E-002 |
| PDC-BR-003 | The maturity and deposit dates are adjusted to banking days using the effective banking calendar and the configured forward or backward convention; the adjustment reason is stored. | Received cheques | Date calculation | PDC-E-014 |
| PDC-BR-004 | A cheque is a duplicate when the same legal entity, direction, drawee bank, drawer account, and cheque number exist within the configured duplicate window, unless the new cheque is an approved replacement of the old one. | All cheques | Registration | PDC-E-001 |
| PDC-BR-005 | A duplicate may be overridden only by a Finance Approver with a reason, and the override is visible in the register and audit trail. | All cheques | Registration override | PDC-E-001 |
| PDC-BR-006 | The party must be active and eligible for the cheque direction; a customer cheque requires a customer or other party, and an issued cheque requires a supplier or other payee. | All cheques | Registration | PDC-E-003 |
| PDC-BR-007 | The drawee bank must be active and the drawer account or IBAN must be present and consistent with the bank, or manually verified with evidence. | Received cheques | Registration | PDC-E-006 |
| PDC-BR-008 | The cheque amount may not exceed the configured maximum single-cheque amount unless an approved override exists. | All cheques | Registration | PDC-E-007 |
| PDC-BR-009 | The party's cheque exposure after the new cheque may not exceed the configured maximum exposure unless a temporary limit is approved. | All cheques | Registration | PDC-E-008 |
| PDC-BR-010 | A party with blacklist status `Blocked` may not register or receive a new cheque without a dual-approved one-time override; `Watch` allows registration with a warning. | All cheques | Registration | PDC-E-003 |
| PDC-BR-011 | When the legal entity requires a jurisdiction rule, the rule active on the cheque date must exist; a missing or expired rule blocks registration. | All cheques | Registration | PDC-E-009 |
| PDC-BR-012 | A cheque may be presented before its cheque date only when the jurisdiction rule permits early presentation; otherwise the deposit date is on or after the cheque date. | Received cheques | Deposit scheduling | PDC-E-010 |
| PDC-BR-013 | A security cheque may not be deposited, endorsed, or discounted until it is converted to a payment cheque with approval. | Security cheques | Deposit, endorsement, discounting | PDC-E-011 |
| PDC-BR-014 | A registered cheque becomes `Held` only after a named custodian at a valid location accepts it and the acceptance evidence is recorded. | Received cheques | Custody acceptance | PDC-E-012 |
| PDC-BR-015 | Every physical movement of a cheque requires a custody movement record with the releasing actor, receiving actor, time, and location. | All held cheques | Custody movement | PDC-E-012 |
| PDC-BR-016 | Locations above the configured value threshold require dual control for access and for count sign-off. | All held cheques | Custody and count | PDC-E-012 |
| PDC-BR-017 | A cheque reported lost is immediately blocked from deposit, endorsement, discounting, and release until the incident is resolved by replacement, cancellation, or recovery. | All cheques | Loss incident | PDC-E-012 |
| PDC-BR-018 | Issued cheque numbers are consumed sequentially from the active book; a number may not be skipped, reused, or issued from a lost or cancelled book. | Issued cheques | Stock issue | PDC-E-004 |
| PDC-BR-019 | A deposit batch contains only cheques of one legal entity, one bank account, and one currency, and only cheques in `Held` status that are eligible for presentation. | Deposit batches | Batch creation | PDC-E-013 |
| PDC-BR-020 | The deposit date may not be earlier than the cheque date unless early presentation is permitted, and may not be earlier than the earliest permitted presentation date. | Deposit batches | Batch creation | PDC-E-010 |
| PDC-BR-021 | The batch total equals the sum of its line amounts and the batch count equals the number of lines. | Deposit batches | Batch creation and submission | PDC-E-013 |
| PDC-BR-022 | A cheque may be in at most one active deposit batch line at a time. | Deposit batches | Batch creation | PDC-E-013 |
| PDC-BR-023 | A clearing amount may not exceed the cheque amount, and the cumulative cleared amount across all clearing events may not exceed the cheque amount. | Clearing | Clearing recording | PDC-E-015 |
| PDC-BR-024 | A partial clearing records the paid part as cleared and the unpaid part as a bounce, and reinstates only the unpaid part. | Clearing | Clearing recording | PDC-E-015 |
| PDC-BR-025 | The clearing date may not be earlier than the deposit date and the value date may not be earlier than the clearing date. | Clearing | Clearing recording | PDC-E-014 |
| PDC-BR-026 | A bounce must reference a clearing event or a bank return advice with a bank reference; a bounce without evidence is not recorded. | Bounce | Bounce recording | PDC-E-017 |
| PDC-BR-027 | A bounce is not closed until the related open items are reinstated and the reversal is confirmed, a local reinstatement is recorded with a pending export, or the reinstatement is marked `NotRequired` because no application was recognized. | Bounce | Bounce closure | PDC-E-018 |
| PDC-BR-028 | A bank charge is recoverable from the party only when the party profile or the cheque terms permit it; otherwise it is borne by the legal entity. | Charges | Charge recording | PDC-E-016 |
| PDC-BR-029 | A bounce notice is issued within the configured notice period from the bounce date, and the delivery outcome is recorded. | Bounce | Notice | PDC-E-018 |
| PDC-BR-030 | A replacement requires an old cheque in `Registered`, `Held`, or `Bounced`, a new cheque that passes registration, and an approved replacement request. | Replacement | Replacement | PDC-E-019 |
| PDC-BR-031 | For a replacement, the old amount equals the new amount plus any cash difference, the old cheque becomes terminal `Replaced`, and the application is transferred only up to the new amount. | Replacement | Replacement | PDC-E-019 |
| PDC-BR-032 | A cheque may be cancelled only while `Registered` or `Held`, with approval, custody release where held, and reversal of any recognized balance. | Cancellation | Cancellation | PDC-E-020 |
| PDC-BR-033 | A cheque may be returned only while `Held` or `Bounced`, with approval, a named receiving party representative, and custody release. | Return | Return | PDC-E-020 |
| PDC-BR-034 | A stop payment may be placed only on an issued cheque that has not cleared, with approval and a bank acknowledgement or a documented bank request. | Stop payment | Stop payment | PDC-E-021 |
| PDC-BR-035 | An endorsement requires a received cheque in `Held`, a valid endorsee, an approved endorsement, and a full-amount transfer unless partial endorsement is enabled by PDC-CFG-027. | Endorsement | Endorsement | PDC-E-022 |
| PDC-BR-036 | An endorsement with recourse creates a disclosed contingent obligation and a party claim on dishonour; an endorsement without recourse transfers the risk and creates no party claim. | Endorsement | Endorsement and dishonour | PDC-E-022 |
| PDC-BR-037 | A cheque may be discounted only while `Held` and received, when its recognition point is `AT_RECEIPT` so that the cheque is on PDC's balance sheet, with a maturity date after the discount date, an accepting bank, and approval; under `AT_DEPOSIT` or `AT_CLEARANCE` the business uses pledging or a bank facility instead. | Discounting | Discounting | PDC-E-023 |
| PDC-BR-038 | Discounting charge, net proceeds, and liability follow PDC-CALC-006; a with-recourse discount records a liability for the face amount and a without-recourse discount derecognizes the instrument. | Discounting | Discounting | PDC-E-023 |
| PDC-BR-039 | A pledged cheque may not be deposited, endorsed, discounted, cancelled, or returned until the pledge is released with approval. | Pledged cheques | Any release action | PDC-E-024 |
| PDC-BR-040 | The issued-cheque funding gap equals available balance plus confirmed inflows minus issued cheques expected to clear in the horizon; a negative gap is alerted. | Issued cheques | Daily funding run | PDC-E-033 |
| PDC-BR-041 | The recognition point is selected from the policy effective on the registration date, snapshotted at registration, and never changed retroactively. | All cheques | Registration and posting | PDC-E-028 |
| PDC-BR-042 | Allocations must use the cheque currency, may not exceed the cheque amount or the open item outstanding, and follow the configured allocation order. | All cheques | Application | PDC-E-030 |
| PDC-BR-043 | The register-to-clearing reconciliation must explain every difference by instrument or approved adjustment; the tolerance is zero. | Reconciliation | Reconciliation and close | PDC-E-026 |
| PDC-BR-044 | No posting is made to a `Closed` or `PermanentlyClosed` period, and a posted journal is never edited; corrections are reversals. | All postings | Posting | PDC-E-027 |
| PDC-BR-045 | Cheque records, lifecycle events, custody evidence, and reconciliation evidence are retained for the jurisdiction's retention period and placed on legal hold when notified. | All records | Retention | PDC-E-032 |
| PDC-BR-046 | A foreign-currency cheque uses the published rate effective on the posting date; if unavailable, an approved manual rate is used and marked `MANUAL`. | Foreign-currency cheques | Registration and posting | PDC-E-029 |
| PDC-BR-047 | The actor who registers a cheque may not also accept it into custody when the legal entity requires separation, and no actor may approve their own cancellation, replacement, discounting, or write-off. | All cheques | Registration, custody, approval | PDC-E-028 |
| PDC-BR-048 | A count variance above the configured threshold requires an independent witness and an approved adjustment before sign-off. | Custody counts | Count sign-off | PDC-E-025 |
| PDC-BR-049 | A local open item's outstanding amount equals its original amount minus its settled amount and is never negative. | Local open items | Application | PDC-E-030 |
| PDC-BR-050 | A standalone export contains every local instruction exactly once, with a stable instruction identifier, and is rejected if any required document reference or amount is missing. | Standalone exports | Export | PDC-E-030 |

### 4.2 Calculation Rules

Every calculation states its inputs, formula, rounding point, sign convention, edge cases, and a worked
example. Monetary results are rounded to the target currency's minor units with half-up rounding unless
the currency configuration names another mode *(shared definition, locally restated)*.

#### PDC-CALC-001 — Maturity date

- **Inputs:** `cheque_date` (date), `holding_days` (integer, default 0), banking calendar, banking-day
  convention (`FORWARD` or `BACKWARD`).
- **Formula:** `maturity_raw = cheque_date + holding_days`; then `maturity_date =
  ADJUST_TO_BANKING_DAY(maturity_raw, convention)`.
- **Rounding:** Dates are whole calendar days; no monetary rounding.
- **Sign convention:** `holding_days` is non-negative; a negative value is a validation error.
- **Edge cases:** A leap day is a normal calendar day. If `holding_days = 0` and the cheque date is a
  non-banking day, the maturity moves by the configured convention. A jurisdiction rule may cap
  `holding_days`; exceeding the cap is PDC-E-009.
- **Worked example:** Cheque date 2027-01-05, holding 30 days, weekend Saturday/Sunday, convention
  `FORWARD`. `2027-01-05 + 30 = 2027-02-04`, a Thursday, so maturity is 2027-02-04.
- **Worked example (weekend):** Cheque date 2027-01-16 (Saturday), holding 0, convention `FORWARD`.
  Maturity is 2027-01-18 (Monday).
- **Worked example (leap day):** Cheque date 2028-02-29 (Tuesday), holding 0. Maturity is 2028-02-29.

#### PDC-CALC-002 — Deposit due date

- **Inputs:** `maturity_date`, `deposit_lead_banking_days` (integer, default 2), `earliest_presentable_date`,
  banking calendar, adjustment convention.
- **Formula:**
  1. `target = SUBTRACT_BANKING_DAYS(maturity_date, deposit_lead_banking_days)`.
  2. `adjusted = ADJUST_TO_BANKING_DAY(target, convention)`.
  3. `deposit_due_date = MAX(earliest_presentable_date, adjusted)`, then adjust forward to the next
     banking day if the result is not a banking day.
- **Rounding:** Dates only.
- **Sign convention:** The lead time is subtracted from maturity; a zero lead means deposit on maturity.
- **Edge cases:** When the adjusted date falls before the earliest presentable date, the earliest date
  wins. When the earliest date is itself a holiday, the next banking day is used. A deposit after the
  maturity date is allowed but flagged as late.
- **Worked example:** Maturity 2027-02-04, lead 2 banking days, holiday 2027-02-02, convention
  `BACKWARD`, earliest 2027-01-05. Target 2027-02-02 is a holiday, adjusted to 2027-02-01; deposit due
  date is 2027-02-01.
- **Worked example (clamp):** Maturity 2027-01-18, lead 2, holiday 2027-01-14, earliest 2027-01-16.
  Target 2027-01-14 adjusts back to 2027-01-13, which is before the earliest date; the earliest date
  2027-01-16 is a Saturday, so the deposit date is 2027-01-18.
- **Worked example (early presentation):** Cheque date 2027-02-08, early window 2 banking days
  (earliest 2027-02-04), holiday 2027-02-04, lead 2. Target 2027-02-04 is a holiday, and the earliest
  presentable date after the holiday is 2027-02-05; the deposit date is 2027-02-05.

#### PDC-CALC-003 — Party cheque exposure

- **Inputs:** Cheques for the party and direction with status in `Held`, `Deposited`, `Endorsed`,
  `Discounted`; face amounts; currency; rate to functional currency; discounting recourse flag.
- **Formula:** For each cheque, `functional_amount = ROUND_HALF_UP(face_amount * rate, MINOR_UNITS(functional_currency))`.
  `exposure = SUM(functional_amount for Held, Deposited, Endorsed) + SUM(functional_amount for
  Discounted where recourse = WITH_RECOURSE)`.
- **Rounding:** Each cheque is converted and rounded once; the sum uses the rounded amounts.
- **Sign convention:** Exposure is a positive amount; a credit balance or overpayment is not netted
  against cheque exposure.
- **Edge cases:** A discounted cheque is not also in `Held`, so it is counted once. A cheque in
  `Bounced` is excluded unless it has been re-presented and is again `Deposited`. A missing rate blocks
  the calculation with PDC-E-029.
- **Worked example:** Held cheques 10,000.00 USD and 5,000.00 EUR at 1.0850 EUR→USD = 5,425.00 USD;
  exposure = 15,425.00 USD. After a 2,000.00 USD cheque clears, exposure = 13,425.00 USD.

#### PDC-CALC-004 — Application allocation and unapplied amount

- **Inputs:** `cheque_amount`, open items with `outstanding_amount`, `due_date`, `document_date`,
  allocation order (`DUE_DATE`, `OLDEST_FIRST`, `MANUAL`).
- **Formula:** For each item in order, `allocated = MIN(remaining, outstanding)`;
  `remaining = remaining - allocated`; `unapplied = cheque_amount - SUM(allocated)`.
- **Rounding:** Allocations are in the cheque currency and rounded to its minor units; no conversion
  inside one cheque's application.
- **Sign convention:** Allocated and unapplied amounts are non-negative.
- **Edge cases:** An item in another currency is excluded and reported. An allocation above the
  outstanding is clamped and flagged. A zero-amount item is skipped. If the cheque is not fully
  applied, the unapplied amount remains on the cheque and is reported.
- **Worked example:** Cheque 15,000.00 USD; invoice A 9,000.00 USD due 2027-01-10; invoice B 8,000.00 USD
  due 2027-01-20; order `DUE_DATE`. Allocate 9,000.00 to A, 6,000.00 to B; B remains 2,000.00
  outstanding; unapplied 0.00.
- **Worked example (partial):** Cheque 10,000.00 USD; invoice 6,000.00 USD. Allocate 6,000.00;
  unapplied 4,000.00.

#### PDC-CALC-005 — Bounce reinstatement and charges

- **Inputs:** `cheque_amount`, cumulative `cleared_amount`, `bank_charge`, `admin_fee`,
  `charge_treatment`.
- **Formula:** `unpaid = cheque_amount - cumulative_cleared_amount`;
  `recoverable = bank_charge + admin_fee` when both are recoverable, otherwise the recoverable part;
  `reinstated_open_item = unpaid`; `party_claim = unpaid + recoverable`.
- **Rounding:** Each charge is rounded to the cheque currency's minor units before summing.
- **Sign convention:** Charges increase the party claim; a waived fee is zero and recorded with a reason.
- **Edge cases:** A full bounce has `cleared_amount = 0`; a partial clearing reinstates only the unpaid
  part. A bank charge classified as borne is expensed and excluded from the party claim. A charge
  without bank evidence is blocked with PDC-E-016.
- **Worked example:** Cheque 15,000.00 USD, cleared 0.00, bank charge 150.00, admin fee 100.00, both
  recoverable. `unpaid = 15,000.00`; `recoverable = 250.00`; `party_claim = 15,250.00`. The reinstated
  invoice is 15,000.00 USD and the recoverable balance is 250.00 USD.

#### PDC-CALC-006 — Discounting proceeds, charge, and liability

- **Inputs:** `face_amount`, `discount_rate` (annual decimal), `discount_days`, `day_count_basis`
  (`ACTUAL_360` or `ACTUAL_365`), `recourse`.
- **Formula:** `discount_charge = ROUND_HALF_UP(face_amount * discount_rate * discount_days / basis,
  MINOR_UNITS(currency))`; `net_proceeds = face_amount - discount_charge`;
  `liability = face_amount` when `recourse = WITH_RECOURSE`, otherwise `0`.
- **Rounding:** The charge is rounded once to the currency's minor units; net proceeds subtract the
  rounded charge, so `net_proceeds + discount_charge = face_amount` exactly.
- **Sign convention:** The charge is a positive financing cost; net proceeds are positive.
- **Edge cases:** `discount_days` is the number of calendar days from the discount date to maturity; a
  zero or negative value is rejected. A 365-day basis produces a smaller charge than a 360-day basis
  for the same rate. A non-recourse discount derecognizes the instrument and records no liability.
- **Worked example:** Face 20,000.00 USD, rate 9.5% (0.095), 62 days, actual/360.
  `20,000.00 × 0.095 × 62 / 360 = 327.2222...` → charge 327.22; net proceeds 19,672.78; liability
  20,000.00 under recourse.
- **Worked example (365):** The same cheque on actual/365 gives `20,000.00 × 0.095 × 62 / 365 =
  322.7397...` → charge 322.74; net proceeds 19,677.26.

#### PDC-CALC-007 — Replacement amount and fee

- **Inputs:** `old_amount`, `new_amount`, `cash_difference`, `fee_amount`, `fee_treatment`.
- **Formula:** `old_amount = new_amount + cash_difference`; `party_balance_after =
  old_amount - new_amount - cash_difference = 0`; `fee_claim = fee_amount` when the fee is recoverable,
  otherwise `0`.
- **Rounding:** Amounts are in the same currency and rounded to its minor units.
- **Sign convention:** A positive `cash_difference` means the party pays cash to the business; a negative
  value means the business pays the party or adds value to the new cheque.
- **Edge cases:** A fee is never deducted from the new cheque amount unless the replacement record
  explicitly states a net settlement; the default is a separate fee claim. A new amount above the old
  amount requires a negative cash difference and approval.
- **Worked example:** Old 10,000.00 USD, new 9,500.00 USD, cash 500.00 USD, fee 100.00 USD recoverable.
  `10,000.00 = 9,500.00 + 500.00`; the new cheque covers 9,500.00, cash covers 500.00, and the fee is a
  separate 100.00 USD claim.
- **Worked example (increase):** Old 10,000.00, new 10,500.00, cash difference −500.00. The party pays
  the extra 500.00 or the business accepts a negative difference with approval.

#### PDC-CALC-008 — Clearing aging

- **Inputs:** `deposit_date`, `as_of_date`, clearing status.
- **Formula:** `age_days = as_of_date - deposit_date` for cheques not fully cleared.
  Buckets: `0–2`, `3–5`, `6–10`, `11–30`, `31+`.
- **Rounding:** Whole days; the deposit date is day zero.
- **Sign convention:** Age is non-negative; an as-of date before the deposit date is invalid.
- **Edge cases:** A partially cleared cheque is aged on its unpaid amount. A cheque cleared on the as-of
  date is excluded. A cheque returned and re-presented restarts aging from the new deposit date, while
  the original aging history remains.
- **Worked example:** Deposit 2027-02-01, as-of 2027-02-08, unpaid. `age_days = 7`, bucket `6–10`.
  A second cheque deposited 2027-02-01 and cleared 2027-02-03 is excluded.

#### PDC-CALC-009 — Realized exchange difference on clearing or dishonour

- **Inputs:** `recognized_functional_amount`, `settlement_functional_amount`, cheque currency,
  functional currency.
- **Formula:** `realized = settlement_functional_amount - recognized_functional_amount`. A positive
  result is a gain; a negative result is a loss.
- **Rounding:** Each functional amount is rounded once to the functional currency's minor units; the
  difference is the rounded settlement minus the rounded recognized amount.
- **Sign convention:** Gain positive, loss negative. The journal debits or credits the opposite side to
  balance.
- **Edge cases:** A partial clearing computes the difference on the cleared portion only; the remaining
  portion keeps its original carrying amount. A bounce that reverses the clearing reverses the realized
  difference in the same amount. A missing rate blocks posting with PDC-E-029.
- **Worked example:** EUR 10,000.00 recognized at 1.0850 = 10,850.00 USD; cleared at 1.0950 =
  10,950.00 USD; realized gain 100.00 USD. At 1.0750 = 10,750.00 USD; realized loss 100.00 USD.

#### PDC-CALC-010 — Custody count variance

- **Inputs:** Expected count and amount from the frozen register extract; counted count and amount.
- **Formula:** `variance_count = counted_count - expected_count`;
  `variance_amount = counted_amount - expected_amount`;
  `variance_percent = ROUND_HALF_UP(variance_amount / expected_amount × 100, 2)` when the expected
  amount is not zero.
- **Rounding:** Amounts in the location's currency minor units; percentage to two decimals.
- **Sign convention:** A negative variance means instruments or value are missing; a positive variance
  means an unexplained surplus.
- **Edge cases:** An empty location has an expected amount of zero and an undefined percentage; the
  count is reported with the count variance only. A variance within the configured tolerance still
  requires a reason but not an adjustment.
- **Worked example:** Expected 14 cheques, 82,500.00 USD; counted 13 cheques, 77,500.00 USD.
  `variance_count = -1`; `variance_amount = -5,000.00`; `variance_percent = -6.06%`.

#### PDC-CALC-011 — Issued cheque funding gap

- **Inputs:** `available_balance`, `confirmed_inflows`, `issued_cheques_due`, all in the bank account
  currency; funding horizon in days.
- **Formula:** `funding_gap = available_balance + confirmed_inflows - issued_cheques_due`.
- **Rounding:** Each component is in the bank account currency and rounded to its minor units.
- **Sign convention:** A negative gap is a shortfall; a positive gap is headroom.
- **Edge cases:** A missing balance or inflow makes the result incomplete and is reported as such. A
  cheque with no maturity date is excluded from the horizon and listed separately. A cancelled or
  cleared cheque is excluded.
- **Worked example:** Available 100,000.00 USD, confirmed inflows 20,000.00 USD, issued cheques due
  130,000.00 USD. `funding_gap = -10,000.00` USD. With issued cheques of 90,000.00 USD, the gap is
  +30,000.00 USD.

#### PDC-CALC-012 — Stale cheque and presentation deadline

- **Inputs:** `cheque_date`, `presentation_window_months` from the jurisdiction rule, `as_of_date`.
- **Formula:** `presentation_deadline = ADD_MONTHS(cheque_date, presentation_window_months)`, clamping
  the day to the target month's last day; `days_remaining = presentation_deadline - as_of_date`; a
  cheque is stale when `as_of_date > presentation_deadline`.
- **Rounding:** Calendar months; no day-count approximation.
- **Sign convention:** Positive `days_remaining` means time remains; zero means the last day; negative
  means stale.
- **Edge cases:** A month-end cheque clamps to the shorter month; a leap-year February clamps to the
  29th. A jurisdiction with no presentation window uses the configured default and records the source.
- **Worked example:** Cheque date 2027-01-05, six-month window, as-of 2027-07-05. Deadline 2027-07-05,
  days remaining 0, not stale; on 2027-07-06, days remaining −1 and the cheque is stale.
- **Worked example (clamp):** Cheque date 2026-08-31, six-month window. Deadline 2027-02-28 because
  February 2027 has 28 days.

### 4.3 Validation Rules

| Check | Condition | Timing | Error |
|---|---|---|---|
| V-01 | The cheque date is present and is a valid ISO date. | Registration | PDC-E-005 |
| V-02 | The amount is positive, has at most the currency's minor-unit scale, and uses a supported currency. | Registration | PDC-E-007 |
| V-03 | The cheque number is present and contains only the configured character set. | Registration | PDC-E-001 |
| V-04 | The drawee bank and drawer account are present for a received cheque, or the manual-verification reference is present. | Registration | PDC-E-006 |
| V-05 | The party is present and its role matches the direction. | Registration | PDC-E-003 |
| V-06 | The maturity date is on or after the cheque date. | Registration and date change | PDC-E-002 |
| V-07 | The jurisdiction rule is active on the cheque date when required. | Registration | PDC-E-009 |
| V-08 | The cheque is not a duplicate within the duplicate window, or an approved override exists. | Registration | PDC-E-001 |
| V-09 | The amount is within the single-cheque limit and the party exposure limit, or an approved override exists. | Registration | PDC-E-007, PDC-E-008 |
| V-10 | The custodian is authorized for the location and the dual-control requirement is met. | Custody acceptance | PDC-E-012 |
| V-11 | The cheque is `Held` and not a security cheque before deposit, endorsement, or discounting. | Release | PDC-E-011 |
| V-12 | The deposit batch has one legal entity, one bank account, and one currency, and the total equals the lines. | Batch creation and submission | PDC-E-013 |
| V-13 | The deposit date is on or after the earliest presentable date and respects the cut-off. | Batch submission | PDC-E-010, PDC-E-014 |
| V-14 | The clearing amount is positive and does not exceed the cheque amount or the cumulative cleared amount. | Clearing | PDC-E-015 |
| V-15 | The clearing date is on or after the deposit date. | Clearing | PDC-E-014 |
| V-16 | The bounce references a presentation and has a bank reason code. | Bounce | PDC-E-017 |
| V-17 | The replacement old and new cheques exist, are distinct, and the amount conservation holds. | Replacement | PDC-E-019 |
| V-18 | The cancellation or return is permitted for the current status and has the required approval. | Cancellation, return | PDC-E-020 |
| V-19 | The stop payment is on an issued, uncleared cheque and has approval. | Stop payment | PDC-E-021 |
| V-20 | The endorsement endorsee is valid and the amount is permitted. | Endorsement | PDC-E-022 |
| V-21 | The discounting maturity is after the discount date and the bank is valid. | Discounting | PDC-E-023 |
| V-22 | The pledged cheque is released before any other release action. | Release | PDC-E-024 |
| V-23 | The allocation currency matches the cheque and the amount does not exceed the outstanding. | Application | PDC-E-030 |
| V-24 | The journal balances in functional currency and the period is open. | Posting | PDC-E-027 |
| V-25 | The certification covers every posted event and no unposted event remains. | Period close | PDC-E-027 |

### 4.4 Error Catalog

Errors are grouped by capability. The class follows the shared business-error classes *(shared
definition, locally restated)*; the message is the business message shown to the actor.

#### 4.4.1 Registration and validation errors

| ID | Condition | Business message | Recovery | Class |
|---|---|---|---|---|
| PDC-E-001 | Duplicate cheque number for the same bank and drawer account within the duplicate window. | "This cheque is already registered for this bank and account." | Open the existing cheque or obtain an approved override. | DUPLICATE |
| PDC-E-002 | Maturity date earlier than the cheque date. | "The maturity date cannot be earlier than the cheque date." | Correct the cheque or maturity date. | VALIDATION |
| PDC-E-003 | Party inactive, ineligible, or blacklisted without override. | "The party is not eligible for cheque acceptance or issuance." | Reactivate the party, clear the block, or obtain approval. | POLICY |
| PDC-E-004 | Cheque stock unavailable, exhausted, lost, or a number is out of sequence. | "The cheque number is not available from controlled stock." | Use active stock, register a new book, or correct the number. | VALIDATION |
| PDC-E-005 | Cheque date earlier than the registration date without an approved exception. | "A cheque dated in the past cannot be registered without approval." | Correct the date or obtain a backdating approval. | VALIDATION |
| PDC-E-006 | Drawee bank or drawer account invalid, missing, or inconsistent. | "The bank or drawer account details are not valid." | Correct the details or record a manual verification. | VALIDATION |
| PDC-E-007 | Single-cheque amount limit exceeded. | "The cheque exceeds the maximum amount allowed for a single cheque." | Reduce the amount or obtain an approved override. | POLICY |
| PDC-E-008 | Party cheque exposure limit exceeded. | "The cheque would exceed the party's cheque exposure limit." | Reduce the cheque, collect existing cheques, or approve a temporary limit. | CREDIT |
| PDC-E-009 | Required jurisdiction rule missing, expired, or contradicted. | "No valid post-dated cheque rule exists for this jurisdiction and date." | Configure the rule with an effective date. | COMPLIANCE |

#### 4.4.2 Custody, deposit, and clearing errors

| ID | Condition | Business message | Recovery | Class |
|---|---|---|---|---|
| PDC-E-010 | Early or stale presentation not permitted. | "This cheque cannot be presented on the selected date under the applicable rule." | Change the deposit date or obtain an approved exception. | POLICY |
| PDC-E-011 | Security cheque used for deposit, endorsement, or discounting. | "A security cheque cannot be released for payment until it is converted." | Convert the cheque with approval. | POLICY |
| PDC-E-012 | Custody, movement, or possession rule violated. | "The cheque's custody record is incomplete or the custodian is not authorized." | Record the custodian, movement, or dual-control evidence. | VALIDATION |
| PDC-E-013 | Deposit batch mixes entities, banks, or currencies, or totals do not agree. | "The deposit batch is not consistent with the bank account or its lines." | Correct the batch, bank account, currency, or lines. | VALIDATION |
| PDC-E-014 | Deposit after cut-off, deposit before the permitted date, or clearing date before deposit. | "The selected date is outside the permitted banking window." | Move the date, obtain an override, or correct the clearing date. | VALIDATION |
| PDC-E-015 | Clearing or re-presentation exceeds the cheque amount or the allowed limit. | "The clearing amount or re-presentation limit is not valid for this cheque." | Correct the amount or stop re-presenting. | VALIDATION |
| PDC-E-016 | Charge or adjustment without bank evidence. | "A bank reference or advice is required for this charge." | Attach the bank advice and reference. | VALIDATION |
| PDC-E-017 | Bounce without a presentation, bank reference, or reason. | "A bounce must reference the bank's presentation and reason." | Link the clearing event and record the reason. | VALIDATION |

#### 4.4.3 Dishonour, replacement, and release errors

| ID | Condition | Business message | Recovery | Class |
|---|---|---|---|---|
| PDC-E-018 | Duplicate bounce, missing reinstatement, or notice deadline missed. | "The dishonour is not complete: the reinstatement or notice is outstanding." | Complete the reinstatement and notice, or record the exception. | POLICY |
| PDC-E-019 | Replacement amount, status, or link invalid. | "The replacement does not reconcile with the original cheque." | Correct the amounts, link, or approvals. | VALIDATION |
| PDC-E-020 | Cancellation or return not permitted for the current status or approval. | "This cheque cannot be cancelled or returned in its current state." | Use the correct process or obtain approval. | POLICY |
| PDC-E-021 | Stop payment not permitted or not acknowledged. | "A stop payment cannot be placed on this cheque." | Check the status, approval, and bank acknowledgement. | POLICY |
| PDC-E-022 | Endorsement not permitted. | "This cheque cannot be endorsed as requested." | Correct the endorsee, amount, or approval. | POLICY |
| PDC-E-023 | Discounting not permitted. | "This cheque cannot be discounted on the requested terms." | Correct the maturity, status, bank, or approval. | POLICY |
| PDC-E-024 | Pledged cheque used or pledge incomplete. | "The cheque is pledged and cannot be released until the pledge is lifted." | Release the pledge with approval. | POLICY |

#### 4.4.4 Approval, reconciliation, period, and system errors

| ID | Condition | Business message | Recovery | Class |
|---|---|---|---|---|
| PDC-E-025 | Count variance above threshold without an independent witness, or count sign-off missing. | "The count variance requires independent sign-off." | Record the witness and the approved adjustment. | APPROVAL |
| PDC-E-026 | Register and clearing accounts do not reconcile. | "The cheque register does not reconcile to the clearing accounts." | Investigate the difference and record the adjustment. | RECONCILIATION |
| PDC-E-027 | Posting to a closed period, or certification with an unposted event. | "The period is closed or the PDC subledger is incomplete." | Reopen with authority, post the event, or defer. | PERIOD |
| PDC-E-028 | Required approval, segregation of duties, or policy missing. | "The required approval, segregation of duties, or policy is not satisfied." | Obtain the approval or correct the actor. | APPROVAL |
| PDC-E-029 | Exchange rate missing, unpublished, or manual rate not approved. | "No valid exchange rate is available for this cheque." | Publish a rate or obtain an approved manual rate. | RATE |
| PDC-E-030 | Allocation, application, local open item, or export is inconsistent. | "The application or export is not valid for this cheque or open item." | Correct the currency, amount, item, or reference. | VALIDATION |
| PDC-E-031 | Bank advice references an unknown or unmatched cheque. | "The bank advice does not match a cheque in the register." | Match the cheque, correct the reference, or investigate. | VALIDATION |
| PDC-E-032 | Retention period or legal hold violated. | "The record cannot be destroyed or altered while retention or legal hold applies." | Preserve the record and obtain compliance authority. | COMPLIANCE |
| PDC-E-033 | Issued cheque funding shortfall. | "The bank account has insufficient funds for issued cheques in the funding horizon." | Fund the account, reschedule, or stop the cheque. | FUNDS |

## 5. Algorithms

Algorithms use neutral pseudocode. Money preserves its currency; dates are ISO 8601; every algorithm
states its rounding points and errors. Each algorithm includes a worked example.

### 5.1 PDC-ALG-001 — Register and validate a cheque

```text
ALGORITHM PDC-ALG-001 — Register and validate a cheque

INPUT:
  request: ChequeRequest              // direction, party, bank, amount, dates, refs
  policy: PDCConfiguration
  calendar: BankingCalendar
OUTPUT:
  cheque: Cheque
  decision: enum(ACCEPTED | ACCEPTED_WITH_OVERRIDE)

PRECONDITIONS:
  - request.amount.amount > 0
  - request.direction IN (RECEIVED, ISSUED)
  - request.legal_entity_id is active

POSTCONDITIONS:
  - cheque.status = Registered
  - a ChequeLifecycleEvent with event_type = REGISTERED exists
  - no journal is posted by this algorithm; the recognition posting belongs to the
    configured recognition point

STEPS:
  1. IF request.cheque_date < request.registration_date
        AND NOT policy.backdating_allowed THEN RAISE PDC-E-005
  2. LET rules := ACTIVE_JURISDICTION_RULES(request.jurisdiction_code, request.cheque_date)
     IF rules IS EMPTY AND policy.require_jurisdiction_rule THEN RAISE PDC-E-009
     LET holding_rule := RULE_OF_TYPE(rules, MAX_HOLDING_DAYS)
     IF holding_rule IS NOT NULL
        AND request.cheque_date + policy.holding_days > TO_INT(holding_rule.value)
        THEN RAISE PDC-E-009
  3. IF request.direction = ISSUED THEN
        LET book := ACTIVE_CHEQUE_BOOK(request.bank_account_id)
        IF book IS NULL OR book.next_number > book.last_number THEN RAISE PDC-E-004
        IF request.cheque_number <> book.next_number THEN RAISE PDC-E-004
  4. IF DUPLICATE(request) AND request.replacement_of_cheque_id IS NULL THEN
        IF NOT OVERRIDE_APPROVED(request) THEN RAISE PDC-E-001
        LET decision := ACCEPTED_WITH_OVERRIDE
  5. IF request.party_status <> Active OR NOT ROLE_MATCHES(request) THEN RAISE PDC-E-003
  6. IF request.direction = RECEIVED THEN
        IF request.drawee_bank IS NULL OR NOT BANK_ACTIVE(request.drawee_bank) THEN RAISE PDC-E-006
        IF request.drawer_account IS NULL AND NOT request.manual_verification_ref
           THEN RAISE PDC-E-006
  7. LET rate := RATE(request.amount.currency, request.functional_currency, request.posting_date)
     IF rate IS NULL AND request.amount.currency <> request.functional_currency
        THEN RAISE PDC-E-029
     LET new_functional := IF request.amount.currency = request.functional_currency
        THEN request.amount.amount
        ELSE ROUND_HALF_UP(request.amount.amount * rate,
             MINOR_UNITS(request.functional_currency))
     LET profile := PARTY_PROFILE(request.party_id, request.direction)
     IF profile.blacklist_status = Blocked AND NOT OVERRIDE_APPROVED(request) THEN RAISE PDC-E-003
     IF request.amount.amount > policy.max_single_cheque THEN RAISE PDC-E-007
     IF profile.current_exposure.amount + new_functional > profile.max_exposure.amount
        AND NOT TEMPORARY_LIMIT_APPROVED(request) THEN RAISE PDC-E-008
  8. LET maturity := PDC-CALC-001(request.cheque_date, policy.holding_days, calendar)
     LET deposit := PDC-CALC-002(maturity, policy.deposit_lead, request.cheque_date, calendar, rules)
  9. CREATE Cheque{status: Registered, maturity_date: maturity, deposit_due_date: deposit,
        recognition_point: policy.recognition_point, initial_rate: rate,
        initial_functional_amount: amount(new_functional, request.functional_currency), ...}
     CREATE MaturitySchedule{...}
     CREATE ChequeLifecycleEvent{event_type: REGISTERED, ...}
     IF request.direction = ISSUED THEN CONSUME book.next_number
 10. RETURN cheque, decision

ERRORS:
  - PDC-E-001 duplicate; PDC-E-003 party; PDC-E-004 stock; PDC-E-005 backdated;
    PDC-E-006 bank/account; PDC-E-007 limit; PDC-E-008 exposure; PDC-E-009 jurisdiction;
    PDC-E-029 rate.

EXAMPLE:
  A customer cheque for 15,000.00 USD dated 2027-01-15 is registered on 2026-12-20.
  The party is active with exposure 10,000.00 USD and a 50,000.00 USD limit; the bank is
  active; the duplicate check finds no match; the jurisdiction rule permits holding.
  Result: cheque Registered, maturity 2027-01-15, deposit date 2027-01-15, decision ACCEPTED,
  exposure after registration 25,000.00 USD.
```

### 5.2 PDC-ALG-002 — Calculate maturity and deposit schedule

```text
ALGORITHM PDC-ALG-002 — Calculate maturity and deposit schedule

INPUT:
  cheque: Cheque
  policy: PDCConfiguration
  calendar: BankingCalendar
  rules: JurisdictionRuleSet or NULL
OUTPUT:
  maturity_date: date
  deposit_due_date: date
  schedule: MaturitySchedule

PRECONDITIONS:
  - cheque.cheque_date is a valid date
  - calendar.weekend_days and calendar.holidays are loaded

POSTCONDITIONS:
  - maturity_date >= cheque.cheque_date
  - deposit_due_date is a banking day
  - deposit_due_date >= earliest_presentable_date

STEPS:
  1. LET raw := cheque.cheque_date + policy.holding_days
  2. LET maturity := ADJUST_TO_BANKING_DAY(raw, policy.convention, calendar)
  3. LET earliest := cheque.cheque_date
     LET early_rule := RULE_OF_TYPE(rules, EARLY_PRESENTATION_ALLOWED)
     IF early_rule IS NOT NULL THEN
        LET earliest := SUBTRACT_BANKING_DAYS(cheque.cheque_date, TO_INT(early_rule.value), calendar)
  4. LET target := SUBTRACT_BANKING_DAYS(maturity, policy.deposit_lead, calendar)
  5. LET deposit := ADJUST_TO_BANKING_DAY(target, policy.convention, calendar)
  6. IF deposit < earliest THEN LET deposit := earliest
  7. IF NOT IS_BANKING_DAY(deposit, calendar) THEN
        LET deposit := NEXT_BANKING_DAY(deposit, calendar)
  8. LET reason := DIFF_REASON(raw, maturity, target, deposit)
  9. CREATE OR UPDATE MaturitySchedule{planned: target, adjusted: deposit,
        banking_days_used: policy.deposit_lead, holiday_calendar_id: calendar.id,
        status: Planned, adjustment_reason: reason}
 10. RETURN maturity, deposit, schedule

ERRORS:
  - PDC-E-002 maturity before cheque date
  - PDC-E-009 holding period exceeds the jurisdiction limit
  - PDC-E-014 no banking day available within the search horizon

EXAMPLE:
  Cheque date 2027-01-05, holding 30, lead 2, holiday 2027-02-02, earliest 2027-01-05.
  raw 2027-02-04 (Thursday) → maturity 2027-02-04; target 2027-02-02 (holiday) → deposit
  2027-02-01 (Monday). Schedule: planned 2027-02-02, adjusted 2027-02-01, reason
  "holiday 2027-02-02 adjusted backward".
```

### 5.3 PDC-ALG-003 — Build and submit a deposit batch

```text
ALGORITHM PDC-ALG-003 — Build and submit a deposit batch

INPUT:
  legal_entity_id: uuid
  bank_account_id: uuid
  currency: string(3)
  deposit_date: date
  candidate_cheques: list<Cheque>
  policy: PDCConfiguration
OUTPUT:
  batch: DepositBatch
  excluded: list<{cheque_id, reason}>

PRECONDITIONS:
  - the bank account is active and belongs to the legal entity
  - the deposit date is a banking day
  - LINE_AMOUNT(cheque) = cheque.amount for a first presentation, or the unpaid amount for a re-presentation

POSTCONDITIONS:
  - every included cheque is Held, non-security, and presentable
  - batch.total_amount = SUM(lines.amount)
  - every included cheque has a custody release movement

STEPS:
  1. FOR EACH cheque IN candidate_cheques:
        IF cheque.legal_entity_id <> legal_entity_id THEN EXCLUDE "entity mismatch"; CONTINUE
        IF cheque.amount.currency <> currency THEN EXCLUDE "currency mismatch"; CONTINUE
        IF cheque.status <> Held THEN EXCLUDE "not held"; CONTINUE
        IF cheque.is_security_cheque THEN EXCLUDE "security cheque"; CONTINUE
        IF deposit_date < cheque.deposit_due_date AND NOT EARLY_ALLOWED(cheque)
           THEN EXCLUDE "not yet presentable"; CONTINUE
        IF HAS_ACTIVE_BATCH_LINE(cheque) THEN EXCLUDE "already batched"; CONTINUE
        IF NOT CUSTODY_RELEASED(cheque) THEN EXCLUDE "custody not released"; CONTINUE
        APPEND cheque TO included
  2. ORDER included BY cheque.deposit_due_date, cheque.cheque_number
  3. IF COUNT(included) = 0 THEN RAISE PDC-E-013
  4. IF COUNT(included) > policy.max_batch_size THEN
        LET included := FIRST policy.max_batch_size OF included
        EXCLUDE the remainder "batch capacity"
  5. LET total := SUM(LINE_AMOUNT(cheque) for cheque IN included)
     IF total.currency <> currency THEN RAISE PDC-E-013
  6. CREATE DepositBatch{status: Draft, deposit_date, currency, total_amount: total,
        cheque_count: COUNT(included)}
     FOR EACH cheque IN included:
        CREATE DepositBatchLine{status: Included, amount: LINE_AMOUNT(cheque)}
  7. IF approval required THEN REQUEST_APPROVAL(batch)
     ELSE LET batch.status := Submitted
  8. RETURN batch, excluded

ERRORS:
  - PDC-E-010 not presentable
  - PDC-E-011 security cheque
  - PDC-E-012 custody release missing
  - PDC-E-013 empty or inconsistent batch
  - PDC-E-014 cut-off or date violation

EXAMPLE:
  Three held cheques of 5,000.00, 7,500.00, and 2,500.00 USD for the same bank and date.
  Included: all three; total 15,000.00 USD; count 3. A fourth held cheque of 1,000.00 EUR
  is excluded with "currency mismatch".
```

### 5.4 PDC-ALG-004 — Apply a cheque to open items

```text
ALGORITHM PDC-ALG-004 — Apply a cheque to open items

INPUT:
  cheque: Cheque
  open_items: list<OpenItemView or LocalOpenItem>
  strategy: enum(DUE_DATE | OLDEST_FIRST | MANUAL)
  manual_order: list<open_item_id> or NULL
OUTPUT:
  allocations: list<ChequeAllocation>
  unapplied: money

PRECONDITIONS:
  - cheque.amount.amount > 0
  - every candidate item is in the cheque currency and the same party and legal entity

POSTCONDITIONS:
  - SUM(allocations.amount) + unapplied.amount = cheque.amount.amount
  - every allocation.amount <= item.outstanding_amount at application time
  - no duplicate active allocation for the same item

STEPS:
  1. LET candidates := items WHERE status IN (Open, PartiallySettled)
        AND currency = cheque.amount.currency
        AND party_id = cheque.party_id
        AND legal_entity_id = cheque.legal_entity_id
  2. IF any item has a different currency THEN REPORT it as excluded with PDC-E-030
  3. IF strategy = DUE_DATE THEN ORDER candidates BY due_date, document_date, document_number
     ELSE IF strategy = OLDEST_FIRST THEN ORDER candidates BY document_date, document_number
     ELSE ORDER candidates BY manual_order
  4. LET remaining := cheque.amount.amount
     FOR EACH item IN candidates:
        IF remaining = 0 THEN BREAK
        LET amount := MIN(remaining, item.outstanding_amount)
        IF amount = 0 THEN CONTINUE
        APPEND ChequeAllocation{item, amount, status: Proposed} TO allocations
        LET remaining := remaining - amount
  5. IF remaining > 0 THEN LET unapplied := amount(remaining, cheque.currency)
     ELSE LET unapplied := amount(0, cheque.currency)
  6. IF cheque.recognition_point = AT_RECEIPT THEN
        SEND_APPLICATION(allocations) TO ACR OR ACP
        ON CONFIRMATION SET allocation.status := Applied
     ELSE
        KEEP allocation.status := Proposed
  7. IF the peer is absent THEN APPLY_LOCALLY(allocations) AND SET source := LOCAL
  8. RETURN allocations, unapplied

ERRORS:
  - PDC-E-030 currency mismatch, over-allocation, missing document reference

EXAMPLE:
  Cheque 15,000.00 USD; items 9,000.00 USD due 2027-01-10 and 8,000.00 USD due 2027-01-20.
  Allocations 9,000.00 and 6,000.00; unapplied 0.00; the second item remains 2,000.00
  outstanding.
```

### 5.5 PDC-ALG-005 — Process a clearing outcome

```text
ALGORITHM PDC-ALG-005 — Process a clearing outcome

INPUT:
  cheque: Cheque
  batch: DepositBatch
  advice: {clearing_date, value_date, cleared_amount, bank_reference, status, reason}
OUTPUT:
  clearing: ClearingEvent
  bounce: BounceEvent or NULL
  journal: JournalEntry or NULL

PRECONDITIONS:
  - cheque.status = Deposited
  - advice.cleared_amount.currency = cheque.amount.currency
  - advice.clearing_date >= batch.deposit_date

POSTCONDITIONS:
  - 0 <= advice.cleared_amount <= cheque.amount - prior cleared amount
  - if cleared_amount = unpaid amount then cheque.status = Cleared
  - if cleared_amount < unpaid amount then a BounceEvent exists for the unpaid part
  - a replay with the same bank_reference returns the original clearing event

STEPS:
  1. IF EXISTS ClearingEvent(cheque, advice.bank_reference) THEN RETURN existing
  2. LET prior := SUM(cleared_amount of prior clearing events for cheque)
     LET unpaid := cheque.amount.amount - prior
     IF advice.cleared_amount.amount < 0 OR advice.cleared_amount.amount > unpaid
        THEN RAISE PDC-E-015
  3. CREATE ClearingEvent{cleared_amount: advice.cleared_amount, status:
        IF advice.cleared_amount = unpaid THEN Cleared ELSE PartiallyCleared}
  4. IF advice.cleared_amount.amount > 0 THEN
        IF cheque.recognition_point = AT_CLEARANCE THEN
           SEND_CLEARANCE_APPLICATION(cheque, advice.cleared_amount) TO ACR
        POST Dr BANK_MAIN / Cr PDC_RECEIVED_CLEARING for the cleared amount
        IF cheque.currency <> functional_currency THEN
           LET fx := PDC-CALC-009(recognized part, cleared part)
           POST the realized gain or loss line
  5. IF advice.cleared_amount = unpaid THEN
        SET cheque.status := Cleared
        SET clearing.status := Cleared
        EMIT evt.pdc.cheque.cleared
     ELSE
        LET remainder := unpaid - advice.cleared_amount
        CREATE BounceEvent{amount: remainder, reason: advice.reason, bounce_date:
          advice.clearing_date, bank_reference: advice.bank_reference}
        SET cheque.status := Bounced
        RUN PDC-ALG-006 for the remainder with a partial flag
  6. RETURN clearing, bounce, journal

ERRORS:
  - PDC-E-014 invalid date
  - PDC-E-015 amount or cumulative limit
  - PDC-E-017 missing bounce evidence
  - PDC-E-027 period closed

EXAMPLE:
  Cheque 12,000.00 USD; bank pays 7,000.00 and returns 5,000.00 for insufficient funds.
  ClearingEvent(cleared_amount 7,000.00, status PartiallyCleared); BounceEvent(5,000.00,
  INSUFFICIENT_FUNDS); cheque Bounced; bank posting Dr BANK_MAIN 7,000.00 /
  Cr PDC_RECEIVED_CLEARING 7,000.00.
```

### 5.6 PDC-ALG-006 — Process a bounce and reinstate

```text
ALGORITHM PDC-ALG-006 — Process a bounce and reinstate

INPUT:
  cheque: Cheque
  bounce: BounceEvent
  allocations: list<ChequeAllocation>
  policy: PDCConfiguration
OUTPUT:
  reinstatement: enum(Confirmed | Instructed | Local)
  journals: list<JournalEntry>

PRECONDITIONS:
  - cheque.status IN (Deposited, Cleared, Endorsed, Discounted)
  - bounce.cheque_id = cheque.cheque_id
  - bounce has a bank reference and a reason code
  - WAS_CLEARED(cheque) means a clearing event exists with status Cleared;
    WAS_DEPOSITED(cheque) means an active or historical batch line exists

POSTCONDITIONS:
  - every active allocation is Reversed
  - the open item outstanding is restored by the unpaid amount
  - the instrument's recognized balance is reversed or moved to dishonour
  - a notice task exists when the notice period is configured

STEPS:
  1. IF NOT BOUNCE_EVIDENCE_COMPLETE(bounce) THEN RAISE PDC-E-017
  2. IF EXISTS OPEN BounceEvent(cheque) THEN RAISE PDC-E-018
  3. LET unpaid := cheque.amount.amount - SUM(cleared amounts)
  4. LET reverse_amount := IF WAS_CLEARED(cheque)
        OR cheque.recognition_point <> AT_CLEARANCE THEN unpaid ELSE 0
     IF reverse_amount > 0 THEN
        FOR EACH allocation IN allocations WHERE status = Applied:
           IF allocation.open_item_source IN (ACR, ACP) THEN
              SEND_REVERSAL(allocation, reverse_amount) TO the peer
              IF confirmation received THEN
                 SET allocation.status := Reversed
                 SET bounce.reinstatement_status := Confirmed
              ELSE SET bounce.reinstatement_status := Instructed
           ELSE
              RESTORE LocalOpenItem.outstanding_amount by allocation.amount
              SET allocation.status := Reversed
              SET bounce.reinstatement_status := Local
  5. IF WAS_CLEARED(cheque) THEN
        POST Dr PDC_DISHONOURED / Cr BANK_MAIN for the unpaid amount
        POST Dr party control or PDC_LOCAL_RECEIVABLE / Cr PDC_DISHONOURED
     ELSE IF cheque.recognition_point = AT_RECEIPT AND WAS_DEPOSITED(cheque) THEN
        POST Dr party control or PDC_LOCAL_RECEIVABLE / Cr PDC_RECEIVED_CLEARING
     ELSE IF cheque.recognition_point = AT_RECEIPT THEN
        POST Dr party control or PDC_LOCAL_RECEIVABLE / Cr PDC_CHEQUE_IN_HAND
  6. IF bounce.bank_charge.amount > 0 THEN
        IF bounce.charge_treatment = RECOVERABLE THEN
           POST Dr PDC_DISHONOURED / Cr BANK_MAIN for the charge
        ELSE POST Dr BANK_CHARGES / Cr BANK_MAIN
  7. IF bounce.admin_fee.amount > 0 THEN POST Dr PDC_DISHONOURED / Cr PDC_FEE_INCOME
  8. CREATE notice task with deadline = bounce.bounce_date + policy.bounce_notice_days
  9. UPDATE PartyChequeProfile: bounce_count_12m + 1, last_bounce_date, status
     per PDC-CALC-003 and the blacklist threshold
 10. EMIT evt.pdc.cheque.bounced
 11. RETURN reinstatement, journals

ERRORS:
  - PDC-E-016 charge evidence
  - PDC-E-017 missing evidence
  - PDC-E-018 duplicate or incomplete reinstatement
  - PDC-E-027 period closed

EXAMPLE:
  Cheque 15,000.00 USD cleared on 2027-01-18 and returned on 2027-01-22 with a 150.00
  bank charge and a 100.00 administration fee, both recoverable. Reversal restores the
  invoice to 15,000.00; dishonour carries 15,000.00 + 150.00 + 100.00 = 15,250.00;
  bank credit 15,150.00; fee income 100.00; notice deadline 2027-01-24 for a two-day rule.
```

### 5.7 PDC-ALG-007 — Discount a cheque

```text
ALGORITHM PDC-ALG-007 — Discount a cheque

INPUT:
  cheque: Cheque
  offer: {bank_account_id, bank_party_id, discount_rate, day_count_basis, recourse,
          discount_date}
  policy: PDCConfiguration
OUTPUT:
  discounting: Discounting
  journal: JournalEntry

PRECONDITIONS:
  - cheque.direction = RECEIVED and cheque.status = Held
  - cheque.recognition_point = AT_RECEIPT
  - offer.discount_date < cheque.maturity_date
  - the bank account is active and the bank accepts the instrument
  - approval is obtained

POSTCONDITIONS:
  - discounting.net_proceeds + discounting.discount_charge = discounting.face_amount
  - recourse = WITH_RECOURSE implies liability_amount = face_amount
  - recourse = WITHOUT_RECOURSE implies liability_amount = 0
  - cheque.status = Discounted

STEPS:
  1. IF cheque.status <> Held OR cheque.direction <> RECEIVED
        OR cheque.recognition_point <> AT_RECEIPT THEN RAISE PDC-E-023
  2. IF offer.discount_date >= cheque.maturity_date THEN RAISE PDC-E-023
  3. LET days := cheque.maturity_date - offer.discount_date
     LET charge := PDC-CALC-006(cheque.amount, offer.discount_rate, days,
        offer.day_count_basis, offer.recourse)
     LET net := cheque.amount.amount - charge
  4. IF offer.recourse = WITH_RECOURSE THEN
        POST Dr BANK_MAIN net
        POST Dr BANK_INTEREST_EXPENSE charge
        POST Cr PDC_DISCOUNTING_LIABILITY face
     ELSE
        POST Dr BANK_MAIN net
        POST Dr BANK_INTEREST_EXPENSE charge
        POST Cr PDC_CHEQUE_IN_HAND face
  5. CREATE Discounting{status: Discounted, face_amount, discount_charge: charge,
        net_proceeds: net, liability_amount: IF recourse THEN face ELSE 0, ...}
     SET cheque.status := Discounted
     SET cheque.custody_location_id := bank pledge location when recourse
  6. EMIT evt.pdc.cheque.discounted
  7. RETURN discounting, journal

ERRORS:
  - PDC-E-023 not eligible, maturity invalid, bank rejected
  - PDC-E-029 rate missing for a foreign-currency cheque
  - PDC-E-027 period closed

EXAMPLE:
  Face 20,000.00 USD, rate 9.5%, 62 days, actual/360, with recourse.
  Charge 327.22; net 19,672.78; liability 20,000.00.
  Journal: Dr BANK_MAIN 19,672.78 + Dr BANK_INTEREST_EXPENSE 327.22 = Cr
  PDC_DISCOUNTING_LIABILITY 20,000.00.
```

### 5.8 PDC-ALG-008 — Replace a cheque

```text
ALGORITHM PDC-ALG-008 — Replace a cheque

INPUT:
  old_cheque: Cheque
  new_cheque: Cheque
  request: {reason_code, fee_amount, fee_treatment, cash_difference, approval_ref}
OUTPUT:
  replacement: Replacement
  journals: list<JournalEntry>

PRECONDITIONS:
  - old_cheque.status IN (Registered, Held, Bounced)
  - new_cheque.status IN (Registered, Held)
  - new_cheque.cheque_id <> old_cheque.cheque_id
  - approval is valid

POSTCONDITIONS:
  - old_cheque.status = Replaced and old_cheque.replaced_by_cheque_id = new_cheque.cheque_id
  - old_amount = new_amount + cash_difference
  - transferred allocations <= new_cheque.amount
  - old instrument is not in any active deposit batch

STEPS:
  1. IF old_cheque.status NOT IN (Registered, Held, Bounced) THEN RAISE PDC-E-019
  2. IF old_cheque.amount.currency <> new_cheque.amount.currency THEN RAISE PDC-E-019
  3. LET difference := old_cheque.amount.amount - new_cheque.amount.amount
     IF request.cash_difference IS NULL THEN LET request.cash_difference := difference
     IF old_amount <> new_amount + cash_difference THEN RAISE PDC-E-019
  4. IF old_cheque.status = Bounced AND old_cheque.reinstatement_status <> Confirmed
        THEN RAISE PDC-E-018
  5. FOR EACH allocation OF old_cheque WHERE status = Applied:
        LET transfer := MIN(allocation.amount, new_cheque.amount.amount - transferred)
        CREATE ChequeAllocation{cheque_id: new_cheque, amount: transfer, status: Applied}
        SET transferred := transferred + transfer
        IF transfer < allocation.amount THEN
           SET allocation.status := Reversed for the remainder
  6. IF cash_difference.amount > 0 THEN
        POST Dr BANK_MAIN / Cr PDC_DISHONOURED for the cash received
     ELSE IF cash_difference.amount < 0 THEN
        POST Dr PDC_DISHONOURED / Cr BANK_MAIN for the cash paid or added
  7. IF request.fee_amount > 0 AND fee_treatment = RECOVERABLE THEN
        POST Dr PDC_DISHONOURED / Cr fee income for the fee
     ELSE IF fee_treatment = BORNE THEN POST Dr BANK_CHARGES / Cr BANK_MAIN
  8. CREATE Replacement{...}; SET old_cheque.status := Replaced
     SET old_cheque.replaced_by_cheque_id := new_cheque.cheque_id
     SET new_cheque.replacement_of_cheque_id := old_cheque.cheque_id
  9. EMIT evt.pdc.cheque.replaced
 10. RETURN replacement, journals

ERRORS:
  - PDC-E-018 reinstatement not confirmed
  - PDC-E-019 status, currency, or amount mismatch
  - PDC-E-027 period closed

EXAMPLE:
  Old 10,000.00 USD, new 9,500.00 USD, cash 500.00 USD, fee 100.00 USD recoverable.
  Conservation: 10,000.00 = 9,500.00 + 500.00. Cash posting Dr BANK_MAIN 500.00 /
  Cr PDC_DISHONOURED 500.00; fee posting Dr PDC_DISHONOURED 100.00 / Cr fee income 100.00;
  the new cheque carries the 9,500.00 allocation.
```

### 5.9 PDC-ALG-009 — Compute party exposure and blacklist status

```text
ALGORITHM PDC-ALG-009 — Compute party exposure and blacklist status

INPUT:
  party_id: uuid
  legal_entity_id: uuid
  direction: enum(RECEIVED | ISSUED)
  as_of_date: date
  policy: PDCConfiguration
OUTPUT:
  exposure: money
  blacklist_status: enum(Clear | Watch | Blocked)

PRECONDITIONS:
  - the party profile exists or can be created
  - rates are available for every non-functional currency

POSTCONDITIONS:
  - exposure is expressed in the legal entity's functional currency
  - a discounted cheque is counted once
  - a cleared, cancelled, replaced, or returned cheque is excluded

STEPS:
  1. LET cheques := all cheques for (party_id, legal_entity_id, direction)
        WHERE status IN (Held, Deposited, Endorsed, Discounted)
  2. LET exposure := 0
     FOR EACH cheque IN cheques:
        IF cheque.status = Discounted AND cheque.discounting.recourse = WITHOUT_RECOURSE
           THEN CONTINUE
        LET rate := RATE(cheque.amount.currency, functional_currency, as_of_date)
        IF rate IS NULL THEN RAISE PDC-E-029
        LET functional := ROUND_HALF_UP(cheque.amount.amount * rate, MINOR_UNITS(functional))
        LET exposure := exposure + functional
  3. LET profile := PARTY_PROFILE(party_id, legal_entity_id, direction)
     SET profile.current_exposure := amount(exposure, functional_currency)
  4. IF profile.blacklist_status = Blocked THEN RETURN exposure, Blocked
     IF profile.bounce_count_12m >= policy.blacklist_threshold THEN
        SET profile.blacklist_status := Blocked
     ELSE IF profile.bounce_count_12m >= policy.watch_threshold THEN
        SET profile.blacklist_status := Watch
     ELSE SET profile.blacklist_status := Clear
  5. RETURN exposure, profile.blacklist_status

ERRORS:
  - PDC-E-029 missing rate

EXAMPLE:
  Held 10,000.00 USD and 5,000.00 EUR at 1.0850; exposure 15,425.00 USD. The party has
  two bounces in twelve months; the watch threshold is one and the block threshold is
  three, so the status is Watch.
```

### 5.10 PDC-ALG-010 — Reconcile the register and clearing accounts

```text
ALGORITHM PDC-ALG-010 — Reconcile the register and clearing accounts

INPUT:
  legal_entity_id: uuid
  bank_account_id: uuid
  period_end: date
  register_extract: list<Cheque>
  clearing_balance: money
  bank_statement_total: money or NULL
  policy: PDCConfiguration
OUTPUT:
  reconciliation: PDCReconciliation
  differences: list<{item, amount, explanation}>

PRECONDITIONS:
  - the register extract is frozen at period_end
  - the clearing balance is from the same ledger and period

POSTCONDITIONS:
  - difference = deposited register total - clearing balance
  - every difference is explained by an instrument or an approved adjustment
  - sign-off is blocked when an unexplained difference exists

STEPS:
  1. LET held := SUM(face value of cheques in Held at period_end)
     LET deposited := SUM(face value of cheques recognized and not cleared at period_end)
     LET discounted := SUM(face value of discounted cheques with recourse)
  2. LET expected_clearing := deposited
     LET difference := expected_clearing - clearing_balance.amount
  3. IF ABS(difference) > policy.reconciliation_tolerance THEN
        FOR EACH cheque IN register_extract:
           IF cheque.status IN (Deposited, Bounced) AND NOT FULLY_CLEARED(cheque)
              THEN APPEND {cheque, outstanding} TO differences
        IF SUM(differences.amount) <> difference THEN
           APPEND {item: "unexplained", amount: difference - SUM(differences.amount)}
  4. CREATE PDCReconciliation{register_held_total: held, register_deposited_total: deposited,
        clearing_account_balance: clearing_balance, bank_statement_total, difference, ...}
  5. IF no unexplained difference AND ABS(difference) <= tolerance THEN
        SET status := Reconciled
     ELSE SET status := InProgress
  6. RETURN reconciliation, differences

ERRORS:
  - PDC-E-026 reconciliation break
  - PDC-E-027 period closed

EXAMPLE:
  Held 40,000.00 USD; deposited and not cleared 15,000.00 USD; clearing account 15,000.00
  USD. Difference 0.00; status Reconciled. If the clearing account is 15,500.00 USD, the
  500.00 USD difference is unexplained and sign-off is blocked.
```

### 5.11 PDC-ALG-011 — Perform a custody count

```text
ALGORITHM PDC-ALG-011 — Perform a custody count

INPUT:
  location_id: string(40)
  count_date: date
  counted_items: list<{cheque_id, amount}>
  counted_by: uuid
  witnessed_by: uuid or NULL
  policy: PDCConfiguration
OUTPUT:
  count: ChequeCount
  differences: list<{cheque_id, variance}>

PRECONDITIONS:
  - the location is active
  - the register extract is frozen before counting starts

POSTCONDITIONS:
  - variance_count = counted_count - expected_count
  - variance_amount = counted_amount - expected_amount
  - a variance above the threshold has an independent witness and an approved adjustment

STEPS:
  1. LET expected := cheques in location_id with status IN (Held, Registered)
  2. LET expected_count := COUNT(expected)
     LET expected_amount := SUM(expected.amount)
  3. LET counted_count := COUNT(counted_items)
     LET counted_amount := SUM(counted_items.amount)
  4. LET variance_count := counted_count - expected_count
     LET variance_amount := counted_amount - expected_amount
  5. LET missing := expected not in counted_items
     LET surplus := counted_items not in expected
     FOR EACH item IN missing UNION surplus:
        APPEND {cheque_id, variance} TO differences
  6. IF ABS(variance_amount) > policy.count_variance_threshold THEN
        IF witnessed_by IS NULL THEN RAISE PDC-E-025
        REQUEST_APPROVAL(adjustment)
  7. CREATE ChequeCount{status: IF variance = 0 THEN Balanced ELSE Variance, ...}
     FOR EACH missing item: CREATE CustodyMovement{type: COUNT} with the variance note
  8. RETURN count, differences

ERRORS:
  - PDC-E-025 variance without witness or approval
  - PDC-E-012 location or custody inconsistency

EXAMPLE:
  Expected 14 cheques, 82,500.00 USD; counted 13 cheques, 77,500.00 USD. Variance −1
  cheque, −5,000.00 USD, −6.06%. The missing cheque is listed; the count requires an
  independent witness and an approved adjustment.
```

### 5.12 PDC-ALG-012 — Plan issued cheque funding

```text
ALGORITHM PDC-ALG-012 — Plan issued cheque funding

INPUT:
  bank_account_id: uuid
  currency: string(3)
  horizon_days: integer
  available_balance: money
  confirmed_inflows: list<money with value_date>
  issued_cheques: list<Cheque>
OUTPUT:
  funding_gap: money
  due_items: list<{cheque_id, maturity_date, amount}>
  unresolved: list<Cheque>
  alert: bool

PRECONDITIONS:
  - the bank account is active
  - every amount is in the account currency

POSTCONDITIONS:
  - funding_gap = available + confirmed inflows - issued due
  - cancelled, cleared, replaced, and returned cheques are excluded
  - a cheque without a maturity date is listed separately and excluded from the gap

STEPS:
  1. LET horizon_end := TODAY + horizon_days
  2. LET due := issued cheques WHERE status IN (Registered, Held)
        AND maturity_date <= horizon_end
     LET due_total := SUM(due.amount)
     LET unresolved := issued cheques WHERE maturity_date IS NULL
  3. LET inflow_total := SUM(confirmed_inflows WHERE value_date <= horizon_end)
  4. LET gap := available_balance + inflow_total - due_total
  5. SET alert := gap.amount < 0
  6. RETURN gap, due, alert, unresolved

ERRORS:
  - PDC-E-028 missing balance or approval data

EXAMPLE:
  Available 100,000.00 USD, confirmed inflows 20,000.00 USD, issued cheques due
  130,000.00 USD. Gap −10,000.00 USD; alert true. With issued cheques of 90,000.00 USD,
  gap +30,000.00 USD; alert false.
```

## 6. End-to-End Processes

### 6.1 PDC-PROC-001 — Received cheque from receipt to clearance

- **Purpose:** Take a customer cheque into controlled custody and settle the receivable at the
  configured recognition point without treating the cheque as bank cash before it clears.
- **Actors:** Cheque Registration Clerk, Cheque Custodian, Treasury Cashier, ACR Specialist, Bank.
- **Trigger:** A customer delivers a cheque dated in the future or on the current date.
- **Steps:**
  1. The clerk captures the instrument and validates the date, duplicate, party, bank, limits,
     jurisdiction, and application intent (PDC-FR-001, PDC-FR-003 to PDC-FR-007).
  2. The custodian accepts the instrument into a named location and records the movement
     (PDC-FR-008, PDC-FR-009).
  3. The module snapshots the recognition point and schedules maturity and deposit dates
     (PDC-FR-013, PDC-FR-014, PDC-FR-019).
  4. The ACR Specialist records the open items and application instruction; the application is held
     until the recognition point (PDC-FR-017, PDC-FR-020).
  5. On the deposit date the cashier builds and submits a deposit batch, and the cheques move to
     `Deposited` (PDC-FR-021, PDC-FR-022).
  6. The bank clears the cheque; the cashier records the clearing outcome and the module posts the
     bank and, where applicable, FX entries (PDC-FR-023, PDC-FR-049).
  7. The cheque becomes `Cleared`; ACR settles the open items; the register and clearing accounts
     reconcile (PDC-FR-047).
- **Accounting:** ACR posts the party reclass to `PDC_CHEQUE_IN_HAND` or `PDC_RECEIVED_CLEARING` at
  the recognition point; PDC posts the clearing-to-bank movement and any FX difference.
- **Exceptions:** Duplicate, blocked party, invalid date, missing jurisdiction rule, early or stale
  presentation, bank return, and partial clearing. Each exception leaves the cheque in its prior
  state or moves it to `Bounced` with a named reason.
- **Outputs:** A cleared cheque, settled open items, a balanced clearing journal, and an audit trail.

### 6.2 PDC-PROC-002 — Issued cheque from request to clearing

- **Purpose:** Issue a post-dated cheque against an approved payable, keep the payable visible until
  the cheque clears, and fund the bank account on time.
- **Actors:** ACP Specialist, Finance Approver, Cheque Custodian, Treasury Cashier, Bank.
- **Trigger:** An approved payment with method `PDC`.
- **Steps:**
  1. ACP requests issuance with the supplier, amount, cheque date, maturity, bank account, and
     payment reference (PDC-FR-002).
  2. The module validates stock, signatory, party eligibility, limits, and jurisdiction, consumes the
     next cheque number, and records the instrument (PDC-FR-002, PDC-FR-012).
  3. ACP reclassifies the payable to the issued-cheque clearing liability at the configured
     recognition point (PDC-FR-019).
  4. The custodian records delivery or holding; the cheque is `Held` (PDC-FR-009).
  5. The funding forecast monitors the bank balance against cheques due (PDC-FR-042).
  6. The bank presents the cheque; the cashier records clearing or dishonour (PDC-FR-043).
  7. On clearing, PDC debits the issued-cheque clearing liability and credits the bank; on dishonour,
     ACP reinstates the payable (PDC-FR-043, PDC-FR-027).
- **Accounting:** ACP posts `Dr AP_TRADE / Cr PDC_ISSUED_CLEARING`; PDC posts `Dr
  PDC_ISSUED_CLEARING / Cr BANK_MAIN` on clearing. A bounce or stop reverses the ACP reclass.
- **Exceptions:** Stock exhaustion, invalid signatory, stop payment, insufficient funds, partial
  payment, and cheque replacement.
- **Outputs:** A paid or reinstated payable, a controlled stock record, and a funding record.

### 6.3 PDC-PROC-003 — Bounce, reinstatement, and collection

- **Purpose:** Restore the receivable or payable after dishonour, recover the amount and costs, and
  decide whether to re-present, replace, return, or escalate.
- **Actors:** Treasury Cashier, Collections Analyst, ACR Specialist, ACP Specialist, Credit Controller,
  Finance Approver.
- **Trigger:** Bank dishonour advice.
- **Steps:**
  1. The cashier records the bounce with the reason, date, bank reference, and charge (PDC-FR-026).
  2. The module reverses the application and instructs ACR or ACP to reinstate the open items
     (PDC-FR-027).
  3. The module records the bank charge and administration fee, classifying each as recoverable or
     borne (PDC-FR-028).
  4. The collections analyst issues the notice within the configured deadline and refers the case to
     dunning or collection (PDC-FR-029).
  5. The credit controller updates the party profile and decides on re-presentation, replacement,
     return, or escalation (PDC-FR-030, PDC-FR-015, PDC-FR-031, PDC-FR-033).
  6. The module preserves the original clearing, bounce, notice, and reinstatement evidence.
- **Accounting:** PDC posts the dishonour and charge entries; ACR or ACP reverses the settlement and
  reinstates the open item. A replacement transfers the application; a return closes the instrument.
- **Exceptions:** Duplicate bounce, missing reinstatement, failed notice, partial clearing, and
  recourse on a discounted or endorsed cheque.
- **Outputs:** A reinstated open item, a recoverable balance, a notice record, and a collection or
  replacement decision.

### 6.4 PDC-PROC-004 — Replacement

- **Purpose:** Substitute a cheque without losing the original obligation, application, or audit
  trail.
- **Actors:** Cheque Registration Clerk, Finance Approver, ACR Specialist, ACP Specialist.
- **Trigger:** Bounce, lost instrument, stale cheque, amount change, date change, or party request.
- **Steps:**
  1. The clerk registers the new cheque and links it to the original (PDC-FR-031).
  2. The module validates status, currency, amount conservation, and approval (PDC-BR-030,
     PDC-BR-031).
  3. The module transfers the application up to the new amount, records any cash difference, and
     records the fee (PDC-ALG-008).
  4. The old cheque becomes `Replaced`; the new cheque becomes `Registered` or `Held`.
  5. The custody, schedule, and party exposure are updated.
- **Accounting:** The instrument posting is reclassified to the new cheque; a cash difference is
  posted to the bank and the dishonour or party balance; a recoverable fee is recorded separately.
- **Exceptions:** New amount above the old amount without a cash difference, unconfirmed bounce
  reinstatement, and a replacement against a cleared cheque.
- **Outputs:** A linked replacement, a transferred application, and a complete audit trail.

### 6.5 PDC-PROC-005 — Endorsement

- **Purpose:** Use a received cheque to settle a payable without depositing it, while keeping the
  recourse obligation visible.
- **Actors:** Finance Approver, Treasury Cashier, ACP Specialist, Endorsee.
- **Trigger:** A decision to pay a supplier or third party with a received cheque.
- **Steps:**
  1. The cashier selects a `Held` received cheque and a valid endorsee (PDC-FR-036).
  2. The module validates the full amount, approval, recourse terms, and chain (PDC-BR-035,
     PDC-BR-036).
  3. The instrument is released from custody and the endorsement is recorded (PDC-FR-036).
  4. PDC posts the endorsement clearing entry; ACP settles the payable against the same clearing
     account (PDC-FR-036).
  5. The endorsee presents the cheque; PDC records collection or dishonour and raises recourse when
     applicable (PDC-FR-037).
- **Accounting:** PDC debits endorsement clearing and credits cheque-in-hand; ACP debits the payable
  and credits endorsement clearing. On dishonour, PDC raises the party claim and ACP reinstates the
  payable.
- **Exceptions:** Partial endorsement, invalid endorsee, pledged cheque, and dishonour without
  recourse.
- **Outputs:** A settled payable, an endorsement chain, and a recourse record.

### 6.6 PDC-PROC-006 — Discounting and pledging

- **Purpose:** Obtain early funds against a cheque or use it as security while keeping the liability
  and recourse position correct.
- **Actors:** Treasury Cashier, Finance Approver, Bank.
- **Trigger:** A treasury funding need or a financing arrangement.
- **Steps:**
  1. The cashier obtains a bank offer with rate, basis, recourse, and maturity (PDC-FR-038).
  2. The module calculates charge, net proceeds, and liability (PDC-CALC-006).
  3. The approver approves the discount or pledge (PDC-FR-038, PDC-FR-041).
  4. PDC posts the proceeds and liability or the pledge memo, and marks the cheque `Discounted` or
     pledged (PDC-ALG-007).
  5. At maturity the bank collects or calls recourse; PDC settles the liability and records the party
     claim (PDC-FR-039, PDC-FR-040).
- **Accounting:** With recourse, PDC debits bank and interest expense and credits the discounting
  liability; without recourse, it credits the cheque-in-hand asset. A pledge has no financial journal
  until the obligation is enforced.
- **Exceptions:** Maturity before discount date, bank rejection, non-recourse dishonour, and pledge
  release conflict.
- **Outputs:** Net proceeds, a liability or derecognition, a pledge record, and a maturity settlement.

### 6.7 PDC-PROC-007 — Period-end PDC close

- **Purpose:** Produce a complete, reconciled, and certified PDC subledger for the period.
- **Actors:** PDC Administrator, Treasury Cashier, Finance Approver, Internal Auditor.
- **Trigger:** Scheduled period close.
- **Steps:**
  1. Cut off cheque registration and deposit submission at the announced deadline.
  2. Confirm every cheque event with an accounting consequence is posted or explicitly deferred
     (PDC-FR-048).
  3. Reconcile the register to the clearing and discounting accounts and explain every difference
     (PDC-FR-047).
  4. Complete the custody count and clear any variance (PDC-FR-010).
  5. Review overdue, stale, bounced, and high-exposure items (PDC-FR-016, PDC-FR-045).
  6. Certify the posted event count and control balances to GNL (PDC-FR-048).
  7. Record the close result, reviewer, differences, and evidence.
- **Accounting:** Clearing and discounting balances are certified; unposted events block
  certification; adjustments are posted only in an authorized period.
- **Exceptions:** Reconciliation break, unposted event, count variance, and closed-period posting.
- **Outputs:** A signed reconciliation, a certification, and a close evidence pack.

### 6.8 PDC-PROC-008 — Custody count and custody reconciliation

- **Purpose:** Prove that the instruments physically or digitally held match the register.
- **Actors:** Cheque Custodian, Internal Auditor, Finance Approver.
- **Trigger:** Scheduled count, surprise count, custodian change, or period end.
- **Steps:**
  1. Freeze the register extract for the location.
  2. Count the instruments and record the count by cheque identifier and amount (PDC-FR-010).
  3. Compare expected and counted totals and list missing or surplus instruments (PDC-ALG-011).
  4. Obtain an independent witness and an approved adjustment when the variance exceeds the
     threshold.
  5. Record the count result and any custody movements.
- **Accounting:** No journal for a balanced count; a variance adjustment is posted only with approval
  and evidence.
- **Exceptions:** Missing instrument, surplus instrument, unreadable identifier, and dual-control
  breach.
- **Outputs:** A signed count, a variance list, and an adjustment or investigation record.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: GNL; its contract is defined in §7.2 and §7.3. Optional peers: ACR, ACP,
CSB, and MCR; their contracts are defined in §7.2 and §7.3 and their degraded modes are defined in
§7.7. Every external entity used here has a local view in §2.2, every interface has a local contract
with a stub, and every optional peer has a defined behavior when it is absent.

#### 7.1.1 Data ownership

| Data | Owner | PDC rights |
|---|---|---|
| Cheque instrument, register number, status, lifecycle history | PDC | Create, read, update through events, never delete |
| Cheque book and issued stock | PDC | Create, read, consume numbers, block |
| Custody location, custodian, movement log, count | PDC | Create, read, update location, sign off counts |
| Deposit batch, batch line, clearing event, bounce event | PDC | Create, read, close |
| Replacement, endorsement, discounting, pledge, stop payment, cancellation | PDC | Create, read, approve, close |
| Cheque allocation (instrument side) and unapplied amount | PDC | Create, read, reverse |
| Party cheque profile, cheque exposure, blacklist | PDC | Create, read, update status and limits |
| Maturity schedule and deposit reminders | PDC | Create, read, update |
| PDC reconciliation and period certification | PDC | Create, read, sign off |
| Local open item used when ACR or ACP is absent | PDC | Create, read, settle, close |
| Jurisdiction rule and PDC configuration | PDC | Create, read, activate, supersede |
| Legal entity, ledger, chart of accounts, periods | GNL | Read and snapshot only |
| Customer invoice, credit note, receipt, customer open item | ACR | Read view; send application or reversal instruction only |
| Supplier invoice, credit note, payment, supplier open item | ACP | Read view; send application, reinstatement, or issuance instruction only |
| Customer and supplier credit limits, dunning case, collection case | ACR / ACP | Read view only; never write |
| Bank account, bank statement, bank reconciliation | CSB | Read view; request deposit or clearing; never write the statement |
| Currency, rate, rate type, revaluation | MCR | Read and snapshot only |
| Party master, bank master, payment terms, approval policy, document sequence | External masters | Read and snapshot only |
| Journal, account balance, period status | GNL | Submit journal or inquiry; read acceptance and status |

PDC never writes another owner's record. A cross-boundary change is a request defined in §7.2 or
§7.3, or a consumed event defined in §7.5.

#### 7.1.2 Boundary with GNL

GNL owns accounts, periods, journals, and balances. PDC owns the accounting consequence of cheque
events and emits one journal per business event per ledger, identified by `source_event_id`. PDC
chooses the posting date and the account purposes; GNL accepts or rejects. A rejected journal leaves
the cheque event unposted and correctable; PDC never reports the event as posted until GNL accepts it.
PDC does not calculate cost allocations, depreciation, payroll, tax, or revaluation, and does not post
another module's control movement.

#### 7.1.3 Boundary with Accounts Receivable

ACR owns the customer invoice, the customer open item, the credit decision, and the application of
value to invoices. PDC owns the instrument, its custody, and its lifecycle. The posting split is:

- ACR posts the party reclass from `AR_TRADE` to the PDC clearing account at the recognition point
  configured for the cheque: `PDC_CHEQUE_IN_HAND` at receipt, `PDC_RECEIVED_CLEARING` at deposit, or
  `PDC_RECEIVED_CLEARING` at clearance immediately before PDC's bank leg.
- PDC posts the clearing-to-bank movement at clearance, the dishonour movement on bounce, and any
  realized exchange difference.
- ACR's `AT_RECEIPT` basis operates jointly with PDC: ACR posts the party reclass to
  `PDC_CHEQUE_IN_HAND` at registration and no entry at clearance, while PDC posts the deposit,
  clearing, and bank legs. ACR uses its own `AR_CHEQUES_IN_COLLECTION` tracking only when PDC is
  absent, so that ACR and PDC never post the same cheque-clearing balance.
- On bounce, ACR reverses its reclass and reinstates the invoice; PDC posts the dishonour and charge
  entries. A bank charge is never posted twice: PDC posts the charge, ACR records the recoverable
  amount as a party balance when the charge is recoverable.

#### 7.1.4 Boundary with Accounts Payable

ACP owns the supplier invoice, the supplier open item, the payment approval, and the decision to
settle by cheque. ACP posts `Dr AP_TRADE / Cr PDC_ISSUED_CLEARING` when an issued cheque is registered
under the default issued recognition point. PDC posts `Dr PDC_ISSUED_CLEARING / Cr BANK_MAIN` when
the cheque clears. On bounce, stop payment, cancellation, or return before clearing, ACP reverses its
reclass and reinstates the payable; PDC records the event and any charge. PDC never chooses the
cheque number for an ACP payment without consuming controlled stock, and never approves a payment.

#### 7.1.5 Boundary with Cash and Bank

CSB owns the bank account, the bank statement, the statement lines, and bank reconciliation. PDC
requests a deposit or clearing instruction and records the bank's outcome. PDC posts the bank leg of
the cheque transaction because it owns the cheque event; CSB does not re-post that event. CSB posts
bank charges, interest, and reconciliation adjustments on its own account. When CSB is absent, the
Treasury Cashier records the bank confirmation manually with a reference and a date; the manual
confirmation is evidence, not a substitute for the bank statement.

#### 7.1.6 Boundary with MultiCurrency

MCR owns currency master data, rate types, published rates, revaluation, and translation. PDC reads
the rate effective on the registration or posting date, snapshots it on the cheque and the event, and
recognizes realized differences on clearing, bounce, discounting settlement, and cancellation. PDC
does not post unrealized revaluation; it provides the cheque exposure extract to MCR through
EXT-PDC-MCR-02. When MCR is absent, PDC accepts only the functional currency unless an approved manual
rate is recorded.

#### 7.1.7 Boundary with party and bank master data

Party and bank records are owned by the business partner and bank master data owners. PDC reads the
minimum fields in §2.2, snapshots the party name, role, bank name, and drawer account on the cheque,
and never changes the master record. When a master view is unavailable, the manual-verification
configuration allows a documented substitute, marked `MANUAL_VERIFIED`, with a review task.

#### 7.1.8 Posting responsibility matrix

This matrix is normative for every configuration. "PDC-led" means the local open-item mode of §7.7
where PDC posts the party control to its own local receivable or payable. "Peer-led" means ACR or ACP
is present and posts the party reclass.

| Business event | PDC posts | ACR or ACP posts | Notes |
|---|---|---|---|
| Received registration, `AT_RECEIPT` | Nothing at registration; memo register | ACR: Dr `PDC_CHEQUE_IN_HAND` / Cr `AR_TRADE` | PDC-led: Dr `PDC_CHEQUE_IN_HAND` / Cr `PDC_LOCAL_RECEIVABLE`. |
| Received registration, `AT_DEPOSIT` or `AT_CLEARANCE` | Nothing; contingent register disclosure | Nothing at registration | The cheque is a contingent asset until recognition. |
| Received deposit, `AT_RECEIPT` | Dr `PDC_RECEIVED_CLEARING` / Cr `PDC_CHEQUE_IN_HAND` | Nothing | Custody moves from in-hand to clearing. |
| Received deposit, `AT_DEPOSIT` | Nothing | ACR: Dr `PDC_RECEIVED_CLEARING` / Cr `AR_TRADE` | PDC-led: PDC posts the same with `PDC_LOCAL_RECEIVABLE`. |
| Received clearance, any policy | Dr `BANK_MAIN` / Cr `PDC_RECEIVED_CLEARING`; FX line if needed | ACR: Dr `PDC_RECEIVED_CLEARING` / Cr `AR_TRADE` for the cleared amount only under `AT_CLEARANCE` | Under `AT_CLEARANCE` both post on the same date for the cleared amount and the clearing account nets to zero. |
| Received bounce before clearance | Under `AT_RECEIPT`: Dr `PDC_CHEQUE_IN_HAND` / Cr `PDC_RECEIVED_CLEARING`; charge as applicable. Under `AT_DEPOSIT`/`AT_CLEARANCE`: no PDC instrument journal. | ACR reverses its registration against `PDC_CHEQUE_IN_HAND` under `AT_RECEIPT`, or against `PDC_RECEIVED_CLEARING` under `AT_DEPOSIT`; under `AT_CLEARANCE` ACR posts nothing before clearance. | The instrument returns to custody or to the party. |
| Received bounce after clearance | Dr `PDC_DISHONOURED` / Cr `BANK_MAIN`; charge line | ACR: Dr `AR_TRADE` / Cr `PDC_DISHONOURED` | PDC-led: Dr `PDC_LOCAL_RECEIVABLE` / Cr `PDC_DISHONOURED`. |
| Issued registration | Nothing unless an ACP request is absent | ACP: Dr `AP_TRADE` / Cr `PDC_ISSUED_CLEARING` | PDC-led: Dr `PDC_LOCAL_PAYABLE` / Cr `PDC_ISSUED_CLEARING`. |
| Issued clearance | Dr `PDC_ISSUED_CLEARING` / Cr `BANK_MAIN` | Nothing | The issued-cheque liability is extinguished. |
| Issued bounce or stop before clearance | Charge only | ACP: Dr `PDC_ISSUED_CLEARING` / Cr `AP_TRADE` | PDC-led: Dr `PDC_ISSUED_CLEARING` / Cr `PDC_LOCAL_PAYABLE`. |
| Endorsement | Under `AT_RECEIPT`: Dr `PDC_ENDORSEMENT_CLEARING` / Cr `PDC_CHEQUE_IN_HAND`. Under `AT_DEPOSIT`/`AT_CLEARANCE`: no PDC journal. | ACP: Dr `AP_TRADE` / Cr `PDC_ENDORSEMENT_CLEARING`; under `AT_DEPOSIT`/`AT_CLEARANCE`, ACR closes the clearing at collection with Dr `PDC_ENDORSEMENT_CLEARING` / Cr `AR_TRADE`. | The clearing nets to zero at collection or dishonour. |
| Endorsed cheque bounce | Under `AT_RECEIPT`: Dr `PDC_DISHONOURED` / Cr `PDC_ENDORSEMENT_CLEARING`. Under `AT_DEPOSIT`/`AT_CLEARANCE`: no PDC instrument journal. | ACP: Dr `PDC_ENDORSEMENT_CLEARING` / Cr `AP_TRADE`; ACR reinstates the receivable against the same clearing. | The endorsee's recourse reinstates the payable. |
| Discounting with recourse | Dr `BANK_MAIN` + Dr `BANK_INTEREST_EXPENSE` / Cr `PDC_DISCOUNTING_LIABILITY` | Nothing | The cheque remains an asset pledged to the bank. |
| Discounting without recourse | Dr `BANK_MAIN` + Dr `BANK_INTEREST_EXPENSE` / Cr `PDC_CHEQUE_IN_HAND` | Nothing | The instrument is derecognized. |
| Discounting settlement | Dr `PDC_DISCOUNTING_LIABILITY` / Cr `PDC_CHEQUE_IN_HAND` | Nothing | Bank collects the cheque at maturity. |
| Discounting recourse | Dr `PDC_DISCOUNTING_LIABILITY` / Cr `BANK_MAIN`; Dr `PDC_DISHONOURED` / Cr `PDC_CHEQUE_IN_HAND` | ACR: Dr `AR_TRADE` / Cr `PDC_DISHONOURED` | The bank is repaid and the party claim is raised. |
| Replacement | Reclass or memo between old and new; cash difference and fee as applicable | ACR/ACP transfer the application | No net gain or loss on the instrument itself. |
| Cancellation | Reverse the recognized instrument balance | ACR/ACP reverse the reclass | Custody is released. |
| Pledge | No financial journal | Nothing | A memo pledge and release record. |

#### 7.1.9 Shared conventions restated locally

- **Money:** `{"amount": "<decimal string>", "currency": "<ISO 4217>"}`; amounts are never binary
  floating point; the currency scale is the ISO 4217 minor-unit scale unless the currency
  configuration states otherwise *(shared definition, locally restated)*.
- **Dates:** `document_date` is the business date; `posting_date` selects the period; `due_date` is
  the payment date. Calendar dates are `YYYY-MM-DD`; timestamps are ISO 8601 with offset *(shared
  definition, locally restated)*.
- **Rates:** A rate is quoted as 1 unit of `from_currency` = `rate` units of `to_currency`, with rate
  type and effective date. PDC uses `SPOT` unless a policy names `HISTORICAL` or `CONTRACT` *(shared
  definition, locally restated)*.
- **Statuses:** PDC uses the canonical cheque statuses `Registered`, `Held`, `Endorsed`, `Deposited`,
  `Cleared`, `Bounced`, `Replaced`, `Discounted`, `Cancelled`, and `Returned`. Batch and discounting
  statuses are local to this specification and are listed in §2.4 *(shared definition, locally
  restated)*.
- **Account purposes:** `PDC_RECEIVED_CLEARING`, `PDC_ISSUED_CLEARING`, `PDC_DISHONOURED`,
  `PDC_DISCOUNTING_LIABILITY`, and `PDC_CHEQUE_IN_HAND` are the canonical PDC purposes. PDC also uses
  `BANK_MAIN`, `BANK_CHARGES`, `BANK_INTEREST_EXPENSE`, `FX_GAIN_REALIZED`, `FX_LOSS_REALIZED`, and
  `ROUNDING`. `PDC_ENDORSEMENT_CLEARING`, `PDC_LOCAL_RECEIVABLE`, and `PDC_LOCAL_PAYABLE` are
  PDC-local extensions defined in §7.6.2 *(shared definition, locally restated with local
  extensions)*.
- **Events:** Published events use `evt.pdc.<object>.<action>` and are listed in §7.4; consumed events
  use the producing module's canonical name and are listed in §7.5 *(shared definition, locally
  restated)*.

### 7.2 Required Inbound Interfaces

The first contract is required. Sections 7.2.2 and 7.2.3 describe optional inbound registration
services that PDC provides when ACR or ACP is present.

#### 7.2.1 EXT-PDC-GNL-02 — Validate period and account (v1.0.0)

- **Direction:** Inbound request/response (PDC → GNL; GNL returns the validation result).
- **Dependency:** Required. GNL is the required peer; without this contract PDC cannot know whether a
  posting date is acceptable.
- **Owner:** GNL module.
- **Purpose:** Confirm that a proposed posting date falls in an open or adjustment-permitted period
  and that the ledger and account purposes are available before PDC sends a journal.
- **Trigger:** Before every journal request and before a period-end certification.
- **Request:** `{"ledger_id": "uuid", "posting_date": "2026-12-31", "entry_type":
  "STANDARD|REVERSAL|ADJUSTMENT", "account_purposes": ["PDC_RECEIVED_CLEARING", "BANK_MAIN"],
  "source_module": "PDC"}`
- **Response:** `{"ledger_id": "uuid", "period_id": "uuid", "period_status":
  "Open|SoftClosed|Closed|PermanentlyClosed", "accepts_entry_type": true, "accepts_source": true,
  "unmapped_purposes": []}`
- **Success result:** A period and purpose validation with an explicit boolean for the entry type and
  source.
- **Business errors (GNL published catalogue):** `GNL-E-009` period or ledger does not accept the
  posting; `GNL-E-002` invalid ledger, account, or entry-type configuration; `GNL-E-005` account purpose
  not mapped. The peer codes are defined in the local mapping in §7.3.1.
- **Idempotency:** Read-only; the same request for the same date returns the same status unless the
  period status changed, in which case the latest status is returned.
- **Timing:** Immediately before the journal request; a validation older than the posting attempt is
  not reused.
- **Standalone stub:** A local period table with open and closed periods and a purpose map; return
  `Open` for any date in the stub's open range and `Closed` outside it; return `unmapped_purposes`
  for purposes absent from the stub map.
- **Data ownership:** GNL owns periods, accounts, and purposes. PDC stores the validation result and
  the period identifier as evidence; it does not change the period.
- **Conformance scenarios:**
  1. Posting date 2026-12-31 in an open December period → `Open`, `accepts_entry_type = true`.
  2. Posting date in a permanently closed period → `Closed`, `accepts_entry_type = false`; PDC does
     not send the journal.
  3. A purpose not mapped in the ledger → `unmapped_purposes = ["PDC_ENDORSEMENT_CLEARING"]`; PDC
     blocks the event and reports PDC-E-027.

#### 7.2.2 EXT-ACR-PDC-01 — Register a received cheque (v1.0.0)

- **Direction:** Inbound request (ACR → PDC), with lifecycle events returning to ACR.
- **Dependency:** Optional. Without it, received cheques are registered manually and the ACR
  application is local.
- **Owner:** PDC owns the instrument, custody, and lifecycle; ACR owns the receivable and the
  application intent.
- **Purpose:** Place a customer cheque into custody and return the cheque identifier and status.
- **Trigger:** A customer delivers a future-dated cheque that ACR accepts.
- **Request:** `{"request_id": "uuid", "customer_id": "uuid", "legal_entity_id": "uuid",
  "cheque_number": "004512", "cheque_date": "2027-01-15", "maturity_date": "2027-01-15",
  "amount": {"amount": "15000.00", "currency": "USD"}, "drawer_name": "Acme Trading FZE",
  "drawee_bank_name": "Emirates NBD", "drawee_bank_id": "uuid", "drawer_account_masked": "****4412",
  "open_item_ids": ["uuid"], "recognition_point": "AT_CLEARANCE", "external_document_refs":
  ["INV-2026-0100"], "jurisdiction_code": "AE"}`
- **Response:** `{"cheque_id": "uuid", "request_id": "uuid", "status": "Registered",
  "custody_reference": "CUST-2026-0451", "registered_at": "2026-12-18T10:12:00+04:00",
  "maturity_date": "2027-01-15", "deposit_due_date": "2027-01-15"}`
- **Success result:** A `Registered` cheque with a custody reference; ACR may now exclude the items
  from dunning until maturity according to its own policy.
- **Business errors:** PDC-E-001 duplicate; PDC-E-002 maturity before cheque date; PDC-E-003 party
  blocked; PDC-E-004 custody capacity unavailable; PDC-E-005 backdated; PDC-E-009 jurisdiction rule
  missing; PDC-E-029 rate missing.
- **Idempotency:** `request_id` is unique; a repeat returns the original `cheque_id` and status and
  does not create a second cheque.
- **Timing:** Registration is synchronous; clearing and bounce are published as events in §7.4.
- **Standalone stub:** Accept any request with a valid date order and a unique cheque number; assign
  a sequential cheque identifier and a custody reference; expose manual "mark cleared" and "mark
  bounced" actions for testing.
- **Data ownership:** PDC owns the cheque and custody; ACR stores the `cheque_id`, status, dates, and
  custody reference. ACR never changes the cheque status.
- **Conformance scenarios:**
  1. Valid request for 15,000.00 USD dated 2027-01-15 → `Registered`, maturity 2027-01-15, custody
     reference returned.
  2. Duplicate cheque number for the same customer and account → PDC-E-001; ACR reports its own error
     and creates no second request.
  3. Maturity date before cheque date → PDC-E-002; no cheque is created.

#### 7.2.3 EXT-ACP-PDC-01 — Request issuance of a post-dated cheque (v1.0.0)

- **Direction:** Inbound request (ACP → PDC), with lifecycle events returning to ACP.
- **Dependency:** Optional. Without it, issued cheques are registered manually and ACP cannot use the
  `PDC` payment method.
- **Owner:** PDC owns the instrument and stock; ACP owns the payment and the payable.
- **Purpose:** Register and issue a cheque for an approved payment, consuming controlled stock.
- **Trigger:** An approved payment with method `PDC`.
- **Request:** `{"pdc_request_id": "uuid", "payment_id": "uuid", "supplier_id": "uuid",
  "legal_entity_id": "uuid", "amount": {"amount": "25000.00", "currency": "USD"},
  "cheque_date": "2027-02-10", "maturity_date": "2027-02-10", "bank_account_id": "uuid",
  "payee_name": "Fabrikam LLC", "reference": "SI-2026-00421", "jurisdiction_code": "AE",
  "issued_recognition_point": "AT_REGISTRATION"}`
- **Response:** `{"pdc_request_id": "uuid", "status": "Registered", "cheque_id": "uuid",
  "cheque_number": "100002", "registered_at": "2027-01-10T09:00:00+04:00",
  "deposit_due_date": "2027-02-10"}`
- **Success result:** A `Registered` issued cheque with a stock number; ACP may post its payable
  reclass.
- **Business errors:** PDC-E-004 stock unavailable; PDC-E-006 bank account invalid; PDC-E-005 cheque
  date invalid; PDC-E-003 supplier not eligible; PDC-E-001 duplicate request; PDC-E-008 exposure
  limit.
- **Idempotency:** `pdc_request_id` is unique; a repeat returns the same cheque and does not consume
  another number.
- **Timing:** Before ACP posts the issued-cheque reclass; registration is synchronous.
- **Standalone stub:** A local cheque register with a stock series; accept requests, return
  deterministic cheque identifiers and sequential numbers, and expose manual clearing and bounce.
- **Data ownership:** PDC owns the cheque and stock; ACP stores the cheque identifier, number, status,
  and dates. ACP never changes the cheque status.
- **Conformance scenarios:**
  1. Approved payment of 25,000.00 USD, stock available → `REGISTERED` with cheque number 100002.
  2. No active stock → PDC-E-004; ACP leaves the payment `Approved`.
  3. Replay of the same `pdc_request_id` → original cheque returned; no second number consumed.

### 7.3 Provided Outbound Interfaces

#### 7.3.1 EXT-PDC-GNL-01 — Post a journal entry to the general ledger (v1.0.0)

- **Direction:** Outbound request (PDC → GNL), with acceptance returned.
- **Dependency:** Required.
- **Owner:** GNL module (accepts and validates journals); PDC owns the source event and amounts.
- **Purpose:** Record the accounting consequence of cheque registration, deposit, clearing, bounce,
  replacement, cancellation, endorsement, discounting, pledging, bank charges, and FX.
- **Trigger:** A cheque event reaches its posting point under PDC §7.6.
- **Request:** `JournalEntry` per §7.6.1, including `ledger_id`, `entry_type`, `posting_date`,
  `source_module = PDC`, `source_document_type`, `source_document_id`, `source_event_id`, and the
  lines with account purposes and functional amounts.
- **Response:** `{"journal_id": "uuid", "status": "Posted", "posted_at":
  "2027-01-18T14:05:00+04:00", "source_event_id": "uuid"}`
- **Success result:** A posted journal with a unique identifier; PDC stores the identifier on the
  cheque event and marks the event posted.
- **Business errors (GNL published catalogue):** `GNL-E-009` period or ledger does not accept the
  posting; `GNL-E-001` unbalanced or incomplete journal; `GNL-E-002` invalid ledger, account, or
  entry-type configuration; `GNL-E-004` duplicate `source_event_id` with different content; `GNL-E-005`
  account purpose not mapped; `GNL-E-008` required dimension missing. The peer codes are defined in the
  local mapping below.

| GNL error | Meaning PDC relies on | PDC handling |
|---|---|---|
| GNL-E-001 | Journal unbalanced or incomplete | Correct the lines; no status change. |
| GNL-E-002 | Invalid ledger, account, or entry-type configuration | Route to the controller; do not retry unchanged. |
| GNL-E-004 | Same source event replayed with different content | Investigate the conflicting payload; never create a second event. |
| GNL-E-005 | Account purpose not mapped | Correct the mapping; block the cheque event. |
| GNL-E-008 | Required dimension missing or invalid | Supply the dimension; retry with a new event. |
| GNL-E-009 | Period or ledger does not accept the posting | Change the posting date or obtain reopen authority. |
| GNL-E-024 | Control balance differs from the certified subledger total | Investigate the break; do not certify the period. |

- **Idempotency:** `source_event_id` is unique per ledger; a replay returns the original journal and
  posts nothing new.
- **Timing:** Before the cheque event is reported as posted. If GNL rejects, the cheque remains in its
  prior state with the event marked `PostingFailed`, and the actor can correct and retry.
- **Standalone stub:** Accept any balanced journal whose accounts exist in the stub chart and whose
  period is open; store it; return a deterministic `journal_id` derived from `source_event_id`;
  reject duplicates, unbalanced journals, closed periods, and unknown purposes.
- **Data ownership:** GNL stores the journal and owns balances; it may not alter PDC amounts. PDC
  stores the journal identifier as a reference only.
- **Conformance scenarios:**
  1. Balanced clearing journal for 15,000.00 USD with an open period → accepted once; replay returns
     the same journal ID.
  2. Closed period → `GNL-E-009`; the cheque remains `Deposited` and the event is `PostingFailed`.
  3. Unbalanced journal (one line omitted) → `GNL-E-001`; no partial posting and no status change.

#### 7.3.2 EXT-PDC-GNL-03 — Certify PDC control balances (v1.0.0)

- **Direction:** Outbound declaration (PDC → GNL); GNL acknowledges or rejects.
- **Dependency:** Required for period close.
- **Owner:** GNL module (accepts the certification); PDC owns the register and the certification.
- **Purpose:** Declare the posted cheque event count and the closing balances of the PDC control
  purposes so that GNL can reconcile the subledger before closing.
- **Trigger:** PDC completes its period-end reconciliation and count.
- **Request:**
  ```json
  {
    "certification_id": "uuid",
    "source_module": "PDC",
    "ledger_id": "uuid",
    "fiscal_year": 2026,
    "period_number": 12,
    "period_end": "2026-12-31",
    "event_count": 42,
    "control_balances": [
      {"account_purpose": "PDC_RECEIVED_CLEARING", "closing_balance": "15000.00", "currency": "USD"},
      {"account_purpose": "PDC_DISCOUNTING_LIABILITY", "closing_balance": "20000.00", "currency": "USD"}
    ],
    "unposted_events": 0,
    "reconciliation_id": "uuid",
    "certified_by": "uuid",
    "certified_at": "2027-01-02T10:00:00+04:00",
    "replaces_certification_id": null
  }
  ```
- **Response:** `{"certification_id": "uuid", "status": "Accepted|Rejected", "reason": null,
  "accepted_at": "2027-01-02T10:01:00+04:00"}`
- **Success result:** GNL accepts the certification and may close the period.
- **Business errors (GNL published catalogue):** `GNL-E-009` period or ledger does not accept the
  certification; `GNL-E-004` duplicate certification; `GNL-E-024` control balance differs from the
  certified subledger total; `PDC-E-026` unresolved break; `PDC-E-027` unposted event.
- **Idempotency:** `certification_id` is unique; a repeat returns the original result. A replacement
  certification must set `replaces_certification_id` and the prior certification becomes superseded.
- **Timing:** After the PDC reconciliation is signed off and before GNL closes the period.
- **Standalone stub:** Accept any certification with `unposted_events = 0` and balanced control
  balances; return `Accepted`; reject a second certification for the same period unless it replaces
  the first.
- **Data ownership:** GNL owns the period and the control-account balance; PDC stores the
  certification identifier and the acknowledgement.
- **Conformance scenarios:**
  1. Certification with 42 events, zero unposted, clearing 15,000.00, liability 20,000.00 → accepted.
  2. One unposted bounce → `PDC-E-027`; GNL refuses to close the PDC gate.
  3. A corrected certification replacing the prior one → accepted; the prior certification is
     superseded and the evidence chain is retained.

#### 7.3.3 EXT-PDC-ACR-01 — Apply or reverse a customer open item (v1.0.0)

- **Direction:** Outbound request (PDC → ACR), with confirmation returned.
- **Dependency:** Optional. Without it, the application is local and exported.
- **Owner:** ACR module (owns the receivable and the application); PDC owns the cheque instruction.
- **Purpose:** Apply a received cheque to customer open items at the recognition point, or reverse the
  application and reinstate the items on bounce, cancellation, or replacement.
- **Trigger:** Recognition point reached, bounce, cancellation, replacement, or return.
- **Request:** `{"request_id": "uuid", "operation": "APPLY|REVERSE", "cheque_id": "uuid",
  "party_id": "uuid", "legal_entity_id": "uuid", "currency": "USD", "effective_date": "2027-01-15",
  "recognition_point": "AT_RECEIPT|AT_DEPOSIT|AT_CLEARANCE", "allocations": [{"open_item_id": "uuid",
  "document_number": "INV-2026-0100", "amount": {"amount": "9000.00", "currency": "USD"}}],
  "reason": null}`
- **Response:** `{"application_id": "uuid", "request_id": "uuid", "status": "Applied|Reversed|
  Rejected", "applied_total": {"amount": "9000.00", "currency": "USD"},
  "unapplied_total": {"amount": "0.00", "currency": "USD"}, "rejection_reason": null}`
- **Success result:** ACR applies the allocations and returns the applied and unapplied totals; the
  invoice balances reflect the application.
- **Business errors:** `ACR-NO-OPEN-ITEM`, `ACR-CURRENCY-MISMATCH`, `ACR-OVER-ALLOCATION`,
  `ACR-ALREADY-APPLIED`, `ACR-PEER-UNAVAILABLE`.
- **Idempotency:** `request_id` is unique; a repeat returns the original application and does not
  apply twice.
- **Timing:** At the recognition point, or immediately on a reversal. PDC does not mark the cheque
  recognized until ACR confirms.
- **Standalone stub:** A local open-item register with test invoices; accept the same allocations and
  return a deterministic application identifier; reject unknown items and over-allocations.
- **Data ownership:** ACR owns the invoice and open item; PDC stores the application identifier, the
  applied amount, and the confirmation. PDC never updates the invoice balance directly.
- **Conformance scenarios:**
  1. Apply 9,000.00 USD to an open invoice → `Applied`, invoice outstanding reduced by 9,000.00.
  2. Reverse the application on a bounce → `Reversed`, invoice outstanding restored by 9,000.00.
  3. Replay the same `request_id` → original application returned; no second settlement.

#### 7.3.4 EXT-PDC-ACP-01 — Apply, reinstate, or notify supplier items (v1.0.0)

- **Direction:** Outbound request/notification (PDC → ACP), with acknowledgement returned.
- **Dependency:** Optional. Without it, issued cheque settlement and endorsement are local and
  exported.
- **Owner:** ACP module (owns the payable and the payment); PDC owns the instrument.
- **Purpose:** Notify ACP of issued cheque registration, clearing, bounce, cancellation, replacement,
  and endorsement so that ACP can reclassify, settle, or reinstate the payable.
- **Trigger:** Issued cheque registration, clearing, bounce, cancellation, replacement, or endorsement
  of a received cheque to a supplier.
- **Request:** `{"request_id": "uuid", "operation": "ISSUED_REGISTERED|ISSUED_CLEARED|
  ISSUED_BOUNCED|ISSUED_CANCELLED|ENDORSEMENT_APPLIED|ENDORSEMENT_BOUNCED", "cheque_id": "uuid",
  "payment_id": "uuid", "supplier_id": "uuid", "legal_entity_id": "uuid", "currency": "USD",
  "amount": {"amount": "25000.00", "currency": "USD"}, "effective_date": "2027-02-10",
  "allocations": [{"open_item_id": "uuid", "amount": {"amount": "25000.00", "currency": "USD"}}],
  "reason": null}`
- **Response:** `{"notification_id": "uuid", "request_id": "uuid", "status": "Accepted|Rejected",
  "settled_amount": {"amount": "25000.00", "currency": "USD"}, "rejection_reason": null}`
- **Success result:** ACP acknowledges and posts its side; PDC can consider the event communicated.
- **Business errors:** `ACP-PAYMENT-NOT-FOUND`, `ACP-AMOUNT-MISMATCH`, `ACP-PEER-UNAVAILABLE`,
  `ACP-DUPLICATE-NOTIFICATION`.
- **Idempotency:** `request_id` is unique; a repeat returns the original acknowledgement and creates no
  second ACP document.
- **Timing:** Registration notification before ACP posts the reclass; clearing notification before ACP
  marks the payment settled; bounce notification before ACP reinstates.
- **Standalone stub:** A local payable register with test invoices; accept the same operations and
  return deterministic acknowledgements; reject unknown payments and amount mismatches.
- **Data ownership:** ACP owns the payment and payable; PDC stores the acknowledgement and the
  settlement reference. PDC never writes the ACP control account.
- **Conformance scenarios:**
  1. Issued cheque registered for 25,000.00 USD → `Accepted`; ACP posts the reclass.
  2. Issued cheque cleared → `Accepted`; ACP marks the payment settled.
  3. Issued cheque bounced → `Accepted`; ACP reinstates 25,000.00 USD and the payable is open again.

#### 7.3.5 EXT-PDC-CSB-01 — Instruct a cheque deposit or clearing (v1.0.0)

- **Direction:** Outbound instruction (PDC → CSB), with a deposit or clearing reference returned.
- **Dependency:** Optional. Without it, the Treasury Cashier records the bank confirmation manually.
- **Owner:** CSB owns the bank account and the deposit record; PDC owns the cheque register and status.
- **Purpose:** Present a deposit batch or an issued cheque for clearing and receive the bank's outcome.
- **Trigger:** A deposit batch is submitted or an issued cheque is presented.
- **Request:**
  ```json
  {
    "instruction_id": "uuid",
    "source_module": "PDC",
    "direction": "RECEIVED|ISSUED",
    "bank_account_id": "uuid",
    "deposit_date": "2027-02-01",
    "currency": "USD",
    "total_amount": {"amount": "15000.00", "currency": "USD"},
    "items": [
      {"cheque_id": "uuid", "cheque_number": "004512", "party_name": "Acme Trading FZE",
       "amount": {"amount": "5000.00", "currency": "USD"}, "cheque_date": "2027-02-01",
       "maturity_date": "2027-02-01"}
    ],
    "idempotency_key": "PDC:DEP-2027-0001:1"
  }
  ```
- **Response:** `{"instruction_id": "uuid", "deposit_id": "uuid", "status": "Recorded|Rejected",
  "cheque_ids": ["uuid"], "rejection_reason": null}`
- **Success result:** A recorded deposit or clearing instruction with a bank reference; PDC moves the
  cheques to `Deposited`.
- **Business errors:** `CSB-BANK-ACCOUNT-INVALID`, `CSB-BANK-ACCOUNT-CLOSED`, `CSB-CURRENCY-MISMATCH`,
  `CSB-DUPLICATE-INSTRUCTION`, `CSB-CUTOFF-PASSED`.
- **Idempotency:** `instruction_id` plus `idempotency_key`; a replay returns the original deposit and
  does not present the cheques twice.
- **Timing:** Before the bank's cut-off; clearing outcomes are advised when the bank reports them.
- **Standalone stub:** A fixture deposit register that accepts the instruction, records the total and
  items, and exposes manual clearing, partial clearing, and bounce for testing.
- **Data ownership:** CSB snapshots the cheque number, amount, party, and maturity and owns the
  deposit record; PDC remains the owner of the cheque status and the clearing journal.
- **Conformance scenarios:**
  1. Valid batch of 15,000.00 USD → `Recorded`; three cheque IDs returned.
  2. Duplicate instruction → original deposit returned; no duplicate presentation.
  3. Closed bank account → `Rejected`; the batch remains `Draft` and no cheque changes status.

#### 7.3.6 EXT-PDC-MCR-01 — Look up an exchange rate (v1.0.0)

- **Direction:** Outbound request/response (PDC → MCR).
- **Dependency:** Optional. Without it, only the functional currency is accepted or a manual rate is
  used.
- **Owner:** MCR module.
- **Purpose:** Obtain the rate from the cheque currency to the functional currency for a rate type and
  date.
- **Trigger:** Registration, clearing, bounce, discounting settlement, or cancellation of a
  foreign-currency cheque.
- **Request:** `{"from_currency": "EUR", "to_currency": "USD", "rate_type": "SPOT",
  "effective_date": "2027-01-15"}`
- **Response:** `{"rate_id": "uuid", "from_currency": "EUR", "to_currency": "USD",
  "rate_type": "SPOT", "effective_date": "2027-01-15", "rate": "1.095000000000",
  "source": "ECB", "status": "Published"}`
- **Success result:** A published rate with its direction, type, date, and source.
- **Business errors:** `RATE-NOT-FOUND`, `RATE-NOT-PUBLISHED`, `CURRENCY-NOT-SUPPORTED`.
- **Idempotency:** Read-only; the same request returns the same published rate.
- **Timing:** At registration and at each posting; the chosen rate is snapshotted on the cheque or
  event.
- **Standalone stub:** A local rate table with pairs, rate types, dates, and status; support manual
  insertion and approval.
- **Data ownership:** MCR owns the rate record; PDC stores the applied rate, the rate identifier, and
  the source.
- **Conformance scenarios:**
  1. Published EUR→USD SPOT rate for 2027-01-15 → used and recorded with `source = MCR`.
  2. No rate for the date → `RATE-NOT-FOUND`; PDC blocks posting unless an approved manual rate is
     entered.
  3. Rate returned as USD→EUR → PDC inverts to 12 decimals, records the inversion, and applies the
     direct conversion rule.

#### 7.3.7 EXT-PDC-MCR-02 — Provide cheque exposure for revaluation (v1.0.0)

- **Direction:** Outbound response to an MCR request (MCR → PDC, PDC returns the extract).
- **Dependency:** Optional. Without it, MCR does not revalue cheque exposure from PDC.
- **Owner:** PDC provides; MCR consumes.
- **Purpose:** Supply foreign-currency cheques and their carrying amounts for unrealized revaluation.
- **Trigger:** MCR revaluation run at period end.
- **Request:** `{"ledger_id": "uuid", "as_of_date": "2026-12-31", "currency": "EUR"}`
- **Response:** `{"items": [{"cheque_id": "uuid", "party_id": "uuid", "direction": "RECEIVED",
  "currency": "EUR", "face_amount": {"amount": "10000.00", "currency": "EUR"},
  "carrying_functional_amount": {"amount": "10850.00", "currency": "USD"},
  "initial_rate": "1.085000000000", "maturity_date": "2027-01-15", "status": "Held",
  "recourse": null}], "total_carrying": {"amount": "10850.00", "currency": "USD"},
  "as_of": "2026-12-31T18:00:00+04:00"}`
- **Success result:** A frozen exposure extract with the carrying amount and rate for each cheque.
- **Business errors:** `PDC-E-029` rate missing; `LEDGER-NOT-FOUND`.
- **Idempotency:** Read-only snapshot by `as_of_date`; re-running for the same date returns the same
  amounts unless a settlement occurred after the snapshot.
- **Timing:** After the PDC close cut-off and before MCR revaluation.
- **Standalone stub:** PDC exports the same extract to a file; no MCR required.
- **Data ownership:** MCR may store the exposure snapshot; it may not change PDC cheques.
- **Conformance scenarios:**
  1. One held EUR 10,000.00 cheque with carrying 10,850.00 USD → returned once with the same amount.
  2. A cheque cleared before the as-of date → excluded from the extract.
  3. A discounted cheque with recourse → included once with `recourse = WITH_RECOURSE`.

### 7.4 Published Events

All events use the envelope below. `event_id` is the idempotency key; consumers must ignore a
duplicate `event_id` and must tolerate unknown optional fields. Ordering is per the stated key. Payload
field names follow the entity names in §2.1.

```json
{
  "event_id": "uuid",
  "event": "evt.pdc.cheque.registered",
  "version": "1.0.0",
  "occurred_at": "2026-12-20T11:00:00+04:00",
  "producer": "PDC",
  "key": "legal_entity_id + cheque_id",
  "payload": {}
}
```

#### 7.4.1 evt.pdc.cheque.registered

- **Trigger:** A cheque reaches `Registered` after validation.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** ACR, ACP, GNL (view), CSB (view), reporting.
- **Duplicate behavior:** Ignored by `event_id`; a duplicate registration is impossible because the
  cheque identity is unique, but a replay is harmless.
- **Out-of-order behavior:** A consumer that has not seen the registration stores the event and
  applies it after the cheque view arrives; no consumer may create a cheque.

```json
{"cheque_id": "uuid", "document_number": "PDC-2026-000451", "direction": "RECEIVED",
 "legal_entity_id": "uuid", "party_id": "uuid", "cheque_number": "004512",
 "drawee_bank_id": "uuid", "amount": {"amount": "15000.00", "currency": "USD"},
 "cheque_date": "2027-01-15", "maturity_date": "2027-01-15", "deposit_due_date": "2027-01-15",
 "recognition_point": "AT_CLEARANCE", "status": "Registered"}
```

#### 7.4.2 evt.pdc.cheque.held

- **Trigger:** Custody is accepted and the cheque becomes `Held`.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** ACR, ACP, CSB, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a repeated hold does not create a second movement.

```json
{"cheque_id": "uuid", "legal_entity_id": "uuid", "custody_location_id": "VAULT-DXB-01",
 "custodian_id": "uuid", "held_at": "2026-12-20T11:30:00+04:00", "status": "Held"}
```

#### 7.4.3 evt.pdc.cheque.endorsed

- **Trigger:** A received cheque is endorsed and becomes `Endorsed`.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** ACP, ACR, GNL, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a second endorsement of the same cheque is rejected
  by the aggregate.

```json
{"cheque_id": "uuid", "legal_entity_id": "uuid", "endorsee_party_id": "uuid",
 "endorsee_name": "Fabrikam LLC", "amount": {"amount": "8000.00", "currency": "USD"},
 "recourse": "WITH_RECOURSE", "endorsement_date": "2027-01-10", "status": "Endorsed"}
```

#### 7.4.4 evt.pdc.cheque.deposited

- **Trigger:** A cheque is included in a submitted deposit batch and becomes `Deposited`.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** CSB, GNL, ACR, reporting.
- **Duplicate behavior:** Ignored by `event_id`; the batch line identity prevents a duplicate
  presentation.
- **Out-of-order behavior:** A clearing event that arrives before this event is held until the
  deposit is known, or is matched by cheque identifier.

```json
{"cheque_id": "uuid", "legal_entity_id": "uuid", "batch_id": "uuid",
 "bank_account_id": "uuid", "deposit_date": "2027-02-01",
 "amount": {"amount": "5000.00", "currency": "USD"}, "status": "Deposited"}
```

#### 7.4.5 evt.pdc.cheque.cleared

- **Trigger:** The bank pays the cheque in full and the clearing event is recorded.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** ACR, ACP, CSB, GNL, MCR (view), reporting.
- **Duplicate behavior:** Ignored by `event_id`; a duplicate bank advice with the same bank reference
  returns the original clearing event.

```json
{"cheque_id": "uuid", "legal_entity_id": "uuid", "clearing_id": "uuid",
 "clearing_date": "2027-02-03", "value_date": "2027-02-03",
 "cleared_amount": {"amount": "5000.00", "currency": "USD"},
 "bank_reference": "ICCS-2027-0203-004512", "journal_id": "uuid", "status": "Cleared"}
```

#### 7.4.6 evt.pdc.cheque.bounced

- **Trigger:** The bank returns the cheque unpaid, in full or in part.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** ACR, ACP, CSB, GNL, collections, credit, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a second bounce for the same presentation is rejected
  with PDC-E-018.
- **Out-of-order behavior:** A bounce before the deposit event is matched by cheque identifier and
  applied after the deposit is known.

```json
{"cheque_id": "uuid", "legal_entity_id": "uuid", "bounce_id": "uuid",
 "bounce_date": "2027-01-22", "reason_code": "INSUFFICIENT_FUNDS",
 "unpaid_amount": {"amount": "5000.00", "currency": "USD"},
 "bank_charge": {"amount": "150.00", "currency": "USD"},
 "charge_treatment": "RECOVERABLE", "reinstatement_status": "Instructed",
 "status": "Bounced"}
```

#### 7.4.7 evt.pdc.cheque.replaced

- **Trigger:** A replacement is approved and the old cheque becomes `Replaced`.
- **Ordering key:** `legal_entity_id + old_cheque_id`.
- **Consumers:** ACR, ACP, CSB, GNL, reporting.
- **Duplicate behavior:** Ignored by `event_id`; the replacement record is unique per old cheque.

```json
{"old_cheque_id": "uuid", "new_cheque_id": "uuid", "legal_entity_id": "uuid",
 "replacement_id": "uuid", "reason_code": "BOUNCED",
 "cash_difference": {"amount": "500.00", "currency": "USD"},
 "fee_amount": {"amount": "100.00", "currency": "USD"}, "status": "Replaced"}
```

#### 7.4.8 evt.pdc.cheque.cancelled

- **Trigger:** A cheque is cancelled with approval.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** ACR, ACP, GNL, CSB, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a cancelled cheque cannot be cancelled twice.

```json
{"cheque_id": "uuid", "legal_entity_id": "uuid", "cancellation_id": "uuid",
 "reason_code": "PARTY_REQUEST", "cancelled_at": "2027-01-05T09:00:00+04:00",
 "accounting_release_status": "Posted", "status": "Cancelled"}
```

#### 7.4.9 evt.pdc.cheque.discounted

- **Trigger:** A cheque is discounted and the proceeds are recorded.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** GNL, CSB, MCR (view), treasury, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a cheque can be discounted only once.

```json
{"cheque_id": "uuid", "legal_entity_id": "uuid", "discounting_id": "uuid",
 "bank_account_id": "uuid", "face_amount": {"amount": "20000.00", "currency": "USD"},
 "discount_charge": {"amount": "327.22", "currency": "USD"},
 "net_proceeds": {"amount": "19672.78", "currency": "USD"},
 "recourse": "WITH_RECOURSE", "liability_amount": {"amount": "20000.00", "currency": "USD"},
 "status": "Discounted"}
```

#### 7.4.10 evt.pdc.cheque.discounting_settled

- **Trigger:** The bank collects a discounted cheque at maturity and the liability is extinguished.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** GNL, treasury, reporting.
- **Duplicate behavior:** Ignored by `event_id`; the settlement is unique per discounting.

```json
{"cheque_id": "uuid", "discounting_id": "uuid", "legal_entity_id": "uuid",
 "settlement_date": "2027-02-15", "settled_amount": {"amount": "20000.00", "currency": "USD"},
 "bank_reference": "DISC-SET-2027-0044", "status": "Settled"}
```

#### 7.4.11 evt.pdc.cheque.custody_moved

- **Trigger:** A cheque moves between locations or custodians.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** Custody reporting, audit.
- **Duplicate behavior:** Ignored by `event_id`; movement identifiers are unique.

```json
{"cheque_id": "uuid", "legal_entity_id": "uuid", "movement_id": "uuid",
 "movement_type": "TRANSFER", "from_location_id": "VAULT-DXB-01",
 "to_location_id": "VAULT-DXB-02", "moved_at": "2027-01-05T15:00:00+04:00",
 "moved_by": "uuid", "received_by": "uuid"}
```

#### 7.4.12 evt.pdc.cheque.returned

- **Trigger:** A cheque is returned to the party and becomes `Returned`.
- **Ordering key:** `legal_entity_id + cheque_id`.
- **Consumers:** ACR, ACP, GNL, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a returned cheque is terminal.

```json
{"cheque_id": "uuid", "legal_entity_id": "uuid", "return_date": "2027-01-25",
 "received_by_name": "Acme Trading FZE representative", "reason_code": "BOUNCED",
 "status": "Returned"}
```

### 7.5 Consumed Events

PDC consumes the following events. For every consumed event, a duplicate `event_id` is ignored, an
event older than the last applied version for the same key is discarded, and an unknown event type is
ignored with a log entry; none of these changes a cheque status by itself.

| Event | Producer | PDC use | Duplicate and out-of-order behavior |
|---|---|---|---|
| `evt.gnl.period.status_changed` | GNL | Refresh the period cache and block postings to a closed period. | Duplicate ignored; the latest status per `(ledger_id, period_id)` wins. |
| `evt.gnl.journal.posted` | GNL | Confirm that a PDC journal was accepted and store the journal identifier. | Duplicate ignored; a journal for an older `source_event_id` is matched by identifier. |
| `evt.gnl.journal.reversed` | GNL | Mark the linked cheque event as reversed and require a correcting PDC event. | Duplicate ignored; a reversal for an unknown journal is held for reconciliation. |
| `evt.mcr.rate.published` | MCR | Refresh the rate cache used by exposure and FX calculations. | Duplicate ignored; the latest `effective_date` per pair and type wins. |
| `evt.acr.invoice.posted` | ACR | Create or refresh a local open-item snapshot for a customer invoice. | Duplicate ignored; an older invoice version does not overwrite a newer snapshot. |
| `evt.acr.invoice.reversed` | ACR | Mark the local snapshot as closed and prevent new application. | Duplicate ignored; a reversal after settlement is flagged for review. |
| `evt.acr.credit_note.posted` | ACR | Reduce the local open-item snapshot by the credit amount. | Duplicate ignored; a credit larger than the outstanding is clamped and reported. |
| `evt.acp.invoice.posted` | ACP | Create or refresh a local open-item snapshot for a supplier invoice. | Duplicate ignored; an older version does not overwrite a newer snapshot. |
| `evt.acp.invoice.reversed` | ACP | Mark the local snapshot as closed and prevent new application. | Duplicate ignored; a reversal after settlement is flagged for review. |
| `evt.acp.credit_note.posted` | ACP | Reduce the local open-item snapshot by the credit amount. | Duplicate ignored; a credit larger than the outstanding is clamped and reported. |
| `evt.csb.statement.imported` | CSB | Provide statement lines for the clearing-account reconciliation. | Duplicate ignored by statement identifier; a later statement supersedes an earlier one for the same period. |
| `evt.csb.reconciliation.completed` | CSB | Attach the bank reconciliation result to the PDC period evidence. | Duplicate ignored; the latest sign-off per bank account and period wins. |

The local snapshot is a convenience for standalone operation. When ACR or ACP is present, the
authoritative open item is always read through EXT-PDC-ACR-01 or EXT-PDC-ACP-01 before an application is
confirmed.

### 7.6 General Ledger Posting Contract

This section defines the complete contract PDC uses to post to GNL. It also defines the companion
postings that ACR and ACP make so that the combined effect is consistent. Every journal in this section
balances in the functional currency to the minor unit.

#### 7.6.1 Journal schema

```json
{
  "journal_id": "uuid",
  "ledger_id": "uuid",
  "entry_type": "STANDARD",
  "posting_date": "2027-01-18",
  "document_date": "2027-01-18",
  "period_id": "uuid",
  "source_module": "PDC",
  "source_document_type": "CHEQUE_CLEARING",
  "source_document_id": "uuid",
  "source_event_id": "uuid",
  "description": "Clearing of cheque PDC-2027-000451",
  "transaction_currency": "USD",
  "lines": [
    {
      "line_no": 1,
      "account_code": "115100",
      "account_purpose": "BANK_MAIN",
      "debit": "15000.00",
      "credit": "0.00",
      "currency": "USD",
      "transaction_amount": "15000.00",
      "exchange_rate": "1.000000000000",
      "dimensions": {"cost_center": null, "project": null},
      "partner_id": "uuid",
      "tax_code": null,
      "memo": "Cheque 004512 cleared"
    },
    {
      "line_no": 2,
      "account_code": "115200",
      "account_purpose": "PDC_RECEIVED_CLEARING",
      "debit": "0.00",
      "credit": "15000.00",
      "currency": "USD",
      "transaction_amount": "15000.00",
      "exchange_rate": "1.000000000000",
      "dimensions": {"cost_center": null, "project": null},
      "partner_id": "uuid",
      "tax_code": null,
      "memo": "Cheque 004512 cleared"
    }
  ],
  "control_movements": [
    {"account_purpose": "PDC_RECEIVED_CLEARING", "debit": "0.00", "credit": "15000.00"}
  ],
  "reverses_journal_id": null,
  "status": "Posted"
}
```

| Field | Type | Required | Rule |
|---|---|---|---|
| `journal_id` | uuid | Yes | Assigned by GNL on acceptance. |
| `ledger_id` | uuid | Yes | Must be the legal entity's primary ledger for PDC postings. |
| `entry_type` | enum(STANDARD, REVERSAL, ADJUSTMENT) | Yes | PDC uses `STANDARD` for normal events and `REVERSAL` for controlled reversals. |
| `posting_date` | date | Yes | The accounting date selected by PDC; must be in an open period. |
| `document_date` | date | Yes | The business date of the cheque event. |
| `period_id` | uuid | Yes | Must match the posting date's period. |
| `source_module` | string | Yes | Always `PDC`. |
| `source_document_type` | enum | Yes | One of `CHEQUE_REGISTRATION`, `CHEQUE_DEPOSIT`, `CHEQUE_CLEARING`, `CHEQUE_BOUNCE`, `CHEQUE_ENDORSEMENT`, `CHEQUE_DISCOUNT`, `CHEQUE_REPLACEMENT`, `CHEQUE_CANCELLATION`, `CHEQUE_RETURN`, `CHEQUE_FEE`, `CHEQUE_FX`. |
| `source_document_id` | uuid | Yes | The cheque or discounting identifier. |
| `source_event_id` | uuid | Yes | Unique per ledger; the idempotency key. |
| `description` | string(200) | Yes | Business-readable description including the cheque number. |
| `transaction_currency` | string(3) | Yes | The cheque currency. |
| `lines` | array(JournalLine) | Yes | At least two lines; debits equal credits in functional currency. |
| `control_movements` | array(object) | Conditional | Required when the journal moves a PDC control purpose; the movement must equal the sum of the control lines. |
| `reverses_journal_id` | uuid | Conditional | Required when `entry_type = REVERSAL`. |
| `status` | enum(Posted) | Yes | Assigned by GNL; PDC stores the accepted status. |

**Acceptance rules (normative for every PDC journal):**

1. Debits equal credits in the ledger's functional currency to the minor unit.
2. Every line has an `account_purpose` mapped to a postable account in the ledger's chart.
3. `source_event_id` is unique per ledger; a replay returns the original journal and posts nothing new.
4. The posting period is `Open`, or `SoftClosed` with adjustment authority; otherwise the journal is
   rejected.
5. A posted journal is immutable; corrections are reversals or reclassification journals.
6. A reversal mirrors every line, references `reverses_journal_id`, and follows the configured
   reversal-date rule (same period, next open period, or a specified date).
7. Transaction-currency amounts and rates are retained; functional amounts are derived and rounded
   once per line; any residual goes to `ROUNDING` so the journal balances.
8. Dimension requirements are enforced per account; the `partner_id` is mandatory on every party
   control or dishonour line.
9. The declared `control_movements` must equal the subledger movement for the same event.
10. A rejected journal leaves the cheque event unposted, stores the rejection code, and allows a
    corrected retry; no partial posting is retained.

#### 7.6.2 Account purpose mapping

| Purpose | Type | Normal side | Used for | Ledger mapping requirement |
|---|---|---|---|---|
| `PDC_CHEQUE_IN_HAND` | Asset | Debit | Cheques recognized and physically held, including discounted cheques with recourse. | Map per legal entity and currency; canonical PDC purpose. |
| `PDC_RECEIVED_CLEARING` | Asset | Debit | Deposited cheques awaiting clearing; the hand-off account for ACR recognition at deposit or clearance. | Map per bank account where the ledger requires it; canonical PDC purpose. |
| `PDC_ENDORSEMENT_CLEARING` | Asset (clearing) | Debit | Endorsed cheques awaiting the ACP payable settlement; nets to zero with ACP's credit. | PDC-local extension; map once per legal entity. |
| `PDC_DISHONOURED` | Asset | Debit | Returned cheques and recoverable charges due from the party. | Map per legal entity; canonical PDC purpose. |
| `PDC_ISSUED_CLEARING` | Liability | Credit | Issued cheques for which the payable is reclassified and not yet paid. | Map per legal entity; canonical PDC purpose. |
| `PDC_DISCOUNTING_LIABILITY` | Liability | Credit | Recourse financing against discounted cheques. | Map per legal entity; canonical PDC purpose. |
| `PDC_FEE_INCOME` | Income | Credit | Administration fees charged on bounce, replacement, or cancellation. | PDC-local extension. |
| `PDC_LOCAL_RECEIVABLE` | Asset | Debit | Standalone local receivable when ACR is absent. | PDC-local extension; standalone only. |
| `PDC_LOCAL_PAYABLE` | Liability | Credit | Standalone local payable when ACP is absent. | PDC-local extension; standalone only. |
| `BANK_MAIN` | Asset | Debit | The bank account that receives proceeds or pays issued cheques. | CSB purpose; map per bank account. |
| `BANK_CHARGES` | Expense | Debit | Non-recoverable bank charges. | CSB purpose. |
| `BANK_INTEREST_EXPENSE` | Expense | Debit | Discount charge on a discounted cheque. | CSB purpose. |
| `FX_GAIN_REALIZED` | Income | Credit | Realized gain on clearing or dishonour. | GNL purpose. |
| `FX_LOSS_REALIZED` | Expense | Debit | Realized loss on clearing or dishonour. | GNL purpose. |
| `ROUNDING` | Expense or income | Either | Residual to the minor unit. | GNL purpose. |

`PDC_CHEQUE_IN_HAND` appears in the shared purpose catalog but must be mapped in the ledger before the
first `AT_RECEIPT` posting. If it is unmapped, GNL returns `GNL-E-005` and PDC blocks the registration
posting rather than posting to a suspense account.

#### 7.6.3 Posting templates

Each row is one journal. Where an event needs both a PDC journal and a peer journal, the peer row is
identified in the "Posted by" column. "Reversal" states the inverse that must be posted.

| ID | Business event | Debit purpose | Credit purpose | Amount basis | Posted by | Timing | Entry type | Reversal |
|---|---|---|---|---|---|---|---|---|
| PT-01 | Received registration, `AT_RECEIPT` | `PDC_CHEQUE_IN_HAND` | `AR_TRADE` or `PDC_LOCAL_RECEIVABLE` | Cheque face | ACR (peer-led) or PDC (PDC-led) | Registration | STANDARD | Dr party control / Cr in-hand on cancellation or pre-clearance bounce. |
| PT-02 | Received registration, `AT_DEPOSIT` or `AT_CLEARANCE` | — | — | No journal; contingent register disclosure | PDC | Registration | — | No reversal; the disclosure ends at recognition. |
| PT-03 | Received deposit, `AT_RECEIPT` | `PDC_RECEIVED_CLEARING` | `PDC_CHEQUE_IN_HAND` | Cheque face | PDC | Deposit | STANDARD | Dr in-hand / Cr clearing on return to custody. |
| PT-04 | Received deposit, `AT_DEPOSIT` | `PDC_RECEIVED_CLEARING` | `AR_TRADE` or `PDC_LOCAL_RECEIVABLE` | Cheque face | ACR or PDC | Deposit | STANDARD | Dr party control / Cr clearing on pre-clearance bounce. |
| PT-05 | Received clearance, all policies | `BANK_MAIN` | `PDC_RECEIVED_CLEARING` | Cleared amount | PDC | Clearing | STANDARD | Dr clearing / Cr bank on late return or reversal. |
| PT-06 | Received clearance, `AT_CLEARANCE` | `PDC_RECEIVED_CLEARING` | `AR_TRADE` or `PDC_LOCAL_RECEIVABLE` | Cleared amount; equals face only on full clearing | ACR or PDC | Clearance, immediately before PT-05 | STANDARD | Dr party control / Cr clearing on bounce. |
| PT-07A | Pre-clearance bounce, `AT_RECEIPT` instrument reversal | `PDC_CHEQUE_IN_HAND` | `PDC_RECEIVED_CLEARING` | Unpaid amount | PDC | Bounce | STANDARD | Re-deposit on re-presentation. |
| PT-07B | Pre-clearance bounce, `AT_DEPOSIT` party reversal | `AR_TRADE` or `PDC_LOCAL_RECEIVABLE` | `PDC_RECEIVED_CLEARING` | Unpaid amount | ACR or PDC | Bounce | STANDARD | Re-apply on re-presentation. |
| PT-08 | Pre-clearance bounce, `AT_RECEIPT` party reversal | `AR_TRADE` or `PDC_LOCAL_RECEIVABLE` | `PDC_CHEQUE_IN_HAND` | Unpaid amount | ACR or PDC | Bounce | STANDARD | Re-apply on re-presentation. |
| PT-09 | Post-clearance bounce, instrument | `PDC_DISHONOURED` | `BANK_MAIN` | Unpaid face | PDC | Bounce | STANDARD | Reversal if the bank reverses the return. |
| PT-10 | Post-clearance bounce, party reinstatement | `AR_TRADE` or `PDC_LOCAL_RECEIVABLE` | `PDC_DISHONOURED` | Unpaid face | ACR or PDC | Bounce | STANDARD | Clear the dishonour on collection or replacement. |
| PT-11 | Bounce bank charge, recoverable | `PDC_DISHONOURED` | `BANK_MAIN` | Bank charge | PDC | Bounce | STANDARD | Reverse if the charge is refunded. |
| PT-12 | Bounce bank charge, borne | `BANK_CHARGES` | `BANK_MAIN` | Bank charge | PDC | Bounce | STANDARD | Reverse if the charge is refunded. |
| PT-13 | Bounce administration fee | `PDC_DISHONOURED` | `PDC_FEE_INCOME` | Fee | PDC | Bounce | STANDARD | Reverse on waiver with approval. |
| PT-14 | Partial clearing, paid part | `BANK_MAIN` | `PDC_RECEIVED_CLEARING` | Paid amount | PDC | Clearing | STANDARD | Reverse on late return. |
| PT-15 | Partial clearing, unpaid part | `PDC_DISHONOURED` | `PDC_RECEIVED_CLEARING` | Unpaid amount | PDC | Clearing | STANDARD | Clear on collection or replacement. |
| PT-16 | Partial clearing, party reinstatement | `AR_TRADE` or `PDC_LOCAL_RECEIVABLE` | `PDC_DISHONOURED` | Unpaid amount | ACR or PDC | Clearing | STANDARD | Re-apply on re-presentation. |
| PT-17 | Issued registration | `AP_TRADE` or `PDC_LOCAL_PAYABLE` | `PDC_ISSUED_CLEARING` | Cheque face | ACP or PDC | Registration or presentation per policy | STANDARD | Dr issued clearing / Cr party control on cancellation, stop, or bounce. |
| PT-18 | Issued clearing | `PDC_ISSUED_CLEARING` | `BANK_MAIN` | Cleared amount | PDC | Clearing | STANDARD | Reverse on late return. |
| PT-19 | Issued partial clearing | `PDC_ISSUED_CLEARING` | `BANK_MAIN` | Paid amount | PDC | Clearing | STANDARD | Reverse on late return. |
| PT-20 | Issued bounce or stop | `PDC_ISSUED_CLEARING` | `AP_TRADE` or `PDC_LOCAL_PAYABLE` | Unpaid face | ACP or PDC | Bounce or stop | STANDARD | Re-issue on replacement. |
| PT-21 | Endorsement, instrument | `PDC_ENDORSEMENT_CLEARING` | `PDC_CHEQUE_IN_HAND` | Cheque face | PDC | Endorsement | STANDARD | Dr in-hand / Cr endorsement clearing on cancellation. |
| PT-22 | Endorsement, payable | `AP_TRADE` or `PDC_LOCAL_PAYABLE` | `PDC_ENDORSEMENT_CLEARING` | Cheque face | ACP or PDC | Endorsement | STANDARD | Dr endorsement clearing / Cr payable on endorsement bounce. |
| PT-23 | Endorsed bounce, instrument | `PDC_DISHONOURED` | `PDC_ENDORSEMENT_CLEARING` | Unpaid face | PDC | Bounce | STANDARD | Clear on collection. |
| PT-24 | Endorsed bounce, payable reinstatement | `PDC_ENDORSEMENT_CLEARING` | `AP_TRADE` or `PDC_LOCAL_PAYABLE` | Unpaid face | ACP or PDC | Bounce | STANDARD | Re-settle on new endorsement. |
| PT-25 | Endorsed bounce, party claim | `AR_TRADE` or `PDC_LOCAL_RECEIVABLE` | `PDC_DISHONOURED` | Unpaid face | ACR or PDC | Bounce | STANDARD | Clear on collection. |
| PT-26 | Discounting with recourse | `BANK_MAIN` (net) + `BANK_INTEREST_EXPENSE` (charge) | `PDC_DISCOUNTING_LIABILITY` (face) | Face, charge, net | PDC | Discounting | STANDARD | Reverse on cancellation before proceeds. |
| PT-27 | Discounting without recourse | `BANK_MAIN` (net) + `BANK_INTEREST_EXPENSE` (charge) | `PDC_CHEQUE_IN_HAND` (face) | Face, charge, net | PDC | Discounting | STANDARD | Reverse on cancellation before proceeds. |
| PT-28 | Discounting settlement | `PDC_DISCOUNTING_LIABILITY` | `PDC_CHEQUE_IN_HAND` | Face | PDC | Maturity | STANDARD | Reverse if the bank reverses the collection. |
| PT-29 | Discounting recourse, bank | `PDC_DISCOUNTING_LIABILITY` | `BANK_MAIN` | Face | PDC | Recourse | STANDARD | Reverse if the bank refunds. |
| PT-30 | Discounting recourse, party claim | `PDC_DISHONOURED` | `PDC_CHEQUE_IN_HAND` | Face | PDC | Recourse | STANDARD | Clear on collection. |
| PT-31 | Discounting recourse, receivable | `AR_TRADE` or `PDC_LOCAL_RECEIVABLE` | `PDC_DISHONOURED` | Face | ACR or PDC | Recourse | STANDARD | Re-apply on replacement. |
| PT-32 | Replacement cash difference received | `BANK_MAIN` | `PDC_DISHONOURED` | Cash difference | PDC | Replacement | STANDARD | Reverse if the replacement is cancelled. |
| PT-33 | Replacement cash difference paid | `PDC_DISHONOURED` | `BANK_MAIN` | Cash difference | PDC | Replacement | STANDARD | Reverse if the replacement is cancelled. |
| PT-34 | Replacement fee | `PDC_DISHONOURED` | `PDC_FEE_INCOME` | Fee | PDC | Replacement | STANDARD | Reverse on waiver with approval. |
| PT-35 | Cancellation, instrument reversal | Reverse the original instrument purpose | Reverse the original party purpose | Recognized amount | PDC | Cancellation | REVERSAL | Re-register a new cheque. |
| PT-36 | Cancellation, party reversal | `AR_TRADE` or `AP_TRADE` or local | `PDC_CHEQUE_IN_HAND` or `PDC_ISSUED_CLEARING` | Recognized amount | ACR or ACP | Cancellation | REVERSAL | Re-register a new cheque. |
| PT-37 | Bank charge on deposit or clearing | `BANK_CHARGES` or `PDC_DISHONOURED` | `BANK_MAIN` | Charge | PDC | Charge event | STANDARD | Reverse if refunded. |
| PT-38 | Realized FX gain on clearing | `BANK_MAIN` or `PDC_RECEIVED_CLEARING` | `FX_GAIN_REALIZED` | Functional difference | PDC | Clearing | STANDARD | Reverse on late return. |
| PT-39 | Realized FX loss on clearing | `FX_LOSS_REALIZED` | `BANK_MAIN` or `PDC_RECEIVED_CLEARING` | Functional difference | PDC | Clearing | STANDARD | Reverse on late return. |
| PT-40 | Rounding residual | `ROUNDING` when credits exceed debits | `ROUNDING` when debits exceed credits | Residual to the minor unit | PDC | With the originating journal | STANDARD | Reversed with the journal. |
| PT-41 | Pledge of a cheque | — | — | No financial journal | PDC | Pledge | — | Release memo only. |

Templates not used by a configuration are not emitted: PT-01 and PT-03 only under `AT_RECEIPT`; PT-04
only under `AT_DEPOSIT`; PT-06 only under `AT_CLEARANCE`; PT-07A and PT-08 only under `AT_RECEIPT`;
PT-07B only under `AT_DEPOSIT`; under `AT_CLEARANCE` a pre-clearance bounce has no journal because the
recognition entries were never posted; PT-26/28/29/30/31 only with recourse; PT-27 only without
recourse; PT-32/33/34 only when a cash difference or fee exists. PT-38, PT-39, and PT-40 are
supplementary lines that accompany a main journal and are not standalone balanced journals.

Endorsement and replacement postings depend on recognition. Under `AT_RECEIPT`, PT-21 moves the cheque
from in-hand to endorsement clearing, and PT-23/PT-25 handle the dishonour. Under `AT_DEPOSIT` or
`AT_CLEARANCE` the cheque is not yet on PDC's balance sheet: PDC posts no instrument journal at
endorsement, ACP posts PT-22, and ACR posts Dr `PDC_ENDORSEMENT_CLEARING` / Cr `AR_TRADE` when the
endorsee confirms collection; on dishonour ACP posts PT-24 and ACR posts Dr `AR_TRADE` / Cr
`PDC_ENDORSEMENT_CLEARING`. The endorsement clearing account nets to zero at collection or dishonour.
A replacement under `AT_DEPOSIT` or `AT_CLEARANCE` requires no instrument reclass; only the cash
difference and fee are posted. A cancellation before recognition posts no instrument or party
reversal; only the custody release and any fee are recorded.

#### 7.6.4 Recognition policy options and consistency

The recognition point determines when the receivable or payable is settled and when the cheque enters
the balance sheet. It is a legal-entity and direction policy, effective from a date, and it is
snapshotted on every cheque at registration.

| Aspect | `AT_RECEIPT` | `AT_DEPOSIT` | `AT_CLEARANCE` |
|---|---|---|---|
| Recognition event | Cheque registration and custody acceptance | Deposit batch submission | Bank clearing confirmation |
| ACR posting at registration | Dr `PDC_CHEQUE_IN_HAND` / Cr `AR_TRADE` | None | None |
| ACR posting at deposit | None | Dr `PDC_RECEIVED_CLEARING` / Cr `AR_TRADE` | None |
| ACR posting at clearance | None | None | Dr `PDC_RECEIVED_CLEARING` / Cr `AR_TRADE` for the cleared amount, immediately before PDC's bank leg |
| PDC posting at registration | None (memo) | None (contingent disclosure) | None (contingent disclosure) |
| PDC posting at deposit | Dr `PDC_RECEIVED_CLEARING` / Cr `PDC_CHEQUE_IN_HAND` | None | None |
| PDC posting at clearance | Dr `BANK_MAIN` / Cr `PDC_RECEIVED_CLEARING` | Dr `BANK_MAIN` / Cr `PDC_RECEIVED_CLEARING` | Dr `BANK_MAIN` / Cr `PDC_RECEIVED_CLEARING` |
| Balance sheet before deposit | Cheque in hand; receivable derecognized | Contingent cheque asset only; receivable still open | Contingent cheque asset only; receivable still open |
| Bounce before clearance | Reverse in-hand and ACR reclass | Reverse clearing and ACR reclass | Reverse clearing and ACR reclass (same date) |
| Bounce after clearance | Dr dishonour / Cr bank; ACR reinstates | Dr dishonour / Cr bank; ACR reinstates | Dr dishonour / Cr bank; ACR reinstates |
| Main risk | Cheque treated as value before bank payment | Receivable derecognized at deposit, before final payment | Receivable stays open longer; dunning may need suppression |
| Suitable when | The instrument is a valid payment and the business accepts cheque risk | The business controls deposit and wants settlement at hand-over to the bank | The business treats a cheque as conditional until the bank pays |
| Dunning treatment | Suppress at registration | Suppress at deposit | Suppress while the cheque is held and deposited, but keep the item visible |
| Disclosure until recognition | None; recognized at receipt | Contingent cheque asset | Contingent cheque asset |

**Consistency requirements:**

1. One recognition point per legal entity and direction, effective from a date. A change applies only
   to cheques registered on or after the effective date.
2. The `recognition_point` is snapshotted on the cheque and copied to every event; it never changes.
3. A reversal must mirror the original recognition entry exactly. A bounce under `AT_RECEIPT` reverses
   the in-hand entry; a bounce under `AT_DEPOSIT` reverses the clearing entry; a bounce under
   `AT_CLEARANCE` reverses the same-date clearing entry before the dishonour is posted.
4. ACR's `AT_RECEIPT` basis operates jointly with PDC: ACR posts the party reclass to
   `PDC_CHEQUE_IN_HAND` at registration and no entry at clearance; PDC posts the instrument and bank
   legs. ACR uses its own `AR_CHEQUES_IN_COLLECTION` tracking only when PDC is absent. This prevents
   two modules from recognizing or posting the same cheque balance twice.
5. The policy applies to every channel: manual registration, ACR request, ACP request, and import. A
   manual override of the recognition point is prohibited.
6. Switching policy does not re-post existing cheques. Reports group by `recognition_point` so that a
   mid-period change is visible.
7. The clearing-account reconciliation expected balance is computed from cheques whose recognition
   point has been reached and whose bank clearing is not complete.
8. The same policy applies to partial clearing: only the paid part moves to bank; the unpaid part
   remains in clearing or moves to dishonour according to the policy.
9. The policy is recorded in the period certification, and a change requires the PDC Administrator and
   Finance Approver.
10. If the effective policy is missing at registration, the cheque is rejected with PDC-E-028 rather
    than defaulting silently.

#### 7.6.5 Worked journal examples

Every example is balanced in the functional currency to the minor unit. `Dr` = debit, `Cr` = credit.
Amounts are USD unless a foreign currency is stated.

**J-01 — Received cheque under `AT_RECEIPT`, full chain.** Cheque PDC-2027-000451 for 15,000.00 USD,
registered 2026-12-20, deposited 2027-01-15, cleared 2027-01-18.

| Step | Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|---|
| Registration | ACR | 1 | `PDC_CHEQUE_IN_HAND` | 15,000.00 | — |
| | | 2 | `AR_TRADE` | — | 15,000.00 |
| **Total** | | | | **15,000.00** | **15,000.00** |
| Deposit | PDC | 1 | `PDC_RECEIVED_CLEARING` | 15,000.00 | — |
| | | 2 | `PDC_CHEQUE_IN_HAND` | — | 15,000.00 |
| **Total** | | | | **15,000.00** | **15,000.00** |
| Clearing | PDC | 1 | `BANK_MAIN` | 15,000.00 | — |
| | | 2 | `PDC_RECEIVED_CLEARING` | — | 15,000.00 |
| **Total** | | | | **15,000.00** | **15,000.00** |

Balances: after registration, in-hand 15,000.00 and ACR 0.00; after deposit, in-hand 0.00 and clearing
15,000.00; after clearing, clearing 0.00 and bank 15,000.00.

**J-02 — The same cheque under `AT_DEPOSIT`.** No registration journal; the receivable is recognized at
deposit.

| Step | Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|---|
| Deposit | ACR | 1 | `PDC_RECEIVED_CLEARING` | 15,000.00 | — |
| | | 2 | `AR_TRADE` | — | 15,000.00 |
| **Total** | | | | **15,000.00** | **15,000.00** |
| Clearing | PDC | 1 | `BANK_MAIN` | 15,000.00 | — |
| | | 2 | `PDC_RECEIVED_CLEARING` | — | 15,000.00 |
| **Total** | | | | **15,000.00** | **15,000.00** |

**J-03 — The same cheque under `AT_CLEARANCE`.** No registration or deposit journal; both entries occur
on clearance, and the clearing account nets to zero on the same date.

| Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|
| ACR | 1 | `PDC_RECEIVED_CLEARING` | 15,000.00 | — |
| ACR | 2 | `AR_TRADE` | — | 15,000.00 |
| PDC | 3 | `BANK_MAIN` | 15,000.00 | — |
| PDC | 4 | `PDC_RECEIVED_CLEARING` | — | 15,000.00 |
| **Combined** | | | **30,000.00** | **30,000.00** |

**J-04 — Bounce after clearance with recoverable charges.** The 15,000.00 cheque cleared on 2027-01-18
is returned on 2027-01-22; bank charge 150.00 and administration fee 100.00, both recoverable.

| Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|
| PDC dishonour | 1 | `PDC_DISHONOURED` | 15,000.00 | — |
| | 2 | `BANK_MAIN` | — | 15,000.00 |
| PDC bank charge | 3 | `PDC_DISHONOURED` | 150.00 | — |
| | 4 | `BANK_MAIN` | — | 150.00 |
| PDC fee | 5 | `PDC_DISHONOURED` | 100.00 | — |
| | 6 | `PDC_FEE_INCOME` | — | 100.00 |
| ACR reinstatement | 7 | `AR_TRADE` | 15,250.00 | — |
| | 8 | `PDC_DISHONOURED` | — | 15,250.00 |
| **Combined** | | | **30,500.00** | **30,500.00** |

The dishonour account nets to zero: 15,000.00 + 150.00 + 100.00 debited, 15,250.00 credited. ACR carries
15,000.00 for the reinstated invoice and 250.00 for the recoverable charges.

**J-05 — Partial clearing.** Cheque for 12,000.00 USD; the bank pays 7,000.00 and returns 5,000.00 for
insufficient funds.

| Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|
| PDC paid part | 1 | `BANK_MAIN` | 7,000.00 | — |
| | 2 | `PDC_RECEIVED_CLEARING` | — | 7,000.00 |
| PDC unpaid part | 3 | `PDC_DISHONOURED` | 5,000.00 | — |
| | 4 | `PDC_RECEIVED_CLEARING` | — | 5,000.00 |
| ACR reinstatement | 5 | `AR_TRADE` | 5,000.00 | — |
| | 6 | `PDC_DISHONOURED` | — | 5,000.00 |
| **Combined** | | | **17,000.00** | **17,000.00** |

**J-06 — Discounting with recourse.** Face 20,000.00 USD, discount date 2026-12-15, maturity
2027-02-15, rate 9.5%, actual/360, 62 days. Charge 327.22; net proceeds 19,672.78.

| Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|
| Discount | 1 | `BANK_MAIN` | 19,672.78 | — |
| | 2 | `BANK_INTEREST_EXPENSE` | 327.22 | — |
| | 3 | `PDC_DISCOUNTING_LIABILITY` | — | 20,000.00 |
| **Total** | | | **20,000.00** | **20,000.00** |
| Settlement at maturity | 4 | `PDC_DISCOUNTING_LIABILITY` | 20,000.00 | — |
| | 5 | `PDC_CHEQUE_IN_HAND` | — | 20,000.00 |
| **Total** | | | **20,000.00** | **20,000.00** |

On recourse, the bank is repaid and the party claim is raised: Dr `PDC_DISCOUNTING_LIABILITY` 20,000.00
/ Cr `BANK_MAIN` 20,000.00; Dr `PDC_DISHONOURED` 20,000.00 / Cr `PDC_CHEQUE_IN_HAND` 20,000.00; ACR
Dr `AR_TRADE` 20,000.00 / Cr `PDC_DISHONOURED` 20,000.00. Each pair balances; the dishonour account nets
to zero.

**J-07 — Issued cheque.** Cheque for 25,000.00 USD, registered 2027-01-10, cleared 2027-02-10.

| Step | Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|---|
| Registration | ACP | 1 | `AP_TRADE` | 25,000.00 | — |
| | | 2 | `PDC_ISSUED_CLEARING` | — | 25,000.00 |
| **Total** | | | | **25,000.00** | **25,000.00** |
| Clearing | PDC | 3 | `PDC_ISSUED_CLEARING` | 25,000.00 | — |
| | | 4 | `BANK_MAIN` | — | 25,000.00 |
| **Total** | | | | **25,000.00** | **25,000.00** |

On bounce, ACP posts Dr `PDC_ISSUED_CLEARING` 25,000.00 / Cr `AP_TRADE` 25,000.00, and PDC posts the
25.00 bank charge as Dr `BANK_CHARGES` / Cr `BANK_MAIN`. Each balances.

**J-08 — Endorsement under `AT_RECEIPT`.** Received cheque for 8,000.00 USD endorsed to a supplier for
an 8,000.00 USD payable.

| Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|
| PDC instrument | 1 | `PDC_ENDORSEMENT_CLEARING` | 8,000.00 | — |
| | 2 | `PDC_CHEQUE_IN_HAND` | — | 8,000.00 |
| ACP payable | 3 | `AP_TRADE` | 8,000.00 | — |
| | 4 | `PDC_ENDORSEMENT_CLEARING` | — | 8,000.00 |
| **Combined** | | | **16,000.00** | **16,000.00** |

The endorsement clearing account nets to zero. On dishonour, PDC Dr `PDC_DISHONOURED` 8,000.00 / Cr
`PDC_ENDORSEMENT_CLEARING` 8,000.00; ACP Dr `PDC_ENDORSEMENT_CLEARING` 8,000.00 / Cr `AP_TRADE`
8,000.00; ACR Dr `AR_TRADE` 8,000.00 / Cr `PDC_DISHONOURED` 8,000.00. All three pairs balance and the
endorsement clearing returns to zero.

**J-09 — Foreign-currency cheque with realized gain.** EUR 10,000.00 registered at 1.0850
(10,850.00 USD), deposited at the same carrying amount, cleared at 1.0950 (10,950.00 USD).

| Step | Journal | Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|---|---|
| Registration | ACR | 1 | `PDC_CHEQUE_IN_HAND` | 10,850.00 | — |
| | | 2 | `AR_TRADE` | — | 10,850.00 |
| Deposit | PDC | 3 | `PDC_RECEIVED_CLEARING` | 10,850.00 | — |
| | | 4 | `PDC_CHEQUE_IN_HAND` | — | 10,850.00 |
| Clearing | PDC | 5 | `BANK_MAIN` | 10,950.00 | — |
| | | 6 | `PDC_RECEIVED_CLEARING` | — | 10,850.00 |
| | | 7 | `FX_GAIN_REALIZED` | — | 100.00 |
| **Clearing total** | | | | **10,950.00** | **10,950.00** |

At 1.0750 the clearing amount is 10,750.00; the entry is Dr `BANK_MAIN` 10,750.00 and Dr
`FX_LOSS_REALIZED` 100.00 / Cr `PDC_RECEIVED_CLEARING` 10,850.00, which balances.

**J-10 — Replacement after a bounce under `AT_RECEIPT`.** Old cheque 10,000.00 USD bounced; replacement
9,500.00 USD plus 500.00 USD cash and a 100.00 USD recoverable fee.

| Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|
| Bounce | 1 | `PDC_DISHONOURED` | 10,000.00 | — |
| | 2 | `BANK_MAIN` | — | 10,000.00 |
| ACR reinstatement | 3 | `AR_TRADE` | 10,000.00 | — |
| | 4 | `PDC_DISHONOURED` | — | 10,000.00 |
| Cash received | 5 | `BANK_MAIN` | 500.00 | — |
| | 6 | `PDC_DISHONOURED` | — | 500.00 |
| ACR cash application | 7 | `PDC_DISHONOURED` | 500.00 | — |
| | 8 | `AR_TRADE` | — | 500.00 |
| New cheque registration | 9 | `PDC_CHEQUE_IN_HAND` | 9,500.00 | — |
| | 10 | `AR_TRADE` | — | 9,500.00 |
| Fee | 11 | `PDC_DISHONOURED` | 100.00 | — |
| | 12 | `PDC_FEE_INCOME` | — | 100.00 |
| ACR fee recovery | 13 | `AR_TRADE` | 100.00 | — |
| | 14 | `PDC_DISHONOURED` | — | 100.00 |
| **Combined** | | | **30,700.00** | **30,700.00** |

Conservation: 10,000.00 old = 9,500.00 new + 500.00 cash; the 100.00 fee is a separate party charge.
Dishonour nets to zero; ACR ends with the 100.00 fee outstanding.

**J-11 — Standalone PDC-led chain.** The same 15,000.00 USD cheque with no ACR present.

| Step | Journal | Line | Purpose | Dr | Cr |
|---|---|---|---|---|---|
| Registration | PDC | 1 | `PDC_CHEQUE_IN_HAND` | 15,000.00 | — |
| | | 2 | `PDC_LOCAL_RECEIVABLE` | — | 15,000.00 |
| Deposit | PDC | 3 | `PDC_RECEIVED_CLEARING` | 15,000.00 | — |
| | | 4 | `PDC_CHEQUE_IN_HAND` | — | 15,000.00 |
| Clearing | PDC | 5 | `BANK_MAIN` | 15,000.00 | — |
| | | 6 | `PDC_RECEIVED_CLEARING` | — | 15,000.00 |
| **Each journal** | | | | **15,000.00** | **15,000.00** |

**J-12 — Clearing reconciliation.** At 2027-01-31: held cheques 40,000.00 USD; deposited but uncleared
15,000.00 USD; clearing account balance 15,000.00 USD; discounting liability 20,000.00 USD.

| Check | Amount | Result |
|---|---|---|
| Clearing account balance | 15,000.00 | From the ledger inquiry. |
| Deposited and uncleared register total | 15,000.00 | From cheques in `Deposited`. |
| Difference | 0.00 | Reconciled. |
| Held register total | 40,000.00 | Agrees to the in-hand account when `AT_RECEIPT`; zero when not yet recognized. |
| Discounting liability | 20,000.00 | Agrees to the discounting register for recourse cheques. |

If a bank charge of 500.00 USD has been debited by the bank but not recorded, the clearing account
would be 15,500.00 and the difference 500.00; recording the charge restores the difference to zero.

#### 7.6.6 Period, reversal, rounding, idempotency, and rejection

**Posting date and period.**

1. The posting date is the business date of the cheque event: registration date for PT-01, deposit date
   for PT-03/PT-04, clearing date for PT-05/PT-06, bounce date for PT-07A to PT-16, endorsement date for
   PT-21/PT-22, bounce date for PT-23 to PT-25, discount date for PT-26/PT-27, settlement date for
   PT-28, recourse date for PT-29 to PT-31, replacement date for PT-32 to PT-34, and cancellation date
   for PT-35/PT-36.
2. PDC validates the period through EXT-PDC-GNL-02 before sending the journal. A `Closed` or
   `PermanentlyClosed` period rejects the journal with `GNL-E-009`; PDC stores the rejection and leaves
   the event unposted.
3. A late-return event posts in the period of the return date; if that period is closed, it posts in the
   first open period with an explicit adjustment reference and Finance Approver approval.
4. A period-end certification is rejected while any event for the period remains unposted.

**Reversal rules.**

1. A reversal is a new journal with `entry_type = REVERSAL`, `reverses_journal_id` set to the original,
   and every line mirrored: a debit becomes a credit and a credit becomes a debit, with the same
   purpose, amount, currency, dimensions, and partner.
2. The reversal date follows the configured rule: `SAME_PERIOD` (default), `NEXT_OPEN_PERIOD`, or
   `SPECIFIED_DATE`. The rule is recorded on the reversal.
3. A bounce that reverses a prior clearing reverses the bank and clearing lines; it does not reverse an
   ACR or ACP journal, which the peer reverses on its own side.
4. A replacement does not reverse the old cheque's instrument posting when the amounts are equal; it
   reclassifies the carrying amount to the new cheque. A cash difference or fee is a new journal.
5. A cancellation reverses the recognized instrument balance and instructs ACR or ACP to reverse its
   reclass.
6. A reversal never deletes or edits the original journal; both remain visible.

**Rounding and residuals.**

1. Each line's functional amount is `ROUND_HALF_UP(transaction_amount × rate, MINOR_UNITS(functional_currency))`.
2. If the rounded lines do not balance by a residual of one or more minor units, PDC adds a `ROUNDING`
   line for the residual so that debits equal credits exactly.
3. The residual is never absorbed silently into a control account or a party balance.
4. A document-level total is the sum of the rounded line amounts; PDC does not re-round a total that is
   already the sum of rounded lines.
5. The rounding mode is the functional currency's configured mode; a statutory mode overrides the
   default and is recorded on the journal.

**Idempotency and retry.**

1. `source_event_id` is generated once per business event and reused on every retry.
2. A replay returns the original journal identifier and does not post a second journal.
3. A retry after a rejection uses the same `source_event_id` with corrected lines, dates, or accounts;
   GNL treats the corrected request as a new attempt but the business event remains one.
4. PDC stores `PostingFailed`, the GNL error code, the attempt count, and the last attempt time on the
   cheque event.

**Rejection and atomicity.**

1. A rejected journal is atomic: no line, balance, number, or partial posting is retained.
2. The cheque event remains in its prior status, and the actor sees the business error and the recovery.
3. PDC does not advance a cheque to `Cleared`, `Bounced`, `Discounted`, or `Cancelled` until the
   required journal is accepted, unless the event has no journal by design (for example PT-02 or a
   pledge).
4. A posting failure at period close appears in the certification as an unposted event and blocks
   sign-off.

#### 7.6.7 Counterparty coordination and control accounts

1. **One source, one journal.** Each business event produces at most one PDC journal per ledger. ACR and
   ACP produce their own journal for their side; the two journals meet at a PDC clearing purpose and
   neither duplicates the other.
2. **Sequence.** Under `AT_RECEIPT`, ACR posts PT-01 before PDC can report the cheque as recognized.
   Under `AT_DEPOSIT`, ACR posts PT-04 when the deposit is accepted, before PDC posts PT-05. Under
   `AT_CLEARANCE`, ACR posts PT-06 immediately before PDC posts PT-05 on the same date.
3. **Issued cheques.** ACP posts PT-17 at the issued recognition point. PDC posts PT-18 on clearing. A
   bounce or stop reverses PT-17 through PT-20 before PDC closes the event.
4. **Endorsement.** Under `AT_RECEIPT`, PDC posts PT-21 and ACP posts PT-22 on the same endorsement
   date, and the endorsement clearing account is zero after both journals. Under `AT_DEPOSIT` or
   `AT_CLEARANCE`, ACP posts PT-22 and ACR closes the clearing at collection with Dr
   `PDC_ENDORSEMENT_CLEARING` / Cr `AR_TRADE`; a residual is a reconciliation break.
5. **Control certification.** At period end PDC certifies the closing balance of
   `PDC_CHEQUE_IN_HAND`, `PDC_RECEIVED_CLEARING`, `PDC_ENDORSEMENT_CLEARING`, `PDC_DISHONOURED`,
   `PDC_ISSUED_CLEARING`, and `PDC_DISCOUNTING_LIABILITY` through EXT-PDC-GNL-03. The certified balance
   must equal the register-derived balance within zero tolerance.
6. **No cross-posting.** PDC never debits or credits `AR_TRADE` or `AP_TRADE` in peer-led mode. In
   PDC-led mode it uses its own local receivable or payable purpose, never the peer's control account.
7. **Charge ownership.** PDC posts the bank charge and the administration fee. ACR or ACP records the
   recoverable amount on the party account; neither posts the charge twice.

#### 7.6.8 FX and residual treatment

1. PDC snapshots the rate at registration (`initial_rate`) and at each posting event. The registration
   rate is used for the initial recognition; the clearing rate is used for the bank leg.
2. The realized difference is calculated on the settled portion only:
   `realized = bank_functional_amount - recognized_functional_amount_for_the_settled_portion`.
3. A partial clearing computes the difference on the paid portion and leaves the unpaid portion at its
   original carrying amount; the unpaid portion is then moved to dishonour at that carrying amount.
4. A bounce that reverses a clearing reverses the realized difference in the same amount and posts the
   mirror entry.
5. A discounting proceeds calculation uses the cheque currency for the face and charge; the functional
   amount is derived at the discount date rate and any difference from the registration rate is a
   realized difference on the financing event, posted to the FX purposes.
6. If a rate is missing, PDC blocks the posting with PDC-E-029 and does not use a stale rate beyond the
   configured rate-age limit.
7. The residual after FX and rounding is posted to `ROUNDING`; it is never left in a clearing account.

### 7.7 Standalone and Degraded Modes

#### 7.7.1 Required peer GNL

- **What is lost without GNL:** No journal can be accepted, no period status can be confirmed, and no
  control balance can be certified.
- **What still works:** The cheque register, custody, lifecycle, scheduling, application to local open
  items, deposit batches, clearing, bounce, replacement, endorsement, and discounting can all be
  recorded; journals are queued as `PostingFailed` with the intended lines.
- **How the actor is informed:** Every affected event shows "accounting pending — ledger unavailable";
  the register remains usable and the period close is blocked.
- **What is retained:** The complete journal request, the intended postings, the source event
  identifier, and the error, so that the event can be posted when GNL is available.
- **Production allowed:** No. GNL is the required peer; the stub is for development and acceptance only.

#### 7.7.2 ACR absent

- **What is lost:** Automatic invoice application, invoice reinstatement, dunning suppression, and
  customer credit data.
- **What still works:** Received cheques are registered, held, deposited, cleared, bounced, replaced,
  endorsed, and discounted; the module creates `LocalOpenItem` records from external document
  references and applies the cheque locally. The application and reinstatement instructions are
  exported through PDC-FR-051.
- **How the actor is informed:** The cheque and the allocation are marked "local application"; the
  export report lists every pending instruction and its age.
- **What is retained:** External document reference, original amount, outstanding amount, allocation,
  reversal, and the export identifier.
- **Production allowed:** Yes, with manual customer-balance control and a periodic export to the
  accounting function. The limitation is disclosed in the period certification.

#### 7.7.3 ACP absent

- **What is lost:** Automatic payable reclass, supplier payment settlement, and endorsement-to-supplier
  settlement.
- **What still works:** Issued cheques are registered against controlled stock, scheduled, funded,
  cleared, bounced, cancelled, stopped, and replaced; the local payable is maintained and the
  settlement instruction is exported. Received cheques can still be endorsed, but the payable side is
  local.
- **How the actor is informed:** The issued cheque and the local payable are marked "local payable";
  the export report lists pending ACP instructions.
- **What is retained:** Payment reference, supplier reference, local payable balance, clearing result,
  and export identifier.
- **Production allowed:** Yes, with manual supplier-balance control and a periodic export.

#### 7.7.4 CSB absent

- **What is lost:** Bank account validation, deposit instruction, statement import, and bank
  reconciliation.
- **What still works:** PDC records the deposit and clearing outcomes manually, posts the bank leg to
  the configured `BANK_MAIN` purpose, and reconciles the register to the clearing accounts from manual
  confirmations. The bank statement reconciliation remains a manual CSB activity outside PDC.
- **How the actor is informed:** The deposit and clearing records show "manual bank confirmation" and
  the bank reference is mandatory.
- **What is retained:** Manual confirmation reference, confirming actor, date, amount, and any bank
  advice.
- **Production allowed:** Yes, with a documented manual confirmation control and a bank statement
  reconciliation performed outside PDC.

#### 7.7.5 MCR absent

- **What is lost:** Published rates, rate types, and revaluation exposure reporting.
- **What still works:** PDC operates in the functional currency; foreign-currency cheques are accepted
  only when an approved manual rate is recorded. Realized differences are calculated from the manual
  rate and marked `MANUAL`.
- **How the actor is informed:** The cheque shows "manual rate" and the rate source; a foreign-currency
  cheque without an approved rate is blocked with PDC-E-029.
- **What is retained:** The manual rate, approver, effective date, and source.
- **Production allowed:** Yes, for a single-currency operation or a multi-currency operation with an
  approved manual-rate procedure.

#### 7.7.6 Party or bank master absent

- **What is lost:** Party status, bank status, and drawer-account validation.
- **What still works:** Registration proceeds with a manually verified party and bank reference when
  the configuration permits it; the cheque is marked `MANUAL_VERIFIED` and placed in a review queue.
- **How the actor is informed:** The cheque shows the manual-verification marker and the verifying
  actor.
- **What is retained:** The verification reference, actor, date, and the evidence.
- **Production allowed:** Yes, with a review within the configured period; a blocked or inactive party
  discovered later triggers the cancellation or return process.

#### 7.7.7 Mode summary

| Mode | Capability lost | Still works | Actor message | Retained for later completion | Production allowed |
|---|---|---|---|---|---|
| GNL absent | Posting, period validation, certification | Register, custody, lifecycle, local application, manual reconciliation | "Accounting pending" | Journal request and error | No |
| ACR absent | Invoice application and reinstatement | Full instrument lifecycle, local open items, export | "Local application" | Document reference, amounts, export ID | Yes, with manual control |
| ACP absent | Payable reclass and settlement | Full instrument lifecycle, local payable, export | "Local payable" | Payment reference, amounts, export ID | Yes, with manual control |
| CSB absent | Deposit instruction and statement reconciliation | Manual deposit/clearing confirmation, bank leg posting | "Manual bank confirmation" | Bank reference, confirmer, date | Yes, with manual control |
| MCR absent | Published rates and revaluation extract | Single currency or approved manual rate | "Manual rate" | Rate, approver, source | Yes, with approved procedure |
| Party/bank master absent | Automated validation | Manual verification and review queue | "Manual verification" | Verification evidence | Yes, with review |

### 7.8 Contract Test Scenarios

The scenarios are the acceptance suite for the contracts in §7.2 and §7.3. Each can be executed
against the local stub without any peer implementation.

| ID | Interface or event | Input | Expected result |
|---|---|---|---|
| CTS-01 | EXT-PDC-GNL-01 | Balanced clearing journal for 15,000.00 USD, open period | Accepted; journal ID returned; replay returns the same ID. |
| CTS-02 | EXT-PDC-GNL-01 | Closed period | `GNL-E-009`; cheque remains `Deposited`; event `PostingFailed`. |
| CTS-03 | EXT-PDC-GNL-01 | Unbalanced journal, one line omitted | `GNL-E-001`; no partial posting. |
| CTS-04 | EXT-PDC-GNL-01 | Duplicate `source_event_id` | Original journal returned; no second posting. |
| CTS-05 | EXT-PDC-GNL-01 | Unmapped `PDC_ENDORSEMENT_CLEARING` purpose | `GNL-E-005`; PDC blocks the endorsement and reports PDC-E-027. |
| CTS-06 | EXT-PDC-GNL-02 | Posting date in an open period | `Open`, `accepts_entry_type = true`. |
| CTS-07 | EXT-PDC-GNL-02 | Posting date in a permanently closed period | `Closed`, `accepts_entry_type = false`. |
| CTS-08 | EXT-PDC-GNL-02 | Purpose missing from the ledger map | `unmapped_purposes` lists it; PDC does not send the journal. |
| CTS-09 | EXT-PDC-GNL-03 | 42 events, zero unposted, clearing 15,000.00, liability 20,000.00 | Accepted; GNL may close the period. |
| CTS-10 | EXT-PDC-GNL-03 | One unposted bounce | `PDC-E-027`; certification rejected. |
| CTS-11 | EXT-PDC-GNL-03 | Corrected certification replacing the prior one | Accepted; prior superseded; evidence chain retained. |
| CTS-12 | EXT-ACR-PDC-01 | Valid 15,000.00 USD cheque dated 2027-01-15 | `Registered`; custody reference; maturity 2027-01-15. |
| CTS-13 | EXT-ACR-PDC-01 | Duplicate cheque number for the customer | `PDC-E-001`; no second cheque. |
| CTS-14 | EXT-ACR-PDC-01 | Maturity before cheque date | `PDC-E-002`; no cheque. |
| CTS-15 | EXT-ACR-PDC-01 | Replay of the same `request_id` | Original cheque returned; no duplicate. |
| CTS-16 | EXT-ACP-PDC-01 | Approved 25,000.00 USD payment, stock available | `REGISTERED`; cheque number 100002. |
| CTS-17 | EXT-ACP-PDC-01 | No active stock | `PDC-E-004`; payment remains `Approved`. |
| CTS-18 | EXT-ACP-PDC-01 | Replay of the same `pdc_request_id` | Original cheque returned; no second number. |
| CTS-19 | EXT-ACP-PDC-01 | Invalid bank account | `PDC-E-006`; no cheque. |
| CTS-20 | EXT-PDC-ACR-01 | Apply 9,000.00 USD to an open invoice | `Applied`; invoice outstanding reduced by 9,000.00. |
| CTS-21 | EXT-PDC-ACR-01 | Reverse the application on bounce | `Reversed`; invoice outstanding restored by 9,000.00. |
| CTS-22 | EXT-PDC-ACR-01 | Over-allocation | `ACR-OVER-ALLOCATION`; no application. |
| CTS-23 | EXT-PDC-ACR-01 | Replay of the same `request_id` | Original application returned; no second settlement. |
| CTS-24 | EXT-PDC-ACP-01 | Issued cheque registered for 25,000.00 USD | `Accepted`; ACP posts the reclass. |
| CTS-25 | EXT-PDC-ACP-01 | Issued cheque cleared | `Accepted`; payment settled. |
| CTS-26 | EXT-PDC-ACP-01 | Issued cheque bounced | `Accepted`; payable reinstated 25,000.00 USD. |
| CTS-27 | EXT-PDC-CSB-01 | Valid batch of 15,000.00 USD | `Recorded`; three cheque IDs returned. |
| CTS-28 | EXT-PDC-CSB-01 | Duplicate instruction | Original deposit returned; no duplicate presentation. |
| CTS-29 | EXT-PDC-CSB-01 | Closed bank account | `Rejected`; batch remains `Draft`. |
| CTS-30 | EXT-PDC-CSB-01 | Cut-off passed without override | `CSB-CUTOFF-PASSED`; batch remains `Draft`. |
| CTS-31 | EXT-PDC-MCR-01 | Published EUR→USD rate for 2027-01-15 | Rate used and recorded with `source = MCR`. |
| CTS-32 | EXT-PDC-MCR-01 | No rate for the date | `RATE-NOT-FOUND`; posting blocked unless a manual rate is approved. |
| CTS-33 | EXT-PDC-MCR-01 | Inverse rate returned | PDC inverts to 12 decimals and records the inversion. |
| CTS-34 | EXT-PDC-MCR-02 | One held EUR 10,000.00 cheque | Returned with carrying 10,850.00 USD; total agrees. |
| CTS-35 | EXT-PDC-MCR-02 | Cheque cleared before the as-of date | Excluded from the extract. |
| CTS-36 | Events | `evt.pdc.cheque.cleared` replayed | Consumer ignores the second `event_id`; no second settlement. |
| CTS-37 | Events | `evt.pdc.cheque.bounced` arrives before `evt.pdc.cheque.deposited` | Consumer holds the bounce and applies it after the deposit; no lost event. |
| CTS-38 | Events | Unknown optional field in a published event | Consumer tolerates it and processes the known fields. |
| CTS-39 | Events | `evt.gnl.period.status_changed` to `Closed` | PDC blocks new postings to the period and reports the latest status. |

## 8. Reports and Inquiries

Reports state the business question, grain, parameters, columns, totals, drill-down, recipients, and
reconciliation purpose. No layout is specified.

#### PDC-RPT-001 — PDC Register

- **Business question:** Which cheques does the business hold or owe, and in what state?
- **Grain:** One row per cheque.
- **Parameters:** Legal entity, direction, status, party, bank, currency, cheque date range, maturity
  range, custody location, recognition point.
- **Columns:** Register number, direction, cheque number, party, drawer/drawee, amount, currency,
  cheque date, maturity date, deposit date, status, custody location, recognition point, last event.
- **Totals:** Count and amount by direction, status, and currency.
- **Drill-down:** Cheque lifecycle, allocations, clearing, bounce, replacement, custody.
- **Recipients:** Treasury, ACR, ACP, internal audit.
- **Reconciliation purpose:** The population from which held, deposited, cleared, bounced, and
  cancelled totals are derived for the clearing reconciliation.

#### PDC-RPT-002 — Maturity and Deposit Schedule

- **Business question:** Which received cheques must be deposited in the next period, and when?
- **Grain:** One row per cheque schedule.
- **Parameters:** Date horizon, bank account, currency, custodian, status, inclusion of overdue.
- **Columns:** Cheque number, party, amount, cheque date, maturity, planned deposit date, adjusted
  deposit date, adjustment reason, banking days, reminder date, status.
- **Totals:** Count and amount by deposit date and currency.
- **Drill-down:** Cheque and deposit batch.
- **Recipients:** Treasury cashier, collections analyst.
- **Reconciliation purpose:** Ensures every maturing cheque has a planned deposit and no cheque is
  omitted from a batch.

#### PDC-RPT-003 — Overdue and Stale Cheques

- **Business question:** Which cheques are past their deposit date or approaching the presentation
  deadline?
- **Grain:** One row per cheque.
- **Parameters:** As-of date, aging bucket, jurisdiction, party, direction.
- **Columns:** Cheque number, party, amount, cheque date, maturity, deposit date, days overdue, days
  to presentation deadline, stale flag, last action, responsible role.
- **Totals:** Count and amount by bucket and currency.
- **Drill-down:** Cheque, schedule, notice, replacement.
- **Recipients:** Collections, treasury, credit control.
- **Reconciliation purpose:** Supports the stale-cheque exception and the period-end overdue review.

#### PDC-RPT-004 — Custody Holdings by Location

- **Business question:** Which instruments are in each custody location and with which custodian?
- **Grain:** One row per cheque per current location.
- **Parameters:** Location, custodian, direction, currency, value range, status.
- **Columns:** Cheque number, party, amount, currency, location, custodian, custody since, seal
  reference, last movement, count status.
- **Totals:** Count and amount by location and currency.
- **Drill-down:** Custody movement log and count.
- **Recipients:** Custodian, treasury, internal audit.
- **Reconciliation purpose:** The expected population for the physical count and the custody
  reconciliation.

#### PDC-RPT-005 — Deposit Batch Register

- **Business question:** What was deposited, when, to which bank, and what happened to each batch?
- **Grain:** One row per batch, with a line-level drill-down.
- **Parameters:** Bank account, deposit date range, status, currency, preparer.
- **Columns:** Batch number, bank account, deposit date, value date, total, count, status, bank
  reference, cleared count, bounced count, outstanding count.
- **Totals:** Batch count, cheque count, and amount by status.
- **Drill-down:** Batch lines and clearing events.
- **Recipients:** Treasury, CSB, internal audit.
- **Reconciliation purpose:** Ties the deposit register to the bank statement and the clearing
  account.

#### PDC-RPT-006 — Clearing Status and Uncleared Aging

- **Business question:** Which deposited cheques have not cleared, and for how long?
- **Grain:** One row per deposited cheque.
- **Parameters:** As-of date, bank account, currency, aging bucket, partial-clearing flag.
- **Columns:** Cheque number, party, amount, paid amount, unpaid amount, deposit date, age days,
  bucket, bank reference, status, last bank advice.
- **Totals:** Paid, unpaid, and outstanding amounts by bucket and currency.
- **Drill-down:** Clearing event and bank advice.
- **Recipients:** Treasury, collections, CSB.
- **Reconciliation purpose:** Explains the clearing-account balance by instrument and age.

#### PDC-RPT-007 — Bounced and Returned Cheques

- **Business question:** Which cheques were dishonoured or returned, why, and what recovery action is
  outstanding?
- **Grain:** One row per bounce or return event.
- **Parameters:** Date range, reason code, party, status, recovery status, currency.
- **Columns:** Cheque number, party, amount, bounce date, reason, bank charge, fee, reinstatement
  status, notice status, replacement, days since bounce, responsible role.
- **Totals:** Count and amount by reason and recovery status.
- **Drill-down:** Cheque, bounce, notice, replacement, ACR/ACP reinstatement.
- **Recipients:** Collections, credit control, ACR, ACP.
- **Reconciliation purpose:** Supports the dishonour recovery review and the party profile update.

#### PDC-RPT-008 — Replacement Register

- **Business question:** Which cheques were replaced, by what, and was the obligation conserved?
- **Grain:** One row per replacement.
- **Parameters:** Date range, reason, party, old/new status, fee treatment.
- **Columns:** Old cheque, new cheque, party, old amount, new amount, cash difference, fee, reason,
  application transfer status, approval, replacement date.
- **Totals:** Old and new amounts, cash differences, and fees by currency.
- **Drill-down:** Old and new cheque lifecycles.
- **Recipients:** Treasury, ACR, ACP, internal audit.
- **Reconciliation purpose:** Proves the replacement conservation rule and the absence of orphaned
  applications.

#### PDC-RPT-009 — Endorsement Register

- **Business question:** Which cheques were endorsed, to whom, with what recourse, and what is the
  outcome?
- **Grain:** One row per endorsement.
- **Parameters:** Date range, endorsee, recourse, status, currency.
- **Columns:** Cheque number, party, endorsee, amount, endorsement date, recourse, chain, payable
  reference, status, collection or bounce date.
- **Totals:** Count and amount by recourse and status.
- **Drill-down:** Cheque, endorsement, ACP settlement.
- **Recipients:** Treasury, ACP, credit control.
- **Reconciliation purpose:** Confirms the endorsement clearing account nets to zero and that every
  endorsed cheque has a known outcome.

#### PDC-RPT-010 — Discounting and Pledge Register

- **Business question:** Which cheques are discounted or pledged, what proceeds were received, and
  what liability remains?
- **Grain:** One row per discounting or pledge.
- **Parameters:** Bank, date range, recourse, status, currency, maturity.
- **Columns:** Cheque number, party, face amount, discount rate, days, charge, net proceeds,
  recourse, liability, maturity, status, bank reference.
- **Totals:** Face, charge, net proceeds, and liability by currency and status.
- **Drill-down:** Cheque, discounting, settlement or recourse.
- **Recipients:** Treasury, finance, internal audit.
- **Reconciliation purpose:** Ties the discounting liability to the register and the financing
  proceeds.

#### PDC-RPT-011 — Issued Cheque Funding Forecast

- **Business question:** Will the bank account have enough funds for the issued cheques due in the
  horizon?
- **Grain:** One row per bank account and currency per day in the horizon.
- **Parameters:** Bank account, currency, horizon days, include confirmed inflows.
- **Columns:** Date, opening available balance, confirmed inflows, issued cheques due, funding gap,
  cumulative gap, alert flag.
- **Totals:** Total inflows, outflows, and minimum cumulative gap.
- **Drill-down:** Issued cheques due on the date.
- **Recipients:** Treasury, ACP, finance.
- **Reconciliation purpose:** Supports funding decisions and the prevention of issued cheques that
  exceed available funds.

#### PDC-RPT-012 — Party Cheque Exposure and Blacklist

- **Business question:** How much cheque exposure does each party represent, and which parties are on
  watch or blocked?
- **Grain:** One row per party, legal entity, and direction.
- **Parameters:** As-of date, direction, currency, blacklist status, exposure range.
- **Columns:** Party, direction, held, deposited, endorsed, discounted with recourse, total exposure,
  12-month bounces, last bounce, blacklist status, limits, headroom, review date.
- **Totals:** Exposure by status and currency.
- **Drill-down:** Party cheques and bounce history.
- **Recipients:** Credit control, treasury, ACR, ACP.
- **Reconciliation purpose:** Supports the exposure limit check and the period-end credit review.

#### PDC-RPT-013 — PDC Clearing Reconciliation

- **Business question:** Does the cheque register reconcile to the clearing and discounting accounts,
  and what explains each difference?
- **Grain:** One row per reconciliation line or unexplained difference.
- **Parameters:** Legal entity, bank account, period end, currency.
- **Columns:** Reconciliation item, register amount, ledger amount, difference, explanation,
  instrument reference, status, preparer, reviewer.
- **Totals:** Register, ledger, and difference totals.
- **Drill-down:** Cheque, clearing event, journal.
- **Recipients:** PDC administrator, treasury, finance, internal audit.
- **Reconciliation purpose:** The primary control that the register and the ledger agree.

#### PDC-RPT-014 — Custody Count Variance

- **Business question:** What did each count find, and which variances remain unresolved?
- **Grain:** One row per count, with a line per variance.
- **Parameters:** Location, date range, status, variance threshold.
- **Columns:** Count reference, location, count date, counted by, witness, expected and counted count
  and amount, variance, status, adjustment reference, approval.
- **Totals:** Variance count and amount by location.
- **Drill-down:** Count lines and custody movements.
- **Recipients:** Custodian, treasury, internal audit, finance.
- **Reconciliation purpose:** Proves the physical holdings equal the register and that variances are
  approved.

#### PDC-RPT-015 — Cheque Stock and Sequence

- **Business question:** Which cheque books are active, which numbers are unused, and are there gaps?
- **Grain:** One row per cheque book, with a line per number range.
- **Parameters:** Bank account, status, date range, gap flag.
- **Columns:** Book reference, series, first and last number, next number, used count, unused count,
  gaps, custodian, status, issue and exhaustion dates.
- **Totals:** Books, numbers issued, numbers unused, and gaps.
- **Drill-down:** Issued cheques from the book.
- **Recipients:** Treasury, ACP, internal audit.
- **Reconciliation purpose:** Detects unrecorded or missing issued cheques.

#### PDC-RPT-016 — PDC Lifecycle Audit Trail

- **Business question:** Who changed which cheque, when, why, and with what evidence?
- **Grain:** One row per lifecycle event.
- **Parameters:** Cheque, party, date range, event type, actor, status.
- **Columns:** Event sequence, cheque, event type, from and to status, actor, role, timestamp, reason,
  evidence, journal, payload summary.
- **Totals:** Event count by type and actor.
- **Drill-down:** Cheque, journal, custody movement, approval.
- **Recipients:** Internal audit, compliance, PDC administrator.
- **Reconciliation purpose:** The evidence base for the audit trail and the period certification.

#### PDC-RPT-017 — Cancellation and Stop Payment Register

- **Business question:** Which cheques were cancelled or stopped, why, and was the release complete?
- **Grain:** One row per cancellation or stop payment.
- **Parameters:** Date range, direction, reason, status, bank acknowledgement.
- **Columns:** Cheque number, party, amount, action, reason, requested by, approved by, effective
  date, bank acknowledgement, custody release, accounting release, status.
- **Totals:** Count and amount by action and status.
- **Drill-down:** Cheque and bank acknowledgement.
- **Recipients:** Treasury, ACP, internal audit.
- **Reconciliation purpose:** Confirms no cancelled or stopped cheque was later paid without an
  approved reinstatement.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Capability pair | Rule | Reason |
|---|---|---|
| Register a cheque / accept it into custody | The same actor may not do both when the legal entity requires separation. | Prevents an unrecorded instrument from entering custody. |
| Custody / deposit batch preparation | The custodian may not approve and submit a deposit batch alone above the threshold. | Prevents removal of an instrument without a second control. |
| Deposit preparation / bank confirmation | The preparer may not also confirm the bank outcome. | Prevents a fictitious clearing. |
| Bounce recording / reinstatement approval | The actor recording a bounce may not approve the write-off of the resulting balance. | Prevents concealment of a loss. |
| Cancellation request / cancellation approval | The requester may not approve. | Prevents unauthorised release of an obligation. |
| Replacement request / replacement approval | The requester may not approve. | Prevents substitution that hides a shortfall. |
| Discounting request / discounting approval | The treasury preparer may not approve the discount or the recourse classification. | Prevents uneconomic financing and hidden liability. |
| Party blacklist change / new cheque acceptance | The actor who blocks a party may not override the block alone. | Prevents collusion. |
| Count / count sign-off | The counter may not be the sole sign-off when a variance exceeds the threshold. | Preserves independent evidence. |
| Reconciliation preparation / sign-off | The preparer may not sign off the reconciliation. | Preserves independent review. |

### 9.2 Approval Matrix

| Action | Threshold or condition | Approver | Evidence |
|---|---|---|---|
| Backdated cheque registration | Any cheque date before registration | Finance Approver | Reason, approval reference, exception report. |
| Duplicate override | Any duplicate | Finance Approver | Existing cheque, reason, override reference. |
| Single-cheque limit override | Above the configured limit | Finance Approver | Limit, amount, reason. |
| Exposure limit override | Above the party limit | Credit Controller and Finance Approver | Temporary limit, expiry, reason. |
| Blacklist override | Party `Blocked` | Credit Controller and Finance Approver | One-time amount, reason, expiry. |
| Cancellation | Any cheque | Finance Approver | Reason, custody release, accounting release. |
| Replacement | Any replacement | Finance Approver | Old/new link, cash difference, fee. |
| Stop payment | Any issued cheque | Finance Approver | Reason, bank acknowledgement. |
| Endorsement | Above the configured threshold | Finance Approver | Endorsee, recourse, payable reference. |
| Discounting or pledge | Any discount or pledge | Finance Approver and Treasurer | Bank offer, recourse, proceeds, liability. |
| Bounce fee waiver | Any waiver | Finance Approver | Fee, reason, party impact. |
| Count variance adjustment | Above the configured threshold | Finance Approver and Internal Auditor | Count, witness, adjustment. |
| Reconciliation sign-off | Every period | Finance Approver, independent of preparer | Reconciliation, difference evidence. |
| Recognition policy change | Any change | PDC Administrator and Finance Approver | Effective date, policy, impact. |
| Jurisdiction rule change | Any change | PDC Administrator and Compliance Officer | Jurisdiction, effective date, source. |

### 9.3 Audit Trail

1. Every cheque status change creates an immutable `ChequeLifecycleEvent` with actor, role,
   timestamp, reason, evidence reference, and journal identifier.
2. Every custody movement creates an immutable `CustodyMovement`; corrections are new movements with
   a reason, never edits.
3. Every approval stores the policy, the approver, the decision, the timestamp, and the evidence.
4. Every journal acceptance stores the GNL journal identifier, the source event identifier, and the
   acceptance time.
5. A posted or terminal cheque is never edited; corrections are reversals, replacements, or new
   instruments.
6. The audit trail is readable by internal audit and compliance for the retention period, including
   after a cheque is archived.

### 9.4 Reconciliation and Period Controls

| Control | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Register held total vs `PDC_CHEQUE_IN_HAND` | Daily and period end | Zero | Identify the instrument; correct the register or post the adjustment. |
| Deposited uncleared vs `PDC_RECEIVED_CLEARING` | Daily and period end | Zero | Match by cheque and bank reference; record the bank advice. |
| Endorsed outstanding vs `PDC_ENDORSEMENT_CLEARING` | Each endorsement and period end | Zero | Confirm ACP settlement and, under `AT_DEPOSIT`/`AT_CLEARANCE`, ACR collection; investigate a residual. |
| Discounting liability vs `PDC_DISCOUNTING_LIABILITY` | Each discount and period end | Zero | Reconcile the discounting register; correct the liability. |
| Issued outstanding vs `PDC_ISSUED_CLEARING` | Daily and period end | Zero | Match issued cheques to ACP payments and bank advice. |
| Custody count vs register | Scheduled and surprise | Zero count; amount tolerance configured | Investigate, witness, adjust with approval. |
| Bank statement vs clearing account | Each statement cycle | Zero at sign-off | Carry reconciling items; age and escalate. |
| PDC certification vs GNL control balances | Period end | Zero | Reject certification; post or defer the event. |

**Period controls:** The PDC period close follows the sequence in PDC-PROC-007. A period may not be
certified while an event with an accounting consequence is unposted. A late return after the period
close is posted in the first open period with an adjustment reference and Finance Approver approval.
Reopening a certified period requires the Finance Approver and a documented reason; the original
certification remains in the history.

### 9.5 Compliance and Retention

1. Jurisdiction rules are configuration with a jurisdiction code, rule type, value, effective dates,
   and source reference. They are not legal advice and do not replace local counsel.
2. A rule that changes the holding, presentation, or notice period applies only from its effective
   date; a cheque uses the rule active on its cheque date.
3. Retention follows the jurisdiction rule and the legal-entity policy, with a default of ten years
   for cheque records, lifecycle events, custody evidence, and reconciliations.
4. A legal hold suspends destruction for the named party, cheque, or period; the hold is recorded with
   authority, scope, and release.
5. Personal data on a cheque is limited to the party name, drawer name, and masked account; the full
   account number is not stored when a masked value is sufficient.
6. The module preserves bank advices, bounce reasons, notices, approvals, and reconciliation evidence
   as business records.
7. A jurisdiction-specific holding restriction, security-cheque prohibition, or notice requirement is
   applied only through an active rule; the module never asserts a universal legal rule.

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| PDC-CFG-001 | Received recognition point | enum | `AT_CLEARANCE` | `AT_RECEIPT`, `AT_DEPOSIT`, `AT_CLEARANCE` | Legal entity | Determines when the receivable is settled and the cheque enters the balance sheet. | From effective date; snapshotted per cheque. |
| PDC-CFG-002 | Issued recognition point | enum | `AT_REGISTRATION` | `AT_REGISTRATION`, `AT_PRESENTATION` | Legal entity | Determines when ACP reclassifies the payable to issued clearing. | From effective date. |
| PDC-CFG-003 | Holding period days | integer | 0 | 0–365 | Legal entity, direction | Extends maturity beyond the cheque date when the business holds the instrument. | From effective date. |
| PDC-CFG-004 | Deposit lead banking days | integer | 2 | 0–10 | Legal entity, bank account | Sets how early a cheque is prepared for deposit. | Immediate. |
| PDC-CFG-005 | Banking-day convention | enum | `FORWARD` | `FORWARD`, `BACKWARD` | Legal entity, jurisdiction | Chooses the direction of the holiday adjustment. | From effective date. |
| PDC-CFG-006 | Banking calendar | string | `AE-SAT-SUN` | Configured calendar | Legal entity, bank | Supplies weekends and holidays. | Immediate. |
| PDC-CFG-007 | Deposit cut-off time | time | 10:00 | 00:00–23:59 | Bank account | Deposits after the cut-off move to the next banking day. | Immediate. |
| PDC-CFG-008 | Maximum deposit batch size | integer | 25 | 1–500 | Bank account | Caps the number of cheques in one deposit. | Immediate. |
| PDC-CFG-009 | Duplicate window days | integer | 365 | 30–3,650 | Legal entity | Defines how far back duplicate detection looks. | Immediate. |
| PDC-CFG-010 | Maximum single cheque amount | money | 1,000,000.00 | 0–100,000,000 | Legal entity, currency | Blocks or overrides a large cheque. | From effective date. |
| PDC-CFG-011 | Maximum party exposure | money | 250,000.00 | 0–100,000,000 | Legal entity, party, direction | Limits the un-cleared cheque value per party. | From effective date. |
| PDC-CFG-012 | Blacklist bounce threshold | integer | 3 | 1–20 | Legal entity, direction | Moves a party to `Blocked` at the threshold. | Immediate. |
| PDC-CFG-013 | Watch bounce threshold | integer | 1 | 1–20 | Legal entity, direction | Moves a party to `Watch` at the threshold. | Immediate. |
| PDC-CFG-014 | Require jurisdiction rule | bool | true | true, false | Legal entity | Blocks registration when no rule is active. | Immediate. |
| PDC-CFG-015 | Presentation window months | integer | 6 | 1–24 | Jurisdiction | Default stale-date window used when the active jurisdiction rule does not state a value. | From effective date. |
| PDC-CFG-016 | Early presentation days | integer | 0 | 0–10 | Jurisdiction, bank | Default early-presentation days used when the active jurisdiction rule permits early presentation and does not state a value. | From effective date. |
| PDC-CFG-017 | Bounce notice days | integer | 2 | 0–30 | Legal entity, jurisdiction | Sets the party notice deadline. | Immediate. |
| PDC-CFG-018 | Re-presentation limit | integer | 2 | 0–5 | Legal entity, bank | Caps re-presentation attempts. | Immediate. |
| PDC-CFG-019 | Count variance threshold | money | 1,000.00 | 0–1,000,000 | Legal entity, location | Requires independent sign-off above the threshold. | Immediate. |
| PDC-CFG-020 | Reconciliation tolerance | money | 0.00 | 0–100 | Legal entity | Allows a documented rounding tolerance; default zero. | Immediate. |
| PDC-CFG-021 | Discount day-count basis | enum | `ACTUAL_360` | `ACTUAL_360`, `ACTUAL_365` | Legal entity, bank | Changes the discount charge. | From effective date. |
| PDC-CFG-022 | Discount recourse default | enum | `WITH_RECOURSE` | `WITH_RECOURSE`, `WITHOUT_RECOURSE` | Legal entity, bank | Sets the default recourse classification. | From effective date. |
| PDC-CFG-023 | Bounce administration fee | money | 100.00 | 0–10,000 | Legal entity, currency | Fee charged to the party on a bounce. | From effective date. |
| PDC-CFG-024 | Replacement fee | money | 100.00 | 0–10,000 | Legal entity, currency | Fee charged on a replacement. | From effective date. |
| PDC-CFG-025 | Rate age limit days | integer | 1 | 0–30 | Legal entity, currency | Rejects a rate older than the limit. | Immediate. |
| PDC-CFG-026 | Allow backdated cheque | bool | false | true, false | Legal entity | Permits a past cheque date with approval. | Immediate. |
| PDC-CFG-027 | Allow partial endorsement | bool | false | true, false | Legal entity, direction | Permits endorsing part of a cheque amount; the remainder stays on the cheque. | Immediate. |
| PDC-CFG-028 | Funding horizon days | integer | 14 | 1–90 | Legal entity, bank account | Sets the forward window for the issued-cheque funding forecast. | Immediate. |

## 11. Edge Cases and Error Handling

1. **Partial clearing.** The bank pays part of the cheque. The paid part is cleared and the unpaid part
   is dishonoured; the receivable is reinstated only for the unpaid part (PDC-ALG-005, PDC-BR-024).
2. **Late return after clearing.** A cheque is returned after it was marked cleared, within the
   late-return window. The return is accepted only with approval and evidence; the clearing is
   reversed and the cheque becomes `Bounced` (PDC-SM-001).
3. **Cheque presented before its date.** Rejected with PDC-E-010 unless the jurisdiction rule permits
   early presentation; the deposit batch line is removed and the cheque returns to `Held`.
4. **Stale cheque.** The cheque is blocked from deposit and reported; an approved bank-acceptance
   exception is required to present it (PDC-FR-016).
5. **Lost cheque found later.** The cheque returns to `Held` only with Finance Approver approval, a new
   custody acceptance, and a closure of the incident record (PDC-FR-011).
6. **Duplicate cheque number from a different drawer account.** The duplicate rule is scoped to the
   bank and drawer account; a different account is not a duplicate but is flagged for review.
7. **Cheque amount in words differs from figures.** The instrument is rejected or held for
   verification; the bank's rejection reason `AMOUNT_MISMATCH` is recorded if it is presented.
8. **Bank charge without advice.** The charge is blocked with PDC-E-016 until the bank reference or
   advice is attached.
9. **Settlement cheque returned after the invoice was written off.** The reinstatement reopens the
   invoice or creates a recovery item according to ACR policy; PDC records the dishonour and the party
   claim.
10. **Non-recourse discount dishonoured.** PDC records the bank outcome as a memo event and does not
    raise a party claim; the loss is borne by the bank under the non-recourse terms.
11. **Replacement with a cash difference.** The old amount must equal the new amount plus the cash
    difference; a fee is separate (PDC-CALC-007).
12. **Replacement against a cleared cheque.** Rejected with PDC-E-019; the cleared cheque is terminal
    unless a late return is approved.
13. **Endorsement of a pledged cheque.** Rejected with PDC-E-024 until the pledge is released.
14. **Partial endorsement.** Rejected with PDC-E-022 unless partial endorsement is explicitly enabled;
    the default is full amount.
15. **Security cheque presented by mistake.** Rejected with PDC-E-011; the cheque must be converted
    with approval first.
16. **Custody count with an unreadable identifier.** The instrument is listed as unidentified, the
    count is `Variance`, and the custodian investigates before sign-off.
17. **Bank account closed between registration and deposit.** The deposit is rejected; the cheque
    remains `Held` and the cashier selects another account or returns the cheque.
18. **Peer unavailable at the recognition point.** The event is `Instructed` or `Local`, the actor is
    informed, and the export queue retains the instruction (PDC-FR-051).
19. **Period closed at the moment of posting.** The journal is rejected with `GNL-E-009`; the event
    remains unposted and appears in the period certification.
20. **Leap day and month-end.** Maturity and stale-date calculations clamp to the target month's last
    day; the adjustment reason is recorded (PDC-CALC-001, PDC-CALC-012).
21. **Issued cheque exceeds available funds.** The funding forecast raises an alert; the cheque is not
    automatically cancelled, but the Treasury Cashier must fund the account, reschedule, or stop the
    cheque (PDC-FR-042).
22. **Stop payment after clearing.** Rejected with PDC-E-021; the cleared status is reported and a late
    return or recovery process applies.
23. **FX rate missing at clearing.** The bank posting is blocked with PDC-E-029; the cheque remains
    `Deposited` and the event is retried when a rate is approved.
24. **Local open item over-allocation.** Rejected with PDC-E-030; the allocation is clamped to the
    outstanding amount and the excess remains unapplied.
25. **Export replayed after import.** The peer returns the original results; no duplicate application
    or reinstatement is created (PDC-FR-051).

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. Each legal entity has one primary ledger for PDC postings; secondary or statutory ledgers are out of
   scope for this version.
2. A cheque is a single-currency instrument; cross-currency application requires an explicit
   conversion by ACR or ACP and is not performed by PDC.
3. The business can supply a banking calendar per bank and jurisdiction; when it cannot, the local PDC
   calendar is used and marked `LOCAL_CALENDAR`.
4. ACR and ACP expose open-item views and application interfaces; when they do not, the local snapshot
   mode is used.
5. Cheque stock is physically controlled and the numbers are pre-printed; the module does not print
   cheque layouts.
6. Bank advices are available as business documents (advice, statement line, or confirmation) and are
   the evidence for clearing, charges, and dishonour.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| PDC-OQ-001 | The GNL purpose catalog originally listed four PDC purposes but not `PDC_CHEQUE_IN_HAND`, `PDC_ENDORSEMENT_CLEARING`, `PDC_FEE_INCOME`, or the local receivable/payable purposes. | `AT_RECEIPT` and endorsement postings could not be accepted until the purposes were mapped. | Resolved in the 1.0.0 baseline: GNL §7.2 and its purpose catalog now accept the additional PDC purposes. Keep this as a change-control check when either side is revised. |
| PDC-OQ-002 | The GNL source registration originally listed five PDC document types; PDC also needs registration, replacement, cancellation, return, charge, and FX types. | Journals with the additional types could be rejected as unregistered. | Resolved in the 1.0.0 baseline: GNL's PDC source registration now includes registration, replacement, cancellation, return, fee, and FX document types. |
| PDC-OQ-003 | ACR originally allowed its own `ON_RECEIPT` cheque basis only when PDC was absent. | A joint `AT_RECEIPT` mode where ACR posts the party side and PDC posts the instrument side needed an explicit agreement. | Resolved in the 1.0.0 baseline: ACR's `AT_RECEIPT` basis now posts `Dr PDC_CHEQUE_IN_HAND / Cr AR_TRADE` at registration and no entry at clearance, while PDC posts the deposit, clearing, and bank legs. The joint mode is defined in ACR §7.6.3.1 and PDC §7.1.8. |
| PDC-OQ-004 | Whether a discount with recourse is a secured borrowing or a sale depends on the applicable accounting standard and the transfer terms. | The liability model and derecognition differ; discounting a cheque that is not yet recognized has no asset to derecognize. | Obtain an accounting policy decision per legal entity; this version permits discounting only under `AT_RECEIPT` and uses pledging or a bank facility under `AT_DEPOSIT`/`AT_CLEARANCE`. Extending discounting to those policies needs a derecognition hand-off with ACR. |
| PDC-OQ-005 | The enforceability of holding a cheque beyond its date, and the treatment of security cheques, vary by jurisdiction and change over time. | A universal rule would be wrong and could create legal risk. | Maintain jurisdiction rules with legal review, effective dates, and source references; do not hard-code a legal conclusion. |
| PDC-OQ-006 | Bank statement matching for PDC clearing may be performed by CSB or prepared by PDC. | Duplicate reconciliation effort or a control gap. | PDC prepares the register-to-clearing reconciliation and supplies it to CSB; CSB signs off the bank statement reconciliation. |
| PDC-OQ-007 | Retention periods differ by jurisdiction and legal entity. | Premature destruction or excessive storage. | Set the default to ten years and require a jurisdiction rule for any different period. |
| PDC-OQ-008 | Partial endorsement is disabled by default but some businesses need it. | A business requirement may be blocked. | Keep the default full amount; enable partial endorsement only with an approved policy and a clear recourse allocation. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| # | Source | Publisher | URL | Accessed | What it informed |
|---|---|---|---|---|---|
| S1 | Post Dated Cheque Entry | ERPNext Documentation (Frappe) | https://docs.frappe.io/erpnext/post-dated-cheque-entry | 2026-12-06 | Future-dated cheque handling, reference date versus posting date, clearing-account workflow, dishonour reversal, and the separation between recognition and bank clearance. |
| S2 | Processing Post Dated Cheques, Oracle FLEXCUBE CASA chapter 14 | Oracle | https://docs.oracle.com/cd/G52361_01/RHTML/CASA/Responsive%20HTML5/CASA/CASA12_PDC/CASA12_PDC.htm | 2026-12-06 | PDC booking, initiation, liquidation, cancellation, reversal, contingent entries, holiday treatment, drawer blacklisting, cheque location, discounting and purchase. |
| S3 | UAE Cheque Deadlines and Recovery | Dr. Hassan Elhais, Professional Lawyer | https://www.professionallawyer.me/legal-articles/civil-law/uae-cheque-deadlines-recovery | 2026-12-06 | The six-month presentation period, the date on the cheque, the survival of the underlying debt, partial payment, and the need to treat jurisdiction rules as dated configuration rather than universal law. |
| S4 | Accounts receivable discounted | Steven Bragg, AccountingTools | https://www.accountingtools.com/articles/accounts-receivable-discounted | 2026-12-06 | Discounting at a reduction from face value and the distinction between sale with recourse and without recourse, including the liability recognition. |

**Access note:** Each URL above was opened on 2026-12-06. The official UAE legislation portal and the
Central Bank of the UAE ICCS page returned bot-protection responses during this authoring session and
are therefore not listed as opened sources; the jurisdiction statements above rely on the secondary
legal commentary S3 and are marked as configuration, not as legal advice.

### 13.2 Derivation Notes

**Sourced (S) statements:**

- S1: A post-dated cheque is recorded before its deposit date; the posting date controls the ledger
  and the reference date records the cheque date; a clearing account is used when settlement is
  recognized only after the bank clears.
- S1: A dishonoured cheque is reversed or cancelled so that the invoice becomes outstanding again,
  and bank charges are recorded separately.
- S2: PDCs have booking, initiation, liquidation, cancellation, and reversal events; contingent entries
  may be passed at initiation; the holiday treatment can move the liquidation date forward or backward.
- S2: A drawer can be blacklisted after a configured number of returned cheques; the cheque location is
  recorded for reporting; discounting and purchase are separate operations.
- S3: Under the cited UAE law, a cheque is payable on the date shown and cannot be presented before it;
  the presentation period runs from the cheque date; accepting a cheque does not by itself replace the
  original debt.
- S4: Discounting a receivable provides cash at a reduction from face value; the accounting differs
  depending on whether the transfer is with or without recourse, and a liability is recorded when the
  seller remains liable.

**Derived (D) statements:**

- The three recognition points (`AT_RECEIPT`, `AT_DEPOSIT`, `AT_CLEARANCE`) and their posting split
  between ACR/ACP and PDC are this project's business analysis, not a vendor rule.
- The `PDC_CHEQUE_IN_HAND`, `PDC_RECEIVED_CLEARING`, `PDC_ENDORSEMENT_CLEARING`, and
  `PDC_DISHONOURED` account structure is derived from the need to reconcile held, deposited, endorsed,
  and dishonoured instruments separately.
- The custody model, count variance, dual control, and lost-cheque procedure are derived from general
  internal-control practice for negotiable instruments.
- The maturity and deposit date calculations, including the clamp to the earliest presentable date and
  the forward adjustment, are derived from the need to avoid presenting before the cheque date and to
  land on a banking day.
- The discounting formula and the worked examples are derived arithmetic using the stated day-count
  basis; the choice of basis is configuration.
- The replacement conservation rule, the exposure formula, the funding gap, and the reconciliation
  equations are derived business analysis.
- The event names, statuses, account purposes, and interface identifiers follow the project's shared
  vocabulary and are restated locally.
- The jurisdiction rules are configuration because the sources describe specific legal systems and
  change over time; no rule in this specification is presented as universal law.

## Appendix A. Requirement Index

| FR | Title | Priority | Section |
|---|---|---|---|
| PDC-FR-001 | Register a received cheque | Must | 3.1 |
| PDC-FR-002 | Register an issued cheque | Must | 3.1 |
| PDC-FR-003 | Validate cheque date, maturity, and deposit date | Must | 3.1 |
| PDC-FR-004 | Detect duplicate cheques | Must | 3.1 |
| PDC-FR-005 | Validate party, bank, and drawer account | Must | 3.1 |
| PDC-FR-006 | Enforce cheque limits, exposure, and blacklist | Must | 3.1 |
| PDC-FR-007 | Apply jurisdiction rules at registration | Must | 3.1 |
| PDC-FR-008 | Accept a cheque into custody | Must | 3.2 |
| PDC-FR-009 | Record custody movements and acknowledgements | Must | 3.2 |
| PDC-FR-010 | Perform a physical cheque count | Should | 3.2 |
| PDC-FR-011 | Handle a lost or missing cheque | Must | 3.2 |
| PDC-FR-012 | Control issued cheque stock and sequences | Must | 3.2 |
| PDC-FR-013 | Calculate maturity and deposit dates | Must | 3.3 |
| PDC-FR-014 | Maintain the maturity schedule and reminders | Must | 3.3 |
| PDC-FR-015 | Re-present a bounced cheque | Should | 3.3 |
| PDC-FR-016 | Identify overdue and stale cheques | Must | 3.3 |
| PDC-FR-017 | Apply a received cheque to ACR open items | Must | 3.4 |
| PDC-FR-018 | Apply an issued cheque to ACP open items | Must | 3.4 |
| PDC-FR-019 | Apply at the configured recognition point | Must | 3.4 |
| PDC-FR-020 | Handle partial application and unapplied amounts | Must | 3.4 |
| PDC-FR-021 | Build a deposit batch | Must | 3.5 |
| PDC-FR-022 | Submit a deposit batch and record bank acceptance | Must | 3.5 |
| PDC-FR-023 | Record clearing outcomes, including partial clearing | Must | 3.5 |
| PDC-FR-024 | Manage uncleared and returned items | Should | 3.5 |
| PDC-FR-025 | Record bank charges and recoverable costs | Should | 3.5 |
| PDC-FR-026 | Record a bounce with reason and evidence | Must | 3.6 |
| PDC-FR-027 | Reinstate the open item and reverse the application | Must | 3.6 |
| PDC-FR-028 | Record bounce fees and recoverable charges | Should | 3.6 |
| PDC-FR-029 | Notify the party and refer to dunning or collection | Must | 3.6 |
| PDC-FR-030 | Update the party cheque profile after a bounce | Should | 3.6 |
| PDC-FR-031 | Replace a cheque | Must | 3.7 |
| PDC-FR-032 | Cancel a cheque | Must | 3.7 |
| PDC-FR-033 | Return a cheque to the party | Must | 3.7 |
| PDC-FR-034 | Place a stop payment on an issued cheque | Must | 3.7 |
| PDC-FR-035 | Lift or expire a stop payment | Should | 3.7 |
| PDC-FR-036 | Endorse a received cheque | Should | 3.8 |
| PDC-FR-037 | Manage the endorsed cheque lifecycle | Should | 3.8 |
| PDC-FR-038 | Discount a received cheque | Should | 3.9 |
| PDC-FR-039 | Settle the discounting liability at maturity | Should | 3.9 |
| PDC-FR-040 | Handle recourse on a discounted cheque | Should | 3.9 |
| PDC-FR-041 | Pledge a cheque as security | Could | 3.9 |
| PDC-FR-042 | Monitor issued cheque funding | Should | 3.10 |
| PDC-FR-043 | Record issued cheque clearing and partial payment | Must | 3.10 |
| PDC-FR-044 | Maintain the party cheque profile | Should | 3.11 |
| PDC-FR-045 | Calculate and report party cheque exposure | Must | 3.11 |
| PDC-FR-046 | Block or unblock a party for cheque acceptance | Must | 3.11 |
| PDC-FR-047 | Reconcile the cheque register to clearing accounts | Must | 3.12 |
| PDC-FR-048 | Certify the PDC subledger at period close | Must | 3.12 |
| PDC-FR-049 | Recognise realized exchange differences on clearing and dishonour | Should | 3.13 |
| PDC-FR-050 | Maintain local open-item snapshots | Must | 3.14 |
| PDC-FR-051 | Export application and lifecycle instructions for later completion | Must | 3.14 |

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Application basis / recognition point | The point at which the receivable or payable is settled: at receipt, at deposit, or at clearance. |
| Banking day | A day on which the relevant bank and clearing system process cheques, excluding weekends and configured holidays. |
| Blacklist | A party status that blocks new cheque acceptance or issuance, or requires an approved override. |
| Bounce | A bank's refusal to pay a cheque in full, with a reason code and usually a bank charge. |
| Cheque date | The date written on the cheque as its date of issue; the cheque is not payable before it unless a jurisdiction rule permits early presentation. |
| Cheque exposure | The functional-currency value of a party's held, deposited, endorsed, and recourse-discounted cheques. |
| Clearing | The bank process that presents a cheque to the drawee bank and returns a paid, partially paid, or unpaid result. |
| Clearing account | A PDC-controlled GNL account that holds cheque value between recognition and bank settlement or endorsement settlement. |
| Custody | Business control over the physical or digital instrument, expressed as a location, a custodian, and a movement history. |
| Cut-off | The latest time on a banking day at which a deposit is accepted for that day's clearing. |
| Deposit batch | A group of received cheques presented to one bank account on one deposit date under one deposit slip. |
| Deposit date | The business date on which a received cheque is included in a deposit batch and presented to the bank. |
| Discounting | The financing or sale of a received cheque to a bank before maturity in exchange for net proceeds. |
| Dishonour | A bank's refusal to pay a cheque; synonymous with bounce in this specification. |
| Drawer | The person or entity that signs the cheque and orders the bank to pay. |
| Drawee | The bank on which the cheque is drawn and which is ordered to pay. |
| Endorsement | The transfer of a received cheque to a third party by signing it over. |
| Endorsee | The party to whom a cheque is endorsed. |
| Held | A cheque in controlled custody and not yet presented. |
| Local open item | A PDC-owned snapshot of an external document and its outstanding amount, used when ACR or ACP is absent. |
| Maturity date | The date on which the cheque becomes payable and may be presented. |
| Open item | An unpaid invoice, credit note, liability, or other balance to which a cheque is applied. |
| Partial clearing | A clearing outcome in which the bank pays part of the cheque amount and returns the remainder. |
| PDC | Post-dated cheque; a cheque dated later than its receipt or issue date. |
| Pledge | The use of a cheque as security without transferring ownership. |
| Recourse | The right of a bank or endorsee to recover the cheque amount from the business if the drawer does not pay. |
| Replacement | A new cheque issued in place of an existing cheque and linked to it. |
| Return | The release of an instrument back to the party after dishonour or by agreement. |
| Security cheque | A cheque held as security or a guarantee rather than for immediate settlement. |
| Stale cheque | A cheque presented after the jurisdiction's presentation window from its cheque date. |
| Stop payment | An instruction to the drawee bank not to pay an issued cheque. |

## Appendix C. Standalone Build Checklist

A team building this module with no other module implementation needs the following kit.

### C.1 Owned data to build

- [ ] `Cheque`, `ChequeBook`, `ChequeLifecycleEvent`, `ChequeAllocation`, `CustodyMovement`.
- [ ] `DepositBatch`, `DepositBatchLine`, `ClearingEvent`, `BounceEvent`.
- [ ] `Replacement`, `Endorsement`, `Discounting`, `StopPayment`, `Cancellation`.
- [ ] `PartyChequeProfile`, `MaturitySchedule`, `PDCReconciliation`, `ChequeCount`, `LocalOpenItem`,
  `JurisdictionRule`.
- [ ] The lifecycle transitions in PDC-SM-001 to PDC-SM-007 and the invariants in §2.5.

### C.2 Stubs to build

- [ ] GNL journal stub: balanced journals, deterministic IDs, open/closed periods, purpose map, duplicate
  rejection, control-movement check.
- [ ] GNL period inquiry stub: open and closed periods and unmapped purposes.
- [ ] ACR stub: customer open items, apply and reverse operations, deterministic application IDs.
- [ ] ACP stub: supplier open items, issued cheque registration, clearing, bounce, and endorsement
  operations.
- [ ] CSB stub: deposit and clearing instructions, manual clearing and bounce actions.
- [ ] MCR stub: currency pairs, rate types, dates, published status, manual rate entry.
- [ ] Party and bank master stubs with active and blocked records.
- [ ] Banking calendar stub with weekends and holidays.

### C.3 Test data

- [ ] A customer cheque of 15,000.00 USD dated 2027-01-15 and a EUR 10,000.00 cheque at 1.0850.
- [ ] A supplier cheque of 25,000.00 USD with an active cheque book numbered 100001–100050.
- [ ] Open items of 9,000.00 and 8,000.00 USD for one customer and 20,000.00 and 10,000.00 USD for one
  supplier.
- [ ] A deposit batch of three cheques totaling 15,000.00 USD and a partial clearing of 7,000.00 paid
  against 12,000.00.
- [ ] A bounce with a 150.00 bank charge and a 100.00 administration fee.
- [ ] A discount of 20,000.00 USD at 9.5% for 62 days on an actual/360 basis.
- [ ] A replacement of 10,000.00 by 9,500.00 plus 500.00 cash and a 100.00 fee.
- [ ] A banking calendar with the 2027-02-02 and 2027-02-04 holidays used in the examples.

### C.4 Acceptance order

1. Configuration and jurisdiction rules.
2. Registration, validation, duplicate, limits, and custody.
3. Maturity and deposit scheduling.
4. Application to local open items and to the ACR/ACP stubs.
5. Deposit batch, clearing, partial clearing, and reconciliation.
6. Bounce, reinstatement, charges, notice, and profile update.
7. Replacement, cancellation, return, and stop payment.
8. Endorsement and discounting.
9. Issued cheque funding and clearing.
10. Period certification, reports, and the full contract test suite in §7.8.

### C.5 Out of scope for the standalone build

- Invoice creation, credit control, dunning engine, and customer statements.
- Supplier payment proposal, payment execution, and withholding.
- Bank statement import, bank reconciliation sign-off, and bank interest.
- Rate publication, revaluation, and translation.
- Chart of accounts, period close, and financial statements.
- Cheque printing layout and bank connectivity.

### C.6 Completion criteria

- [ ] All 51 functional requirements pass their acceptance criteria against the stubs.
- [ ] Every journal example in §7.6.5 balances, and every emitted journal uses a mapped purpose.
- [ ] Every published event has a payload, an ordering key, and duplicate behavior.
- [ ] Every optional peer can be removed and the degraded mode in §7.7 still works.
- [ ] The register-to-clearing reconciliation reaches zero for the test data.
- [ ] A reviewer with only this file can answer the five self-containment questions in §7.1.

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

**Global data in this module:** the bank directory may be global reference data; cheques, custody, deposits, and clearing records are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| Cheque | `(tenant_id, legal_entity_id, direction, drawee_bank_id, drawer_account, cheque_number)` |
| DepositBatch | `(tenant_id, bank_account_id, batch_number)` |
| Replacement | `(tenant_id, old_cheque_id, replacement_number)` |
| PartyChequeProfile | `(tenant_id, party_id, direction)` |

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

