# Architecture Principles — Enrichment, Orthogonality, and Interface Uniformity

**Version:** 1.0.0  
**Date:** 2026-12-11  
**Status:** Proposal for adoption; informative until approved  
**Scope:** Definitions, rules, current-state audit, and enforcement for three cross-cutting properties:
the enrichment register, orthogonality, and uniform module interfaces  
**Companion documents:** `_meta/module-map.md`, `_meta/erpnext-odoo-parity.md`,
`_meta/specification-standard.md`, `_meta/regression-and-versioning-strategy.md`

---

## 1. Definitions

### 1.1 Enrichment register

The **enrichment register** is a controlled backlog of candidate changes to **existing module
specifications**. It is not a module, not a requirement, not a code task, and not a substitute for a
specification.

Each row records:

| Field | Meaning |
|---|---|
| `ER-ID` | Stable register ID, e.g. `ER-ACP-001` |
| `module` | Existing module ID whose spec would change |
| `capability` | The missing or partial capability |
| `source` | Public source, customer need, parity finding, or open question |
| `verification` | `Covered`, `Partial`, or `Missing`, checked against the current FR index |
| `priority` | `P0`–`P3` or `High`/`Medium`/`Low` |
| `target_version` | Spec version that would carry the change |
| `owner` | Module owner or functional lead |
| `status` | `Candidate`, `Accepted`, `In progress`, `Implemented`, `Rejected`, `Deferred` |
| `notes` | Evidence, dependencies, decision link |

It is a **decision log and work queue**, not a normative artifact. The current first version is
`_meta/erpnext-odoo-parity.md` §5 (candidate register) and §5.1 (verified spot-check).

**What it is not:**

- Not a new module (that needs a new three-letter ID, directory, and `SPEC.md`).
- Not a bug fix (that corrects existing behavior).
- Not an implementation task (that belongs to the design/code backlog).
- Not an open question (that is an unresolved decision in a `SPEC.md`).
- Not a licence to rewrite a module wholesale.

**Process:** verify the gap against the current FR index → accept into the register → author the
FR/BR/interface/event/report/config changes → update Appendix A → bump the module version → run the
checker → update the register status and evidence.

### 1.2 Orthogonality

**Orthogonality** means that concerns are independent along well-defined axes: changing one concern
does not force an unrelated change in another, and two modules do not both own the same business fact,
rule, or calculation.

Orthogonality is not the same as **independence**:

- **Independence** means a module can be built, tested, and accepted from its own `SPEC.md` plus
  contract stubs.
- **Orthogonality** means the responsibilities themselves do not overlap or duplicate.
- **Uniformity** means the interfaces that connect orthogonal parts follow the same conventions.

A module can be independent but non-orthogonal: it can be built alone while duplicating another
module’s rule. A module can be orthogonal but non-uniform: it can own a clean concern while exposing
a differently shaped API.

### 1.3 Interface uniformity

**Interface uniformity** does not mean every interface has the same payload. It means every interface
uses the same conventions for the **common concerns**:

- identity, tenancy, and correlation;
- request/response envelope;
- error taxonomy and status semantics;
- idempotency and replay;
- versioning and compatibility;
- pagination and batch behavior;
- dates, times, money, and enums;
- events and async envelopes;
- concurrency and conflict handling;
- degraded/standalone behavior.

Domain-specific payloads remain different; the common shell is the same.

---

## 2. Orthogonality Rules

1. **Single owner per business fact.** Every entity, decision, calculation, and posting has exactly one
   owning module.
2. **Single writer per record.** Only the owner writes; consumers read through contracts.
3. **No duplicate calculation.** One module calculates a value; others consume it or store a snapshot.
4. **No hidden shared state.** Cross-module access goes through `EXT-*`, events, or a declared view.
5. **No cyclic dependency.** The dependency graph is acyclic at module level.
6. **Bounded change impact.** A change in module X affects only its declared consumers.
7. **One reason to change per requirement.** An FR should not mix two independent concerns.
8. **Restate, do not duplicate.** Cross-module invariants are restated locally as checks, not
   reimplemented as parallel rules.
9. **Explicit contracts.** Every dependency has a versioned interface with a stub and a conformance
   scenario.
10. **Independent deployability where required.** A module can be built and tested alone; deployment
    may be grouped, but the build/test boundary is real.

### 2.1 Tests for orthogonality

- **Ownership matrix:** every entity/decision has one owner.
- **Duplicate-rule scan:** the same formula or rule does not appear in two specs.
- **Dependency graph:** no cycles; edges only through declared interfaces.
- **Change-impact matrix:** changing X affects only the listed consumers.
- **Pairwise contract tests:** producer and consumer agree on the contract.
- **Delete-a-module test:** the consumer still builds with a stub and degrades visibly.
- **Two-writer test:** only one module can write a given record.
- **Rule-mutation test:** changing a rule in one module does not break an unrelated module’s tests.

### 2.2 Current orthogonality audit

| Area | Owner | Risk | Recommended action |
|---|---|---|---|
| **HRS vs TNA** | HRS owns employee/leave; TNA owns time capture/attendance | **Material overlap:** HRS FR-033–037 cover shifts, rosters, timesheets, overtime, and approval; TNA covers the same ground | Move time/attendance execution to TNA; HRS keeps leave policy/balances, compensation, and employee master; retire or redirect HRS time FRs |
| **ACP/ACR vs GDT (WHT)** | GDT owns WHT rates/returns; ACP/ACR apply WHT | ACP-FR-035 and ACR-FR-012 calculate/apply WHT; GDT also owns WHT | Make GDT the single determination owner; ACP/ACR consume the determination and post the payable/receivable |
| **PDC vs ACR/ACP/CSB** | PDC owns cheque lifecycle; ACR/ACP own open items; CSB owns bank leg | Documented boundary, but posting/bank-leg duplication risk | Keep the existing boundary; add a two-writer test and joint contract test |
| **DOC vs GED** | DOC owns general documents; GED owns employee/dependent statutory documents | Retention and versioning could duplicate | Keep GED as the employee-document owner; DOC stores general documents and links to GED by reference |
| **MDM vs transaction modules** | MDM owns the golden record; ACP/ACR/HRS/INV own extensions | Module-specific copies of customer/supplier/item fields | Keep extensions local; MDM owns identity and shared attributes; add a master-data duplication scan |
| **PYR vs UPR/SRC/QPR** | PYR owns gross-to-net; country modules own statutory calculation/filing | Statutory calculation could be duplicated | PYR calls the country module for statutory amounts; country module owns the rule and evidence |
| **VAT vs GEC** | VAT owns VAT; GEC owns customs/excise | Import VAT/duty handoff could be double-calculated | GEC supplies duty/excise/customs evidence; VAT determines recoverable VAT; one posting owner |
| **CRM vs SAL, PRJ vs SAL/ACR** | CRM owns relationship; SAL owns orders; PRJ owns projects; ACR owns invoices | Cross-module lifecycle duplication | Keep handoffs explicit; no duplicate order/invoice/project state |
| **FA vs DEP, JUR vs RIN/RLN** | Clear ownership boundaries | Low | Keep; verify no duplicated method/rule logic |

**Conclusion:** the corpus is structurally independent, but not yet fully orthogonal. The HRS/TNA
overlap is the most material and should be resolved before the core is called “orthogonal.”

---

## 3. Interface Uniformity Standard

### 3.1 Interface identity

- Interface ID: `EXT-<OWNER>-<PEER>-NN`.
- Operation ID: `<owner>.<resource>.<action>` (lowercase, dot-separated).
- Event name: `evt.<owner>.<object>.<action>` (past tense).
- Every interface has: direction, dependency, owner, consumer, purpose, trigger, request, response,
  success result, business errors, idempotency, timing, standalone stub, data ownership, conformance
  scenario.

### 3.2 Common request envelope

```json
{
  "request_id": "uuid",
  "tenant_id": "uuid",
  "caller": {"module": "ACP", "version": "2.0.0"},
  "schema_version": "1.0",
  "sent_at": "2026-12-11T12:00:00+04:00",
  "idempotency_key": "string",
  "jurisdiction_context": {},
  "payload": {}
}
```

- `request_id`, `tenant_id`, `caller`, `schema_version`, `sent_at` are mandatory.
- `idempotency_key` is mandatory for commands, optional for queries.
- `jurisdiction_context` is optional until the RPE/context standard is adopted.
- `payload` is domain-specific.

### 3.3 Common response envelope

```json
{
  "request_id": "uuid",
  "status": "SUCCESS",
  "data": {},
  "warnings": [],
  "errors": [],
  "next_cursor": null,
  "trace_id": "uuid"
}
```

Status values: `SUCCESS`, `REJECTED`, `CONFLICT`, `RETRYABLE`, `PARTIAL`.

Error item:

```json
{
  "code": "ACP-E-001",
  "message": "Supplier invoice is a duplicate.",
  "field": "supplier_invoice_number",
  "retryable": false,
  "details": {}
}
```

- `code` is the module’s stable business error ID, not an ad hoc string.
- `message` is human-readable and may be localized by the caller.
- `field` is optional; `details` is domain-specific.
- HTTP/gRPC status mapping is declared per interface.

### 3.4 Idempotency

- Every command has an idempotency key.
- Key scope: tenant + operation + caller + key.
- Replay returns the original result, not a second side effect.
- Key TTL and conflict behavior are declared.
- Batch operations return per-item results.

### 3.5 Versioning

- `schema_version` is explicit in the envelope.
- Additive fields are backward-compatible minor changes.
- Removal, rename, or semantic change is a major change.
- Deprecation window and dual-read/dual-write policy are declared.
- Breaking changes require a module major version and a migration plan.

### 3.6 Pagination and batch

- Cursor-based pagination: `limit`, `cursor`, `next_cursor`.
- Stable sort order; no offset pagination for large sets.
- Batch requests declare a maximum size and return per-item status.
- Partial success is `PARTIAL`, with per-item errors.

### 3.7 Dates, times, money, enums

- Dates: ISO 8601 `YYYY-MM-DD`.
- Timestamps: ISO 8601 with UTC offset.
- Business date and posting date are separate fields.
- Money: decimal string + ISO 4217 currency; no binary floating point.
- Rates and percentages: decimal strings with explicit scale.
- Enums: `UPPER_SNAKE_CASE`; unknown values are rejected or quarantined, never silently mapped.

### 3.8 Concurrency

- Commands that update state carry `expected_version` or an ETag.
- Mismatch returns `CONFLICT`, not last-write-wins.
- The conflict response includes the current version and a safe retry hint.

### 3.9 Events

```json
{
  "event_id": "uuid",
  "event_type": "evt.acp.invoice.posted",
  "schema_version": "1.0",
  "occurred_at": "2026-12-11T12:00:00+04:00",
  "tenant_id": "uuid",
  "producer": {"module": "ACP", "version": "2.0.0"},
  "correlation_id": "uuid",
  "causation_id": "uuid",
  "payload": {}
}
```

- Events are immutable business facts.
- Consumers are idempotent by `event_id`.
- Payloads never contain secrets or unmasked personal data.
- Schema changes follow the same versioning rules.

### 3.10 Degraded and standalone behavior

- The same envelope is used in standalone mode.
- The response declares `mode: "STANDALONE"` or `mode: "DEGRADED"`.
- The stub returns the same shape as the real peer.
- Degraded results are visibly flagged, never presented as live.

### 3.11 Current interface gaps

The existing 260 interface blocks are **structurally** consistent but not yet **contract-uniform**:

- Some request examples are bare payloads without the common envelope.
- Error examples vary between codes, strings, and lists.
- Idempotency keys and replay rules are described per interface, not standardized.
- Pagination and batch semantics are not uniform.
- `schema_version` is often in the heading, not the payload.
- Event payloads are described in tables, not a common envelope.
- HTTP/gRPC status mapping is not declared uniformly.
- Money/date formats are mostly consistent but not mechanically enforced.

**Conclusion:** uniformity is a stated requirement; the current corpus does not yet meet it
mechanically. It needs a contract standard, a checker lint, and a migration plan.

---

## 4. Enforcement

### 4.1 Specification level

- Add the common envelope/error/idempotency/versioning sections to the interface template.
- Require every `EXT-*` block to declare the common fields it uses.
- Require every command to declare idempotency and concurrency behavior.
- Require every event to declare the common envelope.
- Require every module to declare its HTTP/gRPC status mapping.

### 4.2 Checker level

Add a lint that checks:

- `EXT-*` blocks contain direction, dependency, stub, conformance, idempotency.
- Request/response examples contain `request_id`, `tenant_id`, `schema_version`.
- Errors use `<MOD>-E-NNN`.
- Events use the common envelope.
- Money fields are strings, not numbers.
- Dates use ISO 8601.

This is a mechanical check, not a semantic review.

### 4.3 Review level

The independent review checklist adds:

- Does the interface expose only what the consumer needs?
- Is the common envelope present?
- Is idempotency explicit?
- Is versioning explicit?
- Is the error taxonomy stable?
- Is tenancy enforced?
- Is the event envelope consistent?
- Is the degraded mode visible?

### 4.4 Change level

- New interfaces must comply immediately.
- Existing interfaces migrate at the next major version; a compatibility window is declared.
- The module map records the interface version and owner.
- Breaking changes require a migration plan and contract tests.

---

## 5. Relationship to the Enrichment Register

The enrichment register can carry orthogonality and uniformity fixes:

- `ER-HRS-001` — move time/attendance execution from HRS to TNA.
- `ER-ACP-001` — recurring supplier bills.
- `ER-GDT-001` — make GDT the single WHT determination owner.
- `ER-INT-001` — adopt the common interface envelope across all modules.

Each is an enrichment item, not a new module. The register records the decision, the target version,
and the evidence.

---

## 6. Decisions Needed

| ID | Decision | Options | Recommended |
|---|---|---|---|
| **A1** | Adopt this architecture-principles document as normative? | (a) Yes; (b) informative only | **(a)** Normative for design/review, not for business behavior |
| **A2** | Resolve HRS/TNA overlap | (a) HRS keeps time; (b) TNA owns time; (c) split by policy vs execution | **(b)** TNA owns time capture/attendance; HRS owns leave policy/balances and employee master |
| **A3** | WHT calculation owner | (a) ACP/ACR; (b) GDT; (c) split | **(b)** GDT determines; ACP/ACR apply and post |
| **A4** | Adopt the common interface envelope | (a) Yes, immediately; (b) yes, with migration window; (c) no | **(b)** Yes, with a major-version migration window |
| **A5** | Add interface lint to the checker | (a) Yes; (b) later | **(a)** Yes, after the template update |
| **A6** | Add `ER-` IDs/status to the enrichment register | (a) Yes; (b) keep the current table | **(a)** Yes |
| **A7** | Deployment orthogonality | (a) Independently deployable; (b) independently buildable only | **(b)** Build/test independently; deploy in groups |

---

## 7. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-11 | ERP Functional Specs project | Defined the enrichment register, orthogonality, and interface uniformity; audited current overlaps and interface gaps; proposed enforcement and decisions. |
