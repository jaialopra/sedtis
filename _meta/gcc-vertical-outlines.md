# GCC Vertical Outlines — Broad Functional Scope

**Version:** 1.1.0  
**Date:** 2026-12-11  
**Status:** Planning outline; not a functional specification, not a commitment  
**Scope:** Broad vertical scope for GCC markets, limited to major sub-modules and boundaries  
**Explicitly excluded from this document:** detailed requirements, data structures, algorithms,
program design, table/API/screen design, implementation choices

> These are **outlines**, not specs. Each sub-module is one line of scope. A full `SPEC.md` would
> follow the same standard as the 36 existing modules, with FRs, rules, interfaces, controls, and
> evidence. The module IDs below are **planning codes** and are not yet registered.

### 1.1 Directories created

Planning directories now exist under `verticals/<Domain>/README.md` for all 26 domains. Each contains
scope, major sub-modules, and a “not specified” status. The canonical index is
`verticals/README.md`.

| Tier | Planning IDs | Count |
|---|---|---:|
| 1 | PFM, LLD, WMS | 3 |
| 2 | CON, MPS, FZE, OAM, EQR, DEA, ISF, GOV | 8 |
| 3 | RTL, HCR, EDU, EVT, FSV, CLD | 6 |
| 4 | PKG, UTL, ESG, REB, HOL, COW, STA, DCS, TIC | 9 |

**Current focus:** the 36 core modules, not the verticals. The vertical directories are placeholders
for later sessions; they have no `SPEC.md` and are not counted in the corpus.

---

## 1. Why These Verticals

The core ERP covers finance, tax, payroll, HR, time, master data, sales, procurement, inventory,
expenses, CRM, projects, helpdesk, subscriptions, and documents. The GCC market also needs
**asset-heavy, service-heavy, and locally regulated** verticals that general ERPs handle poorly:

- Buildings managed under maintenance contracts, with service charges and owner reporting.
- Local distribution and last-mile logistics with customs coordination.
- Multi-client warehousing and 3PL billing.
- Construction progress billing, retention, and subcontractor control.
- Manpower supply, visas, WPS, and deployed workforce.
- Free-zone licensing, leases, utilities, and customs.
- Owners-association/community management.
- Equipment rental and dealership.
- Islamic finance.
- Government tenders, bonds, and milestones.

These are **GCC-specific operating models**, not just translations of Western ERP modules.

---

## 2. Tier 1 — The Requested Verticals

### 2.1 Property and Facilities Management (planning ID: PFM)

**Purpose:** Manage several buildings under maintenance contracts, and lease properties where the
company acts for its own owner entity. Supports third-party owners and owner-company assets.

| Sub-module | Scope |
|---|---|
| **Property and Asset Registry** | Buildings, units, common areas, MEP assets, warranties, documents, ownership/manager roles. |
| **Owner and Mandate Management** | Owner entity, management mandate, owner funds, approvals, reporting obligations. |
| **Lease and Tenant Management** | Tenants, leases, rent, escalations, deposits, renewals, handover, fit-out, vacate. |
| **Owner-Company Leasing** | Internal/intercompany leases where the owner and manager are in the same group; rent, service charges, consolidation. |
| **Facilities Maintenance Contracts** | Contract scope, SLA, KPIs, PPM, reactive maintenance, subcontractor obligations. |
| **Work Orders and Field Service** | Requests, dispatch, technicians, checklists, parts, timesheets, completion evidence. |
| **Planned and Statutory Maintenance** | PPM schedules, asset criticality, inspections, statutory tests, certificates. |
| **Service Charges and CAM** | Budgets, allocations, recoveries, reconciliations, owner/tenant statements. |
| **Metering and Utilities** | Sub-metering, readings, recharge, utility bills, cooling/district cooling charges. |
| **Billing and Collections** | Rent, service charges, utilities, penalties, deposits, refunds, dunning. |
| **Vendor and Contractor Management** | Prequalification, contracts, performance, payments, compliance documents. |
| **Compliance, HSE, and Permits** | Fire, lifts, water, HVAC, waste, municipality/civil-defence permits, incidents. |
| **Space and Occupancy** | Occupancy, move management, floor/space allocation, vacancy. |
| **Owner Reporting and Budgeting** | Building P&L, budgets, capex, forecasts, owner packs. |
| **Tenant and Owner Portal** | Requests, statements, documents, payments, approvals. |
| **Integrations** | GNL, ACP, ACR, CSB, FAS, INV, HRS, PYR, TNA, CRM, PRJ, DOC, VAT, UEI, ZAT. |

**Key boundary:** PFM owns the building, lease, maintenance, and service-charge lifecycle; GNL/ACP/
ACR/FAS post. If the owner is the company’s own entity, intercompany rent and service charges must be
explicit, not hidden.

---

### 2.2 Local Logistics and Distribution (planning ID: LLD)

**Purpose:** Local road transport, distribution, last-mile, and customs coordination — not
international freight forwarding, shipping, or air cargo.

| Sub-module | Scope |
|---|---|
| **Transport Order Management** | Orders, jobs, consignments, multi-drop, time windows, scheduling. |
| **Dispatch and Route Planning** | Zones, routes, driver/vehicle assignment, ETA, re-planning. |
| **Fleet Management** | Vehicles, trailers, registration, insurance, permits, maintenance, fuel, telematics. |
| **Driver Management** | Licences, medicals, training, hours, behaviour, compliance. |
| **Proof of Delivery** | Signature, photo, OTP, COD collection, delivery exceptions. |
| **Track and Trace** | Status, milestones, exceptions, customer notifications, control tower. |
| **Customs and Clearance Interface** | Declaration data, broker coordination, HS codes, duty/tax, document status (with GEC). |
| **Cross-Dock and Hub Operations** | Inbound/outbound staging, sortation, consolidation, line-haul. |
| **Returns and Reverse Logistics** | Collection, inspection, return to stock/client, credit evidence. |
| **Freight Billing and Costing** | Tariffs, accessorials, fuel surcharge, COD reconciliation, subcontractor settlement. |
| **Subcontractor and 3PL Management** | Capacity, rates, performance, compliance, settlement. |
| **Compliance and Safety** | Transport permits, load security, driver hours, incidents, insurance. |
| **Customer Portal** | Booking, tracking, POD, statements, claims. |
| **Integrations** | SAL, PUR, INV, ACP, ACR, GNL, FAS, GEC, UEI, ZAT, TNA, HRS, CRM. |

**Key boundary:** LLD owns the transport job and delivery evidence; INV owns stock; GEC owns customs
declarations; ACP/ACR/GNL post. If the company also warehouses, LLD and WMS share the client,
dock schedule, and cross-dock flow.

---

### 2.3 Warehousing and 3PL (planning ID: WMS)

**Purpose:** Manage warehouses for clients, including multi-client, multi-site, value-added services,
and 3PL billing; integrate with LLD when both are offered.

| Sub-module | Scope |
|---|---|
| **Client and Contract Management** | 3PL clients, contracts, rate cards, SLAs, onboarding. |
| **Warehouse and Location Management** | Sites, zones, racks, bins, capacity, constraints. |
| **Inbound Receiving** | ASN, receiving, quality check, putaway. |
| **Inventory Management** | Client-owned stock, lots/serials, expiry, batch, cold chain, ownership. |
| **Outbound and Fulfilment** | Wave/order picking, packing, staging, dispatch. |
| **Value-Added Services** | Kitting, labelling, repacking, quality inspection, customization. |
| **Returns and Reverse Logistics** | Receiving returns, inspection, restock, quarantine, disposal. |
| **Cycle Counts and Accuracy** | Count plans, variance approval, reconciliation. |
| **Billing and Costing** | Storage, handling, VAS, minimum charges, surcharges, client invoicing. |
| **Labour and Equipment** | Rosters, productivity, forklifts, scanners, safety. |
| **Safety, Security, and Compliance** | HSE, fire, access, CCTV, bonded/free-zone rules. |
| **Client Portal and Visibility** | Stock, orders, KPIs, documents, billing. |
| **Integrations** | INV, MDM, SAL, PUR, ACP, ACR, GNL, GEC, UEI, ZAT, LLD. |

**Key boundary:** WMS owns warehouse execution and 3PL billing inputs; INV owns the stock ledger and
valuation; ACP/ACR/GNL post. Bonded/free-zone and cold-chain rules are configuration, not forks.

---

## 3. Tier 2 — GCC-Specific and Underserved

### 3.1 Contracting and Construction (planning ID: CON)

| Sub-module | Scope |
|---|---|
| Tender and Bid Management | Tenders, BOQ, bid pricing, bonds, clarifications. |
| Project and WBS | Projects, phases, work packages, milestones. |
| Subcontractor Management | Prequalification, subcontracts, progress, retention. |
| Progress Billing and Valuation | Interim payments, measured works, variations, retention, advance recovery. |
| Variations and Claims | Change orders, claims, extensions of time, evidence. |
| Materials and Plant | Site materials, equipment, rentals, consumption. |
| HSE and Quality | Inspections, NCRs, permits to work, incidents. |
| Handover and Defects | Snag lists, handover, warranty, defects liability. |
| Project Costing | Budget, commitments, actuals, forecast, margin. |
| Integrations | PRJ, SAL, PUR, INV, ACP, ACR, GNL, FAS, HRS, PYR, TNA, DOC, VAT. |

### 3.2 Manpower, Staffing, and Visa Services (planning ID: MPS)

| Sub-module | Scope |
|---|---|
| Client Contracts and Rates | Supply contracts, headcount, rates, markup, SLAs. |
| Recruitment and Deployment | Requisition, sourcing, selection, offer, deployment. |
| Visas and Permits | Entry permits, residence, labour cards, renewals, cancellations. |
| Workforce Administration | Contracts, accommodation, transport, medical, insurance. |
| WPS and Payroll Input | Wage protection, timesheets, overtime, allowances, deductions. |
| Client Billing | Headcount, hours, overtime, allowances, recharge. |
| Compliance | Emiratisation/Saudization/Qatarisation, quotas, labour law evidence. |
| Integrations | HRS, PYR, UPR, SRC, QPR, GED, TNA, ACP, ACR, GNL, DOC. |

### 3.3 Free Zone / Economic Zone Operator (planning ID: FZE)

| Sub-module | Scope |
|---|---|
| Licensing and Registration | Company licences, activities, renewals, permits. |
| Land and Lease Management | Plots, units, leases, rent, escalations, handover. |
| Utilities and Metering | Power, water, cooling, sub-metering, recharge. |
| Access and Security | Permits, gates, visitors, vehicle access. |
| Customs and Bonded Movement | Free-zone customs status, transfers, declarations (with GEC). |
| Service Charges | Zone/common-area costs, allocations, recovery. |
| Investor Portal | Applications, documents, payments, service requests. |
| Integrations | PFM, GNL, ACP, ACR, FAS, INV, GEC, VAT, UEI, ZAT, DOC, CRM. |

### 3.4 Owners Association and Community Management (planning ID: OAM)

| Sub-module | Scope |
|---|---|
| Association Registry | Owners, units, shares, proxies, committees. |
| Budgets and Reserves | Operating budget, reserve fund, special assessments. |
| Service Charges | Allocation, billing, collection, arrears, audits. |
| Meetings and Voting | General assemblies, resolutions, quorum, proxies. |
| Contracts and Vendors | Common-area contracts, performance, payments. |
| Maintenance and Compliance | Common assets, PPM, insurance, safety. |
| Owner Statements and Portal | Statements, documents, requests, payments. |
| Integrations | PFM, GNL, ACP, ACR, CSB, DOC, CRM, VAT. |

### 3.5 Equipment Rental (EQR) and Equipment Dealership (DEA)

Two related planning IDs share this section; the directories are `verticals/EquipmentRental/` and
`verticals/EquipmentDealership/`.

| Sub-module | Scope |
|---|---|
| Equipment Master | Machines, attachments, serials, meters, condition, documents. |
| Rental Contracts | Availability, rates, deposits, extensions, returns, damage. |
| Scheduling and Utilization | Reservations, utilization, dispatch, transport. |
| Maintenance and Inspections | PPM, breakdowns, certifications, safety. |
| Billing and Invoicing | Rental, overtime, damage, transport, fuel, VAT. |
| Dealership Sales | Vehicle/equipment sales, trade-in, F&I, registration, delivery. |
| Parts and Service | Parts catalog, workshop/job cards, warranty. |
| Integrations | FAS, INV, SAL, ACR, ACP, GNL, VAT, GEC, DOC, CRM. |

### 3.6 Islamic Finance (planning ID: ISF)

| Sub-module | Scope |
|---|---|
| Contract Types | Murabaha, Ijara, Sukuk, Musharaka, Mudaraba, Salam, Istisna. |
| Profit and Risk Sharing | Profit allocation, loss sharing, benchmarks, penalties. |
| Asset and Lease Accounting | Ijara assets, rental, transfer of ownership. |
| Sharia Governance | Approvals, fatwa/committee evidence, product parameters. |
| Customer and Contract Lifecycle | Origination, disbursement, repayment, settlement. |
| Reporting | Sharia, regulatory, zakat/tax inputs. |
| Integrations | ACR, ACP, GNL, FAS, GDT, VAT, DOC, CRM. |

### 3.7 Government Contracting and Tenders (planning ID: GOV)

| Sub-module | Scope |
|---|---|
| Tender Pipeline | Opportunities, qualifications, bid/no-bid. |
| Bid Management | BOQ, pricing, technical proposal, clarifications. |
| Bonds and Guarantees | Bid, performance, advance payment, retention. |
| Contract Management | Awards, milestones, variations, claims. |
| Progress Billing | Milestones, measurements, certifications, retention. |
| Compliance | Local content, Emiratisation/Saudization, subcontracting rules. |
| Integrations | CON, PRJ, SAL, ACP, ACR, GNL, DOC, VAT. |

---

## 4. Tier 3 — Regulated or Experience Verticals

### 4.1 Retail and F&B Chain (planning ID: RTL)

| Sub-module | Scope |
|---|---|
| Store and POS | Stores, terminals, sessions, returns, offline. |
| Assortment and Replenishment | Ranging, replenishment, transfers, waste. |
| Recipes and Modifiers | Menu/BOM, modifiers, costing, allergens. |
| Franchise and Royalty | Franchise contracts, royalties, brand standards. |
| Loyalty and Promotions | Loyalty, coupons, campaigns. |
| E-commerce Integration | Catalogue, orders, returns, fulfilment. |
| Food Safety and Expiry | HACCP, expiry, temperature, waste. |
| Integrations | INV, SAL, ACR, ACP, GNL, VAT, UEI, ZAT, CRM, DOC. |

### 4.2 Healthcare (planning ID: HCR)

| Sub-module | Scope |
|---|---|
| Patient and Appointment | Registration, scheduling, encounters. |
| Clinical Records | Notes, orders, results, consent. |
| Insurance and Claims | Eligibility, pre-authorization, claims, rejections. |
| Billing and Collections | Services, packages, co-pay, statements. |
| Pharmacy and Inventory | Dispensing, batches, expiry, controlled items. |
| Regulatory and Accreditation | Licensing, audits, quality, incidents. |
| Integrations | HRS, ACR, ACP, INV, GNL, VAT, DOC, CRM. |

### 4.3 Education (planning ID: EDU)

| Sub-module | Scope |
|---|---|
| Admissions and Enrolment | Applications, assessments, offers, enrolment. |
| Fees and Scholarships | Fee schedules, discounts, scholarships, refunds. |
| Attendance and Transport | Attendance, buses, routes, guardians. |
| Curriculum and Assessment | Courses, grades, report cards. |
| Parent and Student Portal | Fees, documents, communication. |
| Regulatory | Ministry/authority licensing, inspections, reporting. |
| Integrations | HRS, ACR, ACP, GNL, INV, DOC, CRM, TNA. |

### 4.4 Events and Hospitality (planning ID: EVT)

| Sub-module | Scope |
|---|---|
| Venue and Space | Venues, halls, availability, layouts. |
| Event Booking | Enquiries, quotes, contracts, deposits, changes. |
| Catering and AV | Menus, AV, staffing, suppliers. |
| Ticketing and Access | Tickets, badges, access control. |
| Billing and Settlement | Packages, extras, commissions, invoices. |
| Integrations | CRM, SAL, ACR, ACP, INV, GNL, VAT, DOC, HRS, PYR. |

### 4.5 Facility Services (planning ID: FSV)

| Sub-module | Scope |
|---|---|
| Cleaning | Schedules, inspections, supplies, SLAs. |
| Security | Guards, patrols, incidents, rosters. |
| Landscaping | Schedules, crews, irrigation, waste. |
| Pest Control | Treatments, schedules, certificates. |
| Waste Management | Collection, segregation, recycling, manifests. |
| Job Costing and Billing | Labour, materials, equipment, recharge. |
| Integrations | PFM, HRS, PYR, TNA, INV, ACP, ACR, GNL, DOC. |

### 4.6 Cold Chain and Food Distribution (planning ID: CLD)

| Sub-module | Scope |
|---|---|
| Temperature-Controlled Storage | Zones, setpoints, monitoring, alarms. |
| Batch and Expiry | FEFO, shelf life, recalls. |
| Halal and Food Safety | Halal certificates, HACCP, inspections. |
| Distribution | Routes, temperature evidence, delivery. |
| Billing | Storage, handling, transport, surcharges. |
| Integrations | WMS, LLD, INV, ACP, ACR, GNL, VAT, DOC, GEC. |

---

## 5. Tier 4 — Adjacent Opportunities

| Area | Planning ID | Why it matters |
|---|---|---|
| Parking Management | PKG | Mall/community/paid parking, permits, sessions, enforcement, revenue. |
| Utility Sub-metering / ESI | UTL | Landlord/tenant recharge, district cooling, metering, billing. |
| ESG and Energy | ESG | Energy, water, waste, carbon, GCC sustainability reporting. |
| Real Estate Brokerage | REB | Listings, viewings, commissions, valuations. |
| Holiday Homes / Short-Term Rental | HOL | Licensing, bookings, pricing, housekeeping, guest compliance. |
| Co-Working / Serviced Offices | COW | Memberships, desks, meeting rooms, billing, access. |
| Staff Accommodation | STA | Beds, occupancy, services, billing, compliance. |
| Document Clearing / Visa Services | DCS | Applications, documents, fees, status, client billing. |
| Testing / Inspection / Calibration | TIC | Jobs, certificates, equipment, schedules, billing. |

---

## 6. Cross-Vertical Shared Capabilities

These should be reused, not rebuilt per vertical:

- **MDM** — customers, suppliers, items, assets, locations, contacts.
- **CRM** — leads, accounts, activities, service history.
- **SAL/PUR/INV** — commercial documents, stock, procurement.
- **ACP/ACR/CSB** — billing, collections, payments, reconciliation.
- **GNL/FAS/MCR** — posting, assets, currency.
- **HRS/PYR/TNA** — workforce, payroll, shifts, timesheets.
- **PRJ** — projects, tasks, timesheets, job costing.
- **DOC** — documents, versions, retention, signature evidence.
- **HLP** — tickets, SLAs, customer support.
- **SUB** — recurring billing, subscriptions.
- **VAT/UEI/ZAT/GEC/GDT** — tax, e-invoicing, customs, direct tax.
- **JUR/RIN/RLN** — jurisdiction, localization, regulatory packs.

---

## 7. Prioritization

| Tier | Verticals | Rationale |
|---|---|---|
| **1** | PFM, LLD, WMS | Requested; strong GCC demand; natural extension of existing modules. |
| **2** | CON, MPS, FZE, OAM, EQR/DEA, ISF, GOV | GCC-specific and underserved; higher differentiation, more regulatory depth. |
| **3** | RTL, HCR, EDU, EVT, FSV, CLD | Regulated or experience-heavy; often better with partners. |
| **4** | PKG, UTL, ESG, REB, HOL, COW, STA, DCS, TIC | Adjacent opportunities; build only with a clear customer. |

### Build vs partner

- **Build:** PFM, LLD, WMS, CON, MPS, FZE, OAM, EQR/DEA, GOV.
- **Partner/integrate:** customs brokers, e-invoicing ASPs, utilities, telematics, payment gateways, POS hardware, clinical/education systems, Islamic-finance calculation engines.
- **Avoid:** international freight forwarding, air cargo, shipping line operations.

---

## 8. Questions for You

1. Are these verticals **packs on the same core**, or separate products/deployments?
2. Which is first: PFM, WMS, or LLD — or a combined “assets and logistics” suite?
3. For 3PL, is the tenant the **3PL operator** or **each client**? This affects isolation and billing.
4. For owner-company leasing, is it **intercompany** (same group) or external owner mandates? Both?
5. Which GCC countries first: UAE, Saudi Arabia, Qatar, or all three?
6. Which capabilities do you want to **build** vs **partner** (customs, utilities, telematics, POS, e-invoicing)?
7. Do you want each vertical to become a full `SPEC.md`, or first a **vertical brief** with use cases and scope?
8. Should verticals use a separate namespace (`V-PFM`) or normal module IDs (`PFM`)?
9. Which Tier 2/3 areas are real customer demand vs opportunistic?
10. Do you want an Arabic/English, Hijri/Gregorian, GCC-specific statutory layer as a shared baseline?

---

## 9. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-11 | ERP Functional Specs project | Initial broad outline for PFM, LLD, WMS, and adjacent GCC verticals; no detailed requirements, data structures, algorithms, or program design. |
| 1.1.0 | 2026-12-11 | ERP Functional Specs project | Recorded the 26 planning directories, the vertical index, and the core-first focus. |
