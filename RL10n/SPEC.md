---
module_id: RLN
module_name: Regulatory Localization (RL10n)
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [JUR, RIN]
  optional: [CSL, PPL, GNL, ACP, ACR, CSB, FAS, HRS, PYR, PDC, UPR, UEI, ZAT, SRC, VAT, GED, DEP]
provides_to: [RIN, JUR, UPR, SRC, VAT, UEI, ZAT, GED, PYR, ACP, ACR, GNL, HRS, FAS, DEP]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Regulatory Localization (RL10n) — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-08 | ERP Functional Specs project | Initial specification of the regulatory localization capability (RL10n): country-pack catalog and coverage, regulatory change intake and triage, impact assessment, authoring and legal review, translation review, certification, release, deployment, monitoring, retirement, emergency and retroactive change, localization kit, KPIs, and evidence. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Regulatory Localization module (module shorthand **RL10n**, requirement-ID prefix **RLN**) is the
organization's **regulatory localization factory**. It answers one question for every country,
domain, and module combination:

> **How does a regulatory change become a certified, deployable, current country pack — with a known
> owner, legal basis, effective date, test evidence, tenant activation record, and retirement path?**

RI18n defines the extensibility model: the variation points, bindings, profiles, layouts, manifests,
and conformance rules. The jurisdiction registry defines the geography and resolves which pack
applies. The domain modules calculate and file. RL10n owns the **operating model that produces and
maintains the packs**: the country-pack catalog and coverage matrix, the regulatory change intake and
horizon, the impact assessment, the authoring and legal-review workflow, the translation review, the
certification gate, the release and deployment process, the monitoring and expiry controls, and the
evidence that proves all of it happened.

The capability exists because a GCC ERP's regulatory advantage is not the existence of one country
pack. It is the ability to produce the next pack, and the next change to an existing pack, faster and
more reliably than a competitor — without an uncertified pack reaching a customer. RL10n turns
localization from a series of heroic projects into a managed product line with a backlog, a calendar,
a cost, a quality gate, and a service level.

**RL10n is a lifecycle and governance capability, not a calculation module.** It owns pack scope,
change intake, impact, authoring coordination, legal and translation review, certification, release,
deployment, monitoring, and retirement. It does not own the jurisdiction hierarchy, pack resolution,
the variation model, the statutory calculation, the software release pipeline, or legal advice.
§7.1 states the boundary as a contract.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| A new country pack can be planned and delivered predictably | Every pack has an owner, scope, target date, certification plan, and release record; actual lead time is measured against the target. |
| A regulatory change is never missed silently | Every change has a source, a triage decision, an impact assessment, and a delivery or deferral record; the regulatory horizon is reviewed on a fixed cadence. |
| A customer never receives an uncertified pack | Every release references a passed or conditional certification and a RI18n conformance run; activation is blocked otherwise. |
| Legal and translation risk is controlled | Every statutory pack has a recorded legal review and, where text is translated, a recorded translation review. |
| Tenants know what is changing and when | Every activation has a notification, release note, effective date, and rollback path before the change reaches production. |
| Packs stay current | Every pack has a freshness status, an expiry or supersession date, and a monitoring owner; stale packs are reported and actioned. |
| Localization cost is visible and falling | Cost per pack, rework rate, and certification pass rate are measured; the localization kit reduces the marginal cost of the next pack. |
| The lifecycle is audit-ready | Every decision, approval, test, release, activation, and retirement is retained with an actor, timestamp, source, and evidence hash. |

### 1.3 In Scope

1. **Country-pack catalog and ownership.** A catalog of every country pack, its scope, owner, status,
   versions, covered jurisdictions and domains, and target dates.
2. **Coverage matrix.** A country × domain × module view of required, certified, conditional, absent,
   and retired coverage, with the evidence behind each status.
3. **Regulatory horizon and change intake.** A register of published, proposed, and anticipated
   regulatory changes, with source, authority, jurisdiction, publication date, effective date,
   change class, and urgency.
4. **Triage and prioritization.** A repeatable decision on whether, when, and how a change enters the
   localization backlog, including deferral and rejection with reasons.
5. **Impact assessment.** Module, data, tenant, filing, and cost impact of a change, with a severity
   and an effort estimate.
6. **Localization work management.** Work items, owners, dependencies, authoring standards, review
   gates, and status.
7. **Legal review.** A recorded legal opinion, interpretation, conditions, and unresolved ambiguity
   for every statutory pack.
8. **Translation review.** A recorded review of translated statutory text, labels, and notices, with
   the language, reviewer, and evidence.
9. **Testing and certification.** Test scenarios, execution evidence, certification decision,
   conditions, expiry, and revocation.
10. **Release and deployment.** Versioning, release notes, staging, canary, activation, suspension,
    rollback, and tenant notification.
11. **Monitoring and maintenance.** Pack health, usage, error trends, freshness, expiry, authority
    changes, and supersession.
12. **Retirement.** A controlled end of life for a pack, country, or regime, with successor mapping
    and historical evidence.
13. **Emergency and retroactive change.** A fast path with the same evidence gates, and a restatement
    path for changes that apply from a past date.
14. **Localization kit and continuous improvement.** Reusable templates, checklists, test packs, and
    lessons that reduce the cost and risk of the next localization.
15. **KPIs and governance.** Lead time, coverage, certification pass rate, on-time release, pack
    freshness, rework, and cost, with a review cadence.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Variation points, bindings, localization profiles, statutory layouts, authority profiles, local extensions, pack manifests, conformance runs | Owned by RI18n; RL10n consumes their contracts and supplies the content and certification evidence. |
| Jurisdiction hierarchy, aliases, assignments, rule domains, pack registry, pack resolution | Owned by the jurisdiction registry; RL10n registers packs and versions through its contract. |
| Statutory calculations and filings for VAT, payroll, social insurance, EOSB, WPS, e-invoicing, Zakat, corporate tax, withholding tax, excise, customs, depreciation, or documents | Owned by the domain modules; RL10n coordinates their work but does not calculate or file. |
| Business-rule language, script registry, or script execution | Owned by the customization scripting capability. |
| Payroll extension-pack code loading and activation | Owned by the payroll plugin capability; RL10n may coordinate the regulatory content that a payroll plugin supplies. |
| Legal advice, legal opinions, statutory interpretation, and translation production | Provided by legal counsel and accredited translators; RL10n records their decisions and evidence. |
| Software build, test automation, deployment pipelines, and infrastructure | Owned by engineering; RL10n defines the business gates and evidence, not the pipeline. |
| Commercial pricing, licensing, and customer contracts | Owned by commercial functions; RL10n supplies coverage and release information. |
| User interface, database schema, API protocol, or file encoding | Project-wide exclusion. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Regulatory Change Manager** | Owns the horizon, intake, triage, prioritization, and delivery tracking of regulatory changes. |
| **Country Pack Owner** | Owns one or more country packs end to end: scope, content, legal review, certification, release, monitoring, and retirement. |
| **Legal Counsel** | Reviews the legal source, interpretation, mandatory treatment, conditions, and ambiguity for a pack; records the legal opinion. |
| **Module Owner** | Confirms the module impact, provides the variation points and calculation behavior, and supports certification testing. |
| **Localization Analyst** | Prepares content, layouts, field sets, translations, test data, and release notes; maintains the localization kit. |
| **Certification Lead** | Plans and executes the certification suite, records results, and recommends certification or rejection. |
| **Release Manager** | Owns the release calendar, versioning, release notes, deployment sequencing, and rollback plan. |
| **Tenant Activation Manager** | Coordinates tenant notification, staging, canary, activation, and post-activation support. |
| **Customer Support Lead** | Feeds customer issues, activation problems, and field questions into monitoring and the backlog. |
| **Head of Regulatory Compliance** | Approves certifications and high-risk releases; owns the regulatory control environment and the certification independence rule. |
| **Internal Auditor** | Samples the lifecycle, verifies evidence, and tests that no uncertified pack reached production. |
| **External Authority or Advisor** | Publishes the legal source and guidance; may provide informal or formal confirmation that the pack relies on. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **RL10n** | The module shorthand for Regulatory Localization; the requirement-ID prefix is `RLN`. |
| **Country pack** | A governed set of regulatory content, bindings, layouts, authority profiles, and tests for one country or jurisdiction group, released as a versioned unit. |
| **Coverage cell** | One country × domain × module combination in the coverage matrix. |
| **Regulatory change** | A new, amended, or clarified legal or authority requirement that may affect a pack. |
| **Change class** | Routine, emergency, retroactive, new regime, or clarification. |
| **Horizon** | The forward-looking register of published, proposed, and anticipated changes that may affect the product. |
| **Triage** | The decision to accept, defer, reject, or merge a change into the localization backlog. |
| **Impact assessment** | The structured analysis of which modules, packs, tenants, data, and filings a change affects, with severity and effort. |
| **Localization work item** | A unit of authoring, review, testing, or release work with an owner, scope, and acceptance criteria. |
| **Legal review** | The recorded opinion of legal counsel on the source, interpretation, and conditions of a pack. |
| **Translation review** | The recorded review of translated statutory text, labels, or notices by a qualified reviewer. |
| **Certification** | The decision that a pack version is fit for a defined module version and scope, with evidence and conditions. |
| **Release** | A versioned, approved pack made available for deployment. |
| **Deployment** | The staged, canary, or full activation of a release for a tenant or scope. |
| **Activation** | The moment a deployed pack becomes effective for a tenant or scope. |
| **Suspension** | A temporary stop to the use of a pack, with a reason and a remediation path. |
| **Rollback** | The restoration of a prior pack version for a scope, with evidence. |
| **Freshness** | The degree to which a pack reflects the current law and authority guidance for its effective date. |
| **Localization kit** | The reusable templates, checklists, test packs, data fixtures, and lessons used to produce a new pack. |
| **Lead time** | The elapsed time from a change's publication (or intake) to its activation for the first tenant. |
| **On-time release** | A release activated on or before the statutory effective date, or before the committed customer date. |

---

## 2. Domain Model

### 2.1 Owned Entities

RL10n owns the country-pack catalog, regulatory changes and legal sources, impact assessments,
localization work items, translation reviews, pack releases, certifications, deployments, monitoring
records, coverage matrix, regulatory horizon, retirement records, and the localization kit. It does
not own jurisdiction nodes, pack resolution, variation points, bindings, profiles, layouts, or module
calculations.

**Tenancy rule.** Every tenant-scoped entity in this specification carries an immutable `tenant_id`
as the leading component of its primary key and every tenant-scoped unique key, foreign key, and
index. Global reference entities — `CountryPack`, `RegulatoryChange`, `LegalSource`,
`RegulatoryHorizonItem`, and `LocalizationKit` — are explicitly global and are listed in Appendix D.
Their tenant-specific deployment and monitoring records are tenant-scoped. Every money, rate,
percentage, quantity, and duration is an exact decimal equivalent to Java `BigDecimal`, stored as
PostgreSQL `NUMERIC`; binary floating point is not used.

#### 2.1.1 CountryPack

```json
{
  "name": "CountryPack",
  "description": "The catalog record for one country or jurisdiction-group pack, its scope, owner, status, and current version.",
  "identity": ["pack_id"],
  "fields": [
    {"name": "pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_code", "type": "string(60)", "required": true},
    {"name": "title", "type": "string(160)", "required": true},
    {"name": "jurisdiction_codes", "type": "array(string(20))", "required": true},
    {"name": "domain_codes", "type": "array(string(40))", "required": true},
    {"name": "module_codes", "type": "array(string(3))", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "status", "type": "enum(PROPOSED|AUTHORING|IN_REVIEW|CERTIFIED|RELEASED|ACTIVE|MAINTENANCE|SUSPENDED|RETIRED)",
     "required": true},
    {"name": "current_release_id", "type": "ref(PackRelease)", "required": false},
    {"name": "target_first_release", "type": "date", "required": false},
    {"name": "supported_languages", "type": "array(string(5))", "required": true},
    {"name": "regulatory_basis", "type": "string(1000)", "required": true},
    {"name": "last_reviewed_on", "type": "date", "required": false},
    {"name": "next_review_due", "type": "date", "required": false}
  ],
  "invariants": [
    "pack_code is unique",
    "every jurisdiction, domain, and module code exists and is active",
    "an ACTIVE pack names a current release",
    "a RETIRED pack has a retirement record"
  ]
}
```

#### 2.1.2 RegulatoryChange

```json
{
  "name": "RegulatoryChange",
  "description": "A new, amended, clarified, or anticipated regulatory requirement that may affect one or more packs.",
  "identity": ["change_id"],
  "fields": [
    {"name": "change_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "change_ref", "type": "string(60)", "required": true},
    {"name": "title", "type": "string(200)", "required": true},
    {"name": "jurisdiction_codes", "type": "array(string(20))", "required": true},
    {"name": "domain_codes", "type": "array(string(40))", "required": true},
    {"name": "change_class", "type": "enum(ROUTINE|EMERGENCY|RETROACTIVE|NEW_REGIME|CLARIFICATION)",
     "required": true},
    {"name": "publication_date", "type": "date", "required": false},
    {"name": "effective_date", "type": "date", "required": false},
    {"name": "effective_date_basis", "type": "enum(STATED|DERIVED|ASSUMED|UNKNOWN)", "required": true},
    {"name": "urgency", "type": "enum(LOW|MEDIUM|HIGH|CRITICAL)", "required": true},
    {"name": "status", "type": "enum(CAPTURED|TRIAGED|ASSESSED|APPROVED|IN_PROGRESS|DELIVERED|VERIFIED|CLOSED|DEFERRED|REJECTED)",
     "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "summary", "type": "string(2000)", "required": true}
  ],
  "invariants": [
    "change_ref is unique",
    "an ASSUMED effective date has a recorded assumption and review date",
    "a CLOSED change has a delivered pack release or a documented no-change decision",
    "a REJECTED change records the reason and approver"
  ]
}
```

#### 2.1.3 LegalSource

```json
{
  "name": "LegalSource",
  "description": "The authority publication or legal instrument that a change or pack relies on.",
  "identity": ["legal_source_id"],
  "fields": [
    {"name": "legal_source_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "source_type", "type": "enum(LAW|REGULATION|DECISION|CIRCULAR|GUIDANCE|TREATY|COURT_DECISION|OTHER)",
     "required": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "authority_code", "type": "string(40)", "required": true},
    {"name": "reference", "type": "string(200)", "required": true},
    {"name": "title", "type": "string(300)", "required": true},
    {"name": "publication_date", "type": "date", "required": false},
    {"name": "effective_date", "type": "date", "required": false},
    {"name": "language", "type": "string(5)", "required": true},
    {"name": "url", "type": "string(500)", "required": false},
    {"name": "retrieved_on", "type": "date", "required": true},
    {"name": "status", "type": "enum(ACTIVE|SUPERSEDED|REPEALED|UNCERTAIN)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "reference and authority are unique for an ACTIVE source",
    "retrieved_on is not later than the current date",
    "a SUPERSEDED or REPEALED source names its successor when one exists"
  ]
}
```

#### 2.1.4 ImpactAssessment

```json
{
  "name": "ImpactAssessment",
  "description": "The structured assessment of a regulatory change's effect on modules, packs, data, tenants, and filings.",
  "identity": ["tenant_id", "impact_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "impact_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "change_id", "type": "ref(RegulatoryChange)", "required": true},
    {"name": "affected_pack_ids", "type": "array(uuid)", "required": true},
    {"name": "affected_module_codes", "type": "array(string(3))", "required": true},
    {"name": "affected_variation_codes", "type": "array(string(60))", "required": true},
    {"name": "data_migration_required", "type": "bool", "required": true},
    {"name": "tenant_count", "type": "integer", "required": false},
    {"name": "filing_impact", "type": "string(1000)", "required": false},
    {"name": "effort_days", "type": "decimal(8,2)", "required": false},
    {"name": "severity", "type": "enum(LOW|MEDIUM|HIGH|CRITICAL)", "required": true},
    {"name": "status", "type": "enum(DRAFT|REVIEWED|APPROVED|SUPERSEDED)", "required": true},
    {"name": "assessed_by", "type": "string(80)", "required": false},
    {"name": "assessed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "severity CRITICAL requires a legal review reference",
    "data_migration_required implies an effort estimate and a migration plan reference",
    "an APPROVED assessment names the affected packs and modules"
  ]
}
```

#### 2.1.5 LocalizationWorkItem

```json
{
  "name": "LocalizationWorkItem",
  "description": "A unit of localization work: authoring, review, testing, release, or remediation, with an owner and acceptance criteria.",
  "identity": ["tenant_id", "work_item_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "work_item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_id", "type": "ref(CountryPack)", "required": true},
    {"name": "change_id", "type": "ref(RegulatoryChange)", "required": false},
    {"name": "work_type", "type": "enum(AUTHORING|LEGAL_REVIEW|TRANSLATION|TESTING|CERTIFICATION|RELEASE|REMEDIATION|RETIREMENT)",
     "required": true},
    {"name": "title", "type": "string(200)", "required": true},
    {"name": "acceptance_criteria", "type": "string(2000)", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "due_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|READY|IN_PROGRESS|IN_REVIEW|CERTIFIED|RELEASED|CLOSED|BLOCKED|CANCELLED)",
     "required": true},
    {"name": "blocked_reason", "type": "string(500)", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "a CLOSED item has evidence and an acceptance decision",
    "a BLOCKED item has a blocked reason and an owner",
    "a work item belongs to exactly one pack"
  ]
}
```

#### 2.1.6 TranslationReview

```json
{
  "name": "TranslationReview",
  "description": "The recorded review of translated statutory text, labels, or notices for a pack release.",
  "identity": ["tenant_id", "translation_review_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "translation_review_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_id", "type": "ref(CountryPack)", "required": true},
    {"name": "release_id", "type": "ref(PackRelease)", "required": false},
    {"name": "source_language", "type": "string(5)", "required": true},
    {"name": "target_language", "type": "string(5)", "required": true},
    {"name": "content_scope", "type": "string(500)", "required": true},
    {"name": "reviewer_role", "type": "string(80)", "required": true},
    {"name": "review_status", "type": "enum(PENDING|APPROVED|APPROVED_WITH_CHANGES|REJECTED)",
     "required": true},
    {"name": "reviewed_on", "type": "date", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "source_language and target_language differ",
    "an APPROVED review has a reviewer and evidence",
    "a REJECTED review blocks release until a new review is approved"
  ]
}
```

#### 2.1.7 PackRelease

```json
{
  "name": "PackRelease",
  "description": "A versioned, approved pack made available for deployment.",
  "identity": ["release_id"],
  "fields": [
    {"name": "release_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_id", "type": "ref(CountryPack)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "release_notes", "type": "string(4000)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "certification_id", "type": "ref(PackCertification)", "required": true},
    {"name": "manifest_ref", "type": "string(120)", "required": true},
    {"name": "status", "type": "enum(DRAFT|IN_REVIEW|APPROVED|RELEASED|SUPERSEDED|WITHDRAWN)",
     "required": true},
    {"name": "released_on", "type": "date", "required": false},
    {"name": "release_manager", "type": "string(80)", "required": false}
  ],
  "invariants": [
    "pack_id and version are unique",
    "a RELEASED release references a passed or conditional certification",
    "release_notes name every material change and every open condition",
    "an effective window does not overlap a later release for the same pack"
  ]
}
```

#### 2.1.8 PackCertification

```json
{
  "name": "PackCertification",
  "description": "The decision that a pack release is fit for a defined module version and scope, with evidence and conditions.",
  "identity": ["certification_id"],
  "fields": [
    {"name": "certification_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_id", "type": "ref(CountryPack)", "required": true},
    {"name": "pack_version", "type": "string(20)", "required": true},
    {"name": "release_id", "type": "ref(PackRelease)", "required": false,
     "description": "Null until the certified release is created; set when the release is linked."},
    {"name": "conformance_run_ref", "type": "string(120)", "required": false},
    {"name": "module_versions", "type": "array(object(module_code, version))", "required": true},
    {"name": "status", "type": "enum(PLANNED|IN_PROGRESS|PASSED|CONDITIONAL|FAILED|EXPIRED|REVOKED)",
     "required": true},
    {"name": "conditions", "type": "array(object(code, description, owner, expiry))", "required": false},
    {"name": "issued_on", "type": "date", "required": false},
    {"name": "expires_on", "type": "date", "required": false},
    {"name": "certified_by", "type": "string(80)", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "a PASSED or CONDITIONAL certification has pack_id, pack_version, and a RI18n conformance run reference",
    "a CONDITIONAL certification names at least one condition with an owner and expiry",
    "an EXPIRED or REVOKED certification cannot support a new release"
  ]
}
```

#### 2.1.9 PackDeployment

```json
{
  "name": "PackDeployment",
  "description": "The staged, canary, or full activation of a release for a tenant or scope.",
  "identity": ["tenant_id", "deployment_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "deployment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "release_id", "type": "ref(PackRelease)", "required": true},
    {"name": "target_scope_type", "type": "enum(TENANT|LEGAL_ENTITY|BRANCH|LOCATION)", "required": true},
    {"name": "target_scope_ref", "type": "uuid", "required": true},
    {"name": "deployment_mode", "type": "enum(FULL|CANARY|STAGED)", "required": true},
    {"name": "status", "type": "enum(PLANNED|STAGED|CANARY|ACTIVE|SUSPENDED|ROLLED_BACK|RETIRED)",
     "required": true},
    {"name": "planned_activation", "type": "date", "required": true},
    {"name": "activated_on", "type": "date", "required": false},
    {"name": "rollback_release_id", "type": "ref(PackRelease)", "required": false},
    {"name": "notification_ref", "type": "string(120)", "required": false},
    {"name": "activation_evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "an ACTIVE deployment references a RELEASED release",
    "a CANARY deployment names the canary population and the comparison plan",
    "a ROLLED_BACK deployment names the release restored",
    "every deployment has a notification reference before activation"
  ]
}
```

#### 2.1.10 PackMonitoring

```json
{
  "name": "PackMonitoring",
  "description": "The health, usage, freshness, and issue record for an active pack and its deployments.",
  "identity": ["tenant_id", "monitoring_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "monitoring_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_id", "type": "ref(CountryPack)", "required": true},
    {"name": "release_id", "type": "ref(PackRelease)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "usage_count", "type": "integer", "required": false},
    {"name": "error_count", "type": "integer", "required": false},
    {"name": "freshness_status", "type": "enum(CURRENT|DUE_FOR_REVIEW|STALE|SUPERSEDED|UNKNOWN)",
     "required": true},
    {"name": "issues", "type": "array(object(code, severity, description, owner))", "required": false},
    {"name": "next_review_due", "type": "date", "required": false},
    {"name": "status", "type": "enum(OPEN|ACTIONED|CLOSED)", "required": true}
  ],
  "invariants": [
    "period_end is later than period_start",
    "a STALE pack has an action owner and a remediation date",
    "a CLOSED monitoring record has an outcome and evidence"
  ]
}
```

#### 2.1.11 CoverageMatrix

```json
{
  "name": "CoverageMatrix",
  "description": "The country x domain x module view of required, certified, conditional, absent, and retired coverage.",
  "identity": ["tenant_id", "coverage_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "coverage_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "domain_code", "type": "string(40)", "required": true},
    {"name": "module_code", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(REQUIRED|CERTIFIED|CONDITIONAL|ABSENT|RETIRED|NOT_APPLICABLE)",
     "required": true},
    {"name": "pack_id", "type": "ref(CountryPack)", "required": false},
    {"name": "release_id", "type": "ref(PackRelease)", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false},
    {"name": "target_date", "type": "date", "required": false}
  ],
  "invariants": [
    "one row per tenant, as_of_date, country, domain, and module",
    "a CERTIFIED cell references a RELEASED pack and a passed or conditional certification",
    "an ABSENT cell has a target date or a documented no-plan decision"
  ]
}
```

#### 2.1.12 RegulatoryHorizonItem

```json
{
  "name": "RegulatoryHorizonItem",
  "description": "A forward-looking signal of a published, proposed, or anticipated regulatory change that may enter the backlog.",
  "identity": ["horizon_id"],
  "fields": [
    {"name": "horizon_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "domain_code", "type": "string(40)", "required": true},
    {"name": "signal_type", "type": "enum(PUBLISHED|PROPOSED|CONSULTATION|ANTICIPATED|ENFORCEMENT_TREND)",
     "required": true},
    {"name": "title", "type": "string(200)", "required": true},
    {"name": "summary", "type": "string(2000)", "required": true},
    {"name": "expected_date", "type": "date", "required": false},
    {"name": "confidence", "type": "enum(LOW|MEDIUM|HIGH)", "required": true},
    {"name": "source_ref", "type": "string(120)", "required": false},
    {"name": "status", "type": "enum(OPEN|CONVERTED|DISMISSED|MONITORING)", "required": true},
    {"name": "next_review", "type": "date", "required": false}
  ],
  "invariants": [
    "a CONVERTED item references the regulatory change it became",
    "a DISMISSED item records the reason",
    "a HIGH-confidence item has a source reference"
  ]
}
```

#### 2.1.13 RetirementRecord

```json
{
  "name": "RetirementRecord",
  "description": "The controlled end of life of a pack, country, or regime, with successor mapping and retained evidence.",
  "identity": ["retirement_id"],
  "fields": [
    {"name": "retirement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_id", "type": "ref(CountryPack)", "required": true},
    {"name": "release_id", "type": "ref(PackRelease)", "required": false},
    {"name": "successor_pack_id", "type": "ref(CountryPack)", "required": false},
    {"name": "reason", "type": "enum(REGIME_REPLACED|COUNTRY_EXIT|PRODUCT_EXIT|CONSOLIDATION|OTHER)",
     "required": true},
    {"name": "last_live_date", "type": "date", "required": true},
    {"name": "affected_tenant_count", "type": "integer", "required": false},
    {"name": "status", "type": "enum(PROPOSED|APPROVED|EXECUTED|CLOSED)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "last_live_date is not earlier than the latest active deployment",
    "a COUNTRY_EXIT retirement has a successor or a documented archive plan",
    "an EXECUTED retirement preserves historical reconstruction evidence"
  ]
}
```

#### 2.1.14 LocalizationKit

```json
{
  "name": "LocalizationKit",
  "description": "The reusable templates, checklists, test packs, fixtures, and lessons for producing a new country pack.",
  "identity": ["kit_id"],
  "fields": [
    {"name": "kit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "scope", "type": "enum(COUNTRY|DOMAIN|MODULE|CROSS_DOMAIN)", "required": true},
    {"name": "contents", "type": "array(object(content_type, title, reference))", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|DEPRECATED)", "required": true},
    {"name": "last_updated", "type": "date", "required": true}
  ],
  "invariants": [
    "version is unique within the kit scope",
    "an ACTIVE kit has a named owner and a review date",
    "a DEPRECATED kit remains readable for historical projects"
  ]
}
```

### 2.2 External Entity Views

RL10n consumes the following entities from other capabilities. Each view is local, defines the
fields RL10n uses, states freshness, and defines a fallback so RL10n can be built and accepted
without the peer.

#### 2.2.1 Jurisdiction

| Attribute | Value |
|---|---|
| Owner | Jurisdiction registry capability |
| Fields used by RL10n | `jurisdiction_code`, `level`, `path`, `effective_from`, `effective_to`, `status` |
| Freshness | Effective-dated; checked at pack scope approval and release |
| Fallback | A governed country list with the same fields for standalone acceptance |

#### 2.2.2 VariationPoint

| Attribute | Value |
|---|---|
| Owner | Regulatory internationalization capability |
| Fields used by RL10n | `variation_code`, `module_code`, `mandatory`, `binding_type`, `minimum_specificity`, `status` |
| Freshness | At impact assessment and certification |
| Fallback | A manual variation list supplied by the module owner |

#### 2.2.3 PackManifest

| Attribute | Value |
|---|---|
| Owner | Regulatory internationalization capability |
| Fields used by RL10n | `pack_code`, `version`, `jurisdictions`, `domains`, `module_versions`, `content_hash`, `certification_status` |
| Freshness | At release and deployment |
| Fallback | A manual manifest file with the same fields |

#### 2.2.4 ModuleDescriptor

| Attribute | Value |
|---|---|
| Owner | Module owner |
| Fields used by RL10n | `module_code`, `module_version`, `supported_domains`, `variation_points`, `test_suite` |
| Freshness | At impact assessment and certification |
| Fallback | A signed module declaration for standalone acceptance |

#### 2.2.5 Tenant

| Attribute | Value |
|---|---|
| Owner | Tenant administration |
| Fields used by RL10n | `tenant_id`, `operating_jurisdictions`, `languages`, `activation_contacts`, `status` |
| Freshness | On change and before deployment |
| Fallback | A single-tenant fixture with one jurisdiction and one contact |

#### 2.2.6 LegalOpinion

| Attribute | Value |
|---|---|
| Owner | Legal counsel |
| Fields used by RL10n | `opinion_ref`, `jurisdiction`, `subject`, `conclusion`, `conditions`, `issued_on`, `reviewer`, `status` |
| Freshness | At certification and release |
| Fallback | A recorded legal review form signed by counsel |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `CountryPack` → `PackRelease` | one to many | A pack has many releases; at most one is current for a deployment scope and date. |
| `RegulatoryChange` → `ImpactAssessment` | one to many | A change may be assessed several times as scope or law evolves. |
| `RegulatoryChange` → `LocalizationWorkItem` | one to many | A change may create authoring, legal, translation, testing, and release work. |
| `PackRelease` → `PackCertification` | one to one | A release has one current certification; a re-certification supersedes it. |
| `PackRelease` → `PackDeployment` | one to many | A release may be deployed to many tenants and scopes. |
| `PackDeployment` → `PackMonitoring` | one to many | A deployment is monitored over several periods. |
| `CountryPack` → `CoverageMatrix` | one to many | A pack supplies coverage cells across countries, domains, and modules. |
| `RegulatoryHorizonItem` → `RegulatoryChange` | many to one | A horizon signal may convert into one change. |
| `CountryPack` → `RetirementRecord` | one to one | A retirement record covers one pack or release. |
| `LocalizationKit` → `CountryPack` | many to many | A kit supports many packs; a pack may use several kit components. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 Country Pack Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Propose | Jurisdictions, domains, and owner identified | `PROPOSED` | Added to the roadmap |
| `PROPOSED` | Start authoring | Scope approved; kit selected | `AUTHORING` | Work items created |
| `AUTHORING` | Submit | Content complete; legal review requested | `IN_REVIEW` | Review gates opened |
| `IN_REVIEW` | Certify | Legal and translation reviews approved; certification passed | `CERTIFIED` | Release may be prepared |
| `CERTIFIED` | Release | Release notes approved; manifest validated | `RELEASED` | Available for deployment |
| `RELEASED` | Activate first tenant | Deployment and notification complete | `ACTIVE` | Coverage matrix updates |
| `ACTIVE` | Enter maintenance | Next review date set | `MAINTENANCE` | Monitoring continues |
| `ACTIVE` or `MAINTENANCE` | Suspend | Legal or operational direction | `SUSPENDED` | Deployments suspended; tenants notified |
| `SUSPENDED` | Reactivate | Cause resolved; re-certification if needed | `ACTIVE` | Deployments resume |
| `ACTIVE` or `MAINTENANCE` | Retire | Retirement record approved; successor or archive plan | `RETIRED` | Evidence retained; no new deployment |

#### 2.4.2 Regulatory Change Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Capture | Source and jurisdiction known | `CAPTURED` | Horizon or backlog entry |
| `CAPTURED` | Triage | Impact and urgency assessed | `TRIAGED` | Accept, defer, or reject decision |
| `TRIAGED` | Assess | Affected packs and modules identified | `ASSESSED` | Effort and severity recorded |
| `ASSESSED` | Approve | Owner and legal review for high severity | `APPROVED` | Work authorized |
| `APPROVED` | Start work | Work item created | `IN_PROGRESS` | Delivery tracked |
| `IN_PROGRESS` | Deliver | Release activated for the first tenant | `DELIVERED` | Activation evidence linked |
| `DELIVERED` | Verify | First-period results checked | `VERIFIED` | Post-implementation review |
| `VERIFIED` | Close | Evidence complete | `CLOSED` | Lessons recorded |
| `CAPTURED` or `TRIAGED` | Defer | Not now, with a review date | `DEFERRED` | Horizon item remains monitored |
| `CAPTURED` or `TRIAGED` | Reject | Out of scope or no change required | `REJECTED` | Reason and approver recorded |

#### 2.4.3 Localization Work Item Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Pack and work type identified | `DRAFT` | None |
| `DRAFT` | Ready | Acceptance criteria complete; owner assigned | `READY` | Available to start |
| `READY` | Start | Capacity and dependency check | `IN_PROGRESS` | Status visible to the pack owner |
| `IN_PROGRESS` | Submit | Work complete; evidence attached | `IN_REVIEW` | Reviewer assigned |
| `IN_REVIEW` | Accept | Acceptance criteria met | `CERTIFIED` | Feeds certification |
| `IN_REVIEW` | Reject | Criteria not met | `IN_PROGRESS` | Rework required |
| `CERTIFIED` | Release | Release gate passed | `RELEASED` | Linked to the release |
| `RELEASED` | Close | Evidence and lessons recorded | `CLOSED` | None |
| `READY` or `IN_PROGRESS` | Block | Dependency or decision missing | `BLOCKED` | Reason and owner recorded |
| any | Cancel | Work no longer required | `CANCELLED` | Reason recorded |

#### 2.4.4 Pack Release Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Pack and version identified | `DRAFT` | Release notes started |
| `DRAFT` | Submit | Content and certification evidence attached | `IN_REVIEW` | Release review |
| `IN_REVIEW` | Approve | Release manager and legal approval | `APPROVED` | Scheduled for release |
| `APPROVED` | Release | Manifest validated; notification prepared | `RELEASED` | Available for deployment |
| `RELEASED` | Supersede | A newer release is activated | `SUPERSEDED` | Historical evidence retained |
| `DRAFT` or `IN_REVIEW` | Withdraw | Release cancelled | `WITHDRAWN` | Reason recorded |

#### 2.4.5 Pack Deployment Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Plan | Release RELEASED; tenant scope confirmed | `PLANNED` | Notification scheduled |
| `PLANNED` | Stage | Test environment ready; rollback release identified | `STAGED` | Pre-activation checks |
| `STAGED` | Canary | Canary population selected; comparison plan ready | `CANARY` | Limited activation |
| `CANARY` | Activate | Canary results acceptable | `ACTIVE` | Full scope activation |
| `STAGED` | Activate | No canary required; checks passed | `ACTIVE` | Full scope activation |
| `ACTIVE` | Suspend | Defect, legal direction, or authority issue | `SUSPENDED` | Tenants notified; remediation opened |
| `ACTIVE` or `SUSPENDED` | Roll back | Rollback approved; prior release available | `ROLLED_BACK` | Prior release restored |
| `ACTIVE` | Retire | Pack retired | `RETIRED` | Evidence retained |

#### 2.4.6 Pack Certification Lifecycle

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Plan | Release candidate and module versions identified | `PLANNED` | Test plan created |
| `PLANNED` | Start | Test environment and data ready | `IN_PROGRESS` | Results captured |
| `IN_PROGRESS` | Pass | All required cases pass and legal/translation reviews are approved | `PASSED` | Release may proceed |
| `IN_PROGRESS` | Conditional | Only approved conditions remain | `CONDITIONAL` | Release may proceed with conditions |
| `IN_PROGRESS` | Fail | A required case fails or a review is rejected | `FAILED` | Release blocked |
| `PASSED` or `CONDITIONAL` | Expire | Expiry date reached | `EXPIRED` | New certification required |
| `PASSED` or `CONDITIONAL` | Revoke | Legal or quality issue | `REVOKED` | Deployments suspended |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| RLN-INV-001 | Every country pack has one accountable owner and a defined jurisdiction, domain, and module scope. |
| RLN-INV-002 | Every regulatory change has a legal source or a recorded assumption, and every accepted change has an impact assessment. |
| RLN-INV-003 | No pack release without a passed or conditional certification, a legal review, and a translation review where statutory text is translated. |
| RLN-INV-004 | No pack activation without a RI18n conformance run and a released manifest. |
| RLN-INV-005 | Every deployment has a notification, an effective date, and a rollback release before activation. |
| RLN-INV-006 | A conditional certification names every condition with an owner and an expiry. |
| RLN-INV-007 | A retroactive change has a restatement plan and a post-implementation review. |
| RLN-INV-008 | An emergency change follows the same evidence gates and has a post-implementation review within the configured window. |
| RLN-INV-009 | The coverage matrix is derived from certified packs and is never manually marked certified without evidence. |
| RLN-INV-010 | A pack, release, certification, deployment, or monitoring record is never edited after it is used for an activation; a new version is created. |
| RLN-INV-011 | Every tenant-scoped record begins its primary key with `tenant_id`; global reference entities are explicitly listed and never carry tenant data. |
| RLN-INV-012 | Monetary and effort values are exact decimals stored as `NUMERIC`; no binary floating point is used. |
| RLN-INV-013 | A retired pack remains reconstructable; retirement never deletes the evidence needed for historical results. |
| RLN-INV-014 | Every KPI is computed from lifecycle records, not from manually entered summary values. |
| RLN-INV-015 | The lifecycle is auditable end to end: change → impact → work → review → certification → release → deployment → monitoring → retirement. |

---

## 3. Functional Requirements

Requirements use MoSCoW priority. Every requirement has one business decision, one primary actor,
and testable acceptance criteria. A requirement that depends on a peer names the local contract in
§7 and the fallback in §7.7.

### 3.1 Catalog and Coverage

#### RLN-FR-001 — Maintain a country-pack catalog

- **Priority:** Must
- **Actors:** Country Pack Owner, Regulatory Change Manager
- **Statement:** The module shall maintain a catalog of every country pack with its code, title,
  jurisdictions, domains, modules, owner, status, current release, supported languages, regulatory
  basis, and next review date.
- **Preconditions:** The jurisdiction and module scope exist.
- **Trigger:** A new market, a new regime, or a pack ownership change.
- **Outcome:** A `CountryPack` in `PROPOSED` or later with a named owner and scope.
- **Rules:** RLN-BR-001, RLN-BR-002
- **Acceptance criteria:**
  1. Given a new Oman payroll pack, when created, then it records the owner, jurisdictions, domains,
     modules, and regulatory basis.
  2. Given a pack with no owner, when saved, then the module rejects it with RLN-E-002.
  3. Given a duplicate pack code, when saved, then the module rejects it with RLN-E-001.

#### RLN-FR-002 — Maintain a coverage matrix

- **Priority:** Must
- **Actors:** Regulatory Change Manager, Country Pack Owner
- **Statement:** The module shall maintain a country × domain × module coverage matrix with required,
  certified, conditional, absent, retired, and not-applicable statuses, each derived from a certified
  pack release or a documented no-plan decision.
- **Preconditions:** The target countries, domains, and modules are configured.
- **Trigger:** A coverage review, a release, or a retirement.
- **Outcome:** A dated `CoverageMatrix` with evidence for every cell.
- **Rules:** RLN-BR-012, RLN-BR-019
- **Acceptance criteria:**
  1. Given a certified Oman Fawtara pack, when the matrix is refreshed, then the Oman × e-invoicing
     × ACR cell is `CERTIFIED` with the release and certification references.
  2. Given a cell with no pack and no decision, when refreshed, then the cell is `ABSENT` and appears
     in the gap report.
  3. Given a manual attempt to mark a cell `CERTIFIED` without a release, when saved, then the module
     rejects it with RLN-E-020.

#### RLN-FR-003 — Publish a localization roadmap

- **Priority:** Should
- **Actors:** Regulatory Change Manager, Product Management
- **Statement:** The module shall publish a roadmap of planned packs, major changes, target dates, and
  dependencies, with a confidence level and a review date for each item.
- **Preconditions:** The catalog and backlog exist.
- **Trigger:** Quarterly planning or a material change.
- **Outcome:** A roadmap view with commitments, dependencies, and confidence.
- **Rules:** RLN-BR-001, RLN-BR-020
- **Acceptance criteria:**
  1. Given three planned packs, when the roadmap is published, then each has an owner, target date,
     and confidence.
  2. Given a dependency on a module release, when the module date slips, then the roadmap shows the
     dependency and the affected pack.
  3. Given a committed date that has passed, when the roadmap is reviewed, then the item is marked
     late with a reason.

#### RLN-FR-004 — Define pack scope and ownership

- **Priority:** Must
- **Actors:** Country Pack Owner, Regulatory Change Manager
- **Statement:** The module shall define each pack's jurisdiction coverage, domain coverage, module
  coverage, supported languages, legal basis, dependencies, and accountable owner before authoring
  starts.
- **Preconditions:** The pack is proposed.
- **Trigger:** Pack creation or a scope change.
- **Outcome:** An approved scope that can be compared with the coverage matrix and the pack manifest.
- **Rules:** RLN-BR-001, RLN-BR-002
- **Acceptance criteria:**
  1. Given a pack that covers VAT but not e-invoicing, when scoped, then the excluded domain is
     recorded with a reason.
  2. Given a scope change, when approved, then the coverage matrix and roadmap are updated.
  3. Given a pack with no legal basis, when submitted for authoring, then the module rejects it with
     RLN-E-004.

### 3.2 Change Intake and Triage

#### RLN-FR-005 — Capture a regulatory change

- **Priority:** Must
- **Actors:** Regulatory Change Manager, Country Pack Owner
- **Statement:** The module shall capture a regulatory change with its title, jurisdictions, domains,
  class, source, publication date, effective date and basis, urgency, summary, and owner.
- **Preconditions:** The jurisdiction and domain are known.
- **Trigger:** A new law, regulation, decision, circular, guidance, treaty, or court decision.
- **Outcome:** A `RegulatoryChange` in `CAPTURED` with a unique reference.
- **Rules:** RLN-BR-002, RLN-BR-021
- **Acceptance criteria:**
  1. Given an Omani Fawtara decision, when captured, then the change records the source, effective
     date, jurisdiction, and e-invoicing domain.
  2. Given a change with an unknown effective date, when captured, then the basis is `UNKNOWN` and an
     assumption and review date are required.
  3. Given a duplicate change reference, when saved, then the module rejects it with RLN-E-003.

#### RLN-FR-006 — Link a legal source

- **Priority:** Must
- **Actors:** Regulatory Change Manager, Legal Counsel
- **Statement:** The module shall link every change and pack to one or more legal sources with the
  authority, reference, title, publication date, effective date, language, retrieval date, and status.
- **Preconditions:** The change or pack exists.
- **Trigger:** Change capture, legal review, or source update.
- **Outcome:** A `LegalSource` in `ACTIVE` or `UNCERTAIN` and a traceable link.
- **Rules:** RLN-BR-021
- **Acceptance criteria:**
  1. Given an official authority page, when linked, then the source records the authority, reference,
     retrieval date, and URL.
  2. Given a secondary summary used because the official page is unavailable, when linked, then the
     source is marked secondary and the limitation is recorded.
  3. Given a repealed source, when updated, then the change is flagged for re-assessment.

#### RLN-FR-007 — Classify a regulatory change

- **Priority:** Must
- **Actors:** Regulatory Change Manager
- **Statement:** The module shall classify a change as routine, emergency, retroactive, new regime, or
  clarification, and shall apply the corresponding process, approval, and service-level path.
- **Preconditions:** The change is captured.
- **Trigger:** Triage.
- **Outcome:** A change class that determines the workflow and the evidence gate.
- **Rules:** RLN-BR-004, RLN-BR-005
- **Acceptance criteria:**
  1. Given a change with a past effective date, when classified, then it is `RETROACTIVE` and a
     restatement plan is required.
  2. Given a change that must be delivered within days, when classified as `EMERGENCY`, then an
     executive sponsor and a post-implementation review are required.
  3. Given a clarification with no behavior change, when classified, then it is `CLARIFICATION` and
     follows the documentation path.

#### RLN-FR-008 — Triage a regulatory change

- **Priority:** Must
- **Actors:** Regulatory Change Manager, Country Pack Owner
- **Statement:** The module shall triage a change to accept, defer, reject, or merge it into an
  existing change, record the decision, the reason, the impact and urgency, and the next review date.
- **Preconditions:** The change is captured and classified.
- **Trigger:** Weekly or event-driven triage.
- **Outcome:** A `TRIAGED` change and a decision record.
- **Rules:** RLN-BR-003, RLN-BR-004
- **Acceptance criteria:**
  1. Given an accepted change, when triaged, then an impact assessment is required before authoring.
  2. Given a deferred change, when triaged, then a review date is recorded and the item remains on the
     horizon.
  3. Given a rejection, when saved, then the reason and approver are recorded and the change is closed.

#### RLN-FR-009 — Maintain a regulatory horizon

- **Priority:** Must
- **Actors:** Regulatory Change Manager
- **Statement:** The module shall maintain a forward-looking horizon of published, proposed,
  consultation, anticipated, and enforcement-trend signals, with jurisdiction, domain, expected date,
  confidence, source, and next review.
- **Preconditions:** The jurisdiction and domain catalogue exist.
- **Trigger:** Scheduled horizon review or a new signal.
- **Outcome:** A `RegulatoryHorizonItem` in `OPEN`, `MONITORING`, `CONVERTED`, or `DISMISSED`.
- **Rules:** RLN-BR-020
- **Acceptance criteria:**
  1. Given a consultation paper, when added, then it is `CONSULTATION` with a review date.
  2. Given a signal that becomes a formal change, when converted, then the horizon item links to the
     change and is marked `CONVERTED`.
  3. Given a signal reviewed and dismissed, when closed, then the reason is recorded.

#### RLN-FR-010 — Defer or reject a change with reason

- **Priority:** Must
- **Actors:** Regulatory Change Manager, Country Pack Owner
- **Statement:** The module shall defer or reject a change only with a recorded reason, an approver,
  the affected customers or jurisdictions, and, for a deferral, a review date and a risk acceptance.
- **Preconditions:** The change is triaged or assessed.
- **Trigger:** Capacity, scope, or no-change decision.
- **Outcome:** A `DEFERRED` or `REJECTED` change with evidence.
- **Rules:** RLN-BR-003, RLN-BR-030
- **Acceptance criteria:**
  1. Given a deferral, when approved, then a review date and a risk owner are recorded.
  2. Given a rejection, when approved, then the legal basis for no change is recorded.
  3. Given a deferred change whose review date passes, when the backlog is reviewed, then the item is
     escalated.

### 3.3 Impact Assessment

#### RLN-FR-011 — Assess module impact

- **Priority:** Must
- **Actors:** Country Pack Owner, Module Owner
- **Statement:** The module shall assess which module versions, variation points, calculations,
  filings, and interfaces a change affects, and shall record the evidence for each affected module.
- **Preconditions:** The change is accepted for assessment.
- **Trigger:** Triage or planning.
- **Outcome:** An `ImpactAssessment` with affected modules and variation points.
- **Rules:** RLN-BR-003
- **Acceptance criteria:**
  1. Given a GOSI rate change, when assessed, then `PYR` and `SRC` are identified with the affected
     variation points.
  2. Given a change that affects no module, when assessed, then the result is `NO_MODULE_IMPACT` with
     a reason.
  3. Given a change that affects a module not covered by the pack, when assessed, then the gap is
     recorded and routed to the roadmap.

#### RLN-FR-012 — Assess data and migration impact

- **Priority:** Must
- **Actors:** Country Pack Owner, Module Owner
- **Statement:** The module shall assess whether a change requires data migration, historical
  restatement, new reference data, or a configuration change, and shall record the migration and
  rollback approach.
- **Preconditions:** Module impact is known.
- **Trigger:** Impact assessment.
- **Outcome:** A data-impact record with migration required, effort, and rollback.
- **Rules:** RLN-BR-006
- **Acceptance criteria:**
  1. Given a change that adds a mandatory identifier, when assessed, then data migration is required
     and a backfill plan is recorded.
  2. Given a presentation-only change, when assessed, then no migration is required and the basis is
     recorded.
  3. Given a migration that cannot be rolled back, when assessed, then the risk is escalated for
     approval.

#### RLN-FR-013 — Assess tenant and customer impact

- **Priority:** Must
- **Actors:** Country Pack Owner, Tenant Activation Manager
- **Statement:** The module shall assess which tenants, legal entities, countries, and customer
  commitments a change affects, including contractual dates, notices, and support impact.
- **Preconditions:** The tenant footprint and deployments are known.
- **Trigger:** Impact assessment.
- **Outcome:** A tenant-impact record with counts, named commitments, and notification needs.
- **Rules:** RLN-BR-014, RLN-BR-018
- **Acceptance criteria:**
  1. Given 40 tenants in Oman, when assessed, then the tenant count and the contractual dates are
     recorded.
  2. Given a customer-specific commitment earlier than the statutory date, when assessed, then the
     earlier date drives the plan.
  3. Given a tenant with a suspended deployment, when assessed, then the tenant is excluded from the
     activation count and flagged for remediation.

#### RLN-FR-014 — Estimate effort and cost

- **Priority:** Should
- **Actors:** Country Pack Owner, Regulatory Change Manager
- **Statement:** The module shall estimate effort, cost, and elapsed time for a change, compare it with
  the localization kit baseline, and record the assumptions and confidence.
- **Preconditions:** Impact is assessed.
- **Trigger:** Planning and prioritization.
- **Outcome:** An effort and cost estimate with a confidence level.
- **Rules:** RLN-BR-019
- **Acceptance criteria:**
  1. Given a routine rate change, when estimated, then effort is within the kit's baseline range or
     the variance is explained.
  2. Given a new regime, when estimated, then the estimate includes authoring, legal, translation,
     testing, release, and support.
  3. Given an estimate with low confidence, when approved, then a contingency is recorded.

### 3.4 Authoring and Review

#### RLN-FR-015 — Create a localization work item

- **Priority:** Must
- **Actors:** Country Pack Owner, Regulatory Change Manager
- **Statement:** The module shall create a work item for each authoring, legal, translation, testing,
  certification, release, remediation, or retirement activity, with an owner, due date, acceptance
  criteria, and dependencies.
- **Preconditions:** The change is approved or the pack is in maintenance.
- **Trigger:** Planning or a defect.
- **Outcome:** A `LocalizationWorkItem` in `DRAFT` or `READY`.
- **Rules:** RLN-BR-003
- **Acceptance criteria:**
  1. Given an approved change, when work is planned, then at least one authoring item and one review
     item are created.
  2. Given a work item without acceptance criteria, when saved, then the module rejects it with
     RLN-E-010.
  3. Given a blocked item, when saved, then the blocked reason and owner are recorded.

#### RLN-FR-016 — Author pack content to standard

- **Priority:** Must
- **Actors:** Localization Analyst, Country Pack Owner
- **Statement:** The module shall require pack content to follow the localization content standard:
  variation coverage, source references, effective dates, binding values, layouts, authority profiles,
  test data, and release notes.
- **Preconditions:** The work item is `READY`.
- **Trigger:** Authoring.
- **Outcome:** Content ready for review, with a completeness checklist.
- **Rules:** RLN-BR-007, RLN-BR-013
- **Acceptance criteria:**
  1. Given a pack with an unbound mandatory variation, when content review runs, then the pack is
     incomplete and cannot proceed to certification.
  2. Given a content item without a source reference, when reviewed, then it is rejected.
  3. Given a content change, when submitted, then the release notes draft is updated.

#### RLN-FR-017 — Review statutory text and translation

- **Priority:** Must
- **Actors:** Localization Analyst, Legal Counsel, qualified reviewer
- **Statement:** The module shall require a translation review for every translated statutory text,
  label, notice, or layout, with the source and target language, scope, reviewer, decision, and
  evidence.
- **Preconditions:** Translated content exists.
- **Trigger:** Authoring or a translation change.
- **Outcome:** A `TranslationReview` in `APPROVED`, `APPROVED_WITH_CHANGES`, or `REJECTED`.
- **Rules:** RLN-BR-022
- **Acceptance criteria:**
  1. Given an Arabic and English tax invoice layout, when reviewed, then both languages have an
     approved review.
  2. Given a rejected translation, when saved, then the release is blocked with RLN-E-011.
  3. Given a change to one language, when reviewed, then the other language is checked for
     consistency and the result is recorded.

#### RLN-FR-018 — Obtain legal review

- **Priority:** Must
- **Actors:** Legal Counsel, Country Pack Owner
- **Statement:** The module shall obtain and record a legal review for every statutory pack and every
  material change, including the source, interpretation, mandatory treatment, conditions, limitations,
  and reviewer.
- **Preconditions:** The pack content and source are ready.
- **Trigger:** Certification or a material change.
- **Outcome:** A recorded legal opinion linked to the pack and change.
- **Rules:** RLN-BR-007, RLN-BR-021
- **Acceptance criteria:**
  1. Given a new pack, when certification is requested, then a legal review is required.
  2. Given a legal review with a condition, when recorded, then the condition flows to certification
     and release notes.
  3. Given a legal review older than the configured validity, when release is attempted, then the
     module blocks it with RLN-E-012.

#### RLN-FR-019 — Handle legal ambiguity and conditions

- **Priority:** Must
- **Actors:** Legal Counsel, Country Pack Owner
- **Statement:** The module shall record legal ambiguity, the chosen interpretation, the basis, the
  conditions, the residual risk, and the review date, and shall not present an ambiguous rule as
  settled law.
- **Preconditions:** The legal review identifies ambiguity.
- **Trigger:** Legal review.
- **Outcome:** An ambiguity record that flows to certification conditions and release notes.
- **Rules:** RLN-BR-007, RLN-BR-011
- **Acceptance criteria:**
  1. Given an ambiguous rule, when the pack is certified, then the ambiguity is disclosed in the
     release notes.
  2. Given a condition that expires, when the expiry is reached, then the pack is flagged for review.
  3. Given a court decision that resolves the ambiguity, when recorded, then the change is linked and
     the pack is re-assessed.

### 3.5 Testing and Certification

#### RLN-FR-020 — Define certification test scenarios

- **Priority:** Must
- **Actors:** Certification Lead, Module Owner
- **Statement:** The module shall define certification test scenarios that cover every mandatory
  variation, every statutory layout, every authority profile, every identifier rule, and the adverse
  cases (missing data, expired document, rejected filing, retroactive change).
- **Preconditions:** The pack content is ready for testing.
- **Trigger:** Certification planning.
- **Outcome:** A test plan with traceability to variation points and acceptance criteria.
- **Rules:** RLN-BR-023
- **Acceptance criteria:**
  1. Given 12 mandatory variations, when the test plan is reviewed, then each has at least one
     positive and one adverse case.
  2. Given a new statutory layout, when the plan is reviewed, then the mandatory field set is tested
     for completeness and language.
  3. Given a test plan without adverse cases, when submitted, then the certification lead rejects it.


#### RLN-FR-021 — Execute certification tests

- **Priority:** Must
- **Actors:** Certification Lead, Module Owner
- **Statement:** The module shall execute the certification test plan for a pack release and module
  version, capture each result with evidence, and produce a pass, fail, or conditional outcome bound
  to the exact versions tested.
- **Preconditions:** The test plan is approved; the environment and data are ready.
- **Trigger:** Certification.
- **Outcome:** Test results, a certification recommendation, and an evidence hash.
- **Rules:** RLN-BR-023, RLN-BR-008
- **Acceptance criteria:**
  1. Given all required cases pass and the legal and translation reviews are approved, when the run
     completes, then the recommendation is `PASSED`.
  2. Given a failed required case, when the run completes, then the recommendation is `FAILED` and the
     release is blocked.
  3. Given a conditional case with an approved condition, when the run completes, then the
     recommendation is `CONDITIONAL` and the condition is recorded.

#### RLN-FR-022 — Certify a pack release

- **Priority:** Must
- **Actors:** Certification Lead, Legal Counsel
- **Statement:** The module shall certify a pack release only when the test outcome passes or is
  conditional, the legal review is approved, the translation review is approved where required, and
  every condition has an owner and an expiry.
- **Preconditions:** The test run, legal review, and translation review are complete.
- **Trigger:** Release candidate.
- **Outcome:** A `PackCertification` in `PASSED` or `CONDITIONAL`.
- **Rules:** RLN-BR-007, RLN-BR-008, RLN-BR-011
- **Acceptance criteria:**
  1. Given a passed run but no legal review, when certification is requested, then the module blocks
     it with RLN-E-012.
  2. Given a conditional certification, when issued, then every condition has an owner and an expiry.
  3. Given a certification by the same person who authored the pack, when submitted, then the module
     rejects it with RLN-E-014.

#### RLN-FR-023 — Record certification evidence

- **Priority:** Must
- **Actors:** Certification Lead, Internal Auditor
- **Statement:** The module shall record the certification decision, module versions, test results,
  legal and translation references, conditions, expiry, approver, and evidence hash, and shall make
  the evidence retrievable for audit.
- **Preconditions:** Certification is complete.
- **Trigger:** Certification or audit.
- **Outcome:** An immutable certification record with a complete evidence index.
- **Rules:** RLN-BR-017
- **Acceptance criteria:**
  1. Given a certification, when the evidence is requested, then the test results, legal review, and
     translation review are returned.
  2. Given a missing evidence reference, when the certification is issued, then the module rejects it
     with RLN-E-023.
  3. Given a certification expiry, when the expiry is reached, then the record is marked `EXPIRED` and
     the release is flagged.

### 3.6 Release and Deployment

#### RLN-FR-024 — Version and release a pack

- **Priority:** Must
- **Actors:** Release Manager, Country Pack Owner
- **Statement:** The module shall version a pack release with semantic versioning, an effective
  window, release notes, a certification reference, a manifest reference, and an immutable released
  record.
- **Preconditions:** Certification is passed or conditional.
- **Trigger:** Release approval.
- **Outcome:** A `PackRelease` in `RELEASED` with a unique version and effective window.
- **Rules:** RLN-BR-013, RLN-BR-025
- **Acceptance criteria:**
  1. Given a certified release, when released, then the version, effective window, and manifest
     reference are recorded.
  2. Given a duplicate version for the same pack, when released, then the module rejects it with
     RLN-E-030.
  3. Given a release without release notes, when submitted, then the module rejects it with RLN-E-016.

#### RLN-FR-025 — Publish release notes and impact

- **Priority:** Must
- **Actors:** Release Manager, Tenant Activation Manager
- **Statement:** The module shall publish release notes that name every material change, affected
  jurisdiction and module, effective date, tenant action required, known limitations, conditions, and
  rollback path.
- **Preconditions:** The release is approved.
- **Trigger:** Release.
- **Outcome:** Release notes linked to the release and to every affected tenant notification.
- **Rules:** RLN-BR-013
- **Acceptance criteria:**
  1. Given a rate change, when release notes are published, then the old and new values and the
     effective date are stated.
  2. Given a conditional certification, when notes are published, then the condition and its expiry
     are disclosed.
  3. Given a tenant action, when notes are published, then the owner and deadline are stated.

#### RLN-FR-026 — Stage a deployment

- **Priority:** Must
- **Actors:** Tenant Activation Manager, Release Manager
- **Statement:** The module shall stage a release for a tenant or scope, run pre-activation checks,
  confirm the rollback release, and record the notification and evidence before activation.
- **Preconditions:** The release is `RELEASED`; the tenant scope is confirmed.
- **Trigger:** Deployment planning.
- **Outcome:** A `PackDeployment` in `STAGED` with checks and a rollback reference.
- **Rules:** RLN-BR-010, RLN-BR-018
- **Acceptance criteria:**
  1. Given a staged deployment, when pre-activation checks run, then the RI18n conformance, tenant
     scope, and rollback release are verified.
  2. Given a missing rollback release, when staging, then the module rejects it with RLN-E-019.
  3. Given a tenant that has not been notified, when activation is requested, then the module blocks
     it with RLN-E-018.

#### RLN-FR-027 — Activate, suspend, and roll back a deployment

- **Priority:** Must
- **Actors:** Tenant Activation Manager, Release Manager, Country Pack Owner
- **Statement:** The module shall activate a staged deployment on its planned date, support canary
  activation, suspend a deployment on a defect or legal direction, and roll back to the prior release
  with evidence.
- **Preconditions:** The deployment is `STAGED` or `CANARY`.
- **Trigger:** Activation date, canary result, defect, or legal direction.
- **Outcome:** A deployment state change with actor, reason, timestamp, and evidence.
- **Rules:** RLN-BR-009, RLN-BR-010, RLN-BR-026
- **Acceptance criteria:**
  1. Given a passed canary, when full activation runs, then the deployment is `ACTIVE` and the
     activation evidence is recorded.
  2. Given a defect after activation, when suspended, then tenants are notified and a remediation
     work item is opened.
  3. Given a rollback, when completed, then the prior release is active and the rolled-back release
     remains reconstructable.

#### RLN-FR-028 — Notify tenants

- **Priority:** Must
- **Actors:** Tenant Activation Manager, Customer Support Lead
- **Statement:** The module shall notify affected tenants before activation with the release, effective
  date, changes, required actions, support contact, and rollback plan, and shall record delivery and
  acknowledgement.
- **Preconditions:** The release and deployment are planned.
- **Trigger:** Deployment planning or a material change.
- **Outcome:** A notification record with the audience, channel, date, content reference, and
  acknowledgement.
- **Rules:** RLN-BR-014, RLN-BR-018
- **Acceptance criteria:**
  1. Given a deployment planned for 2027-04-01, when notification runs at the configured lead time,
     then the tenant receives the release, date, and actions.
  2. Given no acknowledgement by the deadline, when activation is requested, then the module warns
     and requires an explicit override with evidence.
  3. Given a suspension, when notified, then the tenant receives the reason, impact, and remediation
     path.

### 3.7 Monitoring and Maintenance

#### RLN-FR-029 — Monitor pack health and usage

- **Priority:** Must
- **Actors:** Country Pack Owner, Customer Support Lead
- **Statement:** The module shall monitor each active pack's usage, errors, support issues, freshness,
  and next review date, and shall create an action when the pack is stale, error-prone, or due for
  review.
- **Preconditions:** The pack is active.
- **Trigger:** Continuous monitoring or a support issue.
- **Outcome:** A `PackMonitoring` record with health status and actions.
- **Rules:** RLN-BR-015, RLN-BR-019
- **Acceptance criteria:**
  1. Given a pack with no review for the configured period, when monitoring runs, then the freshness
     status is `DUE_FOR_REVIEW` and an action is created.
  2. Given a spike in errors, when monitoring runs, then the issue is recorded and the pack owner is
     notified.
  3. Given a closed action, when verified, then the monitoring record is updated with evidence.

#### RLN-FR-030 — Monitor the regulatory horizon

- **Priority:** Must
- **Actors:** Regulatory Change Manager
- **Statement:** The module shall review the regulatory horizon on a fixed cadence, update expected
  dates and confidence, convert signals into changes when appropriate, and dismiss signals with a
  reason.
- **Preconditions:** The horizon exists.
- **Trigger:** Scheduled review or a material signal.
- **Outcome:** An updated horizon with conversions, dismissals, and review dates.
- **Rules:** RLN-BR-020
- **Acceptance criteria:**
  1. Given a quarterly review, when completed, then every open item has an updated review date.
  2. Given a signal that became law, when converted, then a change is created and linked.
  3. Given an overdue review, when the dashboard runs, then the item is flagged with RLN-E-026.

#### RLN-FR-031 — Manage expiry and supersession

- **Priority:** Must
- **Actors:** Country Pack Owner, Release Manager
- **Statement:** The module shall track release, certification, and deployment expiry; flag a pack
  whose certification or legal review expires; and manage supersession by a newer release without
  losing historical evidence.
- **Preconditions:** The pack is active.
- **Trigger:** Expiry date, new release, or monitoring.
- **Outcome:** An expiry action, supersession record, and updated coverage.
- **Rules:** RLN-BR-015, RLN-BR-025
- **Acceptance criteria:**
  1. Given a certification expiring in 30 days, when the dashboard runs, then the pack is flagged
     with the expiry date and owner.
  2. Given a new release, when activated, then the prior release is `SUPERSEDED` and remains readable.
  3. Given an expired certification, when a new deployment is requested, then the module blocks it
     with RLN-E-031.

#### RLN-FR-032 — Retire a pack, country, or regime

- **Priority:** Must
- **Actors:** Country Pack Owner, Regulatory Change Manager, Internal Auditor
- **Statement:** The module shall retire a pack, country coverage, or regime only with an approved
  retirement record, a successor or archive plan, a last live date, tenant notification, and retained
  historical evidence.
- **Preconditions:** The pack or country is active or in maintenance.
- **Trigger:** Regime replacement, country exit, product exit, or consolidation.
- **Outcome:** A `RetirementRecord` in `EXECUTED` and updated coverage.
- **Rules:** RLN-BR-016, RLN-BR-017
- **Acceptance criteria:**
  1. Given an active deployment, when retirement is requested, then the module blocks it with
     RLN-E-022 until the deployment is migrated or ended.
  2. Given a successor pack, when retired, then the mapping and cut-over date are recorded.
  3. Given a retired pack, when a historical result is reconstructed, then the evidence is still
     available.

#### RLN-FR-033 — Maintain the localization kit

- **Priority:** Should
- **Actors:** Localization Analyst, Country Pack Owner
- **Statement:** The module shall maintain a versioned localization kit of templates, checklists, test
  packs, data fixtures, legal-review templates, translation glossaries, and lessons, and shall update
  it after each pack or major change.
- **Preconditions:** At least one pack has been delivered.
- **Trigger:** Post-implementation review or a new pack.
- **Outcome:** An updated `LocalizationKit` with a version and owner.
- **Rules:** RLN-BR-029
- **Acceptance criteria:**
  1. Given a completed pack, when the post-implementation review runs, then at least one kit
     improvement is recorded or a no-change decision is approved.
  2. Given a new pack, when planning starts, then the kit version and components are selected.
  3. Given an outdated kit, when a new pack uses it, then the risk is recorded with RLN-E-029.

### 3.8 Emergency and Retroactive Change

#### RLN-FR-034 — Fast-track an emergency change

- **Priority:** Must
- **Actors:** Regulatory Change Manager, Country Pack Owner, Legal Counsel
- **Statement:** The module shall fast-track an emergency change with an executive sponsor, an
  abbreviated but complete evidence gate, a same-day or next-day activation path where legally
  required, and a post-implementation review within the configured window.
- **Preconditions:** The change is classified `EMERGENCY` and has a legal basis.
- **Trigger:** A sudden law change, authority direction, or system-blocking defect.
- **Outcome:** An emergency release and deployment with evidence and a scheduled post-review.
- **Rules:** RLN-BR-005, RLN-BR-008
- **Acceptance criteria:**
  1. Given an emergency change, when approved, then the sponsor, legal basis, and rollback plan are
     recorded before activation.
  2. Given activation within the emergency window, when the post-review date arrives, then the review
     is completed and linked.
  3. Given a missing post-review, when the window closes, then the module flags RLN-E-027.

#### RLN-FR-035 — Handle a retroactive change

- **Priority:** Must
- **Actors:** Country Pack Owner, Legal Counsel, Internal Auditor
- **Statement:** The module shall handle a retroactive change with a restatement plan, affected-tenant
  identification, correction routing, preserved original results, and a post-implementation review.
- **Preconditions:** The change is classified `RETROACTIVE`.
- **Trigger:** A law, court decision, or authority guidance with a past effective date.
- **Outcome:** A retroactive release and remediation evidence.
- **Rules:** RLN-BR-006
- **Acceptance criteria:**
  1. Given a retroactive change, when the release is planned, then the restatement plan is approved
     before activation.
  2. Given affected tenants, when remediated, then each receives the correction notice and evidence.
  3. Given a correction that crosses a closed period, when routed, then the ledger owner's period
     control is recorded.

#### RLN-FR-036 — Remediate tenant impact

- **Priority:** Must
- **Actors:** Tenant Activation Manager, Customer Support Lead
- **Statement:** The module shall open and track a remediation item for every tenant affected by a
  suspension, rollback, retroactive change, or defect, with an owner, action, deadline, and closure
  evidence.
- **Preconditions:** An impact event exists.
- **Trigger:** Suspension, rollback, retroactive change, or defect.
- **Outcome:** A remediation record and tenant confirmation.
- **Rules:** RLN-BR-014, RLN-BR-018
- **Acceptance criteria:**
  1. Given a suspended deployment, when remediation opens, then every affected tenant has an owner
     and a deadline.
  2. Given a completed correction, when closed, then the tenant confirmation and evidence are
     recorded.
  3. Given an overdue remediation, when the dashboard runs, then it is escalated with RLN-E-024.

### 3.9 Governance and KPIs

#### RLN-FR-037 — Maintain the localization calendar

- **Priority:** Must
- **Actors:** Regulatory Change Manager, Release Manager
- **Statement:** The module shall maintain a calendar of statutory effective dates, filing deadlines,
  planned releases, certification dates, tenant activation windows, and blackout periods, and shall
  flag conflicts before they become misses.
- **Preconditions:** Changes and releases exist.
- **Trigger:** Planning and scheduled review.
- **Outcome:** A calendar with conflicts, owners, and escalation.
- **Rules:** RLN-BR-014, RLN-BR-020
- **Acceptance criteria:**
  1. Given two releases on the same date for the same tenant, when the calendar is checked, then the
     conflict is flagged.
  2. Given a statutory date before a planned release, when checked, then the release is escalated.
  3. Given a blackout period, when a release is planned inside it, then the module requires an
     exception.

#### RLN-FR-038 — Measure lead time, coverage, and quality

- **Priority:** Must
- **Actors:** Regulatory Change Manager, Product Management
- **Statement:** The module shall measure lead time, coverage, certification pass rate, on-time
  release rate, rework rate, pack freshness, and cost per pack from lifecycle records, and shall
  report trends by country, domain, and module.
- **Preconditions:** Lifecycle records exist.
- **Trigger:** Monthly or quarterly review.
- **Outcome:** A KPI report with definitions, data sources, and trends.
- **Rules:** RLN-BR-019
- **Acceptance criteria:**
  1. Given a closed change, when KPIs are computed, then the lead time is calculated from publication
     or intake to first activation and the basis is shown.
  2. Given a release, when KPIs are computed, then the on-time result compares activation to the
     statutory effective date and the committed customer date.
  3. Given a KPI with no source record, when the report runs, then it is marked incomplete with
     RLN-E-025.

#### RLN-FR-039 — Audit the localization lifecycle

- **Priority:** Must
- **Actors:** Internal Auditor, Regulatory Change Manager
- **Statement:** The module shall provide an audit trail from regulatory change through impact,
  authoring, legal and translation review, certification, release, deployment, monitoring, and
  retirement, with sampling, evidence retrieval, and exception reporting.
- **Preconditions:** Lifecycle records exist.
- **Trigger:** Internal audit, external audit, or regulator inquiry.
- **Outcome:** An auditable lifecycle pack with evidence and exceptions.
- **Rules:** RLN-BR-017
- **Acceptance criteria:**
  1. Given a released pack, when audited, then every gate has an actor, timestamp, and evidence.
  2. Given an activation without a certification, when audited, then the exception is reported with
     RLN-E-015.
  3. Given a sample of ten changes, when audited, then each has a source, impact, and delivery or
     deferral record.


---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| RLN-BR-001 | Every country pack has one accountable owner and a defined jurisdiction, domain, module, and language scope. | Catalog | Pack creation and review | RLN-E-002 |
| RLN-BR-002 | Every pack and every accepted change has a legal basis and at least one source; an assumed effective date has a recorded assumption. | Legal basis | Intake and authoring | RLN-E-004, RLN-E-005 |
| RLN-BR-003 | An accepted change has an impact assessment before authoring; a deferred or rejected change has a reason, approver, and review date. | Change control | Triage and planning | RLN-E-007, RLN-E-008 |
| RLN-BR-004 | Every triage decision records the change class, urgency, decision, and next action. | Change control | Triage | RLN-E-006, RLN-E-007 |
| RLN-BR-005 | An emergency change has an executive sponsor, a legal basis, a rollback plan, and a post-implementation review within the configured window. | Emergency | Approval and post-review | RLN-E-027 |
| RLN-BR-006 | A retroactive change has an approved restatement plan, affected-tenant list, correction routing, and post-implementation review. | Retroactive | Release and remediation | RLN-E-028 |
| RLN-BR-007 | No release without a passed or conditional certification, an approved legal review, and an approved translation review where statutory text is translated. | Certification | Release gate | RLN-E-012, RLN-E-015 |
| RLN-BR-008 | Certification is independent of authoring; a person who authored the pack cannot certify it alone. | Segregation | Certification | RLN-E-014 |
| RLN-BR-009 | No activation without a RI18n conformance run and a released manifest. | Deployment | Activation gate | RLN-E-017 |
| RLN-BR-010 | Every deployment has a notification, an effective date, and a rollback release before activation. | Deployment | Staging and activation | RLN-E-018, RLN-E-019 |
| RLN-BR-011 | A conditional certification names every condition with an owner and an expiry; an expired condition blocks further deployment. | Certification | Release and monitoring | RLN-E-031 |
| RLN-BR-012 | The coverage matrix is derived from certified packs and is never manually marked certified without evidence. | Coverage | Matrix refresh | RLN-E-020 |
| RLN-BR-013 | Release notes name every material change, affected jurisdiction and module, effective date, required tenant action, limitation, condition, and rollback path. | Release | Release approval | RLN-E-016 |
| RLN-BR-014 | Affected tenants are notified at or before the configured lead time, with delivery and acknowledgement recorded. | Deployment | Notification | RLN-E-018, RLN-E-024 |
| RLN-BR-015 | Every active pack has a freshness status and a next review date; a stale pack has an owner and a remediation date. | Monitoring | Monitoring review | RLN-E-021 |
| RLN-BR-016 | Retirement requires an approved record, a successor or archive plan, a last live date, and retained historical evidence. | Retirement | Retirement approval | RLN-E-022 |
| RLN-BR-017 | Lifecycle evidence is immutable, hash-protected, and retained for the configured period; legal hold overrides deletion. | Evidence | Every state change | RLN-E-023 |
| RLN-BR-018 | Every tenant-scoped operation enforces tenant scope; a missing or crossed scope is rejected. | Tenancy | Every query and command | RLN-E-024 |
| RLN-BR-019 | KPIs are computed from lifecycle records, not manually entered summary values, and show their data source and basis. | Measurement | KPI reporting | RLN-E-025 |
| RLN-BR-020 | The regulatory horizon is reviewed on the configured cadence; an overdue review is escalated. | Horizon | Scheduled review | RLN-E-026 |
| RLN-BR-021 | A legal source is authoritative or is marked secondary with its limitation; a superseded or repealed source triggers re-assessment. | Legal basis | Intake and review | RLN-E-004, RLN-E-035 |
| RLN-BR-022 | Translated statutory text is reviewed by a qualified reviewer before release. | Translation | Review gate | RLN-E-011 |
| RLN-BR-023 | The certification plan covers every mandatory variation, layout, authority profile, identifier rule, and the adverse cases. | Certification | Test-plan review | RLN-E-013 |
| RLN-BR-024 | Certification expiry or revocation triggers a review and blocks new deployments until renewed. | Certification | Monitoring and release | RLN-E-031 |
| RLN-BR-025 | A released pack version is immutable; a correction creates a new version. | Release | Release and change | RLN-E-030 |
| RLN-BR-026 | A high-risk change uses a canary deployment unless a documented exception is approved. | Deployment | Deployment planning | RLN-E-032 |
| RLN-BR-027 | An emergency change's post-implementation review is completed within the configured window. | Emergency | Post-review | RLN-E-027 |
| RLN-BR-028 | A retroactive change's post-implementation review verifies the corrected results and tenant confirmations. | Retroactive | Post-review | RLN-E-028 |
| RLN-BR-029 | The localization kit is updated after every pack or major change, or a no-change decision is recorded. | Improvement | Post-implementation | RLN-E-029 |
| RLN-BR-030 | A deferred change has a review date and an accepted risk owner; it returns to the backlog on that date. | Change control | Deferral | RLN-E-007 |

### 4.2 Calculation Rules

#### RLN-CALC-001 — Lead time

**Purpose:** Measure the elapsed time from a change becoming known to its first activation.

**Formula:**

```text
start_date = publication_date if present else intake_date
end_date = first activation date for the change's release
lead_time_days = calendar days from start_date to end_date
```

**Rounding:** Whole calendar days. A same-day activation is 0 days.

**Example:** Published 2026-11-01, first activated 2026-12-01 → 30 days.

**Edge cases:** A change with no publication date uses the intake date and is labelled `INTAKE_BASED`.
A change that is deferred and later activated measures from the original start date, with the deferral
period disclosed separately.

#### RLN-CALC-002 — Coverage percentage

**Purpose:** Measure certified coverage against the required matrix.

**Formula:**

```text
required_cells = count of REQUIRED or ABSENT or CONDITIONAL or CERTIFIED cells in scope
covered_cells = count of CERTIFIED cells plus unexpired CONDITIONAL cells
coverage_percentage = covered_cells / required_cells * 100, rounded to 1 decimal
```

**Rounding:** Half-up to one decimal place.

**Example:** 6 countries × 5 domains × 10 modules = 300 cells; 195 certified and 15 unexpired
conditional = 210 covered → 70.0%.

**Edge cases:** `NOT_APPLICABLE` and `RETIRED` cells are excluded from the denominator. An expired
conditional cell moves from covered to conditional and reduces the percentage.

#### RLN-CALC-003 — Certification pass rate

**Purpose:** Measure first-time certification quality.

**Formula:**

```text
pass_rate = certifications with PASSED or CONDITIONAL outcome
            / certifications completed in the period * 100
```

**Rounding:** One decimal place.

**Example:** 18 certifications completed, 15 passed or conditional → 83.3%.

**Edge cases:** A certification withdrawn before completion is excluded. A re-certification after a
failure counts as a new attempt, and the rework rate is reported separately.

#### RLN-CALC-004 — Change priority score

**Purpose:** Rank changes in the backlog.

**Formula:**

```text
priority = urgency_weight + impact_weight + date_proximity_weight + commitment_weight
urgency_weight: LOW=1, MEDIUM=2, HIGH=3, CRITICAL=4
impact_weight: LOW=1, MEDIUM=2, HIGH=3, CRITICAL=4
date_proximity_weight: 4 if effective date within 30 days, 3 if 90, 2 if 180, 1 otherwise
commitment_weight: 3 if a customer commitment precedes the statutory date, else 0
```

**Rounding:** Integer.

**Example:** Critical urgency (4) + high impact (3) + effective in 45 days (3) + customer commitment
(3) = 13, the top band.

**Edge cases:** At triage, the impact weight is the preliminary severity estimate; it is replaced by
the assessed severity after RLN-ALG-002. A change with no effective date uses the earliest review date
and is marked `DATE_UNKNOWN`; it cannot outrank a dated critical change without approval.

#### RLN-CALC-005 — Pack freshness age

**Purpose:** Decide whether a pack is due for review.

**Formula:**

```text
freshness_age_days = as_of_date - last_reviewed_on
status = CURRENT if freshness_age_days <= review_cadence_days
         DUE_FOR_REVIEW if freshness_age_days <= review_cadence_days * 1.5
         STALE if freshness_age_days > review_cadence_days * 1.5
```

**Rounding:** Whole days.

**Example:** Cadence 180 days; last reviewed 200 days ago → `DUE_FOR_REVIEW`; 300 days → `STALE`.

**Edge cases:** A pack with no review date is `UNKNOWN` and is treated as stale for reporting, but
the owner may record a first-review date with evidence.

#### RLN-CALC-006 — On-time release rate

**Purpose:** Measure whether releases beat their statutory or committed date.

**Formula:**

```text
on_time = 1 if activation_date <= min(statutory_effective_date, committed_customer_date)
          else 0
on_time_rate = sum(on_time) / count(releases with a date) * 100
```

**Rounding:** One decimal place.

**Example:** 20 releases with dates, 17 on time → 85.0%.

**Edge cases:** A release with no statutory or committed date is excluded and reported separately.
A release activated early for a canary but fully activated late is measured on full activation.

### 4.3 Validation Rules

| ID | Validation | Applies to | Failure |
|---|---|---|---|
| RLN-VR-001 | Pack code, change reference, and release version are unique in their scope. | Pack, change, release | RLN-E-001, RLN-E-003, RLN-E-030 |
| RLN-VR-002 | A pack has an owner, jurisdiction, domain, module, and legal basis. | Pack | RLN-E-002, RLN-E-004 |
| RLN-VR-003 | Effective date basis is `STATED`, `DERIVED`, `ASSUMED`, or `UNKNOWN`; `ASSUMED` has an assumption. | Change | RLN-E-005 |
| RLN-VR-004 | Change class is one of the five configured classes and matches the workflow. | Change | RLN-E-006 |
| RLN-VR-005 | A deferral or rejection has a reason, approver, and review date where applicable. | Change | RLN-E-007 |
| RLN-VR-006 | A work item has acceptance criteria and an owner. | Work item | RLN-E-010 |
| RLN-VR-007 | A translated content item has an approved review before release. | Translation review | RLN-E-011 |
| RLN-VR-008 | A certification has a legal review, a test result, and a conformance reference. | Certification | RLN-E-012, RLN-E-013 |
| RLN-VR-009 | The certifier is not the sole author. | Certification | RLN-E-014 |
| RLN-VR-010 | A release has certification, release notes, and a manifest. | Release | RLN-E-015, RLN-E-016 |
| RLN-VR-011 | A deployment has a notification and a rollback release. | Deployment | RLN-E-018, RLN-E-019 |
| RLN-VR-012 | A coverage cell marked certified references a released pack and a valid certification. | Coverage | RLN-E-020 |

### 4.4 Error Catalog

| ID | Meaning | Trigger | Recovery |
|---|---|---|---|
| RLN-E-001 | Duplicate pack code. | A pack is created with an existing code. | Choose a unique code; never reuse a retired code. |
| RLN-E-002 | Missing pack owner or scope. | A pack is saved without an owner, jurisdiction, domain, module, or legal basis. | Complete the scope and assign an owner. |
| RLN-E-003 | Duplicate change reference. | A change is captured with an existing reference. | Use a new reference or merge into the existing change. |
| RLN-E-004 | Missing or invalid legal source. | A pack or accepted change has no source. | Link an authoritative source or record a secondary source with its limitation. |
| RLN-E-005 | Unknown effective date basis. | A change has no basis or an assumed date without an assumption. | Record the basis and the assumption; set a review date. |
| RLN-E-006 | Invalid change class. | The class is not configured or does not match the workflow. | Correct the class; re-triage. |
| RLN-E-007 | Triage, deferral, or rejection without reason. | The decision record is incomplete. | Record the reason, approver, and review date. |
| RLN-E-008 | Impact assessment missing. | Authoring starts without an approved impact assessment. | Complete and approve the assessment first. |
| RLN-E-009 | Critical impact without legal review. | A critical assessment is approved without a legal reference. | Obtain legal review before approval. |
| RLN-E-010 | Work item without acceptance criteria or owner. | A work item is saved incomplete. | Add the criteria and owner. |
| RLN-E-011 | Translation review missing or rejected. | A translated content item is released without approval. | Complete the review; fix the translation; re-review. |
| RLN-E-012 | Legal review missing, rejected, or expired. | Certification or release is attempted without a valid legal review. | Obtain or renew the review. |
| RLN-E-013 | Certification test incomplete. | A required case is missing or failed. | Complete the case or fix the pack; re-run. |
| RLN-E-014 | Certification conflict of interest. | The certifier is the sole author. | Assign an independent certifier. |
| RLN-E-015 | Release without certification. | A release is submitted without a passed or conditional certification. | Complete certification; the release remains in review. |
| RLN-E-016 | Release notes missing or incomplete. | A release omits material changes, conditions, or actions. | Complete the notes and re-submit. |
| RLN-E-017 | RI18n conformance or manifest missing. | A release or deployment lacks a passed conformance run or a released manifest. | Complete conformance and release the manifest; the prior release remains active. |
| RLN-E-018 | Activation without notification. | Tenants were not notified at the configured lead time. | Notify and record; require an approved override if the date cannot move. |
| RLN-E-019 | Deployment without rollback release. | No prior release or rollback plan exists. | Identify and approve a rollback release before staging. |
| RLN-E-020 | Coverage claim without evidence. | A cell is marked certified without a release and certification. | Link the evidence or correct the status. |
| RLN-E-021 | Pack freshness overdue. | The review cadence has passed without a review. | Review the pack; record the outcome and next date. |
| RLN-E-022 | Retirement with active deployment. | A pack is retired while a deployment is active. | Migrate or end the deployment, or approve an exception. |
| RLN-E-023 | Lifecycle evidence missing or corrupt. | An audit or reconstruction cannot find or verify evidence. | Restore the evidence; do not substitute a later record. |
| RLN-E-024 | Tenant scope violation or overdue remediation. | A request crosses tenant scope or a remediation is overdue. | Correct the scope; escalate the remediation. |
| RLN-E-025 | KPI source missing. | A KPI cannot be computed from lifecycle records. | Fix the source data; mark the KPI incomplete. |
| RLN-E-026 | Horizon review overdue. | A horizon item has passed its review date. | Review and update the item; escalate if material. |
| RLN-E-027 | Emergency post-review overdue. | The configured window has passed without a review. | Complete the review; record why it was late. |
| RLN-E-028 | Retroactive restatement missing or incomplete. | A retroactive change is released without a plan or review. | Complete the plan and review; the release remains blocked. |
| RLN-E-029 | Localization kit outdated. | A new pack uses a kit that has not been updated after a major change. | Update the kit or record an approved exception. |
| RLN-E-030 | Duplicate release version or immutable record edit. | A version is reused or a released record is edited. | Create a new version; never edit a released record. |
| RLN-E-031 | Certification expired or revoked. | A deployment is requested against an invalid certification. | Renew or re-certify; the deployment remains blocked. |
| RLN-E-032 | High-risk change without canary or exception. | A high-risk release is deployed without a canary or an approved exception. | Run a canary or approve the exception. |
| RLN-E-033 | Unauthorized release. | The actor lacks the release approval role. | Route to the authorized approver. |
| RLN-E-034 | Unauthorized activation. | The actor lacks the tenant activation role. | Route to the authorized approver. |
| RLN-E-035 | Legal source superseded or repealed. | A source used by an active pack is no longer valid. | Re-assess the pack and release a corrected version. |
| RLN-E-036 | Emergency change without an executive sponsor. | An emergency change is approved without a named sponsor. | Name the sponsor and re-approve before authoring. |
| RLN-E-037 | Release blackout conflict. | A release date falls inside a configured blackout without an approved exception. | Move the release or approve a documented exception. |

---

## 5. Algorithms

### 5.1 RLN-ALG-001 — Triage and prioritize a change

**Purpose:** Decide whether a change enters the backlog and where it ranks.

**Inputs:** Change record, legal source, jurisdiction, domain, urgency, known effective date.

**Outputs:** Decision (accept, defer, reject, merge), priority score, owner, next action.

**Preconditions:** The change is captured and classified.

**Postconditions:** The change is `TRIAGED` and has an owner and next action.

```text
STEPS:
  1. IF change.legal_source is null THEN RAISE RLN-E-004
  2. IF change.effective_date_basis = UNKNOWN THEN
       REQUIRE assumption AND review_date OR RAISE RLN-E-005
  3. LET proximity := days_between(today, change.effective_date) IF effective_date ELSE null
  4. LET score := RLN-CALC-004(change.urgency, preliminary_impact(change), proximity, commitment_of(change))
  5. IF change.change_class = EMERGENCY AND sponsor(change) = null THEN RAISE RLN-E-036
  6. IF change.change_class = RETROACTIVE AND restatement_plan(change) = null THEN
       REQUIRE plan BEFORE release OR RAISE RLN-E-028
  7. LET decision := ACCEPT IF score >= accept_threshold ELSE DEFER IF score >= defer_threshold
                     ELSE REJECT
  8. IF decision = DEFER THEN REQUIRE review_date AND risk_owner
  9. IF decision = REJECT THEN REQUIRE reason AND approver
 10. SET change.status := TRIAGED; SET change.priority := score
 11. RETURN {decision, score, owner: change.owner_role, next_action}
```

**Errors:** RLN-E-004, RLN-E-005, RLN-E-007, RLN-E-027, RLN-E-028, RLN-E-036.

**Example:** A critical Oman e-invoicing change with an effective date in 45 days and a customer
commitment scores 13; it is accepted and ranked first.

### 5.2 RLN-ALG-002 — Assess impact

**Purpose:** Produce a complete impact record for an accepted change.

**Inputs:** Change, pack catalog, module descriptors, tenant footprint.

**Outputs:** `ImpactAssessment` with affected packs, modules, variations, data, tenants, effort,
severity.

**Preconditions:** The change is `TRIAGED` and accepted.

**Postconditions:** The assessment is `APPROVED` or rejected with a reason.

```text
STEPS:
  1. LET packs := FIND CountryPack
       WHERE jurisdiction_codes INTERSECT change.jurisdiction_codes
       AND domain_codes INTERSECT change.domain_codes
  2. LET modules := UNION(pack.module_codes FOR pack IN packs)
  3. LET variations := FIND VariationPoint
       WHERE module_code IN modules AND change.keywords INTERSECT point.tags
  4. LET tenants := FIND Deployment WHERE release.pack_id IN packs AND status = ACTIVE
  5. LET migration := change.requires_new_field OR change.changes_identifier
  6. LET effort := estimate(packs, modules, variations, tenants, migration)
  7. LET severity := severity_from(change.urgency, impact_of(change), migration, tenant_count)
  8. IF severity = CRITICAL AND legal_review(change) = null THEN RAISE RLN-E-009
  9. RETURN {packs, modules, variations, tenants, migration, effort, severity}
```

**Errors:** RLN-E-008, RLN-E-009.

**Example:** A GOSI rate change affects `PYR` and `SRC`, 40 tenants, no migration, and a high urgency;
severity is `HIGH` and effort is 8 days.

### 5.3 RLN-ALG-003 — Certification gate

**Purpose:** Decide whether a release candidate may be certified.

**Inputs:** Release candidate, test results, legal review, translation reviews, conformance run.

**Outputs:** `PASSED`, `CONDITIONAL`, or `FAILED`, with conditions and evidence.

**Preconditions:** The test run is complete; the reviews are requested.

**Postconditions:** A certification record exists or the release is blocked.

```text
STEPS:
  1. IF test_result = FAILED THEN RETURN FAILED
  2. IF legal_review.status <> APPROVED THEN RAISE RLN-E-012
  3. FOR EACH translated item IN release.translated_items:
       IF translation_review(item).status NOT IN (APPROVED, APPROVED_WITH_CHANGES) THEN
         RAISE RLN-E-011
  4. IF conformance_run.status NOT IN (PASSED, CONDITIONAL) THEN RAISE RLN-E-017
  5. IF author(release) = certifier THEN RAISE RLN-E-014
  6. IF test_result = CONDITIONAL THEN
       REQUIRE every condition has owner AND expiry
       RETURN CONDITIONAL WITH conditions
  7. RETURN PASSED
```

**Errors:** RLN-E-011, RLN-E-012, RLN-E-013, RLN-E-014.

**Example:** All tests pass, legal review is approved, but the Arabic translation review is pending:
certification is blocked with RLN-E-011.

### 5.4 RLN-ALG-004 — Release readiness

**Purpose:** Decide whether a certified pack may be released.

**Inputs:** Certification, release notes, manifest, release calendar.

**Outputs:** Ready or blocked with findings.

**Preconditions:** Certification is passed or conditional.

**Postconditions:** A released record or a blocked release.

```text
STEPS:
  1. IF certification.status NOT IN (PASSED, CONDITIONAL) THEN RAISE RLN-E-015
  2. IF certification.expires_on IS NOT NULL AND certification.expires_on < release_date THEN
       RAISE RLN-E-031
  3. IF release_notes is empty OR missing material change THEN RAISE RLN-E-016
  4. IF manifest is null OR manifest.certification_status NOT IN (CERTIFIED, CONDITIONAL) THEN
       RAISE RLN-E-017
  5. IF release_date conflicts with a blackout AND no exception THEN RAISE RLN-E-037
  6. RETURN READY
```

**Errors:** RLN-E-015, RLN-E-016, RLN-E-017, RLN-E-031, RLN-E-037.

**Example:** A certified release with valid notes but a manifest that failed conformance is blocked
with RLN-E-017.

### 5.5 RLN-ALG-005 — Deployment sequencing and canary

**Purpose:** Choose full, canary, or staged deployment and verify the pre-activation gates.

**Inputs:** Release, tenant scope, risk class, notification status, rollback release.

**Outputs:** Deployment plan and pre-activation result.

**Preconditions:** The release is `RELEASED`.

**Postconditions:** A `STAGED` or `CANARY` deployment, or a blocked plan.

```text
STEPS:
  1. IF rollback_release = null THEN RAISE RLN-E-019
  2. IF notification.status <> DELIVERED THEN RAISE RLN-E-018
  3. LET risk := risk_class(release, change)
  4. IF risk = HIGH AND canary_exception = null THEN SET mode := CANARY
     ELSE IF risk = HIGH THEN SET mode := FULL WITH approved_exception
     ELSE SET mode := FULL
  5. IF mode = CANARY THEN REQUIRE canary_population AND comparison_plan
  6. IF RI18n conformance(release.manifest) NOT IN (PASSED, CONDITIONAL) THEN RAISE RLN-E-017
  7. RETURN {mode, canary_population, rollback_release, pre_activation: PASSED}
```

**Errors:** RLN-E-017, RLN-E-018, RLN-E-019, RLN-E-032.

**Example:** A high-risk e-invoicing release is deployed to 10% of tenants first; the comparison plan
checks invoice acceptance and error rates before full activation.

### 5.6 RLN-ALG-006 — Retroactive remediation

**Purpose:** Plan and track the correction of results affected by a retroactive change.

**Inputs:** Retroactive change, affected tenants, restatement plan, correction routing.

**Outputs:** Remediation plan with per-tenant actions and evidence.

**Preconditions:** The change is classified `RETROACTIVE` and the plan is approved.

**Postconditions:** Every affected tenant has a remediation item and a confirmation path.

```text
STEPS:
  1. LET affected := FIND Deployment WHERE change.packs INTERSECT deployment.pack AND status = ACTIVE
  2. IF restatement_plan = null THEN RAISE RLN-E-028
  3. FOR EACH tenant IN affected:
       CREATE remediation_item(tenant, owner, deadline, action)
       IF tenant.period_closed THEN ROUTE correction TO ledger_owner
  4. LET release := release_with_retroactive_binding(change)
  5. REQUIRE legal_review(change) = APPROVED
  6. RETURN {affected, release, remediation_items}
```

**Errors:** RLN-E-028, RLN-E-024.

**Example:** A retroactive GOSI rate change affects 40 tenants; 12 have closed periods and are routed
to the ledger owner, while 28 receive a payroll correction and a tenant confirmation.

### 5.7 RLN-ALG-007 — Compute coverage

**Purpose:** Refresh the coverage matrix from certified packs and valid certifications.

**Inputs:** Country, domain, and module target; pack catalog; certifications.

**Outputs:** Coverage rows and percentages.

**Preconditions:** The target matrix is configured.

**Postconditions:** Every cell has a status and evidence or a gap owner.

```text
STEPS:
  1. LET cells := CROSS_PRODUCT(target.countries, target.domains, target.modules)
  2. FOR EACH cell IN cells:
       LET release := current_release(cell.country, cell.domain, cell.module)
       IF release EXISTS AND certification(release) IN (PASSED, CONDITIONAL)
          AND NOT expired(certification) THEN
         SET cell.status := CERTIFIED IF PASSED ELSE CONDITIONAL
         SET cell.evidence := certification.id
       ELSE IF no_plan(cell) THEN SET cell.status := NOT_APPLICABLE
       ELSE IF retired(cell) THEN SET cell.status := RETIRED
       ELSE SET cell.status := ABSENT
  3. LET percentage := RLN-CALC-002(cells)
  4. RETURN {cells, percentage}
```

**Errors:** RLN-E-020.

**Example:** 300 cells, 195 certified and 15 unexpired conditional → 70.0% coverage.

### 5.8 RLN-ALG-008 — Pack freshness and expiry

**Purpose:** Identify packs due for review, expiring certifications, and stale coverage.

**Inputs:** As-of date, review cadence, certification expiry, last review dates.

**Outputs:** Freshness status and action list.

**Preconditions:** Active packs and certifications exist.

**Postconditions:** Every stale or expiring item has an owner and action.

```text
STEPS:
  1. FOR EACH active pack:
       LET age := RLN-CALC-005(as_of, pack.last_reviewed_on, cadence)
       IF age IN (DUE_FOR_REVIEW, STALE) THEN CREATE action(pack, age)
  2. FOR EACH certification:
       IF certification.expires_on <= as_of + expiry_warning_days THEN
         CREATE action(certification, RENEW)
  3. FOR EACH coverage cell:
       IF cell.status = CONDITIONAL AND condition_expired(cell) THEN
         SET cell.status := ABSENT; CREATE action(cell, RE_CERTIFY)
  4. RETURN actions
```

**Errors:** RLN-E-021, RLN-E-031.

**Example:** A pack last reviewed 300 days ago with a 180-day cadence is `STALE`; its certification
expires in 20 days, so two actions are created.


---

## 6. End-to-End Processes

### 6.1 RLN-PROC-001 — Routine annual change

**Purpose:** Deliver a scheduled regulatory change through the normal lifecycle.

**Actors:** Regulatory Change Manager, Country Pack Owner, Localization Analyst, Legal Counsel,
Certification Lead, Release Manager, Tenant Activation Manager.

**Trigger:** A published change with a known effective date, typically an annual rate or threshold.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Regulatory Change Manager | Capture the change and legal source. | RLN-FR-005, RLN-FR-006 | Captured change |
| 2 | Regulatory Change Manager | Triage, classify, and prioritize. | RLN-FR-007, RLN-FR-008 | Triaged change |
| 3 | Country Pack Owner | Assess module, data, tenant, and effort impact. | RLN-FR-011 to RLN-FR-014 | Approved impact |
| 4 | Localization Analyst | Author the content and update the pack. | RLN-FR-016 | Content ready |
| 5 | Legal Counsel | Review the interpretation and conditions. | RLN-FR-018 | Legal review |
| 6 | Localization Analyst | Review translated statutory text. | RLN-FR-017 | Translation review |
| 7 | Certification Lead | Execute the certification tests. | RLN-FR-021 | Test evidence |
| 8 | Certification Lead | Certify the release. | RLN-FR-022 | Certification |
| 9 | Release Manager | Release the version and publish notes. | RLN-FR-024, RLN-FR-025 | Released pack |
| 10 | Tenant Activation Manager | Notify, stage, and activate. | RLN-FR-026 to RLN-FR-028 | Active deployment |
| 11 | Country Pack Owner | Monitor the first period and close the change. | RLN-FR-029, RLN-FR-039 | Verified change |

**Outputs:** Released pack, active deployment, tenant notifications, monitoring record, closed change.

**Exceptions:** A missed statutory date triggers the emergency path with an executive sponsor and a
post-implementation review.

### 6.2 RLN-PROC-002 — New country pack

**Purpose:** Deliver a first pack for a new country or regime.

**Actors:** Regulatory Change Manager, Country Pack Owner, Module Owners, Legal Counsel,
Certification Lead, Release Manager, Tenant Activation Manager, Product Management.

**Trigger:** Market entry or a new regime.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Product Management | Approve the market and target date. | Roadmap | Approved initiative |
| 2 | Country Pack Owner | Define scope, owner, languages, and legal basis. | RLN-FR-004 | Scope |
| 3 | Regulatory Change Manager | Build the horizon and initial change list. | RLN-FR-009 | Horizon |
| 4 | Country Pack Owner | Select the localization kit and estimate effort. | RLN-FR-033, RLN-FR-014 | Plan |
| 5 | Module Owners | Confirm variation points and module impact. | RLN-FR-011 | Impact |
| 6 | Localization Analyst | Author content and translations. | RLN-FR-016, RLN-FR-017 | Content |
| 7 | Legal Counsel | Review the legal basis and mandatory rules. | RLN-FR-018 | Legal review |
| 8 | Certification Lead | Execute the first certification. | RLN-FR-021, RLN-FR-022 | Certification |
| 9 | Release Manager | Release and publish the pack. | RLN-FR-024, RLN-FR-025 | Released pack |
| 10 | Tenant Activation Manager | Activate pilot tenants, then full scope. | RLN-FR-026 to RLN-FR-028 | Active deployment |
| 11 | Regulatory Change Manager | Measure lead time and update the kit. | RLN-FR-038, RLN-FR-033 | KPI and lessons |

**Outputs:** First pack release, pilot and full activation, coverage update, kit update.

**Exceptions:** If the legal basis is incomplete, the pack is released with a conditional
certification and a restricted activation scope; the condition is disclosed to every pilot tenant.

### 6.3 RLN-PROC-003 — Emergency change

**Purpose:** Deliver a legally required change at short notice without bypassing the evidence gates.

**Actors:** Regulatory Change Manager, Country Pack Owner, Legal Counsel, Executive Sponsor,
Release Manager, Tenant Activation Manager.

**Trigger:** A sudden law, authority direction, or defect that blocks statutory compliance.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Regulatory Change Manager | Capture and classify as emergency, naming the sponsor. | RLN-FR-005, RLN-FR-007 | Emergency change |
| 2 | Legal Counsel | Confirm the legal basis and the minimum compliant change. | RLN-FR-018 | Legal confirmation |
| 3 | Country Pack Owner | Assess impact and define the rollback plan. | RLN-FR-011, RLN-FR-012 | Impact and rollback |
| 4 | Localization Analyst | Author the minimum viable content. | RLN-FR-016 | Content |
| 5 | Certification Lead | Run the focused certification suite. | RLN-FR-021 | Test evidence |
| 6 | Certification Lead and Legal Counsel | Certify with conditions if necessary. | RLN-FR-022 | Certification |
| 7 | Release Manager | Release with a clear emergency note. | RLN-FR-024, RLN-FR-025 | Released pack |
| 8 | Tenant Activation Manager | Notify and activate the affected tenants. | RLN-FR-026 to RLN-FR-028 | Active deployment |
| 9 | Regulatory Change Manager | Complete the post-implementation review within the window. | RLN-FR-034 | Review and lessons |

**Outputs:** Emergency release, activation evidence, post-implementation review.

**Exceptions:** If the full test suite cannot run before the legal date, the certification is
conditional on the missing cases, the condition has a short expiry, and the post-review is mandatory.

### 6.4 RLN-PROC-004 — Retroactive change

**Purpose:** Correct prior results when a change applies from a past date.

**Actors:** Legal Counsel, Country Pack Owner, Regulatory Change Manager, Tenant Activation Manager,
Ledger Owner, Internal Auditor.

**Trigger:** A court decision, amended law, or authority guidance with a past effective date.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Regulatory Change Manager | Capture and classify as retroactive. | RLN-FR-005, RLN-FR-007 | Retroactive change |
| 2 | Legal Counsel | Confirm the retroactive basis and the correction period. | RLN-FR-018 | Legal opinion |
| 3 | Country Pack Owner | Identify affected tenants, results, and closed periods. | RLN-FR-013 | Impact |
| 4 | Country Pack Owner | Define the restatement and correction plan. | RLN-FR-035 | Approved plan |
| 5 | Localization Analyst | Author the retroactive binding and release notes. | RLN-FR-016, RLN-FR-025 | Content and notes |
| 6 | Certification Lead | Test the corrected results. | RLN-FR-021 | Test evidence |
| 7 | Release Manager | Release and deploy. | RLN-FR-024 to RLN-FR-027 | Active deployment |
| 8 | Tenant Activation Manager | Notify tenants and open remediation. | RLN-FR-028, RLN-FR-036 | Remediation |
| 9 | Ledger Owner | Post corrections through the ledger's period-control path. | RLN-BR-006 | Correction evidence |
| 10 | Internal Auditor | Verify original and restated results. | RLN-FR-039 | Audit evidence |

**Outputs:** Retroactive release, restated results, tenant remediation, ledger corrections, audit pack.

**Exceptions:** A tenant that cannot be remediated within the period is escalated with a documented
risk acceptance; the original result is never deleted.

### 6.5 RLN-PROC-005 — Major regime change

**Purpose:** Deliver a new regime that replaces or substantially changes an existing pack (for example,
a new e-invoicing model or a new VAT).

**Actors:** Product Management, Regulatory Change Manager, Country Pack Owner, Module Owners, Legal
Counsel, Certification Lead, Release Manager, Tenant Activation Manager.

**Trigger:** A new law or regime with a broad scope and a long lead time.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Product Management | Approve the regime programme and funding. | Roadmap | Programme |
| 2 | Regulatory Change Manager | Build the horizon and the change tree. | RLN-FR-009 | Horizon |
| 3 | Country Pack Owner | Define the pack scope and the transition plan. | RLN-FR-004 | Scope and transition |
| 4 | Module Owners | Assess module, data, and interface impact. | RLN-FR-011, RLN-FR-012 | Impact |
| 5 | Localization Analyst | Author content, layouts, and translations. | RLN-FR-016, RLN-FR-017 | Content |
| 6 | Legal Counsel | Review the regime and the transition. | RLN-FR-018 | Legal review |
| 7 | Certification Lead | Certify the new pack and the coexistence period. | RLN-FR-021, RLN-FR-022 | Certification |
| 8 | Release Manager | Release with a transition calendar. | RLN-FR-024, RLN-FR-037 | Release and calendar |
| 9 | Tenant Activation Manager | Run pilot, canary, and full activation. | RLN-FR-026 to RLN-FR-028 | Active deployment |
| 10 | Country Pack Owner | Retire the old pack after the coexistence period. | RLN-FR-032 | Retirement |

**Outputs:** New regime pack, transition calendar, pilot and full activation, old-pack retirement.

**Exceptions:** A coexistence period with two active packs is allowed only with an explicit
transition rule, a tenant mapping, and a retirement date.

### 6.6 RLN-PROC-006 — Pack retirement

**Purpose:** End a pack or country coverage safely.

**Actors:** Country Pack Owner, Regulatory Change Manager, Tenant Activation Manager, Internal Auditor.

**Trigger:** Regime replacement, country exit, product exit, or consolidation.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Country Pack Owner | Propose retirement with reason and last live date. | RLN-FR-032 | Retirement proposal |
| 2 | Regulatory Change Manager | Confirm the successor or archive plan. | RLN-BR-016 | Approved plan |
| 3 | Tenant Activation Manager | Identify affected tenants and migration path. | RLN-FR-013 | Tenant plan |
| 4 | Country Pack Owner | Execute the retirement and update coverage. | RLN-FR-032 | Executed retirement |
| 5 | Internal Auditor | Verify historical reconstruction and retained evidence. | RLN-FR-039 | Audit evidence |

**Outputs:** Retirement record, tenant migration, updated coverage, retained evidence.

**Exceptions:** A pack with an active deployment cannot be retired until the deployment is migrated or
ended; the block is recorded with RLN-E-022.

### 6.7 RLN-PROC-007 — Tenant activation and notification

**Purpose:** Move a released pack into production for a tenant with a known, communicated, reversible
change.

**Actors:** Tenant Activation Manager, Release Manager, Customer Support Lead, Tenant Administrator.

**Trigger:** A released pack and an approved deployment plan.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Tenant Activation Manager | Confirm scope, release, effective date, and rollback. | RLN-FR-026 | Deployment plan |
| 2 | Tenant Activation Manager | Notify the tenant at the configured lead time. | RLN-FR-028 | Notification |
| 3 | Tenant Administrator | Acknowledge and confirm readiness. | RLN-FR-028 | Acknowledgement |
| 4 | Tenant Activation Manager | Stage and, where required, canary. | RLN-FR-026, RLN-ALG-005 | Staged or canary |
| 5 | Tenant Activation Manager | Activate on the planned date. | RLN-FR-027 | Active deployment |
| 6 | Customer Support Lead | Monitor the first period and collect issues. | RLN-FR-029 | Monitoring record |
| 7 | Tenant Activation Manager | Close the deployment or roll back. | RLN-FR-027 | Closure or rollback |

**Outputs:** Notification, acknowledgement, active deployment, monitoring, closure or rollback.

**Exceptions:** A tenant that does not acknowledge by the deadline receives an escalation; activation
requires an explicit override with evidence.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: the jurisdiction registry (JUR) and the regulatory internationalization
capability (RIN), represented by the local external views in §2.2 and the local contracts in §7.2 and
§7.3. Optional peers: the customization scripting capability (CSL), the payroll plugin capability
(PPL), and every consumer module. Their contracts are defined locally in §7.2 and §7.3; their
degraded modes are defined in §7.7. Every external entity used normatively has a local view in §2.2.
Every event, status, error, and convention used normatively is defined in this file.

RL10n owns the pack catalog, regulatory changes and legal sources, impact assessments, work items,
translation reviews, releases, certifications, deployments, monitoring, coverage, horizon, retirement,
and the localization kit. It does not own jurisdiction nodes, pack resolution, variation points,
bindings, profiles, layouts, module calculations, scripts, payroll plugin code, tenant master data, or
journals.

| Data | Owner | RL10n access | RL10n write behavior |
|---|---|---|---|
| Pack catalog, changes, legal sources, impacts, work items, translation reviews, releases, certifications, deployments, monitoring, coverage, horizon, retirement, kit | RL10n | Read and write | RL10n is the sole writer. |
| Jurisdiction hierarchy and resolution | Jurisdiction registry | Read-only view | Never written by RL10n. |
| Variation points, bindings, profiles, layouts, pack manifests, conformance runs | Regulatory internationalization | Read-only view and manifest publication | RL10n supplies content and evidence; it does not edit RI18n records. |
| Module versions, variation contracts, test suites | Module owner | Read-only view | Never written by RL10n. |
| Legal opinions | Legal counsel | Read-only reference | Never written by RL10n. |
| Tenant identity, contacts, activation scope | Tenant administration | Read-only view | Never written by RL10n. |
| Journals, balances, periods, tax returns, payroll results | Domain modules and General Ledger | None | RL10n calculates nothing and posts nothing; §7.6. |

**Boundary with RI18n.** RI18n defines the variation model and validates the pack manifest. RL10n
produces the content, obtains legal and translation review, tests, certifies, releases, and monitors
it. RL10n does not decide how a binding is structured; it decides what the pack must contain and
whether it is fit to release.

**Boundary with the jurisdiction registry.** The registry owns geography and pack resolution. RL10n
registers a released pack and its effective window through the registry's contract; it does not
resolve which pack applies.

**Boundary with module owners.** Module owners own the calculation and the variation contract. RL10n
coordinates the impact, authoring, and certification work; it does not edit module behavior.

**Boundary with legal counsel.** Legal counsel owns the opinion and interpretation. RL10n records the
opinion, conditions, and limitations and ensures they flow to certification and release notes.

### 7.2 Required Inbound Interfaces

RL10n initiates these requests and notifications and cannot complete the lifecycle gate without the
response or acknowledgement. They are listed as required inbound dependencies because the returned
evidence is a precondition for certification, release, or activation.

#### EXT-RLN-RIN-01 — Publish a pack manifest to RI18n (v1.0.0)

- **Direction:** Outbound request/response (RL10n → RI18n).
- **Dependency:** Required.
- **Owner:** RL10n.
- **Consumer:** RI18n.
- **Purpose:** Publish the manifest for a released pack so RI18n can evaluate compatibility, certify,
  install, and activate it.
- **Trigger:** Release approval or a manifest correction.
- **Request:**

```json
{
  "request_id": "string(64)",
  "pack_code": "OM-EINVOICING-FAWTARA",
  "version": "1.0.0",
  "jurisdictions": ["OM"],
  "domains": ["EINVOICING"],
  "module_versions": [{"module_code": "ACR", "minimum_version": "1.2.0", "maximum_version": "1.9.9"}],
  "dependencies": [],
  "contents": [{"content_type": "LAYOUT", "content_ref": "OM-EINV-LAYOUT-1", "content_hash": "hex64"}],
  "certification_status": "CERTIFIED",
  "effective_from": "2027-04-01",
  "content_hash": "hex64"
}
```

- **Response:** `{"status": "Accepted", "manifest_id": "uuid", "compatibility": "Compatible"}`
- **Success result:** The manifest is accepted and available for compatibility evaluation.
- **Business errors:** RLN-E-017 manifest missing; RLN-E-020 coverage claim; RLN-E-023 evidence.
- **Idempotency:** The key is `request_id`; a replay returns the same manifest. A changed content hash
  creates a new manifest version.
- **Timing:** Before certification and again before deployment.
- **Standalone stub:** A local manifest file with the same fields and a simulated compatibility
  response.
- **Data ownership:** RI18n stores the manifest and its conformance evidence; RL10n retains the
  release and certification records.
- **Conformance scenario:** A manifest with a module range outside the installed version returns
  `Incompatible` and the release is held.

#### EXT-RLN-JUR-01 — Register a released pack (v1.0.0)

- **Direction:** Outbound request/response (RL10n → jurisdiction registry).
- **Dependency:** Required.
- **Owner:** RL10n.
- **Consumer:** Jurisdiction registry.
- **Purpose:** Register a released pack, its domain, version, effective window, and manifest reference
  so the registry can resolve it for consumers.
- **Trigger:** Release.
- **Request:** `{"pack_code": "OM-EINVOICING-FAWTARA", "domain_code": "EINVOICING", "version": "1.0.0", "jurisdiction_codes": ["OM"], "effective_from": "2027-04-01", "manifest_ref": "uuid"}`
- **Response:** `{"status": "Registered", "pack_registry_id": "uuid"}`
- **Success result:** The pack is registered and resolvable for the effective window.
- **Business errors:** RLN-E-017 manifest missing; RLN-E-030 duplicate version.
- **Idempotency:** The key is pack code, domain, and version; a replay returns the same registration.
- **Timing:** At release, before deployment.
- **Standalone stub:** A local registry file with the same fields.
- **Data ownership:** The registry owns the pack registration; RL10n retains the release record.
- **Conformance scenario:** Registering a duplicate version returns RLN-E-030.

#### EXT-RLN-MOD-01 — Request module impact and test support (v1.0.0)

- **Direction:** Outbound request/response (RL10n → module owner → RL10n).
- **Dependency:** Optional.
- **Owner:** Module owner.
- **Consumer:** RL10n.
- **Purpose:** Obtain the module impact, variation contract, test data, and certification support for
  a pack.
- **Trigger:** Impact assessment or certification planning.
- **Request:** `{"change_ref": "string(60)", "module_code": "PYR", "pack_code": "OM-PAYROLL", "requested_artifacts": ["IMPACT", "TEST_DATA", "VARIATION_CONTRACT"]}`
- **Response:** `{"status": "Provided", "impact": {}, "test_data_ref": "string(120)", "variation_contract_ref": "string(120)"}`
- **Success result:** The module owner provides the requested artifacts.
- **Business errors:** RLN-E-008 impact missing; RLN-E-013 test incomplete.
- **Idempotency:** The key is change reference and module code; a replay returns the same artifacts.
- **Timing:** During impact assessment and certification.
- **Standalone stub:** A module declaration and fixture test data supplied by the module owner.
- **Data ownership:** The module owner owns the artifacts; RL10n records the references.
- **Conformance scenario:** A module that cannot provide test data blocks certification with RLN-E-013.

#### EXT-RLN-LEGAL-01 — Request a legal review (v1.0.0)

- **Direction:** Outbound request/response (RL10n → legal counsel → RL10n).
- **Dependency:** Required for statutory packs.
- **Owner:** Legal counsel.
- **Consumer:** RL10n.
- **Purpose:** Obtain a recorded legal opinion on the source, interpretation, conditions, and
  limitations for a pack or change.
- **Trigger:** Certification or a material change.
- **Request:** `{"pack_code": "OM-PAYROLL", "change_ref": "string(60)", "jurisdictions": ["OM"], "questions": ["string"], "sources": ["string"]}`
- **Response:** `{"opinion_ref": "string(120)", "status": "Approved", "conclusion": "string", "conditions": [], "limitations": "string", "reviewer": "string", "issued_on": "date"}`
- **Success result:** An approved opinion with conditions and limitations.
- **Business errors:** RLN-E-012 legal review missing or rejected.
- **Idempotency:** The key is pack code and change reference; a replay returns the same opinion.
- **Timing:** Before certification and before release.
- **Standalone stub:** A recorded legal review form with the same fields, signed by counsel.
- **Data ownership:** Legal counsel owns the opinion; RL10n records the reference and conditions.
- **Conformance scenario:** A pack without an approved opinion cannot certify (RLN-E-012).

#### EXT-RLN-TENANT-01 — Publish an activation notice (v1.0.0)

- **Direction:** Outbound notification (RL10n → tenant administration / customer channel).
- **Dependency:** Required for activation.
- **Owner:** RL10n.
- **Consumer:** Tenant administration and the customer notification channel.
- **Purpose:** Notify affected tenants of a release, effective date, changes, required actions,
  support contact, and rollback plan.
- **Trigger:** Deployment planning.
- **Request:** `{"release_id": "uuid", "tenant_ids": ["uuid"], "effective_date": "date", "changes": [], "actions": [], "support_contact": "string", "rollback_plan": "string"}`
- **Response:** `{"notification_id": "uuid", "delivered": true, "acknowledged": false}`
- **Success result:** The notice is delivered and acknowledgement is tracked.
- **Business errors:** RLN-E-018 activation without notification; RLN-E-024 tenant scope.
- **Idempotency:** The key is release and tenant; a replay returns the same notification.
- **Timing:** At or before the configured lead time.
- **Standalone stub:** A local notification log with the same fields.
- **Data ownership:** The tenant channel owns delivery; RL10n records the notice and acknowledgement.
- **Conformance scenario:** Activation before the lead-time notification returns RLN-E-018.

### 7.3 Provided Outbound Interfaces

#### EXT-RLN-AUD-01 — Export lifecycle evidence (v1.0.0)

- **Direction:** Outbound request (RL10n → audit/archive capability).
- **Dependency:** Optional.
- **Owner:** RL10n.
- **Consumer:** Audit/archive capability.
- **Purpose:** Export the lifecycle from change to retirement with actors, timestamps, approvals,
  reviews, certifications, releases, deployments, and monitoring.
- **Trigger:** Audit, regulator inquiry, or retention event.
- **Request:** `{"tenant_id": "uuid", "from_date": "date", "to_date": "date", "scope": "PACK|COUNTRY|TENANT", "format": "JSON|CSV|PDF"}`
- **Response:** `{"export_id": "uuid", "status": "Completed", "evidence_hash": "hex64", "record_count": 0}`
- **Success result:** A complete export with a hash and a record manifest.
- **Business errors:** RLN-E-023 missing evidence; RLN-E-024 tenant scope.
- **Idempotency:** The key is `export_id`; a replay returns the same export.
- **Timing:** On demand or at period close.
- **Standalone stub:** A local signed export file with the same fields.
- **Data ownership:** The archive owns the exported copy; RL10n retains the source evidence.
- **Conformance scenario:** An export for a closed pack includes every lifecycle gate and a hash that
  verifies.

### 7.4 Published Events

| Event | Trigger | Payload (business fields) | Consumers |
|---|---|---|---|
| `evt.rln.change.captured` | A change is captured. | change ref, jurisdiction, domain, class, effective date | Regulatory platform, module owners |
| `evt.rln.impact.assessed` | An impact assessment is approved. | change ref, packs, modules, severity, effort | Module owners, product management |
| `evt.rln.pack.certified` | A pack release is certified. | pack, version, module versions, conditions, expiry | Release management, RI18n |
| `evt.rln.pack.released` | A pack release is released. | pack, version, effective date, manifest, notes | Jurisdiction registry, RI18n, tenants |
| `evt.rln.pack.activated` | A deployment becomes active. | tenant, pack, version, scope, activation date | Consumer modules, support, audit |
| `evt.rln.pack.retired` | A pack is retired. | pack, version, last live date, successor | Consumer modules, audit |

### 7.5 Consumed Events

| Event | Source | Business meaning | RL10n reaction |
|---|---|---|---|
| `evt.rin.conformance.completed` | Regulatory internationalization | A pack/module conformance run finished. | Update the certification evidence and release readiness. |
| `evt.rin.binding.activated` | Regulatory internationalization | A binding became effective. | Confirm the release matches the active binding; update monitoring. |
| `evt.jur.pack.published` | Jurisdiction registry | A pack version was registered or retired. | Reconcile the registry with the release catalog. |
| `evt.tenant.profile.changed` | Tenant administration | A tenant's jurisdictions, languages, or status changed. | Reassess deployment scope and notifications. |
| `evt.csl.script.published` | Customization scripting | A script version changed. | Reassess packs that depend on the script. |

A consumed event is a trigger, not a source of truth. RL10n re-reads the authoritative state through
the relevant local contract before it changes a release, certification, or deployment.

### 7.6 General Ledger Posting Contract

**RL10n posts no journal entries.** It owns no ledger account, posting template, or accounting
period. Its outputs are pack releases, certifications, deployment records, notifications, monitoring
records, and lifecycle evidence. The accounting consequences of a regulatory change are posted by the
module that owns the transaction:

| Regulatory output | Posting owner | Contract |
|---|---|---|
| A changed statutory amount or rate | The module that calculates it (for example payroll, ACP, ACR, or tax) | The module posts its own journal; RL10n supplies the release and evidence. |
| A retroactive correction | The module that owns the result and the ledger's correction path | RL10n supplies the restatement evidence; the ledger owner posts the correction. |
| A filing or penalty | The filing module and the ledger | The module posts any liability; RL10n posts nothing. |
| A tenant activation | No posting | Activation changes behavior, not balances. |

If a consumer asks RL10n for a journal, the answer is always "not owned." Any request that would
require RL10n to write a ledger entry is rejected with RLN-E-024 and routed to the transaction owner.

### 7.7 Standalone and Degraded Modes

| Missing peer | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| Jurisdiction registry | Local country list and manual pack registration. | Pack scope, release, and effective window. | Allowed for a pilot; resolution is manual and flagged. |
| Regulatory internationalization | Local manifest file and manual conformance evidence. | Materials, certification, and deployment evidence. | Allowed for a pilot; activation requires a manual gate. |
| Module owner | Manual impact declaration and fixture test data. | Impact and test evidence. | Allowed when the module owner signs the declaration. |
| Legal counsel | Recorded legal review form signed by counsel. | Opinion, conditions, and limitations. | Allowed; the form is the legal evidence. |
| Tenant administration | Single-tenant fixture and manual notification log. | Tenant scope and notification records. | Allowed for acceptance and a single pilot tenant. |
| Audit/archive | Local signed export file. | Full lifecycle evidence and hash. | Allowed; the export is the audit copy. |

A degraded mode is always visible on the release and deployment record. RL10n never presents a manual
registration or a fixture as if it were a production certification.

### 7.8 Contract Test Scenarios

1. **Change to activation:** A routine change is captured, assessed, authorized, certified, released,
   notified, and activated; every gate has an actor, timestamp, and evidence.
2. **Missing legal review:** A release without an approved legal review is blocked with RLN-E-012.
3. **Missing translation review:** An Arabic/English layout without an approved translation review is
   blocked with RLN-E-011.
4. **Certification conflict:** The author attempts to certify their own pack; the module rejects it
   with RLN-E-014.
5. **Activation without notification:** A deployment is activated before the lead-time notice; the
   module blocks it with RLN-E-018 unless an approved override exists.
6. **Retroactive restatement:** A retroactive change without a plan is blocked with RLN-E-028; with a
   plan, the original and restated results are both retained.
7. **Emergency post-review:** An emergency release without a post-review within the window is flagged
   with RLN-E-027.
8. **Retirement with active deployment:** A pack with an active deployment cannot retire until the
   deployment is migrated; the block is RLN-E-022.


---

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| RLN-RPT-001 | Coverage matrix | Country × domain × module | As-of date, country, domain, module | Status, pack, release, certification, target date | Proves the certified coverage claim and exposes gaps. |
| RLN-RPT-002 | Regulatory change backlog | Change | Date range, jurisdiction, class, status | Source, effective date, priority, owner, next action | Drives the localization queue and shows ageing. |
| RLN-RPT-003 | Lead time | Change × release | Date range, country, domain | Publication/intake date, first activation, lead time, deferral period | Measures the factory's speed and the effect of the kit. |
| RLN-RPT-004 | Certification status | Release × module version | Date range, pack, country, module | Test result, legal review, translation review, conditions, expiry | Proves the release gate is satisfied. |
| RLN-RPT-005 | Release calendar | Release | Date range, country, pack | Effective date, statutory date, committed date, status, conflicts | Prevents missed dates and release collisions. |
| RLN-RPT-006 | Deployment and activation status | Tenant × scope × release | As-of date, country, tenant | State, planned date, activated date, rollback, notification, acknowledgement | Reconciles active packs to the tenant footprint. |
| RLN-RPT-007 | Pack health and freshness | Pack × release | As-of date, country, pack | Last review, freshness age, status, error trend, next action | Identifies stale or risky packs. |
| RLN-RPT-008 | Legal review queue | Pack × change | Date range, jurisdiction, status | Source, reviewer, requested date, due date, conditions | Shows legal bottlenecks and expiring opinions. |
| RLN-RPT-009 | Translation review status | Pack × language | Date range, country, language | Content scope, reviewer, status, date, evidence | Proves translated statutory text is reviewed. |
| RLN-RPT-010 | Localization KPI dashboard | Country × domain × period | Period, country, domain | Lead time, coverage, pass rate, on-time rate, rework, cost per pack | Manages the factory against its targets. |
| RLN-RPT-011 | Retirement pipeline | Pack × retirement | As-of date, country, status | Reason, last live date, successor, affected tenants, evidence | Controls end-of-life and prevents orphaned packs. |
| RLN-RPT-012 | Audit evidence index | Lifecycle record × period | Date range, pack, country, tenant | Record type, object, version, actor, timestamp, hash, retention | Proves the lifecycle is auditable end to end. |
| RLN-RPT-013 | Tenant notification and remediation | Tenant × release | Date range, country, status | Notice date, acknowledgement, required action, remediation owner, deadline | Proves tenants were informed and remediated. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id`; a cross-tenant report is available only to a platform
   auditor role and is itself audited.
2. Every report shows the as-of date and the release, certification, and deployment versions used.
3. A coverage or KPI report never substitutes a manual estimate for a lifecycle record; a missing
   source is reported as incomplete.
4. A legal review queue shows the source language and the reviewer's jurisdiction qualification.
5. A release calendar highlights a conflict between a statutory date, a committed date, a blackout,
   and a planned release.
6. Reports that include personal or statutory identifiers apply the configured masking.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Pack scope and roadmap | Country Pack Owner | Regulatory Change Manager | Product Management | Internal Auditor |
| Change triage | Regulatory Change Manager | Country Pack Owner | Regulatory Change Manager | Internal Auditor |
| Impact assessment | Country Pack Owner | Module Owner and Regulatory Change Manager | Regulatory Change Manager | Internal Auditor |
| Pack authoring | Localization Analyst | Country Pack Owner | Localization Analyst | Internal Auditor |
| Legal review | Legal Counsel | Legal Counsel (second reviewer for high risk) | Legal Counsel | Internal Auditor |
| Translation review | Localization Analyst | Qualified reviewer | Localization Analyst | Internal Auditor |
| Certification | Certification Lead | Head of Regulatory Compliance and Legal Counsel | Certification Lead | Internal Auditor |
| Release | Release Manager | Country Pack Owner and Regulatory Change Manager | Release Manager | Internal Auditor |
| Tenant activation | Tenant Activation Manager | Tenant Administrator | Tenant Activation Manager | Internal Auditor |

No actor may author and certify the same pack alone, approve their own release, or activate a
deployment they certified. A high-risk change requires a second legal reviewer and an executive
sponsor. A certifier may not approve their own certification; a second approver is mandatory for a
PASSED or CONDITIONAL outcome.

### 9.2 Approval Matrix

| Change or gate | Legal review | Pack owner | Regulatory change manager | Executive sponsor | Tenant approval |
|---|---|---|---|---|---|
| Routine change | Required | Required | Required | Not required | If tenant-scoped |
| New country pack | Required | Required | Required | Required | Pilot tenants |
| Emergency change | Required before activation | Required | Required | Required | Affected tenants |
| Retroactive change | Required | Required | Required | Required | Affected tenants |
| Major regime change | Required | Required | Required | Required | Pilot and full scope |
| Certification | Required | Required | Advisory | Not required | Not applicable |
| Release | Advisory | Required | Required | Not required | Not applicable |
| Retirement | Advisory | Required | Required | If customer-impacting | Affected tenants |

### 9.3 Audit Trail

Every capture, triage, assessment, approval, work-item transition, legal review, translation review,
test result, certification, release, deployment, suspension, rollback, retirement, notification, and
remediation records the actor, role, timestamp, tenant, object, prior and new state, reason, source,
and evidence hash. The audit trail is append-only. A released record, certification, or deployment is
never edited in place; a new version is created. Audit records are retained for the configured period
and are not deleted while a legal hold applies.

### 9.4 Reconciliation and Period Controls

1. **Coverage reconciliation.** Every `CERTIFIED` cell references a released pack and a valid
   certification; the count matches the certified-pack count.
2. **Release reconciliation.** Every released pack has a certification, a manifest, release notes, and
   a registry registration.
3. **Deployment reconciliation.** Every active deployment references a released pack, a notification,
   and a rollback release.
4. **Change reconciliation.** Every closed change has a delivered release or a documented no-change
   decision; every open change has an owner and next action.
5. **KPI reconciliation.** Every KPI traces to lifecycle records; a missing source is reported as an
   incomplete KPI, not zero.
6. **Period control.** A release activated inside a closed accounting period is flagged; any
   accounting correction is routed to the ledger owner and is not posted by RL10n.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Country pack and scope | Life of the pack plus the configured evidence period | Yes | Retained after retirement for reconstruction. |
| Regulatory change and legal source | Configured evidence period | Yes | Source URL and retrieval date retained. |
| Impact assessment | Configured evidence period | Yes | Includes effort and severity. |
| Legal opinion | Configured evidence period, not less than the pack life | Yes | Conditions and limitations retained. |
| Translation review | Configured evidence period | Yes | Reviewer and evidence retained. |
| Test results and certification | Life of the release plus the configured evidence period | Yes | Bound to module and pack versions. |
| Release, deployment, notification, remediation | Configured evidence period | Yes | Activation and tenant evidence retained. |
| Monitoring and KPI records | Configured evidence period | Yes | Source records retained for recomputation. |

RL10n is not a legal archive. It retains the evidence needed to prove the lifecycle and reproduce a
regulatory result; the organization's records-retention policy and the relevant authority's rules
determine the final period.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| RLN-CFG-001 | Coverage status model | list(enum) | REQUIRED, CERTIFIED, CONDITIONAL, ABSENT, RETIRED, NOT_APPLICABLE | Platform | Defines the coverage matrix statuses. |
| RLN-CFG-002 | Change classes | list(enum) | ROUTINE, EMERGENCY, RETROACTIVE, NEW_REGIME, CLARIFICATION | Platform | Defines the workflows and service levels. |
| RLN-CFG-003 | Triage accept threshold | integer | 8 | Platform | Minimum priority score to accept a change. |
| RLN-CFG-004 | Triage defer threshold | integer | 4 | Platform | Minimum score to defer rather than reject. |
| RLN-CFG-005 | Emergency post-review window | duration (days) | 10 | Platform | Deadline for the emergency post-implementation review. |
| RLN-CFG-006 | Retroactive review window | duration (days) | 30 | Platform | Deadline for the retroactive post-implementation review. |
| RLN-CFG-007 | Tenant notification lead time | duration (days) | 30 | Tenant | Minimum notice before activation. |
| RLN-CFG-008 | Pack review cadence | duration (days) | 180 | Country | Expected freshness review interval. |
| RLN-CFG-009 | Certification validity | duration (days) | 365 | Platform | Maximum life of a certification without re-review. |
| RLN-CFG-010 | Conditional certification expiry | duration (days) | 90 | Platform | Maximum life of a condition. |
| RLN-CFG-011 | Legal review validity | duration (days) | 365 | Country | Maximum age of a legal opinion before renewal. |
| RLN-CFG-012 | Canary percentage | integer (0–100) | 10 | Tenant | Share of tenants in a canary deployment. |
| RLN-CFG-013 | High-risk canary policy | enum(REQUIRED/ADVISORY/OFF) | REQUIRED | Platform | Whether a high-risk release needs a canary. |
| RLN-CFG-014 | Release blackout periods | list(date range) | none | Tenant | Periods when activation is restricted. |
| RLN-CFG-015 | Supported translation languages | list(ISO 639-1) | ar, en | Country | Languages requiring review. |
| RLN-CFG-016 | Legal reviewer qualification | string(120) | jurisdiction-qualified counsel | Country | Required qualification for the legal review. |
| RLN-CFG-017 | KPI period | enum(MONTH/QUARTER/YEAR) | QUARTER | Platform | Reporting period for the KPI dashboard. |
| RLN-CFG-018 | Lead-time start basis | enum(PUBLICATION/INTAKE) | PUBLICATION | Platform | Whether lead time starts at publication or intake. |
| RLN-CFG-019 | Evidence retention period | duration (years) | 10 | Tenant | Minimum retention for lifecycle evidence. |
| RLN-CFG-020 | Emergency sponsor role | string(80) | EXECUTIVE_SPONSOR | Platform | Role required to approve an emergency change. |
| RLN-CFG-021 | Remediation deadline | duration (days) | 30 | Tenant | Deadline for tenant remediation after an impact event. |
| RLN-CFG-022 | Coverage target | percentage | 100.0 | Platform | Target for the coverage KPI. |

Configuration changes are effective-dated and approved. A configuration change that alters a
statutory outcome is treated as a regulatory change and follows the same lifecycle.

---

## 11. Edge Cases and Error Handling

1. **A law changes on the day it is published.** The emergency path applies; the legal basis, sponsor,
   rollback plan, and post-review are recorded, and the certification may be conditional on the
   remaining tests.
2. **A statutory effective date is earlier than the publication date.** The change is retroactive; the
   restatement plan and correction routing are required before activation.
3. **A pack is certified but the module version changes before release.** The certification is bound to
   the tested module version; a new certification is required for the new version.
4. **A translation is approved but the source changes.** The translation review is invalidated and a new
   review is required before release.
5. **A legal opinion expires during a release.** The release is blocked with RLN-E-012 until the opinion
   is renewed.
6. **A tenant is acquired or merged during a deployment.** The scope is re-confirmed; the old tenant's
   evidence is retained and the new tenant receives a fresh notification.
7. **A release is activated but a defect appears.** The deployment is suspended, tenants are notified,
   remediation is opened, and a rollback is available.
8. **A pack is retired while a tenant still uses it.** Retirement is blocked with RLN-E-022 until the
   tenant is migrated or an approved exception is recorded.
9. **A change is deferred past its statutory date.** The risk is escalated to the executive sponsor;
   the deferral cannot silently become a miss.
10. **A certification condition expires without closure.** The pack is flagged and new deployments are
    blocked with RLN-E-031.
11. **A legal source is superseded.** The pack is re-assessed with RLN-E-035; a corrected release is
    scheduled.
12. **A KPI source record is missing.** The KPI is marked incomplete, not zero, and the data owner is
    notified.
13. **A tenant does not acknowledge a notification.** Activation requires an explicit override with
    evidence; the override is reported.
14. **A release calendar conflict cannot be resolved.** The regulatory change manager escalates; the
    release is not silently moved past the statutory date.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. The organization has named country pack owners and a regulatory change manager with the authority
   to triage and prioritize.
2. Legal counsel can review each pack and each material change within the configured service level.
3. Qualified translators and reviewers are available for every required language.
4. Module owners provide the impact, test data, and certification support needed by the lifecycle.
5. Tenants can be identified and notified through a controlled channel.
6. The organization accepts that a conditional certification is a temporary, visible exception, not a
   permanent substitute for a full certification.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| RLN-OQ-001 | What are the target lead times by change class? | Planning and customer commitments. | Set per class with product and legal; measure from publication and from intake. |
| RLN-OQ-002 | How often should each country pack be reviewed when no change is known? | Freshness and cost. | Default 180 days; shorten for high-volatility regimes. |
| RLN-OQ-003 | Who is qualified to approve a translation for legal effect? | Legal risk. | Jurisdiction-qualified counsel approves; an accredited translator produces. |
| RLN-OQ-004 | How long should a conditional certification be allowed to live? | Compliance risk. | Default 90 days; require a closure plan and an executive exception beyond that. |
| RLN-OQ-005 | Should a customer commitment ever precede the statutory date? | Commercial flexibility vs compliance. | Allow only with an executive sponsor and a documented customer agreement. |
| RLN-OQ-006 | How should a coexistence period with two active packs be controlled? | Double-run risk. | Require an explicit transition rule, tenant mapping, and a retirement date. |
| RLN-OQ-007 | What is the post-review window for an emergency change? | Learning and accountability. | Default 10 days; shorten for critical changes. |
| RLN-OQ-008 | How should retroactive corrections interact with closed periods? | Accounting and audit. | Preserve original results, present restated results separately, route corrections through the ledger owner. |
| RLN-OQ-009 | Which KPIs are contractual commitments to customers? | Commercial risk. | Start with coverage and on-time release; add lead time once stable. |
| RLN-OQ-010 | How should the localization kit be governed across country teams? | Consistency and cost. | One platform-owned kit with country extensions; review after every major pack. |
| RLN-OQ-011 | Who owns the regulatory horizon for countries without a pack owner? | Missed signals. | Assign a regional owner until a country pack owner is named. |
| RLN-OQ-012 | How should a legal source that is not publicly available be evidenced? | Audit and transparency. | Record the source, the holder, the retrieval date, and the limitation; do not invent a public URL. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | UAE e-invoicing portal | UAE Ministry of Finance | https://mof.gov.ae/en/about-us/initiatives/einvoicing/ | Example of a phased regime with a certification and release lifecycle | 2026-12-08 |
| S2 | ZATCA e-invoicing | Zakat, Tax and Customs Authority | https://zatca.gov.sa/en/E-Invoicing/Pages/default.aspx | Example of a technical conformance and onboarding gate | 2026-12-08 |
| S3 | Oman Fawtara e-invoicing portal | Oman Tax Authority | https://tms.taxoman.gov.om/portal/e-invoicing | Example of a dated national rollout with service providers | 2026-12-08 |
| S4 | Bahrain National Bureau for Revenue | Bahrain NBR | https://www.nbr.gov.bh/ | Example of a tax authority publication and filing regime | 2026-12-08 |
| S5 | Qatar General Tax Authority | Qatar GTA | https://gta.gov.qa/en/ | Example of a tax authority portal and taxpayer guidance | 2026-12-08 |
| S6 | Kuwait Public Authority for Manpower | Kuwait PAM | https://www.manpower.gov.kw/ | Example of a labour authority with employer obligations | 2026-12-08 |
| S7 | ISO 9001:2015 quality management | International Organization for Standardization | https://www.iso.org/standard/62085.html | Change control, documented information, and continual improvement concepts | 2026-12-08 |
| S8 | ISO 31000:2018 risk management | International Organization for Standardization | https://www.iso.org/standard/65694.html | Risk assessment and risk acceptance concepts for deferrals and exceptions | 2026-12-08 |
| S9 | ISO 3166 country codes | International Organization for Standardization | https://www.iso.org/iso-3166-country-codes.html | Country code conventions for the coverage matrix | 2026-12-08 |

### 13.2 Derivation Notes

1. **The lifecycle is derived from the corpus's own regulatory modules.** UPR, SRC, UEI, ZAT, VAT,
   and GED already contain rule packs, legal sources, effective dates, and certification language;
   RL10n generalizes their release and maintenance practice into one operating model.
2. **The distinction between RI18n and RL10n is deliberate.** RI18n is the extensibility model; RL10n
   is the factory that fills and maintains it. Merging them would make the framework responsible for
   legal content and release cadence, which is an organizational conflict.
3. **Certification is a business gate, not a test-run report.** The specification requires a legal
   review, a translation review, a conformance run, and an independent certifier because a green test
   suite alone does not prove a pack is lawful or fit for a tenant.
4. **The coverage matrix is evidence-derived.** It exists to prevent a sales claim of "GCC coverage"
   from outrunning the certified reality.
5. **Emergency and retroactive paths are not shortcuts.** They change the sequencing and the review
   window, not the evidence standard.
6. **No vendor source code, repository, database schema, or internal design was used.** The model is
   derived from public authority guidance, public standards, and first-principles operating-model
   analysis.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| RLN-FR-001 | Maintain a country-pack catalog | Must | 3.1 |
| RLN-FR-002 | Maintain a coverage matrix | Must | 3.1 |
| RLN-FR-003 | Publish a localization roadmap | Should | 3.1 |
| RLN-FR-004 | Define pack scope and ownership | Must | 3.1 |
| RLN-FR-005 | Capture a regulatory change | Must | 3.2 |
| RLN-FR-006 | Link a legal source | Must | 3.2 |
| RLN-FR-007 | Classify a regulatory change | Must | 3.2 |
| RLN-FR-008 | Triage a regulatory change | Must | 3.2 |
| RLN-FR-009 | Maintain a regulatory horizon | Must | 3.2 |
| RLN-FR-010 | Defer or reject a change with reason | Must | 3.2 |
| RLN-FR-011 | Assess module impact | Must | 3.3 |
| RLN-FR-012 | Assess data and migration impact | Must | 3.3 |
| RLN-FR-013 | Assess tenant and customer impact | Must | 3.3 |
| RLN-FR-014 | Estimate effort and cost | Should | 3.3 |
| RLN-FR-015 | Create a localization work item | Must | 3.4 |
| RLN-FR-016 | Author pack content to standard | Must | 3.4 |
| RLN-FR-017 | Review statutory text and translation | Must | 3.4 |
| RLN-FR-018 | Obtain legal review | Must | 3.4 |
| RLN-FR-019 | Handle legal ambiguity and conditions | Must | 3.4 |
| RLN-FR-020 | Define certification test scenarios | Must | 3.5 |
| RLN-FR-021 | Execute certification tests | Must | 3.5 |
| RLN-FR-022 | Certify a pack release | Must | 3.5 |
| RLN-FR-023 | Record certification evidence | Must | 3.5 |
| RLN-FR-024 | Version and release a pack | Must | 3.6 |
| RLN-FR-025 | Publish release notes and impact | Must | 3.6 |
| RLN-FR-026 | Stage a deployment | Must | 3.6 |
| RLN-FR-027 | Activate, suspend, and roll back a deployment | Must | 3.6 |
| RLN-FR-028 | Notify tenants | Must | 3.6 |
| RLN-FR-029 | Monitor pack health and usage | Must | 3.7 |
| RLN-FR-030 | Monitor the regulatory horizon | Must | 3.7 |
| RLN-FR-031 | Manage expiry and supersession | Must | 3.7 |
| RLN-FR-032 | Retire a pack, country, or regime | Must | 3.7 |
| RLN-FR-033 | Maintain the localization kit | Should | 3.7 |
| RLN-FR-034 | Fast-track an emergency change | Must | 3.8 |
| RLN-FR-035 | Handle a retroactive change | Must | 3.8 |
| RLN-FR-036 | Remediate tenant impact | Must | 3.8 |
| RLN-FR-037 | Maintain the localization calendar | Must | 3.9 |
| RLN-FR-038 | Measure lead time, coverage, and quality | Must | 3.9 |
| RLN-FR-039 | Audit the localization lifecycle | Must | 3.9 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Activation** | The moment a deployed pack becomes effective for a tenant or scope. |
| **Canary** | A limited deployment used to compare a new release with the current one before full activation. |
| **Certification** | The evidence-backed decision that a pack release is fit for a module version and scope. |
| **Change class** | Routine, emergency, retroactive, new regime, or clarification. |
| **Conditional certification** | A certification with a named, owned, unexpired condition that allows release with disclosure. |
| **Country pack** | A governed set of regulatory content and tests for a country or jurisdiction group. |
| **Coverage cell** | One country × domain × module combination in the coverage matrix. |
| **Deployment** | The staged, canary, or full activation of a release for a tenant or scope. |
| **Freshness** | The degree to which a pack reflects current law and authority guidance. |
| **Horizon** | The forward-looking register of published, proposed, and anticipated changes. |
| **Impact assessment** | The structured analysis of a change's effect on modules, packs, data, tenants, and filings. |
| **Lead time** | Elapsed time from publication or intake to first activation. |
| **Legal review** | The recorded opinion of counsel on the source, interpretation, and conditions of a pack. |
| **Localization kit** | Reusable templates, checklists, test packs, fixtures, and lessons for producing a pack. |
| **On-time release** | Activation on or before the statutory effective date or the committed customer date. |
| **Release** | A versioned, approved pack made available for deployment. |
| **Remediation** | The correction and confirmation work for a tenant affected by a suspension, rollback, or retroactive change. |
| **Retirement** | The controlled end of life of a pack, country, or regime. |
| **Retroactive change** | A change whose effective date precedes its approval. |
| **Triage** | The decision to accept, defer, reject, or merge a change into the backlog. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create the country-pack catalog with owner, scope, status, release, and legal basis.
- [ ] Create the coverage matrix with evidence-derived statuses.
- [ ] Create the regulatory change register, legal sources, and horizon.
- [ ] Implement triage, classification, prioritization, deferral, and rejection.
- [ ] Implement impact assessment for modules, data, tenants, effort, and severity.
- [ ] Implement localization work items, owners, dependencies, and acceptance criteria.
- [ ] Implement legal review and translation review records.
- [ ] Implement certification test planning, execution, decision, conditions, and expiry.
- [ ] Implement release versioning, notes, manifest publication, and registry registration.
- [ ] Implement deployment staging, canary, activation, suspension, and rollback.
- [ ] Implement tenant notification and acknowledgement.
- [ ] Implement monitoring, freshness, expiry, and remediation.
- [ ] Implement retirement with successor and archive evidence.
- [ ] Implement emergency and retroactive paths with post-reviews.
- [ ] Implement the localization kit and KPI reporting.
- [ ] Implement the reports in §8 and the controls in §9.
- [ ] Implement the configuration parameters in §10 and the degraded modes in §7.7.
- [ ] Recompute the worked examples in §4 and §5 and verify every evidence hash.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All RL10n tables use PostgreSQL `NUMERIC` for money, effort, and
   percentage values. No `money`, `real`, `double precision`, `float4`, or `float8` column is used for
   a business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Effort, cost, percentages, and KPI values use
   exact decimal arithmetic; binary floating point is not used. JSON payloads carry decimals as
   strings.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
   `CountryPack`, `RegulatoryChange`, `LegalSource`, `RegulatoryHorizonItem`, and `LocalizationKit`
   are global reference entities and carry no tenant data.
4. **Immutability.** Released packs, certifications, deployments, and audit records are immutable; a
   change creates a new version.
5. **Dates.** Stored business dates are ISO 8601 Gregorian dates; effective windows are closed-open.
6. **Time.** Timestamps are stored with time zone and displayed in the tenant's configured zone.
7. **Hashes.** Content and evidence hashes use the configured digest method and are stored as
   lowercase hexadecimal.
8. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, the report reconciliation in §9.4, and a sample lifecycle audit.

---

