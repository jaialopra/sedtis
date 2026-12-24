---
module_id: JUR
module_name: Regulatory Jurisdiction
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: []
  optional: [FAS, DEP, PYR, PSC, UPR, SRC, VAT, UEI, ZAT, GED]
provides_to: [FAS, DEP, PYR, PSC, UPR, SRC, VAT, UEI, ZAT, GED]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Regulatory Jurisdiction — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial draft of the Regulatory Jurisdiction module specification. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Regulatory Jurisdiction (JUR) module is the organization's single source of truth for
**regulatory geography** and **rule-pack resolution**. It answers three questions, repeatably and
with evidence:

1. **Where** is a legal entity, branch, location, employee, customer, supplier, asset, or transaction
   regulated?
2. **Which** effective-dated rule pack applies to that place for a named regulatory domain on a
   named date?
3. **Why** was that pack selected, which version was effective, which local deviations were applied,
   and which mandatory rules were protected?

JUR maintains a hierarchy of jurisdictions from the global level through regional blocs, countries,
emirates/provinces/governorates, municipalities, free zones and special economic zones, down to
custom local jurisdictions. It maintains ISO 3166-1 country codes, ISO 3166-2 subdivision codes,
and effective-dated aliases such as `UAE_AJM` for `AE-AJ`. It maintains jurisdiction attributes and
the authorities that regulate tax, labour, e-invoicing, social security, data protection, and
documents. It maintains a registry of rule packs by domain and version, with legal sources, legal
review, content hashes, compatibility declarations, and supersession. It maintains assignments of
jurisdictions to business objects and approved local overrides. It resolves the applicable pack and
returns the resolution evidence to the consuming module.

**JUR does not calculate and does not post.** It does not calculate payroll, wages, end-of-service
benefits, income tax, VAT, withholding tax, depreciation, invoice tax, statutory contributions, or
document validity. It does not create, approve, transmit, or store statutory filings. It does not
create journal entries and does not write to any ledger. Consumers receive effective-dated rule
content and resolution evidence; consumers perform their own calculations, determinations, and
postings. §7.6 states this boundary as a contract.

The module is deliberately **content-neutral**, **date-explicit**, and **evidence-bearing**. A rule
pack is not a statement of law by this module; it is a governed container of effective-dated values
whose legal source and review are recorded. Jurisdiction-specific values are configuration, not
universal truths.

### 1.2 Business Outcomes

1. One software instance can serve legal entities, branches, locations, and employees in several
   countries, emirates, municipalities, and free zones without hard-coded geography.
2. Every regulatory calculation in every consumer module is performed against a rule-pack version
   that was effective on the calculation's as-of date, and the version can be reproduced later.
3. A new country, emirate, municipality, free zone, or special economic zone is introduced by
   governed configuration, not by changing consumer logic.
4. A regulator's change is introduced as a new effective-dated version, reviewed against a legal
   source, approved under segregation of duties, rolled out in a controlled way, and, if necessary,
   rolled back without losing evidence.
5. A free-zone or municipality deviation is visible, justified, approved, time-limited, and unable
   to weaken a mandatory country or regional rule silently.
6. Two conflicting assignments, two overlapping pack versions, an expired alias, or a pack without
   legal review are detected before they affect a calculation.
7. A controller, auditor, or tax reviewer can see why a given entity received a given pack on a
   given date, including the alternatives that were considered and rejected.
8. Historical results remain explainable after a hierarchy change, an alias retirement, a pack
   supersession, or an organizational restructuring.
9. The organization can operate the registry manually when no localization provider, master-data
   feed, or consumer module is available, and can adopt those feeds later without rework.

### 1.3 In Scope

1. **Jurisdiction hierarchy.** Global, regional bloc, country, subdivision (emirate, province,
   governorate, state), municipality, free zone / special economic zone / financial free zone, and
   custom local jurisdiction nodes; parent/child structure; effective dates; status; hierarchy path
   and cycle prevention.
2. **Codes and identifiers.** ISO 3166-1 alpha-2 country codes, ISO 3166-2 subdivision codes,
   locally assigned codes for municipalities and zones, effective-dated aliases (for example
   `UAE_AJM`, `AJMAN`, and `AE-AJ`), deprecated codes, successor codes, and mapping to authority
   references.
3. **Jurisdiction attributes.** Legal system, default and additional languages, currency, calendar,
   time zone, week start, fiscal-year-end convention, and the authorities responsible for tax,
   labour, e-invoicing, social security, data protection, documents, customs, and free-zone
   regulation.
4. **Rule domains.** A governed catalog of domains such as `PAYROLL`, `VAT`, `EINVOICING`,
   `EMPLOYEE_DOCUMENTS`, `DEPRECIATION`, `LABOR`, `WITHHOLDING`, `SOCIAL_SECURITY`,
   `DATA_PROTECTION`, `CORPORATE_TAX`, and configurable custom domains, each with an owner,
   consumers, and permitted override levels.
5. **Rule-pack registry.** Packs identified by domain and jurisdiction; versions with
   semantic version numbers, effective windows, status, content hash, source citations, legal
   review, compatibility, supersession, and retirement.
6. **Rule content.** Typed rule entries (decimal, integer, string, boolean, date, enumeration, list,
   rate, money) with units, mandatory level, constraint direction, and source locator. JUR stores,
   validates, seals, and supplies entries; it does not interpret them.
7. **Jurisdiction assignments.** Effective-dated assignments to legal entity, branch, location,
   employee, customer, supplier, asset, and transaction scope, with assignment basis, priority,
   evidence, conflict detection, bulk assignment, and prospective end/reassignment.
8. **Rule resolution.** Deterministic resolution by jurisdiction, domain, as-of date, legal entity,
   location, object, or transaction; explicit-assignment precedence; most-specific-to-parent-to-global
   fallback; historical and future resolution; ambiguity and unresolved detection; resolution
   evidence.
9. **Local overrides.** Effective-dated deviations at a more specific jurisdiction; justification,
   legal source, approval, expiry, impact, mandatory-rule protection, and rebase on a new base
   version.
10. **Lifecycle and rollout.** Draft, In Review, Approved, Active, Suspended, Superseded, and
    Retired states; sandbox validation; canary activation by legal entity or location; scheduled
    effective-date activation; rollback; supersession.
11. **Governance.** Legal source and review evidence, segregation of duties, approval matrix,
    change notices, audit trail, retention, and legal hold.
12. **Reports and inquiries.** Jurisdiction map, assignment register, rule-pack inventory,
    effective-date calendar, override register, conflict and gap reports, legal-review status,
    compatibility matrix, impact analysis, change history, and resolution evidence.
13. **Interfaces and standalone operation.** Rule-pack resolution for consumers, pack publication by
    providers, optional legal-entity/location synchronization, published events, and manual
    import/export for standalone use.
14. **GCC baseline.** The baseline hierarchy covers the six GCC member states, the seven UAE
    emirates, selected UAE municipalities and free zones, and representative subdivisions, as
    configuration defaults that must be verified before production use.

#### 1.3.1 Baseline jurisdiction model

The table below is the specification's configuration baseline, not an exhaustive world list and not
a legal conclusion. Every row remains effective-dated and editable under the rules of this
specification. ISO codes for the UAE emirates are confirmed against the ISO 3166-2:AE code table
[S1]; the seven-emirate composition is confirmed against the UAE Government portal [S2]; the six
GCC member states are confirmed against the GCC Secretariat [S3]. Municipalities, free zones, and
local codes are organization-assigned identifiers that must be verified against the relevant
authority before use.

| Illustrative code | Level | Parent | Country / subdivision code | Aliases (illustrative) |
|---|---|---|---|---|
| `GLOBAL` | `GLOBAL` | — | — | — |
| `GCC` | `REGIONAL_BLOC` | `GLOBAL` | — | `GULF`, `COOPERATION_COUNCIL` |
| `AE` | `COUNTRY` | `GCC` | ISO 3166-1 `AE` | `UAE`, `UNITED_ARAB_EMIRATES` |
| `AE-AJ` | `SUBDIVISION` | `AE` | ISO 3166-2 `AE-AJ` | `UAE_AJM`, `AJMAN`, `عجمان` |
| `AE-AJ-MUN-AJM` | `MUNICIPALITY` | `AE-AJ` | — | `AJMAN_MUNICIPALITY` |
| `AE-AJ-FZ-AFZ` | `FREE_ZONE` | `AE-AJ` | — | `AJMAN_FREE_ZONE`, `AFZ` |
| `AE-DU` | `SUBDIVISION` | `AE` | ISO 3166-2 `AE-DU` | `UAE_DXB`, `DUBAI` |
| `AE-DU-FZ-DIFC` | `FREE_ZONE` | `AE-DU` | — | `DIFC` |
| `AE-AZ` | `SUBDIVISION` | `AE` | ISO 3166-2 `AE-AZ` | `UAE_AUH`, `ABU_DHABI` |
| `AE-AZ-FZ-ADGM` | `FREE_ZONE` | `AE-AZ` | — | `ADGM` |
| `AE-SH` | `SUBDIVISION` | `AE` | ISO 3166-2 `AE-SH` | `UAE_SHJ`, `SHARJAH` |
| `AE-RK` | `SUBDIVISION` | `AE` | ISO 3166-2 `AE-RK` | `UAE_RAK`, `RAS_AL_KHAIMAH` |
| `AE-FU` | `SUBDIVISION` | `AE` | ISO 3166-2 `AE-FU` | `UAE_FUJ`, `FUJAIRAH` |
| `AE-UQ` | `SUBDIVISION` | `AE` | ISO 3166-2 `AE-UQ` | `UAE_UAQ`, `UMM_AL_QUWAIN` |
| `SA` | `COUNTRY` | `GCC` | ISO 3166-1 `SA` | `KSA`, `SAUDI_ARABIA` |
| `QA` | `COUNTRY` | `GCC` | ISO 3166-1 `QA` | `QATAR` |
| `BH` | `COUNTRY` | `GCC` | ISO 3166-1 `BH` | `BAHRAIN` |
| `OM` | `COUNTRY` | `GCC` | ISO 3166-1 `OM` | `OMAN` |
| `KW` | `COUNTRY` | `GCC` | ISO 3166-1 `KW` | `KUWAIT` |

The hierarchy is not a simple four-level tree. A financial free zone such as `AE-DU-FZ-DIFC` is a
`FREE_ZONE` node under the emirate, and it may carry its own labour, data-protection, and document
rules. A municipality such as `AE-AJ-MUN-AJM` is a `MUNICIPALITY` node under the emirate. A custom
local jurisdiction may sit under any active node for organization-specific geography, such as a
port, industrial zone, or campus with a distinct document authority.

#### 1.3.2 Baseline rule domains

| Domain code | Content owner (business role) | Typical consumers | Override levels permitted |
|---|---|---|---|
| `PAYROLL` | Payroll Compliance Officer | PYR, PSC, UPR, SRC | `SUBDIVISION`, `FREE_ZONE`, `CUSTOM_LOCAL` with approval |
| `VAT` | Tax Counsel | VAT, ACR, ACP | `COUNTRY` only; local deviations require a country pack version |
| `EINVOICING` | E-Invoicing Compliance Officer | UEI, ZAT, ACR, ACP | `COUNTRY` only |
| `EMPLOYEE_DOCUMENTS` | HRS Compliance Officer | GED, HRS | `SUBDIVISION`, `FREE_ZONE`, `MUNICIPALITY` |
| `DEPRECIATION` | Fixed-Asset Controller and Tax Counsel | FAS, DEP | `COUNTRY` only |
| `LABOR` | Labour Counsel | HRS, PYR, UPR, SRC | `SUBDIVISION`, `FREE_ZONE`, `CUSTOM_LOCAL` |
| `WITHHOLDING` | Tax Counsel | ACP, ACR | `COUNTRY` only |
| `SOCIAL_SECURITY` | Payroll Compliance Officer | PYR, UPR, SRC | `COUNTRY` only |
| `DATA_PROTECTION` | Privacy Counsel | All modules | `COUNTRY`, `FREE_ZONE` |
| `CORPORATE_TAX` | Tax Counsel | GNL, FAS, DEP | `COUNTRY` only |
| `CUSTOM` | Configuration owner named at domain creation | Any declared consumer | Declared at domain creation |

The permitted override levels are a governance setting, not a technical restriction. A domain that
permits a free-zone override must still protect rules marked mandatory at country, bloc, or global
level.

### 1.4 Out of Scope

1. Payroll calculation, gross-to-net, wage protection calculations, end-of-service benefit
   calculation, pension or social-insurance contribution calculation, and payroll file generation.
2. VAT determination, tax calculation, withholding calculation, corporate-tax calculation, and
   tax-return preparation or filing.
3. Depreciation method execution, useful-life determination, schedule generation, and depreciation
   posting.
4. Employee-document validity, expiry, renewal, and government submission; only the document rules
   and authorities are registered here.
5. General-ledger posting, journal creation, reversal, period close, currency conversion, and
   revaluation.
6. Legal advice, legal interpretation, tax planning, treaty analysis, and dispute defence. Ambiguous
   law becomes an open question for legal or tax review; it is not decided by this module.
7. Transmission to tax, labour, e-invoicing, social-security, or document authorities, and the
   technical protocols of those transmissions.
8. Ownership of legal entities, branches, locations, employees, customers, suppliers, assets,
   transactions, or documents. JUR reads references and minimal external views; it never writes
   master data owned by another capability.
9. User-interface layout, navigation, workflow-engine design, approval-screen design, and
   notification-channel design.
10. Technical architecture, programming languages, databases, APIs, network protocols, queues,
    caches, deployment, performance, availability, and security implementation.
11. Authentication, authorization mechanics, encryption, key management, and audit-log storage
    technology. Only business roles, segregation-of-duties constraints, and audit evidence are
    specified.
12. Statutory registration with an authority, tax-group formation, and licence management.
13. Transfer pricing, permanent-establishment analysis, and cross-border treaty interpretation.
14. Authoring the legal content of a rule pack. JUR governs, validates, seals, resolves, and
    supplies pack content; the domain owner and legal reviewer remain accountable for the content.

### 1.5 Actors and Roles

| Actor | Business responsibilities | Key decisions |
|---|---|---|
| Regulatory Compliance Administrator | Maintains the jurisdiction hierarchy, aliases, attributes, authorities, domains, and assignments; prepares pack versions and overrides. | Correct level and parent; correct alias; domain ownership; assignment priority. |
| Legal Counsel | Reviews rule-pack content against cited legal sources; confirms mandatory level and constraint direction; reviews overrides and free-zone deviations. | Whether a source supports the values; whether a rule is mandatory; whether an override is lawful. |
| Tax Counsel | Reviews VAT, withholding, corporate-tax, and e-invoicing packs and tax-authority references. | Tax-domain source sufficiency; tax effective dates; tax override requests. |
| Payroll Compliance Officer | Owns payroll, social-security, and labour pack content; validates wage-protection and contribution parameters. | Payroll pack values; payroll effective dates; payroll overrides. |
| Global Process Owner | Owns the resolution policy and cross-entity rollout; approves high-impact activations, accepted risks, and rollbacks. | Canary scope; accepted conflict risk; rollback; cross-entity impact. |
| Legal Entity Controller | Requests and confirms jurisdiction assignments for the legal entity, branches, and locations; confirms business impact. | Assignment basis; effective date of an assignment; local operational impact. |
| Localization Vendor / Pack Provider | Publishes pack manifests and versions with sources and compatibility declarations. | Pack content, version numbering, compatibility range. |
| Implementation Consultant | Configures the baseline hierarchy, imports packs, and prepares test resolutions. | Baseline mapping; import corrections; test evidence. |
| Master Data Steward | Supplies legal-entity and location reference data and resolves scope-reference mismatches. | Scope identity and status; registration country and subdivision. |
| Internal Auditor | Examines approvals, sources, reviews, assignments, resolution evidence, and change history. | Whether evidence is sufficient; raises findings. |
| External Auditor | Reads jurisdiction, pack, override, and resolution evidence within an engagement. | Whether reported treatment is supported. |
| Consumer Module | Requests resolution, applies the returned pack in its own calculation, and retains the resolution reference. | Which domain and as-of date to request; how to treat warnings and conflicts. |
| Tax, Labour, or Other Authority (external) | Issues the laws, decisions, guidance, and circulars cited as sources. | The legal content and its effective date. |

Actors are business roles. One person may hold more than one role only where §9.1 permits it.

### 1.6 Definitions Used in This Specification

| Term | Meaning in this specification |
|---|---|
| Jurisdiction | A governed regulatory geography node with a level, a canonical code, a parent, and an effective window. |
| Regulatory geography | The place whose rules apply: a bloc, country, subdivision, municipality, free zone, or custom local area. |
| Hierarchy level | One of `GLOBAL`, `REGIONAL_BLOC`, `COUNTRY`, `SUBDIVISION`, `MUNICIPALITY`, `FREE_ZONE`, `CUSTOM_LOCAL`. |
| Canonical code | The permanent code that identifies a jurisdiction in this module, for example `AE` or `AE-AJ`. |
| Alias | An alternative code or name that resolves to a jurisdiction for an effective window, for example `UAE_AJM`. |
| Effective window | The inclusive period from `effective_from` through `effective_to`; an open end is represented by `9999-12-31`. |
| As-of date | The business date used to select the jurisdiction, assignment, pack version, override, and attribute values that apply. |
| Rule domain | A governed category of regulatory content, for example `PAYROLL` or `VAT`. |
| Rule pack | The stable container for one domain in one jurisdiction, for example `AE-VAT-STANDARD`. |
| Rule-pack version | One effective-dated, sealed release of a rule pack. |
| Rule entry | One typed value in a pack version, identified by `rule_key`, with a unit, mandatory level, constraint direction, and source. |
| Mandatory rule | A rule entry that a more specific jurisdiction may not weaken or replace. |
| Constraint direction | How a mandatory value may be varied by a more specific level: `EXACT`, `MINIMUM`, or `MAXIMUM`. |
| Rule-pack source | The legal instrument, guidance, standard, or circular cited for a pack version or rule entry. |
| Legal review | An independent, dated, role-based review of pack content against its sources. |
| Compatibility | A declaration that a pack version can be consumed by stated consumer versions and companion packs. |
| Override | An approved, effective-dated deviation from a base pack version at a more specific jurisdiction. |
| Assignment | An effective-dated link between a scope object and a jurisdiction, with a basis and priority. |
| Scope object | A legal entity, branch, location, employee, customer, supplier, asset, or transaction to which a jurisdiction is assigned. |
| Explicit assignment | A recorded assignment for the scope object or an ancestor in the defined scope chain. |
| Derived jurisdiction | A jurisdiction inferred from a scope object's registration or location data when no assignment exists. |
| Resolution | The deterministic selection of a jurisdiction, pack version, and applicable overrides for a domain and as-of date. |
| Resolution evidence | The immutable record of the request, candidates, chosen path, overrides, protected rules, and hashes. |
| Specificity | The position of a jurisdiction in the hierarchy, expressed by level rank and depth; a more specific node prevails over its parent. |
| Precedence | The ordering rule that decides between competing assignments or overrides. |
| Activation | The governed act of making a pack version effective for a target scope and date. |
| Canary | A limited activation for a defined subset of legal entities or locations before full rollout. |
| Suspension | A temporary state in which a pack version or jurisdiction does not resolve. |
| Supersession | The replacement of a version by a later version at a defined effective date. |
| Retirement | The terminal state in which a jurisdiction or pack version is no longer available for new use. |
| Content hash | The SHA-256 seal over a canonical serialization of a pack version, used to detect change. |
| Conflict | A detected ambiguity, overlap, gap, or mandatory-rule breach that blocks or warns on resolution. |
| Legal hold | A restriction that prevents deletion or retirement of evidence while an investigation or legal matter is open. |
| Pack provider | An external or internal role that publishes rule-pack content for JUR to govern. |
| Consumer module | A business capability that requests resolution and applies the returned pack in its own logic. |

---

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


JUR owns the entities below. The JSON notation is a specification notation, not a database schema or
an interface payload. Implementations may store the content differently if the business fields,
invariants, effective dating, and history are preserved.

All entities use the shared date and money conventions *(shared definition, locally restated)*:
calendar dates are ISO 8601 `YYYY-MM-DD`; an effective window is inclusive at both ends; an open end
is represented by the sentinel `9999-12-31` and serialized as `null` where the field is optional;
monetary and rate values are exact decimal strings and are never converted, rounded, or aggregated
by JUR.

#### 2.1.1 `Jurisdiction`

```json
{
  "name": "Jurisdiction",
  "kind": "aggregate_root",
  "description": "A regulatory geography node with a level, canonical code, parent, and effective window.",
  "identity": ["jurisdiction_id"],
  "fields": [
    {"name": "jurisdiction_id", "type": "uuid", "required": true, "immutable": true,
     "description": "Internal immutable identifier."},
    {"name": "code", "type": "string(32)", "required": true, "immutable": true,
     "description": "Canonical uppercase code. COUNTRY uses ISO 3166-1 alpha-2; SUBDIVISION uses ISO 3166-2; other levels use a local code from the configured pattern."},
    {"name": "name", "type": "string(160)", "required": true,
     "description": "Business name in the organization's working language."},
    {"name": "level", "type": "enum(GLOBAL|REGIONAL_BLOC|COUNTRY|SUBDIVISION|MUNICIPALITY|FREE_ZONE|CUSTOM_LOCAL)", "required": true, "immutable": true},
    {"name": "parent_jurisdiction_id", "type": "ref(Jurisdiction)", "required": false,
     "description": "Parent node; absent only for GLOBAL."},
    {"name": "iso_country_code", "type": "string(2)", "required": false,
     "description": "ISO 3166-1 alpha-2 code. Required for COUNTRY and for every descendant of a country."},
    {"name": "iso_subdivision_code", "type": "string(6)", "required": false,
     "description": "ISO 3166-2 code. Required for SUBDIVISION where the country has a published subdivision code."},
    {"name": "legal_basis", "type": "string(400)", "required": false,
     "description": "Business statement of the instrument or decision that creates or recognizes the node, for example a municipal decree or free-zone establishment law."},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Retired)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false,
     "description": "Inclusive end date; null means open-ended."},
    {"name": "successor_jurisdiction_id", "type": "ref(Jurisdiction)", "required": false,
     "description": "Node that replaces this one after retirement, for example after a code change or merger."},
    {"name": "retirement_reason", "type": "string(400)", "required": false}
  ],
  "invariants": [
    "code is unique across all Jurisdiction records whose effective windows overlap.",
    "level rank is strictly greater than parent level rank, except that FREE_ZONE may have a COUNTRY, SUBDIVISION, or MUNICIPALITY parent.",
    "the parent chain contains no cycle and terminates at exactly one GLOBAL node.",
    "effective_from <= effective_to, and the child window is fully inside the parent window.",
    "COUNTRY requires iso_country_code and has no parent other than GLOBAL or REGIONAL_BLOC.",
    "SUBDIVISION requires iso_country_code and iso_subdivision_code, and its parent is a COUNTRY with the same iso_country_code.",
    "a node in status Active has an Active parent for the whole of its effective window, except the GLOBAL root.",
    "a Retired node has a successor_jurisdiction_id or a retirement_reason."
  ],
  "lifecycle": "JUR-SM-001"
}
```

#### 2.1.2 `JurisdictionAlias`

```json
{
  "name": "JurisdictionAlias",
  "kind": "entity",
  "description": "An effective-dated alternative code or name that resolves to one jurisdiction.",
  "identity": ["alias_id"],
  "fields": [
    {"name": "alias_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(Jurisdiction)", "required": true, "immutable": true},
    {"name": "alias_code", "type": "string(64)", "required": true, "immutable": true,
     "description": "The alias as published or used, for example UAE_AJM, AJMAN, or عجمان."},
    {"name": "normalized_code", "type": "string(64)", "required": true, "immutable": true,
     "description": "Result of JUR-ALG-002 normalization; the comparison key."},
    {"name": "alias_type", "type": "enum(LEGACY|AUTHORITY|LOCAL_LANGUAGE|EXTERNAL|SHORT)", "required": true},
    {"name": "language", "type": "string(8)", "required": false,
     "description": "ISO 639-1 language code when the alias is a local-language name."},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Retired)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_id", "type": "ref(RulePackSource)", "required": false,
     "description": "Evidence for a code change or authority-assigned alias."},
    {"name": "successor_alias_id", "type": "ref(JurisdictionAlias)", "required": false,
     "description": "Alias that replaces this one after expiry, when the code itself changes."}
  ],
  "invariants": [
    "normalized_code is unique across aliases and canonical jurisdiction codes whose effective windows overlap.",
    "the alias jurisdiction is Active or Draft for the whole alias window; a Retired jurisdiction cannot gain a new alias.",
    "effective_from <= effective_to.",
    "an alias whose status is Active is resolvable only inside its effective window."
  ],
  "lifecycle": "JUR-SM-001"
}
```

#### 2.1.3 `JurisdictionAttribute`

```json
{
  "name": "JurisdictionAttribute",
  "kind": "entity",
  "description": "An effective-dated jurisdiction characteristic used by consumers and by resolution policy.",
  "identity": ["attribute_id"],
  "fields": [
    {"name": "attribute_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(Jurisdiction)", "required": true},
    {"name": "attribute_type", "type": "enum(PRIMARY_LANGUAGE|ADDITIONAL_LANGUAGE|CURRENCY|CALENDAR|TIME_ZONE|LEGAL_SYSTEM|WEEK_START|FISCAL_YEAR_END)", "required": true},
    {"name": "value", "type": "string(80)", "required": true,
     "description": "Typed by attribute_type: ISO 639-1 language, ISO 4217 currency, GREGORIAN|HIJRI|DUAL calendar, IANA time-zone identifier, CIVIL_LAW|COMMON_LAW|MIXED legal system, ISO weekday number, or MM-DD fiscal year end."},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Retired)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_id", "type": "ref(RulePackSource)", "required": false}
  ],
  "invariants": [
    "for one jurisdiction, attribute_type, and as-of date there is at most one Active value.",
    "CURRENCY is a valid ISO 4217 code; PRIMARY_LANGUAGE and ADDITIONAL_LANGUAGE are valid ISO 639-1 codes.",
    "TIME_ZONE is a valid IANA time-zone identifier and is the authority-local basis for effective-date boundaries.",
    "an attribute window is inside the jurisdiction window."
  ],
  "lifecycle": "JUR-SM-001"
}
```

#### 2.1.4 `Authority`

```json
{
  "name": "Authority",
  "kind": "entity",
  "description": "A regulatory body whose instruments, decisions, or guidance govern a jurisdiction.",
  "identity": ["authority_id"],
  "fields": [
    {"name": "authority_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(Jurisdiction)", "required": true},
    {"name": "authority_type", "type": "enum(TAX|LABOR|EINVOICING|SOCIAL_SECURITY|DATA_PROTECTION|DOCUMENTS|CUSTOMS|FREE_ZONE_REGULATOR|OTHER)", "required": true},
    {"name": "name", "type": "string(200)", "required": true},
    {"name": "local_name", "type": "string(200)", "required": false},
    {"name": "official_reference", "type": "string(300)", "required": false,
     "description": "Business reference to the authority's official channel or publication, not an integration endpoint."},
    {"name": "contact_role", "type": "string(120)", "required": false,
     "description": "Business role accountable for contact with the authority."},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Retired)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "for one jurisdiction and authority_type there is at most one Active authority in an effective window.",
    "the authority window is inside the jurisdiction window.",
    "a regulation that changes an authority is recorded as a new authority window, never as an overwrite."
  ],
  "lifecycle": "JUR-SM-001"
}
```

#### 2.1.5 `RuleDomain`

```json
{
  "name": "RuleDomain",
  "kind": "entity",
  "description": "A governed category of regulatory content with an owner, consumers, and override policy.",
  "identity": ["domain_code"],
  "fields": [
    {"name": "domain_code", "type": "string(40)", "required": true, "immutable": true,
     "description": "Uppercase code, for example PAYROLL, VAT, EINVOICING, EMPLOYEE_DOCUMENTS, DEPRECIATION, LABOR, WITHHOLDING, SOCIAL_SECURITY, DATA_PROTECTION, CORPORATE_TAX, CUSTOM."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "description", "type": "string(400)", "required": true},
    {"name": "content_owner_role", "type": "string(120)", "required": true},
    {"name": "consumer_modules", "type": "array(string(12))", "required": true, "min_items": 1,
     "description": "Business modules expected to consume the domain. Informative for routing, not a dependency created by JUR."},
    {"name": "permitted_override_levels", "type": "array(enum(REGIONAL_BLOC|COUNTRY|SUBDIVISION|MUNICIPALITY|FREE_ZONE|CUSTOM_LOCAL))", "required": true},
    {"name": "mandatory_rule_supported", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Retired)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "domain_code is uppercase and matches ^[A-Z][A-Z0-9_]{1,39}$.",
    "a domain in status Active has at least one content owner role and one consumer module.",
    "a domain with mandatory_rule_supported false cannot contain mandatory rule entries.",
    "a domain cannot be retired while any pack in that domain is Active or Approved."
  ],
  "lifecycle": "JUR-SM-001"
}
```

#### 2.1.6 `RulePack`

```json
{
  "name": "RulePack",
  "kind": "aggregate_root",
  "description": "The stable container for one regulatory domain in one jurisdiction.",
  "identity": ["pack_id"],
  "fields": [
    {"name": "pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_key", "type": "string(80)", "required": true, "immutable": true,
     "description": "Globally unique business key, for example AE-VAT-STANDARD or AE-AJ-PAYROLL-FZ-AFZ."},
    {"name": "domain_code", "type": "ref(RuleDomain)", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(Jurisdiction)", "required": true, "immutable": true},
    {"name": "is_default", "type": "bool", "required": true,
     "description": "True when this pack is the default for its domain and jurisdiction."},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "owner_role", "type": "string(120)", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Retired)", "required": true},
    {"name": "current_version_id", "type": "ref(RulePackVersion)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "pack_key is unique and matches ^[A-Z0-9][A-Z0-9-]{2,79}$.",
    "the combination domain_code + jurisdiction_id is unique.",
    "at most one Active pack with is_default = true exists for a domain and jurisdiction.",
    "pack_key begins with the jurisdiction code or a registered alias of it.",
    "a pack cannot be Active without at least one Active or Approved version."
  ],
  "lifecycle": "JUR-SM-002"
}
```

#### 2.1.7 `RulePackVersion`

```json
{
  "name": "RulePackVersion",
  "kind": "aggregate_root",
  "description": "One effective-dated, sealed release of a rule pack.",
  "identity": ["version_id"],
  "fields": [
    {"name": "version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_id", "type": "ref(RulePack)", "required": true, "immutable": true},
    {"name": "version_number", "type": "string(24)", "required": true, "immutable": true,
     "description": "Semantic version MAJOR.MINOR.PATCH, for example 4.0.0."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|InReview|Approved|Active|Suspended|Superseded|Retired)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true,
     "description": "Lowercase SHA-256 of the canonical serialization defined in JUR-CALC-006."},
    {"name": "hash_algorithm", "type": "string(16)", "required": true,
     "description": "SHA-256 in this specification version."},
    {"name": "canonicalization_version", "type": "int", "required": true},
    {"name": "source_ids", "type": "array(ref(RulePackSource))", "required": true, "min_items": 1},
    {"name": "legal_review_id", "type": "ref(LegalReview)", "required": false},
    {"name": "compatibility_id", "type": "ref(RulePackCompatibility)", "required": false},
    {"name": "supersedes_version_id", "type": "ref(RulePackVersion)", "required": false},
    {"name": "superseded_by_version_id", "type": "ref(RulePackVersion)", "required": false},
    {"name": "entry_count", "type": "int", "required": true},
    {"name": "mandatory_rule_count", "type": "int", "required": true},
    {"name": "approved_by", "type": "string(120)", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "activated_at", "type": "datetime", "required": false},
    {"name": "retired_at", "type": "datetime", "required": false},
    {"name": "retirement_reason", "type": "string(400)", "required": false}
  ],
  "invariants": [
    "version_number matches ^[0-9]+\\.[0-9]+\\.[0-9]+$ and is unique within the pack.",
    "effective_from <= effective_to, and the version window is inside the pack jurisdiction window.",
    "for a given pack, date, and resolution target, at most one version is resolvable; a canary activation may make an additional version resolvable for its targets only.",
    "entry_count equals the number of RuleEntry records for the version; mandatory_rule_count equals the number with mandatory_level <> NONE.",
    "a version in status Approved, Active, Superseded, or Retired has immutable entries and content hash; corrections create a new version. Its effective_to may be shortened only by a governed supersession event recorded with actor, reason, and approval.",
    "content_hash is 64 lowercase hexadecimal characters and equals the recomputation in JUR-CALC-006.",
    "a version cannot be Activated without an Approved legal review whose valid_until covers effective_from.",
    "a version whose status is Superseded has superseded_by_version_id and a finite effective_to."
  ],
  "lifecycle": "JUR-SM-002"
}
```

#### 2.1.8 `RuleEntry`

```json
{
  "name": "RuleEntry",
  "kind": "entity",
  "description": "One typed regulatory value in a sealed pack version.",
  "identity": ["entry_id"],
  "fields": [
    {"name": "entry_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(RulePackVersion)", "required": true, "immutable": true},
    {"name": "rule_key", "type": "string(80)", "required": true, "immutable": true,
     "description": "Uppercase key unique within the version, for example VAT_STANDARD_RATE."},
    {"name": "value_type", "type": "enum(DECIMAL|INTEGER|STRING|BOOLEAN|DATE|ENUM|LIST|RATE|MONEY)", "required": true},
    {"name": "value", "type": "string(400)", "required": true,
     "description": "Canonical string form of the value. MONEY and RATE carry no currency conversion and no rounding by JUR."},
    {"name": "unit", "type": "string(24)", "required": false,
     "description": "Business unit, for example DAY, MONTH, AED, or PERCENT."},
    {"name": "mandatory_level", "type": "enum(NONE|LOCAL|COUNTRY|BLOC|GLOBAL)", "required": true},
    {"name": "constraint_direction", "type": "enum(NONE|EXACT|MINIMUM|MAXIMUM)", "required": true},
    {"name": "source_id", "type": "ref(RulePackSource)", "required": true},
    {"name": "citation_locator", "type": "string(120)", "required": false,
     "description": "Article, section, paragraph, or table reference inside the source."},
    {"name": "notes", "type": "string(400)", "required": false}
  ],
  "invariants": [
    "rule_key is unique within the version and matches ^[A-Z][A-Z0-9_]{1,79}$.",
    "value conforms to value_type; DECIMAL, RATE, and MONEY values are exact decimal strings with a dot and no exponent.",
    "mandatory_level <> NONE requires constraint_direction <> NONE and a source whose authority matches the mandatory level.",
    "a mandatory COUNTRY entry has a source whose authority jurisdiction is the country or its parent bloc.",
    "JUR never converts a MONEY or RATE value and never changes its scale."
  ]
}
```

#### 2.1.9 `RulePackSource`

```json
{
  "name": "RulePackSource",
  "kind": "entity",
  "description": "A legal instrument, guidance, standard, or circular cited as the basis for pack content.",
  "identity": ["source_id"],
  "fields": [
    {"name": "source_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "title", "type": "string(300)", "required": true},
    {"name": "authority_id", "type": "ref(Authority)", "required": true},
    {"name": "instrument_type", "type": "enum(LAW|REGULATION|MINISTERIAL_DECISION|CABINET_RESOLUTION|GUIDANCE|CIRCULAR|STANDARD|TREATY|OTHER)", "required": true},
    {"name": "reference_number", "type": "string(80)", "required": false},
    {"name": "publication_date", "type": "date", "required": true},
    {"name": "legal_effective_date", "type": "date", "required": false},
    {"name": "language", "type": "string(8)", "required": true},
    {"name": "locator", "type": "string(200)", "required": false,
     "description": "Where in the instrument the cited content appears."},
    {"name": "evidence_ref", "type": "ref(EvidenceDocumentView)", "required": false},
    {"name": "status", "type": "enum(Current|Superseded|Withdrawn)", "required": true},
    {"name": "retrieved_at", "type": "date", "required": true}
  ],
  "invariants": [
    "publication_date <= retrieved_at.",
    "a source used for a mandatory rule has a legal_effective_date on or before the pack version effective_from.",
    "a source in status Withdrawn cannot support a new pack version.",
    "the source authority belongs to the pack jurisdiction or one of its ancestors."
  ]
}
```

#### 2.1.10 `LegalReview`

```json
{
  "name": "LegalReview",
  "kind": "entity",
  "description": "An independent, dated review of a pack version against its cited sources.",
  "identity": ["review_id"],
  "fields": [
    {"name": "review_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(RulePackVersion)", "required": true, "immutable": true},
    {"name": "reviewer_id", "type": "string(80)", "required": true, "immutable": true,
     "description": "Business actor identifier of the reviewer."},
    {"name": "reviewer_role", "type": "enum(LEGAL_COUNSEL|TAX_COUNSEL|PAYROLL_COMPLIANCE_OFFICER|PRIVACY_COUNSEL)", "required": true},
    {"name": "review_date", "type": "date", "required": true},
    {"name": "outcome", "type": "enum(Approved|ApprovedWithConditions|Rejected)", "required": true},
    {"name": "scope", "type": "string(400)", "required": true,
     "description": "What was reviewed: all entries, mandatory entries only, or a named subset."},
    {"name": "mandatory_entries_covered", "type": "bool", "required": true,
     "description": "True when every mandatory entry was reviewed."},
    {"name": "conditions", "type": "array(string(300))", "required": false},
    {"name": "valid_until", "type": "date", "required": true},
    {"name": "independence_confirmed", "type": "bool", "required": true},
    {"name": "evidence_ref", "type": "ref(EvidenceDocumentView)", "required": false},
    {"name": "status", "type": "enum(Current|Superseded|Withdrawn)", "required": true}
  ],
  "invariants": [
    "review_date <= valid_until.",
    "reviewer_id is not the author, approver, or activator of the same version.",
    "independence_confirmed is true for any review used to approve a version.",
    "an ApprovedWithConditions review lists at least one condition.",
    "a review used to approve or activate a version has mandatory_entries_covered = true.",
    "a version in status Active has a Current review with outcome Approved or ApprovedWithConditions and valid_until on or after the current date."
  ]
}
```

#### 2.1.11 `RulePackCompatibility`

```json
{
  "name": "RulePackCompatibility",
  "kind": "entity",
  "description": "A declaration of which consumer versions and companion packs can safely consume a pack version.",
  "identity": ["compatibility_id"],
  "fields": [
    {"name": "compatibility_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(RulePackVersion)", "required": true, "immutable": true},
    {"name": "consumer_module", "type": "string(12)", "required": true},
    {"name": "min_consumer_version", "type": "string(24)", "required": true},
    {"name": "max_consumer_version", "type": "string(24)", "required": true},
    {"name": "required_pack_keys", "type": "array(string(80))", "required": false,
     "description": "Companion packs that must be resolvable for the consumer to calculate, for example a payroll pack requiring a labour pack."},
    {"name": "compatibility_status", "type": "enum(Compatible|Conditional|Incompatible)", "required": true},
    {"name": "conditions", "type": "array(string(300))", "required": false},
    {"name": "assessed_by", "type": "string(120)", "required": true},
    {"name": "assessed_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "min_consumer_version <= max_consumer_version under semantic-version comparison.",
    "a version with any Incompatible declaration cannot be Activated.",
    "a Conditional declaration names at least one condition.",
    "at least one compatibility record exists for each consumer module listed in the domain."
  ]
}
```

#### 2.1.12 `RulePackOverride`

```json
{
  "name": "RulePackOverride",
  "kind": "aggregate_root",
  "description": "An approved, effective-dated deviation from a base pack version at a more specific jurisdiction.",
  "identity": ["override_id"],
  "fields": [
    {"name": "override_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "base_version_id", "type": "ref(RulePackVersion)", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(Jurisdiction)", "required": true, "immutable": true},
    {"name": "entries", "type": "array(object)", "required": true, "min_items": 1,
     "description": "Override entries with rule_key, value_type, value, unit, mandatory_level, constraint_direction, source_id, and citation_locator. An entry that sets an existing rule_key replaces the base value; a new rule_key adds local content."},
    {"name": "justification", "type": "string(600)", "required": true},
    {"name": "source_id", "type": "ref(RulePackSource)", "required": true},
    {"name": "approval_ref", "type": "string(80)", "required": false,
     "description": "Business reference to the approval evidence."},
    {"name": "mandatory_exception_ref", "type": "string(80)", "required": false,
     "description": "Reference to a country-level decision that changed the base pack; a child override never carries this on its own."},
    {"name": "impact_summary", "type": "string(600)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": true,
     "description": "Expiry is mandatory; an override is never open-ended."},
    {"name": "status", "type": "enum(Draft|InReview|Approved|Active|Expired|Rejected|Retired)", "required": true},
    {"name": "rebase_required", "type": "bool", "required": true,
     "description": "True when the base version has been superseded and the override must be re-approved against the successor."},
    {"name": "created_by", "type": "string(120)", "required": true},
    {"name": "approved_by", "type": "string(120)", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "the override jurisdiction is the base pack jurisdiction or a descendant of it.",
    "effective_from <= effective_to, and the override window is inside the base version window.",
    "every mandatory base entry retains its protection; an override cannot remove a mandatory entry or set a weaker value than its constraint direction allows.",
    "an override in status Approved or Active has a source, an approval_ref, and a justification.",
    "for one base version, jurisdiction, and rule_key there is at most one Active override at a date.",
    "when the base version becomes Superseded, rebase_required becomes true and the override is not applied to the successor until re-approved."
  ],
  "lifecycle": "JUR-SM-003"
}
```

#### 2.1.13 `JurisdictionAssignment`

```json
{
  "name": "JurisdictionAssignment",
  "kind": "aggregate_root",
  "description": "An effective-dated link between a scope object and the jurisdiction that governs it.",
  "identity": ["assignment_id"],
  "fields": [
    {"name": "assignment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "scope_type", "type": "enum(LEGAL_ENTITY|BRANCH|LOCATION|EMPLOYEE|CUSTOMER|SUPPLIER|ASSET|TRANSACTION)", "required": true, "immutable": true},
    {"name": "scope_ref", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(Jurisdiction)", "required": true},
    {"name": "assignment_basis", "type": "enum(REGISTRATION|OPERATION|RESIDENCE|CONTRACT|ASSET_LOCATION|TRANSACTION_LOCATION|MANUAL)", "required": true},
    {"name": "priority", "type": "int", "required": true,
     "description": "1 to 99; lower numbers take precedence within the same scope rank."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Ended)", "required": true},
    {"name": "evidence_ref", "type": "ref(EvidenceDocumentView)", "required": false},
    {"name": "approved_by", "type": "string(120)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "ended_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "priority is between 1 and 99.",
    "effective_from <= effective_to, and the jurisdiction is Active for the whole assignment window.",
    "no two Active assignments for the same scope_type and scope_ref have the same priority and overlapping windows.",
    "an assignment in status Active has an approval or an evidence reference.",
    "a TRANSACTION assignment is permitted only when the configured policy allows it."
  ],
  "lifecycle": "JUR-SM-004"
}
```

#### 2.1.14 `RulePackActivation`

```json
{
  "name": "RulePackActivation",
  "kind": "entity",
  "description": "A governed activation of a pack version for a target scope, environment, and effective period.",
  "identity": ["activation_id"],
  "fields": [
    {"name": "activation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(RulePackVersion)", "required": true, "immutable": true},
    {"name": "environment", "type": "enum(SANDBOX|TEST|PRODUCTION)", "required": true},
    {"name": "activation_mode", "type": "enum(IMMEDIATE|SCHEDULED|CANARY)", "required": true},
    {"name": "target_type", "type": "enum(JURISDICTION|LEGAL_ENTITY|LOCATION)", "required": true},
    {"name": "target_refs", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Planned|Active|Suspended|Completed|RolledBack|Cancelled)", "required": true},
    {"name": "approved_by", "type": "string(120)", "required": true},
    {"name": "rollback_to_version_id", "type": "ref(RulePackVersion)", "required": false},
    {"name": "activated_at", "type": "datetime", "required": false},
    {"name": "deactivated_at", "type": "datetime", "required": false},
    {"name": "reason", "type": "string(400)", "required": false}
  ],
  "invariants": [
    "the activated version is Approved before activation and Active after activation.",
    "production activations do not overlap for the same pack, target, and date.",
    "a CANARY activation targets at most the configured maximum number of legal entities, has an effective_to, and does not supersede the prior version.",
    "a COMPLETE decision for a canary supersedes the prior version for all targets from the completion date.",
    "a global activation with target_type JURISDICTION supersedes the prior version for all scopes in that jurisdiction from its effective date.",
    "a rollback names a prior Active version and creates a new activation record; it never deletes the canary record.",
    "the approver is not the activator or the pack author."
  ],
  "lifecycle": "JUR-SM-005"
}
```

#### 2.1.15 `JurisdictionConflict`

```json
{
  "name": "JurisdictionConflict",
  "kind": "entity",
  "description": "A detected ambiguity, overlap, gap, or mandatory-rule breach affecting resolution.",
  "identity": ["conflict_id"],
  "fields": [
    {"name": "conflict_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "conflict_type", "type": "enum(ASSIGNMENT_OVERLAP|OVERRIDE_OVERLAP|ALIAS_COLLISION|PACK_WINDOW_GAP|PACK_WINDOW_OVERLAP|MANDATORY_OVERRIDE|COMPATIBILITY|HIERARCHY_CYCLE|EFFECTIVE_DATE_GAP|SCOPE_MISSING)", "required": true},
    {"name": "severity", "type": "enum(Blocking|Warning)", "required": true},
    {"name": "detected_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(Jurisdiction)", "required": false},
    {"name": "domain_code", "type": "ref(RuleDomain)", "required": false},
    {"name": "object_refs", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "as_of_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Open|Resolved|AcceptedRisk|Closed)", "required": true},
    {"name": "resolved_by", "type": "string(120)", "required": false},
    {"name": "resolution_note", "type": "string(600)", "required": false},
    {"name": "resolution_effective_date", "type": "date", "required": false}
  ],
  "invariants": [
    "a Blocking conflict prevents a resolution from returning status Resolved until it is Resolved or Closed.",
    "accepted risk requires a resolution_note and an approval by the configured role.",
    "the object_refs identify the actual competing records; a conflict without references is invalid.",
    "a PACK_WINDOW_GAP is always Blocking for a production scope."
  ],
  "lifecycle": "JUR-SM-006"
}
```

#### 2.1.16 `ResolutionRecord`

```json
{
  "name": "ResolutionRecord",
  "kind": "entity",
  "description": "Immutable evidence of one resolution request and its outcome.",
  "identity": ["resolution_id"],
  "fields": [
    {"name": "resolution_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_id", "type": "string(64)", "required": true, "immutable": true},
    {"name": "consumer_module", "type": "string(12)", "required": true, "immutable": true},
    {"name": "consumer_version", "type": "string(24)", "required": true, "immutable": true},
    {"name": "scope_type", "type": "enum(LEGAL_ENTITY|BRANCH|LOCATION|EMPLOYEE|CUSTOMER|SUPPLIER|ASSET|TRANSACTION|JURISDICTION)", "required": true},
    {"name": "scope_ref", "type": "uuid", "required": false},
    {"name": "domain_code", "type": "ref(RuleDomain)", "required": true, "immutable": true},
    {"name": "as_of_date", "type": "date", "required": true, "immutable": true},
    {"name": "resolved_jurisdiction_id", "type": "ref(Jurisdiction)", "required": false},
    {"name": "resolved_version_id", "type": "ref(RulePackVersion)", "required": false},
    {"name": "activation_id", "type": "ref(RulePackActivation)", "required": false,
     "description": "Activation that made the version effective for this target, including a canary activation."},
    {"name": "resolution_path", "type": "array(string(200))", "required": true,
     "description": "Ordered explanation, for example ASSIGNMENT:LE-100:AE-AJ, JURISDICTION:AE-AJ:NO_PACK, JURISDICTION:AE:PACK:AE-VAT-STANDARD@4.0.0."},
    {"name": "candidates", "type": "array(object)", "required": true,
     "description": "Each candidate with object type, object id, jurisdiction code, effective window, and exclusion reason."},
    {"name": "overrides_applied", "type": "array(uuid)", "required": true},
    {"name": "mandatory_protected", "type": "array(string(80))", "required": true},
    {"name": "conflict_id", "type": "ref(JurisdictionConflict)", "required": false},
    {"name": "content_hash", "type": "string(64)", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(Resolved|ResolvedWithWarnings|Unresolved|Conflicted)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "supersedes_resolution_id", "type": "ref(ResolutionRecord)", "required": false}
  ],
  "invariants": [
    "status Resolved or ResolvedWithWarnings requires resolved_jurisdiction_id, resolved_version_id, and content_hash.",
    "status Conflicted requires conflict_id.",
    "status Unresolved has no resolved_version_id.",
    "evidence_hash equals the recomputation over the evidence fields in JUR-CALC-007.",
    "the record is immutable; a re-resolution creates a new record and references the prior one."
  ]
}
```

#### 2.1.17 `RegulatoryChangeNotice`

```json
{
  "name": "RegulatoryChangeNotice",
  "kind": "entity",
  "description": "A business notice that a jurisdiction, pack, override, alias, or effective date is changing.",
  "identity": ["notice_id"],
  "fields": [
    {"name": "notice_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(Jurisdiction)", "required": true},
    {"name": "domain_code", "type": "ref(RuleDomain)", "required": false},
    {"name": "change_type", "type": "enum(NEW_PACK|VERSION_CHANGE|EFFECTIVE_DATE_CHANGE|ALIAS_CHANGE|ATTRIBUTE_CHANGE|RETIREMENT|OVERRIDE|SUSPENSION|ROLLBACK)", "required": true},
    {"name": "announced_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "summary", "type": "string(600)", "required": true},
    {"name": "affected_scopes", "type": "array(object)", "required": true,
     "description": "Scope type and scope reference for each affected legal entity, location, or assignment."},
    {"name": "source_id", "type": "ref(RulePackSource)", "required": false},
    {"name": "acknowledgement_required", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|Published|Acknowledged|Closed)", "required": true},
    {"name": "published_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "announced_at is on or before effective_from.",
    "a notice in status Published lists at least one affected scope.",
    "acknowledgement is recorded within the configured number of days when acknowledgement_required is true.",
    "a notice is never edited after publication; corrections create a new notice."
  ]
}
```

#### 2.1.18 `RetentionHold`

```json
{
  "name": "RetentionHold",
  "kind": "entity",
  "description": "A legal or audit hold that prevents deletion or retirement of registry evidence.",
  "identity": ["hold_id"],
  "fields": [
    {"name": "hold_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "object_type", "type": "enum(Jurisdiction|RulePackVersion|RulePackOverride|ResolutionRecord|JurisdictionAssignment|RulePackSource|LegalReview|RegulatoryChangeNotice)", "required": true},
    {"name": "object_ref", "type": "uuid", "required": true},
    {"name": "reason", "type": "string(400)", "required": true},
    {"name": "legal_basis", "type": "string(300)", "required": false},
    {"name": "authority_id", "type": "ref(Authority)", "required": false},
    {"name": "placed_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "released_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(Active|Released)", "required": true}
  ],
  "invariants": [
    "an object with an Active retention hold cannot be retired, deleted, or purged.",
    "release requires a different actor from the placer and a release reason.",
    "the hold remains visible in reports and resolution evidence after release."
  ]
}
```

### 2.2 External Entity Views

JUR does not own legal entities, locations, employees, partners, assets, transactions, documents, or
provider contracts. It keeps the following local views. Each view states the fields JUR relies on,
the owner, freshness, and fallback.

#### 2.2.1 `LegalEntityView`

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master data (external to this module)",
  "purpose": "Validate legal-entity scope references and derive a default jurisdiction when no assignment exists.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "registration_subdivision", "type": "string(6)", "required": false},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "parent_legal_entity_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Merged|Closed)", "required": true}
  ],
  "freshness": "Synchronized nightly and on change; a record older than 24 hours is flagged stale in assignment validation.",
  "fallback": "If the master is unavailable, JUR uses the last synchronized snapshot and accepts a governed import file. New legal-entity assignments require a valid scope reference in the snapshot."
}
```

#### 2.2.2 `LocationView`

```json
{
  "name": "LocationView",
  "owner": "Organization location master data (external to this module)",
  "purpose": "Derive the operating jurisdiction of a branch, office, site, or free-zone establishment.",
  "fields": [
    {"name": "location_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "location_type", "type": "enum(BRANCH|OFFICE|PLANT|WAREHOUSE|SITE|FREE_ZONE_ESTABLISHMENT)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "subdivision_code", "type": "string(6)", "required": false},
    {"name": "municipality_code", "type": "string(32)", "required": false},
    {"name": "free_zone_code", "type": "string(32)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Closed)", "required": true}
  ],
  "freshness": "Synchronized nightly and on change; location closure is reflected within one business day.",
  "fallback": "If unavailable, JUR uses the last snapshot and flags any location-derived jurisdiction as `STALE_SCOPE` in resolution evidence."
}
```

#### 2.2.3 `WorkforceScopeView`

```json
{
  "name": "WorkforceScopeView",
  "owner": "Human Resources and payroll administration (external to this module)",
  "purpose": "Validate employee scope references and support employee-level jurisdiction assignments.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "work_location_id", "type": "uuid", "required": true},
    {"name": "residence_country_code", "type": "string(2)", "required": false},
    {"name": "status", "type": "enum(Active|OnLeave|Suspended|Terminated)", "required": true}
  ],
  "freshness": "Read when an employee assignment is created or changed; a nightly reconciliation detects terminated employees with active assignments.",
  "fallback": "If unavailable, employee assignments are accepted from a governed import and flagged `UNVERIFIED_SCOPE`."
}
```

#### 2.2.4 `AssetScopeView`

```json
{
  "name": "AssetScopeView",
  "owner": "Fixed assets (external to this module)",
  "purpose": "Validate asset scope references and support asset-location jurisdiction assignments.",
  "fields": [
    {"name": "asset_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "location_id", "type": "uuid", "required": false},
    {"name": "in_service_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Planned|CIP|Active|Impaired|HeldForSale|Disposed|Retired)", "required": true}
  ],
  "freshness": "Read when an asset assignment is created or when a depreciation pack is resolved for the asset.",
  "fallback": "If unavailable, the asset falls back to its location or legal-entity assignment and the resolution evidence records `ASSET_SCOPE_UNAVAILABLE`."
}
```

#### 2.2.5 `PartyScopeView`

```json
{
  "name": "PartyScopeView",
  "owner": "Business partner master data (external to this module)",
  "purpose": "Validate customer and supplier scope references and support party-level jurisdiction assignments.",
  "fields": [
    {"name": "partner_id", "type": "uuid", "required": true},
    {"name": "partner_type", "type": "enum(CUSTOMER|SUPPLIER|BOTH)","required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)","required": true}
  ],
  "freshness": "Read when a party assignment is created and when a tax or e-invoicing pack is resolved for a party.",
  "fallback": "If unavailable, the transaction uses its legal-entity or location assignment and the evidence records `PARTY_SCOPE_UNAVAILABLE`."
}
```

#### 2.2.6 `EvidenceDocumentView`

```json
{
  "name": "EvidenceDocumentView",
  "owner": "Document management (external to this module)",
  "purpose": "Reference the legal source, review, approval, or import evidence held outside JUR.",
  "fields": [
    {"name": "evidence_id", "type": "uuid", "required": true},
    {"name": "title", "type": "string(300)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": false},
    {"name": "classification", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "retention_until", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Superseded|Withdrawn)","required": true}
  ],
  "freshness": "Resolved when a pack version, source, review, or override is activated; evidence links are never rewritten.",
  "fallback": "If the document store is unavailable, JUR records the evidence reference and classification metadata only; activation requires a manual attestation that the evidence exists."
}
```

#### 2.2.7 `PackProviderView`

```json
{
  "name": "PackProviderView",
  "owner": "Localization provider or internal domain owner (external to this module)",
  "purpose": "Identify who is accountable for a published pack and whether the provider relationship is current.",
  "fields": [
    {"name": "provider_id", "type": "uuid", "required": true},
    {"name": "provider_name", "type": "string(200)", "required": true},
    {"name": "domains_supported", "type": "array(string(40))", "required": true},
    {"name": "contract_status", "type": "enum(Active|Expired|Suspended)","required": true},
    {"name": "contact_role", "type": "string(120)", "required": true}
  ],
  "freshness": "Read when a pack version is published; contract expiry is checked before activation.",
  "fallback": "If no provider view exists, packs are entered manually by the domain owner under §7.7 standalone mode."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Business meaning |
|---|---|---|
| `Jurisdiction` → `Jurisdiction` (parent) | many-to-one | A node has one parent except `GLOBAL`; a parent has many children. |
| `Jurisdiction` → `JurisdictionAlias` | one-to-many | A jurisdiction has zero or more effective-dated aliases. |
| `Jurisdiction` → `JurisdictionAttribute` | one-to-many | A jurisdiction has effective-dated language, currency, calendar, time-zone, and legal-system values. |
| `Jurisdiction` → `Authority` | one-to-many | A jurisdiction has the authorities that regulate it. |
| `Jurisdiction` → `RulePack` | one-to-many | A jurisdiction has packs for one or more domains. |
| `RulePack` → `RulePackVersion` | one-to-many | A pack has a version history; at most one version is resolvable for a target and date, except during a canary where the canary targets use the new version and other targets keep the prior one. |
| `RulePackVersion` → `RuleEntry` | one-to-many | A version contains its typed rule content. |
| `RulePackVersion` ↔ `RulePackSource` | many-to-many | A version cites one or more sources; a source may support several versions. |
| `RulePackVersion` → `LegalReview` | one-to-many | A version has a review history; the current review supports activation. |
| `RulePackVersion` → `RulePackCompatibility` | one-to-many | A version declares compatibility for each consuming module. |
| `RulePackVersion` → `RulePackOverride` | one-to-many | A base version may have approved local deviations. |
| `Jurisdiction` → `JurisdictionAssignment` | one-to-many | A jurisdiction is assigned to many scope objects. |
| `JurisdictionAssignment` → `JurisdictionConflict` | many-to-many | Competing assignments produce conflicts. |
| `RulePackVersion` → `RulePackActivation` | one-to-many | A version may be activated in sandbox, test, canary, or production. |
| `RulePackVersion` → `ResolutionRecord` | one-to-many | A version is cited by every resolution that used it. |
| `JurisdictionConflict` → `ResolutionRecord` | one-to-many | A conflicted resolution cites the blocking conflict. |
| `Jurisdiction` → `RegulatoryChangeNotice` | one-to-many | Changes are announced per jurisdiction and optionally per domain. |
| `RetentionHold` → any retained object | many-to-one per object | A hold prevents deletion or retirement of one object at a time. |

The following business rules govern the relationships:

1. A `RulePackVersion` belongs to exactly one `RulePack`; moving a version between packs is not
   permitted. A new pack is created instead.
2. A `RulePackOverride` always references one base version. It cannot exist without a base pack, and
   it cannot span a change of base version.
3. A `JurisdictionAssignment` references one jurisdiction. Reassigning means ending the old
   assignment and creating a new one; an assignment is never edited to point at a different
   jurisdiction.
4. A `ResolutionRecord` may reference zero or one conflict. A `Conflicted` record always has one; a
   `Resolved` record has none.
5. A `RegulatoryChangeNotice` may cover several affected scopes but one jurisdiction and at most one
   domain.

### 2.4 State Machines and Lifecycles

#### 2.4.1 `JUR-SM-001` — Jurisdiction, alias, attribute, authority, and domain lifecycle

| ID | State | Meaning |
|---|---|---|
| `JUR-SM-001` | Jurisdiction master-data lifecycle | From proposal to retirement of a governed geography node or one of its attributes. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Code unique; level and parent valid | `Draft` | Draft record and audit entry. |
| `Draft` | Publish | Parent `Active`; window valid; legal basis recorded; aliases and required attributes present | `Active` | `evt.jur.jurisdiction.published`; resolvable for its window. |
| `Active` | Suspend | Legal or regulatory instruction; reason recorded | `Suspended` | Resolution excludes the node from the suspension date; consumers notified. |
| `Suspended` | Reinstate | Reason resolved; window still valid | `Active` | Node resolvable again from the reinstatement date. |
| `Active` | Retire | Successor named or retirement reason recorded; no Active assignment referencing it | `Retired` | `evt.jur.jurisdiction.changed`; historical evidence retained. |
| `Suspended` | Retire | Successor or reason recorded | `Retired` | As above. |
| `Draft` | Retire | Never published | `Retired` | No consumer notification. |

`Retired` is terminal. A retired code is never reused; a replacement is a new jurisdiction with a
successor link. Aliases, attributes, authorities, and domains use the same state names with the
guards relevant to their entity; a domain cannot be retired while an `Active` or `Approved` pack
exists in it.

#### 2.4.2 `JUR-SM-002` — Rule-pack version lifecycle

| ID | State | Meaning |
|---|---|---|
| `JUR-SM-002` | Rule-pack version lifecycle | From authored content to supersession or retirement. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Pack exists; version number unique; window valid | `Draft` | Version and entries can be edited. |
| `Draft` | Submit for review | Required entries, sources, window, and compatibility present; hash computed | `InReview` | Content becomes read-only except for review corrections that return it to `Draft`. |
| `InReview` | Return | Reviewer identifies corrections | `Draft` | Review comments recorded; hash invalidated. |
| `InReview` | Approve | Independent legal review Current; no incompatible declaration; no window overlap; segregation satisfied | `Approved` | Content sealed; hash recomputed and stored; `evt.jur.rule_pack.published`. |
| `Approved` | Activate | Activation approved; legal review valid on effective date; compatibility confirmed | `Active` | `evt.jur.rule_pack.activated`; a global activation supersedes the predecessor at its window end; a canary activation applies only to its targets and leaves the predecessor active for other scopes. |
| `Active` | Suspend | Regulatory or legal instruction; fallback identified | `Suspended` | Resolution excludes the version; `evt.jur.change_notice.published` with change type `SUSPENSION`. |
| `Suspended` | Reinstate | Cause resolved; review still valid | `Active` | Resolution includes the version again. |
| `Active` | Supersede | Successor activates and predecessor window ends | `Superseded` | `evt.jur.rule_pack.superseded`; historical resolution retains the version. |
| `Active` | Retire | Version is withdrawn before its window begins, or a legal instruction removes it; reason recorded | `Retired` | Evidence retained; no new resolution after retirement. |
| `Approved` | Retire | Version cancelled before activation; reason recorded | `Retired` | No activation; evidence retained. |
| `Superseded` | Retire | Retention period met and no legal hold | `Retired` | Historical resolution still returns the version with `historical=true` until retention expiry. |
| `Suspended` | Supersede or Retire | Successor activated or cancellation approved | `Superseded` / `Retired` | Evidence retained. |

`Retired` is terminal for new activation. A version that was never active can be retired directly
from `Approved`. A version that was active remains resolvable for historical dates while it is
`Superseded` or `Retired`, so historical calculations remain reproducible.

#### 2.4.3 `JUR-SM-003` — Local override lifecycle

| ID | State | Meaning |
|---|---|---|
| `JUR-SM-003` | Local override lifecycle | From requested deviation to expiry, rejection, or retirement. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Base version `Active` or `Approved`; jurisdiction descendant; window inside base | `Draft` | Draft override with justification and source. |
| `Draft` | Submit | Justification, source, impact, expiry present | `InReview` | Mandatory protection check runs. |
| `InReview` | Approve | Legal review and compliance approval; no mandatory breach | `Approved` | Approval evidence stored. |
| `InReview` | Reject | Source insufficient or mandatory breach | `Rejected` | Reason recorded; no effect. |
| `Approved` | Activate | Base version Active; effective date reached | `Active` | `evt.jur.override.approved`; resolution applies override. |
| `Active` | Expire | `effective_to` reached | `Expired` | Resolution falls back to base value; impact notice. |
| `Active` | Retire | Early withdrawal approved; reason recorded | `Retired` | Resolution stops applying override from withdrawal date. |
| `Approved` | Rebase | Base version superseded before activation | `Draft` | `rebase_required` true; new base version required. |

`Expired`, `Rejected`, and `Retired` are terminal.

#### 2.4.4 `JUR-SM-004` — Assignment lifecycle

| ID | State | Meaning |
|---|---|---|
| `JUR-SM-004` | Assignment lifecycle | From draft assignment to prospective end. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Scope exists; jurisdiction active; priority in range; window valid | `Draft` | Conflict check runs. |
| `Draft` | Activate | No blocking conflict; approval or evidence present | `Active` | `evt.jur.assignment.changed`; resolution uses assignment. |
| `Active` | Suspend | Temporary legal or operational block; reason recorded | `Suspended` | Resolution falls back to the next assignment in the scope chain. |
| `Suspended` | Reinstate | Block removed; window still valid | `Active` | Assignment resolvable again. |
| `Active` | End | End date reached or controller ends it | `Ended` | `ended_at` recorded; history retained. |
| `Suspended` | End | Controller ends it | `Ended` | History retained. |
| `Draft` | End | Abandoned before activation | `Ended` | No consumer notification. |

`Ended` is terminal. An assignment is never deleted and never edited to change its jurisdiction or
scope.

#### 2.4.5 `JUR-SM-005` — Activation lifecycle

| ID | State | Meaning |
|---|---|---|
| `JUR-SM-005` | Activation lifecycle | From planned rollout to completion, rollback, or cancellation. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Plan | Version `Approved`; targets valid; approvals present | `Planned` | Activation record; change notice. |
| `Planned` | Start | Effective date reached; hash and review verified | `Active` | Version becomes `Active` for targets. |
| `Planned` | Cancel | Business decision before start | `Cancelled` | No resolution effect; reason recorded. |
| `Active` | Suspend | Canary or production issue | `Suspended` | Resolution falls back to prior version for targets. |
| `Suspended` | Resume | Issue resolved | `Active` | Canary continues. |
| `Active` | Complete | Canary period ends or rollout accepted | `Completed` | Version remains `Active`; activation record closed. |
| `Active` | Roll back | Rollback approved; prior version available | `RolledBack` | Prior version restored for targets; `evt.jur.rule_pack.activated` with rollback flag. |

`Completed`, `RolledBack`, and `Cancelled` are terminal for the activation record.

#### 2.4.6 `JUR-SM-006` — Conflict lifecycle

| ID | State | Meaning |
|---|---|---|
| `JUR-SM-006` | Conflict lifecycle | From detection to resolution, accepted risk, or closure. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Detect | Competing records found | `Open` | Conflict created; severity assigned; blocking conflicts stop resolution. |
| `Open` | Resolve | Corrective assignment, override, alias, or pack change committed | `Resolved` | Resolution allowed again from the correction date. |
| `Open` | Accept risk | Business owner and legal counsel approve; note recorded | `AcceptedRisk` | Resolution proceeds with a warning in evidence. |
| `Open` | Close | Duplicate or no longer applicable | `Closed` | No resolution effect; reason recorded. |
| `Resolved` | Close | Correction verified | `Closed` | Audit entry. |
| `AcceptedRisk` | Close | Risk no longer accepted or records changed | `Closed` | Audit entry. |

`Closed` is terminal.

### 2.5 Key Invariants

The following predicates must hold after every committed business transaction. They are checked at
entry, at approval, at activation, or continuously as stated.

1. **Single root.** Every `Active` jurisdiction reaches exactly one `GLOBAL` node through its parent
   chain; no chain contains a cycle. *(Continuously; JUR-ALG-001.)*
2. **Window containment.** A child jurisdiction's effective window is fully inside its parent's
   window; an assignment, attribute, authority, alias, override, or activation window is fully
   inside the window of the object it depends on. *(Entry and approval.)*
3. **One canonical identity.** For any date, a normalized code resolves to exactly one jurisdiction;
   no alias collides with a canonical code or with another alias. *(Continuously; JUR-ALG-002.)*
4. **One resolvable version per target.** For any pack, date, and resolution target, at most one
   version is resolvable; a gap is either an explicit unresolved result or a blocking conflict, never
   a silent fallback to a random version. During a canary, the canary targets resolve the new version
   and all other targets resolve the prior version. *(Approval and resolution; JUR-ALG-003.)*
5. **Source sufficiency.** Every regulatory value has a cited source; every mandatory value has a
   source at the mandatory level or above. *(Approval.)*
6. **Review validity.** Every `Active` version has a `Current` legal review whose `valid_until`
   covers the current date and the version's effective start. *(Activation and daily check.)*
7. **Seal integrity.** An `Approved`, `Active`, `Superseded`, or `Retired` version's entries and
   content hash never change. *(Continuously.)*
8. **Mandatory protection.** No descendant override weakens a mandatory rule beyond its constraint
   direction; a country-level change requires a new country pack version. *(Override approval and
   resolution; JUR-ALG-006.)*
9. **Assignment determinism.** A resolution request either selects exactly one assignment by
   precedence or returns a blocking conflict; it never selects arbitrarily. *(Resolution;
   JUR-ALG-004.)*
10. **Historical reproducibility.** A resolution for a past date returns the version that was
    effective on that date, including a `Superseded` or `Retired` version, with the same content
    hash as the original evidence. *(Resolution; JUR-ALG-003.)*
11. **No deletion.** Jurisdictions, aliases, packs, versions, sources, reviews, overrides,
    assignments, conflicts, and resolution records are retired or ended, never deleted. *(All
    times; retention check.)*
12. **No calculation, no posting.** JUR never computes a payroll, tax, contribution, depreciation,
    document-validity, or monetary amount and never emits a journal. *(All times; §7.6.)*
13. **Effective dating.** Every jurisdiction, pack version, override, assignment, attribute,
    authority, and activation has an explicit effective start and end; an open end is explicit.
    *(Entry.)*
14. **Evidence immutability.** A `ResolutionRecord` is immutable and carries a recomputable
    `evidence_hash`; a re-resolution creates a new record. *(Resolution.)*

---

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement is one business decision. Rules, errors,
and interfaces are cited by identifier and defined in this file.

### 3.1 Jurisdiction Hierarchy and Codes

#### JUR-FR-001 — Define a jurisdiction node

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall record a jurisdiction with a canonical code, name, hierarchy
  level, parent, effective window, status, and optional legal basis before the jurisdiction can be
  used in an assignment or rule pack.
- **Preconditions:** The actor holds the jurisdiction-maintainer capability. The parent, when
  required, exists.
- **Trigger:** A new country, subdivision, municipality, free zone, special zone, or custom local
  area must be represented.
- **Inputs:** Code, name, level, parent reference, effective dates, legal basis, ISO codes where
  applicable.
- **Outcome:** A `Jurisdiction` exists in status `Draft`; no resolution or assignment can use it
  until it is `Active`.
- **Rules:** JUR-BR-001, JUR-BR-002, JUR-BR-003, JUR-CALC-001
- **Acceptance criteria:**
  1. Given a valid parent and an unused code `AE-AJ-MUN-AJM`, when the node is created as a
     `MUNICIPALITY` under `AE-AJ` effective 2026-01-01, then a `Draft` jurisdiction exists with that
     code and parent and no assignment can reference it yet.
  2. Given an existing code `AE-AJ`, when a second jurisdiction is created with the same code and an
     overlapping window, then the module rejects it with JUR-E-001.
  3. Given a `COUNTRY` node with no ISO 3166-1 code, when the node is submitted for activation, then
     the module rejects it with JUR-E-007.

#### JUR-FR-002 — Enforce hierarchy levels and parentage

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall enforce the permitted parent level for each hierarchy level and
  shall reject a parent that creates a cycle, a lower-or-equal rank, or a child window outside the
  parent's effective window.
- **Preconditions:** The jurisdiction and its proposed parent exist.
- **Trigger:** Creation or change of a jurisdiction's parent or effective window.
- **Inputs:** Jurisdiction, proposed parent, effective window.
- **Outcome:** The parent relationship is accepted, or the change is rejected with the specific
  hierarchy error.
- **Rules:** JUR-BR-002, JUR-BR-003, JUR-BR-004, JUR-ALG-001
- **Acceptance criteria:**
  1. Given `GLOBAL` (rank 0), `GCC` (rank 1), `AE` (rank 2), `AE-AJ` (rank 3), and
     `AE-AJ-FZ-AFZ` (rank 4), when the chain is validated, then the path is
     `GLOBAL → GCC → AE → AE-AJ → AE-AJ-FZ-AFZ`, depth 4, and no cycle exists.
  2. Given `AE-AJ` currently parented to `AE`, when an actor proposes `AE-AJ-FZ-AFZ` as the parent of
     `AE-AJ`, then the module rejects the change with JUR-E-003.
  3. Given `AE-AJ` effective 2025-01-01 to 2026-12-31, when a child is proposed effective
     2025-06-01 to 2027-03-31, then the module rejects it with JUR-E-004.

#### JUR-FR-003 — Record ISO 3166 country and subdivision codes

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall record the ISO 3166-1 alpha-2 country code for every country and
  country descendant and the ISO 3166-2 subdivision code for every subdivision for which the country
  has a published code, and shall reject a code that is malformed or does not belong to its parent
  country.
- **Preconditions:** The country or subdivision node exists in `Draft`.
- **Trigger:** Creation or correction of a jurisdiction's ISO codes.
- **Inputs:** `iso_country_code`, `iso_subdivision_code`.
- **Outcome:** Codes are stored and shown in the jurisdiction register; malformed or mismatched codes
  are rejected.
- **Rules:** JUR-BR-001, JUR-VAL-002, JUR-VAL-003
- **Acceptance criteria:**
  1. Given the United Arab Emirates country node `AE`, when the subdivision `AE-AJ` is recorded with
     ISO 3166-2 code `AE-AJ`, then the node is accepted and its country code is `AE`.
  2. Given a subdivision under `AE`, when the code `SA-01` is recorded, then the module rejects it
     with JUR-E-007.
  3. Given a country node, when the code `UAE` is recorded as the ISO country code, then the module
     rejects it with JUR-E-007 because the field requires two letters.

#### JUR-FR-004 — Maintain effective-dated jurisdiction aliases

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Legal Counsel
- **Statement:** The module shall record aliases with a type, language where relevant, source where
  relevant, and effective window, and shall resolve an alias to exactly one jurisdiction on a given
  date.
- **Preconditions:** The target jurisdiction exists and is not `Retired`.
- **Trigger:** A legacy code, authority code, local-language name, or external code must be
  recognized.
- **Inputs:** Alias text, target jurisdiction, alias type, effective window, optional source.
- **Outcome:** A `JurisdictionAlias` exists; the alias resolves to the target only within its window.
- **Rules:** JUR-BR-005, JUR-BR-006, JUR-ALG-002
- **Acceptance criteria:**
  1. Given target `AE-AJ` and window 2019-01-01 to 2026-12-31, when alias `UAE_AJM` is recorded,
     then resolving `" uae_ajm "` on 2026-06-15 returns `AE-AJ` with the matched alias `UAE_AJM`.
  2. Given an existing canonical code `AE-AJ`, when an alias `AE-AJ` is recorded for `AE-DU` with an
     overlapping window, then the module rejects it with JUR-E-005.
  3. Given alias `UAE_AJM` ending 2026-12-31 with successor alias `AJMAN` starting 2027-01-01, when
     `UAE_AJM` is resolved on 2027-01-01, then the module rejects it with JUR-E-006 and names the
     successor.

#### JUR-FR-005 — Supersede or retire a jurisdiction code

- **Priority:** Should
- **Actors:** Regulatory Compliance Administrator, Legal Counsel
- **Statement:** The module shall retire a jurisdiction or alias only with an effective date, a
  successor where the geography continues under a new code, and no Active assignment that still
  depends on it at the retirement date.
- **Preconditions:** The jurisdiction exists; the retirement date is at or after the current
  business date.
- **Trigger:** A code change, a merger of geographies, or the end of a free zone's separate status.
- **Inputs:** Jurisdiction, retirement date, successor, reason.
- **Outcome:** The node becomes `Retired`; historical resolutions still return it; new assignments
  are blocked.
- **Rules:** JUR-BR-019, JUR-BR-020
- **Acceptance criteria:**
  1. Given `AE-AJ` with no Active assignment after 2026-12-31, when it is retired effective
     2027-01-01 with successor `AE-AJ` replacement code `AE-AJ-NEW`, then the node is `Retired` and
     a resolution as of 2026-06-15 still returns `AE-AJ`.
  2. Given `AE-AJ` with an Active assignment effective through 2027-12-31, when retirement is
     attempted effective 2027-01-01, then the module rejects it with JUR-E-026.
  3. Given a retired code, when a new jurisdiction is created with the same code, then the module
     rejects it with JUR-E-001; the code is never reused.

#### JUR-FR-043 — Activate a jurisdiction

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall activate a jurisdiction only when its parent is active, its code
  and aliases are unique, its required attributes and authorities are complete, and its legal basis
  is recorded, and shall make it effective only from the stated activation date.
- **Preconditions:** The jurisdiction is `Draft`; the parent is `Active`, or the jurisdiction is the
  `GLOBAL` root.
- **Trigger:** Readiness to use the geography in assignments and resolution.
- **Inputs:** Jurisdiction, activation date, completeness evidence.
- **Outcome:** The jurisdiction is `Active` and resolvable from the activation date; the activation
  is audited and published.
- **Rules:** JUR-BR-001 to JUR-BR-006, JUR-BR-016, JUR-CFG-021
- **Acceptance criteria:**
  1. Given a complete `Draft` `AE-AJ` under active `AE`, when activated effective 2026-01-01, then
     it is `Active`, `evt.jur.jurisdiction.published` is emitted, and resolution as of 2026-06-15
     can use it.
  2. Given the same draft with no `LABOR` authority while the configured profile requires one, when
     activation is attempted, then the module rejects it with JUR-E-008 and the node stays `Draft`.
  3. Given an activation date before the parent's `effective_from`, when activation is attempted,
     then the module rejects it with JUR-E-004.

### 3.2 Jurisdiction Attributes and Authorities

#### JUR-FR-006 — Maintain effective-dated jurisdiction attributes

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall record and supersede the jurisdiction attributes that consumers
  and resolution policy depend on — primary and additional languages, currency, calendar, time zone,
  legal system, week start, and fiscal-year-end convention — with an effective window for each
  value.
- **Preconditions:** The jurisdiction exists and is `Active` or `Draft`.
- **Trigger:** A new jurisdiction is onboarded, or a lawful attribute changes.
- **Inputs:** Attribute type, value, effective dates, optional source.
- **Outcome:** The attribute value applies only inside its window; the prior value remains available
  for historical dates.
- **Rules:** JUR-BR-006, JUR-VAL-004, JUR-VAL-005
- **Acceptance criteria:**
  1. Given `AE` has currency `AED` effective 2025-01-01, when a new currency value is recorded
     effective 2027-01-01, then a resolution as of 2026-06-15 returns `AED` and a resolution as of
     2027-06-15 returns the new value.
  2. Given a second active `CURRENCY` value for `AE` with an overlapping window, when it is
     submitted, then the module rejects it with JUR-E-011.
  3. Given a currency value `US` (two letters but not a currency), when it is recorded, then the
     module rejects it with JUR-E-008.

#### JUR-FR-007 — Maintain the authority directory

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Legal Counsel
- **Statement:** The module shall record each authority's jurisdiction, type, name, local name,
  official reference, accountable contact role, and effective window, and shall expose the
  authorities that regulate a jurisdiction on a given date.
- **Preconditions:** The jurisdiction exists.
- **Trigger:** A new authority is created, renamed, merged, or replaced.
- **Inputs:** Authority type, name, local name, official reference, contact role, effective dates.
- **Outcome:** An `Authority` record exists; the jurisdiction register shows the authority by type
  and date; duplicate active authority types in one window are rejected.
- **Rules:** JUR-BR-007, JUR-VAL-006
- **Acceptance criteria:**
  1. Given `AE` and authority type `TAX`, when the Federal Tax Authority is recorded effective
     2017-01-01, then the authority appears in the `AE` authority directory for 2026-06-15.
  2. Given an active `TAX` authority for `AE` effective 2026-01-01 to 2026-12-31, when a second
     active `TAX` authority for `AE` is recorded effective 2026-06-01 to 2026-12-31, then the module
     rejects it with JUR-E-009.
  3. Given a `FREE_ZONE_REGULATOR` authority recorded for `AE-DU-FZ-DIFC` effective 2026-01-01,
     when the authority is listed for `AE-DU` on the same date, then it is shown as a descendant
     authority, not as the emirate's own authority.

#### JUR-FR-008 — Set default rule packs per jurisdiction and domain

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall record, for each jurisdiction and domain, the pack that is the
  default at that level, so that resolution can fall back from a specific jurisdiction to its
  parent and then to the global default.
- **Preconditions:** The jurisdiction, domain, and pack exist and the pack belongs to the
  jurisdiction.
- **Trigger:** A jurisdiction is onboarded, or a domain's default pack changes.
- **Inputs:** Jurisdiction, domain, pack, effective window.
- **Outcome:** The default pack is used when no more specific pack exists; the prior default remains
  historical.
- **Rules:** JUR-BR-008, JUR-BR-009
- **Acceptance criteria:**
  1. Given `AE-AJ` has no VAT pack and `AE` has default VAT pack `AE-VAT-STANDARD`, when VAT is
     resolved for `AE-AJ` on 2026-06-15, then resolution falls back to `AE-VAT-STANDARD`.
  2. Given `AE-AJ` has a PAYROLL default pack effective 2026-01-01 and a second default effective
     2026-06-01, when the overlap is submitted, then the module rejects it with JUR-E-011.
  3. Given an inactive domain code, when a default pack is set, then the module rejects it with
     JUR-E-027.

#### JUR-FR-009 — Validate attribute and authority completeness

- **Priority:** Should
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall validate that an activatable jurisdiction has the attributes and
  authority types required by the configured profile — at minimum a currency, a calendar, a time
  zone, a primary language, a tax authority, and a labour authority where the country operates a
  labour regime — before the jurisdiction may be used in production resolution.
- **Preconditions:** The jurisdiction is in `Draft` or `Active`.
- **Trigger:** Jurisdiction activation or a scheduled completeness review.
- **Inputs:** Jurisdiction, configured required attribute and authority profile.
- **Outcome:** A completeness result lists missing items; a jurisdiction with missing required items
  cannot be activated for production.
- **Rules:** JUR-BR-006, JUR-BR-007, JUR-CFG-021
- **Acceptance criteria:**
  1. Given a new country with currency, calendar, time zone, primary language, tax authority, and
     labour authority recorded, when activation is requested, then completeness passes.
  2. Given a new country with no `TIME_ZONE` attribute, when activation is requested, then the
     module rejects it with JUR-E-008 and names the missing attribute.
  3. Given a country whose configured profile requires `TAX` and `LABOR` authorities and only `TAX`
     exists, when activation is requested, then the module rejects it with JUR-E-008 and names the
     missing `LABOR` authority.

### 3.3 Rule Domains and Rule Packs

#### JUR-FR-010 — Register a rule domain

- **Priority:** Must
- **Actors:** Global Process Owner, Regulatory Compliance Administrator
- **Statement:** The module shall register a rule domain with a unique uppercase code, a content
  owner role, at least one consumer module, permitted override levels, and whether mandatory rules
  are supported, before any pack can be created in that domain.
- **Preconditions:** The actor holds the domain-governance capability.
- **Trigger:** A new regulatory area must be governed.
- **Inputs:** Domain code, name, description, owner role, consumers, permitted override levels,
  mandatory support flag.
- **Outcome:** An `Active` domain exists; packs can be created only in an active domain.
- **Rules:** JUR-BR-010, JUR-VAL-007
- **Acceptance criteria:**
  1. Given the code `PAYROLL`, when the domain is registered with consumer modules PYR, PSC, UPR,
     and SRC and override levels `SUBDIVISION`, `FREE_ZONE`, and `CUSTOM_LOCAL`, then the domain is
     `Active` and packs can reference it.
  2. Given an existing active domain `VAT`, when a second domain with code `VAT` is registered, then
     the module rejects it with JUR-E-010.
  3. Given a domain with `mandatory_rule_supported` false, when a pack version in that domain
     contains a mandatory entry, then the module rejects the version with JUR-E-013.

#### JUR-FR-011 — Create a rule pack

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Localization Vendor / Pack Provider
- **Statement:** The module shall create a rule pack with a globally unique pack key, one domain,
  one jurisdiction, an owner, and a default flag, and shall reject a pack whose domain and
  jurisdiction duplicate an existing pack.
- **Preconditions:** The domain is `Active`; the jurisdiction is `Active` or `Draft`.
- **Trigger:** A jurisdiction needs a pack for a domain.
- **Inputs:** Pack key, domain, jurisdiction, default flag, name, owner role.
- **Outcome:** A `RulePack` exists in `Draft`; no version is effective yet.
- **Rules:** JUR-BR-008, JUR-VAL-008
- **Acceptance criteria:**
  1. Given active domain `VAT` and active jurisdiction `AE`, when pack `AE-VAT-STANDARD` is created,
     then a `Draft` pack exists and its key is unique.
  2. Given existing pack `AE-VAT-STANDARD`, when `AE-VAT-STANDARD` is created again, then the module
     rejects it with JUR-E-010.
  3. Given a pack key `AE-AJ-PAYROLL-FZ-AFZ` whose jurisdiction prefix is `AE-AJ` but whose
     jurisdiction is set to `AE-DU`, when it is created, then the module rejects it with JUR-E-010.

#### JUR-FR-012 — Create and version rule-pack content

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Localization Vendor / Pack Provider
- **Statement:** The module shall record a rule-pack version with a semantic version number, an
  effective window, typed rule entries, and source citations, and shall keep draft content editable
  only until the version is approved.
- **Preconditions:** The pack exists in `Draft` or `Active`; the proposed version window is valid.
- **Trigger:** A new regulation, an annual update, or a correction.
- **Inputs:** Version number, effective dates, entries, sources.
- **Outcome:** A `RulePackVersion` exists in `Draft` with its entries and sources.
- **Rules:** JUR-BR-009, JUR-BR-011, JUR-VAL-009, JUR-VAL-010
- **Acceptance criteria:**
  1. Given pack `AE-VAT-STANDARD`, when version `4.0.0` is created effective 2026-01-01 to
     2026-12-31 with three entries and one source, then the version exists in `Draft` with
     `entry_count` 3.
  2. Given a version `4.0.0` with `effective_from` 2026-12-31 and `effective_to` 2026-01-01, when it
     is submitted, then the module rejects it with JUR-E-012.
  3. Given an approved version `4.0.0`, when an actor changes `VAT_STANDARD_RATE` from `5.00` to
     `5.50`, then the module rejects the edit with JUR-E-016.

#### JUR-FR-013 — Validate rule-pack completeness

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Legal Counsel
- **Statement:** The module shall validate that a version submitted for review has at least one
  entry, a source for every entry, a legal source at the mandatory level for every mandatory entry,
  a unique rule key per entry, and values that conform to their declared types.
- **Preconditions:** The version is in `Draft`.
- **Trigger:** Submission for review.
- **Inputs:** Version content.
- **Outcome:** Completeness either passes or returns a list of specific failures; the version stays
  `Draft`.
- **Rules:** JUR-BR-012, JUR-VAL-009, JUR-VAL-010, JUR-VAL-011
- **Acceptance criteria:**
  1. Given a version with five entries, each with a source and a valid value type, when it is
     submitted, then completeness passes and the version becomes `InReview`.
  2. Given a mandatory entry with no source, when submission is attempted, then the module rejects
     it with JUR-E-013 and names the entry.
  3. Given a `RATE` entry with value `5,00` (comma decimal separator), when submission is attempted,
     then the module rejects it with JUR-E-013.

#### JUR-FR-014 — Seal and hash an approved pack version

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall compute and store a SHA-256 content hash over the canonical
  serialization of a pack version when it is approved, and shall recompute and compare that hash
  before activation and whenever integrity is verified.
- **Preconditions:** The version is `InReview` and all approvals are recorded.
- **Trigger:** Approval or integrity verification.
- **Inputs:** Version content, canonicalization version, hash algorithm.
- **Outcome:** A 64-character lowercase hash is stored; a mismatch blocks activation with JUR-E-024.
- **Rules:** JUR-BR-013, JUR-CALC-006, JUR-ALG-010
- **Acceptance criteria:**
  1. Given the canonical payload in JUR-CALC-006, when the version is approved, then the stored hash
     is `2ccab2b536dbeebbdb52cd33bce6545d82e78a648dd1fd37cf57c016b8853b8f`.
  2. Given an approved version whose stored entry value is changed directly outside the approval
     process, when activation verifies the hash, then the module rejects it with JUR-E-024.
  3. Given a version approved under canonicalization version 1, when a later canonicalization
     version is configured, then the stored hash remains valid for the existing version and a new
     version is required to adopt the new canonicalization.

#### JUR-FR-015 — Declare pack compatibility

- **Priority:** Must
- **Actors:** Localization Vendor / Pack Provider, Regulatory Compliance Administrator
- **Statement:** The module shall record, for each consumer module, the minimum and maximum consumer
  version, any required companion packs, and a compatibility status, and shall reject an activation
  that is incompatible with the requesting consumer version.
- **Preconditions:** The version exists; the consumer module and version convention are known.
- **Trigger:** Pack publication, consumer upgrade, or companion-pack change.
- **Inputs:** Consumer module, version range, required pack keys, status, conditions.
- **Outcome:** Compatibility records exist; resolution returns JUR-E-017 when the consumer version is
  outside the declared range.
- **Rules:** JUR-BR-014, JUR-CALC-005, JUR-ALG-008
- **Acceptance criteria:**
  1. Given consumer `VAT` version 3.4.0 and a pack declaring minimum 3.2.0 and maximum 4.0.0, when
     resolution is requested, then compatibility passes.
  2. Given the same pack and consumer version 4.1.0, when resolution is requested, then the module
     rejects it with JUR-E-017.
  3. Given a payroll pack that requires `AE-LABOR-STANDARD`, when the labour pack is missing for the
     as-of date, then compatibility returns `Incompatible` and activation is blocked with JUR-E-017.

#### JUR-FR-016 — Prevent overlapping active pack versions

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall prevent two versions of the same pack from being globally
  resolvable on the same date, shall require the predecessor's global effective end to be the day
  before the successor's global effective start, and shall allow a canary version to be resolvable
  only for its targets while the predecessor remains globally resolvable.
- **Preconditions:** A version is being approved or activated.
- **Trigger:** Approval, activation, or effective-date change.
- **Inputs:** Candidate version, existing versions of the same pack.
- **Outcome:** The version is accepted with a non-overlapping window, or rejected with JUR-E-011.
- **Rules:** JUR-BR-009, JUR-BR-015, JUR-CALC-001
- **Acceptance criteria:**
  1. Given version `3.0.0` effective 2025-01-01 to 2025-12-31 and version `4.0.0` effective
     2026-01-01 to 2026-12-31, when `4.0.0` is approved, then the windows are adjacent and accepted.
  2. Given version `4.0.0` effective 2026-01-01 to 2026-12-31 and version `5.0.0` effective
     2026-10-15, when `5.0.0` is approved, then the module rejects it with JUR-E-011 because the
     overlap is 17 days (2026-10-15 through 2026-10-31).
  3. Given a predecessor whose window ends after the successor's start, when the predecessor is
     truncated to the day before the successor, then the change is recorded as a new approval
     evidence entry and the historical dates before truncation still resolve to the predecessor.
  4. Given a canary activation for `LE-100` on 2026-11-01, when `LE-200` is resolved for the same
     date, then `4.0.0` is returned and `6.0.0` is not considered; when `LE-100` is resolved, then
     `6.0.0` is returned with the canary activation.

### 3.4 Legal Sources and Review

#### JUR-FR-017 — Record legal source citations

- **Priority:** Must
- **Actors:** Legal Counsel, Tax Counsel, Payroll Compliance Officer
- **Statement:** The module shall record each legal source with its authority, instrument type,
  reference number, publication date, legal effective date, language, locator, evidence reference,
  and retrieval date, and shall link every rule entry to the source that supports it.
- **Preconditions:** The authority exists; the pack version exists in `Draft`.
- **Trigger:** Pack authoring or source correction.
- **Inputs:** Source title, authority, instrument metadata, locator, evidence reference.
- **Outcome:** A `RulePackSource` exists and is cited by at least one rule entry or version.
- **Rules:** JUR-BR-012, JUR-VAL-012
- **Acceptance criteria:**
  1. Given authority `AE-FTA`, when a source is recorded for the UAE VAT law with publication date
     2017-08-27 and legal effective date 2018-01-01, then the source can be cited by an `AE` VAT
     entry effective 2018-01-01 or later.
  2. Given a source whose publication date is 2026-12-01 and retrieval date is 2026-11-01, when it
     is saved, then the module rejects it with JUR-E-013.
  3. Given a source in status `Withdrawn`, when a new pack version cites it, then the module rejects
     the version with JUR-E-013.

#### JUR-FR-018 — Record an independent legal review

- **Priority:** Must
- **Actors:** Legal Counsel, Tax Counsel, Payroll Compliance Officer, Privacy Counsel
- **Statement:** The module shall record a dated legal review for a pack version with the reviewer,
  reviewer role, outcome, scope, conditions, validity end, and an independence confirmation, and
  shall prevent the author or approver of the version from acting as its sole reviewer.
- **Preconditions:** The version is `InReview`; the reviewer holds a qualified review role.
- **Trigger:** Review completion or review renewal.
- **Inputs:** Reviewer, role, date, outcome, scope, conditions, valid-until date, independence.
- **Outcome:** A `Current` review exists; a version without a Current review cannot be approved.
- **Rules:** JUR-BR-012, JUR-BR-016, JUR-VAL-013
- **Acceptance criteria:**
  1. Given version `4.0.0` reviewed by Legal Counsel on 2026-01-10 with outcome `Approved` and
     valid-until 2027-01-09, when approval is requested, then the review is Current and approval
     proceeds.
  2. Given the same version authored by the reviewer, when the review is recorded, then the module
     rejects it with JUR-E-015.
  3. Given a review with valid-until 2026-10-31, when activation is requested for an effective date
     of 2026-11-01, then the module rejects it with JUR-E-014.

#### JUR-FR-019 — Block activation without current legal review

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall block activation of a pack version when its legal review is
  missing, rejected, withdrawn, expired at the effective date, or does not cover the mandatory
  entries.
- **Preconditions:** The version is `Approved`; activation is requested.
- **Trigger:** Activation.
- **Inputs:** Version, review, effective date, review scope.
- **Outcome:** Activation proceeds only with a qualifying review; otherwise the version remains
  `Approved`.
- **Rules:** JUR-BR-016, JUR-VAL-013
- **Acceptance criteria:**
  1. Given a version with a Current review covering all mandatory entries and valid through
     2027-01-09, when activated effective 2026-11-01, then activation proceeds.
  2. Given a version whose review was `Withdrawn`, when activation is attempted, then the module
     rejects it with JUR-E-014.
  3. Given a review whose scope covers only non-mandatory entries, when activation is attempted,
     then the module rejects it with JUR-E-014 and names the unreviewed mandatory entries.

### 3.5 Jurisdiction Assignments

#### JUR-FR-020 — Assign a jurisdiction to a scope object

- **Priority:** Must
- **Actors:** Legal Entity Controller, Regulatory Compliance Administrator
- **Statement:** The module shall record an effective-dated jurisdiction assignment for a legal
  entity, branch, location, employee, customer, supplier, asset, or transaction, with a basis, a
  priority, an approval or evidence reference, and a status.
- **Preconditions:** The scope object exists in the relevant external view or the governed import;
  the jurisdiction is `Active` over the proposed window.
- **Trigger:** New establishment, relocation, hiring, contracting, asset deployment, or a
  transaction-specific requirement.
- **Inputs:** Scope type, scope reference, jurisdiction, basis, priority, effective dates, evidence.
- **Outcome:** A `JurisdictionAssignment` exists in `Draft`; it becomes usable when `Active`.
- **Rules:** JUR-BR-017, JUR-BR-018, JUR-VAL-014
- **Acceptance criteria:**
  1. Given active legal entity `LE-100` in Ajman and active jurisdiction `AE-AJ`, when an assignment
     is created with basis `REGISTRATION`, priority 10, effective 2026-01-01, then an `Active`
     assignment exists and resolution for `LE-100` returns `AE-AJ`.
  2. Given an inactive jurisdiction, when an assignment is created effective 2026-06-01, then the
     module rejects it with JUR-E-029.
  3. Given a transaction assignment when transaction assignment is disabled by configuration, when
     it is created, then the module rejects it with JUR-E-030.

#### JUR-FR-021 — Detect conflicting assignments

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Global Process Owner
- **Statement:** The module shall detect assignments for the same scope object that overlap in time,
  classify them as blocking when they share the same priority and as warnings when their priorities
  differ, and prevent a blocking conflict from producing a resolved pack.
- **Preconditions:** At least two assignments exist for one scope object.
- **Trigger:** Assignment creation, activation, change, or a scheduled conflict scan.
- **Inputs:** Assignment records for the scope.
- **Outcome:** A `JurisdictionConflict` exists; blocking conflicts stop resolution; the conflict is
  reported and must be resolved or accepted with approval.
- **Rules:** JUR-BR-018, JUR-ALG-007
- **Acceptance criteria:**
  1. Given `LE-200` assigned to `AE-AJ` priority 10 effective 2026-01-01 to 2026-12-31 and to
     `AE-DU` priority 10 effective 2026-06-01 to 2027-05-31, when the second assignment is
     activated, then activation is rejected with JUR-E-022 and a Blocking conflict is recorded for
     the 214-day overlap (2026-06-01 through 2026-12-31); a legacy pair already Active returns
     `Conflicted` on resolution.
  2. Given the same two assignments but the second with priority 20, when the conflict is evaluated,
     then the conflict is a Warning, resolution selects the priority-10 assignment, and the evidence
     records the warning.
  3. Given a blocking conflict, when an actor ends the first assignment on 2026-05-31, then the
     conflict becomes `Resolved` and resolution as of 2026-06-01 returns `AE-DU`.

#### JUR-FR-022 — Bulk-assign and migrate assignments

- **Priority:** Should
- **Actors:** Regulatory Compliance Administrator, Implementation Consultant
- **Statement:** The module shall accept a governed bulk assignment file that validates every row
  against the hierarchy, scope view, effective dates, and conflict rules, and shall apply all valid
  rows as one governed batch or reject the batch without partial application.
- **Preconditions:** The import format version is supported; the jurisdiction set exists.
- **Trigger:** Initial implementation, restructuring, or a new legal entity roll-up.
- **Inputs:** Batch header, rows of scope type, scope reference, jurisdiction code, basis, priority,
  effective dates.
- **Outcome:** A batch result with accepted and rejected counts; on rejection no assignment is
  written.
- **Rules:** JUR-BR-018, JUR-VAL-015, JUR-CFG-024
- **Acceptance criteria:**
  1. Given a batch of 120 valid assignments across 7 locations, when it is applied, then 120
     assignments are created and the batch result records 120 accepted and 0 rejected.
  2. Given a batch of 120 rows where row 73 has an unknown jurisdiction code, when it is applied,
     then the whole batch is rejected with JUR-E-028 and no assignment is written.
  3. Given a batch that would create two same-priority assignments for `LE-100`, when it is
     validated, then the batch is rejected with JUR-E-022 before any write.

#### JUR-FR-023 — End or reassign an assignment prospectively

- **Priority:** Must
- **Actors:** Legal Entity Controller
- **Statement:** The module shall end an assignment on a stated future date and create its successor
  as a new assignment, leaving prior dates and historical resolution unchanged.
- **Preconditions:** The assignment is `Active` or `Suspended`.
- **Trigger:** Relocation, establishment closure, merger, or correction of a wrong jurisdiction.
- **Inputs:** Assignment, end date, successor assignment details.
- **Outcome:** The old assignment is `Ended` with `ended_at`, the new assignment is `Active`, and no
  date has two resolved jurisdictions for the same scope without a recorded conflict.
- **Rules:** JUR-BR-018, JUR-BR-019
- **Acceptance criteria:**
  1. Given assignment A-1 for `LE-100` to `AE-AJ` effective 2026-01-01 open-ended, when it is ended
     on 2026-05-31 and A-2 to `AE-DU` starts 2026-06-01, then resolution as of 2026-05-31 returns
     `AE-AJ` and as of 2026-06-01 returns `AE-DU`.
  2. Given a request to end an assignment on a past date, when the actor has no correction
     authority, then the module rejects it with JUR-E-015.
  3. Given A-2 starts before A-1 ends, when both are active, then the module creates a blocking
     conflict rather than silently choosing one.

### 3.6 Rule Resolution

#### JUR-FR-024 — Resolve a rule pack by jurisdiction, domain, and date

- **Priority:** Must
- **Actors:** Consumer Module, Regulatory Compliance Administrator
- **Statement:** The module shall resolve, for a stated jurisdiction, domain, and as-of date, the
  single rule-pack version whose effective window contains the date and whose status is resolvable
  for that date, and shall return its entries, hash, and effective window.
- **Preconditions:** The jurisdiction and domain are active; the as-of date is a valid calendar
  date.
- **Trigger:** A consumer calculation, a report, or an audit inquiry.
- **Inputs:** Jurisdiction, domain, as-of date, consumer module and version.
- **Outcome:** A `Resolved` result with one version, or an `Unresolved` result with JUR-E-018.
- **Rules:** JUR-BR-009, JUR-BR-015, JUR-ALG-003
- **Acceptance criteria:**
  1. Given `AE` VAT version `4.0.0` active 2026-01-01 to 2026-10-31 and version `6.0.0` active from
     2026-11-01, when VAT is resolved for `AE` as of 2026-10-31, then `4.0.0` is returned.
  2. Given the same versions, when VAT is resolved as of 2026-11-01, then `6.0.0` is returned.
  3. Given a date with no covering version, when resolution is requested, then the module returns
     `Unresolved` with JUR-E-018 and no entries.

#### JUR-FR-025 — Resolve by scope object and domain

- **Priority:** Must
- **Actors:** Consumer Module, Legal Entity Controller
- **Statement:** The module shall resolve a pack for a legal entity, branch, location, employee,
  customer, supplier, asset, or transaction by first determining the governing jurisdiction from
  assignments and, when none exists, from the object's registration or location data.
- **Preconditions:** The scope object is known to JUR through an external view or a governed import.
- **Trigger:** A payroll run, tax determination, document check, asset depreciation, or invoice
  validation.
- **Inputs:** Scope type, scope reference, domain, as-of date.
- **Outcome:** A `Resolved` result that includes the assignment or derived basis used.
- **Rules:** JUR-BR-017, JUR-ALG-004
- **Acceptance criteria:**
  1. Given `LE-100` with an Active assignment to `AE-AJ`, when PAYROLL is resolved for `LE-100` on
     2026-06-15, then the result names the assignment and jurisdiction `AE-AJ`.
  2. Given `LE-300` with no assignment but registration country `AE` and subdivision `AE-DU`, when
     VAT is resolved, then the result uses derived jurisdiction `AE-DU` and records
     `basis=DERIVED_REGISTRATION`.
  3. Given an unknown scope reference, when resolution is requested, then the module rejects it with
     JUR-E-031.

#### JUR-FR-026 — Apply resolution precedence

- **Priority:** Must
- **Actors:** Consumer Module
- **Statement:** The module shall apply precedence in this order: an explicit assignment for the
  most specific scope in the scope chain, then the next broader assignment, then the jurisdiction
  derived from the object, then the most specific jurisdiction's pack, then its parent, then the
  regional bloc, then the global pack.
- **Preconditions:** At least one assignment or derived jurisdiction exists.
- **Trigger:** Resolution with competing candidates.
- **Inputs:** Scope chain, assignments, jurisdiction path, packs.
- **Outcome:** One selected candidate with a recorded precedence reason.
- **Rules:** JUR-BR-017, JUR-BR-018, JUR-CALC-002, JUR-CALC-003, JUR-ALG-004, JUR-ALG-005
- **Acceptance criteria:**
  1. Given a transaction assignment to `AE-DU` rank 1 priority 50, an employee assignment to
     `AE-AJ` rank 2 priority 1, and a legal-entity assignment to `AE` rank 5 priority 1, when the
     transaction is resolved, then the transaction assignment wins with precedence score 150 against
     201 and 501.
  2. Given no transaction or employee assignment but a location assignment to `AE-DU` and a
     legal-entity assignment to `AE`, when resolved, then the location assignment wins.
  3. Given no assignment and a legal entity registered in `AE-AJ`, when VAT is resolved, then the
     path is `AE-AJ` (no pack) → `AE` (pack `AE-VAT-STANDARD`) and the pack is returned with the
     parent-fallback reason.

#### JUR-FR-027 — Return resolution evidence

- **Priority:** Must
- **Actors:** Consumer Module, Internal Auditor, External Auditor
- **Statement:** The module shall create an immutable resolution record for every resolution that
  states the request, candidates considered, the selected assignment and jurisdiction path, the
  selected version and hash, the overrides applied, the mandatory rules protected, the conflicts or
  warnings, and a recomputable evidence hash.
- **Preconditions:** A resolution request has been received.
- **Trigger:** Every resolution request, successful or not.
- **Inputs:** Request, candidate set, selection, overrides, conflict status.
- **Outcome:** A `ResolutionRecord` exists and is returned by reference or in full to the consumer.
- **Rules:** JUR-BR-020, JUR-CALC-007, JUR-ALG-005
- **Acceptance criteria:**
  1. Given a successful resolution, when it completes, then the record contains at least two
     candidates, the chosen path, the version hash, and an `evidence_hash` that recomputes.
  2. Given a resolution with an applied override, when the record is read, then the override id, its
     source, and its expiry appear in the evidence.
  3. Given a re-resolution of the same request after a pack change, when it completes, then a new
     record exists and `supersedes_resolution_id` references the prior record; the prior record is
     unchanged.

#### JUR-FR-028 — Resolve historical and future dates

- **Priority:** Must
- **Actors:** Consumer Module, Internal Auditor
- **Statement:** The module shall resolve a historical date to the version that was effective then,
  including a `Superseded` or `Retired` version, and shall resolve a future date only to an `Active`
  version or an `Approved` version whose effective window contains that date.
- **Preconditions:** The as-of date is within the jurisdiction's life and the pack's history.
- **Trigger:** Retrospective recalculation, audit replay, or forward planning.
- **Inputs:** As-of date, pack, jurisdiction.
- **Outcome:** A historical or scheduled result marked `historical=true` or `scheduled=true`; an
  impossible date returns JUR-E-018.
- **Rules:** JUR-BR-015, JUR-ALG-003
- **Acceptance criteria:**
  1. Given version `3.0.0` Superseded but effective 2025-01-01 to 2025-12-31, when resolved as of
     2025-06-30, then `3.0.0` is returned with `historical=true`.
  2. Given version `6.0.0` Approved effective 2026-11-01 and the current date 2026-10-01, when
     resolved as of 2026-12-01, then `6.0.0` is returned with `scheduled=true`.
  3. Given a date before the jurisdiction's `effective_from`, when resolved, then the module returns
     `Unresolved` with JUR-E-018.

#### JUR-FR-029 — Reject ambiguous or unresolved resolution

- **Priority:** Must
- **Actors:** Consumer Module
- **Statement:** The module shall refuse to return a pack when two candidates have equal precedence,
  when a blocking conflict exists, when the pack is suspended, or when no pack covers the date, and
  shall state the reason in business terms.
- **Preconditions:** Resolution has been attempted.
- **Trigger:** Ambiguity, conflict, suspension, or missing pack.
- **Inputs:** Candidate evaluation, conflict state, pack status.
- **Outcome:** `Conflicted` with JUR-E-022 or JUR-E-023, or `Unresolved` with JUR-E-018; no partial
  pack is returned as authoritative.
- **Rules:** JUR-BR-018, JUR-BR-021
- **Acceptance criteria:**
  1. Given two Active assignments for `LE-100` to `AE-AJ` and `AE-DU`, both priority 10, imported
     from a legacy register, when resolution is requested for 2026-07-01, then the result is
     `Conflicted` with JUR-E-022 and no version is returned.
  2. Given two active overrides for the same base version, jurisdiction, and rule key, when
     resolution is requested, then the result is `Conflicted` with JUR-E-023.
  3. Given a pack version in status `Suspended` covering the date, when resolution is requested,
     then the result is `Unresolved` with JUR-E-018 and the reason `PACK_SUSPENDED`.

### 3.7 Local Overrides and Mandatory Protection

#### JUR-FR-030 — Create a local override

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Legal Counsel
- **Statement:** The module shall record an override of a base pack version for a more specific
  jurisdiction with the changed entries, justification, legal source, impact summary, approval,
  effective window, and mandatory expiry date.
- **Preconditions:** The base version is `Active` or `Approved`; the override jurisdiction is the
  base jurisdiction or a descendant; the override window is inside the base window.
- **Trigger:** An emirate, municipality, free zone, or local authority imposes a different rule.
- **Inputs:** Base version, jurisdiction, entries, justification, source, impact, effective window.
- **Outcome:** A `RulePackOverride` exists in `Draft`; it has no effect until `Active`.
- **Rules:** JUR-BR-022, JUR-BR-023, JUR-VAL-016
- **Acceptance criteria:**
  1. Given base `AE-PAYROLL-STANDARD` version `2.0.0` effective 2026-01-01 to 2026-12-31 and
     jurisdiction `AE-AJ-FZ-AFZ`, when an override effective 2026-03-01 to 2026-12-31 is created,
     then the override exists in `Draft` with a 306-day window.
  2. Given an override window ending 2027-06-30 against a base ending 2026-12-31, when it is
     submitted, then the module rejects it with JUR-E-020.
  3. Given an override with no justification or no source, when it is submitted, then the module
     rejects it with JUR-E-020.

#### JUR-FR-031 — Protect mandatory rules from override

- **Priority:** Must
- **Actors:** Legal Counsel, Regulatory Compliance Administrator
- **Statement:** The module shall prevent a descendant override from replacing a mandatory rule with
  a value that violates the rule's `EXACT`, `MINIMUM`, or `MAXIMUM` constraint, and shall require a
  new base pack version, approved at the mandatory level, to change a country or bloc mandatory
  value.
- **Preconditions:** The base version contains at least one mandatory entry; an override is being
  prepared.
- **Trigger:** Override submission or resolution with overrides.
- **Inputs:** Base entry, mandatory level, constraint direction, override value.
- **Outcome:** The override is rejected or the mandatory entry remains protected; the resolution
  evidence lists the protected rule.
- **Rules:** JUR-BR-024, JUR-CALC-004, JUR-ALG-006
- **Acceptance criteria:**
  1. Given base `WPS_DEADLINE_DAY` value `1`, mandatory level `COUNTRY`, direction `MAXIMUM`, when
     an Ajman free-zone override proposes `5`, then the module rejects it with JUR-E-019.
  2. Given base `EOSB_MIN_SERVICE_MONTHS` value `12`, direction `MINIMUM`, when a free-zone override
     proposes `6`, then the module rejects it with JUR-E-019.
  3. Given base `VAT_STANDARD_RATE` value `5.00`, direction `EXACT`, when an override proposes
     `5.00`, then the value is unchanged, the override records no effective change for that key, and
     a warning is returned rather than a false local variation.

#### JUR-FR-032 — Expire an override and fall back

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator
- **Statement:** The module shall expire an override on its `effective_to` date, stop applying it
  from the next day, and return the base pack value from that date while retaining the override and
  its evidence.
- **Preconditions:** The override is `Active`.
- **Trigger:** Expiry date reached or early withdrawal approved.
- **Inputs:** Override, expiry date.
- **Outcome:** Status `Expired` or `Retired`; resolution after expiry returns the base value; a
  change notice is published.
- **Rules:** JUR-BR-022, JUR-BR-023
- **Acceptance criteria:**
  1. Given override effective 2026-03-01 to 2026-12-31, when PAYROLL is resolved on 2026-12-31,
     then the override applies; when resolved on 2027-01-01, then the base value applies.
  2. Given an override retired early effective 2026-09-30, when resolved on 2026-10-01, then the
     override is not applied and the evidence records `OVERRIDE_RETIRED`.
  3. Given a resolution after expiry, when the evidence is read, then the expired override is listed
     as considered and excluded, not omitted.

### 3.8 Lifecycle, Rollout, and Rollback

#### JUR-FR-033 — Progress a pack version through its lifecycle

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Legal Counsel
- **Statement:** The module shall permit only the transitions defined for a pack version — `Draft` to
  `InReview`, `InReview` to `Draft` or `Approved`, `Approved` to `Active` or `Retired`, `Active` to
  `Suspended` or `Superseded`, `Suspended` to `Active`, `Superseded`, or `Retired`, and `Superseded`
  to `Retired` — and shall reject any other transition.
- **Preconditions:** The version exists.
- **Trigger:** Submit, return, approve, activate, suspend, reinstate, supersede, or retire.
- **Inputs:** Version, target status, reason where required.
- **Outcome:** The version reaches the target status with the transition evidence recorded.
- **Rules:** JUR-BR-009, JUR-BR-011, JUR-SM-002
- **Acceptance criteria:**
  1. Given a `Draft` version, when it is submitted, then it becomes `InReview`; when approved, then
     `Approved`; when activated, then `Active`.
  2. Given a `Draft` version, when an actor attempts to activate it directly, then the module rejects
     the transition with JUR-E-025.
  3. Given an `Active` version, when it is superseded by a successor effective 2026-11-01, then its
     `effective_to` becomes 2026-10-31 and its status becomes `Superseded` on that date.

#### JUR-FR-034 — Validate in sandbox without production effect

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Implementation Consultant
- **Statement:** The module shall resolve a pack version, override, or assignment in a `SANDBOX`
  environment without changing any production resolution, and shall retain sandbox evidence for the
  configured retention period.
- **Preconditions:** The candidate version or override is `Approved` or `Draft` as permitted for
  sandbox use; the actor holds the sandbox capability.
- **Trigger:** Pre-activation validation or consumer acceptance testing.
- **Inputs:** Candidate content, test scope, as-of date, consumer version.
- **Outcome:** Sandbox resolution results and evidence; production records unchanged.
- **Rules:** JUR-BR-025, JUR-CFG-014
- **Acceptance criteria:**
  1. Given a `Draft` version `6.0.0`, when it is resolved in `SANDBOX` for `AE` as of 2026-11-01,
     then sandbox returns `6.0.0` and a production resolution for the same date still returns `4.0.0`.
  2. Given a sandbox run that changes a mandatory rule, when the run completes, then the sandbox
     result lists the mandatory breach and no production value changes.
  3. Given sandbox evidence older than 90 days, when the retention job runs, then the evidence is
     purged and the production audit trail is unaffected.

#### JUR-FR-035 — Activate a canary and roll back

- **Priority:** Must
- **Actors:** Global Process Owner, Regulatory Compliance Administrator
- **Statement:** The module shall activate a pack version for a limited canary set of legal entities
  or locations, keep non-target scopes on the prior version, and roll back the canary to the prior
  version without deleting the canary evidence.
- **Preconditions:** The version is `Approved`; the prior Active version is identified; approvals are
  recorded.
- **Trigger:** Controlled rollout of a new version.
- **Inputs:** Version, canary targets, effective date, rollback target, monitoring window.
- **Outcome:** Target scopes resolve to the new version; non-target scopes resolve to the prior
  version; rollback restores the prior version and records the reason.
- **Rules:** JUR-BR-025, JUR-SM-005, JUR-ALG-010
- **Acceptance criteria:**
  1. Given active version `4.0.0` and approved version `6.0.0`, when a canary is activated for
     `LE-100` and `LE-101` effective 2026-11-01, then resolution for `LE-100` returns `6.0.0` and
     resolution for `LE-200` returns `4.0.0`.
  2. Given a canary targeting 2 legal entities when the configured maximum is 5, when activation is
     attempted, then it is accepted; when 6 targets are proposed, then the module rejects it with
     JUR-E-025.
  3. Given a canary rolled back on 2026-11-08, when resolution for `LE-100` is requested on
     2026-11-09, then it returns `4.0.0` and the evidence names the rollback activation.

#### JUR-FR-036 — React to an effective-date change

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Legal Counsel
- **Statement:** The module shall support a regulator-driven change of effective date by creating a
  new version, truncating the predecessor's effective end to the day before the new start, retiring
  any approved successor that is displaced, and reporting the impact before activation.
- **Preconditions:** A version is `Active` and a later version is `Approved` or planned.
- **Trigger:** A legal instrument changes the commencement date.
- **Inputs:** New effective date, new version content, affected pack, legal source.
- **Outcome:** Exactly one version is resolvable on each date; the predecessor's window is shortened;
  the displaced version is retired with a reason; the impact report lists affected scopes.
- **Rules:** JUR-BR-009, JUR-BR-015, JUR-CALC-001, JUR-ALG-009
- **Acceptance criteria:**
  1. Given `4.0.0` active 2026-01-01 to 2026-12-31 and `5.0.0` approved from 2027-01-01, when the
     regulator's new date is 2026-11-01, then `4.0.0` is truncated to 2026-10-31 (304 days), new
     `6.0.0` starts 2026-11-01, and `5.0.0` is retired before activation.
  2. Given the changed windows, when resolving as of 2026-10-31 and 2026-11-01, then the results are
     `4.0.0` and `6.0.0` respectively; 304 days plus 61 days equals the original 365-day year.
  3. Given 3 affected legal entities, 7 locations, and 2 active assignments, when impact is run
     before activation, then the report lists those scopes and identifies the consumer modules that
     must recalculate from 2026-11-01.

### 3.9 Governance, Audit, and Retention

#### JUR-FR-037 — Enforce segregation of duties

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Legal Counsel, Global Process Owner
- **Statement:** The module shall prevent one actor from performing two incompatible steps on the
  same governed object — authoring and legally reviewing a pack version, reviewing and approving it,
  approving and activating it, requesting and approving an override, and maintaining an assignment
  and resolving its conflict — unless a dual-control exception is recorded under §9.2.
- **Preconditions:** The actor is about to perform a governed step.
- **Trigger:** Submit, review, approve, activate, override, or conflict resolution.
- **Inputs:** Actor, role, object, prior steps.
- **Outcome:** The step is accepted only when the actor did not perform the incompatible prior step;
  otherwise JUR-E-015.
- **Rules:** JUR-BR-026, JUR-SOD-001 to JUR-SOD-006
- **Acceptance criteria:**
  1. Given actor A authored version `4.0.0`, when actor A attempts to record the legal review, then
     the module rejects it with JUR-E-015.
  2. Given actor B reviewed version `4.0.0`, when actor B attempts to approve it, then the module
     rejects it with JUR-E-015.
  3. Given actor C approved version `4.0.0`, when actor C attempts to activate it, then the module
     rejects it with JUR-E-015 unless a recorded dual-control exception names a second approver.

#### JUR-FR-038 — Record audit trail and publish change notices

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Internal Auditor
- **Statement:** The module shall record an immutable audit entry for every creation, change,
  approval, activation, suspension, supersession, retirement, override, assignment, conflict
  resolution, and resolution request, and shall publish a change notice for material changes with
  the affected scopes and effective date.
- **Preconditions:** A governed change is committed.
- **Trigger:** Any governed state change.
- **Inputs:** Actor, role, action, object, before and after summary, reason, timestamp, source.
- **Outcome:** An audit entry and, for material changes, a `Published` change notice; consumers can
  acknowledge within the configured period.
- **Rules:** JUR-BR-027, JUR-CFG-025
- **Acceptance criteria:**
  1. Given a version activation, when it commits, then an audit entry exists with actor, role,
     before status `Approved`, after status `Active`, and the effective date.
  2. Given a material change effective 2026-11-01, when the notice is published on 2026-10-01, then
     affected scopes are listed and acknowledgement is due within 10 days.
  3. Given an audit entry, when an actor attempts to edit or delete it, then the module rejects the
     change with JUR-E-016.

#### JUR-FR-039 — Apply retention and legal hold

- **Priority:** Must
- **Actors:** Legal Counsel, Internal Auditor
- **Statement:** The module shall retain jurisdictions, pack versions, sources, reviews, overrides,
  assignments, conflicts, and resolution records for the configured retention period, and shall
  prevent deletion or retirement of an object under an Active legal hold.
- **Preconditions:** The object exists; the retention clock has started.
- **Trigger:** Retention expiry, legal hold placement or release, or a deletion request.
- **Inputs:** Object, hold reason, legal basis, authority, release evidence.
- **Outcome:** Retained objects remain readable; a held object cannot be retired or purged; release
  is recorded with a different actor.
- **Rules:** JUR-BR-028, JUR-CFG-022, JUR-CFG-023
- **Acceptance criteria:**
  1. Given a resolution record created 2026-12-07 and a 10-year retention, when 2036-12-06 is
     reached, then the record is not purged before 2036-12-07.
  2. Given an Active hold on version `4.0.0`, when retirement is attempted, then the module rejects
     it with JUR-E-026.
  3. Given a hold placed by actor A, when actor A attempts to release it, then the module rejects the
     release with JUR-E-015.

### 3.10 Reporting, Import/Export, and Standalone Operation

#### JUR-FR-040 — Produce the jurisdiction and pack registers

- **Priority:** Must
- **Actors:** Regulatory Compliance Administrator, Legal Entity Controller, Internal Auditor
- **Statement:** The module shall produce the jurisdiction map, authority directory, assignment
  register, rule-pack inventory, version history, effective-date calendar, and override register
  from the same governed records used by resolution.
- **Preconditions:** The records exist.
- **Trigger:** Scheduled reporting, audit request, or on-demand inquiry.
- **Inputs:** Report parameters: jurisdiction, domain, scope, date range, status.
- **Outcome:** Reports with grain, parameters, columns, totals, and drill-down to the governed
  object, as defined in §8.
- **Rules:** JUR-BR-029
- **Acceptance criteria:**
  1. Given active packs in 4 domains and 6 jurisdictions, when the inventory report is run, then it
     returns one row per pack with current version, status, effective window, and hash.
  2. Given a report parameter for a future date, when the effective-date calendar is run, then it
     lists scheduled activations and expiries, including version `6.0.0` starting 2026-11-01.
  3. Given a report row, when drilled down, then the underlying governed object and its audit trail
     are reachable.

#### JUR-FR-041 — Produce conflict, gap, and impact reports

- **Priority:** Must
- **Actors:** Global Process Owner, Regulatory Compliance Administrator, Internal Auditor
- **Statement:** The module shall report blocking and warning conflicts, unassigned scopes, pack
  window gaps, mandatory-rule protection events, expired aliases, expiring legal reviews, and the
  impact of a proposed activation on legal entities, locations, employees, assets, and consumers.
- **Preconditions:** The relevant records exist.
- **Trigger:** Scheduled scan, pre-activation check, or audit inquiry.
- **Inputs:** Date range, jurisdiction, domain, severity.
- **Outcome:** An actionable report; blocking items prevent production resolution until resolved.
- **Rules:** JUR-BR-018, JUR-BR-021, JUR-ALG-007, JUR-ALG-009
- **Acceptance criteria:**
  1. Given the 214-day assignment overlap for `LE-200`, when the conflict report is run, then one
     Blocking row shows both assignments, the overlap dates, and the required correction.
  2. Given an active legal entity with no assignment, when the unassigned-scope report is run, then
     the entity appears with its registration country and the suggested assignment.
  3. Given proposed version `6.0.0`, when impact is run, then the report lists 3 legal entities,
     7 locations, and 2 active assignments, and separates consumers that must recalculate.

#### JUR-FR-042 — Import and export rule packs manually

- **Priority:** Should
- **Actors:** Implementation Consultant, Regulatory Compliance Administrator
- **Statement:** The module shall export a pack version with its entries, sources, review, and hash
  in a governed format, and shall import a pack manifest for standalone operation, validating format
  version, identity, hashes, dates, and references before creating a `Draft` version.
- **Preconditions:** The actor holds the import/export capability; the format version is supported.
- **Trigger:** No provider interface is available, a pack must be moved between environments, or an
  audit requests an export.
- **Inputs:** Export selection or import file.
- **Outcome:** An import creates `Draft` content that must still be reviewed and approved; an export
  is a faithful, hash-verifiable copy.
- **Rules:** JUR-BR-030, JUR-VAL-017, JUR-CFG-024
- **Acceptance criteria:**
  1. Given an approved version `4.0.0`, when it is exported, then the export contains the canonical
     payload and hash `2ccab2b5…b8853b8f` and re-import into a clean registry reproduces the same hash.
  2. Given an import file with a pack key that already exists, when imported, then the module creates
     a new version only if the version number is new; otherwise it rejects the import with JUR-E-010.
  3. Given an import file with 501 rows when the configured batch maximum is 500, when imported, then
     the module rejects the file with JUR-E-028 and writes nothing.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| JUR-BR-001 | A canonical jurisdiction code is unique across overlapping effective windows and is never reused after retirement. | All jurisdictions | Entry and activation | JUR-E-001 |
| JUR-BR-002 | A jurisdiction level has one of the permitted parent levels, and the parent rank is strictly lower. | All jurisdictions | Entry and activation | JUR-E-002 |
| JUR-BR-003 | A jurisdiction's effective window is fully inside its parent's window. | All jurisdictions | Entry and activation | JUR-E-004 |
| JUR-BR-004 | The parent chain contains no cycle and terminates at one `GLOBAL` node. | All jurisdictions | Entry and continuous | JUR-E-003 |
| JUR-BR-005 | An alias resolves to one jurisdiction; its normalized value is unique against canonical codes and aliases for overlapping windows. | All aliases | Entry and resolution | JUR-E-005, JUR-E-006 |
| JUR-BR-006 | Jurisdiction attributes and authorities are effective-dated; a change is a new window, not an overwrite. | All attributes and authorities | Entry | JUR-E-008 |
| JUR-BR-007 | A jurisdiction has at most one Active authority of a type in an effective window. | All authorities | Entry | JUR-E-009 |
| JUR-BR-008 | A pack has one domain, one jurisdiction, one globally unique pack key, and one default flag. | All packs | Entry | JUR-E-010 |
| JUR-BR-009 | For any pack, date, and resolution target, at most one version is resolvable; canary targets resolve the new version while other targets resolve the prior version. | All versions | Approval, activation, resolution | JUR-E-011 |
| JUR-BR-010 | Only an `Active` domain accepts a new pack. | All packs | Entry | JUR-E-027 |
| JUR-BR-011 | A pack version is editable only in `Draft`; sealed content never changes. | All versions | Continuous | JUR-E-016 |
| JUR-BR-012 | Every rule entry has a source; every mandatory entry has a source at or above its mandatory level. | All entries | Submission | JUR-E-013 |
| JUR-BR-013 | An approved version is sealed with a recomputable content hash. | All versions | Approval, activation, resolution | JUR-E-024 |
| JUR-BR-014 | A version is activated only for consumer versions inside its declared compatibility range. | All versions | Activation and resolution | JUR-E-017 |
| JUR-BR-015 | A historical resolution returns the version effective on the as-of date, including `Superseded` and `Retired` versions. | All versions | Resolution | JUR-E-018 |
| JUR-BR-016 | A version is activated only with a Current, independent legal review that covers its mandatory entries. | All versions | Approval and activation | JUR-E-014 |
| JUR-BR-017 | An explicit assignment takes precedence over a derived jurisdiction; a more specific scope takes precedence over a broader scope. | All assignments | Resolution | JUR-E-023 |
| JUR-BR-018 | Assignments with the same scope, same priority, and overlapping windows are a blocking conflict. | All assignments | Entry and resolution | JUR-E-022 |
| JUR-BR-019 | Ending or retiring an assignment never changes dates before the effective end date. | All assignments | Entry | JUR-E-015 |
| JUR-BR-020 | Resolution evidence is immutable and records candidates, path, overrides, protection, and hashes. | All resolutions | Resolution | JUR-E-024 |
| JUR-BR-021 | A suspension, unresolved domain, or missing pack blocks resolution; the module never returns a substitute pack silently. | All resolutions | Resolution | JUR-E-018 |
| JUR-BR-022 | An override has a justification, a source, an approval, an impact summary, and a mandatory expiry date. | All overrides | Submission and activation | JUR-E-020 |
| JUR-BR-023 | An override is bound to one base version and window and is not applied to a successor until re-approved. | All overrides | Resolution | JUR-E-021 |
| JUR-BR-024 | A descendant override never weakens a mandatory rule beyond its constraint direction; a country mandatory value changes only through a new country pack version. | All overrides | Submission and resolution | JUR-E-019 |
| JUR-BR-025 | Sandbox and canary activations never change non-target production scopes, and rollback never deletes evidence. | All activations | Activation and rollback | JUR-E-025 |
| JUR-BR-026 | Incompatible duties on the same object are performed by different actors unless a dual-control exception is recorded. | All governed objects | Every approval step | JUR-E-015 |
| JUR-BR-027 | Every governed change produces an audit entry; material changes produce a change notice. | All governed objects | Continuous | JUR-E-016 |
| JUR-BR-028 | Retention and legal hold prevent deletion, retirement, or purge of evidence. | All retained objects | Retention and retirement | JUR-E-026 |
| JUR-BR-029 | Reports and inquiries read the same governed records used by resolution; no parallel reporting copy exists. | All reports | On demand | — |
| JUR-BR-030 | Export and import preserve identity, effective dates, sources, review evidence, and hash. | All packs | Import and export | JUR-E-028 |

### 4.2 Calculation Rules

JUR's calculations are date, precedence, constraint, version, and hash calculations. The module owns
no monetary calculation. When a rule entry is of type `MONEY` or `RATE`, JUR stores and returns the
exact decimal string and its currency or unit; it never converts, rounds, triangulates, or aggregates
it. *(Shared money and rate convention, locally restated: rates are quoted as 1 unit of `from` =
rate units of `to`; amounts are decimal strings; JUR performs neither operation.)*

#### JUR-CALC-001 — Effective window and inclusive day count

- **Inputs:** `effective_from` (date), `effective_to` (date or null), `as_of` (date).
- **Formula:**
  - Window is valid iff `effective_from <= effective_to`, treating null `effective_to` as
    `9999-12-31`.
  - Window contains `as_of` iff `effective_from <= as_of <= effective_to`.
  - Inclusive length in days = `effective_to - effective_from + 1`.
- **Rounding:** None; dates are calendar dates.
- **Sign convention:** Not applicable.
- **Edge cases:** A window of one day has length 1. A leap day is counted normally. A null end is
  open-ended. A child window must be contained in the parent window, not merely overlap it.
- **Worked example:** `4.0.0` effective 2026-01-01 to 2026-12-31 has length
  `2026-12-31 - 2026-01-01 + 1 = 365` days. Truncated to 2026-10-31 it has
  `2026-10-31 - 2026-01-01 + 1 = 304` days. `6.0.0` effective 2026-11-01 to open covers 2026-11-01
  to 2026-12-31 = `61` days. `304 + 61 = 365`. As of 2026-10-31, `4.0.0` contains the date; as of
  2026-11-01, it does not.

#### JUR-CALC-002 — Jurisdiction specificity score

- **Inputs:** `level_rank`, `depth_from_global`.
- **Formula:** `specificity_score = (10 * level_rank) + depth_from_global`.
- **Level ranks:** `GLOBAL` 0, `REGIONAL_BLOC` 1, `COUNTRY` 2, `SUBDIVISION` 3, `MUNICIPALITY` 4,
  `FREE_ZONE` 4, `CUSTOM_LOCAL` 5.
- **Rounding:** None; integer.
- **Edge cases:** Two sibling nodes at the same level and depth may share a score; they cannot both
  appear on one parent path. A free zone under a municipality has a higher depth and therefore a
  higher score than the municipality.
- **Worked example:** `GLOBAL` 0; `GCC` `(10*1)+1 = 11`; `AE` `(10*2)+2 = 22`; `AE-AJ`
  `(10*3)+3 = 33`; `AE-AJ-FZ-AFZ` `(10*4)+4 = 44`. A free zone under `AE-AJ-MUN-AJM` at depth 5
  scores `45`.

#### JUR-CALC-003 — Assignment precedence score

- **Inputs:** `scope_rank`, `priority`.
- **Formula:** `precedence_score = (100 * scope_rank) + priority`; the lowest score wins.
- **Scope ranks:** `TRANSACTION` 1, `EMPLOYEE`/`CUSTOMER`/`SUPPLIER`/`ASSET` 2, `LOCATION` 3,
  `BRANCH` 4, `LEGAL_ENTITY` 5.
- **Rounding:** None; integer.
- **Edge cases:** A lower-priority-number assignment at a broader scope never beats a narrower scope,
  because the scope rank dominates. Two assignments with the same score are ambiguous and produce
  JUR-E-023.
- **Worked example:** A transaction assignment to `AE-DU` with priority 50 scores `150`; an employee
  assignment to `AE-AJ` with priority 1 scores `201`; a legal-entity assignment to `AE` with
  priority 1 scores `501`. The transaction assignment wins.

#### JUR-CALC-004 — Mandatory constraint check

- **Inputs:** Base value `b`, override value `o`, `constraint_direction`, `unit`.
- **Formula:**
  - `EXACT`: allowed iff `o = b`.
  - `MINIMUM`: allowed iff `o >= b`.
  - `MAXIMUM`: allowed iff `o <= b`.
  - `NONE`: allowed.
- **Comparison:** Numeric comparison for `DECIMAL`, `INTEGER`, `RATE`, and `MONEY` when the unit is
  identical; otherwise string comparison for `EXACT`, and rejection for ordered directions.
- **Rounding:** None; the compared strings are exact. JUR does not round the override to the base
  scale.
- **Sign convention:** Values are non-negative unless the rule entry declares a signed unit.
- **Edge cases:** A missing override value, a unit change, or an override of a different value type is
  a mandatory breach. An `EXACT` override equal to the base value is a no-op, not a variation.
- **Worked example:** Base `WPS_DEADLINE_DAY = 1`, direction `MAXIMUM`, override `5`: `5 <= 1` is
  false → JUR-E-019. Base `EOSB_MIN_SERVICE_MONTHS = 12`, direction `MINIMUM`, override `6`:
  `6 >= 12` is false → JUR-E-019. Base `VAT_STANDARD_RATE = 5.00`, direction `EXACT`, override
  `5.00`: equal → allowed as a no-op with a warning.

#### JUR-CALC-005 — Semantic version compatibility

- **Inputs:** `consumer_version`, `min_consumer_version`, `max_consumer_version`, each
  `MAJOR.MINOR.PATCH`.
- **Formula:** Parse each into three integers. Compatible iff
  `min <= consumer <= max` under lexicographic numeric comparison of `(MAJOR, MINOR, PATCH)`.
- **Rounding:** None.
- **Edge cases:** A missing patch is treated as `0`. A pre-release suffix is not used by this
  specification; the business version is the released triple. A `max` equal to `4.0.0` does not
  accept `4.0.1`.
- **Worked example:** Consumer `3.4.0`, min `3.2.0`, max `4.0.0`: `3.2.0 <= 3.4.0 <= 4.0.0` →
  compatible. Consumer `4.1.0`: `4.1.0 > 4.0.0` → incompatible JUR-E-017. Consumer `3.1.9`:
  `3.1.9 < 3.2.0` → incompatible.

#### JUR-CALC-006 — Pack content hash

- **Inputs:** Pack key, version number, domain code, jurisdiction code, effective start date, ordered
  rule entries, source identifiers, canonicalization version.
- **Formula:** Build a canonical JSON object with keys sorted lexicographically; no insignificant
  whitespace; UTF-8; arrays in the defined order; `entries` sorted by `rule_key`; optional null
  fields omitted; decimal strings normalized to a dot decimal separator with no exponent and no
  leading plus sign. Hash the UTF-8 bytes with SHA-256 and render 64 lowercase hexadecimal
  characters.
- **Canonical object fields:** `domain_code`, `effective_from`, `entries` (each with
  `constraint_direction`, `mandatory_level`, `rule_key`, `value`, `value_type`; `unit` only when
  present), `jurisdiction_code`, `pack_key`, `source_ids` sorted, `version`.
- **Rounding:** None; the hash is over exact strings.
- **Edge cases:** Adding an entry, changing a value, changing a source, changing `effective_from`, or
  reordering entries by `rule_key` in a way that changes the canonical array changes the hash.
  Shortening `effective_to` is a governed supersession event, not a content edit, so it does not
  change the content hash; the original start date and content remain sealed. Changing status,
  approver, or review does not change the content hash because those are evidence fields, not
  content.
- **Worked example:** The canonical payload below, with three entries, hashes to
  `2ccab2b536dbeebbdb52cd33bce6545d82e78a648dd1fd37cf57c016b8853b8f`. Changing
  `VAT_STANDARD_RATE` from `5.00` to `5.50` produces
  `45a4f6ec314f881bbedaabe1b0463982e935bb992cf42ae377c1527ece1cdc6f`, so verification fails with
  JUR-E-024.

```json
{"domain_code":"VAT","effective_from":"2026-01-01","entries":[{"constraint_direction":"NONE","mandatory_level":"NONE","rule_key":"VAT_INVOICE_LANGUAGE","value":"AR,EN","value_type":"LIST"},{"constraint_direction":"NONE","mandatory_level":"NONE","rule_key":"VAT_RETURN_DUE_DAY","value":"28","value_type":"INTEGER"},{"constraint_direction":"EXACT","mandatory_level":"COUNTRY","rule_key":"VAT_STANDARD_RATE","value":"5.00","value_type":"RATE"}],"jurisdiction_code":"AE","pack_key":"AE-VAT-STANDARD","source_ids":["SRC-AE-VAT-2017"],"version":"4.0.0"}
```

#### JUR-CALC-007 — Resolution evidence hash

- **Inputs:** Request id, consumer module and version, domain, as-of date, scope type and reference,
  selected jurisdiction code, selected version and content hash, ordered resolution path, ordered
  candidate identifiers, ordered applied override identifiers, ordered protected rule keys, status.
- **Formula:** Canonical JSON as in JUR-CALC-006, with arrays sorted ascending by their string value;
  SHA-256 over the UTF-8 bytes; 64 lowercase hexadecimal characters.
- **Rounding:** None.
- **Edge cases:** A resolution that returns no pack still has an evidence hash covering the candidates
  and the unresolved reason. A re-resolution is a new record with a new hash; the prior hash does not
  change.
- **Worked example:** A resolution for `LE-100`, domain `PAYROLL`, as of 2026-11-01, selecting
  `AE-PAYROLL-STANDARD` `2.0.0` with content hash `H`, path `ASSIGNMENT:LE-100:AE-AJ` →
  `JURISDICTION:AE-AJ:PACK:2.0.0`, no overrides, protected keys `[WPS_DEADLINE_DAY]`, status
  `Resolved`, hashes to a single value `E`; changing the as-of date to 2026-11-02 produces a
  different `E` even when the same version is selected.

### 4.3 Validation Rules

| ID | Validation | Applied to | Failure |
|---|---|---|---|
| JUR-VAL-001 | Canonical code matches the pattern for its level: two uppercase letters for `COUNTRY`, `CC-XX` for `SUBDIVISION`, `GLOBAL` for the root, and an uppercase local pattern for other levels. | Jurisdiction | JUR-E-001 |
| JUR-VAL-002 | ISO 3166-1 code is exactly two uppercase letters and is a published country code. | Jurisdiction | JUR-E-007 |
| JUR-VAL-003 | ISO 3166-2 code has the country prefix and belongs to the same country as the parent. | Jurisdiction | JUR-E-007 |
| JUR-VAL-004 | Attribute value conforms to its type: ISO 4217 currency, ISO 639-1 language, IANA time zone, defined calendar or legal-system enumeration, ISO weekday, or `MM-DD`. | Attribute | JUR-E-008 |
| JUR-VAL-005 | Attribute and authority windows are inside the jurisdiction window and do not overlap another Active value of the same type. | Attribute, Authority | JUR-E-008, JUR-E-009 |
| JUR-VAL-006 | Authority type is one of the defined values and an Active authority of that type does not already cover the window. | Authority | JUR-E-009 |
| JUR-VAL-007 | Domain code is uppercase, unique, and has at least one owner and consumer. | RuleDomain | JUR-E-010 |
| JUR-VAL-008 | Pack key is unique, uppercase, and begins with the jurisdiction code or a registered alias. | RulePack | JUR-E-010 |
| JUR-VAL-009 | Version number is semantic, unique in the pack, and its window is valid and inside the jurisdiction window. | RulePackVersion | JUR-E-012 |
| JUR-VAL-010 | Rule key is uppercase, unique in the version, and its value conforms to its declared type and unit. | RuleEntry | JUR-E-013 |
| JUR-VAL-011 | A mandatory entry has a source at or above its mandatory level and a constraint direction other than `NONE`. | RuleEntry | JUR-E-013 |
| JUR-VAL-012 | Source publication date is on or before retrieval date; a Withdrawn source is not cited by a new version. | RulePackSource | JUR-E-013 |
| JUR-VAL-013 | Review date is on or before validity end; reviewer is independent; the review covers all mandatory entries. | LegalReview | JUR-E-014, JUR-E-015 |
| JUR-VAL-014 | Assignment scope type is one of the defined values, priority is 1–99, and the jurisdiction is Active for the window. | JurisdictionAssignment | JUR-E-029, JUR-E-030 |
| JUR-VAL-015 | Bulk import header, row count, format version, and every row reference are valid; the batch is all-or-nothing. | Import batch | JUR-E-028 |
| JUR-VAL-016 | Override window is inside the base version window, expiry is present, and source, justification, impact, and approval are present for approval. | RulePackOverride | JUR-E-020 |
| JUR-VAL-017 | Import or export format version is supported and the canonical hash recomputes. | Import/export | JUR-E-028 |
| JUR-VAL-018 | An activation targets an Approved version, names a valid rollback target, and respects the canary maximum. | RulePackActivation | JUR-E-025 |
| JUR-VAL-019 | Conflict resolution names the correction and the effective date; accepted risk names the approver and the legal basis. | JurisdictionConflict | JUR-E-022 |
| JUR-VAL-020 | A retention hold has a reason, a placed-at timestamp, and a releaser different from the placer. | RetentionHold | JUR-E-026 |

### 4.4 Error Catalog

Errors are business conditions, not technical messages. Recovery is stated in business terms.

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| JUR-E-001 | Duplicate or reused canonical jurisdiction code | "This jurisdiction code already exists or was retired; codes are never reused." | Choose a new code or open the existing jurisdiction. |
| JUR-E-002 | Invalid hierarchy level or parent level | "A node of this level cannot be placed under that parent." | Select a permitted parent level from the hierarchy rules. |
| JUR-E-003 | Hierarchy cycle | "This parent would create a circular jurisdiction hierarchy." | Choose a parent outside the node's own subtree. |
| JUR-E-004 | Child or dependent window outside its parent | "The effective dates are outside the parent jurisdiction's effective dates." | Shorten the window or extend the parent with a new governing record. |
| JUR-E-005 | Alias collision or duplicate alias | "This alias resolves to more than one jurisdiction for the same period." | End the overlapping alias or choose a different alias. |
| JUR-E-006 | Unknown or expired alias | "The code is not recognized for this date; it may have been replaced." | Use the successor alias shown in the message. |
| JUR-E-007 | Invalid or mismatched ISO 3166 code | "The country or subdivision code is not valid for this jurisdiction." | Correct the code against the published ISO 3166 list. |
| JUR-E-008 | Missing or invalid required attribute | "A required jurisdiction attribute is missing or invalid." | Record the attribute with an effective date and source. |
| JUR-E-009 | Duplicate Active authority type | "An active authority of this type already covers this period." | End the prior authority or record a new window. |
| JUR-E-010 | Duplicate governed key or pack identity | "This domain, pack, or pack identity already exists." | Open the existing record or choose a new key. |
| JUR-E-011 | Overlapping effective windows for a singleton object | "Another active record already covers part of this period." | End the prior record the day before the new start, or change the dates. |
| JUR-E-012 | Invalid effective window | "The end date is before the start date." | Correct the dates. |
| JUR-E-013 | Missing or invalid source or pack content | "The content is incomplete or its source is missing, withdrawn, or inconsistent." | Add a valid source and correct the entry. |
| JUR-E-014 | Missing, rejected, withdrawn, or expired legal review | "A current independent legal review is required before this version can be used." | Record or renew the review. |
| JUR-E-015 | Segregation-of-duties or authority violation | "The same actor cannot perform both steps, or the actor lacks the required role." | Assign a different actor or record an approved dual-control exception. |
| JUR-E-016 | Edit or deletion of sealed or audit content | "Approved content and audit evidence are immutable." | Create a new version or a correcting record. |
| JUR-E-017 | Incompatible consumer version or missing companion pack | "This pack version is not compatible with the requesting consumer version or its companion packs." | Upgrade the consumer, select a compatible version, or publish the missing pack. |
| JUR-E-018 | No resolvable rule pack | "No effective rule pack covers this jurisdiction, domain, and date." | Publish and activate a pack, correct the date, or correct the jurisdiction. |
| JUR-E-019 | Mandatory rule override blocked | "This local value would weaken a mandatory country, bloc, or global rule." | Remove the change or raise a new base pack version at the mandatory level. |
| JUR-E-020 | Incomplete or invalid override | "The override needs a source, justification, impact, approval, expiry, and a window inside the base version." | Complete the missing evidence or correct the window. |
| JUR-E-021 | Override does not match the base version | "This override belongs to a different or superseded base version." | Rebase and re-approve the override on the current base. |
| JUR-E-022 | Blocking assignment or override conflict | "Two active records claim the same scope for the same period at the same priority." | End one record, change its priority, or resolve the conflict with evidence. |
| JUR-E-023 | Ambiguous resolution with equal precedence | "Two candidates have equal precedence; the module cannot choose safely." | Correct the assignments or overrides so one is more specific. |
| JUR-E-024 | Content or evidence hash mismatch | "The sealed content does not match its recorded hash." | Restore the sealed content; never edit it in place. |
| JUR-E-025 | Invalid activation, transition, or rollback | "This lifecycle step is not permitted, or the target or rollback version is invalid." | Follow the permitted transition and choose a valid target. |
| JUR-E-026 | Retirement, deletion, or purge blocked | "The record is referenced by history or protected by a legal hold." | Retain the record; release the hold only with authority. |
| JUR-E-027 | Unsupported or inactive rule domain | "The domain is not active or does not exist." | Activate the domain or correct the domain code. |
| JUR-E-028 | Import or export rejected | "The batch or file is invalid, exceeds the limit, or contains an unknown reference; nothing was written." | Correct the file and resubmit. |
| JUR-E-029 | Assignment jurisdiction not active for the window | "The jurisdiction is not active for the whole assignment period." | Change the dates or activate the jurisdiction. |
| JUR-E-030 | Transaction assignment not permitted | "Transaction-level jurisdiction assignment is disabled by policy." | Use the legal-entity, location, or object assignment. |
| JUR-E-031 | Unknown or invalid scope reference | "The scope object is not known to the jurisdiction registry." | Synchronize or import the scope, or correct the reference. |

---

## 5. Algorithms

Algorithms are written in neutral pseudocode. `ROUND_HALF_UP(x, c)` is not used by JUR because JUR
performs no monetary rounding. Date comparisons use the inclusive effective-window convention of
JUR-CALC-001. All errors refer to §4.4.

### 5.1 JUR-ALG-001 — Validate hierarchy and build the jurisdiction path

```text
ALGORITHM JUR-ALG-001 — Validate hierarchy and build the jurisdiction path

INPUT:
  node: Jurisdiction                   // candidate node with level, parent, window
  all_nodes: list<Jurisdiction>        // current registry
OUTPUT:
  path: list<Jurisdiction>             // root first, node last
  depth: integer
  specificity_score: integer

PRECONDITIONS:
  - node.level is one of the defined levels
  - node.effective_from <= node.effective_to

POSTCONDITIONS:
  - path[0].level = GLOBAL
  - path[last] = node
  - every adjacent pair satisfies ALLOWED_PARENT(child.level, parent.level)
  - every child window is inside its parent window
  - depth = COUNT(path) - 1
  - specificity_score = JUR-CALC-002(node.level, depth)

STEPS:
  1. IF node.level = GLOBAL THEN
       IF node.parent_jurisdiction_id <> null THEN RAISE JUR-E-002
       LET path := [node]; LET depth := 0
       RETURN path, depth, JUR-CALC-002(node.level, depth)
  2. IF node.parent_jurisdiction_id = null THEN RAISE JUR-E-002
  3. LET visited := empty set
  4. LET current := node
  5. LET path := [node]
  6. WHILE current.parent_jurisdiction_id <> null:
       IF current.jurisdiction_id IN visited THEN RAISE JUR-E-003
       ADD current.jurisdiction_id TO visited
       LET parent := FIND all_nodes WHERE jurisdiction_id = current.parent_jurisdiction_id
       IF parent = null THEN RAISE JUR-E-002
       IF NOT ALLOWED_PARENT(current.level, parent.level) THEN RAISE JUR-E-002
       IF NOT WINDOW_CONTAINS(parent.effective_from, parent.effective_to,
                              node.effective_from, node.effective_to) THEN RAISE JUR-E-004
       PREPEND parent TO path
       LET current := parent
  7. IF current.level <> GLOBAL THEN RAISE JUR-E-002
  8. LET depth := COUNT(path) - 1
  9. LET specificity_score := JUR-CALC-002(node.level, depth)
 10. RETURN path, depth, specificity_score

ALLOWED_PARENT(child, parent):
  GLOBAL       -> none
  REGIONAL_BLOC-> GLOBAL
  COUNTRY      -> GLOBAL or REGIONAL_BLOC
  SUBDIVISION  -> COUNTRY
  MUNICIPALITY -> SUBDIVISION or COUNTRY
  FREE_ZONE    -> COUNTRY or SUBDIVISION or MUNICIPALITY
  CUSTOM_LOCAL -> any level with a lower rank

ERRORS:
  - JUR-E-002 invalid level, parent, or root
  - JUR-E-003 cycle
  - JUR-E-004 window outside parent

EXAMPLE:
  node = AE-AJ-FZ-AFZ (FREE_ZONE, parent AE-AJ, effective 2026-01-01 to open)
  path = [GLOBAL, GCC, AE, AE-AJ, AE-AJ-FZ-AFZ]
  depth = 4; specificity_score = (10 * 4) + 4 = 44

  A proposal to parent AE-AJ under AE-AJ-FZ-AFZ walks
  AE-AJ -> AE-AJ-FZ-AFZ -> AE-AJ and raises JUR-E-003.
```

### 5.2 JUR-ALG-002 — Normalize and resolve an alias or code

```text
ALGORITHM JUR-ALG-002 — Normalize and resolve an alias or code

INPUT:
  raw_code: string
  as_of: date
  registry: jurisdictions, aliases
OUTPUT:
  jurisdiction: Jurisdiction
  matched_alias: JurisdictionAlias or null
  normalized_code: string

PRECONDITIONS:
  - as_of is a valid calendar date
POSTCONDITIONS:
  - exactly one jurisdiction is returned, or a specific error is raised
  - normalized_code is stable for equivalent inputs

STEPS:
  1. IF raw_code is null or TRIM(raw_code) = "" THEN RAISE JUR-E-006
  2. LET normalized_code := NORMALIZE(raw_code)
       NORMALIZE: Unicode NFKC; trim leading and trailing whitespace;
                  uppercase using locale-independent case mapping;
                  collapse each run of whitespace to a single "_";
                  preserve hyphens and underscores.
  3. LET canonical := FIND jurisdictions WHERE code = normalized_code
                      AND window contains as_of AND status IN (Active, Suspended)
     IF canonical found THEN RETURN canonical, null, normalized_code
  4. LET matches := FIND aliases WHERE normalized_code = alias.normalized_code
                    AND alias window contains as_of AND alias.status = Active
  5. IF COUNT(matches) > 1 THEN RAISE JUR-E-005
  6. IF COUNT(matches) = 1 THEN
       LET jurisdiction := FIND jurisdictions WHERE jurisdiction_id = matches[0].jurisdiction_id
       IF jurisdiction.status = Retired THEN RAISE JUR-E-006
       RETURN jurisdiction, matches[0], normalized_code
  7. LET expired := FIND aliases WHERE normalized_code = alias.normalized_code
                    AND alias.effective_to < as_of
     IF expired found THEN RAISE JUR-E-006 WITH successor_alias_id
  8. RAISE JUR-E-006

ERRORS:
  - JUR-E-005 alias collision
  - JUR-E-006 unknown or expired alias

EXAMPLE:
  raw_code = " uae_ajm "; as_of = 2026-06-15
  normalized_code = "UAE_AJM"
  alias UAE_AJM -> AE-AJ (window 2019-01-01 to 2026-12-31)
  returns AE-AJ, matched_alias UAE_AJM.

  raw_code = "AE-AJ" returns the canonical AE-AJ with matched_alias null.
  raw_code = "عجمان" normalizes to "عجمان" and matches the LOCAL_LANGUAGE alias.
  raw_code = "UAE_AJM" as of 2027-01-01 raises JUR-E-006 and names successor AJMAN.
```

### 5.3 JUR-ALG-003 — Select the effective pack version

```text
ALGORITHM JUR-ALG-003 — Select the effective pack version

INPUT:
  pack: RulePack
  as_of: date
  current_date: date
  context: {scope_type, scope_ref, legal_entity_id, location_id, jurisdiction_id}
OUTPUT:
  version: RulePackVersion
  activation: RulePackActivation or null

PRECONDITIONS:
  - pack.status = Active
POSTCONDITIONS:
  - version.effective_from <= as_of <= version.effective_to
  - exactly one version is returned for the target
  - a canary target receives the canary version; a non-target receives the global version

STEPS:
  1. LET candidates := FIND versions WHERE pack_id = pack.pack_id
                      AND effective_from <= as_of
                      AND (effective_to = null OR as_of <= effective_to)
  2. IF as_of <= current_date THEN
       LET allowed := {Active, Superseded, Retired}
     ELSE
       LET allowed := {Active, Approved}
  3. LET candidates := candidates WHERE status IN allowed
  4. IF COUNT(candidates) = 0 THEN
       LET suspended := EXISTS version WHERE pack_id = pack.pack_id
                        AND status = Suspended AND window contains as_of
       RAISE JUR-E-018 WITH reason = IF suspended THEN "PACK_SUSPENDED" ELSE "NO_EFFECTIVE_VERSION"
  5. LET activations := FIND activations WHERE version.pack_id = pack.pack_id
                        AND status IN (Active, Completed)
                        AND effective_from <= as_of
                        AND (effective_to = null OR as_of <= effective_to)
  6. LET matching := activations WHERE TARGET_MATCHES(activation, context)
                       AND version_window_contains(activation.version_id, as_of)
  7. IF COUNT(matching) > 1 THEN
       LET specific := matching WHERE target_type IN (LEGAL_ENTITY, LOCATION)
       IF COUNT(specific) > 0 THEN
         LET matching := specific
       ELSE
         SORT matching BY effective_from DESC, version.effective_from DESC
         LET matching := [matching[0]]
  8. IF COUNT(matching) > 1 THEN RAISE JUR-E-023
  9. IF COUNT(matching) = 1 THEN
       LET version := FIND version WHERE version_id = matching[0].version_id
       IF version.status NOT IN allowed THEN RAISE JUR-E-018
       IF NOT (version.effective_from <= as_of <= version.effective_to) THEN RAISE JUR-E-018
       RETURN version, matching[0]
 10. LET global_candidates := candidates WHERE
       (no active activation references the version)
       OR (EXISTS active activation WHERE activation.target_type = JURISDICTION
           AND (activation.target_refs contains pack.jurisdiction_id
                OR activation.target_refs contains an ancestor of pack.jurisdiction_id))
 11. IF COUNT(global_candidates) = 0 THEN RAISE JUR-E-018 WITH reason "ONLY_CANARY_FOR_OTHER_TARGET"
 12. IF COUNT(global_candidates) > 1 THEN
       SORT global_candidates BY effective_from DESC, version_number DESC,
                                status_rank ASC  // Active 1, Approved 2, Superseded 3, Retired 4
       IF windows_overlap(global_candidates[0], global_candidates[1]) THEN RAISE JUR-E-011
 13. RETURN global_candidates[0], null

TARGET_MATCHES(activation, context):
  IF context = null THEN RETURN false
  IF activation.target_type = LEGAL_ENTITY
     AND (context.legal_entity_id IN activation.target_refs
          OR (context.scope_type = LEGAL_ENTITY AND context.scope_ref IN activation.target_refs))
     THEN RETURN true
  IF activation.target_type = LOCATION
     AND context.location_id IN activation.target_refs THEN RETURN true
  IF activation.target_type = JURISDICTION
     AND (context.jurisdiction_id IN activation.target_refs
          OR activation.target_refs contains an ancestor of context.jurisdiction_id)
     THEN RETURN true
  RETURN false

ERRORS:
  - JUR-E-011 overlapping global versions
  - JUR-E-018 no resolvable version
  - JUR-E-023 two canary activations for the same target

EXAMPLE:
  versions: 3.0.0 2025-01-01..2025-12-31 Superseded, global
            4.0.0 2026-01-01..2026-12-31 Active, global
            6.0.0 2026-11-01..open       Active, canary for LE-100 and LE-101
  as_of 2026-10-31, context LE-100 -> 4.0.0
  as_of 2026-11-01, context LE-100 -> 6.0.0 (canary activation)
  as_of 2026-11-01, context LE-200 -> 4.0.0 (global version)
  after the canary completes on 2026-11-30, 4.0.0 ends 2026-11-29 and 6.0.0
  becomes global from 2026-11-30; context LE-200 -> 6.0.0.
  as_of 2025-06-30 -> 3.0.0 (historical).
  as_of 2024-06-30 -> JUR-E-018 NO_EFFECTIVE_VERSION.
```

### 5.4 JUR-ALG-004 — Select the governing assignment

```text
ALGORITHM JUR-ALG-004 — Select the governing assignment

INPUT:
  scope_chain: list<(scope_type, scope_ref)>   // most specific first
  as_of: date
OUTPUT:
  assignment: JurisdictionAssignment or null
  derived_jurisdiction: Jurisdiction or null
  basis: enum(EXPLICIT_ASSIGNMENT|DERIVED_REGISTRATION|DERIVED_LOCATION|GLOBAL_DEFAULT)

PRECONDITIONS:
  - scope_chain is ordered TRANSACTION, object, LOCATION, BRANCH, LEGAL_ENTITY
POSTCONDITIONS:
  - at most one assignment is selected
  - if no assignment is selected, a derived jurisdiction or GLOBAL is returned
  - equal-precedence candidates raise JUR-E-023

STEPS:
  1. FOR EACH (scope_type, scope_ref) IN scope_chain:
       LET candidates := FIND assignments WHERE scope_type = scope_type
                         AND scope_ref = scope_ref
                         AND status = Active
                         AND effective_from <= as_of
                         AND (effective_to = null OR as_of <= effective_to)
       IF COUNT(candidates) > 1 THEN
         SORT candidates BY JUR-CALC-003(scope_rank, priority) ASC
         IF score(candidates[0]) = score(candidates[1]) THEN RAISE JUR-E-023
       IF COUNT(candidates) >= 1 THEN
         RETURN candidates[0], null, EXPLICIT_ASSIGNMENT
  2. LET derived := DERIVE_JURISDICTION(scope_chain)
       DERIVE: for a legal entity use registration_country and registration_subdivision;
               for a location use country_code, subdivision_code, municipality_code, free_zone_code;
               for an employee use work_location_id then residence_country_code;
               for an asset use location_id;
               for a customer or supplier use country_code;
               for a transaction use legal entity, then location.
  3. IF derived found THEN RETURN null, derived, DERIVED_REGISTRATION or DERIVED_LOCATION
  4. LET global := FIND jurisdiction WHERE code = CFG-001 AND status = Active
  5. RETURN null, global, GLOBAL_DEFAULT

ERRORS:
  - JUR-E-023 ambiguous assignment
  - JUR-E-031 unknown scope

EXAMPLE:
  scope_chain = [(TRANSACTION, TX-9), (LEGAL_ENTITY, LE-100)]
  TX-9 has no assignment; LE-100 has assignment A-77 to AE-AJ priority 20.
  returns A-77, null, EXPLICIT_ASSIGNMENT.

  scope_chain = [(LEGAL_ENTITY, LE-300)]
  LE-300 has no assignment and registration_country = AE, registration_subdivision = AE-DU.
  returns null, AE-DU, DERIVED_REGISTRATION.
```

### 5.5 JUR-ALG-005 — Resolve the applicable rule pack

```text
ALGORITHM JUR-ALG-005 — Resolve the applicable rule pack

INPUT:
  request: ResolutionRequest
    consumer_module, consumer_version, domain_code, as_of_date,
    scope_type, scope_ref, optional jurisdiction_code,
    context: {legal_entity_id, location_id, jurisdiction_id}
OUTPUT:
  result: ResolutionResult
  record: ResolutionRecord

PRECONDITIONS:
  - domain_code exists and is Active
  - as_of_date is a valid date
POSTCONDITIONS:
  - result.status IN (Resolved, ResolvedWithWarnings, Unresolved, Conflicted)
  - a Resolved result has exactly one pack version and one content hash
  - a record exists for every request, including failures

STEPS:
  1. LET domain := FIND domain WHERE domain_code = request.domain_code
     IF domain = null OR domain.status <> Active THEN RAISE JUR-E-027
  2. LET anchor := null
     IF request.scope_type IS PRESENT THEN
       LET scope_conflict := FIND conflicts WHERE status = Open AND severity = Blocking
                             AND conflict_type = ASSIGNMENT_OVERLAP
                             AND object_refs intersect {request.scope_ref}
       IF scope_conflict EXISTS THEN
         CREATE record WITH status Conflicted, conflict_id = scope_conflict[0]
         RAISE JUR-E-022
       LET (assignment, derived, basis) := JUR-ALG-004(request.scope_chain, request.as_of_date)
       LET anchor := assignment.jurisdiction OR derived
     IF anchor = null AND request.jurisdiction_code IS PRESENT THEN
       LET anchor := JUR-ALG-002(request.jurisdiction_code, request.as_of_date)
       LET basis := EXPLICIT_JURISDICTION
     IF anchor = null THEN
       CREATE record WITH status Unresolved, reason NO_SCOPE_OR_JURISDICTION
       RAISE JUR-E-031
  2a. LET context := COPY(request.context OR {})
      SET context.jurisdiction_id := anchor.jurisdiction_id
      IF request.scope_type = LEGAL_ENTITY THEN SET context.legal_entity_id := request.scope_ref
      IF request.scope_type = LOCATION THEN SET context.location_id := request.scope_ref
  3. LET (path, depth, score) := JUR-ALG-001(anchor, all_jurisdictions)
  4. LET blocking := FIND conflicts WHERE status = Open AND severity = Blocking
                     AND (object_refs intersect request.scope OR jurisdiction_id = anchor)
     IF blocking EXISTS THEN
       CREATE record WITH status Conflicted, conflict_id = blocking[0]
       RAISE JUR-E-022
  5. LET selected := null
     FOR EACH jurisdiction IN path ORDER BY specificity_score DESC:
       LET packs := FIND pack WHERE domain_code = request.domain_code
                    AND jurisdiction_id = jurisdiction.jurisdiction_id
                    AND status IN (Active, Suspended)
       IF COUNT(packs) = 0 THEN CONTINUE
       IF EXISTS pack IN packs WHERE pack.status = Suspended THEN
         CREATE record WITH status Unresolved, reason PACK_SUSPENDED
         RAISE JUR-E-018
       IF COUNT(packs) > 1 THEN LET packs := packs WHERE is_default = true
       IF COUNT(packs) <> 1 THEN RAISE JUR-E-023
       LET pack := packs[0]
       LET selection := JUR-ALG-003(pack, request.as_of_date, CURRENT_DATE, context)
       LET selected := (pack, selection.version, selection.activation)
       IF selected found THEN BREAK
     IF selected = null THEN
       CREATE record WITH status Unresolved, reason NO_PACK_IN_PATH
       RAISE JUR-E-018
  6. LET compatibility := JUR-ALG-008(selected.version, request.consumer_module,
                                      request.consumer_version)
     IF compatibility.status = Incompatible THEN
       CREATE record WITH status Unresolved, reason INCOMPATIBLE_CONSUMER
       RAISE JUR-E-017
  7. LET (entries, applied_overrides, protected_keys, warnings) :=
       JUR-ALG-006(selected.version, anchor, request.as_of_date)
  8. LET content_hash := selected.version.content_hash
     LET evidence_hash := JUR-CALC-007(canonical evidence fields)
  9. CREATE ResolutionRecord WITH status = IF warnings empty THEN Resolved ELSE ResolvedWithWarnings,
       resolved_jurisdiction = selected.pack.jurisdiction_id, resolved_version = selected.version,
       activation_id = selected.activation,
       resolution_path, candidates, applied_overrides, protected_keys, content_hash, evidence_hash
 10. RETURN result and record

ERRORS:
  - JUR-E-017 incompatible consumer
  - JUR-E-018 no pack in path
  - JUR-E-022 blocking conflict
  - JUR-E-024 hash mismatch
  - JUR-E-027 inactive domain

EXAMPLE:
  request: consumer VAT, version 3.4.0, domain VAT, as_of 2026-06-15,
           scope LEGAL_ENTITY LE-100, no jurisdiction code
  step 2: assignment A-77 for LE-100 -> AE-AJ
  path: [AE-AJ (score 33), AE (22), GCC (11), GLOBAL (0)]
  AE-AJ has no VAT pack; AE has AE-VAT-STANDARD
  version selection: 4.0.0 effective 2026-01-01..2026-10-31
  compatibility 3.4.0 vs 3.2.0..4.0.0 -> Compatible
  result: Resolved, pack AE-VAT-STANDARD 4.0.0, path
          ASSIGNMENT:LE-100:AE-AJ -> JURISDICTION:AE-AJ:NO_PACK ->
          JURISDICTION:AE:PACK:AE-VAT-STANDARD@4.0.0

  A direct jurisdiction request with jurisdiction_code = " uae_ajm " and no scope
  normalizes to AE-AJ (alias UAE_AJM) and returns the same pack with
  basis EXPLICIT_JURISDICTION.
```

### 5.6 JUR-ALG-006 — Compose overrides and protect mandatory rules

```text
ALGORITHM JUR-ALG-006 — Compose overrides and protect mandatory rules

INPUT:
  base: RulePackVersion
  anchor: Jurisdiction
  as_of: date
OUTPUT:
  effective_entries: list<RuleEntry>
  applied_overrides: list<uuid>
  protected_keys: list<string>
  warnings: list<string>

PRECONDITIONS:
  - base.status IN (Active, Superseded, Retired)
  - anchor is on the base jurisdiction path
POSTCONDITIONS:
  - every base mandatory entry is either unchanged or changed within its constraint direction
  - applied overrides are Active, inside their window, and bound to the base version
  - no rule_key is set by two overrides at the same specificity

STEPS:
  1. LET path := JUR-ALG-001(anchor, all_jurisdictions).path
  2. LET candidates := FIND overrides WHERE base_version_id = base.version_id
                       AND status = Active
                       AND effective_from <= as_of
                       AND as_of <= effective_to
                       AND jurisdiction_id IN path
  3. LET candidates := candidates WHERE rebase_required = false
  4. SORT candidates BY specificity_score(jurisdiction_id) ASC, approved_at ASC
  5. LET result := COPY(base.entries)
  6. LET applied := []; LET protected := []; LET warnings := []
  7. FOR EACH override IN candidates:
       FOR EACH entry IN override.entries:
         LET base_entry := FIND result WHERE rule_key = entry.rule_key
         IF base_entry IS null THEN
           APPEND entry TO result
           APPEND override.override_id TO applied
         ELSE IF base_entry.mandatory_level <> NONE THEN
           LET check := JUR-CALC-004(base_entry.value, entry.value,
                                     base_entry.constraint_direction, base_entry.unit)
           IF check.allowed = false THEN
             RAISE JUR-E-019 WITH rule_key, base_entry.value, entry.value
           IF entry.value = base_entry.value THEN
             APPEND base_entry.rule_key TO protected
             APPEND "NO_OP_OVERRIDE:" + base_entry.rule_key TO warnings
           ELSE
             SET base_entry.value := entry.value
             APPEND base_entry.rule_key TO protected
             APPEND "MANDATORY_STRICTER_LOCAL:" + base_entry.rule_key TO warnings
             APPEND override.override_id TO applied
         ELSE
           SET base_entry.value := entry.value
           APPEND override.override_id TO applied
  8. LET duplicate_key := FIND any rule_key set by two overrides with the same specificity_score
     IF duplicate_key EXISTS THEN RAISE JUR-E-023
  9. RETURN result, applied, protected, warnings

ERRORS:
  - JUR-E-019 mandatory breach
  - JUR-E-021 override bound to another base
  - JUR-E-023 ambiguous overrides

EXAMPLE:
  base AE-PAYROLL-STANDARD 2.0.0 contains:
    WPS_DEADLINE_DAY = 1, mandatory_level COUNTRY, direction MAXIMUM
    EOSB_MIN_SERVICE_MONTHS = 12, mandatory_level COUNTRY, direction MINIMUM
    PAYROLL_FILE_VARIANT = "STANDARD", mandatory_level NONE
  override OV-778 at AE-AJ-FZ-AFZ, effective 2026-03-01..2026-12-31:
    WPS_DEADLINE_DAY = 5
  JUR-CALC-004: 5 <= 1 is false -> JUR-E-019; the override cannot be approved.

  override OV-779 changes PAYROLL_FILE_VARIANT to "AFZ":
  applied; protected_keys = [WPS_DEADLINE_DAY, EOSB_MIN_SERVICE_MONTHS];
  resolution evidence lists OV-779 and the two protected keys.
```

### 5.7 JUR-ALG-007 — Detect conflicts

```text
ALGORITHM JUR-ALG-007 — Detect conflicts

INPUT:
  scope: optional (scope_type, scope_ref)
  as_of: date
OUTPUT:
  conflicts: list<JurisdictionConflict>

PRECONDITIONS:
  - assignments, overrides, aliases, and pack versions are readable
POSTCONDITIONS:
  - each conflict names the competing object identifiers
  - blocking conflicts are Open and prevent resolution
  - duplicate conflict records are not created for the same facts

STEPS:
  1. LET conflicts := []
  2. FOR EACH pair of Active assignments A1, A2 WHERE
       A1.scope_type = A2.scope_type AND A1.scope_ref = A2.scope_ref
       AND windows_overlap(A1, A2) AND A1.assignment_id < A2.assignment_id:
       LET severity := IF A1.priority = A2.priority THEN Blocking ELSE Warning
       APPEND conflict(ASSIGNMENT_OVERLAP, severity, [A1, A2],
                       overlap_start(A1, A2), overlap_end(A1, A2))
  3. FOR EACH pair of Active overrides O1, O2 WHERE
       O1.base_version_id = O2.base_version_id
       AND O1.jurisdiction_id = O2.jurisdiction_id
       AND windows_overlap(O1, O2)
       AND EXISTS rule_key in both O1.entries and O2.entries:
       APPEND conflict(OVERRIDE_OVERLAP, Blocking, [O1, O2], overlap window)
  4. FOR EACH pair of aliases with the same normalized_code and overlapping windows:
       APPEND conflict(ALIAS_COLLISION, Blocking, [alias1, alias2], overlap window)
  5. FOR EACH pack with a gap in Active or Approved coverage over the next 12 months:
       APPEND conflict(PACK_WINDOW_GAP, Blocking, [pack], gap window)
  6. FOR EACH pack with two resolvable versions over the same date:
       APPEND conflict(PACK_WINDOW_OVERLAP, Blocking, [v1, v2], overlap window)
  7. FOR EACH mandatory rule whose override violates JUR-CALC-004:
       APPEND conflict(MANDATORY_OVERRIDE, Blocking, [override, entry], date)
  8. DEDUPLICATE conflicts BY conflict_type, sorted object_refs, overlap window
  9. PERSIST new conflicts and RETURN them

ERRORS:
  - JUR-E-022 blocking assignment or override conflict
  - JUR-E-023 ambiguous resolution

EXAMPLE:
  A-1: LE-200 -> AE-AJ, priority 10, 2026-01-01..2026-12-31
  A-2: LE-200 -> AE-DU, priority 10, 2026-06-01..2027-05-31
  overlap 2026-06-01..2026-12-31 = 214 days
  severity Blocking because priorities are equal
  resolution as of 2026-07-01 returns Conflicted with JUR-E-022.

  If A-2 had priority 20, severity = Warning; resolution selects A-1
  (precedence score 510 vs 520) and records the warning.
```

### 5.8 JUR-ALG-008 — Validate compatibility

```text
ALGORITHM JUR-ALG-008 — Validate compatibility

INPUT:
  version: RulePackVersion
  consumer_module: string
  consumer_version: string
  as_of: date
OUTPUT:
  status: enum(Compatible|Conditional|Incompatible)
  reasons: list<string>

PRECONDITIONS:
  - version is Approved or Active
POSTCONDITIONS:
  - Incompatible is returned when no record exists, the range fails, or a
    required companion pack is missing
  - Conditional names at least one condition

STEPS:
  1. LET record := FIND compatibility WHERE version_id = version.version_id
                   AND consumer_module = consumer_module
     IF record = null THEN RETURN Incompatible, ["NO_COMPATIBILITY_DECLARATION"]
  2. IF JUR-CALC-005(consumer_version, record.min_consumer_version,
                     record.max_consumer_version) = false THEN
       RETURN Incompatible, ["CONSUMER_VERSION_OUT_OF_RANGE"]
  3. FOR EACH required_pack_key IN record.required_pack_keys:
       LET required := FIND pack WHERE pack_key = required_pack_key AND status = Active
       IF required = null THEN RETURN Incompatible, ["MISSING_REQUIRED_PACK:" + required_pack_key]
       TRY JUR-ALG-003(required, as_of, CURRENT_DATE, null)
       IF no version THEN RETURN Incompatible, ["REQUIRED_PACK_NOT_EFFECTIVE:" + required_pack_key]
  4. IF record.compatibility_status = Incompatible THEN RETURN Incompatible, record.conditions
  5. IF record.compatibility_status = Conditional THEN RETURN Conditional, record.conditions
  6. RETURN Compatible, []

ERRORS:
  - JUR-E-017 incompatible consumer or missing companion pack

EXAMPLE:
  version declares VAT minimum 3.2.0, maximum 4.0.0, no companion packs.
  consumer 3.4.0 -> Compatible.
  consumer 4.1.0 -> Incompatible CONSUMER_VERSION_OUT_OF_RANGE.
  consumer 3.4.0 with required pack AE-LABOR-STANDARD missing -> Incompatible.
```

### 5.9 JUR-ALG-009 — Analyse activation impact

```text
ALGORITHM JUR-ALG-009 — Analyse activation impact

INPUT:
  candidate: RulePackVersion or RulePackOverride
  window: effective window
OUTPUT:
  impact: object with counts and scope references
  unknowns: list<string>

PRECONDITIONS:
  - candidate belongs to one pack and one jurisdiction
POSTCONDITIONS:
  - every affected active assignment is listed
  - counts are separated by scope type
  - unavailable counts are marked unknown, never estimated

STEPS:
  1. LET root := candidate pack jurisdiction
  2. LET subtree := all jurisdictions WHERE root is an ancestor of the jurisdiction
  3. LET assignments := FIND Active assignments WHERE jurisdiction_id IN subtree
                       AND windows_overlap(assignment, window)
  4. LET counts := GROUP assignments BY scope_type COUNT DISTINCT scope_ref
  5. LET consumers := domain.consumer_modules
  6. LET employee_count := COUNT DISTINCT WorkforceScopeView.employee_id
                           WHERE legal_entity_id IN assignments of type LEGAL_ENTITY
       IF WorkforceScopeView is unavailable THEN unknowns.APPEND("EMPLOYEE_COUNT_UNAVAILABLE")
  7. LET asset_count := COUNT DISTINCT AssetScopeView.asset_id
                         WHERE location_id IN assignments of type LOCATION
       IF AssetScopeView is unavailable THEN unknowns.APPEND("ASSET_COUNT_UNAVAILABLE")
  8. LET transaction_volume := consumer-supplied volume for window
       IF not supplied THEN unknowns.APPEND("TRANSACTION_VOLUME_UNAVAILABLE")
  9. RETURN impact {root, window, assignments, counts, consumers,
                    employee_count, asset_count, transaction_volume}, unknowns

ERRORS:
  - none; incomplete external data is reported as unknown

EXAMPLE:
  candidate 6.0.0 for AE VAT effective 2026-11-01..open
  subtree = AE and its descendants; assignments active in window = 2
  counts: LEGAL_ENTITY 3, LOCATION 7, EMPLOYEE 0
  consumers: VAT, ACR, ACP
  employee_count not relevant for VAT; transaction volume supplied by VAT as
  1,240 sales invoices and 860 purchase invoices in the 61-day window.
```

### 5.10 JUR-ALG-010 — Activate, canary, and roll back

```text
ALGORITHM JUR-ALG-010 — Activate, canary, and roll back

INPUT:
  activation: RulePackActivation
  actor: string
  decision: enum(START|COMPLETE|ROLLBACK|CANCEL)
OUTPUT:
  activation: updated RulePackActivation
  affected_resolutions: list<uuid>

PRECONDITIONS:
  - activation.version.status = Approved for START
  - actor is authorized and does not violate segregation
POSTCONDITIONS:
  - target scopes resolve to the new version only after START
  - non-target scopes keep the prior version
  - rollback restores the prior version and retains all evidence

STEPS:
  1. LET version := activation.version
  2. IF decision = START THEN
       IF version.status <> Approved THEN RAISE JUR-E-025
       IF NOT EXISTS Current legal review covering activation.effective_from THEN RAISE JUR-E-014
       IF activation.target_type = LEGAL_ENTITY
          AND COUNT(activation.target_refs) > CFG-012 THEN RAISE JUR-E-025
       IF activation.activation_mode = CANARY
          AND (activation.effective_to = null
               OR activation.effective_to - activation.effective_from + 1 > CFG-013)
          THEN RAISE JUR-E-025
       LET recomputed := JUR-CALC-006(version)
       IF recomputed <> version.content_hash THEN RAISE JUR-E-024
       LET compatibility := JUR-ALG-008(version, consumer, consumer_version, activation.effective_from)
       IF compatibility.status = Incompatible THEN RAISE JUR-E-017
       SET activation.status := Active; SET activation.activated_at := NOW
       SET version.status := Active
       IF activation.activation_mode = CANARY THEN
         // The predecessor stays Active and globally resolvable for non-target scopes.
         PUBLISH evt.jur.rule_pack.activated WITH canary = true
       ELSE
         LET predecessor := FIND prior Active version of the same pack
         IF predecessor EXISTS THEN
           IF predecessor.effective_from >= activation.effective_from THEN
             SET predecessor.status := Retired
             SET predecessor.retirement_reason := "REPLACED_BEFORE_ACTIVATION"
           ELSE
             SET predecessor.effective_to := activation.effective_from - 1 day
             SET predecessor.status := Superseded
             SET predecessor.superseded_by_version_id := version.version_id
           FOR EACH prior_activation WHERE version_id = predecessor.version_id
                                      AND status = Active:
             SET prior_activation.effective_to := activation.effective_from - 1 day
             SET prior_activation.status := Completed
           FOR EACH override WHERE base_version_id = predecessor.version_id
                              AND effective_to > predecessor.effective_to:
             SET override.effective_to := predecessor.effective_to
             SET override.rebase_required := true
         PUBLISH evt.jur.rule_pack.activated WITH canary = false
  3. IF decision = COMPLETE THEN
       IF activation.status <> Active THEN RAISE JUR-E-025
       IF activation.activation_mode = CANARY THEN
         CREATE global activation WITH version = version, mode = SCHEDULED,
                target_type = JURISDICTION, target_refs = [pack.jurisdiction_id],
                effective_from = TODAY, status = Active,
                approved_by = activation.approved_by, reason = "CANARY_COMPLETED"
         LET predecessor := FIND prior Active version of the same pack
         IF predecessor EXISTS THEN
           SET predecessor.effective_to := TODAY - 1 day
           SET predecessor.status := Superseded
           SET predecessor.superseded_by_version_id := version.version_id
           FOR EACH prior_activation WHERE version_id = predecessor.version_id
                                      AND status = Active:
             SET prior_activation.status := Completed
         SET activation.effective_to := TODAY - 1 day
         PUBLISH evt.jur.rule_pack.activated WITH canary = false
       SET activation.status := Completed
       SET activation.deactivated_at := NOW
  4. IF decision = ROLLBACK THEN
       LET target := activation.rollback_to_version_id
       IF target = null OR target.status NOT IN (Active, Superseded) THEN RAISE JUR-E-025
       SET activation.status := RolledBack
       SET version.status := Suspended
       IF activation.activation_mode = CANARY THEN
         // The predecessor was never superseded or truncated; it resumes for the targets.
         SET target.status := Active
       ELSE
         CREATE new activation WITH version = target, mode = IMMEDIATE,
                target_type = JURISDICTION, target_refs = [pack.jurisdiction_id],
                effective_from = TODAY, status = Active,
                approved_by = same approval chain, reason = "ROLLBACK"
         SET target.status := Active
         SET target.effective_to := null
       PUBLISH evt.jur.rule_pack.activated WITH rollback = true
  5. IF decision = CANCEL THEN
       IF activation.status <> Planned THEN RAISE JUR-E-025
       SET activation.status := Cancelled
  6. RETURN activation, affected_resolutions

ERRORS:
  - JUR-E-014 review missing or expired
  - JUR-E-017 incompatible consumer
  - JUR-E-024 hash mismatch
  - JUR-E-025 invalid activation, transition, or rollback

EXAMPLE:
  prior 4.0.0 Active globally; 6.0.0 Approved; canary targets LE-100 and LE-101
  START 2026-11-01: 6.0.0 becomes Active for LE-100 and LE-101 only; 4.0.0
  remains Active and globally resolvable for LE-200 and all other scopes.
  ROLLBACK 2026-11-08: 6.0.0 becomes Suspended; 4.0.0 remains Active for all
  scopes; the canary record is RolledBack and its evidence is retained.
  ALTERNATIVE COMPLETE 2026-11-30: 4.0.0 ends 2026-11-29 and 6.0.0 becomes
  global from 2026-11-30.
```

---

## 6. End-to-End Processes

### 6.1 JUR-PROC-001 — Onboard a jurisdiction and its first pack

**Purpose:** Introduce a new country, emirate, municipality, free zone, or custom local area without
changing consumer logic.

**Actors:** Regulatory Compliance Administrator, Legal Counsel, Master Data Steward, Implementation
Consultant.

**Trigger:** A legal entity, branch, location, or employee must operate in a geography not yet
represented.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Regulatory Compliance Administrator | Create the jurisdiction in `Draft` with level, parent, code, and effective window. | JUR-BR-001 to JUR-BR-004; JUR-ALG-001. | Draft jurisdiction. |
| 2 | Legal Counsel | Confirm the legal basis and the authority set; record the authoritative source. | Source and authority completeness, JUR-FR-009. | Legal basis and authority directory. |
| 3 | Regulatory Compliance Administrator | Record ISO 3166-1/2 codes, aliases, attributes, and authorities. | JUR-FR-003, JUR-FR-004, JUR-FR-006, JUR-FR-007. | Complete draft. |
| 4 | Regulatory Compliance Administrator | Activate the jurisdiction. | Completeness check; no duplicate code; parent active. | `Active` jurisdiction and `evt.jur.jurisdiction.published`. |
| 5 | Regulatory Compliance Administrator | Create the required packs or record the default parent pack. | JUR-FR-008, JUR-FR-011. | Pack defaults. |
| 6 | Legal Counsel | Review and approve the first pack content. | JUR-FR-013, JUR-FR-018, JUR-FR-019. | Approved version. |
| 7 | Regulatory Compliance Administrator | Assign the legal entities, branches, and locations. | JUR-FR-020, JUR-FR-021. | Active assignments. |
| 8 | Implementation Consultant | Run a sandbox and a production resolution for a representative scope. | JUR-FR-034, JUR-FR-027. | Resolution evidence. |

**Outputs:** Active jurisdiction, authority directory, aliases, attributes, pack defaults, approved
first version, active assignments, and test evidence.

**Exceptions:** Missing authority or attribute blocks activation. An unverified free-zone legal basis
remains a `Draft` node and cannot be assigned until Legal Counsel approves it.

### 6.2 JUR-PROC-002 — Publish, approve, and activate a pack version

**Purpose:** Introduce a regulatory change as a new effective-dated version with evidence and a
controlled rollout.

**Actors:** Localization Vendor / Pack Provider, Regulatory Compliance Administrator, Legal Counsel,
Global Process Owner, Consumer Module owners.

**Trigger:** A new law, an amendment, an annual update, or a correction.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Pack Provider | Publish the manifest with entries, sources, compatibility, and review evidence. | JUR-FR-017, EXT-JUR-PROVIDER-01. | `Draft` version. |
| 2 | Regulatory Compliance Administrator | Validate completeness and compute the hash. | JUR-FR-013, JUR-FR-014. | Validated draft and hash. |
| 3 | Legal Counsel | Review content against sources; confirm mandatory levels and directions. | JUR-FR-018, JUR-FR-019. | Current review. |
| 4 | Regulatory Compliance Administrator | Declare compatibility for each consumer. | JUR-FR-015, JUR-ALG-008. | Compatibility records. |
| 5 | Regulatory Compliance Administrator | Submit for approval; a different actor approves. | JUR-FR-037. | `Approved` version. |
| 6 | Global Process Owner | Review impact and approve the rollout plan. | JUR-FR-041, JUR-ALG-009. | Impact report and rollout decision. |
| 7 | Regulatory Compliance Administrator | Activate scheduled or canary. | JUR-FR-035, JUR-ALG-010. | `Active` version and activation record. |
| 8 | Regulatory Compliance Administrator | Publish the change notice and collect acknowledgements. | JUR-FR-038. | Change notice and acknowledgements. |
| 9 | Consumer Module owner | Recalculate from the effective date and retain the new resolution reference. | EXT-JUR-CONSUMER-01. | Updated consumer results. |

**Outputs:** Approved, sealed, compatible version; activation evidence; impact report; change notice.

**Exceptions:** A failed review returns the version to `Draft`. A failed compatibility check blocks
activation. A canary failure triggers rollback under JUR-PROC-005.

### 6.3 JUR-PROC-003 — Assign jurisdictions and resolve for a population

**Purpose:** Establish which jurisdiction governs each legal entity, location, employee, party, and
asset, and prove that resolution is unambiguous.

**Actors:** Legal Entity Controller, Regulatory Compliance Administrator, Master Data Steward, Global
Process Owner.

**Trigger:** New legal entity, relocation, restructuring, or a resolution gap report.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Master Data Steward | Synchronize or import legal entities and locations. | EXT-JUR-MDM-01; JUR-FR-020. | Scope view. |
| 2 | Legal Entity Controller | Confirm the assignment basis and effective date for each scope. | JUR-FR-020. | Draft assignments. |
| 3 | Regulatory Compliance Administrator | Run conflict detection and resolve blocking conflicts. | JUR-FR-021, JUR-ALG-007. | Conflict-free assignments. |
| 4 | Regulatory Compliance Administrator | Activate the assignments. | JUR-FR-023. | Active assignments and events. |
| 5 | Consumer Module | Resolve by scope and retain evidence. | JUR-FR-025 to JUR-FR-027. | Resolution records. |
| 6 | Global Process Owner | Review the unassigned-scope and gap reports. | JUR-FR-041. | Remediation list. |

**Outputs:** Assignment register, conflict report, resolution records, unassigned-scope report.

**Exceptions:** An unassigned scope with no derivable jurisdiction blocks regulatory calculation for
that scope. A blocking conflict must be corrected, not worked around.

### 6.4 JUR-PROC-004 — Request, approve, and expire a local override

**Purpose:** Permit a lawful local deviation while protecting mandatory country, bloc, and global
rules.

**Actors:** Regulatory Compliance Administrator, Legal Counsel, Global Process Owner.

**Trigger:** A municipality, free zone, or local authority issues a rule that differs from the base
pack.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Regulatory Compliance Administrator | Draft the override with changed entries, justification, source, and expiry. | JUR-FR-030. | Draft override. |
| 2 | System | Check the mandatory constraint and the base-version binding. | JUR-FR-031, JUR-ALG-006. | Pass or JUR-E-019/JUR-E-021. |
| 3 | Legal Counsel | Review the legal source and the local applicability. | JUR-FR-018. | Legal opinion evidence. |
| 4 | Global Process Owner | Approve the impact and the expiry plan. | JUR-FR-037, §9.2. | Approval. |
| 5 | Regulatory Compliance Administrator | Activate on the effective date and publish a change notice. | JUR-FR-032, JUR-FR-038. | Active override. |
| 6 | System | Expire on the end date and fall back to the base value. | JUR-FR-032. | Expired override and notice. |

**Outputs:** Approved override, impact assessment, resolution evidence showing the protected rules,
expiry evidence.

**Exceptions:** A mandatory breach cannot be approved at the local level. The request is returned to
the country pack owner to create a new base version.

### 6.5 JUR-PROC-005 — Canary, monitor, and roll back

**Purpose:** Limit the blast radius of a new version and restore the prior version without losing
evidence.

**Actors:** Global Process Owner, Regulatory Compliance Administrator, Consumer Module owners.

**Trigger:** A material change with cross-entity impact, or a failed production validation.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Regulatory Compliance Administrator | Define canary targets, monitoring window, and rollback version. | JUR-FR-035. | Planned activation. |
| 2 | Global Process Owner | Approve the canary and rollback plan. | §9.2. | Approval. |
| 3 | Regulatory Compliance Administrator | Start the canary on the effective date. | JUR-ALG-010. | Active canary for targets. |
| 4 | Consumer Module owners | Compare results for canary and non-canary scopes. | Resolution evidence. | Comparison evidence. |
| 5 | Global Process Owner | Complete the rollout or order a rollback. | JUR-FR-035. | Completion or rollback. |
| 6 | Regulatory Compliance Administrator | Publish the outcome notice and retain the canary evidence. | JUR-FR-038, JUR-FR-039. | Notice and retained evidence. |

**Outputs:** Canary evidence, comparison results, completion or rollback record, outcome notice.

**Exceptions:** A rollback restores the prior version for the canary targets only; non-target scopes
are unaffected. The failed version remains `Suspended` or `Retired` and its evidence is retained.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: **none**. Optional peers: FAS, DEP, PYR, PSC, UPR, SRC, VAT, UEI, ZAT,
and GED; their contracts are defined in §7.2 and §7.3, and degraded modes are defined in §7.7.
Every external entity used normatively has a local view in §2.2. Every event, status, error, and
convention used normatively is defined in this file.

JUR owns the jurisdiction hierarchy, aliases, attributes, authorities, rule domains, packs, versions,
entries, sources, legal reviews, compatibility declarations, overrides, assignments, activations,
conflicts, resolution records, change notices, and retention holds. It does not own legal entities,
locations, employees, partners, assets, transactions, documents, ledgers, journals, tax returns,
payroll results, invoices, or statutory filings.

| Data | Owner | JUR access | JUR write behavior |
|---|---|---|---|
| Jurisdiction hierarchy, aliases, attributes, authorities, domains, packs, versions, entries, sources, reviews, compatibility, overrides, assignments, activations, conflicts, resolution records, change notices, holds | JUR | Read and write | JUR is the sole writer. |
| Legal entity, branch, and location identity | Organization master data | Read-only view or governed import | Never written by JUR. |
| Employee work location and status | Human Resources and payroll administration | Read-only view | Never written by JUR. |
| Customer and supplier identity and country | Business partner master data | Read-only view | Never written by JUR. |
| Asset identity and location | Fixed assets | Read-only view | Never written by JUR. |
| Transaction identity and date | Transaction-owning module | Reference only in a resolution request | Never written by JUR. |
| Evidence documents | Document management | Reference and classification metadata | Never written by JUR. |
| Provider contract status | Provider management | Read-only view | Never written by JUR. |
| Journals, balances, periods | General Ledger | None | JUR posts nothing; §7.6. |
| Payroll, tax, VAT, depreciation, document-validity results | Consumer modules | None | JUR calculates nothing. |

**Dependency classification.** JUR has no Required peer because its registry, hierarchy, resolution,
validation, and reporting capabilities work without any other module. The optional interfaces exist
to reduce manual effort, not to enable the core capability. A consumer that needs a resolved pack
treats JUR as a required capability for its regulatory mode; that consumer-side dependency is stated
in the consumer's own specification and does not make JUR depend on the consumer.

### 7.2 Required Inbound Interfaces

**None.** JUR has no Required inbound interface. The two inbound interfaces below are Optional and
each has a manual fallback.

#### EXT-JUR-MDM-01 — Synchronize legal-entity and location scope (v1.0.0)

- **Direction:** Inbound request (organization master data → JUR).
- **Dependency:** Optional.
- **Owner:** Organization master data.
- **Consumer:** JUR.
- **Purpose:** Supply the legal-entity and location references and registration geography used to
  validate assignments and derive a default jurisdiction.
- **Trigger:** Nightly change feed, on-demand synchronization, or a governed import.
- **Request:**

```json
{
  "sync_id": "string(64)",
  "source_system": "string(40)",
  "as_of": "2026-12-07",
  "records": [
    {
      "record_type": "LEGAL_ENTITY",
      "record_id": "uuid",
      "record_version": "string(40)",
      "legal_name": "string(200)",
      "registration_country": "AE",
      "registration_subdivision": "AE-AJ",
      "functional_currency": "AED",
      "parent_legal_entity_id": "uuid|null",
      "status": "Active|Inactive|Merged|Closed",
      "effective_from": "2025-01-01",
      "effective_to": "null"
    },
    {
      "record_type": "LOCATION",
      "record_id": "uuid",
      "record_version": "string(40)",
      "legal_entity_id": "uuid",
      "location_type": "BRANCH|OFFICE|PLANT|WAREHOUSE|SITE|FREE_ZONE_ESTABLISHMENT",
      "country_code": "AE",
      "subdivision_code": "AE-AJ",
      "municipality_code": "AE-AJ-MUN-AJM",
      "free_zone_code": "AE-AJ-FZ-AFZ",
      "status": "Active|Inactive|Closed",
      "effective_from": "2025-01-01",
      "effective_to": "null"
    }
  ]
}
```

- **Success result:** `{"sync_id":"...","accepted_count":120,"rejected_count":0,"errors":[]}`.
- **Business errors:** JUR-E-007 invalid ISO code; JUR-E-031 unknown parent legal entity;
  JUR-E-028 record limit or format rejected.
- **Idempotency:** The key is `source_system + record_id + record_version`. Replaying the same record
  returns `accepted` without creating a duplicate view row.
- **Timing:** Before assignment validation; a view older than 24 hours is marked stale.
- **Standalone stub:** A file import of the same JSON shape, loaded from the `stub-mdm` fixture, with
  three legal entities and five locations. Records can be replaced by `record_version`.
- **Data ownership:** JUR stores only the fields in §2.2.1 and §2.2.2 and never writes to the master.
- **Conformance scenarios:**
  1. Valid legal entity and location records → accepted; assignment validation finds both scopes.
  2. A location with country `AE` and subdivision `SA-01` → rejected with JUR-E-007; valid records in
     the same batch are still accepted because this interface is per-record, not all-or-nothing.
  3. Replay of the same `record_version` → accepted_count unchanged and no duplicate view row.

#### EXT-JUR-PROVIDER-01 — Publish or retire a rule pack (v1.0.0)

- **Direction:** Inbound request (localization provider or domain owner → JUR).
- **Dependency:** Optional.
- **Owner:** Pack provider (localization vendor or internal domain owner).
- **Consumer:** JUR.
- **Purpose:** Publish a new pack version or a retirement request for governed review.
- **Trigger:** New regulation, annual update, correction, or pack withdrawal.
- **Request:**

```json
{
  "provider_id": "uuid",
  "pack_key": "AE-VAT-STANDARD",
  "domain_code": "VAT",
  "jurisdiction_code": "AE",
  "version": "6.0.0",
  "effective_from": "2026-11-01",
  "effective_to": null,
  "entries": [
    {"rule_key": "VAT_STANDARD_RATE", "value_type": "RATE", "value": "5.00",
     "unit": "PERCENT", "mandatory_level": "COUNTRY",
     "constraint_direction": "EXACT", "source_ref": "SRC-AE-VAT-2017",
     "citation_locator": "Article 3"}
  ],
  "sources": [
    {"source_ref": "SRC-AE-VAT-2017", "title": "Federal Decree-Law No. 8 of 2017",
     "authority_code": "AE-FTA", "instrument_type": "LAW",
     "publication_date": "2017-08-27", "legal_effective_date": "2018-01-01",
     "language": "AR", "evidence_ref": "uuid|null"}
  ],
  "compatibility": [
    {"consumer_module": "VAT", "min_consumer_version": "3.2.0",
     "max_consumer_version": "4.0.0", "required_pack_keys": []}
  ],
  "legal_review": {
    "reviewer_id": "string(80)", "reviewer_role": "TAX_COUNSEL",
    "review_date": "2026-10-01", "outcome": "Approved",
    "scope": "ALL_ENTRIES", "valid_until": "2027-10-01"
  }
}
```

- **Success result:** `{"pack_key":"AE-VAT-STANDARD","version":"6.0.0","version_id":"uuid",
  "status":"Draft","content_hash":"<64 hex>"}`. Publishing never approves or activates content.
- **Business errors:** JUR-E-007 invalid jurisdiction code; JUR-E-010 duplicate pack or version;
  JUR-E-012 invalid window; JUR-E-013 missing or invalid source; JUR-E-017 incompatible
  compatibility declaration; JUR-E-024 hash mismatch.
- **Idempotency:** The key is `pack_key + version + content_hash`. A replay returns the existing
  version and does not create a second one.
- **Timing:** At least the configured activation lead time before `effective_from`; late publication
  is accepted but flagged as `LATE_PUBLICATION` in the impact report.
- **Standalone stub:** A JSON file import with the same shape and a `stub-provider` fixture containing
  one pack with two versions. The stub never auto-approves.
- **Data ownership:** JUR owns the governed copy of the pack and its evidence links; the provider owns
  the source content and remains accountable for it.
- **Conformance scenarios:**
  1. Valid new version → `Draft` with a recomputed hash; the provider's declared hash is ignored and
     JUR's recomputation is authoritative.
  2. Duplicate `pack_key + version + content_hash` → returns the existing version; no duplicate.
  3. An entry with `mandatory_level=COUNTRY` and no source at country level → rejected with
     JUR-E-013.

### 7.3 Provided Outbound Interfaces

#### EXT-JUR-CONSUMER-01 — Resolve a rule pack (v1.0.0)

- **Direction:** Outbound response to a consumer request (consumer module → JUR → consumer module).
- **Dependency:** Optional for JUR; required for a consumer's regulatory mode.
- **Owner:** JUR.
- **Consumer:** Any declared consumer module, including FAS, DEP, PYR, PSC, UPR, SRC, VAT, UEI, ZAT,
  and GED.
- **Purpose:** Return the effective-dated pack, entries, overrides, evidence, and warnings for one
  domain and as-of date.
- **Trigger:** A consumer calculation, determination, validation, filing preparation, or audit
  replay.
- **Request:**

```json
{
  "request_id": "string(64)",
  "consumer_module": "VAT",
  "consumer_version": "3.4.0",
  "domain_code": "VAT",
  "as_of_date": "2026-06-15",
  "scope_type": "LEGAL_ENTITY",
  "scope_ref": "uuid",
  "include_entries": true,
  "include_evidence": true
}
```

- **Response:**

```json
{
  "resolution_id": "uuid",
  "request_id": "string(64)",
  "status": "Resolved",
  "jurisdiction": {"jurisdiction_id": "uuid", "code": "AE",
                   "path": ["AE", "GCC", "GLOBAL"]},
  "pack": {"pack_key": "AE-VAT-STANDARD", "version": "4.0.0", "version_id": "uuid",
           "content_hash": "2ccab2b5...b8853b8f",
           "effective_from": "2026-01-01", "effective_to": "2026-10-31"},
  "entries": [
    {"rule_key": "VAT_STANDARD_RATE", "value_type": "RATE", "value": "5.00",
     "unit": "PERCENT", "mandatory_level": "COUNTRY", "constraint_direction": "EXACT",
     "source_id": "uuid"}
  ],
  "overrides_applied": [],
  "mandatory_protected": ["VAT_STANDARD_RATE"],
  "warnings": [],
  "evidence": {"resolution_path": ["ASSIGNMENT:LE-100:AE-AJ",
                                   "JURISDICTION:AE-AJ:NO_PACK",
                                   "JURISDICTION:AE:PACK:AE-VAT-STANDARD@4.0.0"],
               "candidates": [], "evidence_hash": "<64 hex>"},
  "historical": false,
  "scheduled": false
}
```

When `scope_type` and `scope_ref` are present, the governing assignment or derived jurisdiction is
selected first; `jurisdiction_code` is used for a direct jurisdiction resolution or when no
assignment or derived jurisdiction exists. A request that supplies neither is rejected with
JUR-E-031.

- **Success result:** `Resolved` or `ResolvedWithWarnings` with exactly one pack version and content
  hash.
- **Business errors:** JUR-E-017 incompatible consumer; JUR-E-018 no pack; JUR-E-022 blocking
  conflict; JUR-E-023 ambiguous precedence; JUR-E-024 hash mismatch; JUR-E-027 inactive domain;
  JUR-E-031 unknown scope.
- **Idempotency:** The key is `request_id`. A replay of the same request returns the original
  `ResolutionRecord`. A re-resolution after a governed change returns a new record whose
  `supersedes_resolution_id` names the prior record.
- **Timing:** Synchronous, before the consumer calculates. If JUR is unavailable, the consumer may
  use its last stored resolution evidence for the same scope, domain, and as-of date if it is no more
  than the configured maximum age; otherwise the consumer blocks the regulatory calculation.
- **Standalone stub:** A fixture resolver with `AE-VAT-STANDARD` 4.0.0 and 6.0.0,
  `AE-PAYROLL-STANDARD` 2.0.0, and a `GLOBAL` fallback. It implements JUR-ALG-003, JUR-ALG-004, and
  JUR-ALG-005 deterministically, returns fixture evidence hashes, and raises the same business errors.
- **Data ownership:** The consumer may store the `ResolutionRecord` and entries as evidence for its
  own transaction. It must not edit them or treat a later pack change as retroactive. JUR does not
  read or write the consumer's transaction data.
- **Conformance scenarios:**
  1. `jurisdiction_code="UAE_AJM"` and `as_of_date=2026-06-15` → `Resolved` with `AE-VAT-STANDARD`
     4.0.0 and the alias in evidence.
  2. Consumer version `4.1.0` against a maximum `4.0.0` → JUR-E-017, status `Unresolved`.
  3. Replay of the same `request_id` → same `resolution_id` and same evidence hash.
  4. Blocking assignment conflict for the scope → status `Conflicted` with JUR-E-022 and no entries.

#### EXT-JUR-CONSUMER-02 — Batch resolve for a population (v1.0.0)

- **Direction:** Outbound response to a batch consumer request.
- **Dependency:** Optional.
- **Owner:** JUR.
- **Consumer:** Payroll, compliance, and reporting modules resolving for many scopes.
- **Purpose:** Resolve up to the configured batch maximum of scopes in one request with per-item
  results.
- **Trigger:** Payroll run preparation, population validation, or impact assessment.
- **Request:** `{"batch_id":"string(64)","consumer_module":"PYR","consumer_version":"5.1.0",
  "domain_code":"PAYROLL","as_of_date":"2026-11-01","items":[{"scope_type":"EMPLOYEE",
  "scope_ref":"uuid"},...]}`.
- **Response:** `{"batch_id":"...","accepted":412,"resolved":409,"unresolved":3,"results":[...]}` with
  one result per item, including the per-item error and resolution id.
- **Business errors:** Per-item errors are returned in the result; a batch-level JUR-E-028 is returned
  only when the batch header, size, or format is invalid.
- **Idempotency:** The key is `batch_id + item scope + as_of_date`. A replay returns the original
  per-item results.
- **Timing:** Before the payroll run; partial success is allowed and the consumer must not process an
  unresolved item.
- **Standalone stub:** The fixture resolver iterates the same items and returns deterministic
  per-item results for up to 10 items.
- **Data ownership:** As EXT-JUR-CONSUMER-01.
- **Conformance scenarios:**
  1. 412 employees, 409 resolved and 3 unresolved → `resolved=409`, `unresolved=3`, and the three
     failing scope references are listed.
  2. 501 items when the maximum is 500 → whole batch rejected with JUR-E-028.
  3. Replay of a completed batch → identical per-item results and no new resolution records.

#### EXT-JUR-CONSUMER-03 — Explain a resolution (v1.0.0)

- **Direction:** Outbound response to an inquiry (consumer, controller, or auditor → JUR).
- **Dependency:** Optional.
- **Owner:** JUR.
- **Consumer:** Internal Auditor, External Auditor, Legal Entity Controller, consumer module.
- **Purpose:** Return the full evidence for an existing resolution without re-resolving.
- **Trigger:** Audit, dispute, controller review, or consumer support.
- **Request:** `{"resolution_id":"uuid","include_candidates":true,"include_entries":true}`.
- **Response:** The stored `ResolutionRecord` with path, candidates, applied overrides, protected
  rules, content hash, evidence hash, and status.
- **Business errors:** JUR-E-031 unknown resolution; retention expiry returns a metadata-only result
  with the retention end date.
- **Idempotency:** Read-only; repeating the request returns the same record.
- **Timing:** On demand; the record is available for the configured retention period.
- **Standalone stub:** The fixture resolver stores its last 100 records and serves them by id.
- **Data ownership:** Read-only; the caller must not alter the record.
- **Conformance scenarios:**
  1. Existing resolution → full evidence with the same hash as the original response.
  2. Unknown resolution id → JUR-E-031.
  3. A record whose pack version is `Superseded` → evidence still returns the original version and
     hash, marked `historical=true`.

#### 7.3.1 Consumer profiles

The profiles below are informative routing; the normative contract is EXT-JUR-CONSUMER-01.

| Consumer module | Domains typically requested | Typical as-of basis | Notes |
|---|---|---|---|
| FAS | `DEPRECIATION`, `CORPORATE_TAX` | Asset in-service date or depreciation period end | Uses the pack to select a method or tax treatment; FAS calculates and posts. |
| DEP | `DEPRECIATION` | Depreciation period date | Uses the pack for method and jurisdiction context; DEP calculates, FAS posts. |
| PYR | `PAYROLL`, `LABOR`, `SOCIAL_SECURITY` | Pay period end or pay date | Uses the pack for statutory parameters; PYR calculates and posts. |
| PSC | `PAYROLL` | Script effective date | Resolves the jurisdiction context for a script version. |
| UPR | `PAYROLL`, `LABOR`, `SOCIAL_SECURITY` | Wage period or filing date | Uses UAE packs; UPR calculates obligations and files. |
| SRC | `PAYROLL`, `LABOR`, `SOCIAL_SECURITY` | Wage period or filing date | Uses Saudi packs; SRC calculates obligations and files. |
| VAT | `VAT`, `EINVOICING`, `WITHHOLDING` | Tax point date | Determines tax and prepares returns; ACR and ACP post. |
| UEI | `EINVOICING`, `VAT` | Invoice issue date | Validates and transmits; ACR and ACP post. |
| ZAT | `EINVOICING`, `VAT` | Invoice issue date | Generates and clears; ACR and ACP post. |
| GED | `EMPLOYEE_DOCUMENTS`, `LABOR` | Document issue or expiry date | Applies document checklists; GED owns the register. |

### 7.4 Published Events

All events are business facts in the past tense. Each event has a version, an `event_id` used as the
idempotency key, an ordering key, and a payload. Consumers must tolerate unknown optional fields,
ignore duplicate `event_id`, and process out-of-order events by comparing the event's effective date
and sequence with their stored state. JUR never publishes secrets, full document images, or unmasked
personal identifiers.

#### 7.4.1 `evt.jur.jurisdiction.published` (v1.0.0)

- **Trigger:** A jurisdiction becomes `Active`.
- **Ordering key:** `jurisdiction_id`.
- **Idempotency key:** `event_id`.
- **Consumers:** All consumer modules and reporting.
- **Duplicate behavior:** Replay is a no-op; the consumer keeps one jurisdiction record.
- **Payload:**

```json
{
  "event_id": "uuid",
  "jurisdiction_id": "uuid",
  "code": "AE-AJ",
  "level": "SUBDIVISION",
  "parent_code": "AE",
  "iso_country_code": "AE",
  "iso_subdivision_code": "AE-AJ",
  "effective_from": "2019-01-01",
  "effective_to": null,
  "aliases": ["UAE_AJM", "AJMAN"],
  "occurred_at": "2026-12-07T09:00:00+04:00"
}
```

#### 7.4.2 `evt.jur.jurisdiction.changed` (v1.0.0)

- **Trigger:** A jurisdiction attribute, alias, authority, parent, or status changes.
- **Ordering key:** `jurisdiction_id`.
- **Idempotency key:** `event_id`.
- **Consumers:** All consumer modules and reporting.
- **Duplicate behavior:** Replay is a no-op; out-of-order changes are applied only if the event's
  `effective_from` is later than the consumer's stored effective date for the same change type.
- **Payload:**

```json
{
  "event_id": "uuid",
  "jurisdiction_id": "uuid",
  "code": "AE-AJ",
  "change_type": "ALIAS_CHANGE|ATTRIBUTE_CHANGE|AUTHORITY_CHANGE|PARENT_CHANGE|STATUS_CHANGE",
  "effective_from": "2026-11-01",
  "before_summary": "string(400)",
  "after_summary": "string(400)",
  "source_id": "uuid|null",
  "occurred_at": "2026-12-07T09:00:00+04:00"
}
```

#### 7.4.3 `evt.jur.assignment.changed` (v1.0.0)

- **Trigger:** An assignment becomes `Active`, `Suspended`, or `Ended`.
- **Ordering key:** `scope_type + scope_ref`.
- **Idempotency key:** `event_id`.
- **Consumers:** All consumer modules.
- **Duplicate behavior:** Replay is a no-op; an older event for the same assignment does not
  overwrite a newer status.
- **Payload:**

```json
{
  "event_id": "uuid",
  "assignment_id": "uuid",
  "scope_type": "LEGAL_ENTITY",
  "scope_ref": "uuid",
  "jurisdiction_code": "AE-AJ",
  "priority": 10,
  "status": "Active|Suspended|Ended",
  "effective_from": "2026-01-01",
  "effective_to": null,
  "occurred_at": "2026-12-07T09:00:00+04:00"
}
```

#### 7.4.4 `evt.jur.rule_pack.published` (v1.0.0)

- **Trigger:** A pack version reaches `Approved` and is sealed.
- **Ordering key:** `pack_key`.
- **Idempotency key:** `event_id`.
- **Consumers:** Consumer modules, reporting, audit.
- **Duplicate behavior:** Replay is a no-op; the consumer keeps the highest version for the same
  effective date and reports a duplicate approval as an exception.
- **Payload:**

```json
{
  "event_id": "uuid",
  "pack_key": "AE-VAT-STANDARD",
  "domain_code": "VAT",
  "jurisdiction_code": "AE",
  "version": "4.0.0",
  "version_id": "uuid",
  "effective_from": "2026-01-01",
  "effective_to": "2026-10-31",
  "content_hash": "<64 hex>",
  "occurred_at": "2026-12-07T09:00:00+04:00"
}
```

#### 7.4.5 `evt.jur.rule_pack.activated` (v1.0.0)

- **Trigger:** A version becomes effective for a target, including a canary start and a rollback.
- **Ordering key:** `pack_key + target_ref`.
- **Idempotency key:** `event_id`.
- **Consumers:** Consumer modules, reporting, audit.
- **Duplicate behavior:** Replay is a no-op; a later activation for the same target supersedes the
  earlier one by `effective_from`.
- **Payload:**

```json
{
  "event_id": "uuid",
  "activation_id": "uuid",
  "pack_key": "AE-VAT-STANDARD",
  "version": "6.0.0",
  "target_type": "LEGAL_ENTITY|LOCATION|JURISDICTION",
  "target_refs": ["uuid"],
  "effective_from": "2026-11-01",
  "rollback": false,
  "rollback_to_version": null,
  "occurred_at": "2026-12-07T09:00:00+04:00"
}
```

#### 7.4.6 `evt.jur.rule_pack.superseded` (v1.0.0)

- **Trigger:** A predecessor version is replaced at the successor's effective date.
- **Ordering key:** `pack_key`.
- **Idempotency key:** `event_id`.
- **Consumers:** Consumer modules, reporting, audit.
- **Duplicate behavior:** Replay is a no-op; the consumer records the earliest supersession date
  received for the pair.
- **Payload:**

```json
{
  "event_id": "uuid",
  "pack_key": "AE-VAT-STANDARD",
  "from_version": "4.0.0",
  "to_version": "6.0.0",
  "superseded_at": "2026-11-01",
  "occurred_at": "2026-12-07T09:00:00+04:00"
}
```

#### 7.4.7 `evt.jur.override.approved` (v1.0.0)

- **Trigger:** A local override becomes `Active`.
- **Ordering key:** `jurisdiction_code + base_pack_key`.
- **Idempotency key:** `event_id`.
- **Consumers:** Consumer modules, reporting, audit.
- **Duplicate behavior:** Replay is a no-op; an expired override event is retained for evidence but
  does not change current resolution.
- **Payload:**

```json
{
  "event_id": "uuid",
  "override_id": "uuid",
  "jurisdiction_code": "AE-AJ-FZ-AFZ",
  "base_pack_key": "AE-PAYROLL-STANDARD",
  "base_version": "2.0.0",
  "effective_from": "2026-03-01",
  "effective_to": "2026-12-31",
  "changed_rule_keys": ["PAYROLL_FILE_VARIANT"],
  "mandatory_protected": ["WPS_DEADLINE_DAY", "EOSB_MIN_SERVICE_MONTHS"],
  "occurred_at": "2026-12-07T09:00:00+04:00"
}
```

#### 7.4.8 `evt.jur.change_notice.published` (v1.0.0)

- **Trigger:** A material change notice becomes `Published`.
- **Ordering key:** `jurisdiction_id`.
- **Idempotency key:** `event_id`.
- **Consumers:** Consumer modules, legal-entity controllers, audit.
- **Duplicate behavior:** Replay is a no-op; a newer notice for the same jurisdiction and domain
  replaces the acknowledgement target, not the prior notice.
- **Payload:**

```json
{
  "event_id": "uuid",
  "notice_id": "uuid",
  "jurisdiction_code": "AE",
  "domain_code": "VAT",
  "change_type": "EFFECTIVE_DATE_CHANGE",
  "effective_from": "2026-11-01",
  "summary": "string(600)",
  "affected_scope_count": 12,
  "acknowledgement_required": true,
  "occurred_at": "2026-12-07T09:00:00+04:00"
}
```

#### 7.4.9 `evt.jur.resolution.conflicted` (v1.0.0)

- **Trigger:** A resolution returns `Conflicted`.
- **Ordering key:** `scope_type + scope_ref`.
- **Idempotency key:** `event_id`.
- **Consumers:** Consumer modules, Global Process Owner, audit.
- **Duplicate behavior:** Replay is a no-op; repeated conflicts for the same open conflict do not
  create new alerts.
- **Payload:**

```json
{
  "event_id": "uuid",
  "resolution_id": "uuid",
  "scope_type": "LEGAL_ENTITY",
  "scope_ref": "uuid",
  "domain_code": "PAYROLL",
  "as_of_date": "2026-07-01",
  "conflict_ids": ["uuid"],
  "severity": "Blocking",
  "occurred_at": "2026-12-07T09:00:00+04:00"
}
```

### 7.5 Consumed Events

JUR consumes two optional events. It does not require them to operate. Unknown events are ignored;
duplicates are ignored by `event_id`; an event older than the stored effective date for the same
object is ignored and recorded as stale.

#### 7.5.1 `evt.mdm.legal_entity.changed` (v1.0.0, optional)

- **Producer:** Organization master data.
- **Trigger:** Legal entity created, changed, merged, or closed.
- **Ordering key:** `legal_entity_id`.
- **Payload:** `event_id`, `legal_entity_id`, `change_type`, `effective_date`,
  `registration_country`, `registration_subdivision`, `status`.
- **JUR behavior:** Refresh `LegalEntityView`. If the registration country or subdivision changes,
  keep existing assignments unchanged and raise a `SCOPE_MISSING` or warning for controller review;
  never rewrite historical assignments.
- **Duplicate/out-of-order:** Duplicate no-op; older `effective_date` than the stored view is
  ignored and logged.
- **Unknown event:** Ignored with an audit note.

#### 7.5.2 `evt.mdm.location.changed` (v1.0.0, optional)

- **Producer:** Organization location master data.
- **Trigger:** Location created, moved, or closed.
- **Ordering key:** `location_id`.
- **Payload:** `event_id`, `location_id`, `legal_entity_id`, `change_type`, `effective_date`,
  `country_code`, `subdivision_code`, `free_zone_code`, `status`.
- **JUR behavior:** Refresh `LocationView`; flag assignments whose location no longer matches the
  assignment jurisdiction; do not change them automatically.
- **Duplicate/out-of-order:** Duplicate no-op; older effective date ignored.
- **Unknown event:** Ignored with an audit note.

### 7.6 General Ledger Posting Contract

#### 7.6.1 No-posting statement

**JUR posts no journals.** The module has no journal schema, no debit or credit lines, no account
purposes, no posting date, no accounting period, no reversal entry, and no reconciliation posting.
It never writes to the General Ledger and never emits an event that the General Ledger treats as a
posting instruction. A jurisdiction change, a pack activation, an override, an assignment change, a
resolution, a conflict, and a retirement have **no accounting consequence in JUR**.

This is a deliberate boundary, not an omission:

- A payroll pack may contain `MONEY` or `RATE` entries, but JUR does not calculate a payroll amount,
  a contribution, a liability, or a payment. Payroll calculates; Payroll posts.
- A VAT pack may contain a standard rate, but JUR does not determine tax, calculate tax, or post
  input or output tax. The tax capability determines; ACR and ACP post.
- A depreciation pack may contain a method or a useful-life convention, but JUR does not calculate
  depreciation or post it. The depreciation and fixed-asset capabilities calculate; Fixed Assets
  posts.
- An e-invoicing pack may contain a document field rule, but JUR does not validate, generate, clear,
  or transmit an invoice. The e-invoicing capabilities do; ACR and ACP post the underlying receivable,
  payable, and tax.
- An employee-document pack may contain a document checklist, but JUR does not validate a document,
  calculate an expiry, or block a payroll. The document capability owns the register.

The accounting consequences of a consumer's business event are governed by that consumer's own
posting contract. JUR neither supplies nor approves a journal.

#### 7.6.2 What JUR exports instead

For every resolution, JUR exports the following **regulatory supply**, which is not a financial
document and carries no monetary posting:

```json
{
  "resolution_id": "uuid",
  "domain_code": "PAYROLL",
  "as_of_date": "2026-11-01",
  "jurisdiction": {"code": "AE-AJ", "path": ["AE-AJ", "AE", "GCC", "GLOBAL"]},
  "pack": {"pack_key": "AE-PAYROLL-STANDARD", "version": "2.0.0",
           "content_hash": "<64 hex>", "effective_from": "2026-01-01",
           "effective_to": "2026-12-31"},
  "entries": [
    {"rule_key": "WPS_DEADLINE_DAY", "value_type": "INTEGER", "value": "1",
     "unit": "DAY", "mandatory_level": "COUNTRY", "constraint_direction": "MAXIMUM",
     "source_id": "uuid"}
  ],
  "overrides_applied": ["uuid"],
  "mandatory_protected": ["WPS_DEADLINE_DAY"],
  "evidence_hash": "<64 hex>",
  "status": "Resolved"
}
```

The export carries: identity of the resolution, jurisdiction path, pack identity and hash, effective
window, typed entries, applied overrides, protected mandatory keys, and evidence hash. It carries no
amounts, no accounts, no debit or credit direction, no currency conversion, and no posting date.

#### 7.6.3 Prohibited postings

| Business event | Accounting consequence | JUR role |
|---|---|---|
| Jurisdiction created, changed, or retired | None | Publishes a change event. |
| Pack version approved or activated | None | Publishes a pack event and supplies entries. |
| Override approved or expired | None | Supplies the override in resolution evidence. |
| Assignment changed | None | Publishes an assignment event. |
| Resolution requested or returned | None | Creates immutable evidence. |
| Conflict detected or resolved | None | Publishes or closes a conflict; no journal. |
| Legal review completed | None | Stores review evidence. |
| Retention hold placed or released | None | Restricts deletion; no journal. |

#### 7.6.4 Accounting-neutrality test

A reviewer can verify the boundary by confirming that no JUR entity contains an account code, a
ledger identifier, a debit or credit amount, a posting date, or a period identifier, and that no JUR
event payload contains a journal reference. The only monetary fields in JUR are `MONEY` and `RATE`
rule-entry values, which are opaque configuration transported to a consumer and never aggregated,
converted, or posted.

### 7.7 Standalone and Degraded Modes

JUR has no Required peer. Every mode below is permitted in production with the stated control; none
is development-only. The mode is recorded on each resolution and in the change history.

| Mode | Capability lost | What still works | How the actor is informed | Data retained | Production allowed |
|---|---|---|---|---|---|
| Fully standalone, no consumer modules | No resolution requests from other modules | Hierarchy, registry, validation, manual resolution, reports | Registry status report shows "no consumer requests in period" | All registry and evidence | Yes |
| No legal-entity or location master | No automatic scope synchronization | Assignments from governed import; resolution for imported scopes | Scope record is marked `IMPORTED` and stale after the configured interval | Import batch and provenance | Yes, with import control |
| No pack provider | No automated pack publication | Manual pack entry with source, review, and hash | Pack version is marked `MANUAL_PUBLICATION` | Full manual evidence | Yes, with legal review |
| No document-management evidence store | No linked evidence document | Evidence reference and classification metadata only | Activation requires a manual attestation that the evidence exists | Reference, classification, attestation | Yes, with attestation |
| No external authority portal | No online source retrieval | Sources recorded from published instruments and manual copies | Source is marked `OFFLINE_EVIDENCE` | Source metadata and evidence reference | Yes |
| No tax/labour/e-invoicing authority integration | No automated change feed | Manual change notices and effective-date monitoring | Change calendar shows manual review dates | Notices and calendar | Yes |
| No consumer calculation capability | No downstream use of the pack | Registry and evidence remain authoritative | Resolution report shows "no consumer application" | All packs and evidence | Yes, registry only |

**Degraded behavior for a consumer when JUR is unavailable.** A consumer may use its last stored
`ResolutionRecord` for the same scope, domain, and as-of date if it is no more than the configured
maximum age and no change notice has been received for that scope and date. If neither condition
holds, the consumer blocks the regulatory calculation and informs the actor in business terms. A
consumer must never invent a pack, a rate, or a jurisdiction when JUR is unavailable.

### 7.8 Contract Test Scenarios

The scenarios below are the minimum acceptance suite. They use the local stub resolver and the local
fixtures; no peer implementation is required. `S` numbers are the acceptance evidence identifiers.

| ID | Interface or event | Given | When | Then |
|---|---|---|---|---|
| JUR-S01 | EXT-JUR-CONSUMER-01 | `AE-VAT-STANDARD` 4.0.0 active 2026-01-01..2026-10-31 and 6.0.0 from 2026-11-01; `LE-100` assigned to `AE-AJ` | Resolve VAT for `LE-100` on 2026-10-31 | `Resolved`, version 4.0.0, path `AE-AJ → AE`, hash matches. |
| JUR-S02 | EXT-JUR-CONSUMER-01 | Same data | Resolve with `jurisdiction_code=" uae_ajm "` and no scope on 2026-06-15 | Alias resolves to `AE-AJ`; pack from `AE`; evidence names `UAE_AJM`. |
| JUR-S03 | EXT-JUR-CONSUMER-01 | Version 3.0.0 Superseded for 2025 | Resolve as of 2025-06-30 | Version 3.0.0 returned with `historical=true`. |
| JUR-S04 | EXT-JUR-CONSUMER-01 | Version 6.0.0 Approved for 2026-11-01 | Resolve as of 2026-12-01 on 2026-10-01 | Version 6.0.0 returned with `scheduled=true`. |
| JUR-S05 | EXT-JUR-CONSUMER-01 | No pack for the domain and date | Resolve | `Unresolved` with JUR-E-018; no entries. |
| JUR-S06 | EXT-JUR-CONSUMER-01 | `LE-200` assigned to `AE-AJ` and `AE-DU`, both priority 10, overlapping 2026-06-01..2026-12-31 | Resolve on 2026-07-01 | `Conflicted` with JUR-E-022; conflict lists 214-day overlap. |
| JUR-S07 | EXT-JUR-CONSUMER-01 | Payroll base with `WPS_DEADLINE_DAY=1`, direction `MAXIMUM` | Resolve with an Ajman free-zone override proposing 5 | JUR-E-019; protected key listed; override not applied. |
| JUR-S08 | EXT-JUR-CONSUMER-01 | Payroll base with a non-mandatory `PAYROLL_FILE_VARIANT` | Resolve with an approved AFZ override | Override applied; evidence lists override id and expiry. |
| JUR-S09 | EXT-JUR-PROVIDER-01 | Existing version 4.0.0 | Publish the same `pack_key + version + content_hash` | Existing version returned; no duplicate; hash unchanged. |
| JUR-S10 | EXT-JUR-PROVIDER-01 | Manifest with subdivision `SA-01` under country `AE` | Publish | JUR-E-007; no version created. |
| JUR-S11 | EXT-JUR-MDM-01 | Synced legal entity `LE-100` version `v7` | Replay version `v7` | `accepted_count` unchanged; no duplicate view; assignments unchanged. |
| JUR-S12 | EXT-JUR-CONSUMER-01 | Pack maximum consumer version 4.0.0 | Resolve with consumer 4.1.0 | JUR-E-017; status `Unresolved`. |
| JUR-S13 | EXT-JUR-CONSUMER-03 | Existing resolution | Explain by id | Same evidence hash and version as the original response. |
| JUR-S14 | EXT-JUR-CONSUMER-02 | 412 items, 3 unresolved | Batch resolve | `resolved=409`, `unresolved=3`; unresolved items listed; no partial pack applied. |
| JUR-S15 | Events | `evt.jur.rule_pack.activated` delivered twice | Consumer processes both | Second delivery is a no-op; one activation recorded. |
| JUR-S16 | Events | `evt.jur.assignment.changed` with an older effective date than the stored one | Consumer processes it | Event ignored as stale; current assignment unchanged. |
| JUR-S17 | JUR-CALC-006 | Canonical payload in the calculation rule | Hash recomputed after approval | Digest equals `2ccab2b5...b8853b8f`; a value change produces a mismatch and JUR-E-024. |
| JUR-S18 | JUR-FR-036 | 4.0.0 active 2026-01-01..2026-12-31; 6.0.0 starts 2026-11-01 | Resolve 2026-10-31 and 2026-11-01 | 4.0.0 then 6.0.0; 304 days plus 61 days equals 365. |

---

## 8. Reports and Inquiries

Every report reads the same governed records that resolution uses. Dates are inclusive; a report
parameter of "current" uses the business date, not the system clock. Reports do not calculate
regulatory amounts.

#### JUR-RPT-001 — Jurisdiction map

- **Business question:** Which geographies are represented, how are they nested, and which are
  active?
- **Grain:** One row per jurisdiction path from `GLOBAL` to the node.
- **Parameters:** Level, country, status, as-of date.
- **Columns:** Canonical code, name, level, parent code, path, depth, specificity score, status,
  effective from/to, successor code.
- **Totals:** Count of active jurisdictions by level and country.
- **Drill-down:** Jurisdiction record, aliases, attributes, authorities.
- **Recipients:** Regulatory Compliance Administrator, Legal Entity Controller, Internal Auditor.
- **Reconciliation:** The count of active country nodes reconciles to the active legal-entity
  registration countries plus intentionally unassigned geographies.

#### JUR-RPT-002 — Attribute and authority directory

- **Business question:** Which language, currency, calendar, time zone, and authorities apply to a
  jurisdiction on a date?
- **Grain:** One row per jurisdiction, attribute type, and effective window; one row per authority
  type and window.
- **Parameters:** Jurisdiction, type, authority type, as-of date.
- **Columns:** Jurisdiction code, attribute or authority, value or name, source, effective from/to,
  status.
- **Totals:** Count of missing required attributes or authority types by country.
- **Drill-down:** Attribute, authority, source.
- **Recipients:** Regulatory Compliance Administrator, HRS, Payroll, Tax.
- **Reconciliation:** Every active country has the configured required attributes and authority
  types, or is reported as incomplete.

#### JUR-RPT-003 — Alias register

- **Business question:** Which codes resolve to which jurisdiction, and which have expired or
  collided?
- **Grain:** One row per alias.
- **Parameters:** Jurisdiction, alias type, language, status, as-of date, expiring within days.
- **Columns:** Alias, normalized alias, target canonical code, type, language, source, effective
  from/to, status, successor alias.
- **Totals:** Count by type and status; count of aliases expiring in the next 90 days.
- **Drill-down:** Alias and target jurisdiction.
- **Recipients:** Regulatory Compliance Administrator, Integration owners.
- **Reconciliation:** No normalized alias collides with another alias or canonical code for an
  overlapping date.

#### JUR-RPT-004 — Rule-pack inventory

- **Business question:** Which packs exist, for which jurisdiction and domain, and what is their
  current state?
- **Grain:** One row per pack.
- **Parameters:** Domain, jurisdiction, status, owner.
- **Columns:** Pack key, domain, jurisdiction, owner, status, current version, effective
  window, content hash, compatibility status, last change.
- **Totals:** Pack count by domain and jurisdiction; count without an active version.
- **Drill-down:** Pack, versions, entries, sources.
- **Recipients:** Regulatory Compliance Administrator, Global Process Owner, auditors.
- **Reconciliation:** Every active jurisdiction and active domain has a default pack or an explicit
  parent fallback; packs without an active version are listed.

#### JUR-RPT-005 — Rule-pack version history

- **Business question:** Which versions existed, when were they effective, who approved them, and
  what replaced them?
- **Grain:** One row per version.
- **Parameters:** Pack, domain, jurisdiction, status, effective date range.
- **Columns:** Version, status, effective from/to, entry count, mandatory count, source count,
  legal review outcome and validity, approved by/at, supersedes, superseded by, content hash.
- **Totals:** Version count by status; count with expired review.
- **Drill-down:** Version, entries, review, compatibility, activations.
- **Recipients:** Legal Counsel, Internal Auditor, External Auditor.
- **Reconciliation:** Global version windows have no gap or overlap over the report range; canary
  windows are target-scoped and reported separately.

#### JUR-RPT-006 — Effective-date calendar

- **Business question:** What changes in the next period, and what must be prepared?
- **Grain:** One row per scheduled activation, supersession, suspension, expiry, or retirement.
- **Parameters:** Date range, jurisdiction, domain, change type.
- **Columns:** Change type, object, jurisdiction, domain, effective date, status, owner, approval
  status, days remaining.
- **Totals:** Count by month and change type.
- **Drill-down:** Version, override, assignment, change notice.
- **Recipients:** Global Process Owner, Regulatory Compliance Administrator, consumer owners.
- **Reconciliation:** Every scheduled activation has a matching approved version and review; every
  expiry has a fallback.

#### JUR-RPT-007 — Assignment register

- **Business question:** Which jurisdiction governs each legal entity, branch, location, employee,
  party, asset, or transaction?
- **Grain:** One row per assignment.
- **Parameters:** Scope type, scope reference, jurisdiction, status, as-of date, effective range.
- **Columns:** Assignment id, scope type, scope reference, jurisdiction, basis, priority, effective
  from/to, status, evidence, approver.
- **Totals:** Count by scope type and jurisdiction; count ending in the next 90 days.
- **Drill-down:** Assignment, scope view, conflict history.
- **Recipients:** Legal Entity Controller, Regulatory Compliance Administrator, Internal Auditor.
- **Reconciliation:** Every active scope in a regulated domain has an assignment or a derived
  jurisdiction, or appears in RPT-008.

#### JUR-RPT-008 — Unassigned and unverified scope

- **Business question:** Which scopes have no jurisdiction and which assignments rest on stale or
  unverified scope data?
- **Grain:** One row per scope object.
- **Parameters:** Scope type, legal entity, domain, staleness threshold.
- **Columns:** Scope type, reference, legal entity, registration or location geography, derived
  jurisdiction, last sync, reason unassigned, suggested action.
- **Totals:** Count by scope type and reason.
- **Drill-down:** Scope view, assignment creation.
- **Recipients:** Master Data Steward, Legal Entity Controller.
- **Reconciliation:** The count of unassigned active scopes is zero for production-regulated domains
  before a payroll, tax, or e-invoicing period closes.

#### JUR-RPT-009 — Assignment and override conflict

- **Business question:** Which active records compete, and what must be corrected?
- **Grain:** One row per conflict.
- **Parameters:** Severity, status, jurisdiction, domain, as-of date.
- **Columns:** Conflict type, severity, object references, overlap start/end, days, status, owner,
  resolution note, effective correction date.
- **Totals:** Count by severity and type; blocking count must be zero for a production release.
- **Drill-down:** Competing assignments or overrides.
- **Recipients:** Global Process Owner, Regulatory Compliance Administrator.
- **Reconciliation:** The blocking count in the report equals the count of resolutions refused with
  JUR-E-022 or JUR-E-023 in the period.

#### JUR-RPT-010 — Override register

- **Business question:** Which local deviations exist, why, and when do they expire?
- **Grain:** One row per override.
- **Parameters:** Jurisdiction, domain, base pack, status, expiry range.
- **Columns:** Override id, jurisdiction, base pack and version, changed keys, mandatory protected
  keys, source, justification, approval, effective from/to, days to expiry, status.
- **Totals:** Count by jurisdiction and domain; count expiring in 30 days.
- **Drill-down:** Override, source, approval, resolution evidence.
- **Recipients:** Legal Counsel, Global Process Owner, Internal Auditor.
- **Reconciliation:** Every active override is inside its base version window and has a source and
  approval; expired overrides are no longer applied.

#### JUR-RPT-011 — Mandatory-rule protection report

- **Business question:** Which mandatory rules were protected, challenged, or made stricter locally?
- **Grain:** One row per mandatory rule interaction.
- **Parameters:** Jurisdiction, domain, rule key, date range, outcome.
- **Columns:** Rule key, base value, mandatory level, direction, proposed override, outcome,
  override id, actor, evidence.
- **Totals:** Count of blocked attempts, no-op attempts, and stricter-local approvals.
- **Drill-down:** Base entry, override, resolution evidence.
- **Recipients:** Legal Counsel, Compliance, auditors.
- **Reconciliation:** Every blocked attempt has a JUR-E-019 and no active override for that key and
  window.

#### JUR-RPT-012 — Resolution evidence

- **Business question:** Why did a scope receive a pack on a date?
- **Grain:** One row per resolution record, with nested path and candidates.
- **Parameters:** Resolution id, scope, domain, as-of date, consumer, status, date range.
- **Columns:** Resolution id, request, consumer, scope, domain, as-of date, selected jurisdiction,
  selected version, content hash, path, override count, protected keys, status, evidence hash.
- **Totals:** Count by status and consumer.
- **Drill-down:** Pack version, assignment, override, conflict.
- **Recipients:** Internal Auditor, External Auditor, Legal Entity Controller.
- **Reconciliation:** Every resolved consumer transaction in the period has a resolution id; the
  evidence hash recomputes.

#### JUR-RPT-013 — Resolution gap and unresolved report

- **Business question:** Which requests could not be resolved, and why?
- **Grain:** One row per unresolved or conflicted resolution.
- **Parameters:** Domain, jurisdiction, consumer, reason, date range.
- **Columns:** Resolution id, scope, domain, as-of date, status, error, reason, missing pack or
  conflict, days open, owner.
- **Totals:** Count by reason and consumer; zero is the target for production scopes.
- **Drill-down:** Missing pack, conflict, assignment.
- **Recipients:** Global Process Owner, Consumer owners.
- **Reconciliation:** Every unresolved request has an owner and a remediation date before the next
  regulatory deadline.

#### JUR-RPT-014 — Legal review status

- **Business question:** Which active or approved versions have a review that is missing, expiring,
  conditional, or withdrawn?
- **Grain:** One row per version.
- **Parameters:** Jurisdiction, domain, review status, expiry window.
- **Columns:** Pack, version, review outcome, reviewer role, review date, valid until, days
  remaining, scope, conditions, status.
- **Totals:** Count by review status and days remaining.
- **Drill-down:** Review, source, version.
- **Recipients:** Legal Counsel, Regulatory Compliance Administrator.
- **Reconciliation:** Every active version has a Current review; no version is active with a review
  expiring before its effective start.

#### JUR-RPT-015 — Source coverage and evidence

- **Business question:** Which entries rely on which sources, and where is evidence missing?
- **Grain:** One row per source and cited entry.
- **Parameters:** Authority, instrument type, jurisdiction, domain, evidence status.
- **Columns:** Source, authority, instrument, reference, publication date, legal effective date,
  language, locator, evidence reference, cited entry count, status.
- **Totals:** Count of entries with and without evidence; count of sources withdrawn.
- **Drill-down:** Source, evidence document, entries.
- **Recipients:** Legal Counsel, auditors.
- **Reconciliation:** Every mandatory entry has a source at or above its level; no withdrawn source
  supports an active version.

#### JUR-RPT-016 — Compatibility matrix

- **Business question:** Which consumer versions can use which pack versions?
- **Grain:** One row per pack version and consumer module.
- **Parameters:** Domain, consumer, compatibility status, effective date.
- **Columns:** Pack, version, consumer, min version, max version, required packs, status, conditions,
  assessed by/at.
- **Totals:** Count of incompatible and conditional combinations.
- **Drill-down:** Version, compatibility record.
- **Recipients:** Consumer owners, Global Process Owner.
- **Reconciliation:** No active version is incompatible with a consumer version in production use.

#### JUR-RPT-017 — Impact analysis

- **Business question:** If this version or override is activated, which scopes and consumers are
  affected?
- **Grain:** One row per affected scope, plus summary counts.
- **Parameters:** Candidate version or override, effective window, domain.
- **Columns:** Scope type, scope reference, legal entity, current jurisdiction, current version,
  proposed version, affected from, consumer modules, expected action.
- **Totals:** Counts by scope type and consumer; unknown counts explicitly marked.
- **Drill-down:** Assignment, version, resolution.
- **Recipients:** Global Process Owner, Legal Entity Controller, consumer owners.
- **Reconciliation:** The affected scope count equals the number of active assignments in the
  jurisdiction subtree for the window.

#### JUR-RPT-018 — Change notice and acknowledgement

- **Business question:** Which changes were announced, who acknowledged them, and which are overdue?
- **Grain:** One row per notice and affected scope.
- **Parameters:** Jurisdiction, domain, change type, acknowledgement status, date range.
- **Columns:** Notice, change type, effective date, summary, affected scope, published at,
  acknowledgement required, acknowledged by/at, days overdue.
- **Totals:** Count acknowledged, outstanding, and overdue.
- **Drill-down:** Notice, scope, resolution.
- **Recipients:** Global Process Owner, Legal Entity Controller, auditors.
- **Reconciliation:** Every scope with a material change either acknowledges before the effective
  date or is escalated under §9.2.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| ID | Incompatible capability pair | Reason | Exception |
|---|---|---|---|
| JUR-SOD-001 | Author a pack version / record its legal review | The reviewer must independently test the author's source interpretation. | None. |
| JUR-SOD-002 | Record the legal review / approve the same version | Approval must consider an independent review. | None. |
| JUR-SOD-003 | Approve a version / activate the same version | Activation is a separate operational decision. | Dual control with a second approver recorded in the activation. |
| JUR-SOD-004 | Request an override / approve the same override | The requester must not be the sole approver of a deviation from the base pack. | Dual control by Global Process Owner and Legal Counsel. |
| JUR-SOD-005 | Maintain an assignment / resolve the conflict it creates | The conflict resolver must be independent of the assignment author. | Global Process Owner resolution with a written rationale. |
| JUR-SOD-006 | Place a legal hold / release the same hold | Release must be independently authorized. | Legal Counsel release with authority evidence. |

An actor may hold several roles, but the pair above must be performed by different actors on the same
object. A dual-control exception records both actors, the reason, and the scope; it does not erase
the audit trail.

### 9.2 Approval Matrix

| Decision | Approver(s) | Threshold or scope | Evidence |
|---|---|---|---|
| Jurisdiction activation | Regulatory Compliance Administrator | Any new or changed geography | Completeness check, legal basis, source. |
| Pack version with non-mandatory entries | Regulatory Compliance Administrator with a Current legal review | Any domain | Review, compatibility, hash. |
| Pack version with country, bloc, or global mandatory entries | Legal Counsel and Global Process Owner, dual approval | Any mandatory entry | Dual approval, source at the mandatory level, review covering mandatory entries. |
| Local override | Legal Counsel and Global Process Owner | Any override; mandatory local changes additionally require the country pack owner | Justification, source, impact, expiry, mandatory check. |
| Canary activation | Global Process Owner and Regulatory Compliance Administrator | Up to the configured canary maximum | Rollout plan, rollback target, monitoring window. |
| Full rollout after canary | Global Process Owner | Any | Canary comparison evidence. |
| Rollback | Global Process Owner and Regulatory Compliance Administrator | Any production activation | Reason, prior version, affected scopes. |
| Accepted conflict risk | Global Process Owner and Legal Counsel | Any blocking conflict accepted instead of corrected | Written rationale, compensating control, review date. |
| Conflict resolution | Regulatory Compliance Administrator | Blocking or warning conflict | Corrective record, effective date, verification. |
| Legal hold release | Legal Counsel and Internal Auditor | Any hold | Legal basis, release reason, different actor from placer. |
| Retention exception | Legal Counsel | Any object past retention | Legal basis, authority, review date. |

Approval authority is scoped to the legal entities and jurisdictions named in the approval. An
approver cannot approve beyond the scope of the role assignment. Delegation is permitted only with a
recorded delegate, period, and scope; the delegate must still satisfy §9.1.

### 9.3 Audit Trail

The following facts are immutable and retained as audit evidence:

1. Every jurisdiction, alias, attribute, authority, domain, pack, version, entry, source, review,
   compatibility, override, assignment, activation, conflict, resolution, notice, and hold record,
   with its creation and change history.
2. The actor, role, timestamp, action, object, before summary, after summary, reason, and source for
   every governed change.
3. The content hash of every approved, active, superseded, or retired version, and the evidence hash
   of every resolution.
4. The legal source citation, review outcome, review validity, and approval evidence for every pack
   version.
5. The assignment, derived basis, candidates, path, overrides, protected rules, and conflicts for
   every resolution.
6. The canary targets, monitoring window, rollback target, and outcome for every activation.
7. The acknowledgement, overdue escalation, and closure for every change notice.
8. The placement and release of every legal hold.

Audit evidence is viewable by Internal Auditor, External Auditor within an engagement, Legal Counsel,
and the Global Process Owner. It is read-only. An actor cannot edit or delete an audit entry; a
correction is a new entry that references the prior one. Audit evidence carries the resolution or
version reference, not a copy of consumer transaction data.

### 9.4 Reconciliation and Period Controls

JUR has no accounting period and no ledger balance. Its period controls are regulatory calendar
controls:

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Active jurisdiction coverage vs active legal entities and locations | Monthly and before each payroll/tax period | Zero unassigned production scopes | Create or correct assignments; escalate to the Legal Entity Controller. |
| Active pack coverage vs active jurisdictions and domains | Monthly and before each effective date | Zero gaps for the next 12 months | Publish, approve, and activate a covering version; or record an approved retirement. |
| Version windows vs effective-date calendar | Before every activation and monthly | Zero overlap and zero unintended gap for global coverage; canary windows verified per target | Correct the window through a new approval; never edit sealed content; end or complete the canary. |
| Alias uniqueness and expiry | Monthly | Zero collisions; zero expired aliases in active use | End the duplicate; publish a successor alias; notify consumers. |
| Hash integrity for Active and Approved versions | At activation and monthly | Zero mismatches | Restore the sealed content; if not possible, suspend the version and create a corrected one. |
| Legal review currency | Monthly and before activation | Zero active versions with an expired review | Renew the review or suspend the version. |
| Activation state vs effective date | Daily during a rollout | Zero active versions outside their window; zero canary targets beyond the maximum | Correct the activation; roll back if the canary is invalid. |
| Resolution evidence completeness | Monthly | Zero resolved records without a version or hash | Re-resolve or correct the evidence; investigate the cause. |

A break is recorded with an owner, a due date, and an escalation. A blocking break prevents the
affected pack from being used in a production resolution and is reported to the Global Process Owner.
There is no "period close" that hides a break; the registry must be clean before a downstream
regulatory period is certified.

### 9.5 Compliance and Retention

1. **Retention.** Jurisdictions, aliases, attributes, authorities, domains, packs, versions, sources,
   reviews, compatibility records, overrides, assignments, conflicts, resolution records, notices,
   and holds are retained for at least 10 years after the end of the later of the effective window
   and the last use in a resolution, unless a longer statutory period applies.
2. **Legal hold.** An Active hold prevents deletion, retirement, or purge. Release requires a
   different actor and a legal basis. A released hold remains visible in history.
3. **Evidence.** The legal source, review, approval, and resolution evidence remain linked and
   readable for the retention period, even after a version is superseded or retired.
4. **Privacy.** JUR stores identifiers and references, not employee personal data, document images,
   payroll amounts, or taxpayer credentials. Where a scope reference is personal data, it is masked
   in reports unless the viewer has the business need.
5. **Jurisdiction of the record.** Retention follows the strictest applicable jurisdiction among the
   legal entities affected, recorded on the retention policy. A jurisdiction-specific retention rule
   is a `DATA_PROTECTION` or `CUSTOM` domain entry, effective-dated, not a hard-coded constant.
6. **No legal advice.** The module records sources and reviews; it does not provide legal, tax, or
   accounting advice. Ambiguity is raised as an open question under §12.
7. **Audit access.** Internal and External Auditors can read evidence without the ability to change
   it. Access is scoped to the engagement and the legal entities under review.

---

## 10. Configuration Parameters

Configuration values are business policy. They are effective-dated, scoped, and auditable; a change
is recorded with actor, date, reason, and prior value. Values marked **fixed** cannot be changed in
this specification version because consumers rely on them for evidence reproducibility.

| ID | Parameter | Type / default | Allowed values | Scope | Business effect and effective timing |
|---|---|---|---|---|---|
| JUR-CFG-001 | Global jurisdiction code | string, `GLOBAL` | A single configured root code | Registry | Root of every hierarchy path. Change requires a migration and is effective from a stated date. |
| JUR-CFG-002 | Resolution date basis | enum, `DOCUMENT_DATE` | `DOCUMENT_DATE`, `POSTING_DATE`, `SYSTEM_DATE` | Consumer request default | Selects the as-of date when the consumer does not supply one. Effective immediately for new requests. |
| JUR-CFG-003 | Open-ended end date | date, `9999-12-31` | Fixed | Registry | Sentinel for an open-ended effective window. Fixed for evidence stability. |
| JUR-CFG-004 | Assignment priority minimum | int, `1` | `1`–`99` | Assignment | Lowest permitted priority number (most specific). Effective immediately. |
| JUR-CFG-005 | Assignment priority maximum | int, `99` | `1`–`99` | Assignment | Highest permitted priority number (least specific). Effective immediately. |
| JUR-CFG-006 | Default assignment priority | int, `50` | Within the priority range | Assignment | Applied when the actor does not choose a priority; a warning records the default. Effective immediately. |
| JUR-CFG-007 | Conflict severity policy | enum, `BLOCK` | `BLOCK`, `WARN` | Registry | `BLOCK` prevents resolution on any blocking conflict; `WARN` is permitted only in sandbox. Effective immediately. |
| JUR-CFG-008 | Mandatory override policy | enum, `CHILD_OVERRIDE_BLOCKED` | `CHILD_OVERRIDE_BLOCKED`, `CHILD_OVERRIDE_WARN_TEST` | Override | Blocks a descendant override of a mandatory rule. The second value is test-only and never permitted in production. Effective immediately. |
| JUR-CFG-009 | Legal review validity months | int, `12` | `1`–`60` | Review | Maximum validity of a legal review. Effective for reviews recorded after the change. |
| JUR-CFG-010 | Legal review reminder days | int, `60` | `7`–`180` | Review | Days before review expiry to alert Legal Counsel. Effective immediately. |
| JUR-CFG-011 | Activation lead days | int, `30` | `0`–`180` | Activation | Minimum days between approval and a scheduled activation; a shorter lead flags `LATE_PUBLICATION`. Effective immediately. |
| JUR-CFG-012 | Canary maximum legal entities | int, `5` | `1`–`25` | Activation | Maximum legal entities in one canary. Effective immediately. |
| JUR-CFG-013 | Canary maximum days | int, `30` | `1`–`90` | Activation | Maximum canary duration before completion or rollback. Effective immediately. |
| JUR-CFG-014 | Sandbox retention days | int, `90` | `7`–`365` | Sandbox | Purge age for sandbox evidence. Production evidence is unaffected. Effective immediately. |
| JUR-CFG-015 | Override maximum duration months | int, `24` | `1`–`60` | Override | Maximum override window; a longer request needs a base pack change. Effective for overrides submitted after the change. |
| JUR-CFG-016 | Override expiry warning days | int, `30` | `7`–`120` | Override | Days before override expiry to notify the owner. Effective immediately. |
| JUR-CFG-017 | Alias normalization mode | enum, `NFKC_UPPER` | `NFKC_UPPER`, `EXACT` | Alias | Normalizes aliases for comparison. `EXACT` is reserved for migration diagnostics. Effective immediately for new aliases. |
| JUR-CFG-018 | Content hash algorithm | string, `SHA-256` | Fixed | Version | Hash algorithm for pack seals. Fixed for evidence reproducibility. |
| JUR-CFG-019 | Canonicalization version | int, `1` | Fixed in this release | Version | Canonical serialization version for hashing. A new version is required for new content. Effective per version. |
| JUR-CFG-020 | Pack provider auto-publish | bool, `false` | `true`, `false` | Provider interface | When true, a provider manifest may create a `Draft` without prior provider registration; approval is still required. Effective immediately. |
| JUR-CFG-021 | Required authority types | list, `[TAX, LABOR]` | Any subset of authority types | Country completeness | Authority types a country must have before production activation. Effective for activations after the change. |
| JUR-CFG-022 | Resolution evidence retention years | int, `10` | `5`–`30` | Retention | Retention of resolution evidence. Effective for records created after the change. |
| JUR-CFG-023 | Pack version retention years | int, `10` | `5`–`30` | Retention | Retention of superseded and retired versions. Effective for versions retired after the change. |
| JUR-CFG-024 | Import batch maximum rows | int, `500` | `1`–`5000` | Import | Maximum rows in one governed import; larger files are rejected whole. Effective immediately. |
| JUR-CFG-025 | Change notice acknowledgement days | int, `10` | `1`–`60` | Notice | Days a consumer has to acknowledge a material change before escalation. Effective immediately for new notices. |
| JUR-CFG-026 | Resolution evidence maximum age hours | int, `24` | `1`–`168` | Consumer fallback | How long a consumer may reuse its last resolution record when JUR is unavailable. Effective immediately. |
| JUR-CFG-027 | Allow transaction assignment | bool, `true` | `true`, `false` | Assignment | Permits a jurisdiction assignment at transaction level. When false, JUR-E-030. Effective immediately. |
| JUR-CFG-028 | Conflict scan frequency days | int, `7` | `1`–`30` | Conflict | Frequency of the scheduled conflict scan in addition to event-driven checks. Effective immediately. |

Configuration changes are approved under §9.2. A change that alters a pack, override, or assignment
outcome is a material change and requires a change notice. A configuration value is never used to
bypass a mandatory rule; only a new base pack version approved at the mandatory level can change a
mandatory value.

---

## 11. Edge Cases and Error Handling

| ID | Situation | Business behavior | Error or outcome |
|---|---|---|---|
| JUR-EC-001 | A parent jurisdiction is retired while a child remains active. | The child is suspended at the parent's retirement date unless it has a new parent; the affected assignments are reported. | JUR-E-002 or JUR-E-004; no silent orphan. |
| JUR-EC-002 | Effective date falls on 29 February. | The date is valid and treated as a normal calendar date; no month-end adjustment is applied. | Accepted. |
| JUR-EC-003 | An open-ended window is imported as `null` rather than `9999-12-31`. | The import normalizes `null` to the sentinel and records the conversion. | Accepted with an import note. |
| JUR-EC-004 | The same code is proposed for a country and a subdivision. | The canonical code namespace is shared; the proposal is rejected. | JUR-E-001. |
| JUR-EC-005 | An Arabic alias contains diacritics or a different normalization form. | NFKC normalization and exact comparison after normalization; no fuzzy matching. | JUR-E-006 if no exact alias exists. |
| JUR-EC-006 | A free zone sits under a municipality rather than directly under the emirate. | The hierarchy permits it; specificity score uses level rank and depth. | Accepted with score 45. |
| JUR-EC-007 | A regulator changes the effective date to a date already covered by an active version. | The predecessor is truncated to the day before; the new version starts on the date; any displaced version is retired. | JUR-E-011 if the windows cannot be made adjacent. |
| JUR-EC-008 | A pack is published after its effective date. | It is accepted, marked `LATE_PUBLICATION`, and cannot cover dates before its approval without a separate correction version. | Accepted with warning; historical dates before approval remain unresolved. |
| JUR-EC-009 | A legal review expires while the version stays active. | The version is flagged; resolution continues for a grace period only if `CFG-009` allows; otherwise the pack is suspended. | JUR-E-014 after the grace period. |
| JUR-EC-010 | A provider republishes the same version with different content. | The hash differs; JUR rejects the publication and keeps the sealed version. | JUR-E-024. |
| JUR-EC-011 | A consumer requests resolution before the jurisdiction is active. | No assignment or pack is effective; the request is unresolved with a clear reason. | JUR-E-018. |
| JUR-EC-012 | A consumer requests resolution after the jurisdiction is retired. | Historical dates before retirement still resolve; dates after retirement are unresolved. | JUR-E-018. |
| JUR-EC-013 | Two overrides on the same path set the same key at different specificity. | The more specific override wins; the broader override is recorded as superseded for that key. | Accepted with evidence. |
| JUR-EC-014 | An override expires on the same date its base version is superseded. | The override expires first; the successor has no override until a new one is approved. | JUR-E-021 if the override is presented against the successor. |
| JUR-EC-015 | An assignment ends in the middle of a payroll period. | Resolution uses the as-of date supplied by the consumer; if the consumer resolves at period end, the end date controls. | Accepted; consumer must state its date basis. |
| JUR-EC-016 | A transaction assignment exists but the transaction is later reversed and reissued. | The original resolution record remains immutable; the reissued transaction receives a new resolution. | New resolution record; prior evidence unchanged. |
| JUR-EC-017 | Two servers cross midnight in different time zones. | Effective dates use the jurisdiction's authority-local date from `TIME_ZONE`; the resolution records the date used. | Accepted with date-basis evidence. |
| JUR-EC-018 | A legal entity is merged and its old scope reference disappears. | Assignments remain historical; the new entity needs a new assignment; the old scope is reported as missing. | JUR-E-031 for new requests; history retained. |
| JUR-EC-019 | A pack version has no entries. | The version is incomplete and cannot be submitted. | JUR-E-013. |
| JUR-EC-020 | An import has 501 rows when the maximum is 500. | The whole batch is rejected; no partial write. | JUR-E-028. |
| JUR-EC-021 | A resolution is requested for a domain that is suspended. | The domain is not active; resolution is refused. | JUR-E-027. |
| JUR-EC-022 | A conflict is accepted as risk rather than corrected. | Resolution proceeds with a warning and the acceptance evidence; the conflict remains visible. | `AcceptedRisk`; no JUR-E-022 after acceptance. |

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. **A1 — Registry, not legal opinion.** The organization accepts that JUR records sources and
   reviews but does not decide the law. Legal Counsel remains accountable for pack content.
2. **A2 — One pack family per domain and jurisdiction.** A jurisdiction has at most one pack per
   domain. Free zones and municipalities that need different content are separate jurisdiction
   nodes with their own packs, not variants of the country pack.
3. **A3 — Authority-local date basis.** Effective dates are interpreted on the authority-local
   calendar date, not UTC, because statutory commencement is published in local terms.
4. **A4 — Consumer owns its transaction.** JUR resolves for a scope reference supplied by the
   consumer; it does not store or validate the consumer's transaction amount, tax base, or payroll
   result.
5. **A5 — No parallel reporting copy.** Reports read governed records directly; the organization does
   not maintain a separate regulatory data warehouse for this module.
6. **A6 — Baseline codes are configuration.** The UAE emirate codes are sourced; municipality, free
   zone, and local codes are organization-assigned and must be verified before production use.

### 12.2 Open Questions

| ID | Question | Impact if unresolved | Suggested resolution |
|---|---|---|---|
| JUR-OQ-001 | Does JUR store the full pack content, or only a reference and hash to an external artifact? | If only a reference, resolution cannot return entries offline and evidence is weaker. | Store full entries as specified; treat external artifacts as evidence copies. |
| JUR-OQ-002 | Should effective dates switch at 00:00 authority-local time or at a global cut-off? | A transaction at the boundary could receive the prior or next version. | Authority-local date, recorded in evidence; global cut-off only for batch interfaces. |
| JUR-OQ-003 | Are DIFC and ADGM separate `LABOR` jurisdictions with their own employment law, or free-zone variants of the UAE country pack? | Payroll and employee-document packs may apply the wrong labour rules. | Model them as `FREE_ZONE` nodes with their own `LABOR`, `DATA_PROTECTION`, and `EMPLOYEE_DOCUMENTS` packs; require legal review. |
| JUR-OQ-004 | Who classifies a rule as `COUNTRY` mandatory: the pack author, Legal Counsel, or the authority's own instrument? | An incorrect mandatory level either blocks lawful local variation or permits unlawful weakening. | Legal Counsel classifies, citing the instrument; the classification is part of the legal review. |
| JUR-OQ-005 | Are transaction-level assignments stored permanently or resolved on the fly? | Permanent assignments add volume; on-the-fly resolution may lose evidence. | Store the resolution record, not a permanent assignment, unless the transaction has a lasting jurisdictional fact. |
| JUR-OQ-006 | When a pack is found to be wrong, may a correction be backdated before its approval date? | Backdating changes historical results and audit evidence. | No backdating before approval; use a prospective correction version and disclose the prior error. |
| JUR-OQ-007 | Are authority-specific codes aliases, or a separate identifier type? | Mixing them can create collisions and unclear precedence. | Use `alias_type=AUTHORITY` with effective windows; never reuse a canonical code. |
| JUR-OQ-008 | Does the UAE Data Office regulate all free-zone personal data, or do DIFC and ADGM commissioners remain separate? | A `DATA_PROTECTION` pack could name the wrong authority. | Model each free zone's data-protection authority separately and verify with Privacy Counsel. |
| JUR-OQ-009 | Should a suspended pack fall back to the prior version automatically, or block resolution? | Automatic fallback may apply a superseded rule; blocking may stop payroll. | Block by default; allow an approved `fallback_version_id` on the suspension record for business continuity. |
| JUR-OQ-010 | How long should a canary run before full rollout? | Too short misses errors; too long delays compliance. | Default 30 days, configurable, with at least one full reporting cycle for tax and payroll domains. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Access date | What it informed |
|---|---|---|---|---|---|
| S1 | ISO 3166-2:AE — Codes for the representation of names of countries and their subdivisions: United Arab Emirates (secondary restatement) | ISO 3166-2, via a public code-list mirror (the ISO OBP returned access restrictions during research) | https://en.wikipedia.org/wiki/ISO_3166-2:AE | 2026-12-07 | The seven UAE subdivision codes `AE-AJ`, `AE-AZ`, `AE-DU`, `AE-FU`, `AE-RK`, `AE-SH`, `AE-UQ` and their names. Secondary restatement only; verify against the ISO Online Browsing Platform before production. |
| S2 | The political system; Data protection laws | The Official Portal of the UAE Government | https://u.ae/en/about-the-uae/the-uae-government/political-system-and-government and https://u.ae/en/about-the-uae/digital-uae/data/data-protection-laws | 2026-12-07 | The UAE is a federation of seven emirates (Abu Dhabi, Dubai, Sharjah, Ras Al Khaimah, Ajman, Umm Al Quwain, Fujairah); the federal Personal Data Protection Law and the UAE Data Office role. |
| S3 | About Us — Cooperation Council for the Arab States of the Gulf | GCC Secretariat General | https://www.gcc-sg.org/en/AboutUs/Pages/default.aspx | 2026-12-07 | The six GCC member states: United Arab Emirates, Bahrain, Saudi Arabia, Oman, Qatar, Kuwait. |
| S4 | Federal Tax Authority | UAE Federal Tax Authority | https://tax.gov.ae/en/ | 2026-12-07 | The identity and role of the UAE federal tax authority used in the authority directory. |
| S5 | Ministry of Human Resources and Emiratisation | UAE MoHRE | https://www.mohre.gov.ae/en/home.aspx | 2026-12-07 | The identity and role of the UAE labour and employment authority used in the authority directory. |
| S6 | E-Invoicing roll-out phases | Zakat, Tax and Customs Authority (ZATCA) | https://zatca.gov.sa/en/E-Invoicing/Introduction/Pages/Roll-out-phases.aspx | 2026-12-07 | The identity and role of the Saudi tax and e-invoicing authority used in the authority directory. |

**Access note.** The ISO Online Browsing Platform (`https://www.iso.org/obp/ui/`) returned an
automated access challenge on 2026-12-07, so the ISO 3166-2:AE values above were verified against the
public code-list table [S1] and cross-checked against the UAE Government's seven-emirate list [S2].
The code values are a configuration baseline and must be re-verified against the current ISO 3166-2
publication or the relevant authority before production use. No source code, repository, database
schema, private API, or vendor internal design document was used.

### 13.2 Derivation Notes

**S** = sourced from a public source above; **D** = derived business analysis by this project. Most
requirements are derived; sources inform terminology, geography, authority identity, and the
effective-dating discipline.

| Topic | Statement | Type | Basis |
|---|---|---|---|
| Jurisdiction levels | The hierarchy needs a root, a regional bloc, a country, a subdivision, a municipality, a free zone, and a custom local level. | D | Business analysis of multi-entity ERP operation; the free-zone and municipality levels address the pitfall that a country is not the only jurisdiction. |
| UAE subdivisions | The seven emirates are Abu Dhabi, Dubai, Sharjah, Ras Al Khaimah, Ajman, Umm Al Quwain, and Fujairah. | S | [S2], corroborated by [S1]. |
| UAE ISO codes | The subdivision codes are `AE-AJ`, `AE-AZ`, `AE-DU`, `AE-FU`, `AE-RK`, `AE-SH`, `AE-UQ`. | S | [S1]; ISO 3166-2 is the named standard. |
| GCC membership | The GCC has six member states: UAE, Bahrain, Saudi Arabia, Oman, Qatar, Kuwait. | S | [S3]. |
| Authority types | Tax, labour, e-invoicing, social security, data protection, documents, customs, and free-zone regulator are distinct authority types. | D | Business analysis of the regulatory functions consumers need; authority existence for the UAE is informed by [S4], [S5], and the Data Office in [S2]. |
| Saudi e-invoicing authority | ZATCA is the Saudi tax and e-invoicing authority. | S | [S6]. |
| Local codes | Municipalities, free zones, and custom local jurisdictions use locally assigned codes rather than ISO codes. | D | ISO 3166-2 does not define these levels; a governed local namespace is required. |
| Resolution order | Explicit assignment → most specific jurisdiction → parent → global, with derived jurisdiction between assignment and pack. | D | Business analysis; the extension brief's required resolution order, made testable with precedence scores. |
| Assignment precedence | Transaction beats object, object beats location, location beats branch, branch beats legal entity. | D | Business analysis of operational specificity; the exact order is a policy decision stated as configuration. |
| Effective dating | Every jurisdiction, alias, attribute, authority, pack version, override, assignment, and activation is effective-dated with inclusive windows. | D | Project regulatory discipline; consistent with the source pack's effective-dating rule. |
| Mandatory protection | A mandatory rule may be `EXACT`, `MINIMUM`, or `MAXIMUM`; a descendant may not weaken it, and a country change requires a new country version. | D | Business analysis of federal/emirate/free-zone tension; directly addresses the pitfall of silent child overrides. |
| Hash sealing | The pack version hash covers content but not status or approval evidence. | D | Business analysis of evidence integrity; the algorithm and canonicalization are locally defined. |
| Legal review | An independent review with a validity end is required before activation. | D | Business analysis of regulatory governance; the reviewer roles are project roles. |
| Canary and rollback | A limited rollout by legal entity or location, with rollback to a prior version and retained evidence. | D | Business analysis of change risk; the limits are configuration. |
| No GNL posting | JUR never posts; it supplies packs and evidence, and consumers calculate and post. | D | Ownership boundary from the module map and the extension brief; stated explicitly in §7.6. |
| Reports | Registers, calendars, conflicts, impact, review status, and evidence reports are the minimum governance set. | D | Business analysis; the report list is derived from the decisions the module makes. |
| Baseline jurisdiction table | The illustrative nodes and aliases are configuration examples, not a complete world list. | D | Constructed from [S1], [S2], and [S3] plus project naming conventions. |
| Free-zone labor treatment | DIFC and ADGM may have separate labour and data-protection regimes. | D | Business analysis; recorded as JUR-OQ-003 and JUR-OQ-008 for legal review rather than asserted as law. |

**Deliberate non-claims.** This specification does not assert a VAT rate, a payroll contribution
rate, a wage-protection deadline, a document list, or a filing deadline as a universal rule. The
`5.00` rate in JUR-CALC-006 is an illustrative pack value for hashing, not a legal statement. Every
such value belongs in an effective-dated pack with a cited source and a legal review.

---

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| JUR-FR-001 | Define a jurisdiction node | Must | 3.1 |
| JUR-FR-002 | Enforce hierarchy levels and parentage | Must | 3.1 |
| JUR-FR-003 | Record ISO 3166 country and subdivision codes | Must | 3.1 |
| JUR-FR-004 | Maintain effective-dated jurisdiction aliases | Must | 3.1 |
| JUR-FR-005 | Supersede or retire a jurisdiction code | Should | 3.1 |
| JUR-FR-006 | Maintain effective-dated jurisdiction attributes | Must | 3.2 |
| JUR-FR-007 | Maintain the authority directory | Must | 3.2 |
| JUR-FR-008 | Set default rule packs per jurisdiction and domain | Must | 3.2 |
| JUR-FR-009 | Validate attribute and authority completeness | Should | 3.2 |
| JUR-FR-010 | Register a rule domain | Must | 3.3 |
| JUR-FR-011 | Create a rule pack | Must | 3.3 |
| JUR-FR-012 | Create and version rule-pack content | Must | 3.3 |
| JUR-FR-013 | Validate rule-pack completeness | Must | 3.3 |
| JUR-FR-014 | Seal and hash an approved pack version | Must | 3.3 |
| JUR-FR-015 | Declare pack compatibility | Must | 3.3 |
| JUR-FR-016 | Prevent overlapping active pack versions | Must | 3.3 |
| JUR-FR-017 | Record legal source citations | Must | 3.4 |
| JUR-FR-018 | Record an independent legal review | Must | 3.4 |
| JUR-FR-019 | Block activation without current legal review | Must | 3.4 |
| JUR-FR-020 | Assign a jurisdiction to a scope object | Must | 3.5 |
| JUR-FR-021 | Detect conflicting assignments | Must | 3.5 |
| JUR-FR-022 | Bulk-assign and migrate assignments | Should | 3.5 |
| JUR-FR-023 | End or reassign an assignment prospectively | Must | 3.5 |
| JUR-FR-024 | Resolve a rule pack by jurisdiction, domain, and date | Must | 3.6 |
| JUR-FR-025 | Resolve by scope object and domain | Must | 3.6 |
| JUR-FR-026 | Apply resolution precedence | Must | 3.6 |
| JUR-FR-027 | Return resolution evidence | Must | 3.6 |
| JUR-FR-028 | Resolve historical and future dates | Must | 3.6 |
| JUR-FR-029 | Reject ambiguous or unresolved resolution | Must | 3.6 |
| JUR-FR-030 | Create a local override | Must | 3.7 |
| JUR-FR-031 | Protect mandatory rules from override | Must | 3.7 |
| JUR-FR-032 | Expire an override and fall back | Must | 3.7 |
| JUR-FR-033 | Progress a pack version through its lifecycle | Must | 3.8 |
| JUR-FR-034 | Validate in sandbox without production effect | Must | 3.8 |
| JUR-FR-035 | Activate a canary and roll back | Must | 3.8 |
| JUR-FR-036 | React to an effective-date change | Must | 3.8 |
| JUR-FR-037 | Enforce segregation of duties | Must | 3.9 |
| JUR-FR-038 | Record audit trail and publish change notices | Must | 3.9 |
| JUR-FR-039 | Apply retention and legal hold | Must | 3.9 |
| JUR-FR-040 | Produce the jurisdiction and pack registers | Must | 3.10 |
| JUR-FR-041 | Produce conflict, gap, and impact reports | Must | 3.10 |
| JUR-FR-042 | Import and export rule packs manually | Should | 3.10 |
| JUR-FR-043 | Activate a jurisdiction | Must | 3.1 |

**Priority summary:** 39 Must, 4 Should, 0 Could, 0 Won't in this release.

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Activation | The governed act of making an approved pack version effective for a target scope and date. |
| Alias | An alternative code or name that resolves to one jurisdiction within an effective window. |
| As-of date | The business date used to select the effective jurisdiction, assignment, version, override, and attributes. |
| Authority | A regulatory body whose instruments govern a jurisdiction. |
| Blocking conflict | A conflict that prevents a resolved pack from being returned. |
| Canary | A limited activation for a subset of legal entities or locations. |
| Canonical code | The permanent code that identifies a jurisdiction. |
| Compatibility | A declaration of which consumer versions and companion packs may consume a pack version. |
| Constraint direction | `EXACT`, `MINIMUM`, or `MAXIMUM`, describing how a mandatory value may vary at a more specific level. |
| Consumer module | A business capability that requests resolution and applies the pack in its own calculation. |
| Content hash | The SHA-256 seal over a pack version's canonical content. |
| Derived jurisdiction | A jurisdiction inferred from a scope object's registration or location when no assignment exists. |
| Effective window | The inclusive period from `effective_from` through `effective_to`, with an open end represented by `9999-12-31`. |
| Evidence hash | The SHA-256 seal over a resolution's evidence fields. |
| Explicit assignment | A recorded assignment for the scope object or an ancestor in the scope chain. |
| Free zone | A special economic zone with its own establishment, labour, data, or document regime. |
| Hierarchy level | `GLOBAL`, `REGIONAL_BLOC`, `COUNTRY`, `SUBDIVISION`, `MUNICIPALITY`, `FREE_ZONE`, or `CUSTOM_LOCAL`. |
| Jurisdiction | A governed regulatory geography node. |
| Legal hold | A restriction that prevents deletion or retirement of evidence. |
| Legal review | An independent, dated review of pack content against its sources. |
| Mandatory rule | A rule entry that a more specific jurisdiction may not weaken or replace. |
| Override | An approved, effective-dated local deviation from a base pack version. |
| Pack provider | An external or internal role that publishes rule-pack content. |
| Precedence | The ordering rule that decides between competing assignments or overrides. |
| Regulatory geography | The place whose rules apply to a scope object. |
| Resolution | The deterministic selection of a jurisdiction, pack version, and overrides for a domain and date. |
| Resolution evidence | The immutable record of a resolution request, candidates, path, overrides, protected rules, and hashes. |
| Rule domain | A governed category of regulatory content, for example `PAYROLL` or `VAT`. |
| Rule entry | One typed regulatory value in a pack version. |
| Rule pack | The stable container for one domain in one jurisdiction. |
| Rule-pack version | One effective-dated, sealed release of a rule pack. |
| Scope object | A legal entity, branch, location, employee, customer, supplier, asset, or transaction. |
| Segregation of duties | The requirement that incompatible steps on the same object be performed by different actors. |
| Specificity | The position of a jurisdiction in the hierarchy, expressed by level rank and depth. |
| Supersession | The replacement of a version by a later version at a defined effective date. |
| Suspension | A temporary state in which a jurisdiction, version, or domain does not resolve. |
| Variant | An optional sub-pack discriminator, for example `MAINLAND` or `FREE_ZONE`. |

---

## Appendix C. Standalone Build Checklist

A team building JUR from this specification alone needs the following. Each item is defined in this
file; no peer specification is required.

- [ ] **Entity store:** the 18 owned entities in §2.1 with their fields, invariants, effective
      dating, and lifecycles.
- [ ] **External views:** the 7 views in §2.2, including fallback and freshness rules.
- [ ] **Hierarchy engine:** JUR-ALG-001 with allowed parent map, cycle prevention, window
      containment, path, depth, and specificity score.
- [ ] **Alias engine:** JUR-ALG-002 with NFKC normalization, canonical and alias lookup, collision
      and expiry errors.
- [ ] **Version selector:** JUR-ALG-003 with historical/future status rules and gap/overlap errors.
- [ ] **Assignment selector:** JUR-ALG-004 with the scope chain and precedence score.
- [ ] **Resolution engine:** JUR-ALG-005 with path fallback, conflict blocking, compatibility, and
      evidence.
- [ ] **Override engine:** JUR-ALG-006 with mandatory constraint checks and protected-key evidence.
- [ ] **Conflict scanner:** JUR-ALG-007 for assignments, overrides, aliases, pack windows, and
      mandatory breaches.
- [ ] **Compatibility checker:** JUR-ALG-008 and JUR-CALC-005.
- [ ] **Impact analyser:** JUR-ALG-009 with counts and explicit unknowns.
- [ ] **Activation and rollback:** JUR-ALG-010 with canary limits and evidence retention.
- [ ] **Hash canonicalizer:** JUR-CALC-006 and JUR-CALC-007 with the exact canonical fields.
- [ ] **Lifecycles:** the six state machines in §2.4 and the transition guards.
- [ ] **Validation and errors:** the 20 validation rules in §4.3 and the 31 errors in §4.4.
- [ ] **Interfaces and stubs:** EXT-JUR-MDM-01, EXT-JUR-PROVIDER-01, EXT-JUR-CONSUMER-01,
      EXT-JUR-CONSUMER-02, and EXT-JUR-CONSUMER-03 with their fixture resolvers.
- [ ] **Events:** the 9 published events and 2 consumed events with payloads, ordering keys, and
      duplicate behavior.
- [ ] **Reports:** the 18 reports in §8 with grain and parameters.
- [ ] **Configuration:** the 28 parameters in §10 with defaults and effective timing.
- [ ] **Controls:** the six segregation pairs, the approval matrix, the audit trail, and the
      reconciliation calendar in §9.
- [ ] **Fixture data:** `GLOBAL`, `GCC`, `AE`, `AE-AJ`, `AE-AJ-FZ-AFZ`, `AE-DU`, `SA`, the VAT and
      payroll packs, the 214-day assignment conflict, and the 304/61-day effective-date change.
- [ ] **Acceptance suite:** the 18 contract scenarios in §7.8 and the worked examples in §4 and §5.

A build is acceptable when a reviewer with only this file can answer: what JUR owns; what every
interface sends and returns; what JUR does when a peer is absent; why a scope received a pack; and
which evidence proves it. JUR emits no journal and calculates no regulatory amount.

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

**Global data in this module:** the jurisdiction hierarchy and ISO code lists are global reference data; assignments, local overrides, pack activations, and tenant-specific nodes are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| Jurisdiction (global) | `jurisdiction_code` |
| TenantJurisdiction | `(tenant_id, jurisdiction_code, effective_from)` |
| JurisdictionAssignment | `(tenant_id, subject_type, subject_id, domain, effective_from)` |
| RulePackActivation | `(tenant_id, rule_pack_id, effective_from)` |
| RulePackOverride | `(tenant_id, rule_pack_id, override_code)` |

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

