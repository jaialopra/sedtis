# Future-Period Entries — How Major ERPs Handle Them, and a Policy for This Project

**Version:** 1.0.0  
**Date:** 2026-12-10  
**Status:** Research and policy proposal; informative until approved  
**Scope:** Future-dated documents, future posting periods, parked/scheduled entries, recurring and
deferred schedules, commitments, and the “current register” question  
**Companion documents:** `_meta/regression-and-versioning-strategy.md`,
`_meta/ri18n-rl10n-design.md`, `_meta/specification-standard.md`

---

## 1. The Short Answer

There is **no universal “current register” that releases everything monthly**. Major ERPs separate
several different things that are often conflated:

1. **Document date** — the business date on the document (invoice date, delivery date, effective date).
2. **Posting/accounting date** — the date used to select the ledger period.
3. **Period status** — whether that period is open, on hold, future-enterable, or closed.
4. **Recognition date** — when revenue, expense, accrual, or deferral is recognized.
5. **Commitment** — a purchase order, sales order, or budget commitment that is not yet an actual.
6. **Scheduled/parked entry** — a document that exists but is not yet posted.
7. **Recurring/deferred schedule** — a template or schedule that generates entries at a configured
   frequency.

The common pattern is:

- Enter the document with its **business date**.
- Decide whether it can post now, must be **parked**, or must wait for a **future period** to open.
- If it is a recurring/deferred item, put it on a **schedule** with a configured frequency.
- Release it when the period opens, the event occurs, or the approval is given.

“Monthly” is common for accruals, deferrals, rent, leases, depreciation, and subscriptions — but it is
**not universal**. Payroll follows the pay period; billing follows the contract; commitments release on
receipt/invoice; recurring journals can be daily, weekly, monthly, quarterly, or annual.

---

## 2. What the Major Systems Do

| System | Future-period mechanism | Parked/scheduled state | Release pattern |
|---|---|---|---|
| **SAP ERP / S/4HANA** | Posting periods are opened/closed by fiscal-year variant; multiple periods can be open at once. Future posting is controlled by period status and account intervals. | Parked documents; “Future Date Post” parks and releases on a specified date; recurring documents and accrual/deferral schedules. | Manual or scheduled release; period opening; recurring schedule; event-driven. |
| **Oracle Fusion / EBS** | Accounting periods have statuses such as Open, Future, Future Enterable, Closed. AutoInvoice can derive a GL date into an open or future-enterable period; if no open period exists, it may use the first subsequent future period, otherwise reject. | Holds, pending invoices, payment scheduling, recurring invoices, deferred revenue/expense. | Period opening; AutoInvoice date derivation; scheduled payment; recurring/deferred schedule. |
| **Microsoft Dynamics 365 Finance** | Ledger calendar periods have status Open, On hold, or Permanently closed; module access can be restricted by user group. Future periods can be open, but posting is controlled. | Pending vendor invoices, pending approvals, recurring journals, accrual schemes, budget register. | Period status change; workflow approval; recurring/accrual schedule; budget/commitment release. |
| **NetSuite** | Accounting Period Window keeps a configured minimum number of current and future periods open (1–1,000); future periods outside the window are locked. Override Period Restrictions permission can post outside the window. | Pending approval, recurring journal entries, deferred revenue, scheduled bills. | Window unlock; manual unlock; approval; recurring/deferred schedule. |
| **ERPNext** | Accounting Period closes posting dates; its end date must be today or earlier. Future posting is controlled by posting-date permissions, workflow, or period settings rather than a future period record. | Draft, pending approval, recurring invoices, deferred revenue, subscription. | Manual posting; workflow; recurring/subscription schedule. |
| **Odoo** | Lock dates prevent posting on or before a date; the accounting date is moved to the day after the lock date. Future-dated invoices are possible, but period control is lighter than SAP/Oracle. | Draft, recurring invoices, deferred revenue/expense, subscription. | Manual posting; lock-date exception; recurring/subscription schedule. |

### 2.1 What this tells us

- **Future-period posting is a configuration choice, not a universal rule.** Some systems open a
  window of future periods; some allow only the current period; some rely on permissions/workflow.
- **Parked/pending is the common alternative to posting into a not-yet-open period.** The document is
  captured but not in the ledger.
- **Recurring/deferred schedules are the common alternative to “release everything monthly.”** The
  frequency is configured per obligation.
- **Commitments and budgets are not actuals.** They live in separate ledgers/registers until the
  event occurs.
- **The “current register” is not a standard term.** Use specific registers: parked documents,
  scheduled entries, recurring journals, deferred schedules, commitments, pending invoices.

---

## 3. The Four Dates (Do Not Conflate Them)

| Date | Meaning | Example |
|---|---|---|
| **Document date** | The business date on the document | Invoice date, delivery date, contract start |
| **Posting date / accounting date** | The date that selects the ledger period | GL date, accounting date |
| **Recognition date** | When revenue/expense/accrual is recognized | Deferred revenue release date |
| **Cash/value date** | When payment or value settles | Payment value date, cheque maturity |

A future-dated **document** can have a current **posting date** (if the event is already recognizable)
or a future **posting date** (if the period is open/enterable). A future-dated **rule** is a different
thing again: it is effective-dated configuration, not a transaction.

---

## 4. Recommended Policy for This Project

### 4.1 Period model

- Each ledger has a fiscal calendar with periods.
- Period statuses: `Future`, `Open`, `SoftClosed`, `Closed`, `PermanentlyClosed`.
- Only `Open` accepts normal postings; `SoftClosed` accepts authorized adjustments; `Closed` and
  `PermanentlyClosed` accept none.
- A configured **future-period window** (for example, current + next 1–3 periods) may be open or
  future-enterable; outside the window, park/schedule.
- Period opening is a controlled close-process step, not an automatic monthly free-for-all.

### 4.2 Entry states

```text
Draft → Parked → Scheduled → Approved → Posted → Reversed
```

- **Draft:** captured, not validated for posting.
- **Parked:** complete but waiting for a period/approval/event.
- **Scheduled:** has a release date or recurrence.
- **Approved:** cleared by workflow; may still wait for the period.
- **Posted:** in the ledger; immutable.
- **Reversed:** corrected by a linked reversal.

### 4.3 Release policies

| Policy | Use | Example |
|---|---|---|
| `AUTO_ON_PERIOD_OPEN` | Post when the target period opens | Future-dated invoice for next month |
| `AUTO_ON_DATE` | Post on the effective/release date | Scheduled journal, payment value date |
| `MANUAL_APPROVAL` | A human releases | High-value accrual, sensitive adjustment |
| `EVENT_DRIVEN` | Post when the business event occurs | Goods receipt, delivery, invoice match |
| `RECURRING_SCHEDULE` | Generate on a configured frequency | Rent, lease, subscription, depreciation |
| `DEFERRED_SCHEDULE` | Release over a recognition schedule | Deferred revenue/expense, prepayment |

### 4.4 Module-specific rules

- **GNL:** posting period gate; parked/recurring journals; accrual/deferral schedules; no future
  posting into a closed period.
- **ACP/ACR:** invoice date and posting date separate; future-dated invoices can be parked or posted
  to an open future period; due date drives aging; revenue/expense recognition per schedule.
- **PUR/SAL:** purchase orders and sales orders are commitments, not actuals; they do not post until
  receipt/delivery/invoice; future delivery dates are normal.
- **INV:** stock moves post when they occur; planned receipts/issues and forecasts are separate; do
  not post future stock movements as actuals.
- **PYR:** future-dated hires/terminations/roster changes are master data or schedules; payroll run
  actualizes; no future GL posting until the run is committed.
- **VAT/GDT/GEC:** future-dated rules/rates are effective-dated configuration; returns are filed for
  a period, not in advance; e-invoicing follows the transaction date and clearance rules.
- **TNA:** future rosters/leave are planning data; attendance actualizes; payroll input follows the
  period.
- **PRJ/SUB:** billing schedules and revenue recognition are scheduled; invoices post when generated.

### 4.5 Controls

- Future-dated transaction permission by role and module.
- Maximum future window (days/periods) and maximum backdate window.
- Approval for future-dated or high-value entries.
- Parked/scheduled register with aging and ownership.
- Period close checklist and cut-off.
- Audit trail for release, override, and period opening.
- Reports: parked entries, scheduled entries, future-period exposure, commitments, deferred balances.

---

## 5. What to Add to the Specifications

The functional specs already have period status, effective dating, accruals/deferrals, recurring
journals, and commitments in several modules. What is missing is a **consistent temporal-entry policy**:

1. A shared definition of document date vs posting date vs recognition date.
2. A shared entry-state model (`Draft`, `Parked`, `Scheduled`, `Approved`, `Posted`, `Reversed`).
3. A period-status gate and future-period window.
4. Release policies (`AUTO_ON_PERIOD_OPEN`, `MANUAL_APPROVAL`, `EVENT_DRIVEN`,
   `RECURRING_SCHEDULE`, `DEFERRED_SCHEDULE`).
5. Module-specific rules for future-dated documents and commitments.
6. Reports for parked/scheduled/future exposure.
7. Audit and approval controls.

This belongs in a **cross-module temporal-entry standard** (or a module such as GNL for the period
gate) plus module-specific FRs, not in one giant module.

---

## 6. Questions for You

1. Do you want to allow **future-dated transactions** at all, or only future-dated **rules/schedules**?
2. How many future periods should be open/enterable at once — 1, 2, 3, or configurable?
3. Should future-dated entries appear in **current operational reports** (with a flag), or only in a
   parked/scheduled register?
4. Which release policies do you want by default: auto-on-period-open, manual approval, or event-driven?
5. What is the maximum backdate window, and who can override it?
6. Do you want a separate `SCH` (scheduled) module, or a state inside each transaction module?
7. What frequency defaults do you want: monthly for accruals/deferrals/rent, per pay period for
   payroll, billing frequency for subscriptions?
8. Should future-dated commitments (POs/SOs) be visible in budget reports? At what confidence?
9. How should statutory reports treat future-dated entries — exclude, disclose, or include in a
   separate future-period column?
10. Who approves opening a future period or posting outside the window?

---

## 7. Sources

| Source | Publisher | URL | Use |
|---|---|---|---|
| Opening and Closing Posting Periods | SAP | https://help.sap.com/docs/SAP_ERP/4987f8bd808e451fa2cb8268e605e792/eb7fd1538cdf4608e10000000a174cb4.html?locale=en-US | Multiple posting periods, period control |
| Future Date Post / Park and Hold | SAP | https://help.sap.com/docs/SAP_SUPPLIER_RELATIONSHIP_MANAGEMENT/5cd86364e18a49c6a01a79557b61416a/d183e301fbad48d9890cc83968751b5a.html?locale=en-US | Parked documents, future release |
| Accounting Date Derivation During AutoInvoice Import | Oracle | https://docs.oracle.com/en/cloud/saas/financials/26c/faofc/accounting-date-derivation-during-autoinvoice-import.html | Open/future period date derivation |
| AutoInvoice Interface — GL_DATE | Oracle | https://docs.oracle.com/en/cloud/saas/financials/26c/faofc/autoinvoice-interface-table-ra-interface-lines-all.html | GL date must be open or future-enterable |
| Mass financial period close | Microsoft | https://learn.microsoft.com/en-us/dynamics365/finance/general-ledger/tasks/mass-financial-period-close | Period status Open/On hold/Permanently closed |
| Rules for Future Accounting Periods | Oracle NetSuite | https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N1451349.html | Period window, future-period locking |
| Fiscal year errors and opening balances | Frappe ERPNext | https://docs.frappe.io/erpnext/fiscal-year-and-opening-balance-problems | Accounting Period end date cannot be future; use permissions/workflow |
| Year-end closing | Odoo | https://www.odoo.com/documentation/18.0/applications/finance/accounting/reporting/year_end.html | Lock dates; accounting date moved after lock |

---

## 8. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-10 | ERP Functional Specs project | Initial comparison of future-period practices and proposed temporal-entry policy. |
