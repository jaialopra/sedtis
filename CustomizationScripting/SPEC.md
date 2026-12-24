---
module_id: CSL
module_name: Customization Scripting
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [JUR]
  optional: [DEP, VAT, GED, PSC, UPR, SRC, MCR]
provides_to: [DEP, VAT, GED, PSC, UPR, SRC]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Customization Scripting — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial specification: governed business-rule language, declared type contract, deterministic evaluation, jurisdiction-scoped script registry, lifecycle, testing and simulation, approval and segregation of duties, execution contract, dependency and impact analysis, security, reporting, standalone harness, and configuration. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the Customization Scripting module (module
ID `CSL`). The module provides a **governed business-rule language** and a **script registry** for
customizations that are not payroll calculations: depreciation formulas, tax and regulatory
validations, document checklists, asset rules, and other non-payroll business rules.

A customization script is a governed business artefact, not a computer program. It has a named owner,
a declared purpose, a domain and business object, a jurisdiction scope, declared inputs and outputs,
a language version, a content hash, an effective period, test evidence, approval evidence, and an
execution record. This specification defines what a script may express, what it may read and return,
how it is validated, tested, approved, published, resolved by jurisdiction and date, executed on
behalf of a consumer, and traced afterwards. It defines the business semantics that any implementation
must preserve; it deliberately does not define a grammar, a parser, a compiler, a runtime, a sandbox,
a database, an API protocol, or a code-hosting model.

The module is the general customization language for the ERP estate. Payroll-specific authoring and
pay-element governance remain a separate payroll capability; this module neither owns pay elements nor
changes gross-to-net behaviour. The two capabilities may exchange a script through an optional,
locally defined contract, and neither requires the other.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| A business rule changes without a core application release | A new script version with an effective date delivers the change. |
| Rules are written in business language, not vendor code | A rule author can read and explain every published rule, and the rule's declared inputs and outputs are visible. |
| Every result is reproducible | Replaying the same version and input snapshot produces identical outputs after the declared rounding. |
| Rules cannot reach outside their declared contract | A script has no file, network, database, random, clock, or user-interface side effect and cannot read an undeclared field. |
| The right rule applies in the right place | Jurisdiction, domain, business object, legal entity, and effective date resolve to exactly one published version. |
| Customizations do not weaken control | Publication requires testing, coverage, independent review, approval, and segregation of duties. |
| Jurisdiction-specific rules are visible and reviewable | Every regulatory script names its jurisdiction, legal source, reviewer, effective dates, and review date. |
| Change is understood before it takes effect | Dependency and impact analysis identifies affected consumers, objects, jurisdictions, and prior results. |
| The script estate remains orderly | Unused, duplicated, expired, and superseded content is visible, and one published version applies per scope and date. |
| Test and simulation data protects privacy | Test data is synthetic or masked, and restricted fields are available only through an explicit grant. |

### 1.3 In Scope

1. **Language boundary and determinism.** The permitted expression domain, the prohibition of
   external I/O, network, file, database, random, and clock side effects, read-only inputs, declared
   outputs, fixed evaluation order, and bounded execution.
2. **Types and values.** Money, decimal, integer, boolean, string, date, datetime, enumeration, rate,
   list, key-value, table, row, and jurisdiction-code values, with compatibility and null rules.
3. **Expressions and statements.** Arithmetic, comparison, boolean logic, conditional branching,
   assignment, local variables and constants, bounded iteration over a declared collection, return,
   and business error or warning statements.
4. **Function library.** Numeric and rounding functions, min/max and cap/floor, depreciation helpers
   for straight line, declining balance, sum-of-years, and units of production, date and duration
   functions, lookup/tier/band functions, aggregation, table lookup, currency conversion through an
   optional currency view, jurisdiction lookup, and validation helpers.
5. **Script anatomy.** Metadata, declared inputs, constants, local variables, outputs and result
   types, declared errors and warnings, dependencies, language version, domain, object, jurisdiction,
   and effective dates.
6. **Script registry.** Registry namespaces, jurisdiction dimension, canonical codes and aliases,
   domain and object binding, effective-date resolution, one published version per scope and date,
   inheritance and override, search, and deprecation.
7. **Lifecycle and versioning.** Draft, In Review, Approved, Published, Superseded, and Retired;
   immutable published versions; clone, compare, rollback by new version; change reason; publication
   and supersession.
8. **Testing and simulation.** Test cases and expected outputs, positive, boundary, negative, and
   jurisdiction cases, coverage measurement, regression comparison, old-versus-new comparison, and
   simulation on synthetic or masked data.
9. **Approval and segregation of duties.** Author, domain reviewer, regulatory reviewer, approver, and
   publisher responsibilities; no self-approval; dual control for high-impact changes.
10. **Execution contract.** Consumer invocation, script and version resolution, input snapshot,
    outputs, errors, warnings, version and hash recording, idempotency, replay, and execution limits.
11. **Dependency and impact.** Script-to-script and function dependencies, cycle detection, affected
    consumers and objects, affected jurisdictions, prior executions, and change impact.
12. **Security, data protection, reporting, and standalone operation.** Declared data access, masked
    simulation data, audit evidence, registry and execution reporting, and an authoring and test
    harness that works without any production consumer.

### 1.4 Out of Scope

1. **Programming-language design.** Grammar, syntax notation, tokenisation, parsing, compiler or
   interpreter design, bytecode, memory management, and language runtime internals.
2. **Technology and infrastructure.** Execution hosts, containers, scaling, scheduling, code
   repositories, version-control systems, deployment pipelines, databases, and API protocols.
3. **User-interface design.** Screen layout, navigation, editors, syntax highlighting, autocomplete,
   and visual design.
4. **Payroll calculation and pay-element governance.** Gross-to-net calculation, pay-element
   definitions, payroll run lifecycle, payslips, payroll payments, and payroll statutory reporting
   remain outside this module. A payroll-specific scripting capability may use this module only
   through the optional contract defined in §7.3.
5. **Depreciation method ownership.** Method definition, applicability, conventions, schedule
   generation, and asset register ownership belong to the depreciation and fixed-asset capabilities;
   this module supplies the formula language and execution contract they call.
6. **Regulatory content ownership.** Tax rates, thresholds, filing deadlines, document lists, and
   legal tests are not defined here; they remain effective-dated configuration or rule-pack content
   owned by the corresponding domain.
7. **General ledger posting.** This module never posts journals, never selects accounts, never
   determines account purposes, and never reverses accounting entries.
8. **Legal or tax advice.** Jurisdiction, retention, and regulatory-review statements are business
   control requirements, not legal conclusions.
9. **Performance engineering.** Throughput, latency, scalability, and availability targets are
   excluded; business execution limits are included because they protect deterministic completion and
   control runaway rules.
10. **Data migration tooling.** Bulk import of legacy formulas is a business migration activity; this
    specification defines the target semantics and evidence, not conversion utilities.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| Rule Author | Authors scripts, test cases, and change requests in a domain; cannot review, approve, or publish their own version. |
| Domain Reviewer | Reviews business intent, clarity, inputs, outputs, and test adequacy for a domain such as depreciation, tax, or document compliance. |
| Regulatory Reviewer | Reviews jurisdiction-specific scripts against the applicable legal source and evidence requirements; independent of the author and the approver. |
| Script Approver | Approves a version for publication within delegated authority; cannot approve a version they authored. |
| Publisher | Publishes approved versions, sets effective dates, supersedes prior versions, and retires content; independent of the author. |
| Test Analyst | Prepares synthetic or masked test datasets, runs test suites and simulations, and records coverage and regression evidence. |
| Consumer Operator | Invokes published scripts from a business process, monitors execution errors and warnings, and raises correction requests; does not change scripts. |
| Internal Auditor | Inspects the script estate, approvals, test evidence, execution records, and exceptions; holds read-only authority. |
| Data Steward | Sets data classification and masking policy, approves access to restricted fields, and reviews export requests. |
| Implementation Consultant | Imports existing custom rules, maps them to the declared contract, and runs parallel comparison during adoption. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| Script | A named, governed business rule with a stable identity, an owner, a domain, a business object, and one or more versions. |
| Script version | An immutable-or-draft revision of a script body and its declared contract, with effective dates and lifecycle status. |
| Script registry | The governed namespace that groups scripts of one domain and holds their identity, ownership, jurisdiction bindings, and status. |
| Scope | The combination of registry, script, jurisdiction, legal entity where applicable, and business object to which a version applies. |
| Domain | The business area of a script, for example `DEPRECIATION`, `VAT`, `EMPLOYEE_DOCUMENTS`, `REGULATORY_VALIDATION`, `ASSET`, `TAX`, or `OTHER`. |
| Business object | The named business concept a script governs, for example `AssetDepreciation`, `TaxReturn`, `EmployeeDocumentChecklist`, or `SupplierInvoiceValidation`. |
| Jurisdiction code | A code identifying the legal or regulatory geography in which a rule applies; canonical country and subdivision codes follow ISO 3166, and local or free-zone codes are permitted when defined locally. |
| Jurisdiction alias | An alternative code for the same jurisdiction, for example `UAE_AJM` for canonical code `AE-AJ`. |
| Canonical code | The single code to which all aliases of a jurisdiction resolve on a given date. |
| Effective date | The first business date on which a published version applies. |
| Published version | A version that has passed validation, testing, review, approval, and segregation-of-duties checks and is authorized for execution from its effective date. |
| Superseded | A previously published version whose effective period has ended because a later version took effect. |
| Inherited script | A published version of a script at a parent jurisdiction that applies where the child jurisdiction has no published override. |
| Override | A published version scoped to a more specific jurisdiction that deliberately replaces the inherited version. |
| Mandatory script | A script that a jurisdiction or policy requires and that cannot be replaced by a child-jurisdiction override without explicit authority. |
| Declared input | A named, typed value that the consumer supplies and the script may read; it is read-only within the script. |
| Declared output | A named, typed value the script must return when it succeeds, with a declared scale and rounding mode. |
| Input snapshot | The complete set of input names, types, values, currency codes, and source references retained with an execution. |
| Deterministic | Producing the same outputs for the same version, input snapshot, dependency versions, and as-of date. |
| Side effect | Any change outside the script's declared outputs, including writes, external calls, messages, and hidden state changes. |
| Bounded iteration | Repetition over a declared collection or numeric range whose maximum count is known before evaluation and does not exceed the configured limit. |
| Evaluation date | The explicit business date supplied by the consumer and used for effective-date resolution and date arithmetic; it is never read from a clock. |
| Execution limit | A configured maximum on steps, iterations, collection size, outputs, or elapsed business time that stops a runaway rule deterministically. |
| Tier | A marginal band structure in which each slice of an amount is evaluated at its own rate. |
| Band | A flat structure in which the whole amount is evaluated at the rate of the band into which it falls. |
| Coverage | The proportion of a script's decision branches and required boundary cases exercised by active test cases. |
| Regression | The comparison of a candidate version's outputs with a baseline version or baseline results on the same test data. |
| Simulation | Execution of a candidate version against a synthetic or masked dataset without producing a production business result. |
| Segregation of duties | The control that no single actor can author, review, approve, and publish the same version. |
| Dual control | The requirement that two independent approvers authorize a high-impact change. |
| Masked data | Data in which direct identifiers and restricted values have been removed, replaced, or generalized before use in testing. |
| Consumer | The business module or business process that invokes a published script and uses its result. |
| Content hash | A stable digest of a version's body and declared contract, used as evidence that the evaluated content is the published content. |

#### 1.6.1 Shared Conventions Locally Restated

- **Money** *(shared definition, locally restated).* A money value is
  `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. Amounts are exact decimal strings,
  never binary floating point. The currency scale is the ISO 4217 minor-unit scale unless a
  jurisdiction rule states otherwise; USD and AED have 2 minor units, JPY 0, KWD 3. Internal
  calculation precision is at least 6 decimal places, and final monetary outputs are rounded once at
  the declared output scale.
- **Rounding** *(shared definition, locally restated).* The default mode is half-up, ties away from
  zero. A script may declare half-even, down, or up for a specific output when a jurisdiction rule
  requires it, and the declaration is part of the approved contract. Rates are carried at 12 decimal
  places and are never pre-rounded before multiplication unless the rule states it.
- **Dates and periods** *(shared definition, locally restated).* A calendar date is `YYYY-MM-DD`; a
  timestamp is ISO 8601 with a UTC offset. Day counts name their convention: actual days, 30/360, or
  whole months. A period is defined by its start and end dates inclusive. The evaluation date is an
  explicit input; no rule reads "today" from a clock.
- **Rates** *(shared definition, locally restated).* A rate is quoted as **1 unit of `from_currency`
  = rate units of `to_currency`**, with a rate type and effective date. Inversion is rounded to 12
  decimal places before use and the inversion is recorded. Direct conversion rounds once, at the
  target currency's minor units.
- **Statuses** *(shared definition, locally restated).* Document status vocabulary used here is
  `Draft`, `Submitted`, `Approved`, `Cancelled`; posting statuses do not apply because this module
  never posts. Its own version and execution statuses are defined in §2.4.
- **Events.** Event names follow `evt.<module>.<object>.<action>` and are business facts in the past
  tense, versioned, and idempotent by `event_id`.
- **Account purposes.** This module uses none. It has no accounting consequence and no posting
  contract beyond the explicit statement in §7.6.

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


The module owns the script estate: registry namespaces, scripts, scopes, versions, the declared
contract, language and function libraries, test evidence, approvals, executions, dependencies, and
jurisdiction aliases. It does not own business master data, rule packs, exchange rates, assets, tax
registrations, or journals. Child declaration entities (`ScriptInput`, `ScriptOutput`,
`ScriptVariable`) have no independent lifecycle; they are created, revised, and frozen with their
`ScriptVersion`.

#### 2.1.1 ScriptRegistry

```json
{
  "name": "ScriptRegistry",
  "kind": "aggregate_root",
  "description": "A governed namespace for the scripts of one business domain.",
  "identity": ["registry_id"],
  "fields": [
    {"name": "registry_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "registry_key", "type": "string(40)", "required": true, "immutable": true,
     "description": "Business key, for example DEPRECIATION_CORE."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "domain", "type": "enum(DEPRECIATION|VAT|EMPLOYEE_DOCUMENTS|REGULATORY_VALIDATION|ASSET|TAX|OTHER)", "required": true},
    {"name": "description", "type": "string(600)", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "default_language_version", "type": "string(20)", "required": true},
    {"name": "default_jurisdiction_code", "type": "string(16)", "required": false},
    {"name": "status", "type": "enum(Active|Suspended|Retired)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "registry_key is unique across all registries.",
    "every script in the registry has the same domain as the registry.",
    "a Suspended or Retired registry accepts no new script or version."
  ]
}
```

#### 2.1.2 Script

```json
{
  "name": "Script",
  "kind": "aggregate_root",
  "description": "A named business rule with a stable identity and a governed version history.",
  "identity": ["script_id"],
  "fields": [
    {"name": "script_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "script_key", "type": "string(60)", "required": true, "immutable": true,
     "description": "Business key unique within the registry, for example DEP_SLN_MONTHLY."},
    {"name": "registry_id", "type": "ref(ScriptRegistry)", "required": true, "immutable": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "purpose", "type": "string(1000)", "required": true},
    {"name": "domain", "type": "enum(DEPRECIATION|VAT|EMPLOYEE_DOCUMENTS|REGULATORY_VALIDATION|ASSET|TAX|OTHER)", "required": true},
    {"name": "business_object", "type": "string(80)", "required": true, "immutable": true,
     "description": "Consumer business object, for example AssetDepreciation or TaxReturn."},
    {"name": "compliance_class", "type": "enum(STANDARD|REGULATORY|HIGH_IMPACT)", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Deprecated|Retired)", "required": true},
    {"name": "tags", "type": "array(string(40))", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "script_key is unique within the registry.",
    "domain equals the domain of the owning registry.",
    "a script with no published version is Draft; a script with at least one published version is Active or Deprecated.",
    "a Retired script has no Published version and accepts no new version."
  ],
  "lifecycle": "CSL-SM-002"
}
```

#### 2.1.3 ScriptScope

```json
{
  "name": "ScriptScope",
  "kind": "entity",
  "description": "The jurisdiction and legal-entity dimension in which a script version applies.",
  "identity": ["scope_id"],
  "fields": [
    {"name": "scope_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "script_id", "type": "ref(Script)", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(16)", "required": true,
     "description": "Canonical code after alias normalisation, for example AE-AJ."},
    {"name": "jurisdiction_level", "type": "enum(GLOBAL|REGION|COUNTRY|SUBDIVISION|FREE_ZONE|LEGAL_ENTITY)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": false},
    {"name": "inheritance_mode", "type": "enum(INHERIT|OVERRIDE|STANDALONE)", "required": true},
    {"name": "status", "type": "enum(Active|Suspended|Retired)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "at most one Active scope exists per script, canonical jurisdiction code, and legal entity.",
    "legal_entity_id is present only when jurisdiction_level = LEGAL_ENTITY.",
    "inheritance_mode = OVERRIDE requires a parent jurisdiction binding for the same script.",
    "a scope whose jurisdiction binding is mandatory cannot be replaced by a child override unless the override is approved under CSL-BR-018."
  ]
}
```

#### 2.1.4 ScriptVersion

```json
{
  "name": "ScriptVersion",
  "kind": "entity",
  "description": "A draft or published revision of a script body and its declared contract.",
  "identity": ["version_id"],
  "fields": [
    {"name": "version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "script_id", "type": "ref(Script)", "required": true, "immutable": true},
    {"name": "scope_id", "type": "ref(ScriptScope)", "required": true, "immutable": true},
    {"name": "version_number", "type": "int", "required": true, "immutable": true},
    {"name": "language_version", "type": "string(20)", "required": true},
    {"name": "status", "type": "enum(Draft|InReview|Approved|Published|Superseded|Retired|Rejected)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "change_reason", "type": "string(600)", "required": true},
    {"name": "body_text", "type": "string(20000)", "required": true,
     "description": "The governed business-rule text in the declared language version."},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "legal_source", "type": "string(400)", "required": false},
    {"name": "review_due_date", "type": "date", "required": false},
    {"name": "author_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "published_at", "type": "datetime", "required": false},
    {"name": "superseded_by_version_id", "type": "ref(ScriptVersion)", "required": false}
  ],
  "invariants": [
    "version_number increases monotonically within a script and is never reused.",
    "effective_to is absent or greater than or equal to effective_from.",
    "a Published version has approved_at, published_at, a content hash, and no overlapping Published version in the same scope.",
    "a Published or Superseded version is immutable; change_reason and body_text cannot be edited.",
    "status = Superseded requires superseded_by_version_id.",
    "status = Rejected carries the rejecting approval evidence and can return to Draft only through a new version.",
    "a version of a REGULATORY script, or a HIGH_IMPACT script in a regulatory domain, has a legal_source and a review_due_date before approval."
  ],
  "lifecycle": "CSL-SM-001"
}
```

#### 2.1.5 ScriptInput

```json
{
  "name": "ScriptInput",
  "kind": "entity",
  "description": "A typed, read-only value the consumer supplies to a script version.",
  "identity": ["input_id"],
  "fields": [
    {"name": "input_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "name", "type": "string(60)", "required": true, "immutable": true},
    {"name": "data_type", "type": "enum(MONEY|DECIMAL|INTEGER|BOOLEAN|STRING|DATE|DATETIME|ENUM|RATE|LIST|KEY_VALUE|TABLE|ROW|JURISDICTION_CODE)", "required": true},
    {"name": "required", "type": "bool", "required": true},
    {"name": "description", "type": "string(400)", "required": true},
    {"name": "source_path", "type": "string(200)", "required": true,
     "description": "Business field path supplied by the consumer."},
    {"name": "enum_values", "type": "array(string(60))", "required": false},
    {"name": "item_type", "type": "string(40)", "required": false},
    {"name": "currency_binding", "type": "enum(NONE|FIXED|FROM_INPUT|FUNCTIONAL)", "required": true},
    {"name": "currency_input_name", "type": "string(60)", "required": false},
    {"name": "scale", "type": "int", "required": false},
    {"name": "restriction_class", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "default_value", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "name is unique within the version.",
    "data_type = MONEY requires currency_binding in (FIXED, FROM_INPUT, FUNCTIONAL).",
    "currency_binding = FROM_INPUT requires currency_input_name to reference a declared STRING input.",
    "data_type = ENUM requires at least one enum_value.",
    "restriction_class = RESTRICTED requires a recorded Data Steward grant before a test or execution can read it."
  ]
}
```

#### 2.1.6 ScriptOutput

```json
{
  "name": "ScriptOutput",
  "kind": "entity",
  "description": "A typed value a successful script version must return.",
  "identity": ["output_id"],
  "fields": [
    {"name": "output_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "name", "type": "string(60)", "required": true, "immutable": true},
    {"name": "data_type", "type": "enum(MONEY|DECIMAL|INTEGER|BOOLEAN|STRING|DATE|DATETIME|ENUM|RATE|LIST|KEY_VALUE|TABLE|ROW|JURISDICTION_CODE)", "required": true},
    {"name": "required", "type": "bool", "required": true},
    {"name": "description", "type": "string(400)", "required": true},
    {"name": "scale", "type": "int", "required": false},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP|NONE)", "required": true},
    {"name": "currency_binding", "type": "enum(NONE|FIXED|FROM_INPUT|FUNCTIONAL)", "required": true},
    {"name": "warning_on_null", "type": "bool", "required": true}
  ],
  "invariants": [
    "name is unique within the version.",
    "data_type = MONEY requires a scale between 0 and 3 and a currency binding other than NONE.",
    "rounding_mode = NONE is permitted only for non-numeric types.",
    "every required output is assigned on every successful return path."
  ]
}
```

#### 2.1.7 ScriptVariable

```json
{
  "name": "ScriptVariable",
  "kind": "entity",
  "description": "A constant or local variable declared by a script version.",
  "identity": ["variable_id"],
  "fields": [
    {"name": "variable_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "name", "type": "string(60)", "required": true, "immutable": true},
    {"name": "data_type", "type": "enum(MONEY|DECIMAL|INTEGER|BOOLEAN|STRING|DATE|DATETIME|ENUM|RATE|LIST|KEY_VALUE|TABLE|ROW|JURISDICTION_CODE)", "required": true},
    {"name": "is_constant", "type": "bool", "required": true},
    {"name": "constant_value", "type": "string(400)", "required": false},
    {"name": "initial_value", "type": "string(400)", "required": false},
    {"name": "description", "type": "string(300)", "required": true}
  ],
  "invariants": [
    "name is unique among inputs, outputs, constants, and local variables in the version.",
    "is_constant = true requires constant_value and prohibits assignment in the body.",
    "a local variable is assigned before its first read on every path."
  ]
}
```

#### 2.1.8 ScriptFunction

```json
{
  "name": "ScriptFunction",
  "kind": "entity",
  "description": "A deterministic, side-effect-free function made available by a function library.",
  "identity": ["function_id"],
  "fields": [
    {"name": "function_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "library_id", "type": "ref(FunctionLibrary)", "required": true, "immutable": true},
    {"name": "name", "type": "string(60)", "required": true, "immutable": true},
    {"name": "category", "type": "enum(NUMERIC|ROUNDING|DEPRECIATION|DATE|LOOKUP|AGGREGATE|CURRENCY|JURISDICTION|VALIDATION)", "required": true},
    {"name": "signature", "type": "string(300)", "required": true},
    {"name": "return_type", "type": "string(60)", "required": true},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "deterministic", "type": "bool", "required": true},
    {"name": "side_effect_free", "type": "bool", "required": true},
    {"name": "introduced_in", "type": "string(20)", "required": true},
    {"name": "deprecated_in", "type": "string(20)", "required": false},
    {"name": "status", "type": "enum(Active|Deprecated|Retired)", "required": true}
  ],
  "invariants": [
    "name is unique within a library and language version.",
    "deterministic and side_effect_free are true for every function available to scripts.",
    "a Deprecated function remains executable for published versions but is unavailable to new versions after CSL-CFG-014.",
    "a Retired function cannot be referenced by a new version; existing published versions retain the pinned library version."
  ]
}
```

#### 2.1.9 FunctionLibrary

```json
{
  "name": "FunctionLibrary",
  "kind": "aggregate_root",
  "description": "A versioned set of deterministic functions available to scripts of a language version.",
  "identity": ["library_id"],
  "fields": [
    {"name": "library_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "language_version", "type": "string(20)", "required": true},
    {"name": "status", "type": "enum(Draft|Published|Deprecated|Retired)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "function_ids", "type": "array(uuid)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "a Published library is immutable.",
    "at most one Published library exists per language version and date.",
    "a library cannot reference a Retired function when it is published."
  ],
  "lifecycle": "CSL-SM-005"
}
```

#### 2.1.10 LanguageVersion

```json
{
  "name": "LanguageVersion",
  "kind": "aggregate_root",
  "description": "A governed version of the business-rule language surface and permitted features.",
  "identity": ["language_version_id"],
  "fields": [
    {"name": "language_version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version", "type": "string(20)", "required": true, "immutable": true},
    {"name": "status", "type": "enum(Draft|Published|Deprecated|Retired)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "allowed_types", "type": "array(string(30))", "required": true},
    {"name": "allowed_statements", "type": "array(string(40))", "required": true},
    {"name": "prohibited_features", "type": "array(string(80))", "required": true},
    {"name": "compatibility", "type": "enum(BACKWARD_COMPATIBLE|BREAKING)", "required": true},
    {"name": "notes", "type": "string(600)", "required": true}
  ],
  "invariants": [
    "version is unique and immutable.",
    "a Published language version is immutable.",
    "prohibited_features always include external I/O, network, file, database, random, and clock access.",
    "a script version references exactly one Published language version at publication."
  ],
  "lifecycle": "CSL-SM-005"
}
```

#### 2.1.11 ScriptTestCase

```json
{
  "name": "ScriptTestCase",
  "kind": "entity",
  "description": "A declared input and expected result used to prove a script version.",
  "identity": ["test_case_id"],
  "fields": [
    {"name": "test_case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "category", "type": "enum(POSITIVE|BOUNDARY|NEGATIVE|JURISDICTION|REGRESSION)", "required": true},
    {"name": "inputs", "type": "object", "required": true,
     "description": "Only declared input names, with typed values and currency codes."},
    {"name": "expected_outputs", "type": "object", "required": true},
    {"name": "expected_errors", "type": "array(string(20))", "required": false},
    {"name": "expected_warnings", "type": "array(string(20))", "required": false},
    {"name": "data_classification", "type": "enum(SYNTHETIC|MASKED)", "required": true},
    {"name": "status", "type": "enum(Active|Retired)", "required": true},
    {"name": "last_result", "type": "enum(NOT_RUN|PASS|FAIL|BLOCKED)", "required": true}
  ],
  "invariants": [
    "every key in inputs is a declared input of the version.",
    "every key in expected_outputs is a declared output of the version.",
    "a NEGATIVE case names at least one expected error.",
    "a BOUNDARY case sits at, immediately below, or immediately above a declared boundary.",
    "data_classification = MASKED requires masked data evidence."
  ],
  "lifecycle": "CSL-SM-006"
}
```

#### 2.1.12 ScriptTestRun

```json
{
  "name": "ScriptTestRun",
  "kind": "entity",
  "description": "The recorded result of executing a version's active test cases.",
  "identity": ["test_run_id"],
  "fields": [
    {"name": "test_run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "run_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "run_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "test_case_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "total_cases", "type": "int", "required": true},
    {"name": "passed_cases", "type": "int", "required": true},
    {"name": "failed_cases", "type": "int", "required": true},
    {"name": "blocked_cases", "type": "int", "required": true},
    {"name": "branch_coverage_percent", "type": "decimal(5,2)", "required": true},
    {"name": "boundary_coverage_percent", "type": "decimal(5,2)", "required": true},
    {"name": "verdict", "type": "enum(PASS|FAIL|BLOCKED)", "required": true},
    {"name": "results", "type": "array(object)", "required": true,
     "description": "One entry per case: test_case_id, status, actual outputs, differences, error."},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "total_cases = passed_cases + failed_cases + blocked_cases.",
    "verdict = PASS only when failed_cases = 0, blocked_cases = 0, and coverage gates are met.",
    "verdict = FAIL when failed_cases > 0; verdict = BLOCKED when blocked_cases > 0 and failed_cases = 0.",
    "coverage percentages are between 0.00 and 100.00.",
    "evidence_hash covers the version content hash, test case set, and results."
  ]
}
```

#### 2.1.13 ScriptApproval

```json
{
  "name": "ScriptApproval",
  "kind": "entity",
  "description": "One recorded decision in the review, approval, or publication chain.",
  "identity": ["approval_id"],
  "fields": [
    {"name": "approval_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "step", "type": "enum(DOMAIN_REVIEW|REGULATORY_REVIEW|APPROVAL|SECOND_APPROVAL|PUBLICATION)", "required": true},
    {"name": "actor_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "actor_role", "type": "string(80)", "required": true, "immutable": true},
    {"name": "decision", "type": "enum(APPROVED|REJECTED|ABSTAINED)", "required": true},
    {"name": "decided_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "comment", "type": "string(1000)", "required": false},
    {"name": "evidence_ref", "type": "string(200)", "required": false},
    {"name": "independence_confirmed", "type": "bool", "required": true}
  ],
  "invariants": [
    "the actor is not the author of the version.",
    "a REGULATORY_REVIEW actor is neither the author nor the approver.",
    "for a HIGH_IMPACT version, the APPROVAL actor is distinct from the DOMAIN_REVIEW actor.",
    "one decision exists per version, step, and actor.",
    "a REJECTED decision states a comment.",
    "a PUBLICATION step is recorded only for a Published version."
  ]
}
```

#### 2.1.14 ScriptExecution

```json
{
  "name": "ScriptExecution",
  "kind": "entity",
  "description": "A recorded invocation of one published version with a retained input snapshot.",
  "identity": ["execution_id"],
  "fields": [
    {"name": "execution_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "execution_key", "type": "string(120)", "required": true, "immutable": true,
     "description": "Consumer-supplied idempotency key, unique per consumer and script scope."},
    {"name": "script_id", "type": "ref(Script)", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "consumer_module", "type": "enum(DEP|VAT|GED|PSC|UPR|SRC|OTHER)", "required": true},
    {"name": "consumer_object", "type": "string(80)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": false},
    {"name": "jurisdiction_code", "type": "string(16)", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "input_snapshot", "type": "object", "required": true},
    {"name": "input_hash", "type": "string(64)", "required": true},
    {"name": "outputs", "type": "object", "required": false},
    {"name": "errors", "type": "array(object)", "required": false},
    {"name": "warnings", "type": "array(object)", "required": false},
    {"name": "status", "type": "enum(Succeeded|Failed|Rejected)", "required": true},
    {"name": "started_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "completed_at", "type": "datetime", "required": true},
    {"name": "steps_consumed", "type": "int", "required": true},
    {"name": "iterations_consumed", "type": "int", "required": true},
    {"name": "result_hash", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "execution_key is unique per consumer_module, script_id, jurisdiction_code, and legal_entity_id for the retention window.",
    "version_id references a Published or Superseded version that was effective on as_of_date.",
    "status = Succeeded requires outputs and result_hash and no errors.",
    "status = Rejected requires an error and has no outputs.",
    "a failed or rejected execution is never converted into a zero-valued result."
  ],
  "lifecycle": "CSL-SM-003"
}
```

#### 2.1.15 ScriptDependency

```json
{
  "name": "ScriptDependency",
  "kind": "entity",
  "description": "A versioned reference from a script version to another governed artefact.",
  "identity": ["dependency_id"],
  "fields": [
    {"name": "dependency_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "from_version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "to_type", "type": "enum(SCRIPT_VERSION|FUNCTION|LOOKUP_TABLE|RULE_PACK|LANGUAGE_VERSION)", "required": true},
    {"name": "to_ref", "type": "string(200)", "required": true},
    {"name": "required", "type": "bool", "required": true},
    {"name": "pinned_hash", "type": "string(64)", "required": false},
    {"name": "detected_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "status", "type": "enum(Active|Broken|Retired)", "required": true}
  ],
  "invariants": [
    "a published caller pins SCRIPT_VERSION and FUNCTION dependencies by version and hash.",
    "a published caller cannot depend on a Draft, Rejected, or Retired target.",
    "the dependency graph containing only Active dependencies is acyclic.",
    "a Broken dependency blocks publication and new execution of the caller."
  ]
}
```

#### 2.1.16 ScriptJurisdiction

```json
{
  "name": "ScriptJurisdiction",
  "kind": "entity",
  "description": "The jurisdiction binding of a script, including aliases, inheritance, and mandatory status.",
  "identity": ["binding_id"],
  "fields": [
    {"name": "binding_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "script_id", "type": "ref(Script)", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(16)", "required": true},
    {"name": "alias_codes", "type": "array(string(20))", "required": false},
    {"name": "inheritance_parent_code", "type": "string(16)", "required": false},
    {"name": "mandatory", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source", "type": "enum(JUR|LOCAL)", "required": true},
    {"name": "status", "type": "enum(Active|Suspended|Retired)", "required": true},
    {"name": "verified", "type": "bool", "required": true},
    {"name": "last_verified_date", "type": "date", "required": false}
  ],
  "invariants": [
    "at most one Active binding exists per script, canonical code, and date.",
    "jurisdiction_code is canonical after alias normalisation.",
    "every alias_code resolves to jurisdiction_code on the binding effective date.",
    "inheritance_parent_code is a strictly less specific jurisdiction in the same hierarchy.",
    "source = LOCAL requires verified = false until a reviewer confirms the code."
  ]
}
```

#### 2.1.17 JurisdictionAlias

```json
{
  "name": "JurisdictionAlias",
  "kind": "entity",
  "description": "A locally retained mapping from an alias code to a canonical jurisdiction code.",
  "identity": ["alias_id"],
  "fields": [
    {"name": "alias_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "alias_code", "type": "string(20)", "required": true, "immutable": true},
    {"name": "canonical_code", "type": "string(16)", "required": true},
    {"name": "jurisdiction_level", "type": "enum(GLOBAL|REGION|COUNTRY|SUBDIVISION|FREE_ZONE|LEGAL_ENTITY)", "required": true},
    {"name": "source", "type": "enum(JUR|LOCAL)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Deprecated)", "required": true},
    {"name": "verified", "type": "bool", "required": true},
    {"name": "last_verified_date", "type": "date", "required": false}
  ],
  "invariants": [
    "alias_code is unique per effective date.",
    "alias_code is not equal to canonical_code after normalisation.",
    "an alias maps to exactly one canonical code on a date.",
    "source = LOCAL aliases are marked verified = false until confirmed; they are not usable for regulatory publication."
  ]
}
```

#### 2.1.18 ScriptChangeRequest

```json
{
  "name": "ScriptChangeRequest",
  "kind": "aggregate_root",
  "description": "The business justification and control record for creating, changing, or retiring a script.",
  "identity": ["change_request_id"],
  "fields": [
    {"name": "change_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "script_id", "type": "ref(Script)", "required": true},
    {"name": "requested_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "change_type", "type": "enum(NEW_SCRIPT|RULE_CHANGE|DEFECT|JURISDICTION_ADAPTATION|RETIREMENT)", "required": true},
    {"name": "justification", "type": "string(1500)", "required": true},
    {"name": "target_effective_date", "type": "date", "required": false},
    {"name": "impact_id", "type": "ref(ScriptImpactAssessment)", "required": false},
    {"name": "status", "type": "enum(Open|InReview|Approved|Implemented|Rejected|Closed)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "target_effective_date is not earlier than the creation date.",
    "status = Implemented requires a linked published version.",
    "status = Rejected requires a rejection comment and cannot be reopened; a new request is required.",
    "status = Closed requires all linked versions to be published, superseded, or retired."
  ],
  "lifecycle": "CSL-SM-004"
}
```

#### 2.1.19 ScriptImpactAssessment

```json
{
  "name": "ScriptImpactAssessment",
  "kind": "entity",
  "description": "The recorded analysis of what a script change affects.",
  "identity": ["impact_id"],
  "fields": [
    {"name": "impact_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "change_request_id", "type": "ref(ScriptChangeRequest)", "required": true, "immutable": true},
    {"name": "from_version_id", "type": "ref(ScriptVersion)", "required": false},
    {"name": "to_version_id", "type": "ref(ScriptVersion)", "required": false},
    {"name": "affected_consumers", "type": "array(string(20))", "required": true},
    {"name": "affected_jurisdictions", "type": "array(string(16))", "required": true},
    {"name": "affected_business_objects", "type": "array(string(80))", "required": true},
    {"name": "prior_execution_count", "type": "int", "required": true},
    {"name": "simulation_id", "type": "ref(SimulationRun)", "required": false},
    {"name": "changed_row_count", "type": "int", "required": false},
    {"name": "risk_level", "type": "enum(LOW|MEDIUM|HIGH)", "required": true},
    {"name": "requires_dual_control", "type": "bool", "required": true},
    {"name": "assessed_by", "type": "uuid", "required": true},
    {"name": "assessed_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "risk_level = HIGH implies requires_dual_control = true.",
    "counts are non-negative.",
    "a simulation used as evidence has masked = true when data classification is not PUBLIC."
  ]
}
```

#### 2.1.20 SimulationRun

```json
{
  "name": "SimulationRun",
  "kind": "entity",
  "description": "A candidate-versus-baseline execution over test data for impact and regression evidence.",
  "identity": ["simulation_id"],
  "fields": [
    {"name": "simulation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(ScriptVersion)", "required": true, "immutable": true},
    {"name": "baseline_version_id", "type": "ref(ScriptVersion)", "required": false},
    {"name": "dataset_ref", "type": "string(200)", "required": true},
    {"name": "row_count", "type": "int", "required": true},
    {"name": "masked", "type": "bool", "required": true},
    {"name": "started_at", "type": "datetime", "required": true},
    {"name": "completed_at", "type": "datetime", "required": false},
    {"name": "compared_rows", "type": "int", "required": true},
    {"name": "changed_rows", "type": "int", "required": true},
    {"name": "max_absolute_variance", "type": "decimal(24,6)", "required": false},
    {"name": "max_relative_variance", "type": "rate", "required": false},
    {"name": "status", "type": "enum(Completed|Failed)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "compared_rows <= row_count and changed_rows <= compared_rows.",
    "variance values are non-negative.",
    "masked = true unless every row is classified PUBLIC.",
    "status = Completed requires completed_at and evidence_hash.",
    "a failed simulation produces no impact evidence and cannot support approval."
  ]
}
```

#### 2.1.21 AuditRecord

```json
{
  "name": "AuditRecord",
  "kind": "entity",
  "description": "An append-only record of a governed action on a script, version, approval, execution, or configuration.",
  "identity": ["audit_id"],
  "fields": [
    {"name": "audit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "occurred_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "actor_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "actor_role", "type": "string(80)", "required": true, "immutable": true},
    {"name": "action", "type": "string(80)", "required": true, "immutable": true},
    {"name": "object_type", "type": "string(60)", "required": true, "immutable": true},
    {"name": "object_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "before_summary", "type": "string(1000)", "required": false},
    {"name": "after_summary", "type": "string(1000)", "required": false},
    {"name": "reason", "type": "string(600)", "required": false},
    {"name": "source", "type": "enum(USER_ACTION|INTERFACE|SCHEDULE|MIGRATION)", "required": true},
    {"name": "restricted_data_accessed", "type": "bool", "required": true},
    {"name": "export_row_count", "type": "int", "required": false}
  ],
  "invariants": [
    "the record is append-only and is never edited or deleted before its retention period ends.",
    "a restricted-data access or export record identifies the grant and the row count.",
    "a correction is a new record that references the original; the original remains."
  ],
  "lifecycle": "immutable"
}
```

### 2.2 External Entity Views

The module does not own the following data. Each view states the minimum fields it relies on, the
owner, the freshness expectation, and the behavior when the data is unavailable.

#### 2.2.1 JurisdictionView

```json
{
  "name": "JurisdictionView",
  "owner": "Regulatory jurisdiction registry (external to this module)",
  "purpose": "Resolve a script's jurisdiction, hierarchy level, parent, aliases, and validity.",
  "fields": [
    {"name": "jurisdiction_code", "type": "string(16)", "required": true},
    {"name": "canonical_code", "type": "string(16)", "required": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "level", "type": "enum(GLOBAL|REGION|COUNTRY|SUBDIVISION|FREE_ZONE|LEGAL_ENTITY)", "required": true},
    {"name": "parent_code", "type": "string(16)", "required": false},
    {"name": "hierarchy_path", "type": "array(string(16))", "required": true},
    {"name": "aliases", "type": "array(string(20))", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Suspended|Deprecated|Retired)", "required": true}
  ],
  "freshness": "Read at validation and publication, and cached with a dated snapshot; an execution uses the snapshot recorded on the version and re-resolves only when the consumer requests a new execution.",
  "fallback": "If the registry is unavailable, the local jurisdiction list in §7.7 is used for authoring and testing; regulatory publication is blocked until the registry is reachable."
}
```

#### 2.2.2 RulePackView

```json
{
  "name": "RulePackView",
  "owner": "Regulatory jurisdiction registry (external to this module)",
  "purpose": "Identify the effective rule pack and legal source a jurisdiction-specific script depends on.",
  "fields": [
    {"name": "rule_pack_id", "type": "uuid", "required": true},
    {"name": "domain", "type": "string(40)", "required": true},
    {"name": "jurisdiction_code", "type": "string(16)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|InReview|Approved|Active|Suspended|Superseded|Retired)", "required": true},
    {"name": "mandatory", "type": "bool", "required": true},
    {"name": "source_citation", "type": "string(400)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "freshness": "Resolved at script validation and publication; the resolved pack version and hash are pinned on the script version.",
  "fallback": "If no pack is available, the script may still be authored against typed constants, but it cannot be published as REGULATORY."
}
```

#### 2.2.3 LegalEntityView

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master data (external to this module)",
  "purpose": "Bind a script scope to a legal entity, country, and functional currency.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read when a legal-entity scope is created or changed; the scope retains the values used.",
  "fallback": "If unavailable, legal-entity-scoped scripts can be authored and tested against a synthetic entity but cannot be published for production."
}
```

#### 2.2.4 CurrencyRateView

```json
{
  "name": "CurrencyRateView",
  "owner": "Currency and rate management (external to this module)",
  "purpose": "Supply a rate for a currency conversion function or a rate-typed test value.",
  "fields": [
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|BUDGET|CONTRACT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "status", "type": "enum(Approved|Provisional|Suspended)", "required": true}
  ],
  "freshness": "Read only at test setup or when a consumer explicitly supplies a rate reference; production scripts receive rates as declared inputs.",
  "fallback": "If unavailable, conversion functions require a declared rate input; single-currency scripts are unaffected."
}
```

#### 2.2.5 DepreciationMethodView

```json
{
  "name": "DepreciationMethodView",
  "owner": "Flexible depreciation capability (external to this module)",
  "purpose": "Supply the method context that a formula-based depreciation script serves.",
  "fields": [
    {"name": "method_id", "type": "uuid", "required": true},
    {"name": "method_version", "type": "string(20)", "required": true},
    {"name": "jurisdiction_code", "type": "string(16)", "required": true},
    {"name": "book_type", "type": "enum(BOOK|TAX|MANAGEMENT)", "required": true},
    {"name": "parameter_names", "type": "array(string(60))", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Published|Superseded|Retired)", "required": true}
  ],
  "freshness": "Read when a depreciation formula script is bound to a method; the binding records the method version.",
  "fallback": "If unavailable, the script author uses a fixture method with the same parameter names; production binding requires the method view."
}
```

#### 2.2.6 ConsumerContextView

```json
{
  "name": "ConsumerContextView",
  "owner": "The invoking consumer module (external to this module)",
  "purpose": "Identify the business transaction, legal entity, jurisdiction, and as-of date for an execution.",
  "fields": [
    {"name": "consumer_module", "type": "enum(DEP|VAT|GED|PSC|UPR|SRC|OTHER)", "required": true},
    {"name": "consumer_object", "type": "string(80)", "required": true},
    {"name": "consumer_document_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": false},
    {"name": "jurisdiction_code", "type": "string(16)", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "requested_outputs", "type": "array(string(60))", "required": false}
  ],
  "freshness": "Supplied with every execution request and stored in the input snapshot.",
  "fallback": "Without a consumer context, only authoring, validation, testing, and simulation are possible; no production execution is recorded."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| ScriptRegistry → Script | 1 : many | A script belongs to exactly one registry; a registry's domain governs all its scripts. |
| Script → ScriptScope | 1 : many | A script has one scope per jurisdiction and optional legal entity; only one is Active for a given scope key. |
| Script → ScriptVersion | 1 : many | Versions are numbered in sequence; one is Published for a given scope and date. |
| ScriptScope → ScriptVersion | 1 : many | A version belongs to exactly one scope; moving a version to another scope requires a new version. |
| ScriptVersion → ScriptInput / ScriptOutput / ScriptVariable | 1 : many | The declared contract is immutable after publication. |
| ScriptVersion → ScriptTestCase / ScriptTestRun | 1 : many | Test evidence belongs to the version it proves; a test case cannot be shared across versions. |
| ScriptVersion → ScriptApproval | 1 : many | Each review, approval, second approval, and publication decision is retained separately. |
| ScriptVersion → ScriptExecution | 1 : many | Executions reference the exact version and retain the input snapshot. |
| ScriptVersion → ScriptDependency | 1 : many | Dependencies are declared and pinned by the calling version. |
| Script → ScriptJurisdiction | 1 : many | Jurisdiction bindings carry aliases, inheritance, mandatory status, and effective dates. |
| Script → ScriptChangeRequest | 1 : many | A change request may create a new script or a new version; only implemented requests produce published content. |
| ScriptChangeRequest → ScriptImpactAssessment | 1 : 1 | A change that affects published content has exactly one current impact assessment. |
| ScriptImpactAssessment → SimulationRun | 0 : 1 | A simulation is optional for a new script and required for a HIGH-impact change to an existing rule. |
| JurisdictionAlias → ScriptJurisdiction | many : 1 by code | Alias resolution precedes scope matching; a binding names its canonical code, not its aliases. |

A script version never owns or writes business master data. Executions reference business documents by
identifier only; the consumer retains the document and the business decision. A change request does
not alter a published version; it produces a new version or a retirement record.

### 2.4 State Machines and Lifecycles

#### 2.4.1 CSL-SM-001 — ScriptVersion lifecycle

| State | Meaning |
|---|---|
| Draft | Editable version under authoring; no review or execution. |
| InReview | Submitted for domain and, where required, regulatory review; content locked for editing. |
| Approved | Review and approvals complete; eligible for publication, but not yet executable. |
| Published | Authorized and effective from its start date; executable and immutable. |
| Superseded | Previously published; a later version has taken effect; executable only for replay of historical executions. |
| Retired | Withdrawn from use; no new execution; retained as evidence. |
| Rejected | Review or approval failed; retained with reasons; no publication path. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit for review | Validation passed; declared contract complete | InReview | Review tasks raised; content hash recorded |
| InReview | Return for change | Reviewer requests changes | Draft | Review comment retained; no approval |
| InReview | Reject | Material defect or policy breach | Rejected | Rejection evidence retained; author notified |
| InReview | Complete review and approval | Required review steps and approvals satisfied; SoD satisfied | Approved | Approval evidence stored; version locked |
| Approved | Withdraw before publication | Author or owner withdraws with reason | Draft | Approval evidence marked withdrawn; no execution occurred |
| Approved | Publish | Effective dates valid; no overlap; freeze window satisfied; dependencies published | Published | Prior version becomes Superseded; event emitted |
| Published | Supersede | A later version becomes Published | Superseded | Effective end date set to day before successor start; event emitted |
| Published | Retire | Owner retires with reason; no successor required | Retired | No new execution; event emitted; replay remains available |
| Superseded | Retire | Retention policy or estate cleanup | Retired | Retained as evidence; no new execution |
| Rejected | Create replacement | New change request | Draft (new version) | New version number; rejected version retained |

#### 2.4.2 CSL-SM-002 — Script catalog lifecycle

| State | Meaning |
|---|---|
| Draft | Script identity exists but no version has been published. |
| Active | At least one version is Published or Approved for a future date. |
| Deprecated | No new versions are accepted; existing published versions continue until superseded or retired. |
| Retired | No Published version remains; the script is closed to new versions. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | First version published | Version Published | Active | Catalog status changes; registry reports include the script |
| Active | Deprecate | Owner decision with replacement plan or retirement date | Deprecated | New version creation blocked; existing versions unaffected |
| Active | Retire | All published versions Superseded or Retired | Retired | Script closed; evidence retained |
| Deprecated | Retire | All published versions Superseded or Retired | Retired | Script closed; evidence retained |
| Deprecated | Reactivate | New business need and owner approval | Active | New versions permitted again; reason recorded |

#### 2.4.3 CSL-SM-003 — ScriptExecution lifecycle

| State | Meaning |
|---|---|
| Succeeded | The script returned every required output within limits. |
| Failed | A declared business error or a limit stopped evaluation; no outputs are released. |
| Rejected | The request failed validation before evaluation, for example a missing input or a disabled consumer. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (new) | Accept execution request | Version resolved; inputs valid; consumer enabled | Succeeded or Failed | Execution record created; input snapshot and version retained |
| (new) | Reject execution request | Missing input or disabled consumer after the script was resolved | Rejected | Error retained; no outputs; no retry without correction |

A replay is not a state transition: it returns the original `Succeeded` or `Failed` result with a
`replay = true` flag in the result envelope and creates no new execution record. A repeated key with
a different input hash is rejected with CSL-E-023 without creating a record and leaves the original
unchanged. An execution record is never edited after completion. A correction is a new
execution with a new key.

#### 2.4.4 CSL-SM-004 — ScriptChangeRequest lifecycle

| State | Meaning |
|---|---|
| Open | Request raised and awaiting triage. |
| InReview | Impact, test plan, and jurisdiction review under way. |
| Approved | Change authorized to proceed; a version may be authored or published. |
| Implemented | The authorized version is published and effective or scheduled. |
| Rejected | Change refused; reason retained. |
| Closed | Implemented change is complete and no further action is required. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Open | Start review | Request complete | InReview | Reviewer assigned |
| InReview | Approve change | Impact assessed; required reviewers agree | Approved | Approval evidence stored |
| InReview | Reject change | Not justified, duplicate, or unsafe | Rejected | Reason retained; linked version not published |
| Approved | Implement | Linked version Published | Implemented | Change request linked to version |
| Implemented | Close | Post-implementation check complete | Closed | Closure evidence retained |
| Approved | Abandon | No version published and business need withdrawn | Closed | Reason recorded; no publication |

#### 2.4.5 CSL-SM-005 — Language and function library lifecycle

| State | Meaning |
|---|---|
| Draft | Language surface or library under design; not usable for publication. |
| Published | Available for new script versions; immutable. |
| Deprecated | Available for existing versions and replays; closed to new versions after a stated date. |
| Retired | Closed to new versions; existing published versions retain their pinned library for replay. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Publish | Compatibility review complete; function tests pass | Published | Library becomes selectable; version recorded |
| Published | Deprecate | Replacement library or language version available | Deprecated | New versions blocked after CSL-CFG-014 date |
| Deprecated | Retire | All dependent published versions superseded or retired, or replay support retained | Retired | Removal from authoring palette; replay retained |

#### 2.4.6 CSL-SM-006 — ScriptTestCase lifecycle

| State | Meaning |
|---|---|
| Active | Test case is part of the version's acceptance suite. |
| Retired | Test case is retained as evidence but no longer executed. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (new) | Create | Inputs and expected outputs valid | Active | Case included in the next test run |
| Active | Retire | Replacement case exists or boundary no longer applies | Retired | Evidence retained; coverage recalculated |

#### 2.4.7 Simple entity state rules

| Entity | States | Allowed transitions | Terminal state and rule |
|---|---|---|---|
| ScriptRegistry | Active, Suspended, Retired | Active ↔ Suspended; Active or Suspended → Retired | Retired is terminal; no new script or version is accepted. |
| ScriptFunction | Active, Deprecated, Retired | Active → Deprecated; Active or Deprecated → Retired | Retired is terminal; existing published versions retain the pinned function. |
| ScriptJurisdiction | Active, Suspended, Retired | Active ↔ Suspended; Active or Suspended → Retired | Retired is terminal; a retired binding cannot authorize a new publication. |
| ScriptTestRun | Recorded | No transition | Immutable once recorded; a rerun creates a new test run. |
| ScriptScope | Active, Suspended, Retired | Active ↔ Suspended; Active or Suspended → Retired | Retired is terminal; suspended scope resolves nothing until reactivated. |
| JurisdictionAlias | Active, Deprecated | Active → Deprecated | Deprecated is terminal; the alias remains readable as history but cannot be used for new publication. |
| ScriptDependency | Active, Broken, Retired | Active → Broken; Broken → Active when repinned; Active or Broken → Retired | Retired is terminal; the caller cannot be published with a retired dependency. |
| ScriptApproval | Recorded | No transition | Immutable once recorded; a correction is a new approval record. |
| ScriptImpactAssessment | Recorded | No transition | Immutable; a new assessment supersedes it as the current evidence. |
| SimulationRun | Completed, Failed | No transition | Terminal; a rerun creates a new simulation. |

### 2.5 Key Invariants

| ID | Invariant | Checked when |
|---|---|---|
| INV-01 | One version is effective per script, scope, and date; effective windows in a scope never overlap. | Publication and version resolution |
| INV-02 | Published and Superseded versions are immutable; a correction creates a new version. | Any edit attempt |
| INV-03 | Every declared input, output, variable, constant, and error code is defined before it is referenced. | Validation, review, and publication |
| INV-04 | No script version can execute without a complete declared contract and a passing test run that meets the coverage gate. | Approval |
| INV-05 | The author, domain reviewer, regulatory reviewer where required, approver, and publisher satisfy the segregation rules in §9.1. | Each approval and publication |
| INV-06 | A Published version's content hash equals the content hash recorded at approval. | Publication and execution |
| INV-07 | An execution references exactly one Published or Superseded version and the version effective on its as-of date. | Execution acceptance |
| INV-08 | An execution key and input hash pair produces at most one evaluation; a replay returns the original result. | Execution and replay |
| INV-09 | A required output is present on every successful path; a failed or rejected execution produces no output. | Validation and execution |
| INV-10 | The dependency graph of published versions is acyclic and every pinned dependency is Published. | Publication and dependency refresh |
| INV-11 | A jurisdiction alias resolves to exactly one canonical code on a date; an ambiguous or unknown code blocks publication. | Alias normalisation and scope creation |
| INV-12 | A child jurisdiction cannot override a mandatory parent script without the authority defined in CSL-BR-018. | Scope creation and publication |
| INV-13 | Restricted inputs are read only under a recorded grant and never appear unmasked in test evidence or reports. | Test setup, execution, and reporting |
| INV-14 | A script's declared outputs and errors are the only values it can return; it cannot write business data. | Validation and execution |
| INV-15 | Coverage and regression evidence used for approval refer to the exact content hash being approved. | Approval and publication |
| INV-16 | A version's effective window lies within the effective window of its Active jurisdiction binding; an expired binding cannot authorize a new publication. | Publication and resolution |

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement states one business decision. Rules,
calculations, algorithms, and interfaces are referenced by their local identifiers and are defined in
§4, §5, and §7.

### 3.1 Language Boundary and Deterministic Execution

#### CSL-FR-001 — Enforce the business-rule language boundary

- **Priority:** Must
- **Actors:** Rule Author, Domain Reviewer
- **Statement:** The module shall accept only the business-rule language surface defined in §4.1.1 and
  shall reject any construct that performs external I/O, network access, file access, database access,
  randomness, clock access, user interaction, or any other side effect.
- **Preconditions:** A Draft version exists and the language version is Published.
- **Trigger:** Authoring, import, validation, or review of a script body.
- **Inputs:** Script body, declared language version, permitted statement and function lists.
- **Outcome:** A conforming body is accepted; a non-conforming body is rejected with CSL-E-001 and
  the offending statement is identified in business terms.
- **Rules:** CSL-BR-001, CSL-BR-002, CSL-BR-008
- **Acceptance criteria:**
  1. Given a body that reads only declared inputs and returns declared outputs, when it is validated
     against language version `1.0`, then it is accepted with no prohibited-operation finding.
  2. Given a body that attempts to read a file, call a network address, generate a random value, or
     read the current clock, when it is validated, then it is rejected with CSL-E-001 and no version
     is created.
  3. Given a body that calls a function not present in the pinned function library, when it is
     validated, then it is rejected with CSL-E-011.

#### CSL-FR-002 — Restrict a script to declared inputs and outputs

- **Priority:** Must
- **Actors:** Rule Author, Consumer Operator
- **Statement:** The module shall read only values declared as inputs for the executed version and
  shall return only values declared as outputs, treating every input as read-only and every
  undeclared field reference as an error.
- **Preconditions:** The version has a complete declared contract and is Published.
- **Trigger:** Validation and execution.
- **Inputs:** Declared input values, declared outputs, consumer context.
- **Outcome:** The script evaluates against the input snapshot only; undeclared reads are rejected
  with CSL-E-001 and undeclared outputs with CSL-E-004.
- **Rules:** CSL-BR-003, CSL-BR-004
- **Interfaces:** EXT-CSL-DEP-01, EXT-CSL-VAT-01, EXT-CSL-GED-01
- **Acceptance criteria:**
  1. Given a published script declaring `net_amount` and `jurisdiction_code`, when the consumer
     supplies both and no other field, then the script returns only its declared outputs.
  2. Given a body that references `employee_salary` without declaring it, when validated, then it is
     rejected with CSL-E-001 naming the undeclared field.
  3. Given an execution request containing an extra undeclared field, when accepted, then the field
     is excluded from the input snapshot and the script cannot observe it.

#### CSL-FR-003 — Evaluate deterministically with a fixed order

- **Priority:** Must
- **Actors:** Rule Author, Test Analyst, Internal Auditor
- **Statement:** The module shall evaluate a version in a fixed, reproducible order using the
  explicit evaluation date and pinned dependency versions, and shall produce identical results for
  identical version, input snapshot, and as-of date.
- **Preconditions:** The version is valid and the dependency graph is resolved.
- **Trigger:** Test run, simulation, or production execution.
- **Inputs:** Version content hash, input snapshot, evaluation date, pinned dependencies.
- **Outcome:** Every execution records its evaluation date, version, input hash, and result hash;
  repeated evaluation is identical after declared rounding.
- **Rules:** CSL-BR-008, CSL-BR-022; CSL-ALG-002
- **Acceptance criteria:**
  1. Given the same version and input snapshot evaluated twice on the same as-of date, when both
     executions complete, then their `result_hash` values are identical.
  2. Given two executions on different as-of dates that fall in different effective windows, when
     resolved, then each execution records the version effective on its own date.
  3. Given a dependency that points to a newer version than the pinned one, when the caller executes,
     then it uses the pinned version and does not silently adopt the newer content.

#### CSL-FR-004 — Bound iteration and execution

- **Priority:** Must
- **Actors:** Rule Author, Consumer Operator
- **Statement:** The module shall permit repetition only over a declared collection or a numeric
  range whose maximum count is known before evaluation, and shall stop execution at the configured
  step, iteration, collection-size, output-count, or time limit without returning partial outputs.
- **Preconditions:** Configured limits are in force for the domain and language version.
- **Trigger:** Validation and every execution.
- **Inputs:** Declared collection sizes, loop bounds, configured limits.
- **Outcome:** A script within limits completes and records consumed steps and iterations; a script
  exceeding a limit fails with CSL-E-008, CSL-E-009, or CSL-E-010 and returns no outputs.
- **Rules:** CSL-BR-007; CSL-CALC-008
- **Acceptance criteria:**
  1. Given a script iterating over 3 components with a configured maximum of 500 items, when it
     executes, then 3 iterations are recorded and the result is returned.
  2. Given a collection of 501 components, when validation or execution runs, then it fails with
     CSL-E-008 before evaluating the 502nd item and no output is released.
  3. Given a script that would exceed the step limit, when it executes, then it fails with
     CSL-E-010 and records the step count at the limit.

### 3.2 Types and Values

#### CSL-FR-005 — Type every value and enforce compatibility

- **Priority:** Must
- **Actors:** Rule Author, Domain Reviewer
- **Statement:** The module shall require every input, output, constant, variable, collection item,
  table column, and expression result to have one declared type from the type set in §4.1.1 and shall
  reject an operation whose operand types are incompatible.
- **Preconditions:** The language version permits the declared types.
- **Trigger:** Validation, review, and execution.
- **Inputs:** Declared types and the expression graph.
- **Outcome:** A type-correct version is accepted; an incompatible operation is rejected with
  CSL-E-002 before any execution.
- **Rules:** CSL-BR-005, CSL-BR-006
- **Acceptance criteria:**
  1. Given `MONEY * RATE` assigned to a `MONEY` output, when validated, then the operation is
     accepted and the output scale is enforced.
  2. Given `DATE + MONEY`, when validated, then it is rejected with CSL-E-002 because the operand
     types are incompatible.
  3. Given an `ENUM` input without a declared value set, when validated, then it is rejected with
     CSL-E-002.

#### CSL-FR-006 — Apply money, rate, and rounding rules

- **Priority:** Must
- **Actors:** Rule Author, Domain Reviewer, Internal Auditor
- **Statement:** The module shall carry money and rates at the precision in §1.6.1, preserve the
  currency of every money value, reject arithmetic across different currencies without an explicit
  conversion, and round each declared output once at its declared scale and mode.
- **Preconditions:** The version declares currency bindings and output rounding.
- **Trigger:** Validation and execution.
- **Inputs:** Money values with ISO 4217 codes, rate values, declared output scales and modes.
- **Outcome:** Outputs carry exact decimal strings and their currency; cross-currency addition,
  comparison, or subtraction is rejected with CSL-E-006.
- **Rules:** CSL-BR-005, CSL-BR-006; CSL-CALC-001
- **Acceptance criteria:**
  1. Given a line amount of `1234.56 USD`, a rate of `0.075000000000`, and a 2-decimal tax output,
     when evaluated, then tax is `92.59 USD` and total is `1327.15 USD`.
  2. Given `100.00 USD` and `100.00 AED` added without conversion, when validated, then it is
     rejected with CSL-E-006.
  3. Given an output declared at scale 2 with half-up rounding and an internal value of
     `0.005`, when returned, then the value is `0.01`.

#### CSL-FR-007 — Define null, zero, negative, and missing-value behavior

- **Priority:** Must
- **Actors:** Rule Author, Domain Reviewer
- **Statement:** The module shall distinguish a missing value from zero and from a negative value,
  shall reject a missing required input or output with CSL-E-003 or CSL-E-004, and shall require
  every script to state whether zero and negative values are accepted, rejected, or transformed.
- **Preconditions:** The declared contract identifies required and optional values.
- **Trigger:** Validation and execution.
- **Inputs:** Input values, defaults, nullability declarations, sign policy.
- **Outcome:** A required missing value stops evaluation; zero and negative values follow the
  declared policy and produce declared errors or warnings.
- **Rules:** CSL-BR-006, CSL-BR-004
- **Acceptance criteria:**
  1. Given a required `net_amount` that is absent, when execution is requested, then it is rejected
     with CSL-E-003 and no zero is substituted.
  2. Given an optional residual value absent and a declared default of `0.00`, when evaluated, then
     the default is used and a declared warning is returned if the script declares one.
  3. Given a negative amount where the script declares `REJECT_NEGATIVE`, when evaluated, then the
     declared business error is returned and no output is released.

### 3.3 Expressions and Statements

#### CSL-FR-008 — Evaluate arithmetic, comparison, boolean, and conditional expressions

- **Priority:** Must
- **Actors:** Rule Author
- **Statement:** The module shall support exact arithmetic, comparison that uses the null rule in §4.1.1,
  boolean conjunction, disjunction and negation, and conditional branching with a single evaluated
  branch and no fall-through.
- **Preconditions:** The language version permits the operators.
- **Trigger:** Validation and execution.
- **Inputs:** Typed expressions and their operands.
- **Outcome:** The expression evaluates to one typed value; every condition is boolean; division or
  modulo by zero fails with CSL-E-005.
- **Rules:** CSL-BR-001, CSL-BR-005; CSL-CALC-002
- **Acceptance criteria:**
  1. Given `IF amount > 100000 THEN rate := 0.10 ELSE rate := 0.05`, when `amount = 120000`, then
     the first branch is taken and `rate` is `0.100000000000`.
  2. Given a condition whose operand is `MONEY` and whose other operand is `STRING`, when
     validated, then it is rejected with CSL-E-002.
  3. Given division by zero on an evaluated path, when executed, then it fails with CSL-E-005 and
     no output is returned.

#### CSL-FR-009 — Assign and scope constants and local variables

- **Priority:** Must
- **Actors:** Rule Author
- **Statement:** The module shall require constants to be initialized and never reassigned, local
  variables to be assigned before their first read, and every name to be unique among inputs,
  outputs, constants, and local variables in the version.
- **Preconditions:** The version has a declared symbol table.
- **Trigger:** Validation.
- **Inputs:** Constant and variable declarations and assignment statements.
- **Outcome:** A well-scoped version is accepted; an uninitialized read or reassigned constant is
  rejected with CSL-E-001 or CSL-E-002.
- **Rules:** CSL-BR-003, CSL-BR-004
- **Acceptance criteria:**
  1. Given a constant `MAX_RATE` declared as `0.150000000000` and used twice, when validated, then
     it is accepted and the constant appears once in the declared contract.
  2. Given a local variable read before any assignment on one path, when validated, then it is
     rejected with CSL-E-001.
  3. Given an assignment to a declared input, when validated, then it is rejected with CSL-E-001
     because inputs are read-only.

#### CSL-FR-010 — Iterate over a declared collection within bounds

- **Priority:** Must
- **Actors:** Rule Author, Test Analyst
- **Statement:** The module shall provide one bounded repetition statement over a declared list,
  table, row set, or numeric range, with a maximum count fixed at validation, deterministic item
  order, and no recursion or unbounded while-loop.
- **Preconditions:** The collection is declared and its maximum size is known.
- **Trigger:** Validation and execution.
- **Inputs:** Collection, optional filter, iteration limit, accumulator variables.
- **Outcome:** Items are processed in declared order; the loop count is recorded; exceeding the
  configured iteration limit fails with CSL-E-009.
- **Rules:** CSL-BR-007; CSL-ALG-002
- **Acceptance criteria:**
  1. Given three depreciation components with annual amounts `20000.00`, `5000.00`, and
     `6250.00` AED, when the loop sums them, then the output is `31250.00 AED` and 3 iterations are
     recorded.
  2. Given an empty collection and a declared zero total, when executed, then the output is
     `0.00 AED` and no error is raised.
  3. Given a loop whose declared maximum exceeds the configured iteration limit, when validated,
     then it is rejected with CSL-E-009 before publication.

#### CSL-FR-011 — Raise a business error or warning

- **Priority:** Must
- **Actors:** Rule Author, Consumer Operator
- **Statement:** The module shall let a script raise a declared business error that stops evaluation
  or a declared warning that accompanies a successful result, using only error and warning codes
  declared in the version.
- **Preconditions:** The error and warning codes are declared with business messages.
- **Trigger:** Validation and execution.
- **Inputs:** Declared codes, conditions, message parameters.
- **Outcome:** An undeclared error or warning code is rejected at validation with CSL-E-001; a
  declared error returns `Failed` with its code, and a warning is retained with the successful
  outputs.
- **Rules:** CSL-BR-004, CSL-BR-006
- **Acceptance criteria:**
  1. Given a script that raises declared warning `W-014` when residual value is below 5% of cost,
     when the condition is met, then the execution succeeds, the output is returned, and `W-014` is
     retained.
  2. Given a script that raises an undeclared error code, when validated, then it is rejected with
     CSL-E-001.
  3. Given a declared error raised on an evaluated path, when executed, then status is `Failed`,
     the declared code and message are returned, and no output is released.

### 3.4 Function Library

#### CSL-FR-012 — Provide numeric, rounding, and boundary functions

- **Priority:** Must
- **Actors:** Rule Author
- **Statement:** The module shall provide deterministic functions for absolute value, minimum,
  maximum, rounding to a declared scale and mode, truncation, ceiling, floor, cap, and floor-value
  operations, with defined behavior for negative values and ties.
- **Preconditions:** The function library version is Published.
- **Trigger:** Validation and execution.
- **Inputs:** Numeric, money, or rate arguments and a declared scale.
- **Outcome:** The function returns a value of the declared type; an invalid scale fails with
  CSL-E-007.
- **Rules:** CSL-BR-008; CSL-CALC-001
- **Acceptance criteria:**
  1. Given `ROUND_HALF_UP(2.345, 2)`, when evaluated, then the result is `2.35`; given
     `ROUND_HALF_UP(-2.345, 2)`, then the result is `-2.35`.
  2. Given `CAP(120000.00, 100000.00)`, when evaluated, then the result is `100000.00`.
  3. Given a scale of `-1` or `4` for a 2-decimal currency output, when validated, then it is
     rejected with CSL-E-007.

#### CSL-FR-013 — Provide depreciation and financial helper functions

- **Priority:** Must
- **Actors:** Rule Author, Domain Reviewer
- **Statement:** The module shall provide deterministic straight-line, declining-balance,
  sum-of-years, and units-of-production helper functions that return a period amount, respect the
  residual floor, and never depreciate below residual or above the depreciable base.
- **Preconditions:** Cost, residual, life, period, factor, or units are supplied as declared inputs
  or constants.
- **Trigger:** Execution by a depreciation consumer or a test.
- **Inputs:** Cost, residual, life in periods, period index, declining factor, total units, units
  used.
- **Outcome:** The function returns the period amount in the cost currency, capped so cumulative
  depreciation never exceeds cost minus residual.
- **Rules:** CSL-BR-005, CSL-BR-008; CSL-CALC-003
- **Interfaces:** EXT-CSL-DEP-01
- **Acceptance criteria:**
  1. Given cost `120000.00 AED`, residual `20000.00 AED`, and life 5 years, when `SLN` is evaluated
     for year 3, then the amount is `20000.00 AED`.
  2. Given cost `100000.00 AED`, residual `10000.00 AED`, life 5, factor 2, when `DB` is evaluated
     for years 1 to 5, then the amounts are `40000.00`, `24000.00`, `14400.00`, `8640.00`, and
     `2960.00`, and the total is `90000.00`.
  3. Given units used that exceed total units, when `UOP` is evaluated, then the amount is capped at
     the remaining depreciable base and a declared warning is returned.

#### CSL-FR-014 — Provide date, duration, and period functions

- **Priority:** Should
- **Actors:** Rule Author
- **Statement:** The module shall provide deterministic calendar functions for adding days and
  months, finding month end, calculating days and whole months between dates, extracting year and
  month, and prorating an amount by a stated day-count convention.
- **Preconditions:** The evaluation date and date inputs are explicit values.
- **Trigger:** Validation and execution.
- **Inputs:** Dates, periods, day-count convention, amount to prorate.
- **Outcome:** The function returns a date, an integer duration, or a prorated amount rounded at the
  declared output point.
- **Rules:** CSL-BR-008; CSL-CALC-004
- **Acceptance criteria:**
  1. Given `ADD_MONTHS(2026-01-31, 1)`, when evaluated, then the result is `2026-02-28`.
  2. Given a period from `2026-01-01` to `2026-06-30` and an annual amount of `20000.00 AED`, when
     prorated actual/365, then 181 days are counted and the result is `9917.81 AED`.
  3. Given an invalid date such as `2026-02-30`, when validated, then it is rejected with CSL-E-002.

#### CSL-FR-015 — Provide lookup, tier, table, and aggregation functions

- **Priority:** Must
- **Actors:** Rule Author, Domain Reviewer
- **Statement:** The module shall provide deterministic lookup of a value in a declared table or
  row, marginal tier calculation, flat band calculation, and aggregation over a declared list, with
  a declared result for no match.
- **Preconditions:** The lookup table is declared as a constant, input, or pinned dependency.
- **Trigger:** Validation and execution.
- **Inputs:** Lookup key, table or row, value column, tier or band table, list of values.
- **Outcome:** A match returns the typed value; no match returns the declared default or raises a
  declared business error; aggregation returns the declared numeric type.
- **Rules:** CSL-BR-008; CSL-CALC-002
- **Acceptance criteria:**
  1. Given a tier table with 0% to 50,000; 5% from 50,000 to 100,000; and 10% above 100,000, when
     `TIER_MARGINAL(120000.00)` is evaluated, then the result is `4500.00`.
  2. Given the same table and `BAND_FLAT(120000.00)`, when evaluated, then the result is
     `12000.00`.
  3. Given a lookup key that matches no row and no declared default, when executed, then the
     declared business error is returned and no output is released.

#### CSL-FR-016 — Convert currency through an optional currency view

- **Priority:** Should
- **Actors:** Rule Author, Domain Reviewer
- **Statement:** The module shall convert money only through the declared `CONVERT` function using
  an approved rate supplied as a declared input or read from the optional currency view, and shall
  record the rate, direction, rate type, and effective date in the execution evidence.
- **Preconditions:** A rate is available for the currency pair and date.
- **Trigger:** Execution of a conversion function.
- **Inputs:** Money amount, source and target currency, rate type, effective date, rate source.
- **Outcome:** The converted amount is rounded once at the target currency's minor units; a missing
  or unapproved rate fails with CSL-E-006 unless the script declares a fallback.
- **Rules:** CSL-BR-005; CSL-CALC-009
- **Interfaces:** EXT-CSL-MCR-01
- **Acceptance criteria:**
  1. Given `1000.00 AED`, a rate of `0.272300000000` from AED to USD, and a SPOT rate dated
     `2026-06-30`, when converted, then the result is `272.30 USD` and the rate evidence is stored.
  2. Given a missing rate and no declared fallback, when executed, then it fails with CSL-E-006 and
     returns no converted output.
  3. Given the inverse rate `3.672420124862`, when `272.30 USD` is converted back to AED, then the
     result is `1000.00 AED` within the declared 12-decimal rate precision.

#### CSL-FR-017 — Look up and validate a jurisdiction

- **Priority:** Must
- **Actors:** Rule Author, Regulatory Reviewer
- **Statement:** The module shall provide deterministic functions to normalise a jurisdiction code,
  test whether a code is within a jurisdiction hierarchy, return its level, and reject an unknown or
  ambiguous code.
- **Preconditions:** The jurisdiction is present in the resolved jurisdiction view or local list.
- **Trigger:** Validation and execution of a jurisdiction-sensitive script.
- **Inputs:** Jurisdiction code or alias, as-of date, hierarchy.
- **Outcome:** A canonical code and hierarchy answer are returned; an unknown code fails with
  CSL-E-016 and an ambiguous alias with CSL-E-017.
- **Rules:** CSL-BR-012, CSL-BR-013; CSL-ALG-004
- **Interfaces:** EXT-CSL-JUR-01
- **Acceptance criteria:**
  1. Given alias `UAE_AJM` and as-of date `2026-06-30`, when normalised, then the canonical code is
     `AE-AJ` and its level is `SUBDIVISION`.
  2. Given `IS_IN_JURISDICTION("AE-AJ", "AE")`, when evaluated, then the result is `true`; given
     `IS_IN_JURISDICTION("AE-DU", "AE-AJ")`, then the result is `false`.
  3. Given an unknown code `ZZ-XX`, when normalised, then it fails with CSL-E-016 and no scope is
     created.

### 3.5 Script Anatomy and Validation

#### CSL-FR-018 — Define the script anatomy and declared contract

- **Priority:** Must
- **Actors:** Rule Author, Domain Reviewer
- **Statement:** The module shall require every version to declare its registry, script key, name,
  purpose, domain, business object, compliance class, owner, jurisdiction scope, language version,
  effective dates, inputs, constants, local variables, outputs, error and warning codes, and
  dependencies before it can be submitted for review.
- **Preconditions:** The registry and domain are Active; the language version is Published.
- **Trigger:** Creation or revision of a script version.
- **Inputs:** Metadata, declared contract, body, effective dates, change reason.
- **Outcome:** A complete version exists in Draft with a content hash; an incomplete version cannot
  leave Draft.
- **Rules:** CSL-BR-009, CSL-BR-010
- **Acceptance criteria:**
  1. Given all required metadata and a complete contract, when the version is saved, then it is
     Draft with a content hash and can be validated.
  2. Given a version with no declared output, when submission is attempted, then it is rejected
     with CSL-E-004 and remains Draft.
  3. Given a version whose effective-from date precedes its change-request approval date, when
     submission is attempted, then it is rejected with CSL-E-013.

#### CSL-FR-019 — Validate a script version before review

- **Priority:** Must
- **Actors:** Rule Author, Domain Reviewer
- **Statement:** The module shall run a complete validation before review covering language
  conformance, type compatibility, declared-contract completeness, reachability of every required
  output, bounded iteration, dependency resolution, and jurisdiction-scope compatibility, and shall
  block submission on any error.
- **Preconditions:** The version is Draft with a content hash.
- **Trigger:** Submission for review.
- **Inputs:** Version content, contract, language version, function library, dependency graph,
  jurisdiction view.
- **Outcome:** A validation report with findings is stored; zero blocking findings moves the version
  to InReview; any blocking finding leaves it Draft.
- **Rules:** CSL-BR-009, CSL-BR-024; CSL-ALG-001
- **Interfaces:** EXT-CSL-JUR-01
- **Acceptance criteria:**
  1. Given a complete, type-correct version with a resolved jurisdiction and acyclic dependencies,
     when validated, then it moves to InReview with zero blocking findings.
  2. Given a body that references an undeclared variable, when validated, then it remains Draft with
     CSL-E-001.
  3. Given a candidate version that depends on a Draft dependency, when validated, then it is
     blocked with CSL-E-024 and cannot be published.

### 3.6 Script Registry, Jurisdiction, and Effective Dating

#### CSL-FR-020 — Register a script with jurisdiction and aliases

- **Priority:** Must
- **Actors:** Rule Author, Publisher
- **Statement:** The module shall register each script with a registry, domain, business object,
  canonical jurisdiction code, optional legal-entity scope, aliases, inheritance parent, mandatory
  flag, and effective dates, and shall make the script searchable by each of these dimensions.
- **Preconditions:** The registry is Active; the jurisdiction code resolves.
- **Trigger:** Creation of a script or a new jurisdiction binding.
- **Inputs:** Registry, script key, domain, object, jurisdiction, aliases, parent, mandatory flag,
  effective dates.
- **Outcome:** A Script and its active ScriptJurisdiction binding exist; the scope key is unique.
- **Rules:** CSL-BR-012, CSL-BR-013, CSL-BR-014
- **Interfaces:** EXT-CSL-JUR-01
- **Acceptance criteria:**
  1. Given registry `VAT_CORE`, object `TaxReturn`, canonical code `AE-AJ`, and alias `UAE_AJM`,
     when registered, then the script is retrievable by `AE-AJ`, `UAE_AJM`, domain `VAT`, and object
     `TaxReturn`.
  2. Given a second Active binding for the same script, code, and effective period, when created,
     then it is rejected with CSL-E-013.
  3. Given a mandatory country binding and a subdivision override without authority, when the
     override is created, then it is rejected with CSL-E-018.

#### CSL-FR-021 — Normalise jurisdiction codes and aliases

- **Priority:** Must
- **Actors:** Rule Author, Regulatory Reviewer
- **Statement:** The module shall normalise every jurisdiction code and alias to a single canonical
  code as of a stated date, using the jurisdiction view when available and the local list otherwise,
  and shall reject an unknown or ambiguous code rather than guess.
- **Preconditions:** The alias and canonical code have effective dates covering the as-of date.
- **Trigger:** Scope creation, validation, publication, and resolution.
- **Inputs:** Alias or code, as-of date, jurisdiction view or local alias table.
- **Outcome:** The canonical code and its level are returned; unknown codes fail with CSL-E-016 and
  ambiguous aliases with CSL-E-017.
- **Rules:** CSL-BR-012, CSL-BR-013; CSL-ALG-004
- **Interfaces:** EXT-CSL-JUR-01
- **Acceptance criteria:**
  1. Given `uae_ajm` in lower case with surrounding spaces, when normalised on `2026-06-30`, then
     the result is `AE-AJ` and the alias source is recorded.
  2. Given alias `UAE_XX` that maps to no code, when normalised, then it fails with CSL-E-016.
  3. Given two active local aliases that map the same alias to `AE-AJ` and `AE-DU`, when resolved,
     then it fails with CSL-E-017 and no scope is created.

#### CSL-FR-022 — Resolve one applicable version by scope and date

- **Priority:** Must
- **Actors:** Consumer Operator, Rule Author
- **Statement:** The module shall resolve exactly one Published version for a script, jurisdiction,
  legal entity, and as-of date using the precedence explicit assignment, most specific jurisdiction,
  parent inheritance, and global fallback, and shall fail rather than choose arbitrarily when the
  result is ambiguous or absent.
- **Preconditions:** The script has Active jurisdiction bindings and at least one Published version.
- **Trigger:** Validation, publication, and every execution.
- **Inputs:** Script key, canonical jurisdiction, legal entity, as-of date.
- **Outcome:** The resolved version, its scope, effective window, and resolution path are returned;
  no version yields CSL-E-014 and an overlap yields CSL-E-013.
- **Rules:** CSL-BR-011, CSL-BR-013; CSL-CALC-005, CSL-ALG-003
- **Acceptance criteria:**
  1. Given an `AE-AJ` override effective `2026-01-01` and an `AE` version effective
     `2026-01-01`, when resolving for `AE-AJ` on `2026-06-30`, then the `AE-AJ` override is
     selected.
  2. Given only the `AE` version, when resolving for `AE-DU` on `2026-06-30`, then the `AE` version
     is selected by inheritance.
  3. Given an as-of date in a gap with no published version at any level, when resolving, then it
     fails with CSL-E-014 and no fallback to an expired version is made.

#### CSL-FR-023 — Inherit and override scripts across jurisdictions

- **Priority:** Must
- **Actors:** Rule Author, Regulatory Reviewer, Publisher
- **Statement:** The module shall apply a parent-jurisdiction version where the child has no
  published override, and shall apply a child override only when it is explicitly published, states
  its justification and legal source, and does not replace a mandatory parent script without the
  authority in CSL-BR-018.
- **Preconditions:** A parent binding and, for an override, a child binding exist.
- **Trigger:** Child scope creation, publication, and resolution.
- **Inputs:** Parent and child bindings, mandatory flags, override justification, legal source,
  approval evidence.
- **Outcome:** The child inherits or overrides; an unauthorized override is rejected with CSL-E-018.
- **Rules:** CSL-BR-013, CSL-BR-014, CSL-BR-018
- **Acceptance criteria:**
  1. Given a published `AE` script and a child `AE-AJ` with no override, when resolving for
     `AE-AJ`, then the `AE` version is used and the resolution path names the inheritance.
  2. Given a child override with justification, legal source, and regulatory approval, when
     published, then the child uses its override and the parent remains unchanged for other
     children.
  3. Given a mandatory `AE` script and a child override without the required authority, when
     published, then it is rejected with CSL-E-018.

#### CSL-FR-024 — Search the script registry

- **Priority:** Should
- **Actors:** Rule Author, Internal Auditor, Implementation Consultant
- **Statement:** The module shall allow the registry to be searched and filtered by registry, domain,
  business object, jurisdiction, alias, legal entity, compliance class, lifecycle status, version,
  effective date, owner, tag, and dependency, and shall return the matching scripts with their
  current and next effective versions.
- **Preconditions:** The searcher holds a read role for the registry.
- **Trigger:** Registry inquiry or report generation.
- **Inputs:** Search criteria and as-of date.
- **Outcome:** A result set of scripts and versions with their effective status; no match returns an
  empty result, not an error.
- **Rules:** CSL-BR-011, CSL-BR-012
- **Acceptance criteria:**
  1. Given three scripts in domain `VAT` and two in `DEPRECIATION`, when filtered by domain `VAT`,
     then exactly three rows are returned.
  2. Given the alias `UAE_AJM`, when searched on `2026-06-30`, then scripts bound to `AE-AJ` are
     returned.
  3. Given an as-of date with no published version, when searched, then the script appears with a
     "no effective version" indicator rather than being omitted.

### 3.7 Lifecycle and Versioning

#### CSL-FR-025 — Version a script and record the change reason

- **Priority:** Must
- **Actors:** Rule Author
- **Statement:** The module shall create a new, monotonically numbered version for every content or
  contract change, record a change reason and the linked change request, and never overwrite a
  Published or Superseded version.
- **Preconditions:** The script is Active with an approved change request; a Deprecated script must be
  reactivated first.
- **Trigger:** Content change, correction, jurisdiction adaptation, or language-version upgrade.
- **Inputs:** Prior version, new content, change reason, change request, effective dates.
- **Outcome:** A new Draft version exists with an incremented number and a new content hash; the prior
  version is unchanged.
- **Rules:** CSL-BR-010, CSL-BR-011
- **Acceptance criteria:**
  1. Given a Published version 2, when a change is made, then version 3 is created in Draft and
     version 2 remains Published and unchanged.
  2. Given a change with no change reason, when saved, then it is rejected with CSL-E-012.
  3. Given a change to a Published version attempted as an edit, when saved, then it is rejected
     with CSL-E-015 and a new version is required.

#### CSL-FR-026 — Publish, supersede, retire, and roll back

- **Priority:** Must
- **Actors:** Publisher, Internal Auditor
- **Statement:** The module shall publish an approved version from its effective date, supersede the
  prior version on the day before the successor's start, retire a version or script with a reason,
  and support rollback only by publishing a new version cloned from an earlier one.
- **Preconditions:** Approval, test evidence, SoD, jurisdiction, and effective-date checks pass.
- **Trigger:** Publication, retirement, or rollback decision.
- **Inputs:** Approved version, effective dates, prior version, retirement reason, rollback target.
- **Outcome:** Exactly one Published version remains per scope and date; the prior version becomes
  Superseded; retirement blocks new execution; rollback creates a new version.
- **Rules:** CSL-BR-010, CSL-BR-011, CSL-BR-025; CSL-ALG-009
- **Acceptance criteria:**
  1. Given approved version 2 effective `2026-07-01` and published version 1 effective
     `2025-01-01`, when version 2 is published, then version 1's effective end is `2026-06-30` and
     becomes Superseded.
  2. Given a publication attempt that would create overlapping effective windows, when submitted,
     then it is rejected with CSL-E-013 and no status changes.
  3. Given a rollback request to version 1, when completed, then a new version 3 with version 1's
     content is created, approved, and published; version 1 is not reopened.

#### CSL-FR-027 — Compare and clone versions

- **Priority:** Should
- **Actors:** Rule Author, Domain Reviewer, Internal Auditor
- **Statement:** The module shall compare two versions of a script and show added, removed, and
  changed metadata, declarations, constants, outputs, error codes, dependencies, and body statements,
  and shall clone a selected version into a new Draft without altering the source.
- **Preconditions:** The viewer has read access to both versions.
- **Trigger:** Review, rollback preparation, or impact analysis.
- **Inputs:** Source and target versions.
- **Outcome:** A comparison result with business-readable differences; a clone with a new version
  number, new content hash, and the source version unchanged.
- **Rules:** CSL-BR-010, CSL-BR-024
- **Acceptance criteria:**
  1. Given version 1 with two outputs and version 2 with three, when compared, then the added output
     and its declaration are listed.
  2. Given an unchanged body but a changed output scale, when compared, then the scale change is
     listed as a contract change.
  3. Given a clone of a Published version, when saved, then the clone is Draft, has a new version
     number, and the source remains Published.

### 3.8 Testing, Simulation, Coverage, and Regression

#### CSL-FR-028 — Maintain test cases with expected outputs

- **Priority:** Must
- **Actors:** Rule Author, Test Analyst
- **Statement:** The module shall let a version carry positive, boundary, negative, and
  jurisdiction-specific test cases, each with declared inputs, expected outputs, expected errors or
  warnings, and synthetic or masked data classification.
- **Preconditions:** The version's declared inputs and outputs exist.
- **Trigger:** Test design and version change.
- **Inputs:** Test case name, category, inputs, expected outputs, expected errors, data class.
- **Outcome:** Active test cases exist for the version; a test case that uses an undeclared input or
  output is rejected with CSL-E-028.
- **Rules:** CSL-BR-019, CSL-BR-029
- **Acceptance criteria:**
  1. Given a declared output `tax_amount` at scale 2, when a positive case expects `92.59 USD`,
     then the case is accepted.
  2. Given an expected output that is not declared by the version, when saved, then it is rejected
     with CSL-E-028.
  3. Given a boundary case at `50000.00` and a negative case for a missing jurisdiction, when both
     are saved, then the suite contains at least one boundary and one negative case.

#### CSL-FR-029 — Execute the test suite and record results

- **Priority:** Must
- **Actors:** Test Analyst, Domain Reviewer
- **Statement:** The module shall execute every Active test case against the exact version content,
  compare actual and expected values after the declared rounding, and record pass, fail, blocked,
  differences, coverage, and an evidence hash.
- **Preconditions:** The version is Draft, InReview, or Approved.
- **Trigger:** Test run request.
- **Inputs:** Version, active test cases, test data.
- **Outcome:** A ScriptTestRun with one result per case; a failed case records the actual value and
  the difference and does not change the version status.
- **Rules:** CSL-BR-019; CSL-ALG-006
- **Acceptance criteria:**
  1. Given three cases with expected outputs matching actual values, when run, then
     `passed_cases = 3` and verdict is `PASS` when coverage gates are met.
  2. Given an expected `92.59` and an actual `92.58`, when run, then the case fails, the difference
     is recorded, and the run verdict is `FAIL`.
  3. Given a test case with masked data and a restricted input without a grant, when run, then the
     case is `BLOCKED` with CSL-E-025 and no restricted value is stored.

#### CSL-FR-030 — Enforce coverage and boundary gates

- **Priority:** Must
- **Actors:** Domain Reviewer, Publisher
- **Statement:** The module shall calculate branch coverage and boundary coverage for each version
  and shall block approval and publication when either is below the configured threshold for the
  script's compliance class.
- **Preconditions:** A completed test run exists for the current content hash.
- **Trigger:** Approval and publication.
- **Inputs:** Test run results, decision branches, declared boundaries, threshold configuration.
- **Outcome:** Coverage percentages and the gate verdict are stored; a failing gate blocks approval
  with CSL-E-021.
- **Rules:** CSL-BR-019; CSL-CALC-006
- **Acceptance criteria:**
  1. Given four decision branches, three covered, and a 100% gate, when approval is attempted, then
     coverage is `75.00%` and approval is blocked with CSL-E-021.
  2. Given the missing branch covered by a new case, when rerun, then coverage is `100.00%` and the
     gate passes.
  3. Given a threshold of 90% and coverage of `83.33%`, when approval is attempted, then it is
     blocked with CSL-E-021.

#### CSL-FR-031 — Compare regression and simulate on masked data

- **Priority:** Must
- **Actors:** Test Analyst, Domain Reviewer, Internal Auditor
- **Statement:** The module shall compare a candidate version with a baseline version on the same
  test data and shall simulate a candidate version on synthetic or masked data, reporting changed
  rows, maximum absolute and relative variance, and the dataset's masking evidence.
- **Preconditions:** A baseline version or baseline result set exists; the dataset is approved.
- **Trigger:** Change impact analysis and pre-publication review.
- **Inputs:** Candidate and baseline versions, dataset reference, row count, masking evidence.
- **Outcome:** A SimulationRun and regression summary exist; an unapproved material difference
  blocks publication with CSL-E-022; unmasked restricted data blocks the run with CSL-E-025.
- **Rules:** CSL-BR-019, CSL-BR-020, CSL-BR-029; CSL-CALC-007
- **Acceptance criteria:**
  1. Given a baseline `1300.61` and candidate `1300.60` for one row of 120, when compared, then
     one changed row, absolute variance `0.01`, and relative variance `0.000769%` are reported.
  2. Given a candidate that changes 37 of 500 simulated rows and no approved difference, when
     publication is attempted, then it is blocked with CSL-E-022.
  3. Given a dataset containing unmasked national identifiers, when simulation is requested, then
     it is rejected with CSL-E-025.

### 3.9 Approval, Segregation of Duties, and Publication Control

#### CSL-FR-032 — Enforce segregation of duties and dual control

- **Priority:** Must
- **Actors:** Script Approver, Publisher, Internal Auditor
- **Statement:** The module shall prevent the author from reviewing, approving, or publishing the
  same version, prevent the domain reviewer from approving a version they authored, and require two
  independent approvals for a HIGH_IMPACT change or when the impact assessment requires dual control.
- **Preconditions:** The version is InReview with completed validation and test evidence.
- **Trigger:** Each review, approval, and publication decision.
- **Inputs:** Actor identity, role, version author, prior decisions, impact assessment.
- **Outcome:** Independent decisions are recorded; a conflicting decision is rejected with CSL-E-019
  and no status advances.
- **Rules:** CSL-BR-015, CSL-BR-016, CSL-BR-017
- **Acceptance criteria:**
  1. Given an author who also holds the approver role, when they attempt to approve their own
     version, then it is rejected with CSL-E-019.
  2. Given a HIGH_IMPACT version with one approval, when publication is attempted, then it is
     blocked until a second independent approval exists.
  3. Given a regulatory version whose regulatory reviewer is the approver, when approval is
     recorded, then it is rejected with CSL-E-019 or CSL-E-020.

#### CSL-FR-033 — Require regulatory review for jurisdiction-specific scripts

- **Priority:** Must
- **Actors:** Regulatory Reviewer, Publisher
- **Statement:** The module shall require an independent regulatory review, a legal source, a review
  date, and an effective date for every REGULATORY script, and for every HIGH_IMPACT script in a
  regulatory domain, whose scope is a country, subdivision, free zone, or legal entity, and shall
  block publication without them.
- **Preconditions:** The script is REGULATORY, or HIGH_IMPACT in a regulatory domain.
- **Trigger:** Approval and publication.
- **Inputs:** Jurisdiction scope, legal source, review date, regulatory decision, rule-pack reference.
- **Outcome:** Regulatory evidence is stored on the version; missing or expired evidence blocks
  publication with CSL-E-020.
- **Rules:** CSL-BR-014, CSL-BR-016
- **Interfaces:** EXT-CSL-JUR-01
- **Acceptance criteria:**
  1. Given a REGULATORY `AE-AJ` script with a legal source, review date, and independent regulatory
     approval, when published, then the evidence is retained on the version.
  2. Given the same script without a regulatory review, when publication is attempted, then it is
     blocked with CSL-E-020.
  3. Given a review date older than the configured review interval, when publication is attempted,
     then it is blocked until the review is renewed.

### 3.10 Execution Contract

#### CSL-FR-034 — Execute a published version for a consumer

- **Priority:** Must
- **Actors:** Consumer Operator
- **Statement:** The module shall accept a consumer execution request containing the consumer
  context, script key or scope, as-of date, input snapshot, and idempotency key, resolve the
  applicable Published version, validate the inputs against the declared contract, and return the
  declared outputs, warnings, errors, and version evidence.
- **Preconditions:** The consumer and domain are enabled; the script and version are Published.
- **Trigger:** Business process invocation by a consumer.
- **Inputs:** Consumer context, script reference, jurisdiction, as-of date, input values, key.
- **Outcome:** A Succeeded, Failed, or Rejected execution record with version, hashes, outputs or
  errors, warnings, and consumed limits; a replay returns the original record with a replay flag.
- **Rules:** CSL-BR-021, CSL-BR-022, CSL-BR-027
- **Interfaces:** EXT-CSL-DEP-01, EXT-CSL-VAT-01, EXT-CSL-GED-01, EXT-CSL-PSC-01, EXT-CSL-UPR-01, EXT-CSL-SRC-01
- **Acceptance criteria:**
  1. Given a Published version and valid inputs, when the consumer executes on `2026-06-30`, then
     status is `Succeeded`, outputs match the declared contract, and the version and hashes are
     returned.
  2. Given a required input absent, when executed, then status is `Rejected` with CSL-E-003 and no
     outputs.
  3. Given a consumer or domain not enabled for production, when executed, then status is `Rejected`
     with CSL-E-026 and no evaluation occurs.

#### CSL-FR-035 — Record version, input snapshot, and output on every execution

- **Priority:** Must
- **Actors:** Internal Auditor, Consumer Operator
- **Statement:** The module shall retain on every execution the exact version, version number,
  content hash, scope, jurisdiction, as-of date, input snapshot, input hash, outputs or errors,
  warnings, limits consumed, dependency versions, result hash, and timestamps.
- **Preconditions:** An execution has been accepted.
- **Trigger:** Every execution and failure; a replay references the original record.
- **Inputs:** Version evidence, input snapshot, outputs, errors, limits.
- **Outcome:** An immutable execution record exists that can reproduce the result; a content-hash
  mismatch blocks release with CSL-E-027.
- **Rules:** CSL-BR-022, CSL-BR-025
- **Acceptance criteria:**
  1. Given a successful execution, when the record is opened, then it contains the version ID,
     content hash, input hash, result hash, and as-of date.
  2. Given a published version whose content hash differs from the approved hash, when executed,
     then it is rejected with CSL-E-027 and no output is released.
  3. Given a failed execution, when the record is opened, then it retains the error and no output
     value.

#### CSL-FR-036 — Guarantee idempotent execution and replay

- **Priority:** Must
- **Actors:** Consumer Operator, Internal Auditor
- **Statement:** The module shall suppress duplicate executions by consumer, script, scope, and
  idempotency key, return the original result for an identical replay, and reject a repeated key with
  different inputs without altering the original execution.
- **Preconditions:** An execution key has been used within the retention window.
- **Trigger:** Repeated consumer request.
- **Inputs:** Idempotency key, script, scope, input hash.
- **Outcome:** A replay returns the original result with a `replay = true` flag; a conflict returns
  CSL-E-023; no second business effect occurs.
- **Rules:** CSL-BR-021, CSL-BR-022; CSL-ALG-007
- **Acceptance criteria:**
  1. Given execution key `K-1001` with input hash `H1` completed successfully, when the same key and
     hash are submitted again, then the original outputs and execution ID are returned with
     `replay = true` in the result envelope and the execution count remains 1.
  2. Given key `K-1001` with a different input hash `H2`, when submitted, then it is rejected with
     CSL-E-023 and the original record is unchanged.
  3. Given key `K-1002` for the same inputs, when submitted, then a new execution occurs and both
     records are retained.

### 3.11 Dependency, Impact, and Security

#### CSL-FR-037 — Record dependencies and detect cycles

- **Priority:** Must
- **Actors:** Rule Author, Publisher
- **Statement:** The module shall record every dependency of a version on another script version, a
  function, a lookup table, a rule pack, or a language version, pin the dependency version and hash
  where applicable, and reject a published version that participates in a cycle or depends on an
  unpublished artefact.
- **Preconditions:** The dependency target exists and is resolvable.
- **Trigger:** Validation, publication, and dependency refresh.
- **Inputs:** Dependency type, target, version, hash.
- **Outcome:** An acyclic, fully published dependency graph is stored; a cycle fails with CSL-E-024.
- **Rules:** CSL-BR-024; CSL-ALG-005
- **Acceptance criteria:**
  1. Given version A depends on B and B depends on C, when validated, then the graph is accepted
     with a topological order.
  2. Given C depends on A, when validated, then the cycle is reported with CSL-E-024 and no version
     is published.
  3. Given a dependency on a Draft version, when publication is attempted, then it is blocked with
     CSL-E-024.

#### CSL-FR-038 — Analyse the impact of a change

- **Priority:** Must
- **Actors:** Rule Author, Domain Reviewer, Publisher
- **Statement:** The module shall produce an impact assessment for every change to a published
  script that identifies affected consumers, business objects, jurisdictions, dependent scripts and
  functions, prior executions in the retention window, and simulated output changes, and shall assign
  a risk level and dual-control requirement.
- **Preconditions:** A change request exists; a baseline version and test data are available.
- **Trigger:** Change approval and pre-publication review.
- **Inputs:** Change request, from and to versions, dependency graph, execution history, simulation.
- **Outcome:** A ScriptImpactAssessment with counts, risk level, and dual-control decision; a
  HIGH-impact change without dual control blocks publication with CSL-E-019.
- **Rules:** CSL-BR-017, CSL-BR-020; CSL-ALG-008
- **Acceptance criteria:**
  1. Given a change affecting 3 consumer objects, 2 jurisdictions, 1 dependent script, and 1,240
     prior executions, when assessed, then those counts appear on the assessment.
  2. Given 37 changed rows out of 500 simulated rows (`7.4%`), when the risk is assessed as HIGH,
     then dual control is required and publication waits for a second approval.
  3. Given no prior execution and no dependency, when a new script is assessed, then the risk may be
     LOW and the assessment records zero affected executions.

#### CSL-FR-039 — Restrict data access and mask simulation data

- **Priority:** Must
- **Actors:** Data Steward, Rule Author, Test Analyst
- **Statement:** The module shall give a script access only to its declared inputs, classify every
  input, require a Data Steward grant for RESTRICTED inputs, and use synthetic or masked data in
  tests and simulations.
- **Preconditions:** The version's inputs are classified; grants exist for restricted fields.
- **Trigger:** Test setup, simulation, and execution.
- **Inputs:** Input classification, grant record, dataset masking evidence.
- **Outcome:** Access is allowed only under a grant; an unpermitted restricted read fails with
  CSL-E-025 and no value is retained.
- **Rules:** CSL-BR-023, CSL-BR-029
- **Acceptance criteria:**
  1. Given a RESTRICTED input with a valid grant, when the test run uses a masked value, then the
     case executes and the evidence records the masking method.
  2. Given a RESTRICTED input without a grant, when validated or executed, then it fails with
     CSL-E-025.
  3. Given a script body that names a field outside its declared inputs, when validated, then it is
     rejected with CSL-E-001 before any data is read.

#### CSL-FR-040 — Audit authoring, approval, and execution

- **Priority:** Must
- **Actors:** Internal Auditor, Data Steward
- **Statement:** The module shall retain an immutable audit record of script creation, every content
  change, validation, review, approval, rejection, publication, supersession, retirement, access to
  restricted data, export, execution, replay, and configuration change, with actor, role, time,
  object, before and after summary, and reason.
- **Preconditions:** Audit recording is enabled for the module.
- **Trigger:** Every governed action.
- **Inputs:** Actor, role, action, object, before and after summary, reason.
- **Outcome:** An audit record exists for every action; a missing record blocks the action from
  completing.
- **Rules:** CSL-BR-015, CSL-BR-022, CSL-BR-023
- **Acceptance criteria:**
  1. Given a publication, when the audit report is run, then it shows the approver, publisher,
     version, content hash, and effective date.
  2. Given an attempt to alter a Published version, when the audit report is run, then the rejected
     attempt and the actor are recorded.
  3. Given an export of restricted test data, when the audit report is run, then the export, actor,
     grant, and row count are recorded.

### 3.12 Reporting and Standalone Operation

#### CSL-FR-041 — Provide registry, coverage, and execution reporting

- **Priority:** Should
- **Actors:** Internal Auditor, Domain Reviewer, Publisher
- **Statement:** The module shall provide the reports in §8 for the script estate, effective dates,
  jurisdiction coverage, approvals, test coverage, regression, executions, dependencies, unused
  content, alias exceptions, and audit evidence, with the stated grain, parameters, and drill-down.
- **Preconditions:** The viewer holds the report role; restricted values are masked.
- **Trigger:** Scheduled or on-demand reporting.
- **Inputs:** Registry, versions, approvals, test runs, executions, dependencies, audit records.
- **Outcome:** Reports reconcile to the underlying registry and execution records; a report that
  would expose an unmasked restricted value is blocked with CSL-E-025.
- **Rules:** CSL-BR-023, CSL-BR-025
- **Acceptance criteria:**
  1. Given 42 scripts, when the inventory report is run, then 42 rows appear and the status totals
     equal 42.
  2. Given a jurisdiction filter `AE-AJ`, when the coverage report is run, then only scripts bound
     to `AE-AJ` or inheriting into it appear, with the inheritance path shown.
  3. Given a viewer without a restricted-data grant, when an execution report containing a restricted
     input is run, then the value is masked and the masking policy is stated.

#### CSL-FR-042 — Operate the standalone authoring and test harness

- **Priority:** Must
- **Actors:** Rule Author, Test Analyst, Implementation Consultant
- **Statement:** The module shall provide a standalone harness that creates registries, scripts, and
  versions; validates and tests them; runs simulations; records approvals; and resolves scopes
  against a local jurisdiction list, without requiring a production consumer or a live jurisdiction
  registry.
- **Preconditions:** The harness is installed in a development or test profile.
- **Trigger:** Initial adoption, training, or acceptance testing.
- **Inputs:** Local jurisdiction list, synthetic fixtures, consumer request fixtures.
- **Outcome:** The complete authoring, validation, testing, approval, publication, and resolution
  lifecycle is demonstrable; production execution remains unavailable, and the harness is marked
  `DEVELOPMENT_ONLY`.
- **Rules:** CSL-BR-002, CSL-BR-012; §7.7
- **Acceptance criteria:**
  1. Given no external systems, when a script is created, validated, tested, approved, and
     published against the local list, then all steps succeed and the harness records
     `DEVELOPMENT_ONLY`.
  2. Given a production consumer request against the harness, when submitted, then it is rejected
     with CSL-E-026 because no production consumer is enabled.
  3. Given a local jurisdiction alias marked unverified, when a REGULATORY version is published,
     then publication is blocked with CSL-E-016 until the alias is verified.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

#### 4.1.1 Permitted language surface

A script version may use only the following business constructs. This list defines business
semantics, not a grammar, notation, or parser design; an implementation may choose any readable
surface that preserves these semantics.

- **Types.** `MONEY`, `DECIMAL(p,s)`, `INTEGER`, `BOOLEAN`, `STRING(n)`, `DATE`, `DATETIME`,
  `ENUM`, `RATE`, `LIST<T>`, `KEY_VALUE`, `TABLE`, `ROW`, and `JURISDICTION_CODE`. A `TABLE` has
  named columns and typed rows; a `ROW` is one typed record from a table or input; a `KEY_VALUE`
  collection has string keys and one declared value type.
- **Value forms.** Decimal, integer, boolean, string, date, datetime, enum, and jurisdiction-code
  literals; money literals with an explicit ISO 4217 currency; list, key-value, and table constants
  declared in the contract; and references to declared inputs, constants, local variables, and
  outputs. A value form never reads an undeclared field or an external source.
- **Operators.** Addition, subtraction, multiplication, division, and modulo for numeric and money
  types where the type rules permit; equality, inequality, ordering, and set membership for
  comparable types; and `AND`, `OR`, and `NOT` for booleans. `AND` and `OR` evaluate left to right
  and short-circuit: the right operand is evaluated only when the left operand does not determine
  the result. A condition is evaluated once per branch decision.
- **Statements.** Assignment to a declared local variable or output; constant and variable
  declaration; `IF` / `ELSE IF` / `ELSE`; bounded `FOR EACH` over a declared list, table, or row set;
  bounded numeric `FOR` with a declared start, end, and step; `RETURN`; `RAISE ERROR` with a declared
  error code; and `RAISE WARNING` with a declared warning code. There is no `WHILE`, no recursion, no
  dynamic code evaluation, and no jump or exception-handling construct beyond the declared error and
  warning.
- **Functions.** Only functions present in the pinned function library and permitted by the declared
  language version; the permitted functions and their semantics are listed in §4.2.1. Every function is deterministic, side-effect free, and typed. A function may
  return a declared error; it may not write, call outside the module, or depend on a clock, random
  source, or ambient state.
- **Evaluation order.** Inputs are bound once. Expressions are evaluated inside-out; operands of a
  binary operator are evaluated left to right; function arguments are evaluated left to right before
  the call; statements execute in declared order; a conditional executes only the selected branch;
  a loop executes its items in declared order. The declared order is part of the version's content
  hash and cannot vary between executions.
- **Null and missing values.** A missing optional value is distinct from zero and from an empty
  string. A missing required value is rejected with CSL-E-003. `IS_NULL(value)` is the only test that
  reliably identifies a missing value; comparing null with any value, including another null, yields
  a declared error rather than an arbitrary boolean. `COALESCE(value, fallback)` returns the fallback
  only when the value is null. Boolean null is not true, and an arithmetic operation on null raises
  the declared error unless `COALESCE` supplies a value.
- **Prohibited constructs.** External I/O, network access, file access, database access, random
  generation, clock or calendar-current-time access, user interaction, dynamic code evaluation,
  external library calls, writes to any business object, global or persistent state, recursion,
  unbounded repetition, credential or secret literals, and any attempt to read an undeclared field.
  A prohibited construct is rejected at validation with CSL-E-001 and is never deferred to execution.

#### 4.1.2 Illustrative script anatomy

The following is an anatomy illustration, not a required notation. The `body` lines are business
pseudocode. The declared contract, not the surface text, is what an implementation validates and
what the content hash protects.

```json
{
  "script_key": "DEP_SLN_MONTHLY",
  "registry": "DEPRECIATION_CORE",
  "domain": "DEPRECIATION",
  "business_object": "AssetDepreciation",
  "compliance_class": "STANDARD",
  "jurisdiction_scope": {"jurisdiction_code": "AE-AJ", "inheritance_mode": "OVERRIDE"},
  "language_version": "1.0",
  "effective_from": "2026-07-01",
  "inputs": [
    {"name": "cost", "data_type": "MONEY", "required": true, "currency_binding": "FIXED"},
    {"name": "residual", "data_type": "MONEY", "required": true, "currency_binding": "FIXED"},
    {"name": "life_periods", "data_type": "INTEGER", "required": true},
    {"name": "period_index", "data_type": "INTEGER", "required": true}
  ],
  "constants": [
    {"name": "MAX_LIFE", "data_type": "INTEGER", "value": "600"}
  ],
  "outputs": [
    {"name": "period_depreciation", "data_type": "MONEY", "scale": 2,
     "rounding_mode": "HALF_UP", "currency_binding": "FIXED"},
    {"name": "depreciable_base", "data_type": "MONEY", "scale": 2,
     "rounding_mode": "HALF_UP", "currency_binding": "FIXED"}
  ],
  "errors": [
    {"code": "ERR_RESIDUAL_GT_COST", "message": "Residual value exceeds cost."},
    {"code": "ERR_PERIOD_OUT_OF_RANGE", "message": "Period index is outside the useful life."}
  ],
  "warnings": [
    {"code": "WARN_RESIDUAL_LOW", "message": "Residual value is below five percent of cost."}
  ],
  "body": [
    "IF residual > cost THEN RAISE ERROR ERR_RESIDUAL_GT_COST",
    "IF life_periods <= 0 OR life_periods > MAX_LIFE THEN RAISE ERROR ERR_PERIOD_OUT_OF_RANGE",
    "IF period_index < 1 OR period_index > life_periods THEN RAISE ERROR ERR_PERIOD_OUT_OF_RANGE",
    "LET depreciable := cost - residual",
    "IF residual < cost * 0.05 THEN RAISE WARNING WARN_RESIDUAL_LOW",
    "LET period_depreciation := ROUND_HALF_UP(depreciable / life_periods, 2)",
    "LET depreciable_base := depreciable",
    "RETURN period_depreciation, depreciable_base"
  ]
}
```

The illustration shows the required anatomy: identity and ownership, domain and business object,
jurisdiction scope, language version, effective date, declared inputs with types and currency
bindings, constants, outputs with scale and rounding, declared errors and warnings, and a body that
uses only the permitted statements.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| CSL-BR-001 | A script may use only the statements, operators, and types permitted by its declared language version. | Every version | Validation and publication | CSL-E-001 |
| CSL-BR-002 | A script may not perform external I/O, network, file, database, random, clock, user-interaction, or other side-effecting operations. | Every version | Validation and execution | CSL-E-001 |
| CSL-BR-003 | Inputs are read-only; only declared local variables and constants may be assigned or read. | Every version | Validation | CSL-E-001 |
| CSL-BR-004 | Every required output is assigned on every successful return path, and no output is returned on failure. | Every version | Validation and execution | CSL-E-004 |
| CSL-BR-005 | Money and rates are exact decimals; monetary values preserve currency, and cross-currency arithmetic requires explicit conversion. | Every version | Validation and execution | CSL-E-006 |
| CSL-BR-006 | Missing, zero, and negative values are distinct; a missing required value is rejected rather than treated as zero. | Every version | Validation and execution | CSL-E-003 |
| CSL-BR-007 | Repetition is bounded by a declared collection or range and limited by configuration; recursion and unbounded loops are prohibited. | Every version | Validation and execution | CSL-E-009 |
| CSL-BR-008 | Only deterministic, side-effect-free functions from the pinned function library may be called. | Every version | Validation and execution | CSL-E-011 |
| CSL-BR-009 | A version may leave Draft only when metadata, declared contract, effective dates, owner, compliance class, and jurisdiction scope are complete. | Every script | Submission | CSL-E-012 |
| CSL-BR-010 | A Published or Superseded version is immutable; changes create a new version with a new content hash. | Published versions | Edit attempt | CSL-E-015 |
| CSL-BR-011 | Exactly one version is effective per script, scope, and date; effective windows never overlap, and a later Published version supersedes the prior one. | Every script | Publication and resolution | CSL-E-013 |
| CSL-BR-012 | Every jurisdiction code or alias resolves to exactly one canonical code on the as-of date. | Jurisdiction-scoped scripts | Scope creation and resolution | CSL-E-017 |
| CSL-BR-013 | Resolution order is explicit legal-entity assignment, most specific jurisdiction, parent inheritance, then global fallback. | Jurisdiction-scoped scripts | Resolution | CSL-E-014 |
| CSL-BR-014 | A mandatory parent script cannot be replaced by a child override without the authority in CSL-BR-018. | Mandatory scripts | Scope creation and publication | CSL-E-018 |
| CSL-BR-015 | The author of a version cannot review, approve, or publish that version. | Every version | Review and publication | CSL-E-019 |
| CSL-BR-016 | A REGULATORY script, or a HIGH_IMPACT script in a regulatory domain, requires an independent regulatory review, legal source, and review date. | Regulatory scripts | Approval and publication | CSL-E-020 |
| CSL-BR-017 | A HIGH_IMPACT change or an impact assessment that requires dual control needs two independent approvals. | High-impact changes | Approval | CSL-E-019 |
| CSL-BR-018 | An override of a mandatory script requires a documented legal basis, regulatory approval, and the publisher's explicit authority. | Mandatory scripts | Publication | CSL-E-018 |
| CSL-BR-019 | Approval requires a passing test run on the current content hash and coverage at or above the configured threshold. | Every version | Approval | CSL-E-021 |
| CSL-BR-020 | A material regression difference must be explicitly approved before publication. | Changed versions | Publication | CSL-E-022 |
| CSL-BR-021 | A consumer idempotency key maps to at most one evaluation per script and scope; an identical replay returns the original result. | Every execution | Execution | CSL-E-023 |
| CSL-BR-022 | Every execution records the version, content hash, input snapshot, input hash, outputs, and result hash. | Every execution | Execution | CSL-E-027 |
| CSL-BR-023 | A RESTRICTED input is read only under a recorded Data Steward grant and is never stored unmasked in test evidence. | Restricted inputs | Test and execution | CSL-E-025 |
| CSL-BR-024 | A published version pins its dependencies and cannot participate in a cycle or depend on unpublished content. | Every published version | Publication and dependency refresh | CSL-E-024 |
| CSL-BR-025 | Publication must occur before the configured freeze point for the effective date unless an authorized emergency release is recorded. | Effective-dated changes | Publication | CSL-E-029 |
| CSL-BR-026 | A scope must have no effective-date gap while a script is Active unless the gap is explicitly approved and reported. | Every active script | Resolution and reporting | CSL-E-014 |
| CSL-BR-027 | A consumer or domain must be enabled for production execution before its requests are accepted. | Every consumer | Execution | CSL-E-026 |
| CSL-BR-028 | A Retired version or script accepts no new execution; replay of historical executions remains available. | Retired content | Execution | CSL-E-015 |
| CSL-BR-029 | Test and simulation data must be synthetic or masked; direct identifiers and restricted values may not be used. | Test and simulation | Test setup | CSL-E-025 |
| CSL-BR-030 | A script body may not contain credentials, secrets, connection strings, or personal data values. | Every version | Validation and review | CSL-E-001 |

### 4.2 Calculation Rules

#### 4.2.1 Function catalog

The following functions are the permitted deterministic functions for language version `1.0`. A
function not listed here, or not present in the pinned function library, is rejected with CSL-E-011.
Every function is side-effect free. A money argument and a money result preserve the currency; a
function that receives two different currencies raises CSL-E-006 unless it is `CONVERT`.

| Function | Category | Signature and result | Rule and edge cases |
|---|---|---|---|
| `ABS` | Numeric | `ABS(x)` → same numeric or money type | Returns the magnitude; sign is removed. |
| `MINIMUM` | Numeric | `MINIMUM(a, b, ...)` → same type | Returns the smallest argument; all arguments share a type and currency. |
| `MAXIMUM` | Numeric | `MAXIMUM(a, b, ...)` → same type | Returns the largest argument; all arguments share a type and currency. |
| `ROUND_HALF_UP` | Rounding | `ROUND_HALF_UP(x, scale)` → decimal or money | Ties away from zero; scale 0–3 for money. |
| `ROUND_HALF_EVEN` | Rounding | `ROUND_HALF_EVEN(x, scale)` → decimal or money | Ties to the nearest even digit; used only when a jurisdiction requires it. |
| `ROUND_DOWN` | Rounding | `ROUND_DOWN(x, scale)` → decimal or money | Rounds toward zero. |
| `ROUND_UP` | Rounding | `ROUND_UP(x, scale)` → decimal or money | Rounds away from zero. |
| `TRUNCATE` | Rounding | `TRUNCATE(x, scale)` → decimal or money | Discards digits after the scale without rounding. |
| `CEILING` | Rounding | `CEILING(x)` → integer | Smallest integer greater than or equal to `x`. |
| `FLOOR` | Rounding | `FLOOR(x)` → integer | Largest integer less than or equal to `x`. |
| `CAP` | Boundary | `CAP(value, cap)` → same numeric or money type | Returns `MINIMUM(value, cap)`; preserves currency and sign. |
| `FLOOR_AT` | Boundary | `FLOOR_AT(value, floor)` → same numeric or money type | Returns `MAXIMUM(value, floor)`; preserves currency and sign. |
| `SLN` | Depreciation | `SLN(cost, residual, life, period_index)` → money | Straight-line amount for the period; the final period takes the remaining depreciable base. |
| `DB` | Depreciation | `DB(cost, residual, life, period_index, factor)` → money | Declining-balance amount with residual floor and accumulated cap; period index is 1-based. |
| `SYD` | Depreciation | `SYD(cost, residual, life, period_index)` → money | Sum-of-years amount for the period; denominator is `life × (life + 1) / 2`. |
| `UOP` | Depreciation | `UOP(cost, residual, total_units, units_used)` → money | Units-of-production amount, capped at the remaining depreciable base. |
| `ADD_DAYS` | Date | `ADD_DAYS(date, n)` → date | Adds calendar days; `n` may be negative. |
| `ADD_MONTHS` | Date | `ADD_MONTHS(date, n)` → date | Adds calendar months, clamping to the last valid day. |
| `LAST_DAY` | Date | `LAST_DAY(date)` → date | Returns the last day of the month containing the date. |
| `DAYS_BETWEEN` | Date | `DAYS_BETWEEN(from_date, to_date)` → integer | Positive when `to_date` is later; negative when earlier; actual calendar days. |
| `MONTHS_BETWEEN` | Date | `MONTHS_BETWEEN(from_date, to_date)` → decimal | Whole months plus a fractional day part, with the convention declared by the script. |
| `YEAR_OF` | Date | `YEAR_OF(date)` → integer | Returns the four-digit calendar year. |
| `PRORATE_DAYS` | Date | `PRORATE_DAYS(amount, days_in_period, days_in_basis)` → money | `amount × days_in_period / days_in_basis`, rounded at the output point; used for actual-day proration. |
| `LOOKUP` | Lookup | `LOOKUP(table, key, value_column, default)` → declared value type | Returns the value of the first matching row; no match returns `default` or the declared error if no default. |
| `TIER_MARGINAL` | Lookup | `TIER_MARGINAL(amount, tier_table, rate_column)` → money | Marginal tier calculation per CSL-CALC-002; slices are not rounded before the final result. |
| `BAND_FLAT` | Lookup | `BAND_FLAT(amount, band_table, rate_column)` → money | Flat band calculation per CSL-CALC-002; the whole amount uses one rate. |
| `SUM` | Aggregate | `SUM(list)` → numeric or money | Sums a declared list; an empty list returns zero; mixed currencies are rejected. |
| `COUNT` | Aggregate | `COUNT(list)` → integer | Counts items; an empty list returns zero. |
| `AVERAGE` | Aggregate | `AVERAGE(list)` → decimal or money | Sum divided by count; an empty list is an error. |
| `MINIMUM_OF` | Aggregate | `MINIMUM_OF(list)` → same item type | Smallest item; an empty list is an error. |
| `MAXIMUM_OF` | Aggregate | `MAXIMUM_OF(list)` → same item type | Largest item; an empty list is an error. |
| `CONVERT` | Currency | `CONVERT(amount, from_currency, to_currency, rate_type, effective_date)` → money | Uses an approved rate input or the optional currency view; direct conversion rounds once at the target minor units; records the rate. |
| `NORMALIZE_JURISDICTION` | Jurisdiction | `NORMALIZE_JURISDICTION(value, as_of_date)` → jurisdiction code | Applies CSL-ALG-004; unknown code raises CSL-E-016 and ambiguous alias raises CSL-E-017. |
| `IS_IN_JURISDICTION` | Jurisdiction | `IS_IN_JURISDICTION(code, ancestor_code)` → boolean | True when `code` equals or descends from `ancestor_code` in the active hierarchy. |
| `JURISDICTION_LEVEL` | Jurisdiction | `JURISDICTION_LEVEL(code)` → enum | Returns `GLOBAL`, `REGION`, `COUNTRY`, `SUBDIVISION`, `FREE_ZONE`, or `LEGAL_ENTITY`. |
| `IS_NULL` | Validation | `IS_NULL(value)` → boolean | The only reliable test for a missing value. |
| `COALESCE` | Validation | `COALESCE(value, fallback)` → same type as `value` | Returns `fallback` only when `value` is null; otherwise returns `value`. |
| `IN` | Validation | `IN(value, list)` → boolean | True when the value equals an item in the declared list; null is not a member. |

A function that is deprecated remains executable for a published version that pinned it. A function
that is retired cannot be referenced by a new version. The function library version is part of the
script version's dependency evidence and content hash.

#### CSL-CALC-001 — Money, rate, rounding, and output residual

- **Inputs:** Money amount, rate, declared output scale (0–3), rounding mode, optional list of output components.
- **Formula:** `ROUND_MODE(amount × rate, output_scale)`, where rounding is applied once at the
  declared output. Internal multiplication is carried at 6 decimal places for amounts and 12 decimal
  places for rates.
- **Rounding point and mode:** Each declared output is rounded once. The default is `HALF_UP`, ties
  away from zero. A jurisdiction may require `HALF_EVEN`, `DOWN`, or `UP`; the mode is part of the
  output contract.
- **Sign convention:** Money is signed; negative values are permitted only when the output declares
  `allow_negative = true`. Rounding is symmetric around zero.
- **Residual rule:** When a script returns several components that must add to a declared total, the
  sum of rounded components is compared with the rounded total. A residual within one minor unit is
  assigned to the largest component; a larger residual is an error, not a silent adjustment.
- **Edge cases:** Rate zero yields zero tax; a missing rate is an error; a scale outside 0–3 for a
  currency is rejected; a negative amount follows the sign policy.
- **Worked example:** `line_amount = 1234.56 USD`, `rate = 0.075000000000`.
  `tax = ROUND_HALF_UP(1234.56 × 0.075, 2) = ROUND_HALF_UP(92.592, 2) = 92.59 USD`.
  `total = 1234.56 + 92.59 = 1327.15 USD`.
  `discount = ROUND_HALF_UP(1327.15 × 0.02, 2) = ROUND_HALF_UP(26.543, 2) = 26.54 USD`.
  `payable = 1327.15 − 26.54 = 1300.61 USD`.
  Residual example: `100.00` split into three equal components gives `33.33`, `33.33`, `33.33`,
  sum `99.99`; the `0.01` residual is assigned to the largest component, producing `33.34`.

#### CSL-CALC-002 — Tier and band lookup

- **Inputs:** Amount, ordered tier or band table, rate per tier or band, amount basis.
- **Formula (marginal tier):**
  `tier_amount = Σ over bands of MAX(0, MIN(amount, band_to) − band_from) × band_rate`, with the last
  band unbounded. The final result is rounded once at the output scale.
- **Formula (flat band):** find the first band where `band_from ≤ amount < band_to`, then
  `band_amount = ROUND(amount × band_rate, output_scale)`.
- **Rounding point:** After all band slices are summed, once per declared output. Intermediate slice
  amounts are not rounded.
- **Sign convention:** A negative amount is rejected unless the script declares a negative basis;
  zero returns zero.
- **Edge cases:** A boundary value belongs to the upper band (`from` inclusive, `to` exclusive); an
  amount above the last threshold uses the last open band; a missing band for the amount raises the
  declared business error.
- **Worked example:** Tiers: `0.00–49999.99` at 0%, `50000.00–99999.99` at 5%,
  `100000.00` and above at 10%. For `120000.00`:
  `(50000 × 0) + (50000 × 0.05) + (20000 × 0.10) = 0 + 2500.00 + 2000.00 = 4500.00`.
  Flat band for the same amount: `120000 × 0.10 = 12000.00`. At exactly `100000.00`, marginal is
  `2500.00` and flat is `10000.00`.

#### CSL-CALC-003 — Depreciation helper amounts

- **Inputs:** Cost, residual, life in periods, period index (1-based), declining factor, total units,
  units used in the period.
- **Formulas:**
  - Straight line: `SLN = (cost − residual) / life`, with the final period taking the remaining
    depreciable base.
  - Declining balance: `rate = factor / life`; `DB = MIN(nbv × rate, depreciable_base − accumulated)`;
    `nbv` is cost minus accumulated depreciation.
  - Sum-of-years: `SYD = (cost − residual) × (life − period + 1) / (life × (life + 1) / 2)`.
  - Units of production: `UOP = MIN((cost − residual) × units_used / total_units, depreciable_base − accumulated)`.
- **Rounding point:** Each period amount is rounded to the currency's minor units. The final period
  is the remaining depreciable base, so the cumulative total equals `cost − residual` exactly.
- **Sign convention:** Cost, residual, life, units, and factor are non-negative; accumulated
  depreciation is positive. NBV is never below residual.
- **Edge cases:** Residual equal to cost yields zero depreciation; life zero is an error; factor zero
  yields zero; units greater than total units are capped; a period index beyond life returns zero or
  the declared error.
- **Worked examples:**
  - `SLN`: cost `120000.00 AED`, residual `20000.00 AED`, life 5 → `20000.00` per year; period 3 is
    `20000.00`.
  - `DB`: cost `100000.00 AED`, residual `10000.00 AED`, life 5, factor 2 → rate `0.4`; years 1–5
    are `40000.00`, `24000.00`, `14400.00`, `8640.00`, `2960.00`; cumulative `90000.00`.
  - `SYD`: `(100000 − 10000) × 5/15 = 30000.00`, then `24000.00`, `18000.00`, `12000.00`,
    `6000.00`; cumulative `90000.00`.
  - `UOP`: cost `50000.00 AED`, residual `5000.00 AED`, total units `100000`, units used `12500` →
    `45000 × 12500 / 100000 = 5625.00`.

#### CSL-CALC-004 — Date and duration proration

- **Inputs:** Amount, period start, period end, day-count convention, annual or monthly basis.
- **Formula (actual/actual):** `amount × actual_days_in_period / actual_days_in_basis_year`.
- **Formula (30/360):** `amount × days_360 / 360`, where each full month counts 30 days and the
  end-date rule is declared by the script.
- **Formula (whole months):** `amount × whole_months / months_in_basis`.
- **Rounding point:** Once at the declared output scale after proration.
- **Sign convention:** A positive amount prorated over a positive period is positive; a reversed
  period is an error.
- **Edge cases:** Leap year uses 366 days; a period ending on month-end uses the last valid day; a
  zero-length period returns zero or the declared error; dates before the evaluation date do not
  change the calculation.
- **Worked example:** Annual amount `20000.00 AED`, period `2026-01-01` to `2026-06-30` is 181 days
  (2026 is not a leap year): `20000 × 181 / 365 = 9917.808219... → 9917.81 AED`. For
  `2028-01-01` to `2028-06-30` (182 days in a leap year): `20000 × 182 / 366 = 9945.355191... →
  9945.36 AED`. Whole-month basis: `20000 × 6 / 12 = 10000.00 AED`.

#### CSL-CALC-005 — Jurisdiction specificity and version resolution

- **Inputs:** Script, canonical jurisdiction, jurisdiction hierarchy, legal-entity assignment,
  as-of date, published versions with effective windows.
- **Specificity rank:** `GLOBAL = 0`, `REGION = 1`, `COUNTRY = 2`, `SUBDIVISION = 3`,
  `FREE_ZONE = 4`, `LEGAL_ENTITY = 5`. An explicit legal-entity assignment outranks all
  jurisdiction-only scopes.
- **Resolution rule:** Build the candidate path from the most specific jurisdiction to global. For
  each level, select the Published version whose `effective_from ≤ as_of_date` and whose
  `effective_to` is absent or `≥ as_of_date`. The first level with exactly one candidate wins. Two
  candidates at the same level are a conflict; no candidate at any level is a missing-version error.
- **Version tie-break:** Within one level, only one Published version may cover a date. A later
  `effective_from` does not silently win over an overlapping earlier version.
- **Worked example:** Versions: `v0` GCC `2023-01-01`–`2024-12-31`; `v1` AE `2025-01-01`–
  `2025-12-31`; `v2` AE `2026-01-01`–open; `v3` AE-AJ `2026-01-01`–open.
  - `AE-AJ` on `2024-06-30` → `v0` (global fallback; no AE version yet).
  - `AE-AJ` on `2025-06-30` → `v1` (inherited from AE).
  - `AE-AJ` on `2026-06-30` → `v3` (subdivision override).
  - `AE-DU` on `2026-06-30` → `v2` (inherited from AE).
  - If two AE versions both start `2026-01-01`, resolution fails with CSL-E-013.

#### CSL-CALC-006 — Test coverage and gate

- **Inputs:** Decision branches in the validated version, active test cases, boundary declarations,
  configured thresholds.
- **Formula:** `branch_coverage = covered_branches / total_branches × 100`, rounded half-up to two
  decimals. `boundary_coverage = covered_boundary_checks / required_boundary_checks × 100`, rounded
  half-up to two decimals. Gate passes when both are at or above the threshold for the compliance
  class.
- **Boundary check definition:** For each declared boundary, at least one test at the boundary and
  one immediately on each side, unless the side is outside the valid domain.
- **Edge cases:** A version with no decision branch has `100.00%` branch coverage by definition; a
  blocked test counts as not covered; a retired test does not count.
- **Worked example:** Four branches, tests cover three → `3 / 4 × 100 = 75.00%`. Gate is `100%`, so
  approval is blocked with CSL-E-021. Adding the missing branch test yields `4 / 4 = 100.00%` and
  the gate passes. Boundary coverage with three of four required checks is `75.00%`.

#### CSL-CALC-007 — Regression variance

- **Inputs:** Baseline result, candidate result, data type, tolerance.
- **Formula:** `absolute_variance = ABS(candidate − baseline)`;
  `relative_variance = ABS(candidate − baseline) / ABS(baseline)` when baseline is not zero,
  reported as a percentage to six decimal places.
- **Tolerance:** Money and integer values require exact equality after declared rounding. Rates and
  decimals allow a declared tolerance no greater than `0.000000000001`. A difference above tolerance
  is a changed row.
- **Edge cases:** Baseline zero with candidate non-zero is a change with undefined relative variance,
  reported as `n/a`; both zero is unchanged; a currency or scale change is a contract change and is
  always material.
- **Worked example:** Baseline `1300.61 USD`, candidate `1300.60 USD`: absolute variance `0.01`;
  relative variance `0.01 / 1300.61 = 0.000007688...`, reported as `0.000769%`. One changed row out
  of 120 is `0.83%` of rows.

#### CSL-CALC-008 — Execution limit consumption

- **Inputs:** Configured step, iteration, collection, output, and time limits; actual consumption.
- **Formula:** `utilization_percent = consumed / limit × 100`, rounded half-up to two decimals.
  Execution fails when any consumption exceeds its limit; no partial outputs are released.
- **Step counting:** One step per evaluated statement, one per function call, and one per loop
  iteration. The counting rule is fixed for a language version and stated in the validation report.
- **Edge cases:** A limit of zero disables that dimension only where configuration permits; a
  collection exactly at the limit is accepted; a timeout records the steps consumed before failure.
- **Worked example:** Limits: 10,000 steps, 1,000 iterations, 500 collection items, 50 outputs,
  5 seconds. A script with 3 components consumes 120 base steps plus 45 per component = `255`
  steps (`2.55%`), 3 iterations (`0.30%`), a largest collection of 3 (`0.60%`), 3 outputs (`6.00%`),
  and `0.42` seconds (`8.40%`). All are within limits.

#### CSL-CALC-009 — Currency conversion

- **Inputs:** Money amount, source currency, target currency, rate, rate type, rate date, rate source.
- **Formula:** `converted = ROUND_HALF_UP(amount × rate, MINOR_UNITS(target))`, where the rate is
  quoted as 1 unit of source = rate units of target. Inverse rates are rounded to 12 decimal places
  before use; the inversion is recorded.
- **Triangulation:** Convert to the functional currency first, then to the target, rounding only at
  the final step unless a jurisdiction requires intermediate rounding.
- **Edge cases:** Same source and target returns the amount unchanged; a missing or unapproved rate
  is an error; a rate with fewer than 12 significant digits is rejected; a stale rate follows the
  script's declared fallback.
- **Worked example:** `1000.00 AED × 0.272300000000 = 272.30 USD`. Inverse:
  `1 / 0.2723 = 3.672420124862` (12 decimal places); `272.30 × 3.672420124862 = 999.999999999923 →
  1000.00 AED`.

### 4.3 Validation Rules

These local validation checks are run by CSL-ALG-001. They are not separate requirement identifiers.

| Check | Condition | Timing | Error | Related rule |
|---|---|---|---|---|
| V-01 | Body references a name not declared as input, constant, variable, or function. | Validation | CSL-E-001 | CSL-BR-001 |
| V-02 | Body performs a prohibited operation or contains a secret-like literal. | Validation | CSL-E-001 | CSL-BR-002, CSL-BR-030 |
| V-03 | An operand type is incompatible with the operator or function signature. | Validation | CSL-E-002 | CSL-BR-005 |
| V-04 | A required input has no value at execution. | Execution | CSL-E-003 | CSL-BR-006 |
| V-05 | A required output is not assigned on a return path. | Validation | CSL-E-004 | CSL-BR-004 |
| V-06 | A division or modulo has a zero divisor on an evaluated path. | Execution | CSL-E-005 | CSL-BR-005 |
| V-07 | Two currencies are combined without conversion. | Validation and execution | CSL-E-006 | CSL-BR-005 |
| V-08 | Output scale or rounding mode is invalid for the type. | Validation | CSL-E-007 | CSL-BR-005 |
| V-09 | Declared collection maximum exceeds the configured collection limit. | Validation | CSL-E-008 | CSL-BR-007 |
| V-10 | Loop maximum exceeds the configured iteration limit or recursion is present. | Validation | CSL-E-009 | CSL-BR-007 |
| V-11 | Step, output, or time consumption exceeds its limit. | Execution | CSL-E-010 | CSL-BR-007 |
| V-12 | Function is unknown, retired, or incompatible with the language version. | Validation | CSL-E-011 | CSL-BR-008 |
| V-13 | Metadata, declared contract, change reason, or effective date is incomplete. | Submission | CSL-E-012 | CSL-BR-009 |
| V-14 | Effective windows overlap or an end date precedes a start date. | Publication | CSL-E-013 | CSL-BR-011 |
| V-15 | No published version exists for the scope and as-of date. | Resolution | CSL-E-014 | CSL-BR-013 |
| V-16 | Version is not Published or is Retired. | Execution | CSL-E-015 | CSL-BR-028 |
| V-17 | Jurisdiction code is unknown or outside the hierarchy. | Scope creation and resolution | CSL-E-016 | CSL-BR-012 |
| V-18 | Alias maps to zero or more than one canonical code. | Normalisation | CSL-E-017 | CSL-BR-012 |
| V-19 | Mandatory parent is overridden without authority. | Publication | CSL-E-018 | CSL-BR-014 |
| V-20 | Author, reviewer, approver, or publisher conflict. | Approval | CSL-E-019 | CSL-BR-015 |
| V-21 | Regulatory review, legal source, or review date is missing or expired. | Publication | CSL-E-020 | CSL-BR-016 |
| V-22 | Coverage is below the configured gate. | Approval | CSL-E-021 | CSL-BR-019 |
| V-23 | Material regression difference is unapproved. | Publication | CSL-E-022 | CSL-BR-020 |
| V-24 | Idempotency key is reused with a different input hash. | Execution | CSL-E-023 | CSL-BR-021 |
| V-25 | Dependency cycle, unpublished dependency, or broken pin. | Validation and publication | CSL-E-024 | CSL-BR-024 |
| V-26 | Restricted input has no grant or masking evidence is absent. | Test and execution | CSL-E-025 | CSL-BR-023 |
| V-27 | Consumer or domain is not enabled for production. | Execution | CSL-E-026 | CSL-BR-027 |
| V-28 | Content hash differs from the approved or published hash. | Execution | CSL-E-027 | CSL-BR-022 |
| V-29 | Test case or simulation evidence is invalid or incomplete. | Test and publication | CSL-E-028 | CSL-BR-019 |
| V-30 | Publication occurs inside the effective-date freeze window without emergency authority. | Publication | CSL-E-029 | CSL-BR-025 |
| V-31 | Rule pack is missing, incompatible, or not effective for the jurisdiction and date. | Publication | CSL-E-030 | CSL-BR-016 |

### 4.4 Error Catalog

Errors are grouped by capability. Every error is a business error with a business message and a
recovery path; technical stack traces, parser positions, and internal identifiers are never shown to
a business actor.

#### 4.4.1 Language, Types, and Evaluation

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| CSL-E-001 | Undeclared reference, prohibited operation, or secret-like literal | "The rule uses content that is not permitted or not declared." | Remove or declare the reference; use a permitted function. |
| CSL-E-002 | Type mismatch or invalid operand | "A value in the rule has the wrong type for this operation." | Correct the declaration or the expression. |
| CSL-E-003 | Required input missing | "A required value was not supplied to the rule." | Supply the value or make it optional with a declared default. |
| CSL-E-004 | Required output not assigned | "The rule did not produce a required result." | Assign the output on every successful path. |
| CSL-E-005 | Division or modulo by zero | "The rule cannot divide by zero." | Add a guard or correct the input. |
| CSL-E-006 | Currency mismatch or missing rate | "Amounts in different currencies cannot be combined without a conversion." | Convert explicitly or correct the currency. |
| CSL-E-007 | Invalid scale or rounding mode | "The declared rounding is not valid for this result type." | Use a permitted scale and mode. |
| CSL-E-008 | Collection exceeds limit | "The rule received more items than it may process." | Reduce the collection or split the rule. |
| CSL-E-009 | Iteration limit or recursion | "The rule repeats more times than permitted." | Bound the loop or remove recursion. |
| CSL-E-010 | Step, output, or time limit exceeded | "The rule took longer than the permitted execution limit." | Simplify the rule or raise the limit through review. |
| CSL-E-011 | Unknown, retired, or incompatible function | "The rule uses a function that is not available in this language version." | Use a supported function or upgrade the version. |
| CSL-E-012 | Incomplete metadata, contract, change reason, or effective date | "The rule is not complete enough for review." | Complete the declared contract. |

#### 4.4.2 Registry, Jurisdiction, and Versioning

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| CSL-E-013 | Effective window overlap or invalid window | "The effective dates conflict with another published version." | Correct the dates or retire the conflicting version. |
| CSL-E-014 | No effective version for scope and date | "No published rule applies to this jurisdiction on this date." | Publish a version, extend the window, or correct the date. |
| CSL-E-015 | Version not Published, or already Retired | "This rule version cannot be used for a new execution." | Use a published version or publish a new one. |
| CSL-E-016 | Unknown jurisdiction code | "The jurisdiction code is not recognized." | Correct the code or add a verified local entry. |
| CSL-E-017 | Ambiguous or missing alias | "The jurisdiction alias does not resolve to one code." | Correct the alias table and revalidate. |
| CSL-E-018 | Mandatory override not authorized | "This local rule cannot replace a mandatory rule without approval." | Obtain the required legal and regulatory authority. |
| CSL-E-019 | Segregation-of-duties or dual-control violation | "The same person cannot perform these steps." | Assign an independent actor or second approver. |
| CSL-E-020 | Regulatory review missing or expired | "The regulatory review is missing, invalid, or out of date." | Obtain a current independent regulatory review. |

#### 4.4.3 Approval, Testing, Execution, and Evidence

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| CSL-E-021 | Coverage gate not met | "The rule has not been tested across all required branches." | Add the missing test cases and rerun. |
| CSL-E-022 | Unapproved regression difference | "The change alters results and has not been approved." | Review the difference and record approval or correct the rule. |
| CSL-E-023 | Idempotency conflict | "A different request used the same execution key." | Use a new key or correct the inputs. |
| CSL-E-024 | Dependency cycle or broken dependency | "The rule depends on content that is unavailable or circular." | Publish the dependency or remove the cycle. |
| CSL-E-025 | Restricted data without grant or masking | "The request uses restricted data that is not authorised or not masked." | Obtain a grant or use synthetic or masked data. |
| CSL-E-026 | Consumer or domain not enabled | "This consumer is not enabled to execute rules in production." | Enable the consumer through configuration and approval. |
| CSL-E-027 | Content hash mismatch | "The rule content does not match the approved content." | Re-publish the correct content; investigate the substitution. |
| CSL-E-028 | Invalid test case or simulation evidence | "The test evidence is incomplete or does not match this version." | Correct the test case and rerun. |
| CSL-E-029 | Freeze window active | "The effective date is too close for a controlled publication." | Use a later effective date or an authorized emergency release. |
| CSL-E-030 | Rule pack missing or incompatible | "The required rule pack is missing, expired, or incompatible." | Resolve the pack or correct the dependency. |

## 5. Algorithms

Algorithms are business decision procedures, not implementation designs. They define the decisions
an implementation must make and the evidence it must retain. Every algorithm is deterministic and
uses only the values named in its inputs. Algorithm pseudocode may use recursion for a bounded graph
traversal; that is an analysis technique, not a construct available to a script.

### 5.1 CSL-ALG-001 — Validate a script version

```text
ALGORITHM CSL-ALG-001 — Validate a script version

INPUT:
  version: ScriptVersion
  language: LanguageVersion
  library: FunctionLibrary
  jurisdiction: JurisdictionView
OUTPUT:
  findings: list<Finding>              // severity, code, location, message
  verdict: enum(PASS | FAIL)

PRECONDITIONS:
  - version.status = Draft
  - language.status = Published
  - library.status = Published

POSTCONDITIONS:
  - verdict = PASS only when findings contain no BLOCKING entry
  - every finding names a local error code and a business-readable location

STEPS:
  1. LET findings := empty list
  2. CHECK metadata: registry, script key, name, purpose, domain, business object,
     compliance class, owner, language version, effective dates, change reason
     IF any required metadata is absent THEN ADD Finding(BLOCKING, CSL-E-012)
  3. CHECK jurisdiction: normalise version.scope.jurisdiction_code by CSL-ALG-004
     IF unknown or ambiguous THEN ADD Finding(BLOCKING, CSL-E-016 or CSL-E-017)
  4. BUILD symbol table from declared inputs, constants, local variables, outputs, and
     functions available in the pinned library
  5. CHECK every reference in version.body_text resolves in the symbol table
     IF unresolved THEN ADD Finding(BLOCKING, CSL-E-001)
  6. CHECK every operation against the type rules of §4.1
     IF incompatible THEN ADD Finding(BLOCKING, CSL-E-002)
  7. CHECK every required output is assigned on every successful return path
     IF missing THEN ADD Finding(BLOCKING, CSL-E-004)
  8. CHECK every repetition has a declared bound within the configured limits
     IF unbounded or above limit THEN ADD Finding(BLOCKING, CSL-E-009)
  9. CHECK dependencies by CSL-ALG-005
     IF cycle or unpublished target THEN ADD Finding(BLOCKING, CSL-E-024)
 10. CHECK prohibited operations and secret-like literals
     IF present THEN ADD Finding(BLOCKING, CSL-E-001)
 11. IF findings contain any BLOCKING entry THEN LET verdict := FAIL
     ELSE LET verdict := PASS
 12. RETURN findings, verdict

ERRORS:
  - CSL-E-001, CSL-E-002, CSL-E-004, CSL-E-009, CSL-E-012, CSL-E-016, CSL-E-017, CSL-E-024

EXAMPLE:
  Draft version declares inputs net_amount (MONEY) and jurisdiction_code
  (JURISDICTION_CODE) and output tax_amount (MONEY, scale 2). The body references rate,
  which is not declared, and omits tax_amount on the ELSE path.
  → findings: CSL-E-001 at the rate reference; CSL-E-004 at the ELSE return; verdict FAIL.
  After declaring rate and assigning tax_amount on both paths, validation returns no
  BLOCKING findings and verdict PASS.
```

### 5.2 CSL-ALG-002 — Evaluate a script deterministically

```text
ALGORITHM CSL-ALG-002 — Evaluate a published version

INPUT:
  version: ScriptVersion
  inputs: map<name, typed value>
  as_of_date: date
  limits: ExecutionLimits
OUTPUT:
  outputs: map<name, typed value>
  warnings: list<Warning>
  evidence: ExecutionEvidence
  status: enum(Succeeded | Failed)

PRECONDITIONS:
  - version.status in (Published, Superseded)
  - inputs contain every required input and no undeclared key
  - dependency versions are the pinned versions

POSTCONDITIONS:
  - every required output has exactly one value
  - evidence records version, content hash, input hash, step count, iteration count
  - no output is returned when status = Failed

STEPS:
  1. BIND inputs as read-only values of their declared types
  2. IF a required input is missing THEN RAISE CSL-E-003
  3. LET steps := 0; LET iterations := 0
  4. EVALUATE statements in declared order:
       FOR EACH statement:
         IF steps + 1 > limits.max_steps THEN RAISE CSL-E-010
         LET steps := steps + 1
         IF statement is a conditional THEN evaluate the condition once and execute
            only the selected branch
         IF statement is a bounded loop THEN
            CHECK collection size <= limits.max_collection ELSE RAISE CSL-E-008
            FOR EACH item IN declared order:
              IF iterations + 1 > limits.max_iterations THEN RAISE CSL-E-009
              LET iterations := iterations + 1
              execute the loop body
         IF statement is a function call THEN evaluate arguments once, left to right,
            and call the pinned deterministic function
         IF statement raises a declared error THEN STOP and RETURN Failed with the code
         IF statement raises a declared warning THEN RECORD warning and continue
  5. ROUND each declared output once at its declared scale and mode by CSL-CALC-001
  6. IF a required output is absent THEN RAISE CSL-E-004
  7. LET evidence := version, content_hash, input_hash, as_of_date, steps, iterations,
     dependency versions, result_hash over outputs and warnings
  8. RETURN outputs, warnings, evidence, Succeeded

ERRORS:
  - CSL-E-003, CSL-E-004, CSL-E-005, CSL-E-006, CSL-E-008, CSL-E-009, CSL-E-010

EXAMPLE:
  Inputs: amount = 120000.00 AED, jurisdiction_code = AE-AJ; as_of_date = 2026-06-30.
  The script selects the tier table for AE, sums three marginal bands, and returns
  tier_amount. Output: 4500.00 AED. Evidence: 14 steps, 3 iterations, no warnings.
  Repeating the evaluation with the same version and inputs returns the same result hash.
```

### 5.3 CSL-ALG-003 — Resolve the applicable version

```text
ALGORITHM CSL-ALG-003 — Resolve the applicable published version

INPUT:
  script: Script
  jurisdiction_code: string
  legal_entity_id: uuid or null
  as_of_date: date
OUTPUT:
  version: ScriptVersion
  resolution_path: list<string>
  effective_from: date
  effective_to: date or null

PRECONDITIONS:
  - the script has at least one Active jurisdiction binding
  - the jurisdiction code is normalised

POSTCONDITIONS:
  - exactly one version is returned, or an error is raised
  - resolution_path records every level examined and the reason the winner won

STEPS:
  1. IF legal_entity_id is present THEN
       FIND a Published version with an Active LEGAL_ENTITY scope for this entity and date
       IF exactly one THEN RETURN it, path = [LEGAL_ENTITY]
       IF more than one THEN RAISE CSL-E-013
  2. BUILD path from Active jurisdiction bindings only: normalised jurisdiction, then its
     parent, then ancestors, then GLOBAL; ignore Suspended or Retired bindings
  3. FOR EACH level IN path:
       LET candidates := versions of this script at this level with status in
          (Published, Superseded), an Active scope, whose effective_from <= as_of_date
          and (effective_to is null or effective_to >= as_of_date)
       IF COUNT(candidates) > 1 THEN RAISE CSL-E-013
       IF COUNT(candidates) = 1 THEN RETURN candidate with path up to this level
  4. RAISE CSL-E-014

ERRORS:
  - CSL-E-013, CSL-E-014, CSL-E-016

EXAMPLE:
  Script DEP_SLN_MONTHLY has v0 GCC 2023-01-01..2024-12-31, v1 AE 2025-01-01..2025-12-31,
  v2 AE 2026-01-01..open, and v3 AE-AJ 2026-01-01..open.
  - AE-AJ on 2024-06-30 → v0, path [GCC, GLOBAL].
  - AE-AJ on 2025-06-30 → v1, path [AE-AJ, AE].
  - AE-AJ on 2026-06-30 → v3, path [AE-AJ].
  - AE-DU on 2026-06-30 → v2, path [AE-DU, AE].
  - A date with no candidate at any level → CSL-E-014.
```

### 5.4 CSL-ALG-004 — Normalise a jurisdiction code or alias

```text
ALGORITHM CSL-ALG-004 — Normalise a jurisdiction code or alias

INPUT:
  raw_code: string
  as_of_date: date
  source: enum(JUR | LOCAL)
OUTPUT:
  canonical_code: string
  level: enum(GLOBAL|REGION|COUNTRY|SUBDIVISION|FREE_ZONE|LEGAL_ENTITY)
  alias_used: string or null
  verified: bool

PRECONDITIONS:
  - raw_code is not empty

POSTCONDITIONS:
  - exactly one canonical code is returned, or an error is raised
  - the source and verification state are recorded with the result

STEPS:
  1. LET code := TRIM(UPPER(raw_code))
  2. IF code is a canonical jurisdiction code active on as_of_date THEN
       RETURN code, its level, alias_used = null, verified = true
  3. LET matches := aliases where alias_code = code and effective_from <= as_of_date
     and (effective_to is null or effective_to >= as_of_date) and status = Active
  4. IF COUNT(matches) = 0 THEN RAISE CSL-E-016
  5. IF COUNT(matches) > 1 THEN RAISE CSL-E-017
  6. LET canonical_code := matches[0].canonical_code
  7. IF canonical_code is not active on as_of_date THEN RAISE CSL-E-016
  8. RETURN canonical_code, matches[0].level, alias_used = code, verified = matches[0].verified

ERRORS:
  - CSL-E-016, CSL-E-017

EXAMPLE:
  raw_code = " uae_ajm ", as_of_date = 2026-06-30, source = JUR.
  → canonical_code = AE-AJ, level = SUBDIVISION, alias_used = UAE_AJM, verified = true.
  raw_code = "UAE_XX" → no match → CSL-E-016.
  A local table maps "GULF-AJ" to both AE-AJ and AE-DU on the same date → CSL-E-017.
```

### 5.5 CSL-ALG-005 — Build the dependency graph and detect cycles

```text
ALGORITHM CSL-ALG-005 — Build dependency graph and detect cycles

INPUT:
  version: ScriptVersion
  published_set: set of published version identifiers and hashes
OUTPUT:
  order: list<version identifier>          // topological order, dependencies first
  cycle: list<version identifier> or null
  findings: list<Finding>

PRECONDITIONS:
  - every dependency target is known
POSTCONDITIONS:
  - order contains every reachable version exactly once when no cycle exists
  - cycle is non-empty when a cycle exists

STEPS:
  1. LET graph := empty adjacency map
  2. FOR EACH dependency OF version:
       IF dependency.to_type = SCRIPT_VERSION THEN
          IF target is not Published THEN ADD Finding(BLOCKING, CSL-E-024)
          ADD edge version → target
       IF dependency.to_type = FUNCTION AND function is not in the pinned library
          THEN ADD Finding(BLOCKING, CSL-E-011)
       IF dependency.to_type = RULE_PACK AND pack is not effective
          THEN ADD Finding(BLOCKING, CSL-E-030)
  3. LET state := empty map of node → (WHITE, GREY, BLACK)
  4. LET order := empty list
  5. FOR EACH node IN graph:
       IF state[node] = WHITE THEN VISIT(node)
  6. RETURN order, null, findings

  VISIT(node):
     LET state[node] := GREY
     FOR EACH target IN graph[node]:
        IF state[target] = GREY THEN
           LET cycle := path from target to node plus target
           ADD Finding(BLOCKING, CSL-E-024)
           RETURN
        IF state[target] = WHITE THEN VISIT(target)
     LET state[node] := BLACK
     PREPEND node TO order

ERRORS:
  - CSL-E-011, CSL-E-024, CSL-E-030

EXAMPLE:
  A depends on B, B depends on C, C depends on A.
  → VISIT(A) → VISIT(B) → VISIT(C) finds A in GREY; cycle = [A, B, C, A];
    finding CSL-E-024; no publication order is returned.
  Without C → A, order = [C, B, A], which is a valid publication order.
```

### 5.6 CSL-ALG-006 — Compute coverage and regression verdict

```text
ALGORITHM CSL-ALG-006 — Compute coverage and regression verdict

INPUT:
  test_run: ScriptTestRun
  branches: list<decision branch>
  boundary_checks: list<required boundary check>
  thresholds: CoverageThresholds
  regression: RegressionSummary or null
OUTPUT:
  branch_coverage_percent: decimal(5,2)
  boundary_coverage_percent: decimal(5,2)
  verdict: enum(PASS | FAIL)
  reasons: list<string>

PRECONDITIONS:
  - test_run refers to the current content hash
POSTCONDITIONS:
  - coverage percentages are between 0.00 and 100.00
  - verdict = PASS only when every gate and regression rule passes

STEPS:
  1. LET covered := COUNT(branches exercised by at least one passed test)
     LET branch_coverage_percent := ROUND_HALF_UP(covered / COUNT(branches) × 100, 2)
  2. LET covered_boundary := COUNT(boundary checks satisfied)
     LET boundary_coverage_percent := ROUND_HALF_UP(covered_boundary / COUNT(boundary_checks) × 100, 2)
  3. IF branch_coverage_percent < thresholds.branch OR
        boundary_coverage_percent < thresholds.boundary
     THEN ADD reason "coverage below gate"
  4. IF regression is not null AND regression.unapproved_changed_rows > 0
     THEN ADD reason "unapproved regression difference"
  5. IF reasons is empty THEN LET verdict := PASS ELSE LET verdict := FAIL
  6. RETURN percentages, verdict, reasons

ERRORS:
  - CSL-E-021, CSL-E-022

EXAMPLE:
  Four branches, three covered → 3 / 4 × 100 = 75.00%. Threshold is 100% for a
  REGULATORY script → reason "coverage below gate"; verdict FAIL; approval blocked with
  CSL-E-021. Adding the missing test yields 4 / 4 = 100.00% and removes the reason.
  Regression reports 1 changed row out of 120; if the difference is unapproved, the
  verdict stays FAIL with CSL-E-022.
```

### 5.7 CSL-ALG-007 — Execute idempotently and replay

```text
ALGORITHM CSL-ALG-007 — Execute idempotently and replay

INPUT:
  key: string
  consumer_module: string
  script: Script
  jurisdiction_code: string
  legal_entity_id: uuid or null
  input_hash: string
  inputs: map<name, typed value>
  as_of_date: date
OUTPUT:
  execution: ScriptExecution

PRECONDITIONS:
  - the consumer and domain are enabled
POSTCONDITIONS:
  - at most one evaluation exists for the key and input hash
  - a replay returns the original outputs and result hash

STEPS:
  1. LET existing := executions with the same key, consumer, script, jurisdiction,
     and legal entity within the retention window
  2. IF existing is not empty THEN
       IF existing.input_hash = input_hash THEN
          RETURN a replay of existing with replay = true; no evaluation and no new record
       ELSE RAISE CSL-E-023
  3. LET version := resolve by CSL-ALG-003
  4. IF version.status not in (Published, Superseded) THEN RAISE CSL-E-015
  5. CREATE execution record with key, version, input snapshot, input_hash, started_at
  6. CALL CSL-ALG-002 with version and inputs
  7. IF status = Succeeded THEN STORE outputs, result_hash, warnings
     ELSE STORE error and no outputs
  8. RETURN execution

ERRORS:
  - CSL-E-003, CSL-E-015, CSL-E-023, CSL-E-026

EXAMPLE:
  Execution K-1001/H1 succeeds and returns tax_amount 92.59 USD, execution E-1.
  Repeating K-1001/H1 returns E-1 with replay = true and does not create E-2.
  Submitting K-1001 with a different input hash H2 raises CSL-E-023 and leaves E-1
  unchanged. Submitting K-1002 with H1 creates E-2 as a new execution.
```

### 5.8 CSL-ALG-008 — Analyse change impact

```text
ALGORITHM CSL-ALG-008 — Analyse change impact

INPUT:
  change_request: ScriptChangeRequest
  from_version: ScriptVersion or null
  to_version: ScriptVersion
  dependency_graph: graph
  execution_history: list<ScriptExecution>
  simulation: SimulationRun or null
OUTPUT:
  assessment: ScriptImpactAssessment
  risk_level: enum(LOW|MEDIUM|HIGH)

PRECONDITIONS:
  - to_version is validated
POSTCONDITIONS:
  - every affected consumer, object, jurisdiction, and dependent version is listed
  - risk_level HIGH requires dual control

STEPS:
  1. LET consumers := distinct consumer modules of executions of the script
  2. LET objects := distinct business objects bound to the script
  3. LET jurisdictions := distinct jurisdiction codes of Active scopes
  4. LET dependents := versions that depend on from_version, directly or transitively
  5. LET prior_count := COUNT(executions of the script in the retention window)
  6. IF simulation is not null THEN
       LET changed_ratio := simulation.changed_rows / simulation.compared_rows
     ELSE LET changed_ratio := 0
  7. LET risk := LOW
     IF prior_count > 0 OR COUNT(dependents) > 0 THEN LET risk := MEDIUM
     IF COUNT(consumers) > 1 OR changed_ratio > 0.05 OR to_version.compliance_class = HIGH_IMPACT
        THEN LET risk := HIGH
  8. LET requires_dual_control := (risk = HIGH)
  9. CREATE assessment with counts, simulation, risk, dual-control flag
 10. RETURN assessment, risk

ERRORS:
  - CSL-E-019, CSL-E-022, CSL-E-025

EXAMPLE:
  A change to a VAT validation script affects 3 consumer objects, 2 jurisdictions, and
  1 dependent script; 1,240 executions exist in the retention window. Simulation changes
  37 of 500 rows = 0.074 = 7.4%. 7.4% > 5%, so risk is HIGH and dual control is required.
  A new script with no executions, no dependents, and no simulation is LOW and needs no
  dual control.
```

### 5.9 CSL-ALG-009 — Publish a version and supersede the prior one

```text
ALGORITHM CSL-ALG-009 — Publish a version

INPUT:
  version: ScriptVersion
  publication_date: date
  freeze_days: int
OUTPUT:
  published_version: ScriptVersion
  superseded_version: ScriptVersion or null
  effective_from: date

PRECONDITIONS:
  - version.status = Approved
  - approvals, coverage, regulatory review, and dependencies are valid
POSTCONDITIONS:
  - exactly one Published version remains for the scope and date
  - the prior version ends the day before the new effective date

STEPS:
  1. CHECK version.effective_from is present and later than publication_date
  2. LET days_to_effective := DAYS_BETWEEN(publication_date, version.effective_from)
  3. IF days_to_effective < freeze_days AND no emergency authority
     THEN RAISE CSL-E-029
  4. FIND prior := Published version in the same scope whose effective window covers
     version.effective_from
  5. IF prior is not null AND prior.effective_from >= version.effective_from
     THEN RAISE CSL-E-013
  6. IF prior is not null THEN
       LET prior.effective_to := ADD_DAYS(version.effective_from, -1)
       LET prior.status := Superseded
       LET prior.superseded_by_version_id := version.version_id
  7. LET version.status := Published; LET version.published_at := now
  8. EMIT evt.csl.script.published and, if prior exists, evt.csl.script.superseded
  9. RETURN version, prior, version.effective_from

ERRORS:
  - CSL-E-013, CSL-E-019, CSL-E-020, CSL-E-021, CSL-E-022, CSL-E-024, CSL-E-029

EXAMPLE:
  v1 is Published from 2025-01-01 with no end date. v2 is Approved with effective_from
  2026-07-01. Publication on 2026-06-15 with a 10-day freeze gives 16 days to effective,
  so publication is allowed. v1.effective_to becomes 2026-06-30 and v1 becomes
  Superseded; v2 becomes Published from 2026-07-01. Publication on 2026-06-25 gives
  6 days and is rejected with CSL-E-029.
```

## 6. End-to-End Processes

### 6.1 CSL-PROC-001 — Author and validate a script

- **Trigger:** A new business rule is required, or an existing rule must change.
- **Actors:** Rule Author, Domain Reviewer, Regulatory Reviewer where applicable.
- **Steps:**
  1. The Rule Author raises a ScriptChangeRequest with purpose, scope, jurisdiction, target
     effective date, and justification.
  2. The author creates or clones a script in the registry and defines metadata, declared inputs,
     constants, local variables, outputs, error and warning codes, and dependencies.
  3. The author writes the body in the declared language version and runs validation.
  4. The module normalises the jurisdiction, checks the declared contract and types, resolves
     dependencies, and reports findings.
  5. The author corrects blocking findings and submits the version for domain review.
  6. The Domain Reviewer and, for a regulatory scope, the Regulatory Reviewer examine the rule,
     its inputs, outputs, source, and test plan.
- **Outputs:** A validated version in InReview with a content hash and review tasks.
- **Controls:** Author cannot review their own version; jurisdiction must resolve; dependencies
  must be published; no prohibited operation.
- **Errors:** CSL-E-001, CSL-E-002, CSL-E-004, CSL-E-012, CSL-E-016, CSL-E-024.
- **Interfaces:** EXT-CSL-JUR-01.

### 6.2 CSL-PROC-002 — Test, simulate, approve, and publish a version

- **Trigger:** A version is InReview and its review is complete.
- **Actors:** Test Analyst, Domain Reviewer, Regulatory Reviewer, Script Approver, Publisher.
- **Steps:**
  1. The Test Analyst adds positive, boundary, negative, and jurisdiction cases with declared
     expected outputs and synthetic or masked data.
  2. The module runs the suite, records pass/fail, and calculates branch and boundary coverage.
  3. The Test Analyst runs a regression comparison against the baseline and a simulation on approved
     masked data where the change affects existing results.
  4. The module produces the impact assessment, affected consumers, jurisdictions, and prior
     executions.
  5. The Domain Reviewer records review; the Regulatory Reviewer records regulatory evidence for a
     regulatory scope; the Script Approver records approval.
  6. The Publisher checks freeze window, effective dates, and one-version-per-scope, publishes the
     version, and supersedes the prior version.
- **Outputs:** Published version, approval evidence, test evidence, impact assessment, publication
  event, supersession event.
- **Controls:** Coverage gate; unapproved regression block; SoD; dual control for HIGH_IMPACT;
  regulatory review; freeze window.
- **Errors:** CSL-E-013, CSL-E-019, CSL-E-020, CSL-E-021, CSL-E-022, CSL-E-029.
- **Interfaces:** EXT-CSL-JUR-01, EXT-CSL-DEP-01/VAT-01/GED-01/UPR-01/SRC-01/PSC-01 as applicable.

### 6.3 CSL-PROC-003 — Execute a script for a consumer

- **Trigger:** A consumer business process needs a governed rule result.
- **Actors:** Consumer Operator, Rule Author (on failure), Internal Auditor.
- **Steps:**
  1. The consumer submits the execution key, context, jurisdiction, legal entity, as-of date, and
     declared inputs.
  2. The module checks consumer enablement and normalises the jurisdiction.
  3. The module resolves the effective version by CSL-ALG-003 and checks the input contract.
  4. The module evaluates by CSL-ALG-002 within limits and returns outputs, warnings, version,
     hashes, and consumed limits.
  5. On failure, the consumer holds the business transaction; the operator raises a correction
     request; the module retains the failed execution.
  6. On replay, the module returns the original result and does not evaluate again.
- **Outputs:** Execution record, result envelope, error or warning evidence.
- **Controls:** Version resolution; content-hash check; idempotency; limits; no output on failure.
- **Errors:** CSL-E-003, CSL-E-010, CSL-E-014, CSL-E-015, CSL-E-023, CSL-E-026, CSL-E-027.
- **Interfaces:** EXT-CSL-DEP-01, EXT-CSL-VAT-01, EXT-CSL-GED-01, EXT-CSL-PSC-01, EXT-CSL-UPR-01,
  EXT-CSL-SRC-01.

### 6.4 CSL-PROC-004 — Change an effective rule

- **Trigger:** A law, tax treatment, depreciation policy, or business policy changes.
- **Actors:** Rule Author, Regulatory Reviewer, Script Approver, Publisher, Consumer Operator.
- **Steps:**
  1. The author raises a change request with the legal or business source and target effective date.
  2. The module analyses dependencies, affected consumers, jurisdictions, and prior executions, and
     runs a simulation where data is available.
  3. The author creates a new version with a change reason and, for a jurisdiction adaptation, a
     legal source and review date.
  4. Testing, coverage, regression, review, approval, and publication follow CSL-PROC-002.
  5. The prior version is superseded on the day before the new effective date; historical
     executions keep the version they used.
  6. The Consumer Operator confirms that new executions use the new version from the effective date.
- **Outputs:** New published version, impact assessment, supersession evidence, communication record.
- **Controls:** Impact analysis; dual control for HIGH; regulatory review; no retroactive rewrite of
  execution history; effective-date freeze.
- **Errors:** CSL-E-013, CSL-E-018, CSL-E-019, CSL-E-020, CSL-E-022, CSL-E-029.
- **Interfaces:** EXT-CSL-JUR-01 and the applicable consumer interface.

### 6.5 CSL-PROC-005 — Retire a script or version

- **Trigger:** The rule is obsolete, replaced by a non-script control, or no longer used.
- **Actors:** Script owner, Publisher, Internal Auditor.
- **Steps:**
  1. The owner raises a retirement change request with justification and the replacement, if any.
  2. The module identifies dependent scripts, consumers, and any execution in the retention window.
  3. The Publisher retires the version or script; new execution is blocked, while replay remains
     available.
  4. The module emits the retirement event and updates the registry status.
  5. The auditor verifies that no active scope still resolves to the retired content.
- **Outputs:** Retired status, retirement evidence, updated dependency graph.
- **Controls:** No retirement of mandatory content without replacement or authority; dependent
  scripts must be repointed or retired first.
- **Errors:** CSL-E-015, CSL-E-024.
- **Interfaces:** None required; events are published.

### 6.6 CSL-PROC-006 — Adopt the standalone authoring and test harness

- **Trigger:** Initial implementation, training, or acceptance before a production consumer exists.
- **Actors:** Implementation Consultant, Rule Author, Test Analyst, Domain Reviewer.
- **Steps:**
  1. The consultant installs the harness with the local jurisdiction list and synthetic fixtures.
  2. The author creates a registry and a representative script, declares the contract, and validates.
  3. The analyst prepares test cases and runs the suite; coverage and regression evidence are
     produced.
  4. The reviewer and approver exercise the review and approval path; the publisher publishes
     against the local list.
  5. The harness records `DEVELOPMENT_ONLY`; production consumer execution is rejected.
- **Outputs:** Demonstrated lifecycle, acceptance evidence, synthetic fixtures.
- **Controls:** No production data; no production execution; local aliases marked unverified.
- **Errors:** CSL-E-016, CSL-E-026.
- **Interfaces:** None; the harness is local.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: the regulatory jurisdiction registry (`JUR`), whose contract is defined
locally in §7.2. Optional peers: the flexible depreciation capability (`DEP`), the VAT capability
(`VAT`), the employee-documents capability (`GED`), the payroll-scripting capability (`PSC`), the UAE
and Saudi regulatory capabilities (`UPR`, `SRC`), and the currency capability (`MCR`), whose degraded
modes are defined in §7.7. Every external entity used normatively has a local external entity view in
§2.2; every interface has a local contract, a stub, and conformance scenarios in §7.2, §7.3, and
§7.8; every event has a local payload in §7.4 and §7.5; and every requirement is acceptable against
the stubs and scenarios in §7.7 and §7.8. Module IDs appear as informative identifiers only; no
requirement depends on reading another specification. Every failure returned by a peer is described
locally in business terms and mapped to this module's own errors.

| Data | This module owns | This module reads or snapshots |
|---|---|---|
| Registries, scripts, scopes, versions, content hashes | Yes | — |
| Declared inputs, outputs, variables, constants, error codes | Yes | — |
| Language versions, function libraries, function definitions | Yes | — |
| Jurisdiction aliases used for scripts | Yes | Canonical jurisdiction and rule-pack data from the jurisdiction registry |
| Test cases, test runs, coverage, regression, simulations | Yes | Synthetic or masked business data for testing |
| Approvals, change requests, impact assessments, publications | Yes | — |
| Execution records, input snapshots, outputs, errors, warnings | Yes | Consumer context and business inputs |
| Audit records for CSL actions and restricted-data access | Yes | — |
| Dependencies and dependency hashes | Yes | Published target versions and rule packs |
| Business master data, legal entities, currencies, rates | No | `LegalEntityView`, `CurrencyRateView` snapshots |
| Rule packs, tax rates, statutory thresholds | No | `RulePackView` snapshot pinned on the version |
| Assets, depreciation methods, tax returns, employee documents | No | Business objects named by the consumer; no write access |
| Journals, accounts, account purposes, periods | No | — (this module never posts) |

Interface inventory:

| Interface | Direction | Dependency | Owner | Purpose |
|---|---|---|---|---|
| EXT-CSL-JUR-01 | This module → JUR request; JUR → this module response | Required | JUR (jurisdiction and rule-pack owner) | Resolve canonical jurisdiction, hierarchy, and rule pack for a domain and date |
| EXT-CSL-MCR-01 | This module → MCR request; MCR → this module response | Optional | MCR (rate owner) | Read an approved rate for a test or an explicitly declared conversion |
| EXT-CSL-DEP-01 | DEP → this module execution request; this module → DEP result | Optional | This module (execution semantics); DEP (method and asset context) | Execute a formula-based depreciation rule |
| EXT-CSL-VAT-01 | VAT → this module execution request; this module → VAT result | Optional | This module; VAT (tax context) | Execute a tax validation or treatment rule |
| EXT-CSL-GED-01 | GED → this module execution request; this module → GED result | Optional | This module; GED (document context) | Execute a document checklist or validity rule |
| EXT-CSL-PSC-01 | PSC → this module execution request; this module → PSC result | Optional | This module; PSC (payroll governance) | Execute a general script under a payroll-owned contract without transferring payroll governance |
| EXT-CSL-UPR-01 | UPR → this module execution request; this module → UPR result | Optional | This module; UPR (UAE regulatory context) | Execute a UAE regulatory validation rule |
| EXT-CSL-SRC-01 | SRC → this module execution request; this module → SRC result | Optional | This module; SRC (Saudi regulatory context) | Execute a Saudi regulatory validation rule |

The execution contracts in §7.3 share one result envelope. A consumer receives only the outputs it
declared in its request, plus the version and execution evidence. CSL never receives a journal, an
account, a posting instruction, or a payment instruction, and never returns one.

### 7.2 Required Inbound Interfaces

#### EXT-CSL-JUR-01 — Resolve jurisdiction and rule pack (v1.0.0)

- **Direction:** Inbound request and response (this module requests; JUR responds). This module is
  the consumer and stores a dated snapshot on the script version.
- **Dependency:** Required.
- **Owner:** Regulatory jurisdiction registry (JUR) — owns the jurisdiction hierarchy, aliases, and
  effective-dated rule packs.
- **Purpose:** Resolve an alias or code to one canonical jurisdiction, confirm its hierarchy and
  level, and return the effective rule pack and legal source for the script's domain and object.
- **Trigger:** Scope creation, validation, jurisdiction-sensitive execution, and publication.
- **Request:**

```json
{
  "request_id": "4c1e7a20-9b3d-4f68-a2c5-1e7d9b3f5a10",
  "jurisdiction_code_or_alias": "UAE_AJM",
  "domain": "VAT",
  "business_object": "TaxReturn",
  "legal_entity_id": "5b1f4c2a-8d3e-4f6a-b7c1-9e0d2a4b6c88",
  "as_of_date": "2026-06-30",
  "requested": ["canonical_code", "level", "hierarchy_path", "aliases", "rule_pack"]
}
```

- **Response:**

```json
{
  "request_id": "4c1e7a20-9b3d-4f68-a2c5-1e7d9b3f5a10",
  "status": "Resolved",
  "canonical_code": "AE-AJ",
  "level": "SUBDIVISION",
  "hierarchy_path": ["AE-AJ", "AE", "GCC", "GLOBAL"],
  "aliases": ["UAE_AJM"],
  "rule_pack": {
    "rule_pack_id": "6d2b8c41-0f5a-4e79-9c3d-8a1e5b7f2c90",
    "domain": "VAT",
    "version": "3.2.0",
    "effective_from": "2026-01-01",
    "effective_to": null,
    "mandatory": false,
    "source_citation": "VAT rule pack AE 2026, published by the tax authority",
    "content_hash": "a3f1c9e7b5d2048163fa7c9e1b5d80426f3a9c7e5b1d80426f3a9c7e5b1d8042"
  },
  "resolved_at": "2026-06-30"
}
```

- **Success result:** `status = Resolved`, one canonical code, a hierarchy path, and, when requested,
  exactly one effective rule pack for the domain and date.
- **Business errors:** CSL-E-016 unknown or not effective code; CSL-E-017 ambiguous alias; CSL-E-030
  no effective or compatible rule pack. A partial response that
  resolves the code but not the rule pack is reported as `status = PartiallyResolved`; the caller may
  author but may not publish a REGULATORY version.
- **Idempotency:** `request_id` is unique per caller; replay returns the same resolved snapshot and
  changes nothing.
- **Timing:** Before scope creation, validation, and publication. The snapshot is pinned to the
  version and is not refreshed by later jurisdiction changes; a new version re-resolves.
- **Standalone stub:** A local jurisdiction list with `GLOBAL`, `GCC`, `AE`, `AE-AJ`, `AE-DU`,
  `AE-SH`, `AE-AZ`, `AE-FU`, `AE-RK`, `AE-UQ`, `SA`, `QA`, `BH`, `OM`, `KW`, and a free-zone example.
  It includes aliases `UAE_AJM`→`AE-AJ`, `UAE_DXB`→`AE-DU`, and `UAE`→`AE`, one unknown code, and
  one ambiguous alias so every path can be exercised. The stub is `DEVELOPMENT_ONLY`.
- **Data ownership:** This module stores the resolved canonical code on the version and records the
  rule pack as a pinned `ScriptDependency`; it never writes the jurisdiction hierarchy, aliases, or
  rule packs.
- **Conformance scenarios:**
  1. `UAE_AJM` on `2026-06-30` → canonical `AE-AJ`, level `SUBDIVISION`, path `AE-AJ → AE → GCC →
     GLOBAL`, rule pack `3.2.0`; validation proceeds.
  2. Unknown `ZZ-XX` → no canonical code; the caller blocks with CSL-E-016.
  3. Ambiguous alias mapped to `AE-AJ` and `AE-DU` → the caller blocks with CSL-E-017.
  4. JUR unavailable → authoring continues against the local list; REGULATORY publication is blocked
     with CSL-E-030 and the reason is retained.

#### 7.2.1 Optional Inbound Interfaces

#### EXT-CSL-MCR-01 — Read a rate for test or declared conversion (v1.0.0)

- **Direction:** Inbound request and response (this module requests; MCR responds).
- **Dependency:** Optional.
- **Owner:** Currency and rate management (MCR).
- **Purpose:** Supply an approved rate for a conversion test or for a script that explicitly declares
  a conversion with a rate reference; production scripts normally receive rates as declared inputs.
- **Trigger:** Test setup, simulation, and an execution whose input contract names a rate reference.
- **Request:**

```json
{
  "request_id": "9b3e5d71-2c4a-4f80-8d6e-0a1c3e5b7f92",
  "from_currency": "AED",
  "to_currency": "USD",
  "rate_type": "SPOT",
  "effective_date": "2026-06-30"
}
```

- **Response:**

```json
{
  "request_id": "9b3e5d71-2c4a-4f80-8d6e-0a1c3e5b7f92",
  "from_currency": "AED",
  "to_currency": "USD",
  "rate_type": "SPOT",
  "effective_date": "2026-06-30",
  "rate": "0.272300000000",
  "status": "Approved",
  "source": "MANUAL_TEST"
}
```

- **Success result:** An approved rate with at least 12 significant digits and a stated source.
- **Business errors:** CSL-E-006 rate missing, unapproved, or stale. A missing optional rate does not
  block authoring; the test case is marked incomplete and a manual rate may be entered.
- **Idempotency:** `request_id` is unique; replay returns the same rate snapshot.
- **Timing:** At test setup or when the script explicitly declares a rate reference; the rate used is
  recorded in the test case or input snapshot.
- **Standalone stub:** A manual table with `AED→USD 0.272300000000`, `USD→AED 3.672420124862`, and
  `SAR→AED 0.979300000000` for `2026-06-30`, marked `MANUAL_TEST`.
- **Data ownership:** This module stores the rate on the test case or execution snapshot; it never
  writes rates or rate types.
- **Conformance scenarios:**
  1. Approved rate found → returned and stored; conversion produces `272.30 USD` for `1000.00 AED`.
  2. No rate for the date → CSL-E-006; the manual table remains available for testing.
  3. MCR unavailable → single-currency scripts continue; multi-currency tests record
     `MANUAL_TEST_RATE` and the limitation.

### 7.3 Provided Outbound Interfaces

All consumer interfaces use the same request and result envelope defined in §7.3.1. The consumer
declares the script scope, the as-of date, the inputs, and the outputs it expects; this module
resolves the version, evaluates it, and returns the declared outputs with evidence. The consumer
remains responsible for its own business decision, posting, filing, or document status.

#### 7.3.1 Common execution request and result envelope

```json
{
  "request": {
    "execution_key": "DEP-2026-06-RUN-0007-ASSET-00421",
    "consumer_module": "DEP",
    "consumer_object": "AssetDepreciation",
    "consumer_document_id": "1f7a3c9e-5b2d-4e80-9a6c-3d1e5b7f2a44",
    "script_key": "DEP_SLN_MONTHLY",
    "legal_entity_id": "5b1f4c2a-8d3e-4f6a-b7c1-9e0d2a4b6c88",
    "jurisdiction_code": "AE-AJ",
    "as_of_date": "2026-06-30",
    "requested_outputs": ["period_depreciation", "accumulated_depreciation", "nbv"],
    "inputs": {
      "cost": {"amount": "120000.00", "currency": "AED"},
      "residual": {"amount": "20000.00", "currency": "AED"},
      "useful_life_periods": 60,
      "period_index": 36,
      "convention": "FULL_MONTH"
    }
  },
  "result": {
    "execution_id": "e7c4a1d9-2f6b-4c80-9a3e-1d5f7b2c8e44",
    "execution_key": "DEP-2026-06-RUN-0007-ASSET-00421",
    "status": "Succeeded",
    "script_id": "8a2d4f60-1c3e-4b5a-9d7f-2e4c6a8b0d12",
    "script_version_id": "9a1c3e5f-7b2d-4f80-a6c1-3e9d5b7f2a11",
    "version_number": 3,
    "content_hash": "4f9c2a7e1b8d3c6f0a5e9d2b7c4f1a8e6d3b0c9f2a5e8d1b4c7f0a3e6d9b2c5f",
    "input_hash": "c1a8e6d3b0c9f2a5e8d1b4c7f0a3e6d9b2c5f4f9c2a7e1b8d3c6f0a5e9d2b7c4",
    "result_hash": "d4f7a0c3e6b9d2f5a8c1e4b7d0f3a6c9e2b5d8f1a4c7e0b3d6f9a2c5e8b1d4f7",
    "as_of_date": "2026-06-30",
    "outputs": [
      {"name": "period_depreciation", "data_type": "MONEY", "value": "1666.67", "currency": "AED", "scale": 2},
      {"name": "accumulated_depreciation", "data_type": "MONEY", "value": "60000.00", "currency": "AED", "scale": 2},
      {"name": "nbv", "data_type": "MONEY", "value": "60000.00", "currency": "AED", "scale": 2}
    ],
    "warnings": [],
    "errors": [],
    "steps_consumed": 18,
    "iterations_consumed": 0,
    "replay": false
  }
}
```

The result envelope always carries the version, content hash, input hash, as-of date, outputs or
errors, warnings, limits consumed, and replay flag. A result without a version and hash is not
accepted by a consumer.

#### 7.3.2 EXT-CSL-DEP-01 — Execute a depreciation formula (v1.0.0)

- **Direction:** Inbound execution request from DEP; outbound result from this module.
- **Dependency:** Optional. When absent, DEP uses its built-in and parameterized methods; formula
  methods are unavailable.
- **Owner:** This module owns language and execution semantics; DEP owns the method, asset, and
  schedule context.
- **Purpose:** Execute a published formula method for a depreciation period or a what-if schedule.
- **Trigger:** Depreciation calculation, method simulation, or schedule regeneration in DEP.
- **Request:** Common envelope with `consumer_module = DEP`, `consumer_object =
  AssetDepreciation`, method version, asset class, cost, residual, life, period index, convention,
  and prior accumulated depreciation.
- **Success result:** The declared money outputs (`period_depreciation`,
  `accumulated_depreciation`, `nbv`) and the version evidence.
- **Business errors:** CSL-E-003 missing cost or life; CSL-E-006 currency mismatch; CSL-E-010 limit;
  CSL-E-014 no effective method formula; CSL-E-015 retired version; CSL-E-023 replay conflict;
  CSL-E-027 hash mismatch.
- **Idempotency:** `execution_key` combines the depreciation run, asset, and period; a replay returns
  the original amounts and does not add a second schedule line.
- **Timing:** Before DEP records the period amount; a failed execution leaves the asset period
  uncalculated and DEP holds the run.
- **Standalone stub:** A DEP fixture with three assets (straight-line, declining-balance,
  units-of-production) and deterministic expected amounts; it calls the local harness only.
- **Data ownership:** This module stores the execution and input snapshot; DEP owns the asset,
  method, schedule, and any posting. This module never writes an asset or a journal.
- **Conformance scenarios:**
  1. Cost `120000.00 AED`, residual `20000.00 AED`, life 60 months, period 36 → period
     depreciation `1666.67` and accumulated `60000.00` for the 36-month point.
  2. Cost currency `USD` with residual currency `AED` → CSL-E-006; no output.
  3. Duplicate run/asset/period key with the same inputs → replay returns the original amounts.

#### 7.3.3 EXT-CSL-VAT-01 — Execute a tax validation or treatment rule (v1.0.0)

- **Direction:** Inbound execution request from VAT; outbound result from this module.
- **Dependency:** Optional. When absent, VAT uses its own parameterized rule packs and cannot run
  custom scripted validations.
- **Owner:** This module owns language and execution semantics; VAT owns the tax determination,
  jurisdiction pack, and filing obligation.
- **Purpose:** Execute a jurisdiction-specific validation, treatment test, or threshold check that
  VAT has configured as a script.
- **Trigger:** Tax determination, invoice validation, return preparation, or a rule simulation.
- **Request:** Common envelope with `consumer_module = VAT`, `consumer_object = TaxDetermination` or
  `TaxReturn`, jurisdiction, tax category, taxable amount, rate, and the rule-specific inputs.
- **Success result:** The declared validation result (`is_valid`, `reason_code`, `adjusted_amount`)
  and version evidence.
- **Business errors:** CSL-E-003, CSL-E-006, CSL-E-014, CSL-E-016, CSL-E-020, CSL-E-030.
- **Idempotency:** `execution_key` combines the tax document or return and the rule; a replay returns
  the original determination and does not change the tax result.
- **Timing:** Before VAT records the tax determination or submits a return; a failure blocks the
  affected determination.
- **Standalone stub:** A VAT fixture with an `AE` standard-rated supply, an `AE` zero-rated export,
  and one unsupported jurisdiction; expected determinations are deterministic.
- **Data ownership:** This module stores the execution; VAT owns the determination, return, and any
  posting by ACR or ACP.
- **Conformance scenarios:**
  1. Valid `AE` standard-rated input → `is_valid = true` and the declared reason code; version
     recorded.
  2. Missing taxable amount → CSL-E-003; no determination is recorded.
  3. Replay of the same document key → original result with no duplicate determination.

#### 7.3.4 EXT-CSL-GED-01 — Execute a document checklist rule (v1.0.0)

- **Direction:** Inbound execution request from GED; outbound result from this module.
- **Dependency:** Optional. When absent, GED uses its configured document lists without custom
  scripting.
- **Owner:** This module owns language and execution semantics; GED owns the employee document
  register, copies, expiry, and renewal evidence.
- **Purpose:** Evaluate a jurisdiction-specific document checklist, validity condition, or
  dependency rule for an employee or dependent.
- **Trigger:** Document registration, renewal, compliance review, or onboarding.
- **Request:** Common envelope with `consumer_module = GED`, `consumer_object =
  EmployeeDocumentChecklist`, jurisdiction, document category, issue and expiry dates, employee or
  dependent category, and declared checklist flags.
- **Success result:** `is_complete`, `missing_document_codes`, `next_action` and version evidence.
- **Business errors:** CSL-E-003, CSL-E-014, CSL-E-016, CSL-E-020, CSL-E-025.
- **Idempotency:** `execution_key` combines the employee/dependent, document set version, and
  checklist rule; replay returns the original checklist result.
- **Timing:** Before GED records a complete or compliant status; a failure leaves the document case
  open.
- **Standalone stub:** A GED fixture with a valid residence permit, an expiring passport, and a
  missing medical certificate; expected checklist results are deterministic.
- **Data ownership:** This module stores the execution; GED owns all document records and copies.
  This module never stores a document image or an unmasked identifier.
- **Conformance scenarios:**
  1. Complete checklist → `is_complete = true` and no missing codes.
  2. Expired mandatory document → `is_complete = false` with the missing/expired code; case remains
     open.
  3. Restricted identifier without a grant → CSL-E-025; no value is retained.

#### 7.3.5 EXT-CSL-PSC-01 — Execute a general script under a payroll-owned contract (v1.0.0)

- **Direction:** Inbound execution request from PSC; outbound result from this module.
- **Dependency:** Optional. When absent, PSC uses its own payroll script execution and CSL does not
  participate in payroll.
- **Owner:** PSC owns payroll script governance, pay-element definitions, and payroll results; this
  module owns the general language and execution semantics used under the contract.
- **Purpose:** Allow a payroll-owned script to be executed by this module without transferring
  payroll authoring, pay-element, or approval authority to CSL.
- **Trigger:** A payroll calculation stage that PSC has explicitly configured to call this contract.
- **Request:** Common envelope with `consumer_module = PSC`, `consumer_object = PayrollCalculation`,
  pay group, pay element, employee reference token, and the declared inputs supplied by PSC.
- **Success result:** Declared outputs, warnings, and version evidence; PSC decides how the output
  becomes a pay-element result.
- **Business errors:** CSL-E-003, CSL-E-010, CSL-E-014, CSL-E-019, CSL-E-020, CSL-E-026.
- **Idempotency:** `execution_key` combines the payroll run, employee token, and pay element; a
  replay returns the original result and does not duplicate a pay-element amount.
- **Timing:** Within the payroll calculation stage configured by PSC; a failure blocks the affected
  pay element, not the whole payroll unless PSC decides otherwise.
- **Standalone stub:** A PSC fixture that supplies a synthetic employee token and three pay-element
  inputs; it never uses real payroll data.
- **Data ownership:** This module stores the execution and input snapshot; PSC owns payroll runs,
  pay elements, payslips, and payroll postings. This module never changes gross-to-net, never
  creates a pay element, and never posts.
- **Conformance scenarios:**
  1. PSC supplies valid declared inputs → outputs returned with version evidence; PSC applies them
     to the pay element.
  2. PSC supplies an undeclared payroll field → CSL-E-001 or CSL-E-003; no result.
  3. PSC is not enabled for this contract → CSL-E-026; PSC continues with its own engine.

#### 7.3.6 EXT-CSL-UPR-01 — Execute a UAE regulatory validation rule (v1.0.0)

- **Direction:** Inbound execution request from UPR; outbound result from this module.
- **Dependency:** Optional. When absent, UPR uses its built-in UAE rule packs or manual procedures.
- **Owner:** This module owns language and execution semantics; UPR owns the UAE regulatory
  obligation, filing, and evidence.
- **Purpose:** Execute a UAE-specific validation or configuration rule that is not a payroll
  calculation, for example a WPS data completeness check or an Emiratisation category test.
- **Trigger:** UAE regulatory preparation, validation, or simulation.
- **Request:** Common envelope with `consumer_module = UPR`, `consumer_object =
  UAEComplianceCheck`, jurisdiction, check category, and declared regulatory inputs.
- **Success result:** `is_compliant`, `finding_codes`, `evidence_required` and version evidence.
- **Business errors:** CSL-E-003, CSL-E-014, CSL-E-016, CSL-E-020, CSL-E-030.
- **Idempotency:** `execution_key` combines the establishment, period, check, and rule; replay
  returns the original finding set.
- **Timing:** Before UPR records a compliance status or files; failure leaves the check open.
- **Standalone stub:** A UPR fixture with a compliant establishment, a shortfall, and an unsupported
  jurisdiction; expected findings are deterministic.
- **Data ownership:** This module stores the execution; UPR owns the compliance record, filing, and
  evidence. This module never files or posts.
- **Conformance scenarios:**
  1. Compliant inputs → `is_compliant = true`; no blocking finding.
  2. Shortfall inputs → `is_compliant = false` with the declared finding code.
  3. Unsupported jurisdiction → CSL-E-016; no check is recorded.

#### 7.3.7 EXT-CSL-SRC-01 — Execute a Saudi regulatory validation rule (v1.0.0)

- **Direction:** Inbound execution request from SRC; outbound result from this module.
- **Dependency:** Optional. When absent, SRC uses its built-in Saudi rule packs or manual procedures.
- **Owner:** This module owns language and execution semantics; SRC owns the Saudi regulatory
  obligation, filing, and evidence.
- **Purpose:** Execute a Saudi-specific validation or configuration rule that is not a payroll
  calculation, for example a GOSI data consistency or WPS file-field validation.
- **Trigger:** Saudi regulatory preparation, validation, or simulation.
- **Request:** Common envelope with `consumer_module = SRC`, `consumer_object =
  SaudiComplianceCheck`, jurisdiction, check category, and declared regulatory inputs.
- **Success result:** `is_compliant`, `finding_codes`, `evidence_required` and version evidence.
- **Business errors:** CSL-E-003, CSL-E-014, CSL-E-016, CSL-E-020, CSL-E-030.
- **Idempotency:** `execution_key` combines the establishment, period, check, and rule; replay
  returns the original finding set.
- **Timing:** Before SRC records a compliance status or files; failure leaves the check open.
- **Standalone stub:** An SRC fixture with a consistent contribution record, a mismatch, and an
  unsupported jurisdiction; expected findings are deterministic.
- **Data ownership:** This module stores the execution; SRC owns the compliance record, filing, and
  evidence. This module never files or posts.
- **Conformance scenarios:**
  1. Consistent inputs → `is_compliant = true`; no blocking finding.
  2. Contribution mismatch → `is_compliant = false` with the declared finding code.
  3. Unsupported jurisdiction → CSL-E-016; no check is recorded.

### 7.4 Published Events

Events are business facts in the past tense. Each event is versioned, carries an `event_id` for
idempotency, and is ordered by the stated key. Consumers must tolerate an unknown optional field and
must not infer a business decision from an event that they did not request.

#### 7.4.1 `evt.csl.script.published` (v1.0.0)

- **Trigger:** A version becomes Published.
- **Ordering key:** `script_id + jurisdiction_code`.
- **Idempotency key:** `event_id`, derived once from the publication record.
- **Payload:**

```json
{
  "event": "evt.csl.script.published",
  "version": "1.0.0",
  "event_id": "b7e2c4a1-9d3f-4a60-8c5e-2f7b1d9a3c44",
  "script_id": "8a2d4f60-1c3e-4b5a-9d7f-2e4c6a8b0d12",
  "script_key": "DEP_SLN_MONTHLY",
  "script_version_id": "9a1c3e5f-7b2d-4f80-a6c1-3e9d5b7f2a11",
  "version_number": 3,
  "domain": "DEPRECIATION",
  "business_object": "AssetDepreciation",
  "jurisdiction_code": "AE-AJ",
  "effective_from": "2026-07-01",
  "effective_to": null,
  "content_hash": "4f9c2a7e1b8d3c6f0a5e9d2b7c4f1a8e6d3b0c9f2a5e8d1b4c7f0a3e6d9b2c5f",
  "published_by": "0c4e6a8b-2d1f-4b3a-9e5d-7f1c3a5b7d90",
  "published_at": "2026-06-15T10:20:00+04:00"
}
```

- **Consumers:** DEP, VAT, GED, UPR, SRC, PSC, and the reporting capability.
- **Duplicate behavior:** A duplicate `event_id` is ignored. A repeated publication of the same
  version is not emitted twice.

#### 7.4.2 `evt.csl.script.superseded` (v1.0.0)

- **Trigger:** A Published version is replaced by a successor.
- **Ordering key:** `script_id + jurisdiction_code`.
- **Idempotency key:** `event_id`.
- **Payload:**

```json
{
  "event": "evt.csl.script.superseded",
  "version": "1.0.0",
  "event_id": "c1d3e5f7-2a4b-4c60-8d1e-3f5a7b9c2d10",
  "script_id": "8a2d4f60-1c3e-4b5a-9d7f-2e4c6a8b0d12",
  "superseded_version_id": "7b1d3f5a-9c2e-4a60-b8d1-3f5a7c9e2b44",
  "superseded_version_number": 2,
  "superseded_by_version_id": "9a1c3e5f-7b2d-4f80-a6c1-3e9d5b7f2a11",
  "jurisdiction_code": "AE-AJ",
  "effective_to": "2026-06-30",
  "superseded_at": "2026-06-15T10:20:00+04:00"
}
```

- **Consumers:** The same consumers as publication, plus reporting.
- **Duplicate behavior:** Ignored by `event_id`; out-of-order supersession is retained and the
  consumer resolves the effective version from the registry on its next execution.

#### 7.4.3 `evt.csl.script.retired` (v1.0.0)

- **Trigger:** A version or script is retired.
- **Ordering key:** `script_id + jurisdiction_code`.
- **Idempotency key:** `event_id`.
- **Payload:**

```json
{
  "event": "evt.csl.script.retired",
  "version": "1.0.0",
  "event_id": "d2e4f6a8-3b5c-4d70-9e2f-4a6b8c0d1e33",
  "script_id": "8a2d4f60-1c3e-4b5a-9d7f-2e4c6a8b0d12",
  "script_key": "DEP_SLN_MONTHLY",
  "retired_version_id": "9a1c3e5f-7b2d-4f80-a6c1-3e9d5b7f2a11",
  "retirement_scope": "VERSION",
  "reason": "Replaced by the revised depreciation policy effective 2027-01-01.",
  "retired_at": "2026-12-01T09:00:00+04:00"
}
```

- **Consumers:** Consumers and reporting.
- **Duplicate behavior:** Ignored by `event_id`; a consumer must stop new execution from the
  retirement time and must still accept a replay of an earlier execution.

#### 7.4.4 `evt.csl.script.execution_failed` (v1.0.0)

- **Trigger:** An execution ends in `Failed` or `Rejected`.
- **Ordering key:** `script_id + jurisdiction_code`.
- **Idempotency key:** `event_id`; one event per failed execution.
- **Payload:**

```json
{
  "event": "evt.csl.script.execution_failed",
  "version": "1.0.0",
  "event_id": "e3f5a7c9-4d6e-4f80-8a1b-5c7d9e1f2a44",
  "execution_id": "e7c4a1d9-2f6b-4c80-9a3e-1d5f7b2c8e44",
  "script_id": "8a2d4f60-1c3e-4b5a-9d7f-2e4c6a8b0d12",
  "script_version_id": "9a1c3e5f-7b2d-4f80-a6c1-3e9d5b7f2a11",
  "consumer_module": "VAT",
  "jurisdiction_code": "AE-AJ",
  "error_code": "CSL-E-003",
  "error_message": "A required value was not supplied to the rule.",
  "occurred_at": "2026-06-30T14:05:00+04:00"
}
```

- **Consumers:** The invoking consumer, operations reporting, and audit.
- **Duplicate behavior:** Ignored by `event_id`; the execution record remains the source of truth.

#### 7.4.5 `evt.csl.script.approved` (v1.0.0)

- **Trigger:** A version reaches Approved.
- **Ordering key:** `script_id + jurisdiction_code`.
- **Idempotency key:** `event_id`.
- **Payload:**

```json
{
  "event": "evt.csl.script.approved",
  "version": "1.0.0",
  "event_id": "f4a6b8d0-5e7f-4a91-9b2c-6d8e0f1a3b55",
  "script_id": "8a2d4f60-1c3e-4b5a-9d7f-2e4c6a8b0d12",
  "script_version_id": "9a1c3e5f-7b2d-4f80-a6c1-3e9d5b7f2a11",
  "version_number": 3,
  "compliance_class": "STANDARD",
  "approved_by": "1a3c5e7f-9b2d-4f60-8a1c-3e5f7b9d2a00",
  "approved_at": "2026-06-12T16:40:00+04:00"
}
```

- **Consumers:** Publisher, audit, and reporting. Approval does not authorize execution.
- **Duplicate behavior:** Ignored by `event_id`; a re-approval after withdrawal emits a new event.

### 7.5 Consumed Events

#### 7.5.1 `evt.jur.jurisdiction.changed` (v1.0.0)

- **Producer:** JUR.
- **Payload consumed:** `jurisdiction_code`, `change_type`, `effective_from`, `parent_code`,
  `aliases`, `changed_at`.
- **Behavior:** On a change to an alias or parent, the module marks affected bindings for review and
  blocks publication until the jurisdiction is re-resolved. On a duplicate, the event is ignored by
  `event_id`. An out-of-order event is retained and the latest resolved snapshot by effective date
  wins. An unknown jurisdiction code is logged and does not alter an existing published version.
- **Idempotency:** `event_id`.
- **Ordering key:** `jurisdiction_code`.

#### 7.5.2 `evt.jur.rule_pack.published` (v1.0.0)

- **Producer:** JUR.
- **Payload consumed:** `rule_pack_id`, `domain`, `jurisdiction_code`, `version`,
  `effective_from`, `effective_to`, `mandatory`, `content_hash`, `source_citation`.
- **Behavior:** The module records the pack as available for new validations and impact analysis.
  Existing published versions keep their pinned pack hash and are not changed. A duplicate is
  ignored; an out-of-order publication is applied by effective date; an unknown domain is retained
  for reporting but does not enable a consumer.
- **Idempotency:** `event_id`.
- **Ordering key:** `jurisdiction_code + domain`.

#### 7.5.3 `evt.jur.rule_pack.superseded` (v1.0.0)

- **Producer:** JUR.
- **Payload consumed:** `rule_pack_id`, `superseded_by_rule_pack_id`, `jurisdiction_code`,
  `domain`, `effective_to`.
- **Behavior:** The module flags every REGULATORY script bound to the pack for impact review and
  blocks a new publication that still pins the superseded pack. Existing executions keep their
  evidence. Duplicate events are ignored; out-of-order supersession is resolved by effective date.
- **Idempotency:** `event_id`.
- **Ordering key:** `jurisdiction_code + domain`.

#### 7.5.4 `evt.mcr.rate.published` (v1.0.0)

- **Producer:** MCR.
- **Payload consumed:** `rate_id`, `from_currency`, `to_currency`, `rate_type`, `effective_date`,
  `rate`.
- **Behavior:** The module updates its optional manual/reference rate view for tests. Production
  scripts still receive rates as declared inputs; no published version is changed. Duplicate events
  are ignored; an out-of-order rate is retained by effective date; an unknown currency pair is
  logged and does not affect single-currency execution.
- **Idempotency:** `event_id`.
- **Ordering key:** `from_currency + to_currency + rate_type`.

### 7.6 General Ledger Posting Contract

#### 7.6.1 Statement of no posting

**This module never posts to the general ledger.** It creates no journal entry, journal line,
account purpose, posting date, period selection, reversal, accrual, exchange difference, or ledger
balance. It has no chart-of-accounts dependency, no period-status dependency, no posting idempotency
key, and no reversal authority. No business event in this specification has an accounting consequence
inside this module.

The module's only business output is a **rule result**: typed values, warnings, errors, and execution
evidence returned to a consumer. The consumer decides whether the result becomes a depreciation
schedule line, a tax determination, a document status, a payroll input, a regulatory finding, or a
journal. The consumer owns that decision and any posting.

#### 7.6.2 Business events and their accounting consequence

| Business event in this module | Journal emitted by this module | Reason |
|---|---|---|
| Script approved, published, superseded, or retired | None | Governance event only; no financial effect. |
| Script execution succeeds | None | The result is advisory input to the consumer; it is not an accounting entry. |
| Script execution fails or is rejected | None | A failed rule produces no financial effect and no journal. |
| Jurisdiction or alias changes | None | Registry change only. |
| Test run, coverage run, or simulation | None | Test evidence only; never a production result. |
| Execution replay | None | Replay returns an existing result; it creates no new effect. |

#### 7.6.3 What the module exports instead of journals

The result envelope in §7.3.1 is the complete handoff. Its minimum business content is:

| Handoff field | Meaning | Required | Consumer use |
|---|---|---|---|
| `execution_id` | Unique execution identity | Yes | Traceability on the consumer document |
| `execution_key` | Consumer idempotency key | Yes | Duplicate suppression and replay |
| `script_version_id` | Exact version evaluated | Yes | Evidence of the governed rule |
| `version_number` | Human-readable version | Yes | Audit and reporting |
| `content_hash` | Hash of the evaluated content and contract | Yes | Detects content substitution |
| `input_hash` | Hash of the input snapshot | Yes | Reproduces the result |
| `result_hash` | Hash of the outputs and warnings | Yes on success | Detects a result altered after handoff |
| `as_of_date` | Date basis for resolution and date functions | Yes | Confirms the effective version |
| `outputs[]` | Declared name, type, value, currency, scale | Yes on success | Consumer's business input |
| `warnings[]` | Declared warning code and message | Yes, may be empty | Operator attention; does not block |
| `errors[]` | Declared business error | Yes on failure | Blocks the consumer decision; no zero substituted |
| `steps_consumed` | Business work performed | Yes | Limit evidence and monitoring |
| `iterations_consumed` | Loop work performed | Yes | Limit evidence |
| `replay` | Whether this response repeats an earlier execution | Yes | Prevents double application |

#### 7.6.4 Acceptance and rejection by the consumer

1. A consumer accepts a result only when `status = Succeeded`, the returned `script_version_id` is
   the version the consumer resolved for the as-of date, and `content_hash` equals the published
   hash.
2. A result missing a required output, with a currency different from the declared one, with a
   mismatched hash, or marked `replay = true` for a new business calculation is rejected by the
   consumer and recorded as a reconciliation break.
3. A failed or rejected execution produces no output. The consumer must hold or block its business
   transaction; it must never substitute `0.00`, a prior result, or a manually keyed estimate.
4. A warning does not block acceptance; it is retained with the result and shown to the operator.
5. If the consumer cannot complete the handoff, it retries with the same `execution_key`. The module
   returns the original result or failure and performs no second evaluation.
6. The consumer records `execution_id`, `script_version_id`, `version_number`, `content_hash`, and
   `input_hash` on its own document so an audit can reproduce the result.

#### 7.6.5 Rounding, currency, reversal, and period rules

- **Rounding.** Each output is rounded once at its declared scale. The consumer must not re-round the
  same output; if the consumer aggregates at a different scale, it does so after acceptance and
  records the conversion.
- **Currency.** Every money output names its currency and scale. Conversion occurs only through the
  declared `CONVERT` function with a rate input or the optional currency view; the module never
  invents a functional currency or a rate.
- **Reversal.** This module does not reverse journals. When a consumer reverses or corrects its own
  document, it invokes a new execution with a new key; the module retains the original execution as
  evidence.
- **Period.** This module has no accounting period. It uses the as-of date only for effective-date
  resolution and date arithmetic. A closed ledger period does not change a script result; the
  consumer decides whether a correction is permitted.
- **Account purposes.** This module uses none. No account purpose, account code, debit, credit,
  journal number, or posting status appears in any script, execution, event, or interface.

#### 7.6.6 What the module must never determine

The module must never determine expense, revenue, asset cost, accumulated depreciation, tax payable,
liability, payment, bank, or equity amounts as accounting entries; must never select an account or a
posting date; must never create or settle a liability; must never produce a journal number; and must
never mark a business document as posted. Those decisions belong to the consumer and, where
applicable, to the general ledger.

### 7.7 Standalone and Degraded Modes

| Peer | Status | Capability lost when absent | What still works | How the actor is informed | What is retained for later completion | Production allowed |
|---|---|---|---|---|---|---|
| JUR (jurisdiction and rule pack) | Required | Authoritative canonical codes, hierarchy, rule packs, and legal source for REGULATORY publication; cross-jurisdiction inheritance evidence | Registry, authoring, validation, local alias resolution, testing, simulation, approval, publication against a verified local list, and reporting | "The jurisdiction registry is unavailable: scripts can be authored and tested against the local list, but regulatory publication is blocked until the jurisdiction and rule pack are verified." | Resolved snapshots already pinned on versions; pending re-resolution list; local alias table | **Yes** for authoring, testing, approval, and publication of non-regulatory scripts on a verified local list when CSL-CFG-021 is enabled. **No** for REGULATORY publication or a jurisdiction not present in the local list. |
| DEP (depreciation consumer) | Optional | Formula-based depreciation execution and schedule regeneration in DEP | All language, registry, testing, approval, and execution for other consumers; built-in DEP methods continue in DEP | "Depreciation formula execution is unavailable: DEP uses its built-in and parameterized methods; formula-based methods are disabled." | Formula scripts, method bindings, test fixtures, and execution requests received before the outage with their keys | **Yes** for non-DEP domains; **no** for production formula-method depreciation through this module. |
| VAT (tax consumer) | Optional | Scripted tax validations and custom treatments in VAT | All registry and testing; VAT's parameterized rule packs and standard determination continue | "Custom tax rule execution is unavailable: VAT uses its parameterized rules; custom scripted validations are disabled." | Scripts, jurisdiction bindings, test evidence, and pending execution requests | **Yes** for non-VAT domains; **no** for production scripted VAT validation. |
| GED (document consumer) | Optional | Scripted document checklist and validity rules in GED | All registry and testing; GED's configured document lists continue | "Custom document rules are unavailable: GED uses its configured checklist; scripted checks are disabled." | Scripts, checklist definitions, test evidence, and open document cases | **Yes** for non-GED domains; **no** for production scripted document checks. |
| PSC (payroll boundary) | Optional | General-language execution for payroll-owned scripts through the optional contract | Payroll script governance and calculation remain in PSC; this module's non-payroll capabilities are unaffected | "The payroll scripting contract is unavailable: payroll continues in PSC; this module does not execute payroll scripts." | Contract binding, declared inputs, and execution requests if the contract is enabled later | **Yes** for non-payroll domains; **no** for payroll execution through this module without the explicit contract. |
| UPR / SRC (regulatory consumers) | Optional | Scripted UAE or Saudi regulatory checks in UPR or SRC | All registry and testing; UPR and SRC built-in rule packs and manual procedures continue | "Custom regulatory checks are unavailable: the regulatory module uses its built-in rules and manual procedure." | Scripts, regulatory evidence, test fixtures, and pending checks | **Yes** for other domains; **no** for production scripted regulatory checks. |
| MCR (rates) | Optional | Live or manual rate lookup for conversion tests and declared conversions | Single-currency scripts and all authoring, testing, approval, publication, and execution with rates supplied as inputs | "Currency rates are unavailable: single-currency scripts continue; multi-currency tests need a declared rate." | Manual rate table entries with source and date; rate-typed test cases marked `MANUAL_TEST_RATE` | **Yes** for single-currency; **no** for multi-currency production unless every rate is a declared input. |

#### 7.7.1 Required-peer stub

The JUR stub is a deterministic local implementation of EXT-CSL-JUR-01. It provides:

1. A jurisdiction hierarchy `GLOBAL → GCC → AE → AE-AJ/AE-DU/AE-SH/AE-AZ/AE-FU/AE-RK/AE-UQ` and
   `GLOBAL → GCC → SA/QA/BH/OM/KW`, plus one free-zone example.
2. Alias mappings `UAE_AJM → AE-AJ`, `UAE_DXB → AE-DU`, and `UAE → AE`, with one unknown code and
   one deliberately ambiguous local alias.
3. One mandatory country pack and one subdivision override for conformance testing.
4. No production credentials, no live legal source, and no writing to the jurisdiction registry. The
   stub is marked `DEVELOPMENT_ONLY` and cannot be enabled in a production profile.

#### 7.7.2 Standalone capability summary

With no live peers, using the local JUR stub, the module provides the complete governance lifecycle: registry, script
identity, jurisdiction bindings against a local verified list, declared contract, validation,
versioning, testing, coverage, regression, simulation on synthetic data, dependency and impact
analysis, approval, segregation of duties, publication, reporting, and audit. It cannot execute a
production consumer decision, because that requires the consumer's context and acceptance, and it
cannot publish a REGULATORY script without the jurisdiction and rule-pack evidence. These limits are
explicit and are not hidden by a local calculation that pretends to be a production result.

### 7.8 Contract Test Scenarios

The following scenarios are the acceptance suite for the module's interfaces. Each is run against
the local stub, not a live peer. `CTS` identifiers are local test references.

| ID | Interface | Scenario | Expected result |
|---|---|---|---|
| CTS-01 | EXT-CSL-JUR-01 | Alias `UAE_AJM` on `2026-06-30` | Canonical `AE-AJ`, level `SUBDIVISION`, path `AE-AJ → AE → GCC → GLOBAL`, pack `3.2.0` |
| CTS-02 | EXT-CSL-JUR-01 | Unknown code `ZZ-XX` | No canonical code; validation blocks with CSL-E-016 |
| CTS-03 | EXT-CSL-JUR-01 | Ambiguous local alias | Blocks with CSL-E-017; no scope created |
| CTS-04 | EXT-CSL-JUR-01 | JUR unavailable during REGULATORY publication | Blocks with CSL-E-030; authoring and testing continue |
| CTS-05 | EXT-CSL-MCR-01 | Approved AED→USD rate for `2026-06-30` | Rate `0.272300000000`; `1000.00 AED` converts to `272.30 USD` |
| CTS-06 | EXT-CSL-MCR-01 | Missing rate for a date | CSL-E-006; manual table remains; single-currency scripts unaffected |
| CTS-07 | EXT-CSL-MCR-01 | MCR unavailable | Tests record `MANUAL_TEST_RATE`; no published version changes |
| CTS-08 | EXT-CSL-DEP-01 | Cost `120000.00 AED`, residual `20000.00`, life 60, period 36 | Period `1666.67`, accumulated `60000.00`, NBV `60000.00` |
| CTS-09 | EXT-CSL-DEP-01 | Mismatched cost and residual currencies | CSL-E-006; no output |
| CTS-10 | EXT-CSL-DEP-01 | Duplicate execution key with same inputs | Replay returns original amounts; no second schedule line |
| CTS-11 | EXT-CSL-VAT-01 | Valid `AE` standard-rated input | `is_valid = true`; version and hash recorded |
| CTS-12 | EXT-CSL-VAT-01 | Missing taxable amount | CSL-E-003; no determination |
| CTS-13 | EXT-CSL-VAT-01 | Rule pack superseded before publication | Publication blocked with CSL-E-030 until revalidated |
| CTS-14 | EXT-CSL-GED-01 | Complete checklist | `is_complete = true`; no missing codes |
| CTS-15 | EXT-CSL-GED-01 | Expired mandatory document | `is_complete = false` with the expired code; case remains open |
| CTS-16 | EXT-CSL-GED-01 | Restricted identifier without grant | CSL-E-025; no value retained |
| CTS-17 | EXT-CSL-PSC-01 | Valid payroll-owned contract input | Outputs returned with version evidence; PSC applies them |
| CTS-18 | EXT-CSL-PSC-01 | Undeclared payroll field supplied | CSL-E-001 or CSL-E-003; no result |
| CTS-19 | EXT-CSL-PSC-01 | PSC contract not enabled | CSL-E-026; PSC continues with its own engine |
| CTS-20 | EXT-CSL-UPR-01 | Compliant UAE establishment | `is_compliant = true`; no blocking finding |
| CTS-21 | EXT-CSL-UPR-01 | Shortfall inputs | `is_compliant = false` with the declared finding code |
| CTS-22 | EXT-CSL-SRC-01 | Consistent Saudi contribution record | `is_compliant = true`; no blocking finding |
| CTS-23 | EXT-CSL-SRC-01 | Contribution mismatch | `is_compliant = false` with the declared finding code |
| CTS-24 | Common envelope | Required output absent from the result | Consumer rejects; no business decision is recorded |
| CTS-25 | Common envelope | Same key and different input hash | CSL-E-023; original execution unchanged |

## 8. Reports and Inquiries

Every report states the business question, grain, parameters, business columns, totals, drill-down
target, typical recipients, and reconciliation purpose. Layout and chart type are out of scope.
Reports over executions and test data mask restricted values unless the viewer holds a recorded
grant; each report states the masking policy it applied.

#### CSL-RPT-001 — Script inventory and ownership

- **Business question:** Which business rules are governed by scripts, who owns them, and what do they
  do?
- **Grain:** One row per script.
- **Parameters:** Registry, domain, business object, jurisdiction, compliance class, owner, status,
  tag, as-of date.
- **Columns:** Script key, name, purpose, registry, domain, business object, jurisdiction scope,
  compliance class, owner, catalog status, current published version, effective-from, review due
  date, last execution date.
- **Totals:** Count by status, domain, compliance class, owner, and jurisdiction.
- **Drill-down:** Script detail, versions, dependencies, approvals, executions.
- **Recipients:** Domain Reviewer, Publisher, Internal Auditor.
- **Reconciliation purpose:** Confirms every active rule has an owner and a published version, and
  that no rule is governed outside the registry.

#### CSL-RPT-002 — Active versions and effective-date calendar

- **Business question:** Which version applies today, and which changes take effect in the next
  period?
- **Grain:** One row per published version and scope.
- **Parameters:** Date range, registry, domain, jurisdiction, legal entity, compliance class.
- **Columns:** Scope key, script, version, effective-from, effective-to, status, approved-by,
  published-by, content hash, successor version, successor effective date.
- **Totals:** Count of versions effective in the range; count of scopes with a change due; count of
  scopes with a gap.
- **Drill-down:** Version detail, approval evidence, publication event.
- **Recipients:** Publisher, Consumer Operator, Internal Auditor.
- **Reconciliation purpose:** Detects gaps, overlaps, and versions whose effective date falls inside
  a freeze window.

#### CSL-RPT-003 — Jurisdiction coverage and inheritance

- **Business question:** Which jurisdictions are covered by which scripts, and where is a rule
  inherited rather than local?
- **Grain:** One row per script, canonical jurisdiction, and coverage state.
- **Parameters:** Registry, domain, business object, jurisdiction, as-of date, coverage state.
- **Columns:** Script, jurisdiction, level, mandatory flag, inheritance parent, coverage state
  (`LOCAL`, `INHERITED`, `MISSING`, `CONFLICT`), effective version, resolution path.
- **Totals:** Count by coverage state and jurisdiction; count of missing or conflicting scopes.
- **Drill-down:** Script scope, binding, resolution evidence.
- **Recipients:** Regulatory Reviewer, Publisher, Global Process Owner.
- **Reconciliation purpose:** Confirms that every active jurisdiction scope has exactly one
  applicable version and that mandatory rules are not silently overridden.

#### CSL-RPT-004 — Version change and approval history

- **Business question:** Who changed what, why, when, and who approved it?
- **Grain:** One row per version event (created, submitted, returned, rejected, approved, published,
  superseded, retired).
- **Parameters:** Script, date range, actor, event type, compliance class, jurisdiction.
- **Columns:** Script, version, event, actor, role, timestamp, reason, policy reference, prior and
  new status, content hash.
- **Totals:** Count by event type and actor; count of versions with no approval evidence.
- **Drill-down:** Version detail, approval record, change request.
- **Recipients:** Internal Auditor, Domain Reviewer, Publisher.
- **Reconciliation purpose:** Proves that every Published version has a complete, independent
  approval chain and a recorded change reason.

#### CSL-RPT-005 — Segregation-of-duties and approval evidence

- **Business question:** Were author, reviewer, approver, and publisher independent for every
  published version?
- **Grain:** One row per version and required approval step.
- **Parameters:** Date range, registry, domain, compliance class, exception-only flag.
- **Columns:** Version, step, required role, actor, decision, decided-at, independence confirmed,
  exception reason, dual-control satisfied.
- **Totals:** Count of complete chains; count of exceptions by type.
- **Drill-down:** Approval record and actor role history.
- **Recipients:** Internal Auditor, Compliance Officer, Publisher.
- **Reconciliation purpose:** Detects self-approval, missing regulatory review, and missing second
  approval before or after publication.

#### CSL-RPT-006 — Test coverage and gate status

- **Business question:** Is each version tested across its branches and boundaries, and does it pass
  the coverage gate?
- **Grain:** One row per version and latest test run.
- **Parameters:** Registry, domain, compliance class, coverage gate state, date range.
- **Columns:** Script, version, content hash, test cases, passed, failed, blocked, branch coverage,
  boundary coverage, gate threshold, verdict, last run date.
- **Totals:** Count of versions below gate; average coverage by domain.
- **Drill-down:** Test run, case results, uncovered branches.
- **Recipients:** Test Analyst, Domain Reviewer, Publisher.
- **Reconciliation purpose:** Confirms that every Approved or Published version has a passing test
  run against its current content hash.

#### CSL-RPT-007 — Regression and simulation results

- **Business question:** What changes when a candidate version replaces the baseline, and on which
  data?
- **Grain:** One row per simulation or regression comparison.
- **Parameters:** Script, baseline version, candidate version, date range, risk level, dataset class.
- **Columns:** Simulation ID, dataset reference, row count, compared rows, changed rows, changed
  percentage, maximum absolute variance, maximum relative variance, masking evidence, risk level,
  dual-control flag.
- **Totals:** Changed rows and maximum variance; count by risk level.
- **Drill-down:** Simulation detail, changed row sample (masked), impact assessment.
- **Recipients:** Domain Reviewer, Test Analyst, Internal Auditor.
- **Reconciliation purpose:** Supports the publication decision and proves that material differences
  were reviewed and approved.

#### CSL-RPT-008 — Execution log and failure analysis

- **Business question:** Which rules ran, for which consumers, with what result, and what failed?
- **Grain:** One row per execution.
- **Parameters:** Date range, consumer, domain, script, jurisdiction, status, error code.
- **Columns:** Execution ID, key, script, version, consumer, object, jurisdiction, as-of date,
  status, error code, warning count, steps, iterations, duration, replay flag.
- **Totals:** Count by status, consumer, and error code; failure rate.
- **Drill-down:** Execution record, input snapshot (masked), result envelope.
- **Recipients:** Consumer Operator, Rule Author, Internal Auditor.
- **Reconciliation purpose:** Confirms every consumer execution has a recorded version and result,
  and that failures were investigated.

#### CSL-RPT-009 — Execution volume and limit utilization

- **Business question:** Which rules approach their execution limits, and where is a limit change or
  rule simplification needed?
- **Grain:** One row per script, version, and period.
- **Parameters:** Date range, domain, consumer, utilization threshold.
- **Columns:** Script, version, executions, average steps, maximum steps, average iterations,
  maximum iterations, maximum collection, maximum outputs, maximum duration, limit utilization
  percentage, limit breaches.
- **Totals:** Count of breaches; count of scripts above 80% utilization.
- **Drill-down:** Execution detail and limit configuration.
- **Recipients:** Rule Author, Consumer Operator, Publisher.
- **Reconciliation purpose:** Detects runaway or inefficient rules and supports evidence-based limit
  review without using performance engineering targets.

#### CSL-RPT-010 — Dependency and impacted-consumer map

- **Business question:** What depends on a script or function, and who is affected if it changes?
- **Grain:** One row per dependency edge.
- **Parameters:** Script, dependency type, domain, jurisdiction, depth, status.
- **Columns:** From script/version, to type, to reference, pinned version, pinned hash, required
  flag, dependency status, consumer modules affected, business objects affected, risk level.
- **Totals:** Count of dependencies by type and status; count of broken or cyclic edges.
- **Drill-down:** Dependency detail and impact assessment.
- **Recipients:** Rule Author, Publisher, Internal Auditor.
- **Reconciliation purpose:** Confirms that every published dependency is resolvable and that no
  cycle or orphaned edge remains.

#### CSL-RPT-011 — Unused, orphaned, and deprecated scripts

- **Business question:** Which scripts are no longer executed, have no owner, or are waiting to be
  retired?
- **Grain:** One row per script.
- **Parameters:** No-execution period, registry, domain, owner, status.
- **Columns:** Script, owner, status, last execution date, execution count in period, last published
  version, dependent count, replacement script, recommended action.
- **Totals:** Count by recommendation and domain.
- **Drill-down:** Script detail and execution history.
- **Recipients:** Publisher, Domain Reviewer, Internal Auditor.
- **Reconciliation purpose:** Supports estate cleanup and confirms that no orphaned script remains
  active without an owner or consumer.

#### CSL-RPT-012 — Jurisdiction alias and unresolved-code exceptions

- **Business question:** Which aliases are unverified, ambiguous, expired, or mapped to a code that no
  longer exists?
- **Grain:** One row per alias or unresolved code occurrence.
- **Parameters:** Source (`JUR` or `LOCAL`), domain, as-of date, exception type.
- **Columns:** Alias, canonical code, level, source, effective-from, effective-to, verified, last
  verified date, exception type, affected scripts.
- **Totals:** Count by exception type and source.
- **Drill-down:** Alias detail, affected scope, verification evidence.
- **Recipients:** Regulatory Reviewer, Data Steward, Publisher.
- **Reconciliation purpose:** Confirms that every alias used by a published script resolves to one
  verified canonical code.

#### CSL-RPT-013 — Upcoming effective dates and review calendar

- **Business question:** Which publications, supersessions, retirements, and regulatory reviews are
  due in the next period?
- **Grain:** One row per scheduled event.
- **Parameters:** Date range, domain, jurisdiction, event type, owner.
- **Columns:** Event type, script, version, jurisdiction, effective date, publication deadline,
  review due date, owner, status, dependency readiness.
- **Totals:** Count by event type and readiness state.
- **Drill-down:** Version, approval chain, dependency graph.
- **Recipients:** Publisher, Domain Reviewer, Regulatory Reviewer.
- **Reconciliation purpose:** Prevents missed effective dates and identifies changes that cannot be
  published before their freeze point.

#### CSL-RPT-014 — Consumer execution reconciliation

- **Business question:** Do consumer records and CSL execution records agree on what was executed and
  what result was used?
- **Grain:** One row per consumer document and script execution.
- **Parameters:** Date range, consumer, domain, jurisdiction, reconciliation status.
- **Columns:** Consumer document, execution ID, script, version, content hash, input hash, result
  hash, consumer-recorded result, status, difference.
- **Totals:** Count matched, unmatched, and mismatched; count of missing execution references.
- **Drill-down:** Execution record and consumer document reference.
- **Recipients:** Consumer Operator, Internal Auditor, Publisher.
- **Reconciliation purpose:** Confirms that every consumer result has a matching execution and that
  no result was altered after handoff.

#### CSL-RPT-015 — Audit trail and restricted-data access

- **Business question:** Who accessed, changed, approved, published, executed, exported, or attempted
  to circumvent a control?
- **Grain:** One row per audit event.
- **Parameters:** Date range, actor, role, action, object type, object, restricted-data flag.
- **Columns:** Timestamp, actor, role, action, object type, object ID, before summary, after summary,
  reason, source, restricted-data grant, export row count.
- **Totals:** Count by action and actor; count of denied or failed attempts.
- **Drill-down:** Object detail and related approval or execution.
- **Recipients:** Internal Auditor, Data Steward, Compliance Officer.
- **Reconciliation purpose:** Provides complete evidence for audit, data-protection review, and
  control testing.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Capability pair | Why it is incompatible | Enforcement |
|---|---|---|
| Author a version / Review the same version | The author would confirm their own business intent and test adequacy. | The review step rejects the author with CSL-E-019. |
| Author a version / Approve the same version | The author would authorize their own rule for production. | Approval rejects the author with CSL-E-019. |
| Author a version / Publish the same version | The author would put their own rule into production. | Publication rejects the author with CSL-E-019. |
| Domain Reviewer / Approve the same version | Review and approval would collapse into one decision. | The approval step requires an actor distinct from the domain reviewer for HIGH_IMPACT versions. |
| Regulatory Reviewer / Author or Approver | Regulatory assurance would not be independent. | A regulatory script requires a regulatory reviewer distinct from both; otherwise CSL-E-020. |
| Test Analyst / Approve the same version | Test evidence would be self-certified. | For HIGH_IMPACT versions the approver must not be the test analyst of record. |
| Data Steward grant / Author of the script using restricted data | The data user would widen their own access. | The grant is recorded by a Data Steward who is not the author; access is checked at test and execution. |
| Publisher / Configure the approval matrix | The publisher could weaken the control that governs publication. | Configuration changes require a separate configuration approver and audit evidence. |

Delegation is permitted only for the approver role, only to an actor with the same or higher
authority, and only with a recorded delegation period. A delegated approval is still checked against
the author and reviewer independence rules. The author, regulatory reviewer, and publisher roles
cannot be delegated to the same actor for the same version.

### 9.2 Approval Matrix

| Compliance class | Required review | Required approval | Dual control | Additional evidence |
|---|---|---|---|---|
| STANDARD | Domain review | One approver | No, unless the impact assessment says HIGH | Test run at or above the standard coverage gate |
| REGULATORY | Domain review and independent regulatory review | One approver | No, unless the impact assessment says HIGH | Legal source, review date, rule-pack reference, regulatory decision |
| HIGH_IMPACT | Domain review and independent regulatory review where the domain is regulatory | Two independent approvers | Yes | Impact assessment, simulation, dual-control evidence, rollback plan |
| Emergency correction | Post-implementation domain and regulatory review within one business day | Two approvers before release where practicable; otherwise immediately after | Yes | Defect or legal basis, affected executions, auditor notification, correction plan |

An approver may approve only within their delegated jurisdiction, domain, and risk authority. A
version whose impact assessment is HIGH cannot be approved by a single approver even when its
compliance class is STANDARD. An emergency correction cannot bypass the prohibition on self-approval
and cannot be used to introduce a new rule; it corrects a defect in an existing published rule.

### 9.3 Audit Trail

The module retains immutable audit evidence for:

1. Registry, script, scope, version, contract, language-version, and function-library creation and
   change, with before and after summaries.
2. Every validation finding, test run, coverage result, regression comparison, and simulation,
   linked to the exact content hash.
3. Every review, approval, rejection, withdrawal, publication, supersession, retirement, and
   rollback, with actor, role, time, decision, and evidence reference.
4. Every execution, replay, failure, limit breach, and idempotency conflict, with the input snapshot
   and result envelope (restricted values masked in the audit view).
5. Every access to a restricted input, every grant, every export, and every denied access attempt.
6. Every configuration change that affects approval, coverage, limits, retention, masking, or
   publication freeze.

Audit records are append-only. A correction is a new audit event that references the original; the
original is never edited or deleted before its retention period ends. The Internal Auditor and the
Data Steward can view the audit trail read-only; the Rule Author sees only the records for scripts
they may access.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Effective versions vs active scopes | Each publication and monthly review | Zero: one effective version per scope and date | Correct the effective window or retire the conflicting version; record the break. |
| Consumer execution records vs CSL executions | Daily or each consumer close | Zero unmatched executions | Locate the missing execution, replay the key, or record an approved manual result with evidence. |
| Test evidence vs approved content hash | Each approval and publication | Zero: evidence must match the content hash | Re-run the suite; block publication until evidence matches. |
| Approval chain vs compliance class | Each publication and monthly review | Zero missing steps or independence failures | Hold publication, complete the missing step, or escalate the exception. |
| Dependency pins vs published dependency versions | Each publication and dependency change | Zero broken pins | Republish the caller with a valid pin or retire the dependency. |
| Jurisdiction alias table vs resolved scopes | Monthly and on jurisdiction change | Zero unverified aliases for REGULATORY scripts | Verify the alias, correct the scope, or block publication. |
| Execution limits vs configured limits | Continuous monitoring; reviewed monthly | Zero breaches without investigation | Investigate, simplify the rule, or approve a limit change. |

There is no accounting period close in this module. The equivalent control is the **effective-date
cutover**: a version becomes effective on a stated date, the prior version ends the day before, and a
publication inside the freeze window requires explicit authority. The Publisher maintains a cutover
calendar, and the Consumer Operator confirms that new executions use the new version from the
effective date. A retroactive effective date is permitted only for a correction with legal basis,
regulatory approval, and an impact assessment; it never rewrites an execution that already occurred.

### 9.5 Compliance and Retention

- **Jurisdiction evidence.** Every REGULATORY script, and every HIGH_IMPACT script in a regulatory
  domain, records its jurisdiction, legal source, source citation, effective dates, regulatory
  reviewer, and review date. These are
  effective-dated configuration and evidence, not universal legal truths.
- **Retention.** Script versions, approvals, test evidence, simulations, impact assessments,
  executions, and audit records are retained for the configured period, defaulting to ten years
  after the version is superseded or retired. A longer statutory period in the applicable
  jurisdiction overrides the default and is recorded on the version.
- **Legal hold.** A legal hold suspends deletion for the named scripts, versions, executions, or
  audit records. The hold, its scope, its authority, and its release are audit-recorded.
- **Data protection.** Test and simulation data is synthetic or masked. Restricted inputs require a
  grant, are minimized in the input snapshot, and are masked in reports and audit views. Exports of
  test or execution data require a Data Steward approval and are audit-recorded.
- **No legal or tax advice.** The specification states business controls and evidence requirements.
  Ambiguities about a jurisdiction's rule are recorded as open questions for legal or tax review;
  they are not resolved by assuming uniformity across countries.
- **No source-code dependency.** The module does not require, store, or execute vendor source code.
  Scripts are business-rule text with declared semantics.

## 10. Configuration Parameters

Configuration is business policy. Each parameter states its scope, default, allowed values, business
effect, and effective timing. A configuration change is audit-recorded; a change to approval,
coverage, masking, retention, or publication freeze requires a separate configuration approver and
cannot be made by the publisher alone.

| ID | Parameter | Type | Default | Allowed values / range | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| CSL-CFG-001 | Default language version | string | `1.0` | A Published language version | Module | New Draft versions use this language version. | Immediately for new drafts; existing versions keep their declared version. |
| CSL-CFG-002 | Maximum script body length | int | 20000 | 1000–100000 characters | Module | A longer body is rejected with CSL-E-012. | Immediately. |
| CSL-CFG-003 | Maximum evaluation steps | int | 10000 | 100–1000000 | Domain | Stops a rule that exceeds the step budget with CSL-E-010. | Immediately for new executions; a running execution uses the limit in force at its start. |
| CSL-CFG-004 | Maximum loop iterations | int | 1000 | 1–100000 | Domain | Stops a rule that exceeds the iteration budget with CSL-E-009. | Immediately. |
| CSL-CFG-005 | Maximum collection items | int | 500 | 1–50000 | Domain | Rejects a larger declared collection with CSL-E-008. | Immediately. |
| CSL-CFG-006 | Maximum execution seconds | int | 5 | 1–60 | Domain | Stops a rule that exceeds the business time budget with CSL-E-010. | Immediately. |
| CSL-CFG-007 | Default rounding mode | enum | `HALF_UP` | `HALF_UP`, `HALF_EVEN`, `DOWN`, `UP` | Module | Sets the mode used when an output does not declare one. | Immediately for new versions; published versions keep their declaration. |
| CSL-CFG-008 | Maximum output scale | int | 3 | 0–3 | Domain / currency | Rejects a money output scale above the limit with CSL-E-007; currency minor units always apply. | Immediately. |
| CSL-CFG-009 | Rate precision | int | 12 | 12–18 | Module | Minimum decimal places carried for a rate before conversion. | Immediately. |
| CSL-CFG-010 | Branch coverage threshold | decimal(5,2) | 100.00 | 0.00–100.00 | Compliance class | Sets the branch coverage needed for approval; below it raises CSL-E-021. | From the next approval; existing approvals are not retroactively invalidated. |
| CSL-CFG-011 | Boundary coverage threshold | decimal(5,2) | 100.00 | 0.00–100.00 | Compliance class | Sets the boundary coverage needed for approval. | From the next approval. |
| CSL-CFG-012 | Function deprecation grace days | int | 180 | 0–730 | Module | A deprecated function remains usable for new versions until the grace period ends. | From the deprecation date. |
| CSL-CFG-013 | Standard approval count | int | 1 | 1–2 | Compliance class | Number of independent approvals for a STANDARD version. | From the next approval. |
| CSL-CFG-014 | Dual-control risk threshold | enum | `HIGH` | `LOW`, `MEDIUM`, `HIGH` | Domain | At or above the threshold, two independent approvals are required. | From the next impact assessment. |
| CSL-CFG-015 | Regulatory review interval | int | 365 | 30–1095 days | Jurisdiction | A review older than the interval blocks regulatory publication with CSL-E-020. | From the review date. |
| CSL-CFG-016 | Publication freeze days | int | 10 | 0–60 days | Jurisdiction / domain | A publication closer than the freeze to its effective date is blocked with CSL-E-029. | Immediately. |
| CSL-CFG-017 | Idempotency retention days | int | 365 | 30–1095 days | Consumer | An execution key remains deduplicated for the retention period. | Immediately. |
| CSL-CFG-018 | Execution retention years | int | 10 | 1–30 years | Jurisdiction | Execution, input snapshot, and result evidence are retained for the period. | From the execution date. |
| CSL-CFG-019 | Version retention years | int | 10 | 1–30 years | Jurisdiction | Superseded and retired versions and their approval evidence are retained. | From the supersession or retirement date. |
| CSL-CFG-020 | Masking policy | enum | `STANDARD_IDENTIFIERS_REMOVED` | `NONE`, `STANDARD_IDENTIFIERS_REMOVED`, `FULL_PSEUDONYMIZATION` | Dataset / domain | Sets how direct identifiers and restricted values are masked in tests and reports. | Immediately for new datasets; existing evidence keeps its recorded policy. |
| CSL-CFG-021 | Local jurisdiction list production allowed | bool | `false` | `true`, `false` | Module | Permits production use of a verified local jurisdiction list when JUR is absent. | Immediately; enabling requires compliance approval. |
| CSL-CFG-022 | Consumer enablement | list | empty | `DEP`, `VAT`, `GED`, `PSC`, `UPR`, `SRC` | Consumer / domain | Enables production execution for a consumer; disabled requests fail with CSL-E-026. | Immediately for new executions. |
| CSL-CFG-023 | Maximum simulation rows | int | 10000 | 100–100000 | Domain | Caps the dataset size for a simulation; a larger dataset is rejected with CSL-E-028. | Immediately. |
| CSL-CFG-024 | Emergency publication authority | string | `Compliance Officer` | A configured business role | Module | Names the role that may authorize a publication inside the freeze window. | Immediately. |

## 11. Edge Cases and Error Handling

| Case | Handling | Error |
|---|---|---|
| Required input absent | Stop before evaluation; do not substitute zero or a prior value. | CSL-E-003 |
| Optional input absent with no default | Treat as missing; if the script reads it, raise the declared error or return the declared warning. | CSL-E-003 or declared code |
| Negative amount when the output forbids negative | Reject the value; do not take an absolute value silently. | Declared business error |
| Zero amount | Evaluate normally; zero is a value, not a missing value. | None unless the script declares a minimum |
| Division by zero | Stop the evaluated path; no output is released. | CSL-E-005 |
| Currency mismatch | Reject the operation; require an explicit conversion. | CSL-E-006 |
| Rounding tie at a negative value | Round away from zero under half-up; state the mode for statutory alternatives. | None |
| Rate with fewer than 12 significant digits | Reject the rate as insufficient precision. | CSL-E-006 |
| Leap day in a date input | Accept `2028-02-29`; reject `2027-02-29`. | CSL-E-002 |
| Month-end when adding months | Clamp to the last valid day of the target month. | None |
| Period end equals period start | One-day period; prorate accordingly. | None |
| Reversed date period | Reject the period. | CSL-E-002 |
| Effective-date boundary | The version is effective on its `effective_from` date and through its `effective_to` date inclusive. | None |
| Two published versions overlap | Stop resolution; do not pick the later one silently. | CSL-E-013 |
| No version for the as-of date | Stop resolution; do not fall back to an expired version. | CSL-E-014 |
| Alias maps to two codes | Stop normalisation; require correction. | CSL-E-017 |
| Alias is unknown | Stop scope creation; do not invent a code. | CSL-E-016 |
| Mandatory parent overridden without authority | Block publication; preserve the parent rule. | CSL-E-018 |
| Collection larger than the limit | Stop before evaluating the excess item. | CSL-E-008 |
| Loop bound above the limit | Reject at validation, before publication. | CSL-E-009 |
| Step or time limit exceeded | Stop; record consumed work; release no partial outputs. | CSL-E-010 |
| Recursion or unbounded loop | Reject at validation. | CSL-E-009 |
| Function retired after publication | The published version keeps its pinned library and remains replayable; a new version must use a supported function. | CSL-E-011 |
| Dependency target is Draft or Retired | Block publication and new execution of the caller. | CSL-E-024 |
| Dependency cycle | Block publication; report the cycle path. | CSL-E-024 |
| Duplicate execution key with same inputs | Return the original result as a replay. | None (replay) |
| Duplicate execution key with different inputs | Reject the request; preserve the original. | CSL-E-023 |
| Retired version invoked for a new execution | Reject; do not use a successor automatically. | CSL-E-015 |
| Content hash differs from the approved hash | Reject; treat as a control incident. | CSL-E-027 |
| Restricted field without a grant | Refuse the read; no value is retained. | CSL-E-025 |
| Simulation dataset contains unmasked identifiers | Refuse the run; require masking. | CSL-E-025 |
| Consumer disabled | Reject before resolution. | CSL-E-026 |
| Publication inside the freeze window | Block unless emergency authority is recorded. | CSL-E-029 |
| Rule pack superseded before publication | Block until the version is revalidated against the current pack. | CSL-E-030 |
| Regulatory review expired | Block publication until renewed. | CSL-E-020 |
| Self-approval attempt | Reject; keep the version in InReview. | CSL-E-019 |
| Test evidence for a prior content hash | Reject approval; require a run against the current hash. | CSL-E-021 |
| An unapproved regression difference | Block publication; require explicit approval or correction. | CSL-E-022 |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. A consumer can supply a stable execution key and a declared input snapshot; without them, only
   authoring, testing, and simulation are possible.
2. The jurisdiction registry is the authoritative source for canonical codes, hierarchy, and rule
   packs. A local list is a verified fallback, not a competing authority.
3. Every script has a business owner and a domain reviewer; a script with no owner cannot be
   published.
4. The module's business-rule text is stored and reviewed as governed content. Its concrete notation
   is an implementation choice as long as the declared semantics in this specification are preserved.
5. Jurisdiction-specific values used by a script are configuration or rule-pack content; they are
   never hard-coded as universal truths.
6. A consumer remains accountable for its own business decision, filing, document status, or posting
   after receiving a script result.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| CSL-OQ-001 | Should the language be authored as free business text, a structured form, or a mix of both? | Affects authoring usability, review evidence, and the validation approach, but not the business semantics defined here. | Let each implementation choose one notation and require that the declared semantics, declared contract, and content hash are preserved; record the choice in the implementation profile. |
| CSL-OQ-002 | When PSC and CSL are both installed, which module governs a script that is used by payroll but expressed in the general language? | Could duplicate approval authority or create two execution paths. | Keep payroll script governance in PSC and use EXT-CSL-PSC-01 only for execution under a PSC-owned contract; record the boundary in the deployment profile and the PSC local view. |
| CSL-OQ-003 | If the jurisdiction registry and a local alias table disagree, which wins for a REGULATORY script? | A wrong canonical code could apply the wrong rule. | The registry wins when reachable; a local alias is usable only when verified and the registry is unavailable, and the version records the source and verification date. |
| CSL-OQ-004 | Who may authorize an override of a mandatory country script for a free zone or subdivision? | A local deviation could breach a mandatory federal rule. | Require the regulatory reviewer, the jurisdiction owner, and the publisher to approve; if the jurisdiction's policy forbids the override, do not permit it. |
| CSL-OQ-005 | What retention period applies to script versions and executions in each jurisdiction? | Retention shorter than the statutory period creates compliance risk; longer retention increases privacy exposure. | Default to ten years, record a jurisdiction-specific override with legal source, and apply legal hold where notified. |
| CSL-OQ-006 | May a tax authority filing consume a CSL result directly, or must VAT revalidate it? | Direct consumption could make CSL responsible for a tax determination it does not own. | VAT remains accountable and revalidates before filing; CSL returns evidence, not a filing decision. |
| CSL-OQ-007 | For multi-currency scripts, is the rate a declared input or a live currency-view read? | A live read can change results between runs and weaken reproducibility. | Prefer a declared rate input for production; allow the optional view only for tests and explicitly declared conversions, and record the rate source in the execution. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources were consulted on **2026-12-07**. Only pages that were actually opened and readable are
listed. No source code, repository, database schema, decompiled artefact, private API, or vendor
internal design document was used. The sources inform terminology and common business practice; they
are not normative for any requirement in this specification.

| # | Source | Publisher | URL | What it informed |
|---|---|---|---|---|
| S-1 | Oracle HRMS FastFormula User Guide — FastFormula overview, components, expressions, functions | Oracle | https://docs.oracle.com/cd/E26401_01/doc.122/e59058/T1774T1776.htm | Declared inputs and read-only input values; assignment and return statements; constants and local variables; conditional logic; deterministic left-to-right expression evaluation; rounding, minimum/maximum, date, lookup, and error-raising functions; formula error behavior. |
| S-2 | Enhance Integrations with Calculated Fields (Workday Education course manual) | Workday | https://doc.workday.com/workday-education/en-us/course-manuals/creating-and-securing-integrations/enhance-integrations-with-calculated-fields.html | Calculated values bound to a business object; runtime resolution from existing data; ordered condition evaluation where the first true condition wins; range-band and tier-style functions; aggregation, date, and currency functions; business-object scoping of available fields. |
| S-3 | ISO 3166-2:AE — United Arab Emirates subdivision codes (secondary restatement) | Wikipedia contributors, restating the ISO 3166-2:AE code list | https://en.wikipedia.org/wiki/ISO_3166-2:AE | The seven UAE emirate codes `AE-AJ`, `AE-AZ`, `AE-DU`, `AE-FU`, `AE-RK`, `AE-SH`, `AE-UQ`, and the two-part structure of an ISO 3166-2 code. This is a secondary restatement, not an official ISO publication; the codes used in this specification are marked for verification against the ISO Online Browsing Platform before production. |
| S-4 | IAS 16 Property, Plant and Equipment | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-16-property-plant-and-equipment/ | Depreciation as the systematic allocation of a depreciable amount over useful life; the depreciable amount as cost less residual value; the requirement to review useful life, residual value, and method; the prohibition on a revenue-based depreciation method. |
| S-5 | IAS 8 Basis of Preparation of Financial Statements | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-8-basis-of-preparation-of-financial-statements/ | The distinction between a change in accounting policy and a change in accounting estimate; prospective recognition of a change in estimate in the period of change or in the period and future periods. |

**Access limitations recorded honestly.** The official ISO Online Browsing Platform page for ISO 3166
returned HTTP 403 on 2026-12-07, so it is not cited as a consulted source; S-3 is a secondary
restatement and the emirate codes are treated as configuration to verify. The SAP Help page on
payroll schemas and personnel calculation rules and the Odoo salary-rules page were also attempted on
2026-12-07 but returned client-rendered shells without readable business content, so neither is
cited. The specification does not rely on them for any normative statement.

### 13.2 Derivation Notes

| Topic | Basis | Note |
|---|---|---|
| Declared inputs, read-only input values, assignment, return, conditional evaluation | S | S-1 describes formulas that take declared inputs, assign local values, return a value, and evaluate expressions inside-out and left-to-right. This specification adopts the same business semantics without reproducing any syntax or implementation. |
| Business-object scoping, runtime resolution, first-true condition, range bands, aggregation | S | S-2 describes calculated values associated with a business object, resolved at runtime from existing data, with ordered conditions and band/aggregation functions. This informed the domain/object binding, the tier and band functions, and the deterministic condition rule. |
| UAE emirate codes and the `AE-AJ`/`UAE_AJM` alias example | S | S-3 confirms the two-part subdivision code and the seven emirate codes. The alias `UAE_AJM` is a locally defined business alias, not an ISO code. |
| Depreciation as systematic allocation; residual, useful life, and method review | S | S-4 informs the depreciation helper semantics and the residual floor. The actual method, life, convention, and jurisdiction applicability belong to the depreciation capability, not this module. |
| Change in estimate recognized prospectively | S | S-5 informs the versioning rule that a published version is not rewritten and a change applies from its effective date. |
| Language boundary: no I/O, network, file, database, random, clock, or user interaction | D | The prohibition is the project's control design for deterministic, reproducible business rules. It is stricter than any single vendor formula language and is stated as a local requirement. |
| Script registry with jurisdiction dimension, aliases, and effective dating | D | Combines the jurisdiction-resolution need with the one-version-per-scope rule. The alias and specificity model is the project's own business analysis. |
| One effective version per scope and date | D | A control decision to prevent ambiguous rule application; the source material describes effective dating but does not mandate this exact uniqueness. |
| Draft, In Review, Approved, Published, Superseded, Retired lifecycle | D | The project's governance lifecycle. The source material describes configurable rules but not this approval chain. |
| Segregation of duties, dual control, regulatory review | D | The project's control design for high-impact and regulatory customization. |
| Coverage and boundary gates; regression comparison | D | The project's test-evidence design. Coverage is defined in business terms; no vendor testing tool is prescribed. |
| Input snapshot, content hash, input hash, result hash, execution key, replay | D | The project's reproducibility and idempotency design. Vendors describe formulas and calculated fields but not this exact evidence model. |
| No general ledger posting | D | The module returns rule results to consumers. The accounting consequence belongs to the consumer that owns the business transaction; this is a boundary decision, not a sourced accounting rule. |
| GCC jurisdiction examples and free-zone level | D | Illustrative configuration. No claim is made that a specific free zone has a particular rule; the example exists to test hierarchy and specificity. |
| Monetary and rate conventions | D | Restated from the project's shared conventions for this specification. They follow common exact-decimal and ISO 4217 practice. |

Nothing in this specification is copied from a vendor manual. Short factual phrases are paraphrased.
Jurisdiction-specific values are configuration with a jurisdiction and effective date, not universal
truths.

---

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| CSL-FR-001 | Enforce the business-rule language boundary | Must | 3.1 |
| CSL-FR-002 | Restrict a script to declared inputs and outputs | Must | 3.1 |
| CSL-FR-003 | Evaluate deterministically with a fixed order | Must | 3.1 |
| CSL-FR-004 | Bound iteration and execution | Must | 3.1 |
| CSL-FR-005 | Type every value and enforce compatibility | Must | 3.2 |
| CSL-FR-006 | Apply money, rate, and rounding rules | Must | 3.2 |
| CSL-FR-007 | Define null, zero, negative, and missing-value behavior | Must | 3.2 |
| CSL-FR-008 | Evaluate arithmetic, comparison, boolean, and conditional expressions | Must | 3.3 |
| CSL-FR-009 | Assign and scope constants and local variables | Must | 3.3 |
| CSL-FR-010 | Iterate over a declared collection within bounds | Must | 3.3 |
| CSL-FR-011 | Raise a business error or warning | Must | 3.3 |
| CSL-FR-012 | Provide numeric, rounding, and boundary functions | Must | 3.4 |
| CSL-FR-013 | Provide depreciation and financial helper functions | Must | 3.4 |
| CSL-FR-014 | Provide date, duration, and period functions | Should | 3.4 |
| CSL-FR-015 | Provide lookup, tier, table, and aggregation functions | Must | 3.4 |
| CSL-FR-016 | Convert currency through an optional currency view | Should | 3.4 |
| CSL-FR-017 | Look up and validate a jurisdiction | Must | 3.4 |
| CSL-FR-018 | Define the script anatomy and declared contract | Must | 3.5 |
| CSL-FR-019 | Validate a script version before review | Must | 3.5 |
| CSL-FR-020 | Register a script with jurisdiction and aliases | Must | 3.6 |
| CSL-FR-021 | Normalise jurisdiction codes and aliases | Must | 3.6 |
| CSL-FR-022 | Resolve one applicable version by scope and date | Must | 3.6 |
| CSL-FR-023 | Inherit and override scripts across jurisdictions | Must | 3.6 |
| CSL-FR-024 | Search the script registry | Should | 3.6 |
| CSL-FR-025 | Version a script and record the change reason | Must | 3.7 |
| CSL-FR-026 | Publish, supersede, retire, and roll back | Must | 3.7 |
| CSL-FR-027 | Compare and clone versions | Should | 3.7 |
| CSL-FR-028 | Maintain test cases with expected outputs | Must | 3.8 |
| CSL-FR-029 | Execute the test suite and record results | Must | 3.8 |
| CSL-FR-030 | Enforce coverage and boundary gates | Must | 3.8 |
| CSL-FR-031 | Compare regression and simulate on masked data | Must | 3.8 |
| CSL-FR-032 | Enforce segregation of duties and dual control | Must | 3.9 |
| CSL-FR-033 | Require regulatory review for jurisdiction-specific scripts | Must | 3.9 |
| CSL-FR-034 | Execute a published version for a consumer | Must | 3.10 |
| CSL-FR-035 | Record version, input snapshot, and output on every execution | Must | 3.10 |
| CSL-FR-036 | Guarantee idempotent execution and replay | Must | 3.10 |
| CSL-FR-037 | Record dependencies and detect cycles | Must | 3.11 |
| CSL-FR-038 | Analyse the impact of a change | Must | 3.11 |
| CSL-FR-039 | Restrict data access and mask simulation data | Must | 3.11 |
| CSL-FR-040 | Audit authoring, approval, and execution | Must | 3.11 |
| CSL-FR-041 | Provide registry, coverage, and execution reporting | Should | 3.12 |
| CSL-FR-042 | Operate the standalone authoring and test harness | Must | 3.12 |

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Alias | An alternative jurisdiction code that resolves to one canonical code for a stated period. |
| Band | A flat rate structure in which the whole amount is evaluated at the rate of the band it falls into. |
| Baseline version | The published or approved version against which a candidate version's regression and simulation results are compared. |
| Bounded iteration | Repetition over a collection or range whose maximum count is known before evaluation and is within the configured limit. |
| Branch coverage | The percentage of a script's decision branches exercised by at least one passing test case. |
| Canonical code | The single jurisdiction code to which all aliases resolve on a given date. |
| Change request | The business record that justifies creating, changing, or retiring a script, including its impact and approvals. |
| Compliance class | The governance category of a script: `STANDARD`, `REGULATORY`, or `HIGH_IMPACT`. |
| Consumer | The business module or process that invokes a published script and uses its result. |
| Content hash | A stable digest of a version's body and declared contract, used to prove that the evaluated content is the approved content. |
| Declared contract | The complete set of inputs, constants, local variables, outputs, error and warning codes, dependencies, and result types that a version exposes. |
| Dependency | A versioned reference from a script version to another script version, function, lookup table, rule pack, or language version. |
| Deterministic | Producing identical outputs for identical version content, input snapshot, dependency versions, and as-of date. |
| Domain | The business area of a script, such as `DEPRECIATION`, `VAT`, `EMPLOYEE_DOCUMENTS`, or `REGULATORY_VALIDATION`. |
| Dual control | The requirement that two independent approvers authorize a high-impact change. |
| Effective date | The first business date on which a published version applies. |
| Emergency correction | A narrowly scoped correction of a defect in an existing published rule, with retrospective review and dual control. |
| Execution envelope | The request and result structure exchanged with a consumer, including version, hashes, outputs, warnings, errors, and limits. |
| Execution key | The consumer-supplied idempotency key that identifies one business invocation of a script. |
| Execution limit | A configured maximum on steps, iterations, collection size, outputs, or time that stops a runaway rule. |
| Freeze window | The period before an effective date during which a normal publication is blocked. |
| Function library | A versioned set of deterministic, side-effect-free functions available to a language version. |
| Inheritance | The application of a parent-jurisdiction version where the child jurisdiction has no published override. |
| Input snapshot | The complete set of input names, types, values, currencies, and source references retained with an execution. |
| Jurisdiction code | A code identifying the legal or regulatory geography in which a rule applies. |
| Language version | A governed version of the permitted types, statements, functions, and prohibited features. |
| Mandatory script | A script that a jurisdiction or policy requires and that cannot be overridden by a child jurisdiction without explicit authority. |
| Masked data | Data in which direct identifiers and restricted values have been removed, replaced, or generalized. |
| Override | A published version scoped to a more specific jurisdiction that deliberately replaces the inherited version. |
| Published version | A version authorized for execution from its effective date after validation, testing, review, approval, and segregation-of-duties checks. |
| Regression | The comparison of a candidate version's outputs with a baseline on the same test data. |
| Resolution path | The ordered list of jurisdiction levels examined when selecting an applicable version, with the reason the winner was chosen. |
| Rule result | The typed outputs, warnings, errors, and evidence returned by an execution; it is not an accounting entry. |
| Scope | The combination of registry, script, jurisdiction, legal entity where applicable, and business object to which a version applies. |
| Script | A named, governed business rule with a stable identity, an owner, a domain, a business object, and one or more versions. |
| Script registry | The governed namespace that groups scripts of one domain and holds their identity, ownership, and jurisdiction bindings. |
| Script version | A draft or published revision of a script body and its declared contract, with effective dates and lifecycle status. |
| Segregation of duties | The control that no single actor can author, review, approve, and publish the same version. |
| Side effect | Any change outside the declared outputs, including writes, external calls, messages, user interaction, and hidden state. |
| Simulation | Execution of a candidate version over synthetic or masked data without producing a production business result. |
| Superseded | A previously published version whose effective period ended because a later version took effect. |
| Tier | A marginal band structure in which each slice of an amount is evaluated at its own rate. |
| Warning | A declared, non-blocking business message that accompanies a successful result. |

## Appendix C. Standalone Build Checklist

A team can build and accept this module using only this specification and the local stubs and
fixtures below. No other module specification, source file, or vendor system is required.

### C.1 Owned data to implement

1. `ScriptRegistry`, `Script`, `ScriptScope`, and `ScriptVersion` with identity, status, effective
   dates, content hash, and lifecycle history.
2. `ScriptInput`, `ScriptOutput`, `ScriptVariable`, `ScriptFunction`, `FunctionLibrary`, and
   `LanguageVersion` with types, bounds, rounding, and compatibility.
3. `ScriptJurisdiction` and `JurisdictionAlias` with canonical codes, aliases, inheritance, mandatory
   status, verification, and effective dates.
4. `ScriptTestCase`, `ScriptTestRun`, coverage, regression, and `SimulationRun` evidence.
5. `ScriptApproval`, `ScriptChangeRequest`, and `ScriptImpactAssessment` with independence, decisions,
   reasons, and risk.
6. `ScriptExecution` with input snapshot, hashes, outputs, errors, warnings, limits, replay, and
   retention.
7. `ScriptDependency` with target type, pinned version, pinned hash, and cycle detection.
8. `AuditRecord` with actor, role, action, object, before/after summary, reason, source, and
   restricted-data/export evidence.

### C.2 Stubs and fixtures

1. **JUR stub (Required).** A local jurisdiction list with global, regional, country, subdivision, and
   free-zone examples; `AE-AJ`, `AE-DU`, and five other emirates; `SA`, `QA`, `BH`, `OM`, `KW`; the
   aliases `UAE_AJM`, `UAE_DXB`, and `UAE`; one unknown code; one ambiguous alias; one mandatory
   country pack; and one subdivision override. Marked `DEVELOPMENT_ONLY`.
2. **MCR stub (Optional).** A manual rate table with `AED→USD 0.272300000000`,
   `USD→AED 3.672420124862`, and `SAR→AED 0.979300000000` for `2026-06-30`, plus one missing rate.
3. **Consumer harnesses (Optional).** One deterministic fixture each for DEP, VAT, GED, PSC, UPR,
   and SRC, using synthetic identifiers and the common execution envelope. Each harness submits the
   scenarios in §7.8 and stores the results as acceptance evidence.
4. **Approval fixtures.** Actors for author, domain reviewer, regulatory reviewer, approver, second
   approver, publisher, test analyst, data steward, and auditor, with role assignments that can
   create a deliberate SoD conflict for testing.
5. **Local rate and jurisdiction snapshots.** Dated, deterministic, and marked with their source and
   verification state.

### C.3 Test data

1. Synthetic business fixtures for depreciation (three assets with different methods), tax (standard,
   zero, and unsupported jurisdiction), documents (complete, expiring, missing), and regulatory checks
   (compliant and shortfall).
2. Masked datasets for regression and simulation, with direct identifiers removed and the masking
   policy recorded.
3. Boundary fixtures for zero, negative, minimum, maximum, exact threshold, one unit above and below,
   leap day, month-end, and an empty collection.
4. A restricted-field fixture with and without a Data Steward grant, to exercise CSL-E-025.

### C.4 Acceptance order

1. Registry, script, scope, version, and declaration creation.
2. Validation, type checking, output reachability, and prohibited-operation rejection.
3. Numeric, rounding, depreciation, date, lookup, tier, aggregation, currency, and jurisdiction
   functions with the worked examples in §4.2.
4. Version lifecycle, effective dating, publication, supersession, retirement, and rollback by new
   version.
5. Test cases, test runs, branch and boundary coverage, regression, and simulation.
6. Segregation of duties, dual control, regulatory review, and publication control.
7. Jurisdiction normalisation, inheritance, override, and version resolution.
8. Execution, input snapshot, version and hash recording, limits, idempotency, and replay.
9. Published and consumed events, duplicate handling, and out-of-order behavior.
10. Reports, audit trail, retention, masking, and degraded modes.
11. The interface suite CTS-01 to CTS-25 in §7.8.

### C.5 Definition of done

- [ ] All 42 functional requirements are accepted against this specification and the local stubs.
- [ ] Every calculation and algorithm example in §4 and §5 recomputes correctly.
- [ ] Every owned entity has fields, types, invariants, and a lifecycle or state rule.
- [ ] Every external entity has a local view, owner, freshness, and fallback.
- [ ] Every interface has a direction, dependency, request, response, errors, idempotency, timing,
      stub, and at least three conformance scenarios.
- [ ] Every optional peer has a degraded mode stating what is lost, what still works, how the actor
      is informed, what is retained, and whether production is allowed.
- [ ] No journal, account, account purpose, period, or posting date appears in any script, execution,
      event, or interface.
- [ ] Published events and consumed events have payloads and duplicate/out-of-order behavior.
- [ ] Reports have grain, parameters, columns, totals, drill-down, recipients, and reconciliation
      purpose.
- [ ] Controls include SoD, approval matrix, audit evidence, reconciliation, cutover, and retention.
- [ ] Configuration parameters have scope, default, allowed values, business effect, and effective
      timing.
- [ ] No unresolved draft marker, broken reference, or normative dependency on another
      specification remains.

### C.6 Explicitly outside the standalone kit

1. A production jurisdiction registry, rule pack, or legal source; the JUR stub is a development
   substitute and is not production authority.
2. A production consumer decision, posting, filing, payment, or document status.
3. A parser, compiler, runtime, database, API, or hosting design; these are implementation choices.
4. Payroll calculation, pay-element governance, and payroll posting.
5. Depreciation method ownership, asset register ownership, and fixed-asset posting.
6. Tax rate, threshold, deadline, or document-list content; those are effective-dated configuration
   owned by the corresponding domain.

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

**Global data in this module:** language versions and function libraries are global; scripts, versions, tests, and executions are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| Script | `(tenant_id, domain, object_code, script_code)` |
| ScriptVersion | `(tenant_id, script_id, version_number)` |
| ScriptTestCase | `(tenant_id, script_version_id, case_code)` |
| ScriptExecution | `(tenant_id, script_version_id, execution_id)` |
| ScriptJurisdiction | `(tenant_id, script_id, jurisdiction_code, effective_from)` |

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

