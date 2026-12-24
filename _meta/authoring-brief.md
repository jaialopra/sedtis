# Authoring Brief for Module Specification Writers

**Version:** 1.0.0  
**Audience:** Specification authors (human or agent)  
**Last updated:** 2026-12-06

You are writing one module's functional specification for an ERP functional-requirements project.
This brief is the common instruction set. Your task prompt names your module, directory, and module
brief section. Follow this brief exactly.

---

## 1. Project Context

- The repository root contains one directory per ERP module. Each directory will contain exactly one
  `SPEC.md`.
- Scope is **business-domain functionality only**. Exclude UI/screen design, navigation, visual
  design, system architecture, programming languages, frameworks, databases, tables, indexes, API
  protocols, infrastructure, performance, availability, and security implementation.
- Logical data structures in JSON notation and algorithms in neutral pseudocode **are** in scope.
- The project must not copy or derive from vendor source code. Sources are public user guides,
  manuals, help centers, standards, books, forums, and domain knowledge.
- **Independent development is a hard requirement.** Each module must be implementable from its own
  `SPEC.md` alone. There must be no normative dependency on another module's specification or on
  files under `_meta/`. Every external entity, interface, event, convention, and term that the
  module needs must be defined locally. References to other modules are informative only.

---

## 2. Read First, in This Order

1. `_meta/specification-standard.md` — mandatory standard. Pay special attention to §3
   (self-containment), §6 (requirement blocks), §8 (JSON notation), §9 (state machines), §10
   (pseudocode and money/rate rules), §11 (interface contracts), §14 (section template), §15
   (quality checklist).
2. `_meta/module-briefs.md` — find your module's section. It is your minimum coverage checklist,
   key-entity guide, pitfall list, and source-family guide.
3. `_meta/shared-dictionary.md` — canonical names, money/date/rate conventions, statuses, account
   purposes, event names, interface identifiers. Restate what you need locally; never cite this file
   as a normative requirement.
4. `_meta/module-map.md` — ownership boundaries and Required/Optional peer defaults.

---

## 3. Deliverable

Create or replace exactly one file: `<ModuleDirectory>/SPEC.md` for your module. Do not modify any
other file or directory. Do not create extra normative files; everything the implementer needs must
be in `SPEC.md`.

### 3.1 Front Matter

```yaml
---
module_id: <ID>
module_name: <Name>
spec_version: 1.0.0
status: Draft
last_updated: 2026-12-06
authors: [ERP Functional Specs project]
integration_peers:
  required: [<IDs or empty>]
  optional: [<IDs>]
provides_to: [<IDs>]
shared_dictionary_version: 1.0.0
---
```

### 3.2 Mandatory Section Order

Use the exact headings from `_meta/specification-standard.md` §14:

- Title, front matter, Revision History
- §1 Purpose and Scope (1.1 Purpose, 1.2 Business Outcomes, 1.3 In Scope, 1.4 Out of Scope,
  1.5 Actors and Roles, 1.6 Definitions Used in This Specification)
- §2 Domain Model (2.1 Owned Entities, 2.2 External Entity Views, 2.3 Entity Relationships,
  2.4 State Machines and Lifecycles, 2.5 Key Invariants)
- §3 Functional Requirements (grouped by capability, `3.1` … `3.n`)
- §4 Business Rules and Calculations (4.1 Rule Catalog, 4.2 Calculation Rules, 4.3 Validation Rules,
  4.4 Error Catalog)
- §5 Algorithms (5.1 …)
- §6 End-to-End Processes (6.1 …)
- §7 External Interfaces and Self-Containment (7.1 Ownership and Dependency Boundary,
  7.2 Required Inbound Interfaces, 7.3 Provided Outbound Interfaces, 7.4 Published Events,
  7.5 Consumed Events, 7.6 General Ledger Posting Contract, 7.7 Standalone and Degraded Modes,
  7.8 Contract Test Scenarios)
- §8 Reports and Inquiries
- §9 Controls, Audit, and Compliance (9.1 Segregation of Duties, 9.2 Approval Matrix,
  9.3 Audit Trail, 9.4 Reconciliation and Period Controls, 9.5 Compliance and Retention)
- §10 Configuration Parameters
- §11 Edge Cases and Error Handling
- §12 Assumptions and Open Questions
- §13 Sources and Derivation Notes (13.1 Public Sources Consulted, 13.2 Derivation Notes)
- Appendix A Requirement Index
- Appendix B Glossary
- Appendix C Standalone Build Checklist

Do not rename headings, omit sections, or split normative content into additional files. Additional
subsections inside these sections are allowed.

### 3.3 Target Depth

Aim for a complete, usable specification of roughly:

- 35–55 functional requirements across 8–16 capabilities.
- 12–25 owned entities with fields, invariants, and lifecycles.
- 6–12 algorithms with worked examples.
- 10–20 reports/inquiries.
- 10–20 configuration parameters.
- 10–25 business errors.
- 3–6 verified public sources.

These are guides, not quotas. Cover the module brief fully; do not pad with generic statements.
Quality and business specificity matter more than line count.

---

## 4. Content Rules

### 4.1 Self-Containment

- Start §7.1 with an explicit **Self-containment statement**: "This specification is implementable
  without any other module specification. Required peers: …; their contracts are defined in §7.2.
  Optional peers: …; degraded modes are defined in §7.7."
- Define every external entity as a local **External Entity View** in §2.2, with owner, fields,
  freshness, and fallback.
- Define every interface locally in §7 with direction, Required/Optional, owner, trigger, request and
  response contracts, business errors, idempotency, timing, stub behavior, and at least three
  conformance scenarios.
- Define every shared convention you use locally (money, dates, rate direction, rounding, statuses,
  account purposes, event names) and mark it *(shared definition, locally restated)*.
- Never write "see module X" or "as defined in the shared dictionary" as a normative statement.
  Module IDs may appear in informative notes only.
- Define a local glossary in Appendix B covering every specialized term used.

### 4.2 Requirements

- One business decision per FR. Use "shall".
- Required fields: title, Priority (MoSCoW), Actors, Statement, Acceptance criteria.
- Add Preconditions, Trigger, Inputs, Outcome, Rules, Interfaces where they add normative content.
- Acceptance criteria: at least one positive path and one important failure path; calculations
  include worked numbers.
- Avoid UI language and technical mechanism. "The module shall reject" is fine; "show a red banner"
  is not.

### 4.3 Rules, Calculations, Algorithms

- Rule catalog with ID, statement, scope, timing, error.
- Every calculation: formula, inputs, rounding point/mode, sign convention, edge cases, worked
  example.
- Every algorithm: inputs, outputs, preconditions, postconditions, steps, errors, worked example.
- Verify arithmetic. Use decimal strings and ISO 4217 minor units.

### 4.4 Interfaces and Postings

- §7.6 must contain the complete GNL posting contract the module emits: journal JSON schema, account
  purposes mapped to configuration, posting templates (debit purpose / credit purpose / amount
  basis / dimensions / timing), period and reversal rules, rounding/residual rules, idempotency, and
  rejection behavior. If the module does not post (for example HRS), state that explicitly and define
  what it exports instead (for example labor-allocation dimensions and payroll inputs).
- For GNL, §7.6 defines the acceptance contract for inbound journals plus GNL's own posting templates;
  §7.2 defines the inbound subledger interfaces.
- Every published and consumed event: canonical name, version, trigger, payload JSON, ordering key,
  idempotency key, duplicate/out-of-order behavior, consumers/producers.
- §7.7: for each optional peer, state what is lost, what still works, how the actor is informed in
  business terms, what is retained for later completion, and whether the mode is production-allowed.
- §7.8: conformance scenarios for every Required interface and every optional interface that affects
  acceptance.

### 4.5 Reports, Controls, Configuration

- Reports: business question, grain, parameters, columns, totals, drill-down target, recipients,
  reconciliation purpose. No layouts.
- Controls: SoD capability pairs, approval thresholds, audit evidence, reconciliation, period
  controls, retention. No technical security mechanisms.
- Configuration: parameter, type, default, allowed values/range, scope, business effect, effective
  timing. No settings-screen descriptions.

### 4.6 Scope Discipline

- Stay within the module brief. Do not absorb another module's owned calculations or postings.
- Mark jurisdiction-specific rules (tax, payroll, severance, cheque law, retention) with
  jurisdiction and effective date; make them configuration, not universal truths.
- Put genuinely open decisions in §12 as `MOD-OQ-nnn`, with impact and suggested resolution.

---

## 5. Research and Intellectual Property

- Do at least four targeted web searches for your module.
- Fetch/read 2–4 credible public pages: vendor help/user guides, official standards, tax authority
  guidance, professional accounting bodies, reputable practitioner publications.
- **Do not** use source code repositories, decompiled artifacts, database table/view reference docs,
  private APIs, leaked material, or vendor internal design docs. If a search result is a database
  schema reference, skip it.
- Paraphrase in your own words. Short quotations only (≤25 words), quoted and attributed.
- Record only sources you actually opened. Never invent a URL, title, or access date. Use access date
  `2026-12-06` (or the actual date if different).
- In §13.2 distinguish **sourced** (S) from **derived** (D) statements. Most requirements should be
  derived business analysis; sources inform terminology and common practice.
- If web tools fail, say so in §13.1, rely on domain knowledge, and do not fabricate citations.

---

## 6. Writing Process

1. Read the standard, your module brief, the dictionary, and the map.
2. Sketch scope, actors, capabilities, and interface boundaries before writing.
3. Create the skeleton with the exact headings and a sentinel line `<!-- APPEND -->` at the end.
4. Write the document in chunks of roughly 150–250 lines: replace the sentinel with the next content
   plus the sentinel. Never leave a section as a stub. Remove the sentinel at the end.
5. Use the `write` and `edit` tools. Do not use `cat` for final content if `write`/`edit` are
   available. Do not overwrite another module's file.
6. Run the checks in §7 before returning.
7. Return the summary requested in §8.

If a single `write` call would be enormous, the sentinel method is mandatory; do not truncate.

---

## 7. Pre-Return Checks

Run these checks and fix any failure:

1. **Structure:** all mandatory headings present in order; front matter valid; Revision History
   present.
2. **IDs:** every `FR`, `BR`, `CALC`, `ALG`, `PROC`, `RPT`, `CFG`, `E`, `OQ`, `EXT` identifier is
   unique; every referenced ID exists; Appendix A lists every FR with title, priority, section.
3. **Placeholders:** no `TODO`, `TBD`, `FIXME`, `<!-- APPEND -->`, empty section, or "to be
   completed".
4. **Self-containment:** no normative "see module", "refer to the shared dictionary", or dependency
   on `_meta/`; every external entity has a local view; every peer interface has a local contract,
   stub, and conformance scenarios; every optional peer has a degraded mode.
5. **Postings:** every business event with an accounting consequence has a posting template or an
   explicit statement that it has none; debits equal credits in examples.
6. **Arithmetic:** recompute every worked example; fix any mismatch.
7. **Events:** published/consumed event names follow `evt.<module>.<object>.<action>`; payloads are
   defined; duplicate behavior is stated.
8. **Sources:** only real, opened URLs; access dates present; no source code or schema docs.
9. **Read-through:** read the whole file once and fix inconsistencies in names, statuses, amounts,
   and cross-references.

Optional automated checks: use `grep`/`rg` for headings, duplicate IDs, and placeholder strings.
Do not create a checker that changes the specification.

---

## 8. Return Message

Return a concise final message with:

- The file path.
- Counts: FRs, entities, algorithms, reports, configuration parameters, sources.
- The capabilities covered (one line each, or a compact list).
- Required and optional peers, and the standalone/degraded modes defined.
- Any open questions or judgment calls.
- A five-line self-containment confirmation: local definitions, local interfaces, stubs,
  degraded modes, no normative cross-spec references.

Do not paste the specification into the final message. The file is the deliverable.
