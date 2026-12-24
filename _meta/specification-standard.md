# ERP Functional Specification Standard

**Version:** 1.1.0  
**Status:** Normative for all module specifications  
**Last updated:** 2026-12-07

This standard defines how each ERP module in this project is specified. It is written for
specification authors and reviewers. It is **not** required reading for a team that implements a
single module: every module specification must be independently implementable (see §3).

---

## 1. Purpose

The project captures **business-domain functional requirements** for ERP modules. A module
specification is a contract between business stakeholders, functional designers, and an
independent implementation team. It describes *what* the business needs, *which decisions and
calculations* must be made, *which data* must be retained, and *which interfaces* the module
requires or provides — without prescribing implementation technology.

A specification is successful when:

1. Business stakeholders can confirm that it describes the business correctly.
2. An implementation team that has never read another module's specification can build and accept
   the module using this document plus the interface test doubles it defines.
3. Reviewers can trace every requirement to business rules, data, interfaces, and acceptance
   criteria.
4. No requirement is derived from, or encourages copying of, another product's source code.

---

## 2. Scope Boundary

### 2.1 In Scope

- Business capabilities, business events, and end-to-end business processes.
- Actors, responsibilities, approvals, and segregation-of-duties rules stated in business terms.
- Business rules, policies, calculation methods, rounding, tolerances, and validation semantics.
- Logical data structures and their business invariants, expressed in the JSON notation of §8.
- Algorithms and decision procedures, expressed in the pseudocode notation of §10.
- Lifecycles, statuses, and permitted transitions of business objects.
- Business interfaces with other modules: data contracts, required behavior, errors, idempotency,
  and standalone/degraded behavior.
- Business reports and inquiries: purpose, grain, parameters, columns, and reconciliation meaning.
- Controls, audit evidence, compliance obligations, and retention rules stated as business policy.
- Business configuration parameters and their effect on behavior.

### 2.2 Out of Scope

- User-interface layout, navigation, screen design, visual design, accessibility, and UX copy.
- Technology choices, programming languages, frameworks, databases, tables, indexes, ORMs, APIs,
  network protocols, queues, caches, deployment topology, and infrastructure — **except** the
  fixed cross-cutting platform profile in §2.4, which is restated locally in Appendix D.
- Performance, throughput, latency, scalability, availability, backup, and disaster recovery
  targets, except where a *business* deadline or statutory timing is intrinsic to the requirement
  (for example, "payment must be executed by the due date").
- Security implementation (authentication, encryption, key management); only business access
  roles and segregation-of-duties constraints are specified.
- Vendor-specific internal design, source code, database schemas, private APIs, or decompiled
  artifacts.
- Tax, payroll, and statutory calculations that are jurisdiction-specific **unless** they are
  expressed as parameterized rules with explicit inputs, effective dates, and jurisdiction
  boundaries.

### 2.3 Boundary Test

Before adding a statement, ask: *"Is this a business decision, business fact, business rule, or
business data?"* If it is a rendering, storage, transport, or technology decision, exclude it. If
it is a legal or regulatory obligation that constrains business behavior, include it as a
parameterized business rule and state the jurisdiction.

---

### 2.4 Fixed Platform Profile (Exception)

The project has fixed three cross-cutting implementation constraints:

1. **PostgreSQL 16 or later** is the database everywhere.
2. **Exact decimals** equivalent to Java `BigDecimal` are used everywhere for monetary, rate,
   quantity, percentage, and hours values; binary floating point is prohibited.
3. **`tenant_id`** is present on every tenant-scoped record and is the leading component of every
   primary key, natural unique key, composite foreign key, and tenant-scoped index.

These are implementation constraints, not business requirements. They are defined in
`_meta/implementation-profile.md` and restated in each module's **Appendix D — Platform
Conformance**, so a module remains independently buildable. Physical DDL, indexing, partitioning,
and migration design remain out of scope. If this profile conflicts with a business rule, the
business rule wins and the profile is corrected.

---

## 3. Self-Containment Principle (Normative)

Each module must be developable **independently**. Therefore every `SPEC.md` is self-contained.
The following rules are mandatory and are reviewed explicitly.

| Rule | Requirement |
|---|---|
| **SC-1 Local definitions** | Every business term, entity, field, status, error code, event, and interface used normatively is defined inside the module specification (glossary, entity catalog, or interface section). Other specifications may be cited for context only. |
| **SC-2 Local interface contracts** | Every interaction with another module is defined in §7 as a local contract with direction, trigger, data contract, results, business errors, idempotency, and timing. "See the other module's spec" is never a normative statement. |
| **SC-3 Required vs optional** | Every external dependency is marked **Required** or **Optional**. A Required dependency has a locally specified contract, a stub description, and conformance scenarios. An Optional dependency has a defined degraded behavior when absent. |
| **SC-4 Ownership boundary** | The specification states which business data the module owns and which data it reads or snapshots. The module never writes another module's data directly; all changes flow through defined interfaces or events. |
| **SC-5 Local value sets** | Used currency codes, country codes, tax categories, statuses, dimension names, and account purposes are listed locally or defined by an international standard named in the document. No dependency on an external code list that is not specified. |
| **SC-6 Standalone acceptance** | Every functional requirement must be acceptable using this specification plus the contract test doubles defined in §7.8. Appendix C lists the complete standalone build kit. |
| **SC-7 Intentional restatement** | Shared definitions (money, dates, rates, journal contract, common entities) are repeated locally where needed and marked *(shared definition, locally restated)*. They must match `_meta/shared-dictionary.md` at the stated version; any deliberate deviation is recorded as an open question. |
| **SC-8 Informative references** | References to other module specifications, vendor manuals, or standards are informative. They must never be necessary to understand a normative requirement. Use module IDs (for example "module GNL") rather than file paths. |

### 3.1 Consequences

- **Duplication is correct.** A supplier-invoice posting rule appears in the ACP specification even
  though the GNL specification also describes journal acceptance. The ACP copy defines what ACP
  emits; the GNL copy defines what GNL accepts. They must agree, and reviewers check agreement.
- **Interfaces are products.** Each interface has an identifier, a version, an owner, a stub, and
  conformance scenarios. A module team can build and test before the peer module exists.
- **No hidden coupling.** A requirement that only makes sense after reading another module's
  document is a defect.
- **Independent versioning.** Each module specification and each interface carries its own
  semantic version. A change to one module's interface requires a compatibility review, not a
  rewrite of its consumers' specifications.

### 3.2 Self-Containment Review Test

A reviewer who has read only the module specification must be able to answer, without opening any
other file:

1. What data does the module own, and what does it merely reference or snapshot?
2. For every external call: who owns it, what is sent, what comes back, what can fail, what is
   retried, and what happens when the peer is missing?
3. What exact journal entries and events leave the module, and with what values and timing?
4. What does the module do in standalone/degraded mode?
5. How is each requirement accepted using stubs?

If any answer requires another document, the specification is not self-contained.

---

## 4. File Layout, Naming, and Front Matter

Each module directory contains exactly one normative specification:

```
<ModuleDirectory>/SPEC.md
```

Diagrams, if any, are embedded as text or Mermaid in the same file. Do not split normative content
across multiple files; a module folder must remain valid when copied elsewhere.

Every `SPEC.md` begins with YAML front matter:

```yaml
---
module_id: ACP
module_name: Accounts Payable
spec_version: 1.0.0
status: Draft                  # Draft | In Review | Approved | Superseded
last_updated: 2026-12-06
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL, MCR]           # contracts are defined locally, not by reading peer specs
  optional: [CSB, PDC]
provides_to: [GNL, CSB, PDC]
shared_dictionary_version: 1.0.0
implementation_profile: postgresql-16
tenancy: tenant_id
---
```

Semantic versioning:

- **Major**: a normative behavior or interface change that breaks existing conformance.
- **Minor**: new capabilities or backward-compatible interface additions.
- **Patch**: clarifications, corrections, non-normative edits.

A **Revision History** table follows the front matter with version, date, author, and change.

---

## 5. Identifiers and Traceability

| Artifact | Pattern | Example |
|---|---|---|
| Functional requirement | `<MOD>-FR-nnn` | `ACP-FR-014` |
| Business rule | `<MOD>-BR-nnn` | `ACP-BR-007` |
| Calculation rule | `<MOD>-CALC-nnn` | `ACP-CALC-003` |
| Algorithm | `<MOD>-ALG-nnn` | `ACP-ALG-002` |
| Process | `<MOD>-PROC-nnn` | `ACP-PROC-001` |
| Report | `<MOD>-RPT-nnn` | `ACP-RPT-005` |
| Configuration parameter | `<MOD>-CFG-nnn` | `ACP-CFG-002` |
| Business error | `<MOD>-E-nnn` | `ACP-E-021` |
| Open question | `<MOD>-OQ-nnn` | `ACP-OQ-001` |
| External interface | `EXT-<MOD>-<PEER>-nn` | `EXT-ACP-GNL-01` |
| Event | `evt.<module>.<object>.<action>` | `evt.acp.invoice.posted` |
| Entity | PascalCase name | `SupplierInvoice` |

Rules:

- Identifiers are permanent and never reused, even after deletion.
- Number blocks may be reserved per capability; gaps are allowed and indicate retired items.
- Every FR appears in Appendix A with title, priority, and section.
- Every ID referenced in the text must exist in the same file.
- Events use the canonical project names from `_meta/shared-dictionary.md`; payload schemas are
  defined locally.
- Cross-module references use module IDs, never file paths.

---

## 6. Functional Requirement Authoring Rules

### 6.1 Statement Style

- Write in the active voice with **"shall"**: "The module shall calculate the due date from the
  invoice date and the payment-term installments."
- One requirement per ID. Do not bundle independent behaviors with "and" unless they are one
  business decision.
- Make it testable. Avoid "appropriate", "user-friendly", "efficient", "etc." in normative text.
- State the business result, not the interaction. "The module shall reject..." is acceptable;
  "the module shall display a red banner..." is not.
- Quantify where the business quantifies: thresholds, tolerances, day-count conventions, rounding,
  effective dates, limits.
- Name the actor by role, not by job title or person.
- Separate policy from mechanism: *who may approve* is policy; *how approval is captured* is out of
  scope.

### 6.2 Requirement Block

Use this block. Required lines: title, Priority, Actors, Statement, Acceptance criteria. Include
other lines only when they add normative content.

```markdown
#### ACP-FR-001 — Capture a supplier invoice

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall record a supplier invoice with supplier, invoice number,
  invoice date, currency, gross amount, tax amount, payment terms, and one or more distribution
  lines before any approval or posting can occur.
- **Preconditions:** The supplier is active and the accounting period for the invoice date is not
  permanently closed.
- **Trigger:** Receipt of a supplier invoice.
- **Inputs:** Invoice header, distribution lines, tax lines, attachments metadata.
- **Outcome:** A `SupplierInvoice` exists in status `Draft` with a unique internal identifier and a
  business document number from the configured sequence.
- **Rules:** ACP-BR-001, ACP-BR-002, ACP-CALC-001
- **Interfaces:** EXT-ACP-GNL-01
- **Acceptance criteria:**
  1. Given an active supplier and an open period, when an invoice is captured with a positive gross
     amount, then a Draft invoice exists and no journal entry has been posted.
  2. Given a duplicate supplier invoice number for the same supplier and fiscal year, when capture
     is attempted, then the module rejects it with ACP-E-003 and preserves the existing invoice.
  3. Given a gross amount that differs from the sum of distributions plus tax by more than the
     configured tolerance, when capture is attempted, then the module rejects it with ACP-E-004.
```

### 6.3 Priority

Use MoSCoW:

- **Must** — required for the module to be viable; absence blocks go-live.
- **Should** — important, with a documented workaround.
- **Could** — desirable, deferred without workaround.
- **Won't (this release)** — explicitly excluded; keep out of §3 and note in §1.4 or §12.

### 6.4 Acceptance Criteria

- Use Given/When/Then or an equally testable numbered form.
- Include at least one positive path and the most important business-failure path.
- For calculations, include a worked numeric example with currency and rounding.
- Criteria are business-observable: state the resulting data, status, journal, event, or error.
- Do not reference test frameworks, APIs, or database state.

---

## 7. Business Rules, Calculations, and Errors

### 7.1 Rule Catalog

Every rule has an ID, a normative statement, scope, enforcement timing, and the error raised when
violated.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACP-BR-004 | An invoice may not be approved by the same actor who captured it. | All invoices | Approval | ACP-E-010 |

### 7.2 Calculation Rules

For every calculation, specify:

- Inputs and their types/units.
- Formula in plain mathematics or pseudocode.
- Rounding point, mode, and currency scale.
- Sign convention.
- Worked example with real numbers.
- Treatment of edge values (zero, negative, missing rate, leap day, period end).

### 7.3 Error Catalog

Business errors are first-class. Use `MOD-E-nnn`, with a business meaning, not a technical message.

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| ACP-E-003 | Duplicate supplier invoice number | "Invoice number already exists for this supplier and fiscal year." | Open existing invoice or correct the number. |

Group errors by capability if the catalog is long.

---

## 8. Data Structure Notation (JSON)

Logical entities are described as JSON objects. This is a **specification notation**, not a
database schema or API payload. Implementations may store the data differently as long as the
business content, invariants, and history are preserved.

Every tenant-scoped entity has an implicit immutable `tenant_id` (UUID). It is the leading component
of the primary key `(tenant_id, id)`, every natural unique key, and every composite foreign key. It
may be omitted from individual field lists when the specification says so; Appendix D lists the
module's global exceptions and representative natural keys.

### 8.1 Entity Definition

```json
{
  "name": "SupplierInvoice",
  "kind": "aggregate_root",
  "description": "A supplier's claim for payment before settlement.",
  "identity": ["tenant_id", "invoice_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true,
     "description": "Immutable tenant discriminator; leading key component."},
    {"name": "invoice_id", "type": "uuid", "required": true, "immutable": true,
     "description": "Internal immutable identifier."},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true,
     "description": "Business-visible number from the invoice sequence."},
    {"name": "supplier_id", "type": "ref(Supplier)", "required": true},
    {"name": "invoice_date", "type": "date", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|PartiallySettled|Settled|Reversed|Cancelled)",
     "required": true},
    {"name": "lines", "type": "array(InvoiceLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "gross_amount.amount = SUM(lines.net_amount.amount) + SUM(lines.tax_amount.amount)",
    "gross_amount.currency = lines[*].net_amount.currency"
  ],
  "lifecycle": "ACP-SM-001"
}
```

### 8.2 Type Vocabulary

| Type | Meaning |
|---|---|
| `string(n)` | UTF-8 text, maximum `n` characters unless stated. |
| `uuid` | Opaque immutable identifier. |
| `int`, `bool` | Integer, boolean. |
| `decimal(p,s)` | Exact decimal with precision `p` and scale `s`; serialize as a string. |
| `money` | `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`; exact decimal, never a binary float. |
| `exact decimal` | Arbitrary-precision base-10 value; Java `BigDecimal` / PostgreSQL `NUMERIC`; JSON as string. |
| `tenant_id` | Immutable tenant UUID; leading component of tenant-scoped keys. |
| `date` | ISO 8601 calendar date (`YYYY-MM-DD`). |
| `datetime` | ISO 8601 timestamp with offset. |
| `rate` | Decimal string with at least 12 significant digits; direction is always stated. |
| `enum(A\|B)` | One of the listed values. |
| `ref(Entity)` | Identifier of another entity; the referenced entity is defined in this spec. |
| `array(T)` | Ordered list of `T`; state cardinality. |
| `object` | Inline structure defined adjacent to use. |

Amounts are decimal strings, never binary floating point. Default currency scale is the ISO 4217
minor-unit scale unless the specification states otherwise. *(Shared definition, locally
restated.)*

### 8.3 Invariants

- Express invariants as predicates that must hold after every committed business transaction.
- Allowed functions: `SUM`, `COUNT`, `MIN`, `MAX`, `ABS`, `ROUND`, `ALL`, `ANY`, `EXISTS`.
- State whether an invariant is checked at entry, at posting, or continuously.
- Invariants involving external data must name the snapshot or interface used.

### 8.4 External Entity Views

An external entity view is a local, minimal definition of data owned by another module. It states
the fields this module relies on, the owner, the freshness expectation, and the behavior when the
data is unavailable.

```json
{
  "name": "SupplierView",
  "owner": "Business Partner master data (external to this module)",
  "purpose": "Minimum supplier data required to capture and pay an invoice.",
  "fields": [
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "tax_registration_numbers", "type": "array(string(40))", "required": false},
    {"name": "default_currency", "type": "string(3)", "required": true},
    {"name": "payment_term_id", "type": "ref(PaymentTermView)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read at invoice capture and approval; the invoice keeps an immutable snapshot.",
  "fallback": "If the supplier service is unavailable, capture is blocked; existing invoices remain usable."
}
```

### 8.5 Snapshots

Where later business decisions depend on master data (price, rate, tax rate, supplier name, bank
details), the specification states which values are snapshotted onto the transaction, when, and
why. Snapshots are business evidence, not caching.

---

## 9. State Machine Notation

Use a transition table plus a textual summary. A diagram is optional and never normative.

| ID | State | Meaning |
|---|---|---|
| ACP-SM-001 | SupplierInvoice lifecycle | From capture to settlement or reversal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Required fields complete | Submitted | Approval request raised |
| Submitted | Approve | Approver authorized; SoD satisfied | Approved | Approval evidence stored |
| Approved | Post | Period open; accounts determined | Posted | Journal emitted; open item created |

Rules:

- Every state has a business meaning.
- Every transition names the business event, the guard, and the observable side effects.
- Terminal states are explicit.
- Reopen, cancel, and reverse paths are specified, including their accounting consequences.
- No transition may be defined only by a UI action.

---

## 10. Algorithm Pseudocode Notation

Algorithms are written in neutral pseudocode. They must be implementable in any language without
guessing business decisions.

### 10.1 Conventions

- Keywords in uppercase: `ALGORITHM`, `INPUT`, `OUTPUT`, `PRECONDITION`, `POSTCONDITION`, `STEPS`,
  `IF`, `THEN`, `ELSE`, `FOR EACH`, `WHILE`, `RETURN`, `RAISE`, `LET`.
- Assignment: `LET x := expression`.
- Equality: `=`. Not-equal: `<>`.
- Lists are ordered unless stated; use `ORDER BY` explicitly when order matters.
- Money arithmetic preserves currency; adding different currencies is an error.
- `ROUND_HALF_UP(x, c)` rounds to `c` decimal places, ties away from zero.
- `MINOR_UNITS(currency)` returns the ISO 4217 minor-unit scale.
- `CONVERT(amount, from, to, rate_type, date)` is defined in §10.2; implementations must not
  invent a different conversion order.
- Every algorithm states its rounding points and error behavior.
- Every algorithm includes at least one worked example with numbers.

### 10.2 Money and Rate Conventions *(shared definition, locally restated)*

- Internal calculation precision: at least 6 decimal places for amounts and 12 significant digits
  for rates. Final monetary results are rounded to the target currency's minor units.
- Default rounding mode: half-up. A currency or configuration may specify a different statutory
  mode; the specification names it.
- A rate is always quoted as **1 unit of `from` = rate units of `to`**, with `from`, `to`, rate
  type, and effective date.
- Direct conversion: `ROUND_HALF_UP(amount * rate, MINOR_UNITS(to))`.
- Inverse rate: `ROUND_HALF_UP(1 / rate, 12)` before use; the inversion is recorded.
- Triangulation: convert to the ledger's functional currency, then to the target, rounding only at
  the final step unless a statutory rule requires intermediate rounding.
- Realized exchange differences are recognized on settlement; unrealized differences on
  revaluation. The module that owns the transaction recognizes realized differences; the currency
  module owns unrealized revaluation unless this specification states otherwise.
- Never compare monetary values across currencies without conversion; compare in functional
  currency.

### 10.3 Algorithm Block

```text
ALGORITHM ACP-ALG-002 — Allocate a payment to open items

INPUT:
  payment: money
  open_items: list<OpenItem>            // candidate items, same currency as payment
  strategy: enum(OLDEST_FIRST | DUE_DATE | MANUAL)
OUTPUT:
  allocations: list<Allocation>
  unapplied: money

PRECONDITIONS:
  - payment.amount > 0
  - every open_item.currency = payment.currency

POSTCONDITIONS:
  - SUM(allocations.amount) + unapplied.amount = payment.amount
  - for each allocation: 0 < allocation.amount <= open_item.outstanding

STEPS:
  1. LET candidates := open_items WHERE status IN (Open, PartiallySettled)
  2. IF strategy = OLDEST_FIRST THEN ORDER candidates BY document_date, document_number
     ELSE IF strategy = DUE_DATE THEN ORDER candidates BY due_date, document_date
     ELSE ORDER candidates BY allocation_order
  3. LET remaining := payment.amount
  4. FOR EACH item IN candidates:
       IF remaining = 0 THEN BREAK
       LET amount := MIN(remaining, item.outstanding)
       APPEND Allocation{item, amount} TO allocations
       LET remaining := remaining - amount
  5. LET unapplied := remaining
  6. RETURN allocations, unapplied

ERRORS:
  - ACP-E-031 if a candidate currency differs from payment currency
  - ACP-E-032 if an allocation exceeds outstanding

EXAMPLE:
  payment = 1,000.00 USD; open items 400.00 (due 2026-01-10), 700.00 (due 2026-01-20)
  → allocations 400.00 and 600.00; unapplied 0.00; second item remains 100.00 outstanding.
```

---

## 11. External Interface Notation

Interfaces are the contracts that make independent development possible. Each interface is
defined locally and versioned.

### 11.1 Interface Block

```markdown
#### EXT-ACP-GNL-01 — Post journal entry to the general ledger (v1.0.0)

- **Direction:** Outbound request (this module → GNL)
- **Dependency:** Required
- **Owner:** GNL module (accepts and validates journals)
- **Purpose:** Record the accounting consequence of a posted supplier invoice.
- **Trigger:** Invoice reaches `Posted`.
- **Request:** `JournalEntry` per §7.6.
- **Success result:** Journal accepted with `journal_id`, status `Posted`.
- **Business errors:** GNL-E-001 period closed; GNL-E-002 unbalanced; GNL-E-003 invalid account;
  GNL-E-004 duplicate source event.
- **Idempotency:** `source_event_id` is unique per ledger; a replay returns the original result and
  does not post twice.
- **Timing:** Before the invoice is reported as posted; if the ledger rejects, the invoice remains
  `Approved` and the error is shown to the actor.
- **Standalone stub:** Accept any balanced journal whose accounts exist in the stub chart; store it;
  return a deterministic journal ID. Reject duplicates and closed periods.
- **Conformance scenarios:**
  1. Balanced journal with open period → accepted once; replay returns same ID.
  2. Closed period → rejected with GNL-E-001; invoice remains approved.
  3. Unbalanced journal → rejected with GNL-E-002; no partial posting.
```

### 11.2 Required Content for Every Interface

- Identifier and version.
- Direction and dependency classification.
- Owner and consumer.
- Business purpose and trigger.
- Request/response data contract (JSON with field types and required flags).
- Success and failure semantics, including business error codes.
- Idempotency key and duplicate behavior.
- Ordering and timing relative to the business transaction.
- Standalone stub behavior.
- At least three conformance scenarios (happy path, business failure, replay/duplicate).
- Data ownership: what the receiver may store, and what it must not assume.

### 11.3 Events

Each published event has a canonical name, version, trigger, payload, ordering key, idempotency
key, and consumers. Each consumed event states the behavior on duplicate, out-of-order, and
unknown events. Events are business facts in the past tense.

```json
{
  "event": "evt.acp.invoice.posted",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "trigger": "Supplier invoice committed as Posted",
  "key": "tenant_id + legal_entity_id + invoice_id",
  "payload": {
    "invoice_id": "uuid",
    "legal_entity_id": "uuid",
    "supplier_id": "uuid",
    "gross_amount": "money",
    "posted_at": "datetime"
  }
}
```

### 11.4 Standalone and Degraded Modes

For each optional peer, state:

- What capability is lost when the peer is absent.
- What the module still does.
- How the actor is informed in business terms.
- What data is retained so the interaction can be completed later.
- Whether the mode is permitted in production or only for development/testing.

A Required dependency must still have a stub so the module can be developed and accepted before
the peer exists.

---

## 12. Reports, Controls, and Configuration

### 12.1 Reports

For each report state: ID, name, business question answered, grain (one row per...), parameters,
columns (business meaning), totals/subtotals, drill-down target (business object), typical
recipients, and reconciliation purpose. Do not specify layout or chart type; a column list is
sufficient.

### 12.2 Controls

- **Segregation of duties:** capability pairs that must not be held by the same actor.
- **Approval matrix:** amount thresholds, approver roles, delegation, dual control.
- **Audit trail:** which business facts are immutable, what evidence is retained, who can view it.
- **Reconciliation:** what must reconcile, at what frequency, with what tolerance, and what happens
  on a break.
- **Period controls:** open/closed periods, adjustment rights, lock and reopen authority.
- **Compliance and retention:** statutory records, jurisdiction, retention period, legal hold.
- Avoid technical security controls; state business access rules.

### 12.3 Configuration

| ID | Parameter | Type | Default | Allowed values | Business effect |
|---|---|---|---|---|---|
| ACP-CFG-001 | Invoice approval threshold | money | 10,000 USD | 0..1,000,000 | Invoices at or above require second approval. |

Configuration is business policy, not a settings screen. State the effect, the scope (legal entity,
ledger, module), and whether changes are effective immediately or from a date.

---

## 13. Sources, Derivation, and Intellectual Property

### 13.1 Permitted Sources

- Vendor user guides, help centers, administrator guides, and published training material.
- Public standards: ISO 4217, ISO 3166, ISO 20022, IFRS/IAS, national GAAP, tax authority guidance.
- Accounting and ERP textbooks, professional body guidance, public forums and Q&A.
- Domain knowledge and first-principles business analysis.

### 13.2 Prohibited Sources

- Source code, repositories, decompiled or disassembled artifacts, database schemas, private APIs.
- Leaked or confidential material.
- Another product's internal design documentation not intended for customers.

### 13.3 Handling

- Paraphrase. Do not copy paragraphs, tables, or diagrams. Short quotations are limited to 25
  words, placed in quotation marks, and attributed.
- Record sources actually consulted, with title, publisher, URL, access date, and what they
  informed. Never invent a URL or citation.
- Distinguish **sourced** (S) from **derived** (D) statements in the Derivation Notes. Derived
  statements are the project's own business analysis and carry no third-party claim.
- Jurisdiction-specific values (tax rates, statutory limits, filing deadlines) are marked with
  jurisdiction and effective date, and are configuration, not universal truths.
- If a source cannot be verified, say so; do not present it as sourced.

---

## 14. Mandatory Section Template

Every `SPEC.md` uses these headings in this order. Additional subsections are allowed; reordering
or omitting normative sections is not.

```markdown
# <Module Name> — Functional Specification

<!-- YAML front matter -->

## Revision History

## 1. Purpose and Scope
### 1.1 Purpose
### 1.2 Business Outcomes
### 1.3 In Scope
### 1.4 Out of Scope
### 1.5 Actors and Roles
### 1.6 Definitions Used in This Specification

## 2. Domain Model
### 2.1 Owned Entities
### 2.2 External Entity Views
### 2.3 Entity Relationships
### 2.4 State Machines and Lifecycles
### 2.5 Key Invariants

## 3. Functional Requirements
### 3.1 <Capability>
...
### 3.n <Capability>

## 4. Business Rules and Calculations
### 4.1 Rule Catalog
### 4.2 Calculation Rules
### 4.3 Validation Rules
### 4.4 Error Catalog

## 5. Algorithms
### 5.1 <Algorithm>

## 6. End-to-End Processes
### 6.1 <Process>

## 7. External Interfaces and Self-Containment
### 7.1 Ownership and Dependency Boundary
### 7.2 Required Inbound Interfaces
### 7.3 Provided Outbound Interfaces
### 7.4 Published Events
### 7.5 Consumed Events
### 7.6 General Ledger Posting Contract
### 7.7 Standalone and Degraded Modes
### 7.8 Contract Test Scenarios

## 8. Reports and Inquiries

## 9. Controls, Audit, and Compliance
### 9.1 Segregation of Duties
### 9.2 Approval Matrix
### 9.3 Audit Trail
### 9.4 Reconciliation and Period Controls
### 9.5 Compliance and Retention

## 10. Configuration Parameters

## 11. Edge Cases and Error Handling

## 12. Assumptions and Open Questions

## 13. Sources and Derivation Notes
### 13.1 Public Sources Consulted
### 13.2 Derivation Notes

## Appendix A. Requirement Index
## Appendix B. Glossary
## Appendix C. Standalone Build Checklist

## Appendix D. Platform Conformance
```

---

## 15. Quality Checklist and Definition of Done

A specification is **Done** only when every item is true.

### 15.1 Content

- [ ] Scope is business-domain only; no UI, technology, database, API protocol, or infrastructure.
- [ ] Actors are roles with business responsibilities.
- [ ] Each capability has a coherent set of requirements with no gaps in the lifecycle.
- [ ] Every FR has an ID, priority, statement, actor, rules, and testable acceptance criteria.
- [ ] Every calculation has a formula, rounding rule, worked example, and edge cases.
- [ ] Every algorithm has inputs, outputs, pre/postconditions, errors, and a worked example.
- [ ] Every owned entity has fields, types, required flags, invariants, and lifecycle.
- [ ] Every external entity has a local view, owner, freshness, and fallback.
- [ ] Every state transition has an event, guard, target, and side effects.
- [ ] Reports have grain, parameters, columns, and reconciliation purpose.
- [ ] Controls include SoD, approvals, audit evidence, reconciliation, and period rules.
- [ ] Configuration parameters have scope, defaults, and business effects.
- [ ] Edge cases and errors have business messages and recovery paths.

### 15.2 Self-Containment

- [ ] No normative statement requires another specification.
- [ ] Every external interface has a local contract, version, stub, and conformance scenarios.
- [ ] Required vs optional dependencies are explicit.
- [ ] Degraded modes are defined for every optional dependency.
- [ ] Shared definitions are locally restated and marked.
- [ ] Appendix C lists everything a standalone team needs.
- [ ] Appendix D restates the platform profile: PostgreSQL 16+, BigDecimal-equivalent exact decimals,
      and `tenant_id` as the leading key component.
- [ ] A reader with only this file can answer the five questions in §3.2.

### 15.3 Integrity

- [ ] All IDs are unique and referenced IDs exist.
- [ ] Appendix A matches the requirements in §3.
- [ ] Arithmetic in examples is correct.
- [ ] Statuses and event names are consistent across sections.
- [ ] No `TBD`, `TODO`, placeholder text, or empty section.
- [ ] Assumptions and open questions are explicit and answerable.
- [ ] Sources are real, accessed, and cited; no source code was used.
- [ ] Front matter version and revision history agree.

### 15.4 Review

1. Author self-review against this checklist.
2. Consistency review against `_meta/shared-dictionary.md` and sibling interfaces.
3. Business review by a domain reviewer.
4. Approval recorded in the revision history.

---

## 16. Change Control

- Interface changes require a version increment and a compatibility note.
- A change that alters a shared definition must be raised as a project-level decision; each affected
  module specification restates the new definition in its own next version.
- Deprecated requirements remain in Appendix A marked `Deprecated` until the next major version.
- The module specification is the source of truth for that module; meeting notes and research notes
  are not normative.

---

## 17. Authoring Workflow

1. Read the module brief and identify the owned business capabilities.
2. Draft §1 scope, actors, and definitions; confirm boundaries.
3. Model entities and lifecycles; derive invariants.
4. Write capabilities and requirements; attach rules and acceptance criteria.
5. Write calculations and algorithms with worked examples; verify arithmetic.
6. Define every external interface, stub, event, and degraded mode.
7. Add reports, controls, configuration, and edge cases.
8. Research public sources; write derivation notes; never use source code.
9. Self-review against §15; run the consistency checks in `_meta/consistency-checks.md`.
10. Restate the platform profile in Appendix D and pass the PostgreSQL/BigDecimal/tenant checks.
11. Submit for review; record approval.

---

## 18. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial standard. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added the fixed platform profile (PostgreSQL 16+, BigDecimal-equivalent decimals, tenant_id-leading keys) and Appendix D to the template and quality checks. |

---

*This standard is part of the project's quality system. Changes require a version increment and
review by the project lead.*
