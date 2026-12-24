# Module Briefs — Authoring Guidance and Coverage Checklists

**Version:** 1.0.0  
**Status:** Informative guidance for authors; not normative for implementers  
**Last updated:** 2026-12-06

> Each brief states the business mission, the actors, the capabilities a complete specification
> should cover, the key data and algorithms, the interfaces to define locally, independence notes,
> and common pitfalls. The checklists are **minimum coverage**, not a template to fill mechanically.
> Authors must derive requirements from business needs and public non-code sources, resolve
> contradictions, and mark jurisdiction-specific rules as configuration. Do not pad; do not omit a
> capability merely because it is complex.

**Target profile per module:** 30–55 functional requirements, 12–25 owned entities, 6–12 algorithms,
10–20 reports, 8–20 configuration parameters, 10–25 business errors, 3–6 real public sources.
Specifications below this profile are usually incomplete; above it is acceptable when the domain
justifies it.

---

## 1. General Ledger (GNL)

### Mission
Be the single accounting source of truth: maintain the chart of accounts and dimensions, accept
journals from all sources, enforce period and posting rules, allocate and close, and produce
statutory and management statements that reconcile to subledgers.

### Primary Actors
General ledger accountant, financial controller, cost accountant, treasury accountant, CFO,
internal/external auditor, financial systems administrator (business configuration role), subsidiary
accountant.

### Capabilities to Cover at Minimum
1. **Ledger and book setup** — primary, secondary, tax, statutory, and management ledgers; chart of
   accounts; account types and natural balances; control accounts; blocked accounts; effective-dated
   account changes; account purpose mapping.
2. **Fiscal calendar and periods** — fiscal year variants, 12/13-period calendars, adjustment
   periods, period statuses (`Future`, `Open`, `SoftClosed`, `Closed`, `PermanentlyClosed`), open/close
   authority, reopening with evidence, period-status communication to posters.
3. **Manual journals** — multi-line, debit/credit, transaction currency and rate, dimensions,
   partner, tax code, attachments, memo, source reference; draft/submit/approve/post; journal
   templates; reversing journals; accrual and deferral entries; statistical/memo accounts.
4. **Journal acceptance from subledgers** — contract for inbound journals, source-event identity,
   idempotency, control-account validation, rejection with business errors, replay, reconciliation of
   subledger events to journals, handling of late/duplicate events.
5. **Recurring journals** — frequency, start/end, next run, variable amounts, auto-reverse, generated
   journal traceability, missed-run handling, changes to templates.
6. **Allocations and distributions** — cost allocation by fixed percentage, driver/statistical basis,
   step-down and reciprocal allocation, allocation bases, iterative runs, rounding and residual,
   reversal, run evidence.
7. **Accruals and deferrals** — prepaid expense and deferred revenue schedules, period spreading,
   reversal on schedule, early termination, adjustment.
8. **Intercompany accounting** — due-to/due-from pairs, intercompany journal balancing, matching,
   elimination, transfer pricing markup, settlement, out-of-balance handling. Keep consolidation
   beyond eliminations out of scope.
9. **Reclassification and correction** — reclassification journals, prior-period adjustments,
   correction of errors, reversal and re-entry, audit reason codes.
10. **Period-end close** — close checklist, subledger reconciliation gates, suspense/clearing account
    clearance, adjusting entries, soft close, hard close, sign-off, lock, evidence retention.
11. **Year-end close** — carry forward balance sheet accounts, close P&L to retained earnings,
    current-year result, opening balances, fiscal-year change, comparative reporting, reversal of
    year-end accruals.
12. **Financial reporting** — trial balance, balance sheet, income statement, cash flow statement
    (indirect method), statement of changes in equity, general ledger detail, journal register,
    account balance inquiry, dimension reports, budget-vs-actual, close status; report definitions
    with rows, columns, sign conventions, and drill-down.
13. **Budgetary control** (at least basic) — budget versions, budget entry by account/period/
    dimension, available budget, commitment/encumbrance, tolerance, override with authority.
14. **Multi-book and GAAP differences** — parallel ledgers, different depreciation/tax treatments,
    adjustment journals, reconciliation between books.
15. **Audit and controls** — journal approval matrix, segregation of duties, immutable posted
    journals, audit trail, period access, journal drill-down from statements to source document.

### Key Entities
`ChartOfAccounts`, `Account`, `AccountType`, `AccountPurposeMapping`, `Ledger`, `FiscalCalendar`,
`AccountingPeriod`, `JournalEntry`, `JournalLine`, `JournalSource`, `RecurringJournal`,
`AllocationRule`, `AllocationRun`, `AccrualSchedule`, `IntercompanyEntry`, `Budget`,
`BudgetVersion`, `CloseTask`, `CloseRun`, `FinancialStatementDefinition`, `DimensionValue`,
`AccountBalance` (derived), `OpeningBalance`.

### Key Calculations and Algorithms
- Account balance: opening + period debit − period credit (sign by natural balance).
- Trial balance and statement aggregation, including retained earnings and current-year result.
- Recurring journal generation and missed-run catch-up.
- Allocation engine: fixed percentage, driver-based, step-down, reciprocal; residual assignment.
- Retained-earnings roll-forward and year-end carry-forward.
- Budget availability and encumbrance calculation.
- Intercompany matching and elimination.
- Journal validation and posting (balance, period, account, dimensions, source).
- Currency translation is **not** GNL-owned; GNL consumes MCR's translation output locally defined.

### Interfaces to Define Locally
- `EXT-GNL-<MOD>-01` inbound journal contracts for ACP, ACR, CSB, FAS, PYR, PDC, MCR (define the generic
  envelope plus the specific source requirements GNL enforces).
- `EXT-GNL-MCR-01` translation/revaluation posting acceptance.
- `EXT-GNL-<MOD>-02` period/account validation service used by posters (or state that posters
  validate locally against cached status and GNL rejects at posting).
- Published events: `evt.gnl.journal.posted`, `evt.gnl.journal.reversed`,
  `evt.gnl.period.status_changed`, `evt.gnl.year.closed`.
- Required: none. Optional: MCR (multi-currency), subledgers (posting sources), consolidation.

### Independence and Degraded Modes
GNL must work with no peer: manual journals, single currency, manual subledger control balances.
Without MCR, GNL accepts only functional-currency journals; foreign-currency manual journals require a
manually entered rate and produce no revaluation. Without subledgers, control accounts are maintained
manually and reconciliation is a documented manual procedure.

### Pitfalls
- Treating GNL as a report writer rather than the owner of accounting rules.
- Omitting period reopen authority and evidence.
- Ignoring rounding and residual handling in allocations and currency.
- Conflating subledger reconciliation with GNL close.
- Specifying report layout instead of report content and grain.
- Forgetting that posted journals are immutable.

### Public Source Families
Vendor GNL user guides (SAP FI-GNL, Oracle Fusion General Ledger, Microsoft Dynamics 365 General
Ledger, NetSuite GNL, Odoo Accounting), accounting standards for statements, close checklists,
management reporting texts. No source code or database schemas.

---

## 2. Accounts Payable (ACP)

### Mission
Manage the supplier liability lifecycle from invoice capture through approval, matching, settlement,
and reconciliation, including withholding, discounts, prepayments, and payment execution
instructions, while maintaining an auditable subledger that reconciles to GNL.

### Primary Actors
ACP specialist/clerk, ACP supervisor, procurement buyer (match resolution), receiving clerk (receipt
evidence), approver/manager, treasurer/payment approver, tax accountant, supplier (external party),
auditor.

### Capabilities to Cover at Minimum
1. **Supplier invoice capture** — PO-based, receipt-based, non-PO, service/expense, recurring,
   credit note, debit note, prepayment/advance, employee reimbursement (optional); header, lines,
   distributions, tax lines, attachments; supplier invoice number and duplicate control.
2. **Invoice types and accounting** — expense, inventory, fixed asset, project, prepayment,
   intercompany, freight, customs, retainage, discount; account determination by line category,
   item, or project.
3. **Matching** — 2-way (PO/invoice), 3-way (PO/receipt/invoice), 4-way (inspection), service entry
   sheets; quantity, price, amount, percentage tolerances; partial receipts; over/under delivery;
   match exception resolution; forced match with authority; GR/IR clearing.
4. **Approval workflow** — amount thresholds, cost-center/account responsibility, delegation,
   escalation, dual approval, hold and release, segregation of duties; approval evidence.
5. **Payment terms and due dates** — net days, end-of-month, installments, discount periods,
   cut-off days, non-working-day adjustment, multiple installments per invoice.
6. **Early payment discounts** — discount date, take/forgo decision, partial discount, discount
   lost, accounting, payment proposal effect.
7. **Payment proposals and runs** — selection by due date, discount date, supplier, currency, legal
   entity, payment method, priority; grouping, netting, offset, withholding, partial payment,
   payment holds, bank account selection, proposal review and approval, run locking.
8. **Payment methods** — bank transfer/ACH/wire, cheque, manual payment, post-dated cheque,
   intercompany netting, offset against receivable; remittance advice; payment file business
   content; payment execution status.
9. **Payment lifecycle** — scheduled, approved, sent, settled, failed, returned, stopped, reversed,
   voided; bank charges; insufficient funds; duplicate payment prevention and recovery.
10. **Settlement and allocation** — full/partial settlement, one payment to many invoices, many
    payments to one invoice, on-account payments, prepayment application, credit note offset,
    overpayment, refund, write-off of small balances.
11. **Withholding tax** — calculation base, rate, threshold, reduced rate/certificate, withholding
    at invoice or payment, liability, certificate, remittance, reporting.
12. **Tax handling** — input tax, reverse charge, exempt, recoverable percentage, tax rounding per
    line/document; tax code snapshot.
13. **Supplier advances and prepayments** — request, approval, payment, application to invoices,
    aging, unapplied balance.
14. **Debit notes, returns, and credit balances** — return to supplier, debit memo, credit note,
    matching to original invoice, refund receivable.
15. **GR/IR and period-end accruals** — goods received not invoiced, invoice received not goods,
    accrual calculation and reversal, aging, reconciliation.
16. **Supplier statement reconciliation and disputes** — statement import or entry, matching,
    disputed items, resolution, escalation, write-off.
17. **Aging and cash forecasting** — aging buckets, due/overdue, expected payment date, discount
    forecast, cash requirement by currency/legal entity, payment calendar.
18. **Supplier holds and blocks** — invoice hold, payment block, quality block, compliance block,
    release authority, effect on proposals.
19. **Multi-currency** — invoice/payment currency, rate selection, realized FX gain/loss on
    settlement, partial settlement FX, rounding; revaluation input to MCR.
20. **Reporting and audit** — invoice register, payment register, aging, cash requirement, match
    exceptions, discount, withholding, GR/IR, supplier statement, duplicate payments, 1099/
    statutory supplier reporting (parameterized), audit trail, document retention.
21. **PDC issuance** — request to PDC, linkage, maturity, clearing/bounce effect on invoice and GNL.
22. **Asset capitalization** — invoice line flagged for capitalization, interface to FAS, clearing
    account treatment.
23. **Intercompany and netting** — intercompany invoices, netting with ACR for the same partner,
    settlement, FX.
24. **Controls** — SoD (capture vs approve vs pay), payment approval, bank detail change control,
    duplicate detection, vendor master change verification, emergency payment procedure.

### Key Entities
`SupplierInvoice`, `InvoiceLine`, `Distribution`, `TaxLine`, `WithholdingLine`,
`PurchaseOrderView`, `GoodsReceiptView`, `MatchResult`, `MatchTolerance`, `ApprovalRequest`,
`PaymentTermSnapshot`, `PaymentProposal`, `ProposalLine`, `Payment`, `PaymentLine`,
`RemittanceAdvice`, `SupplierOpenItem`, `Settlement`, `Prepayment`, `CreditNote`, `DebitNote`,
`SupplierStatement`, `StatementLine`, `Dispute`, `PaymentHold`, `SupplierView`, `BankAccountView`,
`CurrencyView`, `ExchangeRateView`, `PDCRequest`, `AssetCapitalizationRequest`, `AgingBucket`.

### Key Calculations and Algorithms
- Due-date calculation from payment terms, installments, EOM, cut-off, non-working days.
- Discount date and discount amount, including partial payment.
- Match tolerance evaluation (quantity, price, amount, percent) and exception disposition.
- Duplicate invoice detection (exact and near-duplicate).
- Payment proposal selection and prioritization; netting/offset; partial payment.
- Settlement allocation (oldest first, due date, specific); FX gain/loss on settlement.
- Withholding tax calculation (base, threshold, rate, certificate).
- Aging and cash requirement.
- GR/IR accrual and reversal.
- 1099/statutory threshold accumulation (parameterized).
- Payment file control totals and remittance.

### Interfaces to Define Locally
- `EXT-ACP-GNL-01` required: invoice, credit note, payment, withholding, write-off, FX journals.
- `EXT-ACP-MCR-01` optional: rate lookup and realized FX method.
- `EXT-ACP-CSB-01` optional: payment execution instruction/confirmation.
- `EXT-ACP-PDC-01` optional: issued cheque registration and lifecycle.
- `EXT-ACP-FAS-01` optional: capitalization candidate.
- `EXT-ACP-ACR-01` optional: netting with customer balances.
- Supplier/payment-term/tax views (external masters) with fallback.
- Published events: invoice submitted/approved/posted/reversed, credit note posted, payment
  proposed/executed/reversed, invoice settled.
- Required: GNL. Optional: MCR, CSB, PDC, FAS, ACR, tax service.

### Independence and Degraded Modes
Without GNL, ACP cannot post; use the journal stub for acceptance. Without MCR, operate single-currency
or require manual rates; no revaluation (MCR absent). Without CSB, produce a payment instruction file
and require manual settlement confirmation; payment status is maintained in ACP. Without PDC, disable
post-dated cheque payments. Without FAS, flag capitalization locally and export. Without a tax
service, tax codes and amounts are entered manually with validation.

### Pitfalls
- Treating payment as a bank transaction rather than an ACP liability settlement.
- Omitting partial settlement and FX on partial settlement.
- Ignoring discount decisions and their effect on payment proposals.
- Conflating GR/IR with ACP trade.
- Weak duplicate and bank-detail-change controls.
- Forgetting withholding at payment vs at invoice.
- No handling for returned payments and stopped payments.

### Public Source Families
Vendor ACP user guides (SAP FI-ACP/MM invoice verification, Oracle Payables, Dynamics 365 Accounts
Payable, NetSuite ACP, Odoo), payment-term and discount guidance, withholding tax authority guides
(jurisdiction-specific), 1099 instructions, internal-control guidance (COSO, SOX), ACP best-practice
literature.

---

## 3. Accounts Receivable (ACR)

### Mission
Manage the customer receivable lifecycle from invoice through receipt, application, credit control,
collections, and write-off, maintaining an auditable subledger that reconciles to GNL and supports
cash forecasting and customer relationships.

### Primary Actors
ACR specialist/clerk, credit controller, collections analyst, sales representative, approver/manager,
treasurer, tax accountant, customer (external party), auditor.

### Capabilities to Cover at Minimum
1. **Customer invoice capture** — sales, service, recurring, installment, milestone, intercompany;
   header, lines, tax, discounts, freight, withholding by customer, retention; invoice from sales
   order/delivery references (external views); credit note, debit note; direct invoice.
2. **Revenue and accounting** — revenue account determination by item/category/project; output tax;
   discounts; returns; deferred revenue (basic schedule, optional if deep revenue recognition is out);
   cost of goods sold reference (external); intercompany.
3. **Credit management** — credit limit by customer/currency/legal entity, exposure calculation
   (open invoices + unapplied cash + orders in progress), credit hold/release, risk category,
   review date, credit insurance, override authority, credit limit change approval, blocked
   customers.
4. **Receipts** — cash, cheque, bank transfer, card, online payment reference; single/multiple
   invoices; partial; on-account/unapplied; overpayment; short payment; deductions; refunds;
   multiple currencies; bank account and value date.
5. **Cash application** — automatic matching (customer reference, invoice number, amount, date
   window), manual application, partial application, unapplied cash, unidentified receipts,
   reapplication, reversal; lockbox/remittance advice (business content).
6. **Payment terms and due dates** — net days, EOM, installments, cut-off, non-working-day
   adjustment; installment plans and rescheduling.
7. **Dunning and collections** — dunning profiles, levels, grace periods, fees, letters/notices,
   escalation, promise to pay, broken promise, collection case, call notes, hold, legal referral,
   write-off recommendation.
8. **Aging and statements** — aging buckets, customer statement, open items, unapplied cash,
   reconciliation, period close.
9. **Bad debt and write-off** — provision calculation (parameterized), write-off approval,
   recovery, reversal, tax treatment, audit.
10. **Late payment interest and fees** — rule, grace period, calculation basis, compounding,
    jurisdiction limits, posting, waiver.
11. **Disputes and deductions** — dispute reason, short-pay deduction, chargeback, resolution,
    credit note, write-off, aging of disputes.
12. **Customer deposits and advances** — receipt before invoice, application, refund, aging.
13. **Post-dated cheques** — registration with PDC, application on receipt vs clearance, bounce
    reinstatement, replacement, discounting effect.
14. **Refunds and credit balances** — customer refund, offset against future invoices, approval,
    payment method, FX.
15. **Intercompany and netting** — intercompany receivables, netting with ACP for the same partner,
    settlement, FX.
16. **Multi-currency** — invoice/receipt currency, rate selection, realized FX gain/loss on
    application, partial application FX, rounding, revaluation input to MCR.
17. **Customer statement reconciliation** — statement generation, dispute identification, balance
    confirmation, reconciliation evidence.
18. **Reporting** — ACR aging, customer statement, sales/invoice register, receipt register,
    unapplied cash, credit exposure, dunning history, collection worklist, bad debt, tax, cash
    forecast, dispute aging, write-off register, audit trail.
19. **Controls** — SoD (invoice vs credit note vs write-off vs receipt), credit limit override,
    write-off approval, refund approval, bank detail change, duplicate invoice/receipt detection,
    revenue cut-off.
20. **Revenue recognition** (basic) — point-in-time default, simple deferred schedules, milestone
    billing; deep contract accounting out of scope.

### Key Entities
`CustomerInvoice`, `InvoiceLine`, `TaxLine`, `WithholdingLine`, `CreditNote`, `DebitNote`,
`Receipt`, `ReceiptLine`, `ReceiptApplication`, `UnappliedCash`, `CustomerOpenItem`, `Settlement`,
`CreditProfile`, `CreditReview`, `DunningProfile`, `DunningRun`, `DunningLetter`, `CollectionCase`,
`PromiseToPay`, `Dispute`, `WriteOff`, `Refund`, `Deposit`, `InstallmentPlan`, `InterestCharge`,
`CustomerStatement`, `PDCRequest`, `CustomerView`, `BankAccountView`, `CurrencyView`,
`ExchangeRateView`, `AgingBucket`.

### Key Calculations and Algorithms
- Due-date calculation and installment schedules.
- Credit exposure and available credit; hold decision.
- Automatic cash matching and confidence scoring; manual fallback.
- Application allocation and unapplied cash; short-pay/deduction handling.
- Aging and statement balances.
- Dunning level determination, fees, and escalation.
- Late-payment interest calculation.
- Bad-debt provision and write-off.
- Realized FX on application and partial application.
- Cash forecast from open items and expected receipt dates.
- Refund/credit balance calculation.

### Interfaces to Define Locally
- `EXT-ACR-GNL-01` required: invoice, credit note, receipt, write-off, refund, FX journals.
- `EXT-ACR-MCR-01` optional: rate lookup and realized FX method.
- `EXT-ACR-CSB-01` optional: receipt deposit/credit confirmation.
- `EXT-ACR-PDC-01` optional: received cheque registration and lifecycle.
- `EXT-ACR-ACP-01` optional: netting with supplier balances.
- Customer/credit/tax views (external masters) with fallback.
- Published events: invoice posted/reversed, credit note posted, receipt posted/applied/reversed,
  invoice written off, dunning issued.
- Required: GNL. Optional: MCR, CSB, PDC, ACP, tax service, credit bureau.

### Independence and Degraded Modes
Without GNL, use the journal stub. Without MCR, single currency or manual rates. Without CSB, record
receipts in ACR and require manual deposit confirmation. Without PDC, cheques are recorded as
immediate receipts or handled outside the module; PDC features disabled. Without ACP, no netting.
Without a credit bureau, credit data is maintained manually.

### Pitfalls
- Treating unapplied cash as revenue.
- Omitting partial application and FX on partial application.
- Credit exposure that ignores unapplied cash or orders.
- Dunning that does not stop on payment/dispute.
- Write-off without tax and recovery handling.
- Refund controls and duplicate receipt risk.
- Conflating dunning fees with interest.

### Public Source Families
Vendor ACR user guides (SAP FI-ACR, Oracle Receivables, Dynamics 365 Accounts Receivable, NetSuite ACR,
Odoo), credit management and collections best practice, dunning/collection policy guides, bad-debt
accounting standards, late-payment interest statutes (jurisdiction-specific), internal-control
guidance.

---

## 4. Cash and Bank (CSB)

### Mission
Provide a complete, reconciled view of bank and cash balances: execute and confirm payments and
receipts, import statements, reconcile accounts, manage petty cash, and report liquidity and cash
forecasts.

### Primary Actors
Cash manager/treasurer, bank reconciliation accountant, cashier, petty cash custodian, payment
approver, ACR/ACP specialist (counterparty), auditor, bank (external).

### Capabilities to Cover at Minimum
1. **Bank and account master** — bank identity, account numbers/IBAN, currency, account type
   (bank, cash, petty cash, transit), legal entity, signatories, limits, status, GNL account mapping,
   opening balance.
2. **Cash accounts and floats** — petty cash float, imprest amount, custodian, denomination,
   disbursement categories, replenishment.
3. **Bank transactions** — deposits, withdrawals, transfers between accounts, bank charges,
   interest income/expense, standing orders, direct debits, cheques issued/deposited, card
   settlements, returned items, adjustments.
4. **Payment execution** — accept instructions from ACP, PYR, PDC; validate bank account, currency,
   value date, approval; create payment file/batch; send; confirm settlement; handle rejection,
   return, stop, recall; remittance reference.
5. **Receipt processing** — deposits from ACR/PDC, cash receipts, cheques, card settlements, bank
   credits; value date; unidentified receipts; suspense.
6. **Bank statement import** — statement header, lines, balances, references, value dates, bank
   transaction codes; duplicate statement detection; manual entry fallback; statement period.
7. **Bank reconciliation** — auto-match rules (amount, date window, reference, counterparty,
   cheque number), manual match, one-to-many/many-to-one, create missing ledger entry, match to
   payment/receipt, outstanding cheques, deposits in transit, bank errors, charges/interest,
   reconciling difference, sign-off, reopen with evidence, lock.
8. **Reconciliation aging and escalation** — aged unmatched items, owner, expected resolution,
   write-off/adjustment authority.
9. **Cash position and liquidity** — ledger balance, bank-reported balance, available balance
   (holds, minimum balance), by account/currency/legal entity, consolidated view.
10. **Cash flow forecasting** — expected receipts (ACR), expected payments (ACP/PYR/PDC), known
    commitments, forecast horizons, scenario, actual-vs-forecast.
11. **Petty cash management** — disbursement, voucher, receipt, count, variance, replenishment,
    closure, custodian change.
12. **Cash counts** — denomination count, counted vs expected, variance, approval, posting,
    evidence, surprise count.
13. **Transfers and intercompany funding** — bank-to-bank, intercompany loan/funding, in-transit
    accounting, FX, confirmation.
14. **Bank fees and interest** — recognition, allocation to cost centers, reconciliation, accrual.
15. **Multi-currency** — foreign-currency accounts, rate selection, revaluation input, FX on
    transfers, rounding.
16. **Unidentified and suspense items** — holding account, investigation, reclassification,
    aging, write-off.
17. **Reconciliation certification** — preparer/reviewer segregation, sign-off, evidence, period
    close gate, reopen authority.
18. **Reporting** — cash position, bank reconciliation, outstanding items, cash forecast,
    receipts/payments register, bank charges, petty cash, cash count, audit trail.
19. **Controls** — payment approval and release, dual control, bank account change, reconciliation
    sign-off, custody, surprise counts, stale-item escalation, unclaimed property (parameterized).

### Key Entities
`Bank`, `BankAccount`, `CashAccount`, `BankStatement`, `StatementLine`, `BankTransaction`,
`Transfer`, `PaymentInstruction`, `PaymentExecution`, `ReceiptDeposit`, `Reconciliation`,
`ReconciliationItem`, `MatchingRule`, `OutstandingItem`, `CashPosition`, `CashForecast`,
`PettyCashFloat`, `PettyCashVoucher`, `CashCount`, `CashCountDenomination`, `SignOff`,
`BankCharge`, `SuspenseItem`, `CurrencyView`, `ExchangeRateView`.

### Key Calculations and Algorithms
- Statement balance vs ledger balance reconciliation: `ledger_balance + deposits_in_transit −
  outstanding_cheques ± bank_errors ± unrecorded_items = statement_balance` (state exact sign
  convention).
- Auto-match scoring and candidate selection.
- Available balance (ledger, bank-reported, holds, minimum).
- Cash position consolidation with currency conversion.
- Cash forecast from open receivables/payables/payroll/PDC and expected dates.
- Petty cash replenishment and variance.
- Cash count variance and denomination totals.
- FX on transfers and revaluation input.

### Interfaces to Define Locally
- `EXT-CSB-GNL-01` required: bank/cash transaction, charge, interest, reconciliation adjustment.
- `EXT-CSB-MCR-01` optional: rate lookup.
- `EXT-CSB-ACP-01` optional: payment execution and settlement confirmation.
- `EXT-CSB-ACR-01` optional: deposit/receipt confirmation.
- `EXT-CSB-PDC-01` optional: cheque deposit/clearing/bounce.
- `EXT-CSB-PYR-01` optional: payroll net-pay execution.
- Bank feed/statement source (external) with manual fallback.
- Published events: statement imported, reconciliation completed, payment settled, cash count
  posted.
- Required: GNL. Optional: MCR, ACP, ACR, PYR, PDC, bank feeds.

### Independence and Degraded Modes
Without GNL, use the journal stub. Without ACP/ACR/PYR/PDC, cash transactions are entered manually or
imported as statement lines; no automatic settlement confirmation. Without a bank feed, statements
are entered manually or imported from a file. Without MCR, single-currency accounts only.

### Pitfalls
- Confusing bank-reported and ledger balances.
- Reconciliation sign-off without segregation.
- Auto-matching that cannot handle one-to-many.
- Ignoring outstanding cheques aging and stale items.
- Cash forecast that double-counts PDC or payroll.
- Petty cash replenishment that bypasses expense recognition.
- No handling for returned payments and bank errors.

### Public Source Families
Vendor cash management/bank reconciliation guides (SAP FI-BL/TRM, Oracle Cash Management, Dynamics
365 Cash and Bank, NetSuite Bank Reconciliation, Odoo), bank statement format descriptions (MT940,
BAI2, ISO 20022 CAMT.053) at a business-content level, treasury/cash management texts, reconciliation
control guidance.

---

## 5. Fixed Assets (FAS)

### Mission
Maintain the asset register and accounting lifecycle: capitalize costs, depreciate, transfer,
revalue, impair, dispose, and reconcile physical assets and GNL balances across book and tax ledgers.

### Primary Actors
Fixed asset accountant, controller, project/asset manager, procurement (acquisition), custodian,
auditor, tax accountant, insurance officer.

### Capabilities to Cover at Minimum
1. **Asset classes and policy** — class hierarchy, default useful life, depreciation method,
   convention, salvage value, capitalization threshold, account determination, tax class, asset
   numbering, required fields.
2. **Asset master** — description, class, legal entity, location, department, cost center, project,
   custodian, serial number, tag, acquisition date, in-service date, supplier, invoice reference,
   warranty, insurance, status, component/parent.
3. **Acquisition and capitalization** — purchase invoice (ACP interface), direct acquisition,
   self-constructed/CIP, donated asset, transfer-in, cost components (freight, installation,
   customs, testing), capitalization date, cost adjustment, capitalization threshold decision,
   asset under construction and transfer to in-service.
4. **Componentization** — significant components with separate lives, split/merge, parent-child,
   component transfer and disposal.
5. **Depreciation** — straight line, declining balance (fixed/declining), double declining,
   sum-of-years-digits, units of production, and parameterized statutory methods; conventions
   (full month, half-year, mid-month, next month, actual days); proration for additions, disposals,
   transfers; salvage floor; life change; method change; catch-up; depreciation ceiling.
6. **Depreciation run** — preview, calculate, review exceptions, post, reverse, rerun after
   correction, prior-period depreciation, partial period, run lock, audit evidence.
7. **Asset changes** — transfer location/cost center/department/custodian, reclassification
   between classes, legal-entity transfer, split/merge, useful-life and salvage change, method
   change, capitalization cost adjustment, in-service date change.
8. **Revaluation** — revaluation model (IAS 16), frequency, index or appraisal, gross-up method,
   accumulated depreciation treatment, revaluation surplus/OCI, reversal of prior impairment,
   disposal of revalued asset, deferred tax view (parameterized).
9. **Impairment** — impairment indicator, recoverable amount, impairment loss, accumulated
   impairment, reversal (IAS 36 limits), cash-generating unit (basic), posting, disclosure.
10. **Disposal and retirement** — sale, scrap, trade-in, donation, partial disposal, retirement
    without proceeds, gain/loss calculation, proceeds receivable (ACP/ACR interface), tax treatment,
    disposal approval, asset status.
11. **Held for sale / non-current assets** (optional, IFRS 5) — classification, cease depreciation,
    measurement, disposal.
12. **Physical verification** — count plan, tags, scan/record, discrepancies, missing/extra assets,
    adjustment, count evidence, custodian sign-off.
13. **Tax and parallel books** — book vs tax depreciation, multiple ledgers, bonus depreciation
    (parameterized), tax basis, reconciliation between books, deferred tax inputs.
14. **Insurance and warranty tracking** — policy, coverage, expiry, claim reference (business
    tracking, not insurance accounting).
15. **Reconciliation and reporting** — asset register, cost and accumulated depreciation roll-
    forward, additions/disposals/transfers, depreciation forecast, net book value, tax-vs-book,
    asset class summary, physical count, audit trail, GNL reconciliation.
16. **Controls** — capitalization approval, disposal approval, revaluation/impairment authority,
    count sign-off, SoD, master-data change control, asset tag custody.

### Key Entities
`AssetClass`, `DepreciationPolicy`, `Asset`, `AssetBook`, `AssetCostComponent`, `CIP`,
`DepreciationSchedule`, `DepreciationRun`, `DepreciationLine`, `AssetTransfer`, `AssetSplit`,
`AssetRevaluation`, `AssetImpairment`, `AssetDisposal`, `PhysicalCount`, `CountLine`, `AssetTag`,
`AssetCustodian`, `InsurancePolicy`, `Warranty`, `AssetView` (external consumers),
`SupplierInvoiceView`, `CurrencyView`, `ExchangeRateView`.

### Key Calculations and Algorithms
- Depreciation for each method and convention; monthly schedule generation.
- Proration for mid-period acquisition, disposal, transfer, life change.
- Net book value, revaluation increment, impairment loss and reversal.
- Disposal gain/loss: proceeds − net book value ± revaluation reserve treatment.
- Cost and accumulated depreciation roll-forward.
- Capitalization threshold decision.
- Asset split/merge cost and accumulated depreciation allocation.
- Units-of-production depreciation.
- Tax depreciation with statutory limits (parameterized).
- FX on foreign-currency acquisition and revaluation of asset cost (policy-dependent).

### Interfaces to Define Locally
- `EXT-FAS-GNL-01` required: capitalization, depreciation, transfer, revaluation, impairment,
  disposal journals.
- `EXT-FAS-MCR-01` optional: rate lookup.
- `EXT-FAS-ACP-01` optional: acquisition invoice reference and capitalization candidate.
- `EXT-FAS-HRS-01` optional: custodian.
- Published events: asset capitalized, depreciation posted, asset disposed, asset transferred,
  asset impaired.
- Required: GNL. Optional: MCR, ACP, HRS.

### Independence and Degraded Modes
Without GNL, use the journal stub. Without ACP, assets are capitalized manually from entered cost
components. Without MCR, single currency. Without HRS, custodian is free text or an external
reference.

### Pitfalls
- Depreciation convention ambiguity and proration errors.
- Disposal gain/loss that ignores revaluation reserve.
- Impairment reversal exceeding recoverable amount.
- Revaluation that double-counts accumulated depreciation.
- Transfers that change dimensions without changing the register.
- Physical count differences that bypass approval.
- Tax and book depreciation conflated.

### Public Source Families
Vendor fixed asset guides (SAP FI-AA, Oracle Assets, Dynamics 365 Fixed Assets, NetSuite Fixed
Assets, Odoo), IAS 16/36/38/40/IFRS 5 summaries, tax depreciation guidance (jurisdiction-specific),
asset management and physical verification best practice, accounting texts.

---

## 6. Human Resources (HRS)

### Mission
Maintain the workforce system of record: organization structure, jobs and positions, employee
lifecycle, compensation, benefits, leave, time, performance, learning, recruiting, and HRS compliance,
providing accurate and timely inputs to payroll and finance.

### Primary Actors
HRS administrator, HRS business partner, line manager, employee, recruiter, compensation/benefits
specialist, payroll liaison, compliance officer, HRS director, auditor.

### Capabilities to Cover at Minimum
1. **Organization structure** — legal entity, business unit, division, department, location, cost
   center, job, position, grade, reporting line, headcount, effective-dated organization changes.
2. **Job and position management** — job catalog, job family, grade, competencies, position control,
   budgeted vs filled positions, vacancy, requisition linkage, position changes.
3. **Employee master** — personal data, contact, identity/national ID, immigration/work eligibility,
   emergency contacts, dependents, education, skills, certifications, bank accounts, tax
   identifiers, statutory IDs, documents, data privacy classification.
4. **Employment lifecycle** — hire, contract, probation, confirmation, transfer, promotion,
   demotion, lateral move, manager change, location change, employment type change, leave of
   absence, return, termination, retirement, rehire; effective dates and reason codes.
5. **Compensation** — salary, allowances, pay grade/range, effective-dated changes, compa-ratio,
   bonus/incentive eligibility (business tracking), change approval, compensation history,
   confidentiality.
6. **Benefits** — plan catalog, eligibility rules, enrollment, dependents, life events, employer/
   employee contributions, coverage, termination, COBRA-like continuation (parameterized),
   reconciliation with payroll deductions.
7. **Leave and absence** — leave types, accrual rules, balances, carry-forward, encashment,
   negative balance policy, request/approval, holiday calendars, overlapping requests, coverage,
   statutory leave (maternity, sickness, family leave — parameterized), return-to-work.
8. **Time and attendance** — shifts, rosters, scheduled vs worked time, clocking/entry, overtime
   eligibility, premiums, absence recording, timesheet approval, period cutoff, payroll input.
9. **Performance management** — goals, competencies, review cycles, self/manager/peer reviews,
   ratings, calibration, development plans, performance improvement plans, outcome linkage to
   compensation (business process, not calculation).
10. **Learning and development** — course catalog, sessions, enrollment, completion, certification,
    compliance training, cost tracking, training records.
11. **Recruiting** — requisition, candidate, application, screening, interview, assessment, offer,
    background check, offer acceptance, conversion to employee, candidate data retention.
12. **Employee relations and disciplinary** — case, grievance, investigation, warning, suspension,
    outcome, confidentiality, legal hold.
13. **Offboarding** — resignation/termination, notice, final pay inputs, leave payout, asset return,
    benefits termination, exit interview, access revocation checklist (business), rehire
    eligibility.
14. **HRS documents and compliance** — contracts, letters, policies, acknowledgements, work
    eligibility, statutory reporting, data retention, privacy consent, audit trail.
15. **Workforce reporting and analytics** — headcount, FTE, turnover, absence, diversity (where
    lawful), compensation distribution, span of control, org chart, vacancy, cost, compliance
    training, payroll input reconciliation.
16. **HRS service delivery** (optional) — employee requests, case management, knowledge base,
    service-level tracking.
17. **Global mobility** (optional) — assignment, host/home country, allowances, tax equalization
    input to payroll, immigration.
18. **Succession and talent** (optional) — talent pool, readiness, succession plan.
19. **Controls** — SoD (hire vs payroll change vs approval), compensation change approval,
    confidential data access, effective-date control, duplicate employee detection, termination
    checklist, audit trail.

### Key Entities
`LegalEntityView`, `OrgUnit`, `Department`, `Division`, `Location`, `Job`, `JobFamily`, `Grade`,
`Position`, `HeadcountPlan`, `Employee`, `Person`, `Employment`, `Assignment`, `Contract`,
`Probation`, `Compensation`, `CompensationChange`, `BenefitPlan`, `BenefitEnrollment`,
`LeaveType`, `LeavePolicy`, `LeaveBalance`, `LeaveRequest`, `HolidayCalendar`, `Shift`, `Roster`,
`TimeSheet`, `TimeEntry`, `Overtime`, `PerformanceCycle`, `Goal`, `PerformanceReview`, `Course`,
`CourseSession`, `Enrollment`, `Certification`, `Requisition`, `Candidate`, `Application`,
`Interview`, `Offer`, `DisciplinaryCase`, `Grievance`, `HRDocument`, `ExitChecklist`,
`EmployeeView` (for payroll), `PayrollInput`.

### Key Calculations and Algorithms
- Leave accrual (monthly/annual/hourly), proration, carry-forward, encashment, negative balance.
- FTE and headcount calculations, effective-dated org rollups.
- Service length, probation end, notice period, retirement eligibility.
- Overtime and shift premium calculation (business rules; payroll may compute payment).
- Compensation compa-ratio, range penetration, increase percentage, proration.
- Benefit eligibility and contribution proration.
- Turnover, absence rate, vacancy rate, span of control.
- Headcount reconciliation and payroll input reconciliation.
- Effective-dated assignment resolution as of a date.
- Termination checklist completeness and final pay inputs.

### Interfaces to Define Locally
- `EXT-HRS-PYR-01` optional: employee, compensation, leave, time, benefits, termination inputs.
- `EXT-HRS-GNL-01` optional: labor allocation dimensions.
- `EXT-HRS-CSB-01` optional: employee bank details for payroll.
- `EXT-HRS-FAS-01` optional: asset custodian.
- Published events: employee hired/changed/terminated, leave approved, compensation changed.
- Required: none. Optional: PYR, GNL, CSB, FAS.

### Independence and Degraded Modes
HRS is fully standalone for workforce administration. Without PYR, payroll input is exported or
produced as a file. Without GNL, labor allocation dimensions are exported. Without CSB, bank details
are stored and exported with masked display. Without FAS, asset custody is tracked as a reference
only.

### Pitfalls
- Effective dating that cannot reconstruct history.
- Leave balances that ignore accrual timing or termination payout.
- Headcount that double-counts concurrent assignments.
- Compensation changes without approval or audit.
- Terminations that leave benefits or payroll inputs active.
- Storing sensitive data without business access rules and retention.
- Treating time and attendance as a UI concern rather than a business record.

### Public Source Families
Vendor HCM guides (SAP SuccessFactors/ECC HCM, Oracle HCM Cloud, Workday, Dynamics 365 Human
Resources, Odoo HRS), HRS operations and leave/benefits handbooks, employment law summaries
(jurisdiction-specific), HRS metrics texts, data protection guidance. No source code.

---

## 7. MultiCurrency (MCR)

### Mission
Own currency and exchange-rate policy: maintain rates and rate types, provide deterministic
conversion, revalue open monetary items, translate reporting balances, and report FX exposure and
gains/losses.

### Primary Actors
Treasury analyst, currency administrator, financial controller, accountant, auditor, rate source
administrator, business unit finance.

### Capabilities to Cover at Minimum
1. **Currency master** — ISO code, name, minor units, rounding mode, symbol, active/inactive,
   effective dates, cash rounding (for example, smallest cash denomination), euro legacy (optional).
2. **Rate types and policy** — spot, buying, selling, average, historical, budget, contractual;
   purpose of each; required for which transactions; rate source; approval requirement; effective
   dating; rate validity/staleness.
3. **Rate maintenance** — manual entry, import from source, validation, approval, publication,
   revision, deactivation, rate history, audit, SoD (enter vs approve), locked periods.
4. **Rate quotation and conversion** — direct/indirect quotation, inverse rate, cross rate,
   triangulation through functional currency, rounding, precision, conversion date selection,
   rate type selection hierarchy, missing-rate behavior, stale-rate override.
5. **Conversion services** — document total, line, tax, payment, budget, forecast, statistical;
   round-trip consistency; residual handling; conversion of multiple currencies to a reporting
   currency.
6. **Multiple reporting currencies** — primary functional ledger plus reporting/statutory
   currencies; rate selection for balance sheet (closing), income statement (average), equity
   (historical); average-rate calculation method; translation adjustment.
7. **Revaluation** — monetary vs non-monetary items, eligible accounts/open items, revaluation date,
   rate selection, cumulative vs differential method, gain/loss accounts, reversal policy, run
   lifecycle (preview, calculate, post, reverse), audit, partial period, manual override with
   authority.
8. **Realized FX support** — define the method transaction modules use on settlement (initial rate
   vs payment rate, partial settlement proportional method), rounding, posting responsibility
   boundary.
9. **Translation** — trial balance translation, P&L average rate, balance sheet closing rate,
   equity historical rate, translation reserve (CTA), elimination of intercompany balances,
   translation of retained earnings, comparative periods, reversal/re-run.
10. **Exposure reporting** — open monetary positions by currency/legal entity, net exposure, FX
    gain/loss sensitivity (simple), realized/unrealized summary, hedge reference (informational).
11. **Rounding rules** — currency minor units, cash rounding, payment rounding, invoice rounding,
    tax rounding, residual account, rounding difference reporting.
12. **Rate governance** — rate freeze at period close, approval trail, source reliability, fallback
    hierarchy, emergency rate procedure, rate error correction and retroactive adjustment.
13. **Reporting** — rate table/history, conversion audit, revaluation report, unrealized/realized
    FX, translation report, CTA movement, exposure, stale/missing rates, rounding differences.
14. **Controls** — SoD (rate entry vs approval), rate change audit, revaluation approval, period
    lock, manual override evidence, re-run controls.

### Key Entities
`Currency`, `CurrencyPair`, `RateType`, `ExchangeRate`, `RateSource`, `RateImportBatch`,
`RateApproval`, `RateLock`, `ConversionRequest`, `ConversionResult`, `RoundingRule`,
`RevaluationPolicy`, `RevaluationRun`, `RevaluationItem`, `TranslationRun`, `TranslationLine`,
`TranslationReserve`, `FxExposure`, `FxGainLoss`, `OpenItemView`, `LedgerBalanceView`.

### Key Calculations and Algorithms
- Direct, inverse, and triangulated conversion with explicit rounding points.
- Cross-rate derivation and consistency check (round-trip tolerance).
- Rate selection by date/type/fallback; stale-rate detection.
- Revaluation: `new_functional = foreign_outstanding × closing_rate`; difference vs carrying amount;
  cumulative vs differential; reversal.
- Realized FX on settlement: `settled_foreign × (settlement_rate − initial_rate)`; partial
  proportional allocation.
- Translation: closing rate for assets/liabilities, average for P&L, historical for equity; CTA
  balancing.
- Average rate calculation (simple/weighted) and period selection.
- Exposure aggregation and currency conversion.
- Rounding residual assignment.

### Interfaces to Define Locally
- `EXT-MCR-<MOD>-01` optional: rate lookup/conversion service provided to ACP, ACR, CSB, FAS, PYR, PDC,
  GNL.
- `EXT-MCR-<MOD>-02` optional: open-item/balance exposure consumed from ACP, ACR, CSB, GNL for
  revaluation/translation.
- `EXT-MCR-GNL-01` optional: revaluation/translation journal posting.
- Rate source interface (external) with manual fallback.
- Published events: rate published, revaluation completed, translation completed.
- Required: none. Optional: GNL, ACP, ACR, CSB, FAS, PYR, PDC, rate sources.

### Independence and Degraded Modes
MCR is standalone for currency/rate maintenance and conversion calculation. Without GNL, revaluation
and translation compute and export journals but do not post. Without ACP/ACR/CSB, exposure is entered
manually or supplied as balances. Without a rate source, rates are entered manually and approved.
Without any financial module, MCR is a reference-data and calculation service.

### Pitfalls
- Ambiguous rate direction (from/to) and inverse rounding.
- Rounding each line vs once at document level inconsistently.
- Revaluation of non-monetary items.
- Revaluation reversal that double-counts.
- Translation CTA that does not balance.
- Stale rates silently used.
- Realized vs unrealized boundary conflicts with ACP/ACR.

### Public Source Families
Vendor multi-currency guides (SAP FI foreign currency valuation, Oracle GNL currency, Dynamics 365
exchange rates, NetSuite Multi-Currency, Odoo), IAS 21/IFRS translation summaries, central bank rate
publication practices, treasury FX policy texts, ISO 4217.

---

## 8. Payroll (PYR)

### Mission
Calculate accurate gross-to-net pay, statutory deductions, employer costs, and payments for each pay
group and period; produce payslips, statutory reports, and GNL postings; maintain auditable payroll
records.

### Primary Actors
Payroll manager, payroll specialist, HRS liaison, finance/controller, tax accountant, employee,
statutory authority (external), bank (external), auditor.

### Capabilities to Cover at Minimum
1. **Pay groups and calendars** — pay group by legal entity/country/employee type, pay frequency,
   period start/end, pay date, cut-off, off-cycle, holiday calendar, proration basis.
2. **Pay elements** — earnings, deductions, employer contributions, accruals, balances; taxable/
   contributory flags, priority, formula, rounding, effective dates, cost account mapping, payslip
   visibility, arrears handling.
3. **Employee pay data** — compensation, pay grade, bank accounts, tax profile, statutory IDs,
   residency, benefits, loans, garnishments, YTD balances, arrears, one-time payments.
4. **Time and input** — hours, overtime, shift premiums, leave, absence, bonuses, commissions,
   expenses (if paid via payroll), retro pay, manual adjustments; input validation and cutoff.
5. **Gross-to-net calculation** — earnings aggregation, taxable base, pre-tax deductions, tax
   withholding, social insurance, post-tax deductions, net pay, employer contributions; negative
   pay handling; zero-pay; minimum wage check (parameterized); rounding.
6. **Income tax** — progressive bands, filing status, exemptions, credits, allowances, residency,
   reciprocal agreements, supplemental wage rules, flat vs progressive, withholding tables,
   effective dates, year-to-date reconciliation (jurisdiction-parameterized).
7. **Social insurance and statutory contributions** — employee/employer rates, caps, floors,
   contribution bases, category/class, proration, exempt categories, reporting.
8. **Overtime and premiums** — eligibility, rate multipliers, daily/weekly thresholds, shift
   differential, holiday/weekend, time-and-a-half/double time, averaging (parameterized).
9. **Proration and mid-period changes** — hire/termination, salary change, leave without pay,
   unpaid absence, partial period, working days vs calendar days.
10. **Retro pay and arrears** — effective-dated changes, recalculation, difference payment, tax
    treatment, prior-period adjustment, reversal.
11. **Leave pay and termination** — paid leave, sick pay, statutory leave, unused leave payout,
    severance/gratuity/end-of-service (parameterized), notice pay, final deductions, death benefit.
12. **Loans and advances** — issuance, installment, interest (optional), balance, early
    settlement, write-off, final deduction.
13. **Garnishments and statutory deductions** — priority, protected earnings, multiple orders,
    remittance, cap, expiry, employer obligation.
14. **Benefits deductions** — employee/employer contributions, pre-tax/post-tax, eligibility,
    arrears, termination.
15. **Payroll run lifecycle** — draft, input validation, simulate/preview, calculate, review
    exceptions, approve, commit, pay, close, reverse; off-cycle/correction run; lock; audit.
16. **Payment** — net pay by bank transfer, cheque, cash, split across accounts, PDC, pay date,
    bank file control totals, rejection/return, reissue, stop payment, unclaimed pay.
17. **Payslips and employee statements** — earnings/deductions, YTD, employer contributions,
    leave balances, net pay, delivery timing, confidentiality.
18. **Statutory reporting and year-end** — tax statements, social insurance filings, new hires,
    terminations, year-end reconciliation, correction filings (jurisdiction-parameterized).
19. **Accounting and cost allocation** — gross expense by cost center/dimension, employer costs,
    liabilities, tax payable, benefit payable, net payable, accrual, reversal, payment posting,
    labor distribution, cross-charging, reconciliation to GNL.
20. **Multi-country and multi-currency** — country-specific rules, expatriate/shadow payroll
    (optional), currency conversion, payment in local currency, reporting currency.
21. **Reconciliation and audit** — gross-to-net reconciliation, liability reconciliation, bank
    file totals, YTD vs GNL, payroll register, variance analysis, audit trail, SoD, confidentiality,
    retention.
22. **Controls** — SoD (input vs approve vs pay), pay-rate change approval, bank detail change,
    ghost-employee detection, off-cycle approval, manual payment approval, reversal authority,
    payroll data access.

### Key Entities
`PayGroup`, `PayrollCalendar`, `PayPeriod`, `PayElement`, `PayElementDefinition`, `PayrollRun`,
`PayrollRunEmployee`, `Payslip`, `PayslipLine`, `EmployeePayData`, `EmployeeView`,
`CompensationView`, `TaxProfile`, `TaxTable`, `TaxBand`, `SocialInsuranceScheme`,
`SocialInsuranceRate`, `Deduction`, `Garnishment`, `Loan`, `Arrears`, `RetroAdjustment`,
`TimeInput`, `LeaveInput`, `BenefitDeduction`, `PaymentInstruction`, `BankFile`, `PaymentResult`,
`GLPosting`, `YearToDate`, `StatutoryReport`, `PayrollReconciliation`, `OffCycleRequest`.

### Key Calculations and Algorithms
- Gross-to-net calculation order and taxable-base determination.
- Progressive tax with bands, credits, exemptions, and YTD.
- Social insurance with caps/floors and employer/employee split.
- Overtime and premium pay.
- Proration for hire/termination/salary change/unpaid leave.
- Retro pay difference and prior-period correction.
- Leave payout and termination settlement (severance/gratuity/EOSB).
- Loan amortization and final settlement.
- Garnishment priority and protected earnings.
- Cost allocation and labor distribution.
- Payroll reconciliation: gross − deductions = net; employer cost; liability movement.
- Bank file control totals and payment reconciliation.
- Rounding and negative net handling.

### Interfaces to Define Locally
- `EXT-PYR-GNL-01` required: payroll expense, liabilities, payment, reversal journals.
- `EXT-PYR-HRS-01` optional: employee/compensation/leave/time/benefits input.
- `EXT-PYR-CSB-01` optional: net-pay payment execution.
- `EXT-PYR-MCR-01` optional: rate lookup.
- Tax/statutory rule source (external, parameterized) with manual fallback.
- Published events: run calculated/approved/committed/paid/reversed, payslip issued.
- Required: GNL. Optional: HRS, CSB, MCR, FAS.

### Independence and Degraded Modes
Without HRS, employee and compensation data are entered/imported manually. Without GNL, use the
journal stub. Without CSB, generate a payment file and require manual payment confirmation. Without
MCR, single currency. Without a statutory rule service, tax and social insurance tables are
maintained locally with effective dates.

### Pitfalls
- Hard-coding jurisdiction rules.
- Calculation order that double-deducts or misstates taxable base.
- Proration inconsistencies between pay and leave.
- Retro pay that does not correct tax/YTD.
- Termination pay that ignores leave payout or statutory severance.
- Payment file totals that do not reconcile to net pay.
- Payroll reversal that leaves liabilities or YTD wrong.
- Weak access controls on payroll data.

### Public Source Families
Vendor payroll guides (SAP HCM Payroll, Oracle Payroll, Dynamics 365 Payroll, ADP/Dayforce
documentation, Odoo Payroll), national tax authority payroll guides, social insurance guides,
garnishment rules, payroll accounting texts. Jurisdiction rules must be dated and parameterized.

---

## 9. Post-Dated Cheques (PDC)

### Mission
Manage post-dated cheques as controlled instruments: register, safeguard, schedule maturity,
deposit, clear, handle dishonour and replacement, endorse or discount, and reconcile the cheque
register and clearing accounts to GNL and bank.

### Primary Actors
ACR/ACP specialist, treasury/cashier, cheque custodian, collections analyst, credit controller,
approver/manager, bank (external), auditor.

### Capabilities to Cover at Minimum
1. **Cheque registration** — received (customer) and issued (supplier/other), cheque number, bank,
   branch, drawer, account, amount, currency, cheque date, maturity date, party, purpose, document
   references, attachments, custody location.
2. **Validation and controls** — cheque date must be future/post-dated, duplicate cheque detection,
   bank/party validation, blacklist/stop list, amount limits, legal restrictions (jurisdiction),
   maker-checker, custody acceptance.
3. **Custody and safekeeping** — vault/location, custodian, movement log, physical count,
   acknowledgment, insurance, access control (business), lost cheque procedure.
4. **Lifecycle** — registered, held, endorsed, deposited, cleared, bounced/returned, replaced,
   cancelled, discounted, returned to party; permitted transitions and evidence.
5. **Maturity and deposit scheduling** — maturity date, deposit lead time, banking days, holidays,
   cut-off, batch deposit, deposit date recommendation, reminders, overdue maturity.
6. **Application to open items** — link to one or many ACR invoices/ACP invoices, partial application,
   unapplied amount, application timing policy (at receipt, at deposit, at clearance), allocation
   order, reversal on bounce.
7. **Accounting treatment** — cheque in hand vs clearing vs bank; contingent asset/liability;
   post at registration/deposit/clearance; reversing entries; dishonour reversal; bank charges;
   FX; rounding; GNL clearing account reconciliation.
8. **Deposit and clearing** — deposit batch, bank account, deposit slip, value date, bank
   confirmation, partial clearance, uncleared aging, clearing difference.
9. **Dishonour/bounce** — reason codes, bank charges, reversal of application, reinstatement of
   invoice/open item, customer notification, dunning/late fee, legal/collection referral, cheque
   return to party, blacklist.
10. **Replacement** — replacement request, old/new cheque link, reason, fee, approval, maturity
    update, application transfer, audit.
11. **Cancellation and return** — cancel before deposit, return to party, stop payment (issued),
    approval, accounting release, custody release.
12. **Endorsement** — endorse received cheque to a supplier/third party, transfer rights, linkage to
    ACP payment, accounting, recourse, endorsement chain, approval.
13. **Discounting/pledging** — discount cheque with bank, proceeds, discount charge, liability,
    recourse/non-recourse, maturity settlement, bank confirmation, accounting, approval.
14. **Issued PDC** — payment scheduling, cheque printing/register, signatory, mailing/handover,
    stop payment, cancellation, replacement, clearing, funding, bank account, reconciliation.
15. **Party cheque profile** — bounce history, replacement history, credit risk, blacklist,
    maximum cheque exposure, review.
16. **Reconciliation** — cheque register vs clearing accounts vs bank statements; held/deposited/
    cleared/bounced totals; aging; custodian count vs register.
17. **Reporting** — PDC register, maturity schedule (due/overdue), deposits, cleared, bounced,
    replaced, issued, party statement, exposure, aging, clearing reconciliation, audit trail.
18. **Controls** — custody segregation, deposit authority, cancellation/replacement approval,
    write-off authority, dual control, surprise count, cheque sequence control, stop-payment
    approval, data retention.
19. **Multi-currency** — foreign-currency cheques, rate at registration/deposit/clearance, FX
    difference, revaluation input.
20. **Standalone operation** — when ACR/ACP absent, link cheques to external document references and
    maintain local open-item snapshots.

### Key Entities
`Cheque`, `ChequeBook`, `ChequeLifecycleEvent`, `ChequeAllocation`, `DepositBatch`,
`DepositBatchLine`, `ClearingEvent`, `BounceEvent`, `Replacement`, `Endorsement`, `Discounting`,
`StopPayment`, `Cancellation`, `CustodyMovement`, `PartyChequeProfile`, `MaturitySchedule`,
`PDCReconciliation`, `ChequeCount`, `OpenItemView`, `BankAccountView`, `CurrencyView`,
`ExchangeRateView`.

### Key Calculations and Algorithms
- Maturity date and deposit date (cheque date + holding period; banking-day adjustment).
- Deposit scheduling and batching.
- Application allocation and unapplied amount.
- Bounce reversal and reinstatement of invoice balances.
- Discounting proceeds, discount charge, liability, recourse.
- Cheque exposure and party risk.
- Clearing reconciliation and aging.
- FX on registration/deposit/clearing.
- Custody count variance.
- Replacement fee and maturity update.

### Interfaces to Define Locally
- `EXT-PDC-GNL-01` required: registration/deposit/clearing/bounce/discounting journals.
- `EXT-PDC-ACR-01` optional: customer open-item linkage and application.
- `EXT-PDC-ACP-01` optional: supplier open-item linkage and issued cheque.
- `EXT-PDC-CSB-01` optional: deposit/clearing/bank confirmation.
- `EXT-PDC-MCR-01` optional: rate lookup.
- Published events: registered, endorsed, deposited, cleared, bounced, replaced, cancelled,
  discounted.
- Required: GNL. Optional: ACR, ACP, CSB, MCR.

### Independence and Degraded Modes
PDC works as a standalone cheque register with external document references. Without ACR/ACP, no
automatic invoice application; the module records the referenced document and amount and exports
application instructions. Without CSB, deposits and clearing are confirmed manually. Without MCR,
single currency. Without GNL, use the journal stub.

### Pitfalls
- Accounting at receipt vs clearance inconsistency.
- Bounce that does not reinstate the invoice or reverse the receipt.
- Custody gaps and unrecorded cheque movement.
- Maturity calculations that ignore banking days/holidays.
- Discounting that misstates liability or recourse.
- Replacement that leaves the old cheque active.
- Issued cheques that exceed available funds.
- Jurisdiction assumptions about post-dated cheque enforceability.

### Public Source Families
Vendor PDC/post-dated cheque guides (SAP, Oracle, Dynamics 365, NetSuite, regional ERP vendors),
bank cheque clearing and deposit guides, post-dated cheque law summaries (jurisdiction-specific),
treasury/cash management texts, fraud-control guidance.

---

## 10. Cross-Module Authoring Reminders

1. Define every peer term locally; never write "as defined in module X."
2. Mark each peer **Required** or **Optional**, and define the stub for Required peers.
3. For optional peers, define the degraded mode and whether it is production-permitted.
4. State the exact journal templates and account purposes your module emits.
5. State every event your module publishes and consumes, with payload and idempotency.
6. Use the canonical names in `_meta/shared-dictionary.md`; if you need a different meaning,
   record an open question and state the local definition.
7. Test your specification with the §3.2 self-containment test in the standard.
8. Do not copy vendor text; paraphrase and cite. Do not consult source code.
9. Mark jurisdiction-specific rules with jurisdiction and effective date.
10. Verify every numeric example; reviewers will.
