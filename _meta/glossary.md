# Project Glossary — Canonical Business Terms

**Version:** 1.0.0  
**Status:** Reference for authors and reviewers; module specifications carry their own local  
glossaries and are normative for their modules.  
**Last updated:** 2026-12-06

This glossary keeps terminology consistent across independently written specifications. A module
specification must define locally every term it uses normatively; this list is the canonical meaning
to align with. Where a module needs a different meaning, it records an open question.

---

## A

**Account purpose** — A canonical business role for a ledger account (for example `AP_TRADE`), mapped
to an actual account by configuration. It allows posting rules to be expressed independently of the
chart of accounts.

**Accounting period** — A defined window in a ledger's fiscal calendar that accepts postings. Statuses:
`Future`, `Open`, `SoftClosed`, `Closed`, `PermanentlyClosed`.

**Accrual** — Recognition of an expense or revenue before the related invoice or cash movement, with a
planned reversal or settlement.

**Aging** — Classification of open items by how long they have been outstanding or overdue, usually in
buckets (current, 1–30, 31–60, 61–90, 90+ days).

**Allocation (cost)** — Distribution of a cost or revenue pool to receiving accounts or dimensions
using a fixed percentage, a driver, or a step-down/reciprocal method.

**Allocation (payment/receipt)** — Application of a payment or receipt amount to one or more open
items. Also called settlement or application.

**Approval matrix** — The policy that determines which roles must approve an action based on amount,
account, dimension, risk, or document type.

**Asset class** — A group of assets sharing depreciation policy, account determination, and
capitalization rules.

**Available balance** — The portion of a bank or cash balance that can be used, after holds, minimum
balances, and uncleared items.

## B

**Bank reconciliation** — The process of proving that the ledger balance for a bank account agrees with
the bank statement after accounting for timing differences and errors.

**Bank statement** — A bank-provided record of account activity for a period, with an opening balance,
lines, and a closing balance.

**Bounced cheque** — A cheque returned unpaid by the drawee bank, for example for insufficient funds,
stop payment, account closed, or a technical defect. Also called dishonoured cheque.

**Business partner** — A customer, supplier, or other organization or person with whom the enterprise
transacts. Core identity is owned by master data; ACP and ACR own their extensions.

**Business rule** — A normative statement that constrains or determines business behavior, with a
scope, enforcement point, and error when violated.

## C

**Capitalization** — Recording an expenditure as an asset rather than an expense, based on policy and
threshold.

**Cash application** — Matching a customer receipt to open invoices and recording the application,
including partial, on-account, and unapplied amounts.

**Cash count** — A physical count of cash by denomination, reconciled to the expected balance, with
variance investigation and approval.

**Cash position** — The current cash and bank balances by account, currency, and legal entity, with
ledger, bank-reported, and available views.

**Chart of accounts** — The structured list of ledger accounts, their types, natural balances, and
allowed purposes.

**Cheque** — A written order to a bank to pay a stated amount from a stated account. A post-dated
cheque carries a date later than the date of issue.

**Cheque custody** — Safekeeping and controlled movement of physical cheques, with a custodian,
location, and movement log.

**Clearing account** — A temporary ledger account used to hold amounts until the corresponding bank or
counterparty event is confirmed.

**Commitment (encumbrance)** — A reserved budget amount for a future expenditure, such as a purchase
order or contract.

**Control account** — A ledger account whose balance must equal the total of the related subledger
items, for example ACP trade payables versus open supplier items.

**Credit limit** — The maximum exposure allowed for a customer, by currency and legal entity, before a
hold or approval is required.

**Credit note** — A document that reduces the amount owed by a customer or to a supplier, linked to an
invoice or a return.

**CIP (construction in progress)** — An asset under construction that is not yet in service and
therefore not depreciated.

## D

**Debit note** — A document that increases the amount owed by a customer or reduces the amount owed to
a supplier, depending on the module's convention.

**Deferred revenue** — Revenue received or invoiced but not yet recognized, released over time or on
delivery.

**Depreciation** — Systematic allocation of an asset's depreciable amount over its useful life.

**Depreciation convention** — The policy that determines how much depreciation is taken in the period
of acquisition, transfer, or disposal (for example full month, half-year, mid-month, next month).

**Diminishing balance** — A depreciation method applying a fixed rate to the reducing net book value.

**Disposal** — Removal of an asset from service through sale, scrap, trade-in, donation, or retirement,
with gain or loss recognition.

**Dunning** — The structured process of reminding customers of overdue amounts and escalating
collection activity.

## E

**Effective date** — The business date from which a change applies. Effective-dated records allow
historical reconstruction.

**Encumbrance** — See commitment.

**End-of-service benefit (EOSB)** — A statutory termination benefit in some jurisdictions, calculated
from service length and final compensation. Also called gratuity or severance depending on
jurisdiction.

**Exchange rate** — The price of one currency in another, quoted as 1 unit of `from` equals `rate`
units of `to`, with a rate type and effective date.

**Exposure (credit)** — The total amount at risk from a customer, including open invoices, unapplied
cash treatment, and open orders, depending on policy.

**Exposure (FX)** — The net open position in a foreign currency that is subject to exchange-rate
movement.

## F

**Fiscal calendar** — The definition of fiscal years and periods used by a ledger, including
adjustment periods and year-end.

**Functional currency** — The currency of the primary economic environment in which a legal entity
operates and in which its ledger keeps its books.

**FX gain/loss (realized)** — The difference arising when a foreign-currency transaction is settled at
a rate different from its initial or carrying rate.

**FX gain/loss (unrealized)** — The difference arising when a foreign-currency monetary item is
revalued at a closing rate without settlement.

## G

**Gross-to-net** — The payroll calculation from gross earnings through deductions and contributions to
net pay.

**GR/IR** — Goods received but not invoiced, or invoiced but not received; a clearing account and
accrual process in procurement-linked payables.

## H

**Headcount** — The number of employees, often expressed as filled positions or full-time equivalents,
as of a date and organizational scope.

**Held for sale** — An asset classified as available for sale rather than for continuing use, with
depreciation ceased and measurement rules applied.

## I

**Impairment** — A reduction in an asset's recoverable amount below its carrying amount, recognized as
a loss.

**Imprest** — A fixed petty-cash float that is replenished to its original amount after disbursements
are recorded.

**Installment** — A scheduled portion of an invoice or payment due on a defined date.

**Intercompany** — Transactions between legal entities in the same group, requiring due-to/due-from
recognition, matching, and elimination.

**Invoice matching** — Comparison of a supplier invoice with purchase order and receipt evidence within
tolerances before approval and payment.

## J

**Journal entry** — A balanced set of debit and credit lines recording an accounting consequence in a
ledger, with a source, posting date, and period.

**Journal source** — The business event or module that originated a journal, used for traceability and
idempotency.

## L

**Leave accrual** — The entitlement an employee earns over time for paid absence, often with carry-
forward, expiry, and encashment rules.

**Legal entity** — A legally recognized organization with its own financial statements, functional
currency, and statutory obligations.

**Ledger** — An accounting book for a legal entity, with a chart of accounts, calendar, and functional
currency. Types include primary, secondary, tax, statutory, and management.

## M

**Monetary item** — An asset or liability to be received or paid in a fixed number of currency units;
subject to FX revaluation. Examples: receivables, payables, bank balances, loans.

**Multi-book** — Maintaining more than one ledger for the same legal entity, for example local GAAP and
IFRS, with separate postings and reconciliations.

## N

**Net book value** — Asset cost less accumulated depreciation and accumulated impairment.

**Non-monetary item** — An asset or liability not fixed in currency units, such as inventory, prepaid
expenses, or property; generally not revalued for FX under the closing-rate method.

## O

**Open item** — An unpaid or unapplied document balance that can be settled, cleared, or written off.

**Open period** — An accounting period that accepts normal postings.

## P

**Pay element** — A defined component of pay, such as base salary, overtime, bonus, tax, social
insurance, loan repayment, or benefit deduction.

**Pay group** — A set of employees processed together on the same payroll calendar and rules.

**Payroll run** — A processing instance that calculates pay for a pay group and period, progressing
through calculation, approval, commitment, payment, and close.

**Post-dated cheque (PDC)** — A cheque dated in the future, held until its maturity or deposit date.

**Posting date** — The accounting date that determines the ledger period for a journal.

**Proration** — Proportional allocation of an amount for a partial period, based on days, working
days, or another stated basis.

## R

**Rate type** — The business purpose of an exchange rate, such as spot, buying, selling, average,
historical, budget, or contractual.

**Realized FX** — See FX gain/loss (realized).

**Reconciliation** — The process of explaining the difference between two independently maintained
balances until they agree or the residual is documented.

**Recurring journal** — A journal template generated on a schedule, optionally with variable amounts
and automatic reversal.

**Revaluation** — Restating monetary items at a new exchange rate or assets at a new fair value,
depending on context; the module specification states which meaning applies.

**Revaluation reserve** — Equity reserve arising from the revaluation of property, plant, and
equipment under the revaluation model.

**Reversal** — An equal and opposite journal or document that cancels the accounting effect of an
earlier posted item, linked to the original.

## S

**Segregation of duties (SoD)** — The control that incompatible business capabilities are not performed
by the same actor, for example capturing, approving, and paying an invoice.

**Settlement** — Applying a payment or receipt to an open item, fully or partially.

**Snapshot** — A copy of master-data values stored on a transaction at a defined business point, used
as audit evidence and unaffected by later master-data changes.

**Soft close** — A period status that blocks normal postings but permits authorized adjustments.

**Subledger** — A subsidiary record of detailed open items and transactions that reconciles to a GNL
control account, such as ACP, ACR, FAS, or PDC.

**Suspense account** — A ledger account holding unidentified or unresolved amounts pending
investigation.

## T

**Tax code** — A configured tax treatment with jurisdiction, rate, recoverability, reverse-charge
flag, and effective dates.

**Three-way match** — Comparison of purchase order, goods receipt, and supplier invoice within
tolerances.

**Trial balance** — A listing of accounts with opening balances, period debits and credits, and closing
balances, proving that total debits equal total credits.

**Translation (currency)** — Conversion of a ledger's balances into a reporting currency using
closing, average, and historical rates, with the difference recorded in a translation reserve (CTA).

## U

**Unapplied cash** — A receipt not yet applied to an invoice, held as a customer credit or liability.

**Unrealized FX** — See FX gain/loss (unrealized).

## V

**Vendor/supplier** — A business partner from whom goods or services are purchased. ACP owns the
supplier payment and tax extension.

## W

**Withholding tax** — Tax withheld from a payment to a supplier or employee and remitted to the tax
authority on their behalf.

**Working capital** — The difference between current assets and current liabilities; ACP, ACR, and
inventory are its main operational components.

## Y

**Year-end close** — The process of closing a fiscal year, carrying forward balance sheet accounts,
rolling profit and loss into retained earnings, and opening the next year.

**YTD (year-to-date)** — Accumulated amounts from the start of the fiscal or calendar year to the
current period, used in payroll, tax, and reporting.

---

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial canonical glossary. |
