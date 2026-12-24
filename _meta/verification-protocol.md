# Verification Protocol — Independent Review of Specifications and Design Artifacts

**Version:** 1.0.0  
**Date:** 2026-12-09  
**Status:** Proposal for adoption; informative until approved  
**Scope:** Verification of module specifications, architecture notes, program design, data structures,
algorithms, nomenclature, and traceability before implementation  
**Applies to:** All 36 modules and future design-stage artifacts

---

## 1. Purpose

The project generates a large corpus quickly. Speed is useful only if the corpus is **correct,
consistent, traceable, and reviewable**. This protocol defines how to verify it independently of the
authoring model.

The short answer to “should I use a different AI?” is:

> **Yes — use a different provider/model for independent review. But an AI reviewer is only one layer.
> Deterministic checks come first, and a human domain expert signs off on legal, tax, payroll, and
> safety-critical content.**

No single model — including the authoring model — should be the sole verifier of its own output.

---

## 2. Principles

1. **Independence.** The reviewer must not be the authoring model, the same context, or the same
   prompt. Different provider and model family reduce correlated blind spots.
2. **Deterministic first.** Run every mechanical check before asking an AI to review. Do not pay a
   model to find a broken table or a missing Appendix A entry.
3. **Evidence over opinion.** A finding must cite the file, line, ID, rule, or source. “Looks good” is
   not a review.
4. **Adversarial, not promotional.** The reviewer’s job is to find defects, not to praise the document.
5. **No silent rewrite.** The reviewer reports findings; the author resolves them. A reviewer that
   rewrites the text hides the defect and destroys the audit trail.
6. **Human final.** Legal, tax, payroll, privacy, and safety-critical interpretations require a
   qualified human. An AI can prepare the review; it cannot certify the law.
7. **Version everything.** Record the model, version, prompt, date, artifact hash, and findings.
   Model upgrades change behavior.
8. **Traceability.** Every finding maps to a requirement, rule, interface, calculation, report, or
   nomenclature rule.

---

## 3. Roles and Model Matrix

| Role | Recommended | Responsibility | Not responsible for |
|---|---|---|---|
| **Author** | DeepSeek Harness (current) | Draft specs, design notes, data structures, algorithms; resolve findings | Final approval |
| **Primary independent reviewer** | Claude Code + Claude | Full-document completeness, consistency, architecture, traceability, nomenclature; file-level findings | Legal certification |
| **Second reviewer** | ChatGPT (different provider) | Adversarial review of high-risk modules; challenge assumptions, edge cases, regulatory claims | Rubber-stamping the first reviewer |
| **Optional third reviewer** | Qwen (separate CLI/API) | Bulk sampling, Arabic/English language checks, cost-efficient triage | Final sign-off |
| **Domain expert** | Human GCC tax/legal/payroll/privacy specialist | Validate legal/tax/payroll claims, source interpretation, filing obligations | Software design |
| **Gatekeeper** | Human architecture/QA lead | Confirm findings closed, evidence recorded, release gate passed | Rewriting the spec |

### 3.1 Why different providers

- Same-provider models often share training data, alignment choices, and blind spots.
- A different provider gives a genuinely different prior; it is more likely to question a claim the
  author model treats as obvious.
- Different models still hallucinate. Independence reduces correlation, not error rate to zero.
- Two independent reviewers plus deterministic checks plus a human expert is the practical minimum for
  high-risk modules.

### 3.2 Recommended setup for this project

| Layer | Tool | Use |
|---|---|---|
| Authoring | DeepSeek Harness + DeepSeek | Draft and revise artifacts |
| Primary review | Claude Code + Claude | Read the repo, run checkers, produce findings with file/line references |
| Second review | ChatGPT | High-risk modules and adversarial passes |
| Optional third | Qwen | Bulk sampling, language checks, cost control |
| Final sign-off | Human domain expert | Legal/tax/payroll/privacy and architecture acceptance |

**If you can only add one reviewer, add Claude Code + Claude.** It is well suited to long documents,
file-based checklists, and repository-aware review. Add ChatGPT for the high-risk modules rather than
reviewing everything twice.

**Do not** use the same model family as author and final reviewer. If the author is DeepSeek, do not
make DeepSeek the only verifier.

---

## 4. What to Verify

### 4.1 Structural and mechanical

- Required headings, front matter, section order, Appendix A–D.
- Unique IDs; every referenced ID defined; every FR in Appendix A.
- Interface blocks: direction, dependency, stub, conformance, idempotency.
- Events: published/consumed non-empty; naming convention.
- Posting section: owner, accounts, no duplicate posting.
- Source URLs: real, accessible, cited, access date.
- `tenant_id`, `BigDecimal`, `NUMERIC`, Appendix D.
- Tables, code fences, JSON validity, broken links, placeholders.

### 4.2 Semantic and business

- Requirement is testable and has a clear actor, trigger, outcome, and acceptance criteria.
- Business rules do not contradict each other or another module.
- Calculations have inputs, rounding, precision, and worked examples.
- State machines have reachable states, legal transitions, and no dead ends.
- Edge cases and error handling are complete.
- Segregation of duties and approval matrices are coherent.

### 4.3 Regulatory and legal

- Each rule has a source and an effective date.
- The source supports the claim; no overreach from a blog or secondary summary.
- Jurisdiction, scope, and population are explicit.
- Mandatory rules cannot be silently overridden.
- Filing, retention, consent, and data-protection obligations are identified.
- A human expert confirms the legal interpretation.

### 4.4 Architecture and design

- Module boundaries and data ownership are consistent.
- Interfaces are self-contained and do not leak another module’s internals.
- No circular dependency or hidden shared table.
- Logical data structures match the requirements.
- Algorithms are deterministic, bounded, and handle missing data.
- Nomenclature is consistent with the artifact standard.
- Design artifacts trace back to FR/BR/ALG/RPT/CFG IDs.

### 4.5 Security and privacy

- Sensitive data is classified and access-controlled.
- Consent, retention, legal hold, and deletion are specified where required.
- No secret, credential, or unmasked personal data in examples.
- Audit evidence is sufficient for reconstruction.

---

## 5. Deterministic Checks First

Run these before any AI review:

```bash
python3 _meta/tools/check_specs.py
```

Plus:

- ID and cross-reference scan: every referenced `MOD-TYPE-NNN` exists.
- Appendix A parity: every FR appears once.
- Table parser: consistent column counts, allowing escaped pipes.
- JSON block validation.
- Source URL fetch/status and access date.
- Placeholder scan: `TODO`, `TBD`, `FIXME`, `<!-- APPEND -->`.
- Calculation harness: run every `CALC`/`ALG` worked example.
- Link checker for internal paths.
- Nomenclature lint: module code, casing, table/column pattern, suffix rules.

Only after these pass should an AI reviewer spend context on semantics.

---

## 6. AI Review Contract

### 6.1 Inputs the reviewer receives

- The artifact under review (one module or one design section).
- The relevant standard (`specification-standard.md`, `artifact-nomenclature.md`).
- The module brief and the checklist.
- The source list and access dates.
- The acceptance criteria.
- **Not** the author’s rationale, hidden chain of thought, or a request to “make it sound good.”

### 6.2 Output the reviewer must produce

A findings table, not prose praise:

| Field | Meaning |
|---|---|
| `finding_id` | Stable ID for the review, e.g. `REV-ACP-001` |
| `severity` | `Critical`, `High`, `Medium`, `Low` |
| `artifact` | File and line or section |
| `requirement` | FR/BR/ALG/RPT/CFG/EXT ID, if applicable |
| `finding` | What is wrong or missing |
| `evidence` | Quote, source, or contradiction |
| `proposed_fix` | Specific change, not a vague suggestion |
| `confidence` | High/Medium/Low |
| `needs_human` | Yes/No; legal/tax/payroll items usually Yes |

### 6.3 Rules for the reviewer

- Do not rewrite the artifact; report findings.
- Do not invent sources; if a claim lacks a source, say so.
- Do not accept a requirement because it is plausible; check the acceptance criteria.
- Do not average disagreements between reviewers; escalate them.
- Do not review the whole corpus in one pass; chunk by module and section.
- Stop and ask when the standard is ambiguous; do not guess.

### 6.4 Severity definitions

| Severity | Meaning | Gate |
|---|---|---|
| **Critical** | Wrong legal/tax/payroll result, unsafe data handling, or a specification that cannot be implemented | Block |
| **High** | Missing required behavior, contradictory rule, undefined interface, broken traceability | Block |
| **Medium** | Ambiguity, incomplete edge case, weak acceptance criterion | Fix before approval |
| **Low** | Wording, naming, formatting, non-normative clarity | Backlog |

---

## 7. Review Workflow

1. **Author self-check** — run deterministic checks; fix mechanical defects.
2. **Primary review** — Claude Code + Claude reviews the module against the checklist; produces
   findings.
3. **Author triage** — accept, reject with reason, or defer each finding.
4. **Second review** — ChatGPT reviews high-risk modules or a sample; focuses on assumptions, edge
   cases, and regulatory overreach.
5. **Reconciliation** — disagreements go to the human domain expert or architecture lead; do not
   average.
6. **Human domain review** — legal/tax/payroll/privacy sign-off on the relevant sections.
7. **Gate** — no open Critical/High; Medium fixed or explicitly accepted; evidence recorded.
8. **Re-review on change** — every model or artifact version change re-runs the deterministic checks
   and samples the findings.

### 7.1 Sampling

- **100%** of high-risk modules: VAT, GDT, GEC, PYR, QPR, UPR, SRC, HRS, GED, TNA, ACR, ACP.
- **100%** of architecture, nomenclature, and traceability artifacts.
- **20–30%** sample of low-risk modules, plus 100% structural checks.
- Every new module gets a full review before it enters the corpus count.

### 7.2 High-risk module list

Tax, payroll, social insurance, e-invoicing, customs/excise, direct tax, employee documents,
biometric time and attendance, credit, and any module that posts to the ledger or files with an
authority.

---

## 8. Model Selection Guidance

### 8.1 Claude Code + Claude

**Use for:** primary independent review; long-document consistency; repository-aware checks;
architecture and nomenclature review; producing structured findings.

**Strengths:** long context, file tools, strong prose and structure review.

**Limits:** still an LLM; may miss jurisdiction-specific legal nuance; cannot certify compliance.

### 8.2 ChatGPT

**Use for:** second opinion on high-risk modules; adversarial “find the contradiction” passes;
alternative architecture framing; checking that the first reviewer did not anchor on the author’s
wording.

**Limits:** different blind spots, not necessarily better; use it to challenge, not to confirm.

### 8.3 Qwen

**Use for:** bulk sampling, cost-efficient triage, Arabic/English language checks, and a third
independent signal.

**Limits:** not a substitute for Claude/ChatGPT or a human expert; model availability and data terms
vary.

### 8.4 What not to do

- Do not use the same model, same context, and same prompt as the author and call it verification.
- Do not ask “is this good?”; ask “find the defects against this checklist.”
- Do not let the reviewer edit the file directly.
- Do not accept a legal conclusion from an AI without a human expert.
- Do not treat a benchmark score as evidence that this corpus is correct.

---

## 9. Data, Cost, and Operations

### 9.1 Data handling

- The corpus is generic business/regulatory content; still check each provider’s data-processing and
  no-training terms.
- Never send tenant data, customer data, credentials, or confidential legal advice to a third-party
  model without approval.
- Redact names, identifiers, and commercial terms from examples before external review.

### 9.2 Cost and throughput

- Deterministic checks are cheap; run them always.
- Primary review: all modules, one module at a time.
- Second review: high-risk modules and a sample, not the entire corpus.
- Third review: sampling and language checks.
- Budget review time per module; do not let review become the bottleneck.

### 9.3 Evidence

Record for each review:

- Reviewer model and version.
- Prompt/checklist version.
- Date and artifact hash.
- Findings table and resolution.
- Human sign-off, where required.

### 9.4 Metrics

- Findings per module by severity.
- False-positive rate by reviewer.
- Escaped defects found later.
- Review cycle time.
- Coverage: modules reviewed, sections sampled, sources checked.

---

## 10. Prompt Templates

### 10.1 Completeness reviewer

```text
You are an independent specification reviewer. Review only the attached module
specification against the provided standard and checklist.

Do not rewrite the document. Do not praise it. Produce a findings table with:
severity, file/line or section, requirement ID, finding, evidence, proposed fix,
confidence, and whether a human domain expert is required.

Check: required headings, front matter, unique IDs, Appendix A parity, interface
blocks, events, posting contract, acceptance criteria, edge cases, source support,
tenant/decimal/platform terms, placeholders, and nomenclature.

If a claim lacks a source or a testable acceptance criterion, report it.
If the standard is ambiguous, report the ambiguity instead of guessing.
```

### 10.2 Adversarial reviewer

```text
You are a red-team reviewer. Your job is to find contradictions, missing edge cases,
regulatory overreach, and hidden assumptions in the attached specification.

Do not summarize. Do not rewrite. For every finding, cite the exact text and explain
the failure scenario. Prioritize: wrong legal/tax result, unsafe data handling,
undefined behavior, and requirements that cannot be tested.

Ask: what happens when the input is missing, duplicated, late, reversed, or in a
different jurisdiction? What does the spec silently assume? Which source does not
actually support the claim?
```

### 10.3 Architecture reviewer

```text
Review the module boundary and interfaces. Check data ownership, posting ownership,
required/optional peers, standalone stubs, circular dependencies, duplicate logic,
and cross-module leakage.

Report findings only. Do not propose a new architecture unless the current one is
contradictory. Cite the FR/EXT IDs involved.
```

### 10.4 Nomenclature reviewer

```text
Review the artifact names against the artifact nomenclature standard. Check module
namespace, casing, table/column patterns, constraint/index names, Rust-like type and
module names, API routes, event names, report/screen/job IDs, test names, migrations,
config keys, and permissions.

Report every violation with the exact name and the rule it breaks. Do not rename
silently.
```

---

## 11. Anti-Patterns

- “The checker passes, so the spec is correct.”
- “The same model reviewed it, so it is independent.”
- “The reviewer rewrote it; it reads better now.”
- “Legal said it looks fine” without a cited source and effective date.
- “We reviewed 36 modules in one prompt.”
- “The model is newer, so the findings are obsolete.”
- “No findings” without a checklist and evidence.
- “We average the two reviewers’ opinions.”

---

## 12. Recommended Immediate Setup

1. Keep **DeepSeek Harness** as author and orchestration.
2. Add **Claude Code + Claude** as the primary independent reviewer, with the repository mounted
   read-only or with a no-edit instruction.
3. Add **ChatGPT** for high-risk modules and adversarial passes.
4. Add **Qwen** only if you need a third signal, bulk sampling, or Arabic checks.
5. Keep the **deterministic checker** as the first gate.
6. Add a **human GCC tax/legal/payroll expert** for final sign-off.
7. Record model/version/prompt/artifact hash for every review.
8. Re-run the review when the model or the artifact changes.

---

## 13. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-09 | ERP Functional Specs project | Initial independent verification protocol: roles, model matrix, deterministic checks, review contract, workflow, prompts, and evidence. |
