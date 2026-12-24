# Regulatory Jurisdiction Internationalization — Correlation and Decision Register

**Version:** 1.1.0  
**Date:** 2026-12-09  
**Status:** Analysis for decision; not normative for any module  
**Scope:** Correlates the attached RI18n/RL10n glossary, architectural checklist, and ADR template with
the existing 36-module corpus, the RI18n/RL10n design, and the jurisdiction/rule-pack specifications  
**Companion documents:** `_meta/ri18n-rl10n-design.md`, `RI18n/SPEC.md`, `RL10n/SPEC.md`,
`RegulatoryJurisdiction/SPEC.md`, `_meta/implementation-profile.md`,
`_meta/terminology-and-procedure.md`

---

## 1. Executive Summary

The attached document and this corpus agree on the **architectural direction**:

- Do not scatter country branches through business logic.
- Separate the jurisdiction-agnostic core from jurisdiction-specific rules.
- Version legal content, date it, review it, and keep evidence.
- Resolve jurisdiction explicitly and propagate it.
- Keep legal copy and regulated capabilities outside compiled code.
- Test each jurisdiction rule and require legal sign-off before activation.

They differ mainly in **layer and runtime**:

| Dimension | Attached document | Current corpus |
|---|---|---|
| Primary layer | Platform architecture: gateways, storage, policy service, CI/CD | Business-domain functional specifications: decisions, rules, evidence, interfaces |
| RI layer | `RI18n` architectural readiness | `RIN` (RI18n) business variation model, plus JUR geography and CSL logic |
| RL layer | `RL10n` jurisdiction-specific implementation | `RLN` localization factory, plus country packs and domain modules that calculate/file/post |
| Runtime decision | Central Policy Engine returns directives | JUR resolves packs, RIN resolves bindings, domain modules enforce; no unified policy-decision service |
| Jurisdiction input | Actor/request context, verified residency, IP/billing signals | Legal entity, scope, population, domain, module, as-of date; no actor/request context or signal precedence |
| Safe default | Strictest configured baseline | Mandatory rule blocks with `Incomplete`; ambiguous cases return `Conflicted`; non-mandatory fallback only if allowed |

**The four genuine gaps are:**

1. A runtime **Policy Engine / decision contract**.
2. A first-class **Jurisdiction Context** for actor, request, and record.
3. **Data residency / cross-border enforcement** at the storage and sub-processor layer.
4. Generic **consent, data-subject rights, and age-gating** primitives.

**The terminology conflict is resolved.** The canonical terms are **RI18n** (Regulatory
Internationalization) and **RL10n** (Regulatory Localization). `RI10n` was entered in error and is not
used. Module IDs remain `RIN` and `RLN`.

**One substantive conflict remains:** **safe-default semantics.** “Strictest baseline” is appropriate
for privacy and retention, but it is dangerous for tax, payroll, and statutory filing, where the
correct default is to **block**, not to guess a stricter foreign rule.

**Recommended direction:** keep `RIN` and `RLN` as the module IDs, add a new **Regulatory Policy
Engine (RPE)** module for context and decisions, add a **Privacy, Consent, and Data Subject Rights
(PRV)** module if that scope is in, and keep data-residency enforcement in a platform architecture
profile/ADR rather than in 36 business specs.

---

## 2. Terminology Correlation

| Attached term | Current corpus equivalent | Status | Comment |
|---|---|---|---|
| **RI18n (Regulatory Internationalization)** | `RIN` module, product shorthand `RI18n`; `_meta/ri18n-rl10n-design.md` | **Aligned** | Canonical term confirmed on 2026-12-09. `RI10n` was a typo and is not used. Module ID remains `RIN`. |
| **RL10n (Regulatory Localization)** | `RLN` module, product shorthand `RL10n`; country packs and domain modules | **Partial** | The repo’s RLN is a **localization factory** (catalog, change intake, legal review, certification, release, monitoring). The actual jurisdiction-specific implementation is distributed across packs and domain modules, not contained in RLN alone. |
| **Jurisdiction Context** | JUR scope/pack resolution plus the RIN coordinate: `tenant_id`, `legal_entity_id`, `scope_type`, `scope_ref`, `domain_code`, `module_code`, `population_ref`, `as_of_date`, `known_as_of` | **Partial** | The corpus has legal-entity/scope/as-of context. It does not have actor/request context, verified residency, billing/IP signals, source precedence, or a signed envelope. |
| **Policy Engine / Rule Evaluator** | JUR resolution (`JUR-FR-024`–`JUR-FR-029`), RIN binding resolution (`RIN-FR-007`–`RIN-FR-013`), CSL scripts | **Gap** | There is no single runtime service that takes a Jurisdiction Context and returns allow/deny, retention TTL, storage region, consent, and disclosure directives. The current model resolves **content bindings**, not **policy decisions**. |

### 2.1 Naming note (confirmed)

**RI18n** is the canonical term for Regulatory Internationalization, and **RL10n** is the canonical
term for Regulatory Localization. The earlier `RI10n` was a typing error and must not be used in the
corpus. The module IDs remain `RIN` and `RLN`; the directory names remain `RI18n/` and `RL10n/`.

---

## 3. Architectural Checklist Correlation

Status legend: **Aligned** = already specified; **Partial** = present but incomplete; **Gap** = not
specified; **Conflict** = incompatible choice needing a decision.

| # | Attached checklist item | Current corpus position | Status | Recommendation |
|---|---|---|---|---|
| 1 | No hard-coded region branches | RIN variation points; domain modules declare jurisdiction variation; “no country branch” goal in the design | **Aligned** | Add an automated conformance check that flags country/region branching in module rules; keep it a review gate, not a runtime rule. |
| 2 | Explicit Jurisdiction Context propagation | RIN coordinate is passed in module interfaces; JUR returns resolution evidence; events carry tenant and scope in many modules | **Partial** | Define a versioned `JurisdictionContext` envelope, a canonical hash, and a propagation rule for synchronous calls, async events, and background jobs. |
| 3 | Region-aware storage and compute routing | Not specified; `implementation-profile.md` covers PostgreSQL, exact decimals, and `tenant_id`, not regions | **Gap** | Put residency mapping and enforcement in a platform architecture profile/ADR. RPE should return `required_storage_region`; the platform enforces it at storage, backup, and sub-processor layers. |
| 4 | Pluggable consent and rights primitives | Consent exists in `GED`, `TNA`, `HRS`, and `CRM`; no generic DSR/erasure/export pipeline | **Partial/Gap** | Add a Privacy, Consent, and DSR module (`PRV`) or a shared privacy service. Do not duplicate consent state in every module. |
| 5 | Configurable retention and auditability | Module retention classes, legal hold, audit trails; RIN `retention_policy_code`; RLN lifecycle evidence | **Partial** | RPE should return `retention_ttl_days` and `retention_policy_code`; domain modules enforce and evidence. Add a central retention-policy register to avoid conflicting TTLs. |
| 6 | Externalized disclosures and feature flags | RIN statutory layouts, localization profiles, pack manifests; RLN releases | **Partial** | Add `disclosure_version` and regulated-capability flags to the policy decision contract. Keep copy and flags in versioned policy data, not compiled code. |
| 7 | Jurisdiction requirements matrix | `_meta/gcc-regulatory-gap-analysis.md` country/domain matrix; RLN coverage catalog | **Partial** | Extend the matrix to law-by-law rows: data categories, retention, residency, consent, DSR SLA, processor rules, and evidence. This is a legal/product artifact, not a module. |
| 8 | Jurisdiction resolution and fallback rules | JUR hierarchy, assignments, precedence, ambiguity rejection (`JUR-FR-020`–`JUR-FR-032`); RIN mandatory-rule protection and `Incomplete`/`Conflicted` | **Partial/Conflict** | Add explicit signal precedence and source verification. Replace “strictest always” with domain-specific safe defaults (§6, D5). |
| 9 | Data residency and transfer enforcement | Not specified | **Gap** | Platform profile/ADR; RPE emits directives; no business module owns buckets or regions. |
| 10 | Consent, age, and workflow wiring | Consent in some modules; no age-gating, DSR SLA, or universal consent-purpose model | **Gap** | Add `PRV` for consent purposes, notices, DSR workflows, age gates, and evidence; link to CRM/SAL/HLP for customer-facing journeys. |
| 11 | Versioned legal artifacts and observability | RIN pack manifests/content hashes; RLN certification/release; module audit trails | **Partial** | Add policy-evaluation observability: decision ID, context hash, policy version, fallback used, error rate, and regional-routing drift. |
| 12 | Automated and legal sign-off tests | RLN conformance runs, certification, legal review, translation review | **Aligned (business)** | Keep RLN as the legal/certification evidence owner. Add a CI/CD gate and a signed approval artifact in the platform profile/ADR. |

---

## 4. ADR Correlation

| ADR element | Current corpus position | Status | Comment |
|---|---|---|---|
| **Context** — conflicting residency, consent, retention, age, DSR requirements | The gap analysis and design document describe the same problem for GCC | **Aligned** | The regulatory baseline is GCC-specific; the ADR is broader. |
| **Decision** — separate RI18n and RL10n layers | RIN/RLN split is conceptually the same; JUR owns geography; domain modules own calculation | **Aligned in principle** | The repo’s RIN is a business module, not just platform readiness. The platform-readiness part is missing. |
| **Context propagation** — signed context on requests and events | RIN coordinate and JUR evidence exist, but no signed envelope or event-standard field | **Partial** | Add `jurisdiction_context` to the event envelope and interface contract; sign or hash it; define propagation for background jobs. |
| **Centralized evaluation** — services query a Policy Engine | JUR/RIN resolution is centralized for **content**, not for **policy decisions** | **Gap** | Add RPE, or explicitly extend JUR into a decision service. Recommendation: new RPE. |
| **Safe defaults** — strictest baseline when unresolved/conflicting | Mandatory rules block; ambiguous resolution returns `Conflicted`; non-mandatory fallback only if allowed | **Conflict** | Domain-specific default is safer: block financial/statutory calculations; strictest for privacy/retention; deny marketing until consent. |
| **Auditability** — log policy version and resolved jurisdiction | Pack version, binding set, evidence hash, audit trail exist | **Partial** | Add decision ID, context hash, policy version, fallback used, and enforcement result to the audit record. |
| **Consequences** — onboarding via configuration/infrastructure, runtime dependency, joint release workflow | Same direction; RLN already has legal review/certification and release gates | **Aligned** | The corpus needs the runtime dependency and platform rollout parts. |
| **Compliance criteria** — context schema, policy engine tests, storage/retention enforcement, legal sign-off in CI/CD | RLN certification/legal review exists; context schema, policy engine, residency enforcement, CI gate do not | **Partial/Gap** | Track these as platform prerequisites, not module FRs, except the RPE decision contract. |

---

## 5. What the Corpus Already Has

This is the evidence base for the “Aligned” and “Partial” ratings.

### 5.1 Jurisdiction and resolution

- **JUR** owns the hierarchy (global, bloc, country, subdivision, municipality, free zone, custom),
  ISO codes, aliases, attributes, authorities, assignments, rule packs, legal review, activation,
  overrides, resolution, and evidence. See `JUR-FR-001`–`JUR-FR-043`, especially:
  - `JUR-FR-020`–`JUR-FR-023`: assignments and conflicts.
  - `JUR-FR-024`–`JUR-FR-029`: resolution by jurisdiction/scope/date, precedence, evidence, ambiguity.
  - `JUR-FR-030`–`JUR-FR-032`: local overrides and mandatory-rule protection.
- **JUR** interfaces: `EXT-JUR-CONSUMER-01` (resolve a pack), `EXT-JUR-CONSUMER-02` (batch resolve),
  `EXT-JUR-CONSUMER-03` (explain a resolution), `EXT-JUR-MDM-01` (legal-entity/location scope).

### 5.2 Regulatory variation

- **RIN** owns variation points, binding types, effective dates, specificity, precedence, mandatory
  rules, localization profiles, statutory layouts, authority profiles, local extensions, pack
  manifests, conformance, change impact, and historical reconstruction. See `RIN-FR-001`–`RIN-FR-042`.
- **RIN** interfaces: `EXT-RIN-JUR-01` (path/pack context), `EXT-RIN-RLN-01` (pack manifest),
  `EXT-RIN-MOD-01` (binding set), `EXT-RIN-MOD-02` (module declaration), `EXT-RIN-CSL-01` (script
  version), `EXT-RIN-AUD-01` (evidence export).
- The design document’s resolution algorithm takes `tenant_id`, `legal_entity_id`, `scope_type`,
  `scope_ref`, `domain_code`, `module_code`, `population_ref`, `as_of_date`, and `known_as_of`, and
  returns `Resolved`, `ResolvedWithException`, `Incomplete`, `Conflicted`, or `Suspended`.

### 5.3 Localization factory

- **RLN** owns the country-pack catalog and coverage, regulatory horizon, change intake and triage,
  impact assessment, authoring coordination, legal and translation review, certification, release,
  deployment, monitoring, retirement, emergency/retroactive change, localization kit, KPIs, and
  evidence. See `RLN-FR-001`–`RLN-FR-039`.
- **RLN** interfaces: `EXT-RLN-RIN-01` (manifest), `EXT-RLN-JUR-01` (released pack),
  `EXT-RLN-MOD-01` (module impact), `EXT-RLN-LEGAL-01` (legal review), `EXT-RLN-TENANT-01`
  (activation notice), `EXT-RLN-AUD-01` (evidence).

### 5.4 Consent, retention, and audit

- `GED` covers employee/dependent document consent, data-subject requests, confidentiality, retention,
  legal hold, access logging, and cross-border handling.
- `TNA` covers biometric consent, template lifecycle, retention, deletion, and audit.
- `HRS` and `CRM` cover consent/preferences and data-subject-request handling in their domains.
- Module retention and legal hold are widely specified, but there is **no central consent/DSR or TTL
  service**.

### 5.5 Platform profile

`_meta/implementation-profile.md` fixes PostgreSQL 16+, exact decimals, and `tenant_id`-leading keys.
It does **not** define multi-region storage, residency pinning, cross-border transfer, policy
evaluation, or a context envelope.

---

## 6. Conflicts and Decision Register

D1 is confirmed. The remaining rows need confirmation; “Recommended” is my default if you do not
choose otherwise.

| ID | Conflict / question | Options | Recommended | Why | Confirm? |
|---|---|---|---|---|---|
| **D1** | `RI10n` vs `RI18n` | (a) Standardize `RI18n`; (b) adopt `RI10n` as an alias; (c) rename the repo term | **(a)** Keep `RIN` module ID and `RI18n` as the canonical term; `RI10n` is a typo and is not used | Confirmed by the project owner on 2026-12-09; avoids a repo-wide rename | **Confirmed** |
| **D2** | Is the attached document platform architecture or ERP functional requirements? | (a) Platform ADR/profile only; (b) business module spec; (c) both | **(c)** Split: platform readiness in `implementation-profile.md`/ADR; business decisions in a new RPE module | The repo’s specs are business-domain and exclude API/storage implementation; the ADR is infrastructure-heavy | **Yes** |
| **D3** | Where does the Policy Engine live? | (a) New `RPE` module; (b) extend JUR; (c) extend RIN; (d) external service only | **(a)** New `RPE` module: context resolution, decision contract, directives, evidence, fallback | JUR owns geography/pack resolution; RIN owns variation bindings; neither owns runtime allow/deny/TTL/region decisions | **Yes** |
| **D4** | What is in Jurisdiction Context? | (a) Legal entity/scope only; (b) add actor/request and verified residency; (c) add IP/billing heuristics | **(b)** Add actor/request and **verified** residency/contract signals; IP is a hint, never the sole legal basis | Aligns with the attached “never unverified heuristics alone” rule; avoids over-claiming from IP | **Yes** |
| **D5** | Safe default when jurisdiction is unresolved/conflicting | (a) Strictest baseline always; (b) block all; (c) domain-specific | **(c)** Privacy/retention → strictest; tax/payroll/e-invoicing/statutory filing → block (`Incomplete`/`Conflicted`); marketing → deny until consent | A stricter foreign tax rule is not a safe guess; blocking is auditable and correct | **Yes** |
| **D6** | Data residency ownership | (a) Business module; (b) platform profile/ADR; (c) external infrastructure only | **(b)** Platform architecture profile/ADR; RPE emits `required_storage_region`; platform enforces storage, backup, and sub-processor routing | Buckets, regions, and backups are infrastructure, not ERP business logic | **Yes** |
| **D7** | Consent/DSR/age scope | (a) Extend each module; (b) new `PRV` module; (c) leave to external privacy platform | **(b)** New `PRV` module for consent purposes, notices, DSR workflows, age gates, and evidence; domain modules consume | Consent/DSR is cross-cutting; duplicating it in 36 specs creates inconsistent state | **Yes** |
| **D8** | Legal sign-off and CI/CD | (a) RLN certification only; (b) CI/CD gate only; (c) both | **(c)** RLN owns legal/certification evidence; platform CI/CD owns the gate and signed approval artifact | Business evidence and deployment control are different responsibilities | **Yes** |
| **D9** | Does RL10n own runtime content (consent banners, retention schedules, tax calculations)? | (a) Yes, all in RLN; (b) RLN is the factory, content lives in packs/domain modules | **(b)** Keep RLN as factory/lifecycle; runtime content in packs, RPE decisions, and domain modules | The current RLN spec explicitly excludes calculation and runtime enforcement | **Yes** |
| **D10** | Initial implementation scope | (a) Retrofit all 36 specs; (b) RPE + PRV + platform profile first, then high-risk modules; (c) only UAE/Qatar/Saudi | **(b)** RPE + PRV + platform profile, then integrate HRS, GED, TNA, CRM, ACR, PYR, VAT, GDT, GEC | Keeps the checker green and avoids speculative edits across 36 specs | **Yes** |

---

## 7. Doubts and Questions for You

1. **D1 is resolved:** RI18n and RL10n are the canonical terms; `RI10n` was a typo. No further naming
   question.
2. **Is this document meant to become an ERP functional requirement, or is it a platform architecture
   standard?** The checklist references API gateways, storage buckets, sidecars, and CI/CD, which are
   outside the current module-spec scope.
3. **Do you want a runtime Policy Engine in the ERP product**, or is it an infrastructure service the
   ERP calls? My recommendation is a business-level `RPE` spec plus a platform ADR.
4. **Which jurisdiction signals are authoritative?** My proposal: verified legal-entity/tenant
   assignment, verified residency/establishment, contract/billing country, user-selected locale
   (presentation only), IP/geo hint (never sole basis). Confirm the order.
5. **What does “strictest baseline” mean for tax and payroll?** A stricter foreign rule can produce a
   wrong filing. I recommend blocking, not guessing, for financial/statutory decisions.
6. **Is data residency in scope for this corpus?** If yes, I will add a platform architecture profile
   and keep it out of the business modules. If no, it remains an external platform prerequisite.
7. **Do you want a separate Privacy, Consent, and DSR module (`PRV`)**, or should consent/DSR remain
   domain-specific in HRS, GED, TNA, CRM, and SAL?
8. **Who signs off policy changes** — Legal, Compliance, DPO, or a joint board? What SLA and evidence
   format do you need?
9. **Does RL10n own the runtime content** (consent banners, retention schedules, tax rates), or is it
   the factory that produces packs consumed by RPE and domain modules?
10. **Which jurisdictions are in the first implementation?** UAE, Saudi Arabia, and Qatar are the
    current scope; do you want a generic GDPR-like baseline, or only the GCC regimes?

---

## 8. Recommendations

### 8.1 Architecture

Adopt a four-part model:

| Layer | Owns | Does not own |
|---|---|---|
| **JUR** | Geography, hierarchy, assignments, rule-pack registry, pack resolution, resolution evidence | Actor context, policy decisions, calculation, posting |
| **RIN** | Variation points, bindings, profiles, layouts, manifests, conformance | Jurisdiction hierarchy, pack lifecycle, runtime allow/deny |
| **RLN** | Country-pack catalog, change intake, impact, legal/translation review, certification, release, monitoring | Runtime policy decisions, calculation, storage routing |
| **RPE (new)** | Jurisdiction Context resolution, policy decision contract, directives, safe defaults, decision evidence, observability | Pack authoring, geography, calculation, posting, infrastructure enforcement |
| **PRV (new, if in scope)** | Consent purposes/notices, DSR workflows, age gates, privacy evidence | Tax/payroll calculation, storage infrastructure |
| **Platform profile/ADR** | Context envelope, storage residency, compute routing, CI/CD gate, policy caching/sidecar | Business rules and legal interpretation |

### 8.2 Decision contract

RPE should return a structured decision, for example:

```json
{
  "decision_id": "uuid",
  "context_hash": "hex64",
  "policy_version": "2026.12.0",
  "jurisdiction_path": ["GLOBAL", "GCC", "AE", "AE-AJ"],
  "decision": "ALLOW",
  "directives": {
    "required_storage_region": "AE",
    "retention_ttl_days": 2555,
    "consent_required": true,
    "consent_purposes": ["EMPLOYMENT", "PAYROLL"],
    "age_gate": null,
    "disclosure_version": "AE-PRIVACY-2026-01",
    "cross_border_transfer_allowed": false
  },
  "fallback_used": false,
  "evidence_ref": "uuid"
}
```

Domain modules enforce the directives; the platform enforces storage and transfer; RPE records the
decision and evidence. This is the missing bridge between the attached Policy Engine and the current
JUR/RIN model.

### 8.3 Context schema

Proposed minimum fields:

`tenant_id`, `legal_entity_id`, `actor_id`, `scope_type`, `scope_ref`, `data_class`,
`residency_country`, `billing_country`, `operation_country`, `as_of_date`, `known_as_of`,
`signal_sources[]` (each with type, value, verification reference, and timestamp), `context_hash`.

Rules:

- Explicit legal-entity/tenant assignment wins over inferred signals.
- Verified residency wins over billing.
- Billing wins over user-selected locale.
- User-selected locale is for presentation, not legal obligation.
- IP/geo is a hint; it never creates a legal obligation on its own.
- Unknown or conflicting context returns `UNRESOLVED`; the domain safe default applies.

### 8.4 Safe defaults

| Domain | Unresolved/conflicting default | Rationale |
|---|---|---|
| Privacy, consent, retention | Strictest configured baseline; deny processing until resolved | Over-protection is usually remediable; under-protection is a breach. |
| Tax, payroll, e-invoicing, statutory filing | Block; return `Incomplete`/`Conflicted` | A wrong filing or payment is worse than a delayed one. |
| Marketing, analytics, non-essential cookies | Deny until consent | Consent must be affirmative. |
| Data residency / cross-border | Pin to the known region or block transfer | Do not guess a transfer basis. |
| Ordinary read-only presentation | Apply the last verified context; show a warning | Low-risk, reversible. |

### 8.5 Data residency

Keep residency enforcement in the platform layer:

- Region mapping per tenant/legal entity/data class.
- Storage, backup, object storage, and sub-processor routing.
- Cross-border transfer register and evidence.
- RPE returns `required_storage_region` and `cross_border_transfer_allowed`.
- No business module owns buckets or regions.
- Add this to `_meta/implementation-profile.md` or a new
  `_meta/regulatory-platform-architecture.md`.

### 8.6 Consent, DSR, and age

If in scope, add `PRV` with:

- Consent purposes, notices, versions, grant/withdraw evidence.
- DSR intake, identity verification, export, erasure, rectification, restriction, and SLA clock.
- Age/eligibility gates for customer-facing journeys.
- Retention and legal-hold coordination with domain modules.
- A single consent state consumed by CRM, SAL, HLP, ACR, and marketing.

If out of scope, state explicitly that consent/DSR remains domain-specific and that no central
privacy service is promised.

### 8.7 Testing and CI/CD

- RPE: decision-table tests per jurisdiction and context combination; fallback and conflict tests.
- RLN: conformance run + legal review + translation review remain mandatory.
- Platform CI/CD: block release if a policy diff lacks legal approval or conformance evidence.
- Observability: decision error rate, fallback rate, unresolved-context rate, regional-routing drift.

---

## 9. Proposed Repo ADR (Condensed)

**ADR-0001: Adopt a Regulatory Policy Engine and Jurisdiction Context on top of JUR/RIN/RLN**

- **Status:** Proposed
- **Date:** 2026-12-09
- **Deciders:** Product, Engineering, Security, Legal/Compliance, DPO
- **Scope:** JUR, RIN, RLN, new RPE/PRV, platform storage and CI/CD

**Context.** The corpus already separates geography (JUR), variation/bindings (RIN), and pack lifecycle
(RLN). It does not define a runtime policy decision, actor/request context, data residency, or generic
consent/DSR. The attached architecture standard requires those.

**Decision.** Add RPE for context resolution and policy decisions; add PRV if privacy scope is in;
keep residency enforcement in the platform profile/ADR; keep RIN/RLN as the variation and factory
layers; keep domain modules as the enforcement and posting owners.

**Requirements.**

- `JurisdictionContext` is a versioned, hashable envelope on requests, events, and background jobs.
- RPE returns allow/deny, storage region, retention TTL, consent/age/disclosure directives, and
  evidence.
- Unresolved context blocks financial/statutory operations; privacy defaults to strictest.
- Domain modules enforce and audit; they do not re-implement policy.
- Platform enforces storage/transfer directives and the CI/CD legal gate.

**Consequences.**

- Positive: one decision contract, consistent enforcement, auditable evidence, faster jurisdiction
  onboarding.
- Negative: new runtime dependency, new module surface, legal/engineering joint release process.
- Mitigation: local caching/sidecar, fail-closed for high-risk domains, canary rollout.

**Acceptance criteria.**

- [ ] `JurisdictionContext` schema and hash are defined and tested.
- [ ] RPE decision contract and directives are specified.
- [ ] RIN/RLN/JUR interfaces reference RPE without duplicating ownership.
- [ ] Platform profile defines residency and CI/CD gates.
- [ ] High-risk modules (HRS, GED, TNA, CRM, ACR, PYR, VAT, GDT, GEC) consume RPE/PRV.
- [ ] Legal sign-off is recorded for every policy version.

---

## 10. What I Need From You

D1 is confirmed. Please confirm or change the remaining four decision groups; they unblock the rest:

1. **D2/D3:** Is the Policy Engine in scope as a new `RPE` module, or is it an external platform
   service only?
2. **D4:** Which jurisdiction signals are authoritative, and in what order?
3. **D5:** For unresolved tax/payroll, do we block (my recommendation) or apply the strictest rule?
4. **D6/D7:** Is data residency in scope, and do you want a separate `PRV` privacy/consent/DSR module?

Once confirmed, I will:

- Write the `RPE` spec (and `PRV` if in scope).
- Add the platform architecture profile/ADR for context envelope, residency, and CI/CD.
- Update JUR/RIN/RLN interface references without duplicating ownership.
- Apply the context/directive contract to the high-risk modules in a controlled wave.
- Keep the checker green and the corpus counts current.

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-09 | ERP Functional Specs project | Initial correlation of the attached RI10n/RL10n glossary, checklist, and ADR with the 36-module corpus; conflict register, questions, and recommendations. |
| 1.1.0 | 2026-12-09 | ERP Functional Specs project | Confirmed RI18n and RL10n as canonical terms; resolved D1 and removed the `RI10n` ambiguity. |
