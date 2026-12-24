# Artifact Nomenclature and Design-Stage Standard

**Version:** 0.2.0  
**Date:** 2026-12-09  
**Status:** Draft proposal for the design stage; not yet normative; no Rust implementation is authored at this stage  
**Scope:** Names and identifiers for design-stage artifacts derived from the module specifications —
programs, libraries, tables, views, APIs, events, jobs, reports, screens, tests, migrations,
configuration keys, permissions, and errors. The **Rust-like profile** is a target for program design,
not a licence to write implementation code.  
**Does not change:** Any `SPEC.md`, requirement ID, interface ID, event name, or report ID

---

## 1. The Short Answer

**No, we have not decided a full nomenclature yet.**

What we have is a **logical identifier system**:

- Module IDs: `GNL`, `ACP`, `ACR`, … (three letters).
- Requirement IDs: `<MOD>-FR-NNN`, `<MOD>-BR-NNN`, `<MOD>-CALC-NNN`, `<MOD>-ALG-NNN`,
  `<MOD>-PROC-NNN`, `<MOD>-RPT-NNN`, `<MOD>-CFG-NNN`, `<MOD>-E-NNN`, `<MOD>-OQ-NNN`.
- Interface IDs: `EXT-<OWNER>-<PEER>-NN`.
- Event names: `evt.<module>.<object>.<action>`.
- Entity and field names in the JSON logical model: `SupplierInvoice`, `gross_amount`.

What we do **not** have is a deterministic naming system for the artifacts an implementation will
contain:

- Rust crates, binaries, modules, types, traits, functions, error enums.
- PostgreSQL schemas, tables, views, columns, constraints, indexes, sequences, enums.
- HTTP/gRPC APIs and operation IDs.
- Screens, routes, components, and view models.
- Batch jobs, workers, schedulers, queues.
- Report definitions and renderers.
- Tests, fixtures, migrations, seed data.
- Configuration keys, environment variables, feature flags, permissions.
- Files, directories, and generated artifacts.

The current functional standard deliberately excludes UI, database, and technology design. That is
correct for the functional layer. The nomenclature belongs to the **next layer**: a design-stage
standard that derives physical artifacts from the logical specification.

### 1.1 Stage boundary (confirmed direction)

We are **not** writing Rust code yet. The durable stages are:

| Stage | Artifact | What it contains | What it must not contain |
|---|---|---|---|
| **1. Functional specification** | `SPEC.md` | Business behavior, logical entities, rules, calculations, interfaces, reports, controls | Tables, screens, Rust, deployment |
| **2. Software architecture** | `_meta/architecture.md`, ADRs | Module boundaries, layering, dependency rules, data ownership, runtime topology at a conceptual level | Production code, vendor lock-in |
| **3. Program design** | `design/<module>/DESIGN.md` | Programs/services, responsibilities, data structures, algorithms, state machines, interface contracts, artifact map | Cargo projects, compiled code |
| **4. Rust-like profile** | `_meta/rust-profile.md` (proposal) | Naming conventions, type shapes, error mapping, ownership/borrowing considerations, module layout | Actual `.rs` files or `Cargo.toml` |
| **5. Implementation** | Code | Rust crates, binaries, migrations, tests | Business rules invented outside the spec |

The nomenclature in this document spans stages 2–4. It does **not** authorize implementation. The
Rust section is a **design vocabulary** so that program design, data structures, and algorithms can be
reviewed before any code exists.

---

## 2. Two Layers, Two Standards

| Layer | Artifact | Owner | Contains |
|---|---|---|---|
| **Functional** | `SPEC.md` | Business + functional author | What the business needs, logical entities, rules, calculations, interfaces, reports, controls |
| **Design** | `DESIGN.md` or `design/<module>/` | Architect + technical lead | How the module is decomposed into programs, tables, APIs, screens, jobs, tests; physical names; traceability |
| **Platform** | `implementation-profile.md` | Platform owner | PostgreSQL, exact decimals, tenancy, Rust workspace conventions, deployment constraints |

The functional specification remains technology-neutral. The design specification is where
“table”, “screen”, “program”, and “Rust module” become concrete.

**Recommendation:** add a **Software Design Standard** and a per-module **Design Specification**
before coding. Do not put physical table or screen names into the functional `SPEC.md`; put a
**logical artifact index** there only if it helps traceability.

---

## 3. Principles

1. **Stable logical ID, derived physical name.** The logical ID is the contract; the physical name is
   a deterministic function of module, artifact class, and logical name.
2. **Module namespace first.** Every physical artifact is scoped by the three-letter module code in
   lowercase. No artifact is named only by a generic word (`invoice`, `report`, `service`).
3. **One casing rule per artifact class.** Do not mix `snake_case`, `kebab-case`, and `PascalCase`
   within the same class.
4. **No environment, tenant, or region in the name.** `acp_invoice_prod` and `acp_invoice_ae` are
   forbidden. Environment is deployment configuration; tenant and region are data.
5. **English code names, localized labels.** Identifiers are English; UI labels and report headings
   are localized resources, never translated identifiers.
6. **Names are immutable.** A rename requires an alias, a migration, and a version note.
7. **Derive, do not invent.** If an artifact is a table for `SupplierInvoice`, the name is
   `acp.supplier_invoice`, not `tbl_vendor_bill`.
8. **Traceability is mandatory.** Every physical artifact cites the FR/BR/ALG/RPT/CFG IDs it realizes.
9. **One abbreviation registry.** Approved abbreviations are listed; new ones require review.
10. **Generated artifacts are generated.** OpenAPI, schema DDL, migrations, and client stubs have a
    single source of truth and are not hand-edited.

---

## 4. Module Namespace

Use the existing three-letter module code, lowercased, as the physical namespace:

| Module | ID | Physical namespace | Rust package | DB schema |
|---|---|---|---|---|
| General Ledger | GNL | `gnl` | `erp-gnl` | `gnl` |
| Accounts Payable | ACP | `acp` | `erp-acp` | `acp` |
| Accounts Receivable | ACR | `acr` | `erp-acr` | `acr` |
| Cash and Bank | CSB | `csb` | `erp-csb` | `csb` |
| Fixed Assets | FAS | `fas` | `erp-fas` | `fas` |
| Human Resources | HRS | `hrs` | `erp-hrs` | `hrs` |
| MultiCurrency | MCR | `mcr` | `erp-mcr` | `mcr` |
| Payroll | PYR | `pyr` | `erp-pyr` | `pyr` |
| Time and Attendance | TNA | `tna` | `erp-tna` | `tna` |
| Master Data | MDM | `mdm` | `erp-mdm` | `mdm` |
| Sales | SAL | `sal` | `erp-sal` | `sal` |
| Procurement | PUR | `pur` | `erp-pur` | `pur` |
| Inventory | INV | `inv` | `erp-inv` | `inv` |
| Expenses | EXP | `exp` | `erp-exp` | `exp` |
| CRM | CRM | `crm` | `erp-crm` | `crm` |
| Projects | PRJ | `prj` | `erp-prj` | `prj` |
| Helpdesk | HLP | `hlp` | `erp-hlp` | `hlp` |
| Subscription Billing | SUB | `sub` | `erp-sub` | `sub` |
| Document Management | DOC | `doc` | `erp-doc` | `doc` |

**Why three letters?** It matches the existing module IDs, keeps names short enough for PostgreSQL’s
63-byte limit, and makes the module obvious in logs, metrics, and error codes. The trade-off is
readability; the registry and documentation compensate.

**Decision needed:** if you prefer full names (`accounts_payable.supplier_invoice`) or a hybrid, say
so. The three-letter scheme is my recommendation.

---

## 5. Artifact Classes and Naming Grammar

| Class | Logical ID | Physical pattern | Example |
|---|---|---|---|
| **Module/package** | `MOD` | `erp-<mod>` (package), `erp_<mod>` (library) | `erp-acp`, `erp_acp` |
| **Program/service** | `PRG-<MOD>-NNN` (if needed) | `erp-<mod>-<role>` | `erp-acp-api`, `erp-acp-worker` |
| **Library/crate** | `LIB-<MOD>-NNN` (if needed) | `erp_<mod>_<layer>` | `erp_acp_core`, `erp_acp_ports` |
| **Table** | `TBL-<MOD>-NNN` (optional) | `<mod>.<entity_snake>` | `acp.supplier_invoice` |
| **Join table** | — | `<mod>.<entity1>_<entity2>` | `acp.invoice_line_tax` |
| **History table** | — | `<mod>.<entity_snake>_history` | `acp.supplier_invoice_history` |
| **Audit table** | — | `<mod>.<entity_snake>_audit` | `acp.supplier_invoice_audit` |
| **View** | `VEW-<MOD>-NNN` (optional) | `<mod>.v_<entity_snake>` | `acp.v_open_invoice` |
| **API operation** | `API-<MOD>-NNN` (if needed) | `/api/v1/<mod>/<resource>`; `operationId` `<mod>.<resource>.<action>` | `POST /api/v1/acp/supplier-invoices` |
| **Event** | `EVT-<MOD>-NNN` (optional) | `evt.<mod>.<object>.<action>` | `evt.acp.invoice.posted` |
| **Job** | `JOB-<MOD>-NNN` | `erp-<mod>-job-<slug>` | `erp-acp-job-aging` |
| **Report** | `RPT-<MOD>-NNN` (existing) | `reports/<mod>/<slug>.yaml` | `reports/acp/supplier_aging.yaml` |
| **Screen** | `SCR-<MOD>-NNN` (if in scope) | `/<mod>/<slug>`; component `<Mod><Name>Page` | `/acp/supplier-invoices` |
| **Config** | `CFG-<MOD>-NNN` (existing) | `<mod>.<domain>.<parameter>` | `acp.matching.tolerance` |
| **Error** | `<MOD>-E-NNN` (existing) | `<Mod>Error::<Variant>` | `AcpError::DuplicateInvoice` |
| **Test** | `TST-<MOD>-NNN` (optional) | `tests/<mod>/<fr>_<slug>.rs` | `tests/acp/acp_fr_001_capture_invoice.rs` |
| **Migration** | `MIG-<MOD>-NNN` | `migrations/<mod>/<timestamp>__<slug>.sql` | `migrations/acp/20261209T120000__create_invoice.sql` |
| **Permission** | — | `<mod>.<resource>.<action>` | `acp.invoice.approve` |
| **Feature flag** | — | `<mod>.feature.<name>` | `acp.feature.e_invoicing` |
| **Environment variable** | — | `ERP_<MOD>_<PARAM>` | `ERP_ACP_MATCHING_TOLERANCE` |

### 5.1 Do not assign an ID to everything

- **Tables** derive from entity names; a separate `TBL` ID is redundant and creates a second source
  of truth. Use `TBL-...` only if you need a stable artifact registry.
- **Programs** are service roles, not one binary per FR. Use `PRG` only for a genuinely separate
  executable.
- **Tests** derive from the FR/BR/ALG ID they verify; a `TST` ID is optional.
- **APIs** can use `operationId` as their stable identity; an `API` ID is optional.
- **Screens** do need a stable inventory (`SCR-...`) if UI is in scope, because a screen can realize
  several FRs and a FR can span several screens.

**Recommendation:** assign stable IDs to `PRG`, `JOB`, `SCR`, and `RPT`; derive tables, APIs, tests,
and migrations from names. Do not add `TBL` IDs.

---

## 6. Casing and Lexical Rules

| Artifact | Case | Separator | Example |
|---|---|---|---|
| Logical IDs | UPPER | hyphen | `ACP-FR-001` |
| Module code | UPPER | none | `ACP` |
| Physical namespace | lower | none | `acp` |
| Database schema | lower | none | `acp` |
| Table/column | lower | underscore | `supplier_invoice`, `gross_amount` |
| View | lower | underscore, `v_` prefix | `v_open_invoice` |
| Constraint/index | lower | underscore | `pk_supplier_invoice`, `ix_supplier_invoice__tenant_supplier` |
| Rust crate (package) | lower | hyphen | `erp-acp` |
| Rust library | lower | underscore | `erp_acp` |
| Rust module | lower | underscore | `invoice_capture` |
| Rust type/trait | Pascal | none | `SupplierInvoice` |
| Rust function | lower | underscore | `capture_supplier_invoice` |
| Rust constant | UPPER | underscore | `MAX_MATCH_TOLERANCE` |
| Event | lower | dot | `evt.acp.invoice.posted` |
| API path | lower | kebab | `/api/v1/acp/supplier-invoices` |
| JSON field | lower | underscore | `gross_amount` |
| Config key | lower | dot | `acp.matching.tolerance` |
| Env var | UPPER | underscore, `ERP_` prefix | `ERP_ACP_MATCHING_TOLERANCE` |
| File (Rust) | lower | underscore | `supplier_invoice.rs` |
| File (migration) | timestamp + lower | underscore | `20261209T120000__create_invoice.sql` |
| File (report) | lower | underscore | `supplier_aging.yaml` |
| Binary | lower | hyphen | `erp-acp-api` |
| Permission | lower | dot | `acp.invoice.approve` |

### 6.1 Suffix rules

- `_id` — UUID or foreign key.
- `_code` — configured code, not a UUID.
- `_number` — human-readable document number.
- `_at` — timestamp with time zone.
- `_date` — business date.
- `_amount` — exact decimal money.
- `_rate` — exact decimal rate.
- `_percent` — exact decimal percentage.
- `_minutes` — integer minutes.
- `_count` — integer count.
- `is_` / `has_` — boolean.
- `_ref` — external or opaque reference.
- `_version` — optimistic-lock or schema version.

Avoid reserved words (`order`, `group`, `type`, `match`, `select`, `from`, `where`, `user`, `role`)
unless qualified (`sales_order`, `user_account`, `role_code`).

---

## 7. Database Naming (Proposal)

- **Schema per module:** `acp`, `gnl`, `pyr`. Shared reference data in `ref` or `platform`.
- **Table names singular:** `supplier_invoice`, not `supplier_invoices`. This avoids irregular
  plurals and matches the entity name.
- **Primary key:** `pk_<table>` on `(tenant_id, id)`.
- **Foreign key:** `fk_<table>__<referenced_table>` on `(tenant_id, <ref>_id)`.
- **Unique key:** `uq_<table>__<columns>`; include `tenant_id` first.
- **Index:** `ix_<table>__<columns>`; include `tenant_id` first for tenant-scoped queries.
- **Check:** `ck_<table>__<rule>`.
- **Sequence:** `<table>_<column>_seq`.
- **Enum type:** `<entity>_<attribute>`; values `SCREAMING_SNAKE_CASE`.
- **No cross-module foreign keys.** Store the external ID and enforce the relationship through the
  interface contract. This preserves module independence and avoids a distributed schema coupling.
- **No tenant in the table name.** `tenant_id` is a column, not a schema or table prefix.
- **No environment in the schema name.** Use separate databases or deployment configuration.

**Decision needed:** schema-per-module vs table prefix; singular vs plural; cross-module FKs allowed
or forbidden.

---

## 8. Rust-Like Target Profile (Design Stage, No Code)

The target language is likely Rust. At this stage, Rust is a **design profile**, not an
implementation: we name the intended crates, modules, types, traits, and errors so program design can
be reviewed, but we do **not** create `Cargo.toml`, `.rs` files, or compiled artifacts. The logical
nomenclature remains platform-agnostic; this profile is replaceable if the language choice changes.

### 8.1 Workspace

```text
erp/
├── Cargo.toml
├── crates/
│   ├── erp-acp/
│   │   ├── Cargo.toml          # package erp-acp
│   │   └── src/
│   │       ├── lib.rs          # crate erp_acp
│   │       ├── domain/
│   │       ├── application/
│   │       ├── ports/
│   │       └── adapters/
│   ├── erp-acp-api/            # binary erp-acp-api
│   ├── erp-acp-worker/         # binary erp-acp-worker
│   └── erp-acp-cli/            # binary erp-acp-cli
├── migrations/acp/
├── reports/acp/
├── openapi/acp.yaml
└── tests/acp/
```

### 8.2 Names

- Package: `erp-acp`; library crate: `erp_acp`.
- Binary: `erp-acp-api`, `erp-acp-worker`, `erp-acp-cli`.
- Module path: `erp_acp::invoice::capture`.
- Type: `SupplierInvoice`; ID newtype `SupplierInvoiceId`.
- Trait: `SupplierInvoiceRepository`, `TaxDeterminer`.
- Function: `capture_supplier_invoice`.
- Error: `AcpError` with variants `DuplicateInvoice`, `SupplierBlocked`; each maps to `ACP-E-NNN`.
- Test: `acp_fr_001_captures_invoice`.
- Feature flag: `acp.feature.e_invoicing`.

**Decision needed:** one crate per module vs layered crates; workspace layout; whether domain,
application, ports, and adapters are separate crates.

---

## 9. API, Event, Report, Screen, Job, Test, Migration

### 9.1 API

- REST/JSON, path `/api/v1/<mod>/<resource>`, plural resource, kebab-case.
- `operationId`: `<mod>.<resource>.<action>` (e.g., `acp.supplier_invoices.create`).
- JSON fields: `snake_case`.
- Error envelope: `{ "code": "ACP-E-001", "message": "...", "details": {}, "trace_id": "..." }`.
- Every operation cites the FR/BR it implements.
- If gRPC is chosen, package `erp.<mod>.v1`, service `<Entity>Service`, method `Create<Entity>`.

**Decision needed:** REST/JSON, gRPC, or both; API style affects names.

### 9.2 Events

Use the existing `evt.<mod>.<object>.<action>` pattern. Envelope fields:

`event_id`, `event_type`, `occurred_at`, `tenant_id`, `jurisdiction_context` (future), `payload`,
`trace_id`, `schema_version`.

Event names are past-tense business facts. Do not encode the producer binary or environment.

### 9.3 Reports

- Logical ID: `RPT-<MOD>-NNN`.
- Definition: `reports/<mod>/<slug>.yaml` (or SQL/Rust, to be decided).
- Route: `/<mod>/reports/<slug>`.
- Permission: `<mod>.report.<slug>`.
- Renderer is separate from the definition.
- Report definitions cite the FR/RPT ID and the reconciliation rule.

### 9.4 Screens

If UI is in scope:

- Logical ID: `SCR-<MOD>-NNN`.
- Route: `/<mod>/<slug>`; nested `/<mod>/<resource>/<id>`.
- Component: `<Mod><Name>Page` (Rust/UI framework later).
- A screen cites the FRs it realizes; a FR may have several screens.
- Screens are **not** added to the functional `SPEC.md`; they belong to UX/design.

**Decision needed:** are screens in scope for this corpus, or defer to a later UX stage?

### 9.5 Jobs

- Logical ID: `JOB-<MOD>-NNN`.
- Binary: `erp-<mod>-job-<slug>` or a worker task.
- Schedule/trigger in configuration, not in the name.
- Idempotency key and retry policy are specified.

### 9.6 Tests

- Unit: `acp_fr_001_captures_invoice`.
- Integration: `tests/acp/acp_fr_001.rs`.
- Contract: `tests/acp/ext_acp_gnl_01.rs`.
- Test names cite the FR/BR/ALG/EXT ID.
- A traceability matrix maps every FR to at least one test.

### 9.7 Migrations

- Logical ID: `MIG-<MOD>-NNN`.
- File: `migrations/<mod>/<timestamp>__<slug>.sql`.
- Forward-only; tested rollback or compensating migration.
- Migration names describe the schema change, not the ticket number.

---

## 10. Traceability and the Design Specification

Every module should have a **Design Specification** that contains:

1. **Artifact map** — FR/BR/ALG/RPT/CFG → programs, tables, APIs, screens, jobs, tests.
2. **Logical-to-physical data model** — entities → tables, columns, keys, constraints, indexes.
3. **API contracts** — OpenAPI/gRPC, errors, idempotency, pagination.
4. **Screen inventory** — if in scope; `SCR` IDs and routes.
5. **Program/service decomposition** — binaries, modules, responsibilities.
6. **Job schedule** — `JOB` IDs, triggers, retries.
7. **Report definitions** — `RPT` IDs, parameters, grain, reconciliation.
8. **Error mapping** — `ACP-E-NNN` → Rust enum variant → HTTP/gRPC status.
9. **Test plan and traceability matrix** — FR → artifact → test.
10. **Migration and seed plan** — `MIG` IDs, reference data.
11. **Non-functional requirements** — only after the functional layer is stable.

**Decision needed:** `DESIGN.md` per module, or `design/<module>/` with several files? My
recommendation: `design/<module>/DESIGN.md` plus `design/<module>/traceability.csv` so the
functional `SPEC.md` stays clean.

---

## 11. Decision Register

| ID | Decision | Options | Recommended | Why |
|---|---|---|---|---|
| **N1** | Scope of this standard | (a) Names only; (b) names + design spec structure; (c) full technical design | **(b)** Names + design spec structure; technical design later | Names without structure become inconsistent; full technical design is premature |
| **N2** | Module namespace | (a) Three-letter lower (`acp`); (b) full name (`accounts_payable`); (c) hybrid | **(a)** Three-letter lower, with a registry | Matches module IDs, short, PostgreSQL-safe |
| **N3** | Database layout | (a) Schema per module; (b) table prefix; (c) shared schema | **(a)** Schema per module, shared `ref` schema | Clear ownership and permissions |
| **N4** | Table names | (a) Singular; (b) Plural | **(a)** Singular | Matches entity names and avoids irregular plurals |
| **N5** | Cross-module FKs | (a) Allowed; (b) Forbidden; (c) Allowed only for reference data | **(b)** Forbidden for transactional data; reference data via `ref` | Preserves module independence |
| **N6** | Rust-like program-design layout | (a) One crate per module; (b) layered crates per module; (c) one crate per layer | **(b)** Domain/application/ports/adapters per module, plus API/worker binaries — **as a design profile, not code** | Testable, modular, avoids a monolith; can be revised before implementation |
| **N7** | API style | (a) REST/JSON; (b) gRPC; (c) both | **(a)** REST/JSON externally, internal events; gRPC optional later | Simple, observable, widely supported |
| **N8** | Screens in scope | (a) Yes, add `SCR` IDs; (b) No, defer to UX | **(b)** Defer; functional spec excludes UI | Avoid premature UI design |
| **N9** | Stable IDs for tables/screens | (a) Every artifact gets an ID; (b) only `PRG`/`JOB`/`SCR`/`RPT`; (c) derive all | **(b)** Stable IDs only where inventory/traceability needs them | Avoids ID explosion |
| **N10** | Design spec location | (a) `DESIGN.md` per module; (b) `design/<module>/`; (c) inside `SPEC.md` | **(b)** `design/<module>/DESIGN.md` + traceability | Keeps functional spec clean |
| **N11** | UUID strategy | (a) UUIDv4; (b) UUIDv7 | **(b)** UUIDv7 for time-ordered keys | Better index locality; still opaque |
| **N12** | Report definition format | (a) YAML; (b) SQL; (c) Rust | **(a)** YAML definition, renderer separate | Portable and reviewable |
| **N13** | Localization | (a) English identifiers; (b) localized identifiers | **(a)** English identifiers, localized labels | Stable code names |
| **N14** | Environment/tenant in names | (a) Encode; (b) Never | **(b)** Never | Environment is deployment; tenant is data |

---

## 12. Questions I Need Answered

1. **Scope:** Do you want this nomenclature to cover physical artifacts now (tables, Rust crates,
   APIs, screens, jobs), or only logical design artifacts?
2. **Screens:** Are screens/UI in scope for this corpus, or deferred to a separate UX stage?
3. **API style:** REST/JSON, gRPC, or both? This changes the API naming grammar.
4. **Database:** Schema per module (`acp.supplier_invoice`) or table prefix (`acp_supplier_invoice`)?
   Singular or plural tables? Cross-module foreign keys allowed or forbidden?
5. **Rust workspace:** One crate per module, or layered crates per module (domain, application,
   ports, adapters, API, worker)?
6. **Stable IDs:** Do you want `PRG`/`JOB`/`SCR`/`RPT` IDs, or derive names from the FR/entity and
   only keep IDs for reports/screens?
7. **Design spec location:** `design/<module>/DESIGN.md`, or a single `DESIGN.md` per module
   directory?
8. **Reference data:** Which schema owns currencies, countries, UoM, tax codes, and other shared
   reference data?
9. **UUIDs:** UUIDv7 (time-ordered) or UUIDv4 (random)?
10. **Reports:** YAML definition with a separate renderer, or SQL/Rust reports?
11. **Authority:** Who approves new abbreviations and names — architecture review, platform owner, or
    a naming registry?
12. **Generated artifacts:** Which is the source of truth — the design spec, the OpenAPI/schema, or
    the code? (Recommendation: design spec + schema, with generated code.)

---

## 13. What Not to Decide Yet

- UI framework, screen layout, navigation, accessibility.
- Exact Rust async runtime, web framework, ORM, migration tool.
- Message broker, queue topology, event store.
- Deployment topology, Kubernetes, cloud provider, regions.
- Performance, throughput, and availability targets.
- Observability stack and SLOs.
- Security implementation (authn/authz, encryption, key management).

Names can be defined before these choices; the standards should not force a vendor or runtime.

---

## 14. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1.0 | 2026-12-09 | ERP Functional Specs project | Initial proposal for logical/physical artifact nomenclature, casing rules, Rust/DB/API conventions, traceability, and open decisions. |
| 0.2.0 | 2026-12-09 | ERP Functional Specs project | Reframed as a design-stage standard; added the stage boundary and confirmed no Rust implementation at this stage. |
