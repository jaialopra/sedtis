# Odoo and ERPNext Module Parity — Gap Analysis and Roadmap

**Version:** 1.3.0  
**Date:** 2026-12-11  
**Status:** Planning and specification-authoring input; based on public product documentation only  
**Scope:** Functional comparison of the 36-module GCC SME ERP core against the publicly documented
module inventories of Odoo 18 and ERPNext, and the specification wave created from the comparison  
**Companion:** `README.md`, `_meta/module-map.md`, `_meta/gcc-regulatory-gap-analysis.md`,
`_meta/ri18n-rl10n-design.md`

> **Method and copyright note.** This comparison uses public product documentation, public module
> catalogues, and public user manuals. It does **not** use source code, repositories, database
> schemas, or proprietary implementation details, and it does not reproduce documentation text at
> length. Feature names are used descriptively; the specifications are original business-domain
> requirements.

---

## 1. Executive Summary

Odoo and ERPNext are broad SME suites: finance, sales, purchasing, inventory, manufacturing,
projects, HRS, CRM, support, e-commerce, and a long tail of operational apps. The current corpus is
strong in **finance, GCC payroll/tax/e-invoicing, regulatory localization, and time and attendance**,
but it was missing the **operational core**: master data, sales/order management, procurement,
inventory/warehouse, and expenses.

Two waves have been specified. Wave 1b added the **operational core**; Wave 2 added the
**commercial and service layer**. With them, the corpus moves from 26 to **36 modules**.

| Module | ID | Directory | Wave | Status |
|---|---|---|---|---|
| Master Data Management | MDM | `MasterData` | 1b | Complete |
| Sales and Order Management | SAL | `SalesOrderManagement` | 1b | Complete |
| Procurement | PUR | `Procurement` | 1b | Complete |
| Inventory and Warehouse | INV | `InventoryWarehouse` | 1b | Complete |
| Expense Management | EXP | `ExpenseManagement` | 1b | Complete |
| Customer Relationship Management | CRM | `CRM` | 2 | Complete |
| Projects and Timesheets | PRJ | `Projects` | 2 | Complete |
| Helpdesk and Support | HLP | `Helpdesk` | 2 | Complete |
| Subscription and Recurring Billing | SUB | `SubscriptionBilling` | 2 | Complete |
| Document Management | DOC | `DocumentManagement` | 2 | Complete |

The next wave should add **Manufacturing/MRP, Quality, Maintenance, PLM, POS, e-commerce/website,
rental/fleet/field service, marketing automation, reporting/analytics, cross-module workflow/approvals,
and a general extension platform**. The existing-module spot-check in §5.1 narrows the enrichment
list: most headline Odoo/ERPNext features are already present in the finance, HRS, payroll, asset, and
cash specifications.

The pre-wave 26 modules already cover many features that Odoo and ERPNext also provide — accounting,
taxes, payroll, HRS, assets, documents, approvals within modules, and reporting within modules. The
gap is less about basic bookkeeping and more about **end-to-end operational flows** and **cross-module
platform services**.

---

## 2. Public Module Inventory

### 2.1 Odoo 18 (public apps/documentation)

Odoo's public app catalogue and documentation describe, at a high level:

- **Finance:** Accounting, Invoicing, Expenses, Spreadsheet, Documents, Sign, Payroll (localized),
  Studio.
- **Sales and marketing:** CRM, Sales, Point of Sale, Subscriptions, Rental, eCommerce, Website,
  Marketing Automation, Email/SMS/Social Marketing, Events, Surveys.
- **Operations:** Purchase, Inventory, Manufacturing, PLM, Quality, Maintenance, Repairs, Fleet,
  Field Service, Planning, Appointments, Project, Timesheets.
- **Services:** Helpdesk, Knowledge, Approvals, Automations, Discuss, Calendar, Contacts.
- **Platform:** Data Cleaning, Data Recycle, VoIP, IoT, Studio, multi-company, multi-currency,
  localization packs.

Odoo editions matter: some apps are Enterprise-only, and payroll is localization-dependent. The
comparison therefore treats Odoo as a **capability reference**, not a single fixed edition.

### 2.2 ERPNext (public docs, core + HRMS)

ERPNext's public documentation and module settings describe:

- **Finance:** Accounts, Assets, Taxes, multi-currency, budgeting, cost centers, bank reconciliation.
- **Commercial:** Selling, Buying, Stock, Manufacturing, Quality, Maintenance, Projects, Support,
  CRM.
- **People:** HRS, Payroll, Attendance, Leave, Expense Claims, Recruitment, Training, Performance,
  Shift Management.
- **Experience:** Website, eCommerce, Point of Sale, Subscriptions, Communication.
- **Platform:** Data import/export, bulk operations, personal data download/deletion, role-based
  permissions, workflows, notifications, reports, custom fields/doctypes, domains.

ERPNext's HRS/payroll capabilities are partly in the separate HRMS app; the comparison treats the
ERPNext ecosystem as the reference.

### 2.3 Our modules before this wave (26)

Finance: GNL, ACP, ACR, CSB, FAS, MCR, PDC.  
Tax: VAT, GDT, GEC.  
Payroll/HRS: HRS, PYR, TNA, GED, UPR, SRC, QPR.  
E-invoicing: UEI, ZAT.  
Platform: JUR, CSL, RIN, RLN, DEP, PSC, PPL.

The regulatory depth (GCC VAT, ZATCA, PINT AE, GOSI/GPSSA/GRSIA/SPF, WPS, EOSB, Qatarisation,
Nitaqat, Emiratisation, direct tax, excise, customs) is a differentiator. Odoo/ERPNext provide
generic tax and HRS frameworks plus localizations; they do not provide the same GCC-specific
regulatory depth out of the box.

---

## 3. Parity Matrix

Legend: **Y** = specified in the corpus; **N** = not specified; **P** = partial or handled inside
another module.

| Capability area | Odoo | ERPNext | Our corpus before this wave | Action |
|---|---|---|---|---|
| General ledger, journals, close | Y | Y | **Y** GNL | Keep; add cross-module analytics/reporting |
| ACP / ACR / payments / receipts | Y | Y | **Y** ACP, ACR, CSB | Keep; add recurring invoices, payment requests, portals (candidate) |
| Fixed assets | Y | Y | **Y** FAS | Keep; add asset maintenance/transfer if needed |
| Multi-currency | Y | Y | **Y** MCR | Keep |
| Tax determination/returns | Y | Y | **Y** VAT, GDT | Keep; GCC depth is stronger |
| E-invoicing | P/localizations | P/localizations | **Y** UEI, ZAT | Keep; GCC depth is stronger |
| Payroll | P/localizations | Y (HRMS) | **Y** PYR, UPR, SRC, QPR | Keep |
| HRS / leave / attendance | Y | Y | **Y** HRS, TNA, GED | Keep; add recruitment/onboarding/appraisal depth |
| Master data | Y | Y | **N** | **Add MDM** |
| Sales / quotations / orders | Y | Y | **N** | **Add SAL** |
| Purchase / RFQ / POs | Y | Y | **N** | **Add PUR** |
| Inventory / warehouse | Y | Y | **N** | **Add INV** |
| Expenses | Y | Y | **N** | **Add EXP** |
| CRM / leads / pipeline | Y | Y | **N** | Next wave |
| Projects / timesheets / job costing | Y | Y | **N** | Next wave |
| Manufacturing / MRP / BOM | Y | Y | **N** | Next wave |
| PLM | Y | P | **N** | Next wave / product-dependent |
| Quality management | Y | Y | **N** | Next wave |
| Maintenance / CMMS | Y | Y | **N** | Next wave |
| Helpdesk / support | Y | Y | **N** | Next wave |
| Subscription / recurring billing | Y | Y | **N** | Next wave |
| POS | Y | Y | **N** | Next wave / retail |
| eCommerce / website | Y | Y | **N** | Next wave / retail |
| Rental | Y | P | **N** | Vertical / equipment |
| Fleet | Y | P | **N** | Vertical / logistics |
| Field service / planning / appointments | Y | P | **N** | Vertical / service |
| Events / surveys / marketing automation | Y | P | **N** | Marketing / experience |
| Document management / sign / knowledge | Y | P | **P** GED (employee documents only) | Next wave |
| Workflow / approvals / automations | Y | Y | **P** module-level approvals | Next wave platform |
| Reporting / analytics / dashboards | Y | Y | **P** module-level reports | Next wave platform |
| Data import/export/cleaning | Y | Y | **P** import/export in modules | Next wave platform |
| Extension/plugin platform | Y (Studio) | Y (custom apps/doctypes) | **P** CSL, PPL, RIN, RLN | Next wave **EXP/EXT** |
| Multi-company / consolidation | Y | Y | **P** GNL | Verify and extend |
| Budgeting / forecasting | Y | Y | **P** GNL budgets | Verify and extend |
| Bank feeds / reconciliation models | Y | Y | **P** CSB | Verify and extend |

---

## 4. New Specifications in This Wave

### 4.1 Master Data Management (MDM)

Owns the golden record for customers, suppliers, contacts, addresses, items/services, UoM, item
categories, customer/supplier groups, price-list headers, tax-registration references, and
bank-account references. It provides duplicate detection, merge/survivorship, approval, effective
dating, deactivation, multi-company sharing, data-quality scoring, import validation, audit, and
retention.

It does not own pricing calculation, stock valuation, credit limits, payroll, or journals.

### 4.2 Sales and Order Management (SAL)

Owns quotations, sales orders, price lists, discounts, availability requests, reservations,
delivery/fulfillment, partial delivery, backorders, sales returns, customer PO references, sales
agreements, approvals, and order change history. It hands off to INV for stock, ACR for invoices and
credit checks, VAT for tax, and GNL for posting.

It does not own stock, invoices, tax rates, or journals.

### 4.3 Procurement (PUR)

Owns purchase requisitions, approvals, RFQs, supplier quotations, comparative analysis, purchase
orders, blanket agreements, delivery schedules, change orders, cancellations, purchase returns,
supplier scorecards, and budget commitment checks. It hands off to INV for receipts, ACP for invoice
matching, GEC for import/customs evidence, and GNL for posting.

It does not own stock, supplier invoices, tax rates, or journals.

### 4.4 Inventory and Warehouse (INV)

Owns items in stock, warehouses, locations, stock moves, receipts, issues, transfers, adjustments,
counts, lots/serials, expiry, reservations, availability/ATP, reorder rules, valuation, stock ledger,
barcode capture, consignment/drop-ship/cross-dock, and stock reporting. It consumes landed cost from
GEC and hands off cost/posting to ACP/ACR/GNL.

It does not own sales orders, purchase orders, invoices, or tax.

### 4.5 Expense Management (EXP)

Owns expense claims, lines, categories, receipts, policy limits, mileage/per-diem, currency, tax
recovery, project/cost allocation, approval, advances, reimbursement, corporate-card import,
duplicate receipt detection, audit, and retention. It hands off to ACP for reimbursement/payment and
GNL for posting.

It does not own payroll gross-to-net, supplier invoices, or journals.

---

## 5. Existing-Module Gap Register

The following are **candidate additions** identified from public Odoo/ERPNext capabilities. Each
should be verified against the existing specification before authoring; some may already be present
under another name.

| Module | Candidate missing or partial capability | Priority |
|---|---|---|
| GNL | Analytic accounting/dimensions by cost center, project, department; budget variance; consolidation and elimination; recurring journals and allocations (verify) | P1 |
| ACP | Recurring bills, payment requests, supplier portal, batch payment approvals, vendor prepayment application, 1099-equivalent reporting (verify GCC applicability) | P1 |
| ACR | Recurring invoices, subscription handoff, customer portal/payment links, dunning automation, credit-note workflow, revenue recognition (verify) | P1 |
| CSB | Bank feed import, reconciliation rules/models, payment gateway integration, cash-flow forecasting (verify existing depth) | P1 |
| FAS | Asset transfer, split/merge, asset maintenance link, tax-book reconciliation, physical count (verify) | P2 |
| HRS | Recruitment/onboarding/offboarding, appraisals, training, shift planning, leave policy depth (verify) | P1 |
| PYR | Salary structures, payslip templates, loans/advances, gratuity, payroll cost allocation, bank payment formats (verify) | P1 |
| VAT | Tax engine integration, deferred VAT, partial exemption, VAT group, e-invoicing handoff (verify) | P2 |
| GDT | Tax provision/ETR, deferred tax, TP documentation, DMTT, WHT certificates (verify) | P2 |
| GEC | Excise/customs declarations, digital stamps, landed cost, drawback (verify) | P2 |
| TNA | Biometric device integration, shifts, overtime, payroll input (verify) | P2 |
| GED | General document management is not covered; GED is employee-only | P2 |
| JUR/CSL/RIN/RLN | Cross-module extension platform for non-payroll plugins; current PPL is payroll-specific | P1 |
| All | Cross-module reporting/analytics, workflow/approvals, data import/cleaning, notifications | P1 |
| All | Customer/supplier portal, e-commerce, POS, website | P2/P3 |

**Rule for fill-in:** add the capability to the module that owns the business decision, not to the
module that displays it. For example, analytic dimensions belong to GNL and are consumed by ACP/ACR/FAS;
recurring invoices belong to ACR; recurring bills belong to ACP; project costing belongs to a future
Projects module, not to GNL.

### 5.1 Spot-Check Results

The candidate list in §5 was checked against the actual FR indexes of the existing specifications.
Most headline capabilities are already present; the genuine additions are narrower than the raw
Odoo/ERPNext feature list suggests.

| Module | Already specified | Genuine candidate addition |
|---|---|---|
| GNL | Dimensions and dimension requirements (FR-008/009), budgets and commitments (FR-049/050), recurring journals (FR-023–025), intercompany elimination (FR-033–035), accrual/deferral schedules (FR-030–032) | Group consolidation across legal entities and ownership structures; XBRL/statutory report packaging |
| ACP | Payment proposals and approvals (FR-021–025), advances (FR-038/039), GR/IR (FR-040/041), supplier statements (FR-042), withholding (FR-035/036), bank-detail control (FR-052) | Recurring supplier bills; supplier self-service portal; employee-initiated payment requests |
| ACR | Recurring invoices (FR-003), milestone/installment billing (FR-004), deferred revenue (FR-008/009), credit insurance (FR-018), dunning and collections (verify) | Customer self-service portal and payment links; subscription lifecycle (separate SUB module) |
| CSB | Reconciliation and sign-off (FR-034–037), cash forecast and scenarios (FR-043–046), petty cash (FR-047–050), suspense (FR-054/055) | Direct bank-feed connectors and payment-gateway adapters (integration, not core business logic) |
| FAS | Split/merge/transfer (FR-019/020/032–034), revaluation/impairment (FR-035–040), disposal (FR-041–045), count (FR-047/048), tax books (FR-049–051) | Maintenance/CMMS linkage (depends on a future MNT module); insurance-claim workflow |
| HRS | Recruitment/offers (FR-043–045), performance (FR-038–040), training (FR-041/042), offboarding (FR-049–051), leave/time (FR-026–037), benefits (FR-022–025) | Onboarding checklist and equipment provisioning; succession/skills inventory; onboarding portal |
| PYR | Loans/advances (FR-034), garnishments (FR-035), payslips (FR-047), bank files (FR-043), cost allocation (FR-050), multi-country (FR-053) | Salary-structure design is configuration, not a missing FR; payslip template library is a product asset |
| VAT / GDT / GEC | GCC determination, returns, direct tax, excise/customs, e-invoicing handoffs | Tax-engine/ASP connector certification; VAT-group and deferred-tax edge cases (verify) |
| TNA | Devices, enrollment, punches, rosters, overtime, timesheets, payroll input, retention | Vendor-specific biometric device adapters (integration layer) |

**Conclusion:** the existing modules are feature-rich. The main gap is **module coverage**, not
bookkeeping depth. The highest-value enrichment items are group consolidation (GNL), recurring
supplier bills and supplier portal (ACP), customer portal/payment links (ACR), and onboarding/
succession (HRS). These should be added module by module, with new FRs and checker validation, rather
than by speculative rewrites.

---

## 6. Roadmap

### Wave 2 — Commercial and service depth (complete)

1. **CRM (CRM):** leads, opportunities, pipeline, activities, campaigns, conversion to SAL.
2. **Projects and Timesheets (PRJ):** projects, tasks, milestones, timesheets, budget vs actual,
   billing, job costing.
3. **Helpdesk/Support (HLP):** tickets, SLAs, knowledge, customer portal.
4. **Subscription/Recurring Billing (SUB):** plans, recurring invoices, usage, renewals, revenue
   recognition.
5. **Document Management (DOC):** general documents, versions, retention, e-signature evidence.

All five are specified and pass the structural checker.

### Wave 3 — Product and asset operations

6. **Manufacturing/MRP (MFG):** BOM, routing, work orders, job cards, MRP, costing, subcontracting.
7. **Quality Management (QMS):** inspection plans, non-conformance, CAPA, audits.
8. **Maintenance/CMMS (MNT):** assets, preventive maintenance, work orders, spare parts.
9. **PLM (PLM):** product lifecycle, revisions, engineering changes.

### Wave 4 — Experience and verticals

10. **POS (POS):** retail checkout, cash sessions, returns, offline.
11. **eCommerce/Website (ECM/WEB):** catalogue, cart, checkout, payments.
12. **Rental/Fleet/Field Service:** equipment and service verticals.
13. **Dealership vertical:** vehicle/equipment master, sales/F&I, parts, workshop, warranty,
    rental/leasing, commissions.
14. **Marketing automation/events/surveys:** campaign and event management.

### Platform wave (parallel)

15. **Extension Platform (EXT):** general plugin registry, compatibility, sandbox, certification,
    activation, rollback; PPL remains the payroll certification profile.
16. **Workflow and Approvals (WFL):** cross-module approval routing, delegation, escalation.
17. **Reporting and Analytics (RPT):** cross-module semantic layer, dashboards, statutory reporting.
18. **Data Management:** import/export, deduplication, bulk update, data cleaning, retention.

---

## 7. Existing-Module Enrichment Plan

For each existing module, the enrichment cycle is:

1. Read the current `SPEC.md` and its open questions.
2. Compare the candidate gap list in §5 with the actual requirements.
3. Add only genuinely missing capabilities, with new FRs, rules, interfaces, events, and Appendix A
   entries.
4. Bump the module `spec_version` minor (2.1.0) or major (3.0.0) if an interface changes.
5. Run `python3 _meta/tools/check_specs.py`.
6. Update `README.md`, `_meta/module-map.md`, `_meta/shared-dictionary.md`, and the consistency
   reports.

This avoids a speculative rewrite of the existing specifications and keeps each change reviewable.

---

## 8. What Remains Outside the Current Scope

- Manufacturing/MRP, PLM, Quality, Maintenance/CMMS.
- POS, e-commerce/website, rental/fleet/field service, marketing automation, events, surveys.
- Cross-module workflow/approvals and reporting/analytics as separate modules.
- A general extension platform for non-payroll plugins.
- Dealership and other vertical packs.
- Detailed per-module enrichment of the existing specifications; §5 is the register for that work.

These are sequenced, not forgotten. The GCC-specific verticals (property/facilities, local logistics,
warehousing/3PL, construction, manpower/visas, free zones, owners associations, equipment rental/
dealership, Islamic finance, government contracting, and adjacent domains) are outlined in
`_meta/gcc-vertical-outlines.md`; their directories under `verticals/` are planning placeholders with
no `SPEC.md` and are not counted in the 36-module corpus. The current focus is the core, not the
verticals.

---

## 9. Sources

Public product documentation and catalogues were consulted on 2026-12-09. No source code was used.

| ID | Source | Publisher | URL | Use |
|---|---|---|---|---|
| S1 | Odoo 18 user documentation | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications.html | Application inventory and functional scope |
| S2 | Odoo apps catalogue | Odoo S.A. | https://apps.odoo.com/apps/modules/18.0/ | Public app names and categories |
| S3 | Odoo accounting documentation | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/finance/accounting.html | Accounting, tax, reporting concepts |
| S4 | Odoo inventory documentation | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory.html | Stock, warehouse, valuation concepts |
| S5 | Odoo manufacturing documentation | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/manufacturing.html | BOM, work order, MRP concepts |
| S6 | ERPNext documentation | Frappe Technologies | https://docs.frappe.io/erpnext | Module inventory and functional scope |
| S7 | ERPNext user manual | Frappe Technologies | https://docs.erpnext.com/ | User-facing module concepts |
| S8 | ERPNext selling and buying | Frappe Technologies | https://docs.frappe.io/erpnext/selling and https://docs.frappe.io/erpnext/buying | Quotation, order, purchase, RFQ concepts |
| S9 | ERPNext stock | Frappe Technologies | https://docs.frappe.io/erpnext/stock | Warehouse, stock entry, valuation concepts |
| S10 | ERPNext projects | Frappe Technologies | https://docs.frappe.io/erpnext/projects | Project and timesheet concepts |
| S11 | ERPNext quality | Frappe Technologies | https://docs.frappe.io/erpnext/quality-management | Inspection and quality concepts |
| S12 | ERPNext support | Frappe Technologies | https://docs.frappe.io/erpnext/support | Helpdesk and support concepts |

---

## 10. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-09 | ERP Functional Specs project | Initial Odoo/ERPNext parity analysis, five new operational-core specs, existing-module gap register, and roadmap. |
| 1.1.0 | 2026-12-09 | ERP Functional Specs project | Integrated the five new specs (31 modules); added the existing-module spot-check and narrowed the enrichment list. |
| 1.2.0 | 2026-12-09 | ERP Functional Specs project | Completed Wave 2 (CRM, PRJ, HLP, SUB, DOC); the corpus is now 36 modules. |
| 1.3.0 | 2026-12-11 | ERP Functional Specs project | Added the GCC vertical outline reference and recorded the core-first focus. |
