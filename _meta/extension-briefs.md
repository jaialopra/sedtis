# Extension Briefs — Flexible Depreciation, Customization Scripting, and Regulatory Jurisdictions

**Version:** 1.0.0  
**Date:** 2026-12-07  
**Status:** Authoring guidance; not normative for implementers  
**Companion:** `_meta/regulatory-source-pack.md` and `_meta/regulatory-briefs.md`

> These three modules form a configuration stack:
> **Regulatory Jurisdiction** (where and which rules) → **Customization Scripting** (how a rule is
> expressed and versioned) → **Flexible Depreciation** (a concrete consumer for asset depreciation).
> They are independently developable, with local contracts and stubs. Business-domain only: no
> parser, runtime, database, API, or code-hosting design.

---

## 1. Regulatory Jurisdiction (JUR)

### Mission
Be the single source of truth for regulatory geography and rule-pack resolution, so one software
instance can serve many legal entities and locations by setting the applicable jurisdiction and
letting the system resolve the correct effective-dated rule pack.

### Primary Actors
Regulatory compliance administrator, tax/legal counsel, payroll compliance officer, global process
owner, legal-entity controller, implementation consultant, auditor, localization vendor.

### Capabilities to Cover at Minimum
1. **Jurisdiction hierarchy** — global → GCC → country → emirate/province/governorate → municipality
   → free zone / special economic zone / financial free zone (for example DIFC, ADGM) → custom local
   jurisdiction. Parent/child, effective dates, status, aliases.
2. **Codes and identifiers** — ISO 3166-1 alpha-2, ISO 3166-2 subdivision codes, custom codes such as
   `UAE_AJM` as aliases; uniqueness, effective dating, deprecated codes, mapping to external
   authority codes.
3. **Jurisdiction attributes** — country, type, legal system, default language(s), currency,
   calendar, time zone, tax authority, labor authority, e-invoicing authority, social-security
   authority, data-protection authority, document authorities, default rule packs.
4. **Rule-pack registry** — domain (`PAYROLL`, `VAT`, `EINVOICING`, `EMPLOYEE_DOCUMENTS`,
   `DEPRECIATION`, `LABOR`, `WITHHOLDING`, other configurable domains), name, version, effective
   from/to, status, owner, source, legal review, hash, compatibility, supersession.
5. **Resolution** — given jurisdiction, domain, as-of date, legal entity/location/employee/asset,
   return the applicable rule pack and version, inherited defaults, local overrides, and evidence.
   Resolution order: explicit assignment → most specific jurisdiction → parent inheritance → global
   fallback, with mandatory rules protected.
6. **Assignment** — legal entity, branch, location, employee, customer, supplier, asset, transaction;
   multiple assignments; priority; effective dates; conflict detection; bulk assignment; migration.
7. **Local overrides** — express an emirate/free-zone/municipality deviation from the country pack;
   justification, source, approval, effective dates, expiry, scope, impact; prevent overriding
   mandatory federal rules unless policy allows.
8. **Lifecycle and rollout** — Draft, In Review, Approved, Active, Suspended, Superseded, Retired;
   sandbox/test, canary by legal entity, effective-date activation, rollback, compatibility checks.
9. **Governance** — legal source citation, review date, approval matrix, segregation of duties,
   change notifications, audit trail, legal-hold/retention.
10. **Reports** — jurisdiction map, assignments, rule-pack inventory, effective-date calendar,
    override register, unresolved/conflict report, change history, audit.
11. **Interfaces** — consumers (FAS/DEP, PYR/PSC, UPR, SRC, VAT, UEI, ZAT, GED) resolve rule packs;
    rule-pack providers publish packs; legal entity/location master supplies assignments; external
    legal sources are manual evidence.
12. **Standalone** — registry, hierarchy, resolution service, reports; no calculations.

### Key Entities
`Jurisdiction`, `JurisdictionAlias`, `JurisdictionAttribute`, `JurisdictionAssignment`,
`RulePack`, `RulePackVersion`, `RulePackSource`, `RulePackOverride`, `RuleDomain`,
`RulePackActivation`, `RulePackCompatibility`, `LegalReview`, `JurisdictionConflict`,
`Authority`, `EffectiveDateWindow`.

### Key Algorithms
- Hierarchy path resolution and cycle prevention.
- Effective-date selection (`from <= date <= to`, latest version, time zone/date basis).
- Assignment and override precedence.
- Mandatory/federal-rule protection.
- Rule-pack compatibility and dependency validation.
- Conflict detection (two active assignments/overrides for the same scope).
- Impact analysis (which entities/transactions would change).
- Alias/code normalization.

### Interfaces
- `EXT-JUR-<CONSUMER>-01` resolve rule pack (provided to all modules; local per consumer).
- `EXT-JUR-PROVIDER-01` publish/retire a rule pack (from domain pack owners).
- `EXT-JUR-MDM-01` legal entity/location assignments (optional).
- Published events: jurisdiction published/changed, rule pack published/activated/superseded,
  assignment changed.
- No GNL postings; §7.6 states explicitly.

### Independence and Degraded Modes
JUR is standalone as a registry/resolution service. Without consumer modules, it validates and
resolves packs. Without a rule-pack provider, packs can be entered manually with source evidence.
Without legal-entity master, assignments are imported. Production use is allowed with manual pack
maintenance; resolution evidence is always retained.

### Pitfalls
- Treating country as the only jurisdiction (ignoring emirates, free zones, municipalities).
- Hard-coded rule-pack selection.
- Child jurisdiction silently overriding mandatory federal rules.
- No effective-date/version conflict detection.
- Rule packs without source/legal review.
- Unclear assignment precedence.
- No impact analysis or rollback.

### Sources
ISO 3166-1/2, UAE emirate/subdivision codes, GCC country lists, official authority pages (FTA, ZATCA,
NBR, Oman TA, MOHRE, HRSD, GOSI, GPSSA, ILOE), IAS 16/IAS 8 for depreciation domain, vendor
localization guides. No source code.

---

## 2. Customization Scripting (CSL)

### Mission
Provide a governed business-rule scripting language and script registry for customizations such as
depreciation formulas, tax treatments, regulatory validations, and document checklists, with a
jurisdiction dimension, deterministic execution, testing, approval, and versioning.

### Primary Actors
Business rules author, finance/tax/payroll configuration specialist, regulatory reviewer, auditor,
implementation consultant, application owner.

### Capabilities to Cover at Minimum
1. **Language purpose and boundary** — business expression/rule language, not a general-purpose
   programming language; no I/O, network, file, database, random, or clock side effects; only
   declared inputs/outputs.
2. **Types** — money, decimal, integer, boolean, string, date, datetime, enum, rate, list, key-value,
   table/row, jurisdiction code.
3. **Expressions and statements** — arithmetic, comparison, boolean logic, conditional, assignment,
   local variables, return, error/warning; bounded iteration over a declared collection; no
   unbounded loops.
4. **Functions** — financial/depreciation (straight line, declining balance, sum-of-years,
   units-of-production helpers), date, duration, lookup/tier, aggregation, rounding, min/max,
   cap/floor, currency conversion (through an optional MCR view), jurisdiction lookup, table lookup,
   validation, error.
5. **Script structure** — metadata, declared inputs, constants, variables, outputs, result types,
   error codes, dependencies, jurisdiction/domain/object, effective dates, version.
6. **Script registry** — search by jurisdiction/domain/object/status/version; jurisdiction
   inheritance; aliases (`UAE_AJM`); effective-date resolution; one active version per scope/date;
   deprecation/supersession.
7. **Lifecycle** — Draft, In Review, Approved, Published, Superseded, Retired; clone/compare/rollback;
   change reason; impact analysis; immutable published versions.
8. **Testing and simulation** — test cases, expected outputs, boundary/negative tests, coverage,
   regression, sandbox with masked data, old-vs-new comparison.
9. **Approval and SoD** — author/reviewer/approver/publisher; no self-approval; jurisdiction-specific
   regulatory reviewer; dual control for high-impact scripts.
10. **Execution contract** — invocation by consumer (DEP, VAT, GED, PYR/PSC, UPR/SRC), input snapshot,
    output/error/warning, version recorded, idempotency, replay, execution limits, deterministic
    ordering.
11. **Dependency/impact** — scripts calling scripts/functions, consumer objects affected,
    jurisdiction/entity scope, effective-date conflicts.
12. **Security/data protection** — declared data access only, masked test data, restricted fields,
    access/audit, export controls.
13. **Reporting** — script inventory, active versions, jurisdiction coverage, change history,
    approvals, test coverage, execution errors, unused/deprecated scripts.
14. **Standalone** — editor, validator, test harness, registry; no production consumer execution.

### Key Entities
`Script`, `ScriptVersion`, `ScriptInput`, `ScriptOutput`, `ScriptVariable`, `ScriptFunction`,
`ScriptTestCase`, `ScriptTestRun`, `ScriptApproval`, `ScriptExecution`, `ScriptDependency`,
`ScriptRegistry`, `ScriptJurisdiction`, `ScriptChangeRequest`, `LanguageVersion`, `FunctionLibrary`.

### Key Algorithms
- Syntax/type validation and input/output contract checking.
- Deterministic evaluation order and bounded iteration.
- Rounding/currency rules, null/zero/negative behavior.
- Jurisdiction/effective-date/version resolution.
- Dependency graph/cycle detection.
- Test coverage and regression comparison.
- Impact analysis.
- Execution idempotency/replay.

### Interfaces
- `EXT-CSL-JUR-01` resolve jurisdiction/rule pack (Required).
- `EXT-CSL-DEP-01` depreciation calculation invocation (Optional/Required depending on deployment).
- `EXT-CSL-VAT-01`, `EXT-CSL-GED-01`, `EXT-CSL-PSC-01` consumer contracts (Optional).
- `EXT-CSL-MCR-01` rate lookup (Optional).
- Published events: script approved/published/superseded/retired, execution failed.
- No GNL postings; §7.6 states explicitly.

### Independence and Degraded Modes
CSL is standalone for authoring/validation/testing. Without JUR, a local jurisdiction list is used.
Without consumers, scripts are tested but not executed in production. Without MCR, functional currency
only. No script can perform external I/O.

### Pitfalls
- Becoming a general programming language or parser spec.
- Non-determinism/side effects.
- No jurisdiction/effective-date resolution.
- Weak testing/approval.
- Unbounded execution.
- Exposing restricted data to scripts.
- Duplicating PayrollScripting semantics without a boundary.

**Boundary with PayrollScripting (PSC):** PSC remains the payroll-specific authoring/governance
capability for pay calculations. CSL is the general customization language and registry for
non-payroll domains (depreciation, VAT, documents, regulatory validations) and may be used by PSC as
an optional execution layer. Each spec defines its own local view; neither requires the other.

### Sources
Oracle FastFormula, SAP HCM calculation rules, Workday calculated fields, Odoo salary rules, ISO 3166,
IAS 16/IAS 8 for depreciation functions. No source code.

---

## 3. Flexible Depreciation (DEP)

### Mission
Let the business configure, version, test, approve, and calculate flexible depreciation methods —
including formula-based and jurisdiction-specific tax methods — for the Fixed Assets module, without
changing core code and without weakening asset-register controls.

### Primary Actors
Fixed asset accountant, tax accountant, controller, financial reporting manager, configuration
specialist, auditor, jurisdiction reviewer.

### Capabilities to Cover at Minimum
1. **Method catalog** — built-in and custom methods; method type (straight line, declining balance,
   double declining, sum-of-years, units of production, usage/units, tiered/banded, composite,
   component, group, tax, formula); status, version, jurisdiction, book type.
2. **Method parameters** — useful life, residual/salvage, rate/factor, switch-over rule (declining to
   straight line), first/last-year convention, full-month/half-year/mid-month/next-month/actual-days,
   proration basis, cap/floor, maximum depreciation, negative-depreciation policy, rounding,
   currency, tax/book, component/group allocation.
3. **Formula-based methods** — expression/script via CSL; declared inputs (cost, NBV, life, period,
   usage, revaluation, impairment), outputs (period depreciation, accumulated, NBV), error handling,
   deterministic calculation.
4. **Jurisdiction dimension** — country/emirate/free-zone tax methods and local rules; resolution via
   JUR; method availability by jurisdiction, effective dates, mandatory local method, book vs tax.
5. **Versioning and effective dates** — method version, effective from/to, asset applicability,
   prospective/retrospective changes, change in estimate (IAS 8), approval, supersession, rollback.
6. **Calculation service** — generate schedule; period depreciation; additions/disposals/transfers;
   partial period; revaluation/impairment effects; changes in life/residual/method; catch-up;
   units-used; cap/floor; rounding/residual; multi-component; group/composite; tax/book parallel.
7. **Validation** — method completeness, no depreciation below residual, no over-life, convention
   consistency, formula type/return, jurisdiction compatibility, asset class applicability.
8. **Testing/simulation** — compare methods, what-if schedules, impact on depreciation expense/NBV,
   regression fixtures, approval evidence.
9. **Approval and SoD** — method author, reviewer, approver, publisher; tax/regulatory review;
   no self-approval; high-impact dual control.
10. **Interfaces** — FAS (Required: asset/master/run data and calculation results), CSL (Required for
    formula methods; optional for built-in), JUR (Required for jurisdiction/tax resolution), GNL? no
    posting; FAS posts. No asset ownership.
11. **Reporting** — method inventory, applicability by jurisdiction/class, schedule, method
    comparison, change history, test/approval, audit.
12. **Standalone** — method registry and calculator with FAS stub; no production FAS run.

### Key Entities
`DepreciationMethod`, `MethodVersion`, `MethodParameter`, `MethodFormula`, `MethodConvention`,
`MethodApplicability`, `MethodJurisdiction`, `DepreciationSchedule`, `DepreciationCalculation`,
`MethodTestCase`, `MethodApproval`, `MethodChange`, `AssetDepreciationInput`, `BookType`,
`ComponentAllocation`, `MethodComparison`.

### Key Algorithms
- Straight line: `(cost − residual) / life`.
- Declining balance: `NBV × rate`, with switch-over to straight line when higher.
- Double declining: `NBV × (2 / life)`.
- Sum-of-years: `(cost − residual) × remaining life / sum-of-years`.
- Units of production: `(cost − residual) × units used / total units`.
- Formula-based method via CSL.
- Convention/proration (full month, half-year, mid-month, next month, actual days).
- Disposal/transfer partial-period.
- Revaluation/impairment effect on depreciable base.
- Change in life/residual/method: prospective vs retrospective/catch-up.
- Cap/floor/residual and rounding residual.
- Multi-component/group allocation.
- Jurisdiction method resolution/effective date.
- Validation and schedule generation.

### Interfaces
- `EXT-DEP-FAS-01` calculate depreciation schedule/period (Required).
- `EXT-DEP-FAS-02` read asset/class/run data (Required).
- `EXT-DEP-CSL-01` execute formula method (Required for formula methods).
- `EXT-DEP-JUR-01` resolve jurisdiction/tax method (Required).
- `EXT-DEP-MCR-01` currency/rate view (Optional).
- Published events: method published/superseded, schedule calculated, method change approved.
- No GNL postings; §7.6 states explicitly; FAS posts.

### Independence and Degraded Modes
Without FAS, DEP provides method registry and calculator with asset fixtures. Without CSL, built-in
methods and parameterized methods work; formula methods disabled. Without JUR, a local jurisdiction
list/default tax method is used. Without MCR, functional currency. Production requires FAS for the
asset register and run.

### Pitfalls
- Duplicating the FAS asset register or run ownership.
- Formula methods without determinism/validation.
- Ignoring switch-over/convention/proration.
- Depreciating below residual or over life.
- Applying tax method to book ledger without config.
- No change-in-estimate treatment.
- No jurisdiction/effective-date control.
- Rounding residual accumulating.
- No approval/audit for method changes.

### Sources
IAS 16 (depreciation method, useful life, residual, review), IAS 8 (changes in estimates),
IAS 36/IFRS 5 for impairment/held-for-sale interactions, ISO 3166-2 jurisdictions, vendor FAS guides
(SAP FI-AA, Oracle Assets, Dynamics 365 Fixed Assets, NetSuite), national tax depreciation guidance
(UAE corporate tax, ZATCA, Qatar, Oman, Bahrain, Kuwait) as effective-dated configuration. No source
code.

---

## 4. Cross-Module Boundary Summary

| Module | Owns | Calls | Posts? |
|---|---|---|---|
| JUR | Jurisdiction hierarchy, assignments, rule-pack registry/resolution | Legal entity/location master, pack providers | No |
| CSL | Language, script registry, execution contract | JUR, consumers | No |
| DEP | Depreciation method definitions, calculation/schedule | FAS, CSL, JUR | No; FAS posts |
| FAS | Asset register, depreciation run, postings | DEP (optional), GNL | Yes |

**Key rule:** DEP never writes the asset register; FAS never hard-codes a custom method. JUR never
calculates tax/depreciation; CSL never owns a rule pack. Each module has a local contract and can be
built against stubs.
