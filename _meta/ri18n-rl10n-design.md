# RI18n / RL10n — Jurisdiction- and Time-Range-Sensitive Mechanism Design

**Version:** 2.0.0  
**Date:** 2026-12-09  
**Status:** Design document for architects and reviewers; the normative requirements remain in
`RI18n/SPEC.md` and `RL10n/SPEC.md`  
**Audience:** Platform architects, regulatory localization leads, module owners, data architects,
auditors, and partner-integration teams  
**Companion specifications:** `RI18n/SPEC.md`, `RL10n/SPEC.md`, `RegulatoryJurisdiction/SPEC.md`,
`GCCVAT/SPEC.md`, `UAEPayrollRegulatoryCompliance/SPEC.md`, `SaudiRegulatoryCompliance/SPEC.md`,
`QatarPayrollRegulatoryCompliance/SPEC.md`, `GCCDirectTax/SPEC.md`, `GCCExciseAndCustoms/SPEC.md`

> **Purpose of this document.** The two specifications say *what* the framework and the factory must
> do. This document explains *how the mechanism works*: how a jurisdiction is resolved at a date, how
> a rule is selected from overlapping time ranges, how a retroactive change is handled without
> rewriting history, and how every result remains reproducible. It is deliberately logical, not a
> database schema or an API protocol.

---

## 1. The Problem

A GCC ERP must answer four questions for every regulatory result:

1. **Who is regulated?** The tenant, legal entity, branch, location, employee, customer, supplier,
   asset, or transaction.
2. **Where is it regulated?** The jurisdiction path: global, regional bloc, country, emirate or
   province, municipality, free zone, or a custom local jurisdiction.
3. **Which rule applies?** The effective-dated variation binding, pack version, profile, layout, and
   authority profile that govern the result.
4. **When does it apply?** The business date of the obligation, the date the rule became effective,
   the date the organization knew or approved it, and the date the pack was released or activated.

The first two are **jurisdiction-sensitive**. The last two are **time-range-sensitive**. A design
that handles only one of them fails in a predictable way:

- A design with jurisdiction but no time range uses the *current* rule for a historical transaction,
  which is wrong after any rate change.
- A design with time but no jurisdiction uses the *country* rule for a free zone or a special regime,
  which is wrong for the most specific entity.
- A design with both but no **knowledge time** cannot answer "what did we know when we filed?" after a
  retroactive change, and cannot separate the original result from the restated result.

This design treats every regulatory result as a point in a **regulatory coordinate system** and
selects the most specific, effective, certified content for that point.

---

## 2. Design Goals and Non-Goals

### 2.1 Goals

| Goal | Design consequence |
|---|---|
| **Jurisdiction-sensitive** | Every result resolves through a jurisdiction path, not a single country code. |
| **Time-range-sensitive** | Every binding, pack, profile, and layout has a half-open effective window; resolution is as-of, never "latest". |
| **Bitemporal** | The model distinguishes **valid time** (when the rule applies) from **knowledge time** (when the organization knew or approved it). |
| **Most-specific wins** | Specificity is computed from the jurisdiction path and scope, then precedence breaks ties. |
| **Mandatory rules are protected** | A mandatory rule cannot fall back silently or be overridden by a tenant exception. |
| **Reproducible** | Every result carries the full binding set, versions, path, exceptions, and a canonical evidence hash. |
| **Evolvable** | Future-dated, retroactive, emergency, and retirement changes follow explicit state machines. |
| **Multi-entity and cross-border** | Each legal entity and each side of a cross-border transaction resolves independently. |
| **Partner-federated** | A partner can author or own a country pack, but cannot bypass the certification and release gate. |
| **Implementation-independent** | The model is logical; it does not prescribe a database engine, API protocol, or UI. |

### 2.2 Non-Goals

1. **A single GCC rule.** The design assumes rules differ by country, zone, entity, and date.
2. **A global "latest rule" cache.** Historical results must never be recalculated with a later rule.
3. **A replacement for the jurisdiction registry.** The registry owns geography and pack resolution;
   this design consumes its path and pack context.
4. **A replacement for the domain modules.** Payroll, VAT, e-invoicing, direct tax, excise, and
   customs own their calculations. This mechanism supplies the effective content and evidence.
5. **A legal interpretation engine.** Legal review remains a human gate; the mechanism records the
   opinion and the effective date.
6. **A physical schema.** The logical entities, keys, and invariants are specified; the physical
   schema is an implementation decision within the fixed platform profile.

---

## 3. The Regulatory Coordinate

Every resolution request is a tuple:

```text
coordinate = (
  tenant_id,
  legal_entity_id,
  scope,                 // legal entity, branch, location, employee, customer, supplier, asset, transaction
  scope_ref,
  domain_code,           // VAT, PAYROLL, EINVOICING, CIT, EXCISE, CUSTOMS, EMPLOYEE_DOCUMENTS, ...
  module_code,           // the consumer module, e.g. VAT, PYR, GDT, GEC
  population_ref?,       // optional employee/customer/supplier population
  as_of_date,            // the business date of the obligation
  known_as_of?           // optional knowledge date for audit reconstruction
)
```

The coordinate is the **cache key**, the **evidence key**, and the **reconstruction key**. Two
requests with different coordinates must never share a result unless their binding sets are identical
and the evidence hash proves it.

### 3.1 Why the coordinate includes the module

Two modules can consume the same rule with different variation contracts. `PAYROLL_EOSB_RATE` for PYR
and a reporting variation for HRS may resolve from the same pack but have different mandatory rules and
different binding types. The module code prevents cross-module leakage.

### 3.2 Why the coordinate includes the population

Qatarisation, Emiratisation, Nitaqat, and some document rules apply to a population, not a single
transaction. A population reference lets the resolver select a population-specific binding without
creating a separate jurisdiction for each customer segment.

### 3.3 Why the coordinate includes `known_as_of`

`as_of_date` answers "which rule applied on that date?" `known_as_of` answers "which version of the
rule did the organization know on that date?" The two are the same for a prospective change and
different for a retroactive change. Audit reconstruction uses the original evidence, not a
recalculation with later knowledge.

---

## 4. Jurisdiction Model

### 4.1 Nodes and Paths

A jurisdiction is a node with a level and a parent:

```text
GLOBAL
  └── REGIONAL_BLOC (GCC)
        └── COUNTRY (AE, SA, QA, BH, OM, KW)
              ├── SUBDIVISION (AE-DU, AE-AJ, SA-01, QA-DA, ...)
              │     ├── MUNICIPALITY
              │     └── FREE_ZONE (AE-DU-FZ-DIFC, AE-AZ-FZ-ADGM, ...)
              └── CUSTOM_LOCAL (port, industrial zone, campus)
```

The path is root-to-leaf:

```text
[GLOBAL, GCC, AE, AE-AJ, AE-AJ-FZ-AFZ]
```

Every node has an effective window. A path is valid for a date only when every node on the path is
effective on that date and every child window is inside its parent window.

### 4.2 Aliases and Stable Codes

Aliases (`AE-AJ`, `UAE_AJM`, `AJMAN`, Arabic labels) resolve to the canonical node. Aliases are
effective-dated and never reused for a different meaning. A transaction stores the canonical path and
the alias used at capture, so a later alias change does not rewrite history.

### 4.3 Specificity

Specificity is a function of the level and the depth of the path:

```text
level_weight:
  GLOBAL=0, REGIONAL_BLOC=10, COUNTRY=20, SUBDIVISION=30,
  MUNICIPALITY=40, FREE_ZONE=50, CUSTOM_LOCAL=60

specificity = level_weight + depth
```

Examples:

| Path | Level | Depth | Specificity |
|---|---|---:|---:|
| `[GLOBAL, GCC, AE]` | COUNTRY | 2 | 22 |
| `[GLOBAL, GCC, AE, AE-AJ]` | SUBDIVISION | 3 | 33 |
| `[GLOBAL, GCC, AE, AE-AJ, AE-AJ-FZ-AFZ]` | FREE_ZONE | 4 | 54 |

A tenant-scoped exception is **not** a jurisdiction node. It is applied after the jurisdiction
binding and is recorded separately; it does not change the path or the specificity score.

### 4.4 Effective-Dated Assignments

A legal entity, branch, location, employee, customer, supplier, or asset has an assignment to a
jurisdiction for a date range. An assignment can change:

```text
LE-100: AE-DU        [2024-01-01, 2026-06-30)
LE-100: AE-AJ        [2026-07-01, open)
```

A transaction on 2026-05-01 resolves through `AE-DU`; a transaction on 2026-08-01 resolves through
`AE-AJ`. The old assignment is never deleted.

### 4.5 Free Zones and Special Regimes

A free zone is a more specific node under a country or subdivision. Its rules can differ from the
mainland for labour, payroll, tax, e-invoicing, and documents. The resolver does not assume that the
country pack applies to the free zone; the most specific binding wins, and a missing free-zone binding
falls back only where the variation is non-mandatory and the fallback policy permits it.

### 4.6 Cross-Border Coordinates

A cross-border transaction has two coordinates:

```text
supplier side: (tenant, LE-AE, ..., as_of_date)
customer side: (tenant, LE-SA, ..., as_of_date)
```

Each side is resolved independently. The mechanism does not apply one side's rule to both. If both
sides resolve to mandatory rules that conflict, the result is `CONFLICT` and is escalated; it is not
silently resolved in favor of the larger side, the supplier, or the first match.

---

## 5. Time Model

### 5.1 Two Time Axes

The mechanism uses two time axes:

| Axis | Meaning | Fields |
|---|---|---|
| **Valid time** | When the rule applies in the real world. | `valid_from`, `valid_to` |
| **Knowledge time** | When the organization recorded, approved, or knew the rule. | `recorded_at`, `approved_at`, `known_from` |
| **Release time** | When the pack version was released, certified, and activated. | `released_at`, `activated_at` |

The three are related but not identical:

```text
Future-dated change:
  recorded_at < approved_at < valid_from = activated_at

Retroactive change:
  valid_from < recorded_at < approved_at < activated_at

Emergency change:
  valid_from ≈ recorded_at ≈ activated_at, with a post-review later
```

### 5.2 Half-Open Intervals

Every effective window is half-open:

```text
[valid_from, valid_to)
```

- `valid_from` is inclusive.
- `valid_to` is exclusive.
- A null `valid_to` means open-ended.
- An interval with `valid_from = valid_to` is empty and is rejected.

Half-open intervals avoid the classic one-day gap or double-count at a boundary:

```text
Binding A: [2026-01-01, 2027-01-01)
Binding B: [2027-01-01, open)
```

There is no gap and no overlap. A transaction at 2026-12-31T23:59 uses A; a transaction at
2027-01-01T00:00 uses B.

### 5.3 Time Zones and Calendar Boundaries

Business dates are Gregorian dates. A timestamp is stored with a time zone and converted to the
tenant's configured zone before a date is derived. A rule that takes effect "on 1 January" is
effective at the start of that date in the relevant jurisdiction's time zone, not the server's.

Hijri dates are presentation. A Hijri date is derived from the recorded Gregorian value and the
configured Hijri variant; the conversion basis is stored. A Hijri-only rule is converted to its
Gregorian effective date by the rule pack, with the conversion evidence.

### 5.4 As-Of Resolution

The resolver has two as-of modes:

| Mode | Input | Use |
|---|---|---|
| **Business as-of** | `as_of_date` | Calculate a transaction, filing, or payroll result. |
| **Knowledge as-of** | `as_of_date` + `known_as_of` | Audit, dispute, or "what did we know then?" reconstruction. |

Business as-of selects the binding whose valid window contains the date, using the pack that was
active for the scope on that date. Knowledge as-of selects the evidence that was recorded at or before
`known_as_of`; it does not use a later approval or a later pack.

### 5.5 The Resolution Date Is Not the Current Date

A common defect is to resolve with `today()` and then apply the result to a historical transaction.
The mechanism forbids this: the resolver requires an explicit `as_of_date`, and the evidence records
it. A missing date is a validation error, not a default to today.

---

## 6. Interval Algebra

### 6.1 Operations

| Operation | Definition | Use |
|---|---|---|
| **Contains** | `a.from <= d < a.to` | Does the interval cover the date? |
| **Overlaps** | `max(a.from, b.from) < min(a.to, b.to)` | Do two intervals share a date? |
| **Adjacent** | `a.to = b.from` or `b.to = a.from` | Can two intervals be coalesced? |
| **Contains interval** | `a.from <= b.from` and `b.to <= a.to` | Is one window inside another? |
| **Coalesce** | Merge adjacent or overlapping intervals into a minimal set | Normalise a binding timeline. |
| **Gap** | A date inside the requested range with no covering interval | A missing rule. |
| **Clip** | Intersect an interval with a requested range | Limit a resolution to a period. |

### 6.2 Normalisation

A binding timeline is normalised before activation:

1. Sort by `valid_from`.
2. Reject an empty interval.
3. Reject an overlap with a different binding at the same scope and precedence.
4. Coalesce adjacent intervals only when the content hash is identical.
5. Record a gap as an explicit `MISSING` interval, not as a silent fallback.

### 6.3 Overlap Example

```text
A: [2026-01-01, 2026-12-31)   // 364 days, ends 30 Dec
B: [2027-01-01, open)          // starts 1 Jan
C: [2026-06-01, 2027-05-31)    // overlaps A and B
```

`C` overlaps `A` and `B`, so activating `C` is rejected until `A` and `B` are re-cut. The system does
not "pick the latest" or "pick the longest"; it reports the conflict.

### 6.4 Interval Property Tests

The implementation should property-test:

- No two active intervals for the same scope overlap.
- Coalescing preserves the union of the intervals.
- Clipping preserves the intersection.
- A date is covered by exactly one interval or none.
- A retroactive insertion does not change the result for a date outside its window.

---

## 7. Variation and Binding Model

### 7.1 Variation Point

A variation point declares **where** behavior can vary:

```text
RegulatoryVariationPoint {
  variation_code, module_code, capability_code,
  variation_class, value_type, binding_type,
  mandatory, fallback_allowed, minimum_specificity,
  status, owner_role, introduced_in_module_version
}
```

### 7.2 Variation Classes

| Class | Meaning | Example |
|---|---|---|
| `UNIVERSAL` | Same in every jurisdiction | A double-entry invariant. |
| `COUNTRY` | Differs by country | VAT standard rate. |
| `SUBDIVISION` | Differs by emirate/province | A local labour rule. |
| `FREE_ZONE` | Differs by free zone | DIFC/ADGM employment. |
| `ENTITY_TYPE` | Differs by legal form or ownership | Zakat vs CIT allocation. |
| `TRANSACTION_TYPE` | Differs by transaction | Import vs domestic excise. |
| `POPULATION` | Differs by population | Qatarisation-countable jobs. |
| `TENANT` | Tenant-specific approved deviation | A group-specific filing calendar. |

### 7.3 Binding Types

A binding can point to:

- a parameter value,
- a decision table,
- a formula,
- a script version,
- a statutory layout,
- a mandatory field set,
- an authority profile,
- a local extension,
- an exception.

The binding type is constrained by the variation point. A rate variation cannot bind to a layout; a
layout variation cannot bind to a decimal.

### 7.4 Binding Identity and Versioning

A binding is identified by:

```text
(tenant_id, variation_point_id, jurisdiction_code, scope_type, scope_ref, valid_from)
```

A binding is never edited after activation. A change creates a successor with a new `valid_from` and
ends the prior binding the day before. The prior binding remains readable for reconstruction.

### 7.5 Binding Content Hash

Every binding has a content hash over its canonical value, source, and effective window. The hash is
used in evidence and in pack manifests. A hash mismatch blocks activation.

---

## 8. Resolution Algorithm

### 8.1 Inputs

```text
resolve(
  tenant_id,
  legal_entity_id,
  scope_type, scope_ref,
  domain_code, module_code,
  population_ref?,
  as_of_date,
  known_as_of?
)
```

### 8.2 Steps

```text
1. Validate the tenant and scope.
2. Load the legal entity's jurisdiction assignment effective on as_of_date.
3. Build the jurisdiction path from GLOBAL to the assigned node.
4. Validate every node and every parent-child window on the path.
5. Load the active pack context for the domain and path on as_of_date.
6. Load the variation points for the module and domain.
7. For each variation point:
   a. Load candidate bindings whose valid window contains as_of_date.
   b. Filter by jurisdiction path, scope, and population.
   c. Rank by specificity descending, then precedence ascending.
   d. Reject an ambiguous tie.
   e. If no candidate and the point is mandatory, record a gap and block.
   f. If no candidate and the point is non-mandatory, apply the configured default only if allowed.
   g. If a script binding, resolve the exact script version and hash.
8. Apply approved tenant exceptions after the jurisdiction binding, never to a mandatory point.
9. Build the binding set and the candidates list.
10. Compute the canonical evidence hash.
11. Return Resolved, ResolvedWithException, Incomplete, or Conflicted.
```

### 8.3 Ranking

```text
rank(binding) = (
  -specificity(binding),
  binding.precedence,
  binding.valid_from,
  binding.binding_id
)
```

The negative specificity makes a higher specificity sort first. Precedence is a tie-breaker at the
same specificity. `valid_from` and `binding_id` are deterministic tie-breakers only after the first
two; they must never override an ambiguity that should be reported. If two candidates share the same
specificity and precedence, the result is `Conflicted` with `AMBIGUOUS_PRECEDENCE`, not a silent
choice.

### 8.4 Mandatory Rule Protection

A mandatory variation point has:

- `mandatory = true`,
- `fallback_allowed = false`,
- a `minimum_specificity`.

The resolver requires an active binding at or above the minimum specificity. A lower-specificity
binding, a global default, another country's value, or a tenant exception is **not** a substitute. The
result is `Incomplete` with a gap, and the dependent calculation is blocked.

### 8.5 Exceptions

A tenant exception is an approved, time-bound deviation from a non-mandatory binding. It is applied
after the jurisdiction binding and is recorded in the evidence. It cannot:

- target a mandatory point,
- outlive the configured maximum duration,
- apply outside its approved scope,
- survive its expiry.

### 8.6 Result Statuses

| Status | Meaning | Consumer behavior |
|---|---|---|
| `Resolved` | Every required binding is present. | Calculate. |
| `ResolvedWithException` | A valid exception is applied. | Calculate and disclose. |
| `Incomplete` | A mandatory binding is missing. | Block the regulatory calculation. |
| `Conflicted` | Ambiguity, overlap, or cross-border conflict. | Escalate; do not calculate. |
| `Suspended` | The pack is suspended or the certification expired. | Block or degrade per policy. |

### 8.7 Evidence

The evidence record contains:

```json
{
  "coordinate": {
    "tenant_id": "uuid",
    "legal_entity_id": "uuid",
    "scope_type": "LEGAL_ENTITY",
    "scope_ref": "uuid",
    "domain_code": "VAT",
    "module_code": "VAT",
    "as_of_date": "2026-06-15",
    "known_as_of": "2026-06-15"
  },
  "path": ["GLOBAL", "GCC", "AE", "AE-AJ", "AE-AJ-FZ-AFZ"],
  "pack": {"pack_code": "AE-VAT", "version": "4.0.0", "content_hash": "hex64"},
  "bindings": [
    {"variation_code": "VAT_STANDARD_RATE", "binding_id": "uuid",
     "value": "5.00", "specificity": 54, "precedence": 10,
     "valid_from": "2026-01-01", "valid_to": null}
  ],
  "exceptions": [],
  "gaps": [],
  "candidates": [],
  "evidence_hash": "hex64"
}
```

The hash is computed over a canonical serialisation of the coordinate, path, pack, bindings,
exceptions, and gaps. The same inputs must produce the same hash on every node and every replay.

---

## 9. Pack, Profile, and Layout Time

### 9.1 Pack Manifest

A pack manifest is a business description of the content:

```text
JurisdictionPackManifest {
  pack_code, version, jurisdictions, domains,
  module_versions, dependencies, contents,
  effective_from, effective_to,
  certification_status, content_hash, status
}
```

A pack is **not** a bag of current values. It is a versioned unit whose contents have their own
effective windows. A pack can be active for a scope while a binding inside it has a later
`valid_from`.

### 9.2 Pack Installation

A `PackInstallation` is tenant- and scope-specific:

```text
installation = (tenant_id, manifest_id, target_scope, status, activated_at, rollback_manifest_id)
```

The active installation is a time range. A transaction on a date before `activated_at` resolves
through the prior installation, even if the new pack is current today.

### 9.3 Localization Profile Time

A localization profile (language, calendar, currency, formats, identifiers) has its own effective
window. A profile change is prospective unless a retroactive change is approved. A historical document
reprint uses the profile effective on the original issue date, not the current profile.

### 9.4 Statutory Layout Time

A statutory layout has a version, an effective window, a language, a mandatory field set, and a
retention policy. An activated layout is immutable. A new form or field creates a new version. A
document issued under version 2 is never re-rendered under version 3; a correction creates a new
document version with its own evidence.

### 9.5 Authority Profile and Filing Calendar Time

An authority profile (channel, cadence, calendar, evidence requirements) is effective-dated. A filing
obligation uses the calendar effective for its period. A calendar change after the period does not
retroactively change the original due date; it creates a new calendar version for future periods.

---

## 10. Change Lifecycle

### 10.1 Prospective Change

```text
recorded_at < approved_at < valid_from
```

The change is scheduled, simulated, certified, and activated on its effective date. The prior binding
ends the day before. The activation is a planned state transition, not a manual edit.

### 10.2 Future-Dated Change

A future-dated change is a prospective change with a known date. It is visible in the effective-date
calendar and cannot be activated before its date. If certification fails before the date, the prior
binding remains active and the gap is reported.

### 10.3 Retroactive Change

```text
valid_from < recorded_at < approved_at
```

A retroactive change is the hardest case. The mechanism:

1. Preserves the original binding, pack, and result.
2. Creates a successor binding with a `valid_from` in the past.
3. Keeps the original evidence and adds a restatement record.
4. Recomputes affected results with the new binding, separately.
5. Routes accounting corrections to the ledger owner.
6. Requires a post-implementation review.

The original result is never overwritten. A reconstruction as-of the original date returns the
original evidence; a restatement report shows the prior and new amounts side by side.

### 10.4 Emergency Change

An emergency change compresses the timeline but not the evidence gate. It has an executive sponsor, a
legal basis, a rollback plan, and a post-implementation review. The certification may be conditional
on the remaining tests, with a short expiry.

### 10.5 Retirement

A binding, pack, profile, layout, or jurisdiction is retired only when:

- no active scope depends on it,
- a successor or archive plan exists,
- the last live date is recorded,
- historical evidence remains reconstructable.

Retirement does not delete history. A retired object is excluded from new resolutions but remains
readable for reconstruction.

---

## 11. Caching and Invalidation

### 11.1 Cache Key

```text
cache_key = hash(
  tenant_id, legal_entity_id, scope_type, scope_ref,
  domain_code, module_code, population_ref,
  as_of_date, known_as_of,
  pack_version, binding_set_hash
)
```

The cache key includes the **pack version** and the **binding-set hash**, not just the entity and
date. A pack activation or binding change invalidates the key.

### 11.2 Cache Rules

1. A cached result is valid only for its coordinate and evidence hash.
2. A new binding, pack activation, suspension, rollback, or profile change invalidates the affected
   keys.
3. A historical result is immutable: a later change does not rewrite the cached historical evidence.
4. A consumer may cache a result for no longer than the configured maximum age.
5. A cache miss during a peer outage may use the last stored evidence if it is within the maximum age
   and the result is marked `STALE_EVIDENCE`.

### 11.3 Invalidation Triggers

| Trigger | Invalidate |
|---|---|
| Binding activated or superseded | All keys for the variation and scope. |
| Pack activated, suspended, rolled back | All keys for the target scope and domain. |
| Jurisdiction assignment changed | All keys for the entity and date range. |
| Profile or layout changed | All keys for the jurisdiction and document type. |
| Exception approved, expired, or revoked | All keys for the exception scope. |
| Tenant merged or split | All keys for both tenants, with mapping evidence. |

---

## 12. Logical Data Model

The following is a logical model, not a physical schema. The platform profile adds `tenant_id` to
every tenant-scoped record and uses exact decimals.

### 12.1 Core Entities

| Entity | Identity | Key fields | Invariants |
|---|---|---|---|
| `JurisdictionNode` | `jurisdiction_id` | code, level, parent, valid_from/to, aliases | Parent level allowed; child window inside parent. |
| `JurisdictionAssignment` | `tenant_id, assignment_id` | scope_type, scope_ref, jurisdiction_id, valid_from/to | No overlap for the same scope and date. |
| `VariationPoint` | `variation_point_id` | code, module, class, value_type, mandatory, fallback, min_specificity | Code unique per module; mandatory implies no fallback. |
| `VariationBinding` | `tenant_id, binding_id` | point, jurisdiction, scope, value, precedence, valid_from/to, status, hash | One active per point/scope/date; no edit after activation. |
| `LocalizationProfile` | `tenant_id, profile_id` | jurisdiction, languages, calendar, currency, formats, valid_from/to | One active per jurisdiction/date. |
| `StatutoryLayout` | `layout_id` | jurisdiction, document type, language, field set, valid_from/to, hash | Immutable after activation. |
| `AuthorityProfile` | `authority_profile_id` | jurisdiction, authority, domain, channel, cadence, calendar, valid_from/to | Periodic cadence requires a calendar. |
| `LocalExtensionDefinition` | `extension_id` | entity, field, type, jurisdiction, required, status | Never shadows a canonical field. |
| `LocalExtensionValue` | `tenant_id, value_id` | extension, entity_ref, value, valid_from/to | One value type; no overlap. |
| `PackManifest` | `manifest_id` | pack_code, version, jurisdictions, modules, contents, valid_from/to, hash, certification | Hash covers contents; active requires certification. |
| `PackInstallation` | `tenant_id, installation_id` | manifest, target scope, status, activated_at, rollback | One active per scope; activation requires conformance. |
| `ConformanceRun` | `tenant_id, run_id` | profile, manifest, results, hash | Bound to exact versions. |
| `RegulatoryChangeImpact` | `tenant_id, impact_id` | change, points, packs, modules, severity, effective date | Critical requires legal review. |
| `LocalizationException` | `tenant_id, exception_id` | point, scope, value, justification, approval, valid_from/to | Never a mandatory point; max duration. |
| `ResolutionEvidence` | `tenant_id, evidence_id` | coordinate, path, pack, bindings, gaps, exceptions, hash | Append-only; hash verifies. |

### 12.2 Keys and Indexes

The logical access paths are:

- `VariationBinding` by `(tenant_id, variation_point_id, jurisdiction_code, scope_type, scope_ref,
  valid_from)`.
- `JurisdictionAssignment` by `(tenant_id, scope_type, scope_ref, valid_from)`.
- `PackInstallation` by `(tenant_id, target_scope_type, target_scope_ref, pack_code, activated_at)`.
- `ResolutionEvidence` by `(tenant_id, legal_entity_id, domain_code, as_of_date)`.
- `LocalExtensionValue` by `(tenant_id, extension_id, entity_ref, valid_from)`.

Every tenant-scoped index leads with `tenant_id`.

---

## 13. Worked Examples

### 13.1 UAE Free Zone vs Country

**Coordinate:** tenant T1, legal entity LE-100, `AE-AJ-FZ-AFZ`, domain `PAYROLL`, as-of 2026-12-01.

**Path:** `[GLOBAL, GCC, AE, AE-AJ, AE-AJ-FZ-AFZ]`.

**Candidates:**

| Binding | Jurisdiction | Specificity | Precedence | Valid |
|---|---|---:|---:|---|
| WPS rule, federal | AE | 22 | 10 | [2026-01-01, open) |
| WPS rule, Ajman | AE-AJ | 33 | 10 | [2026-01-01, open) |
| WPS rule, AFZ | AE-AJ-FZ-AFZ | 54 | 10 | [2026-01-01, open) |

**Result:** the AFZ binding wins at specificity 54. The evidence lists all three candidates. If the
AFZ binding is mandatory and missing, the result is `Incomplete`, not a fallback to Ajman or the UAE.

### 13.2 Saudi GOSI Rate Change

**Change:** a GOSI rate change effective 2026-07-01, approved 2026-05-15.

```text
old binding: [2025-07-01, 2026-07-01)  rate 9.75/11.75
new binding: [2026-07-01, open)        rate 10.75/12.75
```

**Payroll for June 2026:** old binding. **Payroll for July 2026:** new binding. A transaction dated
2026-06-30T23:59 uses the old binding; 2026-07-01T00:00 uses the new one.

### 13.3 Retroactive Change

**Change:** a court decision on 2026-11-01 changes a 2026-01-01 rule. The original result was filed
with the old rule.

- The original evidence is retained.
- A new binding is created with `valid_from = 2026-01-01`, `recorded_at = 2026-11-01`.
- The original result is not overwritten.
- A restatement report shows the original and corrected amounts.
- The accounting correction is routed to the ledger owner.

A reconstruction with `known_as_of = 2026-06-30` returns the original evidence; a reconstruction with
`known_as_of = 2026-12-01` returns the corrected evidence and the restatement reference.

### 13.4 Qatar Payroll: GRSIA and WPS

**Coordinate:** tenant T1, LE-QA-01, Qatar, `PAYROLL`, as-of 2026-11-30.

The resolver selects:

- GRSIA rate and ceiling from the GRSIA pack.
- WPS due date and seven-day window from the WPS pack.
- EOSB 21 days/year from the EOSB pack.
- Qatarisation target from the Qatarisation pack.
- Minimum wage from the minimum-wage pack.

Each is a separate variation point with its own binding. A missing GRSIA binding blocks the GRSIA
calculation but does not block the WPS calculation unless the WPS variation depends on it.

### 13.5 Cross-Border VAT

**Supplier:** AE entity, **Customer:** SA entity, **as-of:** 2026-06-15.

The supplier side resolves the UAE VAT treatment; the customer side resolves the Saudi treatment. If
the two sides produce conflicting mandatory treatments, the result is `CONFLICT` with both evidence
sets, and the case is routed to tax counsel. The mechanism does not choose one side.

### 13.6 Pack Rollback

A pack `AE-VAT 5.0.0` is activated on 2027-01-01. A defect is found on 2027-01-10. The prior pack
`4.0.0` is restored for the same scope.

- New transactions from 2027-01-10 use `4.0.0`.
- Transactions from 2027-01-01 to 2027-01-09 retain their original `5.0.0` evidence.
- The rollback is recorded with the reason and the rollback manifest.
- A reconstruction of 2027-01-05 returns `5.0.0`, not `4.0.0`.

---

## 14. Testing Strategy

### 14.1 Time-Travel Tests

1. Resolve a date inside each binding window.
2. Resolve the day before and the day after a boundary.
3. Resolve a date with no binding and assert `Incomplete`.
4. Resolve a date after a retroactive change and assert the original evidence is preserved.
5. Reconstruct with `known_as_of` before and after the change.

### 14.2 Interval Property Tests

1. No two active intervals for the same scope overlap.
2. Coalescing preserves the union.
3. Clipping preserves the intersection.
4. A random date is covered by at most one interval.
5. A gap is reported, not filled silently.

### 14.3 Jurisdiction Tests

1. Country vs subdivision vs free zone: the most specific wins.
2. A missing free-zone mandatory binding blocks; a non-mandatory one falls back per policy.
3. A reassignment mid-period uses the assignment effective on the transaction date.
4. A path with an invalid parent-child window is rejected.
5. An alias resolves to the canonical node.

### 14.4 Concurrency and Cache Tests

1. Two activations for the same scope and date cannot both succeed.
2. A binding change invalidates the cache for the affected coordinate.
3. A historical cache entry is not overwritten by a later change.
4. A cache miss during a peer outage uses the last evidence only within the maximum age.

### 14.5 Multi-Tenant Tests

1. Tenant A cannot resolve Tenant B's binding.
2. A global reference entity carries no tenant data.
3. A tenant exception cannot cross the tenant boundary.
4. A tenant merge preserves both evidence sets.

### 14.6 Certification Tests

1. A pack with a failed conformance run cannot activate.
2. A conditional certification expires and blocks new deployments.
3. A module version outside the pack's range is incompatible.
4. A content hash mismatch blocks activation.

---

## 15. Operational Runbook

### 15.1 Add a Country

1. Register the jurisdiction nodes and aliases.
2. Create the localization profile and identifier types.
3. Declare the module variation points and conformance profile.
4. Author the pack, legal review, and translations.
5. Run conformance and certify.
6. Release, notify, stage, canary, and activate.
7. Publish the coverage cell and monitor.

### 15.2 Change a Rate

1. Capture the change and source.
2. Assess the impact on variation points and tenants.
3. Create the successor binding with the effective date.
4. Run the simulation and legal review.
5. Certify and release.
6. Activate on the effective date.
7. Reconcile the first period.

### 15.3 Handle a Retroactive Change

1. Capture the change and classify it retroactive.
2. Obtain the legal basis and restatement plan.
3. Create the successor binding with the past effective date.
4. Preserve the original evidence.
5. Simulate the restatement.
6. Release and activate.
7. Route accounting corrections and notify tenants.
8. Complete the post-implementation review.

### 15.4 Suspend or Roll Back a Pack

1. Record the reason and the affected scope.
2. Suspend new calculations or roll back to the prior pack.
3. Notify tenants and open remediation.
4. Fix, re-certify, and reactivate.
5. Verify the first period and close.

---

## 16. Risks and Open Questions

| Risk | Impact | Mitigation |
|---|---|---|
| A jurisdiction path is wrong | Wrong rule and penalty exposure | Effective-dated assignments; mandatory path validation; audit sampling. |
| A binding window overlaps | Ambiguous rule | Interval validation; conflict detection; activation block. |
| A retroactive change overwrites history | Audit failure | Bitemporal evidence; original result preserved; restatement separate. |
| A pack is activated without certification | Non-compliant customer result | Conformance gate; release approval; rollback plan. |
| A cache serves stale evidence | Wrong result after a change | Coordinate + pack version + hash key; invalidation; max age. |
| A partner authors a pack without legal review | Legal liability | RL10n certification; vendor release gate; indemnity. |
| A free zone is treated as mainland | Wrong payroll/tax | Most-specific resolution; zone packs; mandatory gap block. |
| A cross-border conflict is resolved silently | Wrong VAT/WHT | Two-sided resolution; `CONFLICT` status; escalation. |

**Open questions:**

1. Should `known_as_of` be mandatory for every evidence record or only for audit reconstruction?
2. How long should the original and restated evidence be retained?
3. Should a tenant exception be allowed for a non-mandatory rule that affects a statutory amount?
4. How should a pack that is legal in one emirate but not another be scoped?
5. What is the maximum acceptable cache age during a jurisdiction-registry outage?
6. Should the resolution evidence be stored per transaction or per batch with a manifest?
7. How should a jurisdiction split or rename be migrated without breaking historical paths?
8. What is the certification evidence standard for a partner-authored pack?
9. How should a retroactive change that crosses a closed period be presented in the ledger?
10. Should the coverage matrix be public to customers, partners, or only internal?

---

## 17. Mapping to the Specifications

| Design element | RI18n requirement | RL10n requirement |
|---|---|---|
| Variation point | RIN-FR-001, RIN-FR-002 | — |
| Binding and version | RIN-FR-004, RIN-FR-006 | — |
| As-of resolution | RIN-FR-007, RIN-FR-010 | — |
| Mandatory protection | RIN-FR-005, RIN-FR-012 | RLN-BR-007 |
| Conflict detection | RIN-FR-013 | RLN-ALG-003 |
| Localization profile | RIN-FR-014 to RIN-FR-019 | RLN-FR-017 |
| Statutory layout | RIN-FR-020 to RIN-FR-024 | RLN-FR-016 |
| Pack manifest and compatibility | RIN-FR-028, RIN-FR-029 | RLN-FR-024 |
| Activation and rollback | RIN-FR-030, RIN-FR-031 | RLN-FR-027 |
| Conformance and certification | RIN-FR-032 to RIN-FR-034 | RLN-FR-021 to RLN-FR-023 |
| Change impact | RIN-FR-035 to RIN-FR-037 | RLN-FR-005 to RLN-FR-014 |
| Multi-jurisdiction | RIN-FR-039 to RIN-FR-041 | RLN-FR-013 |
| Evidence and reconstruction | RIN-FR-042 | RLN-FR-023, RLN-FR-036 |
| Coverage matrix | RIN-FR-041 | RLN-FR-002, RLN-RPT-001 |
| Emergency and retroactive | RIN-FR-008, RIN-FR-009 | RLN-FR-034, RLN-FR-035 |

---

## 17A. Universal Extension Model Across All Modules

Regulatory and localization change is not confined to payroll or invoicing. VAT rates, e-invoicing
formats, direct-tax rules, customs classifications, document requirements, approval thresholds,
working-time rules, and reporting formats change in almost every module. The extension model must
therefore be a **platform capability available to every module**, not a payroll-only feature.

### 17A.1 Four Mechanisms, Used in Order

Use the least powerful mechanism that solves the problem. Escalate only when the lower level cannot
express the need.

| Level | Mechanism | Owner | Use when | Examples |
|---|---|---|---|---|
| 1 | **Configuration** | The module | A value, threshold, code, or flag changes. | VAT rate, approval limit, tolerance, retention period. |
| 2 | **RI18n declarative variation** | RI18n | The behavior differs by jurisdiction, scope, population, or date, but is a binding to a value/table/layout/profile. | Country VAT pack, WPS rule, statutory layout, identifier format. |
| 3 | **CSL scripting** | CSL | The logic cannot be expressed as a value or table, but is deterministic business logic. | Derived pay element, complex eligibility, allocation formula, validation rule. |
| 4 | **Plugin or external adapter** | PPL / a general extension platform | The need is packaged code, a device, a connector, a certified tax engine, or a vendor SDK. | Biometric device adapters, ASP/e-invoicing connectors, bank feeds, tax-engine bridge. |

A module should expose Levels 1–3 for its own rules. Level 4 is exceptional and must be certified,
versioned, and isolated.

### 17A.2 The Module Extension Contract

Every module that claims extensibility publishes a local **Extension Contract** with:

1. **Variation points** — the declared places where jurisdiction, scope, population, or tenant can
   change behavior (RI18n).
2. **Script hooks** — named inputs, outputs, allowed operations, error codes, determinism rules, and
   performance limits (CSL).
3. **Plugin hooks** — only where a packaged extension is justified; the extension point, lifecycle,
   compatibility range, sandbox, and certification (PPL or a general extension platform).
4. **Events and data contracts** — the business events and views an extension may consume or publish.
5. **Conformance profile** — the test suite that proves the module and extension/pack fit.
6. **Upgrade and deprecation policy** — version ranges, migration, and retirement.

A module without an Extension Contract is not "extension-ready", even if it has configuration
parameters.

### 17A.3 Likely Extension Points by Module

| Module | Declarative (RI18n) | Script (CSL) | Plugin/adapter (exceptional) |
|---|---|---|---|
| GNL | Statutory chart, tax account purposes, period rules | Allocation/elimination formula, validation | Consolidation connector |
| ACP | WHT rates, invoice fields, approval limits | Matching tolerance, three-way-match rule | Supplier network, OCR |
| ACR | VAT/withholding, invoice layout, dunning | Credit scoring, revenue recognition | Collections, e-invoice ASP |
| CSB | Bank formats, reconciliation rules | Matching rule, fee calculation | Bank feed, payment gateway |
| FAS | Tax depreciation, capitalization rules | Depreciation formula (DEP/CSL) | Fixed-asset census device |
| HRS | Leave types, statutory minima, document rules | Leave accrual, eligibility, overtime eligibility | Background-check provider |
| PYR | Statutory deductions, payslip layout | Gross-to-net element, retro adjustment | Payroll localization plugin (PPL) |
| PDC | Cheque law, clearing rules | Discounting/charge calculation | Bank cheque-clearing feed |
| VAT | Country packs, rates, thresholds, returns | Special scheme determination | Tax-engine bridge |
| UPR/SRC/QPR | WPS/GRSIA/GOSI rules, EOSB, nationalisation | Proration, settlement, exception rules | Government portal connector |
| UEI/ZAT | PINT AE/ZATCA fields, layouts | Validation/derivation rules | ASP/ZATCA connector |
| GED | Document sets, expiry, retention | Requirement resolution, scoring | Government portal, OCR |
| GDT | CIT/Zakat/WHT/TP/DMTT packs | Taxable-income adjustments, WHT treaty logic | Tax-engine bridge |
| GEC | Excise/customs rates, tariff, valuation | Duty/excise calculation, drawback | Customs broker/portal |
| TNA | Shifts, calendars, biometric policy, payroll codes | Attendance/overtime/premium rules | Biometric device adapter |
| Sales (future) | Tax/pricing/currency | Discount, commission, revenue recognition | E-commerce/POS connector |
| Procurement (future) | Approval/tax/vendor rules | Matching, budget check | Supplier network |
| Inventory (future) | Valuation method, UoM, location rules | Costing, replenishment formula | WMS/scanner adapter |

### 17A.4 Generalizing the Plugin Capability

PPL currently owns **payroll** extension-pack lifecycle and certification. That is the right scope for
payroll, but it does not cover non-payroll plugins. The platform needs one of:

- a general **Extension Platform** module that owns plugin manifests, compatibility, sandboxing,
  certification, activation, and rollback for all modules; or
- a broader PPL with a payroll-specific certification profile and a general profile.

The recommended path is a separate general **Extension Platform** module, with PPL remaining the
payroll-specific certification profile. This avoids turning payroll governance into a platform-wide
plugin runtime and keeps the payroll certification evidence intact.

### 17A.5 Guardrails

1. **Determinism** — a script or plugin produces the same output for the same inputs and versions.
2. **No hidden I/O** — scripts have no file, network, clock, random, or external side effects unless a
   declared adapter explicitly allows them.
3. **Tenant isolation** — an extension runs with the tenant's scope and cannot read another tenant.
4. **Version pinning** — every result cites the script/plugin/pack version; no "latest".
5. **Performance budget** — a hook has a maximum time and memory budget; exceeding it fails the
   calculation, not the whole payroll.
6. **Security review** — code extensions are reviewed, signed, and certified before activation.
7. **Deprecation** — an extension point has a support window and a migration path.
8. **No fork** — a customer-specific need is met by configuration, RI18n, or a tenant-scoped extension,
   never by a private branch of the core.

### 17A.6 Anti-Patterns

- A per-country `if` branch in the core.
- A customer-specific database trigger or hidden script.
- A plugin that writes directly to another module's tables.
- A script that calls an external service during payroll.
- A pack that activates without conformance or legal review.
- A "temporary" fork that becomes permanent.

### 17A.7 Decision Test

Ask, in order:

1. Is it a value or a flag? → **Configuration**.
2. Does it differ by jurisdiction, scope, population, or date? → **RI18n**.
3. Is it deterministic logic? → **CSL**.
4. Is it packaged code, a device, or a connector? → **Plugin/adapter**.
5. Is it legal interpretation? → **Human legal review**, recorded as evidence.

If the answer is "a bit of all", split the requirement into the layers rather than building a monolith.

---

## 18. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; no business behavior change. |
| 1.0.0 | 2026-12-08 | ERP Functional Specs project | Initial design of the RI18n/RL10n jurisdiction- and time-range-sensitive mechanism: coordinate system, jurisdiction model, bitemporal time model, interval algebra, resolution algorithm, pack/profile/layout time, change lifecycle, caching, logical data model, worked examples, testing, operations, and risks. |
