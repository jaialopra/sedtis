# ERP Module Map, Ownership, and Independence Analysis

**Version:** 2.4.0  
**Status:** Informative for implementers; normative for reviewers  
**Last updated:** 2026-12-11

> Each module is specified independently. This map shows how the business domains fit together and
> where ownership boundaries lie. It is **not** a substitute for the interface contracts inside each
> module's `SPEC.md`; those contracts are local and complete. A team building one module should need
> only that module's specification plus the stubs it defines.

---

## 1. Module Index

| ID | Directory | Module | Mission | Required peers | Optional peers |
|---|---|---|---|---|---|
| GNL | `GeneralLedger` | General Ledger | Accounting truth: chart of accounts, journals, periods, close, statements | — | MCR, ACP, ACR, CSB, FAS, PYR, PDC |
| MCR | `MultiCurrency` | MultiCurrency | Currency and rate management, conversion, revaluation, translation | — | GNL, ACP, ACR, CSB, FAS, PYR, PDC |
| ACP | `AccountsPayable` | Accounts Payable | Supplier invoices, matching, approvals, payments, withholding | GNL | MCR, CSB, PDC, FAS, tax service |
| ACR | `AccountsReceivable` | Accounts Receivable | Customer invoices, receipts, application, credit, collections | GNL | MCR, CSB, PDC, ACP, tax service |
| CSB | `CashAndBank` | Cash and Bank | Bank/cash accounts, payments/receipts execution, reconciliation, liquidity | GNL | MCR, ACP, ACR, PYR, PDC, bank feeds |
| FAS | `FixedAssets` | Fixed Assets | Asset lifecycle, depreciation, revaluation, impairment, disposal | GNL | MCR, ACP, HRS |
| HRS | `HumanResources` | Human Resources | Workforce administration, org, leave, time, benefits, performance, recruiting | — | PYR, GNL, CSB, FAS |
| PYR | `Payroll` | Payroll | Gross-to-net payroll, statutory deductions, payments, postings | GNL | HRS, CSB, MCR, FAS |
| PDC | `PostDatedCheques` | Post-Dated Cheques | Cheque register, custody, maturity, clearing, dishonour, discounting | GNL | ACR, ACP, CSB, MCR |
| PSC | `PayrollScripting` | Payroll Scripting | Governed payroll calculation-script authoring, testing, approval, execution | PYR | HRS, MCR |
| PPL | `PayrollPlugin` | Payroll Plugin | Payroll localization/extension-pack lifecycle, compatibility, certification | PYR | PSC, HRS, CSB, GNL |
| UPR | `UAEPayrollRegulatoryCompliance` | UAE Payroll Regulatory Compliance | WPS, EOSB, GPSSA, ILOE, Emiratisation rule packs and filings | PYR | HRS, CSB, GNL |
| UEI | `UAEEInvoicingCompliance` | UAE E-Invoicing Compliance | PINT AE, five-corner ASP exchange, FTA reporting, retention | ACR, ACP | VAT, MDM |
| ZAT | `SaudiZatca` | Saudi ZATCA | Fatoora generation, clearance, reporting, QR, hash chain | ACR, ACP | VAT, MDM |
| SRC | `SaudiRegulatoryCompliance` | Saudi Regulatory Compliance | GOSI, WPS/Mudad, EOSB, Qiwa, Nitaqat | PYR | HRS, CSB, GNL |
| VAT | `GCCVAT` | GCC VAT | Country-parameterized VAT determination, returns, reconciliation | ACR, ACP | GNL, UEI, ZAT |
| GED | `GCCEmployeeDocuments` | GCC Employee Documents | Statutory employee/dependent documents, copies, expiry, renewal | HRS | PYR, CSB, government portals |
| JUR | `RegulatoryJurisdiction` | Regulatory Jurisdiction | Jurisdiction hierarchy, assignments, effective-dated rule-pack registry/resolution | None | All regulatory modules, FAS/DEP |
| CSL | `CustomizationScripting` | Customization Scripting | Business-rule language, script registry, jurisdiction-scoped versions, execution | JUR | DEP, VAT, GED, PSC, UPR/SRC |
| DEP | `FlexibleDepreciation` | Flexible Depreciation | Configurable depreciation method definitions, schedules, formula methods | FAS | CSL, JUR, MCR |
| RIN | `RI18n` | Regulatory Internationalization | Regulatory variation model, bindings, profiles, layouts, pack manifests, conformance | JUR | RLN, CSL, PPL, all consumers |
| RLN | `RL10n` | Regulatory Localization | Country-pack catalog, change intake, impact, certification, release, monitoring, retirement | JUR, RIN | Module owners, legal, tenants |
| QPR | `QatarPayrollRegulatoryCompliance` | Qatar Payroll Regulatory Compliance | GRSIA, WPS, EOSB, Qatarisation, minimum wage, contract authentication, final settlement | PYR | HRS, CSB, GNL, GED, JUR |
| GDT | `GCCDirectTax` | GCC Direct Tax | CIT, Zakat, WHT, TP, DMTT, tax provision, returns, assessments, payments | GNL, JUR | ACP, ACR, FAS, MCR, DEP, PYR, QPR, SRC |
| GEC | `GCCExciseAndCustoms` | GCC Excise and Customs | Excise, customs declarations, tariff, origin, valuation, duty, import VAT, drawback, landed cost | ACP, ACR | GNL, FAS, VAT, JUR, MCR, GDT |
| TNA | `TimeAndAttendance` | Time and Attendance | Biometric devices/enrollment, punch capture, shifts/rosters, attendance, overtime, timesheets, payroll input | HRS | PYR, GED, JUR, CSB |
| MDM | `MasterData` | Master Data Management | Customer/supplier/item/contact/address/UoM/price-list master, dedup/merge, data quality | GNL | MCR, VAT, ACP, ACR, HRS, INV, SAL, PUR |
| SAL | `SalesOrderManagement` | Sales and Order Management | Quotations, sales orders, pricing, delivery, returns, sales agreements | MDM, VAT, INV, ACR | MCR |
| PUR | `Procurement` | Procurement | Requisitions, RFQ, purchase orders, receipts, returns, supplier scorecards | MDM, INV, ACP, GNL | VAT, GEC, MCR |
| INV | `InventoryWarehouse` | Inventory and Warehouse | Stock moves, warehouses, lots/serials, counts, valuation, replenishment | GNL, PUR, SAL | ACP, ACR, GEC, MDM |
| EXP | `ExpenseManagement` | Expense Management | Expense claims, receipts, policy limits, advances, reimbursement, card import | HRS, GNL, ACP | VAT, PRJ (future), CRD (external), PYR, MCR |
| CRM | `CRM` | Customer Relationship Management | Leads, opportunities, pipeline, activities, campaigns, customer 360, conversion to SAL | MDM, SAL | ACR, HLP, DOC, HRS |
| PRJ | `Projects` | Projects and Timesheets | Projects, tasks, timesheets, budgets, billing, job costing, resources | HRS, GNL, ACR | SAL, EXP, TNA, MDM, DOC |
| HLP | `Helpdesk` | Helpdesk and Support | Tickets, queues, SLAs, escalation, knowledge, entitlement | MDM | CRM, ACR, SAL, DOC |
| SUB | `SubscriptionBilling` | Subscription and Recurring Billing | Plans, subscriptions, recurring invoices, usage, proration, renewals, revenue handoff | MDM, ACR, VAT, GNL | SAL, DOC |
| DOC | `DocumentManagement` | Document Management | General documents, versions, metadata, retention, legal hold, e-signature evidence | GNL, ACP, ACR | HRS, GED, SIGN (external) |

"Required" means full production behavior needs the peer contract. Development and acceptance always
use the local stub defined in the module's §7.8.

---

## 2. Dependency Graph (Business View)

```text
                    +-------------------+
                    |   MultiCurrency   |
                    | rates/conversion  |
                    +---------+---------+
                              | rate views, revaluation inputs
                              v
+--------+   postings   +-----------+   chart/period validation   +--------+
|  ACP    |------------->|           |<-----------------------------|  GNL    |
|  ACR    |------------->|    GNL     |<-----------------------------|        |
|  CSB    |------------->|           |                              +--------+
|  FAS    |------------->|           |                                   ^
|  PYR    |------------->|           |                                   |
|  PDC   |------------->|           |                                   |
+--------+              +-----------+                                   |
    |                         ^                                       |
    | payment/receipt         | period status                         |
    v                         |                                       |
+--------+   execution   +-----------+                               |
|  ACP/ACR |-------------->|    CSB     |-------------------------------+
+--------+               +-----------+
    |                         ^
    | cheque instructions     | deposit/clear
    v                         |
+--------+                    |
|  PDC   |--------------------+
+--------+
    ^
    | cheque register / open-item linkage
    +---------------- ACP / ACR

+--------+   employee/comp   +-----------+   payroll input   +--------+
|   HRS   |------------------>|  Payroll  |------------------>|   GNL   |
+--------+                   +-----------+                   +--------+
                                  |
                                  | payment file
                                  v
                                +--------+
                                |   CSB   |
                                +--------+

+--------+   capitalization   +-----------+
|   ACP   |------------------->|    FAS     |------------------> GNL
+--------+                    +-----------+
```

Arrows show business data or instruction flow, not technical calls. Every arrow is backed by an
interface contract in the producing and consuming module specifications.

---

## 3. Ownership Boundaries

### 3.1 What Each Module Owns

| Module | Owned aggregates and records |
|---|---|
| GNL | Chart of accounts, ledgers, fiscal calendars, periods, journals, recurring journals, allocations, close runs, financial statement definitions, account balances, intercompany entries, budgets |
| MCR | Currencies, rate types, exchange rates, rate sources, revaluation runs, translation runs, FX exposure positions, rounding rules |
| ACP | Supplier invoices, credit/debit notes, match results, payment proposals, payments, remittances, supplier open items, withholding lines, supplier statements, disputes, payment holds |
| ACR | Customer invoices, credit/debit notes, receipts, receipt applications, unapplied cash, customer open items, credit profiles, dunning runs, collection cases, promises to pay, write-offs, refunds, disputes |
| CSB | Banks, bank accounts, cash accounts, bank statements, statement lines, bank transactions, transfers, reconciliations, matching rules, outstanding items, cash counts, petty cash, cash positions, forecasts, payment execution records |
| FAS | Asset classes, assets, books, depreciation policies, schedules, depreciation runs, transfers, revaluations, impairments, disposals, physical counts, tags, CIP records |
| HRS | Org units, jobs, positions, grades, locations, employees, employments, assignments, contracts, compensation, benefits, leave balances/requests, time sheets, performance reviews, courses, requisitions, candidates, offers, cases, HRS documents, headcount plans |
| PYR | Pay groups, payroll calendars, pay elements, employee pay data, tax profiles, social insurance schemes, payroll runs, payslips, loans, garnishments, arrears, retro adjustments, payment instructions, year-to-date balances, statutory reports |
| PDC | Cheque register, cheque books, cheque lifecycle events, allocations, deposit batches, clearing events, bounce events, replacements, endorsements, discounting, stop payments, party cheque profiles, custody records, PDC reconciliations |

### 3.2 What Each Module Only Reads or Snapshots

| Module | External data used | Snapshot behavior |
|---|---|---|
| ACP | Supplier, payment terms, tax codes, currency/rates, bank accounts, PDC status, asset capitalization result | Supplier/tax/terms at capture; rate at posting; bank at payment |
| ACR | Customer, credit profile, payment terms, tax codes, currency/rates, bank accounts, PDC status | Customer/tax/terms at invoice; rate at posting; bank at receipt |
| CSB | ACP/PYR payment instructions, ACR/PDC deposit instructions, GNL account mapping, MCR rates | Payment/receipt details at execution; rate at posting |
| FAS | Supplier/ACP invoice, currency/rates, employee custodian, GNL accounts | Cost and vendor at capitalization; rate at capitalization; custodian at assignment |
| HRS | Legal entity, currency, bank accounts, GNL dimensions | Legal entity at hire; bank at enrollment; dimension at assignment |
| PYR | Employee/compensation/leave/time from HRS, tax tables, social insurance rules, currency/rates, bank accounts | Employee and compensation at calculation; tax/statutory parameters by effective date |
| PDC | Customer/supplier, ACR/ACP open items, bank accounts, currency/rates, GNL accounts | Party and cheque details at registration; rate at posting; bank at deposit |
| GNL | Subledger journals, MCR revaluation, periods | Source journal details at posting; no master-data snapshot needed |
| MCR | Open monetary items, GNL balances, rate sources | Rate at run; open-item balances at revaluation date |

### 3.3 Double-Ownership Prohibitions

- Only ACP posts supplier-invoice, supplier-payment, and supplier-withholding entries.
- Only ACR posts customer-invoice, receipt, credit-control write-off, and dunning-fee entries.
- Only CSB posts bank/cash transactions, bank charges, interest, and reconciliation adjustments.
- Only FAS posts depreciation, impairment, revaluation, and disposal entries.
- Only PYR posts payroll expense, payroll liabilities, and payroll payment entries.
- Only PDC posts cheque-clearing and dishonour entries.
- Only MCR posts unrealized revaluation and translation entries.
- Only GNL posts allocations, recurring journals, year-end close, and consolidation/elimination entries.
- A module may post a *reversal* of its own entry; it may not reverse another module's entry.

---

## 4. Integration Edges

| From | To | Business content | Interface (canonical) | Required? |
|---|---|---|---|---|
| ACP | GNL | Supplier invoice/credit/payment/write-off journals | `EXT-ACP-GNL-01` | Yes |
| ACP | MCR | Rate lookup and realized FX method | `EXT-ACP-MCR-01` | Optional |
| ACP | CSB | Payment execution instruction and status | `EXT-ACP-CSB-01` | Optional |
| ACP | PDC | Issued post-dated cheque instruction | `EXT-ACP-PDC-01` | Optional |
| ACP | FAS | Asset capitalization candidate | `EXT-ACP-FAS-01` | Optional |
| ACR | GNL | Customer invoice/credit/receipt/write-off journals | `EXT-ACR-GNL-01` | Yes |
| ACR | MCR | Rate lookup and realized FX method | `EXT-ACR-MCR-01` | Optional |
| ACR | CSB | Receipt deposit/credit confirmation | `EXT-ACR-CSB-01` | Optional |
| ACR | PDC | Received post-dated cheque registration | `EXT-ACR-PDC-01` | Optional |
| ACR | ACP | Customer/supplier netting | `EXT-ACR-ACP-01` | Optional |
| CSB | GNL | Bank/cash/reconciliation journals | `EXT-CSB-GNL-01` | Yes |
| CSB | MCR | Rate lookup | `EXT-CSB-MCR-01` | Optional |
| CSB | ACP | Payment settlement confirmation | `EXT-CSB-ACP-01` | Optional |
| CSB | ACR | Receipt settlement confirmation | `EXT-CSB-ACR-01` | Optional |
| CSB | PDC | Cheque deposit/clearing confirmation | `EXT-CSB-PDC-01` | Optional |
| FAS | GNL | Capitalization/depreciation/disposal journals | `EXT-FAS-GNL-01` | Yes |
| FAS | MCR | Rate lookup | `EXT-FAS-MCR-01` | Optional |
| FAS | ACP | Acquisition invoice reference | `EXT-FAS-ACP-01` | Optional |
| HRS | PYR | Employee, compensation, leave, time, benefits inputs | `EXT-HRS-PYR-01` | Optional |
| HRS | GNL | Labor cost allocation dimensions | `EXT-HRS-GNL-01` | Optional |
| HRS | CSB | Employee bank details | `EXT-HRS-CSB-01` | Optional |
| HRS | FAS | Asset custodian | `EXT-HRS-FAS-01` | Optional |
| PYR | GNL | Payroll expense/liability/payment journals | `EXT-PYR-GNL-01` | Yes |
| PYR | CSB | Net pay payment instruction | `EXT-PYR-CSB-01` | Optional |
| PYR | MCR | Rate lookup | `EXT-PYR-MCR-01` | Optional |
| PYR | HRS | Employee data request | `EXT-PYR-HRS-01` | Optional |
| PDC | GNL | Cheque clearing/dishonour/discounting journals | `EXT-PDC-GNL-01` | Yes |
| PDC | ACR | Received-cheque open-item linkage | `EXT-PDC-ACR-01` | Optional |
| PDC | ACP | Issued-cheque open-item linkage | `EXT-PDC-ACP-01` | Optional |
| PDC | CSB | Deposit/clearing instruction | `EXT-PDC-CSB-01` | Optional |
| PDC | MCR | Rate lookup | `EXT-PDC-MCR-01` | Optional |
| GNL | MCR | Revaluation and translation postings | `EXT-GNL-MCR-01` | Optional |
| GNL | ACP/ACR/CSB/FAS/PYR/PDC | Period status and account validation | `EXT-GNL-<MOD>-01` | Optional |
| MCR | ACP/ACR/CSB | Open-item exposure for revaluation | `EXT-MCR-<MOD>-01` | Optional |

The arrow direction is the direction of the primary request. Confirmation events flow back.

---

## 5. Independence Analysis

This table states what each module can do with no peers, what its stub kit must cover, and which
production mode requires a peer.

| Module | Fully standalone capability | Stub kit required | Production without peer |
|---|---|---|---|
| GNL | Manual journals, chart, periods, close, financial statements, single currency | Subledger journal feeder stub; rate stub | Works alone; subledger control accounts remain manual |
| MCR | Currency/rate tables, conversion calculator, rate history, exposure from supplied balances | GNL journal stub; open-item feeder stub | Calculation-only revaluation/translation; no GNL posting |
| ACP | Invoice capture, matching, approval, aging, settlement against manual payments, single currency | GNL journal stub; rate stub; bank payment stub; PDC stub; asset stub | Manual payment execution; no PDC; single currency; capitalization recorded locally and exported |
| ACR | Invoicing, receipts, application, credit, dunning, aging, single currency | GNL journal stub; rate stub; bank deposit stub; PDC stub | Manual deposit confirmation; no PDC; single currency |
| CSB | Bank/cash account setup, statement entry, reconciliation, cash position, single currency | GNL journal stub; rate stub; payment/receipt instruction stubs | Manual payment/receipt posting; no automated execution; no PDC clearing |
| FAS | Asset register, depreciation, transfers, disposals, single currency | GNL journal stub; rate stub; ACP invoice stub | Manual capitalization; single currency |
| HRS | Org, employee lifecycle, leave, time, benefits, performance, recruiting | Payroll input export; no GNL dependency | Full HRS; payroll input exported; labor allocation not posted |
| PYR | Manual employee input, gross-to-net, payslips, payment file, single currency | GNL journal stub; bank payment stub; HRS employee stub; rate stub | Payments executed manually; no HRS feed |
| PDC | Cheque register, maturity, custody, clearing, dishonour, standalone document references | GNL journal stub; ACR/ACP open-item stubs; bank deposit stub; rate stub | Cheque register and clearing tracked with external document references; manual deposit confirmation |

**Independence rule:** a module may mark a peer Required in production, but it must still pass its
own acceptance suite against the stub. No module's test suite may require another module's
specification or implementation.

---

## 6. Cross-Module Business Invariants

These must hold in every specification that touches them:

1. **One source, one journal.** Each business event produces at most one journal per ledger, identified
   by `source_event_id`.
2. **Control-account equality.** The subledger's open-item total equals the related GNL control-account
   balance at every period close, within documented rounding.
3. **Settlement conservation.** For any document, `original_amount = settled_amount + outstanding_amount + written_off_amount`.
4. **Allocation conservation.** For any payment or receipt, `amount = applied_amount + unapplied_amount + refunded_amount`.
5. **FX symmetry.** The sum of realized and unrealized FX differences for a settled item equals the
   total functional-currency difference between initial recognition and final settlement.
6. **Period integrity.** No posting to a `Closed` or `PermanentlyClosed` period; adjustments require
   authority and evidence.
7. **Bank-leg ownership.** The transaction module owns the bank leg of its settlement; PDC owns the
   bank leg of cheque clearing. When PDC is present, ACR/ACP post the party and clearing sides only, and
   PDC posts `BANK_MAIN`. CSB posts only its own ancillary bank effects and never re-posts a peer's bank
   leg.
8. **Immutability.** Posted documents and journals are not edited; corrections are reversals or new
   documents.
9. **Approval evidence.** Every approval records actor, role, timestamp, policy, and decision; the
   same actor cannot satisfy two required steps where segregation is mandated.
10. **Snapshot stability.** Later master-data changes do not alter transaction snapshots.
11. **Event idempotency.** Replaying an event or interface request never duplicates a business effect.

---

## 7. Period-End Interaction Summary

| Module | Close inputs | Close outputs | Blocks close of |
|---|---|---|---|
| HRS | Final time/leave changes | Approved time and leave for payroll | PYR |
| PYR | HRS inputs, pay data | Committed payroll, liabilities, payment file | GNL, CSB |
| ACP | Approved invoices, receipts, rates | ACP subledger close, payment run, control reconciliation | GNL |
| ACR | Invoices, receipts, credit decisions | ACR subledger close, dunning, control reconciliation | GNL |
| CSB | Statements, payment/receipt confirmations | Reconciled bank/cash balances | GNL |
| FAS | Capitalizations, disposals, depreciation policy | Depreciation run, asset register reconciliation | GNL |
| PDC | Cheque lifecycle events | Clearing reconciliation, matured cheques | GNL, ACR/ACP |
| MCR | Open items, rates, balances | Revaluation and translation journals | GNL |
| GNL | All subledger closes, adjustments | Closed period, statements, retained earnings | Reporting |

Each module's §9.4 restates its own close tasks and does not require this table.

---

## 8. Regulatory and Payroll Extension Modules

These modules extend the core financial and payroll domains. They follow the same ownership and
independence rules. Their detailed briefs and source packs are in `_meta/regulatory-briefs.md` and
`_meta/regulatory-source-pack.md`.

| Module | Owns | Reads / consumes | Posts to GNL? |
|---|---|---|---|
| PSC | Script definitions, versions, tests, approvals, execution results | Pay-element metadata, employee inputs, rates | No |
| PPL | Plugin registry, manifests, compatibility, certification, activation | Payroll extension points, script runtime, vendor packages | No |
| UPR | UAE WPS obligations/files, EOSB entitlements, GPSSA/ILOE contributions, Emiratisation snapshots | Payroll run, employee/contract data, bank accounts | No; PYR posts |
| UEI | UAE e-invoice register, PINT AE validation, ASP/FTA status, retention evidence | ACR/ACP invoice data, VAT determination, master data | No |
| ZAT | Saudi e-invoice register, UBL/QR/hash, clearance/reporting status, CSID evidence | ACR/ACP invoice data, VAT determination, master data | No |
| SRC | GOSI contributions, WPS/Mudad files, EOSB, Qiwa/Nitaqat snapshots | Payroll run, employee/contract data, bank accounts | No; PYR posts |
| VAT | Tax jurisdiction/rule packs, determinations, returns, reconciliations | ACR/ACP transactions, GNL tax balances, e-invoice data | No; ACR/ACP post tax |
| GED | Employee/dependent document register, copies, expiry, renewals, verification | HRS employee/dependent master, bank evidence | No |
| RIN | Regulatory variation points, bindings, localization profiles, statutory layouts, field sets, authority profiles, local extensions, pack manifests, conformance profiles and runs | Jurisdiction path and pack context, pack manifests, module declarations, scripts | No |
| RLN | Country-pack catalog, regulatory changes and legal sources, impact assessments, work items, translation reviews, releases, certifications, deployments, monitoring, coverage, horizon, retirement, localization kit | Jurisdiction registry, RIN manifests and bindings, module contracts, legal opinions, tenant data | No |
| QPR | Qatar establishment/worker classification, GRSIA contributions, WPS obligations/files, EOSB, Qatarisation, rule packs, final settlements, filing evidence | PYR payroll extract, HRS contract data, CSB payment execution, GED document status | No; PYR posts |
| GDT | Tax profiles, periods, CIT/Zakat/WHT/TP/DMTT computations, provisions, returns, assessments, payments, rule packs | GNL trial balance, FAS tax depreciation, ACP/ACR invoices, JUR packs | No; GNL posts |
| GEC | Excise registrations/goods/rates, stamps, excise returns, customs declarations, tariff, valuation, duty, drawback, landed cost | ACP import invoices, ACR sales, VAT determination, FAS cost, JUR packs | No; ACP/ACR/GNL/FAS post |
| TNA | Biometric devices, enrollments, punches, shifts, rosters, attendance, overtime, exceptions, timesheets, payroll time inputs, rule packs | HRS employee/leave, PYR payroll codes, GED eligibility, JUR packs | No; PYR posts |

### 8.1 Integration Edges

| From | To | Business content | Canonical interface family | Required? |
|---|---|---|---|---|
| PSC | PYR | Execute a script version and return calculation results | `EXT-PSC-PYR-01` | Yes (production) |
| PYR | PSC | Pay-element metadata and input/output definitions | `EXT-PSC-PYR-02` | Yes |
| PPL | PYR | Register/activate extension points | `EXT-PPL-PYR-01` | Yes (production) |
| UPR | PYR | UAE payroll inputs and rule results | `EXT-UPR-PYR-01` | Yes |
| UPR | HRS | Nationality, contract, service, establishment data | `EXT-UPR-HRS-01` | Yes |
| UPR | CSB | WPS payment/file execution | `EXT-UPR-CSB-01` | Optional |
| UEI | ACR/ACP | Sales/purchase invoice and credit-note data | `EXT-UEI-ACR-01`, `EXT-UEI-ACP-01` | Yes |
| UEI | ASP | PINT AE exchange and FTA reporting | `EXT-UEI-ASP-01` | Yes (external) |
| ZAT | ACR/ACP | Sales/purchase invoice and credit-note data | `EXT-ZAT-ACR-01`, `EXT-ZAT-ACP-01` | Yes |
| ZAT | ZATCA | Clearance/reporting API | `EXT-ZAT-FATOORA-01` | Yes (external) |
| SRC | PYR | Saudi payroll inputs and rule results | `EXT-SRC-PYR-01` | Yes |
| SRC | HRS | Contract/nationality/service data | `EXT-SRC-HRS-01` | Yes |
| SRC | CSB | WPS/GOSI payment execution | `EXT-SRC-CSB-01` | Optional |
| VAT | ACR/ACP | Tax determination | `EXT-VAT-ACR-01`, `EXT-VAT-ACP-01` | Yes |
| VAT | UEI/ZAT | Tax data for e-invoice | `EXT-VAT-UEI-01`, `EXT-VAT-ZAT-01` | Optional |
| GED | HRS | Employee/dependent master | `EXT-GED-HRS-01` | Yes |
| GED | PYR | Work-eligibility/payroll block | `EXT-GED-PYR-01` | Optional |
| RIN | JUR | Jurisdiction path and pack context | `EXT-RIN-JUR-01` | Yes |
| RIN | RLN | Pack manifest and certification evidence | `EXT-RIN-RLN-01` | Optional |
| RIN | All consumers | Binding-set resolution | `EXT-RIN-MOD-01` | Yes for a regulatory mode |
| RIN | CSL | Script version resolution for a binding | `EXT-RIN-CSL-01` | Optional |
| RLN | RIN | Publish a pack manifest | `EXT-RLN-RIN-01` | Yes |
| RLN | JUR | Register a released pack | `EXT-RLN-JUR-01` | Yes |
| RLN | Module owners | Impact and test support | `EXT-RLN-MOD-01` | Optional |
| RLN | Legal counsel | Legal review request and evidence | `EXT-RLN-LEGAL-01` | Yes for statutory packs |
| RLN | Tenants | Activation notice and acknowledgement | `EXT-RLN-TENANT-01` | Yes for activation |
| QPR | PYR | Qatar payroll extract and statutory results | `EXT-QPR-PYR-01` | Yes |
| QPR | CSB | WPS payment/file execution | `EXT-QPR-CSB-01` | Optional |
| QPR | GRSIA/WPS | Contribution and WPS filing | `EXT-QPR-GRSIA-01`, `EXT-QPR-WPS-01` | Yes (external) |
| GDT | GNL | Trial balance and tax provision posting | `EXT-GDT-GNL-01`, `EXT-GDT-GNL-02` | Yes |
| GDT | ACP/ACR | WHT determination and certificates | `EXT-GDT-ACP-01` | Optional |
| GDT | Tax authority | Return, Zakat, WHT, DMTT filing | `EXT-GDT-AUTHORITY-01` | Yes (external) |
| GEC | ACP/ACR | Import invoice, domestic excise sale | `EXT-GEC-ACP-01` | Yes |
| GEC | VAT | Import-VAT base handoff | `EXT-GEC-VAT-01` | Optional |
| GEC | Customs/excise authority | Declaration and return submission | `EXT-GEC-AUTHORITY-01` | Yes (external) |
| TNA | HRS | Employee/leave view | `EXT-TNA-HRS-01` | Yes |
| TNA | PYR | Payroll time input | `EXT-TNA-PYR-01` | Optional |
| TNA | Device | Biometric punch and sync | `EXT-TNA-DEVICE-01` | Yes (external) |
| MDM | GNL | Legal-entity and company structure | `EXT-MDM-GNL-01` | Yes |
| MDM | ACP/ACR | Supplier/customer master snapshot | `EXT-MDM-ACP-01`, `EXT-MDM-ACR-01` | Yes |
| MDM | SAL/PUR/INV | Item, unit, category, price-list, supplier-item data | `EXT-MDM-SAL-01`, `EXT-MDM-PUR-01`, `EXT-MDM-INV-01` | Yes |
| SAL | MDM | Customer/item master | `EXT-SAL-MDM-01`, `EXT-SAL-MDM-02` | Yes |
| SAL | VAT | Sales-line tax determination | `EXT-SAL-VAT-01` | Yes |
| SAL | INV | Availability, reservation, delivery, return | `EXT-SAL-INV-01` to `EXT-SAL-INV-03` | Yes |
| SAL | ACR | Credit check, invoice, credit note | `EXT-SAL-ACR-01` to `EXT-SAL-ACR-03` | Yes |
| PUR | MDM | Supplier/item master | `EXT-PUR-MDM-01`, `EXT-PUR-MDM-02` | Yes |
| PUR | INV | Goods receipt/return | `EXT-PUR-INV-01` | Yes |
| PUR | ACP | Invoice-match handoff | `EXT-PUR-ACP-01` | Yes |
| PUR | GNL | Budget check/commit | `EXT-PUR-GNL-01` | Optional |
| INV | SAL/PUR | Sales fulfilment, purchase receipt | `EXT-INV-SAL-01`, `EXT-INV-PUR-01` | Yes |
| INV | GNL | Inventory valuation posting | `EXT-INV-GNL-01` | Yes |
| EXP | HRS | Employee/manager | `EXT-EXP-HRS-01` | Yes |
| EXP | ACP/GNL | Reimbursement/posting | `EXT-EXP-ACP-01`, `EXT-EXP-GNL-01` | Yes |
| EXP | PYR | Payroll deduction | `EXT-EXP-PYR-01` | Optional |
| CRM | MDM | Customer/contact golden record | `EXT-CRM-MDM-01`, `EXT-CRM-MDM-02` | Yes |
| CRM | SAL | Quotation request and outcome | `EXT-CRM-SAL-01` | Yes |
| CRM | ACR/HLP/DOC | Credit context, support history, documents | `EXT-CRM-ACR-01`, `EXT-CRM-HLP-01`, `EXT-CRM-DOC-01` | Optional |
| PRJ | HRS | Employee, role, capacity | `EXT-PRJ-HRS-01` | Yes |
| PRJ | GNL | Project cost and period status | `EXT-PRJ-GNL-01`, `EXT-PRJ-GNL-02` | Yes |
| PRJ | ACR | Invoice request | `EXT-PRJ-ACR-01` | Yes |
| PRJ | EXP/TNA/SAL | Expenses, time, billing milestone | `EXT-PRJ-EXP-01`, `EXT-PRJ-TNA-01`, `EXT-PRJ-SAL-01` | Optional |
| HLP | MDM | Customer/contact | `EXT-HLP-MDM-01` | Yes |
| HLP | ACR/CRM | Entitlement, interaction context | `EXT-HLP-ACR-01`, `EXT-HLP-CRM-01` | Optional |
| HLP | SAL/DOC | Return/repair/credit request, documents | `EXT-HLP-SAL-01`, `EXT-HLP-DOC-01` | Optional |
| SUB | ACR/VAT/GNL | Invoice, tax, revenue schedule | `EXT-SUB-ACR-01` to `EXT-SUB-ACR-03`, `EXT-SUB-VAT-01`, `EXT-SUB-GNL-01` | Yes |
| SUB | MDM | Customer/item master | `EXT-SUB-MDM-01` | Yes |
| SUB | SAL/DOC | Initial order, contract document | `EXT-SUB-SAL-01`, `EXT-SUB-DOC-01` | Optional |
| DOC | GNL/ACP/ACR | Journal, payables, receivables evidence | `EXT-DOC-GNL-01`, `EXT-DOC-ACP-01`, `EXT-DOC-ACR-01` | Yes |
| DOC | HRS/GED | Employee/legal entity, employee-document reference | `EXT-DOC-HRS-01`, `EXT-DOC-GED-01` | Optional |

### 8.2 Independence Analysis

| Module | Fully standalone capability | Stub kit | Production without peer |
|---|---|---|---|
| PSC | Script editor, validation, test harness, dry run | PYR engine stub, pay-element metadata, HRS employee fixture | No payroll execution |
| PPL | Registry, manifest validation, certification harness | PYR extension-point stub, vendor package fixture | No activation |
| UPR | UAE rule calculation and WPS file generation from imported data | PYR payroll extract, HRS employee view, CSB file stub | Manual filing/payment |
| UEI | PINT AE validation/generation and simulated ASP | ACR/ACP invoice extract, VAT view, ASP stub | Manual ASP upload; no live reporting |
| ZAT | UBL/QR/hash generation and simulated ZATCA | ACR/ACP invoice extract, VAT view, ZATCA stub | Phase 1 generation; no Phase 2 clearance |
| SRC | Saudi rule calculation and WPS file generation from imported data | PYR payroll extract, HRS employee view, CSB file stub | Manual filing/payment |
| VAT | Tax calculation and return preparation from imported transactions | ACR/ACP transaction extract, GNL balance view, portal stub | Manual filing |
| GED | Document register, expiry, renewal, reports | HRS employee/dependent fixture, PYR block stub | Advisory blocking; manual government submission |
| RIN | Variation model, binding resolution, profiles, layouts, manifests, conformance | Jurisdiction fixture, manual pack manifest, built-in formula library | Manual single-country resolution; no automatic pack intake |
| RLN | Pack catalog, change intake, impact, certification, release, monitoring, retirement | Jurisdiction fixture, manual manifest, legal review form, single-tenant notification log | Manual release and activation; no cross-tenant automation |
| QPR | Qatar rule calculation and filing from imported data | PYR extract, HRS view, CSB file stub | Manual filing/payment |
| GDT | Direct-tax computation, returns, and provisions from imported data | GNL trial-balance file, FAS tax schedule, manual WHT register | Manual posting/filing |
| GEC | Excise/customs calculation and declaration content from imported data | ACP import register, ACR sales register, manual rate pack | Manual declaration/payment |
| TNA | Device and attendance calculation from imported data | HRS employee file, manual punch register, payroll export | Manual capture and payroll handoff |
| MDM | Master-data register, duplicate queue, merge and approval | Manual party/item file, transaction-module extract | Manual stewardship |
| SAL | Quote-to-delivery from imported data | Customer/item fixture, inventory stub, ACR stub | Manual invoicing |
| PUR | Requisition-to-order from imported data | Supplier/item fixture, inventory stub, ACP stub | Manual invoice matching |
| INV | Stock ledger and valuation from imported data | Item/warehouse fixture, GNL stub | Manual posting handoff |
| EXP | Expense claim and reimbursement from imported data | Employee fixture, ACP/GNL stub | Manual reimbursement |
| CRM | Lead-to-quotation from imported data | Customer/contact fixture, SAL stub, ACR/HLP stub | Manual quotation |
| PRJ | Project-to-billing from imported data | Employee/capacity fixture, GNL/ACR stub, time/expense fixture | Manual invoicing |
| HLP | Ticket-to-resolution from imported data | Customer/entitlement fixture, SAL/DOC stub | Manual support |
| SUB | Subscription-to-invoice from imported data | Customer/item fixture, ACR/VAT/GNL stub | Manual invoicing |
| DOC | Document register and retention from imported data | Storage fixture, GNL/ACP/ACR stub, signature stub | Manual filing |

### 8.3 Framework and Factory Boundary

RI18n and RL10n are deliberately separate. **RI18n is the extensibility model**: it declares where
behavior varies, binds effective-dated content, validates layout and identifier rules, and certifies
that a pack fits a module version. **RL10n is the localization factory**: it owns the country-pack
catalog, the regulatory horizon, change intake and triage, impact assessment, authoring coordination,
legal and translation review, certification, release, deployment, monitoring, and retirement.

The jurisdiction registry (JUR) remains the sole owner of geography, assignments, the rule-pack
registry, and pack resolution. RI18n consumes a jurisdiction path and pack context; RL10n registers
released packs and versions. Neither RI18n nor RL10n calculates a statutory amount, files a return,
or posts a journal. Country modules (UPR, SRC, VAT, UEI, ZAT, GED) and the core modules remain the
owners of calculation, filing, and posting.

**Boundary tests:**

1. If the question is "where does this rule vary and which binding applies?", the owner is RI18n.
2. If the question is "how do we produce, review, certify, release, and maintain this country pack?",
   the owner is RL10n.
3. If the question is "which jurisdiction and pack apply to this entity?", the owner is JUR.
4. If the question is "what is the amount, filing, invoice, or document result?", the owner is the
   domain module, not RI18n or RL10n.

## 8A. Configuration Stack — Jurisdiction, Scripting, Depreciation

| Module | Owns | Calls | Posts to GNL? |
|---|---|---|---|
| JUR | Jurisdiction hierarchy/aliases, legal-entity/location assignments, rule-pack registry and resolution | Legal entity/location master, domain pack providers | No |
| CSL | Language semantics, script registry, jurisdiction-scoped versions, execution contract | JUR, consumer modules | No |
| DEP | Depreciation method definitions/versions, conventions, schedule/calculation | FAS, CSL, JUR, MCR | No; FAS posts |
| FAS | Asset register, depreciation run, disposal/impairment/revaluation, posting | DEP (optional), GNL | Yes |

**Resolution chain:** legal entity/location assignment → jurisdiction (most specific,
e.g. `UAE_AJM` → `AE` → `GCC` → global) → rule pack/domain/date → version/override → consumer.
**Scripting chain:** consumer declares inputs → CSL resolves jurisdiction/version → deterministic
execution → version recorded on result. **Depreciation chain:** FAS sends asset/period data → DEP
resolves method/jurisdiction → calculates schedule → FAS posts the run.

### 8A.1 Integration Edges

| From | To | Business content | Canonical family | Required? |
|---|---|---|---|---|
| JUR | Consumers | Resolve rule pack for jurisdiction/domain/date | `EXT-JUR-<MOD>-01` | Yes for regulatory modules |
| Pack providers | JUR | Publish/retire rule packs | `EXT-JUR-PROVIDER-01` | Optional |
| CSL | JUR | Resolve jurisdiction and version | `EXT-CSL-JUR-01` | Yes |
| CSL | Consumers | Execute script and return result/version | `EXT-CSL-<MOD>-01` | Per consumer |
| DEP | FAS | Calculate depreciation schedule/period | `EXT-DEP-FAS-01` | Yes |
| FAS | DEP | Asset/class/run data | `EXT-DEP-FAS-02` | Yes |
| DEP | CSL | Execute formula method | `EXT-DEP-CSL-01` | Required for formula methods |
| DEP | JUR | Resolve tax/jurisdiction method | `EXT-DEP-JUR-01` | Yes for tax methods |

### 8A.2 Independence

| Module | Standalone capability | Stub kit | Production without peer |
|---|---|---|---|
| JUR | Registry, hierarchy, assignments, resolution, reports | Legal-entity fixture, manual rule packs | Manual pack maintenance |
| CSL | Authoring, validation, test harness, registry | JUR local list, consumer fixture | No production execution |
| DEP | Method registry, calculator, schedules | FAS asset fixture, CSL built-ins, JUR local list | No FAS run |

## 8. Review Use

Reviewers use this map to check:

- Ownership boundaries are respected in each specification.
- Every integration edge appears in both endpoint specifications, with compatible contracts.
- No module assumes a peer's internal behavior beyond its published contract.
- Independence claims in each §7.7 match the analysis in §5.
- Cross-module invariants are restated where relevant.

Drift between this map and a module specification is resolved in favor of the module specification
for that module's behavior, and this map is updated to match.

## 9. Planned Verticals (Not Modules)

The 26 directories under `verticals/` are **planning placeholders**, not modules. They have no
`SPEC.md`, no registered module ID in the checker, no required/optional peers, no interfaces, no
events, and no ownership rows until they are specified.

| Tier | Planning IDs | Count | Focus |
|---|---|---:|---|
| 1 | PFM, LLD, WMS | 3 | Property/facilities, local logistics, warehousing/3PL |
| 2 | CON, MPS, FZE, OAM, EQR, DEA, ISF, GOV | 8 | Construction, manpower/visas, free zones, owners associations, equipment rental/dealership, Islamic finance, government contracting |
| 3 | RTL, HCR, EDU, EVT, FSV, CLD | 6 | Retail/F&B, healthcare, education, events/hospitality, facility services, cold chain |
| 4 | PKG, UTL, ESG, REB, HOL, COW, STA, DCS, TIC | 9 | Parking, utility sub-metering, ESG, brokerage, holiday homes, co-working, staff accommodation, document clearing, testing/inspection |

The canonical index is `verticals/README.md`; the broad sub-module scope is in
`_meta/gcc-vertical-outlines.md`. A vertical enters this map as a module only after it has a complete
`SPEC.md` and is registered in `_meta/tools/check_specs.py`.

## 10. Cross-Cutting Architecture Principles

Orthogonality and interface uniformity are defined in `_meta/architecture-principles.md`. In summary:

- **Orthogonality:** one owner per business fact, one writer per record, no duplicate calculation,
  no cyclic dependency, bounded change impact.
- **Uniformity:** every `EXT-*` uses the same request/response envelope, error taxonomy, idempotency,
  versioning, pagination/batch, date/money formats, and event envelope.
- **Enrichment register:** candidate changes to existing module specs, not new modules.

The current audit identifies **HRS/TNA time-and-attendance overlap** as the most material orthogonality
issue, and **interface envelope/error/idempotency variation** as the main uniformity gap.
