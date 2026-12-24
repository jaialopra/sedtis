---
module_id: RIN
module_name: Regulatory Internationalization (RI18n)
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [JUR]
  optional: [RLN, CSL, PPL, GNL, ACP, ACR, CSB, FAS, HRS, PYR, PDC, UPR, UEI, ZAT, SRC, VAT, GED, DEP]
provides_to: [GNL, ACP, ACR, CSB, FAS, HRS, PYR, PDC, UPR, UEI, ZAT, SRC, VAT, GED, DEP, RLN]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Regulatory Internationalization (RI18n) — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-08 | ERP Functional Specs project | Initial specification of the regulatory internationalization capability (RI18n): variation model, effective-dated bindings, localization profiles, statutory layouts, authority profiles, local extensions, pack manifests, conformance, change impact, multi-jurisdiction operation, and historical evidence. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Regulatory Internationalization module (module shorthand **RI18n**, requirement-ID prefix **RIN**)
is the organization's governed **regulatory extensibility model**. It answers one question for every
core business capability:

> **Where a jurisdiction changes the behavior of this capability, how is that difference declared,
> bound, dated, approved, evidenced, and evolved without forking the core?**

RI18n does not calculate tax, payroll, VAT, e-invoices, depreciation, or documents. It defines the
**variation points** that a module exposes, the **bindings** that connect a variation point to a
jurisdiction's effective-dated content, the **localization profile** that governs language, calendar,
identifier, and presentation conventions, the **statutory layouts and authority profiles** that
shape statutory output, the **local extension** mechanism that keeps tenant-specific fields out of
the canonical model, and the **pack manifest and conformance** machinery that proves a country pack
fits a module version.

The capability exists because GCC regulatory localization is not a one-time translation exercise.
Rates, thresholds, filing calendars, e-invoice models, social-insurance splits, nationalisation
quotas, and document sets change on different dates in six countries, and a single tenant may operate
in several of them at once. A core that hard-codes any of those rules accumulates forks, regressions,
and audit gaps. RI18n makes the jurisdiction-specific part **explicit, bounded, dated, and
replaceable**, so that the same core can serve the UAE, Saudi Arabia, Qatar, Bahrain, Oman, and
Kuwait — and the next regime that appears.

**RI18n is a framework capability, not a country pack.** It owns the rules of the extension model.
It does not own the jurisdiction hierarchy or pack resolution (the jurisdiction registry does), the
content or lifecycle of a country pack (the regulatory localization capability does), the calculation
of a statutory amount (the domain module does), or the technical packaging of payroll extension code
(the payroll plugin capability does). §7.1 states the boundary as a contract.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| A new jurisdiction can be added without changing core module logic | At least 95% of jurisdiction-specific behavior in a certified module is expressed through declared variation points; no core-code branch is added for a country. |
| A law change reaches production on a predictable schedule | Every variation binding has an effective date, a source, an approval, and a release reference; the median law-to-activation lead time is measured and reported. |
| The same tenant can operate in several jurisdictions at once | Every legal entity resolves its own binding set; cross-border transactions resolve each side independently; consolidated reporting shows the jurisdiction basis. |
| Historical results are reproducible | Given a transaction date, the original binding set, pack version, and conformance run are reconstructable with no silent substitution. |
| Local content does not contaminate the core | Tenant- or country-specific fields are held as versioned local extensions; the canonical entity model remains stable across jurisdictions. |
| Statutory output is consistent across languages and calendars | Arabic/English, Gregorian/Hijri, and country identifier rules are profile-driven and validated before output. |
| A country pack cannot be activated without proof of fit | Every activation references a passed conformance run against the target module and pack versions. |
| Localization is a repeatable asset, not a project | A country-pack kit and coverage register make the marginal cost of the next country or regime measurably lower. |

### 1.3 In Scope

1. **Regulatory variation model.** A register of variation points by module, capability, data element,
   and variation class; the declaration that a behavior is universal, country-specific,
   subdivision-specific, entity-type-specific, transaction-type-specific, population-specific, or
   tenant-specific.
2. **Binding model.** Binding a variation point to a parameter value, decision table, formula, script,
   field set, template, authority profile, or local extension; binding precedence and fallback.
3. **Effective dating and history.** Effective windows, versioning, future-dated activation,
   retroactive change, as-of reconstruction, and supersession.
4. **Precedence, fallback, and conflict.** Most-specific resolution, approved overrides, mandatory
   rules that cannot fall back silently, and conflict detection before activation.
5. **Localization profiles.** Languages and dual-language output, Gregorian/Hijri calendars, currency
   and minor-unit presentation, number/date/address/name formats, statutory identifier types, and
   national-language requirements.
6. **Statutory layouts and mandatory field sets.** Versioned document/report layouts, mandatory
   fields, numbering, language, retention, and effective dates for statutory output.
7. **Authority and filing profiles.** Authority identity, regulatory domain, channel, cadence, filing
   calendar, evidence requirements, and acknowledgement expectations.
8. **Local extensions.** Jurisdiction- or tenant-specific fields and values held outside the canonical
   entity, with validation, effective dating, and reporting.
9. **Pack manifests and compatibility.** A business manifest for each jurisdiction pack: coverage,
   dependencies, module versions, content hash, certification, effective dates, and installation
   status.
10. **Conformance and certification.** A module localization-readiness profile, a conformance suite,
    pass/fail evidence, and the gate that prevents an uncertified pack from activating.
11. **Change impact and evolution.** Registering a regulatory change, assessing affected variation
    points and packs, simulating a change, planning migration, and retiring a jurisdiction or pack.
12. **Multi-jurisdiction operation.** Per-legal-entity binding sets, cross-border transaction
    treatment, consolidated reporting, and tenant-specific exceptions.
13. **Evidence and reproducibility.** Recording the binding set used by a result, retaining pack and
    conformance evidence, and reconstructing a historical result.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Jurisdiction hierarchy, aliases, assignments, rule domains, pack registry, pack resolution | Owned by the jurisdiction registry capability; RI18n consumes its external view and defines the local contract. |
| Country pack content, legal research, change intake, legal review, translation production, release management, tenant activation | Owned by the regulatory localization capability; RI18n consumes the pack manifest and conformance evidence. |
| Calculation of VAT, payroll, social insurance, EOSB, WPS files, e-invoices, Zakat, corporate tax, withholding tax, excise, customs, depreciation, or document validity | Owned by the domain modules; RI18n only declares and binds their variation points. |
| The business-rule language, script parsing, script registry, and script execution | Owned by the customization scripting capability; RI18n may bind a variation point to a script version. |
| Payroll extension-pack code loading, plugin compatibility, and plugin activation | Owned by the payroll plugin capability; RI18n treats the plugin as one binding type. |
| Legal advice, legal opinions, statutory interpretation, and translation quality judgement | Provided by legal counsel and accredited translators; RI18n records their decisions and evidence. |
| User interface, navigation, database schema, API protocol, file encoding, infrastructure | Project-wide exclusion. RI18n defines business capabilities, data, rules, and evidence only. |
| Tenant provisioning, subscription entitlements, and commercial licensing | Owned by tenant administration; RI18n consumes the tenant and legal-entity views. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Chief Regulatory Architect** | Owns the variation model and the boundary between universal and jurisdiction-specific behavior; approves new variation classes and cross-module standards. |
| **Regulatory Platform Owner** | Owns the localization profiles, statutory layouts, authority profiles, pack manifest standard, and conformance suite; approves platform-level changes. |
| **Module Owner** | Declares the module's variation points, localization readiness profile, local extensions, and conformance evidence; maintains the module's side of the binding contract. |
| **Country Pack Owner** | Supplies the manifest, content references, effective dates, and certification evidence for a jurisdiction pack; requests binding activation. |
| **Legal Counsel** | Confirms the legal source and interpretation behind a binding; approves mandatory-rule treatment and local exceptions. |
| **Localization Analyst** | Maintains profiles, field sets, layouts, identifier patterns, and translation references; prepares conformance evidence. |
| **Tenant Administrator** | Approves tenant-specific bindings and local extensions; controls which jurisdictions and languages the tenant operates. |
| **Internal Auditor** | Inspects binding history, conformance evidence, override approvals, and historical reconstruction; samples multi-jurisdiction results. |
| **External Authority** | Informative actor: publishes the legal source, filing channel, format requirements, and acknowledgements that a pack and authority profile represent. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **RI18n** | The module shorthand for Regulatory Internationalization; the requirement-ID prefix is `RIN`. |
| **Regulatory variation point** | A named place in a module's behavior where a jurisdiction may legitimately change the rule, value, field set, template, authority interaction, or presentation, without changing the module's core logic. |
| **Variation class** | The dimension that explains why behavior varies: universal, country, subdivision, free zone, entity type, transaction type, population, or tenant. |
| **Binding** | An effective-dated connection between a variation point and a specific governed artifact: a parameter value, decision table, formula, script version, field set, layout, authority profile, or local extension. |
| **Binding set** | The complete, resolved set of bindings that governs one legal entity, jurisdiction path, domain, and as-of date. |
| **Localization profile** | The country-level conventions for language, calendar, currency presentation, number/date/address/name format, statutory identifiers, and national-language output. |
| **Statutory layout** | A versioned business definition of the content, order, mandatory fields, language, numbering, and retention of a statutory document or report. |
| **Authority profile** | The effective-dated business definition of an authority, its regulatory domain, filing channel, cadence, calendar, evidence requirements, and acknowledgement expectations. |
| **Local extension** | A governed, jurisdiction- or tenant-specific field or value attached to a canonical entity without changing the canonical entity model. |
| **Pack manifest** | The business description of a jurisdiction pack: identity, version, countries, domains, modules, dependencies, contents, compatibility, certification, content hash, and effective dates. |
| **Conformance run** | The execution of a defined test suite that proves a module version and a pack version fit each other and satisfy the variation contract. |
| **Conformance certification** | RI18n's evidence that a pack fits a module version and satisfies the variation contract. It is not the legal or release certification owned by the regulatory localization capability. |
| **Effective window** | The closed-open date range in which a binding, profile, layout, or pack is in force. |
| **Retroactive change** | A change whose effective date is earlier than its approval or release date. |
| **Mandatory rule** | A variation whose value or behavior is legally required and may not be replaced by a lower-specificity fallback or an unapproved tenant override. |
| **Specificity** | The rank of a jurisdiction or population in the resolution hierarchy; the most specific applicable binding wins, subject to mandatory-rule protection. |
| **Localization readiness** | A module's declared and evidenced ability to expose all of its jurisdiction-specific behavior through RI18n variation points and to pass the conformance suite. |
| **Canonical entity** | A business entity whose core fields are the same for every jurisdiction; jurisdiction-specific additions are held as local extensions. |

---

## 2. Domain Model

### 2.1 Owned Entities

RI18n owns the variation model, binding model, localization profiles, statutory layouts, authority
profiles, local extension definitions and values, pack manifests, pack installations, conformance
profiles and runs, change impacts, and localization exceptions. It does not own jurisdiction nodes,
rule-pack content, module calculations, or tenant master data.

**Tenancy rule.** Every tenant-scoped entity in this specification carries an immutable `tenant_id`
as the leading component of its primary key and every tenant-scoped unique key, foreign key, and
index. Global reference entities — `RegulatoryVariationPoint`, `StatutoryIdentifierType`,
`JurisdictionPackManifest`, and `ConformanceProfile` — are explicitly global and are listed in
Appendix D. Their tenant-specific use is recorded in tenant-scoped bindings, installations, and runs.
Every money, rate, percentage, quantity, and duration is an exact decimal equivalent to Java
`BigDecimal`, stored as PostgreSQL `NUMERIC`; binary floating point is not used.

#### 2.1.1 RegulatoryVariationPoint

```json
{
  "name": "RegulatoryVariationPoint",
  "description": "A declared place in a module's behavior where jurisdiction-specific content may be bound without changing the core logic.",
  "identity": ["variation_point_id"],
  "fields": [
    {"name": "variation_point_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "variation_code", "type": "string(60)", "required": true,
     "description": "Stable code unique within module_code, for example PAYROLL_EOSB_RATE."},
    {"name": "module_code", "type": "string(3)", "required": true, "immutable": true},
    {"name": "capability_code", "type": "string(60)", "required": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "description", "type": "string(1000)", "required": true},
    {"name": "variation_class", "type": "enum(UNIVERSAL|COUNTRY|SUBDIVISION|FREE_ZONE|ENTITY_TYPE|TRANSACTION_TYPE|POPULATION|TENANT)",
     "required": true},
    {"name": "value_type", "type": "enum(MONEY|RATE|PERCENT|QUANTITY|DURATION|DATE|BOOLEAN|CODE|TEXT|TABLE|FORMULA|SCRIPT|DOCUMENT|FIELD_SET|AUTHORITY|PROFILE)",
     "required": true},
    {"name": "binding_type", "type": "enum(PARAMETER|DECISION_TABLE|FORMULA|SCRIPT|TEMPLATE|MANDATORY_FIELD_SET|AUTHORITY_PROFILE|LOCAL_EXTENSION)",
     "required": true},
    {"name": "mandatory", "type": "bool", "required": true,
     "description": "True when a legally required rule must be bound at the applicable level and may not fall back silently."},
    {"name": "fallback_allowed", "type": "bool", "required": true},
    {"name": "minimum_specificity", "type": "enum(NONE|COUNTRY|SUBDIVISION|FREE_ZONE|TENANT)", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|DEPRECATED|RETIRED)", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "introduced_in_module_version", "type": "string(20)", "required": true}
  ],
  "invariants": [
    "variation_code is unique within module_code",
    "mandatory = true implies fallback_allowed = false",
    "minimum_specificity is not NONE when mandatory = true",
    "a RETIRED variation point is never bound by a new pack",
    "the module_code and capability_code pair exists in the module localization profile"
  ]
}
```

#### 2.1.2 VariationBinding

```json
{
  "name": "VariationBinding",
  "description": "An effective-dated connection between a variation point and one governed artifact for a jurisdiction, population, or tenant.",
  "identity": ["tenant_id", "binding_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "binding_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "variation_point_id", "type": "ref(RegulatoryVariationPoint)", "required": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "scope_type", "type": "enum(LEGAL_ENTITY|BRANCH|LOCATION|POPULATION|TENANT|GLOBAL)", "required": true},
    {"name": "scope_ref", "type": "uuid", "required": false},
    {"name": "pack_manifest_id", "type": "ref(JurisdictionPackManifest)", "required": false},
    {"name": "binding_value", "type": "object", "required": true,
     "description": "The bound parameter, decision-table reference, formula, script version, layout, field set, authority profile, or local extension reference."},
    {"name": "value_type", "type": "enum(PARAMETER|DECISION_TABLE|FORMULA|SCRIPT|TEMPLATE|MANDATORY_FIELD_SET|AUTHORITY_PROFILE|LOCAL_EXTENSION)",
     "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "precedence", "type": "integer", "required": true,
     "description": "Lower number wins among bindings at the same specificity; uniqueness is enforced per variation and date."},
    {"name": "status", "type": "enum(DRAFT|IN_REVIEW|APPROVED|ACTIVE|SUPERSEDED|WITHDRAWN)", "required": true},
    {"name": "legal_source_ref", "type": "string(120)", "required": false},
    {"name": "approval_evidence_ref", "type": "string(120)", "required": false},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "no two ACTIVE bindings for the same variation_point_id, jurisdiction_code, scope_type, scope_ref, and date overlap",
    "effective_to is null or greater than effective_from",
    "a mandatory variation point has an ACTIVE binding at or above its minimum_specificity before activation",
    "a SUPERSEDED binding is never returned by a current-resolution request",
    "content_hash changes whenever binding_value changes"
  ]
}
```

#### 2.1.3 LocalizationProfile

```json
{
  "name": "LocalizationProfile",
  "description": "The effective-dated country conventions for language, calendar, currency presentation, formats, and statutory identifiers.",
  "identity": ["tenant_id", "profile_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "primary_language", "type": "string(5)", "required": true,
     "description": "ISO 639-1 code, for example ar or en."},
    {"name": "additional_languages", "type": "array(string(5))", "required": false},
    {"name": "dual_language_required", "type": "bool", "required": true},
    {"name": "primary_calendar", "type": "enum(GREGORIAN|HIJRI|DUAL)", "required": true},
    {"name": "hijri_variant", "type": "string(40)", "required": false,
     "description": "The configured Hijri convention, for example UMM_AL_QURA; never assumed."},
    {"name": "currency_code", "type": "string(3)", "required": true},
    {"name": "currency_minor_units", "type": "integer", "required": true},
    {"name": "number_format", "type": "string(40)", "required": true},
    {"name": "date_format", "type": "string(40)", "required": true},
    {"name": "address_format_code", "type": "string(40)", "required": true},
    {"name": "name_format_code", "type": "string(40)", "required": true},
    {"name": "identifier_type_codes", "type": "array(string(40))", "required": true},
    {"name": "national_language_output_required", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "exactly one ACTIVE profile per tenant_id and jurisdiction_code on any date",
    "primary_language is in the ISO 639-1 set configured for the tenant",
    "currency_code matches the jurisdiction's configured currency unless an approved exception exists",
    "dual_language_required implies at least two configured languages"
  ]
}
```

#### 2.1.4 StatutoryIdentifierType

```json
{
  "name": "StatutoryIdentifierType",
  "description": "A jurisdiction identifier used on statutory output, such as a tax registration number, commercial registration, social-insurance number, or national identifier.",
  "identity": ["identifier_type_id"],
  "fields": [
    {"name": "identifier_type_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "identifier_code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "issuing_authority_code", "type": "string(40)", "required": false},
    {"name": "format_pattern", "type": "string(200)", "required": true},
    {"name": "checksum_rule", "type": "string(200)", "required": false},
    {"name": "display_mask", "type": "string(80)", "required": false},
    {"name": "applies_to", "type": "enum(LEGAL_ENTITY|BRANCH|EMPLOYEE|CUSTOMER|SUPPLIER|DOCUMENT|ASSET)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|DEPRECATED)", "required": true}
  ],
  "invariants": [
    "identifier_code is unique within jurisdiction_code and applies_to",
    "format_pattern is validated when the type is activated",
    "a DEPRECATED type is not required on new output but remains valid on historical output"
  ]
}
```

#### 2.1.5 StatutoryLayout

```json
{
  "name": "StatutoryLayout",
  "description": "A versioned business layout for a statutory document or report in one jurisdiction and language.",
  "identity": ["layout_id"],
  "fields": [
    {"name": "layout_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "document_type_code", "type": "string(40)", "required": true},
    {"name": "layout_code", "type": "string(60)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "language", "type": "string(5)", "required": true},
    {"name": "mandatory_field_set_id", "type": "ref(MandatoryFieldSet)", "required": true},
    {"name": "numbering_rule", "type": "string(200)", "required": true},
    {"name": "retention_policy_code", "type": "string(40)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|IN_REVIEW|ACTIVE|SUPERSEDED|WITHDRAWN)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "layout_code and version are unique within jurisdiction_code and document_type_code",
    "no two ACTIVE layouts for the same document type and language overlap in date",
    "the mandatory field set is ACTIVE for the layout's effective window",
    "retention_policy_code resolves to a configured retention class"
  ]
}
```

#### 2.1.6 MandatoryFieldSet

```json
{
  "name": "MandatoryFieldSet",
  "description": "The ordered set of business fields that a statutory document or report must contain for a jurisdiction, document type, and effective period.",
  "identity": ["field_set_id"],
  "fields": [
    {"name": "field_set_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "document_type_code", "type": "string(40)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "fields", "type": "array(object(field_code, label, data_type, required, repeating, source_hint))",
     "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "field codes are unique within the set",
    "at least one field is required",
    "a field marked required is present on every layout version that references the set"
  ]
}
```

#### 2.1.7 AuthorityProfile

```json
{
  "name": "AuthorityProfile",
  "description": "The effective-dated business profile of a regulatory authority, its domain, filing channel, cadence, calendar, and evidence expectations.",
  "identity": ["authority_profile_id"],
  "fields": [
    {"name": "authority_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "authority_code", "type": "string(40)", "required": true},
    {"name": "authority_name", "type": "string(160)", "required": true},
    {"name": "domain_code", "type": "string(40)", "required": true},
    {"name": "channel_type", "type": "enum(PORTAL|FILE|API|MANUAL|AGENT|BANK|OTHER)", "required": true},
    {"name": "filing_cadence", "type": "enum(MONTHLY|QUARTERLY|ANNUAL|EVENT|AD_HOC)", "required": true},
    {"name": "calendar_code", "type": "string(40)", "required": false},
    {"name": "evidence_requirements", "type": "array(string(200))", "required": true},
    {"name": "acknowledgement_required", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "authority_code is unique within jurisdiction_code and domain_code",
    "a filing calendar exists for every cadence other than AD_HOC",
    "evidence requirements are non-empty when acknowledgement_required = true"
  ]
}
```

#### 2.1.8 LocalExtensionDefinition

```json
{
  "name": "LocalExtensionDefinition",
  "description": "A governed jurisdiction- or tenant-specific field attached to a canonical entity without changing the canonical model.",
  "identity": ["extension_id"],
  "fields": [
    {"name": "extension_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tenant_id", "type": "uuid", "required": false, "immutable": true,
     "description": "Null for a global extension definition; set for a tenant-specific definition."},
    {"name": "entity_name", "type": "string(80)", "required": true},
    {"name": "field_code", "type": "string(60)", "required": true},
    {"name": "label", "type": "string(160)", "required": true},
    {"name": "data_type", "type": "enum(TEXT|NUMBER|DATE|BOOLEAN|CODE|REFERENCE)", "required": true},
    {"name": "validation_rule", "type": "string(400)", "required": false},
    {"name": "jurisdiction_code", "type": "string(20)", "required": false},
    {"name": "required", "type": "bool", "required": true},
    {"name": "searchable", "type": "bool", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|DEPRECATED|RETIRED)", "required": true}
  ],
  "invariants": [
    "field_code is unique within entity_name and jurisdiction_code for a tenant",
    "a RETIRED extension is retained for historical values but is not offered on new records",
    "an extension never shadows a canonical field name"
  ]
}
```

#### 2.1.9 LocalExtensionValue

```json
{
  "name": "LocalExtensionValue",
  "description": "The effective-dated value of a local extension for one business record.",
  "identity": ["tenant_id", "extension_value_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "extension_value_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "extension_id", "type": "ref(LocalExtensionDefinition)", "required": true},
    {"name": "entity_ref", "type": "uuid", "required": true},
    {"name": "value_text", "type": "string(2000)", "required": false},
    {"name": "value_number", "type": "decimal(38,12)", "required": false},
    {"name": "value_date", "type": "date", "required": false},
    {"name": "value_boolean", "type": "bool", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "exactly one value type is populated for a value",
    "no two values for the same extension and entity overlap in date",
    "the entity_ref exists in the canonical entity named by the extension definition"
  ]
}
```

#### 2.1.10 JurisdictionPackManifest

```json
{
  "name": "JurisdictionPackManifest",
  "description": "The business manifest of a jurisdiction pack: coverage, dependencies, contents, compatibility, certification, hash, and effective dates.",
  "identity": ["manifest_id"],
  "fields": [
    {"name": "manifest_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_code", "type": "string(60)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "title", "type": "string(160)", "required": true},
    {"name": "jurisdiction_codes", "type": "array(string(20))", "required": true},
    {"name": "domain_codes", "type": "array(string(40))", "required": true},
    {"name": "module_versions", "type": "array(object(module_code, minimum_version, maximum_version))",
     "required": true},
    {"name": "dependencies", "type": "array(object(pack_code, version))", "required": false},
    {"name": "contents", "type": "array(object(content_type, content_ref, content_hash))", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "certification_status", "type": "enum(NOT_CERTIFIED|CERTIFIED|CONDITIONAL|SUSPENDED)",
     "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(DRAFT|RELEASED|ACTIVE|SUPERSEDED|RETIRED)", "required": true}
  ],
  "invariants": [
    "pack_code and version are unique",
    "content_hash changes whenever contents change",
    "an ACTIVE manifest is CERTIFIED or CONDITIONAL with an unexpired condition",
    "every module version range is non-empty and internally consistent"
  ]
}
```

#### 2.1.11 PackInstallation

```json
{
  "name": "PackInstallation",
  "description": "The tenant- and scope-specific installation and activation state of a pack manifest.",
  "identity": ["tenant_id", "installation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "installation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "manifest_id", "type": "ref(JurisdictionPackManifest)", "required": true},
    {"name": "target_scope_type", "type": "enum(TENANT|LEGAL_ENTITY|BRANCH|LOCATION)", "required": true},
    {"name": "target_scope_ref", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(STAGED|ACTIVE|SUSPENDED|ROLLED_BACK|RETIRED)", "required": true},
    {"name": "activated_at", "type": "datetime", "required": false},
    {"name": "rollback_manifest_id", "type": "ref(JurisdictionPackManifest)", "required": false},
    {"name": "conformance_run_id", "type": "ref(ConformanceRun)", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "only one ACTIVE installation per tenant, target scope, pack_code, and date",
    "an ACTIVE installation references a passed conformance run",
    "a ROLLED_BACK installation names the manifest that was active before it",
    "a SUSPENDED installation is not used for new calculations"
  ]
}
```

#### 2.1.12 ConformanceProfile

```json
{
  "name": "ConformanceProfile",
  "description": "The declared localization-readiness profile of a module version: its variation points, required profiles, and conformance suite.",
  "identity": ["conformance_profile_id"],
  "fields": [
    {"name": "conformance_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "module_code", "type": "string(3)", "required": true},
    {"name": "module_version", "type": "string(20)", "required": true},
    {"name": "required_variation_classes", "type": "array(string(20))", "required": true},
    {"name": "variation_point_count", "type": "integer", "required": true},
    {"name": "required_profiles", "type": "array(string(40))", "required": true},
    {"name": "test_suite_code", "type": "string(60)", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|DEPRECATED)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "module_code and module_version are unique",
    "variation_point_count equals the number of ACTIVE variation points for the module version",
    "an ACTIVE profile has an approved test suite"
  ]
}
```

#### 2.1.13 ConformanceRun

```json
{
  "name": "ConformanceRun",
  "description": "The evidence that a module version and pack version passed, failed, or conditionally passed the localization conformance suite.",
  "identity": ["tenant_id", "conformance_run_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "conformance_run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "conformance_profile_id", "type": "ref(ConformanceProfile)", "required": true},
    {"name": "manifest_id", "type": "ref(JurisdictionPackManifest)", "required": true},
    {"name": "status", "type": "enum(PLANNED|RUNNING|PASSED|FAILED|CONDITIONAL)", "required": true},
    {"name": "test_case_results", "type": "array(object(test_code, result, evidence_ref))", "required": true},
    {"name": "started_at", "type": "datetime", "required": true},
    {"name": "completed_at", "type": "datetime", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "a PASSED run has no failed test case",
    "a CONDITIONAL run names every open condition and its expiry",
    "a run references the exact module and pack versions tested",
    "evidence_hash covers the test case results and the versions tested"
  ]
}
```

#### 2.1.14 RegulatoryChangeImpact

```json
{
  "name": "RegulatoryChangeImpact",
  "description": "The assessed effect of a regulatory change on variation points, packs, modules, data, and tenants.",
  "identity": ["tenant_id", "impact_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "impact_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "change_ref", "type": "string(120)", "required": true},
    {"name": "jurisdiction_codes", "type": "array(string(20))", "required": true},
    {"name": "affected_variation_point_ids", "type": "array(uuid)", "required": true},
    {"name": "affected_manifest_ids", "type": "array(uuid)", "required": true},
    {"name": "affected_module_codes", "type": "array(string(3))", "required": true},
    {"name": "severity", "type": "enum(LOW|MEDIUM|HIGH|CRITICAL)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "retroactive", "type": "bool", "required": true},
    {"name": "status", "type": "enum(IDENTIFIED|ASSESSED|APPROVED|IMPLEMENTED|CLOSED)", "required": true},
    {"name": "assessed_by", "type": "string(80)", "required": false},
    {"name": "assessed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "severity CRITICAL requires a legal-review reference before APPROVED",
    "retroactive = true requires an approved restatement plan",
    "every affected variation point exists and is ACTIVE or DEPRECATED",
    "a CLOSED impact has at least one released or retired pack reference"
  ]
}
```

#### 2.1.15 LocalizationException

```json
{
  "name": "LocalizationException",
  "description": "An approved, time-bound deviation from a default binding or profile for a tenant, legal entity, or population.",
  "identity": ["tenant_id", "exception_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "exception_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "variation_point_id", "type": "ref(RegulatoryVariationPoint)", "required": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "scope_type", "type": "enum(LEGAL_ENTITY|BRANCH|LOCATION|POPULATION)", "required": true},
    {"name": "scope_ref", "type": "uuid", "required": true},
    {"name": "binding_value", "type": "object", "required": true},
    {"name": "value_type", "type": "enum(PARAMETER|DECISION_TABLE|FORMULA|SCRIPT|TEMPLATE|MANDATORY_FIELD_SET|AUTHORITY_PROFILE|LOCAL_EXTENSION)",
     "required": true},
    {"name": "justification", "type": "string(1000)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": true},
    {"name": "legal_opinion_ref", "type": "string(120)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": true},
    {"name": "status", "type": "enum(DRAFT|APPROVED|ACTIVE|EXPIRED|REVOKED)", "required": true}
  ],
  "invariants": [
    "an exception never overrides a mandatory rule",
    "binding_value matches the variation point's value type",
    "effective_to is at most the configured maximum exception duration",
    "an ACTIVE exception has an approval and a justification",
    "an EXPIRED or REVOKED exception is retained as evidence"
  ]
}
```

### 2.2 External Entity Views

RI18n consumes the following entities from other capabilities. Each view is local, defines the
fields RI18n uses, states freshness, and defines a fallback so RI18n can be built and accepted
without the peer.

#### 2.2.1 Jurisdiction

| Attribute | Value |
|---|---|
| Owner | Jurisdiction registry capability |
| Fields used by RI18n | `jurisdiction_code`, `level`, `parent_code`, `path`, `effective_from`, `effective_to`, `status`, `aliases` |
| Freshness | Effective-dated; RI18n requests as-of date and caches no longer than the configured resolution age |
| Fallback | A manually maintained jurisdiction list with the same fields, loaded from a governed file |

#### 2.2.2 RulePack

| Attribute | Value |
|---|---|
| Owner | Jurisdiction registry capability |
| Fields used by RI18n | `pack_code`, `domain_code`, `version`, `jurisdiction_code`, `effective_from`, `effective_to`, `content_hash`, `status`, `entries` |
| Freshness | At activation and at every binding validation |
| Fallback | A manually loaded pack fixture with the same fields for standalone acceptance |

#### 2.2.3 ScriptVersion

| Attribute | Value |
|---|---|
| Owner | Customization scripting capability |
| Fields used by RI18n | `script_code`, `version`, `domain_code`, `input_schema`, `output_schema`, `status`, `effective_from`, `content_hash` |
| Freshness | At binding approval and activation |
| Fallback | A built-in formula library for the binding types RI18n can evaluate without scripts |

#### 2.2.4 ModuleLocalizationDeclaration

| Attribute | Value |
|---|---|
| Owner | Consumer module owner |
| Fields used by RI18n | `module_code`, `module_version`, `variation_points`, `local_fields`, `statutory_layouts`, `authority_profiles`, `conformance_profile_status` |
| Freshness | At module release and at conformance run |
| Fallback | A manual declaration form with the same fields, signed by the module owner |

#### 2.2.5 LegalEntity

| Attribute | Value |
|---|---|
| Owner | Organization master data |
| Fields used by RI18n | `legal_entity_id`, `country_code`, `jurisdiction_code`, `functional_currency`, `status` |
| Freshness | Daily or on change |
| Fallback | A governed import of the legal-entity list for standalone acceptance |

#### 2.2.6 Tenant

| Attribute | Value |
|---|---|
| Owner | Tenant administration |
| Fields used by RI18n | `tenant_id`, `operating_jurisdictions`, `languages`, `status` |
| Freshness | On change |
| Fallback | A single-tenant fixture with one operating jurisdiction and one language pair |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `RegulatoryVariationPoint` → `VariationBinding` | one to many | A variation point may have many bindings across jurisdictions, scopes, and dates; at most one is effective for a given scope and date. |
| `VariationBinding` → `JurisdictionPackManifest` | many to one | A binding may cite the pack that supplies its content; a manual binding may cite none. |
| `LocalizationProfile` → `StatutoryIdentifierType` | one to many | A profile lists the identifier types required in its jurisdiction. |
| `StatutoryLayout` → `MandatoryFieldSet` | many to one | Each layout version uses one field-set version. |
| `AuthorityProfile` → `StatutoryLayout` | one to many | An authority may require several document layouts by document type and language. |
| `LocalExtensionDefinition` → `LocalExtensionValue` | one to many | A definition has many values across records and dates. |
| `JurisdictionPackManifest` → `PackInstallation` | one to many | A manifest may be installed for many tenants and scopes. |
| `ConformanceProfile` → `ConformanceRun` | one to many | A profile is tested many times against different packs and dates. |
| `ConformanceRun` → `PackInstallation` | one to many | An installation cites the run that certified it. |
| `RegulatoryChangeImpact` → `RegulatoryVariationPoint` | many to many | One change may affect many variation points; one variation point may be affected by many changes. |
| `LocalizationException` → `VariationBinding` | many to one | An exception is a time-bound deviation from the binding that would otherwise apply. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 Variation Point Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Module code and unique variation code | `DRAFT` | None |
| `DRAFT` | Approve | Owner and platform owner approve; binding type and value type valid | `ACTIVE` | Available for binding; included in conformance profile count |
| `ACTIVE` | Deprecate | No ACTIVE binding without a successor plan | `DEPRECATED` | New bindings blocked; existing bindings remain valid until their end date |
| `DEPRECATED` | Retire | All bindings ended; module version no longer supported | `RETIRED` | Removed from new conformance profiles; history retained |

#### 2.4.2 Binding Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Variation point ACTIVE; effective window valid; no overlap | `DRAFT` | None |
| `DRAFT` | Submit | Content hash computed; source reference present for mandatory rules | `IN_REVIEW` | Routed to legal and platform review |
| `IN_REVIEW` | Approve | Approvals complete; conflict check passes | `APPROVED` | Scheduled for activation |
| `APPROVED` | Activate | Effective date reached; pack certified; conformance passed | `ACTIVE` | Used by resolution |
| `APPROVED` | Withdraw | Before activation | `WITHDRAWN` | Retained as evidence |
| `ACTIVE` | Supersede | Successor binding activated for the same scope | `SUPERSEDED` | Historical resolution still returns the old binding as of its window |

#### 2.4.3 Pack Installation Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Stage | Manifest RELEASED; conformance PASSED or CONDITIONAL | `STAGED` | Visible for testing; not used in production |
| `STAGED` | Activate | Tenant approval; effective date reached | `ACTIVE` | Bindings from the pack become effective for the target scope |
| `ACTIVE` | Suspend | Authority or legal direction; defect; security issue | `SUSPENDED` | New calculations blocked or fall back per policy; evidence retained |
| `ACTIVE` | Roll back | Approved rollback plan; prior manifest available | `ROLLED_BACK` | Prior manifest restored for the target scope |
| `SUSPENDED` | Reactivate | Cause resolved; conformance re-run passed | `ACTIVE` | Resumes use |
| `SUSPENDED` | Retire | Pack superseded permanently | `RETIRED` | No new use; history retained |

#### 2.4.4 Conformance Run Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Plan | Profile ACTIVE; manifest RELEASED | `PLANNED` | Test scope recorded |
| `PLANNED` | Start | Test environment ready; versions pinned | `RUNNING` | Results captured |
| `RUNNING` | Pass | All required cases pass | `PASSED` | Eligible to certify an installation |
| `RUNNING` | Fail | Any required case fails | `FAILED` | Pack cannot activate; defect routed to owner |
| `RUNNING` | Conditional | Only approved conditions remain | `CONDITIONAL` | Activation allowed with named conditions and expiry |

#### 2.4.5 Regulatory Change Impact Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Identify | Change reference and jurisdiction present | `IDENTIFIED` | Added to impact queue |
| `IDENTIFIED` | Assess | Affected variation points and packs identified | `ASSESSED` | Severity and effective date set |
| `ASSESSED` | Approve | Legal and platform approval; restatement plan if retroactive | `APPROVED` | Authoring and release work authorized |
| `APPROVED` | Implement | Pack released and activated | `IMPLEMENTED` | Evidence linked |
| `IMPLEMENTED` | Close | All affected scopes activated or excepted | `CLOSED` | Post-implementation review recorded |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| RIN-INV-001 | Every jurisdiction-specific behavior in a certified module is represented by an ACTIVE or DEPRECATED variation point; no country code branch exists in the core. |
| RIN-INV-002 | A mandatory variation point has an ACTIVE binding at or above its minimum specificity for every legal entity and date in scope. |
| RIN-INV-003 | No two ACTIVE bindings for the same variation point, jurisdiction, scope, and date overlap. |
| RIN-INV-004 | A binding's effective window is inside the effective window of every pack it cites. |
| RIN-INV-005 | A pack installation is ACTIVE only when a passed or conditional conformance run exists for the exact module and pack versions. |
| RIN-INV-006 | Historical resolution returns the binding set that was effective on the transaction date, even if a later binding was retroactively approved. |
| RIN-INV-007 | A local extension never shadows or redefines a canonical field. |
| RIN-INV-008 | A localization profile has exactly one ACTIVE version per tenant and jurisdiction on any date. |
| RIN-INV-009 | A statutory layout is never active without an ACTIVE mandatory field set for its effective window. |
| RIN-INV-010 | Currency amounts and rates are exact decimals stored as `NUMERIC`; no binary floating point is used in a binding, profile, layout, or conformance calculation. |
| RIN-INV-011 | Every tenant-scoped record begins its primary key with `tenant_id`; global reference entities are explicitly listed and never carry tenant data. |
| RIN-INV-012 | No binding, profile, layout, or pack is activated without an approval and retained evidence. |
| RIN-INV-013 | A tenant exception never overrides a mandatory rule and never outlives its approved end date. |
| RIN-INV-014 | A retired variation point, binding, layout, or pack remains reconstructable for historical evidence. |
| RIN-INV-015 | The same variation point code has one meaning across all jurisdictions; a country-specific semantic difference requires a new variation point. |

---

## 3. Functional Requirements

Requirements use MoSCoW priority. Every requirement has one business decision, one primary actor,
and testable acceptance criteria. A requirement that depends on a peer names the local contract in
§7 and the fallback in §7.7.

### 3.1 Variation Model

#### RIN-FR-001 — Define a regulatory variation point

- **Priority:** Must
- **Actors:** Module Owner, Regulatory Platform Owner
- **Statement:** The module shall let a module owner define a regulatory variation point with a
  stable code, the owning module and capability, the variation class, the value type, the permitted
  binding type, whether the rule is mandatory, whether fallback is allowed, the minimum specificity,
  and the module version in which it was introduced.
- **Preconditions:** The module localization profile exists and is in `DRAFT` or `ACTIVE`.
- **Trigger:** A module owner identifies behavior that differs by jurisdiction.
- **Outcome:** A `RegulatoryVariationPoint` in `DRAFT` with a unique code and a declared binding
  contract.
- **Rules:** RIN-BR-001, RIN-BR-002, RIN-BR-026
- **Acceptance criteria:**
  1. Given a new point `PAYROLL_EOSB_RATE` for module `PYR` with class `COUNTRY`, when saved, then
     the point is `DRAFT` and its code is unique within `PYR`.
  2. Given a second point with the same code in `PYR`, when saved, then the module rejects it with
     RIN-E-001.
  3. Given a point marked `mandatory` with `fallback_allowed = true`, when saved, then the module
     rejects it with RIN-E-003.
  4. Given a point retired in module version 2.0.0, when a 3.0.0 pack tries to bind it, then the
     module rejects the binding with RIN-E-002.

#### RIN-FR-002 — Classify a variation

- **Priority:** Must
- **Actors:** Module Owner, Chief Regulatory Architect
- **Statement:** The module shall classify every variation point as universal, country, subdivision,
  free zone, entity type, transaction type, population, or tenant, and shall use the classification
  to determine the minimum specificity and the permitted binding scope.
- **Preconditions:** The variation point exists.
- **Trigger:** Creation or review of a variation point.
- **Outcome:** A classification that constrains the scopes at which the point may be bound.
- **Rules:** RIN-BR-001, RIN-BR-004
- **Acceptance criteria:**
  1. Given class `COUNTRY`, when a binding is proposed at `GLOBAL` scope, then the module rejects it
     with RIN-E-002.
  2. Given class `TENANT`, when a binding is proposed at `COUNTRY` scope only, then the module warns
     that no tenant-level override exists and requires a platform decision.
  3. Given class `UNIVERSAL`, when any jurisdiction-specific binding is proposed, then the module
     rejects it with RIN-E-002.

#### RIN-FR-003 — Declare module localization readiness

- **Priority:** Must
- **Actors:** Module Owner, Regulatory Platform Owner
- **Statement:** The module shall require every module version that claims regulatory support to
  publish a localization readiness declaration listing its variation points, local fields, statutory
  layouts, authority profiles, and conformance profile status.
- **Preconditions:** The module version is being released.
- **Trigger:** Module release or conformance run.
- **Outcome:** A `ConformanceProfile` in `DRAFT` or `ACTIVE` and a declaration that can be compared
  with the module's actual variation points.
- **Rules:** RIN-BR-002, RIN-BR-020
- **Acceptance criteria:**
  1. Given a module version with 12 active variation points, when the declaration lists 10, then the
     conformance run fails with RIN-E-028.
  2. Given a declaration with no statutory layouts while the module produces statutory output, then
     the platform owner must record an approved exception.
  3. Given a declaration approved by the module owner, when the conformance profile is activated,
     then the profile records the approver and timestamp.

#### RIN-FR-004 — Bind a variation point

- **Priority:** Must
- **Actors:** Country Pack Owner, Regulatory Platform Owner, Legal Counsel
- **Statement:** The module shall bind a variation point to a governed artifact — a parameter value,
  decision table, formula, script version, statutory layout, mandatory field set, authority profile,
  or local extension — with an effective window, a jurisdiction and scope, a source reference, an
  approval, and a content hash.
- **Preconditions:** The variation point is `ACTIVE` or `DEPRECATED`; the binding type is permitted by
  the point.
- **Trigger:** A new or changed country rule.
- **Outcome:** A `VariationBinding` in `DRAFT` or `IN_REVIEW`.
- **Rules:** RIN-BR-004, RIN-BR-005, RIN-BR-017
- **Acceptance criteria:**
  1. Given a country pack binding for `AE` effective 2026-01-01 with no end date, when saved, then
     the binding is `DRAFT` and its content hash is populated.
  2. Given a binding that starts before the cited pack's effective date, when saved, then the module
     rejects it with RIN-E-005.
  3. Given a mandatory point bound without a legal source reference, when submitted, then the module
     rejects it with RIN-E-006.
  4. Given two bindings for the same point, jurisdiction, and scope with overlapping windows, when
     the second is activated, then the module rejects it with RIN-E-004.

#### RIN-FR-005 — Detect an unbound mandatory variation

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Internal Auditor
- **Statement:** The module shall detect and report every mandatory variation point that has no
  effective binding at or above its minimum specificity for a legal entity on a date, and shall block
  the dependent regulatory calculation until the gap is resolved or an approved exception exists.
- **Preconditions:** A binding set is requested or a pack is about to activate.
- **Trigger:** Resolution, activation, or scheduled coverage check.
- **Outcome:** A gap record with the variation point, jurisdiction, scope, date, and responsible
  owner, and a blocked calculation where the policy requires blocking.
- **Rules:** RIN-BR-003, RIN-BR-019
- **Acceptance criteria:**
  1. Given a mandatory UAE WPS variation with no binding for legal entity `LE-100` on 2026-12-01,
     when the binding set is resolved, then the result is `Incomplete` with RIN-E-006 and the
     calculation is blocked.
  2. Given the same gap but an approved tenant exception effective on the date, when resolved, then
     the result is `ResolvedWithException` and the exception is recorded in the evidence.
  3. Given a non-mandatory variation with no binding and a configured default, when resolved, then
     the default is used and a warning is recorded.

### 3.2 Effective Dating and History

#### RIN-FR-006 — Version a regulatory binding

- **Priority:** Must
- **Actors:** Country Pack Owner, Regulatory Platform Owner
- **Statement:** The module shall version every binding change, preserve the prior version, and never
  edit an activated binding in place; a change creates a successor version with its own effective
  window, source, approval, and content hash.
- **Preconditions:** A binding exists.
- **Trigger:** A rate, threshold, form, or rule change.
- **Outcome:** A successor binding and a supersession link; the prior binding remains reconstructable.
- **Rules:** RIN-BR-005, RIN-BR-024
- **Acceptance criteria:**
  1. Given an active binding effective 2026-01-01, when a successor effective 2027-01-01 is created,
     then the prior binding's `effective_to` becomes 2026-12-31 and the successor is linked.
  2. Given an attempt to edit the value of an active binding directly, when saved, then the module
     rejects it with RIN-E-010.
  3. Given a transaction dated 2026-06-15 after the successor is active, when resolved, then the
     prior binding is returned and the evidence names its version.

#### RIN-FR-007 — Reconstruct behavior as of a date

- **Priority:** Must
- **Actors:** Internal Auditor, Regulatory Platform Owner
- **Statement:** The module shall reconstruct the exact binding set, localization profile, pack
  version, and conformance run that governed a legal entity and transaction on a historical date,
  without using a later binding or a later pack.
- **Preconditions:** The historical records are retained.
- **Trigger:** Audit, dispute, restatement, or regulator inquiry.
- **Outcome:** A reconstruction record with the as-of binding set and an evidence hash.
- **Rules:** RIN-BR-024, RIN-BR-029
- **Acceptance criteria:**
  1. Given a transaction dated 2026-03-31, when reconstructed after a 2026-10-01 change, then the
     result uses the 2026-03-31 binding and pack versions.
  2. Given a pack that was suspended on the transaction date, when reconstructed, then the
     reconstruction reports the suspension and does not silently substitute a later pack.
  3. Given retained evidence for the period, when the reconstruction runs, then the evidence hash
     equals the hash recorded at the original calculation.

#### RIN-FR-008 — Schedule a future-dated change

- **Priority:** Must
- **Actors:** Country Pack Owner, Regulatory Platform Owner
- **Statement:** The module shall schedule a binding, profile, layout, or pack change for a future
  effective date, keep it inactive until that date, and activate it without re-authoring or manual
  data entry.
- **Preconditions:** The change is approved and its effective date is in the future.
- **Trigger:** Publication of a law with a known future date.
- **Outcome:** A scheduled change with a visible activation date and a pre-activation checklist.
- **Rules:** RIN-BR-005, RIN-BR-012
- **Acceptance criteria:**
  1. Given a binding approved on 2026-12-01 with effective date 2027-04-01, when resolved on
     2027-03-31, then the prior binding applies.
  2. Given the same binding, when resolved on 2027-04-01, then the new binding applies without
     manual intervention.
  3. Given a scheduled change whose pack fails conformance before activation, when the activation
     date arrives, then activation is blocked with RIN-E-027 and the prior binding remains in force.

#### RIN-FR-009 — Apply a retroactive change with restatement

- **Priority:** Must
- **Actors:** Legal Counsel, Regulatory Platform Owner, Internal Auditor
- **Statement:** The module shall support a binding change whose effective date is earlier than its
  approval date only with an approved restatement plan that identifies affected transactions,
  calculates the restated result, records the prior and new evidence, and preserves the original
  result for audit.
- **Preconditions:** The change is classified as retroactive and a restatement plan exists.
- **Trigger:** A law, court decision, or authority guidance applies from a past date.
- **Outcome:** A restatement record, affected-transaction list, restated results, and preserved
  original evidence.
- **Rules:** RIN-BR-006, RIN-BR-024
- **Acceptance criteria:**
  1. Given a retroactive change effective 2026-01-01 approved on 2026-11-01, when activated, then the
     module requires a restatement plan before activation.
  2. Given 120 affected transactions, when the restatement runs, then each original result is
     preserved and each restated result cites the new binding and the restatement reference.
  3. Given a closed accounting period affected by the change, when the plan is approved, then the
     module records the period-control exception and routes the accounting correction to the ledger
     owner.

### 3.3 Precedence and Fallback

#### RIN-FR-010 — Resolve the most-specific binding

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Consumer Module
- **Statement:** The module shall resolve a variation point by selecting the most specific applicable
  binding along the jurisdiction path and scope, applying the configured precedence, and returning the
  resolution evidence.
- **Preconditions:** At least one binding exists for the point or a permitted fallback exists.
- **Trigger:** A consumer requests a binding set or a single variation value.
- **Outcome:** The selected binding, the candidates considered, the precedence reason, and an evidence
  hash.
- **Rules:** RIN-BR-004, RIN-BR-023
- **Acceptance criteria:**
  1. Given country and free-zone bindings for the same point, when resolved for the free zone, then
     the free-zone binding wins and the evidence lists both candidates.
  2. Given two bindings at the same specificity with different precedence, when resolved, then the
     lower precedence number wins.
  3. Given two bindings at the same specificity and the same precedence, when resolved, then the
     module blocks with RIN-E-008.

#### RIN-FR-011 — Apply an approved tenant exception

- **Priority:** Should
- **Actors:** Tenant Administrator, Legal Counsel
- **Statement:** The module shall allow a time-bound tenant exception to a non-mandatory binding when
  it is justified, legally supported, approved, and within the configured maximum duration, and shall
  record the exception in every affected result.
- **Preconditions:** The variation point is not mandatory; the exception is within duration limits.
- **Trigger:** A tenant-specific operating model or authority ruling.
- **Outcome:** An `LocalizationException` in `APPROVED` or `ACTIVE` and an exception-aware resolution.
- **Rules:** RIN-BR-007, RIN-BR-013
- **Acceptance criteria:**
  1. Given a 90-day exception with a legal opinion, when approved, then it applies only to the named
     scope and is shown in the evidence.
  2. Given an exception proposal for a mandatory point, when submitted, then the module rejects it
     with RIN-E-013.
  3. Given an exception whose end date exceeds the configured maximum, when saved, then the module
     rejects it with RIN-E-012.

#### RIN-FR-012 — Block silent fallback for a mandatory rule

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Internal Auditor
- **Statement:** The module shall never substitute a lower-specificity value, a default, or another
  jurisdiction's value for an unbound mandatory rule; it shall block the dependent calculation and
  report the gap.
- **Preconditions:** A mandatory variation point is unbound at the applicable specificity.
- **Trigger:** Resolution or calculation.
- **Outcome:** A blocked result with RIN-E-006 and a gap record; no silent substitution.
- **Rules:** RIN-BR-003, RIN-BR-004
- **Acceptance criteria:**
  1. Given a mandatory Saudi GOSI rate unbound for 2026-07-01, when payroll runs, then the statutory
     calculation is blocked and the payroll is not posted.
  2. Given a default value configured for the same point, when the gap is detected, then the default
     is not used and the result records `MANDATORY_GAP`.
  3. Given a gap that is resolved before the filing deadline, when the calculation is rerun, then the
     result is complete and the gap is closed with evidence.

#### RIN-FR-013 — Detect conflicting bindings

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Internal Auditor
- **Statement:** The module shall detect overlapping effective windows, contradictory values at the
  same precedence, pack conflicts, and cross-jurisdiction conflicts before activation, and shall
  prevent an ambiguous binding set from being used.
- **Preconditions:** A candidate binding, pack, or profile is being activated.
- **Trigger:** Activation, scheduled validation, or resolution.
- **Outcome:** A conflict record with the conflicting bindings, the scope, the date, and the
  recommended resolution.
- **Rules:** RIN-BR-005, RIN-BR-017, RIN-BR-018
- **Acceptance criteria:**
  1. Given two active bindings with overlapping windows, when the second is activated, then the
     module rejects it with RIN-E-004.
  2. Given a pack dependency that conflicts with an installed pack, when staged, then the module
     rejects it with RIN-E-025.
  3. Given a cross-border transaction whose two sides resolve to contradictory mandatory rules, when
     resolved, then the module returns RIN-E-031 and routes the case to legal review.

### 3.4 Localization Profiles

#### RIN-FR-014 — Maintain a localization profile

- **Priority:** Must
- **Actors:** Localization Analyst, Regulatory Platform Owner
- **Statement:** The module shall maintain an effective-dated localization profile per tenant and
  jurisdiction covering languages, calendars, currency and minor units, number/date/address/name
  formats, identifier types, and national-language output requirements.
- **Preconditions:** The jurisdiction exists.
- **Trigger:** A new country, a format change, or a language requirement.
- **Outcome:** A `LocalizationProfile` in `DRAFT` or `ACTIVE` with exactly one active version per
  jurisdiction and date.
- **Rules:** RIN-BR-008, RIN-BR-009, RIN-BR-010
- **Acceptance criteria:**
  1. Given an existing active UAE profile, when a second active profile for the same jurisdiction and
     date is approved, then the module rejects it with RIN-E-014.
  2. Given `dual_language_required = true` with only one language, when saved, then the module
     rejects it with RIN-E-015.
  3. Given a profile change effective 2027-01-01, when output is produced on 2026-12-31, then the
     prior profile applies.

#### RIN-FR-015 — Configure languages and dual-language output

- **Priority:** Must
- **Actors:** Localization Analyst, Legal Counsel
- **Statement:** The module shall configure the languages required for statutory output and shall
  ensure that a document requiring dual-language output is produced with both the primary and the
  additional language, using the same approved statutory layout version.
- **Preconditions:** The localization profile is active; approved layout versions exist for each
  language.
- **Trigger:** Statutory document or report generation.
- **Outcome:** A dual-language output record that references the language versions used and their
  layout versions.
- **Rules:** RIN-BR-009, RIN-BR-012
- **Acceptance criteria:**
  1. Given a UAE tax invoice requiring Arabic and English, when generated, then both language
     versions are present and the layout versions are recorded.
  2. Given only one approved language layout, when dual-language output is requested, then the module
     blocks with RIN-E-015.
  3. Given a corrected layout for one language, when a new document is generated, then the corrected
     version is used without changing the other language's version.

#### RIN-FR-016 — Configure calendar and date presentation

- **Priority:** Must
- **Actors:** Localization Analyst, Regulatory Platform Owner
- **Statement:** The module shall configure Gregorian, Hijri, or dual-calendar presentation per
  jurisdiction, define the Hijri variant and conversion basis, keep stored dates Gregorian, and
  present the configured calendar on statutory output.
- **Preconditions:** The localization profile is active.
- **Trigger:** Output generation or date display.
- **Outcome:** Calendar-aware presentation with the conversion evidence and the stored Gregorian
  value.
- **Rules:** RIN-BR-010
- **Acceptance criteria:**
  1. Given a dual-calendar profile, when a statutory document is generated, then both dates appear
     and the Gregorian value remains the stored value.
  2. Given a Hijri conversion that falls on a month boundary, when presented, then the configured
     variant determines the result and the conversion basis is recorded.
  3. Given a change to the Hijri variant, when activated, then historical documents retain their
     original presentation and evidence.

#### RIN-FR-017 — Configure currency, number, and address formats

- **Priority:** Must
- **Actors:** Localization Analyst, Regulatory Platform Owner
- **Statement:** The module shall configure the jurisdiction's currency, minor units, number and
  date formats, address structure, and name structure, and shall validate statutory output against
  the configured profile.
- **Preconditions:** The profile is active.
- **Trigger:** Output generation, master-data validation, or profile change.
- **Outcome:** Formatted output with a profile-version reference and validation evidence.
- **Rules:** RIN-BR-008, RIN-BR-010
- **Acceptance criteria:**
  1. Given a BHD amount with three minor units, when output is generated, then the amount is
     presented with three decimals and the profile is recorded.
  2. Given a three-line address requirement, when a two-line address is supplied, then the module
     reports an address-format gap with RIN-E-017.
  3. Given a profile change to the name structure, when a historical document is reprinted, then the
     original structure is used unless a restatement is approved.

#### RIN-FR-018 — Configure statutory identifier types

- **Priority:** Must
- **Actors:** Localization Analyst, Legal Counsel
- **Statement:** The module shall maintain the statutory identifier types required in each
  jurisdiction, including the issuing authority, format pattern, checksum rule where applicable,
  masked display, and the entities to which each type applies.
- **Preconditions:** The jurisdiction exists.
- **Trigger:** A new registration requirement or identifier format change.
- **Outcome:** An `StatutoryIdentifierType` in `ACTIVE` or `DEPRECATED` status.
- **Rules:** RIN-BR-011
- **Acceptance criteria:**
  1. Given a UAE TRN type with a 15-digit pattern, when a 14-digit value is validated, then the
     module rejects it with RIN-E-017.
  2. Given a deprecated identifier type, when a historical document is reprinted, then the old type
     is accepted and the deprecation is recorded.
  3. Given a new identifier type with no format pattern, when activated, then the module rejects it
     with RIN-E-017.

#### RIN-FR-019 — Validate statutory identifier values

- **Priority:** Must
- **Actors:** Localization Analyst, Consumer Module
- **Statement:** The module shall validate a statutory identifier against its configured format,
  checksum, jurisdiction, and entity scope before it is used on statutory output, and shall return a
  precise validation result.
- **Preconditions:** The identifier type is active.
- **Trigger:** Master-data save, document generation, or filing preparation.
- **Outcome:** A validation result with the identifier type, the failed rule, and the masked value.
- **Rules:** RIN-BR-011
- **Acceptance criteria:**
  1. Given a valid Saudi VAT number, when validated, then the result is `Valid` and the value is
     masked in the response.
  2. Given an identifier with a valid format but a failed checksum, when validated, then the result
     is `Invalid` with `CHECKSUM_FAILED`.
  3. Given an identifier type that does not apply to the entity, when validated, then the result is
     `Invalid` with `SCOPE_MISMATCH`.

### 3.5 Statutory Layouts and Authority Profiles

#### RIN-FR-020 — Define a statutory layout

- **Priority:** Must
- **Actors:** Localization Analyst, Legal Counsel
- **Statement:** The module shall define a versioned statutory layout for a jurisdiction, document
  type, and language, including the mandatory field set, field order, labels, numbering rule, and
  retention policy, and shall keep an activated version immutable.
- **Preconditions:** The mandatory field set and retention policy exist.
- **Trigger:** A new statutory form, a form change, or a language requirement.
- **Outcome:** A `StatutoryLayout` in `DRAFT` or `ACTIVE`.
- **Rules:** RIN-BR-012, RIN-BR-013
- **Acceptance criteria:**
  1. Given a new layout version, when activated, then any later edit is rejected with RIN-E-019 and a
     successor version is required.
  2. Given a layout with a missing mandatory field, when activated, then the module rejects it with
     RIN-E-018.
  3. Given two layouts for the same document type and language with overlapping dates, when the
     second is activated, then the module rejects it with RIN-E-018.

#### RIN-FR-021 — Define a mandatory field set

- **Priority:** Must
- **Actors:** Localization Analyst, Legal Counsel
- **Statement:** The module shall define an ordered mandatory field set for a jurisdiction, document
  type, and version, including each field's code, label, data type, required flag, repeating flag,
  and source hint, and shall validate that every required field can be sourced from the consumer.
- **Preconditions:** The document type exists.
- **Trigger:** A new form or a field change.
- **Outcome:** A `MandatoryFieldSet` in `DRAFT` or `ACTIVE`.
- **Rules:** RIN-BR-013
- **Acceptance criteria:**
  1. Given a field set with a duplicate field code, when saved, then the module rejects it with
     RIN-E-018.
  2. Given a required field with no source hint, when the consuming module is declared, then the
     module records an unsourced-field warning and requires an approved mapping.
  3. Given a field set change, when a new layout version references it, then the prior layout remains
     valid for its effective window.

#### RIN-FR-022 — Define document numbering and retention

- **Priority:** Must
- **Actors:** Localization Analyst, Internal Auditor
- **Statement:** The module shall define the statutory numbering rule and retention policy for each
  document type and jurisdiction, including sequence scope, reset rule, gap handling, retention
  period, legal hold, and archival expectations.
- **Preconditions:** The document type and jurisdiction exist.
- **Trigger:** A new statutory document or a retention change.
- **Outcome:** A numbering rule and retention policy referenced by the statutory layout.
- **Rules:** RIN-BR-012, RIN-BR-024
- **Acceptance criteria:**
  1. Given a numbering rule with an annual reset, when the new year starts, then the sequence resets
     and the change is evidenced.
  2. Given a document type with a seven-year retention rule, when a five-year deletion request is
     made, then the module blocks deletion with RIN-E-024.
  3. Given a legal hold, when retention expiry is reached, then deletion is blocked and the hold is
     recorded.


#### RIN-FR-023 — Define an authority profile

- **Priority:** Must
- **Actors:** Localization Analyst, Legal Counsel
- **Statement:** The module shall define an effective-dated authority profile for each jurisdiction,
  authority, and regulatory domain, including the authority name, channel type, filing cadence,
  filing calendar, evidence requirements, and acknowledgement expectation.
- **Preconditions:** The jurisdiction and domain exist.
- **Trigger:** A new authority, a channel change, or a filing change.
- **Outcome:** An `AuthorityProfile` in `DRAFT` or `ACTIVE`.
- **Rules:** RIN-BR-014
- **Acceptance criteria:**
  1. Given a monthly authority profile, when activated without a filing calendar, then the module
     rejects it with RIN-E-020.
  2. Given an authority that requires an acknowledgement, when its evidence requirements are empty,
     then the module rejects it with RIN-E-020.
  3. Given a channel change effective 2027-01-01, when a filing is prepared on 2026-12-31, then the
     prior channel applies.

#### RIN-FR-024 — Define a filing calendar

- **Priority:** Must
- **Actors:** Localization Analyst, Regulatory Platform Owner
- **Statement:** The module shall define a filing calendar per authority profile, including the
  period, due date, grace period, submission window, blackout dates, and the calendar basis, and shall
  expose the calendar to the authority-facing module.
- **Preconditions:** The authority profile exists.
- **Trigger:** A new filing obligation or a due-date change.
- **Outcome:** A filing calendar with effective dates and a testable next-due-date result.
- **Rules:** RIN-BR-014
- **Acceptance criteria:**
  1. Given a quarterly calendar with a 30-day due date, when the period ends 2026-12-31, then the
     due date is 2027-01-30 and the result is recorded.
  2. Given a public-holiday adjustment, when the due date falls on a holiday, then the calendar
     applies the configured rule and records the adjustment.
  3. Given a change to the calendar, when a historical filing is reviewed, then the original due date
     is reconstructed.

### 3.6 Local Extensions

#### RIN-FR-025 — Define a local extension

- **Priority:** Must
- **Actors:** Module Owner, Localization Analyst, Tenant Administrator
- **Statement:** The module shall define a local extension field for a canonical entity when a
  jurisdiction or tenant requires data that the canonical model does not carry, with a unique field
  code, data type, validation, jurisdiction or tenant scope, required flag, and searchability.
- **Preconditions:** The canonical entity exists; the field does not shadow a canonical field.
- **Trigger:** A jurisdiction-specific data requirement.
- **Outcome:** A `LocalExtensionDefinition` in `DRAFT` or `ACTIVE`.
- **Rules:** RIN-BR-015
- **Acceptance criteria:**
  1. Given an extension field `oman_civil_id` on the employee entity, when activated, then the field
     is available only in the configured jurisdiction.
  2. Given an extension whose field code equals a canonical field name, when saved, then the module
     rejects it with RIN-E-021.
  3. Given a retired extension, when a new employee record is created, then the field is not offered
     but historical values remain readable.

#### RIN-FR-026 — Capture and validate a local extension value

- **Priority:** Must
- **Actors:** Tenant Administrator, Consumer Module
- **Statement:** The module shall capture a local extension value with an effective date, apply the
  configured validation, preserve prior values, and make the value available to statutory output and
  reporting without changing the canonical entity.
- **Preconditions:** The extension definition is active.
- **Trigger:** Master-data save or document generation.
- **Outcome:** A `LocalExtensionValue` with validation evidence and effective dating.
- **Rules:** RIN-BR-015, RIN-BR-016
- **Acceptance criteria:**
  1. Given a required extension with no value, when the record is saved, then the module rejects it
     with RIN-E-022.
  2. Given a value that fails the configured pattern, when saved, then the module rejects it with
     RIN-E-022.
  3. Given a value change effective 2027-01-01, when a document is produced on 2026-12-31, then the
     prior value is used.

#### RIN-FR-027 — Keep local extensions jurisdiction-scoped and reportable

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Internal Auditor
- **Statement:** The module shall enforce the jurisdiction or tenant scope of every local extension,
  prevent cross-jurisdiction exposure, and include extension values in the configured reports and
  statutory field mappings.
- **Preconditions:** The extension definition is active.
- **Trigger:** Report generation, data export, or cross-entity query.
- **Outcome:** Scope-enforced values and a reportable extension catalogue.
- **Rules:** RIN-BR-015, RIN-BR-025
- **Acceptance criteria:**
  1. Given a Saudi-only extension, when a UAE user queries the entity, then the extension is not
     returned, and the access is recorded.
  2. Given a report that includes an extension, when the extension is not active for the jurisdiction,
     then the column is empty rather than misleading.
  3. Given a data export, when a tenant scope is not supplied, then the module rejects the request
     with RIN-E-032.

### 3.7 Pack Manifests and Compatibility

#### RIN-FR-028 — Define a pack manifest

- **Priority:** Must
- **Actors:** Country Pack Owner, Regulatory Platform Owner
- **Statement:** The module shall define a pack manifest with the pack code, version, jurisdictions,
  domains, supported module versions, dependencies, contents and hashes, effective window, and
  certification status.
- **Preconditions:** The pack content exists and is hashed.
- **Trigger:** A new pack or a pack version.
- **Outcome:** A `JurisdictionPackManifest` in `DRAFT` or `RELEASED`.
- **Rules:** RIN-BR-017, RIN-BR-018
- **Acceptance criteria:**
  1. Given a manifest with one content hash that does not match its content, when validated, then
     the module rejects it with RIN-E-023.
  2. Given a manifest with an empty module version range, when saved, then the module rejects it with
     RIN-E-024.
  3. Given a manifest with a dependency that is not available, when released, then the module rejects
     it with RIN-E-025.

#### RIN-FR-029 — Evaluate pack compatibility

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Module Owner
- **Statement:** The module shall evaluate a pack manifest against the installed module versions,
  required dependencies, variation-point contract, profile requirements, and conformance profile, and
  shall return a compatibility result with the blocking and advisory findings.
- **Preconditions:** The manifest is `RELEASED` and the module declaration exists.
- **Trigger:** Staging, activation, or upgrade.
- **Outcome:** A compatibility result with `Compatible`, `CompatibleWithWarnings`, or `Incompatible`
  and the findings.
- **Rules:** RIN-BR-018, RIN-BR-020
- **Acceptance criteria:**
  1. Given a module version outside the manifest's range, when evaluated, then the result is
     `Incompatible` with RIN-E-024.
  2. Given a module version inside the range but a missing optional dependency, when evaluated, then
     the result is `CompatibleWithWarnings`.
  3. Given a mandatory variation point with no binding in the pack, when evaluated, then the result
     is `Incompatible` with RIN-E-006.

#### RIN-FR-030 — Stage, activate, suspend, and roll back a pack

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Tenant Administrator
- **Statement:** The module shall stage a pack for a target scope, activate it only through the
  conformance gate, suspend it on a legal or operational direction, and roll it back to the last
  known-good manifest without losing evidence.
- **Preconditions:** The manifest is `RELEASED`; a conformance run exists.
- **Trigger:** Activation, a defect, an authority direction, or a rollback decision.
- **Outcome:** A `PackInstallation` state transition with the actor, reason, timestamp, and evidence.
- **Rules:** RIN-BR-019, RIN-BR-027
- **Acceptance criteria:**
  1. Given a staged pack with a passed conformance run, when activated, then the installation is
     `ACTIVE` and the conformance run is linked.
  2. Given a failed conformance run, when activation is attempted, then the module blocks it with
     RIN-E-026.
  3. Given an active pack, when suspended, then new calculations are blocked or degraded per policy
     and the reason is recorded.
  4. Given a rollback, when completed, then the prior manifest is active and the rolled-back pack is
     retained as `ROLLED_BACK`.

#### RIN-FR-031 — Detect pack dependency and content-hash failures

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Internal Auditor
- **Statement:** The module shall detect a missing, cyclic, or version-conflicting dependency and a
  content hash mismatch before a pack is staged or activated, and shall report the exact failing
  dependency or content item.
- **Preconditions:** The manifest is being validated.
- **Trigger:** Staging, activation, or scheduled integrity check.
- **Outcome:** A validation failure with the dependency or content reference and the expected and
  actual hashes.
- **Rules:** RIN-BR-017, RIN-BR-018
- **Acceptance criteria:**
  1. Given a pack that depends on a pack version that is not installed, when staged, then the module
     rejects it with RIN-E-025.
  2. Given a cyclic dependency, when validated, then the module rejects it with RIN-E-025 and names
     the cycle.
  3. Given a content item changed after manifest creation, when the integrity check runs, then the
     module reports RIN-E-023 and blocks activation.

### 3.8 Conformance and Certification

#### RIN-FR-032 — Define a module conformance profile

- **Priority:** Must
- **Actors:** Module Owner, Regulatory Platform Owner
- **Statement:** The module shall define a conformance profile for a module version that lists the
  required variation classes, the active variation points, the required localization profiles, the
  statutory layouts, the authority profiles, and the test suite to be executed.
- **Preconditions:** The module declaration is approved.
- **Trigger:** A module release or a variation-model change.
- **Outcome:** A `ConformanceProfile` in `DRAFT` or `ACTIVE`.
- **Rules:** RIN-BR-002, RIN-BR-020
- **Acceptance criteria:**
  1. Given a module with 12 active variation points, when the profile lists 10, then activation is
     rejected with RIN-E-028.
  2. Given a profile without a test suite, when activated, then the module rejects it with RIN-E-028.
  3. Given a profile change, when a pack is re-certified, then the new profile version is recorded
     in the run.

#### RIN-FR-033 — Run localization conformance

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Module Owner
- **Statement:** The module shall execute the conformance suite for a module version and pack version,
  capture each test case result and evidence, and produce a pass, fail, or conditional result bound
  to the exact versions tested.
- **Preconditions:** The profile is active; the pack is released.
- **Trigger:** Pack certification or module upgrade.
- **Outcome:** A `ConformanceRun` with test results, evidence hash, and a completion timestamp.
- **Rules:** RIN-BR-020
- **Acceptance criteria:**
  1. Given all required cases pass, when the run completes, then the result is `PASSED` and the
     evidence hash is recorded.
  2. Given a failed mandatory case, when the run completes, then the result is `FAILED` and the pack
     cannot activate.
  3. Given a conditional case with an approved condition and expiry, when the run completes, then the
     result is `CONDITIONAL` and the condition is recorded.

#### RIN-FR-034 — Certify a pack for a module version

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Legal Counsel
- **Statement:** The module shall certify a pack only when a passed or conditional conformance run
  exists for the exact module and pack versions, the legal review is recorded, and every condition is
  named with an owner and expiry.
- **Preconditions:** The conformance run is complete; the legal review is recorded.
- **Trigger:** Pack release or activation.
- **Outcome:** A certification record linked to the manifest, conformance run, and legal review.
- **Rules:** RIN-BR-019, RIN-BR-020
- **Acceptance criteria:**
  1. Given a passed run but no legal review, when certification is requested, then the module blocks
     it with RIN-E-026.
  2. Given a conditional run, when certified, then the manifest status is `CONDITIONAL` and the
     condition expiry is visible.
  3. Given a certification, when the pack is activated, then the installation references the
     certification and run identifiers.

### 3.9 Change Impact and Evolution

#### RIN-FR-035 — Register a regulatory change

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Country Pack Owner
- **Statement:** The module shall register a regulatory change with its source, authority,
  jurisdiction, publication date, effective date, change type, urgency, and affected domains, and
  shall link it to the pack and variation points it may affect.
- **Preconditions:** The source and jurisdiction are known.
- **Trigger:** A new law, regulation, guidance, or authority decision.
- **Outcome:** A registered change with a unique reference and an owner.
- **Rules:** RIN-BR-021
- **Acceptance criteria:**
  1. Given a new e-invoicing decision, when registered, then the change records the source, effective
     date, and affected domain.
  2. Given a change without an effective date, when registered, then the module requires an
     assumption and an open question.
  3. Given a change that affects three modules, when assessed, then all three module codes are
     recorded.

#### RIN-FR-036 — Assess change impact on variation points

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Module Owner
- **Statement:** The module shall assess a registered change against the variation model and identify
  affected variation points, bindings, packs, layouts, authority profiles, local extensions, module
  versions, and tenants, with a severity and an effort estimate.
- **Preconditions:** The change is registered.
- **Trigger:** Change triage or planning.
- **Outcome:** A `RegulatoryChangeImpact` with the affected objects, severity, and recommended action.
- **Rules:** RIN-BR-021, RIN-BR-022
- **Acceptance criteria:**
  1. Given a rate change, when assessed, then the affected variation point and pack are identified
     and severity is `MEDIUM` or higher.
  2. Given a change that affects a mandatory rule, when assessed, then severity is at least `HIGH`
     and legal review is required.
  3. Given a retroactive change, when assessed, then the impact record requires a restatement plan.

#### RIN-FR-037 — Simulate a change before release

- **Priority:** Should
- **Actors:** Regulatory Platform Owner, Module Owner
- **Statement:** The module shall simulate a proposed binding, profile, layout, or pack change against
  a defined population and date range and report the affected results, exceptions, and differences
  before release.
- **Preconditions:** The proposed change is in `DRAFT` or `IN_REVIEW`.
- **Trigger:** Pre-release validation.
- **Outcome:** A simulation result with the population, date range, changed results, and exceptions.
- **Rules:** RIN-BR-021
- **Acceptance criteria:**
  1. Given a proposed rate change, when simulated for 1,000 employees, then the module reports the
     changed net pay by employee and the total difference.
  2. Given a proposed layout change, when simulated, then the module reports documents that would
     fail the new mandatory field set.
  3. Given a simulation with an unsupported population, when run, then the module rejects it with
     RIN-E-032.

#### RIN-FR-038 — Retire a variation point, pack, or jurisdiction

- **Priority:** Must
- **Actors:** Regulatory Platform Owner, Country Pack Owner
- **Statement:** The module shall retire a variation point, pack, or jurisdiction only when no active
  dependency requires it, a successor or exception path exists, the end date is recorded, and
  historical evidence remains reconstructable.
- **Preconditions:** The object is active or deprecated.
- **Trigger:** A jurisdiction exit, a pack replacement, or a model simplification.
- **Outcome:** A retirement record with the end date, successor, affected tenants, and retained
  evidence.
- **Rules:** RIN-BR-022, RIN-BR-029
- **Acceptance criteria:**
  1. Given an active pack with installed tenants, when retirement is requested, then the module
     blocks it with RIN-E-030 until a successor is installed.
  2. Given a variation point with no active binding, when retired, then the point is `RETIRED` and
     historical bindings remain readable.
  3. Given a retired pack, when a historical result is reconstructed, then the pack version and
     evidence are still returned.

### 3.10 Multi-Jurisdiction and Evidence

#### RIN-FR-039 — Resolve a binding set per legal entity

- **Priority:** Must
- **Actors:** Consumer Module, Regulatory Platform Owner
- **Statement:** The module shall resolve a complete binding set for a legal entity, domain, and
  as-of date, using the legal entity's jurisdiction path, scope, and population, and shall return the
  set with evidence and warnings.
- **Preconditions:** The legal entity and jurisdiction path exist.
- **Trigger:** A regulatory calculation or filing preparation.
- **Outcome:** A resolved binding set with the selected binding for every variation point and an
  evidence hash.
- **Rules:** RIN-BR-004, RIN-BR-023, RIN-BR-025
- **Acceptance criteria:**
  1. Given a legal entity in `AE-AJ-FZ-AFZ`, when resolved, then the free-zone binding wins over the
     country binding and the evidence lists the path.
  2. Given two legal entities in different countries, when resolved in one batch, then each gets its
     own binding set and no value leaks between them.
  3. Given a missing mandatory binding, when resolved, then the result is `Incomplete` with RIN-E-006.

#### RIN-FR-040 — Handle a cross-border transaction

- **Priority:** Must
- **Actors:** Consumer Module, Legal Counsel
- **Statement:** The module shall resolve each side of a cross-border transaction against its own
  legal entity, jurisdiction, and date, and shall report when the two sides rely on conflicting
  mandatory rules, rather than applying one side's rule to both.
- **Preconditions:** Both legal entities and their jurisdictions exist.
- **Trigger:** An intra-GCC or cross-border supply, payment, payroll, or filing.
- **Outcome:** Two binding sets, a conflict result where applicable, and evidence for both sides.
- **Rules:** RIN-BR-023
- **Acceptance criteria:**
  1. Given a UAE supplier and a Saudi customer, when resolved, then the UAE and Saudi binding sets
     are returned separately.
  2. Given a transaction where the two sides resolve to different mandatory VAT treatments, when
     resolved, then the module returns a conflict with RIN-E-031 and routes it to legal review.
  3. Given a transaction where one side has no applicable binding, when resolved, then that side is
     `Incomplete` and the other side is not silently used.

#### RIN-FR-041 — Consolidate multi-jurisdiction reporting

- **Priority:** Should
- **Actors:** Regulatory Platform Owner, Internal Auditor
- **Statement:** The module shall produce consolidated reporting across legal entities and
  jurisdictions that preserves the jurisdiction basis, the binding versions, and the local exceptions,
  and shall not aggregate incompatible rules into a single unqualified total.
- **Preconditions:** Multiple legal entities are in scope.
- **Trigger:** Group reporting, audit, or management review.
- **Outcome:** A consolidated report with jurisdiction breakdown and evidence references.
- **Rules:** RIN-BR-023, RIN-BR-025
- **Acceptance criteria:**
  1. Given three legal entities in three countries, when consolidated, then the report shows each
     jurisdiction separately and a total that names the basis.
  2. Given an exception in one entity, when consolidated, then the exception is disclosed and does
     not change the other entities' values.
  3. Given a missing jurisdiction, when consolidated, then the report is marked incomplete rather
     than omitting the entity silently.

#### RIN-FR-042 — Record and reproduce the binding set used

- **Priority:** Must
- **Actors:** Consumer Module, Internal Auditor
- **Statement:** The module shall record the binding set, profile version, layout version, pack
  version, conformance run, and resolution evidence used by every regulatory result, and shall
  reproduce the result from that evidence on demand.
- **Preconditions:** A regulatory result exists.
- **Trigger:** Calculation, filing, audit, or dispute.
- **Outcome:** An immutable evidence record and a reproducible result.
- **Rules:** RIN-BR-024, RIN-BR-029
- **Acceptance criteria:**
  1. Given a payroll result, when the evidence is requested, then the binding set, pack version, and
     conformance run are returned.
  2. Given a later pack upgrade, when the original result is reproduced, then the original evidence
     is used and the reproduction matches.
  3. Given an evidence record with a broken hash, when verified, then the module reports RIN-E-033 and
     blocks reliance on the record.


---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| RIN-BR-001 | A jurisdiction-specific behavior is either bound through a variation point or explicitly classified universal; no core branch names a country. | Variation model | Design review and conformance | RIN-E-002 |
| RIN-BR-002 | A variation point has one semantic meaning across jurisdictions; a semantic difference requires a new point. | Variation model | Binding approval | RIN-E-001 |
| RIN-BR-003 | A mandatory rule never falls back silently; an unbound mandatory rule blocks the dependent calculation. | Precedence | Resolution and activation | RIN-E-006 |
| RIN-BR-004 | The most specific applicable binding wins; equal specificity and precedence is ambiguous and blocks. | Precedence | Resolution | RIN-E-008 |
| RIN-BR-005 | Effective windows are closed-open and non-overlapping per scope; an activated binding is never edited in place. | Effective dating | Save and activation | RIN-E-004, RIN-E-010 |
| RIN-BR-006 | A retroactive change requires an approved restatement plan that preserves the original results. | Effective dating | Activation | RIN-E-011 |
| RIN-BR-007 | A tenant exception requires a justification, approval, and an end date within the configured maximum; a legally grounded exception also requires a legal opinion. | Exceptions | Approval | RIN-E-012, RIN-E-013 |
| RIN-BR-008 | Exactly one localization profile is active per tenant and jurisdiction on any date. | Localization profile | Save and activation | RIN-E-014 |
| RIN-BR-009 | Dual-language output is required where the profile says so; both languages use approved layout versions. | Localization profile | Output validation | RIN-E-015 |
| RIN-BR-010 | Stored dates are Gregorian; Hijri is a presentation calendar; the conversion basis is recorded. | Localization profile | Output validation | RIN-E-016 |
| RIN-BR-011 | Statutory identifiers are validated before use, masked on display, and never invented. | Localization profile | Save and output | RIN-E-017 |
| RIN-BR-012 | An activated statutory layout is immutable; a change creates a new version. | Statutory layout | Activation | RIN-E-019 |
| RIN-BR-013 | A layout cannot activate without an active mandatory field set covering its effective window. | Statutory layout | Activation | RIN-E-018 |
| RIN-BR-014 | An authority profile with a periodic cadence has a filing calendar; evidence requirements are non-empty when an acknowledgement is required. | Authority profile | Activation | RIN-E-020 |
| RIN-BR-015 | A local extension never shadows a canonical field and is scoped to a jurisdiction or tenant. | Local extension | Definition and query | RIN-E-021 |
| RIN-BR-016 | Local extension values are effective-dated and prior values are retained. | Local extension | Save | RIN-E-022 |
| RIN-BR-017 | A pack manifest content hash matches its contents; any change creates a new manifest version. | Pack manifest | Validation | RIN-E-023 |
| RIN-BR-018 | Pack compatibility is evaluated against exact module version ranges and dependencies before staging. | Pack manifest | Staging | RIN-E-024, RIN-E-025 |
| RIN-BR-019 | An uncertified pack cannot be activated; certification requires a passed or conditional run and a recorded legal review. | Conformance | Activation | RIN-E-026 |
| RIN-BR-020 | A conformance run is bound to the exact module and pack versions tested; a later version requires a new run. | Conformance | Run and certification | RIN-E-028 |
| RIN-BR-021 | A regulatory change is assessed before authoring; the impact record names affected variation points and packs. | Change impact | Process gate | RIN-E-029 |
| RIN-BR-022 | Retirement requires no active dependency and a successor or approved exception path. | Evolution | Retirement | RIN-E-030 |
| RIN-BR-023 | A cross-border transaction resolves each side independently; conflicting mandatory rules are escalated. | Multi-jurisdiction | Resolution | RIN-E-031 |
| RIN-BR-024 | Evidence is immutable, hash-protected, and retained for the configured period; legal hold overrides deletion. | Evidence | Every state change | RIN-E-033 |
| RIN-BR-025 | Every tenant-scoped operation enforces tenant scope; a missing scope is rejected. | Tenancy | Every query and command | RIN-E-032 |
| RIN-BR-026 | A variation point code is unique within its module and never reused after retirement. | Variation model | Save | RIN-E-001 |
| RIN-BR-027 | A pack installation is scoped to a tenant and target; a tenant cannot activate a pack globally. | Pack installation | Activation | RIN-E-034 |
| RIN-BR-028 | An emergency change follows the same evidence and certification gates, with a post-implementation review. | Change impact | Emergency process | RIN-E-026 |
| RIN-BR-029 | Historical reconstruction never uses a later pack or binding; missing evidence is reported, not substituted. | Evidence | Reconstruction | RIN-E-033 |
| RIN-BR-030 | A profile or layout change is prospective unless a retroactive change is approved; presentation-only changes never alter stored business values. | Effective dating | Activation | RIN-E-011 |

### 4.2 Calculation Rules

#### RIN-CALC-001 — Specificity score

**Purpose:** Rank a jurisdiction or scope candidate so the most specific applicable binding wins.

**Formula:**

```text
specificity = level_weight + depth
level_weight: GLOBAL=0, REGIONAL_BLOC=10, COUNTRY=20, SUBDIVISION=30,
              MUNICIPALITY=40, FREE_ZONE=50, CUSTOM_LOCAL=60, TENANT=70
depth = number of parent links from GLOBAL to the node
```

`TENANT` applies to a tenant-scoped binding with depth 0. A tenant exception is applied after the
jurisdiction binding and is recorded separately; it does not create a jurisdiction node.

**Rounding:** Integer; no decimal places.

**Example:** `AE-AJ-FZ-AFZ` has level `FREE_ZONE` (50) and depth 4 from `GLOBAL`, so specificity =
54. A country binding for `AE` has 20 + 2 = 22. The free-zone binding wins.

**Edge cases:** Two different paths can produce the same score; the module must then use the
explicit jurisdiction path order and, if still tied, record RIN-E-008 rather than choose silently.
A tenant-scoped exception is not a jurisdiction node; it is applied after the jurisdiction binding
and is recorded separately.

#### RIN-CALC-002 — Precedence rank

**Purpose:** Order bindings at the same specificity.

**Formula:**

```text
rank = precedence_number
selected = candidate with the lowest rank
tie = two or more candidates share the lowest rank
```

**Rounding:** Integer; precedence numbers are assigned by the platform owner and are unique within a
variation point and scope.

**Example:** Two `COUNTRY` bindings for `AE` have precedence 10 and 20; precedence 10 wins. If both
have precedence 10, the result is ambiguous and RIN-E-008 is raised.

**Edge cases:** A lower precedence number never beats a more specific jurisdiction; specificity is
applied before precedence.

#### RIN-CALC-003 — Effective-window overlap

**Purpose:** Detect whether two effective windows overlap.

**Formula:**

```text
overlap_days = max(0, min(end_a, end_b) - max(start_a, start_b) + 1)
where an open end is treated as the maximum supported date
windows overlap when overlap_days > 0
```

**Rounding:** Integer days.

**Example:** Binding A is 2026-01-01 to 2026-12-31; binding B is 2027-01-01 to open. Overlap = 0,
so both may be active in sequence. Binding C is 2026-06-01 to 2027-05-31; it overlaps A by 214 days
and B by 151 days, so activation is rejected with RIN-E-004.

**Edge cases:** A closed-open interpretation is used for activation; the display may show inclusive
dates, but the overlap test uses the half-open interval to avoid a one-day gap or double count.

#### RIN-CALC-004 — Pack compatibility score

**Purpose:** Summarise compatibility findings for a pack and module version.

**Formula:**

```text
blocking = number of blocking findings
advisory = number of advisory findings
score = max(0, 100 - (25 * blocking) - (5 * advisory))
result = Incompatible if blocking > 0
         CompatibleWithWarnings if blocking = 0 and advisory > 0
         Compatible if blocking = 0 and advisory = 0
```

**Rounding:** Integer percentage.

**Example:** One missing dependency (blocking) and two optional warnings give score 65 and result
`Incompatible`; the pack cannot stage.

**Edge cases:** A conditional certification is advisory, not blocking, but the condition expiry is
checked separately before activation.

#### RIN-CALC-005 — Localization coverage percentage

**Purpose:** Measure how much of the required country/domain/module matrix is certified.

**Formula:**

```text
required_cells = count of country x domain x module cells in the coverage target
covered_cells = count of cells with an ACTIVE certified pack and a passed conformance run
coverage_percentage = (covered_cells / required_cells) * 100, rounded to 1 decimal
```

**Rounding:** Half-up to one decimal place.

**Example:** 6 countries x 5 domains x 10 modules = 300 cells; 180 covered = 60.0%.

**Edge cases:** A cell with a conditional certification counts as covered only while the condition is
unexpired; an expired condition removes the cell from the numerator.

#### RIN-CALC-006 — Change impact score

**Purpose:** Prioritise a regulatory change for the localization queue.

**Formula:**

```text
impact = 3 * mandatory_affected
       + 2 * retroactive
       + 1 * module_count
       + 1 * tenant_count_band
       + 1 * data_migration_required
tenant_count_band: 0 for none, 1 for 1-10, 2 for 11-100, 3 for more than 100
severity: LOW 0-3, MEDIUM 4-7, HIGH 8-11, CRITICAL 12 or more
```

**Rounding:** Integer.

**Example:** A mandatory, retroactive change affecting 2 modules and 40 tenants with no data
migration scores 3 + 2 + 2 + 2 + 0 = 9, so `HIGH`.

**Edge cases:** A change with an unknown tenant count is treated as band 3 until assessed; the
impact record is marked provisional.

### 4.3 Validation Rules

| ID | Validation | Applies to | Failure |
|---|---|---|---|
| RIN-VR-001 | Variation code matches `^[A-Z][A-Z0-9_]{2,59}$` and is unique within the module. | Variation point | RIN-E-001 |
| RIN-VR-002 | Effective end is empty or later than the effective start. | Binding, profile, layout, manifest | RIN-E-004 |
| RIN-VR-003 | Binding value type matches the variation point's value type. | Binding | RIN-E-002 |
| RIN-VR-004 | Jurisdiction code exists and is active on the effective date. | Binding, profile, layout | RIN-E-002 |
| RIN-VR-005 | A non-global scope supplies a scope reference. | Binding, exception, installation | RIN-E-032 |
| RIN-VR-006 | Content hash is 64 hexadecimal characters. | Binding, layout, manifest, evidence | RIN-E-023 |
| RIN-VR-007 | Language is a configured ISO 639-1 code. | Profile, layout | RIN-E-015 |
| RIN-VR-008 | Currency is an ISO 4217 code and minor units are between 0 and 3. | Profile | RIN-E-017 |
| RIN-VR-009 | Identifier pattern is a valid expression and the checksum rule is syntactically valid. | Identifier type | RIN-E-017 |
| RIN-VR-010 | Field codes are unique within a mandatory field set. | Field set | RIN-E-018 |
| RIN-VR-011 | Pack version uses semantic versioning and the module range is not empty. | Manifest | RIN-E-024 |
| RIN-VR-012 | Test case codes are unique within a conformance profile. | Conformance profile | RIN-E-028 |

### 4.4 Error Catalog

| ID | Meaning | Trigger | Recovery |
|---|---|---|---|
| RIN-E-001 | Duplicate or invalid variation code. | Save of a variation point with a code already used in the module or a malformed code. | Choose a unique code that matches the pattern; never reuse a retired code. |
| RIN-E-002 | Invalid variation class, scope, or binding type. | A binding or classification contradicts the variation point contract. | Correct the class, scope, or binding type; re-submit for review. |
| RIN-E-003 | Mandatory rule allows fallback. | A mandatory point is saved with `fallback_allowed = true`. | Set fallback to false or change the point to non-mandatory with legal approval. |
| RIN-E-004 | Overlapping effective windows. | Two bindings, profiles, layouts, or installations overlap for the same scope. | End the prior window the day before the new one starts. |
| RIN-E-005 | Binding outside the pack window. | A binding starts or ends outside the cited pack's effective window. | Align the binding window to the pack or cite the correct pack version. |
| RIN-E-006 | Mandatory variation unbound. | A mandatory point has no effective binding at the required specificity. | Bind the point, or record an approved legal exception; the dependent calculation remains blocked. |
| RIN-E-007 | No applicable binding. | A non-mandatory point has no binding and no configured default. | Add a binding or configure a default with platform approval. |
| RIN-E-008 | Ambiguous precedence. | Two candidates share the highest specificity and the lowest precedence. | Assign distinct precedence numbers or correct the jurisdiction path. |
| RIN-E-009 | Conflicting binding values. | Two effective bindings at the same precedence carry different values. | Resolve the conflict at the source; do not choose by insertion order. |
| RIN-E-010 | Activated binding edited in place. | An edit is attempted on an `ACTIVE` binding. | Create a successor version with its own effective window. |
| RIN-E-011 | Retroactive change without restatement plan. | A retroactive binding or profile is activated without an approved plan. | Obtain the plan, identify affected transactions, and preserve original results. |
| RIN-E-012 | Exception exceeds maximum duration. | An exception end date exceeds the configured maximum. | Shorten the exception or obtain a platform-approved extension. |
| RIN-E-013 | Exception overrides a mandatory rule. | A tenant exception targets a mandatory variation point. | Withdraw the exception; escalate the legal issue to the country pack owner. |
| RIN-E-014 | Duplicate active localization profile. | A second active profile exists for the same tenant, jurisdiction, and date. | Supersede the prior profile with an end date. |
| RIN-E-015 | Unsupported or insufficient language configuration. | A required language or dual-language layout is missing. | Add the language and an approved layout version. |
| RIN-E-016 | Calendar conversion failure. | A Hijri or dual-calendar conversion cannot be resolved for the configured variant. | Correct the date or configure the variant; record the conversion basis. |
| RIN-E-017 | Invalid statutory identifier. | Format, checksum, or scope validation fails. | Correct the identifier or the identifier type; never bypass validation for output. |
| RIN-E-018 | Layout or field set invalid. | Missing field set, duplicate field code, or overlapping layout windows. | Fix the field set or create a new layout version. |
| RIN-E-019 | Activated layout edited. | An edit is attempted on an `ACTIVE` layout. | Create a new layout version. |
| RIN-E-020 | Authority profile incomplete. | A periodic profile has no calendar or an acknowledgement profile has no evidence requirement. | Add the calendar or evidence requirement. |
| RIN-E-021 | Local extension shadows a canonical field or is out of scope. | The field code duplicates a canonical name or the scope is invalid. | Rename the extension or correct the scope. |
| RIN-E-022 | Local extension value invalid. | Required value missing, type mismatch, or pattern failure. | Correct the value; retain the prior effective value. |
| RIN-E-023 | Content hash mismatch. | A binding, layout, manifest, or evidence hash does not match its content. | Recompute from the source and re-release; do not activate a mismatched artifact. |
| RIN-E-024 | Incompatible module version or empty range. | The pack's module range excludes the installed version. | Upgrade or downgrade the module, or use a compatible pack. |
| RIN-E-025 | Missing, cyclic, or conflicting pack dependency. | A dependency is absent, cyclic, or version-conflicting. | Install the required version or correct the manifest. |
| RIN-E-026 | Uncertified pack activation. | Activation is attempted without a passed or conditional run and legal review. | Complete certification; the prior pack remains active. |
| RIN-E-027 | Conformance failed. | A required test case fails. | Fix the pack or module; re-run the suite. |
| RIN-E-028 | Conformance profile mismatch. | The profile does not list all active variation points or lacks a test suite. | Update the profile and re-run. |
| RIN-E-029 | Change impact missing. | Authoring starts without an assessed impact record. | Register and assess the change before authoring. |
| RIN-E-030 | Active dependency prevents retirement. | A pack, point, or jurisdiction is still in use. | Install a successor or record an approved exception path. |
| RIN-E-031 | Cross-border mandatory conflict. | Two sides resolve to contradictory mandatory rules. | Escalate to legal counsel; do not apply one side's rule to both. |
| RIN-E-032 | Tenant or scope violation. | A request omits or crosses the required tenant/scope boundary. | Supply the correct scope; the request is rejected and logged. |
| RIN-E-033 | Historical evidence unavailable or corrupt. | Reconstruction cannot find or verify the original evidence. | Report the gap; do not substitute a later pack or binding. |
| RIN-E-034 | Pack installation conflict. | An active installation already covers the same tenant, scope, and pack. | End or roll back the existing installation first. |
| RIN-E-035 | Unauthorized activation. | The actor lacks the required approval role. | Route to the authorized approver; the activation remains pending. |


---

## 5. Algorithms

### 5.1 RIN-ALG-001 — Resolve a binding set

**Purpose:** Produce the complete, effective, most-specific binding set for one legal entity,
domain, and as-of date.

**Inputs:** `tenant_id`, `legal_entity_id`, `domain_code`, `as_of_date`, `population_ref` (optional).

**Outputs:** Binding set, selected binding per variation point, candidates, exceptions, warnings,
evidence hash.

**Preconditions:** The legal entity exists and has a jurisdiction path; the domain is active.

**Postconditions:** Every mandatory variation point in the domain has a selected binding or the
result is `Incomplete`; no later-dated binding is used.

```text
STEPS:
  1. LET entity := FIND LegalEntity WHERE legal_entity_id = input.legal_entity_id
       AND tenant_id = input.tenant_id
     IF entity = null THEN RAISE RIN-E-032
  2. LET path := jurisdiction_path(entity.jurisdiction_code, input.as_of_date)
     IF path = null THEN RAISE RIN-E-031
  3. LET points := FIND RegulatoryVariationPoint
       WHERE module_code IN domain_modules(input.domain_code)
       AND status IN (ACTIVE, DEPRECATED)
  4. LET selected := empty map
  5. FOR EACH point IN points:
       LET candidates := FIND VariationBinding
         WHERE variation_point_id = point.variation_point_id
         AND tenant_id = input.tenant_id
         AND status = ACTIVE
         AND effective_from <= input.as_of_date
         AND (effective_to = null OR effective_to >= input.as_of_date)
         AND jurisdiction_code IN path
         AND scope_matches(entity, point, input.population_ref)
       IF candidates is empty THEN
         IF point.mandatory THEN
           ADD gap(point) TO gaps
           CONTINUE
         ELSE IF default_exists(point) THEN
           ADD default(point) TO selected WITH warning RIN-E-007
           CONTINUE
         ELSE
           CONTINUE
       LET ranked := SORT candidates BY
         specificity(entity, candidate) DESC,
         candidate.precedence ASC
       IF COUNT(ranked) > 1
          AND ranked[0].specificity = ranked[1].specificity
          AND ranked[0].precedence = ranked[1].precedence THEN
         RAISE RIN-E-008
       LET winner := ranked[0]
       IF point.binding_type = SCRIPT THEN
         LET script := script_version(winner.binding_value)
         IF script = null OR script.status <> ACTIVE THEN RAISE RIN-E-009
       ADD winner TO selected
  6. LET exceptions := FIND LocalizationException
       WHERE tenant_id = input.tenant_id
       AND jurisdiction_code IN path
       AND status = ACTIVE
       AND effective_from <= input.as_of_date
       AND (effective_to = null OR effective_to >= input.as_of_date)
       AND scope_matches(entity, exception, input.population_ref)
  7. FOR EACH exception IN exceptions:
       IF exception targets a mandatory point THEN RAISE RIN-E-013
       REPLACE selected[exception.variation_point_id]
         WITH {binding_type: EXCEPTION, exception_id: exception.exception_id,
               binding_value: exception.binding_value, value_type: exception.value_type,
               specificity: 70, precedence: 0}
  8. LET evidence := canonical_json(selected, candidates, path, exceptions, as_of_date)
  9. LET status := INCOMPLETE IF gaps is not empty ELSE RESOLVED
 10. RETURN {status, selected, candidates, exceptions, gaps, evidence_hash(evidence)}
```

**Errors:** RIN-E-006, RIN-E-007, RIN-E-008, RIN-E-009, RIN-E-013, RIN-E-031, RIN-E-032.

**Example:** Legal entity `LE-100` is in `AE-AJ-FZ-AFZ`, domain `PAYROLL`, as-of 2026-12-01. The
path is `[GLOBAL, GCC, AE, AE-AJ, AE-AJ-FZ-AFZ]`. The free-zone WPS binding has specificity 54 and
wins over the `AE` country binding at 22. A mandatory point with no binding is reported as a gap and
the result is `Incomplete`.

### 5.2 RIN-ALG-002 — Reconstruct a historical binding set

**Purpose:** Rebuild the binding set used on a past date from retained evidence, without using later
content.

**Inputs:** `tenant_id`, `legal_entity_id`, `domain_code`, `as_of_date`, `expected_evidence_hash`
(optional).

**Outputs:** Historical binding set, pack versions, conformance run, verification result.

**Preconditions:** Evidence retention has not expired; legal hold does not block access.

**Postconditions:** The reconstruction either matches the recorded hash or reports a gap.

```text
STEPS:
  1. LET records := FIND VariationBinding
       WHERE tenant_id = input.tenant_id
       AND status IN (ACTIVE, SUPERSEDED)
       AND effective_from <= input.as_of_date
       AND (effective_to = null OR effective_to >= input.as_of_date)
       AND jurisdiction_code IN path(entity, input.as_of_date)
  2. LET packs := FIND PackInstallation
       WHERE tenant_id = input.tenant_id
       AND status IN (ACTIVE, SUSPENDED, ROLLED_BACK)
       AND activated_at <= end_of_day(input.as_of_date)
       AND (ended_at = null OR ended_at >= start_of_day(input.as_of_date))
  3. LET runs := FIND ConformanceRun
       WHERE tenant_id = input.tenant_id
       AND started_at <= end_of_day(input.as_of_date)
       AND (completed_at = null OR completed_at >= start_of_day(input.as_of_date))
  4. LET rebuilt := canonical_json(records, packs, runs, input.as_of_date)
  5. LET actual_hash := evidence_hash(rebuilt)
  6. IF input.expected_evidence_hash is not null
        AND actual_hash <> input.expected_evidence_hash THEN
       RAISE RIN-E-033
  7. RETURN {records, packs, runs, actual_hash, verified: true}
```

**Errors:** RIN-E-032, RIN-E-033.

**Example:** A transaction dated 2026-03-31 is reconstructed after the 2026-10-01 pack. The algorithm
selects the 2026-03-31 installation and run, not the current one, and the hash matches the original
evidence.

### 5.3 RIN-ALG-003 — Detect binding conflicts

**Purpose:** Find overlapping, contradictory, or ambiguous bindings before activation.

**Inputs:** Candidate binding or pack, jurisdiction path, effective window.

**Outputs:** Conflict list with type, candidates, and recommended resolution.

**Preconditions:** The candidate's variation point and scope are known.

**Postconditions:** A blocking conflict prevents activation; an advisory conflict is recorded.

```text
STEPS:
  1. LET existing := FIND VariationBinding
       WHERE variation_point_id = candidate.variation_point_id
       AND tenant_id = candidate.tenant_id
       AND status = ACTIVE
       AND scope_type = candidate.scope_type
       AND scope_ref = candidate.scope_ref
  2. LET conflicts := empty list
  3. FOR EACH current IN existing:
       LET overlap := RIN-CALC-003(current.effective_from, current.effective_to,
                                  candidate.effective_from, candidate.effective_to)
       IF overlap > 0 THEN
         ADD {type: WINDOW_OVERLAP, current, candidate, days: overlap} TO conflicts
       ELSE IF current.precedence = candidate.precedence
               AND current.binding_value <> candidate.binding_value
               AND current.effective_from = candidate.effective_from THEN
         ADD {type: VALUE_CONFLICT, current, candidate} TO conflicts
  4. IF conflicts contains WINDOW_OVERLAP or VALUE_CONFLICT THEN
       RAISE RIN-E-004 OR RIN-E-009
  5. RETURN conflicts
```

**Errors:** RIN-E-004, RIN-E-009.

**Example:** A new `AE` WPS binding starts 2027-01-01; the current binding ends 2027-06-30. Overlap
is 181 days, so activation is blocked until the current binding's end date is corrected.

### 5.4 RIN-ALG-004 — Evaluate pack compatibility

**Purpose:** Decide whether a pack can be staged for a module version.

**Inputs:** Manifest, installed module versions, installed dependencies, module declaration.

**Outputs:** Compatibility result, blocking findings, advisory findings, score.

**Preconditions:** The manifest is `RELEASED`.

**Postconditions:** `Incompatible` blocks staging; warnings are retained.

```text
STEPS:
  1. LET blocking := empty list; LET advisory := empty list
  2. FOR EACH range IN manifest.module_versions:
       LET installed := installed_version(range.module_code)
       IF installed = null OR installed < range.minimum_version
          OR installed > range.maximum_version THEN
         ADD {code: MODULE_VERSION, module: range.module_code, installed} TO blocking
  3. FOR EACH dependency IN manifest.dependencies:
       LET dep := installed_pack(dependency.pack_code)
       IF dep = null THEN ADD {code: MISSING_DEPENDENCY, dependency} TO blocking
       ELSE IF dep.version <> dependency.version THEN
         ADD {code: DEPENDENCY_VERSION, dependency, installed: dep.version} TO blocking
  4. FOR EACH point IN mandatory_points(manifest.domain_codes):
       IF NOT manifest.binds(point) THEN
         ADD {code: UNBOUND_MANDATORY, point} TO blocking
  5. FOR EACH profile IN manifest.profiles:
       IF NOT profile_available(profile) THEN
         ADD {code: PROFILE_MISSING, profile} TO advisory
  6. LET score := RIN-CALC-004(COUNT(blocking), COUNT(advisory))
  7. RETURN {result: result_from(score, blocking), blocking, advisory, score}
```

**Errors:** RIN-E-006, RIN-E-024, RIN-E-025.

**Example:** Installed `PYR` 3.2.0, manifest range `3.0.0`–`3.1.9`: blocking MODULE_VERSION, score 75,
result `Incompatible`.

### 5.5 RIN-ALG-005 — Assess change impact

**Purpose:** Map a regulatory change to affected variation points, packs, modules, and tenants.

**Inputs:** Change record, jurisdiction codes, domain codes, effective date, retroactive flag.

**Outputs:** Impact record with severity and affected objects.

**Preconditions:** The change is registered.

**Postconditions:** The impact is `ASSESSED` and can authorize authoring.

```text
STEPS:
  1. LET points := FIND RegulatoryVariationPoint
       WHERE module_code IN modules_for(change.domain_codes)
       AND (change.keywords INTERSECT point.tags)
  2. LET packs := FIND JurisdictionPackManifest
       WHERE jurisdiction_codes INTERSECT change.jurisdiction_codes
       AND domain_codes INTERSECT change.domain_codes
       AND status IN (ACTIVE, RELEASED)
  3. LET tenants := FIND PackInstallation
       WHERE manifest_id IN packs AND status = ACTIVE
  4. LET mandatory_count := COUNT(point IN points WHERE point.mandatory)
  5. LET score := RIN-CALC-006(mandatory_count, change.retroactive,
                              COUNT(DISTINCT points.module_code),
                              COUNT(tenants), change.data_migration_required)
  6. RETURN {points, packs, tenants, severity: severity_from(score), score}
```

**Errors:** RIN-E-029.

**Example:** A mandatory Saudi GOSI rate change affecting `PYR` and 40 tenants scores 3 + 0 + 1 + 2 +
0 = 6, so `MEDIUM`; a retroactive version adds 2, so `HIGH`.

### 5.6 RIN-ALG-006 — Run localization conformance

**Purpose:** Execute the test suite and produce a version-bound result.

**Inputs:** Conformance profile, module version, manifest, test data.

**Outputs:** Conformance run with per-case results and evidence hash.

**Preconditions:** Profile ACTIVE; manifest RELEASED; test environment pinned.

**Postconditions:** `PASSED`, `FAILED`, or `CONDITIONAL` with evidence.

```text
STEPS:
  1. LET profile := FIND ConformanceProfile WHERE conformance_profile_id = input.profile_id
     IF profile = null OR profile.status <> ACTIVE THEN RAISE RIN-E-028
  2. LET expected := profile.variation_point_count
  3. LET actual := COUNT(ACTIVE points FOR profile.module_code AND profile.module_version)
  4. IF expected <> actual THEN RAISE RIN-E-028
  5. LET results := empty list
  6. FOR EACH test IN profile.test_suite.cases:
       LET result := execute(test, input.manifest, input.module_version)
       ADD {test_code: test.code, result: result.status, evidence_ref: result.evidence} TO results
  7. LET failed := COUNT(results WHERE result = FAILED)
  8. LET conditional := COUNT(results WHERE result = CONDITIONAL)
  9. LET status := FAILED IF failed > 0
                   ELSE CONDITIONAL IF conditional > 0
                   ELSE PASSED
 10. RETURN {status, results, evidence_hash(results, input.manifest.version,
                                            input.module_version)}
```

**Errors:** RIN-E-027, RIN-E-028.

**Example:** 24 required cases, 23 pass and 1 is conditional on an approved data-mapping exception:
status `CONDITIONAL`; the installation may activate while the condition is unexpired.

### 5.7 RIN-ALG-007 — Activate or roll back a pack

**Purpose:** Apply the installation state machine with the conformance and certification gates.

**Inputs:** Installation, target action (`ACTIVATE`, `SUSPEND`, `ROLLBACK`), actor, reason.

**Outputs:** New installation state and evidence.

**Preconditions:** The requested transition is permitted by §2.4.3.

**Postconditions:** Exactly one active installation for the scope; prior evidence retained.

```text
STEPS:
  1. LET installation := FIND PackInstallation WHERE installation_id = input.installation_id
  2. IF input.action = ACTIVATE THEN
       IF installation.status <> STAGED THEN RAISE RIN-E-034
       IF NOT certified(installation.manifest_id) THEN RAISE RIN-E-026
       IF conformance(installation.conformance_run_id).status = FAILED THEN RAISE RIN-E-027
       SET installation.status := ACTIVE
       SET installation.activated_at := now()
  3. ELSE IF input.action = SUSPEND THEN
       IF installation.status <> ACTIVE THEN RAISE RIN-E-034
       SET installation.status := SUSPENDED
       RECORD suspension(actor, reason)
  4. ELSE IF input.action = ROLLBACK THEN
       IF installation.status NOT IN (ACTIVE, SUSPENDED) THEN RAISE RIN-E-034
       LET prior := installation.rollback_manifest_id
       IF prior = null THEN RAISE RIN-E-030
       SET installation.status := ROLLED_BACK
       CREATE replacement installation FOR prior WITH status = ACTIVE
  5. RECORD evidence(installation, input.action, actor, reason, now())
  6. RETURN installation
```

**Errors:** RIN-E-026, RIN-E-027, RIN-E-030, RIN-E-034, RIN-E-035.

**Example:** A staged pack with a passed run and legal review is activated; a later defect triggers
a rollback to the prior manifest, which becomes active for the same scope.

### 5.8 RIN-ALG-008 — Compute localization coverage

**Purpose:** Produce the coverage percentage and gap list for the regulatory roadmap.

**Inputs:** Country set, domain set, module set, certification records.

**Outputs:** Coverage percentage, covered cells, gap cells.

**Preconditions:** The coverage target is configured.

**Postconditions:** The report is reproducible from the same as-of date.

```text
STEPS:
  1. LET cells := CROSS_PRODUCT(input.countries, input.domains, input.modules)
  2. LET covered := empty set; LET gaps := empty list
  3. FOR EACH cell IN cells:
       LET pack := FIND certified_pack(cell.country, cell.domain, cell.module)
       IF pack EXISTS AND pack.certification_status IN (CERTIFIED, CONDITIONAL)
          AND NOT condition_expired(pack) THEN
         ADD cell TO covered
       ELSE
         ADD cell TO gaps
  4. LET percentage := RIN-CALC-005(COUNT(covered), COUNT(cells))
  5. RETURN {percentage, covered, gaps}
```

**Errors:** None; an empty target returns 0.0% and a configuration warning.

**Example:** 6 countries x 5 domains x 10 modules = 300 cells; 180 covered = 60.0%; the report lists
the 120 gaps by country and domain.

---

## 6. End-to-End Processes

### 6.1 RIN-PROC-001 — Add a new jurisdiction

**Purpose:** Make a new country, subdivision, or free zone operable without changing core module
logic.

**Actors:** Chief Regulatory Architect, Regulatory Platform Owner, Country Pack Owner, Module Owners,
Legal Counsel, Tenant Administrator.

**Trigger:** A market entry, a new free zone, or a new regulatory regime.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Chief Regulatory Architect | Confirm the jurisdiction path and the variation classes that apply. | RIN-FR-001, RIN-FR-002 | Jurisdiction scope |
| 2 | Module Owners | Declare the module variations that the jurisdiction will use. | RIN-FR-003 | Localization declarations |
| 3 | Regulatory Platform Owner | Create the localization profile and identifier types. | RIN-FR-014, RIN-FR-018 | Profile and identifier types |
| 4 | Country Pack Owner | Author or obtain the pack manifest and content. | RIN-FR-028 | Draft manifest |
| 5 | Legal Counsel | Review the legal basis and mandatory rules. | RIN-BR-019 | Legal review |
| 6 | Regulatory Platform Owner | Run conformance and certify the pack. | RIN-FR-033, RIN-FR-034 | Conformance run and certification |
| 7 | Tenant Administrator | Stage and activate the pack for the target entities. | RIN-FR-030 | Active installation |
| 8 | Internal Auditor | Sample the first period and verify evidence. | RIN-BR-024 | Audit evidence |

**Outputs:** Jurisdiction profile, pack manifest, certification, active installation, audit evidence.

**Exceptions:** If a mandatory rule is not yet legislated, the pack is released with a conditional
certification and an explicit activation gate; the entity is blocked from filing until the condition
is resolved.

### 6.2 RIN-PROC-002 — Introduce a variation point in a module

**Purpose:** Move a newly discovered jurisdiction-specific behavior out of the core and into the
variation model.

**Actors:** Module Owner, Chief Regulatory Architect, Regulatory Platform Owner, Legal Counsel.

**Trigger:** A module finds a country-specific branch, field, or rule that is not yet declared.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Module Owner | Describe the behavior, its jurisdictions, and its legal basis. | RIN-BR-001, RIN-BR-002 | Variation proposal |
| 2 | Chief Regulatory Architect | Classify the variation and approve the semantic boundary. | RIN-FR-002 | Approved classification |
| 3 | Module Owner | Define the variation point and its binding type. | RIN-FR-001 | Active variation point |
| 4 | Module Owner | Remove the core branch and bind the default or country values. | RIN-BR-001 | Refactored module |
| 5 | Regulatory Platform Owner | Update the conformance profile and run the suite. | RIN-FR-032, RIN-FR-033 | Passed run |
| 6 | Module Owner | Release the module version and publish the declaration. | RIN-FR-003 | Released module |

**Outputs:** Active variation point, refactored module, conformance evidence.

**Exceptions:** A behavior that cannot be expressed by any binding type is escalated to the platform
owner; it may require a new binding type, which is a framework change and a new RI18n version.

### 6.3 RIN-PROC-003 — Apply a future-dated change

**Purpose:** Schedule a known change and activate it on its effective date without manual work.

**Actors:** Country Pack Owner, Regulatory Platform Owner, Legal Counsel, Internal Auditor.

**Trigger:** A published law with a future effective date.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Country Pack Owner | Register the change and its source. | RIN-FR-035 | Registered change |
| 2 | Regulatory Platform Owner | Assess the affected variation points and packs. | RIN-FR-036 | Impact record |
| 3 | Legal Counsel | Review the interpretation and mandatory treatment. | RIN-BR-006 | Legal review |
| 4 | Country Pack Owner | Create the successor binding with the future window. | RIN-FR-008 | Scheduled binding |
| 5 | Regulatory Platform Owner | Simulate and certify the pack. | RIN-FR-037, RIN-FR-034 | Simulation and certification |
| 6 | System | Activate on the effective date after the gate passes. | RIN-ALG-007 | Active binding |
| 7 | Internal Auditor | Verify the first post-change result. | RIN-BR-024 | Audit evidence |

**Outputs:** Scheduled change, certification, active binding, post-change evidence.

**Exceptions:** If the effective date arrives before certification, the prior binding remains active
and the activation is blocked with RIN-E-027; the gap is reported to the platform owner.

### 6.4 RIN-PROC-004 — Apply a retroactive change

**Purpose:** Correct prior results when a law or ruling applies from a past date, without destroying
the original evidence.

**Actors:** Legal Counsel, Regulatory Platform Owner, Country Pack Owner, Internal Auditor, Ledger
Owner.

**Trigger:** A court decision, an amended law, or an authority ruling with a past effective date.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Country Pack Owner | Register the change as retroactive. | RIN-FR-035 | Registered change |
| 2 | Regulatory Platform Owner | Assess affected variation points, packs, and transactions. | RIN-FR-036 | Impact record |
| 3 | Legal Counsel | Approve the restatement basis and period treatment. | RIN-BR-006 | Legal approval |
| 4 | Country Pack Owner | Create the retroactive binding and restatement plan. | RIN-FR-009 | Approved plan |
| 5 | Regulatory Platform Owner | Simulate the restatement and reconcile the difference. | RIN-FR-037 | Simulation result |
| 6 | Ledger Owner | Post the correction through the ledger's correction path. | RIN-BR-006 | Correction journal |
| 7 | Internal Auditor | Verify original and restated evidence. | RIN-BR-024, RIN-BR-029 | Audit evidence |

**Outputs:** Retroactive binding, restatement plan, restated results, preserved original evidence,
accounting correction.

**Exceptions:** A change that crosses a closed period is routed through the ledger owner's period-
control process; RI18n records the exception and does not post the correction itself.

### 6.5 RIN-PROC-005 — Certify and activate a pack

**Purpose:** Prove a pack fits the target module versions and activate it for a tenant scope.

**Actors:** Regulatory Platform Owner, Module Owner, Legal Counsel, Tenant Administrator.

**Trigger:** A pack release or a module upgrade.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Country Pack Owner | Release the manifest with content hashes. | RIN-FR-028 | Released manifest |
| 2 | Regulatory Platform Owner | Evaluate compatibility against installed versions. | RIN-FR-029 | Compatibility result |
| 3 | Module Owner | Confirm the variation points and local extensions. | RIN-FR-003 | Module declaration |
| 4 | Regulatory Platform Owner | Run the conformance suite. | RIN-FR-033 | Conformance run |
| 5 | Legal Counsel | Record the legal review. | RIN-BR-019 | Legal evidence |
| 6 | Regulatory Platform Owner | Certify the pack. | RIN-FR-034 | Certification |
| 7 | Tenant Administrator | Stage and activate for the target scope. | RIN-FR-030 | Active installation |
| 8 | Internal Auditor | Inspect the evidence package. | RIN-BR-024 | Audit record |

**Outputs:** Certification, active installation, evidence package.

**Exceptions:** A conditional certification names the condition, owner, and expiry; activation is
allowed but the condition is visible on every affected result until closed.

### 6.6 RIN-PROC-006 — Retire a pack or jurisdiction

**Purpose:** End use safely while preserving historical evidence.

**Actors:** Regulatory Platform Owner, Country Pack Owner, Tenant Administrator, Internal Auditor.

**Trigger:** A jurisdiction exit, a pack replacement, or a model simplification.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Country Pack Owner | Confirm the successor or the exit basis. | RIN-BR-022 | Retirement request |
| 2 | Regulatory Platform Owner | Check active installations and dependencies. | RIN-FR-038 | Dependency report |
| 3 | Tenant Administrator | Confirm the last live period and any exceptions. | RIN-BR-027 | Tenant confirmation |
| 4 | Regulatory Platform Owner | Set the end date and retire the object. | RIN-FR-038 | Retirement record |
| 5 | Internal Auditor | Verify historical reconstruction still works. | RIN-BR-029 | Audit evidence |

**Outputs:** Retirement record, successor mapping, retained evidence.

**Exceptions:** An active dependency blocks retirement with RIN-E-030; the retirement remains pending
until the dependency is migrated or an approved exception path exists.

### 6.7 RIN-PROC-007 — Multi-country period close

**Purpose:** Close a period across legal entities in several jurisdictions without blending
incompatible rules.

**Actors:** Regulatory Platform Owner, Country Pack Owners, Internal Auditor, Group Controller.

**Trigger:** Month-end or year-end close.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | System | Resolve each legal entity's binding set for the close date. | RIN-FR-039 | Binding sets |
| 2 | Regulatory Platform Owner | Check for unbound mandatory rules and conflicts. | RIN-FR-005, RIN-FR-013 | Gap and conflict report |
| 3 | Country Pack Owners | Confirm the packs are active and certified for the period. | RIN-BR-019 | Pack status |
| 4 | System | Produce jurisdiction-separated results and a consolidated view. | RIN-FR-041 | Close pack |
| 5 | Internal Auditor | Sample each jurisdiction and the consolidation basis. | RIN-BR-023 | Audit evidence |

**Outputs:** Per-jurisdiction close results, consolidated view, evidence.

**Exceptions:** A jurisdiction with an incomplete binding set is excluded from the consolidated total
and disclosed; the close is marked incomplete rather than silently aggregated.


---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: the jurisdiction registry capability (JUR), represented by the local
external view in §2.2.1 and the local contract in §7.2. Optional peers: the regulatory localization
capability (RLN), the customization scripting capability (CSL), the payroll plugin capability (PPL),
and every consumer module. Their contracts are defined locally in §7.2 and §7.3; their degraded
modes are defined in §7.7. Every external entity used normatively has a local view in §2.2. Every
event, status, error, and convention used normatively is defined in this file.

RI18n owns the variation model, binding model, localization profiles, statutory identifier types,
statutory layouts, mandatory field sets, authority profiles, local extension definitions and values,
pack manifests, pack installations, conformance profiles and runs, change impacts, and localization
exceptions. It does not own jurisdiction nodes, aliases, assignments, rule domains, pack resolution,
pack content, module calculations, scripts, payroll plugin code, tenant master data, legal entities,
or journals.

| Data | Owner | RI18n access | RI18n write behavior |
|---|---|---|---|
| Variation points, bindings, profiles, identifier types, layouts, field sets, authority profiles, local extensions, manifests, installations, conformance profiles and runs, change impacts, exceptions | RI18n | Read and write | RI18n is the sole writer. |
| Jurisdiction hierarchy, aliases, assignments, rule domains, pack registry, resolution records | Jurisdiction registry | Read-only view | Never written by RI18n. |
| Pack content, legal review, translation production, release record | Regulatory localization | Read-only manifest view | Never written by RI18n. |
| Script definitions, versions, execution results | Customization scripting | Read-only view | Never written by RI18n. |
| Payroll extension-pack code, compatibility, activation | Payroll plugin | Read-only manifest reference | Never written by RI18n. |
| Legal entity, tenant, currency, language | Organization and tenant master data | Read-only view | Never written by RI18n. |
| Journals, balances, periods, tax returns, payroll results, invoices | Domain modules and General Ledger | None | RI18n calculates nothing and posts nothing; §7.6. |

**Boundary with the jurisdiction registry.** The registry answers *where* an entity is regulated and
*which pack* applies on a date. RI18n answers *which variation point* the pack must bind, *how* the
binding is structured and evidenced, and *whether* the pack fits the module. RI18n requests a
jurisdiction path and pack context from the registry; it does not duplicate the hierarchy or the
pack registry.

**Boundary with regulatory localization.** RL10n answers *how a pack is produced, reviewed, certified,
released, and maintained*. RI18n answers *what a pack must contain to fit a module and how it is
installed and reconstructed*. RL10n supplies the manifest and certification evidence; RI18n validates,
installs, activates, and evidences it.

**Boundary with customization scripting.** CSL owns the business-rule language and script registry.
RI18n may bind a variation point to a script version and may ask CSL to evaluate it. RI18n does not
parse, store, or execute script text.

**Boundary with the payroll plugin capability.** PPL owns payroll extension-pack code loading,
compatibility, and activation. RI18n treats a payroll plugin as one possible content item in a pack
manifest and records its compatibility evidence. RI18n does not load code.

### 7.2 Required Inbound Interfaces

#### EXT-RIN-JUR-01 — Resolve jurisdiction path and pack context (v1.0.0)

- **Direction:** Inbound request/response (jurisdiction registry → RI18n).
- **Dependency:** Required.
- **Owner:** Jurisdiction registry.
- **Consumer:** RI18n.
- **Purpose:** Supply the effective jurisdiction path, aliases, level, effective window, and pack
  context for a legal entity and as-of date.
- **Trigger:** Binding resolution, activation, change impact, or historical reconstruction.
- **Request:**

```json
{
  "request_id": "string(64)",
  "tenant_id": "uuid",
  "legal_entity_id": "uuid",
  "domain_code": "PAYROLL",
  "as_of_date": "2026-12-01",
  "include_pack_context": true
}
```

- **Response:**

```json
{
  "request_id": "string(64)",
  "status": "Resolved",
  "path": [
    {"jurisdiction_code": "GLOBAL", "level": "GLOBAL", "effective_from": "2026-01-01"},
    {"jurisdiction_code": "GCC", "level": "REGIONAL_BLOC", "effective_from": "2026-01-01"},
    {"jurisdiction_code": "AE", "level": "COUNTRY", "effective_from": "2026-01-01"},
    {"jurisdiction_code": "AE-AJ", "level": "SUBDIVISION", "effective_from": "2026-01-01"},
    {"jurisdiction_code": "AE-AJ-FZ-AFZ", "level": "FREE_ZONE", "effective_from": "2026-01-01"}
  ],
  "pack_context": {"pack_code": "AE-PAYROLL-STANDARD", "version": "4.0.0",
                   "effective_from": "2026-01-01", "content_hash": "hex64"},
  "evidence_hash": "hex64"
}
```

- **Success result:** `Resolved` with a root-to-leaf path and a pack context when requested.
- **Business errors:** RIN-E-002 invalid jurisdiction; RIN-E-031 missing path; RIN-E-032 tenant mismatch.
- **Idempotency:** The key is `request_id`; a replay returns the same path and evidence hash. A
  re-resolution after a governed change returns a new record that names the prior record.
- **Timing:** Synchronous, before resolution. If the registry is unavailable, RI18n may use the last
  stored path for the same entity and date if it is no older than the configured maximum age;
  otherwise resolution blocks with RIN-E-031.
- **Standalone stub:** A fixture resolver with the path `[GLOBAL, GCC, AE, AE-AJ, AE-AJ-FZ-AFZ]`,
  a country path, and a manual override list. It implements the same response shape and errors.
- **Data ownership:** RI18n stores the path and evidence as part of the resolution record; it never
  edits the registry.
- **Conformance scenario:** Request `LE-100`, `PAYROLL`, 2026-12-01 → five-node path and
  `AE-PAYROLL-STANDARD` 4.0.0; the same request replayed returns the same evidence hash.

#### EXT-RIN-RLN-01 — Receive a pack manifest (v1.0.0)

- **Direction:** Inbound request (regulatory localization → RI18n).
- **Dependency:** Optional; a manual manifest import is the fallback.
- **Owner:** Regulatory localization capability.
- **Consumer:** RI18n.
- **Purpose:** Supply a released pack manifest and its certification evidence so RI18n can evaluate
  compatibility, run conformance, install, and activate the pack.
- **Trigger:** Pack release or manifest correction.
- **Request:**

```json
{
  "request_id": "string(64)",
  "pack_code": "OM-EINVOICING-FAWTARA",
  "version": "1.0.0",
  "jurisdiction_codes": ["OM"],
  "domain_codes": ["EINVOICING"],
  "module_versions": [{"module_code": "ACR", "minimum_version": "1.2.0", "maximum_version": "1.9.9"}],
  "effective_from": "2027-04-01",
  "certification_status": "CERTIFIED",
  "content_hash": "hex64"
}
```

- **Response:** `{"status": "Accepted", "manifest_id": "uuid", "compatibility": "Compatible"}`
- **Success result:** The manifest is accepted and available for compatibility evaluation and
  conformance.
- **Business errors:** RIN-E-023 hash mismatch; RIN-E-024 incompatible module range; RIN-E-025 missing
  dependency; RIN-E-026 uncertified manifest.
- **Idempotency:** The key is `request_id`; a replay returns the same manifest. A changed content hash
  creates a new manifest version.
- **Timing:** At pack release, before conformance and activation.
- **Standalone stub:** A manual manifest import file with the same fields and a simulated compatibility
  response.
- **Data ownership:** RI18n stores the manifest and its conformance evidence; the regulatory
  localization capability retains the release and certification records.
- **Conformance scenario:** A manifest with a module range outside the installed version returns
  `Incompatible` with RIN-E-024 and the pack is held.

### 7.3 Provided Outbound Interfaces

#### EXT-RIN-MOD-01 — Resolve a binding set for a consumer module (v1.0.0)

- **Direction:** Outbound response (consumer module → RI18n → consumer module).
- **Dependency:** Required for a consumer's regulatory mode.
- **Owner:** RI18n.
- **Consumer:** Any declared module, including GNL, ACP, ACR, CSB, FAS, HRS, PYR, PDC, UPR, UEI, ZAT, SRC,
  VAT, GED, DEP, and RLN.
- **Purpose:** Return the effective binding set, selected bindings, candidates, exceptions, gaps,
  and evidence for one legal entity, domain, and date.
- **Trigger:** A regulatory calculation, determination, validation, filing preparation, or audit
  replay.
- **Request:**

```json
{
  "request_id": "string(64)",
  "tenant_id": "uuid",
  "consumer_module": "PYR",
  "consumer_version": "3.4.0",
  "legal_entity_id": "uuid",
  "domain_code": "PAYROLL",
  "as_of_date": "2026-12-01",
  "population_ref": "uuid",
  "include_candidates": true
}
```

- **Response:**

```json
{
  "request_id": "string(64)",
  "status": "Resolved",
  "binding_set": [
    {"variation_code": "PAYROLL_EOSB_RATE", "binding_id": "uuid",
     "binding_value": {"rate": "0.5", "unit": "MONTH_PER_YEAR"},
     "specificity": 54, "precedence": 10,
     "effective_from": "2026-01-01", "effective_to": null,
     "pack_code": "AE-PAYROLL-STANDARD", "pack_version": "4.0.0"}
  ],
  "exceptions_applied": [],
  "gaps": [],
  "warnings": [],
  "evidence": {"path": ["GLOBAL", "GCC", "AE", "AE-AJ", "AE-AJ-FZ-AFZ"],
               "candidates": [], "evidence_hash": "hex64"}
}
```

- **Success result:** `Resolved`, `ResolvedWithException`, or `Incomplete` with gaps.
- **Business errors:** RIN-E-006 mandatory gap; RIN-E-008 ambiguous precedence; RIN-E-013 mandatory
  exception; RIN-E-031 cross-border conflict; RIN-E-032 tenant or scope violation.
- **Idempotency:** The key is `request_id`; a replay returns the original binding set and evidence
  hash. A re-resolution after a governed change returns a new record with a supersession reference.
- **Timing:** Synchronous. If RI18n is unavailable, the consumer may use its last stored evidence for
  the same entity, domain, and date if it is no older than the configured maximum age; otherwise the
  regulatory calculation blocks.
- **Standalone stub:** A fixture resolver with the `AE-PAYROLL-STANDARD` pack, a free-zone and
  country binding, one mandatory gap, and one exception. It implements RIN-ALG-001 deterministically
  and returns the same evidence shape.
- **Data ownership:** The consumer may store the binding set and evidence for its transaction. It must
  not edit them or treat a later change as retroactive. RI18n does not read the consumer's
  transaction data.
- **Conformance scenarios:**
  1. `LE-100`, `PAYROLL`, 2026-12-01 → `Resolved` with the free-zone binding and five-node path.
  2. A mandatory point with no binding → `Incomplete` and RIN-E-006.
  3. Replay of the same `request_id` → same evidence hash.
  4. A consumer version outside the conformance profile range → `Incomplete` with RIN-E-028.

#### EXT-RIN-MOD-02 — Register a module localization declaration (v1.0.0)

- **Direction:** Inbound request (module owner → RI18n).
- **Dependency:** Optional; a manual declaration form is the fallback.
- **Owner:** Module owner.
- **Consumer:** RI18n.
- **Purpose:** Supply the module's variation points, local fields, layouts, authority profiles, and
  conformance profile for a module version.
- **Trigger:** Module release, variation-model change, or conformance run.
- **Request:**

```json
{
  "request_id": "string(64)",
  "module_code": "PYR",
  "module_version": "3.4.0",
  "variation_points": [
    {"variation_code": "PAYROLL_EOSB_RATE", "variation_class": "COUNTRY",
     "value_type": "RATE", "mandatory": true, "minimum_specificity": "COUNTRY"}
  ],
  "local_fields": [],
  "statutory_layouts": ["PAYSLIP"],
  "authority_profiles": ["LABOUR_AUTHORITY"],
  "conformance_profile": {"test_suite_code": "PYR-CONF-01", "status": "ACTIVE"}
}
```

- **Response:** `Accepted` with a declaration identifier and the conformance profile identifier, or
  a rejection with RIN-E-028.
- **Success result:** The declaration is accepted and linked to the module version.
- **Business errors:** RIN-E-001 duplicate code; RIN-E-028 profile mismatch; RIN-E-032 tenant/scope
  mismatch.
- **Idempotency:** The key is `request_id`; a replay returns the original declaration. A new module
  version creates a new declaration.
- **Timing:** At module release, before the conformance run.
- **Standalone stub:** A manual declaration form with the same fields, stored as a governed record.
- **Data ownership:** RI18n stores the declaration and its conformance profile; the module owner
  remains the owner of the module's behavior.
- **Conformance scenario:** A declaration with 12 points while the module reports 10 → RIN-E-028.

#### EXT-RIN-CSL-01 — Resolve a script version for a binding (v1.0.0)

- **Direction:** Outbound request/response (RI18n → customization scripting → RI18n).
- **Dependency:** Optional; a built-in formula library is the fallback.
- **Owner:** Customization scripting.
- **Consumer:** RI18n.
- **Purpose:** Return the exact script version, input/output schema, status, and content hash for a
  script-bound variation.
- **Trigger:** Binding approval, activation, or simulation.
- **Request:** `{"script_code": "string(60)", "version": "string(20)", "as_of_date": "date"}`
- **Response:** `{"status": "Active", "script_version_id": "uuid", "input_schema": {}, "output_schema": {}, "content_hash": "hex64"}`
- **Success result:** The script version is active and matches the binding's declared version.
- **Business errors:** RIN-E-009 script unavailable or inactive; RIN-E-023 hash mismatch.
- **Idempotency:** The key is script code and version; a replay returns the same version.
- **Timing:** At binding approval and activation.
- **Standalone stub:** A built-in formula library for the common rate, threshold, and band bindings;
  it returns the same response shape and raises RIN-E-009 for unsupported scripts.
- **Data ownership:** RI18n stores the script reference and hash; CSL owns the script.
- **Conformance scenario:** An inactive script version → RIN-E-009; the binding cannot activate.

#### EXT-RIN-AUD-01 — Export localization evidence (v1.0.0)

- **Direction:** Outbound request (RI18n → audit/archive capability).
- **Dependency:** Optional; a signed evidence file is the fallback.
- **Owner:** RI18n.
- **Consumer:** Audit/archive capability.
- **Purpose:** Export the binding set, pack installation, conformance run, approvals, exceptions, and
  reconstruction evidence for an audit period.
- **Trigger:** Audit, regulator inquiry, or retention event.
- **Request:** `{"tenant_id": "uuid", "from_date": "date", "to_date": "date", "scope": "LE|TENANT", "format": "JSON|CSV|PDF"}`
- **Response:** `{"export_id": "uuid", "status": "Completed", "evidence_hash": "hex64", "record_count": 0}`
- **Success result:** A complete export with a hash and a manifest of included records.
- **Business errors:** RIN-E-032 scope violation; RIN-E-033 missing evidence.
- **Idempotency:** The key is `export_id`; a replay returns the same export.
- **Timing:** On demand or at period close.
- **Standalone stub:** A local file export with the same fields and hash.
- **Data ownership:** The archive owns the exported copy; RI18n retains the source evidence.
- **Conformance scenario:** Export for a closed period returns all binding and pack records and a
  hash that matches the reconstruction.

### 7.4 Published Events

| Event | Trigger | Payload (business fields) | Consumers |
|---|---|---|---|
| `evt.rin.binding.activated` | A binding becomes effective. | tenant, variation code, jurisdiction, scope, effective date, binding version, evidence hash | Consumer modules, audit |
| `evt.rin.binding.superseded` | A binding is replaced by a successor. | tenant, variation code, prior version, successor version, end date | Consumer modules, audit |
| `evt.rin.pack.activated` | A pack installation becomes active. | tenant, pack code, version, target scope, conformance run | Consumer modules, audit |
| `evt.rin.pack.suspended` | A pack is suspended. | tenant, pack code, version, reason, suspension date | Consumer modules, audit |
| `evt.rin.conformance.completed` | A conformance run finishes. | module, module version, pack, pack version, result, evidence hash | Regulatory localization, audit |
| `evt.rin.coverage.changed` | The coverage matrix changes. | country, domain, module, prior status, new status | Regulatory platform, management |

Events are business notifications. They do not replace the synchronous binding-set response, and a
consumer must not treat an event as authorization to recalculate without a new resolution.

### 7.5 Consumed Events

| Event | Source | Business meaning | RI18n reaction |
|---|---|---|---|
| `evt.jur.assignment.changed` | Jurisdiction registry | A legal entity or location changed its jurisdiction assignment. | Invalidate cached paths; schedule a binding re-resolution. |
| `evt.jur.pack.published` | Jurisdiction registry | A rule pack version was published or retired. | Refresh the pack context and check binding windows. |
| `evt.rln.manifest.released` | Regulatory localization | A new pack manifest is available. | Run compatibility and stage the pack. |
| `evt.csl.script.published` | Customization scripting | A script version changed status. | Revalidate script-bound bindings. |
| `evt.tenant.profile.changed` | Tenant administration | A tenant's jurisdictions, languages, or status changed. | Revalidate profiles and installations. |

A consumed event is a trigger, not a source of truth. RI18n re-reads the authoritative state through
the relevant local contract before it changes a binding or an installation.

### 7.6 General Ledger Posting Contract

**RI18n posts no journal entries.** It owns no ledger account, no posting template, and no
accounting period. Its outputs are binding sets, profiles, layouts, manifests, conformance results,
and evidence. The accounting consequences of a regulatory change are posted by the module that owns
the transaction:

| Regulatory output | Posting owner | Contract |
|---|---|---|
| A changed VAT, WHT, excise, or customs rate | ACP, ACR, or the tax module | The transaction module calculates the tax and posts its own journal; RI18n supplies the binding and evidence. |
| A changed payroll statutory rate or cap | PYR | PYR calculates gross-to-net and posts payroll liabilities; RI18n supplies the binding. |
| A changed e-invoice field or layout | ACR or ACP | The invoice module posts the receivable or payable; RI18n supplies the layout and field set. |
| A restatement of a prior tax result | The module that owns the tax and the ledger's correction path | RI18n supplies the restatement evidence; the ledger owner posts the correction. |
| A changed depreciation method or rate | FAS | FAS calculates and posts depreciation; RI18n supplies the variation binding. |

If a consumer asks RI18n for a journal, the answer is always "not owned." Any request that would
require RI18n to write a ledger entry is rejected with RIN-E-032 and routed to the transaction owner.

### 7.7 Standalone and Degraded Modes

| Missing peer | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| Jurisdiction registry | Manual jurisdiction list with the same fields; manual pack context; no automatic assignment feed. | Paths, pack contexts, and evidence from the manual list. | Allowed for a single-country or pilot deployment; resolution is manual and visibly flagged. |
| Regulatory localization | Manual manifest import and manual certification evidence. | Manifests, certification references, and conformance results. | Allowed for a pilot; no automatic pack intake. |
| Customization scripting | Built-in formula library for rates, thresholds, and bands; scripts are not used. | Script references are recorded but not evaluated. | Allowed when the country content uses only parameter and formula bindings. |
| Module owners | Manual declaration form and manual conformance evidence. | Declarations and profiles. | Allowed for a module that has not yet automated its declaration. |
| Tenant administration | Single-tenant fixture with one operating jurisdiction and one language pair. | Tenant and profile records. | Allowed for acceptance and demonstration only. |
| Audit/archive | Local signed export file. | Full evidence set and hash. | Allowed; the export is the audit copy. |

A degraded mode is always visible on the result. RI18n never presents a manual list, a fixture, or a
built-in formula as if it were an authoritative jurisdiction or pack.

### 7.8 Contract Test Scenarios

1. **JUR path resolution:** `LE-100` in `AE-AJ-FZ-AFZ` returns a five-node path and the expected pack
   context; a replay returns the same evidence hash.
2. **Mandatory gap:** A mandatory `AE` WPS binding is removed; resolution returns `Incomplete` with
   RIN-E-006 and the payroll calculation blocks.
3. **Free-zone precedence:** Country and free-zone bindings exist; the free-zone binding wins and the
   candidates are listed.
4. **Retroactive restatement:** A retroactive binding is activated with an approved plan; the original
   result is preserved and the restated result cites the new binding.
5. **Pack compatibility:** A pack with a module version outside its range is `Incompatible` and cannot
   stage; a compatible pack with an optional warning stages.
6. **Conformance gate:** A pack with a failed mandatory test cannot activate; the prior pack remains
   active.
7. **Localization profile:** A second active profile for the same tenant and jurisdiction is rejected;
   a dual-language document uses two approved layouts.
8. **Historical reconstruction:** A transaction dated before a pack upgrade reconstructs with the
   original pack and run, and the hash matches.


---

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| RIN-RPT-001 | Localization coverage | Country × domain × module | As-of date, country set, domain set, module set | Required cells, covered cells, coverage %, gap reason | Proves the regulatory roadmap is complete for the target footprint. |
| RIN-RPT-002 | Unbound mandatory variations | Variation point × legal entity × date | As-of date, module, country | Variation, jurisdiction, scope, owner, gap age, block status | Drives the gap-closure queue; reconciles to blocked calculations. |
| RIN-RPT-003 | Binding conflict register | Conflict × variation × scope | Date range, module, country, severity | Conflict type, candidates, overlap days, resolution, owner | Proves no ambiguous binding is active. |
| RIN-RPT-004 | Pack compatibility matrix | Pack version × module version | Module, country, as-of date | Range, installed version, blocking findings, advisory findings, score | Supports upgrade and pack-release planning. |
| RIN-RPT-005 | Conformance results | Run × module version × pack version | Date range, module, pack, result | Test cases, passed, failed, conditional, evidence hash | Proves the activation gate is satisfied. |
| RIN-RPT-006 | Change impact register | Regulatory change | Date range, country, severity, status | Source, effective date, retroactive flag, affected modules, affected packs, score | Drives the localization queue and explains late changes. |
| RIN-RPT-007 | Effective-date calendar | Binding × jurisdiction × date | Date range, country, module | Effective date, binding, pack, owner, status | Shows upcoming activations and prevents surprise changes. |
| RIN-RPT-008 | Local extension register | Extension definition × jurisdiction | Country, entity, status | Field code, type, required, scope, usage count | Controls extension sprawl and reporting impact. |
| RIN-RPT-009 | Tenant exception register | Exception × tenant × scope | Date range, country, status | Variation, justification, approver, start, end, expiry | Proves exceptions are approved, time-bound, and non-mandatory. |
| RIN-RPT-010 | Historical reconstruction evidence | Reconstruction request | Entity, domain, as-of date | Binding set, pack, run, hash, verification, gaps | Supports audit, dispute, and regulator inquiry. |
| RIN-RPT-011 | Pack installation and activation status | Tenant × scope × pack | As-of date, country, status | Manifest, version, state, activated at, rollback target, evidence | Reconciles active packs to the tenant footprint. |
| RIN-RPT-012 | Localization profile variance | Profile × jurisdiction × date | Country, date | Languages, calendar, currency, formats, identifier types, differences | Detects unintended profile drift. |
| RIN-RPT-013 | Localization audit evidence index | Evidence record × period | Date range, tenant, scope | Record type, object, version, hash, retention, legal hold | Proves evidence completeness for an audit period. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id`; a cross-tenant report is available only to a platform
   auditor role and is itself audited.
2. Every report shows the as-of date and the binding or pack versions used to produce it.
3. A coverage or gap report never rounds a missing cell into a covered cell.
4. A historical report uses the reconstruction algorithm, not the current binding set.
5. Report totals reconcile to the underlying record counts; a mismatch is an error, not a rounding
   difference.
6. Reports that include personal or statutory identifiers apply the configured masking.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May activate | May audit |
|---|---|---|---|---|
| Variation point definition | Module Owner | Chief Regulatory Architect | Regulatory Platform Owner | Internal Auditor |
| Binding creation | Country Pack Owner | Legal Counsel and Regulatory Platform Owner | Regulatory Platform Owner | Internal Auditor |
| Localization profile | Localization Analyst | Regulatory Platform Owner | Regulatory Platform Owner | Internal Auditor |
| Statutory layout | Localization Analyst | Legal Counsel | Regulatory Platform Owner | Internal Auditor |
| Pack certification | Regulatory Platform Owner | Legal Counsel | Tenant Administrator (for the tenant scope) | Internal Auditor |
| Tenant exception | Tenant Administrator | Legal Counsel | Regulatory Platform Owner | Internal Auditor |
| Emergency change | Country Pack Owner | Regulatory Platform Owner | Regulatory Platform Owner | Internal Auditor |

No actor may prepare and approve the same binding, certify a pack they authored, or activate a pack
they certified without a second approver. A tenant administrator may activate only within the
tenant's approved scope.

### 9.2 Approval Matrix

| Change class | Legal review | Platform approval | Tenant approval | Conformance gate |
|---|---|---|---|---|
| New jurisdiction | Required | Required | Required | Required |
| Mandatory rule change | Required | Required | Required | Required |
| Non-mandatory parameter change | Advisory | Required | If tenant-scoped | Required |
| Profile or format change | Advisory | Required | If tenant-scoped | Required for statutory output |
| Layout change | Required | Required | If tenant-scoped | Required |
| Emergency change | Required before activation or within the configured post-review window | Required | Required | Required before activation |
| Retirement | Advisory | Required | Required | Not applicable; reconstruction test required |

### 9.3 Audit Trail

Every create, update, approval, activation, suspension, rollback, retirement, exception, export, and
reconstruction records the actor, role, timestamp, tenant, object, prior and new state, reason,
source reference, and evidence hash. The audit trail is append-only. An edit to an activated binding,
layout, manifest, or conformance run is not permitted; a new version is required. Audit records are
retained for the configured evidence period and are not deleted while a legal hold applies.

### 9.4 Reconciliation and Period Controls

1. **Coverage reconciliation.** The covered-cell count equals the number of active certified packs
   with a passed or unexpired conditional run.
2. **Binding reconciliation.** Every active mandatory variation point has exactly one effective
   binding per legal entity and date, or an approved exception.
3. **Pack reconciliation.** Every active installation references a manifest and a conformance run;
   no orphan installation exists.
4. **Evidence reconciliation.** The evidence hash recorded at calculation equals the hash returned by
   reconstruction for the same date.
5. **Period control.** A binding that becomes effective inside a closed accounting period is flagged;
   the accounting correction is routed to the ledger owner and is not posted by RI18n.
6. **Exception control.** Every active exception has an end date, an approver, and a legal reference
   where required; an expired exception is not returned by resolution.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Variation point definition and history | Life of the module plus the configured evidence period | Yes | A retired point is retained for reconstruction. |
| Binding and approval evidence | Configured evidence period, not less than the longest statutory record period | Yes | Includes source, approval, and content hash. |
| Localization profile and layout versions | Configured evidence period | Yes | Historical output must remain reproducible. |
| Pack manifest and certification | Life of the pack plus the configured evidence period | Yes | Includes content hashes and legal review. |
| Conformance run | Configured evidence period | Yes | Bound to exact module and pack versions. |
| Tenant exception | Life of the exception plus the configured evidence period | Yes | Justification and approval retained. |
| Reconstruction and export evidence | Configured evidence period | Yes | Hash-verified and append-only. |

RI18n is not a legal archive. It retains the evidence needed to reproduce a regulatory result; the
organization's records-retention policy and the relevant authority's rules determine the final
period. The configured period must be at least as long as the longest applicable statutory period.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| RIN-CFG-001 | Maximum resolution cache age | duration (days) | 1 | Tenant | How long a consumer may reuse a stored binding set when RI18n is unavailable. |
| RIN-CFG-002 | Default fallback policy | enum(BLOCK/DEFAULT/WARN) | BLOCK | Platform | Behavior when a non-mandatory variation has no binding. |
| RIN-CFG-003 | Mandatory-rule protection | enum(STRICT/REVIEW) | STRICT | Platform | Whether an unbound mandatory rule always blocks or may be reviewed. |
| RIN-CFG-004 | Maximum exception duration | duration (days) | 180 | Tenant | Longest permitted tenant exception. |
| RIN-CFG-005 | Supported languages | list(ISO 639-1) | ar, en | Tenant | Languages available for profiles and output. |
| RIN-CFG-006 | Supported calendars | list(GREGORIAN/HIJRI/DUAL) | GREGORIAN, HIJRI | Platform | Calendars available for presentation. |
| RIN-CFG-007 | Default Hijri variant | string(40) | UMM_AL_QURA | Country | Hijri convention used when the profile does not override it. |
| RIN-CFG-008 | Rate precision | integer | 6 | Platform | Decimal places retained for a rate binding. |
| RIN-CFG-009 | Money minor-unit policy | enum(PROFILE/ISO_4217) | PROFILE | Platform | Whether the profile or the currency standard controls minor units. |
| RIN-CFG-010 | Conformance gate policy | enum(BLOCK/WARN) | BLOCK | Platform | Whether a failed conformance run blocks activation. |
| RIN-CFG-011 | Conditional certification expiry | duration (days) | 90 | Platform | Maximum life of a conditional certification. |
| RIN-CFG-012 | Pack compatibility strictness | enum(STRICT/ADVISORY) | STRICT | Platform | Whether advisory findings block staging. |
| RIN-CFG-013 | Content digest method | enum(SHA-256/SHA-512) | SHA-256 | Platform | Digest used for binding, layout, manifest, and evidence hashes. |
| RIN-CFG-014 | Retroactive change window | duration (days) | 365 | Platform | How far back a retroactive change may reach without a special approval. |
| RIN-CFG-015 | Exception approver role | string(80) | LEGAL_COUNSEL | Tenant | Role required to approve a legally grounded exception. |
| RIN-CFG-016 | Local extension naming policy | string(120) | `^[a-z][a-z0-9_]{2,59}$` | Platform | Pattern for extension field codes. |
| RIN-CFG-017 | Identifier display masking | enum(FULL/PARTIAL/LAST4) | PARTIAL | Country | How statutory identifiers are displayed. |
| RIN-CFG-018 | Statutory language set | list(ISO 639-1) | ar, en | Country | Languages required on statutory output. |
| RIN-CFG-019 | Evidence retention period | duration (years) | 10 | Tenant | Minimum retention for binding, pack, and reconstruction evidence. |
| RIN-CFG-020 | Activation canary percentage | integer (0–100) | 10 | Tenant | Share of target entities activated first in a canary. |
| RIN-CFG-021 | Suspension grace period | duration (days) | 5 | Tenant | Time allowed to remediate after a suspension before hard blocking. |
| RIN-CFG-022 | Coverage target | percentage | 100.0 | Platform | Target for the localization coverage report. |

Configuration changes are effective-dated and approved. A configuration change that alters a
statutory outcome is treated as a regulatory change and follows the same conformance gate.

---

## 11. Edge Cases and Error Handling

1. **Two jurisdictions claim the same transaction.** Resolve both sides; if the mandatory rules
   conflict, return RIN-E-031 and route to legal review. Do not apply one side's rule to both.
2. **A binding's pack is suspended mid-period.** New calculations are blocked or degraded per policy;
   the suspension date and reason are recorded, and historical reconstruction still returns the pack
   as it was before suspension.
3. **A rate changes at midnight on a period boundary.** The effective window is closed-open; a
   transaction at 00:00 on the effective date uses the new binding, and the evidence records the
   timestamp.
4. **A retroactive change crosses a closed period.** RI18n records the restatement and the period
   exception; the ledger owner posts the correction through its own period-control path.
5. **A mandatory rule is repealed with no replacement.** The point is retired only when the dependent
   module confirms that the obligation no longer applies; until then, resolution blocks rather than
   guessing.
6. **A translation is approved for one language but not the other.** Dual-language output is blocked
   with RIN-E-015; the approved language may be produced as a draft with a visible incomplete mark.
7. **A Hijri date falls on a different Gregorian date than expected.** The configured variant and
   conversion basis determine the result; the difference is recorded, not silently overridden.
8. **A tenant exception expires during a payroll period.** The exception applies only through its end
   date; the next calculation uses the standard binding and the change is notified.
9. **A pack is certified conditionally and the condition expires.** The installation is suspended at
   expiry; a new certification is required before reactivation.
10. **A local extension is retired while historical records use it.** New records do not offer the
    field; historical values remain readable and reportable.
11. **A content hash differs after a vendor update.** The manifest is rejected with RIN-E-023; a new
    manifest version is required even if the business content appears unchanged.
12. **A consumer requests a binding for a date before the module existed.** The result is
    `Incomplete` with RIN-E-033; RI18n does not project a later binding backwards.
13. **A tenant merges with another tenant.** Bindings and installations are migrated with explicit
    mapping evidence; the old tenant's evidence remains retained.
14. **A jurisdiction splits or renames.** The registry supplies the new path; RI18n binds the new
    path and retains the old path for historical reconstruction.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. The jurisdiction registry supplies a stable, effective-dated path and pack context; RI18n does not
   recreate the hierarchy.
2. Every module that claims regulatory support can declare its variation points and expose the data
   needed to bind them.
3. Legal counsel and accredited translators provide the legal interpretation and statutory text; RI18n
   records their evidence but does not replace their judgement.
4. A tenant operates a finite set of jurisdictions and languages; the platform is not a global
   multi-tenant marketplace.
5. Statutory output is produced by the domain modules; RI18n supplies the layout, field set,
   identifier rules, and profile.
6. The organization accepts that a conditional certification is a temporary, visible exception, not a
   permanent substitute for a passed run.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| RIN-OQ-001 | How many decimal places must a rate retain for each domain? | Rounding differences in statutory amounts. | Set per domain with legal/tax review; default 6 and never round before the statutory rounding point. |
| RIN-OQ-002 | Is dual-language output mandatory for every statutory document or only tax documents? | Layout count and translation cost. | Confirm per country with counsel; model as a profile flag, not a global rule. |
| RIN-OQ-003 | Which Hijri variant applies in each country, and who approves a change? | Date-sensitive filings and documents. | Confirm with the relevant authority; keep the variant effective-dated. |
| RIN-OQ-004 | How long must binding and reconstruction evidence be retained? | Storage cost and audit risk. | Align with the longest statutory retention period per country; default 10 years. |
| RIN-OQ-005 | May a tenant exception apply to a non-mandatory rule that affects a statutory amount? | Competitive flexibility vs audit risk. | Allow only with legal opinion, a short expiry, and disclosure on the result. |
| RIN-OQ-006 | How should a pack cover a free zone whose rules differ from the country? | Pack granularity and overlap. | Model the free zone as a specific binding inside the country pack; a separate pack only when the regime is materially different. |
| RIN-OQ-007 | What is the maximum acceptable lead time for an emergency change? | Regulatory risk and release cost. | Set by change class; emergency target 5 business days from legal confirmation. |
| RIN-OQ-008 | Should local extensions appear in consolidated group reporting? | Comparability and privacy. | Include only with an approved mapping; otherwise disclose the extension as a note. |
| RIN-OQ-009 | How should a retroactive change that crosses a closed period be presented? | Audit and restatement clarity. | Preserve the original result, present the restated result separately, and route the accounting correction to the ledger owner. |
| RIN-OQ-010 | What constitutes localization readiness for a legacy module? | Scope of the certification programme. | Define a minimum variation set per domain and a time-bound exception for the remainder. |
| RIN-OQ-011 | Who owns translation quality and statutory text approval? | Legal risk and cost. | Legal counsel owns approval; an accredited translator owns production; RI18n records both. |
| RIN-OQ-012 | How should conflicting pack dependencies be resolved? | Release stability. | Prefer the most specific pack; require an explicit dependency lock and a platform decision. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | ISO 3166 country codes | International Organization for Standardization | https://www.iso.org/iso-3166-country-codes.html | Country and subdivision codes; jurisdiction identifier conventions | 2026-12-08 |
| S2 | ISO 4217 currency codes | International Organization for Standardization | https://www.iso.org/iso-4217-currency-codes.html | Currency codes and minor units | 2026-12-08 |
| S3 | ISO 639 language codes | International Organization for Standardization | https://www.iso.org/iso-639-language-codes.html | Language codes for profiles and output | 2026-12-08 |
| S4 | ISO 8601 date and time format | International Organization for Standardization | https://www.iso.org/iso-8601-date-and-time-format.html | Date and timestamp conventions | 2026-12-08 |
| S5 | Unicode Common Locale Data Repository | Unicode Consortium | https://cldr.unicode.org/ | Locale data concepts for number, date, and address formats | 2026-12-08 |
| S6 | GCC VAT framework update | Baker McKenzie | https://www.bakermckenzie.com/en/insight/publications/2026/06/middle-east-gcc-vat-framework-update | Example of a cross-border GCC change that requires dated bindings | 2026-12-08 |
| S7 | UAE e-invoicing portal | UAE Ministry of Finance | https://mof.gov.ae/en/about-us/initiatives/einvoicing/ | Example of a phased e-invoicing regime with layout and field-set changes | 2026-12-08 |
| S8 | Oman Fawtara e-invoicing portal | Oman Tax Authority | https://tms.taxoman.gov.om/portal/e-invoicing | Example of a five-corner model and a dated national rollout | 2026-12-08 |
| S9 | ZATCA e-invoicing | Zakat, Tax and Customs Authority | https://zatca.gov.sa/en/E-Invoicing/Pages/default.aspx | Example of a clearance/reporting model with a technical conformance gate | 2026-12-08 |

### 13.2 Derivation Notes

1. **Software internationalization is not the same as regulatory internationalization.** The
   specification borrows the discipline of locale profiles, message externalization, and
   fallback from software I18n, but its subject is statutory behavior: rates, thresholds, forms,
   authority interactions, and evidence. It does not specify resource bundles, gettext, or a UI
   framework.
2. **The variation-point model is derived from the corpus's existing country packs.** GCCVAT's
   country packs, UPR/SRC's effective-dated rule packs, and UEI/ZAT's statutory layouts are the
   concrete examples that the model generalizes.
3. **The mandatory-rule protection is a compliance decision, not a technical one.** It exists because
   a fallback to another country's rule can be legally wrong even when it is operationally
   convenient.
4. **The pack manifest is a business artifact.** It is not a software bill of materials, although it
   carries content hashes for integrity. It describes coverage, dependencies, certification, and
   effective dates so that a business owner can decide whether to activate a pack.
5. **The architecture is deliberately conservative about retroactivity.** Original results are
   preserved, corrections are separately evidenced, and RI18n never rewrites history.
6. **No vendor source code, repository, database schema, or internal design was used.** The model is
   derived from public standards, public authority guidance, and first-principles domain analysis.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| RIN-FR-001 | Define a regulatory variation point | Must | 3.1 |
| RIN-FR-002 | Classify a variation | Must | 3.1 |
| RIN-FR-003 | Declare module localization readiness | Must | 3.1 |
| RIN-FR-004 | Bind a variation point | Must | 3.1 |
| RIN-FR-005 | Detect an unbound mandatory variation | Must | 3.1 |
| RIN-FR-006 | Version a regulatory binding | Must | 3.2 |
| RIN-FR-007 | Reconstruct behavior as of a date | Must | 3.2 |
| RIN-FR-008 | Schedule a future-dated change | Must | 3.2 |
| RIN-FR-009 | Apply a retroactive change with restatement | Must | 3.2 |
| RIN-FR-010 | Resolve the most-specific binding | Must | 3.3 |
| RIN-FR-011 | Apply an approved tenant exception | Should | 3.3 |
| RIN-FR-012 | Block silent fallback for a mandatory rule | Must | 3.3 |
| RIN-FR-013 | Detect conflicting bindings | Must | 3.3 |
| RIN-FR-014 | Maintain a localization profile | Must | 3.4 |
| RIN-FR-015 | Configure languages and dual-language output | Must | 3.4 |
| RIN-FR-016 | Configure calendar and date presentation | Must | 3.4 |
| RIN-FR-017 | Configure currency, number, and address formats | Must | 3.4 |
| RIN-FR-018 | Configure statutory identifier types | Must | 3.4 |
| RIN-FR-019 | Validate statutory identifier values | Must | 3.4 |
| RIN-FR-020 | Define a statutory layout | Must | 3.5 |
| RIN-FR-021 | Define a mandatory field set | Must | 3.5 |
| RIN-FR-022 | Define document numbering and retention | Must | 3.5 |
| RIN-FR-023 | Define an authority profile | Must | 3.5 |
| RIN-FR-024 | Define a filing calendar | Must | 3.5 |
| RIN-FR-025 | Define a local extension | Must | 3.6 |
| RIN-FR-026 | Capture and validate a local extension value | Must | 3.6 |
| RIN-FR-027 | Keep local extensions jurisdiction-scoped and reportable | Must | 3.6 |
| RIN-FR-028 | Define a pack manifest | Must | 3.7 |
| RIN-FR-029 | Evaluate pack compatibility | Must | 3.7 |
| RIN-FR-030 | Stage, activate, suspend, and roll back a pack | Must | 3.7 |
| RIN-FR-031 | Detect pack dependency and content-hash failures | Must | 3.7 |
| RIN-FR-032 | Define a module conformance profile | Must | 3.8 |
| RIN-FR-033 | Run localization conformance | Must | 3.8 |
| RIN-FR-034 | Certify a pack for a module version | Must | 3.8 |
| RIN-FR-035 | Register a regulatory change | Must | 3.9 |
| RIN-FR-036 | Assess change impact on variation points | Must | 3.9 |
| RIN-FR-037 | Simulate a change before release | Should | 3.9 |
| RIN-FR-038 | Retire a variation point, pack, or jurisdiction | Must | 3.9 |
| RIN-FR-039 | Resolve a binding set per legal entity | Must | 3.10 |
| RIN-FR-040 | Handle a cross-border transaction | Must | 3.10 |
| RIN-FR-041 | Consolidate multi-jurisdiction reporting | Should | 3.10 |
| RIN-FR-042 | Record and reproduce the binding set used | Must | 3.10 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **As-of resolution** | Resolving a binding set using only bindings, packs, and profiles effective on a stated date. |
| **Binding set** | The complete resolved set of bindings for one legal entity, domain, and date. |
| **Canonical entity** | A business entity whose core fields are jurisdiction-neutral; local additions are extensions. |
| **Conditional certification** | A certification with a named, owned, unexpired condition that does not block activation. |
| **Conformance run** | The evidence that a module version and pack version pass the localization test suite. |
| **Content hash** | A digest of a binding, layout, manifest, or evidence record used to prove integrity. |
| **Effective window** | The half-open date range in which a binding, profile, layout, or installation is in force. |
| **Fallback** | A lower-specificity value used only when the variation is not mandatory and the policy permits it. |
| **Jurisdiction path** | The root-to-leaf chain of jurisdiction nodes that applies to a legal entity. |
| **Local extension** | A governed, non-canonical field or value for a jurisdiction or tenant. |
| **Localization profile** | The language, calendar, currency, format, and identifier conventions for a jurisdiction. |
| **Mandatory rule** | A legally required variation that cannot fall back or be overridden without legal approval. |
| **Pack manifest** | The business description of a jurisdiction pack's coverage, dependencies, certification, and hashes. |
| **Precedence** | The tie-breaker among bindings at the same specificity. |
| **Retroactive change** | A change whose effective date precedes its approval. |
| **Specificity** | The rank of a jurisdiction or scope; the most specific applicable binding wins. |
| **Statutory identifier** | A jurisdiction-issued identifier used on statutory output. |
| **Statutory layout** | The versioned content, field set, numbering, and retention definition for a statutory document. |
| **Variation class** | The reason behavior varies: universal, country, subdivision, free zone, entity, transaction, population, or tenant. |
| **Variation point** | A declared place in a module where jurisdiction-specific content may be bound. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create the variation-point register with code, module, class, value type, binding type,
      mandatory, fallback, minimum specificity, status, and owner.
- [ ] Create the binding register with effective windows, scopes, source references, approvals, and
      content hashes.
- [ ] Implement most-specific resolution, precedence, fallback, mandatory-gap blocking, and conflict
      detection.
- [ ] Implement historical reconstruction from retained bindings, packs, and runs.
- [ ] Implement the localization profile with languages, calendars, currency, formats, and identifier
      types.
- [ ] Implement statutory layouts, mandatory field sets, numbering, and retention references.
- [ ] Implement authority profiles and filing calendars.
- [ ] Implement local extension definitions and values with scope enforcement.
- [ ] Implement pack manifests, compatibility evaluation, staging, activation, suspension, and rollback.
- [ ] Implement conformance profiles, runs, and certification.
- [ ] Implement change impact and simulation.
- [ ] Implement multi-jurisdiction resolution, cross-border handling, and consolidation.
- [ ] Implement evidence export and reconstruction.
- [ ] Implement the reports in §8 and the controls in §9.
- [ ] Implement the configuration parameters in §10 and the degraded modes in §7.7.
- [ ] Recompute the worked examples in §4 and §5 and verify every evidence hash is reproducible.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All RI18n tables use PostgreSQL `NUMERIC` for money, rates,
   percentages, quantities, and durations. No `money`, `real`, `double precision`, `float4`, or
   `float8` column is used for a business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Binding values, profile values, conformance
   metrics, and impact scores use exact decimal arithmetic; binary floating point is not used. JSON
   payloads carry decimals as strings.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
   `RegulatoryVariationPoint`, `StatutoryIdentifierType`, `JurisdictionPackManifest`, and
   `ConformanceProfile` are global reference entities and carry no tenant data.
4. **Immutability.** Activated bindings, layouts, manifests, and conformance runs are immutable; a
   change creates a new version. Evidence is append-only.
5. **Dates.** Stored business dates are ISO 8601 Gregorian dates. Hijri values are presentation and
   are reproduced from the recorded conversion basis.
6. **Time.** Timestamps are stored with time zone and displayed in the tenant's configured zone.
7. **Hashes.** Content and evidence hashes use the configured digest method and are stored as
   lowercase hexadecimal.
8. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, the report reconciliation in §9.4, and a sample historical reconstruction.

---

