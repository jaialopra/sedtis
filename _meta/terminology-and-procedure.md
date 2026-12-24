# Terminology and Procedure Guide

**Version:** 1.3.0  
**Date:** 2026-12-11  
**Status:** Informative for authors, reviewers, and planners; normative only where it restates a rule
from `_meta/specification-standard.md`  
**Audience:** Specification authors, reviewers, module owners, and delivery planners  
**Purpose:** One place for the project’s working vocabulary, planning labels, and repeatable procedures,
so terms such as “Wave 2”, “module”, and “enrichment register” are used consistently.

---

## 1. How to Read This Document

This guide explains **how the project talks and works**. It does not replace the normative module
specifications.

- A module’s `SPEC.md` is **normative** for that module.
- `_meta/specification-standard.md` is **normative** for structure and authoring rules.
- This guide, the parity report, the glossary, and the roadmap are **informative**: they explain,
  prioritise, and connect the specifications.

When this guide and a `SPEC.md` disagree about a module’s behavior, the `SPEC.md` wins. When this guide
and the standard disagree about structure, the standard wins.

---

## 2. Document Map

| Document | Role | Normative? |
|---|---|---|
| `_meta/specification-standard.md` | Mandatory template, notation, self-containment, quality bar | Yes, for structure |
| `_meta/authoring-brief.md` | Common instructions for a module author | Yes, for authoring process |
| `_meta/module-briefs.md` | Per-module coverage checklist and pitfalls | Informative |
| `_meta/shared-dictionary.md` | Canonical names, IDs, statuses, event/interface conventions | Informative; restate locally |
| `_meta/module-map.md` | Ownership boundaries and peer defaults | Informative; restate locally |
| `_meta/glossary.md` | Canonical business terms | Informative |
| `_meta/consistency-report.md` | Core-module structural and cross-module verification | Informative |
| `_meta/gcc-regulatory-consistency-report.md` | Regulatory/configuration addendum and totals | Informative |
| `_meta/gcc-regulatory-gap-analysis.md` | Country/domain coverage gaps | Informative |
| `_meta/erpnext-odoo-parity.md` | Odoo/ERPNext parity, wave plan, enrichment register | Informative |
| `_meta/ri18n-rl10n-design.md` | Jurisdiction/time-sensitive mechanism design | Informative |
| `_meta/implementation-profile.md` | Fixed platform constraints | Normative for platform |
| `_meta/regulatory-jurisdiction-correlation.md` | RI18n/RL10n architecture correlation and decision register | Informative |
| `_meta/artifact-nomenclature.md` | Proposed names for programs, tables, APIs, screens, jobs, tests, migrations | Draft proposal |
| `verticals/README.md` | Index of planned GCC vertical directories; none are specified yet | Planning |
| `_meta/verification-protocol.md` | Independent review roles, gates, and model guidance | Proposal |
| `_meta/regression-and-versioning-strategy.md` | Regression gates, spec freeze, temporal integrity, and test strategy | Proposal |
| `_meta/architecture-principles.md` | Enrichment register, orthogonality, and uniform interface contract | Proposal |
| `_meta/future-period-entries.md` | Future-dated entry practices and proposed release policy | Proposal |
| `_meta/gcc-vertical-outlines.md` | Broad GCC vertical scope and sub-module outlines | Planning |
| `_meta/terminology-and-procedure.md` | This guide | Informative |

---

## 3. Module Vocabulary

### 3.1 Core terms

| Term | Meaning |
|---|---|
| **Module** | A business-domain unit with one normative `SPEC.md` and one three-letter ID. |
| **Module ID** | The stable three-letter code used in requirement, interface, and event identifiers (for example `GNL`, `ACP`, `PYR`). |
| **Directory** | The descriptive folder that contains the module’s `SPEC.md` (for example `GeneralLedger/`). Directory names are not identifiers. |
| **Specification** | The module’s `SPEC.md`, containing §1–§13 and Appendices A–D. |
| **FR** | Functional requirement, identified as `<MOD>-FR-NNN`. |
| **BR** | Business rule, `<MOD>-BR-NNN`. |
| **CALC** | Calculation definition, `<MOD>-CALC-NNN`. |
| **ALG** | Algorithm, `<MOD>-ALG-NNN`. |
| **PROC** | End-to-end process, `<MOD>-PROC-NNN`. |
| **RPT** | Report or inquiry, `<MOD>-RPT-NNN`. |
| **CFG** | Configuration parameter, `<MOD>-CFG-NNN`. |
| **E** | Business error, `<MOD>-E-NNN`. |
| **OQ** | Open question, `<MOD>-OQ-NNN`. |
| **INV** | Invariant, `<MOD>-INV-NNN` (used by some modules). |
| **Interface** | An external contract, `EXT-<OWNER>-<PEER>-NN`. |
| **Event** | A published or consumed business fact, `evt.<module>.<object>.<action>`. |
| **Appendix A** | The requirement index; every FR must appear exactly once. |
| **Appendix D** | The local restatement of the fixed platform conformance rules. |

### 3.2 The three-letter code rule

All module IDs are three uppercase letters. The two-letter IDs used in the original baseline
(`GL`, `AP`, `AR`, `CB`, `FA`, `HR`, `MC`, `PR`, `RI`, `RL`) were renamed in the 2.0.0 migration:

| Old | New | Module |
|---|---|---|
| GL | **GNL** | General Ledger |
| AP | **ACP** | Accounts Payable |
| AR | **ACR** | Accounts Receivable |
| CB | **CSB** | Cash and Bank |
| FA | **FAS** | Fixed Assets |
| HR | **HRS** | Human Resources |
| MC | **MCR** | MultiCurrency |
| PR | **PYR** | Payroll |
| RI | **RIN** | Regulatory Internationalization |
| RL | **RLN** | Regulatory Localization |

The other 26 modules already used three letters: `PDC`, `PSC`, `PPL`, `UPR`, `UEI`, `ZAT`, `SRC`,
`VAT`, `GED`, `JUR`, `CSL`, `DEP`, `QPR`, `GDT`, `GEC`, `TNA`, `MDM`, `SAL`, `PUR`, `INV`, `EXP`,
`CRM`, `PRJ`, `HLP`, `SUB`, `DOC`.

**Directories keep their descriptive names.** `GeneralLedger/` holds the `GNL` specification;
`RI18n/` holds `RIN`; `RL10n/` holds `RLN`. RI18n and RL10n remain product names; their module codes
are RIN and RLN.

**Canonical regulatory terms.** **RI18n** (Regulatory Internationalization) and **RL10n** (Regulatory
Localization) are the only approved terms. The spelling `RI10n` is a typing error and is not used.
The module IDs remain `RIN` and `RLN`.

**Prose uses the three-letter codes** for modules. Standard accounting abbreviations may still appear
where they are account labels or regulatory terms rather than module references (for example a journal
line described as “Dr AR”); the IDs themselves are always three letters.

### 3.3 Module versus enrichment

| Question | New module | Enrichment |
|---|---|---|
| Does it need a new directory? | Yes | No |
| Does it need a new three-letter ID? | Yes | No |
| Does it add a new `SPEC.md`? | Yes | No |
| Does it change an existing `SPEC.md`? | No (except integration references) | Yes |
| Typical version change | New `2.0.0` spec | Minor `2.x` or major `3.0.0` if an interface changes |
| Example | CRM, Projects, Helpdesk | Recurring supplier bills in ACP |

A capability that is large enough to own its own data, lifecycle, and posting boundary should be a
module. A capability that extends an existing module’s decisions and records should be enrichment.

### 3.4 Vertical versus module

A **vertical** is a domain pack that may eventually contain one or more modules, but is not itself a
module until it has a complete `SPEC.md` and is registered in the checker. Planned verticals use a
three-letter **planning ID** (for example `PFM`, `LLD`, `WMS`) and live under `verticals/<Domain>/`.

A planning ID:

- is not a registered module ID;
- is not counted in the 36-module corpus;
- has no `SPEC.md`, interfaces, events, or ownership rows until it is specified;
- is promoted only when the full module specification exists and passes the checker.

The current focus is the 36 core modules, not the vertical placeholders.

---

## 4. Planning Vocabulary

### 4.1 Waves

A **wave** is a planning label for a group of specifications with a shared dependency and review
horizon. It is **not** a release branch, a version tag, or a commitment date. Modules are versioned
independently.

| Wave | Label | Contents | Status |
|---|---|---|---|
| **Wave 1** | Foundation | The original 26 modules: finance, tax, payroll/HRS, e-invoicing, regulatory framework, time and attendance | Complete, 2.0.0 |
| **Wave 1b** | Operational core | MDM, SAL, PUR, INV, EXP | Complete, 2.0.0 |
| **Wave 2** | Commercial and service | CRM, PRJ, HLP, SUB, DOC | Complete, 2.0.0 |
| **Wave 3** | Product and asset operations | MFG, QMS, MNT, PLM | Planned |
| **Wave 4** | Experience and verticals | POS, e-commerce/website, rental, fleet, field service, marketing/events; dealership vertical | Planned |
| **Platform wave** | Cross-cutting | WFL, RPT, EXT, data management | Planned |

### 4.2 Wave 2 scope

| Module | ID | Directory | Focus |
|---|---|---|---|
| Customer Relationship Management | **CRM** | `CRM` | Leads, opportunities, pipeline, activities, campaigns, customer 360, conversion to SAL |
| Projects and Timesheets | **PRJ** | `Projects` | Projects, tasks, timesheets, budgets, billing, job costing, resources |
| Helpdesk and Support | **HLP** | `Helpdesk` | Tickets, SLAs, queues, escalation, knowledge, entitlement |
| Subscription and Recurring Billing | **SUB** | `SubscriptionBilling` | Plans, recurring invoices, usage, proration, renewals, revenue handoff |
| Document Management | **DOC** | `DocumentManagement` | General documents, versions, retention, legal hold, e-signature evidence |

Wave 2 is complete. It deliberately excludes manufacturing, quality, maintenance, PLM, POS,
e-commerce, rental, fleet, field service, marketing automation, and the dealership vertical. Those are
Wave 3 or Wave 4.

### 4.3 Coverage labels

The gap analysis and parity report use two different scales. They are not interchangeable.

**Regulatory gap analysis (`_meta/gcc-regulatory-gap-analysis.md`):**

| Label | Meaning |
|---|---|
| **C** | Covered by a named module for that country |
| **P** | Partial: some rules or evidence exist, but the country/domain is incomplete |
| **O** | Placeholder: the module is specified but the country pack is not implemented |
| **—** | Absent for that country |
| **n/a** | No such regime in that country |

**Parity matrix (`_meta/erpnext-odoo-parity.md`):**

| Label | Meaning |
|---|---|
| **Y** | Specified in the corpus |
| **N** | Not specified |
| **P** | Partial, or handled inside another module |

### 4.4 Candidate versus verified

- **Candidate** — a capability observed in public Odoo/ERPNext documentation that *might* be missing.
- **Verified** — checked against the actual FR index of the relevant `SPEC.md`.

The parity report’s §5 is the candidate register. §5.1 is the verified spot-check. Only verified items
should become spec changes; otherwise authors risk duplicating an existing requirement.

---

## 5. The Existing-Module Enrichment Register

### 5.1 What it is

The **existing-module enrichment register** is the table in
`_meta/erpnext-odoo-parity.md` §5, with the verified subset in §5.1. It lists, per existing module:

- the capability that may be missing or partial;
- its priority;
- whether it is already covered;
- the genuine candidate addition.

It is a **backlog and decision log**, not a new module, not a separate software component, and not a
normative specification.

### 5.2 What it is not

- It is not a list of new modules.
- It is not a licence to rewrite a module spec wholesale.
- It is not a substitute for reading the current `SPEC.md`.
- It is not a commitment that every Odoo/ERPNext feature must be copied.

### 5.3 How to apply one register item

1. **Pick one module and one row.** Do not batch unrelated changes.
2. **Read the current `SPEC.md`** and search the FR/BR indexes for the capability under another name.
3. **Confirm the gap.** If it is already covered, mark the register row “covered” and stop.
4. **Add the missing behavior**: FRs, rules, calculations, interfaces, events, reports, configuration,
   errors, and tests.
5. **Add every new FR to Appendix A**; add new errors/interfaces to their local catalogs.
6. **Bump the module version**:
   - minor (`2.1.0`) for additive behavior that does not break an existing contract;
   - major (`3.0.0`) if an existing interface, event, or identifier changes.
7. **Run the checker** (`python3 _meta/tools/check_specs.py`).
8. **Update the shared documents**: README counts, module map if ownership changed, shared dictionary
   if entities/events changed, consistency report, and the register status.
9. **Record the evidence** in the revision history: what was added, why, and which public source
   informed it.

### 5.4 Typical register items

| Module | Item | Spec change |
|---|---|---|
| GNL | Group consolidation | Consolidation hierarchy, ownership, elimination, minority interest, consolidated statements |
| ACP | Recurring supplier bills | Templates, schedules, generation, exception handling, duplicate control, audit |
| ACR | Customer portal and payment links | Portal invitation, invoice view, payment link, reconciliation, access audit |
| CSB | Direct bank feeds | Connection, account mapping, duplicate suppression, reconciliation rules, failure handling |
| FAS | Maintenance linkage | Asset-to-plan link, work-order cost capitalization, downtime/insurance evidence |
| HRS | Onboarding and succession | Onboarding checklist, provisioning, buddy/30-60-90; skills inventory and succession |
| PYR | Payslip template library | Template catalog, statutory layouts, employee access, retention |

---

## 6. Procedures

### 6.1 Add a new module

1. Confirm the capability is not already owned by an existing module.
2. Choose a unique three-letter ID and a descriptive directory.
3. Read the standard, the authoring brief, the module brief (if one exists), the shared dictionary, and
   the module map.
4. Write `SPEC.md` with the mandatory headings, front matter, Appendix A–D, at least 25 FRs (target
   30–45), 4+ algorithms, 6+ reports, 12+ configuration parameters, 5+ interfaces, 5+ public sources,
   and no placeholders.
5. Define the ownership boundary: what the module owns, what peers own, what it posts, and what it
   never writes.
6. Run the checker and fix every error for that module.
7. Register the module in `_meta/tools/check_specs.py`, README, module map, shared dictionary,
   consistency report, and the parity roadmap.
8. Bump the corpus totals and the shared dictionary version if new entities/events were added.

### 6.2 Apply an enrichment item

See §5.3. The key rule: **add to the module that owns the business decision**, not to the module that
displays the result.

### 6.3 Change a module ID

A module ID is a public identifier. Changing it is a **breaking change** and requires a major version.

1. Freeze the old-to-new mapping.
2. Protect non-module uses of the old token (for example the ISO language code `AR` for Arabic, or a
   country code).
3. Rewrite identifiers, interface IDs, event prefixes, front matter, tables, and prose in one pass.
4. Update the checker’s module map and every meta document.
5. Bump every affected spec to a new major version and record the migration.
6. Run the checker and a residual scan for the old tokens.
7. Review any remaining old tokens individually; they must be intentional (language/country codes or
   historical revision notes).

The 2.0.0 three-letter migration followed this procedure.

### 6.4 Decide a module boundary

Ask:

1. **Who owns the data?** The module that creates and governs the record.
2. **Who owns the decision?** The module that applies the rule, not the one that displays it.
3. **Who posts?** The transaction-owning module, unless a dedicated subledger owns the posting.
4. **Who files?** The regulatory module that owns the return or declaration.
5. **Can it be standalone?** If not, define a required peer and a standalone stub.
6. **Does it duplicate another module?** If yes, stop and use an interface instead.

### 6.5 Versioning

| Artifact | Version rule |
|---|---|
| Module `SPEC.md` | Major for breaking IDs/interfaces/behavior; minor for additive behavior; patch for clarification |
| `_meta/shared-dictionary.md` | Minor for new entities/events; major for renames or convention changes |
| `_meta/module-map.md` | Minor for new modules/edges; major for ownership-model changes |
| Consistency/parity reports | Minor for new modules or verified findings; major for a changed method |
| `_meta/terminology-and-procedure.md` | Minor for new terms/procedures; major for changed definitions |

### 6.6 Validation

Run:

```bash
python3 _meta/tools/check_specs.py
```

The checker validates structure, required headings, front matter, unique IDs, Appendix A parity,
interface blocks, events, posting sections, source URLs, and platform terms. It does **not** validate:

- business correctness or legal/tax accuracy;
- prose consistency or table formatting;
- whether a requirement duplicates another module;
- whether a source supports the claim.

Those require human review. A green checker is necessary, not sufficient.

### 6.7 Placeholders

No `TODO`, `TBD`, `FIXME`, `XXX`, `<!-- APPEND -->`, empty section, or “to be completed” is allowed in
a normative `SPEC.md`. If a topic is unresolved, record it as an **open question** with an impact and a
recommendation.

---

## 7. Architecture and Regulatory Vocabulary

| Term | Meaning |
|---|---|
| **Self-containment** | A module can be built and accepted from its own `SPEC.md`; peer contracts are local, not normative references to another spec. |
| **Required peer** | A module whose absence blocks full production behavior; a standalone stub must exist. |
| **Optional peer** | A module that improves automation but has a manual fallback. |
| **Standalone stub** | A local manual or file-based substitute for a missing peer. |
| **Degraded mode** | A visible, recorded mode used when a peer or device is absent. |
| **Posting contract** | The rule that says which module creates the journal and which module only computes or evidences. |
| **Effective-dated** | A rule or record has a valid-from/valid-to interval; the applicable version is chosen by date. |
| **Bitemporal** | The model tracks both **valid time** (when the rule applies) and **knowledge time** (when the organization knew it), plus release time for packs. |
| **Jurisdiction** | A legal/administrative scope (country, emirate, free zone, authority) used to resolve rules. |
| **Pack** | A versioned, certified bundle of regulatory content for a jurisdiction and module. |
| **Profile** | A localization profile (language, calendar, currency, identifier, address) applied to output. |
| **Variation point** | A declared place where behavior may differ by jurisdiction, scope, population, or date. |
| **Binding** | The effective-dated content attached to a variation point. |
| **Conformance** | Evidence that a module and pack version fit and pass the declared tests. |
| **Certification** | The review and approval that a pack may be released. |

### 7.1 The extension ladder

Use the least powerful mechanism that solves the need:

1. **Configuration** — a value, threshold, code, or flag.
2. **RI18n declarative variation** — jurisdiction/time-sensitive binding to a value, table, layout, or profile.
3. **CSL scripting** — deterministic business logic that cannot be expressed declaratively.
4. **Plugin or external adapter** — packaged code, device, connector, or certified tax engine.

Every module should expose an **Extension Contract**: variation points, script hooks, plugin hooks (if
any), events/data contracts, conformance profile, and upgrade/deprecation policy. PPL is the
payroll-specific plugin/certification profile; a general **Extension Platform (EXT)** is the planned
cross-module capability for non-payroll plugins.

### 7.2 Tax and regulatory boundaries

- **VAT** owns VAT determination, returns, and reconciliation.
- **GDT** owns CIT, Zakat, WHT, TP, DMTT, and tax provision.
- **GEC** owns excise and customs.
- **UEI/ZAT** own e-invoicing and clearance.
- **UPR/SRC/QPR** own payroll statutory calculations and filings.
- **ACP/ACR** own the invoice, apply tax/WHT, and post; they do not own the rates or returns.
- **PYR** owns gross-to-net and payroll posting; TNA supplies time.

“Separate tax module” means separate ownership of content, determination, returns, and evidence — not
necessarily a separate menu or database.

### 7.3 Biometric time and attendance

TNA stores **templates and match results**, not raw biometric images. Consent, notice, retention,
access, cross-border transfer, and deletion are governed by local law and the Data Protection Officer.
TNA does not control doors or physical access. It posts nothing; PYR posts payroll.

---

## 8. Document Ownership and Update Rules

- A module owner edits that module’s `SPEC.md`.
- The platform owner edits `implementation-profile.md` and the checker.
- The framework owner edits `ri18n-rl10n-design.md` and the regulatory framework specs.
- The planning owner edits the parity report, gap analysis, and this guide.
- Every structural change runs the checker.
- Every corpus-level count change updates README and the consistency reports.
- Every new module updates the checker’s module map, README, module map, shared dictionary, and parity
  roadmap.

---

## 9. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-09 | ERP Functional Specs project | Initial terminology and procedure guide: module vocabulary, waves, enrichment register, authoring/rename/versioning procedures, architecture terms, and document ownership. |
| 1.1.0 | 2026-12-09 | ERP Functional Specs project | Marked Wave 2 complete and expanded the three-letter module list to 36 modules. |
| 1.2.0 | 2026-12-09 | ERP Functional Specs project | Confirmed RI18n and RL10n as the canonical regulatory terms; recorded `RI10n` as a typing error. |
| 1.3.0 | 2026-12-11 | ERP Functional Specs project | Added the vertical-versus-module definition and the planned-vertical index. |
