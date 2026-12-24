---
module_id: INV
module_name: Inventory and Warehouse Management
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL, PUR, SAL]
  optional: [ACP, ACR, GEC, MDM]
provides_to: [GNL, PUR, SAL, ACP, ACR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Inventory and Warehouse Management — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial specification of the Inventory and Warehouse Management module (INV) at the project 2.0.0 baseline: stock items and warehouses, receipts, reservations, issues, transfers, counts, lot/serial and expiry control, FIFO/weighted-average/standard valuation, landed cost, the stock ledger, barcode and mobile capture, consignment, drop-ship, cross-dock, reports, and the valuation posting contract. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Inventory and Warehouse Management module (INV) is the system of record for **what stock the
organization holds, where it is, what it is worth, and how it moved**. It owns the stock item's
stock-keeping attributes, warehouses and storage locations, every stock move, the stock ledger, the
reservation position, lot and serial identity, expiry control, and inventory valuation.

INV is a **custody, movement, and valuation** module. It does not own the sales order, the purchase
order, the supplier invoice, the customer invoice, or the general ledger. Sales and purchase documents
request receipts, reservations, and deliveries; ACP and ACR own the commercial documents and their
payables and receivables; GNL owns the chart of accounts and the accounting periods. INV records the
physical and value movement, posts the inventory valuation journal to GNL under the contract in §7.6,
and supplies quantity and cost evidence to its peers.

Valuation is deliberately separated from commercial price. A purchase receipt carries the expected
purchase cost and any landed cost. A supplier invoice may later confirm or change that cost; the
difference is reviewed through the receipt and cost evidence contract and, where inventory value
must change, through an INV cost revaluation with evidence. ACP never writes inventory values.
This keeps one owner for inventory value and avoids double posting.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Stock records are true | Every item, location, lot, and serial balance reconciles to posted stock moves. |
| Available stock is trustworthy | Every reservation and ATP figure derives from posted quantities, reservations, blocked stock, and confirmed inbound. |
| Goods move once and are traceable | Every receipt, issue, transfer, adjustment, and count produces one immutable ledger effect per location. |
| Expiry and recall risk is controlled | Every lot and serial is traceable forward to demand and backward to receipt, with expiry blocks enforced. |
| Inventory value is correct and auditable | Every valuation method has a stated formula, rounding point, and reconciliation to the general ledger. |
| Landed cost reaches inventory | GEC duty, freight, and insurance determinations are allocated to the receipt and posted once. |
| Counts are controlled | Physical counts are blind where configured, variances are approved under segregation of duties, and adjustments are evidenced. |
| Warehouse operations work on the floor | Barcode and mobile capture record the same business moves with duplicate protection and offline recovery. |
| The module works before its peers exist | Manual receipt, issue, transfer, count, and landed-cost entry modes allow standalone acceptance. |

### 1.3 In Scope

1. **Stock items and units of measure.** Stock-keeping item attributes, base unit, alternate units,
   conversion factors, tracking mode, valuation method, shelf life, and item status.
2. **Warehouses and locations.** Warehouses, storage locations, location types, transit locations,
   quarantine and damaged areas, and warehouse status.
3. **Receipts.** Purchase receipts, blind receipts, put-away, over-receipt tolerance, consignment
   receipts, and receipt reversal.
4. **Reservations and availability.** Reservation, release, expiry, allocation priority, available
   stock, and available-to-promise (ATP).
5. **Issues and deliveries.** Picking, staging, shipping, issue to a cost object, consumption, and
   scrap.
6. **Transfers.** Location transfer, warehouse transfer with in-transit stock, cross-dock, and
   drop-ship recording.
7. **Stock counts and adjustments.** Full, zone, item, and lot counts; blind count; recount; variance
   review; approval; posting; manual adjustment; and write-off.
8. **Lot, serial, and expiry control.** Lot creation, serial registration, FEFO allocation, expiry
   blocking, quarantine, and forward/backward traceability.
9. **Valuation.** FIFO layers, weighted average cost, standard cost, landed cost, revaluation,
   net realizable value write-down, and cost variance.
10. **Stock ledger.** Immutable quantity and value entries, move reversal, period control, and
    reconciliation to GNL.
11. **Barcode and mobile capture.** Item, location, lot, serial, and quantity capture with duplicate
    and offline protection.
12. **Consignment, drop-ship, and cross-dock.** Supplier-owned stock, direct delivery, and flow-through
    handling.
13. **Reports and controls.** Stock, valuation, traceability, expiry, reorder, count, consignment, and
    reconciliation reporting; segregation of duties; approval thresholds; audit evidence.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Sales order capture, pricing, customer invoicing, revenue recognition | Owned by Sales (SAL) and ACR. INV receives reservation and delivery requests and returns fulfilment evidence. |
| Purchase order capture, supplier selection, supplier invoicing, payables | Owned by Procurement (PUR) and ACP. INV receives receipt requests and returns receipt and cost evidence. |
| General ledger chart of accounts, journals, period close, trial balance | Owned by GNL. INV posts inventory valuation journals under the contract in §7.6 and never writes a GNL balance directly. |
| Customs declaration, excise duty, tariff classification, import VAT | Owned by GCC Excise and Customs (GEC). INV consumes a landed-cost determination. |
| Manufacturing orders, bills of material, work-in-progress, production costing | Future manufacturing module. INV will reuse its issue and receipt patterns when that module exists. |
| Fixed-asset capitalization and depreciation | Owned by FAS. INV may supply an acquisition cost as evidence only. |
| Payroll, tax, statutory filing, e-invoicing | Other modules. INV supplies quantity and cost facts only. |
| Transport scheduling, carrier rating, freight payment | External transport or ACP. INV records the landed freight cost, not the carrier contract. |
| Warehouse automation, robot control, conveyor protocols, device firmware | Out of scope. INV records business moves and capture sources. |
| UI layout, database schema, API protocol, infrastructure | Project-wide exclusion. This specification defines business fields, rules, states, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Inventory Manager** | Owns stock policy, valuation method, reorder rules, count calendar, and inventory adjustments; approves high-value variances. |
| **Warehouse Supervisor** | Owns warehouse operations: receiving, put-away, picking, staging, shipping, transfers, and count execution. |
| **Warehouse Operator** | Receives, moves, picks, packs, counts, and scans stock; records the physical event. |
| **Inventory Controller** | Reconciles stock and value, reviews negative stock, investigates variances, and signs off the inventory period. |
| **Purchasing Officer** | Requests a receipt against a purchase order; agrees over-receipt and delivery tolerances with the supplier. |
| **Sales Administrator** | Requests a reservation and delivery against a sales order; confirms delivery priority. |
| **Cost Accountant** | Reviews valuation, landed cost, standard cost changes, price variance, and net realizable value. |
| **Financial Controller** | Approves material write-downs and revaluations; owns the inventory balance in the financial statements. |
| **ACP Specialist** | Matches the supplier invoice to receipt evidence; never writes inventory value. |
| **ACR Specialist** | Invoices the customer and reads delivery cost evidence; never writes inventory value. |
| **Customs and Trade Specialist** | Supplies the GEC landed-cost determination for import receipts. |
| **Quality Inspector** | Releases, quarantines, or blocks lots and serials for quality reasons and records inspection evidence. |
| **Integration Owner** | Owns interface contracts, event publication and replay, and degraded-mode coordination. |
| **Internal Auditor** | Samples stock moves, counts, approvals, valuation journals, and traceability evidence. |
| **External Auditor** | Observes counts and tests existence, valuation, and cut-off. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **INV** | The Inventory and Warehouse Management module. |
| **Stock item** | A material or product whose quantity and value are tracked in inventory. |
| **SKU** | A unique stock-keeping identifier for an item, its base unit, and its tracking policy. |
| **Base unit of measure (UoM)** | The unit in which stock quantities are held and valued. |
| **Warehouse** | A physical or logical stock-holding site owned by a legal entity. |
| **Storage location** | A defined area or bin inside a warehouse with a business purpose such as receiving, storage, picking, staging, quarantine, or transit. |
| **Stock move** | A single quantity movement of one item, lot, or serial set from one location to another, or into or out of stock. |
| **Stock document** | The business document that groups stock moves for a receipt, issue, transfer, or adjustment. |
| **Stock ledger** | The immutable, sequence-ordered record of every quantity and value effect on inventory. |
| **On hand** | The posted quantity physically present at a location, including blocked stock. |
| **Reserved** | Posted quantity committed to an open demand and unavailable to another demand. |
| **Blocked** | Quantity that is physically present but cannot be issued, such as quarantine, damaged, or expired stock. |
| **Available** | On hand minus reserved minus blocked. |
| **ATP** | Available-to-promise: available stock plus confirmed inbound within the ATP horizon minus safety stock. |
| **Lot (batch)** | A quantity of an item produced or received together and identified by a lot number, with optional manufacture and expiry dates. |
| **Serial number** | A unique identifier for one physical unit of an item. |
| **FEFO** | First-expired-first-out: allocation of the lot with the earliest expiry date first. |
| **FIFO** | First-in-first-out: the oldest cost layer is consumed first. |
| **Weighted average cost (WAV)** | A moving average unit cost recalculated on every receipt. |
| **Standard cost** | A fixed unit cost for a period, with variances posted separately. |
| **Valuation layer** | A FIFO cost layer with quantity received, quantity remaining, and unit cost. |
| **Landed cost** | Cost incurred to bring stock to its present location and condition, such as duty, freight, and insurance. |
| **Consignment stock** | Stock physically held by the organization but owned by the supplier until consumption or sale. |
| **Drop-ship** | A customer delivery made directly by the supplier without the organization taking physical custody. |
| **Cross-dock** | Receipt and dispatch of stock through a staging area without long-term storage. |
| **Stock count** | A physical verification of quantity by location, item, lot, or serial. |
| **Count variance** | The difference between counted quantity and ledger quantity. |
| **Revaluation** | A change to the carrying value of stock without a quantity change. |
| **NRV** | Net realizable value: estimated selling price less costs to complete and sell. |
| **Inventory period** | The accounting window for which inventory value is reconciled and closed. |
| **GR/IR clearing** | The accrual account that holds the value of goods received but not yet invoiced. |

---

## 2. Domain Model

### 2.1 Owned Entities

INV owns stock items and their stock-keeping attributes, units of measure and conversions,
warehouses, storage locations, item-warehouse policies, stock documents, stock moves, stock ledger entries, lots, serial
numbers, reservations, reorder rules, stock counts, valuation layers, landed-cost allocations, cost
revaluations, consignment agreements, and inventory periods. It does not own sales orders, purchase
orders, supplier or customer invoices, journals, or the chart of accounts.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key and every tenant-scoped unique key, foreign key, and index. Global reference
entities are listed in Appendix D. Every money, rate, percentage, quantity, and cost value is an exact
decimal equivalent to Java `BigDecimal`, stored as PostgreSQL `NUMERIC`; binary floating point is not
used. These money, quantity, date, and tenancy conventions are shared definitions, locally restated.

#### 2.1.1 StockItem

```json
{
  "name": "StockItem",
  "description": "A stock-keeping item with its base unit, tracking policy, valuation method, shelf life, and status.",
  "identity": ["tenant_id", "item_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "sku", "type": "string(60)", "required": true, "immutable": true},
    {"name": "name", "type": "string(200)", "required": true},
    {"name": "item_type", "type": "enum(STOCKED|CONSUMABLE|SERVICE)", "required": true},
    {"name": "base_uom", "type": "string(12)", "required": true},
    {"name": "tracking", "type": "enum(NONE|LOT|SERIAL)", "required": true},
    {"name": "valuation_method", "type": "enum(FIFO|WAV|STANDARD)", "required": true},
    {"name": "standard_cost", "type": "money", "required": false},
    {"name": "shelf_life_days", "type": "integer", "required": false},
    {"name": "expiry_required", "type": "bool", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|BLOCKED|OBSOLETE)", "required": true}
  ],
  "invariants": [
    "sku is unique within the tenant",
    "base_uom is a configured unit",
    "tracking and valuation_method are immutable after the first posted move",
    "a STANDARD item has a standard_cost in its cost currency",
    "a SERVICE item has no stock balance and no stock move"
  ]
}
```

#### 2.1.2 UomConversion

```json
{
  "name": "UomConversion",
  "description": "An exact conversion between an alternate unit and the item's base unit.",
  "identity": ["tenant_id", "conversion_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "conversion_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "from_uom", "type": "string(12)", "required": true},
    {"name": "to_uom", "type": "string(12)", "required": true},
    {"name": "factor", "type": "decimal(18,8)", "required": true},
    {"name": "rounding_scale", "type": "integer", "required": true},
    {"name": "status", "type": "enum(ACTIVE|RETIRED)", "required": true}
  ],
  "invariants": [
    "factor is greater than zero",
    "one from_uom equals factor to_uom",
    "from_uom and to_uom differ",
    "the conversion chain resolves to the base unit without a cycle",
    "the converted quantity is rounded once to rounding_scale"
  ]
}
```

#### 2.1.3 Warehouse

```json
{
  "name": "Warehouse",
  "description": "A stock-holding site owned by a legal entity, with a warehouse type and negative-stock policy.",
  "identity": ["tenant_id", "warehouse_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "warehouse_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "warehouse_code", "type": "string(30)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "warehouse_type", "type": "enum(DISTRIBUTION|TRANSIT|CONSIGNMENT|QUARANTINE)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "negative_stock_policy", "type": "enum(INHERIT|BLOCK|APPROVAL|ALLOW)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|SUSPENDED|CLOSED)", "required": true}
  ],
  "invariants": [
    "warehouse_code is unique within the tenant",
    "a CLOSED warehouse accepts no new stock move",
    "a TRANSIT warehouse holds only in-transit stock",
    "negative_stock_policy overrides the tenant default only when not INHERIT"
  ]
}
```

#### 2.1.4 StorageLocation

```json
{
  "name": "StorageLocation",
  "description": "A receiving, storage, picking, staging, shipping, quarantine, damaged, or transit area inside a warehouse.",
  "identity": ["tenant_id", "location_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "location_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "warehouse_id", "type": "ref(Warehouse)", "required": true},
    {"name": "location_code", "type": "string(40)", "required": true},
    {"name": "zone", "type": "string(40)", "required": false},
    {"name": "location_type", "type": "enum(RECEIVING|STORAGE|PICKING|STAGING|SHIPPING|QUARANTINE|DAMAGED|TRANSIT)", "required": true},
    {"name": "pick_sequence", "type": "integer", "required": false},
    {"name": "capacity_qty", "type": "decimal(18,6)", "required": false},
    {"name": "status", "type": "enum(ACTIVE|BLOCKED|CLOSED)", "required": true}
  ],
  "invariants": [
    "location_code is unique within the warehouse",
    "a location belongs to exactly one warehouse",
    "a BLOCKED or CLOSED location accepts no put-away or issue",
    "a TRANSIT location belongs to a TRANSIT warehouse"
  ]
}
```

#### 2.1.5 StockDocument

```json
{
  "name": "StockDocument",
  "description": "The business document that groups stock moves for a receipt, issue, transfer, or adjustment.",
  "identity": ["tenant_id", "document_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "document_type", "type": "enum(RECEIPT|ISSUE|TRANSFER|ADJUSTMENT|DROP_SHIP)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "warehouse_from_id", "type": "ref(Warehouse)", "required": false},
    {"name": "warehouse_to_id", "type": "ref(Warehouse)", "required": false},
    {"name": "source_type", "type": "enum(PURCHASE|SALES|INTERNAL|COUNT|CONSIGNMENT|DROP_SHIP|CROSS_DOCK|MANUAL)", "required": true},
    {"name": "source_document_id", "type": "uuid", "required": false},
    {"name": "source_document_number", "type": "string(60)", "required": false},
    {"name": "related_document_id", "type": "uuid", "required": false},
    {"name": "related_document_number", "type": "string(60)", "required": false},
    {"name": "supplier_id", "type": "uuid", "required": false},
    {"name": "customer_id", "type": "uuid", "required": false},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|APPROVED|IN_PROGRESS|IN_TRANSIT|POSTED|CLOSED|CANCELLED|REVERSED)", "required": true},
    {"name": "move_ids", "type": "array(uuid)", "required": true},
    {"name": "approval_ref", "type": "uuid", "required": false},
    {"name": "is_unmatched", "type": "bool", "required": true},
    {"name": "reverses_document_id", "type": "ref(StockDocument)", "required": false}
  ],
  "invariants": [
    "document_number is unique within the tenant and document type",
    "a document has at least one move before submission, except a DROP_SHIP document",
    "a RECEIPT has a destination warehouse; an ISSUE has a source warehouse; a DROP_SHIP has neither",
    "a TRANSFER has different source and destination warehouses or locations",
    "a DROP_SHIP has an approved source document, a related document, and one costed journal",
    "a blind receipt remains is_unmatched = true until a purchase or cost reference is linked",
    "a POSTED or CLOSED document is immutable; correction is by reversal"
  ]
}
```

#### 2.1.6 StockMove

```json
{
  "name": "StockMove",
  "description": "A single quantity movement of an item between two locations or into or out of stock, with its value effect.",
  "identity": ["tenant_id", "move_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "move_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "ref(StockDocument)", "required": true},
    {"name": "line_no", "type": "integer", "required": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "qty", "type": "decimal(18,6)", "required": true},
    {"name": "uom", "type": "string(12)", "required": true},
    {"name": "from_location_id", "type": "ref(StorageLocation)", "required": false},
    {"name": "to_location_id", "type": "ref(StorageLocation)", "required": false},
    {"name": "lot_id", "type": "ref(Lot)", "required": false},
    {"name": "serial_ids", "type": "array(uuid)", "required": false},
    {"name": "valuation_unit_cost", "type": "exact decimal", "required": false},
    {"name": "value_delta", "type": "money", "required": false},
    {"name": "valuation_method", "type": "enum(FIFO|WAV|STANDARD|NOT_VALUED)", "required": true},
    {"name": "source", "type": "enum(MANUAL|BARCODE|MOBILE|INTERFACE|COUNT|IMPORT)", "required": true},
    {"name": "capture_id", "type": "string(80)", "required": false},
    {"name": "capture_sequence", "type": "integer", "required": false},
    {"name": "capture_at", "type": "datetime", "required": false},
    {"name": "offline_captured", "type": "bool", "required": true},
    {"name": "reason_code", "type": "string(30)", "required": false},
    {"name": "status", "type": "enum(DRAFT|CONFIRMED|RESERVED|PICKED|STAGED|IN_TRANSIT|VALUATION_PENDING|POSTED|CANCELLED|REVERSED)", "required": true},
    {"name": "posted_at", "type": "datetime", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "qty is greater than zero",
    "at least one of from_location_id or to_location_id is present",
    "a LOT item has a lot_id; a SERIAL item has exactly qty serials",
    "a posted move has at least one stock ledger entry",
    "capture_id is unique within the tenant when present",
    "a posted move is immutable; reversal creates a new move"
  ]
}
```

#### 2.1.7 StockLedgerEntry

```json
{
  "name": "StockLedgerEntry",
  "description": "An immutable quantity and value effect of a stock move on one location.",
  "identity": ["tenant_id", "entry_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entry_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "sequence", "type": "integer", "required": true, "immutable": true},
    {"name": "move_id", "type": "ref(StockMove)", "required": true, "immutable": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true, "immutable": true},
    {"name": "warehouse_id", "type": "ref(Warehouse)", "required": true, "immutable": true},
    {"name": "location_id", "type": "ref(StorageLocation)", "required": true, "immutable": true},
    {"name": "lot_id", "type": "ref(Lot)", "required": false, "immutable": true},
    {"name": "qty_delta", "type": "decimal(18,6)", "required": true, "immutable": true},
    {"name": "value_delta", "type": "money", "required": true, "immutable": true},
    {"name": "unit_cost", "type": "exact decimal", "required": false, "immutable": true},
    {"name": "entry_type", "type": "enum(RECEIPT|ISSUE|TRANSFER_OUT|TRANSFER_IN|COUNT_GAIN|COUNT_LOSS|ADJUSTMENT|REVALUATION|LANDED_COST)", "required": true, "immutable": true},
    {"name": "posting_date", "type": "date", "required": true, "immutable": true},
    {"name": "journal_id", "type": "uuid", "required": false, "immutable": true}
  ],
  "invariants": [
    "sequence is strictly increasing within the tenant",
    "a TRANSFER_OUT has a matching TRANSFER_IN for the same move and quantity",
    "a quantity movement has qty_delta and value_delta with the same sign; a value-only entry has qty_delta 0",
    "a posted entry is never updated or deleted; correction is a new entry"
  ]
}
```

#### 2.1.8 Lot

```json
{
  "name": "Lot",
  "description": "A batch of an item with a lot number, manufacture and expiry dates, and a status.",
  "identity": ["tenant_id", "lot_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "lot_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "lot_number", "type": "string(60)", "required": true},
    {"name": "manufacture_date", "type": "date", "required": false},
    {"name": "expiry_date", "type": "date", "required": false},
    {"name": "supplier_lot_number", "type": "string(60)", "required": false},
    {"name": "certificate_ref", "type": "string(120)", "required": false},
    {"name": "status", "type": "enum(ACTIVE|QUARANTINE|RELEASED|BLOCKED|EXPIRED|CONSUMED)", "required": true}
  ],
  "invariants": [
    "lot_number is unique for the item within the tenant",
    "expiry_date is not earlier than manufacture_date",
    "an EXPIRED or BLOCKED lot cannot be allocated or issued",
    "a QUARANTINE lot is on hand and blocked from available stock"
  ]
}
```

#### 2.1.9 SerialNumber

```json
{
  "name": "SerialNumber",
  "description": "A unique physical unit of an item, with its lot, status, last move, and warranty end.",
  "identity": ["tenant_id", "serial_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "serial_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "serial_number", "type": "string(80)", "required": true},
    {"name": "lot_id", "type": "ref(Lot)", "required": false},
    {"name": "status", "type": "enum(IN_STOCK|RESERVED|PICKED|DELIVERED|RETURNED|SCRAPPED|QUARANTINE)", "required": true},
    {"name": "last_move_id", "type": "ref(StockMove)", "required": false},
    {"name": "warranty_end_date", "type": "date", "required": false}
  ],
  "invariants": [
    "serial_number is unique for the item within the tenant",
    "a serial is at exactly one location or with one customer at a time",
    "a DELIVERED or SCRAPPED serial has no on-hand quantity",
    "a serial move has qty one per serial"
  ]
}
```

#### 2.1.10 Reservation

```json
{
  "name": "Reservation",
  "description": "A commitment of available stock to a demand, with priority, lot allocation, and expiry.",
  "identity": ["tenant_id", "reservation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "reservation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "demand_type", "type": "enum(SALES|TRANSFER|ISSUE|CROSS_DOCK)", "required": true},
    {"name": "demand_document_id", "type": "uuid", "required": true},
    {"name": "demand_line_id", "type": "uuid", "required": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "warehouse_id", "type": "ref(Warehouse)", "required": true},
    {"name": "qty", "type": "decimal(18,6)", "required": true},
    {"name": "uom", "type": "string(12)", "required": true},
    {"name": "lot_id", "type": "ref(Lot)", "required": false},
    {"name": "priority", "type": "integer", "required": true},
    {"name": "status", "type": "enum(OPEN|ALLOCATED|PARTIALLY_FULFILLED|FULFILLED|EXPIRED|CANCELLED)", "required": true},
    {"name": "expires_at", "type": "datetime", "required": true},
    {"name": "fulfilled_move_id", "type": "ref(StockMove)", "required": false}
  ],
  "invariants": [
    "qty is greater than zero",
    "a reservation never exceeds available stock at allocation time",
    "an EXPIRED or CANCELLED reservation releases its quantity",
    "a FULFILLED reservation links to the fulfilling issue move"
  ]
}
```

#### 2.1.11 ReorderRule

```json
{
  "name": "ReorderRule",
  "description": "A replenishment policy for an item at a warehouse, with reorder point, safety stock, and order quantity.",
  "identity": ["tenant_id", "rule_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "warehouse_id", "type": "ref(Warehouse)", "required": true},
    {"name": "method", "type": "enum(MANUAL|FORMULA)", "required": true},
    {"name": "reorder_point", "type": "decimal(18,6)", "required": true},
    {"name": "safety_stock", "type": "decimal(18,6)", "required": true},
    {"name": "min_order_qty", "type": "decimal(18,6)", "required": true},
    {"name": "max_stock", "type": "decimal(18,6)", "required": false},
    {"name": "order_multiple", "type": "decimal(18,6)", "required": true},
    {"name": "lead_time_days", "type": "integer", "required": true},
    {"name": "status", "type": "enum(ACTIVE|SUSPENDED)", "required": true}
  ],
  "invariants": [
    "one active rule per item and warehouse",
    "reorder_point is not less than safety_stock",
    "max_stock is not less than reorder_point when present",
    "order_multiple is greater than zero"
  ]
}
```

#### 2.1.12 StockCount

```json
{
  "name": "StockCount",
  "description": "A physical count of a warehouse scope with blind-count, recount, variance, approval, and posting status.",
  "identity": ["tenant_id", "count_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "count_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "count_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "warehouse_id", "type": "ref(Warehouse)", "required": true},
    {"name": "scope_type", "type": "enum(FULL|ZONE|ITEM|LOT)", "required": true},
    {"name": "scope_value", "type": "string(80)", "required": false},
    {"name": "count_date", "type": "date", "required": true},
    {"name": "freeze", "type": "bool", "required": true},
    {"name": "blind", "type": "bool", "required": true},
    {"name": "status", "type": "enum(DRAFT|COUNTING|COUNTED|REVIEW|APPROVED|POSTED|CLOSED|CANCELLED)", "required": true},
    {"name": "variance_value", "type": "money", "required": false},
    {"name": "approval_ref", "type": "uuid", "required": false},
    {"name": "adjustment_move_ids", "type": "array(uuid)", "required": false},
    {"name": "journal_ids", "type": "array(uuid)", "required": false},
    {"name": "lines", "type": "array(StockCountLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "count_number is unique within the tenant",
    "a blind count does not reveal the ledger quantity to the counter",
    "a POSTED count is immutable and has adjustment moves for every variance",
    "a count line has a counted quantity or an explicit not-counted reason"
  ]
}
```

#### 2.1.13 ValuationLayer

```json
{
  "name": "ValuationLayer",
  "description": "A FIFO cost layer created by a receipt and consumed by issues and revaluations.",
  "identity": ["tenant_id", "layer_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "layer_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "warehouse_id", "type": "ref(Warehouse)", "required": true},
    {"name": "receipt_move_id", "type": "ref(StockMove)", "required": true},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "qty_received", "type": "decimal(18,6)", "required": true},
    {"name": "qty_remaining", "type": "decimal(18,6)", "required": true},
    {"name": "unit_cost", "type": "exact decimal", "required": true},
    {"name": "landed_cost_allocated", "type": "money", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(OPEN|EXHAUSTED|REVALUED)", "required": true}
  ],
  "invariants": [
    "qty_remaining is not negative and not greater than qty_received",
    "unit_cost is non-negative",
    "a layer belongs to one item and one receipt move",
    "FIFO issues consume layers in received_at order"
  ]
}
```

#### 2.1.14 LandedCostAllocation

```json
{
  "name": "LandedCostAllocation",
  "description": "A landed-cost amount from GEC or manual entry, allocated to a receipt and applied once.",
  "identity": ["tenant_id", "allocation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "allocation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "receipt_document_id", "type": "ref(StockDocument)", "required": true},
    {"name": "source", "type": "enum(GEC|MANUAL)", "required": true},
    {"name": "determination_ref", "type": "string(80)", "required": false},
    {"name": "cost_type", "type": "enum(FREIGHT|DUTY|INSURANCE|HANDLING|OTHER)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "basis", "type": "enum(VALUE|QUANTITY|WEIGHT|VOLUME)", "required": true},
    {"name": "status", "type": "enum(DRAFT|APPLIED|REVERSED|REJECTED)", "required": true},
    {"name": "applied_at", "type": "datetime", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "amount is non-negative",
    "amount currency equals the receipt currency or is converted with a recorded rate",
    "an allocation is applied to a receipt at most once unless reversed",
    "the allocated total equals the source amount"
  ]
}
```

#### 2.1.15 CostRevaluation

```json
{
  "name": "CostRevaluation",
  "description": "A value-only change to inventory for standard-cost change, landed cost, price adjustment, or NRV write-down.",
  "identity": ["tenant_id", "revaluation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "revaluation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "warehouse_id", "type": "ref(Warehouse)", "required": true},
    {"name": "reason", "type": "enum(STANDARD_CHANGE|LANDED_COST|PRICE_ADJUSTMENT|NRV_WRITE_DOWN)", "required": true},
    {"name": "qty", "type": "decimal(18,6)", "required": true},
    {"name": "old_unit_cost", "type": "exact decimal", "required": true},
    {"name": "new_unit_cost", "type": "exact decimal", "required": true},
    {"name": "value_delta", "type": "money", "required": true},
    {"name": "status", "type": "enum(DRAFT|APPROVED|POSTED|REVERSED)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "value_delta.amount = ROUND_HALF_UP((new_unit_cost - old_unit_cost) * qty, MINOR_UNITS(value_delta.currency))",
    "a revaluation never changes quantity",
    "a posted revaluation is immutable",
    "an NRV write-down has evidence of the net realizable value"
  ]
}
```

#### 2.1.16 ConsignmentAgreement

```json
{
  "name": "ConsignmentAgreement",
  "description": "Supplier-owned stock held at an INV warehouse, with consumption and settlement terms.",
  "identity": ["tenant_id", "agreement_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "agreement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "warehouse_id", "type": "ref(Warehouse)", "required": true},
    {"name": "ownership", "type": "enum(SUPPLIER|ORGANIZATION)", "required": true},
    {"name": "settlement_trigger", "type": "enum(CONSUMPTION|SALE|PERIOD_END)", "required": true},
    {"name": "unit_cost", "type": "money", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUSPENDED|CLOSED)", "required": true}
  ],
  "invariants": [
    "one active agreement per supplier, item, and warehouse",
    "supplier-owned stock is excluded from inventory value",
    "consumption transfers ownership and triggers settlement evidence",
    "effective_to is not earlier than effective_from"
  ]
}
```

#### 2.1.17 InventoryPeriod

```json
{
  "name": "InventoryPeriod",
  "description": "The inventory valuation window for a legal entity and warehouse scope, with reconciliation and close status.",
  "identity": ["tenant_id", "period_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "period_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "warehouse_scope", "type": "array(uuid)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "status", "type": "enum(OPEN|RECONCILING|CLOSED|REOPENED)", "required": true},
    {"name": "closed_at", "type": "datetime", "required": false},
    {"name": "reconciliation_ref", "type": "uuid", "required": false}
  ],
  "invariants": [
    "period_end is not earlier than period_start",
    "periods for the same legal entity and scope do not overlap",
    "a CLOSED period accepts no posting dated inside it",
    "a period closes only when the stock ledger reconciles to GNL"
  ]
}
```

#### 2.1.18 ItemWarehousePolicy

```json
{
  "name": "ItemWarehousePolicy",
  "description": "An effective-dated policy for one item at one warehouse, overriding the tenant default for negative stock, reservation, put-away, and barcode control.",
  "identity": ["tenant_id", "policy_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "policy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "warehouse_id", "type": "ref(Warehouse)", "required": true},
    {"name": "negative_stock_policy", "type": "enum(INHERIT|BLOCK|APPROVAL|ALLOW)", "required": true},
    {"name": "reservation_mode", "type": "enum(FIFO|FEFO|MANUAL)", "required": true},
    {"name": "default_putaway_location_id", "type": "ref(StorageLocation)", "required": false},
    {"name": "barcode_required", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "one ACTIVE policy per item and warehouse on a date",
    "effective_to is not earlier than effective_from",
    "a default put-away location belongs to the same warehouse",
    "an item policy overrides the warehouse default only when its value is not INHERIT"
  ]
}
```

#### 2.1.19 StockCountLine

```json
{
  "name": "StockCountLine",
  "description": "One item, location, lot, or serial line of a stock count, with system, counted, and variance quantities.",
  "identity": ["tenant_id", "count_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "count_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "count_id", "type": "ref(StockCount)", "required": true},
    {"name": "line_no", "type": "integer", "required": true},
    {"name": "item_id", "type": "ref(StockItem)", "required": true},
    {"name": "location_id", "type": "ref(StorageLocation)", "required": true},
    {"name": "lot_id", "type": "ref(Lot)", "required": false},
    {"name": "serial_ids", "type": "array(uuid)", "required": false},
    {"name": "system_qty", "type": "decimal(18,6)", "required": true},
    {"name": "counted_qty", "type": "decimal(18,6)", "required": false},
    {"name": "variance_qty", "type": "decimal(18,6)", "required": false},
    {"name": "valuation_unit_cost", "type": "exact decimal", "required": false},
    {"name": "reason", "type": "string(200)", "required": false},
    {"name": "recount_round", "type": "integer", "required": true},
    {"name": "status", "type": "enum(PENDING|COUNTED|RECOUNT|NOT_COUNTED|APPROVED|POSTED)", "required": true}
  ],
  "invariants": [
    "a count line belongs to exactly one count",
    "variance_qty = counted_qty − system_qty when counted_qty is present",
    "a NOT_COUNTED line has a reason",
    "a serial-tracked line has one serial per counted unit"
  ]
}
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by INV | Freshness | Fallback |
|---|---|---|---|---|
| Legal entity | Organization master | legal entity ID, name, functional currency, country | On change | Configure once; no downstream write |
| Supplier | Business partner master | supplier ID, legal name, currency, incoterm, status | On receipt request | Manual supplier reference |
| Customer | Business partner master | customer ID, legal name, delivery country, status | On delivery request | Manual customer reference |
| Purchase order line | PUR | order ID, line ID, item, ordered qty, received qty, unit price, currency, delivery date, over-receipt tolerance | On receipt request | Manual receipt request |
| Sales order line | SAL | order ID, line ID, item, ordered qty, reserved qty, delivery date, priority, ship-to | On reservation request | Manual reservation request |
| Item commercial view | MDM | item ID, commercial description, tax category, sales and purchase flags | Daily or on change | Local stock item only |
| Exchange rate | MCR | from, to, rate type, effective date, rate | At posting | Manual rate with approval |
| Account and period view | GNL | ledger, account purpose mapping, period status, functional currency | At posting | Local period status and configured account map |
| Landed-cost determination | GEC | determination ID, receipt reference, cost type, amount, currency, basis, status | On determination | Manual landed-cost entry |
| Manufacturing order view | MFG (future) | order ID, item, component quantity, due date | Future release | Not used in this version |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `StockItem` → `UomConversion` | one to many | An item may have several alternate units. |
| `StockItem` → `StockMove` | one to many | An item is moved many times. |
| `Warehouse` → `StorageLocation` | one to many | A warehouse contains many locations. |
| `StockItem` → `ItemWarehousePolicy` | one to many | An item may have a policy per warehouse. |
| `StockItem` → `ReorderRule` | one to many | An item may have a replenishment rule per warehouse. |
| `Warehouse` → `ReorderRule` | one to many | A warehouse may hold rules for many items. |
| `StockItem` → `ConsignmentAgreement` | one to many | An item may be consigned by more than one supplier. |
| `Warehouse` → `ItemWarehousePolicy` | one to many | A warehouse may define policies for many items. |
| `StockDocument` → `StockMove` | one to many | A document groups at least one move. |
| `StockMove` → `StockLedgerEntry` | one to many | A move produces one entry per affected location. |
| `StockItem` → `Lot` | one to many | A lot belongs to one item. |
| `Lot` → `SerialNumber` | one to many | A lot may contain many serials. |
| `StockItem` → `Reservation` | one to many | An item may be reserved by several demands. |
| `Reservation` → `StockMove` | one to one | A fulfilled reservation links to its issue move. |
| `StockDocument` → `ValuationLayer` | one to many | A receipt creates one layer per item and lot. |
| `StockDocument` → `LandedCostAllocation` | one to many | A receipt may receive several landed-cost components. |
| `StockItem` → `CostRevaluation` | one to many | An item may be revalued several times. |
| `ConsignmentAgreement` → `StockMove` | one to many | Consumption moves settle against the agreement. |
| `InventoryPeriod` → `StockLedgerEntry` | one to many | A period contains the entries dated inside it. |
| `StockCount` → `StockCountLine` | one to many | A count contains at least one counted line. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 Stock Document

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Source reference or manual authority | `DRAFT` | Document and moves created |
| `DRAFT` | Submit | At least one valid move; required approvals routed | `SUBMITTED` | Document frozen for operational change |
| `SUBMITTED` | Approve | Approval policy satisfied; period open | `APPROVED` | Moves may be executed |
| `APPROVED` | Start | Picking, receiving, or count execution begins | `IN_PROGRESS` | Execution evidence recorded |
| `APPROVED` | Post drop-ship | Purchase and sales references approved; cost known | `POSTED` | COGS journal; no stock move |
| `IN_PROGRESS` | Dispatch transfer | Goods leave the source warehouse | `IN_TRANSIT` | Transit ledger effect |
| `IN_TRANSIT` | Receive transfer | Destination confirms the quantity | `POSTED` | Destination ledger effect and journal |
| `IN_PROGRESS` | Post | All moves valid and costed; GNL accepts journal | `POSTED` | Ledger entries and valuation journal |
| `POSTED` | Close | Period and evidence complete | `CLOSED` | Immutable |
| `DRAFT` or `SUBMITTED` | Cancel | No stock posted | `CANCELLED` | Moves cancelled |
| `POSTED` or `CLOSED` | Reverse | Reversal authority and open period | `REVERSED` | Mirror moves and reversal journal |

#### 2.4.2 Stock Move

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Plan | Item, quantity, and locations known | `DRAFT` | Move created |
| `DRAFT` | Confirm | Stock and policy checks pass | `CONFIRMED` | Move is executable |
| `CONFIRMED` | Reserve | Available stock allocated | `RESERVED` | Reservation linked |
| `RESERVED` | Pick | Picker confirms item, lot, and quantity | `PICKED` | Pick evidence |
| `PICKED` | Stage | Move to staging or shipping location | `STAGED` | Staging ledger effect |
| `STAGED` | Ship | Carrier or customer handover | `POSTED` | Issue ledger effect and COGS journal |
| `CONFIRMED` | Receive | Receipt inspection complete | `POSTED` | Receipt ledger effect and inventory journal |
| `CONFIRMED`, `STAGED`, or `IN_TRANSIT` | Journal rejected | GNL rejects the valuation journal | `VALUATION_PENDING` | No ledger effect; rejection reason stored |
| `VALUATION_PENDING` | Retry | Period open and journal accepted | `POSTED` | Ledger effect and journal |
| `CONFIRMED` | Dispatch transfer | Goods leave source warehouse | `IN_TRANSIT` | Transit ledger effect |
| `IN_TRANSIT` | Receive transfer | Destination confirms | `POSTED` | Destination ledger effect |
| any pre-posted | Cancel | No ledger effect yet | `CANCELLED` | Reservation released |
| `POSTED` | Reverse | Reversal authority | `REVERSED` | Mirror move and reversal journal |

#### 2.4.3 Reservation

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Demand approved; item and warehouse active | `OPEN` | Demand recorded |
| `OPEN` | Allocate | Available quantity and lot found | `ALLOCATED` | Quantity reserved; ATP reduced |
| `ALLOCATED` | Partly fulfil | Partial issue posted | `PARTIALLY_FULFILLED` | Remaining quantity reserved |
| `ALLOCATED` or `PARTIALLY_FULFILLED` | Fulfil | Full issue posted | `FULFILLED` | Reservation closed |
| `OPEN` or `ALLOCATED` | Expire | Expiry time passed | `EXPIRED` | Quantity released |
| `OPEN` or `ALLOCATED` | Cancel | Demand cancelled | `CANCELLED` | Quantity released |

#### 2.4.4 Stock Count

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Warehouse scope and count date | `DRAFT` | Count sheet generated |
| `DRAFT` | Start count | Counters assigned; freeze applied if configured | `COUNTING` | Ledger quantities hidden if blind |
| `COUNTING` | Complete count | Every line counted or marked not counted | `COUNTED` | Counted quantities stored |
| `COUNTED` | Review | Variances calculated and explained | `REVIEW` | Variance value computed |
| `REVIEW` | Approve | Approval policy and SoD satisfied | `APPROVED` | Adjustment authorized |
| `APPROVED` | Post | Period open; GNL accepts journal | `POSTED` | Adjustment moves and journal |
| `POSTED` | Close | Evidence complete | `CLOSED` | Immutable |
| `COUNTED` or `REVIEW` | Recount | Variance above tolerance | `COUNTING` | New count round recorded |

#### 2.4.5 Lot and Serial

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create lot | Receipt or manual lot creation | `ACTIVE` | Lot available for put-away |
| `ACTIVE` | Quarantine | Quality hold | `QUARANTINE` | Quantity blocked |
| `QUARANTINE` | Release | Quality acceptance | `RELEASED` | Available again |
| `ACTIVE` or `RELEASED` | Block | Compliance or recall | `BLOCKED` | Quantity blocked |
| `ACTIVE` or `RELEASED` | Expire | Expiry date passed | `EXPIRED` | Quantity blocked; event published |
| `ACTIVE` or `RELEASED` | Consume | Quantity reaches zero | `CONSUMED` | Lot closed |
| — | Register serial | Receipt or manual registration | `IN_STOCK` | Serial on hand |
| `IN_STOCK` | Reserve | Reservation allocated | `RESERVED` | Serial committed |
| `RESERVED` | Deliver | Issue posted | `DELIVERED` | Serial with customer |
| `DELIVERED` | Return | Customer return accepted | `RETURNED` | Serial back on hand or quarantine |
| `RETURNED` | Restock | Inspection passed | `IN_STOCK` | Serial available again |
| `RETURNED` | Quarantine | Inspection failed | `QUARANTINE` | Serial blocked |
| `QUARANTINE` | Release | Inspection passed | `IN_STOCK` | Serial available again |
| any | Scrap | Approved write-off | `SCRAPPED` | Serial removed from stock |

#### 2.4.6 Inventory Period

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open | Legal entity and scope configured | `OPEN` | Posting allowed |
| `OPEN` | Start reconciliation | Cut-off reached | `RECONCILING` | Normal postings held; adjustments allowed |
| `RECONCILING` | Resume posting | Controller authority | `OPEN` | Normal postings resume |
| `RECONCILING` | Close | Stock ledger, GNL, and count evidence reconcile | `CLOSED` | Period locked; roll-forward prepared |
| `CLOSED` | Reopen | Controller authority; reason recorded | `REOPENED` | Posting allowed with evidence |
| `REOPENED` | Close | Reconciliation repeated | `CLOSED` | Period locked again |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| INV-INV-001 | Every stock balance equals the sum of posted stock ledger quantity entries for the item, location, and lot. |
| INV-INV-002 | Every posted stock move has at least one stock ledger entry and at most one inventory valuation journal. |
| INV-INV-003 | On hand = available + reserved + blocked. |
| INV-INV-004 | A reservation never exceeds available stock under the BLOCK negative-stock policy. |
| INV-INV-005 | A LOT-tracked item has a lot on every posted move; a SERIAL-tracked move has one serial per unit. |
| INV-INV-006 | An EXPIRED or BLOCKED lot contributes zero available quantity. |
| INV-INV-007 | Every valuation layer's remaining quantity is non-negative and every issue is fully costed. |
| INV-INV-008 | Inventory value = sum of open valuation layer values for FIFO, or quantity × weighted average for WAV, or quantity × standard cost for STANDARD. |
| INV-INV-009 | A landed-cost allocation is applied once and its total equals the source determination amount. |
| INV-INV-010 | A posted count variance equals counted quantity minus ledger quantity at the count cut-off. |
| INV-INV-011 | A posted stock move and a posted stock ledger entry are immutable. |
| INV-INV-012 | A closed inventory period contains no uncosted move, negative stock exception, or unreconciled difference. |
| INV-INV-013 | Consignment stock owned by a supplier is excluded from inventory value until consumption. |
| INV-INV-014 | A drop-ship movement has no on-hand quantity but has a cost and a COGS effect. |
| INV-INV-015 | Every report total reconciles to the stock ledger and, for value, to the GNL inventory account. |
| INV-INV-016 | Every tenant-scoped record begins its primary key with `tenant_id`; every business quantity and value is an exact decimal stored as `NUMERIC`. |

---

## 3. Functional Requirements

### 3.1 Item, Warehouse, and Stock Policy

#### INV-FR-001 — Create a stock item

- **Priority:** Must
- **Actors:** Inventory Manager
- **Statement:** The module shall create a stock item with a unique SKU, name, item type, base unit of
  measure, tracking mode, valuation method, shelf-life policy, and status before any stock move can
  reference it.
- **Preconditions:** The base unit is configured; the item does not already exist.
- **Trigger:** New product introduction or stock-keeping approval.
- **Outcome:** A `StockItem` in `DRAFT` or `ACTIVE` with an immutable item identifier and SKU.
- **Rules:** INV-BR-001, INV-BR-030
- **Acceptance criteria:**
  1. Given a new item with SKU `SKU-1001`, base unit `EA`, tracking `LOT`, and valuation `FIFO`, when
     created, then the item is `DRAFT` and carries those attributes.
  2. Given an existing SKU in the same tenant, when another item is created with that SKU, then the
     module rejects it with INV-E-001.
  3. Given a `STANDARD` valuation item without a standard cost, when activated, then the module
     rejects activation with INV-E-018.

#### INV-FR-002 — Maintain unit-of-measure conversions

- **Priority:** Must
- **Actors:** Inventory Manager
- **Statement:** The module shall record an exact conversion factor between an alternate unit and the
  item's base unit, with a rounding scale, and shall convert every quantity to the base unit before
  posting it to the stock ledger.
- **Preconditions:** The item exists and is not obsolete.
- **Trigger:** Purchase, sale, or handling in a unit different from the base unit.
- **Outcome:** An active `UomConversion`; converted quantities are exact decimals.
- **Rules:** INV-BR-002, INV-BR-001
- **Acceptance criteria:**
  1. Given a base unit of `EA` and a purchase unit of `BOX` with factor `12`, when 5 boxes are
     received, then the ledger quantity is `60.000000 EA`.
  2. Given a conversion factor of zero or a circular conversion, when saved, then the module rejects
     it with INV-E-002.
  3. Given a conversion with factor `0.333333`, when a quantity of 3 is converted, then the result is
     rounded once to the configured scale and the rounding is recorded.

#### INV-FR-003 — Create a warehouse and storage locations

- **Priority:** Must
- **Actors:** Inventory Manager, Warehouse Supervisor
- **Statement:** The module shall create a warehouse for one legal entity with a unique code, country,
  warehouse type, negative-stock policy, and status, and shall create storage locations of type
  receiving, storage, picking, staging, shipping, quarantine, damaged, or transit inside it.
- **Preconditions:** The legal entity exists; the warehouse code is not used.
- **Trigger:** New site, new zone, or warehouse reconfiguration.
- **Outcome:** A `Warehouse` and one or more `StorageLocation` records.
- **Rules:** INV-BR-003
- **Acceptance criteria:**
  1. Given a distribution warehouse `DXB-01` in the UAE with locations `RECV`, `A-01`, and `SHIP`,
     when created, then each location belongs to `DXB-01` and has its location type.
  2. Given a duplicate warehouse code in the same tenant, when saved, then the module rejects it with
     INV-E-003.
  3. Given a blocked location, when a put-away is attempted, then the module rejects the move with
     INV-E-004.

#### INV-FR-004 — Set an item-warehouse stock policy

- **Priority:** Must
- **Actors:** Inventory Manager
- **Statement:** The module shall record an effective-dated item-warehouse policy for negative stock,
  reservation behaviour, default put-away location, and label or barcode requirement, and shall apply
  the most specific active policy at the time of the move.
- **Preconditions:** The item and warehouse are active.
- **Trigger:** Item stocking at a new warehouse or a policy change.
- **Outcome:** An active policy used by every move for that item and warehouse.
- **Rules:** INV-BR-004, INV-BR-014
- **Acceptance criteria:**
  1. Given a warehouse policy of `BLOCK` and an item policy of `INHERIT`, when stock would go
     negative, then the module rejects the move with INV-E-009 or INV-E-010.
  2. Given two overlapping policies for the same item and warehouse, when the second is saved, then
     the module rejects it with INV-E-044 unless the first is end-dated.
  3. Given a policy effective from 2026-12-01, when a move is posted on 2026-11-30, then the prior
     policy applies.

#### INV-FR-005 — Define a reorder rule

- **Priority:** Should
- **Actors:** Inventory Manager, Purchasing Officer
- **Statement:** The module shall define a reorder rule per item and warehouse with a method, reorder
  point, safety stock, minimum order quantity, maximum stock, order multiple, and lead time, and shall
  calculate the suggested order quantity when the available quantity falls at or below the reorder
  point.
- **Preconditions:** The item and warehouse are active.
- **Trigger:** Reorder review or available quantity crossing the reorder point.
- **Outcome:** A `ReorderRule` and a replenishment suggestion; no purchase order is created by INV.
- **Rules:** INV-BR-005, INV-CALC-007
- **Acceptance criteria:**
  1. Given average daily demand 20, lead time 10 days, and safety stock 50, when the rule is
     calculated, then the reorder point is 250.
  2. Given available 120, maximum stock 500, and order multiple 10, when replenishment is suggested,
     then the suggested order quantity is 380.
  3. Given a reorder point below safety stock, when saved, then the module rejects the rule with
     INV-E-036.

### 3.2 Receipts and Put-away

#### INV-FR-006 — Receive goods against a purchase receipt request

- **Priority:** Must
- **Actors:** Warehouse Operator, Warehouse Supervisor, Purchasing Officer
- **Statement:** The module shall receive goods against an approved purchase receipt request,
  recording the source order and line, supplier, item, ordered and received quantity, unit of measure,
  lot or serial, receiving location, and receipt date.
- **Preconditions:** The purchase receipt request is approved; the item is active; the destination
  warehouse is active.
- **Trigger:** Supplier delivery at the receiving location.
- **Outcome:** A `StockDocument` of type `RECEIPT` in `IN_PROGRESS` or `POSTED` with receipt moves and
  a GR/IR valuation journal on posting.
- **Rules:** INV-BR-006, INV-BR-007, INV-BR-029
- **Interfaces:** EXT-INV-PUR-01, EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given an approved request for 100 units of `SKU-1001` at 10.00 USD, when 100 units are received,
     then 100 units are on hand and a journal debits inventory 1,000.00 USD and credits GR/IR clearing
     1,000.00 USD.
  2. Given a received quantity above the ordered quantity plus the over-receipt tolerance, when
     receipt is submitted, then the module requires over-receipt approval or rejects with INV-E-043.
  3. Given the same receipt reference submitted twice, when the second submission is attempted, then
     the module rejects it with INV-E-040 and does not duplicate stock.

#### INV-FR-007 — Receive goods without a purchase order

- **Priority:** Should
- **Actors:** Warehouse Supervisor, Inventory Manager
- **Statement:** The module shall record a blind receipt without a purchase order only when the
  tenant permits it, with a reason, supplier reference, evidence, and approval, and shall mark the
  receipt as unmatched until a purchase or cost reference is supplied.
- **Preconditions:** Blind receipts are enabled; the approver is authorized.
- **Trigger:** Urgent delivery, sample, or supplier documentation gap.
- **Outcome:** A receipt in `POSTED` status with `source_type = MANUAL` and an unmatched flag; cost is
  taken from the declared value or the item's last known cost.
- **Rules:** INV-BR-006, INV-BR-029, INV-BR-042
- **Acceptance criteria:**
  1. Given blind receipts enabled and an approved reason, when 10 units are received with a declared
     value of 25.00 USD each, then the receipt posts at 250.00 USD and is flagged unmatched.
  2. Given blind receipts disabled, when a receipt without a purchase reference is submitted, then
     the module rejects it with INV-E-045.
  3. Given a blind receipt whose approver is the same actor who entered it, when approved, then the
     module rejects it with INV-E-030.

#### INV-FR-008 — Put away received stock

- **Priority:** Must
- **Actors:** Warehouse Operator, Warehouse Supervisor
- **Statement:** The module shall move received stock from a receiving location to an active storage,
  picking, quarantine, or staging location, recording the item, quantity, lot or serial, source, and
  destination.
- **Preconditions:** The receipt is posted or in progress; the destination location is active.
- **Trigger:** Put-away instruction or directed put-away.
- **Outcome:** A transfer stock move from receiving to the destination and matching ledger entries.
- **Rules:** INV-BR-008, INV-BR-016
- **Acceptance criteria:**
  1. Given 100 units in `RECV`, when 100 units are put away to `A-01`, then `RECV` shows zero and
     `A-01` shows 100.
  2. Given a closed or blocked destination, when put-away is submitted, then the module rejects it
     with INV-E-004.
  3. Given a lot-tracked item, when put-away is submitted without a lot, then the module rejects it
     with INV-E-005.

#### INV-FR-009 — Receive consignment stock

- **Priority:** Should
- **Actors:** Warehouse Supervisor, Inventory Manager, ACP Specialist
- **Statement:** The module shall receive supplier-owned consignment stock into a consignment
  warehouse or location, record the ownership and agreement, exclude it from inventory value, and
  transfer ownership only when the configured settlement trigger occurs.
- **Preconditions:** An active consignment agreement exists for the supplier, item, and warehouse.
- **Trigger:** Supplier delivery under a consignment agreement.
- **Outcome:** Consignment stock is on hand and blocked from owned value; consumption creates an
  ownership-transfer move and a settlement evidence record.
- **Rules:** INV-BR-009, INV-BR-044
- **Interfaces:** EXT-INV-ACP-01
- **Acceptance criteria:**
  1. Given 200 consignment units at 8.00 USD owned by the supplier, when received, then quantity is on
     hand but inventory value increases by 0.00 USD.
  2. Given consumption of 50 consignment units, when posted, then ownership transfers, cost of
     400.00 USD is recognized, and settlement evidence is created.
  3. Given a receipt against an agreement whose supplier does not match the receipt supplier, when
     posted, then the module rejects it with INV-E-023.

### 3.3 Reservations, Availability, and Issues

#### INV-FR-010 — Reserve stock for demand

- **Priority:** Must
- **Actors:** Sales Administrator, Warehouse Supervisor, Inventory Controller
- **Statement:** The module shall reserve available stock for an approved sales, transfer, issue, or
  cross-dock demand, allocating by priority and then by FEFO where the item is expiry-tracked, shall
  create one reservation per allocated lot, and shall reduce available stock by the reserved quantity.
- **Preconditions:** The demand is approved; the item and warehouse are active; the quantity is
  positive.
- **Trigger:** Sales order confirmation, delivery request, or internal demand approval.
- **Outcome:** A `Reservation` in `ALLOCATED` or `OPEN`; ATP is reduced.
- **Rules:** INV-BR-010, INV-BR-027, INV-CALC-001
- **Interfaces:** EXT-INV-SAL-01
- **Acceptance criteria:**
  1. Given available 350 and a demand for 120, when reserved, then the reservation is `ALLOCATED` for
     120 and available becomes 230.
  2. Given two lots expiring 2027-01-31 and 2027-03-31, when 60 units are reserved, then the earlier
     expiry lot is allocated first.
  3. Given a demand for 400 against available 350 under `BLOCK`, when reserved, then the module rejects
     it with INV-E-011.

#### INV-FR-011 — Calculate availability and ATP

- **Priority:** Must
- **Actors:** Sales Administrator, Inventory Controller, Warehouse Supervisor
- **Statement:** The module shall calculate on hand, reserved, blocked, available, confirmed inbound,
  safety stock, and ATP for an item and warehouse as of a date, and shall expose the components so
  that a user can explain the result.
- **Preconditions:** Posted stock ledger entries and active reservations exist.
- **Trigger:** Availability inquiry, reservation, or replenishment review.
- **Outcome:** An ATP result with its components and as-of timestamp.
- **Rules:** INV-BR-011, INV-CALC-001
- **Acceptance criteria:**
  1. Given on hand 500, reserved 120, blocked 30, confirmed inbound 100 within the horizon, and safety
     stock 50, when ATP is calculated, then ATP is 400.
  2. Given a lot in quarantine for 30 units, when ATP is calculated, then those 30 units are excluded
     from available.
  3. Given confirmed inbound dated after the ATP horizon, when ATP is calculated, then that inbound is
     excluded and the exclusion is shown.

#### INV-FR-012 — Release or expire a reservation

- **Priority:** Must
- **Actors:** Sales Administrator, Inventory Controller
- **Statement:** The module shall release a reservation on demand cancellation or fulfilment, and
  shall expire a reservation when its expiry time passes, returning the quantity to available stock
  and publishing the release.
- **Preconditions:** The reservation is `OPEN`, `ALLOCATED`, or `PARTIALLY_FULFILLED`.
- **Trigger:** Demand cancellation, full issue, or expiry time.
- **Outcome:** A `CANCELLED`, `FULFILLED`, or `EXPIRED` reservation; available stock increases by the
  released quantity.
- **Rules:** INV-BR-012
- **Interfaces:** EXT-INV-SAL-01
- **Acceptance criteria:**
  1. Given an allocated reservation for 120, when the sales demand is cancelled, then 120 returns to
     available and the reservation is `CANCELLED`.
  2. Given an allocated reservation that passes its expiry time, when the expiry process runs, then
     the reservation is `EXPIRED` and an `evt.inv.reservation.released` event is published.
  3. Given a fulfilled reservation, when release is requested, then the module rejects the action with
     INV-E-027.

#### INV-FR-013 — Issue stock to a cost object

- **Priority:** Must
- **Actors:** Warehouse Operator, Warehouse Supervisor, Cost Accountant
- **Statement:** The module shall issue stock for a delivery, internal consumption, project, or scrap
  with a demand reference, cost object, quantity, lot or serial, and reason where required, and shall
  recognize the cost of the issue.
- **Preconditions:** Available stock exists or the negative-stock policy permits the issue; the cost
  object is valid.
- **Trigger:** Picking confirmation, consumption request, or scrap approval.
- **Outcome:** An `ISSUE` stock document in `POSTED` status, a COGS or consumption journal, and a
  reduced on-hand quantity.
- **Rules:** INV-BR-013, INV-BR-031
- **Interfaces:** EXT-INV-GNL-01, EXT-INV-ACR-01
- **Acceptance criteria:**
  1. Given 60 units issued from FIFO layers of 40 at 10.00 USD and 20 at 12.00 USD, when posted, then
     the issue cost is 640.00 USD and a journal debits COGS 640.00 USD and credits inventory 640.00
     USD.
  2. Given an issue without a cost object where the tenant requires one, when submitted, then the
     module rejects it with INV-E-048.
  3. Given a serial-tracked item, when the issue quantity does not equal the number of serials, then
     the module rejects it with INV-E-034.

#### INV-FR-014 — Enforce the negative-stock policy

- **Priority:** Must
- **Actors:** Inventory Controller, Warehouse Supervisor, Inventory Manager
- **Statement:** The module shall prevent a stock move that would make on-hand quantity negative when
  the applicable policy is `BLOCK`, shall require an authorized approval when the policy is `APPROVAL`,
  and shall permit a negative balance with a reconciliation flag when the policy is `ALLOW`.
- **Preconditions:** A stock move is being confirmed or posted.
- **Trigger:** Issue, transfer, or adjustment that exceeds on-hand quantity.
- **Outcome:** Blocked move, approved negative move, or allowed negative move with an exception case.
- **Rules:** INV-BR-014, INV-BR-037
- **Acceptance criteria:**
  1. Given on hand 20 and a request for 25 under `BLOCK`, when submitted, then the module rejects it
     with INV-E-009 or INV-E-010.
  2. Given the same request under `APPROVAL` with an authorized approval, when posted, then on hand is
     −5 and an exception case is opened.
  3. Given a negative balance at period close under a policy that forbids it, when close is attempted,
     then the module blocks the close with INV-E-037.

#### INV-FR-015 — Pick and stage an outbound delivery

- **Priority:** Must
- **Actors:** Warehouse Operator, Warehouse Supervisor
- **Statement:** The module shall pick reserved stock from its allocated location and lot, confirm the
  picked quantity and serials, and stage it for shipping without posting the issue until dispatch.
- **Preconditions:** The reservation is `ALLOCATED`; the pick location is active.
- **Trigger:** Pick list release or delivery scheduling.
- **Outcome:** Moves in `PICKED` and `STAGED`; on hand remains in stock until dispatch.
- **Rules:** INV-BR-015, INV-BR-016
- **Interfaces:** EXT-INV-SAL-01
- **Acceptance criteria:**
  1. Given a reservation for 120 units, when 120 are picked and staged, then the move is `STAGED` and
     on hand is unchanged until dispatch.
  2. Given a pick of 100 against a reservation of 120, when staged, then the reservation becomes
     `PARTIALLY_FULFILLED` with 20 remaining.
  3. Given a pick from a lot other than the allocated lot without a substitution approval, when
     confirmed, then the module rejects it with INV-E-027.

### 3.4 Transfers, Cross-dock, and Drop-ship

#### INV-FR-016 — Transfer stock within a warehouse

- **Priority:** Must
- **Actors:** Warehouse Operator, Warehouse Supervisor
- **Statement:** The module shall transfer stock between two active locations in the same warehouse as
  one balanced movement, recording the source, destination, item, quantity, lot or serial, and reason.
- **Preconditions:** Source quantity is available; both locations belong to the same warehouse.
- **Trigger:** Replenishment, consolidation, or location correction.
- **Outcome:** One `TRANSFER` move with a transfer-out and transfer-in ledger effect at the same cost.
- **Rules:** INV-BR-016, INV-BR-035
- **Acceptance criteria:**
  1. Given 40 units in `A-01`, when transferred to `B-02`, then `A-01` decreases by 40 and `B-02`
     increases by 40 at the same unit cost.
  2. Given the same source and destination, when submitted, then the module rejects it with INV-E-013.
  3. Given a lot-tracked item, when the transfer posts, then both ledger entries carry the same lot and
     the serial or lot history shows the new location.

#### INV-FR-017 — Transfer stock between warehouses

- **Priority:** Must
- **Actors:** Warehouse Supervisor, Inventory Controller
- **Statement:** The module shall transfer stock between warehouses through an in-transit location,
  recognize the movement out of the source warehouse, hold it in transit, and receive it into the
  destination warehouse only on destination confirmation.
- **Preconditions:** Both warehouses are active; the transfer is approved; the item is permitted in
  both warehouses.
- **Trigger:** Inter-warehouse replenishment or stock rebalancing.
- **Outcome:** A transfer document with `IN_TRANSIT` status, transit ledger balance, and destination
  receipt; any quantity difference is investigated.
- **Rules:** INV-BR-017, INV-BR-035
- **Acceptance criteria:**
  1. Given 100 units dispatched from `DXB-01`, when the truck leaves, then source on hand falls by 100
     and transit stock is 100.
  2. Given 100 units dispatched and 98 received, when the destination confirms, then 2 units remain in
     transit and the module opens a shortage case with INV-E-035.
  3. Given a transfer received into a closed warehouse, when confirmed, then the module rejects it with
     INV-E-033.

#### INV-FR-018 — Cross-dock a receipt to demand

- **Priority:** Should
- **Actors:** Warehouse Supervisor, Sales Administrator
- **Statement:** The module shall cross-dock received stock to an existing demand within the
  configured cross-dock window, moving it from receiving to staging and then to issue without
  put-away, while preserving receipt and demand traceability.
- **Preconditions:** A receipt and an allocated demand exist for the same item; the window is open.
- **Trigger:** Receipt that matches an open demand.
- **Outcome:** Linked receipt, staging transfer, and issue moves; no long-term storage balance.
- **Rules:** INV-BR-018, INV-BR-027
- **Acceptance criteria:**
  1. Given a receipt of 50 units and a demand for 50 units within 24 hours, when cross-docked, then
     the units move receiving → staging → issue and storage on hand remains zero.
  2. Given a cross-dock quantity of 48 against a receipt of 50, when confirmed, then 2 units remain in
     receiving and the module raises INV-E-025.
  3. Given a receipt outside the cross-dock window, when cross-dock is requested, then the module
     rejects it with INV-E-025.

#### INV-FR-019 — Drop-ship a customer delivery

- **Priority:** Should
- **Actors:** Sales Administrator, Purchasing Officer, Cost Accountant
- **Statement:** The module shall record a drop-ship delivery that passes directly from the supplier
  to the customer, with the linked purchase and sales references, cost, currency, and delivery date, using the
  configured drop-ship costing basis, without creating on-hand stock.
- **Preconditions:** The purchase and sales references are approved; the item is drop-ship enabled.
- **Trigger:** Supplier shipment notification or customer delivery confirmation.
- **Outcome:** A drop-ship stock document in `POSTED` status with zero on-hand effect, a cost of goods
  sold effect, and delivery evidence.
- **Rules:** INV-BR-019, INV-BR-029
- **Interfaces:** EXT-INV-PUR-01, EXT-INV-ACR-01
- **Acceptance criteria:**
  1. Given a drop-ship of 10 units at a purchase cost of 40.00 USD each, when posted, then on hand is
     unchanged and COGS is 400.00 USD.
  2. Given a drop-ship without a purchase reference, when submitted, then the module rejects it with
     INV-E-024.
  3. Given a drop-ship whose cost cannot be determined, when posting is attempted, then the module
     rejects it with INV-E-041.

### 3.5 Stock Counts and Adjustments

#### INV-FR-020 — Create a stock count

- **Priority:** Must
- **Actors:** Inventory Controller, Warehouse Supervisor
- **Statement:** The module shall create a full, zone, item, or lot stock count for an active
  warehouse, with a count date, optional stock freeze, blind-count setting, and count lines, and shall
  calculate the ledger quantity at the count cut-off.
- **Preconditions:** The warehouse is active; no overlapping count is open for the same scope.
- **Trigger:** Scheduled cycle count, year-end count, or investigation.
- **Outcome:** A `StockCount` in `DRAFT` or `COUNTING` with lines and a frozen cut-off quantity where
  freeze is enabled.
- **Rules:** INV-BR-020, INV-BR-022
- **Acceptance criteria:**
  1. Given a zone count of 25 lines in `A-01`, when created with freeze, then the count records a frozen
     ledger quantity for all 25 lines and no move can change those locations until the count posts.
  2. Given a blind count, when the counter opens the count, then the ledger quantity is not shown.
  3. Given a second full count for the same warehouse while one is open, when created, then the module
     rejects it with INV-E-046.

#### INV-FR-021 — Capture count quantities and recount

- **Priority:** Must
- **Actors:** Warehouse Operator, Inventory Controller
- **Statement:** The module shall capture the counted quantity for each count line, including lot and
  serial detail, calculate the variance against the frozen ledger quantity, and require a recount when
  the absolute variance value exceeds the configured tolerance.
- **Preconditions:** The count is `COUNTING`; the counter is assigned.
- **Trigger:** Physical counting or a variance requiring recount.
- **Outcome:** Counted lines with variance quantity and value; a recount round where required.
- **Rules:** INV-BR-021, INV-CALC-006
- **Acceptance criteria:**
  1. Given a system quantity of 100 and a counted quantity of 97 at 12.50 USD, when saved, then the
     variance is −3 units and −37.50 USD and, being below the 100.00 USD tolerance, no recount is
     required.
  2. Given a variance value of 1,250.00 USD against a 100.00 USD tolerance, when submitted, then a
     recount is required before review.
  3. Given a blind count, when the counter records 97, then the ledger quantity is not revealed and
     only the variance workflow sees it.

#### INV-FR-022 — Review and approve count variances

- **Priority:** Must
- **Actors:** Inventory Controller, Inventory Manager, Financial Controller
- **Statement:** The module shall calculate the total variance value, require an explanation for every
  line above tolerance, route the count to the configured approval level, and prohibit the actor who
  counted or prepared the count from approving it.
- **Preconditions:** The count is `COUNTED` or `REVIEW`.
- **Trigger:** Variance review or approval request.
- **Outcome:** A `StockCount` in `APPROVED` or returned to `COUNTING`, with approval evidence.
- **Rules:** INV-BR-022, INV-BR-020
- **Acceptance criteria:**
  1. Given a total variance of −1,250.00 USD and an approval threshold of 1,000.00 USD, when approved,
     then the Inventory Manager approval is recorded before posting.
  2. Given the preparer is also the approver above the threshold, when approval is attempted, then the
     module rejects it with INV-E-030.
  3. Given a variance line without an explanation above tolerance, when review is submitted, then the
     module rejects it with INV-E-014.

#### INV-FR-023 — Post a count variance

- **Priority:** Must
- **Actors:** Inventory Controller, Cost Accountant
- **Statement:** The module shall post an approved count variance as adjustment moves at the item's
  valuation cost, producing ledger entries and a balanced journal for each adjustment move, and shall
  reject a second posting of the same count.
- **Preconditions:** The count is `APPROVED`; the inventory period is open.
- **Trigger:** Count posting.
- **Outcome:** Adjustment moves, stock ledger entries, and a journal to the adjustment gain or loss
  purpose; the count becomes `POSTED`.
- **Rules:** INV-BR-023, INV-BR-031, INV-BR-035
- **Interfaces:** EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given a shortage of 3 units at 12.50 USD, when posted, then the journal debits adjustment loss
     37.50 USD and credits inventory 37.50 USD.
  2. Given a surplus of 2 units at 12.50 USD, when posted, then the journal debits inventory 25.00 USD
     and credits adjustment gain 25.00 USD.
  3. Given an already posted count, when posting is requested again, then the module rejects it with
     INV-E-015.

#### INV-FR-024 — Record a manual adjustment or scrap

- **Priority:** Must
- **Actors:** Warehouse Supervisor, Inventory Manager, Cost Accountant
- **Statement:** The module shall record a manual quantity adjustment or scrap with an item, location,
  quantity, reason code, evidence, and approval, and shall post the value effect at the item's
  valuation cost.
- **Preconditions:** The location is active; the reason code is configured; approval is obtained above
  the threshold.
- **Trigger:** Damage, loss, obsolescence, sample, or correction.
- **Outcome:** An `ADJUSTMENT` stock document in `POSTED` status and a valuation journal.
- **Rules:** INV-BR-024, INV-BR-023
- **Interfaces:** EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given 5 damaged units at 12.50 USD, when scrapped with approval, then the journal debits scrap
     expense 62.50 USD and credits inventory 62.50 USD.
  2. Given an adjustment without a reason code, when submitted, then the module rejects it with
     INV-E-039.
  3. Given an adjustment above the approval threshold entered by the same actor who approves it, when
     approved, then the module rejects it with INV-E-030.

### 3.6 Lot, Serial, and Expiry

#### INV-FR-025 — Assign a lot and expiry on receipt

- **Priority:** Must
- **Actors:** Warehouse Operator, Warehouse Supervisor
- **Statement:** The module shall assign or capture a lot number, manufacture date, expiry date,
  supplier lot, and certificate reference on receipt of a lot-tracked item, and shall derive the
  expiry date from the shelf life when the supplier does not state one.
- **Preconditions:** The item tracking mode is `LOT`; the receipt line is open.
- **Trigger:** Receipt of a lot-tracked item.
- **Outcome:** A `Lot` linked to the receipt move, with expiry and status.
- **Rules:** INV-BR-025, INV-BR-027
- **Acceptance criteria:**
  1. Given a receipt on 2026-12-01 of an item with a 180-day shelf life and no supplier expiry, when
     the lot is created, then the expiry date is 2027-05-30.
  2. Given a lot number already used for the same item, when a new lot is created with it, then the
     module rejects it with INV-E-005; the operator selects the existing lot to continue it.
  3. Given an expiry date earlier than the manufacture date, when saved, then the module rejects it
     with INV-E-007.

#### INV-FR-026 — Assign and validate serial numbers

- **Priority:** Must
- **Actors:** Warehouse Operator, Warehouse Supervisor
- **Statement:** The module shall capture one unique serial number per unit for a serial-tracked item,
  verify that the serial quantity equals the move quantity, and maintain the serial status through
  receipt, reservation, delivery, return, quarantine, and scrap.
- **Preconditions:** The item tracking mode is `SERIAL`; the move quantity is known.
- **Trigger:** Receipt, issue, return, or scrap of a serial-tracked item.
- **Outcome:** `SerialNumber` records linked to the move; status consistent with the last move.
- **Rules:** INV-BR-026, INV-BR-025
- **Acceptance criteria:**
  1. Given a receipt of 3 units, when 3 unique serial numbers are captured, then 3 serials are
     `IN_STOCK` with a receipt move to the receiving location.
  2. Given a receipt of 3 units with only 2 serial numbers, when submitted, then the module rejects it
     with INV-E-034.
  3. Given a serial number already registered for the item, when captured again, then the module
     rejects it with INV-E-006.

#### INV-FR-027 — Allocate by FEFO and block expired stock

- **Priority:** Must
- **Actors:** Warehouse Operator, Inventory Controller
- **Statement:** The module shall allocate expiry-tracked stock by earliest expiry first, exclude
  expired, blocked, and quarantine lots from allocation, and permit a later-expiry override only with a
  recorded reason and approval.
- **Preconditions:** Available lots exist for the item and warehouse.
- **Trigger:** Reservation, pick, or issue of an expiry-tracked item.
- **Outcome:** Allocation from the earliest valid expiry lot, or an approved override.
- **Rules:** INV-BR-027, INV-BR-012
- **Acceptance criteria:**
  1. Given lots expiring 2027-01-31 and 2027-03-31, when 60 units are allocated, then the January lot
     is consumed first.
  2. Given an expired lot with 40 units, when allocation runs, then those 40 units are excluded and a
     request that can only be met from that lot fails with INV-E-007.
  3. Given an approved later-expiry override with a reason, when allocated, then the override, actor,
     and reason are recorded in the allocation evidence.

#### INV-FR-028 — Trace lot and serial genealogy

- **Priority:** Must
- **Actors:** Inventory Controller, Internal Auditor, Quality Inspector
- **Statement:** The module shall trace a lot or serial forward to every issue, delivery, customer,
  and return, and backward to every receipt, supplier, purchase reference, and put-away, using the
  stock ledger and move history.
- **Preconditions:** The lot or serial exists and has posted moves.
- **Trigger:** Recall, customer complaint, audit sample, or quality investigation.
- **Outcome:** A forward and backward trace with document references, quantities, dates, and status.
- **Rules:** INV-BR-028, INV-BR-035
- **Acceptance criteria:**
  1. Given a lot received from supplier `SUP-7` and issued to customers `C-1` and `C-2`, when traced
     forward, then both deliveries and their quantities are returned.
  2. Given a serial delivered and later returned, when traced, then the receipt, delivery, return, and
     current location are shown in sequence.
  3. Given an unknown serial number, when traced, then the module rejects the inquiry with INV-E-008.

### 3.7 Valuation and Landed Cost

#### INV-FR-029 — Value a receipt

- **Priority:** Must
- **Actors:** Cost Accountant, Warehouse Supervisor
- **Statement:** The module shall value a receipt at its purchase cost, add any allocated landed cost
  when the determination is applied, and shall apply the item's valuation method: create a FIFO layer,
  recalculate the weighted average, or value at standard cost and record the purchase price variance.
- **Preconditions:** The receipt move is valid; the item has a valuation method and a cost.
- **Trigger:** Receipt posting.
- **Outcome:** A valuation layer, updated weighted average, or standard-cost valuation with variance,
  and an inventory journal.
- **Rules:** INV-BR-029, INV-BR-030, INV-CALC-002, INV-CALC-004
- **Interfaces:** EXT-INV-GNL-01, EXT-INV-GEC-01
- **Acceptance criteria:**
  1. Given a FIFO receipt of 100 units at 10.00 USD, when posted, then one layer of 100 units at
     10.000000 USD and an inventory value of 1,000.00 USD exist.
  2. Given an opening balance of 100 units at 12.345678 USD, a receipt of 50 units at 13.333333 USD,
     and landed cost of 10.00 USD, when the weighted average is recalculated, then the new average is
     12.741600 USD and the value is 1,911.24 USD.
  3. Given a standard cost of 10.00 USD, an invoice cost of 10.50 USD, and 100 units, when the receipt
     is valued, then inventory is 1,000.00 USD and an unfavorable price variance of 50.00 USD is
     recorded.

#### INV-FR-030 — Value an issue and recognize cost

- **Priority:** Must
- **Actors:** Cost Accountant, Warehouse Supervisor
- **Statement:** The module shall value every issue by consuming FIFO layers, applying the weighted
  average, or applying the standard cost, and shall recognize the cost as cost of goods sold,
  consumption expense, or scrap expense according to the issue reason.
- **Preconditions:** The issue move is valid; the item has available stock or an approved negative
  position.
- **Trigger:** Issue posting.
- **Outcome:** A costed issue, consumed layers or reduced average, and a balanced cost journal.
- **Rules:** INV-BR-031, INV-BR-030, INV-CALC-003
- **Interfaces:** EXT-INV-GNL-01, EXT-INV-ACR-01
- **Acceptance criteria:**
  1. Given FIFO layers of 100 units at 10.00 USD and 100 units at 12.00 USD, when 150 units are
     issued, then the cost is 1,600.00 USD and the remaining layer is 50 units at 12.00 USD.
  2. Given a weighted average of 12.741600 USD, when 10 units are issued, then the cost is 127.42 USD
     after rounding to the currency minor unit.
  3. Given no open FIFO layer for an issue, when posting is attempted, then the module rejects it with
     INV-E-017.

#### INV-FR-031 — Apply a standard-cost revaluation

- **Priority:** Should
- **Actors:** Cost Accountant, Financial Controller
- **Statement:** The module shall revalue the on-hand quantity of a standard-cost item when its
  standard cost changes, with an effective date, approval, value delta, a value-only stock ledger entry,
  and a journal to the inventory revaluation reserve.
- **Preconditions:** The item uses `STANDARD`; the new standard cost is non-negative; the period is
  open.
- **Trigger:** Annual standard-cost review or a material cost change.
- **Outcome:** A `CostRevaluation` in `POSTED` status, a value-only stock ledger entry, and an
  inventory revaluation journal.
- **Rules:** INV-BR-032, INV-CALC-004, INV-BR-035
- **Interfaces:** EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given 500 units at an old standard of 10.00 USD and a new standard of 11.00 USD, when revalued,
     then inventory increases by 500.00 USD and the revaluation reserve is credited 500.00 USD.
  2. Given the same 500 units at a new standard of 9.00 USD, when revalued, then inventory decreases
     by 500.00 USD and the reserve is debited 500.00 USD.
  3. Given a negative new standard cost, when submitted, then the module rejects it with INV-E-038.

#### INV-FR-032 — Consume a landed-cost determination

- **Priority:** Must
- **Actors:** Customs and Trade Specialist, Cost Accountant
- **Statement:** The module shall consume a GEC landed-cost determination for a receipt, validate its
  currency, cost type, basis, and amount, allocate it across the receipt lines, update FIFO layers, the
  weighted average, or the standard-cost inventory value, and post the inventory value increase
  exactly once.
- **Preconditions:** The receipt is posted; the period is open; the receipt has no applied allocation
  with the same determination reference.
- **Trigger:** GEC determination or manual landed-cost entry.
- **Outcome:** An applied `LandedCostAllocation`, updated cost layers, a value-only stock ledger entry,
  and a balanced journal.
- **Rules:** INV-BR-033, INV-CALC-005, INV-BR-035
- **Interfaces:** EXT-INV-GEC-01, EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given a freight determination of 300.00 USD allocated equally across three receipt lines, when
     applied, then each line receives 100.00 USD and the total is 300.00 USD.
  2. Given the same determination reference applied twice, when the second application is attempted,
     then the module rejects it with INV-E-021.
  3. Given a determination dated into a closed inventory period, when applied, then the module rejects
     it with INV-E-022.

#### INV-FR-033 — Write down inventory to net realizable value

- **Priority:** Should
- **Actors:** Cost Accountant, Financial Controller
- **Statement:** The module shall compare inventory cost with net realizable value by item and
  warehouse, and shall post a write-down when cost exceeds net realizable value, with evidence,
  approval, and no quantity change.
- **Preconditions:** The item has on-hand quantity; NRV evidence exists; the period is open.
- **Trigger:** Period-end review, obsolescence review, or a price decline.
- **Outcome:** A `CostRevaluation` with reason `NRV_WRITE_DOWN`, a value-only stock ledger entry, and a
  balanced journal.
- **Rules:** INV-BR-034, INV-CALC-009, INV-BR-035
- **Interfaces:** EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given 100 units at cost 50.00 USD and an NRV of 45.00 USD, when written down, then 500.00 USD is
     debited to write-down expense and credited to inventory.
  2. Given an NRV of 55.00 USD against cost of 50.00 USD, when reviewed, then no write-down is posted
     and the inventory remains at cost.
  3. Given a write-down without NRV evidence, when submitted, then the module rejects it with
     INV-E-042.

#### INV-FR-034 — Reconcile the stock ledger to the general ledger

- **Priority:** Must
- **Actors:** Inventory Controller, Cost Accountant, Financial Controller
- **Statement:** The module shall reconcile, by legal entity, warehouse, and inventory account, the
  stock ledger quantity and value to the physical on-hand balance and to the GNL inventory balance,
  and shall open an investigation case for every difference above the zero or rounding tolerance.
- **Preconditions:** There are posted ledger entries and a GNL inventory balance for the period.
- **Trigger:** Period-end reconciliation or inventory inquiry.
- **Outcome:** A reconciliation result and, where needed, an open case with the difference.
- **Rules:** INV-BR-040, INV-BR-035
- **Interfaces:** EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given stock ledger value of 1,250,000.00 USD and GNL inventory of 1,249,980.00 USD, when
     reconciled, then the 20.00 USD difference is reported and a case is opened with INV-E-029.
  2. Given quantity ledger and physical on-hand both equal to 12,480 units, when reconciled, then the
     result is `RECONCILED`.
  3. Given an inventory journal missing from GNL, when reconciled, then the module reports INV-E-028
     and does not close the period.

### 3.8 Stock Ledger and Period Control

#### INV-FR-035 — Post stock ledger entries with the valuation journal

- **Priority:** Must
- **Actors:** Inventory Controller, Internal Auditor
- **Statement:** The module shall write one immutable, sequence-ordered stock ledger effect for every
  affected location when a move posts, together with its valuation journal, so that either both the
  ledger effect and the journal exist or neither does.
- **Preconditions:** The move is approved and costed; the period is open.
- **Trigger:** Move posting.
- **Outcome:** Balanced stock ledger entries and one valuation journal; no partial posting.
- **Rules:** INV-BR-035, INV-BR-031
- **Interfaces:** EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given a receipt of 100 units, when posted, then one quantity and value entry exists for the
     receiving location and the journal is present.
  2. Given an inter-warehouse transfer of 40 units, when dispatched, then a transfer-out entry and a
     matching transit entry exist and their net quantity is zero.
  3. Given a GNL rejection, when the move is posted, then no stock ledger entry is recorded and the
     move remains `VALUATION_PENDING` with INV-E-019.

#### INV-FR-036 — Reverse a posted stock document

- **Priority:** Must
- **Actors:** Inventory Manager, Financial Controller, Internal Auditor
- **Statement:** The module shall reverse a posted stock document by creating mirror moves and a
  reversal journal linked to the original, with a reason and an authorized approver, and shall never
  edit or delete the original ledger entries.
- **Preconditions:** The original is `POSTED` or `CLOSED`; the reversal period is open.
- **Trigger:** Erroneous receipt, cancellation, or correction.
- **Outcome:** A reversal document in `POSTED` status and mirror ledger and journal effects.
- **Rules:** INV-BR-036, INV-BR-035
- **Interfaces:** EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given a posted receipt of 100 units at 10.00 USD, when fully reversed, then on hand falls by 100
     and the journal debits GR/IR clearing 1,000.00 USD and credits inventory 1,000.00 USD.
  2. Given a reversal into a closed period, when submitted, then the module rejects it with INV-E-037.
  3. Given a document already reversed, when reversed again, then the module rejects it with INV-E-012.

#### INV-FR-037 — Close an inventory period

- **Priority:** Must
- **Actors:** Inventory Controller, Financial Controller
- **Statement:** The module shall close an inventory period only after cut-off, stock ledger to GNL
  reconciliation, cost completeness, negative-stock resolution, and count posting, and shall produce a
  roll-forward of quantity and value into the next period.
- **Preconditions:** The period is `RECONCILING`; all moves are costed.
- **Trigger:** Period-end close.
- **Outcome:** An `InventoryPeriod` in `CLOSED` status, reconciliation evidence, and next-period
  opening balances.
- **Rules:** INV-BR-037, INV-BR-040
- **Interfaces:** EXT-INV-GNL-01
- **Acceptance criteria:**
  1. Given a reconciled period with no open issue, when closed, then the period is `CLOSED` and the
     next period opens with the same quantity and value.
  2. Given an uncosted issue or an unresolved negative stock, when close is attempted, then the module
     blocks it with INV-E-049.
  3. Given a 20.00 USD unreconciled difference, when close is attempted, then the module blocks it
     with INV-E-028.

### 3.9 Barcode and Mobile Capture

#### INV-FR-038 — Capture a stock movement by barcode

- **Priority:** Should
- **Actors:** Warehouse Operator
- **Statement:** The module shall capture a receipt, put-away, pick, transfer, count, or adjustment
  from a scanned item, location, lot, or serial barcode in a recognized barcode format, validate that
  the scanned values match the expected item and location, and record the capture source as `BARCODE`.
- **Preconditions:** The barcode is mapped to a known item, location, lot, or serial; the move is open.
- **Trigger:** Barcode scan at the warehouse.
- **Outcome:** A move line populated from the scan with source `BARCODE`; duplicates are rejected.
- **Rules:** INV-BR-038, INV-BR-039
- **Acceptance criteria:**
  1. Given a scan of item `SKU-1001`, lot `L-77`, and location `A-01`, when 24 units are confirmed,
     then the move records those values and source `BARCODE`.
  2. Given an unrecognized barcode, when scanned, then the module rejects it with INV-E-026.
  3. Given the same item, location, and lot scanned twice within the duplicate window, when the second
     scan is confirmed, then the module rejects it with INV-E-020.

#### INV-FR-039 — Capture stock movements offline on a mobile device

- **Priority:** Should
- **Actors:** Warehouse Operator, Warehouse Supervisor
- **Statement:** The module shall queue stock captures made without connectivity, synchronize them in
  device sequence order when connectivity returns, apply the same validation as online capture, and
  make replay idempotent by capture identifier.
- **Preconditions:** Offline capture is enabled for the warehouse; the operator is authorized.
- **Trigger:** Loss of connectivity or deferred synchronization.
- **Outcome:** Synchronized moves with source `MOBILE`, an offline flag, a sequence, and a conflict
  report for any rejected capture.
- **Rules:** INV-BR-039, INV-BR-042
- **Acceptance criteria:**
  1. Given 20 queued captures, when synchronized, then 20 moves are recorded once with their original
     capture times.
  2. Given the same 20 captures replayed, when synchronized again, then no additional move or ledger
     entry is created and the result reports 20 duplicates.
  3. Given a capture for a location that became blocked while offline, when synchronized, then the
     move is rejected with INV-E-004 and appears in the conflict report.

### 3.10 Reporting and Interfaces

#### INV-FR-040 — Produce inventory reports

- **Priority:** Must
- **Actors:** Inventory Manager, Inventory Controller, Internal Auditor
- **Statement:** The module shall produce the reports defined in §8 with the stated grain, parameters,
  columns, totals, and drill-down targets, and every quantity total shall reconcile to the stock ledger
  and every value total to the inventory account.
- **Preconditions:** Posted data exists for the requested period and scope.
- **Trigger:** Operational review, period close, audit, or management inquiry.
- **Outcome:** A report result with its reconciliation status and as-of timestamp.
- **Rules:** INV-BR-040, INV-BR-035
- **Acceptance criteria:**
  1. Given stock on hand of 12,480 units in the stock ledger, when the on-hand report is run, then its
     total is 12,480 units.
  2. Given inventory value of 1,250,000.00 USD and a GNL balance of the same amount, when the
     valuation reconciliation report is run, then the difference is zero.
  3. Given a lot with three movements, when the traceability report is run, then all three movements
     and their document references appear.

#### INV-FR-041 — Publish inventory events

- **Priority:** Must
- **Actors:** Inventory Controller, Integration Owner
- **Statement:** The module shall publish the events in §7.4 once per committed business fact, with
  `tenant_id`, event identifier, version, occurrence time, ordering key, and the defined payload, after
  the stock ledger and valuation journal are recorded.
- **Preconditions:** The business fact is recorded.
- **Trigger:** Receipt, issue, transfer, adjustment, count, reservation, expiry, valuation, or reorder
  threshold.
- **Outcome:** A published event; duplicate publication is suppressed by the event identifier.
- **Rules:** INV-BR-041
- **Acceptance criteria:**
  1. Given a posted receipt, when the posting is accepted, then exactly one
     `evt.inv.receipt.posted` event is published with the receipt and journal references.
  2. Given a replay of the same source event, when publication is attempted again, then no second
     event is published and the original event identifier is returned.
  3. Given a posting that is abandoned after a failed validation, then no inventory event is published.

#### INV-FR-042 — Operate without sales, purchase, or landed-cost peers

- **Priority:** Must
- **Actors:** Inventory Manager, Warehouse Supervisor
- **Statement:** The module shall support manual receipt, reservation, issue, transfer, count, and
  landed-cost entry modes with the same validation and evidence as the peer interfaces, and shall mark
  every result created in a degraded mode.
- **Preconditions:** A peer interface is unavailable or not implemented.
- **Trigger:** Standalone operation or peer outage.
- **Outcome:** A complete stock and valuation result with `source_type = MANUAL` and a degraded-mode
  flag; the missing evidence is retained for later completion.
- **Rules:** INV-BR-042, INV-BR-006
- **Acceptance criteria:**
  1. Given no purchase interface, when a manual receipt of 50 units is posted with approval, then the
     stock and value effects are identical to an interface receipt and the source is `MANUAL`.
  2. Given no GEC interface, when a manual landed cost of 120.00 USD is entered with a reason, then it
     is allocated and journalized once.
  3. Given no sales interface, when a manual reservation for 30 units is created, then it follows the
     same availability, FEFO, and expiry rules.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| INV-BR-001 | A stock item has a unique SKU; tracking and valuation method are immutable after the first posted move. | Item | Save and first posting | INV-E-001 |
| INV-BR-002 | A unit conversion is exact, positive, non-circular, and resolves to the base unit; quantities are converted once before ledger posting. | Unit of measure | Save and posting | INV-E-002 |
| INV-BR-003 | Warehouse and location codes are unique in their scope; only an active location accepts a move. | Warehouse | Save and posting | INV-E-003, INV-E-004 |
| INV-BR-004 | One active item-warehouse policy applies on a date; the most specific policy overrides the warehouse or tenant default. | Policy | Save and posting | INV-E-044 |
| INV-BR-005 | A reorder rule has a valid reorder point, safety stock, order multiple, and lead time, and one active rule per item and warehouse. | Replenishment | Save | INV-E-036 |
| INV-BR-006 | A receipt requires an approved source reference, or an authorized blind receipt with reason and evidence. | Receipt | Submission | INV-E-040, INV-E-045 |
| INV-BR-007 | Receipt quantity may exceed the ordered quantity only within the configured over-receipt tolerance or with approval. | Receipt | Submission | INV-E-043 |
| INV-BR-008 | Received stock is put away to an active location; a blocked, closed, or wrong-type location is rejected. | Put-away | Posting | INV-E-004 |
| INV-BR-009 | Supplier-owned consignment stock is on hand but excluded from owned inventory value until ownership transfers. | Consignment | Posting | INV-E-023 |
| INV-BR-010 | A reservation is created only for an approved demand, a positive quantity, and an active item and warehouse. | Reservation | Allocation | INV-E-011, INV-E-032 |
| INV-BR-011 | ATP = available + confirmed inbound within the horizon − safety stock; blocked stock is excluded from available. | Availability | Inquiry and reservation | INV-E-011 |
| INV-BR-012 | A released, expired, or cancelled reservation returns its quantity to available stock exactly once. | Reservation | Release | INV-E-027 |
| INV-BR-013 | An issue requires a demand or cost object and a reason where the issue is scrap, sample, or internal consumption. | Issue | Submission | INV-E-039, INV-E-048, INV-E-032 |
| INV-BR-014 | Negative stock is blocked by default; approval is required under `APPROVAL`; `ALLOW` opens a reconciliation case. | Negative stock | Posting | INV-E-009, INV-E-010 |
| INV-BR-015 | Picking consumes a reservation and staging does not reduce on hand; the issue reduces on hand only at dispatch. | Outbound | Execution | INV-E-027 |
| INV-BR-016 | A location transfer is one balanced move; a warehouse transfer uses a transit location and the same unit cost. | Transfer | Posting | INV-E-013 |
| INV-BR-017 | Inter-warehouse stock is in transit until the destination confirms; a quantity difference is investigated. | Transfer | Posting | INV-E-035 |
| INV-BR-018 | Cross-dock is allowed only inside the configured window and only for a matched receipt and demand. | Cross-dock | Execution | INV-E-025 |
| INV-BR-019 | A drop-ship creates no on-hand quantity; it records cost, delivery evidence, and a COGS effect from the purchase reference. | Drop-ship | Posting | INV-E-024, INV-E-041 |
| INV-BR-020 | A count has one open scope, a cut-off quantity, and blind treatment where configured. | Count | Create and count | INV-E-046, INV-E-033 |
| INV-BR-021 | A variance above tolerance requires a recount and an explanation before review. | Count | Count review | INV-E-014 |
| INV-BR-022 | Count approval follows the amount matrix and segregation of duties; the counter or preparer cannot approve. | Count | Approval | INV-E-030 |
| INV-BR-023 | A posted count variance is valued at the count-date valuation cost and produces adjustment moves and a journal. | Count | Posting | INV-E-015, INV-E-019 |
| INV-BR-024 | A manual adjustment or scrap has a reason, evidence, and approval above the threshold. | Adjustment | Submission | INV-E-039, INV-E-030 |
| INV-BR-025 | A lot number is unique for the item; an expiry-tracked item has an expiry date on receipt. | Lot | Receipt | INV-E-005, INV-E-007 |
| INV-BR-026 | A serial is unique for the item, represents one unit, and its status follows its last posted move. | Serial | Posting | INV-E-006, INV-E-034 |
| INV-BR-027 | Expiry-tracked stock is allocated FEFO; expired, blocked, and quarantine lots are excluded unless an approved override exists. | Allocation | Allocation and issue | INV-E-007 |
| INV-BR-028 | Every lot and serial is traceable forward to demand and backward to receipt from posted records. | Traceability | Inquiry | INV-E-008 |
| INV-BR-029 | Receipt value equals purchase quantity at purchase unit cost plus allocated landed cost, converted to the functional currency once. | Valuation | Posting | INV-E-016, INV-E-018 |
| INV-BR-030 | An item's valuation method is FIFO, WAV, or STANDARD and is fixed at its first posted move; any later change requires an approved migration and a prospective revaluation. | Valuation | Save and posting | INV-E-016 |
| INV-BR-031 | An issue is fully costed by the item's method; FIFO consumes layers in order, WAV uses the current average, STANDARD uses the standard cost. | Valuation | Posting | INV-E-017 |
| INV-BR-032 | A standard-cost change revalues on-hand quantity at the effective date and posts the delta to the revaluation reserve. | Revaluation | Posting | INV-E-038, INV-E-030 |
| INV-BR-033 | A landed-cost determination is applied once, before period close, in the receipt currency or at a recorded rate. | Landed cost | Application | INV-E-021, INV-E-022, INV-E-031 |
| INV-BR-034 | Inventory is carried at the lower of cost and net realizable value; a write-down has evidence and approval. | NRV | Period review | INV-E-042 |
| INV-BR-035 | Every posted move writes one immutable ledger effect per affected location and one valuation journal as a single indivisible posting. | Stock ledger | Posting | INV-E-012, INV-E-019 |
| INV-BR-036 | A reversal mirrors the original quantity and value, references the original, and never edits posted entries. | Reversal | Posting | INV-E-012, INV-E-037 |
| INV-BR-037 | An inventory period closes only when all moves are costed, negative stock is resolved, counts are posted, and the ledger reconciles to GNL. | Period | Close | INV-E-049, INV-E-028 |
| INV-BR-038 | Barcode capture validates the item, location, lot, serial, and quantity against the open move and rejects duplicates. | Barcode | Capture | INV-E-026, INV-E-020 |
| INV-BR-039 | Offline capture is sequenced, idempotent by capture identifier, and validated on synchronization. | Mobile | Sync | INV-E-020, INV-E-004 |
| INV-BR-040 | Every report states its grain, scope, period, and reconciliation status and ties to the stock ledger and GNL. | Reporting | Report | INV-E-028 |
| INV-BR-041 | Every inventory event is published once per committed fact with the tenant, version, key, and payload. | Events | Publish | INV-E-020 |
| INV-BR-042 | A degraded-mode result is visibly marked and retains the evidence needed to complete the interaction later. | Standalone | All | — |
| INV-BR-043 | INV posts the inventory value side; ACP posts the supplier payable side and never writes inventory value. | Ledger boundary | Posting | INV-E-019 |
| INV-BR-044 | Consignment consumption transfers ownership at the agreement cost and creates settlement evidence for ACP. | Consignment | Consumption | INV-E-023 |

### 4.2 Calculation Rules

**Money and rounding conventions (shared definitions, locally restated).** Amounts are exact decimal
strings, never binary floating point. `ROUND_HALF_UP(x, c)` rounds ties away from zero to `c` decimal
places. `MINOR_UNITS(currency)` is the ISO 4217 minor-unit scale (USD 2, KWD 3, JPY 0).
`CONVERT(amount, from, to, rate_type, date)` uses a rate quoted as 1 unit of `from` = rate units of
`to`, and rounds once at the target currency minor unit. Quantities are exact decimals and are
converted to the base unit once before posting.

#### INV-CALC-001 — Available stock and ATP

**Inputs:** Posted on-hand quantity, active reserved quantity, blocked quantity, confirmed inbound with
expected dates, safety stock, ATP horizon in days, as-of date.

**Formula:**

```text
available = on_hand − reserved − blocked
confirmed_inbound = SUM(inbound.qty) WHERE expected_date <= as_of + horizon
ATP = available + confirmed_inbound − safety_stock
```

**Rounding:** Quantities are exact decimals rounded half-up to 6 decimal places after conversion to
the base unit. ATP is never rounded up.

**Example:** On hand 500, reserved 120, blocked 30, confirmed inbound 100, safety stock 50
→ available 350; ATP = 350 + 100 − 50 = 400.

**Edge cases:** A negative on-hand balance reduces ATP. Inbound after the horizon is excluded. Blocked
stock is already inside on hand, so it is subtracted once. A zero or negative ATP is reported as zero
for promise purposes but the underlying component remains visible.

#### INV-CALC-002 — Weighted average cost after receipt

**Inputs:** Old quantity and old average unit cost, receipt quantity and receipt unit cost, allocated
landed cost, cost currency scale.

**Formula:**

```text
new_avg = ROUND_HALF_UP(
            (old_qty × old_avg + receipt_qty × receipt_unit_cost + landed_cost)
            / (old_qty + receipt_qty), 6)
new_value = ROUND_HALF_UP(new_avg × (old_qty + receipt_qty), MINOR_UNITS(currency))
residual = old_value + receipt_value + landed_cost − new_value
```

**Rounding:** The unit average is rounded to 6 decimal places; the inventory value is rounded to the
currency minor unit. The residual, if any, is posted to `ROUNDING` and never left implicit.

**Example:** Old 100 units at 12.345678 USD (value 1,234.57), receipt 50 units at 13.333333 USD
(value 666.67), landed cost 10.00 USD. Total value 1,911.24 ÷ 150 units = 12.741600 USD. New value
= 1,911.24 USD; residual 0.00.

**Edge cases:** A zero new quantity keeps the old average. A negative old quantity (permitted negative
stock) uses the last valid average and flags the receipt. A currency with zero minor units rounds the
value to a whole unit.

#### INV-CALC-003 — FIFO issue cost

**Inputs:** Issue quantity, open valuation layers ordered by receipt time, layer remaining quantity and
unit cost.

**Formula:**

```text
FOR EACH layer IN receipt_time_order:
  take = MIN(remaining_issue_qty, layer.qty_remaining)
  cost = cost + take × layer.unit_cost
  layer.qty_remaining = layer.qty_remaining − take
issue_unit_cost = ROUND_HALF_UP(cost / issue_qty, 6)
```

**Rounding:** Layer unit costs are exact decimals; the issue value is rounded half-up to the currency
minor unit only after all layers are summed. Layer remaining value is reduced by the rounded issue
value so the layer never carries a rounding residue.

**Example:** Layers 100 units at 10.00 USD and 100 units at 12.00 USD; issue 150 units
→ 100 × 10.00 + 50 × 12.00 = 1,600.00 USD; unit cost 10.666667 USD; remaining layer 50 units at
12.00 USD.

**Edge cases:** A zero-cost layer is valid for free samples. If layers are insufficient under `BLOCK`,
the issue is rejected with INV-E-017. Under `ALLOW`, the negative quantity is costed at the last valid
layer cost and flagged.

#### INV-CALC-004 — Standard cost variance and revaluation

**Inputs:** Actual purchase unit cost, standard cost, quantity, old and new standard cost, and cost currency.

**Formula:**

```text
purchase_price_variance = ROUND_HALF_UP((actual_unit_cost − standard_cost) × qty, MINOR_UNITS(currency))
revaluation_delta = ROUND_HALF_UP((new_standard_cost − old_standard_cost) × on_hand_qty, MINOR_UNITS(currency))
```

**Sign convention:** A positive purchase price variance is unfavorable and is debited to
`INV_PRICE_VARIANCE`. A positive revaluation delta increases inventory and credits
`INV_REVALUATION_RESERVE`.

**Example:** Standard cost 10.00 USD, invoice cost 10.50 USD, 100 units
→ variance 50.00 USD unfavorable. Standard change from 10.00 to 11.00 USD on 500 units
→ revaluation +500.00 USD.

**Edge cases:** A negative variance is favorable and credits the variance purpose. A standard cost
change affects only on-hand quantity, never historical issues. A negative new standard cost is
rejected with INV-E-038.

#### INV-CALC-005 — Landed-cost allocation

**Inputs:** Total landed-cost amount, allocation basis per receipt line, line quantities, line values,
line weights, or line volumes, currency minor units.

**Formula:**

```text
basis_total = SUM(line.basis_value)
largest_line = line WITH MAX(basis_value), lowest line_no on a tie
alloc_i = ROUND_HALF_UP(total_amount × line_i.basis_value / basis_total, MINOR_UNITS(currency))
residual = total_amount − SUM(alloc_i)
alloc[largest_line] = alloc[largest_line] + residual
```

**Rounding:** Each line is rounded to the currency minor unit; the residual is assigned to the line
with the largest basis value (lowest line number on a tie). The allocated total always equals the
source amount.

**Example:** 100.00 USD allocated equally across three lines: 33.33, 33.33, and 33.34 USD; residual
0.01 USD is assigned to the first line on a tie.

**Edge cases:** A zero basis total is rejected with INV-E-021. A negative landed-cost amount (rebate)
reverses the sign and reduces inventory. A foreign-currency determination is converted once, at the
receipt posting date or the determination date stated in the contract.

#### INV-CALC-006 — Stock count variance value

**Inputs:** Counted quantity, frozen system quantity, valuation unit cost at the count date, currency
minor units.

**Formula:**

```text
variance_qty = counted_qty − system_qty
variance_value = ROUND_HALF_UP(variance_qty × valuation_unit_cost, MINOR_UNITS(currency))
```

**Rounding:** Quantity to 6 decimal places; value to the currency minor unit half-up.

**Example:** System 100, counted 97, unit cost 12.50 USD
→ variance −3 units and −37.50 USD.

**Edge cases:** A not-counted line produces no variance and must state a reason. A negative counted
quantity is invalid. A variance exactly at tolerance does not require a recount; a value above
tolerance does.

#### INV-CALC-007 — Reorder point and suggested order quantity

**Inputs:** Safety stock, average daily demand over the lookback window, lead time in days, available
quantity, maximum stock, minimum order quantity, order multiple.

**Formula:**

```text
average_daily_demand = SUM(issued_qty in lookback) / lookback_days
reorder_point = safety_stock + average_daily_demand × lead_time_days
raw_order = max(max_stock − available, min_order_qty)
suggested_order = ceil(raw_order / order_multiple) × order_multiple
```

**Rounding:** Demand and reorder point to 6 decimal places; suggested order rounded up to the order
multiple.

**Example:** Average daily demand 20, lead time 10 days, safety stock 50
→ reorder point 250. Available 120, maximum 500, minimum 100, multiple 10 → raw 380 → suggested 380.

**Edge cases:** If the maximum stock is absent, raw order = max(minimum order quantity,
reorder_point − available). A zero or negative lead time is invalid. An item with no demand history
uses the configured manual reorder point.

#### INV-CALC-008 — Inventory turnover and days of inventory

**Inputs:** Cost of goods sold for the period, opening and closing inventory value, period length in
days.

**Formula:**

```text
average_inventory = (opening_value + closing_value) / 2
turnover = COGS / average_inventory
days_of_inventory = 365 / turnover
annualized_turnover = turnover × 365 / period_days
```

**Rounding:** Turnover to 2 decimal places; days to 1 decimal place.

**Example:** COGS 1,200,000.00 USD, average inventory 200,000.00 USD
→ turnover 6.00; days of inventory 60.8.

**Edge cases:** A zero average inventory reports not applicable, not infinity. A period shorter than a
year is annualized for comparison and the raw period turnover is shown separately. Consignment stock
is excluded from average inventory.

#### INV-CALC-009 — Net realizable value write-down

**Inputs:** Unit cost, unit net realizable value, on-hand quantity, currency minor units.

**Formula:**

```text
write_down_per_unit = MAX(0, unit_cost − unit_nrv)
write_down = ROUND_HALF_UP(write_down_per_unit × on_hand_qty, MINOR_UNITS(currency))
```

**Rounding:** Unit amounts to 6 decimal places; total write-down to the currency minor unit.

**Example:** Cost 50.00 USD, NRV 45.00 USD, 100 units
→ write-down 500.00 USD.

**Edge cases:** NRV above cost produces no write-down and no upward valuation above cost. A later NRV
recovery may reverse a prior write-down only up to the original cost, with approval. Evidence of the
NRV is mandatory.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| INV-VR-001 | SKU is unique in the tenant and the base unit exists. | INV-E-001 |
| INV-VR-002 | A conversion factor is positive, non-circular, and resolves to the base unit. | INV-E-002 |
| INV-VR-003 | Warehouse and location codes are unique and the location is active for the move. | INV-E-003, INV-E-004 |
| INV-VR-004 | An item-warehouse policy is unique for its effective dates. | INV-E-044 |
| INV-VR-005 | A reorder rule has a reorder point at or above safety stock and a positive multiple. | INV-E-036 |
| INV-VR-006 | A move quantity is positive and converted to the base unit. | INV-E-002 |
| INV-VR-007 | Available stock covers the reservation or issue, or the negative-stock policy permits it. | INV-E-009, INV-E-011 |
| INV-VR-008 | A transfer has different source and destination and a valid transit path. | INV-E-013 |
| INV-VR-009 | A lot-tracked move has a lot; a serial-tracked move has one serial per unit. | INV-E-005, INV-E-034 |
| INV-VR-010 | An expired, blocked, or quarantine lot is not allocated without approval. | INV-E-007 |
| INV-VR-011 | A count variance above tolerance has a recount, an explanation, and approval by another actor. | INV-E-014, INV-E-030 |
| INV-VR-012 | A valuation journal is balanced, the period is open, and the source event is unique. | INV-E-019, INV-E-037 |
| INV-VR-013 | A landed-cost determination is unique, in a valid currency, and inside the open period. | INV-E-021, INV-E-022, INV-E-031 |
| INV-VR-014 | A barcode resolves to the expected item, location, lot, or serial. | INV-E-026 |
| INV-VR-015 | A period close has no uncosted move, unresolved negative stock, or reconciliation break. | INV-E-049, INV-E-028 |

### 4.4 Error Catalog

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| INV-E-001 | Duplicate SKU | "This SKU already exists in the tenant." | Use the existing item or choose a new SKU. |
| INV-E-002 | Invalid unit conversion | "The unit conversion is invalid or circular." | Correct the factor or the unit. |
| INV-E-003 | Duplicate warehouse or location code | "This warehouse or location code is already in use." | Correct the code or open the existing record. |
| INV-E-004 | Inactive or blocked location | "The location is not active for this movement." | Choose an active location or reopen it with authority. |
| INV-E-005 | Duplicate lot for the item | "This lot number already exists for the item." | Use the existing lot or a new lot number. |
| INV-E-006 | Duplicate or invalid serial | "This serial number is already registered or invalid for the item." | Correct the serial or use the registered unit. |
| INV-E-007 | Expired or blocked lot | "The lot is expired or blocked and cannot be issued." | Use another lot or obtain a quality release. |
| INV-E-008 | Serial not in stock | "The serial number is not in stock or is unknown." | Check the serial and its last movement. |
| INV-E-009 | Insufficient available stock | "Available stock is insufficient for this movement." | Reduce the quantity, replenish, or obtain approval. |
| INV-E-010 | Negative stock prohibited | "Negative stock is not allowed at this warehouse or location." | Receive stock first or change the policy with authority. |
| INV-E-011 | Reservation exceeds available | "The requested quantity exceeds available stock." | Reduce the reservation, split it, or replenish. |
| INV-E-012 | Posted document is immutable | "The document is posted and cannot be changed." | Reverse it and create a corrected document. |
| INV-E-013 | Invalid transfer | "The source and destination are invalid or identical." | Correct the transfer path. |
| INV-E-014 | Count variance above tolerance without approval or recount | "The variance requires a recount and approval." | Recount and route for approval. |
| INV-E-015 | Count already posted | "This count has already been posted." | Open the posted count or create a new count. |
| INV-E-016 | Missing or unsupported valuation method | "The item has no valid valuation method." | Configure FIFO, WAV, or STANDARD. |
| INV-E-017 | No FIFO layer available | "No cost layer is available for this issue." | Correct the layer history or value the receipt. |
| INV-E-018 | Missing standard cost | "A standard-cost item requires a standard cost." | Enter and approve the standard cost. |
| INV-E-019 | Inventory journal rejected | "The inventory valuation journal was rejected by the ledger." | Correct the period or account and retry. |
| INV-E-020 | Duplicate source event | "This movement has already been recorded." | Open the original movement; do not duplicate it. |
| INV-E-021 | Landed cost already applied or invalid basis | "The landed cost is already applied or its allocation basis is invalid." | Reverse the prior allocation or correct the basis. |
| INV-E-022 | Landed cost after period close | "The inventory period is closed for this landed cost." | Post in the open period or reopen with authority. |
| INV-E-023 | Consignment ownership mismatch | "The consignment agreement does not match this supplier, item, or warehouse." | Correct the agreement or the receipt. |
| INV-E-024 | Drop-ship without a purchase reference | "A drop-ship requires an approved purchase reference." | Link the purchase reference or reclassify the movement. |
| INV-E-025 | Cross-dock mismatch or window expired | "The cross-dock quantity or timing does not match the receipt and demand." | Reconcile the quantities or put the stock away. |
| INV-E-026 | Barcode not recognized or wrong target | "The barcode does not match the expected item, location, lot, or serial." | Rescan or correct the movement. |
| INV-E-027 | Reservation expired, cancelled, or allocated to another lot | "The reservation is no longer valid for this movement." | Re-reserve or obtain a substitution approval. |
| INV-E-028 | Stock ledger does not balance | "The stock ledger and the inventory balance do not agree." | Investigate the entries and correct with evidence. |
| INV-E-029 | Physical and ledger reconciliation break | "The physical count and the ledger differ above tolerance." | Investigate and post an approved adjustment. |
| INV-E-030 | Segregation-of-duties violation | "The preparer cannot approve this transaction." | Assign an independent approver. |
| INV-E-031 | Landed-cost currency mismatch | "The landed-cost currency does not match the receipt or a rate is missing." | Correct the currency or record an approved rate. |
| INV-E-032 | Item is not stock-tracked | "The item is a service or is not stock-tracked." | Use a stock-tracked item. |
| INV-E-033 | Warehouse or period is closed | "The warehouse or inventory period is closed." | Use an open warehouse or period. |
| INV-E-034 | Serial quantity mismatch | "The number of serials does not equal the movement quantity." | Correct the serial selection. |
| INV-E-035 | Transfer in-transit mismatch | "The quantity received differs from the quantity dispatched." | Investigate the shortage and record evidence. |
| INV-E-036 | Invalid reorder rule | "The reorder rule has inconsistent thresholds or a non-positive multiple." | Correct the rule. |
| INV-E-037 | Inventory period not open | "The inventory period does not accept this posting." | Change the date or reopen the period with authority. |
| INV-E-038 | Revaluation would make inventory value negative | "The revaluation would produce a negative inventory value." | Correct the cost or obtain a write-down approval. |
| INV-E-039 | Adjustment without reason or approval | "A reason and, above threshold, an approval are required." | Complete the reason and approval. |
| INV-E-040 | Duplicate receipt reference | "This receipt reference has already been used." | Open the existing receipt or correct the reference. |
| INV-E-041 | Drop-ship cost not determinable | "The drop-ship cost cannot be determined." | Supply the purchase cost or an approved cost basis. |
| INV-E-042 | NRV write-down without evidence | "A net realizable value write-down requires evidence." | Attach the NRV evidence and re-submit. |
| INV-E-043 | Over-receipt above tolerance | "The received quantity exceeds the allowed over-receipt tolerance." | Obtain over-receipt approval or reduce the quantity. |
| INV-E-044 | Overlapping item-warehouse policy | "An active policy already covers this item and warehouse for the dates." | End-date the existing policy or correct the dates. |
| INV-E-045 | Blind receipt not permitted | "Receipts without a purchase reference are not permitted." | Enable blind receipts or supply a purchase reference. |
| INV-E-046 | Overlapping stock count | "A count is already open for this warehouse scope." | Complete the open count or choose another scope. |
| INV-E-047 | Receipt not matched to a purchase reference | "The receipt is unmatched and must be linked before settlement." | Link the purchase reference or record an approved blind receipt. |
| INV-E-048 | Issue or adjustment lacks a required cost object | "A cost object is required for this issue or adjustment." | Supply the cost object or change the configured requirement. |
| INV-E-049 | Period close blocked by uncosted stock, negative stock, or an open count | "The period cannot close while stock is uncosted, negative, or uncounted." | Resolve the listed items and re-run the close check. |

---

## 5. Algorithms

### 5.1 INV-ALG-001 — Reserve stock and compute ATP

**Inputs:** Demand reference, item, warehouse, requested quantity, unit of measure, priority, as-of
date, ATP horizon, stock policy.

**Outputs:** One or more reservations in `ALLOCATED` or `OPEN`, or a rejected request; the ATP components.

**Preconditions:** The demand is approved; the item and warehouse are active; the quantity is positive.

**Postconditions:** Reserved quantity never exceeds available; FEFO order is respected; the
reservation carries an expiry.

```text
ALGORITHM INV-ALG-001

STEPS:
  1. LET item := ACTIVE stock item FOR demand.item
     IF item = null OR item.item_type = SERVICE THEN RAISE INV-E-032
  2. LET qty_base := CONVERT(demand.qty, demand.uom, item.base_uom)
     IF qty_base <= 0 THEN RAISE INV-E-002
  3. LET components := CALC-001(item, warehouse, as_of, horizon)
  4. IF qty_base > components.available THEN
        IF policy = BLOCK THEN RAISE INV-E-011
        ELSE IF policy = APPROVAL THEN REQUIRE approval
        ELSE FLAG negative_projection
  5. LET remaining := qty_base
     IF item.tracking = NONE THEN
        CREATE reservation(demand, item, warehouse, lot = null, qty = remaining)
        SET remaining := 0
     ELSE
        LET candidates := AVAILABLE lots FOR item, warehouse
             WHERE status IN (ACTIVE, RELEASED) AND expiry_date > as_of
             ORDER BY expiry_date, received_at, lot_number
        FOR EACH lot IN candidates:
           IF remaining = 0 THEN BREAK
           LET take := MIN(remaining, lot.available_qty)
           CREATE reservation(demand, item, warehouse, lot = lot, qty = take)
           LET remaining := remaining − take
  6. IF remaining > 0 AND policy = BLOCK THEN RAISE INV-E-011
     IF remaining > 0 THEN CREATE shortage_case(item, warehouse, remaining)
  7. SET status := ALLOCATED FOR ALL created reservations
     SET expires_at := as_of + reservation_expiry_days FOR ALL created reservations
  8. PUBLISH evt.inv.reservation.allocated FOR EACH created reservation
  9. RETURN reservations, components
```

**Errors:** INV-E-002, INV-E-011, INV-E-032.

**Example:** Available 350, demand 120; lots expire 2027-01-31 and 2027-03-31. The algorithm reserves
120 from the January lot; available becomes 230; ATP becomes 400 after inbound and safety stock.

### 5.2 INV-ALG-002 — Post a stock move

**Inputs:** Approved stock move, item, quantity, source and destination locations, lot or serials,
posting date, stock policy, valuation data.

**Outputs:** Stock ledger entries, a valuation journal, and a posted move.

**Preconditions:** The document is approved; the period is open; the locations and item are active.

**Postconditions:** The ledger effect and the journal exist together or neither exists; the move is
immutable.

```text
ALGORITHM INV-ALG-002

STEPS:
  1. IF move.status = POSTED OR move.status = REVERSED THEN RAISE INV-E-012
  2. LET qty_base := CONVERT(move.qty, move.uom, item.base_uom)
     IF qty_base <= 0 THEN RAISE INV-E-002
  3. IF move.from_location = move.to_location THEN RAISE INV-E-013
  4. IF item.tracking = LOT AND move.lot_id = null THEN RAISE INV-E-005
     IF item.tracking = SERIAL AND COUNT(move.serial_ids) <> qty_base THEN RAISE INV-E-034
  5. IF would_make_negative(move) THEN
        IF policy = BLOCK THEN RAISE INV-E-009
        IF policy = APPROVAL AND NOT approval_exists THEN RAISE INV-E-010
        IF policy = ALLOW THEN FLAG negative_stock_case
  6. LET valuation := VALUE_MOVE(move) USING item.valuation_method
        FIFO → INV-ALG-003; WAV → INV-ALG-004; STANDARD → CALC-004
  7. IF valuation.cost = null THEN RAISE INV-E-017
  8. IF period_status(move.posting_date) <> OPEN THEN RAISE INV-E-037
  9. POST AS ONE UNIT:
       IF move.from_location <> null THEN
          WRITE stock_ledger_entry OUT for source location, qty −qty_base, value −valuation.value
       IF move.to_location <> null THEN
          WRITE stock_ledger_entry IN for destination location, qty +qty_base, value +valuation.value
       LET journal := BUILD_JOURNAL(move, valuation)
       CALL EXT-INV-GNL-01 POST journal
       IF rejected THEN DISCARD the pending ledger effects
                       SET move.status := VALUATION_PENDING; RAISE INV-E-019
       SET move.status := POSTED; SET move.posted_at := now
 10. IF move is RECEIPT THEN PUBLISH evt.inv.receipt.posted
     IF move is ISSUE THEN PUBLISH evt.inv.issue.posted
     IF move is TRANSFER THEN PUBLISH evt.inv.transfer.posted
     IF move is ADJUSTMENT AND move.source <> COUNT THEN PUBLISH evt.inv.adjustment.posted
 11. RETURN move, journal
```

**Errors:** INV-E-002, INV-E-005, INV-E-009, INV-E-010, INV-E-012, INV-E-013, INV-E-017, INV-E-019, INV-E-034, INV-E-037.

**Example:** Receipt of 100 units at 10.00 USD writes +100 units and +1,000.00 USD at the receiving
location and posts a journal debiting inventory and crediting GR/IR clearing for 1,000.00 USD.

### 5.3 INV-ALG-003 — Consume FIFO layers

**Inputs:** Item, warehouse, issue quantity, cost currency, stock policy, open valuation layers ordered by receipt time.

**Outputs:** Issue cost, consumed layer quantities, remaining layer balances.

**Preconditions:** The issue quantity is positive; the item uses FIFO.

**Postconditions:** Consumed quantity equals the issue quantity or the move is rejected; no layer is
negative.

```text
ALGORITHM INV-ALG-003

STEPS:
  1. LET layers := OPEN valuation layers FOR item, warehouse ORDER BY received_at, layer_id
  2. LET remaining := issue_qty
     LET cost := 0
     LET consumed := []
  3. FOR EACH layer IN layers:
        IF remaining = 0 THEN BREAK
        LET take := MIN(remaining, layer.qty_remaining)
        SET cost := cost + take × layer.unit_cost
        SET layer.qty_remaining := layer.qty_remaining − take
        IF layer.qty_remaining = 0 THEN SET layer.status := EXHAUSTED
        APPEND (layer, take) TO consumed
        SET remaining := remaining − take
  4. IF remaining > 0 THEN
        IF policy = BLOCK THEN RAISE INV-E-017
        ELSE cost := cost + remaining × last_valid_layer_cost; FLAG negative
  5. LET issue_value := ROUND_HALF_UP(cost, MINOR_UNITS(currency))
     LET issue_unit_cost := ROUND_HALF_UP(cost / issue_qty, 6)
  6. RETURN issue_value, issue_unit_cost, consumed
```

**Errors:** INV-E-017.

**Example:** Layers 100 at 10.00 USD and 100 at 12.00 USD; issue 150 → cost 1,600.00 USD; unit cost
10.666667 USD; one layer remains at 50 units.

### 5.4 INV-ALG-004 — Recalculate weighted average cost

**Inputs:** Item, warehouse, receipt quantity and unit cost, landed cost, cost currency, posting date, current average and value.

**Outputs:** New average unit cost, new inventory value, residual.

**Preconditions:** The receipt is valid; the item uses WAV.

**Postconditions:** The new value reconciles to the prior value plus the receipt value plus landed
cost, less any posted rounding residual.

```text
ALGORITHM INV-ALG-004

STEPS:
  1. IF period_status(posting_date) <> OPEN THEN RAISE INV-E-037
  2. LET old_qty := on_hand_qty(item, warehouse)
     LET old_avg := current_average(item, warehouse)
     LET old_value := ROUND_HALF_UP(old_qty × old_avg, MINOR_UNITS(currency))
  3. LET receipt_value := ROUND_HALF_UP(receipt_qty × receipt_unit_cost, MINOR_UNITS(currency))
  4. LET total_value := old_value + receipt_value + landed_cost
     LET total_qty := old_qty + receipt_qty
  5. IF total_qty = 0 THEN RETURN old_avg, old_value, 0
  6. LET new_avg := ROUND_HALF_UP(total_value / total_qty, 6)
  7. LET new_value := ROUND_HALF_UP(new_avg × total_qty, MINOR_UNITS(currency))
  8. LET residual := total_value − new_value
     IF residual <> 0 THEN POST residual TO ROUNDING
  9. STORE new_avg, new_value
 10. RETURN new_avg, new_value, residual
```

**Errors:** INV-E-037.

**Example:** Old 100 units at 12.345678 USD, receipt 50 units at 13.333333 USD, landed 10.00 USD
→ total 1,911.24 USD ÷ 150 = 12.741600 USD; new value 1,911.24 USD; residual 0.00.

### 5.5 INV-ALG-005 — Apply a landed-cost determination

**Inputs:** GEC or manual determination, receipt document, cost type, amount and currency, allocation
basis, posting date, period status.

**Outputs:** Applied allocation, revalued layers or average, valuation journal.

**Preconditions:** The receipt is posted; the determination is unique; the period is open.

**Postconditions:** The allocation total equals the source amount; every receipt line is updated; the
journal is posted once.

```text
ALGORITHM INV-ALG-005

STEPS:
  1. LET det := determination FOR receipt
     IF EXISTS applied allocation WITH determination_ref = det.ref THEN RAISE INV-E-021
  2. IF period_status(posting_date) <> OPEN THEN RAISE INV-E-022
  3. LET amount := det.amount
     IF det.currency <> receipt.currency THEN
        SET amount := CONVERT(det.amount, det.currency, receipt.currency, SPOT, posting_date)
        IF rate missing THEN RAISE INV-E-031
  4. LET lines := receipt lines ORDER BY line_no
     LET basis_total := 0
     FOR EACH line:
        LET basis_value := basis(det.basis, line)
        SET line.basis_value := basis_value
        SET basis_total := basis_total + basis_value
     IF basis_total = 0 THEN RAISE INV-E-021
  5. LET allocations := CALC-005(amount, lines, basis)
  6. FOR EACH allocation:
        IF allocation.item.method = FIFO THEN UPDATE the receipt's open layers proportionally
        IF allocation.item.method = WAV THEN RECALCULATE average USING INV-ALG-004
        IF allocation.item.method = STANDARD THEN UPDATE the inventory value
             and FLAG standard_cost_review
  7. FOR EACH allocation:
        WRITE stock_ledger_entry LANDED_COST for the receipt line location,
              qty_delta = 0, value_delta = allocation.amount
  8. BUILD journal: debit INV_INVENTORY, credit INV_LANDED_COST_CLEARING
     CALL EXT-INV-GNL-01 POST journal
  9. SET allocation.status := APPLIED; STORE journal_id
 10. PUBLISH evt.inv.valuation.posted
 11. RETURN allocation, journal
```

**Errors:** INV-E-021, INV-E-022, INV-E-031.

**Example:** Three receipt lines with equal basis receive 33.33, 33.33, and 33.34 USD from a 100.00 USD
freight determination; the journal debits inventory 100.00 USD and credits landed-cost clearing
100.00 USD.

### 5.6 INV-ALG-006 — Post a stock count variance

**Inputs:** Approved count, count lines, frozen system quantity, counted quantity, valuation cost,
cost currency, approval threshold, preparer, approver.

**Outputs:** Adjustment moves, ledger entries, valuation journal, posted count.

**Preconditions:** The count is approved; variances are explained; the period is open.

**Postconditions:** Adjustment quantity equals the count variance; the count posts once.

```text
ALGORITHM INV-ALG-006

STEPS:
  1. IF count.status = POSTED THEN RAISE INV-E-015
  2. IF count.status <> APPROVED THEN RAISE INV-E-014
  3. IF period_status(count.count_date) <> OPEN THEN RAISE INV-E-037
  4. LET total_variance := 0
     LET adjustment_document := CREATE stock document(ADJUSTMENT, source_type = COUNT,
                                    document_date = count.count_date)
     FOR EACH line IN count.lines:
        LET delta := line.counted_qty − line.system_qty
        IF delta = 0 THEN CONTINUE
        LET cost := valuation_unit_cost(line.item, line.location, count.count_date)
        CREATE adjustment move(adjustment_document, line.item, line.location, delta, cost, source = COUNT)
        SET total_variance := total_variance + ROUND_HALF_UP(delta × cost, MINOR_UNITS(currency))
  5. IF ABS(total_variance) > threshold AND approver = preparer THEN RAISE INV-E-030
  6. FOR EACH adjustment move:
        POST the move USING INV-ALG-002
        (each move produces its own balanced journal: adjustment loss against inventory,
         or inventory against adjustment gain)
  7. SET count.status := POSTED; STORE variance_value, adjustment_move_ids, and journal_ids
  8. PUBLISH evt.inv.count.posted
  9. RETURN count, journals
```

**Errors:** INV-E-014, INV-E-015, INV-E-019, INV-E-030, INV-E-037.

**Example:** System 100, counted 97, cost 12.50 USD → adjustment −3 units, journal debit adjustment
loss 37.50 USD and credit inventory 37.50 USD.

### 5.7 INV-ALG-007 — Allocate lots by FEFO and validate expiry

**Inputs:** Item, warehouse, requested quantity, as-of date, lot status, expiry date, allocation
override.

**Outputs:** Allocated lots and quantities, or a rejection; expiry evidence.

**Preconditions:** The item is lot-tracked; the request is positive.

**Postconditions:** No expired, blocked, or quarantine lot is allocated without an approved override;
FEFO order is preserved.

```text
ALGORITHM INV-ALG-007

STEPS:
  1. LET lots := lots FOR item, warehouse
        WHERE qty_on_hand > 0 AND status IN (ACTIVE, RELEASED)
        ORDER BY expiry_date ASC, received_at ASC, lot_number ASC
  2. LET remaining := request_qty
     LET allocation := []
  3. FOR EACH lot IN lots:
        IF remaining = 0 THEN BREAK
        IF lot.expiry_date <= as_of THEN
           SET lot.status := EXPIRED
           PUBLISH evt.inv.lot.expired
           CONTINUE
        IF lot.status IN (BLOCKED, QUARANTINE, EXPIRED) THEN CONTINUE
        LET take := MIN(remaining, lot.available_qty)
        APPEND (lot, take) TO allocation
        SET remaining := remaining − take
  4. IF remaining > 0 THEN
        IF override approved THEN ALLOCATE later lot and RECORD reason
        ELSE RAISE INV-E-007
  5. RETURN allocation
```

**Errors:** INV-E-007.

**Example:** Lots expiring 2027-01-31 (40 units) and 2027-03-31 (80 units); a request for 60 allocates
40 from January and 20 from March. An expired lot with 40 units is excluded and marked `EXPIRED`.

### 5.8 INV-ALG-008 — Reconcile the stock ledger to the general ledger

**Inputs:** Legal entity, warehouse scope, period, stock ledger value, GNL inventory balance by
account, physical on-hand quantity, tolerance.

**Outputs:** Reconciliation result, differences, investigation cases, close permission.

**Preconditions:** The period is `RECONCILING`; the GNL balance is available.

**Postconditions:** Every difference above tolerance has a case; the period closes only when no case
is open.

```text
ALGORITHM INV-ALG-008

STEPS:
  1. LET result := RECONCILED
     LET ledger_qty := SUM(stock_ledger.qty) FOR scope, period
     LET ledger_value := SUM(stock_ledger.value) FOR scope, period
     LET physical_qty := SUM(on_hand) FOR scope
  2. IF ledger_qty <> physical_qty THEN
        CREATE case(RECONCILIATION, QUANTITY, ledger_qty − physical_qty)
        SET result := BREAK
  3. LET gl_value := GNL balance FOR inventory accounts, scope, period
     LET value_diff := ledger_value − gl_value
  4. IF ABS(value_diff) > tolerance THEN
        CREATE case(RECONCILIATION, VALUE, value_diff)
        SET result := BREAK
  5. IF EXISTS uncosted move OR EXISTS unresolved negative stock THEN
        CREATE case(CLOSE_BLOCKER); SET result := BLOCKED
  6. IF result = RECONCILED AND no open case THEN
        SET period.status := CLOSED; STORE reconciliation_ref
  7. RETURN result, ledger_qty, ledger_value, gl_value, cases
```

**Errors:** INV-E-028, INV-E-029, INV-E-049.

**Example:** Ledger value 1,250,000.00 USD, GNL inventory 1,249,980.00 USD → difference 20.00 USD,
a value case is opened, the result is `BREAK`, and the period cannot close.

---

## 6. End-to-End Processes

### 6.1 INV-PROC-001 — Receive purchased goods

**Purpose:** Receive, inspect, put away, and value goods against an approved purchase request.

**Actors:** Purchasing Officer, Warehouse Operator, Warehouse Supervisor, Cost Accountant.

**Trigger:** Supplier delivery against an approved purchase receipt request.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Purchasing Officer | Confirm the purchase receipt request and delivery tolerance. | INV-FR-006 | Approved request |
| 2 | Warehouse Operator | Count and scan the delivery at receiving. | INV-FR-038 | Receipt lines |
| 3 | Warehouse Supervisor | Confirm lot, serial, expiry, and over-receipt approval. | INV-FR-025, INV-FR-026 | Inspected receipt |
| 4 | System | Post receipt, ledger entries, and GR/IR journal. | INV-ALG-002 | Posted receipt |
| 5 | Warehouse Operator | Put away to the directed location. | INV-FR-008 | Storage balance |
| 6 | Cost Accountant | Review value and GR/IR clearing. | INV-FR-029, INV-FR-034 | Valued receipt |

**Outputs:** Posted receipt, put-away, stock ledger entries, inventory and GR/IR journal.

**Exceptions:** A quantity above tolerance blocks posting until approved (INV-E-043); an expired lot is
received only into quarantine; a GNL rejection leaves the receipt in valuation pending.

### 6.2 INV-PROC-002 — Fulfil a sales delivery

**Purpose:** Reserve, pick, stage, dispatch, and cost a customer delivery.

**Actors:** Sales Administrator, Warehouse Operator, Warehouse Supervisor, Cost Accountant.

**Trigger:** Confirmed sales order and delivery request.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Sales Administrator | Request reservation for the demand. | INV-FR-010 | Allocated reservation |
| 2 | System | Compute ATP and apply FEFO. | INV-ALG-001, INV-ALG-007 | Lot allocation |
| 3 | Warehouse Operator | Pick and scan the allocated stock. | INV-FR-015, INV-FR-038 | Picked move |
| 4 | Warehouse Supervisor | Confirm staging and dispatch. | INV-FR-015 | Staged delivery |
| 5 | System | Post the issue and COGS journal. | INV-ALG-002 | Posted issue |
| 6 | Cost Accountant | Reconcile the delivery cost evidence. | INV-FR-030, INV-FR-034 | Cost evidence |

**Outputs:** Fulfilled reservation, posted issue, COGS journal, delivery cost evidence.

**Exceptions:** Insufficient available stock blocks the reservation (INV-E-011); an expired lot is
excluded (INV-E-007); a partial pick leaves the reservation partially fulfilled.

### 6.3 INV-PROC-003 — Transfer, cross-dock, and drop-ship

**Purpose:** Move stock between locations or warehouses and handle flow-through and direct delivery.

**Actors:** Warehouse Supervisor, Inventory Controller, Sales Administrator.

**Trigger:** Replenishment, rebalancing, cross-dock opportunity, or direct customer delivery.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Warehouse Supervisor | Create the transfer, cross-dock, or drop-ship document. | INV-FR-016, INV-FR-018, INV-FR-019 | Document |
| 2 | Warehouse Operator | Dispatch from source or receiving. | INV-FR-017 | In-transit or staged stock |
| 3 | Warehouse Supervisor | Receive at destination or confirm delivery. | INV-FR-017, INV-FR-019 | Destination balance |
| 4 | System | Post the transit or drop-ship value effect. | INV-ALG-002 | Ledger entries |
| 5 | Inventory Controller | Investigate transit shortages or cross-dock mismatches. | INV-FR-017, INV-FR-018 | Case and evidence |

**Outputs:** Transfer, cross-dock, or drop-ship document with ledger and journal effects.

**Exceptions:** A transit shortage opens INV-E-035; an unmatched cross-dock quantity opens INV-E-025;
a drop-ship without a purchase reference is rejected with INV-E-024.

### 6.4 INV-PROC-004 — Count and adjust inventory

**Purpose:** Verify physical stock, approve variances, and post adjustments.

**Actors:** Warehouse Operator, Inventory Controller, Inventory Manager, Financial Controller.

**Trigger:** Cycle count, year-end count, or investigation.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Inventory Controller | Create the count and freeze the scope. | INV-FR-020 | Count sheet |
| 2 | Warehouse Operator | Count and scan each line. | INV-FR-021, INV-FR-038 | Counted quantities |
| 3 | Inventory Controller | Review variance and require recount above tolerance. | INV-FR-021 | Recount evidence |
| 4 | Inventory Manager | Approve the variance under the matrix. | INV-FR-022 | Approval |
| 5 | System | Post adjustment moves and their valuation journals. | INV-ALG-006 | Posted count |
| 6 | Financial Controller | Review the adjustment in the period close. | INV-FR-037 | Close evidence |

**Outputs:** Approved count, adjustment moves, valuation journals, reconciliation evidence.

**Exceptions:** A variance above tolerance without explanation is rejected (INV-E-014); the counter
cannot approve (INV-E-030); a posted count cannot post again (INV-E-015).

### 6.5 INV-PROC-005 — Valuation and landed-cost close

**Purpose:** Value receipts and issues, apply landed cost, reconcile inventory to GNL, and close the
period.

**Actors:** Cost Accountant, Customs and Trade Specialist, Inventory Controller, Financial Controller.

**Trigger:** Period end or a landed-cost determination.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Customs and Trade Specialist | Confirm the landed-cost determination. | INV-FR-032 | Determination |
| 2 | Cost Accountant | Apply landed cost and revalue stock. | INV-ALG-005 | Applied allocation |
| 3 | Cost Accountant | Review FIFO/WAV/standard values and NRV. | INV-FR-029, INV-FR-033 | Valuation review |
| 4 | Inventory Controller | Reconcile stock ledger quantity and value to GNL. | INV-FR-034, INV-ALG-008 | Reconciliation |
| 5 | Financial Controller | Approve material write-downs and revaluations. | INV-FR-031, INV-FR-033 | Approval |
| 6 | Inventory Controller | Close the inventory period and roll forward. | INV-FR-037 | Closed period |

**Outputs:** Valued inventory, applied landed cost, reconciliation evidence, closed period.

**Exceptions:** A late landed cost is rejected after close (INV-E-022); an uncosted move blocks close
(INV-E-049); a value difference opens a reconciliation case (INV-E-029).

### 6.6 INV-PROC-006 — Consignment and drop-ship settlement

**Purpose:** Track supplier-owned stock, transfer ownership on consumption, and evidence settlement.

**Actors:** Warehouse Supervisor, ACP Specialist, Cost Accountant.

**Trigger:** Consignment consumption or drop-ship delivery.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Warehouse Supervisor | Receive consignment stock and record ownership. | INV-FR-009 | Consignment balance |
| 2 | System | Exclude supplier-owned stock from inventory value. | INV-BR-009 | Zero value effect |
| 3 | Warehouse Operator | Consume or deliver the stock. | INV-FR-013, INV-FR-019 | Consumption move |
| 4 | System | Transfer ownership and recognize cost. | INV-ALG-002 | Inventory and clearing journal |
| 5 | ACP Specialist | Match the settlement evidence to the supplier invoice. | EXT-INV-ACP-01 | Payable evidence |
| 6 | Cost Accountant | Reconcile consignment quantity and settlement. | INV-FR-034 | Reconciliation |

**Outputs:** Consignment register, ownership-transfer evidence, cost and clearing journal.

**Exceptions:** A supplier mismatch is rejected with INV-E-023; an unmatched drop-ship cost is rejected
with INV-E-041.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers are GNL, PUR, and SAL; their contracts are defined in §7.2 and §7.3, and
their standalone stubs are defined in the same blocks. Optional peers are ACP, ACR, GEC, MDM, and MFG;
their contracts, views, events, and degraded modes are defined in §2.2, §7.2, §7.3, §7.5, and §7.7.
Every external entity used normatively has a local view in §2.2. Every event, status, error, account
purpose, and convention used normatively is defined in this file.

INV owns stock items and their stock-keeping attributes, warehouses, locations, stock documents,
stock moves, stock ledger entries, lots, serials, reservations, reorder rules, counts, stock count
lines, valuation layers, landed-cost allocations, cost revaluations, consignment agreements,
item-warehouse policies, and inventory periods. It does not own sales orders, purchase orders,
supplier invoices, customer invoices, journals, or the chart of accounts.

| Data | Owner | INV access | INV write behavior |
|---|---|---|---|
| Stock item, warehouse, location, stock move, stock ledger, lot, serial, reservation, count, valuation | INV | Read and write | INV is the sole writer. |
| Purchase order, supplier, purchase price, delivery schedule | PUR | Read-only view | Never written by INV. |
| Sales order, customer, delivery priority | SAL | Read-only view | Never written by INV. |
| Supplier invoice, payable, payment | ACP | None | INV supplies receipt and cost evidence only. |
| Customer invoice, receivable, revenue | ACR | None | INV supplies delivery cost evidence only. |
| Journal, account, period, functional currency | GNL | Posting request and period inquiry | INV posts inventory valuation journals; GNL accepts or rejects. Never writes a GNL balance. |
| Customs duty, freight, insurance determination | GEC | Read-only view | Never written by INV. |
| Item commercial description | MDM | Read-only view | Never written by INV. |
| Manufacturing order | MFG (future) | Future read-only view | Not used in this version. |

### 7.2 Required Inbound Interfaces

This section defines the inbound contracts. `EXT-INV-PUR-01` and `EXT-INV-SAL-01` are
Required; `EXT-INV-GEC-01` is Optional and its degraded mode is in §7.7.

#### EXT-INV-PUR-01 — Receive a purchase receipt request (v1.0.0)

- **Direction:** Inbound request/response (PUR → INV).
- **Dependency:** Required.
- **Owner:** Procurement (PUR).
- **Consumer:** INV.
- **Purpose:** Supply the approved purchase line, supplier, item, ordered quantity, expected quantity,
  unit price, currency, warehouse, delivery date, and over-receipt tolerance needed to receive goods.
- **Trigger:** Approved purchase order, advance shipping notice, or supplier delivery.
- **Request:**

```json
{
  "tenant_id": "uuid",
  "receipt_request_id": "uuid",
  "purchase_order_id": "uuid",
  "purchase_order_line_id": "uuid",
  "supplier_id": "uuid",
  "item_id": "uuid",
  "ordered_qty": "100.000000",
  "expected_qty": "100.000000",
  "uom": "EA",
  "unit_price": {"amount": "10.00", "currency": "USD"},
  "warehouse_id": "uuid",
  "expected_date": "2026-12-05",
  "over_receipt_tolerance_percent": "0.00",
  "delivery_note_ref": "DN-8891"
}
```

- **Response:** `{"receipt_id": "uuid", "document_number": "GR-2026-00421", "accepted_qty": "100.000000", "rejected_qty": "0.000000", "status": "POSTED", "discrepancies": []}`
- **Success result:** The receipt is posted or in progress, the purchase line reference is retained, and
  the receipt value is available to ACP as evidence.
- **Business errors:** INV-E-040 duplicate receipt reference; INV-E-043 over-receipt above tolerance;
  INV-E-045 blind receipt not permitted; INV-E-032 item not stock-tracked.
- **Idempotency:** The key is `receipt_request_id` plus purchase line. A replay returns the original
  receipt and does not create a second stock move.
- **Timing:** At physical receipt, before put-away; a posted receipt is visible to ACP immediately.
- **Standalone stub:** A manual receipt request with the same fields, loaded from a file or entered by
  the Warehouse Supervisor; a deterministic receipt number is returned.
- **Data ownership:** PUR owns the purchase order and price; INV owns the receipt, stock moves, and
  received value; INV never changes the purchase order quantity.
- **Conformance scenarios:**
  1. A request for 100 units at 10.00 USD is received in full → one receipt of 100 units and one GR/IR
     journal of 1,000.00 USD.
  2. The same `receipt_request_id` is replayed → the original receipt is returned and stock remains
     100 units.
  3. A request with 105 received against a 0% tolerance → rejected with INV-E-043 and no stock posted.

#### EXT-INV-SAL-01 — Reserve and fulfil a sales delivery (v1.0.0)

- **Direction:** Inbound request and outbound response (SAL ↔ INV).
- **Dependency:** Required.
- **Owner:** Sales (SAL).
- **Consumer:** INV.
- **Purpose:** Request a reservation, allocate available stock, and confirm picking, staging, dispatch,
  and release for a sales order line.
- **Trigger:** Sales order confirmation, delivery release, or cancellation.
- **Operation:** `RESERVE` creates or extends a reservation, `RELEASE` cancels it, and `DISPATCH` confirms the issue.
- **Request:**

```json
{
  "tenant_id": "uuid",
  "request_id": "uuid",
  "operation": "RESERVE",
  "sales_order_id": "uuid",
  "sales_order_line_id": "uuid",
  "customer_id": "uuid",
  "item_id": "uuid",
  "qty": "120.000000",
  "uom": "EA",
  "warehouse_id": "uuid",
  "required_date": "2026-12-20",
  "priority": 10,
  "partial_allowed": true,
  "ship_to_country": "AE"
}
```

- **Response:** `{"reservation_id": "uuid", "status": "ALLOCATED", "allocated_qty": "120.000000", "backorder_qty": "0.000000", "lots": [{"lot_id": "uuid", "qty": "120.000000"}], "atp": "400.000000"}`
- **Success result:** A reservation exists, stock is committed, and the demand is linked to the exact
  lots and quantities; a `RELEASE` operation cancels or fulfils it.
- **Business errors:** INV-E-011 reservation exceeds available; INV-E-007 expired lot; INV-E-027
  reservation expired or invalid; INV-E-032 item not stock-tracked.
- **Idempotency:** The key is `request_id` plus sales order line and operation. A replay returns the
  original reservation or release result.
- **Timing:** Reservation at order confirmation; issue and COGS at dispatch; release on cancellation.
- **Standalone stub:** A manual reservation register with the same fields, used when SAL is absent.
- **Data ownership:** SAL owns the sales order and customer commitment; INV owns the reservation, lot
  allocation, delivery, and cost.
- **Conformance scenarios:**
  1. A reserve request for 120 units against 350 available → allocated 120, available 230.
  2. A reserve request for 400 against 350 available → rejected with INV-E-011 and no reservation.
  3. A release after dispatch → rejected with INV-E-027 because the reservation is already fulfilled.

#### EXT-INV-GEC-01 — Consume a landed-cost determination (v1.0.0)

- **Direction:** Inbound request (GEC → INV).
- **Dependency:** Optional.
- **Owner:** GCC Excise and Customs (GEC).
- **Consumer:** INV.
- **Purpose:** Supply the duty, freight, insurance, or handling amount for an import receipt, with the
  allocation basis and currency, so INV can add it to inventory value.
- **Trigger:** Customs clearance or a freight and insurance determination.
- **Request:**

```json
{
  "tenant_id": "uuid",
  "determination_id": "uuid",
  "receipt_reference": "GR-2026-00421",
  "cost_type": "DUTY",
  "amount": {"amount": "300.00", "currency": "USD"},
  "basis": "VALUE",
  "effective_date": "2026-12-05",
  "status": "CONFIRMED"
}
```

- **Response:** `{"allocation_id": "uuid", "status": "APPLIED", "allocated_total": "300.00", "journal_id": "uuid"}`
- **Success result:** The amount is allocated across the receipt lines, inventory value is increased,
  and a landed-cost journal is posted.
- **Business errors:** INV-E-021 duplicate or invalid allocation; INV-E-022 period closed; INV-E-031
  currency mismatch or missing rate.
- **Idempotency:** The key is `determination_id`; a replay returns the original allocation and does not
  revalue inventory again.
- **Timing:** After receipt posting and before inventory period close.
- **Standalone stub:** A manual landed-cost entry with the same fields, approved by the Cost
  Accountant; the degraded mode is defined in §7.7.
- **Data ownership:** GEC owns the determination; INV owns the allocation, cost layers, and journal.
- **Conformance scenarios:**
  1. A 300.00 USD freight determination on a three-line receipt → 100.00 USD per line and one
     journal.
  2. The same determination replayed → the original allocation is returned and value is unchanged.
  3. A determination dated after period close → rejected with INV-E-022 and no value change.

### 7.3 Provided Outbound Interfaces

#### EXT-INV-GNL-01 — Post an inventory valuation journal (v1.0.0)

- **Direction:** Outbound request/response (INV → GNL).
- **Dependency:** Required.
- **Owner:** GNL (accepts and validates journals).
- **Consumer:** INV.
- **Purpose:** Record the accounting consequence of a receipt, issue, transfer, adjustment, count,
  landed cost, revaluation, write-down, or reversal.
- **Trigger:** A stock move is posted, reversed, or revalued.
- **Request:** A `JournalEntry` per §7.6 with `source_module = INV`, a unique `source_event_id`, the
  ledger, posting date, period, currency, and balanced lines carrying INV account purposes.
- **Response:** `{"journal_id": "uuid", "status": "Posted", "posted_at": "datetime"}`
- **Success result:** The journal is posted, its identifier is stored on the move and ledger entry, and
  the move becomes `POSTED`.
- **Business errors:** INV-E-019 journal rejected; INV-E-037 period not open; INV-E-020 duplicate
  source event; INV-E-028 ledger imbalance.
- **Idempotency:** The key is `source_event_id`, unique per ledger. A replay returns the original
  journal identifier and posts nothing new.
- **Timing:** Before the move is reported as posted; if GNL rejects, no stock ledger entry is recorded
  and the move stays `VALUATION_PENDING`.
- **Standalone stub:** Accept any balanced journal whose purposes exist in a stub purpose map; store
  it; return a deterministic journal identifier; reject duplicates, unbalanced journals, and closed
  periods.
- **Data ownership:** GNL owns the journal, account balances, and periods; INV stores the journal
  identifier and never changes a posted journal.
- **Conformance scenarios:**
  1. A balanced receipt journal of 1,000.00 USD with an open period → accepted once; replay returns the
     same journal identifier.
  2. A journal into a closed period → rejected with INV-E-037; the move remains `VALUATION_PENDING` and
     no stock ledger entry exists.
  3. An unbalanced journal → rejected with INV-E-028; no partial posting.

#### EXT-INV-ACP-01 — Supply goods-receipt and cost evidence (v1.0.0)

- **Direction:** Outbound request/response (INV → ACP).
- **Dependency:** Optional; manual matching is the fallback.
- **Owner:** INV.
- **Consumer:** ACP.
- **Purpose:** Give ACP the posted receipt quantity, receipt value, GR/IR amount, landed-cost
  references, and consignment consumption evidence needed for invoice matching and settlement.
- **Trigger:** Receipt posting, landed-cost application, or consignment consumption.
- **Request:**

```json
{
  "tenant_id": "uuid",
  "receipt_id": "uuid",
  "document_number": "GR-2026-00421",
  "purchase_order_line_id": "uuid",
  "supplier_id": "uuid",
  "item_id": "uuid",
  "received_qty": "100.000000",
  "uom": "EA",
  "receipt_value": {"amount": "1000.00", "currency": "USD"},
  "gr_ir_amount": {"amount": "1000.00", "currency": "USD"},
  "landed_cost_refs": [],
  "receipt_date": "2026-12-05"
}
```

- **Response:** `{"match_status": "READY", "accepted": true, "variance": {"amount": "0.00", "currency": "USD"}}`
- **Success result:** ACP can match the supplier invoice to receipt quantity and value; INV retains the
  receipt and cost evidence.
- **Business errors:** INV-E-040 duplicate receipt reference; INV-E-047 receipt not matched to a
  purchase reference.
- **Idempotency:** The key is `receipt_id` plus evidence version; a replay returns the same match
  status.
- **Timing:** After receipt posting and before supplier invoice approval.
- **Standalone stub:** A receipt and cost evidence export with the same fields; ACP matching is
  performed manually outside INV.
- **Data ownership:** INV owns the receipt and cost evidence; ACP owns the invoice, payable, and
  payment; ACP must not write inventory value.
- **Conformance scenarios:**
  1. A receipt of 100 units at 1,000.00 USD is supplied → ACP reports `READY` with zero variance.
  2. A receipt without a purchase reference is supplied → INV-E-047 and the evidence is marked
     unmatched.
  3. A replayed receipt evidence message → the same `match_status` is returned and no duplicate
     evidence is created.

#### EXT-INV-ACR-01 — Supply delivery cost evidence (v1.0.0)

- **Direction:** Outbound request/response (INV → ACR).
- **Dependency:** Optional; a manual cost report is the fallback.
- **Owner:** INV.
- **Consumer:** ACR.
- **Purpose:** Give ACR the posted delivery quantity, cost of goods sold, currency, and journal
  reference for margin analysis and customer invoice reconciliation.
- **Trigger:** Delivery issue posting or delivery reversal.
- **Request:**

```json
{
  "tenant_id": "uuid",
  "delivery_id": "uuid",
  "sales_order_line_id": "uuid",
  "customer_id": "uuid",
  "item_id": "uuid",
  "delivered_qty": "60.000000",
  "uom": "EA",
  "cost_of_goods_sold": {"amount": "640.00", "currency": "USD"},
  "journal_id": "uuid",
  "delivery_date": "2026-12-18"
}
```

- **Response:** `{"accepted": true, "cost_reference": "uuid"}`
- **Success result:** ACR can compare invoiced revenue with delivery cost; ACR posts revenue, tax, and
  receivable only.
- **Business errors:** INV-E-027 reservation or delivery invalid; INV-E-032 item not stock-tracked.
- **Idempotency:** The key is `delivery_id`; a replay returns the same cost reference.
- **Timing:** After delivery posting and before margin reporting.
- **Standalone stub:** A delivery cost export with the same fields; margin is analyzed outside the
  integrated flow.
- **Data ownership:** INV owns delivery cost and COGS; ACR owns revenue, tax, receivable, and customer
  invoice.
- **Conformance scenarios:**
  1. A 60-unit delivery costed at 640.00 USD is supplied → ACR accepts with a cost reference.
  2. A replayed delivery cost → the same cost reference is returned and no second cost is recorded.
  3. A delivery cost with an invalid delivery reference → INV-E-027 and no evidence is accepted.

### 7.4 Published Events

| Event | Version | Trigger | Payload | Ordering key | Consumers |
|---|---|---|---|---|---|
| `evt.inv.receipt.posted` | 1.0.0 | Receipt posted | tenant, receipt_id, document_number, warehouse_id, supplier_id, total_qty, total_value, currency, journal_id | `tenant_id + warehouse_id` | ACP, GNL view, reporting |
| `evt.inv.issue.posted` | 1.0.0 | Issue or delivery posted | tenant, issue_id, document_number, warehouse_id, customer_id, total_qty, total_cost, currency, journal_id | `tenant_id + warehouse_id` | ACR, GNL view, reporting |
| `evt.inv.transfer.posted` | 1.0.0 | Transfer posted or received | tenant, transfer_id, from_warehouse_id, to_warehouse_id, total_qty, total_value, in_transit | `tenant_id + transfer_id` | Reporting, audit |
| `evt.inv.adjustment.posted` | 1.0.0 | Adjustment or scrap posted | tenant, adjustment_id, warehouse_id, variance_qty, variance_value, reason_code, journal_id | `tenant_id + warehouse_id` | GNL view, audit |
| `evt.inv.count.posted` | 1.0.0 | Count posted | tenant, count_id, warehouse_id, variance_value, journal_ids, approved_by | `tenant_id + warehouse_id` | GNL view, audit |
| `evt.inv.reservation.allocated` | 1.0.0 | Reservation allocated | tenant, reservation_id, demand_type, demand_document_id, item_id, qty, warehouse_id, expires_at | `tenant_id + warehouse_id` | SAL, reporting |
| `evt.inv.reservation.released` | 1.0.0 | Reservation released, expired, or cancelled | tenant, reservation_id, reason, released_qty | `tenant_id + warehouse_id` | SAL, reporting |
| `evt.inv.lot.expired` | 1.0.0 | Lot reaches expiry | tenant, lot_id, item_id, expiry_date, blocked_qty | `tenant_id + item_id` | Quality, SAL, reporting |
| `evt.inv.valuation.posted` | 1.0.0 | Value-only revaluation or landed cost | tenant, valuation_id, item_id, warehouse_id, method, value_delta, journal_id | `tenant_id + item_id` | GNL view, cost reporting |
| `evt.inv.reorder.triggered` | 1.0.0 | Available quantity reaches the reorder point | tenant, rule_id, item_id, warehouse_id, available_qty, reorder_point, suggested_qty | `tenant_id + warehouse_id` | Purchasing, planning |
| `evt.inv.consignment.consumed` | 1.0.0 | Consignment stock consumed | tenant, agreement_id, supplier_id, item_id, qty, value, settlement_ref | `tenant_id + supplier_id` | ACP, reporting |

Events are business facts in the past tense. Each carries a unique `event_id`, `tenant_id`, version,
occurrence time, ordering key, and the minimum payload above. A duplicate event is ignored by
`event_id`; consumers must tolerate unknown optional fields and out-of-order delivery within the stated
ordering key.

### 7.5 Consumed Events

| Event | Source | Reaction | Duplicate and out-of-order behavior |
|---|---|---|---|
| `evt.sal.order.confirmed` | SAL | Create or validate a reservation for the order line. | Duplicate returns the existing reservation; a late confirmation past the required date is flagged. |
| `evt.sal.delivery.cancelled` | SAL | Release the reservation and cancel the open delivery. | A duplicate release is ignored; a cancellation after dispatch is reported, not reversed silently. |
| `evt.pur.order.approved` | PUR | Pre-validate the item, warehouse, and expected quantity. | Duplicate is ignored; a late approval after receipt does not change the posted receipt. |
| `evt.pur.receipt.cancelled` | PUR | Cancel an unposted receipt request. | Duplicate is ignored; a cancellation after posting is routed to document reversal. |
| `evt.gec.landed_cost.determined` | GEC | Apply the landed-cost determination to the receipt. | Duplicate is idempotent by determination; a late event after close is rejected and queued. |
| `evt.gnl.period.status_changed` | GNL | Open, hold, or block postings for the affected period. | Duplicate is ignored; the latest effective status wins by period and date. |
| `evt.acp.invoice.posted` | ACP | Mark the receipt evidence matched and review any price difference. | Duplicate is ignored; a late invoice does not rewrite inventory value. |
| `evt.mdm.item.changed` | MDM | Refresh the commercial item view; never change stock attributes. | Duplicate is ignored; a later change applies from its effective date. |

An event received for an unknown object is quarantined with the event identifier and reported to the
Integration Owner. An event older than the current effective state does not overwrite that state; the
module records the late event and applies only its still-valid effect. INV never writes ACP, ACR, SAL,
PUR, GNL, or GEC data in reaction to an event.

### 7.6 General Ledger Posting Contract

**Decision.** INV **posts inventory valuation journals itself** through `EXT-INV-GNL-01`. It owns the
inventory value side of every stock movement and revaluation. GNL owns the journal, accounts, and
periods and may reject a journal; GNL never calculates inventory value. ACP posts only the supplier
payable side and never writes inventory; ACR posts only revenue, tax, and receivable and never writes
COGS (INV-BR-043).

#### 7.6.1 Journal entry structure

```json
{
  "tenant_id": "uuid",
  "journal_id": "uuid",
  "ledger_id": "uuid",
  "entry_type": "STANDARD",
  "posting_date": "2026-12-05",
  "document_date": "2026-12-05",
  "period_id": "uuid",
  "source_module": "INV",
  "source_document_type": "STOCK_MOVE",
  "source_document_id": "uuid",
  "source_event_id": "uuid",
  "description": "Goods receipt GR-2026-00421",
  "transaction_currency": "USD",
  "lines": [
    {
      "line_no": 1,
      "account_purpose": "INV_INVENTORY",
      "debit": "1000.00",
      "credit": "0.00",
      "currency": "USD",
      "exchange_rate": "1.000000000000",
      "transaction_amount": "1000.00",
      "dimensions": {"warehouse_id": "uuid", "item_id": "uuid"},
      "memo": "100 units at 10.00"
    },
    {
      "line_no": 2,
      "account_purpose": "INV_GR_IR_CLEARING",
      "debit": "0.00",
      "credit": "1000.00",
      "currency": "USD",
      "exchange_rate": "1.000000000000",
      "transaction_amount": "1000.00",
      "dimensions": {"warehouse_id": "uuid", "supplier_id": "uuid"},
      "memo": "Goods received not invoiced"
    }
  ],
  "reverses_journal_id": null,
  "status": "Posted"
}
```

#### 7.6.2 Account purposes

| Purpose | Meaning | Normal balance |
|---|---|---|
| `INV_INVENTORY` | Inventory asset at the warehouse and legal entity. | Debit |
| `INV_GR_IR_CLEARING` | Goods received not invoiced; cleared by the ACP supplier invoice. | Credit |
| `INV_COGS` | Cost of goods sold on a customer delivery. | Debit |
| `INV_CONSUMPTION_EXPENSE` | Internal consumption, project issue, or sample cost. | Debit |
| `INV_SCRAP_EXPENSE` | Scrap, damage, or write-off expense. | Debit |
| `INV_ADJUSTMENT_GAIN` | Count or adjustment gain. | Credit |
| `INV_ADJUSTMENT_LOSS` | Count or adjustment loss. | Debit |
| `INV_LANDED_COST_CLEARING` | Accrued landed cost awaiting the freight or duty invoice. | Credit |
| `INV_PRICE_VARIANCE` | Purchase price variance on a standard-cost receipt. | Debit or credit |
| `INV_STOCK_IN_TRANSIT` | Stock dispatched between warehouses but not received. | Debit |
| `INV_REVALUATION_RESERVE` | Standard-cost revaluation reserve. | Credit or debit |
| `INV_WRITE_DOWN_EXPENSE` | Net realizable value write-down expense. | Debit |
| `INV_CONSIGNMENT_CLEARING` | Supplier-owned consignment stock consumed but not yet invoiced. | Credit |
| `ROUNDING` | Shared rounding residual purpose. | Debit or credit |

Actual account codes are configuration in GNL; INV sends the purpose and GNL maps it to the ledger's
chart. A missing mapping rejects the journal.

#### 7.6.3 Posting templates

| Business event | Debit purpose | Credit purpose | Amount basis | Timing |
|---|---|---|---|---|
| Purchase receipt, FIFO or WAV | `INV_INVENTORY` | `INV_GR_IR_CLEARING` | Received quantity × purchase unit cost (landed cost is added by the landed-cost template) | Receipt posting |
| Purchase receipt, STANDARD | `INV_INVENTORY` at standard; `INV_PRICE_VARIANCE` for an unfavorable variance (a favorable variance is credited to the same purpose) | `INV_GR_IR_CLEARING` at actual purchase cost | Standard value plus variance equals actual purchase cost | Receipt posting |
| Customer delivery issue | `INV_COGS` | `INV_INVENTORY` | Cost of issued quantity | Dispatch posting |
| Internal consumption issue | `INV_CONSUMPTION_EXPENSE` | `INV_INVENTORY` | Cost of issued quantity | Issue posting |
| Scrap or damage | `INV_SCRAP_EXPENSE` | `INV_INVENTORY` | Cost of scrapped quantity | Adjustment posting |
| Count gain | `INV_INVENTORY` | `INV_ADJUSTMENT_GAIN` | Variance quantity × valuation cost | Count posting |
| Count loss | `INV_ADJUSTMENT_LOSS` | `INV_INVENTORY` | Variance quantity × valuation cost | Count posting |
| Landed cost applied | `INV_INVENTORY` | `INV_LANDED_COST_CLEARING` | Allocated landed-cost amount | Allocation posting |
| Standard-cost revaluation increase | `INV_INVENTORY` | `INV_REVALUATION_RESERVE` | (New standard − old standard) × on-hand quantity | Revaluation posting |
| Standard-cost revaluation decrease | `INV_REVALUATION_RESERVE` | `INV_INVENTORY` | (Old standard − new standard) × on-hand quantity | Revaluation posting |
| NRV write-down | `INV_WRITE_DOWN_EXPENSE` | `INV_INVENTORY` | (Cost − NRV) × on-hand quantity | Write-down posting |
| Location transfer within a warehouse | `INV_INVENTORY` at the destination location | `INV_INVENTORY` at the source location | Same cost; net zero at legal-entity level | Posting |
| Inter-warehouse dispatch | `INV_STOCK_IN_TRANSIT` | `INV_INVENTORY` | Cost of dispatched quantity | Dispatch posting |
| Inter-warehouse receipt | `INV_INVENTORY` | `INV_STOCK_IN_TRANSIT` | Cost of received quantity | Destination receipt |
| Consignment consumption | `INV_COGS` or `INV_CONSUMPTION_EXPENSE` | `INV_CONSIGNMENT_CLEARING` | Consumed quantity × agreement cost | Consumption posting |
| Drop-ship delivery | `INV_COGS` | `INV_GR_IR_CLEARING` | Purchase quantity × purchase unit cost | Delivery posting |
| Document reversal | Mirror of the original | Mirror of the original | Negative of the original | Reversal posting |

Landed cost applied to a standard-cost receipt increases inventory value and flags the item for a
standard-cost review; it does not change the standard cost automatically.

#### 7.6.4 Worked journal examples

**Receipt.** 100 units at 10.00 USD: debit `INV_INVENTORY` 1,000.00 USD; credit
`INV_GR_IR_CLEARING` 1,000.00 USD. Debits equal credits.

**Issue.** 60 units from layers of 40 at 10.00 USD and 20 at 12.00 USD: debit `INV_COGS` 640.00 USD;
credit `INV_INVENTORY` 640.00 USD.

**Standard receipt.** 100 units at an actual 10.50 USD and a standard 10.00 USD: debit
`INV_INVENTORY` 1,000.00 USD and `INV_PRICE_VARIANCE` 50.00 USD; credit `INV_GR_IR_CLEARING`
1,050.00 USD.

**Landed cost.** 300.00 USD duty on a receipt: debit `INV_INVENTORY` 300.00 USD; credit
`INV_LANDED_COST_CLEARING` 300.00 USD. ACP later debits `INV_LANDED_COST_CLEARING` and credits
`AP_TRADE` when the freight invoice is posted.

**Count loss.** 3 units at 12.50 USD: debit `INV_ADJUSTMENT_LOSS` 37.50 USD; credit
`INV_INVENTORY` 37.50 USD.

#### 7.6.5 Acceptance, period, reversal, and rounding rules

1. Debits equal credits in the ledger's functional currency to the minor unit.
2. Every line carries an `account_purpose` mapped by GNL configuration; an unmapped purpose is
   rejected.
3. `source_event_id` is unique per ledger. A replay returns the original journal identifier and posts
   nothing new.
4. The posting period must be `Open`, or `SoftClosed` with adjustment authority; otherwise the move
   stays `VALUATION_PENDING`. When automatic posting is disabled, the journal waits for Cost Accountant
   review before submission.
5. A posted journal is immutable. A correction is a reversal or a new revaluation journal.
6. A reversal mirrors every line, references `reverses_journal_id`, and uses the configured
   reversal-date rule.
7. Foreign-currency receipts and issues retain the transaction amount and rate; the functional amount
   is rounded once per line; any residual is added as a `ROUNDING` line so the journal balances exactly.
8. Inventory journals carry the warehouse, location, and item dimensions; cost of goods sold also
   carries the cost object supplied by the demand.
9. A GNL rejection leaves the stock move unposted and preserves the rejection reason for correction
   and retry. No stock ledger entry is recorded before journal acceptance.
10. `INV_GR_IR_CLEARING` is credited by INV at receipt and debited by ACP at invoice. INV reports the
    open GR/IR balance but never posts the payable.

#### 7.6.6 No-duplicate-posting matrix

| Business fact | INV | ACP | ACR | GNL |
|---|---|---|---|---|
| Goods receipt | Posts inventory and GR/IR clearing | No posting at receipt | No posting | Accepts INV journal |
| Supplier invoice | No posting | Posts GR/IR clearing and trade payable | No posting | Accepts ACP journal |
| Customer delivery from stock | Posts COGS and inventory | No posting | No posting | Accepts INV journal |
| Drop-ship delivery | Posts COGS and GR/IR clearing | Posts GR/IR clearing and payable on the purchase invoice | No posting | Accepts both journals |
| Customer invoice | No posting | No posting | Posts receivable, revenue, and output tax | Accepts ACR journal |
| Landed cost determination | Posts inventory and landed-cost clearing | Posts clearing and payable when the freight invoice arrives | No posting | Accepts both journals |
| Count, adjustment, revaluation, write-down | Posts the inventory value effect | No posting | No posting | Accepts INV journal |
| Consignment consumption | Posts COGS and consignment clearing | Posts clearing and payable at settlement | No posting | Accepts both journals |

Only one module posts a given business fact. If ACP or ACR receives an inventory value request, the
answer is that INV owns it; no compensating inventory entry is posted by the requester.

### 7.7 Standalone and Degraded Modes

| Missing peer | Capability lost | What still works | Actor message | Retained data | Production permission |
|---|---|---|---|---|---|
| PUR | Purchase receipt request and over-receipt control | Manual receipt with supplier, item, quantity, cost, and approval | "Receipt is manual and unmatched." | Receipt request reference, declared value, approval | Allowed with Inventory Manager approval. |
| SAL | Sales reservation and delivery request | Manual reservation and delivery with the same ATP and FEFO rules | "Delivery is manual; sales reference is external." | Demand reference, customer, lot allocation | Allowed. |
| GNL | Journal acceptance and period status | Stock ledger and valuation continue; journals queue as `VALUATION_PENDING` | "Inventory value is not yet accepted by the ledger." | Journal payload, rejection reason, retry count | Not permitted beyond five business days; Financial Controller approval required. |
| ACP | Invoice matching and GR/IR clearing visibility | Receipt and cost evidence remain available; matching is manual | "The receipt is not matched to a supplier invoice." | Receipt value, GR/IR amount, supplier reference | Allowed. |
| ACR | Delivery cost feedback and margin | Delivery cost remains in INV; margin is manual | "Delivery cost is not sent to receivables." | COGS, journal, delivery reference | Allowed. |
| GEC | Landed-cost determination | Manual landed-cost entry with evidence and approval | "Landed cost is manual." | Cost type, amount, basis, evidence | Allowed. |
| MDM | Commercial item description | Local stock item and stock attributes continue | "Commercial item data is local." | Local item description | Allowed. |
| MFG | Material issue and finished-goods receipt | Not available in this version | "Manufacturing is not integrated." | None | Not applicable. |

A degraded-mode result is marked on the stock document, the ledger entry, and the affected report. A
manual receipt is never presented as an interface receipt, and a queued journal is never presented as
posted.

### 7.8 Contract Test Scenarios

1. **Purchase receipt:** 100 units at 10.00 USD → 100 units on hand, inventory debit 1,000.00 USD, GR/IR
   credit 1,000.00 USD.
2. **Receipt replay:** the same `receipt_request_id` → one receipt and no duplicate stock.
3. **Over-receipt:** 105 units against a 0% tolerance → INV-E-043, no posting.
4. **Reservation and ATP:** available 350, demand 120 → allocated 120, ATP 400 after inbound and
   safety stock.
5. **Shortage:** demand 400 against available 350 under `BLOCK` → INV-E-011.
6. **FEFO:** lots expiring January and March → January allocated first; expired lot excluded.
7. **FIFO issue:** 150 units from 100 at 10.00 and 100 at 12.00 → 1,600.00 USD cost.
8. **WAV receipt:** 100 at 12.345678 plus 50 at 13.333333 plus 10.00 landed → 12.741600 average,
   1,911.24 value.
9. **Count loss:** 97 counted against 100 at 12.50 → −37.50 USD journal, approved and posted once.
10. **Count segregation:** preparer approves above threshold → INV-E-030.
11. **Landed cost:** 100.00 USD over three equal lines → 33.33, 33.33, 33.34; replay is idempotent.
12. **Period close:** 20.00 USD ledger-to-GNL difference → INV-E-029 and close blocked.
13. **Reversal:** posted 1,000.00 USD receipt reversed → mirror entries and reversal journal; second
    reversal rejected with INV-E-012.

---

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| INV-RPT-001 | Stock on hand | Item × warehouse × location × lot | As-of date, warehouse, item, lot, include blocked | On hand, reserved, blocked, available, UOM, status | Reconciles physical and ledger quantity. |
| INV-RPT-002 | Stock ledger and movement | Ledger entry | Date range, warehouse, item, move type | Sequence, date, document, item, location, lot, qty delta, value delta, journal | Proves every balance from posted entries. |
| INV-RPT-003 | Availability and ATP | Item × warehouse × as-of date | Warehouse, item, ATP horizon | On hand, reserved, blocked, available, confirmed inbound, safety stock, ATP | Explains the promise position. |
| INV-RPT-004 | Reservation register | Reservation | Warehouse, status, demand type, expiry | Demand reference, item, qty, lot, priority, status, expiry, age | Reconciles reserved quantity to open demand. |
| INV-RPT-005 | Reorder and shortage | Item × warehouse | Warehouse, planner, include zero stock | Reorder point, available, inbound, suggested order, lead time, shortage | Drives replenishment without creating a purchase order. |
| INV-RPT-006 | Inventory valuation | Item × warehouse × valuation method | Date, warehouse, item, method | Quantity, unit cost, inventory value, layer count, standard cost, variance | Reconciles inventory value to the valuation basis. |
| INV-RPT-007 | Valuation to GNL reconciliation | Legal entity × warehouse × account purpose | Period, ledger, warehouse | Stock ledger value, GNL balance, difference, status, case reference | Proves the inventory account reconciles to GNL. |
| INV-RPT-008 | Stock count variance | Count line | Count, warehouse, date, variance threshold | System qty, counted qty, variance qty, variance value, reason, recount, approval | Supports count approval and posting. |
| INV-RPT-009 | Lot and serial traceability | Lot or serial × movement | Lot, serial, item, date range | Receipt, supplier, put-away, issue, customer, return, quantity, status | Supports recall and audit. |
| INV-RPT-010 | Expiry and shelf-life aging | Lot | Warehouse, item, expiry window, status | Expiry date, days remaining, quantity, blocked quantity, location | Prevents expiry loss and supports FEFO. |
| INV-RPT-011 | Slow-moving and obsolete | Item × warehouse | Period, days since movement, value threshold | Last movement, days idle, quantity, value, last issue, provision candidate | Supports NRV review. |
| INV-RPT-012 | Landed cost allocation | Allocation × receipt line | Receipt, determination, cost type, period | Cost type, amount, basis, allocated amount, journal, status | Proves landed cost reached inventory once. |
| INV-RPT-013 | Consignment stock | Agreement × item × warehouse | Supplier, warehouse, agreement, period | On-hand consignment, consumed, settled, excluded value, age | Reconciles supplier-owned stock and settlement. |
| INV-RPT-014 | In-transit and cross-dock | Transfer or cross-dock document | Date range, warehouse, status | Dispatched, received, in transit, age, variance, cross-dock window | Reconciles inter-warehouse movement. |
| INV-RPT-015 | Inventory turnover | Item or warehouse × period | Period, warehouse, item group | COGS, average inventory, turnover, days of inventory, annualized turnover | Supports working-capital review. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id`, states its as-of date or period, and shows the currency and
   unit of measure.
2. A quantity total reconciles to the stock ledger; a value total reconciles to the general ledger or
   reports the difference explicitly.
3. A historical report uses the valuation method, standard cost, and policy effective on the report
   date; it does not retroactively apply a later change.
4. A report never includes supplier-owned consignment stock in owned quantity or value without a
   separate column.
5. A report that supports a posting or a close shows the approval status, the actor, and the evidence
   reference.
6. Every report drills down to the stock document, move, lot, serial, count, or journal referenced by
   its key columns.
7. Typical recipients are warehouse operations, inventory control, cost accounting, purchasing, sales,
   internal audit, and external audit; access is limited to the roles that need the report.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Item and warehouse setup | Inventory Manager | Financial Controller for valuation changes | Inventory Manager | Internal Auditor |
| Purchase receipt | Warehouse Operator | Warehouse Supervisor for over-receipt | Warehouse Operator | Internal Auditor |
| Blind receipt | Warehouse Supervisor | Inventory Manager | Warehouse Supervisor | Internal Auditor |
| Reservation | Sales Administrator | Warehouse Supervisor for override | Warehouse Operator | Internal Auditor |
| Issue and delivery | Warehouse Operator | Warehouse Supervisor for negative stock | Warehouse Operator | Internal Auditor |
| Stock count | Warehouse Operator | Inventory Manager above threshold | Inventory Controller | Internal Auditor |
| Manual adjustment | Warehouse Supervisor | Inventory Manager above threshold | Inventory Controller | Internal Auditor |
| Standard-cost change and revaluation | Cost Accountant | Financial Controller | Cost Accountant | Internal Auditor |
| Document reversal | Inventory Controller | Inventory Manager or Financial Controller | Inventory Controller | Internal Auditor |
| Consignment settlement | Cost Accountant | ACP Specialist | ACP Specialist | Internal Auditor |

No actor may approve a receipt they entered, a count they counted, an adjustment they prepared, or a
revaluation they calculated. The actor who posts a document must be authorized for the warehouse and
legal entity.

### 9.2 Approval Matrix

| Item | Warehouse Supervisor | Inventory Manager | Financial Controller | Notes |
|---|---|---|---|---|
| Receipt within tolerance | Required | Not required | Not required | Operational acceptance. |
| Over-receipt above tolerance | Advisory | Required | Not required | Supplier and purchasing evidence required. |
| Blind receipt | Required | Required | Not required | Reason and evidence mandatory. |
| Negative stock under `APPROVAL` | Required | Required | Advisory | Case opened and reviewed. |
| Count variance up to 1,000.00 USD | Required | Advisory | Not required | Tolerance and explanation apply. |
| Count variance above 1,000.00 USD | Required | Required | Advisory | Financial Controller consulted for material value. |
| Manual adjustment up to 500.00 USD | Required | Advisory | Not required | Reason code mandatory. |
| Manual adjustment above 500.00 USD | Required | Required | Required above 10,000.00 USD | Evidence retained. |
| Standard-cost change | Advisory | Required | Required | Effective date and impact analysis. |
| NRV write-down | Not required | Required | Required | NRV evidence mandatory. |
| Document reversal | Required | Required | Required above 10,000.00 USD | Original and reason linked. |

Thresholds are configuration and may be set lower by legal entity. Delegation is permitted only with
a recorded delegate and the same segregation constraint.

### 9.3 Audit Trail

Every stock document, move, ledger entry, reservation, count, approval, revaluation, landed-cost
allocation, consignment consumption, and reversal records the actor, role, timestamp, tenant, object,
prior and new state, reason, source, and evidence reference. The stock ledger and the valuation journal
reference are append-only. A posted document, a posted ledger entry, a posted count, and a posted
revaluation are immutable; a correction creates a linked reversal or adjustment. The audit trail
retains the original interface reference, the degraded-mode flag, and the approval chain.

### 9.4 Reconciliation and Period Controls

1. **Quantity:** SUM(stock ledger quantity) = on-hand balance = available + reserved + blocked.
2. **Value:** SUM(stock ledger value) = inventory valuation report = GNL inventory account balance,
   within zero or the configured rounding tolerance.
3. **GR/IR:** receipt credits minus ACP invoice debits = open GR/IR balance; an aged balance is
   investigated.
4. **FIFO layers:** SUM(layer qty remaining) = FIFO on-hand quantity; layer value = inventory value.
5. **Counts:** posted count variance = adjustment quantity; every variance has an approval.
6. **Transfers:** dispatched quantity − received quantity = in-transit quantity; no negative transit.
7. **Consignment:** consignment on hand − consumed = supplier-owned balance; owned value excludes it.
8. **Period control:** an inventory period is `OPEN`, `RECONCILING`, `CLOSED`, or `REOPENED`. Normal
   postings are accepted only in `OPEN`; `RECONCILING` accepts adjustment postings with authority;
   `CLOSED` accepts none until reopened by the Financial Controller with a reason.
9. **Close sequence:** cut off receipts and issues, complete counts, apply landed cost, resolve negative
   stock and uncosted moves, reconcile quantity and value to GNL, obtain sign-off, close, and roll
   forward.
10. **Break handling:** every difference above tolerance opens a case with an owner, an age, and
    evidence; the period cannot close with an open value case.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Stock item and warehouse master | Life of the item or warehouse plus the configured period | Yes | Includes valuation method history. |
| Stock document and move | Configured period, not less than the financial record period | Yes | Includes approvals and reversal links. |
| Stock ledger and valuation journal | Configured period, not less than the statutory accounting period | Yes | Immutable; reconstructed from entries. |
| Count, recount, and adjustment evidence | Configured period | Yes | Includes counter, approver, and reason. |
| Lot, serial, and traceability record | Product life plus the configured period | Yes | Supports recall and warranty. |
| Landed-cost determination and allocation | Configured period | Yes | Includes GEC reference and currency rate. |
| Consignment agreement and settlement | Agreement life plus the configured period | Yes | Includes ownership and consumption evidence. |
| Period reconciliation and sign-off | Configured period | Yes | Includes the close checklist. |

Inventory records may be subject to audit, customs, quality, or product-safety retention rules. The
tenant configures retention by record class; a legal hold blocks deletion and is itself audited.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| INV-CFG-001 | Default valuation method | enum(FIFO/WAV/STANDARD) | FIFO | Tenant | Applied to a new item when no method is chosen. |
| INV-CFG-002 | Cost decimal precision | integer | 6 | Tenant | Decimal places for unit costs and averages. |
| INV-CFG-003 | Valuation rounding mode | enum(HALF_UP/DOWN/UP) | HALF_UP | Tenant | Rounding of inventory values and journals. |
| INV-CFG-004 | Negative stock policy | enum(BLOCK/APPROVAL/ALLOW) | BLOCK | Tenant, warehouse | Blocks, requires approval, or allows negative stock. |
| INV-CFG-005 | ATP horizon | integer (days) | 30 | Tenant | Includes confirmed inbound within this window. |
| INV-CFG-006 | Reservation expiry | integer (days) | 7 | Tenant | Releases stale reservations. |
| INV-CFG-007 | Count variance tolerance | money | 100.00 | Legal entity | Recount and explanation threshold. |
| INV-CFG-008 | Count approval threshold | money | 1,000.00 | Legal entity | Inventory Manager approval level. |
| INV-CFG-009 | Adjustment approval threshold | money | 500.00 | Legal entity | Second approval level. |
| INV-CFG-010 | Landed-cost tolerance | percent | 2.00 | Tenant | Variance above this requires Cost Accountant review. |
| INV-CFG-011 | Expiry warning days | integer | 30 | Tenant | Warning window before a lot expires. |
| INV-CFG-012 | FEFO required | bool | true | Tenant | Enforces earliest-expiry allocation. |
| INV-CFG-013 | Blind count default | bool | true | Warehouse | Hides ledger quantity during counting. |
| INV-CFG-014 | Receipt without purchase order | bool | false | Tenant | Enables blind receipts with approval. |
| INV-CFG-015 | Over-receipt tolerance | percent | 0.00 | Tenant, supplier | Allowed excess above the ordered quantity. |
| INV-CFG-016 | Reorder demand lookback | integer (days) | 90 | Tenant | Window for average daily demand. |
| INV-CFG-017 | Default safety stock days | integer (days) | 7 | Tenant | Safety stock when the item has no explicit value. |
| INV-CFG-018 | Consignment settlement trigger | enum(CONSUMPTION/SALE/PERIOD_END) | CONSUMPTION | Tenant | When supplier ownership transfers. |
| INV-CFG-019 | Drop-ship costing basis | enum(PURCHASE_PRICE/STANDARD/LAST_COST) | PURCHASE_PRICE | Tenant | Cost used for a drop-ship COGS entry. |
| INV-CFG-020 | Cross-dock window | integer (hours) | 24 | Warehouse | Maximum receipt-to-dispatch interval. |
| INV-CFG-021 | Auto-post valuation journals | bool | true | Tenant | Posts automatically; when false, journals queue for review. |
| INV-CFG-022 | Allow negative stock at period close | bool | false | Legal entity | Blocks close when false. |
| INV-CFG-023 | Barcode format | enum(INTERNAL/GS1/EAN/UPC/MIXED) | MIXED | Warehouse | Recognized barcode families. |
| INV-CFG-024 | Stock ledger retention | integer (years) | 10 | Tenant | Minimum retention of ledger and evidence. |

Configuration is effective-dated and approved. A change to valuation method, negative-stock policy, or
approval threshold requires a recorded reason and applies only from its effective date.

---

## 11. Edge Cases and Error Handling

1. **A receipt arrives before the purchase order is approved.** Stock is held in receiving quarantine;
   posting requires the approved request or an authorized blind receipt.
2. **A supplier delivers more than ordered.** Receipt is blocked above the over-receipt tolerance until
   an authorized approver accepts the excess with evidence.
3. **A delivery is short.** The reservation remains partially fulfilled and the shortfall stays
   reserved or is released by the sales administrator.
4. **A lot expires while it is reserved.** The reservation is reallocated to a valid lot or the demand
   is shorted; the expired lot is blocked and the expiry event is published.
5. **A serial is returned after delivery.** The serial becomes `RETURNED`, is inspected, and is either
   returned to stock or quarantined; the original delivery remains traceable.
6. **A transfer loses stock in transit.** The receipt is short, the difference remains in transit, and
   a shortage case is opened with INV-E-035.
7. **A count is taken during a live receipt.** The freeze prevents the receipt from posting until the
   count cut-off, or the receipt is included in the count scope.
8. **A count variance is exactly at tolerance.** No recount is required; approval still follows the
   matrix for the variance value.
9. **The standard cost changes mid-period.** The change applies from its effective date; earlier issues
   keep the standard cost used at posting.
10. **A landed cost arrives after the receipt but before close.** It is allocated to the receipt and
    updates layers or average; after close it is rejected with INV-E-022.
11. **A freight invoice differs from the landed-cost accrual.** ACP posts the difference to its price
    variance or requests a cost adjustment; INV does not accept a second posting of the same
    determination.
12. **A FIFO layer is exhausted exactly.** The layer becomes `EXHAUSTED` and the next issue uses the
    next layer; no zero-quantity layer is reopened.
13. **A weighted average has a rounding residual.** The residual is posted to `ROUNDING`; the inventory
    value and the journal remain balanced.
14. **A negative stock position is allowed temporarily.** It is costed at the last valid cost, flagged,
    reported, and must be resolved before close.
15. **A consignment supplier changes ownership terms.** The agreement is end-dated and a new agreement
    applies prospectively; existing stock keeps its original ownership evidence.
16. **A drop-ship is cancelled after supplier dispatch.** The COGS entry is reversed and the purchase
    and sales references are retained for dispute evidence.
17. **A barcode is scanned twice.** The duplicate window rejects the second scan; the operator confirms
    the quantity explicitly instead of rescanning.
18. **A mobile device reconnects with a stale location.** The affected captures are rejected with
    INV-E-004 and listed in the conflict report; the operator re-routes them.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. A stock item is a tangible item held or moved by the organization; services and non-stock items are
   excluded from quantity valuation.
2. The legal entity's functional currency and the ledger's chart of accounts are available through GNL
   configuration; INV stores the functional value and the transaction value.
3. Purchase price and supplier identity come from PUR; INV does not negotiate or approve purchase
   price.
4. Sales demand, customer identity, and delivery priority come from SAL; INV does not price or invoice
   the customer.
5. Landed cost is a confirmed determination from GEC or an approved manual entry with evidence.
6. Barcode labels are produced by the organization or its supplier; INV defines the business mapping,
   not the printing hardware.
7. Manufacturing is not part of this release; material issue and finished-goods receipt will reuse the
   issue and receipt contracts when MFG exists.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| INV-OQ-001 | Does the commercial item master (MDM) or INV own item creation and description? | Item ownership and duplicate maintenance. | Let MDM own commercial attributes and INV own stock attributes; link by item ID. |
| INV-OQ-002 | Should a standard-cost change require Financial Controller approval in every tenant? | Cost control versus operational speed. | Default to approval above a configured value impact. |
| INV-OQ-003 | When does ownership transfer for consignment stock: consumption, sale, or period end? | Inventory value and supplier payable. | Keep the trigger configurable per agreement; default to consumption. |
| INV-OQ-004 | At what point is drop-ship COGS recognized: supplier dispatch or customer delivery? | Cut-off and revenue matching. | Recognize at customer delivery confirmation; retain supplier dispatch evidence. |
| INV-OQ-005 | Should inter-warehouse transfers be valued at cost or at a transfer price? | Legal-entity profit and inventory value. | Default to cost; a transfer-price policy is a separate approved configuration. |
| INV-OQ-006 | Which allocation basis applies to a mixed container with freight, duty, and insurance? | Landed-cost accuracy. | Allow a basis per cost type; default duty to value, freight to weight or volume. |
| INV-OQ-007 | Is a temporary negative stock position ever acceptable in production? | Control versus service level. | Permit only under `APPROVAL`, with a case and a close gate. |
| INV-OQ-008 | How are customer returns handled: as a new receipt or as a reversal of the issue? | Traceability and valuation. | Use a new receipt linked to the original delivery; never reverse a delivered issue silently. |
| INV-OQ-009 | Are catch-weight or variable-unit items in scope? | UoM and valuation complexity. | Defer; if required, add a dual-quantity policy as a minor version. |
| INV-OQ-010 | Which manufacturing contracts are needed for material issue and finished goods? | Future integration. | Reuse EXT-INV issue and receipt patterns; define the MFG contract in a later version. |
| INV-OQ-011 | Should inventory be revalued for foreign-currency purchase price changes before payment? | FX and cost accuracy. | Revalue only on a confirmed cost adjustment; MCR owns unrealized FX. |
| INV-OQ-012 | What evidence is sufficient for a net realizable value write-down? | Audit and valuation. | Require a documented selling-price or replacement-cost source approved by the Financial Controller. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Inventory documentation, Odoo 17.0 | Odoo S.A. | https://www.odoo.com/documentation/17.0/applications/inventory_and_mrp/inventory.html | Warehouse, receipt, delivery, and inventory concepts | 2026-12-09 |
| S2 | Using inventory valuation, Odoo 17.0 | Odoo S.A. | https://www.odoo.com/documentation/17.0/applications/inventory_and_mrp/inventory/product_management/inventory_valuation/using_inventory_valuation.html | FIFO, average cost, and automated valuation concepts | 2026-12-09 |
| S3 | Barcode documentation, Odoo 17.0 | Odoo S.A. | https://www.odoo.com/documentation/17.0/applications/inventory_and_mrp/barcode.html | Barcode capture and warehouse operation concepts | 2026-12-09 |
| S4 | Stock Reconciliation | ERPNext / Frappe Technologies | https://docs.frappe.io/erpnext/stock-reconciliation | Physical count, valuation rate, and difference-account concepts | 2026-12-09 |
| S5 | Stock Ledger Report | ERPNext / Frappe Technologies | https://docs.frappe.io/erpnext/stock-ledger | Stock ledger and movement history concepts | 2026-12-09 |
| S6 | IAS 2 Inventories | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-2-inventories/ | Cost formulas, lower of cost and NRV, and expense recognition | 2026-12-09 |

These sources are public functional or standards documentation. No vendor source code, repository,
database schema, or private interface was used. The sources informed terminology and common inventory
practice; the requirements, rules, data model, and contracts are the project's own business analysis.

### 13.2 Derivation Notes

1. **(S)** IAS 2 describes FIFO and weighted average cost formulas for interchangeable inventory, the
   lower-of-cost-and-net-realizable-value measurement, and recognition of the carrying amount as an
   expense when revenue is recognized. INV restates these as valuation methods, the NRV write-down, and
   the issue-to-COGS posting.
2. **(S)** Public inventory documentation describes receipts, deliveries, internal transfers, physical
   counts, valuation layers, and stock-ledger movement histories as separate operational concepts. INV
   combines them into one stock-move and stock-ledger model with explicit ownership boundaries.
3. **(S)** Public barcode documentation describes item, location, lot, serial, and logistic-label capture in
   warehouse operations. INV adopts the business validation and duplicate protection, not a device or
   printing technology.
4. **(D)** The separation of inventory value from commercial price is the project's business decision:
   INV posts the inventory side, ACP posts the payable, and ACR posts revenue and receivable. This
   prevents the same goods receipt from being valued twice.
5. **(D)** The GR/IR clearing design, the landed-cost clearing purpose, the consignment clearing
   purpose, and the no-duplicate-posting matrix are derived from the project's accounting ownership
   model and the need for a clean subledger-to-GNL reconciliation.
6. **(D)** The negative-stock policy, count approval matrix, reservation expiry, ATP horizon, and
   reorder formula are policy choices expressed as configuration, not universal rules.
7. **(D)** The requirement that a posted move is corrected only by reversal follows from audit and
   cut-off needs; it is not a claim about any vendor's implementation.
8. **(D)** The allocation of landed cost by value, quantity, weight, or volume and the residual rule are
   the project's design for making the allocated total equal the source amount.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| INV-FR-001 | Create a stock item | Must | 3.1 |
| INV-FR-002 | Maintain unit-of-measure conversions | Must | 3.1 |
| INV-FR-003 | Create a warehouse and storage locations | Must | 3.1 |
| INV-FR-004 | Set an item-warehouse stock policy | Must | 3.1 |
| INV-FR-005 | Define a reorder rule | Should | 3.1 |
| INV-FR-006 | Receive goods against a purchase receipt request | Must | 3.2 |
| INV-FR-007 | Receive goods without a purchase order | Should | 3.2 |
| INV-FR-008 | Put away received stock | Must | 3.2 |
| INV-FR-009 | Receive consignment stock | Should | 3.2 |
| INV-FR-010 | Reserve stock for demand | Must | 3.3 |
| INV-FR-011 | Calculate availability and ATP | Must | 3.3 |
| INV-FR-012 | Release or expire a reservation | Must | 3.3 |
| INV-FR-013 | Issue stock to a cost object | Must | 3.3 |
| INV-FR-014 | Enforce the negative-stock policy | Must | 3.3 |
| INV-FR-015 | Pick and stage an outbound delivery | Must | 3.3 |
| INV-FR-016 | Transfer stock within a warehouse | Must | 3.4 |
| INV-FR-017 | Transfer stock between warehouses | Must | 3.4 |
| INV-FR-018 | Cross-dock a receipt to demand | Should | 3.4 |
| INV-FR-019 | Drop-ship a customer delivery | Should | 3.4 |
| INV-FR-020 | Create a stock count | Must | 3.5 |
| INV-FR-021 | Capture count quantities and recount | Must | 3.5 |
| INV-FR-022 | Review and approve count variances | Must | 3.5 |
| INV-FR-023 | Post a count variance | Must | 3.5 |
| INV-FR-024 | Record a manual adjustment or scrap | Must | 3.5 |
| INV-FR-025 | Assign a lot and expiry on receipt | Must | 3.6 |
| INV-FR-026 | Assign and validate serial numbers | Must | 3.6 |
| INV-FR-027 | Allocate by FEFO and block expired stock | Must | 3.6 |
| INV-FR-028 | Trace lot and serial genealogy | Must | 3.6 |
| INV-FR-029 | Value a receipt | Must | 3.7 |
| INV-FR-030 | Value an issue and recognize cost | Must | 3.7 |
| INV-FR-031 | Apply a standard-cost revaluation | Should | 3.7 |
| INV-FR-032 | Consume a landed-cost determination | Must | 3.7 |
| INV-FR-033 | Write down inventory to net realizable value | Should | 3.7 |
| INV-FR-034 | Reconcile the stock ledger to the general ledger | Must | 3.7 |
| INV-FR-035 | Post stock ledger entries with the valuation journal | Must | 3.8 |
| INV-FR-036 | Reverse a posted stock document | Must | 3.8 |
| INV-FR-037 | Close an inventory period | Must | 3.8 |
| INV-FR-038 | Capture a stock movement by barcode | Should | 3.9 |
| INV-FR-039 | Capture stock movements offline on a mobile device | Should | 3.9 |
| INV-FR-040 | Produce inventory reports | Must | 3.10 |
| INV-FR-041 | Publish inventory events | Must | 3.10 |
| INV-FR-042 | Operate without sales, purchase, or landed-cost peers | Must | 3.10 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **ATP** | Available-to-promise: available stock plus confirmed inbound within the horizon minus safety stock. |
| **Available** | On hand minus reserved minus blocked. |
| **Base unit** | The unit in which stock is held and valued. |
| **Blocked stock** | Quantity physically present but unavailable, such as quarantine, damaged, or expired stock. |
| **Consignment stock** | Supplier-owned stock held by the organization until consumption or sale. |
| **Count variance** | Counted quantity minus frozen ledger quantity. |
| **Cross-dock** | Receipt and dispatch through staging without long-term storage. |
| **Drop-ship** | Direct supplier-to-customer delivery without organizational custody. |
| **FEFO** | First-expired-first-out allocation. |
| **FIFO** | First-in-first-out cost layer consumption. |
| **GR/IR clearing** | Account holding the value of goods received but not yet invoiced. |
| **Inventory period** | The accounting window for inventory valuation reconciliation and close. |
| **Item-warehouse policy** | An effective-dated override of negative-stock, reservation, put-away, and barcode rules for one item at one warehouse. |
| **Landed cost** | Duty, freight, insurance, or handling cost needed to bring stock to its present condition and location. |
| **Lot (batch)** | A quantity of an item produced or received together under one lot number. |
| **Negative stock** | A stock balance below zero, permitted only under the configured policy. |
| **Net realizable value (NRV)** | Estimated selling price less costs to complete and sell. |
| **On hand** | Posted quantity physically present at a location. |
| **Reservation** | A commitment of available stock to a demand. |
| **Serial number** | A unique identifier for one physical unit of an item. |
| **Standard cost** | A fixed unit cost for a period, with variances recorded separately. |
| **Stock ledger** | The immutable quantity and value record of every stock move. |
| **Stock move** | A single movement of an item between locations or into or out of stock. |
| **Stock document** | A receipt, issue, transfer, or adjustment that groups stock moves. |
| **Transit stock** | Stock dispatched between warehouses and not yet received at the destination. |
| **Valuation layer** | A FIFO layer with quantity received, quantity remaining, and unit cost. |
| **Weighted average cost (WAV)** | A moving average unit cost recalculated on each receipt. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create stock items, units of measure, conversions, warehouses, and locations.
- [ ] Implement item-warehouse policy, negative-stock policy, reorder rules, and valuation methods.
- [ ] Implement receipts, blind receipts, put-away, consignment receipts, and receipt reversal.
- [ ] Implement reservations, availability, ATP, release, expiry, picking, staging, and issue.
- [ ] Implement location and warehouse transfers, in-transit stock, cross-dock, and drop-ship.
- [ ] Implement counts, blind count, recount, variance approval, adjustment, and scrap.
- [ ] Implement lot, serial, expiry, FEFO, quarantine, and forward/backward traceability.
- [ ] Implement FIFO layers, weighted average, standard cost, variance, revaluation, and NRV write-down.
- [ ] Implement landed-cost allocation and the GEC and manual entry modes.
- [ ] Implement the immutable stock ledger, valuation journals, reversal, and period close.
- [ ] Implement barcode and offline mobile capture with duplicate protection.
- [ ] Implement the interfaces in §7 with the stubs, idempotency, and conformance scenarios.
- [ ] Implement the reports in §8, the controls in §9, and the configuration in §10.
- [ ] Recompute the worked examples in §4, §5, and §7.6 and confirm debits equal credits.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All INV tables use `NUMERIC` for money, unit costs, quantities, rates,
   percentages, and values. No `money`, `real`, `double precision`, `float4`, or `float8` is used for a
   business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Inventory quantities, unit costs, values, and
   percentages use exact decimal arithmetic; binary floating point is not used. JSON payloads carry
   decimals as strings.
3. **Tenant-leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
   No cross-tenant stock item, warehouse, move, lot, or ledger reference is permitted. ISO currency
   codes and ISO country codes are global reference data; unit-of-measure codes are tenant-configured
   reference data. Every tenant-specific item, warehouse, location, policy, move, and valuation record
   carries `tenant_id`.
4. **Cost precision.** Unit costs and averages are held to at least 6 decimal places; final values and
   journals are rounded to the currency minor unit with the configured rounding mode.
5. **Immutability.** Posted stock moves, stock ledger entries, valuation journals, approved counts, and
   closed periods are immutable; correction is by reversal or a new adjustment.
6. **Dates and periods.** Business dates are ISO 8601 Gregorian; timestamps carry an offset; posting
   dates select the inventory period and the GNL accounting period.
7. **Ids and idempotency.** Item, warehouse, move, lot, serial, reservation, count, valuation, and
   journal identifiers are opaque UUIDs. Event identifiers and idempotency keys are stable and unique.
8. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, the arithmetic in §4, §5, and §7.6, and the reconciliation checks in §9.4.

---
