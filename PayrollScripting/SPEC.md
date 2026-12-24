---
module_id: PSC
module_name: Payroll Scripting
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [PYR]
  optional: [HRS, MCR]
provides_to: [PYR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Payroll Scripting — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial specification: governed payroll calculation-script catalog, anatomy, expression types, deterministic execution, version lifecycle, testing, approval, dependency analysis, execution handoff, migration, security, reporting, and configuration. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the Payroll Scripting module (module ID
`PSC`). The module governs **payroll calculation scripts**: business-readable, declarative rules that
calculate, validate, or derive values used in a payroll calculation without changing core payroll
logic.

A payroll calculation script is a governed business artefact, not a computer program. It has a named
owner, a defined scope, declared inputs and outputs, a version, an effective period, a test history,
approval evidence, and an execution record. This specification defines what a script may express, how
it is validated and tested, who may approve and publish it, how the applicable version is resolved,
how it is executed against a payroll run, and how every result is traced back to the exact version
and inputs that produced it.

The module deliberately does **not** define a programming language grammar, a parser, a compiler, a
runtime, a sandbox, a code repository, or a hosting model. Those are implementation choices. The
specification defines the business semantics that any implementation must preserve: declared data,
typed expressions, deterministic evaluation, controlled side-effect freedom, effective-dated
versioning, evidence, and segregation of duties.

The specification is written for business stakeholders who confirm the calculation rules, and for an
independent implementation team that must build, test, and accept the module using this document
alone.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Payroll-specific calculation rules change without core payroll code changes | A rule change is delivered as a new script version with an effective date; no core payroll release is required for the rule itself. |
| Every calculation is reproducible | Re-running the same version with the same input snapshot produces identical outputs, byte for byte after declared rounding. |
| Only authorized, tested rules reach production | No version is published without passing tests, meeting coverage gates, and completing review and approval. |
| Payroll results are traceable to a governed rule | Every script-produced result carries the script version, content hash, input hash, and execution identifier. |
| Rule changes are understood before they take effect | Every change has a dependency and impact analysis covering affected pay groups, employees, scripts, and reports. |
| Statutory and compliance-sensitive rules receive independent scrutiny | Compliance-sensitive scripts require a statutory/compliance review step independent of the author. |
| Scripts cannot alter data, call outside the payroll calculation, or behave differently on replay | Scripts have no side effects, no external calls, no file or network access, no randomness, and no clock dependency. |
| Test and simulation data protects employee privacy | Test data is synthetic or masked; restricted fields are unavailable unless explicitly granted. |
| The script estate remains orderly | Unused, orphaned, expiring, and superseded scripts are visible; one published version applies per scope and date. |

### 1.3 In Scope

1. **Script catalog and scope.** Script identity, purpose, owner, tags, compliance classification,
   country, legal entity, pay group, pay element, calculation stage, and effective period.
2. **Script anatomy.** Declared inputs, constants, local variables, outputs, result types, error and
   warning outcomes, and the prohibition of undeclared references and side effects.
3. **Business expression types.** Numeric, money, date, boolean, text, enumeration, rate, list, and
   key-value values; arithmetic, comparison, boolean logic, conditional, lookup, aggregation,
   rounding, date difference, tier/band, cap/floor, eligibility, and error-raising expressions.
4. **Deterministic execution.** Fixed evaluation order, short-circuit rules, null/zero/negative
   behaviour, evaluation-date basis, declared rounding points, execution limits, and the prohibition
   of external calls, file access, network access, randomness, and clock-dependent behaviour.
5. **Version lifecycle.** Draft, In Review, Approved, Published, Superseded, and Retired; effective
   dating; clone, compare, rollback by new version; immutable published versions; change reason and
   impact analysis.
6. **Testing and simulation.** Test cases with inputs and expected outputs, boundary and negative
   cases, regression suites, branch and boundary coverage, masked-data simulation, old-versus-new
   comparison, and approval gates on failing tests.
7. **Approval and segregation of duties.** Author, reviewer, approver, statutory reviewer, and
   publisher responsibilities; no self-approval; dual control for high-impact changes.
8. **Dependency and impact analysis.** Script-to-script calls, shared functions, pay-element
   dependencies, affected pay groups and legal entities, downstream reports, and effective-date
   conflicts.
9. **Execution contract with payroll.** Invocation, input snapshot, output lines, warnings and errors,
   idempotency, replay, partial failure, business execution limits, and the version recorded on
   results.
10. **Migration and compatibility.** Legacy formula import and mapping, language-version
    compatibility, function deprecation, conversion of old scripts, and parallel running.
11. **Security and data protection.** Least privilege over script content, masked test data, no access
    to restricted fields beyond declared inputs, audit of viewing, editing, approval, and execution,
    and export control.
12. **Reporting.** Script inventory, active versions, change and approval history, test coverage,
    execution errors, unused scripts, effective-date calendar, migration status, and audit reports.
13. **Configuration.** Language version, allowed functions, execution limits, approval matrix,
    coverage thresholds, retention, masking, freeze windows, and country function packs.
14. **Interfaces.** Payroll execution and result handoff, pay-element metadata, employee input view
    for test data, and rate lookup for test data.

### 1.4 Out of Scope

1. **Programming-language design.** Grammar, syntax notation, tokenisation, parsing algorithms,
   compiler architecture, bytecode, interpreter design, sandboxing technology, and memory management.
2. **Runtime and hosting.** Execution hosts, containers, scaling, scheduling infrastructure, code
   repositories, version-control systems, deployment pipelines, and database design.
3. **Editor and user-interface design.** Screen layout, navigation, visual design, syntax
   highlighting, autocomplete, and help-panel behaviour.
4. **Core payroll calculation.** Gross-to-net ordering, tax and social-insurance calculation, pay
   element ownership, payroll run lifecycle, payslip production, payment execution, and payroll
   posting. Those belong to the payroll module; this module supplies governed calculation rules and
   results to it.
5. **Statutory content.** Tax rates, contribution rates, thresholds, filing deadlines, and
   jurisdiction-specific legal tests are not defined here. A script may implement a parameterized
   business rule supplied by the client; the parameters remain configuration or declared inputs.
6. **General ledger posting.** This module never posts journals, never determines account purposes,
   and never reverses accounting entries.
7. **Payroll plugin lifecycle.** Packaged localization and extension packs, their certification,
   installation, upgrade, and rollback, are a separate business capability.
8. **Employee master data.** Employee identity, contracts, compensation, and personal data are owned
   by the workforce module and are consumed only through declared inputs or masked test data.
9. **Performance engineering.** Throughput, latency, and scalability targets are excluded; business
   execution limits are included because they protect payroll deadlines and control runaway rules.
10. **Legal or tax advice.** Every statement about jurisdiction, retention, or statutory review is a
    business control requirement, not a legal conclusion.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| Payroll Configuration Specialist | Authors and maintains scripts and test cases; requests publication; cannot approve or publish their own work. |
| Payroll Manager | Reviews business intent, approves standard and high-impact changes, and publishes approved versions within delegated authority. |
| Statutory and Compliance Reviewer | Reviews compliance-sensitive scripts for consistency with the applicable jurisdiction's rules and evidence requirements; independent of the author. |
| Payroll Operations Analyst | Runs simulations and test suites, monitors execution warnings and failures, and raises correction requests. |
| Internal Auditor | Inspects the script estate, approvals, test evidence, execution records, and segregation-of-duties exceptions; holds read-only authority. |
| Security and Compliance Officer | Sets data-access and masking policy, approves access to restricted fields, and reviews export requests. |
| Implementation Consultant | Imports legacy formulas, maps them to scripts, and runs parallel comparisons during migration. |
| Payroll Run Operator | Invokes payroll calculation containing script-governed elements and acts on execution errors; does not change scripts. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **Payroll calculation script** | A named, versioned, declarative business rule that computes, validates, or derives payroll values from declared inputs and produces declared outputs. |
| **Script scope** | The business key that determines where a script applies: jurisdiction, legal entity, pay group, pay element, and calculation stage. |
| **Calculation stage** | The payroll step at which a script is evaluated, for example input validation, eligibility, rate derivation, amount calculation, deduction cap, employer contribution, accrual, net adjustment, or audit check. |
| **Declared input** | A named, typed value supplied to a script at execution; it is read-only inside the script. |
| **Constant** | A named value fixed in a script version and changed only by a new version. |
| **Local variable** | A named, typed value assigned once inside a script version and used only within that version. |
| **Output** | A named, typed result a script returns, with a declared scale and currency rule. |
| **Business function** | A named, deterministic operation in an allowed function library, with a fixed meaning independent of implementation. |
| **Deterministic** | The property that the same version, inputs, evaluation date, and parameters always produce identical outputs. |
| **Side effect** | Any change outside a script's declared outputs, including writing payroll data, changing master data, sending messages, or altering subsequent script evaluations. |
| **Published version** | A version that has completed review and approval and is effective for its scope and date range; it is immutable. |
| **Superseded version** | A previously published version whose effective period has been followed by a newer published version for the same scope; retained for history and replay. |
| **Retired version** | A version that may no longer be executed for new requests but whose historical results remain valid. |
| **Content hash** | A deterministic digest of the canonical script content, language version, and declared contract; any change to content changes the hash. |
| **Execution** | One evaluation of one published script version for one employee and calculation context, producing outputs, warnings, or a business error. |
| **Simulation** | Execution of a script version against a test dataset or a payroll run context without committing payroll results. |
| **Test case** | A declared input set with expected outputs or an expected business error, classified as positive, boundary, or negative. |
| **Branch coverage** | The percentage of decision paths in a script version exercised by passing test cases. |
| **Boundary coverage** | The percentage of required boundary cases present and passing for the declared inputs and outputs. |
| **Regression comparison** | A comparison of outputs from a baseline version and a candidate version over the same test cases or run population. |
| **Dependency** | A declared relationship in which a script calls another script, uses a function, reads a pay element, or reads a lookup table. |
| **Impact analysis** | The assessment of affected scopes, pay groups, employees, downstream scripts, reports, and effective dates caused by a change. |
| **Masked data** | Test data in which direct identifiers and restricted fields are replaced or removed while preserving calculation-relevant shape. |
| **Freeze window** | A configured period before a payroll calculation during which publication is restricted to an emergency procedure. |
| **Language version** | A versioned set of expression semantics and allowed functions that gives script content a fixed meaning over time. |
| **Function library** | A named, versioned set of business functions allowed for a language version or country pack. |
| **Execution limit** | A configured business ceiling on steps, nested calls, output lines, or elapsed time for one execution. |
| **Execution handoff** | The transfer of a completed script result, with its version and hashes, to the payroll module for use in the payroll calculation. |

#### 1.6.1 Shared Conventions Locally Restated

The following conventions are used throughout this specification and are *(shared definitions,
locally restated)*.

**Money.** A money value is `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. Amounts
are exact decimal strings, never binary floating point. Internal calculation precision is at least six
decimal places; final monetary results are rounded once to the declared output scale. *(Shared
definition, locally restated.)*

**Currency scale.** The default scale is the ISO 4217 minor-unit scale. The scales used in this
specification's examples are:

| Currency | Minor units | Example rounded value |
|---|---|---|
| AED | 2 | 1,234.57 |
| SAR | 2 | 1,234.57 |
| QAR | 2 | 1,234.57 |
| USD | 2 | 1,234.57 |
| GBP | 2 | 1,234.57 |
| EUR | 2 | 1,234.57 |
| BHD | 3 | 1,234.567 |
| KWD | 3 | 1,234.567 |
| OMR | 3 | 1,234.567 |
| JPY | 0 | 1,235 |

A script output may declare a different scale only where the pay element result requires it, and the
reason is recorded on the version.

**Rounding.** Default mode is half-up (ties away from zero). A script version may declare half-even,
down, or up for a specific output; the declared mode is part of the version and of the content hash.
Rounding occurs only at a declared rounding point: an explicit rounding function, or the final output
conversion. Intermediate values are not silently rounded. *(Shared definition, locally restated.)*

**Dates.** A calendar date is ISO 8601 `YYYY-MM-DD`; a timestamp is ISO 8601 with an offset. Period
start and end dates are inclusive. `DAYS_BETWEEN(start, end)` returns `end − start` in calendar days
and may be negative. `DAYS_INCLUSIVE(start, end)` returns `end − start + 1`. Date arithmetic uses the
proleptic Gregorian calendar and never the system clock. *(Shared definition, locally restated.)*

**Evaluation date.** Every execution carries an explicit `evaluation_date`. Effective-date resolution,
date functions, and rate selection use that date. The module never reads the current date, time, or
time zone to decide a calculation. Timestamps recorded on evidence are for audit only.

**Rates.** A rate is quoted as **1 unit of `from_currency` = rate units of `to_currency`**, with rate
type and effective date. Rate precision is at least 12 significant digits; an inverse rate is rounded
to 12 decimal places before use. Conversion is an explicit function with an explicit rate and date;
there is no implicit conversion. *(Shared definition, locally restated.)*

**Sign convention.** Amounts are signed decimals. A negative output is permitted only when the output
declaration allows it and the business meaning is a recovery, reversal, or correction. A cap or floor
may make a negative value zero only where the script states so.

**Status vocabulary.** Script versions use `Draft`, `InReview`, `Approved`, `Published`, `Superseded`,
`Retired`, and `Rejected`. Scripts use `Draft`, `Active`, `Suspended`, and `Retired`. Executions use
`Succeeded`, `Failed`, `Rejected`, and `Voided`. Change requests use `Raised`, `ImpactAssessed`,
`Approved`, `Rejected`, `Implemented`, `Withdrawn`, and `Closed`. *(Shared definition, locally
restated.)*

**Identifiers.** Every owned object has an immutable internal identifier. Human-readable codes are
unique within their stated scope and are never reused. External references are data, not identity.
*(Shared definition, locally restated.)*

---

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


The module owns the script estate: catalog entries, scopes, versions, declared contract elements,
the function and language vocabulary, test evidence, approvals, execution evidence, dependencies, and
change requests. It does not own pay elements, payroll runs, employee data, or exchange rates; those
are external views in §2.2.

Entity identifiers are logical. Implementations may store the same business content differently as
long as the fields, invariants, history, and evidence are preserved. Entities without a lifecycle
field are immutable children or effective-dated records; their state rules are in §2.4.7.

#### 2.1.1 PayrollScript

```json
{
  "name": "PayrollScript",
  "kind": "aggregate_root",
  "description": "The catalog entry for one governed payroll calculation rule, independent of its versions.",
  "identity": ["script_id"],
  "fields": [
    {"name": "script_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(40)", "required": true, "immutable": true,
     "description": "Business code unique within the legal entity or, where the scope is cross-entity, within the jurisdiction."},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "purpose", "type": "string(1000)", "required": true,
     "description": "The business rule the script implements, in business language."},
    {"name": "scope_id", "type": "ref(ScriptScope)", "required": true},
    {"name": "owner_id", "type": "uuid", "required": true,
     "description": "Payroll Configuration Specialist accountable for the script."},
    {"name": "compliance_class", "type": "enum(STANDARD|COMPLIANCE_SENSITIVE|STATUTORY)",
     "required": true, "description": "Drives the review route and dual-control threshold."},
    {"name": "tags", "type": "array(string(40))", "required": true,
     "description": "Business labels such as country, pay element family, remediation reference."},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Retired)", "required": true},
    {"name": "current_published_version_id", "type": "ref(ScriptVersion)", "required": false},
    {"name": "review_due_date", "type": "date", "required": false,
     "description": "Date by which the owner must reconfirm the script; drives the expiring-script report."},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "status = Active implies current_published_version_id is a Published version of this script",
    "status = Retired implies no published version has an open-ended effective period",
    "code is unique within its scope owner and is never reused",
    "a script has exactly one scope"
  ],
  "lifecycle": "PSC-SM-002"
}
```

#### 2.1.2 ScriptScope

```json
{
  "name": "ScriptScope",
  "kind": "entity",
  "description": "The business key that determines where the script applies and which published version wins.",
  "identity": ["scope_id"],
  "fields": [
    {"name": "scope_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true,
     "description": "ISO 3166-1 alpha-2 country of the applicable payroll rule set."},
    {"name": "legal_entity_id", "type": "uuid", "required": false,
     "description": "Null means every legal entity in the jurisdiction that uses the same pay-element catalog."},
    {"name": "pay_group_id", "type": "uuid", "required": false,
     "description": "Null means every pay group in the legal entity."},
    {"name": "target_type", "type": "enum(PAY_ELEMENT|VALIDATION|DERIVED_RATE|ACCRUAL|AUDIT_CHECK)",
     "required": true},
    {"name": "target_code", "type": "string(40)", "required": true,
     "description": "Pay element code, validation code, or derived-rate code that the script targets."},
    {"name": "calculation_stage", "type": "enum(INPUT_VALIDATION|ELIGIBILITY|RATE_DERIVATION|AMOUNT_CALCULATION|DEDUCTION_CAP|EMPLOYER_CONTRIBUTION|ACCRUAL|NET_ADJUSTMENT|AUDIT_CHECK)",
     "required": true},
    {"name": "scope_key", "type": "string(200)", "required": true, "immutable": true,
     "description": "Canonical concatenation of jurisdiction, legal entity, pay group, target, and stage; the uniqueness key for publication."},
    {"name": "description", "type": "string(400)", "required": false}
  ],
  "invariants": [
    "scope_key is unique and immutable",
    "target_type = PAY_ELEMENT implies calculation_stage <> INPUT_VALIDATION",
    "a scope is never deleted while any version references it"
  ],
  "lifecycle": "None; scopes are immutable and are retired with their script."
}
```

#### 2.1.3 ScriptVersion

```json
{
  "name": "ScriptVersion",
  "kind": "aggregate_root",
  "description": "One immutable-on-publication definition of a script's content, contract, and effective period.",
  "identity": ["version_id"],
  "fields": [
    {"name": "version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "script_id", "type": "ref(PayrollScript)", "required": true, "immutable": true},
    {"name": "version_number", "type": "int", "required": true, "immutable": true,
     "description": "Starts at 1 and increases by one; never reused."},
    {"name": "language_version_id", "type": "ref(LanguageVersion)", "required": true,
     "description": "Language semantics in force for this content."},
    {"name": "content_text", "type": "string(20000)", "required": true,
     "description": "Business-readable declarative rule body."},
    {"name": "content_hash", "type": "string(64)", "required": true,
     "description": "Deterministic digest of canonical content, language version, and declared contract."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false,
     "description": "Null means open-ended until superseded."},
    {"name": "status", "type": "enum(Draft|InReview|Approved|Published|Superseded|Retired|Rejected)",
     "required": true},
    {"name": "change_reason", "type": "string(400)", "required": true},
    {"name": "change_request_id", "type": "ref(ScriptChangeRequest)", "required": false},
    {"name": "author_id", "type": "uuid", "required": true},
    {"name": "test_run_ids", "type": "array(uuid)", "required": true},
    {"name": "latest_test_run_id", "type": "ref(ScriptTestRun)", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "published_at", "type": "datetime", "required": false},
    {"name": "superseded_by_version_id", "type": "ref(ScriptVersion)", "required": false},
    {"name": "cloned_from_version_id", "type": "ref(ScriptVersion)", "required": false},
    {"name": "migration_source_reference", "type": "string(200)", "required": false,
     "description": "Legacy formula or source reference for an imported script."},
    {"name": "migration_status", "type": "enum(NOT_APPLICABLE|MIGRATED|MANUAL_CONVERSION_REQUIRED|SOURCE_RETIRED)",
     "required": true}
  ],
  "invariants": [
    "version_number is unique per script",
    "effective_from <= effective_to when effective_to is present",
    "status = Published implies effective dates, approvals, a passing test run at or above threshold, and a content hash",
    "status in (Published, Superseded, Retired) implies content_text and declared contract are immutable",
    "effective periods of versions of one script do not overlap",
    "superseded_by_version_id is set exactly when a later version for the same scope starts after this version ends",
    "migration_status <> NOT_APPLICABLE implies migration_source_reference is present"
  ],
  "lifecycle": "PSC-SM-001"
}
```

#### 2.1.4 ScriptParameter

```json
{
  "name": "ScriptParameter",
  "kind": "entity",
  "description": "A declared input or constant of one script version, with its type, source, and constraints.",
  "identity": ["parameter_id"],
  "fields": [
    {"name": "parameter_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "name", "type": "string(60)", "required": true, "immutable": true,
     "description": "Business name used in the script body; unique within the version."},
    {"name": "direction", "type": "enum(INPUT|CONSTANT)", "required": true},
    {"name": "data_type", "type": "enum(NUMERIC|MONEY|DATE|BOOLEAN|TEXT|ENUM|RATE|LIST|KEY_VALUE)",
     "required": true},
    {"name": "source", "type": "enum(PAY_ELEMENT_INPUT|EMPLOYEE_FIELD|RUN_CONTEXT|RATE_LOOKUP|CONSTANT|TEST_DATA|SCRIPT_OUTPUT)",
     "required": true},
    {"name": "required", "type": "bool", "required": true},
    {"name": "currency_bearing", "type": "bool", "required": true},
    {"name": "currency_source", "type": "enum(FIXED|RUN_CURRENCY|INPUT_FIELD|OUTPUT_DECLARATION)",
     "required": false},
    {"name": "enum_values", "type": "array(string(60))", "required": false},
    {"name": "minimum_value", "type": "decimal(24,6)", "required": false},
    {"name": "maximum_value", "type": "decimal(24,6)", "required": false},
    {"name": "constant_value", "type": "string(200)", "required": false},
    {"name": "masked_in_test_data", "type": "bool", "required": true},
    {"name": "restricted", "type": "bool", "required": true,
     "description": "Restricted inputs require an explicit grant and are never populated from unmasked test data."},
    {"name": "description", "type": "string(300)", "required": true}
  ],
  "invariants": [
    "name is unique within a version",
    "direction = CONSTANT implies constant_value is present and source = CONSTANT",
    "direction = INPUT implies constant_value is absent",
    "data_type = MONEY implies currency_bearing = true and currency_source is present",
    "data_type = ENUM implies enum_values has at least one value",
    "minimum_value <= maximum_value when both are present",
    "restricted = true implies masked_in_test_data = true",
    "a parameter's type, direction, and name never change after the version is published"
  ]
}
```

#### 2.1.5 ScriptVariable

```json
{
  "name": "ScriptVariable",
  "kind": "entity",
  "description": "A declared local variable of one script version, assigned once and readable only inside that version.",
  "identity": ["variable_id"],
  "fields": [
    {"name": "variable_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "name", "type": "string(60)", "required": true, "immutable": true},
    {"name": "data_type", "type": "enum(NUMERIC|MONEY|DATE|BOOLEAN|TEXT|ENUM|RATE|LIST|KEY_VALUE)",
     "required": true},
    {"name": "initial_expression", "type": "string(1000)", "required": true,
     "description": "Deterministic expression evaluated when the variable is initialised."},
    {"name": "description", "type": "string(300)", "required": true}
  ],
  "invariants": [
    "name is unique within a version and does not shadow a parameter, function, or output name",
    "initial_expression references only declared parameters, constants, functions, or variables initialised earlier in the declared order",
    "a variable is assigned exactly once per execution",
    "variables are not visible to other scripts"
  ]
}
```

#### 2.1.6 ScriptFunction

```json
{
  "name": "ScriptFunction",
  "kind": "entity",
  "description": "A business function with fixed, deterministic semantics that script content may use.",
  "identity": ["function_id"],
  "fields": [
    {"name": "function_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "library_id", "type": "ref(FunctionLibrary)", "required": true},
    {"name": "name", "type": "string(40)", "required": true, "immutable": true},
    {"name": "signature", "type": "string(160)", "required": true,
     "description": "Function name and ordered argument types, for example TIER(amount, band_set) -> money."},
    {"name": "category", "type": "enum(ARITHMETIC|DATE|MONEY|RATE|LOOKUP|AGGREGATION|TIER|CAP_FLOOR|ELIGIBILITY|CONDITIONAL|ROUNDING|ERROR|TEXT)",
     "required": true},
    {"name": "return_type", "type": "enum(NUMERIC|MONEY|DATE|BOOLEAN|TEXT|ENUM|RATE|LIST|KEY_VALUE|VOID)",
     "required": true},
    {"name": "argument_types", "type": "array(string(20))", "required": true},
    {"name": "deterministic", "type": "bool", "required": true,
     "description": "Must be true; a non-deterministic function is never allowed in a library."},
    {"name": "business_meaning", "type": "string(500)", "required": true},
    {"name": "edge_behaviour", "type": "string(500)", "required": true,
     "description": "Declared behaviour for zero, negative, null, missing lookup, and rounding boundaries."},
    {"name": "deprecated", "type": "bool", "required": true},
    {"name": "deprecation_date", "type": "date", "required": false},
    {"name": "allowed_in_compliance_scripts", "type": "bool", "required": true}
  ],
  "invariants": [
    "deterministic = true for every function in an Active library",
    "name and argument signature are unique within a library",
    "deprecated = true implies deprecation_date is present",
    "a deprecated function may be used by existing published versions but not by a newly published version after the grace period"
  ]
}
```

#### 2.1.7 FunctionLibrary

```json
{
  "name": "FunctionLibrary",
  "kind": "aggregate_root",
  "description": "A named, versioned set of business functions allowed for a language version or country pack.",
  "identity": ["library_id"],
  "fields": [
    {"name": "library_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(40)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "language_version_id", "type": "ref(LanguageVersion)", "required": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": false,
     "description": "Null for a cross-jurisdiction library."},
    {"name": "function_ids", "type": "array(uuid)", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Deprecated|Retired)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "every function in function_ids has deterministic = true",
    "an Active library has at least one function",
    "effective periods of versions of one library code do not overlap",
    "a library is immutable after approval; changes create a new library version"
  ],
  "lifecycle": "PSC-SM-005"
}
```

#### 2.1.8 LanguageVersion

```json
{
  "name": "LanguageVersion",
  "kind": "aggregate_root",
  "description": "A versioned set of expression semantics that gives script content a stable meaning.",
  "identity": ["language_version_id"],
  "fields": [
    {"name": "language_version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_code", "type": "string(20)", "required": true, "immutable": true,
     "description": "Business version label, for example 2026.1."},
    {"name": "status", "type": "enum(Supported|Deprecated|Retired)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "deprecation_date", "type": "date", "required": false},
    {"name": "retirement_date", "type": "date", "required": false},
    {"name": "semantics_summary", "type": "string(1000)", "required": true,
     "description": "Evaluation order, type rules, null handling, and rounding changes introduced by this version."},
    {"name": "allowed_function_library_ids", "type": "array(uuid)", "required": true},
    {"name": "max_nesting_depth", "type": "int", "required": true},
    {"name": "compatible_with_prior", "type": "bool", "required": true}
  ],
  "invariants": [
    "version_code is unique",
    "status = Supported or Deprecated implies at least one allowed function library",
    "retirement_date is after deprecation_date when both are present",
    "a Retired language version cannot be selected for a newly created version"
  ],
  "lifecycle": "PSC-SM-005"
}
```

#### 2.1.9 ScriptTestCase

```json
{
  "name": "ScriptTestCase",
  "kind": "entity",
  "description": "A declared input set with expected outputs or an expected business error for one version.",
  "identity": ["test_case_id"],
  "fields": [
    {"name": "test_case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "case_code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "case_type", "type": "enum(POSITIVE|BOUNDARY|NEGATIVE|REGRESSION)", "required": true},
    {"name": "inputs", "type": "object", "required": true,
     "description": "Values for every required input, keyed by parameter name, with currency where applicable."},
    {"name": "expected_outputs", "type": "object", "required": false,
     "description": "Expected value and scale for every output the case asserts."},
    {"name": "expected_error_code", "type": "string(20)", "required": false},
    {"name": "expected_warnings", "type": "array(string(20))", "required": true},
    {"name": "dataset_id", "type": "ref(TestDataSet)", "required": false},
    {"name": "boundary_dimension", "type": "string(60)", "required": false,
     "description": "Input or output boundary exercised, for example CAP_EQUAL, ZERO, MAX_VALUE, LEAP_DAY."},
    {"name": "active", "type": "bool", "required": true},
    {"name": "last_result", "type": "enum(NOT_RUN|Passed|Failed)", "required": true}
  ],
  "invariants": [
    "case_code is unique within a version",
    "exactly one of expected_outputs or expected_error_code is present",
    "case_type = BOUNDARY implies boundary_dimension is present",
    "a case asserting a money output declares the expected currency and scale",
    "a NEGATIVE case asserts the business error code, not a generic failure"
  ]
}
```

#### 2.1.10 TestDataSet

```json
{
  "name": "TestDataSet",
  "kind": "aggregate_root",
  "description": "A named, controlled population of synthetic or masked employee and payroll values used for tests and simulation.",
  "identity": ["dataset_id"],
  "fields": [
    {"name": "dataset_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "classification", "type": "enum(SYNTHETIC|MASKED_PRODUCTION)", "required": true},
    {"name": "employee_count", "type": "int", "required": true},
    {"name": "fields", "type": "array(object{name, data_type, restricted, masked})", "required": true},
    {"name": "masking_evidence", "type": "string(400)", "required": false,
     "description": "How direct identifiers and restricted values were removed or replaced."},
    {"name": "source_period", "type": "string(20)", "required": false,
     "description": "Pay period from which masked production values were taken."},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Expired|Withdrawn)", "required": true}
  ],
  "invariants": [
    "classification = MASKED_PRODUCTION implies masking_evidence and approved_by are present",
    "a dataset containing restricted fields cannot be Approved without Security and Compliance Officer approval",
    "employee_count > 0",
    "an Expired dataset cannot be used for a new test run"
  ],
  "lifecycle": "PSC-SM-004"
}
```

#### 2.1.11 ScriptTestRun

```json
{
  "name": "ScriptTestRun",
  "kind": "aggregate_root",
  "description": "The immutable evidence of one execution of a version's test suite against a dataset.",
  "identity": ["test_run_id"],
  "fields": [
    {"name": "test_run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "dataset_id", "type": "ref(TestDataSet)", "required": true},
    {"name": "test_case_ids", "type": "array(uuid)", "required": true},
    {"name": "started_at", "type": "datetime", "required": true},
    {"name": "completed_at", "type": "datetime", "required": true},
    {"name": "total_cases", "type": "int", "required": true},
    {"name": "passed_cases", "type": "int", "required": true},
    {"name": "failed_cases", "type": "int", "required": true},
    {"name": "branch_total", "type": "int", "required": true},
    {"name": "branch_covered", "type": "int", "required": true},
    {"name": "branch_coverage_percent", "type": "decimal(5,2)", "required": true},
    {"name": "boundary_required", "type": "int", "required": true},
    {"name": "boundary_present", "type": "int", "required": true},
    {"name": "boundary_coverage_percent", "type": "decimal(5,2)", "required": true},
    {"name": "baseline_test_run_id", "type": "ref(ScriptTestRun)", "required": false},
    {"name": "regression_delta_amount", "type": "money", "required": false},
    {"name": "regression_delta_percent", "type": "decimal(9,4)", "required": false},
    {"name": "tolerance_breached", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Passed|Failed|Aborted)", "required": true},
    {"name": "failure_summary", "type": "string(1000)", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "total_cases = passed_cases + failed_cases",
    "branch_covered <= branch_total",
    "boundary_present <= boundary_required",
    "branch_total = 0 implies branch_coverage_percent = 100.00 and the version has no decision branches",
    "branch_total > 0 implies branch_coverage_percent = ROUND_HALF_UP(branch_covered * 100 / branch_total, 2)",
    "status = Passed implies failed_cases = 0 and tolerance_breached = false",
    "a completed test run is immutable"
  ]
}
```

#### 2.1.12 ScriptApproval

```json
{
  "name": "ScriptApproval",
  "kind": "entity",
  "description": "One immutable decision in the review, statutory review, approval, or publication route of a version.",
  "identity": ["approval_id"],
  "fields": [
    {"name": "approval_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "step_number", "type": "int", "required": true, "immutable": true},
    {"name": "step_type", "type": "enum(REVIEW|STATUTORY_REVIEW|APPROVAL|DUAL_CONTROL|PUBLICATION)",
     "required": true},
    {"name": "required_role", "type": "enum(REVIEWER|STATUTORY_REVIEWER|APPROVER|SECOND_APPROVER|PUBLISHER)",
     "required": true},
    {"name": "actor_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "decision", "type": "enum(Approved|Rejected|Abstained)", "required": true, "immutable": true},
    {"name": "decided_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "reason", "type": "string(600)", "required": false},
    {"name": "policy_reference", "type": "string(60)", "required": true},
    {"name": "delegated_from", "type": "uuid", "required": false}
  ],
  "invariants": [
    "actor_id is unique within a version's approval route where the steps require independence",
    "decision = Rejected implies reason is present",
    "an approval decision is never edited or deleted",
    "the actor cannot be the version author or the actor who satisfied another independent step"
  ]
}
```

#### 2.1.13 ScriptExecution

```json
{
  "name": "ScriptExecution",
  "kind": "aggregate_root",
  "description": "The immutable record of one evaluation of a published version for one employee and calculation context.",
  "identity": ["execution_id"],
  "fields": [
    {"name": "execution_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "idempotency_key", "type": "string(120)", "required": true, "immutable": true},
    {"name": "run_id", "type": "uuid", "required": false,
     "description": "Payroll run reference; null for a test or ad hoc simulation."},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "content_hash", "type": "string(64)", "required": true, "immutable": true},
    {"name": "scope_key", "type": "string(200)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "evaluation_date", "type": "date", "required": true, "immutable": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "input_hash", "type": "string(64)", "required": true,
     "description": "Digest of the canonical input snapshot."},
    {"name": "input_snapshot", "type": "object", "required": true,
     "description": "The declared inputs as received, retained as calculation evidence."},
    {"name": "outputs", "type": "array(object{name, data_type, value, currency, scale})",
     "required": true},
    {"name": "warnings", "type": "array(object{code, message, field})", "required": true},
    {"name": "error_code", "type": "string(20)", "required": false},
    {"name": "error_detail", "type": "string(600)", "required": false},
    {"name": "status", "type": "enum(Succeeded|Failed|Rejected|Voided)", "required": true},
    {"name": "step_count", "type": "int", "required": true},
    {"name": "started_at", "type": "datetime", "required": true},
    {"name": "completed_at", "type": "datetime", "required": true},
    {"name": "replay_of_execution_id", "type": "ref(ScriptExecution)", "required": false}
  ],
  "invariants": [
    "idempotency_key is unique",
    "status = Succeeded implies error_code is absent and every declared required output is present",
    "status in (Failed, Rejected) implies error_code is present",
    "version_id was the applicable Published version on evaluation_date",
    "outputs contain no name that is not declared by the version",
    "a Voided execution retains its outputs and input snapshot and is never deleted",
    "replay_of_execution_id is set only when the record is a replay reference, never a second calculation"
  ],
  "lifecycle": "PSC-SM-003"
}
```

#### 2.1.14 ScriptDependency

```json
{
  "name": "ScriptDependency",
  "kind": "entity",
  "description": "A declared relationship from one script version to another script, function, pay element, or lookup table.",
  "identity": ["dependency_id"],
  "fields": [
    {"name": "dependency_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "from_version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "to_type", "type": "enum(SCRIPT|FUNCTION|PAY_ELEMENT|LOOKUP_TABLE)", "required": true},
    {"name": "to_reference", "type": "string(120)", "required": true,
     "description": "Script code, function name and signature, pay element code, or lookup table code."},
    {"name": "dependency_type", "type": "enum(CALLS|READS_INPUT|READS_OUTPUT|USES_FUNCTION|LOOKS_UP)",
     "required": true},
    {"name": "resolved_version_id", "type": "ref(ScriptVersion)", "required": false,
     "description": "For CALLS, the version resolved by effective date at validation or publication."},
    {"name": "active", "type": "bool", "required": true},
    {"name": "detected_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "from_version_id <> resolved_version_id for a direct self-call",
    "a dependency on a Retired script is inactive and blocks approval of a new version",
    "every CALLS dependency resolves to exactly one published version at the evaluation date"
  ]
}
```

#### 2.1.15 ScriptChangeRequest

```json
{
  "name": "ScriptChangeRequest",
  "kind": "aggregate_root",
  "description": "The business request and evidence trail for creating, changing, suspending, or retiring a script.",
  "identity": ["change_request_id"],
  "fields": [
    {"name": "change_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "script_id", "type": "ref(PayrollScript)", "required": true},
    {"name": "request_type", "type": "enum(CREATE|CHANGE|SUSPEND|RETIRE|MIGRATE)", "required": true},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "business_reason", "type": "string(1000)", "required": true},
    {"name": "change_class", "type": "enum(STANDARD|COMPLIANCE_SENSITIVE|HIGH_IMPACT)", "required": true},
    {"name": "target_effective_date", "type": "date", "required": false},
    {"name": "impact_summary", "type": "string(2000)", "required": false},
    {"name": "affected_pay_group_count", "type": "int", "required": false},
    {"name": "affected_employee_count", "type": "int", "required": false},
    {"name": "affected_script_count", "type": "int", "required": false},
    {"name": "affected_report_count", "type": "int", "required": false},
    {"name": "status", "type": "enum(Raised|ImpactAssessed|Approved|Rejected|Implemented|Withdrawn|Closed)",
     "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "implemented_version_id", "type": "ref(ScriptVersion)", "required": false}
  ],
  "invariants": [
    "request_number is unique and never reused",
    "status in (Approved, Implemented, Closed) implies impact_summary is present",
    "status = Implemented implies implemented_version_id is present",
    "change_class = HIGH_IMPACT implies affected_employee_count is recorded",
    "a rejected request remains readable and is never deleted"
  ],
  "lifecycle": "PSC-SM-006"
}
```

#### 2.1.16 ExecutionLimit

```json
{
  "name": "ExecutionLimit",
  "kind": "entity",
  "description": "A configured business ceiling that protects payroll deadlines from a runaway or oversized script.",
  "identity": ["limit_id"],
  "fields": [
    {"name": "limit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(80)", "required": true},
    {"name": "scope", "type": "enum(GLOBAL|JURISDICTION|LEGAL_ENTITY|PAY_GROUP|SCRIPT_CLASS)",
     "required": true},
    {"name": "scope_reference", "type": "string(80)", "required": false},
    {"name": "max_steps", "type": "int", "required": true},
    {"name": "max_nested_calls", "type": "int", "required": true},
    {"name": "max_output_lines", "type": "int", "required": true},
    {"name": "max_duration_seconds", "type": "int", "required": true},
    {"name": "max_input_values", "type": "int", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "max_steps > 0, max_nested_calls >= 0, max_output_lines > 0, max_duration_seconds > 0",
    "effective periods of limits for one scope reference do not overlap",
    "a pay group inherits its legal entity limit when no pay-group limit exists; a legal entity inherits the jurisdiction limit; the global limit is the floor",
    "changing a limit requires approval and is effective from a date"
  ]
}
```

### 2.2 External Entity Views

External entity views are minimal local definitions of data owned elsewhere. They state only the
fields this module relies on, the owner, freshness, and fallback.

#### 2.2.1 PayElementView

```json
{
  "name": "PayElementView",
  "owner": "Payroll module (PYR) — pay-element catalog",
  "purpose": "Validate that a script targets a real element, that its output type and scale match the element, and that declared inputs exist.",
  "fields": [
    {"name": "element_id", "type": "uuid", "required": true},
    {"name": "element_code", "type": "string(24)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "element_type", "type": "enum(EARNING|DEDUCTION|EMPLOYER_CONTRIBUTION|ACCRUAL|BALANCE)", "required": true},
    {"name": "result_type", "type": "enum(MONEY|NUMERIC|DATE|BOOLEAN|TEXT)", "required": true},
    {"name": "currency_bearing", "type": "bool", "required": true},
    {"name": "rounding_scale", "type": "int", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "allow_negative", "type": "bool", "required": true},
    {"name": "minimum_value", "type": "decimal(24,6)", "required": false},
    {"name": "maximum_value", "type": "decimal(24,6)", "required": false},
    {"name": "input_definitions", "type": "array(object{name, data_type, required, currency_bearing})", "required": true},
    {"name": "calculation_stages", "type": "array(string(30))", "required": true},
    {"name": "version", "type": "int", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Retired)", "required": true}
  ],
  "freshness": "Read when a script is created, when its scope changes, at validation, and immediately before publication; the read must be no older than the configured metadata freshness window.",
  "fallback": "If payroll metadata is unavailable, validation and publication are blocked. Existing published scripts continue to execute because their declared contract and content hash are stored locally."
}
```

#### 2.2.2 PayrollRunContextView

```json
{
  "name": "PayrollRunContextView",
  "owner": "Payroll module (PYR) — payroll run and calculation context",
  "purpose": "Supply the legal entity, pay group, period, evaluation date, currency, jurisdiction, and run reference for an execution request.",
  "fields": [
    {"name": "run_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "pay_group_id", "type": "uuid", "required": true},
    {"name": "pay_element_code", "type": "string(24)", "required": true},
    {"name": "calculation_stage", "type": "string(30)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "evaluation_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "run_status", "type": "enum(Draft|Calculated|Approved|Committed|Paid|Reversed|Closed)", "required": true}
  ],
  "freshness": "Supplied with each execution request and snapshotted on the execution record.",
  "fallback": "No execution is possible without a run context. Test and simulation executions use an explicit test context with the same fields."
}
```

#### 2.2.3 EmployeeInputView

```json
{
  "name": "EmployeeInputView",
  "owner": "Human Resources module (HRS) — employee master data",
  "purpose": "Validate that a declared employee field exists and build masked test datasets; never used as a hidden data source during production calculation.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "hire_date", "type": "date", "required": true},
    {"name": "termination_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|OnLeave|Suspended|Terminated)", "required": true},
    {"name": "job_id", "type": "uuid", "required": false},
    {"name": "grade_code", "type": "string(20)", "required": false},
    {"name": "department_id", "type": "uuid", "required": false},
    {"name": "pay_group_id", "type": "uuid", "required": true},
    {"name": "service_start_date", "type": "date", "required": false},
    {"name": "nationality_code", "type": "string(2)", "required": false},
    {"name": "restricted_indicators", "type": "array(string(40))", "required": false}
  ],
  "freshness": "Read only when a test dataset is prepared or when a declared employee field is validated; never read during production script evaluation.",
  "fallback": "Without HRS, test datasets are synthetic or manually imported and employee fields are validated against the dataset schema. Production execution is unaffected because employee values arrive as declared inputs from the run context."
}
```

#### 2.2.4 ExchangeRateView

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency module (MCR) — currency and rate management",
  "purpose": "Supply a rate for a test case or for validating a rate-typed constant; production rates arrive as declared inputs.",
  "fields": [
    {"name": "rate_id", "type": "uuid", "required": true},
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|BUDGET|CONTRACT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Retired)", "required": true}
  ],
  "freshness": "Read when a rate-typed test case is prepared; the rate used in an execution is part of the input snapshot.",
  "fallback": "Without MCR, a local manual rate table supplies test rates and only single-currency production execution is permitted. Scripts never call MCR during evaluation."
}
```

### 2.3 Entity Relationships

```text
PayrollScript 1 ─── 1 ScriptScope
PayrollScript 1 ─── * ScriptVersion
ScriptVersion 1 ─── * ScriptParameter
ScriptVersion 1 ─── * ScriptVariable
ScriptVersion 1 ─── * ScriptTestCase
ScriptVersion 1 ─── * ScriptDependency
ScriptVersion 1 ─── * ScriptApproval
ScriptVersion 1 ─── * ScriptTestRun
ScriptTestRun * ─── 1 TestDataSet
ScriptVersion 1 ─── * ScriptExecution
ScriptVersion * ─── 1 LanguageVersion
LanguageVersion 1 ─── * FunctionLibrary
FunctionLibrary 1 ─── * ScriptFunction
ScriptChangeRequest 1 ─── * ScriptVersion
ScriptScope 1 ─── * ExecutionLimit        (by scope reference, optional)
```

| Relationship | Cardinality | Business meaning |
|---|---|---|
| PayrollScript → ScriptScope | 1 : 1 | A script governs exactly one business scope. |
| PayrollScript → ScriptVersion | 1 : many | A script accumulates versions; one applies per date. |
| ScriptVersion → ScriptParameter | 1 : many | Every value the version reads or fixes is declared. |
| ScriptVersion → ScriptVariable | 1 : many | Every intermediate value is declared and local. |
| ScriptVersion → ScriptTestCase | 1 : many | Each version carries its own test evidence. |
| ScriptVersion → ScriptDependency | 1 : many | Dependencies are version-specific and re-analysed on change. |
| ScriptVersion → ScriptExecution | 1 : many | Every result names the exact version and hash used. |
| ScriptVersion → ScriptApproval | 1 : many | Each independent decision is retained against the version. |
| ScriptVersion → LanguageVersion | many : 1 | Content has meaning only under a language version. |
| FunctionLibrary → ScriptFunction | 1 : many | A version may use only functions in its allowed libraries. |
| ScriptChangeRequest → ScriptVersion | 1 : many | A change request may produce one or more candidate versions. |
| TestDataSet → ScriptTestRun | 1 : many | A run is reproducible from its dataset and case list. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 PSC-SM-001 — ScriptVersion lifecycle

| ID | State | Meaning |
|---|---|---|
| PSC-SM-001 | ScriptVersion lifecycle | From authoring to retirement; publication is the only point at which a version becomes executable. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create version | Script exists; author authorized | Draft | Version number allocated; content hash computed; author recorded |
| Draft | Submit for review | Validation passes; positive, negative, and required boundary cases exist; test run exists | InReview | Review request raised; content frozen for review |
| InReview | Reject | Reviewer finds a business or control defect | Rejected | Rejection reason and reviewer recorded |
| InReview | Withdraw | Author withdraws before a decision | Draft | Review request closed; content editable again |
| Rejected | Revise | Author corrects content | Draft | New content hash; prior review evidence retained |
| InReview | Approve | Independent reviewer approval; test gate passes; statutory review where required | Approved | Approval step recorded |
| Approved | Reopen for change | Approval is revoked or a defect is found before publication | Draft | Approval evidence retained but marked void; new test run and approval required |
| Approved | Publish | Effective dates valid; impact analysis complete; freeze window respected; publisher authorized | Published | Prior version for the scope becomes Superseded; publication event emitted |
| Published | Supersede | A later version for the same scope is published | Superseded | Effective-to closed at the day before the successor starts; supersession event emitted |
| Superseded | Retire | No future execution; retention satisfied | Retired | Retirement event emitted; version retained read-only |
| Published | Retire | Script withdrawn without successor; no open effective period | Retired | Retirement event emitted; script scope becomes unserved and is reported |

Terminal states: `Retired`. `Rejected` is not terminal; it returns to `Draft` on revision, and a
rejected version is never published. `InReview` may return to `Draft` on withdrawal, and `Approved` may
return to `Draft` if approval is revoked or a defect is found before publication; in both cases the
prior review or approval evidence is retained and marked void for the version. A published version is
never edited, deleted, or re-opened.
Rollback is performed by cloning an earlier version into a new Draft and publishing it under a new
version number; the superseded version remains unchanged.

#### 2.4.2 PSC-SM-002 — PayrollScript catalog lifecycle

| ID | State | Meaning |
|---|---|---|
| PSC-SM-002 | PayrollScript lifecycle | The catalog entry exists, is in use, is suspended, or is retired. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create script | Scope and owner defined | Draft | Catalog entry created |
| Draft | First publication | A version of the script is Published | Active | Current published version set |
| Active | Suspend | Compliance hold, suspected defect, or dependency failure | Suspended | Execution requests for the script are rejected; published version retained; suspension reason recorded |
| Suspended | Reinstate | Cause resolved; review evidence recorded | Active | Execution resumes from the next run |
| Active | Retire | No published version has an open effective period | Retired | Script removed from execution resolution; history retained |
| Suspended | Retire | Retirement approved while suspended | Retired | History retained; no execution |

Terminal state: `Retired`.

#### 2.4.3 PSC-SM-003 — ScriptExecution lifecycle

| ID | State | Meaning |
|---|---|---|
| PSC-SM-003 | ScriptExecution lifecycle | An execution is requested, completes, fails, is rejected, or is voided by a payroll reversal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Accept execution request | Version Published on evaluation date; input contract valid | Requested | Idempotency key reserved; input hash computed |
| Requested | Complete | Evaluation finishes within limits; all required outputs produced | Succeeded | Outputs, step count, hashes, and completion time stored |
| Requested | Fail | Script raises a business error or an evaluation error | Failed | Error code and step count stored; no outputs committed |
| Requested | Reject | Version unavailable, input invalid, currency mismatch, or limit exceeded before evaluation | Rejected | Rejection code stored; no outputs |
| Succeeded | Void | Payroll run is reversed | Voided | Outputs retained; void reference recorded; no deletion |

Terminal states: `Succeeded` (until voided), `Voided`, `Failed`, `Rejected`. A retry after a failure is
a new execution with a new idempotency key; the failed record is never reopened. A duplicate request
with the same idempotency key does not create a new execution and does not change state.

#### 2.4.4 PSC-SM-004 — TestDataSet lifecycle

| ID | State | Meaning |
|---|---|---|
| PSC-SM-004 | TestDataSet lifecycle | A dataset is prepared, approved for use, expires, or is withdrawn. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create dataset | Fields and classification declared | Draft | Dataset registered |
| Draft | Approve | Masking evidence complete; security approval where restricted fields exist | Approved | Approval evidence stored |
| Approved | Expire | Source period ages beyond the configured test-data life | Expired | Dataset unavailable for new runs; prior results retained |
| Draft | Withdraw | Dataset no longer needed | Withdrawn | Dataset unavailable; retained for audit |
| Approved | Withdraw | Security or data-protection instruction | Withdrawn | Dataset unavailable; prior results retained |

Terminal states: `Expired`, `Withdrawn`.

#### 2.4.5 PSC-SM-005 — Language and function library lifecycle

| ID | State | Meaning |
|---|---|---|
| PSC-SM-005 | LanguageVersion and FunctionLibrary lifecycle | A vocabulary is introduced, supported, deprecated, and retired. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Introduce | Semantics and function list approved | Draft | Vocabulary registered |
| Draft | Activate | Independent approval; determinism evidence for every function | Active (library) or Supported (language) | Available for new versions |
| Active or Supported | Deprecate | Replacement exists; grace period configured | Deprecated | New versions may use it only until the grace period ends; existing versions continue |
| Deprecated | Retire | Grace period ended; no published version depends on it | Retired | Cannot be selected for new versions; existing executions remain reproducible |

#### 2.4.6 PSC-SM-006 — ScriptChangeRequest lifecycle

| ID | State | Meaning |
|---|---|---|
| PSC-SM-006 | ScriptChangeRequest lifecycle | A change is requested, assessed, decided, implemented, and closed. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Raise request | Script and business reason recorded | Raised | Request number allocated |
| Raised | Complete impact analysis | Dependency and impact analysis recorded | ImpactAssessed | Affected counts and risk class stored |
| ImpactAssessed | Approve | Approval matrix satisfied for the change class | Approved | Approval evidence stored |
| ImpactAssessed | Reject | Business or control grounds | Rejected | Rejection reason stored |
| Approved | Implement | A version reaches Published | Implemented | Implemented version linked |
| Implemented | Close | Post-implementation review complete | Closed | Closure evidence stored |
| Raised or ImpactAssessed | Withdraw | Requester withdraws | Withdrawn | Request retained read-only |

Terminal states: `Rejected`, `Withdrawn`, `Closed`.

#### 2.4.7 Simple entity state rules

The following entities do not need a separate state machine. Their state behaviour is fixed by the
version they belong to or by effective dating, and is stated here so that no entity is left without a
lifecycle rule.

| Entity | States or mutability | Permitted change |
|---|---|---|
| ScriptScope | Immutable after creation | A scope change requires a new script; the old script is retired. |
| ScriptParameter | Editable while the version is `Draft` or `Rejected`; frozen from `InReview` onward | A change after `InReview` requires a new version. |
| ScriptVariable | Editable while the version is `Draft` or `Rejected`; frozen from `InReview` onward | A change after `InReview` requires a new version. |
| ScriptFunction | `deprecated` flag inside an `Active`, `Deprecated`, or `Retired` library | Deprecation and retirement are effective-dated; existing versions keep the function. |
| ScriptTestCase | `active` flag; result `NOT_RUN`, `Passed`, or `Failed` | Editable only while the version is `Draft` or `Rejected`; after submission a new version or a return to `Draft` is required. |
| ScriptApproval | Immutable decision record | Never edited or deleted; a correction is a new approval record referencing the original. |
| ScriptDependency | `active` flag; resolved version | Recomputed on each validation; frozen when the version is published. |
| ExecutionLimit | Effective-dated record | Changed by a new effective-dated record with approval; the prior record remains. |

### 2.5 Key Invariants

| ID | Invariant | Checked |
|---|---|---|
| PSC-INV-001 | One published version per scope key at any evaluation date; effective periods of a script's versions do not overlap and leave no gap between consecutive publications. | Publication, execution resolution |
| PSC-INV-002 | A published version is immutable in content, declared contract, effective dates, language version, and content hash. | Continuously |
| PSC-INV-003 | Every value read by a script is a declared input, constant, variable initialised earlier, or function argument; there are no undeclared globals. | Validation, approval |
| PSC-INV-004 | A script changes nothing except its declared outputs; it cannot write payroll data, master data, or another script's state. | Validation, execution |
| PSC-INV-005 | Every execution records the version identifier, content hash, input hash, evaluation date, and step count. | Execution commit |
| PSC-INV-006 | The same version, inputs, evaluation date, and limit set always produce the same outputs and warnings. | Test, execution |
| PSC-INV-007 | No version is published without a passing latest test run, coverage at or above threshold, and all required approvals. | Publication |
| PSC-INV-008 | The author of a version never satisfies its review, statutory review, approval, or publication step. | Approval |
| PSC-INV-009 | A script dependency graph is acyclic and every call resolves to one published version at the evaluation date. | Validation, publication |
| PSC-INV-010 | Execution totals conserve declared outputs: no output is silently dropped, defaulted, or replaced by zero on failure. | Execution, reconciliation |
| PSC-INV-011 | A retired or suspended script never executes for a new request; historical executions remain readable and reproducible. | Execution resolution |
| PSC-INV-012 | Test and simulation data contains no unmasked restricted field, and no production employee identifier appears in a synthetic dataset. | Dataset approval, test run |
| PSC-INV-013 | Every approval, publication, execution, view of restricted content, and export is auditable with actor, time, object, and reason. | Continuously |
| PSC-INV-014 | Currency is never added, compared, or converted implicitly; every money output names its currency and scale. | Validation, execution |
| PSC-INV-015 | An execution limit breach aborts the execution with no partial outputs and a business error. | Execution |

---

## 3. Functional Requirements

Each requirement states one business decision. Priorities use MoSCoW. Acceptance criteria are
observable from business data, status, events, or errors; calculations include worked numbers.

### 3.1 Script Catalog and Scope

#### PSC-FR-001 — Create a script catalog entry

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall create a payroll calculation script in the catalog with a unique
  code, name, business purpose, scope, owner, compliance classification, and tags before any version
  can be authored.
- **Preconditions:** The actor holds the script-authoring capability; the code is not already used in
  the same scope owner.
- **Trigger:** An approved request to create or migrate a payroll calculation rule.
- **Outcome:** A `PayrollScript` exists in status `Draft` with a unique code and no published version.
- **Rules:** PSC-BR-001, PSC-BR-037
- **Acceptance criteria:**
  1. Given an unused code `OT_NIGHT_25` and a valid scope, when the script is created, then a Draft
     script exists with owner and compliance class recorded and no published version.
  2. Given an existing code in the same scope owner, when creation is attempted, then the module
     rejects it with PSC-E-001 and the existing script is unchanged.
  3. Given a missing owner or compliance class, when creation is attempted, then the module rejects
     it with PSC-E-002.

#### PSC-FR-002 — Define the script scope and calculation stage

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist, Payroll Manager
- **Statement:** The module shall bind each script to exactly one scope consisting of a jurisdiction,
  an optional legal entity, an optional pay group, a target type and code, and one calculation stage.
- **Preconditions:** The target pay element, validation code, derived rate, accrual, or audit check
  exists in the payroll metadata.
- **Trigger:** Script creation or an approved scope change.
- **Outcome:** A `ScriptScope` with an immutable canonical scope key.
- **Rules:** PSC-BR-001, PSC-BR-023
- **Interfaces:** EXT-PSC-PYR-02
- **Acceptance criteria:**
  1. Given jurisdiction `AE`, legal entity `LE-01`, pay group `PG-MONTHLY`, target pay element
     `OT_NIGHT` and stage `AMOUNT_CALCULATION`, when the scope is saved, then one immutable scope key
     is produced and a second scope with the same key cannot be created.
  2. Given a target pay element that is retired in the payroll metadata, when the scope is saved,
     then the module rejects it with PSC-E-004.
  3. Given a stage `INPUT_VALIDATION` with target type `PAY_ELEMENT`, when the scope is saved, then
     the module rejects it with PSC-E-005.

#### PSC-FR-003 — Enforce one published version per scope and date

- **Priority:** Must
- **Actors:** Payroll Manager, Internal Auditor
- **Statement:** The module shall ensure that, for any scope key and evaluation date, at most one
  version is `Published` and applicable, and that consecutive published versions leave no effective
  date uncovered.
- **Preconditions:** At least one version of the script has reached approval.
- **Trigger:** Publication of a version, resolution of an execution request, and the nightly
  effective-date integrity check.
- **Outcome:** A single applicable version per scope and date, or a blocking error.
- **Rules:** PSC-BR-002, PSC-BR-023, PSC-CALC-005
- **Acceptance criteria:**
  1. Given version 2 effective `2026-01-01` to `2026-06-30` and version 3 effective `2026-07-01`
     onward, when resolution is requested for `2026-06-30`, then version 2 is returned; for
     `2026-07-01`, version 3 is returned.
  2. Given version 3 effective `2026-07-01` while version 2 ends `2026-07-15`, when publication is
     attempted, then the module rejects it with PSC-E-010 and neither version changes status.
  3. Given a scope with no published version for `2026-08-01`, when an execution is requested, then
     the module rejects it with PSC-E-015 and returns no outputs.

#### PSC-FR-004 — Classify and assign a script

- **Priority:** Must
- **Actors:** Payroll Manager, Statutory and Compliance Reviewer
- **Statement:** The module shall classify every script as `STANDARD`, `COMPLIANCE_SENSITIVE`, or
  `STATUTORY`, assign an accountable owner, and set a review due date based on the class.
- **Preconditions:** The script exists and the actor holds the classification capability.
- **Trigger:** Script creation, annual recertification, or a change in the underlying rule's
  sensitivity.
- **Outcome:** The script carries a compliance class, an owner, and a review due date that drive the
  approval route and the expiring-script report.
- **Rules:** PSC-BR-019, PSC-BR-020
- **Acceptance criteria:**
  1. Given a script classified `COMPLIANCE_SENSITIVE`, when a version is submitted, then the route
     includes a statutory review step and the version cannot be approved without it.
  2. Given a `STANDARD` script, when submitted, then the route requires review and approval but not
     statutory review.
  3. Given a review due date in the past, when the monthly recertification report is produced, then
     the script appears as overdue and its owner is notified in business terms.

### 3.2 Script Anatomy and Declared Contract

#### PSC-FR-005 — Declare the input, constant and variable contract

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall require every value used by a script version to be declared as an
  input, a constant, or a local variable with a business name, data type, source, and required flag.
- **Preconditions:** The script is in `Draft`.
- **Trigger:** Authoring or editing script content.
- **Outcome:** A complete declared contract that validation and execution can enforce.
- **Rules:** PSC-BR-004, PSC-BR-005, PSC-BR-006
- **Interfaces:** EXT-PSC-PYR-02
- **Acceptance criteria:**
  1. Given inputs `gross_pay` (money, required, run currency), `service_days` (numeric, required) and
     constant `night_rate` (rate, `1.25`), when the contract is saved, then all three are declared and
     the script body can reference only these names.
  2. Given a script body that references `overtime_hours` without a declaration, when validation
     runs, then the module rejects the version with PSC-E-006 and names the undeclared reference.
  3. Given an input declared as money without a currency source, when the contract is saved, then the
     module rejects it with PSC-E-007.

#### PSC-FR-006 — Declare outputs, result types and rounding

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall require every script version to declare each output with a name,
  data type, currency rule, scale, rounding mode, sign allowance, and whether the output is required
  or optional.
- **Preconditions:** The target pay element or validation result type is known.
- **Trigger:** Authoring, scope change, or pay-element metadata change.
- **Outcome:** Output declarations that match the target and are enforced at execution.
- **Rules:** PSC-BR-007, PSC-BR-008, PSC-BR-015, PSC-CALC-001
- **Interfaces:** EXT-PSC-PYR-02
- **Acceptance criteria:**
  1. Given target pay element `OT_NIGHT` with money result, scale 2, half-up, when output
     `night_amount` is declared as money with scale 2 and half-up, then the declaration is accepted.
  2. Given a computed amount `1234.5650` USD and a declared scale 2 half-up, when the execution
     completes, then the output is `1234.57`.
  3. Given an output declared as money scale 2 but the target element requires scale 3, when the
     version is validated, then the module rejects it with PSC-E-008.
  4. Given a negative result and an output that does not allow negative values, when the execution
     completes, then the module fails with PSC-E-009 and returns no outputs.

#### PSC-FR-007 — Reject undeclared references, side effects and outcomes

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist, Internal Auditor
- **Statement:** The module shall reject any version that writes outside its declared outputs,
  changes an input or constant, calls an external service, accesses a file or network, uses
  randomness, reads the clock, or returns an undeclared outcome.
- **Preconditions:** The version is in `Draft` or `InReview`.
- **Trigger:** Validation, review, and publication.
- **Outcome:** A version whose only observable effect is its declared outputs, warnings, and declared
  business error.
- **Rules:** PSC-BR-004, PSC-BR-005, PSC-BR-019
- **Acceptance criteria:**
  1. Given a body that assigns `gross_pay := gross_pay + 100`, when validation runs, then the module
     rejects it with PSC-E-011 because an input is read-only.
  2. Given a body that calls `SEND_EMAIL` or `CURRENT_TIME`, when validation runs, then the module
     rejects it with PSC-E-012 and identifies the prohibited capability.
  3. Given a body whose only effects are declared outputs and one declared warning, when validation
     runs, then no side-effect error is raised.

### 3.3 Business Expression Types and Functions

#### PSC-FR-008 — Type-safe scalar, money and date expressions

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall support numeric, money, rate, text, boolean, date, enumeration,
  list, and key-value values with explicit types, and shall reject implicit type conversion and
  cross-currency arithmetic.
- **Preconditions:** The declared contract is complete.
- **Trigger:** Validation and execution.
- **Outcome:** Typed expressions whose result type is known before execution.
- **Rules:** PSC-BR-008, PSC-BR-009, PSC-BR-010, PSC-CALC-001
- **Acceptance criteria:**
  1. Given money `2100.00` AED and a rate `1.25`, when the expression `amount * rate` is evaluated,
     then the result is money `2625.00` AED.
  2. Given money `100.00` AED and money `50.00` USD, when addition is attempted, then validation
     rejects it with PSC-E-014.
  3. Given text `"2100.00"` added to money `100.00` AED, when validation runs, then the module rejects
     it with PSC-E-013 rather than converting the text implicitly.
  4. Given money `100.00` AED and rate `0.2723` quoted as 1 AED = 0.2723 USD, when the declared
     conversion is evaluated, then the result is money `27.23` USD and the rate and date are recorded.
  5. Given a division by zero, when the expression is evaluated, then the execution fails with
     PSC-E-044 and no output is produced.

#### PSC-FR-009 — Boolean, conditional and eligibility expressions

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall support comparison, boolean logic, conditional selection, and
  eligibility tests, with left-to-right short-circuit evaluation and no side effect inside a
  condition.
- **Preconditions:** Operands are declared and type-compatible.
- **Trigger:** Validation and execution.
- **Outcome:** Conditional results that are reproducible and fully covered by tests.
- **Rules:** PSC-BR-012, PSC-BR-016
- **Acceptance criteria:**
  1. Given `IF service_days >= 365 THEN eligibility := ELIGIBLE ELSE eligibility := NOT_ELIGIBLE`,
     when `service_days = 365`, then the output is `ELIGIBLE`.
  2. Given `eligible AND NOT restricted`, when `eligible = false`, then the second operand is not
     evaluated and no error from the second operand is raised.
  3. Given a condition that calls a non-deterministic function, when validation runs, then the module
     rejects it with PSC-E-012.

#### PSC-FR-010 — Lookup, aggregation and tier/band expressions

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall support lookup from a declared table or key-value input,
  aggregation over a declared list, and progressive or flat tier/band calculation.
- **Preconditions:** The lookup table or list is declared with its key and value types.
- **Trigger:** Validation and execution.
- **Outcome:** A deterministic value from a declared source, or a business error for a missing key.
- **Rules:** PSC-BR-013, PSC-CALC-002
- **Acceptance criteria:**
  1. Given bands 0–1,000 at 0%, 1,000.01–3,000 at 5%, and above 3,000 at 8%, when the base is
     `2,500.00`, then the tier result is `75.00`.
  2. Given the same bands and a base of `4,000.00`, then the tier result is `180.00`.
  3. Given a lookup key that is absent from the declared table, when the expression is evaluated,
     then the execution fails with PSC-E-017 rather than returning zero.

#### PSC-FR-011 — Cap, floor and rounding functions

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall provide explicit cap, floor, and rounding functions that apply at
  the declared point in the expression and never silently at intermediate steps.
- **Preconditions:** Cap and floor values are declared constants, inputs, or expressions.
- **Trigger:** Validation and execution.
- **Outcome:** A bounded, rounded value with a recorded function call in the execution evidence.
- **Rules:** PSC-BR-014, PSC-BR-015, PSC-CALC-003
- **Acceptance criteria:**
  1. Given a computed `5,432.10` AED and a cap of `5,000.00`, when `CAP(amount, 5000.00)` is applied,
     then the result is `5,000.00`.
  2. Given a computed `980.00` AED and a floor of `1,200.00`, when `FLOOR(amount, 1200.00)` is
     applied, then the result is `1,200.00`.
  3. Given a cap of `1,000.00` and a floor of `1,200.00`, when the version is validated, then the
     module rejects it with PSC-E-018.
  4. Given a computed `1,234.5650` USD rounded with `ROUND(amount, 2)`, then the result is `1,234.57`.

#### PSC-FR-012 — Raise a business error or warning

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall allow a script to raise a declared business error that stops the
  calculation for that employee, or a declared warning that is recorded and returned without stopping
  the calculation.
- **Preconditions:** The error or warning code is declared in the version's outcome list.
- **Trigger:** Execution of a conditional or validation expression.
- **Outcome:** A `Failed` execution with the declared error, or a `Succeeded` execution with the
  warning recorded.
- **Rules:** PSC-BR-007, PSC-BR-029
- **Acceptance criteria:**
  1. Given `IF gross_pay < 0 THEN RAISE_ERROR('GROSS_NEGATIVE')`, when gross pay is `-1.00`, then the
     execution fails with the declared code `GROSS_NEGATIVE` and no output line is committed.
  2. Given a warning `NEGATIVE_ADJUSTMENT` raised for a valid negative correction, when the execution
     completes, then status is `Succeeded`, the warning is present, and the output is returned.
  3. Given an undeclared error code, when validation runs, then the module rejects the version with
     PSC-E-019.

### 3.4 Deterministic Execution

#### PSC-FR-013 — Deterministic evaluation and fixed evaluation order

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist, Internal Auditor
- **Statement:** The module shall evaluate a script version in a fixed, declared order: bind inputs,
  initialise variables in declaration order, evaluate outputs in declaration order, then apply
  output rounding, with no dependency on evaluation history or concurrent executions.
- **Preconditions:** The version is valid and published.
- **Trigger:** Execution request.
- **Outcome:** Identical outputs for identical version, inputs, and evaluation date.
- **Rules:** PSC-BR-006, PSC-BR-012, PSC-INV-006, PSC-ALG-002
- **Acceptance criteria:**
  1. Given the same version, input snapshot, and evaluation date executed twice, when both executions
     complete, then outputs, warnings, step count, and content hash are identical.
  2. Given the same inputs but a different execution order caused by list iteration, when the version
     is validated, then the module requires an explicit ordering key and rejects unordered
     aggregation with PSC-E-020.
  3. Given an execution replay with the same idempotency key, then the original result is returned
     and no second calculation occurs.

#### PSC-FR-014 — Prohibit external, random and clock-dependent behaviour

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist, Security and Compliance Officer
- **Statement:** The module shall prohibit scripts from making external calls, accessing files or
  networks, reading the system clock or time zone, generating random values, or depending on
  environment state outside the declared inputs.
- **Preconditions:** A version is being validated, reviewed, or published.
- **Trigger:** Validation and publication.
- **Outcome:** A script whose behaviour depends only on its version, inputs, and evaluation date.
- **Rules:** PSC-BR-004, PSC-BR-011, PSC-BR-032
- **Acceptance criteria:**
  1. Given a body that uses `TODAY()` to select a rate, when validation runs, then the module rejects
     it with PSC-E-012 and requires `evaluation_date` as a declared input.
  2. Given a body that reads a declared input named `evaluation_date`, when executed on any calendar
     day, then the result depends only on that value.
  3. Given a body that uses a random number or a network lookup, when validation runs, then the
     module rejects it with PSC-E-012.

#### PSC-FR-015 — Define null, zero and negative handling

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall apply declared rules for null, zero, and negative values and shall
  never treat a missing input as zero unless the input declaration explicitly supplies that default.
- **Preconditions:** The input or output contract declares required flags and defaults.
- **Trigger:** Validation and execution.
- **Outcome:** A business error for a missing required value, a defined zero result, or a permitted
  negative result with its declared sign meaning.
- **Rules:** PSC-BR-005, PSC-BR-007, PSC-BR-009
- **Acceptance criteria:**
  1. Given a required input `service_days` that is absent from the request, when execution is
     attempted, then the module rejects it with PSC-E-021 and returns no outputs.
  2. Given an optional input `bonus_amount` defaulted to `0.00` in the declaration, when it is absent,
     then the script evaluates with `0.00` and records the default in the input snapshot.
  3. Given an output that permits negative values and a computed `-250.00`, when the execution
     completes, then the output is `-250.00` with the declared recovery meaning; given an output that
     does not permit negatives, the execution fails with PSC-E-009.

#### PSC-FR-016 — Enforce execution limits and evaluation-date basis

- **Priority:** Must
- **Actors:** Payroll Manager, Payroll Operations Analyst
- **Statement:** The module shall enforce configured limits on steps, nested calls, input values,
  output lines, and elapsed duration for each execution, and shall use the supplied evaluation date
  as the only date basis for effective-date resolution and date functions.
- **Preconditions:** An `ExecutionLimit` applies to the scope.
- **Trigger:** Every execution.
- **Outcome:** A completed execution within limits, or a `Rejected` execution with the limit breach
  recorded and no partial outputs.
- **Rules:** PSC-BR-026, PSC-BR-032, PSC-CALC-005
- **Acceptance criteria:**
  1. Given a limit of 10,000 steps and a script that reaches 10,001 steps, when executed, then the
     execution is `Rejected` with PSC-E-022, step count 10,001, and no outputs.
  2. Given a run evaluated on `2026-07-01` but processed on `2026-07-05`, when the applicable version
     is resolved, then the version effective on `2026-07-01` is used.
  3. Given a scope with no explicit limit, when executed, then the inherited global limit applies and
     the applied limit is recorded on the execution.

### 3.5 Version Lifecycle and Effective Dating

#### PSC-FR-017 — Version a script

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall create each change to a script as a new version with a sequential
  version number, a change reason, the author, the selected language version, and an initial status
  of `Draft`, leaving every previously published version unchanged.
- **Preconditions:** The script exists; the actor holds the authoring capability.
- **Trigger:** A change request, an annual review, or a correction.
- **Outcome:** A new `ScriptVersion` in `Draft`; no prior version is modified; any two versions can be
  compared on their declared contract and content without executing either.
- **Rules:** PSC-BR-003, PSC-BR-037
- **Acceptance criteria:**
  1. Given published version 3, when a change is started, then version 4 is created in `Draft` and
     version 3 remains `Published` with the same content hash.
  2. Given a version number already used, when a new version is requested, then the module rejects it
     with PSC-E-023 and no number is consumed.
  3. Given a change reason shorter than 10 characters or absent, when the version is saved, then the
     module rejects it with PSC-E-024.
  4. Given versions 3 and 4, when they are compared, then the module lists changed inputs, outputs,
     constants, variables, effective dates, and language version without executing either version.

#### PSC-FR-018 — Submit a version for review

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist
- **Statement:** The module shall submit a `Draft` version for review only when validation passes,
  the declared contract is complete, and at least one positive, one negative, and the required
  boundary test cases exist.
- **Preconditions:** The version is `Draft` and validation has no blocking error.
- **Trigger:** The author submits the version.
- **Outcome:** Status `InReview`; a review task is raised for an independent reviewer; the content
  hash is frozen for the review.
- **Rules:** PSC-BR-016, PSC-BR-019
- **Acceptance criteria:**
  1. Given a valid Draft with 8 test cases including 2 negative and 4 boundary cases, when submitted,
     then status becomes `InReview` and the reviewer task is raised.
  2. Given a Draft with no negative test case, when submission is attempted, then the module rejects
     it with PSC-E-025 and the status remains `Draft`.
  3. Given a validation error that remains unresolved, when submission is attempted, then the module
     rejects it with PSC-E-006 and lists the failing reference.

#### PSC-FR-019 — Approve a version

- **Priority:** Must
- **Actors:** Payroll Manager, Statutory and Compliance Reviewer
- **Statement:** The module shall approve an `InReview` version only when an independent reviewer has
  approved the business intent and, for `COMPLIANCE_SENSITIVE` or `STATUTORY` scripts, an independent
  statutory reviewer has approved the compliance treatment.
- **Preconditions:** The version is `InReview`; the latest test run passes and meets coverage gates.
- **Trigger:** Reviewer and statutory reviewer decisions.
- **Outcome:** Status `Approved` with immutable approval evidence for each step.
- **Rules:** PSC-BR-017, PSC-BR-019, PSC-BR-020
- **Acceptance criteria:**
  1. Given a `STANDARD` version with reviewer approval and a passing test run, when approved, then
     status becomes `Approved` and the approval records actor, role, time, and policy.
  2. Given a `COMPLIANCE_SENSITIVE` version without statutory review, when approval is attempted,
     then the module blocks it with PSC-E-026.
  3. Given a reviewer who is the version author, when approval is attempted, then the module blocks
     it with PSC-E-027.

#### PSC-FR-020 — Publish a version with effective dates

- **Priority:** Must
- **Actors:** Payroll Manager
- **Statement:** The module shall publish an `Approved` version with an effective-from date and an
  optional effective-to date only when approvals are complete, impact analysis is complete, the
  dependency graph is valid, the freeze window permits it, and the new period is contiguous with the
  version it replaces.
- **Preconditions:** Version `Approved`; effective dates valid; publisher is not the author.
- **Trigger:** The publisher releases the version.
- **Outcome:** Status `Published`; the prior version for the scope becomes `Superseded`; a publication
  event is emitted; the content hash is fixed.
- **Rules:** PSC-BR-002, PSC-BR-022, PSC-BR-023, PSC-BR-033, PSC-BR-034, PSC-ALG-008
- **Acceptance criteria:**
  1. Given approved version 4 effective `2026-07-01` and version 3 ending `2026-06-30`, when published
     on `2026-06-19`, then version 4 is `Published`, version 3 is `Superseded`, and the event carries
     both identifiers.
  2. Given version 4 effective `2026-06-15` while version 3 ends `2026-06-30`, when publication is
     attempted, then the module rejects it with PSC-E-010 and neither version changes.
  3. Given publication inside the configured freeze window without the emergency route, when
     attempted, then the module rejects it with PSC-E-028.
  4. Given a publisher who is also the author, when publication is attempted, then the module rejects
     it with PSC-E-027.
  5. Given an incomplete impact analysis with a blocking flag, when publication is attempted, then the
     module rejects it with PSC-E-045 and no version changes status.

#### PSC-FR-021 — Supersede, retire and roll back versions

- **Priority:** Must
- **Actors:** Payroll Manager, Internal Auditor
- **Statement:** The module shall supersede a version when a successor is published, retire a version
  when it can no longer execute, and perform rollback by creating a new version from an earlier
  version's content rather than by changing history.
- **Preconditions:** The successor is published, or retirement is approved, or rollback is approved
  under the change procedure.
- **Trigger:** Publication, withdrawal, or an approved rollback.
- **Outcome:** `Superseded` or `Retired` status with retained content; a rollback produces a new
  version number and a new publication.
- **Rules:** PSC-BR-003, PSC-BR-024, PSC-BR-037
- **Acceptance criteria:**
  1. Given version 3 published and version 4 approved with effective date `2026-07-01`, when version 4
     is published, then version 3 is `Superseded` and its effective-to becomes `2026-06-30`.
  2. Given a rollback from version 4 to the content of version 2, when completed, then a new version 5
     exists with version 2's content, version 4 remains `Superseded` or `Retired`, and no prior record
     is edited.
  3. Given a retired version, when an execution requests it, then the module rejects the request with
     PSC-E-016 and the historical execution records remain readable.

### 3.6 Testing, Simulation and Coverage

#### PSC-FR-022 — Maintain test cases

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist, Payroll Operations Analyst
- **Statement:** The module shall maintain test cases per version with declared inputs, expected
  outputs or an expected business error, expected warnings, and a classification of positive,
  boundary, negative, or regression.
- **Preconditions:** The version is `Draft` or `Rejected`.
- **Trigger:** Authoring, defect correction, or a boundary discovered in review.
- **Outcome:** A test suite attached to the version; test cases are frozen from submission onward and
  the published version keeps its test evidence read-only.
- **Rules:** PSC-BR-016
- **Acceptance criteria:**
  1. Given a boundary case at the cap with input `5,000.00` and expected output `5,000.00`, when the
     case is saved, then it is classified `BOUNDARY` with dimension `CAP_EQUAL`.
  2. Given a case with neither expected outputs nor an expected error, when saved, then the module
     rejects it with PSC-E-029.
  3. Given an `InReview`, `Approved`, or `Published` version, when a test case is edited, then the module
     blocks the edit with PSC-E-030 and requires a return to `Draft` or a new version.

#### PSC-FR-023 — Execute the test suite and record results

- **Priority:** Must
- **Actors:** Payroll Operations Analyst, Payroll Configuration Specialist
- **Statement:** The module shall execute the full active test suite for a version against a declared
  dataset and record per-case results, pass and fail counts, coverage, regression comparison, and an
  evidence hash in an immutable test run.
- **Preconditions:** The version is valid; the dataset is approved or synthetic and unexpired.
- **Trigger:** Manual test execution or a mandatory gate before review and publication.
- **Outcome:** A `ScriptTestRun` with `Passed`, `Failed`, or `Aborted` status and reproducible evidence.
- **Rules:** PSC-BR-016, PSC-CALC-006, PSC-ALG-005
- **Acceptance criteria:**
  1. Given 18 active cases of which 18 pass and all required boundary cases are present, when the
     suite runs, then the test run is `Passed`, 18/18, and the evidence hash is recorded.
  2. Given 18 cases of which 17 pass, when the suite runs, then the run is `Failed`, the failing case
     and expected-versus-actual values are recorded, and approval is blocked.
  3. Given a dataset that expired, when the suite is started, then the module rejects it with
     PSC-E-031 and no test run is created.

#### PSC-FR-024 — Enforce coverage and boundary-case gates

- **Priority:** Must
- **Actors:** Payroll Manager, Statutory and Compliance Reviewer
- **Statement:** The module shall block approval and publication when branch coverage or boundary
  coverage is below the configured thresholds, or when a required boundary dimension has no passing
  case.
- **Preconditions:** A latest test run exists.
- **Trigger:** Approval and publication gates.
- **Outcome:** A blocking coverage error until the suite is completed and re-run; a coverage shortfall
  has no exception route.
- **Rules:** PSC-BR-017, PSC-CALC-006
- **Acceptance criteria:**
  1. Given 24 decision branches and 21 covered, when coverage is computed, then branch coverage is
     `87.50%`; with a `90.00%` threshold, approval is blocked with PSC-E-032.
  2. Given 21 of 24 branches covered and a configured threshold of `85.00%`, when coverage is
     computed, then the branch gate passes; the boundary gate still requires 12 of 12 cases.
  3. Given 10 of 12 required boundary cases present, then boundary coverage is `83.33%` and approval
     is blocked even when branch coverage is `100.00%`.

#### PSC-FR-025 — Compare regression results between versions

- **Priority:** Must
- **Actors:** Payroll Operations Analyst, Payroll Manager
- **Statement:** The module shall compare a candidate version with a nominated baseline version over
  the same test cases or run population and report absolute and percentage differences against the
  configured tolerances.
- **Preconditions:** A baseline version and candidate version exist; the same dataset and evaluation
  date are used.
- **Trigger:** Any change to a published script or a pay-element definition that affects a script.
- **Outcome:** A regression result with delta amount, delta percent, tolerance status, and the
  largest differing employee or case.
- **Rules:** PSC-BR-018, PSC-CALC-007
- **Acceptance criteria:**
  1. Given baseline gross `1,250,000.00` and candidate gross `1,252,375.50`, when regression runs,
     then the delta is `2,375.50`, or `0.1900%` at four decimal places; with tolerances of
     `1,000.00` or `0.1000%`, the comparison fails.
  2. Given a baseline of `0.00`, when regression runs, then the percentage is reported as not
     applicable and only the absolute tolerance is applied.
  3. Given a failing comparison, when the Payroll Manager records a tolerance exception with the reason
     and notifies the Internal Auditor, then the version may proceed and the exception is reported.

#### PSC-FR-026 — Simulate a version against masked data

- **Priority:** Must
- **Actors:** Payroll Operations Analyst, Payroll Manager
- **Statement:** The module shall simulate a version against a synthetic or masked dataset without
  committing payroll results, and shall show aggregate and per-employee differences against the
  baseline without exposing restricted values.
- **Preconditions:** The dataset is `Approved` or `SYNTHETIC`; the actor holds the simulation
  capability.
- **Trigger:** Pre-publication validation, impact assessment, or a defect investigation.
- **Outcome:** A simulation result marked as non-posting, with no payroll run, journal, payslip, or
  payment effect.
- **Rules:** PSC-BR-030, PSC-BR-035
- **Acceptance criteria:**
  1. Given a masked dataset of 250 employees and a candidate version, when simulation runs, then a
     result set is produced with 250 executions and no payroll run, journal, or payslip is created.
  2. Given a restricted field not granted to the actor, when simulation runs, then the field is
     absent or masked and the execution records the masking policy used.
  3. Given a simulation using a dataset containing an unmasked bank account, when started, then the
     module rejects it with PSC-E-033.

### 3.7 Approval, Segregation of Duties and Publication Control

#### PSC-FR-027 — Enforce segregation of duties

- **Priority:** Must
- **Actors:** Payroll Manager, Internal Auditor, Security and Compliance Officer
- **Statement:** The module shall prevent the author of a version from satisfying its review,
  statutory review, approval, dual-control, or publication step, and shall prevent one actor from
  satisfying two steps that policy declares independent.
- **Preconditions:** The version is in an approval route.
- **Trigger:** Any approval decision or publication attempt.
- **Outcome:** Each independent step is satisfied by a different authorized actor; violations are
  blocked and reported.
- **Rules:** PSC-BR-019, PSC-BR-021
- **Acceptance criteria:**
  1. Given author `A-101`, when `A-101` attempts to review, approve, or publish the version, then each
     attempt is blocked with PSC-E-027.
  2. Given reviewer `A-102` and approver `A-102` where policy requires independence, when the approval
     is attempted, then it is blocked with PSC-E-027 and the SoD exception is reported.
  3. Given author `A-101`, reviewer `A-102`, approver `A-103`, and publisher `A-104`, when all steps
     complete, then the version is eligible for publication.

#### PSC-FR-028 — Require statutory review for compliance-sensitive scripts

- **Priority:** Must
- **Actors:** Statutory and Compliance Reviewer, Payroll Manager
- **Statement:** The module shall require an independent statutory or compliance review before
  approval for every script classified `COMPLIANCE_SENSITIVE` or `STATUTORY`, and shall record the
  jurisdiction, rule reference, review date, and reviewer.
- **Preconditions:** The script's compliance class requires the review.
- **Trigger:** Approval route construction.
- **Outcome:** A completed statutory review step, or a blocked approval with the missing step named.
- **Rules:** PSC-BR-020
- **Acceptance criteria:**
  1. Given a `STATUTORY` script for jurisdiction `SA` with client rule reference `CLIENT-RULE-001`, when the
     route is built, then a statutory review step is present and names the reviewer role.
  2. Given no statutory reviewer is available, when approval is attempted, then it is blocked with
     PSC-E-026 and the version remains `InReview`.
  3. Given a statutory reviewer who is also the author, when the review is attempted, then it is
     blocked with PSC-E-027.

#### PSC-FR-029 — Apply dual control to high-impact changes

- **Priority:** Must
- **Actors:** Payroll Manager, Payroll Operations Analyst
- **Statement:** The module shall require two independent approvals for a change whose affected
  employee count, affected pay groups, downstream script count, or compliance class exceeds the
  configured high-impact thresholds.
- **Preconditions:** Impact analysis is complete and the change class is `HIGH_IMPACT`.
- **Trigger:** Approval of the candidate version.
- **Outcome:** Two independent approval records, or a blocked publication.
- **Rules:** PSC-BR-021
- **Acceptance criteria:**
  1. Given 3 pay groups and 360 affected employees, when impact is classified, then the change is
     `HIGH_IMPACT` because it exceeds the configured 250-employee threshold.
  2. Given a high-impact change with one approval, when publication is attempted, then it is blocked
     with PSC-E-034.
  3. Given two independent approvals from actors `A-201` and `A-202`, when both are recorded, then
     publication is permitted.

### 3.8 Dependency and Impact Analysis

#### PSC-FR-030 — Record dependencies and detect cycles

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist, Payroll Manager
- **Statement:** The module shall record every dependency of a version on another script, a business
  function, a pay element, or a lookup table, and shall reject any dependency graph that contains a
  cycle, a self-call, or a call to a retired script.
- **Preconditions:** The version's content and declared contract are complete.
- **Trigger:** Validation, review, and publication.
- **Outcome:** A directed acyclic dependency graph with resolved versions, or a blocking error listing
  the cycle path.
- **Rules:** PSC-BR-025, PSC-ALG-004
- **Acceptance criteria:**
  1. Given scripts A→B, B→D, C→D, and D→E, when validated, then the graph is acyclic and the order
     `E, D, B, C, A` is a valid evaluation order.
  2. Given the same graph plus E→A, when validated, then the module rejects it with PSC-E-035 and
     reports the cycle `A → B → D → E → A`.
  3. Given a call to a script whose latest version is `Retired`, when validated, then the module
     rejects it with PSC-E-016.

#### PSC-FR-031 — Analyse change impact

- **Priority:** Must
- **Actors:** Payroll Manager, Payroll Operations Analyst, Statutory and Compliance Reviewer
- **Statement:** The module shall produce an impact analysis for every change that identifies
  affected scopes, pay groups, employees, downstream scripts, reports, effective-date conflicts, and
  the resulting change class.
- **Preconditions:** The candidate version exists and dependencies are recorded.
- **Trigger:** Submission for review, publication, or an ad hoc impact inquiry.
- **Outcome:** An impact summary with counts, a risk classification, and the required approval route.
- **Rules:** PSC-BR-021, PSC-BR-022, PSC-ALG-007
- **Acceptance criteria:**
  1. Given a change affecting 3 pay groups of 120 employees each, 2 downstream scripts, and 4
     reports, when impact is analysed, then the summary records 360 employees and classifies the
     change `HIGH_IMPACT`.
  2. Given a change whose target effective date is before the configured publication lead time, when
     impact is analysed, then the summary flags an effective-date risk and requires the emergency
     route.
  3. Given a change with no affected employee because the script is unused, when analysed, then it is
     classified `STANDARD` and the unused-script condition is reported.

### 3.9 Execution Contract with Payroll

#### PSC-FR-032 — Execute a published version against an input snapshot

- **Priority:** Must
- **Actors:** Payroll Run Operator, Payroll Operations Analyst
- **Statement:** The module shall execute the applicable published version for one employee and
  calculation context using only the supplied input snapshot, and shall return declared outputs,
  warnings, or a declared business error without writing payroll data.
- **Preconditions:** A published version exists for the scope and evaluation date; the request
  satisfies the declared input contract.
- **Trigger:** A payroll calculation reaches a script-governed pay element, or an authorized
  simulation invokes the same contract.
- **Outcome:** A `Succeeded`, `Failed`, or `Rejected` `ScriptExecution` with outputs and evidence.
- **Rules:** PSC-BR-026, PSC-BR-028, PSC-BR-029, PSC-ALG-006
- **Interfaces:** EXT-PSC-PYR-01
- **Acceptance criteria:**
  1. Given gross pay `3,200.00` AED and the three-band tier rule, when the version executes, then the
     output `tier_amount` is `116.00` AED and the execution is `Succeeded`.
  2. Given a required input missing from the snapshot, when execution is attempted, then it is
     `Rejected` with PSC-E-021 and no outputs are returned.
  3. Given a script that raises a declared error, when execution completes, then it is `Failed` with
     the declared code and the payroll run retains the error for that employee.

#### PSC-FR-033 — Guarantee idempotent execution and replay

- **Priority:** Must
- **Actors:** Payroll Run Operator, Payroll Operations Analyst
- **Statement:** The module shall treat each execution request as idempotent by its supplied
  idempotency key: a duplicate returns the original execution result, and a replay after a payroll
  reversal returns the original result marked as a replay without recalculating.
- **Preconditions:** The original request completed or is in progress under the same key.
- **Trigger:** Retry after a communication failure, run restart, or reversal replay.
- **Outcome:** Exactly one business execution per key; no duplicate output lines.
- **Rules:** PSC-BR-027, PSC-BR-028, PSC-ALG-006
- **Interfaces:** EXT-PSC-PYR-01
- **Acceptance criteria:**
  1. Given a completed execution with key `RUN-2026-06|E-1001|OT_NIGHT|AMOUNT_CALCULATION`, when the
     same request is submitted again, then the original `execution_id` and outputs are returned with
     `replay = true` and the execution count remains 1.
  2. Given a duplicate key with a different input hash, when submitted, then the module rejects it
     with PSC-E-036 and does not overwrite the original.
  3. Given a payroll run reversal for a prior execution, when replay is requested, then the original
     outputs are returned and no new payroll effect is created by this module.

#### PSC-FR-034 — Record version, hash and inputs on every result

- **Priority:** Must
- **Actors:** Internal Auditor, Payroll Operations Analyst
- **Statement:** The module shall record on every execution the script version identifier, version
  number, content hash, input hash, evaluation date, scope key, applied execution limit, step count,
  and input snapshot, and shall make them available to payroll for retention on the result.
- **Preconditions:** An execution has been accepted.
- **Trigger:** Execution completion, failure, or rejection.
- **Outcome:** A complete, immutable execution record that can reproduce the calculation.
- **Rules:** PSC-BR-028, PSC-BR-035
- **Interfaces:** EXT-PSC-PYR-01
- **Acceptance criteria:**
  1. Given a successful execution, when the result is returned, then it carries `version_id`,
     `version_number`, `content_hash`, `input_hash`, `evaluation_date`, and `step_count`.
  2. Given a result whose version or hash does not match the published version resolved for the date,
     when payroll accepts the result, then it must reject the handoff and record a reconciliation
     break; this module reports the mismatch as PSC-E-037.
  3. Given a result retained for the configured retention period, when an auditor opens it, then the
     input snapshot and outputs are readable and the content hash matches the stored version.

#### PSC-FR-035 — Handle execution errors, warnings and partial failure

- **Priority:** Must
- **Actors:** Payroll Run Operator, Payroll Operations Analyst
- **Statement:** The module shall isolate an execution failure to the affected employee, return a
  declared error and warning model, never substitute zero for a failed calculation, and report
  run-level partial failure to payroll.
- **Preconditions:** A payroll run context with multiple employees is in progress.
- **Trigger:** One or more script executions fail or return warnings during a run.
- **Outcome:** Successful employees retain results; failed employees are listed with error codes; the
  run is marked with a script exception summary.
- **Rules:** PSC-BR-029
- **Interfaces:** EXT-PSC-PYR-01
- **Acceptance criteria:**
  1. Given 100 employees and 3 execution failures, when the run completes, then 97 results are
     `Succeeded`, 3 are `Failed`, and the run receives a script exception summary naming the 3
     employees and their error codes.
  2. Given a failed execution, when payroll reads the output set, then no output line exists for that
     employee and no zero amount is fabricated.
  3. Given a warning on a successful execution, when payroll reads the result, then the warning is
     returned with its code and the output is usable.

### 3.10 Migration and Compatibility

#### PSC-FR-036 — Import legacy formulas through a mapping

- **Priority:** Should
- **Actors:** Implementation Consultant, Payroll Configuration Specialist
- **Statement:** The module shall import legacy payroll formulas through a declared mapping that
  identifies the source formula, the target script scope, the input and output correspondence, and
  every unsupported construct, and shall mark each imported script as migrated or requiring manual
  conversion.
- **Preconditions:** A migration change request is approved; a mapping set is configured.
- **Trigger:** Migration project or legacy platform retirement.
- **Outcome:** Draft scripts with traceable source references; unsupported constructs are listed, not
  silently discarded.
- **Rules:** PSC-BR-004, PSC-BR-016
- **Acceptance criteria:**
  1. Given 12 legacy formulas and a mapping covering 10 fully, when import runs, then 10 Draft scripts
     are created with source references and 2 are reported as requiring manual conversion.
  2. Given a legacy formula containing an unsupported external lookup, when imported, then the script
     is created as Draft with a blocking migration finding and cannot be submitted until resolved.
  3. Given a re-run of the same import, when the source formula and mapping version are unchanged,
     then no duplicate script is created and the original references are returned.

#### PSC-FR-037 — Enforce language and function compatibility

- **Priority:** Must
- **Actors:** Payroll Configuration Specialist, Payroll Manager
- **Statement:** The module shall enforce that a version uses a supported language version and only
  functions in its allowed function libraries, and shall prevent publication of content that depends
  on a retired language version or a function beyond its deprecation grace period.
- **Preconditions:** A language version and function library are selected.
- **Trigger:** Validation, approval, and publication.
- **Outcome:** A version whose meaning remains reproducible for its retention period, or a blocking
  compatibility error.
- **Rules:** PSC-BR-025, PSC-BR-038
- **Acceptance criteria:**
  1. Given language version `2026.1` and its active library, when a version uses `TIER`, then
     validation passes.
  2. Given a function deprecated on `2026-01-01` with a 180-day grace period, when a new version
     published on `2026-08-01` uses it, then publication is blocked with PSC-E-038.
  3. Given a version created under a retired language version, when publication is attempted, then it
     is blocked with PSC-E-039.

#### PSC-FR-038 — Run parallel comparison and retire deprecated content

- **Priority:** Should
- **Actors:** Implementation Consultant, Payroll Manager
- **Statement:** The module shall support a parallel run that compares legacy and scripted results for
  the same population and period, and shall require a recorded retirement decision before a legacy
  formula is decommissioned.
- **Preconditions:** Candidate scripts are published for simulation; a baseline source is available.
- **Trigger:** Migration cutover or language-version upgrade.
- **Outcome:** A parallel comparison report with matched, unmatched, and tolerance-breached counts;
  a retirement decision linked to the change request.
- **Rules:** PSC-BR-018, PSC-CALC-007
- **Acceptance criteria:**
  1. Given 500 employees in a parallel run, when 498 match within tolerance and 2 differ, then the
     report shows 498 matched, 2 unmatched, and lists the 2 employees with both amounts.
  2. Given 2 unmatched employees and no approved resolution, when retirement of the legacy formula is
     requested, then the module blocks closure with PSC-E-040.
  3. Given all differences resolved and a recorded retirement decision, when the change request is
     closed, then the legacy source reference is marked retired and remains readable.

### 3.11 Security, Data Protection and Reporting

#### PSC-FR-039 — Mask test data and restrict declared inputs

- **Priority:** Must
- **Actors:** Security and Compliance Officer, Payroll Operations Analyst
- **Statement:** The module shall allow simulation and testing only with synthetic or approved masked
  data, shall expose restricted fields only through an explicit grant on a declared input, and shall
  never place an unmasked restricted value in a test output, export, or report.
- **Preconditions:** The dataset or input declaration identifies restricted fields.
- **Trigger:** Dataset approval, simulation, test execution, and export.
- **Outcome:** Masked or absent restricted values, with the masking policy recorded on the evidence.
- **Rules:** PSC-BR-030
- **Acceptance criteria:**
  1. Given a masked dataset of 250 employees, when a simulation output is produced, then no full bank
     account, national identifier, or home address appears in the output or report.
  2. Given an actor without the restricted-field grant, when the actor runs a simulation, then the
     restricted input is unavailable and the execution is rejected with PSC-E-041.
  3. Given an export request containing a restricted field, when the actor lacks export authority,
     then the export is blocked and the attempt is audited.

#### PSC-FR-040 — Audit script access, changes and executions

- **Priority:** Must
- **Actors:** Internal Auditor, Security and Compliance Officer
- **Statement:** The module shall audit every view of restricted script content, every create, edit,
  submit, approve, publish, supersede, retire, export, and execution, recording actor, role, time,
  object, action, before-and-after summary, and reason where required.
- **Preconditions:** The action concerns a script, version, test, approval, dataset, or execution.
- **Trigger:** The action occurs.
- **Outcome:** An immutable audit trail queryable by object, actor, action, and date.
- **Rules:** PSC-BR-031
- **Acceptance criteria:**
  1. Given an author edits a Draft version, when saved, then an audit record shows the actor, time,
     version, and a summary of the changed declarations.
  2. Given an auditor views a restricted script, when the view occurs, then a read-access audit record
     is created.
  3. Given an execution completes, when the audit report is produced, then the execution identifier,
     version, employee reference, and result status are present.
  4. Given an attempt to edit or delete an audit record, when the action is attempted, then the module
     rejects it with PSC-E-030 and records the attempt.

#### PSC-FR-041 — Monitor script health and report the inventory

- **Priority:** Should
- **Actors:** Payroll Manager, Internal Auditor, Payroll Operations Analyst
- **Statement:** The module shall provide the script inventory, active versions, upcoming effective
  dates, execution failures and warnings, limit breaches, unused scripts, expiring reviews, and
  migration status for operational and audit use.
- **Preconditions:** Scripts, versions, executions, and change requests exist.
- **Trigger:** Scheduled reporting, period-end review, and ad hoc inquiry.
- **Outcome:** Reports and inquiries with the grains and reconciliation purposes defined in §8.
- **Rules:** PSC-BR-031, PSC-BR-035
- **Acceptance criteria:**
  1. Given 40 scripts of which 6 have no execution in 180 days, when the unused-script report runs,
     then it lists the 6 with owner and last execution date.
  2. Given 3 failed executions in a run, when the execution-error report runs for that run, then it
     lists 3 rows with error codes and affected employees.
  3. Given 5 versions effective in the next 60 days, when the effective-date calendar runs, then it
     lists 5 rows with scope, version, effective date, and approval status.
  4. Given an execution report requested by an actor without the restricted-data grant, when the
     report runs, then employee references are masked; if unmasked output is requested, the report is
     blocked with PSC-E-041 and the attempt is audited.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are normative statements with a scope, an enforcement point, and the error raised when
violated. Rules marked *(policy)* are configurable; the default is stated in §10.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PSC-BR-001 | A script has exactly one scope, and the scope key is unique across the script estate. | Catalog, scope | Creation, scope change | PSC-E-001, PSC-E-005 |
| PSC-BR-002 | For any scope key and evaluation date, at most one version is Published and applicable; consecutive published versions are contiguous. | Versions, execution | Publication, resolution | PSC-E-010, PSC-E-015 |
| PSC-BR-003 | A Published version is immutable in content, declared contract, language version, effective dates, and content hash; changes create a new version. | Versions | Perpetual | PSC-E-030 |
| PSC-BR-004 | A script is declarative and side-effect free: it may not write data, call an external service, access a file or network, use randomness, read the clock, or alter another script's state. | Script content | Validation, publication | PSC-E-011, PSC-E-012 |
| PSC-BR-005 | Every value read by a script is a declared input, constant, variable initialised earlier, or explicit function argument; there are no implicit globals. | Script content | Validation | PSC-E-006 |
| PSC-BR-006 | Inputs and constants are read-only during execution; a local variable is assigned exactly once. | Script content | Validation, execution | PSC-E-011 |
| PSC-BR-007 | Every output is declared with a name, data type, currency rule, scale, rounding mode, sign allowance, and required flag. | Script contract | Validation | PSC-E-008, PSC-E-009 |
| PSC-BR-008 | Money values are added, compared, and assigned only in the same currency; conversion uses an explicit rate function with a declared rate and date. | Expressions | Validation, execution | PSC-E-014 |
| PSC-BR-009 | Type compatibility is explicit; text is never implicitly converted to a number, date, or money value. | Expressions | Validation | PSC-E-013 |
| PSC-BR-010 | Division or modulo by zero is a business error; it never produces infinity, null, or an unbounded value. | Expressions | Execution | PSC-E-044 |
| PSC-BR-011 | Date arithmetic uses the proleptic Gregorian calendar and the supplied evaluation date; the system clock and local time zone are never read. | Expressions | Validation, execution | PSC-E-012 |
| PSC-BR-012 | Conditional and boolean expressions evaluate left to right with short-circuit; a condition has no side effect. | Expressions | Execution | PSC-E-012 |
| PSC-BR-013 | Tier and band sets are contiguous, ascending, non-overlapping, and cover the full applicable range; gaps and overlaps are rejected. | Expressions | Validation | PSC-E-017 |
| PSC-BR-014 | A cap is greater than or equal to its floor; floor is applied before cap, and both apply to the value produced by the declared base expression. | Expressions | Validation | PSC-E-018 |
| PSC-BR-015 | Rounding occurs only at an explicit rounding function or at the final output conversion; intermediate values keep at least six decimal places. | Expressions, outputs | Validation, execution | PSC-E-008 |
| PSC-BR-016 | Every version has at least one positive, one negative, and the required boundary test cases; each case declares expected outputs or an expected business error. | Testing | Submission, approval | PSC-E-025, PSC-E-029 |
| PSC-BR-017 | A version is approved only when its latest test run is Passed and branch and boundary coverage meet the configured thresholds. | Testing, approval | Approval | PSC-E-032 |
| PSC-BR-018 | A change to a published script requires a regression comparison against a nominated baseline; a tolerance breach blocks publication without an authorized exception. | Testing, publication | Publication | PSC-E-032 |
| PSC-BR-019 | The author of a version never satisfies its review, statutory review, approval, dual-control, or publication step. | Approval | All approval decisions | PSC-E-027 |
| PSC-BR-020 | A COMPLIANCE_SENSITIVE or STATUTORY script requires an independent statutory or compliance review before approval. | Approval | Approval | PSC-E-026 |
| PSC-BR-021 | A HIGH_IMPACT change requires two independent approvals and a recorded impact analysis. | Approval | Approval | PSC-E-034 |
| PSC-BR-022 | Publication requires complete approvals, valid effective dates, a completed impact analysis, a valid dependency graph, and no blocking migration or reconciliation finding. | Publication | Publication | PSC-E-026, PSC-E-034, PSC-E-035, PSC-E-045 |
| PSC-BR-023 | A successor version starts on the day after the prior version ends; a gap or overlap is never published for the same scope. | Versions | Publication | PSC-E-010 |
| PSC-BR-024 | A Superseded, Retired, or Suspended script version is not executed for a new request; historical execution evidence remains valid and readable. | Execution | Resolution | PSC-E-016 |
| PSC-BR-025 | The dependency graph is acyclic; every call resolves to exactly one Published version at the evaluation date; a dependency on a Retired script blocks approval. | Dependencies | Validation, publication | PSC-E-016, PSC-E-035 |
| PSC-BR-026 | Execution limits on steps, nested calls, input values, output lines, and duration are enforced; a breach aborts with no partial outputs. | Execution | Execution | PSC-E-022 |
| PSC-BR-027 | Execution is idempotent by the supplied idempotency key; a duplicate returns the original result and creates no second calculation. | Execution | Execution | PSC-E-036 |
| PSC-BR-028 | Every execution records the version identifier, version number, content hash, input hash, evaluation date, scope key, applied limit, and step count. | Execution | Execution | PSC-E-037 |
| PSC-BR-029 | A failed execution affects only its employee; the module never substitutes zero for a failed calculation and reports the failure to payroll. | Execution | Execution | PSC-E-021 |
| PSC-BR-030 | Test and simulation data is synthetic or approved masked data; restricted fields require an explicit grant and never appear unmasked in outputs, exports, or reports. | Security | Dataset approval, execution, export | PSC-E-033, PSC-E-041 |
| PSC-BR-031 | Every restricted-content view, change, approval, publication, export, and execution is audited with actor, role, time, object, action, and reason. | Audit | Perpetual | — |
| PSC-BR-032 | Effective-date resolution, rate selection, and date functions use the supplied evaluation date; the current date and time zone never influence a calculation. | Execution | Resolution, execution | PSC-E-012, PSC-E-015 |
| PSC-BR-033 | A version is published at least the configured lead time before its effective date unless the emergency route with dual control is approved. | Publication | Publication | PSC-E-028 |
| PSC-BR-034 | Publication is blocked inside the configured freeze window before a payroll calculation unless the emergency route with dual control is approved. | Publication | Publication | PSC-E-028 |
| PSC-BR-035 | The payroll module accepts a script result only when status is Succeeded, the version is the applicable Published version, and the content hash matches; payroll owns the subsequent calculation and posting. | Execution handoff | Handoff | PSC-E-037 |
| PSC-BR-036 | A `Suspended` script cannot execute for a new request until it is reinstated. | Execution | Resolution | PSC-E-016 |
| PSC-BR-037 | Version numbers are sequential per script and never reused; rollback creates a new version from earlier content. | Versions | Creation | PSC-E-023 |
| PSC-BR-038 | A new version uses a Supported or Deprecated language version and only functions allowed by its libraries; a deprecated function is unavailable after its grace period. A Published version whose language is later Retired remains executable and reproducible. | Compatibility | Validation, publication, execution | PSC-E-038, PSC-E-039 |

### 4.2 Calculation Rules

Each calculation states inputs, formula, rounding point and mode, sign convention, edge cases, and a
worked example. Amounts are decimal strings; currencies are ISO 4217 codes; scales are the ISO 4217
minor units unless an output declares otherwise.

#### PSC-CALC-001 — Output rounding and currency scale

- **Inputs:** raw amount (decimal, at least 6 decimal places), output declaration (data type, scale,
  rounding mode), currency.
- **Formula:** `scale := output.scale if declared else MINOR_UNITS(currency)`;
  `result := ROUND_MODE(raw_amount, scale)`.
- **Rounding point:** final output conversion, or an explicit `ROUND` function. No rounding between
  arithmetic operations.
- **Modes:** `HALF_UP` (default, ties away from zero), `HALF_EVEN`, `DOWN` (toward zero), `UP` (away
  from zero).
- **Sign convention:** the sign is preserved; half-up applies away from zero, so `-1,234.565` becomes
  `-1,234.57`.
- **Worked example:** raw `1234.5650` with USD scale 2 and `HALF_UP` → `1,234.57`. The same value with
  `HALF_EVEN` → `1,234.56` because the second decimal 6 is even. KWD scale 3: `1.2345` → `1.235`.
  JPY scale 0: `1234.5` → `1,235`.
- **Edge cases:** zero remains `0.00`; a value already at the declared scale is unchanged; a text
  value is rejected rather than parsed (PSC-E-013); a scale outside the allowed range is rejected
  (PSC-E-008); a negative value on an output that disallows negatives fails with PSC-E-009.

#### PSC-CALC-002 — Tier and band amount

- **Inputs:** base amount (money, non-negative), ordered band set with `lower_bound` (exclusive except
  for the first band, which starts at zero), `upper_bound` (inclusive), `rate`, `band_type`
  (`PROGRESSIVE` or `FLAT`), and optional `fixed_amount`.
- **Formula (progressive):** for each band, `portion := MAX(0, MIN(base, upper) − lower)`;
  `amount := Σ portion × rate`. For a flat band set, the rate of the band containing `base` applies to
  the whole base: `amount := base × rate_of_band(base)`.
- **Rounding point:** the band result is rounded once, at the output scale, unless a band declares its
  own statutory rounding; a per-band rounding rule must be stated on the version.
- **Sign convention:** base and result are non-negative; a negative base is rejected unless the script
  explicitly declares a recovery tier set.
- **Worked example:** bands `0.00–1,000.00 at 0%`, `1,000.01–3,000.00 at 5%`, `above 3,000.00 at 8%`.
  Base `2,500.00` → `1,000 × 0% + 1,500 × 5% = 0.00 + 75.00 = 75.00`.
  Base `4,000.00` → `1,000 × 0% + 2,000 × 5% + 1,000 × 8% = 0.00 + 100.00 + 80.00 = 180.00`.
  Base `3,200.00` → `0.00 + 100.00 + 16.00 = 116.00`.
  Under `FLAT`, base `4,000.00` in the 8% band → `320.00`.
- **Edge cases:** base exactly on a boundary belongs to the lower band because its upper bound is
  inclusive; the displayed 1,000.01–3,000.00 band therefore has an exclusive lower bound of 1,000.00
  and an inclusive upper bound of 3,000.00; a gap between bands is rejected (PSC-E-017); a missing
  upper bound means unbounded; overlapping bands are rejected; a zero base returns `0.00`.

#### PSC-CALC-003 — Cap and floor application

- **Inputs:** base amount, cap (optional), floor (optional), optional proration factor.
- **Formula:** `step1 := MAX(base, floor)`; `step2 := MIN(step1, cap)`; when a proration factor
  applies, `effective_cap := cap × factor` and `effective_floor := floor × factor` before the two
  steps.
- **Order:** floor before cap. The order is fixed and may not be changed by configuration.
- **Rounding point:** cap and floor values are compared at the declared output scale; the result is
  rounded once after both are applied.
- **Sign convention:** floor and cap are non-negative unless the output explicitly declares a
  negative range; a negative cap is invalid (PSC-E-018).
- **Worked example:** base `5,432.10` AED, cap `5,000.00` → `5,000.00`. Base `980.00`, floor
  `1,200.00` → `1,200.00`. Base `1,100.00`, floor `1,200.00`, cap `1,000.00` → invalid configuration
  (PSC-E-018). Prorated cap `5,000.00 × 15/30 = 2,500.00`; base `3,000.00` → `2,500.00`.
- **Edge cases:** cap equal to floor returns that value; a null cap means unbounded above; a null floor
  means unbounded below; a proration factor of zero yields a zero cap and floor and therefore zero.

#### PSC-CALC-004 — Proration by calendar days

- **Inputs:** full-period amount, period start, period end, eligible start, eligible end, currency.
- **Formula:** `period_days := DAYS_INCLUSIVE(period_start, period_end)`;
  `eligible_days := MAX(0, DAYS_INCLUSIVE(MAX(eligible_start, period_start), MIN(eligible_end, period_end)))`;
  `amount := full_amount × eligible_days / period_days`.
- **Rounding point:** final result at the output scale; the fraction is kept at 12 decimal places
  until the final rounding.
- **Sign convention:** non-negative for normal proration; a negative full amount produces a negative
  prorated amount only if the output allows negatives.
- **Worked example:** monthly `4,200.00` AED, June 2026 (`30` days), 15 eligible days →
  `4,200.00 × 15 / 30 = 2,100.00`. A 31-day month with 10 eligible days →
  `4,200.00 × 10 / 31 = 1,354.838709677...` → `1,354.84`. February 2026 (`28` days) with 7 days →
  `1,050.00`. February 2028 (`29` days, leap year) with 1 day →
  `4,200.00 / 29 = 144.827586...` → `144.83`.
- **Edge cases:** eligible period entirely outside the payroll period → `0.00`; eligible period covers
  the whole period → full amount; `period_days = 0` is rejected as a division by zero (PSC-E-044); a leap day is a normal
  calendar day; the denominator is never a fixed 30 unless the version declares a 30/360 convention
  and states it.

#### PSC-CALC-005 — Effective-date version resolution

- **Inputs:** scope key, evaluation date, candidate published versions with effective-from and
  effective-to.
- **Formula:** applicable := the single version where
  `effective_from <= evaluation_date` and (`effective_to` is null or `evaluation_date <= effective_to`).
- **Rules:** if zero versions match → PSC-E-015; if more than one matches → PSC-E-010; a version
  published after the evaluation date but with an earlier effective-from is still applicable because
  resolution uses dates, not publication time.
- **Rounding point:** none; resolution compares calendar dates and performs no amount rounding.
- **Sign convention:** not applicable; the result is a version identifier, not a numeric amount.
- **Worked example:** version 1 `2026-01-01` to `2026-06-30`, version 2 `2026-07-01` to `2026-12-31`,
  version 3 from `2027-01-01`. Evaluation `2026-06-30` → version 1; `2026-07-01` → version 2;
  `2026-12-31` → version 2; `2027-01-01` → version 3. A payroll processed on `2026-07-05` for a period
  ending `2026-06-30` uses version 1 because the evaluation date is `2026-06-30`.
- **Edge cases:** evaluation date equals `effective_from` → that version applies; equals `effective_to`
  → that version applies; a gap → PSC-E-015; an overlap → PSC-E-010; a future-dated version is not
  used before its effective date.

#### PSC-CALC-006 — Test coverage and boundary coverage

- **Inputs:** branch total, branch covered, required boundary cases, boundary cases present and
  passing, configured thresholds.
- **Formula:** when `branch_total > 0`,
  `branch_coverage := ROUND_HALF_UP(branch_covered × 100 / branch_total, 2)`; when `branch_total = 0`
  and the script has no decision branches, `branch_coverage := 100.00`; when `branch_total = 0` and
  the script has decisions, the run is invalid (PSC-E-006). When `boundary_required > 0`,
  `boundary_coverage := ROUND_HALF_UP(boundary_present × 100 / boundary_required, 2)`; otherwise
  `100.00`.
- **Gates:** both percentages must be at or above their thresholds; a required boundary dimension with
  no passing case blocks even when the percentage passes.
- **Rounding point:** each percentage is rounded to two decimal places, half-up, before comparison
  with the threshold; no other rounding occurs.
- **Sign convention:** coverage percentages are non-negative and capped at `100.00`; a count above its
  total is a data error, not a percentage above 100.
- **Worked example:** 24 branches, 21 covered → `21 × 100 / 24 = 87.50%`; threshold `90.00%` → gate
  fails. 12 required boundary cases, 10 present → `10 × 100 / 12 = 83.33%`; threshold `95.00%` →
  gate fails. With 24/24 branches and 12/12 boundary cases both gates pass at `100.00%`.
- **Edge cases:** zero branches is valid only for a constant-only script and yields `100.00`; zero
  branches for a script with decisions is invalid (PSC-E-006); zero required boundary cases is
  permitted only for a constant-only script and is recorded; rounding is to two decimal places with
  half-up; a percentage exactly equal to the threshold passes.

#### PSC-CALC-007 — Regression variance

- **Inputs:** baseline total, candidate total, per-employee or per-case baseline and candidate values,
  absolute tolerance, percentage tolerance.
- **Formula:** `delta := candidate_total − baseline_total`;
  `delta_percent := ROUND_HALF_UP((delta / ABS(baseline_total)) × 100, 4)`.
- **Gate:** the comparison fails when `ABS(delta) > absolute_tolerance` or
  `ABS(delta_percent) > percentage_tolerance`; when baseline is zero, only the absolute tolerance
  applies and the percentage is reported as not applicable.
- **Rounding point:** the delta percent is rounded to four decimal places, half-up, before comparison;
  the delta amount is compared at the output scale.
- **Sign convention:** `delta = candidate − baseline`; a negative delta means the candidate pays less.
  Tolerance comparison uses the absolute value, so direction does not change the gate.
- **Worked example:** baseline `1,250,000.00` AED, candidate `1,252,375.50` → delta `2,375.50`;
  `2,375.50 / 1,250,000.00 × 100 = 0.19004%` → `0.1900%` at four decimal places. With tolerances of
  `1,000.00` or `0.1000%`, both gates fail. A line change from `4,200.00` to `4,200.04` gives delta
  `0.04` and `0.0010%`, which passes a `0.1000%` tolerance.
- **Edge cases:** baseline zero → percentage not applicable; negative baseline uses the absolute value
  in the denominator; a candidate with one extra employee is reported as an unmatched row, not as a
  percentage; tolerance exactly equal passes.

#### PSC-CALC-008 — Rounded-line residual allocation

- **Inputs:** ordered result lines with raw amounts, declared output scale, rounding mode, designated
  residual line (optional).
- **Formula:** `total_raw := Σ raw_line`; `total_rounded := ROUND(total_raw, scale)`;
  `line_rounded[i] := ROUND(raw_line[i], scale)`; `residual := total_rounded − Σ line_rounded[i]`.
  The residual is added to the designated residual line, or to the line with the largest absolute
  rounded value, with the lowest line number as the tie-break.
- **Rounding point:** each line at the output scale; the total at the same scale; one residual
  adjustment per result set.
- **Sign convention:** the residual may be positive or negative; it is applied to one line and the
  sum of lines then equals the rounded total.
- **Worked example:** three lines of `33.333333` each, total `100.000000` → total `100.00`; lines
  `33.33, 33.33, 33.33` sum to `99.99`; residual `+0.01` goes to line 1 (largest tie, lowest number)
  → `33.34, 33.33, 33.33` = `100.00`.
- **Edge cases:** no residual → no adjustment; a designated residual line always receives the residual
  even when it is not the largest; a residual larger than one minor unit indicates a calculation error
  and fails with PSC-E-008; negative totals follow the same rule with the sign preserved.

### 4.3 Validation Rules

Validation is performed at save, submit, approve, publish, resolve, and execute. A validation result
has three severities: **Blocking** (prevents the step), **Warning** (allows the step but is recorded
and visible), and **Information** (advisory). Only blocking findings map to an error in §4.4.

| Check | Applies to | Rule | Severity | Error |
|---|---|---|---|---|
| Script code unique in scope owner | Script create/change | PSC-BR-001 | Blocking | PSC-E-001 |
| Owner, purpose, compliance class, and scope present | Script create/submit | PSC-BR-001 | Blocking | PSC-E-002 |
| Target element exists and is active at the intended effective date | Scope save, submit | PSC-BR-001 | Blocking | PSC-E-003, PSC-E-004 |
| Calculation stage is valid for the target type | Scope save | PSC-BR-001 | Blocking | PSC-E-005 |
| Every reference resolves to a declaration | Save, submit, approve | PSC-BR-005 | Blocking | PSC-E-006 |
| Inputs carry a currency source when money-typed | Save | PSC-BR-008 | Blocking | PSC-E-007 |
| Output matches target element type, scale, and rounding | Validate, publish | PSC-BR-007 | Blocking | PSC-E-008 |
| Negative result permitted by the output declaration | Execute | PSC-BR-007 | Blocking | PSC-E-009 |
| Effective periods do not overlap or leave a gap | Publish, resolve | PSC-BR-002, PSC-BR-023 | Blocking | PSC-E-010 |
| No assignment to an input, constant, or global | Validate | PSC-BR-006 | Blocking | PSC-E-011 |
| No prohibited capability or non-deterministic function | Validate | PSC-BR-004 | Blocking | PSC-E-012 |
| No implicit conversion between incompatible types | Validate | PSC-BR-009 | Blocking | PSC-E-013 |
| No arithmetic across currencies without explicit conversion | Validate, execute | PSC-BR-008 | Blocking | PSC-E-014 |
| A published version exists for the evaluation date | Resolve | PSC-BR-002, PSC-BR-032 | Blocking | PSC-E-015 |
| Version and script are executable | Resolve | PSC-BR-024, PSC-BR-036 | Blocking | PSC-E-016 |
| Lookup key exists; band set is contiguous and ascending | Validate, execute | PSC-BR-013 | Blocking | PSC-E-017 |
| Cap is greater than or equal to floor; bounds are non-negative where required | Validate | PSC-BR-014 | Blocking | PSC-E-018 |
| Declared error and warning codes exist in the version | Validate | PSC-BR-007 | Blocking | PSC-E-019 |
| Aggregation has an explicit ordering key | Validate | PSC-BR-012 | Blocking | PSC-E-020 |
| Required input present and type-compatible | Execute | PSC-BR-005 | Blocking | PSC-E-021 |
| Step, call, input, output, and duration limits respected | Execute | PSC-BR-026 | Blocking | PSC-E-022 |
| Test suite contains positive, negative, and required boundary cases | Submit | PSC-BR-016 | Blocking | PSC-E-025 |
| Latest test run passes and coverage meets thresholds | Approve, publish | PSC-BR-017 | Blocking | PSC-E-032 |
| Regression within tolerance or exception approved | Publish | PSC-BR-018 | Blocking | PSC-E-032 |
| Required approvals and independent actors complete | Approve, publish | PSC-BR-019 to PSC-BR-021 | Blocking | PSC-E-026, PSC-E-027, PSC-E-034 |
| Freeze window and publication lead time respected | Publish | PSC-BR-033, PSC-BR-034 | Blocking | PSC-E-028 |
| Dataset approved, unexpired, and masked | Test, simulate | PSC-BR-030 | Blocking | PSC-E-031, PSC-E-033 |
| Handoff version and hash match the resolved version | Handoff | PSC-BR-035 | Blocking | PSC-E-037 |

Validation findings are retained with the version, the validation timestamp, and the validation
report reference. A Blocking finding can never be overridden by an author; only the specific
exception routes named in §9.2 can proceed (tolerance exception, emergency publication, restricted
export), and each is recorded and reported. Only blocking findings use the `PSC-E-nnn` catalog;
warnings use module warning codes or version-declared warning codes.

### 4.4 Error Catalog

Errors are grouped by capability. Each error states the business condition, the message shown in
business terms, the recovery, and the error class. Error classes are *(shared definitions, locally
restated)*: `VALIDATION`, `POLICY`, `DUPLICATE`, `APPROVAL`, `IMMUTABLE`, `COMPLIANCE`, `DEPENDENCY`,
and `RECONCILIATION`.

#### 4.4.1 Catalog and Scope

| ID | Condition | Business message | Class | Recovery |
|---|---|---|---|---|
| PSC-E-001 | Script code already exists in the scope owner | "This script code is already in use." | DUPLICATE | Open the existing script or choose a new code. |
| PSC-E-002 | Owner, purpose, compliance class, or scope missing | "Complete the script owner, purpose, classification, and scope before saving." | VALIDATION | Complete the mandatory catalog fields. |
| PSC-E-003 | Target pay element, validation, rate, accrual, or audit code not found | "The target is not defined in payroll metadata." | VALIDATION | Correct the target code or create the target first. |
| PSC-E-004 | Target is retired or not effective for the intended date | "The target is not active for the selected effective date." | VALIDATION | Choose an active target or adjust the effective date. |
| PSC-E-005 | Calculation stage invalid for the target type | "This calculation stage cannot be used with the selected target type." | VALIDATION | Choose a compatible stage or target type. |

#### 4.4.2 Anatomy and Expressions

| ID | Condition | Business message | Class | Recovery |
|---|---|---|---|---|
| PSC-E-006 | Undeclared, unresolved, or invalid reference in the script body | "The script uses a value or rule that is not declared." | VALIDATION | Declare the value or correct the reference. |
| PSC-E-007 | Money input has no currency source | "A money input must state where its currency comes from." | VALIDATION | Add a currency source or change the data type. |
| PSC-E-008 | Output declaration or rounding does not match the target | "The output type, scale, or rounding does not match the target." | VALIDATION | Align the output declaration with the target. |
| PSC-E-009 | Negative result on an output that disallows negatives | "A negative result is not permitted for this output." | VALIDATION | Correct the calculation or declare negative results permitted. |
| PSC-E-011 | Assignment to an input, constant, or value outside the declared outputs | "The script cannot change an input, constant, or another object." | POLICY | Remove the assignment and use a local variable or output. |
| PSC-E-012 | External call, file or network access, randomness, clock read, or other non-deterministic capability | "This operation is not permitted in a payroll calculation script." | POLICY | Replace it with a declared input or an allowed function. |
| PSC-E-013 | Implicit conversion between text, number, date, or money | "Values of different types cannot be combined without an explicit conversion function." | VALIDATION | Use the declared conversion function or correct the type. |
| PSC-E-014 | Arithmetic or comparison across currencies without conversion | "Amounts in different currencies cannot be combined." | VALIDATION | Convert explicitly with a rate and date, or use one currency. |
| PSC-E-044 | Division or modulo by zero | "The calculation divides by zero." | VALIDATION | Add a zero guard or correct the denominator. |
| PSC-E-017 | Lookup key missing, band gap, or overlapping band | "The lookup or band set does not cover this value." | VALIDATION | Correct the lookup table or band set. |
| PSC-E-018 | Cap below floor, negative bound where not allowed, or invalid limit configuration | "The cap and floor are inconsistent." | VALIDATION | Correct the bounds so the cap is at least the floor. |
| PSC-E-019 | Error or warning code not declared in the version | "The script raises an outcome that is not declared." | VALIDATION | Declare the outcome or remove the raise. |
| PSC-E-020 | Aggregation without a deterministic ordering key | "The script aggregates an unordered list." | VALIDATION | Add an explicit ordering key. |
| PSC-E-021 | Required input missing or null | "A required input is missing." | VALIDATION | Supply the input or correct the required flag. |

#### 4.4.3 Version Lifecycle, Testing and Approval

| ID | Condition | Business message | Class | Recovery |
|---|---|---|---|---|
| PSC-E-010 | Effective periods overlap or a successor does not start after the prior end | "The effective dates overlap or leave a gap with another version." | VALIDATION | Correct the effective dates; the prior version is unchanged. |
| PSC-E-015 | No published version covers the evaluation date | "No published script version applies to this date." | DEPENDENCY | Publish a version covering the date or correct the evaluation date. |
| PSC-E-016 | Version, script, or dependency is retired, superseded, or suspended | "This script version is not available for new execution." | POLICY | Use the current published version or reinstate the script. |
| PSC-E-022 | Execution step, call, input, output, or duration limit exceeded | "The script exceeded its execution limit and was stopped." | POLICY | Simplify the script or obtain an approved limit change. |
| PSC-E-023 | Version number already used or sequence conflict | "The version number is already in use." | DUPLICATE | Retry version allocation; never reuse a number. |
| PSC-E-024 | Change reason missing or shorter than 10 characters | "A meaningful change reason is required for every version." | VALIDATION | Record the business reason for the change. |
| PSC-E-025 | Test suite lacks a required positive, negative, or boundary case | "The test suite is incomplete for submission." | VALIDATION | Add the missing case classes. |
| PSC-E-026 | Required independent review, statutory review, or approval is missing | "A required independent review or approval is missing." | APPROVAL | Obtain the missing review or approval. |
| PSC-E-027 | Author or the same actor attempts an independent step | "This step must be performed by a different authorized person." | APPROVAL | Route the step to an independent actor. |
| PSC-E-028 | Publication inside the freeze window or before the lead time without emergency approval | "Publication is blocked by the payroll freeze or lead-time rule." | POLICY | Wait, or use the approved emergency route with dual control. |
| PSC-E-029 | Test case has neither expected output nor expected error | "A test case must state the expected result." | VALIDATION | Add expected outputs or an expected error. |
| PSC-E-030 | Edit attempted on an `InReview`, `Approved`, or `Published` version, or on published test evidence | "This version or its test evidence is frozen and cannot be changed." | IMMUTABLE | Return the version to `Draft` with re-approval, or create a new version. |
| PSC-E-031 | Dataset expired, withdrawn, or not approved | "The test dataset is not available for use." | POLICY | Choose an approved, unexpired dataset. |
| PSC-E-032 | Coverage or regression gate failed | "The version does not meet the test coverage or regression tolerance." | POLICY | Complete the tests and re-run for a coverage shortfall; correct the rule or record a tolerance exception for a regression breach. |
| PSC-E-033 | Unmasked restricted data in a dataset or output | "Restricted employee data must be masked." | COMPLIANCE | Replace the data with masked or synthetic values and obtain approval. |
| PSC-E-034 | High-impact change lacks a second independent approval | "A second independent approval is required for this change." | APPROVAL | Obtain the second approval. |

#### 4.4.4 Dependencies, Execution and Migration

| ID | Condition | Business message | Class | Recovery |
|---|---|---|---|---|
| PSC-E-035 | Dependency cycle or self-call | "The script dependency graph contains a cycle." | VALIDATION | Break the cycle and revalidate. |
| PSC-E-036 | Idempotency key reused with different inputs | "This execution key was already used with different inputs." | DUPLICATE | Use a new key for a new calculation; use the original key only to replay. |
| PSC-E-037 | Handoff version or content hash does not match the applicable published version | "The script result does not match the published version." | RECONCILIATION | Reject the result, resolve the version, and re-execute. |
| PSC-E-038 | Deprecated function used beyond its grace period | "This function is no longer available for new versions." | POLICY | Replace the function or use a supported language version. |
| PSC-E-039 | Retired language version selected or required | "The language version is retired and cannot be used for publication." | POLICY | Migrate the script to a supported language version. |
| PSC-E-040 | Legacy retirement attempted with unresolved parallel differences | "Parallel-run differences remain unresolved." | POLICY | Resolve each difference and record the decision. |
| PSC-E-041 | Restricted input requested without a grant | "You do not have access to this restricted input." | COMPLIANCE | Request the grant or run without the restricted field. |
| PSC-E-042 | Payroll metadata service unavailable | "Payroll metadata is unavailable; validation and publication cannot continue." | DEPENDENCY | Retry when the service is available; existing published scripts remain executable. |
| PSC-E-043 | Rate unavailable for a rate-typed test or constant | "The requested rate is not available for this date and rate type." | DEPENDENCY | Supply an approved manual rate or choose another date. |
| PSC-E-045 | Impact analysis missing, incomplete, or carrying a blocking flag | "The impact analysis is not complete enough to publish this change." | POLICY | Complete the impact analysis and clear the blocking flag, or defer publication. |

## 5. Algorithms

Algorithms use neutral pseudocode. Keywords are uppercase; `LET x := expression` assigns; `=` compares;
`ROUND_HALF_UP(x, c)` rounds to `c` decimal places with ties away from zero. Money arithmetic preserves
currency. Every algorithm states its inputs, outputs, preconditions, postconditions, steps, errors, and
a worked example.

### 5.1 PSC-ALG-001 — Validate a script version

```text
ALGORITHM PSC-ALG-001 — Validate a script version

INPUT:
  version: ScriptVersion                  // Draft or InReview
  contract: parameters, variables, outputs, declared outcomes
  language: LanguageVersion
  libraries: list<FunctionLibrary>
  limits: ExecutionLimit
OUTPUT:
  findings: list<Finding>                 // severity, code, location, message
  estimated_steps: int
  content_hash: string

PRECONDITIONS:
  - version.status IN (Draft, InReview)
  - version.scope.target exists in payroll metadata
  - every library belongs to language.allowed_function_library_ids

POSTCONDITIONS:
  - every finding names a business location and an error code from §4.4
  - findings with severity Blocking imply the version cannot be submitted or approved
  - content_hash is deterministic and changes whenever any validated content changes

STEPS:
  1. IF version.status NOT IN (Draft, InReview) THEN RAISE PSC-E-030
  2. LET findings := empty
  3. CHECK declarations: names unique; every parameter, variable, and output typed; add Blocking
     findings for duplicates, missing types, or missing currency sources (PSC-E-006, PSC-E-007)
  4. CHECK references: every name in the body resolves to a parameter, constant, variable initialised
     earlier, output, or allowed function (PSC-E-006)
  5. CHECK types: every operator and function argument is type-compatible; no implicit conversion
     (PSC-E-013); every money operation uses one currency or an explicit conversion (PSC-E-014)
  6. CHECK functions: every function belongs to an allowed library; every function is deterministic;
     no deprecated function beyond its grace period (PSC-E-012, PSC-E-038)
  7. CHECK prohibited capabilities: assignment to inputs or constants (PSC-E-011); external call,
     file or network access, randomness, or clock read (PSC-E-012); unordered aggregation (PSC-E-020)
  8. CHECK outputs: each output matches the target's type, scale, and rounding (PSC-E-008); each error
     and warning code is declared (PSC-E-019); each negative-capable output is declared (PSC-E-009)
  9. CHECK bounds and bands: cap >= floor (PSC-E-018); bands contiguous and ascending (PSC-E-017)
 10. LET estimated_steps := static estimate of expression nodes + declared loop upper bounds
 11. CHECK limits: COUNT(parameters) <= limits.max_input_values; COUNT(outputs) <= limits.max_output_lines;
     estimated call depth <= limits.max_nested_calls; estimated_steps <= limits.max_steps
     (PSC-E-022 for any breach)
 12. LET content_hash := HASH(canonical(contract, body, language.version_code))
 13. RETURN findings, estimated_steps, content_hash

ERRORS:
  - PSC-E-030 published version is not editable
  - PSC-E-006 undeclared or unresolved reference
  - PSC-E-008 output declaration mismatch
  - PSC-E-012 prohibited capability
  - PSC-E-022 estimated steps exceed the limit

EXAMPLE:
  A draft has 14 references, 6 parameters, 3 variables, and 2 outputs. Validation finds two blocking
  findings: `overtime_hours` is undeclared (PSC-E-006) and `CURRENT_TIME()` is prohibited (PSC-E-012).
  The estimated step count is 42 against a 10,000-step limit. The result is 2 blocking findings, 0
  warnings, and the draft cannot be submitted. After declaring `overtime_hours` and replacing
  `CURRENT_TIME()` with the declared `evaluation_date`, validation returns 0 blocking findings, 42
  estimated steps, and a new content hash that differs from the rejected draft's hash.
```

### 5.2 PSC-ALG-002 — Evaluate a script deterministically

```text
ALGORITHM PSC-ALG-002 — Evaluate a script deterministically

INPUT:
  version: ScriptVersion                  // Published on evaluation_date
  inputs: map<name, value>                // supplied snapshot
  evaluation_date: date
  limits: ExecutionLimit
OUTPUT:
  outputs: list<OutputValue>
  warnings: list<Warning>
  step_count: int
  error: ErrorRef or null

PRECONDITIONS:
  - version is the single applicable Published version for its scope and evaluation_date
  - every input name is declared; every required input is present
  - every money input carries a currency
POSTCONDITIONS:
  - outputs contain exactly the declared required outputs and no undeclared output
  - step_count <= limits.max_steps
  - no state outside the execution record is changed

STEPS:
  1. LET step_count := 0
  2. IF COUNT(inputs) > limits.max_input_values THEN RAISE PSC-E-022
  3. FOR EACH parameter IN version.parameters ORDER BY declaration_order:
       IF parameter.direction = INPUT THEN
         IF parameter.required AND inputs[parameter.name] is absent THEN RAISE PSC-E-021
         IF inputs[parameter.name] is present THEN CHECK type and currency (PSC-E-013, PSC-E-014)
       ELSE LET inputs[parameter.name] := parameter.constant_value
  4. FOR EACH variable IN version.variables ORDER BY declaration_order:
       LET value := EVALUATE(variable.initial_expression, inputs, variables_initialised_so_far)
       LET variables[variable.name] := value
       LET step_count := step_count + STEP_COST(variable.initial_expression)
  5. FOR EACH output IN version.outputs ORDER BY declaration_order:
       LET raw := EVALUATE(output.expression, inputs, variables)
       LET step_count := step_count + STEP_COST(output.expression)
       IF step_count > limits.max_steps THEN RAISE PSC-E-022
       LET rounded := ROUND_MODE(raw, output.scale)
       IF rounded < 0 AND NOT output.allow_negative THEN RAISE PSC-E-009
       APPEND OutputValue{output.name, rounded, output.currency, output.scale} TO outputs
  6. EVALUATE conditions with short-circuit: for `A AND B`, if A is false B is not evaluated; for
     `A OR B`, if A is true B is not evaluated
  7. IF a declared error was raised during evaluation THEN RETURN Failed with the declared code and no
     outputs
  8. IF COUNT(outputs) > limits.max_output_lines THEN RAISE PSC-E-022
  9. IF a declared warning was raised during evaluation THEN append the warning and continue
 10. CHECK every required output is present; otherwise RAISE PSC-E-006
 11. RETURN outputs, warnings, step_count, error

ERRORS:
  - PSC-E-009 negative output not allowed
  - PSC-E-013 type mismatch
  - PSC-E-014 cross-currency input or operation
  - PSC-E-044 division by zero
  - PSC-E-021 required input missing
  - PSC-E-022 execution limit exceeded
  - PSC-E-017 lookup key missing

EXAMPLE:
  Inputs: gross_pay = 3,200.00 AED, service_days = 400, evaluation_date = 2026-06-30. The version
  computes `tier_amount` with the three-band rule and `eligibility` with a 365-day test. Band result:
  1,000.00 × 0% + 2,000.00 × 5% + 200.00 × 8% = 0.00 + 100.00 + 16.00 = 116.00 AED. Eligibility =
  ELIGIBLE. Step count = 9 against a 10,000 limit. Outputs: tier_amount = 116.00 AED (scale 2),
  eligibility = ELIGIBLE; warnings = none; status = Succeeded.
```

### 5.3 PSC-ALG-003 — Resolve the applicable published version

```text
ALGORITHM PSC-ALG-003 — Resolve the applicable published version

INPUT:
  scope_key: string
  evaluation_date: date
  versions: list<ScriptVersion>           // all versions for the scope
  script: PayrollScript
OUTPUT:
  version: ScriptVersion
PRECONDITIONS:
  - scope_key is immutable and belongs to exactly one script
POSTCONDITIONS:
  - exactly one version is returned, or a blocking error is raised
  - the returned version was Published on the evaluation date

STEPS:
  1. IF script.status = Suspended THEN RAISE PSC-E-016
  2. IF script.status = Retired THEN RAISE PSC-E-016
  3. LET candidates := versions WHERE status = Published
  4. LET matching := candidates WHERE effective_from <= evaluation_date
       AND (effective_to is null OR evaluation_date <= effective_to)
  5. IF COUNT(matching) = 0 THEN RAISE PSC-E-015
  6. IF COUNT(matching) > 1 THEN RAISE PSC-E-010
  7. LET version := the single element of matching
  8. IF version.language.status = Retired AND version.status = Published THEN
       record warning LANGUAGE_RETIRED and continue   // published content remains reproducible
  9. RETURN version

ERRORS:
  - PSC-E-016 script or version is not executable
  - PSC-E-015 no published version covers the date
  - PSC-E-010 more than one version covers the date

EXAMPLE:
  Versions: v1 2026-01-01..2026-06-30, v2 2026-07-01..2026-12-31, v3 2027-01-01..open.
  evaluation_date 2026-06-30 → v1. 2026-07-01 → v2. 2026-12-31 → v2. 2027-01-01 → v3.
  A run processed on 2026-07-05 for the period ending 2026-06-30 still resolves to v1 because the
  evaluation date is 2026-06-30. A gap (v1 ends 2026-06-30 and v2 starts 2026-07-02) resolves
  2026-07-01 to zero matches and raises PSC-E-015.
```

### 5.4 PSC-ALG-004 — Build the dependency graph and detect cycles

```text
ALGORITHM PSC-ALG-004 — Build the dependency graph and detect cycles

INPUT:
  root: ScriptVersion
  dependencies: list<ScriptDependency>
OUTPUT:
  order: list<ScriptVersion>              // dependency-first evaluation order
  depth: int                              // longest call chain from root
  cycle: list<string> or null
PRECONDITIONS:
  - every dependency has a from_version_id and a to_reference
POSTCONDITIONS:
  - order contains every reachable version exactly once when cycle is null
  - every dependency appears in order before its dependants when cycle is null

STEPS:
  1. LET nodes := {root} UNION all versions reachable through CALLS dependencies
  2. LET edges := for each dependency: (from_version_id → resolved_version_id)
  3. FOR EACH edge WHERE from = to: RETURN cycle = [from.code, from.code]
  4. LET state := map every node to UNVISITED
  5. LET order := empty
  6. LET stack := empty
  7. FOR EACH node IN nodes:
       VISIT(node)
  8. LET depth := longest path length in edges from root to any reachable node
  9. RETURN order, depth, null

  VISIT(node):
    IF state[node] = GREY THEN RETURN cycle = path from node in stack to node
    IF state[node] = BLACK THEN RETURN
    LET state[node] := GREY
    APPEND node TO stack
    FOR EACH successor IN edges WHERE from = node ORDER BY to_reference:
       VISIT(successor)
    LET state[node] := BLACK
    REMOVE node FROM stack
    PREPEND node TO order

ERRORS:
  - PSC-E-035 cycle or self-call
  - PSC-E-016 dependency is retired
EXAMPLE:
  Graph: A calls B and C; B calls D; C calls D; D calls E. Nodes = 5, edges = 5. Depth = 4 edges
  (A→B→D→E), order = E, D, B, C, A. Adding E→A creates the cycle A→B→D→E→A; validation returns
  cycle = [A, B, D, E, A] and raises PSC-E-035. A total of 4 versions (B, C, D, E) depend on A and
  are the downstream population used by PSC-ALG-007.
```

### 5.5 PSC-ALG-005 — Compute coverage and regression verdict

```text
ALGORITHM PSC-ALG-005 — Compute coverage and regression verdict

INPUT:
  test_run: ScriptTestRun
  branch_threshold_percent: decimal
  boundary_threshold_percent: decimal
  absolute_tolerance: money
  percentage_tolerance: decimal
OUTPUT:
  branch_coverage_percent: decimal
  boundary_coverage_percent: decimal
  verdict: enum(PASS|FAIL)
  reasons: list<string>
PRECONDITIONS:
  - test_run.status IN (Passed, Failed)
  - test_run.branch_total >= 0
POSTCONDITIONS:
  - verdict = PASS only when every gate passes
  - every failed gate has a reason naming the threshold and the actual value

STEPS:
  1. IF test_run.branch_total = 0 AND the version has decision branches THEN RAISE PSC-E-006
  2. IF test_run.branch_total = 0 THEN LET branch := 100.00
     ELSE LET branch := ROUND_HALF_UP(test_run.branch_covered * 100 / test_run.branch_total, 2)
  3. IF test_run.boundary_required > 0 THEN
       LET boundary := ROUND_HALF_UP(test_run.boundary_present * 100 / test_run.boundary_required, 2)
     ELSE LET boundary := 100.00
  4. LET verdict := PASS; LET reasons := empty
  5. IF branch < branch_threshold_percent THEN
       verdict := FAIL; append "branch coverage {branch}% below {threshold}%"
  6. IF boundary < boundary_threshold_percent THEN
       verdict := FAIL; append "boundary coverage {boundary}% below {threshold}%"
  7. FOR EACH required boundary dimension:
       IF no passing case exists THEN verdict := FAIL; append "missing boundary case {dimension}"
  8. IF test_run.baseline_test_run_id is present THEN
       LET delta := test_run.regression_delta_amount
       IF ABS(delta.amount) > absolute_tolerance.amount THEN
         verdict := FAIL; append "absolute regression {delta} above {tolerance}"
       IF ABS(test_run.regression_delta_percent) > percentage_tolerance THEN
         verdict := FAIL; append "percentage regression {percent}% above {tolerance}%"
  9. RETURN branch, boundary, verdict, reasons

ERRORS:
  - PSC-E-032 coverage or regression gate failed
  - PSC-E-006 invalid branch total

EXAMPLE:
  Test run: 24 branches, 21 covered; 12 required boundary cases, 10 present. Branch =
  21 × 100 / 24 = 87.50%; boundary = 10 × 100 / 12 = 83.33%. Thresholds 90.00% and 95.00% → both
  gates fail. Regression baseline 1,250,000.00 AED, candidate 1,252,375.50 → delta 2,375.50 and
  0.1900%; tolerances 1,000.00 and 0.1000% → both regression gates fail. Verdict FAIL with four
  reasons. After adding 3 branch cases and 2 boundary cases and correcting the rule, branch = 100.00%,
  boundary = 100.00%, delta = 950.00 and 0.0760% → all gates pass and verdict = PASS.
```

### 5.6 PSC-ALG-006 — Execute idempotently and replay

```text
ALGORITHM PSC-ALG-006 — Execute idempotently and replay

INPUT:
  request: ExecutionRequest               // key, run context, employee, inputs, evaluation_date
OUTPUT:
  execution: ScriptExecution
PRECONDITIONS:
  - request.idempotency_key is present
  - request.evaluation_date is present and not derived from the system clock
POSTCONDITIONS:
  - exactly one execution record exists per idempotency_key
  - a replay returns the original outputs, status, and hashes unchanged
  - a key reuse with different inputs raises PSC-E-036 and changes nothing

STEPS:
  1. LET existing := FIND execution WHERE idempotency_key = request.idempotency_key
  2. IF existing IS PRESENT THEN
       LET supplied_hash := HASH(canonical(request.inputs))
       IF supplied_hash <> existing.input_hash THEN RAISE PSC-E-036
       RETURN existing WITH replay = true
  3. LET version := RESOLVE(request.scope_key, request.evaluation_date)   // PSC-ALG-003
  4. CHECK request inputs against version.parameters: required, types, currencies, bounds, and count
  5. IF input validation fails THEN
       SET execution := new ScriptExecution with status Rejected, error_code, no outputs,
         input_hash, content_hash, version_id, scope_key, evaluation_date
       PERSIST execution; RETURN execution
  6. LET execution := new ScriptExecution with status Requested, input_hash, content_hash, version_id,
     scope_key, evaluation_date, input_snapshot
  7. TRY
       LET result := EVALUATE(version, request.inputs, request.evaluation_date, limits)
       SET execution.outputs := result.outputs; warnings; step_count; status := Succeeded
     ON declared business error E
       SET execution.status := Failed; error_code := E; outputs := empty
     ON module evaluation error E
       SET execution.status := Failed; error_code := E; outputs := empty
     ON limit breach
       SET execution.status := Rejected; error_code := PSC-E-022; outputs := empty
  8. SET execution.completed_at := measured completion timestamp
  9. PERSIST execution
 10. RETURN execution

ERRORS:
  - PSC-E-036 key reused with different inputs
  - PSC-E-013 type mismatch
  - PSC-E-014 cross-currency input
  - PSC-E-021 required input missing
  - PSC-E-022 limit exceeded
  - PSC-E-015 no applicable version
  - PSC-E-044 division by zero
EXAMPLE:
  Request key `RUN-2026-06|E-1001|OT_NIGHT|AMOUNT_CALCULATION`, gross 3,200.00 AED. First call creates
  execution X, status Succeeded, output 116.00 AED, input hash H1, step count 9. A retry with the same
  key and same inputs returns X with replay = true; the execution count remains 1. A retry with the
  same key but gross 3,300.00 has input hash H2 <> H1 and is rejected with PSC-E-036 without changing
  X. A failure under key K1 is also stored; replaying K1 returns the same failure, not a new attempt.
```

### 5.7 PSC-ALG-007 — Analyse change impact

```text
ALGORITHM PSC-ALG-007 — Analyse change impact

INPUT:
  change: ScriptChangeRequest
  candidate: ScriptVersion
  reverse_dependencies: list<ScriptDependency>
  scope_population: map<pay_group_id, employee_count>
  report_links: list<ReportLink>
  thresholds: high_impact_employee_count, high_impact_downstream_count, publication_lead_days
OUTPUT:
  affected_employee_count: int
  affected_pay_group_count: int
  affected_script_count: int
  affected_report_count: int
  risk_class: enum(STANDARD|COMPLIANCE_SENSITIVE|HIGH_IMPACT)
  flags: list<string>

PRECONDITIONS:
  - candidate is a version of the script named in the change request
  - reverse dependencies and the scope population are available for the evaluation date
POSTCONDITIONS:
  - affected employees equal the sum of the active population of the distinct affected pay groups
  - the risk class and flags determine the approval route without changing payroll or employee data
  - every affected report and downstream script is named in the impact summary

STEPS:
  1. LET scopes := all scopes that resolve to candidate's script
  2. LET pay_groups := distinct pay groups in scopes with an active employee population
  3. LET employees := SUM(scope_population[pay_group] for pay_group in pay_groups)
  4. LET downstream := all versions reachable from candidate through reverse_dependencies
  5. LET reports := distinct reports linked to candidate or downstream
  6. LET flags := empty
  7. IF employees >= high_impact_employee_count OR COUNT(downstream) >= high_impact_downstream_count
       THEN risk_class := HIGH_IMPACT
     ELSE IF candidate.script.compliance_class IN (COMPLIANCE_SENSITIVE, STATUTORY)
       THEN risk_class := COMPLIANCE_SENSITIVE
     ELSE risk_class := STANDARD
  8. IF candidate.effective_from - change.requested_at.date < publication_lead_days
       THEN append flag EFFECTIVE_DATE_RISK
  9. IF any downstream version has an open effective period ending after candidate.effective_from
       THEN append flag DOWNSTREAM_EFFECTIVE_DATE_CONFLICT
 10. IF employees = 0 THEN append flag UNUSED_SCRIPT
 11. RETURN counts, risk_class, flags

ERRORS:
  - PSC-E-035 dependency graph invalid
  - PSC-E-034 dual control required but not configured

EXAMPLE:
  A compliance-sensitive script applies to 3 pay groups of 120 employees each → 360 employees.
  Reverse dependencies reach 2 downstream scripts; 4 reports are linked. Thresholds: 250 employees
  and 3 downstream scripts. Risk = HIGH_IMPACT because 360 >= 250. The compliance-sensitive class adds a statutory review to
  the route: review, statutory review, two independent approvals, and publication. The target effective date is 12 days after the request; the lead time is 14 days →
  flag EFFECTIVE_DATE_RISK and the emergency route is required if the date cannot move.
```

### 5.8 PSC-ALG-008 — Publish a version

```text
ALGORITHM PSC-ALG-008 — Publish a version

INPUT:
  candidate: ScriptVersion                // Approved
  approvals: list<ScriptApproval>
  test_run: ScriptTestRun
  impact: ImpactAnalysis
  freeze: FreezeWindow
  lead_time_days: int
  publication_request_date: date
OUTPUT:
  published: ScriptVersion
  superseded: ScriptVersion or null
  event: ScriptPublished
PRECONDITIONS:
  - candidate.status = Approved
  - candidate.effective_from is present
  - the publisher is authorized and is not the author
POSTCONDITIONS:
  - exactly one Published version exists for the scope after publication
  - the prior version ends the day before candidate.effective_from and is Superseded
  - a publication event is emitted once and is idempotent by version_id

STEPS:
  1. IF candidate.status <> Approved THEN RAISE PSC-E-026   // required approval missing
  2. CHECK approvals: every required step has decision Approved; actors are independent (PSC-E-027);
     high-impact changes have two approvals (PSC-E-034); statutory review present where required
     (PSC-E-026)
  3. CHECK test_run.status = Passed AND coverage/regression gate = PASS (PSC-E-032)
  4. CHECK impact.status IN (ImpactAssessed, Approved) AND impact.blocking_flags = empty (PSC-E-045)
  5. CHECK dependency graph = acyclic AND all calls resolve (PSC-E-035)
  6. LET prior := the Published version for the same scope, if any
  7. IF prior IS PRESENT THEN
       IF prior.effective_to IS PRESENT AND candidate.effective_from <> ADD_DAYS(prior.effective_to, 1)
         THEN RAISE PSC-E-010
       IF prior.effective_to IS NULL AND candidate.effective_from <= prior.effective_from
         THEN RAISE PSC-E-010
  8. IF candidate.effective_from - publication_request_date < lead_time_days AND emergency route not approved
       THEN RAISE PSC-E-028
  9. IF publication_request_date inside freeze window AND emergency route not approved
       THEN RAISE PSC-E-028
 10. IF prior IS PRESENT THEN SET prior.effective_to := ADD_DAYS(candidate.effective_from, -1);
       SET prior.status := Superseded; SET prior.superseded_by_version_id := candidate.version_id
 11. SET candidate.status := Published; candidate.published_at := now
 12. SET script.status := Active; script.current_published_version_id := candidate.version_id
 13. COMPUTE event payload with both version identifiers and content hash
 14. EMIT evt.ps.script.published ONCE BY version_id
 15. RETURN candidate, prior, event

ERRORS:
  - PSC-E-010 effective dates overlap or leave a gap
  - PSC-E-026 approval or statutory review missing
  - PSC-E-027 segregation-of-duties violation
  - PSC-E-028 freeze window or lead time
  - PSC-E-032 coverage or regression gate
  - PSC-E-034 dual control missing
  - PSC-E-045 impact analysis incomplete
EXAMPLE:
  Version 3 is Published and ends 2026-06-30. Version 4 is Approved with effective_from 2026-07-01.
  It is published on 2026-06-19. The lead time is 10 days → 12 days ahead, pass. The configured freeze
  window for the July run is 2026-06-20 to 2026-06-24 → publication is outside, pass. Version 3 becomes
  Superseded with effective_to 2026-06-30, version 4 becomes Published, and the event carries
  prior_version_id = v3, version_id = v4, effective_from = 2026-07-01, content_hash = H4. A second
  publication attempt for v4 returns the original event and does not create a second event.
```

## 6. End-to-End Processes

### 6.1 PSC-PROC-001 — Author, validate and test a new script

| Step | Actor | Action | Output | Control |
|---|---|---|---|---|
| 1 | Payroll Configuration Specialist | Raise a `CREATE` change request with purpose, scope, target, and proposed effective date | `ScriptChangeRequest` in `Raised` | Request number recorded; duplicate scope checked |
| 2 | Payroll Configuration Specialist | Create the script and its scope; select language version and function library | `PayrollScript` Draft and `ScriptScope` | Target validated against pay-element metadata |
| 3 | Payroll Configuration Specialist | Declare inputs, constants, variables, outputs, and declared error/warning outcomes | Complete declared contract | Every value declared; types and currencies checked |
| 4 | Payroll Configuration Specialist | Author the expression body and run validation | Validation findings and content hash | Blocking findings must be zero |
| 5 | Payroll Configuration Specialist | Create positive, negative, and boundary test cases | Test suite | At least one of each class; boundary dimensions covered |
| 6 | Payroll Operations Analyst | Execute the suite on a synthetic or approved masked dataset | Immutable test run | Pass/fail, coverage, evidence hash |
| 7 | Payroll Manager | Review coverage and test evidence; request corrections if needed | Review decision | Coverage thresholds; no failing case |
| 8 | Payroll Configuration Specialist | Submit the version for review | Version `InReview` | Validation passes; suite complete |

**Outcome:** a version ready for independent review, with complete declared contract, passing tests,
and recorded evidence. **Exception:** if the target element does not exist, the request is returned to
the requester; no script is created against an unknown target.

### 6.2 PSC-PROC-002 — Review, approve and publish a version

| Step | Actor | Action | Output | Control |
|---|---|---|---|---|
| 1 | Payroll Manager | Run impact analysis and confirm affected population, downstream scripts, reports, and dates | Impact summary and change class | Counts recorded; effective-date risks flagged; route determined |
| 2 | Independent Reviewer | Confirm business intent, scope, outputs, and test evidence | Review approval or rejection | Reviewer is not the author |
| 3 | Statutory and Compliance Reviewer | Review compliance-sensitive content against the stated rule reference | Statutory review decision | Required only for sensitive classes; reviewer independent |
| 4 | Payroll Manager | Approve the version | `Approved` status | Test gate passed; no blocking finding |
| 5 | Second Payroll Manager | Provide second approval for a high-impact change | Dual-control approval | Two independent actors |
| 6 | Payroll Manager | Publish with effective dates | `Published` status; prior version `Superseded` | Effective dates contiguous; freeze and lead time respected |
| 7 | Payroll Operations Analyst | Confirm the publication event and effective-date calendar | Event evidence; calendar entry | Event emitted once; calendar reconciled |

**Outcome:** exactly one published version per scope and date, with independent approval evidence.
**Exception:** a publication inside the freeze window requires the emergency route in
PSC-PROC-006 and is reported to the auditor.

### 6.3 PSC-PROC-003 — Calculate payroll with script-governed elements

| Step | Actor | Action | Output | Control |
|---|---|---|---|---|
| 1 | Payroll Run Operator | Start the payroll calculation for the period | Run context with evaluation date | Run belongs to an open period |
| 2 | Payroll Scripting module | Resolve the applicable published version for each script-governed element | Version and content hash per element | One version per scope and date |
| 3 | Payroll module (automated) | Submit the execution request with employee context, inputs, and idempotency key | Execution request | Required inputs and currencies present |
| 4 | Payroll Scripting module | Evaluate within limits and return outputs, warnings, or a declared error | `ScriptExecution` record and result | Version, content hash, input hash, and step count recorded |
| 5 | Payroll module (automated) | Accept the result only if status is Succeeded and the version/hash match | Pay element result with execution reference | Handoff mismatch blocks the element |
| 6 | Payroll module (automated) | Continue gross-to-net and produce the payroll journal | Payroll result and journal | Posting remains owned by payroll |
| 7 | Payroll Operations Analyst | Review the script exception summary and clear or escalate failures | Exception resolution record | No zero substitution; failed employees listed |

**Outcome:** payroll results whose script-derived elements are reproducible and traceable. **Exception:**
if the module is unavailable, script-governed elements are blocked and reported; non-script elements
continue, and the run cannot commit with unresolved script exceptions unless payroll's own policy
allows a held employee.

### 6.4 PSC-PROC-004 — Change a published script

| Step | Actor | Action | Output | Control |
|---|---|---|---|---|
| 1 | Requester | Raise a `CHANGE` request with business reason and target date | `ScriptChangeRequest` | Existing script and current version identified |
| 2 | Payroll Configuration Specialist | Clone the published version into a new Draft and make the change | New version number | Prior version unchanged; change reason recorded |
| 3 | Payroll Configuration Specialist | Update test cases for the changed behaviour and boundary conditions | Updated suite | New boundary and negative cases for the change |
| 4 | Payroll Operations Analyst | Run the full suite and a regression comparison against the baseline | Test run and regression result | Tolerance gates; largest difference identified |
| 5 | Payroll Manager | Review the impact analysis | Impact summary and risk class | Affected employees, scripts, reports, and dates |
| 6 | Independent Reviewer, Statutory Reviewer, Approvers | Complete the route required by the change class | Approval evidence | Independence and dual control where required |
| 7 | Payroll Manager | Publish before the lead-time deadline | New published version; prior superseded | Contiguous effective dates; freeze respected |
| 8 | Payroll Operations Analyst | Monitor the first live run using the new version | Post-implementation review | Differences explained; no unexplained variance |

**Outcome:** a controlled change with regression evidence and a reversible publication history.
**Exception:** an urgent change inside the freeze window follows PSC-PROC-006.

### 6.5 PSC-PROC-005 — Migrate legacy formulas and retire the source

| Step | Actor | Action | Output | Control |
|---|---|---|---|---|
| 1 | Implementation Consultant | Define the legacy-to-script mapping, including inputs, outputs, and unsupported constructs | Mapping set | Every source formula accounted for |
| 2 | Implementation Consultant | Import legacy content as Draft scripts | Draft scripts with source references | Unsupported constructs listed, not dropped |
| 3 | Payroll Configuration Specialist | Resolve each migration finding and complete the declared contract | Converted Draft versions | No unresolved blocking finding |
| 4 | Payroll Operations Analyst | Run parallel comparison over a representative population and period | Parallel comparison report | Matched, unmatched, and tolerance-breached counts |
| 5 | Payroll Manager | Approve cutover after all differences are resolved or accepted with reasons | Cutover decision | No unresolved difference |
| 6 | Payroll Manager | Publish the migrated script and run the first live period | Published version; live result | Version and hash recorded on results |
| 7 | Internal Auditor | Confirm the legacy source is retired only with the recorded decision | Retirement evidence | Source retained read-only for the retention period |

**Outcome:** legacy calculation rules are governed by the script catalog with a traceable conversion.
**Exception:** unresolved parallel differences block retirement with PSC-E-040 and keep the legacy
source authoritative.

### 6.6 PSC-PROC-006 — Emergency correction during a freeze

| Step | Actor | Action | Output | Control |
|---|---|---|---|---|
| 1 | Payroll Manager | Declare an emergency with the business impact and the payroll deadline at risk | Emergency record | Only for a payroll-blocking or incorrect-payment defect |
| 2 | Payroll Configuration Specialist | Create a new version from the current published content and apply the minimum correction | Draft version | Full validation and required test cases still apply |
| 3 | Two Payroll Managers | Provide dual-control approval within the emergency route | Two approvals | Both independent of the author |
| 4 | Statutory and Compliance Reviewer | Review immediately where the script is compliance-sensitive | Statutory review | May be retrospective only if the policy explicitly allows and records the risk |
| 5 | Payroll Manager | Publish with the emergency flag and effective date | Published version | Freeze override recorded; event carries emergency reference |
| 6 | Internal Auditor | Review the emergency within the configured post-event window | Post-event review | Missing evidence escalates to the control owner |

**Outcome:** a payroll-blocking defect is corrected without bypassing testing, independence, or
evidence. **Exception:** if dual control cannot be obtained, the emergency is refused and the payroll
deadline risk is escalated rather than accepted silently.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: the payroll module (`PYR`), whose contracts are defined locally in §7.2,
§7.3, and §7.6. Optional peers: the workforce module (`HRS`) and the currency module (`MCR`), whose
degraded modes are defined in §7.7. Every external entity used normatively has a local external entity
view in §2.2; every interface has a local contract, a stub, and conformance scenarios in §7.2, §7.3,
and §7.8; every event has a local payload in §7.4 and §7.5; and every requirement is acceptable
against the stubs in §7.7 and the scenarios in §7.8. Module IDs appear as informative identifiers
only; no requirement depends on reading another specification. Every failure returned by a peer is
described locally in business terms and mapped to this module's own errors, so an implementer needs
only this document.

| Data | This module owns | This module reads or snapshots |
|---|---|---|
| Script catalog, scopes, versions, content hashes | Yes | — |
| Declared inputs, constants, variables, outputs, outcomes | Yes | Pay-element metadata to validate targets and input names |
| Language versions, function libraries, business function definitions | Yes | — |
| Test cases, test datasets, test runs, coverage and regression evidence | Yes | Employee attributes for masked test data (optional) |
| Approvals, publication evidence, change requests | Yes | — |
| Execution records, input snapshots, outputs, warnings, errors | Yes | Run context, employee context, evaluation date, currency |
| Dependencies and impact analyses | Yes | Pay-element metadata, report linkage |
| Pay elements and their calculation behaviour | No | `PayElementView`; snapshots only |
| Payroll runs, gross-to-net, payslips, payments | No | Run context only |
| Employee master data | No | `EmployeeInputView` for test data and field validation only |
| Exchange rates | No | `ExchangeRateView` for test data and rate-typed constants only |
| Journals and account purposes | No | — (this module never posts) |

Interface inventory:

| Interface | Direction | Dependency | Owner | Purpose |
|---|---|---|---|---|
| EXT-PSC-PYR-02 | This module → PYR request; PYR → this module response | Required | PYR (metadata owner) | Read pay-element metadata for scope, contract, and output validation |
| EXT-PSC-PYR-01 | PYR → this module execution request; this module → PYR result | Required | This module (execution semantics); PYR (run context and pay-element result) | Execute a published version and hand back outputs, warnings, or a declared error |
| EXT-PSC-HRS-01 | This module → HRS request; HRS → this module response | Optional | HRS (employee data owner) | Read masked employee attributes for test data and field validation |
| EXT-PSC-MCR-01 | This module → MCR request; MCR → this module response | Optional | MCR (rate owner) | Read a rate for a rate-typed test or constant |

The interface family identifier `EXT-PSC-PYR-01` names the execution exchange with payroll. The execution
request originates in PYR because PYR owns the payroll run, and the result returns to PYR because PYR
consumes it as payroll input. The identifier is stable; the direction is stated in the interface block.

### 7.2 Required Inbound Interfaces

#### EXT-PSC-PYR-02 — Read pay-element metadata (v1.0.0)

- **Direction:** Inbound request and response (this module requests; PYR responds). This module is the
  consumer and stores only a snapshot.
- **Dependency:** Required.
- **Owner:** Payroll module (PYR) — owns pay elements, their input definitions, and their result types.
- **Purpose:** Confirm that a script targets an active pay element or validation point, that declared
  inputs exist, and that output type, scale, rounding, sign allowance, and limits match the target.
- **Trigger:** Script creation, scope change, validation, review, and immediately before publication.
- **Request:**

```json
{
  "request_id": "f0d1c0de-3a1e-4a0e-9a6f-2b7c5d9e1a44",
  "legal_entity_id": "5b1f4c2a-8d3e-4f6a-b7c1-9e0d2a4b6c88",
  "pay_group_id": "c2a7e9d4-1b6f-4c8a-9e3d-7f5a1b2c4d66",
  "element_codes": ["OT_NIGHT", "BASIC", "LOAN_DED"],
  "as_of_date": "2026-06-30",
  "requested_fields": ["result_type", "currency_bearing", "rounding_scale", "rounding_mode",
                       "allow_negative", "minimum_value", "maximum_value", "input_definitions",
                       "calculation_stages", "version", "effective_from", "effective_to", "status"]
}
```

- **Response:**

```json
{
  "request_id": "f0d1c0de-3a1e-4a0e-9a6f-2b7c5d9e1a44",
  "metadata_version": "2026-06-18",
  "as_of_date": "2026-06-30",
  "elements": [
    {
      "element_code": "OT_NIGHT",
      "name": "Night overtime",
      "element_type": "EARNING",
      "result_type": "MONEY",
      "currency_bearing": true,
      "rounding_scale": 2,
      "rounding_mode": "HALF_UP",
      "allow_negative": false,
      "minimum_value": "0.000000",
      "maximum_value": null,
      "input_definitions": [
        {"name": "gross_pay", "data_type": "MONEY", "required": true, "currency_bearing": true},
        {"name": "service_days", "data_type": "NUMERIC", "required": true, "currency_bearing": false}
      ],
      "calculation_stages": ["AMOUNT_CALCULATION"],
      "version": 7,
      "effective_from": "2026-01-01",
      "effective_to": null,
      "status": "Active"
    }
  ],
  "unavailable_codes": [
    {"element_code": "LOAN_DED", "reason": "RETIRED", "effective_to": "2026-03-31"}
  ]
}
```

- **Success result:** every requested code is returned with `status = Active` and
  `effective_from <= as_of_date`; `unavailable_codes` is empty.
- **Business errors:** PSC-E-003 unknown element; PSC-E-004 retired or not effective element;
  PSC-E-042 metadata unavailable. The response may also carry partial results when some codes resolve
  and others do not; the caller treats each unavailable code as blocking for the affected script.
- **Idempotency:** `request_id` is unique per caller; a replay returns the same response snapshot and
  changes nothing.
- **Timing:** Before validation, review, and publication. The response is valid for the configured
  metadata freshness window (PSC-CFG-016); a publication after expiry re-requests metadata.
- **Standalone stub:** A local metadata catalogue returns five deterministic elements (`BASIC`,
  `HOUSING`, `OT_NIGHT`, `LOAN_DED`, `EMPLOYER_SI`) with the same shape. It supports an unknown code
  and a retired code so every error path can be tested. The stub is a first-class development and
  acceptance facility, not a production substitute.
- **Data ownership:** This module stores the metadata snapshot used for validation and publication; it
  never writes pay elements or their definitions. PYR may change metadata after the snapshot; the
  published script's declared contract remains the evidence of what was validated.
- **Conformance scenarios:**
  1. Active element with matching type and scale → metadata returned, validation proceeds.
  2. Retired element → `unavailable_codes` contains the code with reason `RETIRED`; publication of a
     script targeting it is blocked with PSC-E-004.
  3. Unknown element → response marks the code unknown; the caller blocks with PSC-E-003.
  4. Metadata service unavailable → the caller blocks with PSC-E-042; existing published scripts still
     execute because content and contract are local.

#### 7.2.1 Optional Inbound Interfaces

#### EXT-PSC-HRS-01 — Read masked employee attributes (v1.0.0)

- **Direction:** Inbound request and response (this module requests; HRS responds).
- **Dependency:** Optional.
- **Owner:** Human Resources module (HRS).
- **Purpose:** Build masked test datasets and confirm that a declared employee field exists with the
  expected type. Production script evaluation never reads HRS directly; employee values arrive as
  declared inputs from the payroll run context.
- **Trigger:** Test dataset preparation and validation of an employee-field declaration.
- **Request:**

```json
{
  "request_id": "7a2e9c41-5d3b-4e8f-a1c6-0b9d4e2f6a31",
  "employee_ids": ["8f3c1a2b-4d5e-4f60-9a7b-1c2d3e4f5a60"],
  "as_of_date": "2026-06-30",
  "fields": ["hire_date", "termination_date", "status", "grade_code", "department_id",
             "service_start_date", "nationality_code"],
  "masking_policy": "STANDARD_IDENTIFIERS_REMOVED"
}
```

- **Response:**

```json
{
  "request_id": "7a2e9c41-5d3b-4e8f-a1c6-0b9d4e2f6a31",
  "masking_policy": "STANDARD_IDENTIFIERS_REMOVED",
  "employees": [
    {"employee_id": "8f3c1a2b-4d5e-4f60-9a7b-1c2d3e4f5a60", "hire_date": "2024-03-01",
     "termination_date": null, "status": "Active", "grade_code": "G5",
     "department_id": "2d4f6a8c-0e11-4b3d-9f5a-7c1e3b5d7a90",
     "service_start_date": "2024-03-01", "nationality_code": "**"}
  ],
  "withheld_fields": [],
  "restricted_withheld": false
}
```

- **Success result:** requested fields returned for every employee, with restricted values masked or
  withheld and each masked field stating its masking method.
- **Business errors:** PSC-E-041 restricted field without grant. A service outage produces a warning
  and a fallback to synthetic data rather than blocking authoring.
- **Idempotency:** `request_id` is unique; a replay returns the same masked response.
- **Timing:** At dataset preparation only.
- **Standalone stub:** A fixture of ten synthetic employees with the same fields, including one
  terminated employee, one on leave, and one restricted indicator.
- **Data ownership:** This module stores only the masked test dataset it has approval to use; it never
  writes HRS data.
- **Conformance scenarios:**
  1. Valid request → masked fields returned; no full identifier appears.
  2. Restricted field without grant → the field is withheld and the request is marked
     `RESTRICTED_WITHHELD`.
  3. HRS unavailable → warning returned; the test dataset falls back to synthetic values and the
     dataset records `SYNTHETIC`.

#### EXT-PSC-MCR-01 — Read a rate for test data (v1.0.0)

- **Direction:** Inbound request and response (this module requests; MCR responds).
- **Dependency:** Optional.
- **Owner:** MultiCurrency module (MCR).
- **Purpose:** Supply a rate for a rate-typed test case or a rate-typed constant; production rates are
  declared inputs and are never fetched by a script.
- **Trigger:** Test case preparation, rate-typed constant validation, and simulation setup.
- **Request:**

```json
{
  "request_id": "3b5d7f9a-1c3e-4a5b-8d7f-9e1c3a5b7d20",
  "from_currency": "AED",
  "to_currency": "USD",
  "rate_type": "SPOT",
  "effective_date": "2026-06-30"
}
```

- **Response:**

```json
{
  "request_id": "3b5d7f9a-1c3e-4a5b-8d7f-9e1c3a5b7d20",
  "from_currency": "AED",
  "to_currency": "USD",
  "rate_type": "SPOT",
  "effective_date": "2026-06-30",
  "rate": "0.272300000000",
  "status": "Approved",
  "source": "MANUAL_TEST"
}
```
- **Success result:** an approved rate with at least 12 significant digits.
- **Business errors:** PSC-E-043 rate unavailable. A missing optional rate never blocks authoring; the
  test case is marked incomplete and the manual rate table is offered.
- **Idempotency:** `request_id` is unique; replay returns the same rate snapshot.
- **Timing:** At test setup; the rate used becomes part of the test case and the input snapshot.
- **Standalone stub:** A local manual rate table with `AED→USD 0.2723`, `USD→AED 3.6725`, and
  `SAR→AED 0.9793` for `2026-06-30`, marked `MANUAL_TEST`.
- **Data ownership:** This module stores the rate on the test case; it never writes MCR rates.
- **Conformance scenarios:**
  1. Approved rate exists → returned and stored on the test case.
  2. No rate for the date → PSC-E-043; the manual table remains available.
  3. MCR unavailable → test setup continues with the manual table and the test evidence records
     `MANUAL_TEST_RATE`.

### 7.3 Provided Outbound Interfaces

#### EXT-PSC-PYR-01 — Execute a published script version and return results (v1.0.0)

- **Direction:** Inbound execution request from PYR and outbound result from this module (PYR → this
  module → PYR). This module provides the execution semantics; PYR owns the run context and the pay
  element result.
- **Dependency:** Required for production payroll calculation. Development and acceptance use the
  stub and harness in §7.7 and §7.8.
- **Owner:** This module owns script resolution, deterministic evaluation, limits, execution evidence,
  and the result contract. PYR owns the payroll run, the pay element, gross-to-net, and all posting.
- **Purpose:** Evaluate one published script version for one employee and calculation context and
  return declared outputs, warnings, or a declared business error, with the version and hashes needed
  for the payroll result to be reproducible.
- **Trigger:** A payroll calculation reaches a script-governed pay element or calculation stage; an
  authorized simulation invokes the same contract with a test run context.
- **Request:**

```json
{
  "request_id": "b41d7e2c-6f80-4a1d-9c3e-5d2b8f7a1e90",
  "idempotency_key": "RUN-2026-06|E-1001|OT_NIGHT|AMOUNT_CALCULATION",
  "run_id": "3c9a1f72-8b4d-4e21-a6c5-0d7f2e9b1a33",
  "legal_entity_id": "5b1f4c2a-8d3e-4f6a-b7c1-9e0d2a4b6c88",
  "pay_group_id": "c2a7e9d4-1b6f-4c8a-9e3d-7f5a1b2c4d66",
  "employee_id": "8f3c1a2b-4d5e-4f60-9a7b-1c2d3e4f5a60",
  "pay_element_code": "OT_NIGHT",
  "calculation_stage": "AMOUNT_CALCULATION",
  "evaluation_date": "2026-06-30",
  "period_start": "2026-06-01",
  "period_end": "2026-06-30",
  "currency": "AED",
  "jurisdiction_code": "AE",
  "language_version_code": "2026.1",
  "inputs": [
    {"name": "gross_pay", "data_type": "MONEY", "value": "3200.00", "currency": "AED"},
    {"name": "service_days", "data_type": "NUMERIC", "value": "400"}
  ],
  "requested_at": "2026-07-02T08:14:03+04:00"
}
```

- **Response (success):**

```json
{
  "request_id": "b41d7e2c-6f80-4a1d-9c3e-5d2b8f7a1e90",
  "execution_id": "e7c4a1d9-2f6b-4c80-9a3e-1d5f7b2c8e44",
  "idempotency_key": "RUN-2026-06|E-1001|OT_NIGHT|AMOUNT_CALCULATION",
  "status": "Succeeded",
  "script_version_id": "9a1c3e5f-7b2d-4f80-a6c1-3e9d5b7f2a11",
  "version_number": 3,
  "content_hash": "4f9c2a7e1b8d3c6f0a5e9d2b7c4f1a8e6d3b0c9f2a5e8d1b4c7f0a3e6d9b2c5f",
  "input_hash": "c1a8e6d3b0c9f2a5e8d1b4c7f0a3e6d9b2c5f4f9c2a7e1b8d3c6f0a5e9d2b7c4",
  "evaluation_date": "2026-06-30",
  "outputs": [
    {"name": "tier_amount", "data_type": "MONEY", "value": "116.00", "currency": "AED", "scale": 2},
    {"name": "eligibility", "data_type": "ENUM", "value": "ELIGIBLE"}
  ],
  "warnings": [],
  "error": null,
  "step_count": 9,
  "applied_limit_id": "a3e5c7b9-1d2f-4a6c-8e0b-2f4d6a8c0e11",
  "completed_at": "2026-07-02T08:14:03+04:00",
  "replay": false
}
```

- **Response (business failure):** same envelope with `status = Failed` or `Rejected`, `outputs` empty,
  and `error: {code, message, declared}`. A version-declared script error is returned with its declared
  code and `declared = true`, for example
  `{"code": "GROSS_NEGATIVE", "message": "Gross pay is negative.", "declared": true}`. A module or
  infrastructure failure uses a `PSC-E-nnn` code with `declared = false`, for example
  `{"code": "PSC-E-021", "message": "A required input is missing.", "declared": false}`.
- **Success result:** `status = Succeeded` and every declared required output present, with currency
  and scale where applicable.
- **Business errors:** PSC-E-015 no applicable version; PSC-E-016 version or script not executable;
  PSC-E-021 required input missing; PSC-E-014 cross-currency input; PSC-E-022 execution limit exceeded;
  PSC-E-036 idempotency key conflict; PSC-E-037 handoff mismatch reported by PYR when the returned
  version or hash does not match its resolved version.
- **Idempotency:** `idempotency_key` is unique and is supplied by PYR. A duplicate returns the original
  `execution_id`, outputs, status, and hashes with `replay = true`; no second execution is created. A
  duplicate key with a different input hash is rejected with PSC-E-036. A failed execution is also
  stored and is replayed as the same failure.
- **Timing:** Synchronous within the payroll calculation. The response must arrive before PYR finalizes
  the pay element; a duration-limit breach returns `Rejected` with PSC-E-022 and no partial outputs.
  PYR treats a failed or rejected result as a blocking exception for that employee, never as zero.
- **Standalone stub:** The module's acceptance harness submits a fixed set of eight requests covering
  success, missing input, cross-currency input, limit breach, declared error, duplicate replay,
  conflicting replay, and no applicable version. The harness stores responses as the contract-test
  evidence. A development-only PYR caller stub can replay the same request file without a payroll
  installation; it is not permitted to stand in for production payroll.
- **Data ownership:** This module writes only its own `ScriptExecution` evidence. It never writes
  payroll runs, pay element results, payslips, balances, or journals. PYR may store the returned
  `execution_id`, `script_version_id`, `content_hash`, and `input_hash` on its pay element result and
  must not alter the outputs.
- **Conformance scenarios:**
  1. Published version, valid inputs → `Succeeded`, output `116.00` AED, version and hash returned.
  2. Duplicate request with the same key and inputs → same `execution_id`, `replay = true`, execution
     count unchanged.
  3. Missing required input → `Rejected` with PSC-E-021 and empty outputs.
  4. Evaluation date with no applicable version → `Rejected` with PSC-E-015 and no fallback
     calculation.
  5. Execution exceeds the step limit → `Rejected` with PSC-E-022, `step_count` exceeding the limit,
     and empty outputs.

### 7.4 Published Events

Events are business facts in the past tense. The envelope is common; payloads below are the minimum
content. Consumers must tolerate unknown optional fields and must be idempotent by `event_id`.
Ordering is per `key`. A duplicate event is acknowledged and has no second business effect.

Common envelope:

```json
{
  "event_id": "uuid",
  "event": "evt.ps.<object>.<action>",
  "version": "1.0.0",
  "occurred_at": "datetime with offset",
  "producer": "PSC",
  "key": "ordering key",
  "payload": {}
}
```

Each event block below lists the event-specific fields; `event_id`, `occurred_at`, and `producer`
follow the common envelope.

#### 7.4.1 evt.ps.script.approved

```json
{
  "event": "evt.ps.script.approved",
  "version": "1.0.0",
  "trigger": "A version reaches Approved after all required review steps",
  "key": "script_id + version_id",
  "payload": {
    "script_id": "uuid",
    "version_id": "uuid",
    "version_number": "int",
    "scope_key": "string",
    "compliance_class": "STANDARD|COMPLIANCE_SENSITIVE|STATUTORY",
    "approved_by": "uuid",
    "approved_at": "datetime",
    "statutory_reviewed": "bool",
    "content_hash": "string"
  },
  "consumers": ["Internal audit", "Payroll management reporting"]
}
```

Duplicate behavior: ignored by `event_id`; if the same version is approved again, the original event is
returned and no second event is emitted. Out-of-order approval events for the same version are resolved
by `approved_at`; the earliest approval evidence remains authoritative.

#### 7.4.2 evt.ps.script.published

```json
{
  "event": "evt.ps.script.published",
  "version": "1.0.0",
  "trigger": "A version reaches Published and the prior version for its scope is superseded",
  "key": "scope_key",
  "payload": {
    "script_id": "uuid",
    "version_id": "uuid",
    "prior_version_id": "uuid or null",
    "version_number": "int",
    "scope_key": "string",
    "effective_from": "date",
    "effective_to": "date or null",
    "content_hash": "string",
    "published_by": "uuid",
    "published_at": "datetime",
    "compliance_class": "STANDARD|COMPLIANCE_SENSITIVE|STATUTORY",
    "emergency_reference": "string or null"
  },
  "consumers": ["Payroll calculation", "Internal audit", "Effective-date reporting"]
}
```

Duplicate behavior: publication is idempotent by `version_id`; a replay returns the original event and
does not supersede a second time. Out-of-order publication events for the same scope are ordered by
`effective_from`; an event with an earlier `effective_from` than the currently published version is
recorded as a late fact and raises a reconciliation exception rather than changing the applicable
version.

#### 7.4.3 evt.ps.script.superseded

```json
{
  "event": "evt.ps.script.superseded",
  "version": "1.0.0",
  "trigger": "A later version is published for the same scope",
  "key": "scope_key",
  "payload": {
    "script_id": "uuid",
    "version_id": "uuid",
    "superseded_by_version_id": "uuid",
    "effective_to": "date",
    "superseded_at": "datetime"
  },
  "consumers": ["Payroll calculation", "Internal audit"]
}
```

Duplicate behavior: no second supersession for the same pair of versions. Late supersession events are
recorded but do not reopen a closed effective period.

#### 7.4.4 evt.ps.script.retired

```json
{
  "event": "evt.ps.script.retired",
  "version": "1.0.0",
  "trigger": "A script or version is retired and may no longer execute new requests",
  "key": "script_id",
  "payload": {
    "script_id": "uuid",
    "version_id": "uuid or null",
    "retirement_date": "date",
    "reason": "string(400)",
    "retired_by": "uuid",
    "retired_at": "datetime"
  },
  "consumers": ["Payroll calculation", "Internal audit", "Script inventory reporting"]
}
```

Duplicate behavior: ignored by `event_id`; retirement is irreversible in the same major version and a
second retirement event for the same object is not emitted.

#### 7.4.5 evt.ps.execution.failed

```json
{
  "event": "evt.ps.execution.failed",
  "version": "1.0.0",
  "trigger": "An execution ends in Failed or Rejected",
  "key": "run_id + pay_element_code",
  "payload": {
    "execution_id": "uuid",
    "run_id": "uuid or null",
    "employee_id": "uuid",
    "script_version_id": "uuid",
    "version_number": "int",
    "pay_element_code": "string",
    "error_code": "string",
    "declared": "bool",
    "step_count": "int",
    "occurred_at": "datetime"
  },
  "consumers": ["Payroll operations", "Internal audit", "Execution monitoring"]
}
```

Duplicate behavior: ignored by `event_id`; a replay of the same failed execution does not emit a second
event. If the same key later succeeds under a new execution, the failure event remains as history.

### 7.5 Consumed Events

#### 7.5.1 evt.pyr.run.calculated

```json
{
  "event": "evt.pyr.run.calculated",
  "version": "1.0.0",
  "producer": "PYR",
  "trigger": "A payroll run finishes calculation",
  "key": "legal_entity_id",
  "payload": {
    "event_id": "uuid",
    "payroll_run_id": "uuid",
    "legal_entity_id": "uuid",
    "pay_group_id": "uuid",
    "period_start": "date",
    "period_end": "date",
    "evaluation_date": "date",
    "employee_count": "int",
    "gross_total": "money",
    "net_total": "money"
  }
}
```

Behavior: this module marks the run's execution records as `used in run` and records the run totals for
execution-to-version reconciliation. A duplicate `event_id` is ignored. An event for an unknown run is
stored as an orphan reference and reported for reconciliation. An out-of-order event for a run already
closed is stored as late evidence and does not change execution status.

#### 7.5.2 evt.pyr.run.reversed

```json
{
  "event": "evt.pyr.run.reversed",
  "version": "1.0.0",
  "producer": "PYR",
  "trigger": "A payroll run is reversed",
  "key": "legal_entity_id",
  "payload": {
    "event_id": "uuid",
    "payroll_run_id": "uuid",
    "legal_entity_id": "uuid",
    "reversal_journal_id": "uuid or null",
    "reason": "string(400)",
    "reversed_at": "datetime"
  }
}
```

Behavior: every `Succeeded` execution for the run becomes `Voided`; outputs and input snapshots are
retained and never deleted. A duplicate is ignored. A reversal for an unknown run creates a
reconciliation exception and does not change unrelated executions. A later `evt.pyr.run.calculated` for
the same run does not un-void executions; a re-run must use a new run identifier and new idempotency
keys.

### 7.6 General Ledger Posting Contract

#### 7.6.1 Statement of no posting

**This module never posts to the general ledger.** It does not create journal entries, journal lines,
account purposes, posting dates, periods, reversal journals, accruals, or exchange differences. It has
no chart-of-accounts dependency, no period-status dependency, no posting idempotency key, and no
reversal authority. No business event in this specification has an accounting consequence in this
module. The accounting consequence of a payroll calculation belongs to the payroll module, which
computes gross-to-net, determines its own account purposes, posts its own journal, and owns every
result that reaches a payslip, payment, liability, or ledger balance.

The module's output is a **calculation result**, not an accounting entry. The result becomes payroll
input, and only the payroll module may decide whether and how it is posted.

#### 7.6.2 Execution and result handoff to payroll

The handoff consists of the result envelope returned by EXT-PSC-PYR-01. The minimum handoff content is:

| Handoff field | Meaning | Required | Consumer use |
|---|---|---|---|
| `execution_id` | Unique execution identity | Yes | Retained on the pay element result and payslip line for traceability |
| `idempotency_key` | Request key supplied by payroll | Yes | Duplicate suppression and replay |
| `script_version_id` | Exact version evaluated | Yes | Evidence of the governed rule used |
| `version_number` | Human-readable version | Yes | Payslip and audit reporting |
| `content_hash` | Hash of the evaluated content and contract | Yes | Detects any content substitution or drift |
| `input_hash` | Hash of the input snapshot | Yes | Reproduces the calculation |
| `evaluation_date` | Date basis used for resolution and date functions | Yes | Confirms the effective version |
| `outputs[]` | Declared output name, type, value, currency, scale | Yes when succeeded | Becomes the pay element result or validation outcome |
| `warnings[]` | Declared warning code and message | Yes, may be empty | Shown to payroll operations and retained |
| `error` | Declared or undeclared business error | Yes when failed | Blocks the employee's element; never becomes zero |
| `step_count` | Business work performed | Yes | Limit evidence and monitoring |
| `applied_limit_id` | Limit that governed the execution | Yes | Proves the limit in force |
| `replay` | Whether this response repeats an earlier execution | Yes | Prevents double application |

Handoff example (the response body in §7.3, abridged to the business content):

```json
{
  "execution_id": "e7c4a1d9-2f6b-4c80-9a3e-1d5f7b2c8e44",
  "script_version_id": "9a1c3e5f-7b2d-4f80-a6c1-3e9d5b7f2a11",
  "version_number": 3,
  "content_hash": "4f9c2a7e1b8d3c6f0a5e9d2b7c4f1a8e6d3b0c9f2a5e8d1b4c7f0a3e6d9b2c5f",
  "input_hash": "c1a8e6d3b0c9f2a5e8d1b4c7f0a3e6d9b2c5f4f9c2a7e1b8d3c6f0a5e9d2b7c4",
  "evaluation_date": "2026-06-30",
  "outputs": [
    {"name": "tier_amount", "data_type": "MONEY", "value": "116.00", "currency": "AED", "scale": 2}
  ],
  "warnings": [],
  "error": null,
  "step_count": 9,
  "replay": false
}
```

#### 7.6.3 Acceptance and rejection by payroll

1. Payroll accepts a result only when `status = Succeeded`, the returned `script_version_id` equals the
   version payroll resolved for the evaluation date, and `content_hash` equals the published content
   hash for that version.
2. A result with a missing version, hash, required output, wrong currency, or `replay = true` for a new
   business calculation is rejected. The rejection is recorded as a reconciliation break, not silently
   corrected.
3. A failed or rejected execution produces no output for that employee. Payroll must hold the employee
   or the run per its own policy; it must never substitute `0.00`, the previous period's value, or a
   manually keyed estimate.
4. A warning does not block acceptance; it is retained with the result and shown to payroll operations.
5. If the handoff cannot be completed, payroll retains the request key and retries the same key. The
   module returns the original result or the original failure; no second calculation occurs.
6. Payroll records `execution_id`, `script_version_id`, `version_number`, `content_hash`, and
   `input_hash` on the pay element result and the payslip line, so an employee query or audit can
   reproduce the calculation from the retained evidence.

#### 7.6.4 Rounding, currency, reversal and period rules

- **Rounding.** The module rounds each output once at the declared output scale. Payroll must not
  re-round the same output; if payroll's own aggregation needs a different scale, it does so after
  accepting the value and records the conversion. This module does not round payroll totals.
- **Residuals.** Within one execution, the module applies the residual rule in PSC-CALC-008 only when
  the script declares multiple result lines. It never adjusts a payroll total or another pay element.
- **Currency.** Every money output names its currency and scale. The module performs no conversion
  unless the script explicitly uses a declared rate input; it has no functional-currency notion and
  never posts an exchange difference.
- **Reversal.** This module does not reverse journals. When payroll reverses a run, it emits
  `evt.pyr.run.reversed`; the module marks its executions `Voided` and retains the evidence. A
  correction is a new execution with a new key; the original is never edited.
- **Period.** This module has no accounting period and performs no period validation. It uses the
  evaluation date only for effective-date resolution and date arithmetic. A payroll period that is
  closed does not change a script result; payroll decides whether a correction run is permitted.
- **Account purposes.** This module uses none. No account purpose from any catalog is referenced by a
  script, an execution, or an event.

#### 7.6.5 What the module must never determine

The module must never determine payroll expense, liability, payable, tax, social-insurance, payment,
or bank amounts as accounting entries; must never select an account; must never choose a posting date
or period; must never create a liability or settle one; must never produce a journal number; and must
never mark a payroll run as posted or paid. Those decisions and records belong to payroll and, for the
ledger, to the general ledger.

### 7.7 Standalone and Degraded Modes

| Peer | Status | Capability lost when absent | What still works | How the actor is informed | What is retained for later completion | Production allowed |
|---|---|---|---|---|---|---|
| PYR (execution and metadata) | Required | Production payroll calculation of script-governed elements; live pay-element metadata refresh, so production publication is limited to the metadata freshness window | Catalog authoring, declared-contract validation, test suites, simulation against test datasets, dependency and impact analysis, approval, and publication while a metadata snapshot is within the configured freshness window | "Payroll is unavailable: scripts can be authored, tested, and approved, and publication is limited to the metadata freshness window. Script-governed payroll elements cannot be calculated and the run is blocked for affected employees." | Draft and published versions, validation evidence, test runs, approvals, dependency analyses, and execution requests received before the outage with their keys | **Yes** for authoring, review, approval, and publication within the metadata freshness window. **No** for production payroll execution, and **no** for publication after the metadata snapshot expires. |
| HRS (employee attributes) | Optional | Enriched masked test datasets from the workforce system; automatic validation that an employee field exists | Synthetic and imported test datasets; all test, simulation, approval, publication, and execution behaviour | "Workforce data is unavailable: test datasets use synthetic or imported values; production payroll is unaffected because employee values arrive from payroll." | Dataset schema, synthetic fixtures, masking evidence, and the list of fields that could not be validated against HRS | **Yes.** Production execution does not depend on HRS; only test-data convenience is reduced. |
| MCR (rates) | Optional | Live rate lookup for rate-typed test cases and rate-typed constants; multi-currency test coverage | Single-currency scripts; manual test rates; all validation, testing, approval, publication, and single-currency execution | "Currency rates are unavailable: manual test rates are used and multi-currency simulation is limited to configured pairs. Multi-currency production payroll requires rates as declared inputs." | Manual rate table entries with source and date; rate-typed test cases remain editable and are marked `MANUAL_TEST_RATE` | **Yes** for single-currency payroll. **No** for multi-currency production unless payroll supplies every required rate as a declared input. |

#### 7.7.1 Required-peer stub

The PYR stub is a local, deterministic implementation of EXT-PSC-PYR-02 and a caller harness for
EXT-PSC-PYR-01. It provides:

1. A metadata catalogue with `BASIC`, `HOUSING`, `OT_NIGHT`, `LOAN_DED`, and `EMPLOYER_SI`, including
   one retired element and one unknown code, so every validation branch can be exercised.
2. A request generator that submits the EXT-PSC-PYR-01 contract scenarios in §7.8 and stores the
   responses as acceptance evidence.
3. A clock-free run context: every request supplies `evaluation_date`, `run_id`, and a deterministic
   `idempotency_key`.
4. No production credentials, no real employee data, and no payroll posting. The stub is marked
   `DEVELOPMENT_ONLY` and cannot be enabled in a production profile.

#### 7.7.2 Standalone capability summary

With no peers at all, the module still provides the complete governance life cycle: catalog, scope,
declared contract, expression validation, versioning, testing, coverage, regression, simulation on
synthetic data, dependency and impact analysis, approval and segregation of duties, publication,
reporting, and audit. It cannot execute a production payroll calculation, because that requires the
payroll run context and the payroll module's acceptance of the result. This limitation is explicit and
is not hidden by a local calculation that pretends to be payroll.

### 7.8 Contract Test Scenarios

The following scenarios are the acceptance suite for the module's interfaces. Each is run against the
stub, not against a live peer. `CTS` identifiers are local test references.

| ID | Interface | Scenario | Expected result |
|---|---|---|---|
| CTS-01 | EXT-PSC-PYR-01 | Published version, valid money and numeric inputs | `Succeeded`; `tier_amount` `116.00` AED; version, content hash, and input hash present |
| CTS-02 | EXT-PSC-PYR-01 | Required input absent | `Rejected` with PSC-E-021; outputs empty; no zero substituted |
| CTS-03 | EXT-PSC-PYR-01 | Duplicate request with same key and inputs | Original `execution_id` returned with `replay = true`; execution count 1 |
| CTS-04 | EXT-PSC-PYR-01 | Same key, different input hash | `Rejected` with PSC-E-036; original execution unchanged |
| CTS-05 | EXT-PSC-PYR-01 | Evaluation date in an effective-date gap | `Rejected` with PSC-E-015; no fallback version |
| CTS-06 | EXT-PSC-PYR-01 | Step limit exceeded | `Rejected` with PSC-E-022; outputs empty; step count above limit recorded |
| CTS-07 | EXT-PSC-PYR-01 | Declared script error raised | `Failed` with the declared code and `declared = true`; outputs empty |
| CTS-08 | EXT-PSC-PYR-01 | Version retired between resolution and execution | `Rejected` with PSC-E-016; no execution output |
| CTS-09 | EXT-PSC-PYR-02 | Active element with matching type and scale | Metadata returned; validation proceeds |
| CTS-10 | EXT-PSC-PYR-02 | Retired element | `unavailable_codes` contains `RETIRED`; publication blocked with PSC-E-004 |
| CTS-11 | EXT-PSC-PYR-02 | Unknown element | Blocking finding PSC-E-003; no script version created against it |
| CTS-12 | EXT-PSC-PYR-02 | Metadata service unavailable | Blocking finding PSC-E-042; existing published scripts still execute |
| CTS-13 | EXT-PSC-HRS-01 | Valid masked request | Masked values returned; no full identifier present |
| CTS-14 | EXT-PSC-HRS-01 | Restricted field without grant | Field withheld; request marked `RESTRICTED_WITHHELD` |
| CTS-15 | EXT-PSC-HRS-01 | HRS unavailable | Warning returned; dataset falls back to synthetic and records `SYNTHETIC` |
| CTS-16 | EXT-PSC-MCR-01 | Rate found for date and type | Rate returned with 12 significant digits; stored on the test case |
| CTS-17 | EXT-PSC-MCR-01 | Rate missing | PSC-E-043; manual test table remains available |
| CTS-18 | EXT-PSC-MCR-01 | MCR unavailable | Simulation continues with `MANUAL_TEST_RATE` evidence |

## 8. Reports and Inquiries

Every report states the business question, the grain, parameters, business columns, totals,
drill-down target, typical recipients, and reconciliation purpose. Layout and chart type are out of
scope. Reports over executions contain masked employee references unless the viewer holds the
restricted-data grant; the report records the masking policy applied.

#### PSC-RPT-001 — Script inventory and ownership

- **Business question:** Which payroll rules are governed by scripts, who owns them, and what do they
  do?
- **Grain:** One row per script.
- **Parameters:** Jurisdiction, legal entity, pay group, compliance class, owner, status, tag.
- **Columns:** Script code, name, purpose, scope key, target, calculation stage, compliance class,
  owner, status, current published version, effective-from, review due date, last execution date.
- **Totals:** Count by status, compliance class, owner, and jurisdiction.
- **Drill-down:** Script detail, versions, dependencies, approvals.
- **Recipients:** Payroll Manager, Internal Auditor, Compliance Officer.
- **Reconciliation purpose:** Confirms every active rule has an owner and a published version, and that
  no rule is governed outside the catalog.

#### PSC-RPT-002 — Active versions and effective-date calendar

- **Business question:** Which version applies today, and which version changes are due in the next
  period?
- **Grain:** One row per published version and scope.
- **Parameters:** Date range, jurisdiction, legal entity, pay group, compliance class.
- **Columns:** Scope key, script, version, effective-from, effective-to, status, approved-by,
  published-by, content hash, next version and its effective date.
- **Totals:** Count of versions effective in the range; count of scopes with a change due.
- **Drill-down:** Version detail and approval evidence.
- **Recipients:** Payroll Manager, Payroll Operations Analyst, Internal Auditor.
- **Reconciliation purpose:** Detects gaps, overlaps, and versions whose effective date falls inside a
  freeze window.

#### PSC-RPT-003 — Version change and approval history

- **Business question:** Who changed what, why, when, and who approved it?
- **Grain:** One row per version event (created, submitted, rejected, approved, published, superseded,
  retired).
- **Parameters:** Script, date range, actor, event type, compliance class.
- **Columns:** Script, version, event, actor, role, timestamp, reason, policy reference, prior and new
  status.
- **Totals:** Count of events by type and actor.
- **Drill-down:** Version, approval evidence, audit record.
- **Recipients:** Internal Auditor, Payroll Manager.
- **Reconciliation purpose:** Confirms every published version has a complete, independent approval
  chain.

#### PSC-RPT-004 — Segregation-of-duties exceptions

- **Business question:** Where did the same actor satisfy steps that policy requires to be independent?
- **Grain:** One row per exception (version, step pair, actor).
- **Parameters:** Date range, jurisdiction, actor, compliance class, exception type.
- **Columns:** Version, script, step pair, actor, role, decision, timestamp, policy reference, whether
  the step was blocked or overridden, override authority.
- **Totals:** Count of exceptions by type and actor.
- **Drill-down:** Approval record and audit trail.
- **Recipients:** Internal Auditor, Security and Compliance Officer.
- **Reconciliation purpose:** Proves that no published version was self-reviewed or self-approved; an
  exception must be zero or explicitly authorized and reported.

#### PSC-RPT-005 — Test coverage summary

- **Business question:** Which versions meet the coverage and boundary gates, and which do not?
- **Grain:** One row per version with a latest test run.
- **Parameters:** Date range, script, compliance class, gate status, threshold.
- **Columns:** Script, version, latest test run, cases total/passed/failed, branch total/covered,
  branch coverage, boundary required/present, boundary coverage, thresholds, gate result, evidence
  hash.
- **Totals:** Count of versions passing and failing each gate; average coverage.
- **Drill-down:** Test run and individual test cases.
- **Recipients:** Payroll Manager, Statutory Reviewer, Internal Auditor.
- **Reconciliation purpose:** Confirms no approved version bypassed the coverage gate.

#### PSC-RPT-006 — Test run and regression results

- **Business question:** Did the candidate version change calculated amounts, and by how much?
- **Grain:** One row per test run, with an optional employee-level comparison detail.
- **Parameters:** Version, baseline version, dataset, date range, tolerance, difference threshold.
- **Columns:** Candidate version, baseline version, dataset, matched/mismatched counts, delta amount,
  delta percent, tolerance, tolerance breached, largest difference, employee or case reference.
- **Totals:** Aggregate delta amount and count of employees outside tolerance.
- **Drill-down:** Execution detail and input snapshot.
- **Recipients:** Payroll Operations Analyst, Payroll Manager, Implementation Consultant.
- **Reconciliation purpose:** Explains every difference between old and new behaviour before
  publication; unexplained differences block publication.

#### PSC-RPT-007 — Execution errors and warnings

- **Business question:** Which employees or elements failed or warned in a run, and why?
- **Grain:** One row per execution with a warning or error.
- **Parameters:** Run, date range, pay group, element, error code, warning code, status.
- **Columns:** Run, employee reference (masked unless granted), element, stage, version, status, error
  code, warning codes, step count, occurred-at.
- **Totals:** Count by error and warning code; count of affected employees.
- **Drill-down:** Execution record and input snapshot.
- **Recipients:** Payroll Operations Analyst, Payroll Manager.
- **Reconciliation purpose:** Confirms every failed execution is visible and none was silently
  converted to zero.

#### PSC-RPT-008 — Execution volume and limit breaches

- **Business question:** Which scripts are heavily used, which are slow or oversized, and where are
  limits being approached?
- **Grain:** One row per script and period, with limit-breach detail.
- **Parameters:** Date range, pay group, script, limit, breach type.
- **Columns:** Script, version, execution count, employees, average and maximum step count, average
  duration, limit, breach count, breach type, applied limit.
- **Totals:** Execution count, breach count, percentage of executions above 80% of a limit.
- **Drill-down:** Execution records for the period.
- **Recipients:** Payroll Operations Analyst, Payroll Manager.
- **Reconciliation purpose:** Identifies scripts that threaten payroll deadlines and supports a
  reviewed limit change rather than an uncontrolled one.

#### PSC-RPT-009 — Dependency and impact map

- **Business question:** What depends on this script, and what would a change affect?
- **Grain:** One row per dependency edge, with an impact summary per candidate version.
- **Parameters:** Script, version, direction (downstream/upstream), dependency type, date.
- **Columns:** From script/version, to type, to reference, resolved version, dependency type, active,
  affected pay groups, affected employees, affected reports, risk class, effective-date conflict flag.
- **Totals:** Count of downstream scripts, pay groups, employees, and reports.
- **Drill-down:** Script detail and impact analysis record.
- **Recipients:** Payroll Configuration Specialist, Payroll Manager, Internal Auditor.
- **Reconciliation purpose:** Confirms the dependency graph is complete and that every change has an
  impact analysis before approval.

#### PSC-RPT-010 — Unused, orphaned and expiring scripts

- **Business question:** Which scripts are not used, no longer have an owner or target, or are due for
  review?
- **Grain:** One row per script or version meeting an exception condition.
- **Parameters:** Inactivity days, review-due window, jurisdiction, owner.
- **Columns:** Script, version, condition (no execution, no owner, retired target, review overdue,
  retired language, no published version), last execution, days inactive, review due date, owner,
  recommended action.
- **Totals:** Count by condition and jurisdiction.
- **Drill-down:** Script detail and execution history.
- **Recipients:** Payroll Manager, Internal Auditor.
- **Reconciliation purpose:** Keeps the estate orderly and prevents an unowned or unreachable rule from
  remaining active.

#### PSC-RPT-011 — Compliance-sensitive review status

- **Business question:** Which sensitive scripts have current statutory review, and which are overdue?
- **Grain:** One row per compliance-sensitive or statutory script version.
- **Parameters:** Jurisdiction, rule reference, review date range, reviewer, status.
- **Columns:** Script, version, jurisdiction, rule reference, reviewer, last review date, next review
  date, review outcome, open findings, publication status.
- **Totals:** Count reviewed, overdue, and open-finding scripts.
- **Drill-down:** Statutory review evidence and version content.
- **Recipients:** Statutory and Compliance Reviewer, Payroll Manager, Internal Auditor.
- **Reconciliation purpose:** Confirms no sensitive rule is published or retained without current
  independent review.

#### PSC-RPT-012 — Script audit trail

- **Business question:** Who viewed, changed, approved, published, exported, or executed a script?
- **Grain:** One row per audit event.
- **Parameters:** Date range, actor, action, object type, object, jurisdiction.
- **Columns:** Timestamp, actor, role, action, object type, object identifier, before summary, after
  summary, reason, source.
- **Totals:** Count by action and actor.
- **Drill-down:** The affected script, version, execution, or approval record.
- **Recipients:** Internal Auditor, Security and Compliance Officer.
- **Reconciliation purpose:** Provides the evidence that the control environment operated; read access
  to restricted content is included.

#### PSC-RPT-013 — Legacy migration status

- **Business question:** Which legacy formulas are converted, which remain, and which have unresolved
  differences?
- **Grain:** One row per legacy formula or migration item.
- **Parameters:** Source system, mapping set, status, jurisdiction, target date.
- **Columns:** Legacy reference, source description, target script, target version, conversion status,
  unsupported constructs, parallel matched/unmatched counts, retirement decision, owner.
- **Totals:** Count converted, in progress, blocked, and retired; count of unresolved differences.
- **Drill-down:** Migration finding, script version, parallel comparison.
- **Recipients:** Implementation Consultant, Payroll Manager, Internal Auditor.
- **Reconciliation purpose:** Confirms no legacy source is retired with unresolved calculation
  differences.

#### PSC-RPT-014 — Execution-to-version reconciliation

- **Business question:** Does every script-derived payroll result point to exactly one applicable
  published version with matching hashes?
- **Grain:** One row per execution, summarised by run and element.
- **Parameters:** Run, period, pay group, element, mismatch type.
- **Columns:** Run, employee reference, element, execution, version resolved by payroll, version
  executed, content hash match, input hash present, status, mismatch type, resolution.
- **Totals:** Execution count, matched count, mismatch count, voided count.
- **Drill-down:** Execution record, version, and payroll result reference.
- **Recipients:** Payroll Operations Analyst, Internal Auditor.
- **Reconciliation purpose:** The primary control that the rule used in production is the rule that
  was approved and published. Tolerance is zero; every mismatch is investigated and resolved.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Capability pair | Rule | Rationale | Detection | Error |
|---|---|---|---|---|
| Author script content ↔ Review version | The same actor must not author and review the same version. | Independent challenge of business intent and test quality. | Route check at decision; SoD report. | PSC-E-027 |
| Author script content ↔ Approve version | The author must not approve the same version. | Approval must be independent of creation. | Route check; approval evidence. | PSC-E-027 |
| Author script content ↔ Publish version | The author must not publish the same version. | Publication is the final control point. | Route check. | PSC-E-027 |
| Reviewer ↔ Approver | The same actor must not satisfy both steps for the same version where policy requires two distinct judgements. | Prevents one person from constituting the whole control. | Route check; SoD report. | PSC-E-027 |
| First approver ↔ Second approver | High-impact changes require two different approvers. | Dual control for broad or sensitive impact. | Approval count and actor comparison. | PSC-E-034 |
| Statutory reviewer ↔ Author or Approver | The statutory reviewer must be independent of both. | Compliance judgement must not be self-certified. | Route check. | PSC-E-027 |
| Dataset preparer ↔ Dataset approver | The actor who prepares a masked dataset must not approve it. | Protects against unmasked data entering testing. | Dataset approval check. | PSC-E-027 |
| Migration importer ↔ Migration approver | The actor who imports legacy content must not approve cutover. | Independent confirmation of conversion completeness. | Change-request approval check. | PSC-E-027 |
| Execution-limit proposer ↔ Limit approver | A limit change must be approved by a different actor. | Prevents silent weakening of the control. | Limit approval evidence. | PSC-E-027 |
| Script exporter ↔ Export approver | A restricted-content export requires a second actor where policy requires it. | Protects employee data. | Export request and approval. | PSC-E-027 |

The module records every capability held by each actor and evaluates the pair at the moment of the
decision, not only at route construction. If an actor's capabilities change after a route is built, the
decision is re-checked. A blocked attempt is itself audited.

### 9.2 Approval Matrix

| Change class or route | Trigger | Required steps | Dual control | Evidence retained |
|---|---|---|---|---|
| Standard | New script or change below both high-impact thresholds, with no compliance sensitivity | Independent review → approval → publication by a different actor | No | Review and approval decisions, test run, impact summary, publication event |
| Compliance-sensitive | Script classified `COMPLIANCE_SENSITIVE` | Independent review → statutory/compliance review → approval → publication | No, unless also high-impact | All standard evidence plus jurisdiction, rule reference, reviewer, review date, findings |
| Statutory | Script classified `STATUTORY` | Independent review → statutory review → approval → publication | Yes where the affected population exceeds the configured threshold | All compliance-sensitive evidence plus the statutory rule reference and review outcome |
| High-impact | Affected employees at or above the configured threshold, downstream scripts at or above the threshold, or a change to a shared function used by sensitive scripts | Independent review → statutory review where applicable → two independent approvals → publication | Yes | All standard evidence plus impact counts and the second approval |
| Emergency | Payroll-blocking or incorrect-payment defect inside the freeze window | Two independent manager approvals → publication with emergency reference → post-event audit review | Yes | Emergency declaration, both approvals, publication event with emergency reference, post-event review |
| Limit change | Change to any execution limit | Impact statement → approval by a different actor → effective-dated activation | No, unless the limit affects a high-impact script | Old and new values, reason, approval, effective date |
| Language or library change | New, deprecated, or retired language version or function library | Business and control review → approval → effective-dated activation | Yes for retirement | Semantics summary, function determinism evidence, approval, effective date |
| Tolerance exception | A regression difference above tolerance that cannot be corrected before the payroll deadline | Justification → Payroll Manager approval → Internal Auditor notification → publication with the exception recorded | No | Difference amount and percent, reason, affected population, approval, notification, expiry |
| Restricted export | Export of execution data, datasets, or script content containing restricted fields | Request with purpose → Security and Compliance Officer approval → export | No | Object, row count, purpose, requester, approver, timestamp |

Thresholds are configuration (PSC-CFG-006, PSC-CFG-011, PSC-CFG-012, PSC-CFG-013). The default
high-impact threshold is 250 affected employees or 3 downstream scripts. The default publication lead
time is 10 calendar days. The default freeze window is 5 calendar days before the payroll calculation
start. Review due dates default to 12 months for `STANDARD` scripts and 6 months for
`COMPLIANCE_SENSITIVE` and `STATUTORY` scripts; client policy may set a shorter period.

### 9.3 Audit Trail

The following are immutable after the fact and retained as evidence:

1. Every version's content, declared contract, content hash, language version, effective dates, author,
   and change reason.
2. Every validation result, test run, coverage calculation, regression comparison, and evidence hash.
3. Every approval decision with actor, role, step, decision, timestamp, reason, and policy reference.
4. Every publication, supersession, retirement, suspension, and reinstatement with the actor and the
   event payload.
5. Every execution with its input snapshot, outputs, warnings, error, step count, applied limit,
   version, content hash, and input hash.
6. Every dataset approval with masking evidence and the approving actor.
7. Every restricted-content view, export attempt, and export approval.
8. Every change to an execution limit, language version, or function library with before and after
   values.

Audit records are readable by Internal Audit, the Security and Compliance Officer, and the Payroll
Manager within their authority. Reading restricted script content or execution evidence is itself
audited. Audit records are never edited or deleted; corrections are new records that reference the
original.

### 9.4 Reconciliation and Period Controls

| Control | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Execution-to-version reconciliation | Every payroll run and on demand | Zero | Hold the affected employee or run, re-resolve the version, re-execute with a new key, and record the resolution. |
| Effective-date integrity across the published estate | Daily and before every run | Zero gaps and zero overlaps | Block execution for the affected scope; publish a corrected version through the normal route. |
| Test evidence completeness for published versions | At publication and monthly | Zero published versions without a passing latest test run | Suspend the affected script; re-test; publish a corrected version. |
| Approval completeness and independence | At publication and monthly | Zero exceptions without recorded authorization | Report to the Internal Auditor; suspend publication authority for the affected route until resolved. |
| Coverage gate | At approval and publication | Configured branch and boundary thresholds | Block approval; complete the tests and re-run. No exception applies to a coverage shortfall. |
| Regression tolerance | At publication | Configured absolute and percentage tolerance | Block publication; correct the rule or record a tolerance exception under §9.2. |
| Execution limit configuration | Monthly and on change | No unapproved limit change | Revert to the last approved limit and investigate the change. |
| Freeze-window compliance | Every publication | Zero publications inside the freeze without emergency evidence | Report to the Internal Auditor; review the emergency evidence within the configured post-event window. |
| Script-to-pay-element reconciliation | Every run | Every script-governed element has an execution reference or a documented non-script source | Investigate the element; hold the employee until the source is proven. |

Period controls:

- **Before a payroll calculation:** the freeze window closes normal publication; the effective-date
  calendar is confirmed; the latest test evidence is checked; any suspended script is resolved.
- **During a payroll calculation:** script-governed elements resolve one published version per scope
  and date; every execution is idempotent; failures are isolated and reported.
- **After a payroll calculation:** execution-to-version reconciliation is completed; warnings and
  failures are cleared or escalated; a signed reconciliation is retained before the payroll period is
  closed.
- **Period close:** no open execution mismatch, no unapproved limit change, and no unresolved SoD
  exception for the period. A break blocks sign-off; it is never cleared by adjustment without
  evidence.
- **Reopen:** a reopened payroll period requires a new run identifier and new execution keys; prior
  execution evidence remains immutable and is marked `Voided` only through the reversal event.

### 9.5 Compliance and Retention

- **Retention is configuration, not a legal conclusion.** The default retention period is ten years for
  script versions, approvals, test evidence, execution records, and audit records. The client's legal
  and records advisers must confirm the applicable period for each jurisdiction and record it in
  PSC-CFG-014. No statement in this specification is legal or tax advice.
- **Effective-dated jurisdiction rules.** Where a script implements a jurisdiction-specific rule, the
  script version records the jurisdiction, the rule reference supplied by the client, the effective
  date, and the statutory reviewer. The module does not decide whether the rule is lawful; it evidences
  that the rule was reviewed and governed.
- **Legal hold.** A hold suspends deletion for the named scripts, versions, executions, or datasets.
  Held records remain readable and are included in audit extracts. The hold and its release are
  audited.
- **Restricted data.** Execution inputs and outputs may contain employee-level money and identifiers.
  Access is limited to actors with a business need; reports mask employee references unless the viewer
  holds the restricted-data grant. Test data is synthetic or masked.
- **Export control.** Script content, execution extracts, and test datasets may be exported only by an
  actor with export authority; restricted-content exports require the approval defined in §9.2. Every
  export records the object, row count, purpose, actor, and approval.
- **Compliance review is a control, not a certification.** A statutory reviewer's approval records that
  the script was reviewed against the stated rule reference; it does not transfer legal responsibility
  to the module or to the reviewer's role description.

### 9.6 Control Evidence by Lifecycle Step

| Lifecycle step | Evidence | Who relies on it |
|---|---|---|
| Scope definition | Scope key, target metadata snapshot, owner, compliance class | Payroll Manager, Internal Auditor |
| Validation | Validation report, content hash, blocking findings | Author, Reviewer |
| Testing | Test run, case results, coverage, regression, evidence hash | Reviewer, Approver, Internal Auditor |
| Review | Review decision, reviewer identity, timestamp, reason | Approver, Internal Auditor |
| Statutory review | Jurisdiction, rule reference, review date, findings | Compliance Officer, Internal Auditor |
| Approval | Approval decisions, independence check, policy reference | Publisher, Internal Auditor |
| Publication | Effective dates, prior version closure, event payload, content hash | Payroll Operations, Internal Auditor |
| Execution | Input snapshot, outputs, version, hashes, step count, limit | Payroll Operations, Internal Auditor |
| Supersession or retirement | Prior and successor identifiers, effective-to, reason | Payroll Operations, Internal Auditor |

---

## 10. Configuration Parameters

Configuration is business policy, not a settings screen. Each parameter states its type, default,
allowed values or range, scope, business effect, and effective timing. A change is effective-dated and
audited; a change to a limit or threshold requires the approval in §9.2.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| PSC-CFG-001 | Default language version | string(20) | `2026.1` | Any `Supported` language version | Global | Language selected for a new script version when the author does not choose one. | Immediately for new versions; existing versions keep their language. |
| PSC-CFG-002 | Allowed function libraries | list<string(40)> | `CORE_2026`, `DATE_2026` | Active libraries for the selected language version | Global, jurisdiction, or legal entity | Functions a new version may use; a function outside the list is rejected at validation. | From the effective date; existing published versions keep their library. |
| PSC-CFG-003 | Maximum execution steps | int | `10000` | 100–1,000,000 | Global, jurisdiction, legal entity, pay group, script class | Upper bound on evaluated expression steps for one execution; a breach rejects the execution. | From the effective date; in-flight executions use the limit applied at start. |
| PSC-CFG-004 | Maximum nested script calls | int | `5` | 0–20 | Global, jurisdiction | Maximum call depth from a root script; a deeper call is rejected at validation. | From the effective date. |
| PSC-CFG-005 | Maximum output lines | int | `200` | 1–5,000 | Global, jurisdiction, pay group | Maximum declared output values returned by one execution; protects payroll interfaces from oversized results. | From the effective date. |
| PSC-CFG-006 | High-impact employee threshold | int | `250` | 1–1,000,000 | Global, legal entity | Change affecting at least this many employees requires two independent approvals. | From the effective date. |
| PSC-CFG-007 | Maximum execution duration | int (seconds) | `30` | 1–600 | Global, jurisdiction, pay group | Business duration ceiling for one execution; a breach rejects the execution and reports the limit. | From the effective date. |
| PSC-CFG-008 | Maximum input values | int | `100` | 1–2,000 | Global, jurisdiction | Maximum declared inputs supplied to one execution; oversized requests are rejected. | From the effective date. |
| PSC-CFG-009 | Branch coverage threshold | decimal(5,2) percent | `90.00` | 0.00–100.00 | Global, compliance class | Minimum branch coverage for approval; a lower value blocks approval and publication. | From the effective date; applies to the latest test run after that date. |
| PSC-CFG-010 | Boundary coverage threshold | decimal(5,2) percent | `95.00` | 0.00–100.00 | Global, compliance class | Minimum boundary-case coverage for approval; a lower value blocks approval. | From the effective date. |
| PSC-CFG-011 | Publication lead time | int (calendar days) | `10` | 0–120 | Global, jurisdiction, compliance class | Minimum days between publication and effective date; a shorter interval requires the emergency route. | From the effective date. |
| PSC-CFG-012 | Freeze window | int (calendar days) | `5` | 0–30 | Global, pay group | Days before a payroll calculation during which normal publication is blocked. | From the effective date. |
| PSC-CFG-013 | High-impact downstream script threshold | int | `3` | 0–100 | Global | A change with at least this many downstream scripts is classified high-impact even when the employee count is lower. | From the effective date. |
| PSC-CFG-014 | Retention period | int (years) | `10` | 1–30 | Jurisdiction | Minimum retention for versions, approvals, test evidence, executions, and audit records; a legal hold overrides deletion. | From the effective date for records created after it; existing records keep the period in force at creation. |
| PSC-CFG-015 | Test data maximum age | int (months) | `24` | 1–60 | Global, jurisdiction | Age after which a masked production dataset expires and cannot be used for new test runs. | From the effective date. |
| PSC-CFG-016 | Metadata freshness window | int (hours) | `24` | 1–168 | Global, legal entity | Maximum age of a pay-element metadata read at publication; an older read requires a refresh. | From the effective date. |
| PSC-CFG-017 | Regression absolute tolerance | money | `1000.00` in the currency of the test dataset | 0.00–100,000,000.00 | Global, legal entity, pay group | Absolute total difference above which regression fails. | From the effective date. |
| PSC-CFG-018 | Regression percentage tolerance | decimal(9,4) percent | `0.1000` | 0.0000–100.0000 | Global, compliance class | Percentage difference above which regression fails; ignored when the baseline is zero. | From the effective date. |
| PSC-CFG-019 | Default output rounding mode | enum | `HALF_UP` | `HALF_UP`, `HALF_EVEN`, `DOWN`, `UP` | Global | Rounding mode used when an output declaration does not state one. | From the effective date; existing versions keep their declared mode. |
| PSC-CFG-020 | Deprecated function grace period | int (days) | `180` | 0–730 | Global | Period after a function's deprecation during which existing versions may still be published; after it, publication is blocked. | From the effective date. |
| PSC-CFG-021 | Production execution enabled | bool | `true` | `true`, `false` | Environment profile | When false, the module runs in standalone or development mode and refuses production payroll execution requests. | Immediately; the change is audited and requires the Security and Compliance Officer. |
| PSC-CFG-022 | Emergency post-event review window | int (calendar days) | `5` | 1–30 | Global, jurisdiction | Days after an emergency publication within which the Internal Auditor must complete the post-event review. | From the effective date. |

Configuration rules:

1. A parameter change is effective-dated and never rewrites an execution that already occurred.
2. A limit reduction applies to new executions; a limit increase also applies to new executions and is
   reported for the period in which it was approved.
3. A missing scope-specific value inherits from the next broader scope, ending at the global value.
4. A change to PSC-CFG-009, PSC-CFG-010, PSC-CFG-017, or PSC-CFG-018 requires a recorded reason
   because it changes the test gate.
5. A change to PSC-CFG-021 requires the Security and Compliance Officer and is reported as a control
   event.

## 11. Edge Cases and Error Handling

| Edge case | Expected behaviour | Error or outcome |
|---|---|---|
| Evaluation date is the last day of a version's effective period | That version applies; the next version applies from the following day. | Normal resolution |
| Evaluation date falls in a gap between versions | Execution is rejected; no fallback or previous version is used. | PSC-E-015 |
| Two published versions cover the same date | Execution is blocked; the estate is reported as inconsistent. | PSC-E-010 |
| A version is published with `effective_to` before `effective_from` | Publication is rejected; the prior version is unchanged. | PSC-E-010 |
| A script is suspended while a run is in progress | New executions for the script are rejected; executions already completed remain valid and are reported. | PSC-E-016 |
| The same execution key is retried after a timeout | The original result or original failure is returned; no second calculation. | Replay response |
| The same key is reused with different inputs | The request is rejected and the original execution is preserved. | PSC-E-036 |
| A required input is null rather than absent | Treated as missing; execution is rejected. | PSC-E-021 |
| A tier base is exactly a band boundary | It belongs to the lower band's upper bound; the next band starts at the boundary plus the smallest unit. | Normal result |
| Bands have a gap or overlap | Validation rejects the band set. | PSC-E-017 |
| A cap is lower than a floor | Validation rejects the configuration. | PSC-E-018 |
| A proration denominator is zero | Execution fails rather than dividing by zero. | PSC-E-044 |
| A computed amount is negative on a non-negative output | Execution fails; the script must handle the case or declare the sign. | PSC-E-009 |
| A money operation mixes currencies | Validation rejects the expression; execution never converts implicitly. | PSC-E-014 |
| A lookup key is missing | Execution fails with the lookup error; it never returns zero. | PSC-E-017 |
| A leap day falls in the proration period | Counted as a normal calendar day; the 2028 February period has 29 days. | Normal result |
| A month-end effective date is used | Dates are calendar dates; no banking-day adjustment is applied by this module. | Normal resolution |
| A published version is edited | The edit is blocked; a new version is required. | PSC-E-030 |
| A rolled-back version is requested | A new version number is created from the old content; the old version is not reactivated. | New version |
| A deprecated function is used within its grace period | Publication is allowed; the function is reported as deprecated. | Warning only |
| A deprecated function is used after its grace period | Publication is blocked. | PSC-E-038 |
| A retired language version is selected for a new version | Creation or publication is blocked. | PSC-E-039 |
| A test dataset expires between test and approval | Approval is blocked until a new approved dataset is used. | PSC-E-031 |
| A dataset contains an unmasked restricted value | Dataset approval and simulation are blocked. | PSC-E-033 |
| An execution reaches 80% of its step or duration limit | The execution completes and a warning is recorded for monitoring. | Warning |
| An execution reaches the step or duration limit | The execution is rejected with no outputs. | PSC-E-022 |
| Coverage equals the threshold exactly | The gate passes; no rounding-up allowance is applied. | Pass |
| Regression baseline is zero | Only the absolute tolerance applies; the percentage is reported as not applicable. | Pass or fail on absolute |
| Two publications for the same scope occur concurrently | One succeeds; the second is rejected because the prior effective period changed. | PSC-E-010 |
| Payroll metadata changes after publication | The published contract and content hash remain authoritative; a new version is required to use the change. | Normal evidence |
| Payroll is unavailable during a run | Script-governed elements are blocked and reported; non-script elements continue. | PSC-E-042 |
| A rate is unavailable for a test case | The test case is marked incomplete; the manual rate table is offered. | PSC-E-043 |
| An employee identifier appears in a test output | The output is blocked and the dataset is investigated. | PSC-E-033 |
| A restricted field is requested without a grant | The request is rejected and audited. | PSC-E-041 |
| A high-impact change has only one approval | Publication is blocked. | PSC-E-034 |
| A publication occurs inside the freeze window without emergency approval | Publication is blocked; the emergency route is required. | PSC-E-028 |
| A dependency cycle is introduced by a call | Validation blocks the version and reports the cycle path. | PSC-E-035 |
| A legacy retirement is attempted with an unresolved difference | Retirement is blocked until the difference is resolved or accepted with evidence. | PSC-E-040 |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. The payroll module owns pay elements, run context, gross-to-net, payslips, payments, and posting.
   This module owns only the governed calculation rule and its execution evidence.
2. A payroll run supplies one evaluation date per calculation and uses it consistently for every
   script-governed element in that calculation.
3. Pay elements expose enough metadata (result type, scale, rounding, sign allowance, input names) to
   validate a script contract. If they do not, the metadata interface must be extended before go-live.
4. Employee values are supplied as declared inputs; scripts never read employee master data directly.
5. The client accepts that script publication is a controlled change with an effective date and cannot
   alter an already calculated payroll period.
6. Test data is synthetic by default; masked production data is used only with approval and a recorded
   masking method.
7. A jurisdiction's statutory reviewer is a named role or an external adviser appointed by the client;
   the module records the review but does not decide who is legally competent.
8. The customer's records-retention policy and legal advice determine the final retention period;
   PSC-CFG-014 supplies the operating value.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| PSC-OQ-001 | Must the statutory reviewer be independent of the payroll function, or is an independent review within payroll sufficient? | Changes the approval matrix and the SoD pairs for sensitive scripts. | Adopt the stricter rule for `STATUTORY` scripts and the internal rule for `COMPLIANCE_SENSITIVE`; record the decision in policy. |
| PSC-OQ-002 | Should coverage thresholds vary by compliance class rather than be a single global threshold? | A single threshold may under-test sensitive scripts or over-test simple ones. | Configure separate thresholds per compliance class; default 90% branch and 95% boundary for all, with a stricter value for `STATUTORY`. |
| PSC-OQ-003 | Should execution limits apply per employee execution or aggregate across a payroll run? | A per-execution limit may still allow a run to exceed its deadline; an aggregate limit needs run-level accounting. | Keep per-execution limits as the normative control and add a monitored run-level budget as a report, not a hard block. |
| PSC-OQ-004 | Should script content export require dual approval for all scripts or only for restricted or compliance-sensitive scripts? | Balances intellectual-property protection against operational convenience. | Require single approval for standard scripts and dual approval for restricted or compliance-sensitive content. |
| PSC-OQ-005 | When a script is suspended during a run, should in-flight executions complete or be rejected? | Affects payroll continuity and the meaning of the suspension. | Allow already-accepted executions to complete and reject new ones; record the suspension boundary on the execution. |
| PSC-OQ-006 | Is a 24-hour metadata freshness window sufficient before publication in all jurisdictions? | A stale metadata snapshot could validate a contract that has already changed. | Set the default to 24 hours and allow a jurisdiction to require a fresh read immediately before publication. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

Access date for every source: **2026-12-07**. Sources informed terminology, common product concepts, and the
shape of the business rules; no source code, database schema, private interface, or vendor internal
design was used. Numeric examples are constructed for this specification and were recomputed.

| # | Source | Publisher | URL | What it informed |
|---|---|---|---|---|
| S1 | Oracle Human Resources Management Systems FastFormula User Guide | Oracle | https://docs.oracle.com/cd/E18727_01/doc.121/e14567/T1774T1776.htm | Formula inputs, constants, local variables, read-only inputs, numeric/text/date types, ROUND/TRUNC, CALL_FORMULA, RAISE_ERROR, formula validation and calculation concepts. |
| S2 | Using Oracle FastFormula for Payroll Calculations | Oracle | https://docs.oracle.com/cd/A60725_05/html/comnls/us/per/ffugax04.htm | Distinct formula purposes for input validation, skip/eligibility rules, and payroll calculation; the need to validate a formula before associating it with an element. |
| S3 | How to Configure Wage Types in SAP SuccessFactors Employee Central Payroll | SAP PRESS (Rheinwerk Publishing) | https://blog.sap-press.com/how-to-configure-wage-types-in-sap-successfactors-employee-central-payroll | Wage-type concepts: earnings/deductions, processing classes, cumulations, priority, arrears, minimum/maximum values, and the need for a documented wage-type catalog. |
| S4 | Personnel Calculation Rule XMOD | SAP (SAP Help Portal) | https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/aec84b8a15f14d458ae31ee7b10fb4a7/7a3dc2531bb9b44ce10000000a174cb4.html?locale=en-US | The concept of a personnel calculation rule as conditional payroll logic and employee grouping for reading payroll-relevant tables. |
| S5 | Enhance Integrations with Calculated Fields | Workday | https://doc.workday.com/workday-education/en-us/course-manuals/creating-and-securing-integrations/enhance-integrations-with-calculated-fields.html | Calculated fields associated with a business object, runtime resolution, standard order of operations, first-true conditional evaluation, range bands, numeric/currency/date/Boolean types, aggregation and lookup functions. |
| S6 | Salary rules | Odoo | https://www.odoo.com/documentation/20.0/applications/hr/payroll/salary_rules.html | Salary rules as ordered, conditioned calculations within a salary structure, with categories whose running totals later rules read and with sequence determining calculation order. |

Source notes:

- S1 and S2 were retrieved in full. S1 is an older release guide; it is cited for the stable concepts
  of declared inputs, local variables, read-only inputs, and deterministic functions, not for a
  currently supported product version.
- S3 was retrieved in full and is a publisher's practitioner article, not a product specification. It
  is used for terminology and for the control idea of a documented wage-type catalog.
- S4 returned only the SAP Help Portal navigation shell to the retrieval tool. The concept of a
  personnel calculation rule and employee grouping is used only as terminology; no numeric rule,
  threshold, or proprietary detail is taken from it. It should be re-verified against the current SAP
  help page before being treated as a current product statement.
- S5 was retrieved in full. Its examples are reporting-oriented; this specification uses only the
  semantic concepts of typed calculation, first-true condition, range band, and fixed order of
  operations, which are applied here to payroll calculation governance.
- S6 returned HTTP 200 but the page body did not render in the retrieval tool; the ordered-rule and
  category-total concepts are taken from the indexed page extract and should be re-verified against the
  current Odoo documentation. No Odoo code or data model was used.
- No source is a legal or tax authority. No statement in this specification is legal, tax, or
  accounting advice.

### 13.2 Derivation Notes

| Tag | Statement |
|---|---|
| S | The idea that a payroll formula declares inputs and returns values, that inputs are read-only, that local variables must be assigned before use, and that formulas are validated before use is informed by S1 and S2. |
| S | The separation of input-validation, eligibility/skip, and amount-calculation purposes is informed by S2's three formula purposes. |
| S | The numeric, text, and date type distinction, the ROUND/TRUNC distinction, and the existence of a raise-error capability are informed by S1. |
| S | The concepts of wage types, processing classes, cumulations, priority, arrears, and minimum/maximum values are informed by S3. |
| S | The concept of a personnel calculation rule as conditional payroll logic is informed by S4; no product-specific rule or threshold is reproduced. |
| S | The concepts of business-object-associated calculated fields, runtime resolution, fixed order of operations, first-true conditional evaluation, range bands, and typed numeric/currency/date/Boolean results are informed by S5. |
| S | The concept of ordered salary rules with conditions and category totals is informed by S6; no product-specific rule or localization content is reproduced. |
| D | The script catalog, scope key, one-published-version-per-date rule, and effective-date resolution are the project's own design for making a payroll rule reproducible and governable. |
| D | The declared-contract model (inputs, constants, variables, outputs, outcomes, content hash) is derived from the need to validate a script before execution and to reproduce a result years later. |
| D | The prohibition of side effects, external calls, files, networks, randomness, and clock reads is derived from the determinism and payroll-control requirements, not from any product. |
| D | The version lifecycle and the separation of author, reviewer, statutory reviewer, approver, and publisher are derived from segregation-of-duties and evidence requirements. |
| D | Branch coverage, boundary coverage, evidence hashes, regression tolerances, and the publication gate are the project's own control design; the percentages are configurable defaults, not industry standards. |
| D | The dependency graph, cycle detection, impact counts, and risk classification are derived from the need to understand a change before it affects payroll. |
| D | The execution contract, idempotency key, replay semantics, input hash, and partial-failure model are derived from payroll's need to restart and correct runs without duplicate or missing pay. |
| D | The degraded modes and the standalone capability boundary are derived from the project's independence requirement. |
| D | All numeric examples (rounding, tiers, caps, proration, coverage, regression, residual, dependency depth, impact counts) are constructed to exercise the stated rules and were recomputed for arithmetic consistency. |
| D | Retention periods, coverage thresholds, high-impact thresholds, lead times, and freeze windows are configurable business policy, not legal requirements or industry benchmarks. |

No vendor source code, database schema, private interface, or internal design document was consulted.
No legal or tax conclusion is asserted.

---

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| PSC-FR-001 | Create a script catalog entry | Must | 3.1 |
| PSC-FR-002 | Define the script scope and calculation stage | Must | 3.1 |
| PSC-FR-003 | Enforce one published version per scope and date | Must | 3.1 |
| PSC-FR-004 | Classify and assign a script | Must | 3.1 |
| PSC-FR-005 | Declare the input, constant and variable contract | Must | 3.2 |
| PSC-FR-006 | Declare outputs, result types and rounding | Must | 3.2 |
| PSC-FR-007 | Reject undeclared references, side effects and outcomes | Must | 3.2 |
| PSC-FR-008 | Type-safe scalar, money and date expressions | Must | 3.3 |
| PSC-FR-009 | Boolean, conditional and eligibility expressions | Must | 3.3 |
| PSC-FR-010 | Lookup, aggregation and tier/band expressions | Must | 3.3 |
| PSC-FR-011 | Cap, floor and rounding functions | Must | 3.3 |
| PSC-FR-012 | Raise a business error or warning | Must | 3.3 |
| PSC-FR-013 | Deterministic evaluation and fixed evaluation order | Must | 3.4 |
| PSC-FR-014 | Prohibit external, random and clock-dependent behaviour | Must | 3.4 |
| PSC-FR-015 | Define null, zero and negative handling | Must | 3.4 |
| PSC-FR-016 | Enforce execution limits and evaluation-date basis | Must | 3.4 |
| PSC-FR-017 | Version a script | Must | 3.5 |
| PSC-FR-018 | Submit a version for review | Must | 3.5 |
| PSC-FR-019 | Approve a version | Must | 3.5 |
| PSC-FR-020 | Publish a version with effective dates | Must | 3.5 |
| PSC-FR-021 | Supersede, retire and roll back versions | Must | 3.5 |
| PSC-FR-022 | Maintain test cases | Must | 3.6 |
| PSC-FR-023 | Execute the test suite and record results | Must | 3.6 |
| PSC-FR-024 | Enforce coverage and boundary-case gates | Must | 3.6 |
| PSC-FR-025 | Compare regression results between versions | Must | 3.6 |
| PSC-FR-026 | Simulate a version against masked data | Must | 3.6 |
| PSC-FR-027 | Enforce segregation of duties | Must | 3.7 |
| PSC-FR-028 | Require statutory review for compliance-sensitive scripts | Must | 3.7 |
| PSC-FR-029 | Apply dual control to high-impact changes | Must | 3.7 |
| PSC-FR-030 | Record dependencies and detect cycles | Must | 3.8 |
| PSC-FR-031 | Analyse change impact | Must | 3.8 |
| PSC-FR-032 | Execute a published version against an input snapshot | Must | 3.9 |
| PSC-FR-033 | Guarantee idempotent execution and replay | Must | 3.9 |
| PSC-FR-034 | Record version, hash and inputs on every result | Must | 3.9 |
| PSC-FR-035 | Handle execution errors, warnings and partial failure | Must | 3.9 |
| PSC-FR-036 | Import legacy formulas through a mapping | Should | 3.10 |
| PSC-FR-037 | Enforce language and function compatibility | Must | 3.10 |
| PSC-FR-038 | Run parallel comparison and retire deprecated content | Should | 3.10 |
| PSC-FR-039 | Mask test data and restrict declared inputs | Must | 3.11 |
| PSC-FR-040 | Audit script access, changes and executions | Must | 3.11 |
| PSC-FR-041 | Monitor script health and report the inventory | Should | 3.11 |

Priority summary: 38 Must, 3 Should, 0 Could, 0 Won't (this release).

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Approval route** | The ordered set of review, statutory review, approval, dual-control, and publication steps required for a version, determined by its compliance class and impact. |
| **Baseline version** | The published version against which a candidate version's regression results are compared. |
| **Boundary case** | A test case at the edge of an input or output range, such as a cap equal to the computed amount, zero, a maximum, or a leap day. |
| **Branch coverage** | The percentage of decision paths exercised by passing test cases, rounded to two decimal places. |
| **Business function** | A named, deterministic operation with fixed business semantics that a script may use, such as a tier lookup or a rounding operation. |
| **Candidate version** | A version under review or testing that is not yet published. |
| **Cap** | The upper bound applied to a calculated value before output rounding. |
| **Calculation stage** | The payroll step at which a script is evaluated: input validation, eligibility, rate derivation, amount calculation, deduction cap, employer contribution, accrual, net adjustment, or audit check. |
| **Change class** | The risk classification of a change: standard, compliance-sensitive, or high-impact. |
| **Content hash** | A deterministic digest of canonical script content, language version, and declared contract, used to prove the exact content evaluated. |
| **Declared contract** | The inputs, constants, variables, outputs, and outcomes a version declares and execution enforces. |
| **Declared input** | A named, typed value supplied at execution and read-only inside the script. |
| **Dependency graph** | The directed acyclic graph of scripts, functions, pay elements, and lookup tables that a version depends on. |
| **Determinism** | The property that the same version, inputs, evaluation date, and limits always produce the same outputs and warnings. |
| **Effective date** | The calendar date from which a published version applies; resolution uses the evaluation date, never the current clock. |
| **Emergency route** | The controlled exception that allows publication inside a freeze window with dual control and post-event review. |
| **Evaluation date** | The explicit date supplied with an execution that governs effective-date resolution and date functions. |
| **Execution** | One evaluation of one published version for one employee and calculation context. |
| **Execution handoff** | The return of a result envelope from this module to payroll, including version, hashes, outputs, warnings, and error. |
| **Execution limit** | A configured ceiling on steps, nested calls, inputs, output lines, or duration for one execution. |
| **Floor** | The lower bound applied to a calculated value before output rounding. |
| **Freeze window** | The configured period before a payroll calculation during which normal publication is blocked. |
| **Function library** | A named, versioned set of business functions allowed for a language version or country pack. |
| **High-impact change** | A change at or above the configured employee, pay-group, or downstream-script threshold, requiring dual control. |
| **Idempotency key** | The caller-supplied key that makes an execution request repeatable without creating a second business effect. |
| **Impact analysis** | The assessment of affected scopes, pay groups, employees, downstream scripts, reports, and effective dates for a change. |
| **Language version** | A versioned set of expression semantics and allowed functions that gives content a stable meaning. |
| **Masked data** | Synthetic or de-identified test data in which direct identifiers and restricted fields are removed or replaced. |
| **Output** | A declared, typed, rounded result of a script execution, with a currency rule and sign allowance. |
| **Parallel run** | A comparison of legacy and scripted results for the same population and period before cutover. |
| **Published version** | A version that completed review, statutory review where required, approval, and publication, and is effective for its scope and dates; it is immutable. |
| **Regression tolerance** | The absolute and percentage difference allowed between a baseline and a candidate version before publication is blocked. |
| **Retired version** | A version that may no longer execute new requests but whose historical results remain valid and readable. |
| **Scope key** | The canonical, immutable concatenation of jurisdiction, legal entity, pay group, target type and code, and calculation stage that determines publication uniqueness. |
| **Script** | A named, versioned, declarative payroll calculation rule governed by this module. |
| **Script version** | One definition of a script's content, declared contract, language version, effective period, and status. |
| **Side effect** | Any change outside a script's declared outputs, including writing data, calling outside the calculation, or altering another evaluation. |
| **Simulation** | Execution against a test dataset or run context without committing payroll results. |
| **Superseded version** | A previously published version whose effective period was followed by a successor for the same scope. |
| **Test dataset** | A named, approved population of synthetic or masked employee and payroll values used for tests and simulation. |
| **Test run** | The immutable evidence of one execution of a version's test suite, including coverage and regression results. |
| **Tier or band** | An ordered range with a rate or fixed amount, applied progressively or flat to a base amount. |
| **Warning** | A declared outcome that is recorded and returned without stopping the calculation. |
| **Declared script error** | A version-specific business error code declared in the script's outcome list and returned verbatim when raised; it is distinct from the module error catalog. |

## Appendix C. Standalone Build Checklist

### C.1 Owned data and configuration

- [ ] Script catalog, scopes, versions, declared contract, language versions, function libraries, and
      function definitions.
- [ ] Test cases, test datasets, test runs, coverage, regression evidence, and evidence hashes.
- [ ] Approvals, change requests, dependencies, impact analyses, execution records, and audit records.
- [ ] Configuration parameters PSC-CFG-001 to PSC-CFG-022 with effective dating and approval.
- [ ] Currency scale table and the local status vocabulary in §1.6.1.

### C.2 Stubs and test doubles

- [ ] PYR metadata stub with `BASIC`, `HOUSING`, `OT_NIGHT`, `LOAN_DED`, and `EMPLOYER_SI`; one retired
      element; one unknown code; an unavailable-service mode.
- [ ] PYR execution caller harness that submits the eight EXT-PSC-PYR-01 scenarios and stores responses.
- [ ] HRS fixture of ten synthetic employees, including terminated, on-leave, and restricted-indicator
      cases.
- [ ] MCR manual rate table with at least three pairs and a missing-rate mode.
- [ ] Clock-free run context: every request carries an explicit evaluation date and idempotency key.

### C.3 Acceptance order

1. Catalog, scope, and metadata validation (PSC-FR-001 to PSC-FR-004, EXT-PSC-PYR-02).
2. Declared contract, expression types, and prohibited behaviour (PSC-FR-005 to PSC-FR-016).
3. Version lifecycle and effective-date resolution (PSC-FR-017 to PSC-FR-021, PSC-ALG-003).
4. Test cases, coverage, regression, and simulation (PSC-FR-022 to PSC-FR-026, PSC-ALG-005).
5. Approval, segregation, statutory review, and dual control (PSC-FR-027 to PSC-FR-029).
6. Dependencies and impact analysis (PSC-FR-030, PSC-FR-031, PSC-ALG-004, PSC-ALG-007).
7. Execution, idempotency, evidence, and partial failure (PSC-FR-032 to PSC-FR-035, PSC-ALG-006).
8. Migration, compatibility, and parallel run (PSC-FR-036 to PSC-FR-038).
9. Masking, audit, and reporting (PSC-FR-039 to PSC-FR-041, PSC-RPT-001 to PSC-RPT-014).
10. Contract test scenarios CTS-01 to CTS-18 and the acceptance checks in this appendix.

### C.4 Test data

- [ ] A synthetic dataset with at least 10 employees, mixed active/terminated/on-leave status, three
      pay groups and two legal entities.
- [ ] A masked dataset with a recorded masking method and an approval by the Security and Compliance
      Officer.
- [ ] Boundary fixtures for zero, maximum, cap-equal, floor-equal, leap day, 31-day month, and
      cross-currency cases.
- [ ] A dataset that deliberately contains an unmasked restricted value for the negative test.

### C.5 Out of scope for the standalone build

- [ ] Programming-language grammar, parser, compiler, interpreter, sandbox, and hosting.
- [ ] Payroll gross-to-net, tax, social insurance, payslips, payments, and journals.
- [ ] Employee master data, pay-element ownership, and exchange-rate ownership.
- [ ] Plugin packaging, certification, installation, and upgrade.
- [ ] Legal or tax interpretation of any jurisdiction's rules.

---

## Appendix D. Platform Conformance

**Normative for implementation.** This appendix restates the project platform profile in this
module's terms. It does not change business behavior. The platform is **PostgreSQL 16+**, numeric
values are **exact decimals (Java `BigDecimal` equivalent)**, and every tenant-scoped record carries
`tenant_id` as the leading part of its keys.

### D.1 Exact decimals

- All monetary, rate, quantity, percentage, tax, and hours values are exact base-10 decimals.
- Java uses `java.math.BigDecimal`, constructed from a decimal string; comparisons use `compareTo`;
  rounding uses `setScale(scale, RoundingMode.HALF_UP)` at the module's stated rounding points.
- PostgreSQL uses `NUMERIC(p,s)`; never `money`, `real`, `double precision`, `float4`, or `float8`.
- JSON/interface payloads carry decimal strings, never JSON numbers for money.
- No `float`, `double`, `Float`, or `Double` field may represent a business numeric value.

### D.2 PostgreSQL mapping

| Logical type | PostgreSQL | Notes |
|---|---|---|
| `money` | `NUMERIC(38,12)` | Final posting rounds to currency minor units |
| `rate` | `NUMERIC(38,18)` | At least 12 significant digits |
| `decimal(p,s)` | `NUMERIC(p,s)` | Increase precision/scale if the business range requires it |
| quantity | `NUMERIC(38,12)` | Unit of measure stored separately |
| percentage/share | `NUMERIC(18,8)` | 0–100 or 0–1 as the module states |
| `uuid` / `date` / `datetime` | `UUID` / `DATE` / `TIMESTAMPTZ` | Timestamps in UTC |
| status/code | `TEXT` + `CHECK` or lookup table | No PostgreSQL enum for evolving statuses |

Physical DDL, indexes, and partitioning remain implementation concerns; this appendix fixes only the
numeric and key semantics.

### D.3 Tenancy and natural keys

**Global data in this module:** language/function-library definitions are global; scripts, versions, tests, and executions are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| Script | `(tenant_id, scope_code, script_code)` |
| ScriptVersion | `(tenant_id, script_id, version_number)` |
| ScriptTestCase | `(tenant_id, script_version_id, case_code)` |
| ScriptExecution | `(tenant_id, script_version_id, execution_id)` |

Where an entity definition in §2 says "unique per legal entity", "unique per code", or similar, the
implicit leading component is `tenant_id`; the complete key is `(tenant_id, <stated scope>, <stated
identifier>)`.

### D.4 Conformance checks

- [ ] All numerics are `BigDecimal`/`NUMERIC`; no binary floating point in code, JSON, or SQL.
- [ ] Every tenant-scoped table has `tenant_id UUID NOT NULL`.
- [ ] Primary keys are `(tenant_id, id)`.
- [ ] Every natural unique key begins with `tenant_id`.
- [ ] Every composite foreign key includes `tenant_id`; no cross-tenant reference.
- [ ] Every tenant-scoped index leads with `tenant_id`.
- [ ] Events and interfaces carry `tenant_id`.
- [ ] Two tenants can hold the same natural key without collision.
- [ ] JSON money is a decimal string, never a JSON number.


*End of specification.*
