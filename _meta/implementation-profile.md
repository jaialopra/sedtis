# Implementation Profile — PostgreSQL, Exact Decimals, and Tenancy

**Version:** 2.3.0  
**Date:** 2026-12-11  
**Status:** Normative for implementation; business behavior remains governed by each module `SPEC.md`  
**Applies to:** All 36 core module specifications; the 26 planned vertical directories are not covered until they have a `SPEC.md`

> This profile records the cross-cutting platform decisions that the project has now fixed:
> **PostgreSQL everywhere**, **Java `BigDecimal`-equivalent exact decimals everywhere**, and a
> **`tenant_id` discriminator that is the leading part of every tenant-scoped natural key**. It does
> not replace any business requirement. If this profile conflicts with a module's business rule, the
> business rule wins and this profile is corrected.

---

## 1. Scope and Relationship to the Functional Specs

- The module `SPEC.md` files define **what the business needs** and remain implementation-independent
  in their main sections.
- This profile defines **how the fixed platform constraints must be honored** when those specs are
  implemented. Each module restates the applicable constraints in its own **Appendix D — Platform
  Conformance**, so a module team can build without reading this file.
- SQL DDL, physical indexes, partitioning, and migration scripts are still out of scope for the
  functional specs. This profile states only the constraints that affect correctness, keys, and
  numeric semantics.
- The database is **PostgreSQL 16 or later** (17/18 compatible). No other database is supported
  unless this profile is revised.
- The implementation language is assumed to include Java (the user's `BigDecimal` requirement); the
  same decimal semantics apply to any other language using its arbitrary-precision decimal type.

---

## 2. Exact Decimal Model (BigDecimal-Equivalent)

### 2.1 Canonical Rule

Every monetary amount, exchange rate, quantity, percentage, hours figure, tax rate, depreciation
rate, and allocation share is an **exact base-10 decimal with arbitrary precision and an explicit
scale**. Binary floating point is prohibited in:

- Java fields, DTOs, entities, calculations, and comparisons.
- JSON and CSV payloads.
- PostgreSQL columns and expressions.
- Scripting-language values and intermediate results.
- Interface and event payloads.

The canonical type is called **`ExactDecimal`** in the specs. Its concrete representations are:

| Context | Representation |
|---|---|
| Java | `java.math.BigDecimal` |
| PostgreSQL | `NUMERIC(p,s)` (never `money`, `real`, `double precision`, `float4`, `float8`) |
| JSON | Decimal **string**, e.g. `"1234.56"`; never a JSON number for money |
| CSV/import | Decimal string with `.` as decimal separator, no thousands separators |
| Pseudocode/spec | Decimal string or `decimal(p,s)` |

### 2.2 Java Rules

1. Construct `BigDecimal` from `String` or `char[]`: `new BigDecimal("1234.56")`. Never use
   `new BigDecimal(double)` or `BigDecimal.valueOf(double)` for business amounts.
2. Never call `doubleValue()`, `floatValue()`, or `doubleValueExact()` in business calculations,
   comparisons, serialization, or persistence. A boundary that must accept a binary value converts
   through its canonical decimal string and is treated as an external defect.
3. Compare numeric values with `compareTo(...) == 0`, not `equals(...)`. `equals` also compares scale,
   so `1.0` and `1.00` are different under `equals` but equal under `compareTo`.
4. Round only at the points named by the module specification, using
   `setScale(scale, RoundingMode.HALF_UP)` unless a statutory rule states another mode. Do not round
   intermediate values merely to make a display fit.
5. Preserve the declared scale on persisted business values. Display formatting is separate from
   stored scale.
6. Never use `MathContext` that silently reduces precision below the module's stated calculation
   precision. Default calculation precision is at least 34 significant digits; final monetary results
   round to the target currency minor units or the posting scale.
7. JSON serialization uses a decimal string. A serializer that emits a JSON number is non-conforming
   for money.
8. JDBC uses `PreparedStatement.setBigDecimal` and `ResultSet.getBigDecimal`. JPA uses
   `@Column(precision = ..., scale = ...)` with a `BigDecimal` attribute.
9. No `float`, `double`, `Float`, `Double`, or primitive `double` field may represent a business
   amount, rate, quantity, percentage, or hours value.
10. No business numeric value may use `double` or `float`. Analytical ratios, if needed, are computed
    with `BigDecimal`; any approximate presentation value is derived after the exact calculation and
    never feeds a business decision, posting, payment, tax, payroll, or depreciation result.

### 2.3 PostgreSQL Rules

1. Use `NUMERIC(p,s)` for exact decimals. Never use PostgreSQL `money` (locale-dependent), `real`,
   `double precision`, `float4`, or `float8` for business numeric values.
2. Canonical storage defaults:

| Business type | PostgreSQL type | Notes |
|---|---|---|
| Money / amount | `NUMERIC(38,12)` | 26 integer digits, 12 fractional digits; final posting rounds to currency minor units |
| Exchange rate | `NUMERIC(38,18)` | At least 12 significant digits; inverse rounded before use |
| Quantity | `NUMERIC(38,12)` | Unit of measure stored separately |
| Percentage / share | `NUMERIC(18,8)` | 0–100 or 0–1 as stated by the module |
| Hours | `NUMERIC(18,6)` | Payroll/time quantities |
| Tax rate | `NUMERIC(18,8)` | Jurisdiction rule supplies the scale |
| Field-declared `decimal(p,s)` | `NUMERIC(p,s)` | Increase precision/scale if the business range requires it |

3. Use `SUM(numeric)`, `AVG(numeric)`, and `ROUND(numeric, s)`; these operate exactly. `ROUND` on
   `numeric` is half-away-from-zero; application code still controls the business rounding point.
4. Do not cast exact decimals to `float8` for comparison, sorting, hashing, or aggregation. Ordering
   and equality use `numeric` semantics.
5. Do not store decimal values in `JSONB` as the authoritative business amount. If an extensible
   payload needs a decimal, store it as a string and validate it; core amounts live in `NUMERIC`
   columns.
6. Use `NUMERIC` literals as strings or exact casts (`'1234.56'::numeric`), never a binary float
   literal.
7. Database checks enforce non-negativity, scale, and range where the module states them, but the
   application still validates before write.

### 2.4 JSON and Interface Rules

- Money: `{"amount": "1234.56", "currency": "USD"}`.
- Rate: `"1.084200000000"`.
- Quantity: `"12.500000"`.
- Never send `1234.56` as a JSON number for money. Many JSON parsers bind it to `double`.
- Events and interface payloads carry decimal strings with the currency/rate metadata.

### 2.5 Rounding and Residuals

- Round at the point named by the module: line, document, tax, payment, payroll period, schedule
  period, or posting.
- Default mode: half-up. Statutory modes (for example payroll tax rounding) are named and
  effective-dated.
- Allocation/payment residuals are assigned to a named line or account; they are never dropped.
- Reconciliation must prove that rounded components sum to the rounded total within the stated
  residual rule.

---

## 3. PostgreSQL Platform Standard

### 3.1 Version and Encoding

- PostgreSQL **16 or later**; UTF-8 database encoding; UTC server time zone.
- Use `TIMESTAMPTZ` for business event timestamps, `DATE` for business dates, `UUID` for identifiers.
- Do not use `TIMESTAMP WITHOUT TIME ZONE` for cross-module business events.

### 3.2 Schema and Naming

- One PostgreSQL database; one schema per module (for example `gl`, `ap`, `ar`, `cb`, `fa`, `hr`,
  `pr`, `pdc`, `psc`, `ppl`, `upr`, `uei`, `zat`, `src`, `vat`, `ged`, `jur`, `csl`, `dep`).
- Table names plural `snake_case`; column names `snake_case`; no quoted mixed-case identifiers.
- Every table has `tenant_id UUID NOT NULL` unless it is explicitly a global reference table.
- Every table has `id UUID NOT NULL`; primary key `(tenant_id, id)`.
- Audit columns: `created_at TIMESTAMPTZ NOT NULL`, `created_by UUID`, `updated_at TIMESTAMPTZ`,
  `updated_by UUID`; business records are append-only or reversal-based where the module says so.

### 3.3 Keys, Constraints, and Indexes

- **Tenant first.** Every tenant-scoped primary key, unique constraint, and natural key begins with
  `tenant_id`.
- Natural unique key pattern: `(tenant_id, <business scope>, <business identifier>)`.
- Foreign keys are composite and include `tenant_id`:
  `FOREIGN KEY (tenant_id, supplier_id) REFERENCES ap.supplier (tenant_id, id)`.
- No foreign key may reference a row in another tenant. A cross-tenant reference is a defect, not a
  configuration option.
- Indexes lead with `tenant_id`, then the selective business columns.
- Global reference tables have no `tenant_id`; they are explicitly listed in each module's Appendix D.
- Use `CHECK` constraints or lookup tables for statuses and codes; avoid PostgreSQL enum types for
  evolving business statuses.
- Use `gen_random_uuid()` for UUID defaults (built into PostgreSQL 13+); no extension is required.

### 3.4 JSONB

- `JSONB` is allowed only for optional, extensible payloads (for example an external provider's
  response or a free-form evidence envelope).
- Core business keys, amounts, dates, statuses, and relationships are relational columns with
  constraints, not JSONB.
- A JSONB path used for filtering or uniqueness must have a generated column and an index; it must not
  replace a natural key.

### 3.5 Row-Level Security (Optional Defense in Depth)

- Application-level tenant scoping is mandatory.
- PostgreSQL RLS may be added as defense in depth, using a session setting such as
  `current_setting('app.tenant_id')::uuid`. RLS is not a substitute for composite keys and
  application authorization.
- A connection pool must reset tenant context between checkouts.

### 3.6 Migrations and Data Integrity

- Versioned, forward-only migrations with tested rollback or compensating scripts.
- Add `tenant_id` before adding tenant-scoped unique constraints; backfill with a verified tenant
  mapping; then set `NOT NULL`.
- No destructive migration without a backup and an approved change record.
- Cross-module foreign keys are allowed only through the published identifier contracts; otherwise
  store an immutable reference and validate through the interface.

---

## 4. Tenancy Model

### 4.1 Definition

- **Tenant** — the isolation boundary for a customer organization's data. A tenant may contain one or
  more legal entities, ledgers, countries, and jurisdictions.
- **Model** — shared PostgreSQL database, shared module schemas, row-level tenant discriminator. This
  is not schema-per-tenant; the user requires a `tenant_id` field and tenant-leading natural keys.
- **`tenant_id`** — immutable `UUID`, assigned when the tenant is created. If an external tenant code
  is needed for imports/exports, it is a separate `tenant_code` that is unique per tenant and never
  replaces `tenant_id`.
- **Tenant context** — resolved from the authenticated principal/session, never accepted from an
  untrusted request body as authorization. A request may name a tenant, but the platform must verify
  the principal's membership.

### 4.2 Mandatory Rules

1. Every tenant-scoped table has `tenant_id UUID NOT NULL`.
2. `tenant_id` is the **first column** of the primary key: `PRIMARY KEY (tenant_id, id)`.
3. Every natural unique key starts with `tenant_id`:
   `UNIQUE (tenant_id, legal_entity_id, document_type, document_number)`.
4. Every composite foreign key includes `tenant_id`; no cross-tenant reference is possible.
5. Every tenant-scoped index leads with `tenant_id`.
6. Every event, interface request, and interface response carries `tenant_id`.
7. A repository/query must constrain `tenant_id`; an unscoped query is a defect.
8. `tenant_id` is immutable after creation; moving data between tenants is an export/import, not an
   update.
9. Global reference tables (ISO currencies, ISO countries/subdivisions, standard code lists) are
   explicitly marked `GLOBAL` and have no `tenant_id`. Tenant-specific rates, rules, overrides, and
   activations still carry `tenant_id`.
10. Unique keys that are deliberately global (for example `currency_code`) are listed in the module
    Appendix D; they are the exception, not the default.

### 4.3 Canonical Natural-Key Patterns

| Data family | Natural key pattern |
|---|---|
| Master data code | `(tenant_id, code)` or `(tenant_id, legal_entity_id, code)` |
| Effective-dated policy | `(tenant_id, scope_id, code, effective_from)` |
| Business document | `(tenant_id, legal_entity_id, document_type, fiscal_year, document_number)` |
| Subledger open item | `(tenant_id, legal_entity_id, owner_module, document_id)` |
| Journal | `(tenant_id, ledger_id, journal_number)`; `(tenant_id, ledger_id, source_event_id)` unique |
| External reference | `(tenant_id, partner_id, external_reference, fiscal_year)` |
| Rule pack | `(tenant_id, jurisdiction_code, domain, pack_code, version)` |
| Script/method version | `(tenant_id, owner_id, version_number)` |
| E-invoice | `(tenant_id, legal_entity_id, seller_trn, invoice_number)` and `(tenant_id, uuid)` |
| Employee document | `(tenant_id, employee_id, document_type_code, document_number, version)` |
| Payroll run | `(tenant_id, legal_entity_id, pay_group_id, period_start, run_number)` |
| Asset | `(tenant_id, legal_entity_id, asset_number)` |
| Cheque | `(tenant_id, legal_entity_id, direction, drawee_bank_id, drawer_account, cheque_number)` |

Module Appendix D tables give concrete examples using the module's entity names.

### 4.4 Tenant Lifecycle and Data Protection

- Tenant creation, suspension, archival, export, and deletion are governed business operations with
  approval and audit.
- Deletion is a controlled purge after retention; legal hold blocks it.
- Cross-tenant reporting requires an explicit, authorized aggregate role; it never exposes row-level
  data.
- Tenant identifiers are included in audit evidence and data-subject requests.

---

## 5. Java Implementation Guidance

- Use `BigDecimal` for every exact decimal field and calculation.
- Set `@Column(precision = 38, scale = 12)` (or the field's declared precision/scale) for money; use
  `NUMERIC` in migrations.
- JSON serializers emit decimal strings; deserializers use `new BigDecimal(String)`.
- Use `compareTo` for equality; use `setScale(..., RoundingMode.HALF_UP)` at business rounding points.
- Do not use `double`/`float` in DTOs, entities, events, or reports.
- Tenant context is resolved once per request/transaction and applied in the repository layer; a
  missing tenant context fails closed.
- Integration tests must include two tenants with the same business key and prove both rows coexist.

---

## 6. Conformance Checklist

- [ ] All monetary, rate, quantity, percentage, and hours values are `ExactDecimal`/`BigDecimal`/
      `NUMERIC`; no binary floating point in code, JSON, or SQL.
- [ ] PostgreSQL 16+; `NUMERIC(p,s)` used; no `money`, `real`, `double precision`, `float4`, `float8`.
- [ ] Every tenant-scoped table has `tenant_id UUID NOT NULL`.
- [ ] Primary keys are `(tenant_id, id)`.
- [ ] Every natural unique key begins with `tenant_id`.
- [ ] Every composite foreign key includes `tenant_id`; no cross-tenant references.
- [ ] Every tenant-scoped index leads with `tenant_id`.
- [ ] Events/interfaces carry `tenant_id`.
- [ ] Global reference tables are explicitly listed and justified.
- [ ] Two tenants can hold the same natural key without collision.
- [ ] Cross-tenant access tests fail closed.
- [ ] JSON money is a decimal string, never a JSON number.

---

## 7. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; no business behavior change. |
| 2.1.0 | 2026-12-09 | ERP Functional Specs project | Extended the profile to 31 modules with the operational core (MDM, SAL, PUR, INV, EXP). |
| 2.2.0 | 2026-12-09 | ERP Functional Specs project | Extended the profile to 36 modules with Wave 2 (CRM, PRJ, HLP, SUB, DOC). |
| 2.3.0 | 2026-12-11 | ERP Functional Specs project | Clarified that the profile applies to the 36 core modules; planned verticals are not covered until specified. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial PostgreSQL/BigDecimal/tenant_id implementation profile. |
| 1.1.0 | 2026-12-08 | ERP Functional Specs project | Extended the profile to 22 modules and added RI18n/RL10n representative keys. |
| 1.2.0 | 2026-12-08 | ERP Functional Specs project | Extended the profile to 25 modules with QPR, GDT, and GEC. |
| 1.3.0 | 2026-12-08 | ERP Functional Specs project | Extended the profile to 26 modules with Time and Attendance (TNA). |
