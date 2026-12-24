---
module_id: HLP
module_name: Helpdesk and Support
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [MDM]
  optional: [CRM, ACR, SAL, DOC]
provides_to: [CRM, SAL]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Helpdesk and Support — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial specification of the Helpdesk and Support module (HLP): multichannel intake, queues and routing, service levels and business calendars, entitlement and warranty checks, ticket lifecycle, knowledge, canned responses, satisfaction surveys, returns handoff, audit, retention, and reporting. Aligned to shared dictionary 2.1.0 and three-letter module codes. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Helpdesk and Support module (HLP) is the system of record for **support requests**: it captures a
request from any supported channel, identifies the customer, contact, installed product, and
entitlement, classifies and prioritizes the work, routes it to the right queue and owner, measures the
response and resolution against a service level agreement (SLA), escalates before and after a breach,
records the resolution and its evidence, offers knowledge and approved responses to agents, collects
customer satisfaction, and retains an auditable history.

HLP is a **service-operation and evidence** module. It does not own the customer master, the sales
pipeline, the warranty or service contract, the customer credit position, the document repository, or
the return and credit note. Those belong to Master Data Management (MDM), Customer Relationship
Management (CRM), Accounts Receivable (ACR), Document Management (DOC), and Sales and Order Management
(SAL). HLP reads their data through locally defined views, snapshots what a support decision depends
on, and hands work back through explicit contracts.

HLP is deliberately **channel-neutral and accounting-neutral**. A portal form, an email, a telephone
call, a chat, a partner message, or an imported file creates the same business object and follows the
same lifecycle. HLP **posts no journal entries**, creates **no stock movement**, and calculates **no
payroll**. Chargeable service authorization is an operational approval; invoicing, credit notes, stock
returns, and accounting remain with ACR, SAL, and the General Ledger module (GNL).

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Every support request is captured once and is traceable | Every ticket has a number, a channel, a requester, a customer, a category, a priority, a status, and an append-only audit history. |
| The right ticket reaches the right queue and owner | Every triaged ticket has a queue, a routing rule or default decision, and either an accountable owner or a recorded assignment exception. |
| Service levels are measured on real business time | Every active ticket has response and resolution targets, a business calendar, recorded pauses, and a due time that reconciles to its clock. |
| Escalation is predictable and acknowledged | Every escalation has a level, a trigger, a notified role, an owner, and an acknowledgement or a higher-level escalation. |
| Entitlement is decided from evidence | Every coverage claim cites a warranty, a service contract, a goodwill approval, or an explicit chargeable decision. |
| Customers can help themselves and agents reuse approved content | Every published article and active canned response has an owner, a reviewer, a version, and a use history. |
| Customer satisfaction is measured and acted on | Every resolution cycle is eligible for at most one survey; low scores create an independent quality review. |
| Returns and credits are handed off without duplication | Every return or credit request has a status and a SAL reference; HLP creates no stock or accounting effect. |
| The module works before its peers exist | A manual customer import, manual warranty register, local attachment store, and export mode allow standalone acceptance. |

### 1.3 In Scope

1. **Multichannel intake.** Portal, email, telephone, chat, partner, walk-in, imported file, and
   system-created tickets; requester and channel identification; provisional contacts.
2. **Triage and classification.** Category, service item, product, serial number, language, tags,
   priority, severity, impact, and urgency.
3. **Customer and product linkage.** Customer, contact, installed product, serial number, location,
   and account context, with a local snapshot of the values used for the support decision.
4. **Queues, routing, and assignment.** Queue definitions, ordered routing rules, skills, workload
   balancing, manual reassignment, and ownership.
5. **Service levels and calendars.** SLA policies, response and resolution targets, business
   calendars, time zones, holidays, clock start/stop/pause, attainment, and breach.
6. **Escalation.** Escalation matrices, thresholds, notifications, acknowledgement, and management
   escalation.
7. **Ticket lifecycle.** New, open, in progress, waiting, on hold, resolved, closed, reopened, merged,
   and cancelled states; merge, link, and reopen.
8. **Entitlement and warranty.** Warranty and service-contract coverage, grace periods, exclusions,
   remaining service units, credit standing for chargeable work, goodwill, and chargeable approval.
9. **Knowledge and responses.** Knowledge article authoring, review, publication, retirement,
   suggestion, linkage, feedback, and approved canned responses.
10. **Attachments and evidence.** Attachment metadata, classification, hash, retention, and the link
    to DOC or to the local standalone store.
11. **Satisfaction and quality.** Survey issuance, response capture, CSAT and top-two-box measures,
    low-score review, and corrective action.
12. **Returns and handoffs.** Return, repair, replacement, and credit requests to SAL; entitlement and
    credit views from ACR; customer context from CRM; audit, retention, and reporting.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Customer, contact, address, and installed-product master data | Owned by MDM. HLP stores a local view and a decision snapshot. |
| Sales pipeline, opportunities, campaigns, and account plans | Owned by CRM. HLP may read context and publish service outcomes. |
| Warranty registration, service-contract administration, credit limits, and collections | Owned by ACR. HLP reads an entitlement and credit view and never writes it. |
| Return authorization, credit note, repair order, replacement order, and stock movement | Owned by SAL and the Inventory and Warehouse module (INV). HLP records the request and the outcome reference only. |
| Document content storage, versioning, and e-signature evidence | Owned by DOC. HLP owns attachment metadata and classification. |
| Journal entries, accounts, posting periods, and financial statements | Owned by GNL. HLP posts nothing. |
| Payroll, employee time, and workforce scheduling | Owned by Payroll (PYR) and Time and Attendance (TNA). HLP records agent assignment only as an operational role. |
| Pricing, discounting, and invoicing of chargeable service | Owned by SAL and ACR. HLP records the operational authorization and estimated amount, not a receivable. |
| Legal advice on warranty interpretation or consumer protection | External. HLP records the policy, the decision, and the evidence. |
| User-interface layout, database schema, API protocol, and infrastructure | Project-wide exclusion. HLP defines business fields, rules, statuses, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Support Agent** | Captures, triages, works, responds to, resolves, and documents tickets within assigned queues. |
| **Support Team Lead** | Owns queue performance, assigns and reassigns work, approves operational exceptions, and reviews low satisfaction. |
| **Service Manager** | Owns SLA policy, escalation matrix, service quality, chargeable service approval above the team-lead limit, and management escalation. |
| **Support Administrator** | Maintains queues, routing rules, categories, calendars, SLA policies, and knowledge settings; resolves configuration issues. |
| **Customer / Requester** | Raises a request, supplies information, confirms resolution, responds to a survey, and may reopen within the allowed window. |
| **Contact** | A named person at the customer who is authorized to raise or discuss tickets; may differ from the requester. |
| **Customer Account Manager** | Represents the customer commercially, receives escalation notices, and coordinates goodwill and chargeable decisions. |
| **Finance Credit Controller** | Confirms credit standing for chargeable service and approves credit exceptions in ACR. |
| **Knowledge Manager** | Owns the article catalogue, review calendar, publication standards, and retirement. |
| **Quality Reviewer** | Reviews low satisfaction and repeat failures independently of the resolving agent. |
| **Data Protection Officer** | Approves survey consent, personal-data retention, anonymization, and legal hold release. |
| **Internal Auditor** | Samples tickets, SLA clocks, escalations, entitlement decisions, merges, reopens, surveys, and retention actions. |
| **Partner / Third Party** | Supplies information or a fix for a ticket that is waiting on an external dependency. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **HLP** | The Helpdesk and Support module. |
| **Ticket** | A single support request with a customer, a requester, a category, a priority, a status, and an audit history. |
| **Queue** | A named work group with an owner role, a business calendar, a default SLA policy, and an assignment mode. |
| **Category** | The business classification of the request, such as billing question, technical fault, or service request. |
| **Service item** | The specific product or service capability a ticket is about, within a category. |
| **Priority** | The business urgency of the ticket, from `P1` (critical) to `P4` (low). |
| **Severity** | The technical or operational impact of the fault, from `S1` (critical) to `S4` (cosmetic), independent of commercial priority. |
| **SLA** | A service level agreement: the response and resolution targets that apply to a ticket, together with the calendar and pause rules. |
| **Response target** | The business minutes allowed from ticket creation to the first customer-visible response by an agent. |
| **Resolution target** | The business minutes allowed from ticket creation to the resolution that stops the resolution clock. |
| **Business calendar** | The working days, working hours, time zone, holidays, and exception days used to count SLA time. |
| **SLA clock** | The recorded state of one target for one ticket: started, paused, stopped, met, breached, or cancelled. |
| **Pause** | A period during which a resolution clock does not accumulate time because the ticket is waiting on the customer, a third party, or an approved hold. |
| **Breach** | The condition in which the consumed business minutes exceed the target before the clock is met. |
| **Escalation** | A recorded management action that follows a threshold, a severity age, a lack of response, or a repeat reopen. |
| **Entitlement** | The determined right to service: warranty, service contract, goodwill, chargeable, unverified, expired, or excluded. |
| **Warranty** | A time-bounded product guarantee registered by ACR for a serial number, with coverage and exclusions. |
| **Service contract** | A time-bounded agreement registered by ACR that includes service hours, response multipliers, and exclusions. |
| **Chargeable service** | Work that is not covered by warranty or contract and must be authorized before it proceeds. |
| **Knowledge article** | A versioned, reviewed document that explains a symptom, cause, or procedure to an internal or customer audience. |
| **Knowledge link** | The recorded use of one article version on one ticket, with optional usefulness feedback. |
| **Canned response** | An approved message template with declared variables, used to answer common requests consistently. |
| **Satisfaction survey** | A one-per-resolution-cycle invitation to rate the service from 1 to 5 and add an optional comment. |
| **CSAT** | Customer satisfaction score: the arithmetic mean of valid survey scores, expressed to two decimal places. |
| **Reopen** | The return of a resolved or closed ticket to active work within the reopen window, preserving its history. |
| **Merge** | The consolidation of a duplicate ticket into a canonical ticket, preserving messages, attachments, and links. |
| **Link** | A typed relationship between two tickets that does not change their ownership or service levels. |
| **Retention** | The configured period for which a record is kept before anonymization or deletion, subject to legal hold. |

### 1.7 Conventions Used in This Specification

**Money and exact decimals** *(shared definition, locally restated)*. A monetary value is
`{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. The amount is an exact base-10
decimal equivalent to Java `BigDecimal`, stored as PostgreSQL `NUMERIC`, and serialized as a string.
Binary floating point is never used. The default scale is the ISO 4217 minor-unit scale; the default
rounding is half-up (ties away from zero), and any different rule is named where it applies.

**Dates, times, and durations.** Business dates are ISO 8601 calendar dates (`YYYY-MM-DD`).
Timestamps are ISO 8601 with an offset and are converted to the queue calendar's time zone for
service-level counting. Durations are whole minutes unless a parameter states otherwise.

**Percentages.** A percentage is a value from 0.00 to 100.00 with two decimal places, stored as an exact
decimal, not a fraction. Attainment and top-two-box values are percentages.

**Rounding.** `ROUND_HALF_UP(value, places)` rounds to the stated number of decimal places with ties
away from zero. Rounding occurs only at the point named by the applicable calculation rule.

**Tenancy.** Every tenant-scoped record carries an immutable `tenant_id` as the leading component of its
primary key and every tenant-scoped unique key, foreign key, and index. No cross-tenant reference is
permitted.

**Identities.** Every owned entity has an internal immutable identifier. A human-readable ticket number,
queue code, policy code, article code, or response code is unique within its stated tenant scope and is
never reused.

---

## 2. Domain Model

### 2.1 Owned Entities

HLP owns tickets, messages, attachments, links, queues, routing rules, SLA policies, business
calendars, SLA clocks, escalation rules and events, entitlement decisions, knowledge articles and
links, canned responses, satisfaction surveys, quality reviews, support agent assignment profiles,
provisional contacts, return requests, and ticket audit events. It does not own the customer master, contact master, installed-product master,
warranty, service contract, credit position, document content, return authorization, credit note, stock,
employment record, or journal.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key and every tenant-scoped unique key, foreign key, and index. Global reference
entities are listed in Appendix D. Every money, rate, percentage, quantity, and service-unit value is an
exact decimal equivalent to Java `BigDecimal`, stored as PostgreSQL `NUMERIC`; durations are integer
minutes. Binary floating point is not used.

#### 2.1.1 Ticket

```json
{
  "name": "Ticket",
  "kind": "aggregate_root",
  "description": "A support request with its customer, classification, ownership, service level, and lifecycle.",
  "identity": ["tenant_id", "ticket_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "subject", "type": "string(200)", "required": true},
    {"name": "description", "type": "string(8000)", "required": true},
    {"name": "channel", "type": "enum(PORTAL|EMAIL|PHONE|CHAT|PARTNER|WALK_IN|IMPORT|SYSTEM)", "required": true, "immutable": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "contact_id", "type": "uuid", "required": true},
    {"name": "contact_verified", "type": "bool", "required": true},
    {"name": "contact_source", "type": "enum(MDM|PROVISIONAL)", "required": true},
    {"name": "installed_product_id", "type": "uuid", "required": false},
    {"name": "serial_number", "type": "string(80)", "required": false},
    {"name": "category_code", "type": "string(40)", "required": true},
    {"name": "service_item_code", "type": "string(40)", "required": true},
    {"name": "queue_id", "type": "ref(Queue)", "required": false},
    {"name": "owner_ref", "type": "string(80)", "required": false},
    {"name": "team_code", "type": "string(40)", "required": false},
    {"name": "priority", "type": "enum(P1|P2|P3|P4)", "required": true},
    {"name": "severity", "type": "enum(S1|S2|S3|S4)", "required": true},
    {"name": "impact", "type": "enum(EXTENSIVE|HIGH|MEDIUM|LOW)", "required": true},
    {"name": "urgency", "type": "enum(CRITICAL|HIGH|MEDIUM|LOW)", "required": true},
    {"name": "status", "type": "enum(NEW|OPEN|IN_PROGRESS|PENDING_CUSTOMER|PENDING_THIRD_PARTY|ON_HOLD|RESOLVED|CLOSED|REOPENED|MERGED|CANCELLED)", "required": true},
    {"name": "entitlement_decision_id", "type": "ref(EntitlementDecision)", "required": false},
    {"name": "sla_policy_id", "type": "ref(SlaPolicy)", "required": false},
    {"name": "response_due_at", "type": "datetime", "required": false},
    {"name": "resolution_due_at", "type": "datetime", "required": false},
    {"name": "first_responded_at", "type": "datetime", "required": false},
    {"name": "resolved_at", "type": "datetime", "required": false},
    {"name": "closed_at", "type": "datetime", "required": false},
    {"name": "closure_basis", "type": "enum(CUSTOMER_CONFIRMED|AUTO|MANAGEMENT)", "required": false},
    {"name": "resolution_code", "type": "string(40)", "required": false},
    {"name": "root_cause_code", "type": "string(40)", "required": false},
    {"name": "resolution_summary", "type": "string(2000)", "required": false},
    {"name": "reopen_count", "type": "integer", "required": true},
    {"name": "merged_into_ticket_id", "type": "ref(Ticket)", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": false},
    {"name": "source_version", "type": "string(40)", "required": false},
    {"name": "language", "type": "string(10)", "required": true},
    {"name": "survey_consent", "type": "enum(GRANTED|WITHDRAWN|UNKNOWN)", "required": true},
    {"name": "degraded_mode", "type": "string(40)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "updated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "ticket_number is unique within the tenant",
    "a ticket in RESOLVED, CLOSED, or REOPENED status has a resolution_code, a root_cause_code, and a resolved_at",
    "closed_at is not earlier than resolved_at",
    "a CLOSED ticket has a closure_basis",
    "a MERGED ticket has a merged_into_ticket_id and cannot accept new messages",
    "reopen_count is never negative and never decreases",
    "a provisional contact has contact_verified = false",
    "a PROVISIONAL contact source cannot authorize chargeable service or a return",
    "a CLOSED ticket is immutable except for a new message, reopen, survey, retention, and audit actions"
  ],
  "lifecycle": "HLP-SM-001"
}
```

#### 2.1.2 TicketMessage

```json
{
  "name": "TicketMessage",
  "kind": "entity",
  "description": "One inbound, outbound, or internal entry on a ticket, with author, visibility, and evidence.",
  "identity": ["tenant_id", "message_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "message_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "direction", "type": "enum(INBOUND|OUTBOUND|INTERNAL)", "required": true},
    {"name": "channel", "type": "enum(PORTAL|EMAIL|PHONE|CHAT|PARTNER|WALK_IN|IMPORT|SYSTEM)", "required": true},
    {"name": "author_type", "type": "enum(CUSTOMER|AGENT|SYSTEM|PARTNER)", "required": true},
    {"name": "author_ref", "type": "string(80)", "required": true},
    {"name": "recipient_ref", "type": "string(80)", "required": false},
    {"name": "body", "type": "string(16000)", "required": true},
    {"name": "is_customer_visible", "type": "bool", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "an INTERNAL message is never customer-visible",
    "an OUTBOUND message has a recipient_ref",
    "a message is immutable after creation; a correction creates a new message",
    "the first customer-visible OUTBOUND message stops the response clock"
  ]
}
```

#### 2.1.3 TicketAttachment

```json
{
  "name": "TicketAttachment",
  "kind": "entity",
  "description": "The metadata and classification of a document attached to a ticket, linked to DOC or to the local store.",
  "identity": ["tenant_id", "attachment_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "attachment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "document_ref", "type": "string(120)", "required": false},
    {"name": "storage_ref", "type": "string(120)", "required": false},
    {"name": "file_name", "type": "string(255)", "required": true},
    {"name": "media_type", "type": "string(100)", "required": true},
    {"name": "byte_size", "type": "integer", "required": true},
    {"name": "classification", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true},
    {"name": "uploaded_by", "type": "string(80)", "required": true},
    {"name": "uploaded_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "status", "type": "enum(REGISTERED|AVAILABLE|WITHHELD|DELETED)", "required": true},
    {"name": "degraded_mode", "type": "string(40)", "required": false},
    {"name": "retention_until", "type": "date", "required": true}
  ],
  "invariants": [
    "an AVAILABLE attachment has a document_ref or a storage_ref",
    "every attachment has a classification and a content hash",
    "a RESTRICTED attachment is visible only to authorized support roles",
    "a DELETED attachment retains its metadata and hash for audit",
    "byte_size is greater than zero"
  ]
}
```

#### 2.1.4 TicketLink

```json
{
  "name": "TicketLink",
  "kind": "entity",
  "description": "A typed, audited relationship between two tickets that does not merge them.",
  "identity": ["tenant_id", "link_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "link_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "source_ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "target_ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "link_type", "type": "enum(RELATED|PARENT|CHILD|CAUSED_BY|BLOCKED_BY|DUPLICATE)", "required": true},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "created_by", "type": "string(80)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "a ticket cannot link to itself",
    "a link chain cannot form a cycle",
    "a DUPLICATE link points to a canonical ticket that is not MERGED",
    "the pair source, target, and link_type is unique within the tenant"
  ]
}
```

#### 2.1.5 Queue

```json
{
  "name": "Queue",
  "kind": "entity",
  "description": "A work group with an owner role, business calendar, default service level, and assignment mode.",
  "identity": ["tenant_id", "queue_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "queue_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "queue_code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "business_calendar_id", "type": "ref(BusinessCalendar)", "required": true},
    {"name": "default_sla_policy_id", "type": "ref(SlaPolicy)", "required": false},
    {"name": "default_skill_code", "type": "string(40)", "required": false},
    {"name": "escalation_matrix_id", "type": "uuid", "required": false},
    {"name": "assignment_mode", "type": "enum(MANUAL|ROUND_ROBIN|LOAD_BASED|SKILL_BASED)", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "max_open_tickets", "type": "integer", "required": true},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true}
  ],
  "invariants": [
    "queue_code is unique within the tenant",
    "an ACTIVE queue has a business calendar and an owner role",
    "max_open_tickets is greater than zero",
    "an INACTIVE queue accepts no new ticket"
  ]
}
```

#### 2.1.6 RoutingRule

```json
{
  "name": "RoutingRule",
  "kind": "entity",
  "description": "An ordered condition that selects the queue, team, and required skill for a ticket.",
  "identity": ["tenant_id", "rule_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "queue_id", "type": "ref(Queue)", "required": true},
    {"name": "sequence", "type": "integer", "required": true},
    {"name": "condition", "type": "object", "required": true},
    {"name": "target_queue_id", "type": "ref(Queue)", "required": true},
    {"name": "required_skill_code", "type": "string(40)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|RETIRED)", "required": true}
  ],
  "invariants": [
    "sequence is unique per source queue",
    "condition contains at least one of channel, category, service item, customer tier, product, language, severity, or contract",
    "effective_to is not earlier than effective_from",
    "rules are evaluated in ascending sequence and the first match wins"
  ]
}
```

#### 2.1.7 SlaPolicy

```json
{
  "name": "SlaPolicy",
  "kind": "entity",
  "description": "An effective-dated set of response and resolution targets, calendar mode, and pause statuses.",
  "identity": ["tenant_id", "policy_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "policy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "policy_code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "scope_type", "type": "enum(TENANT|QUEUE|CATEGORY|CUSTOMER_TIER|CONTRACT|PRIORITY)", "required": true},
    {"name": "scope_ref", "type": "string(80)", "required": true},
    {"name": "calendar_mode", "type": "enum(BUSINESS_HOURS|CALENDAR_24X7)", "required": true},
    {"name": "business_calendar_id", "type": "ref(BusinessCalendar)", "required": false},
    {"name": "pause_statuses", "type": "array(enum(PENDING_CUSTOMER|PENDING_THIRD_PARTY|ON_HOLD))", "required": true},
    {"name": "response_target_minutes", "type": "integer", "required": true},
    {"name": "resolution_target_minutes", "type": "integer", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|RETIRED)", "required": true}
  ],
  "invariants": [
    "at least one target is greater than zero",
    "a BUSINESS_HOURS policy has a business calendar",
    "response_target_minutes and resolution_target_minutes are not negative",
    "an ACTIVE policy has a valid effective range",
    "a retired policy is not selected for a new ticket"
  ]
}
```

#### 2.1.8 BusinessCalendar

```json
{
  "name": "BusinessCalendar",
  "kind": "entity",
  "description": "The working days, hours, time zone, holidays, and exception days used for service-level counting.",
  "identity": ["tenant_id", "calendar_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "calendar_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "calendar_code", "type": "string(40)", "required": true},
    {"name": "time_zone", "type": "string(40)", "required": true},
    {"name": "working_days", "type": "array(enum(MON|TUE|WED|THU|FRI|SAT|SUN))", "required": true},
    {"name": "start_time", "type": "time", "required": true},
    {"name": "end_time", "type": "time", "required": true},
    {"name": "holidays", "type": "array(date)", "required": true},
    {"name": "exception_days", "type": "array(object(date, start_time, end_time, is_working))", "required": true},
    {"name": "status", "type": "enum(ACTIVE|RETIRED)", "required": true}
  ],
  "invariants": [
    "calendar_code is unique within the tenant",
    "the time zone is a configured IANA zone",
    "start_time is earlier than end_time",
    "at least one working day exists",
    "a holiday is not duplicated within the calendar",
    "an exception day overrides the weekly pattern for that date"
  ]
}
```
#### 2.1.9 SlaClock

```json
{
  "name": "SlaClock",
  "kind": "entity",
  "description": "The state of one response or resolution target for one ticket, including pause and stop evidence.",
  "identity": ["tenant_id", "clock_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "clock_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "target_type", "type": "enum(RESPONSE|RESOLUTION)", "required": true},
    {"name": "policy_id", "type": "ref(SlaPolicy)", "required": true},
    {"name": "target_minutes", "type": "integer", "required": true},
    {"name": "started_at", "type": "datetime", "required": true},
    {"name": "due_at", "type": "datetime", "required": true},
    {"name": "accumulated_business_minutes", "type": "integer", "required": true},
    {"name": "paused_business_minutes", "type": "integer", "required": true},
    {"name": "state", "type": "enum(RUNNING|PAUSED|MET|BREACHED|CANCELLED)", "required": true},
    {"name": "last_paused_at", "type": "datetime", "required": false},
    {"name": "stopped_at", "type": "datetime", "required": false},
    {"name": "reopen_cycle", "type": "integer", "required": true}
  ],
  "invariants": [
    "one non-terminal clock exists per ticket and target_type",
    "due_at is later than started_at",
    "a PAUSED clock has a last_paused_at",
    "a MET clock has a stopped_at at or before due_at",
    "a BREACHED clock has consumed more than target_minutes or a stopped_at after due_at",
    "accumulated_business_minutes and paused_business_minutes are never negative"
  ]
}
```

#### 2.1.10 EscalationRule

```json
{
  "name": "EscalationRule",
  "kind": "entity",
  "description": "One level of an effective-dated escalation matrix, with trigger, notification, action, and acknowledgement window.",
  "identity": ["tenant_id", "rule_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "matrix_id", "type": "uuid", "required": true},
    {"name": "level", "type": "integer", "required": true},
    {"name": "trigger_type", "type": "enum(SLA_THRESHOLD|SEVERITY_AGE|NO_RESPONSE|REOPEN_COUNT)", "required": true},
    {"name": "threshold_percent", "type": "decimal(5,2)", "required": false},
    {"name": "threshold_minutes", "type": "integer", "required": false},
    {"name": "threshold_count", "type": "integer", "required": false},
    {"name": "notify_roles", "type": "array(string(80))", "required": true},
    {"name": "action", "type": "enum(NOTIFY|REASSIGN|RAISE_PRIORITY|NOTIFY_AND_REASSIGN)", "required": true},
    {"name": "acknowledgement_minutes", "type": "integer", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|RETIRED)", "required": true}
  ],
  "invariants": [
    "level is one of 1, 2, or 3 and is unique per matrix",
    "threshold_percent increases as level increases",
    "threshold_minutes is positive when the trigger is time-based",
    "threshold_count is positive when the trigger is REOPEN_COUNT",
    "an ACTIVE rule has a notification role and a positive acknowledgement window"
  ]
}
```

#### 2.1.11 EscalationEvent

```json
{
  "name": "EscalationEvent",
  "kind": "entity",
  "description": "A recorded escalation with its trigger, level, notified role, acknowledgement, and outcome.",
  "identity": ["tenant_id", "escalation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "escalation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "rule_id", "type": "ref(EscalationRule)", "required": true},
    {"name": "level", "type": "integer", "required": true},
    {"name": "triggered_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "acknowledged_at", "type": "datetime", "required": false},
    {"name": "acknowledged_by", "type": "string(80)", "required": false},
    {"name": "outcome", "type": "string(500)", "required": false},
    {"name": "status", "type": "enum(OPEN|ACKNOWLEDGED|CLOSED|CANCELLED)", "required": true}
  ],
  "invariants": [
    "an ACKNOWLEDGED or CLOSED escalation has an acknowledging actor and time",
    "a CLOSED escalation has an outcome",
    "level increases by at most one within the same unresolved breach episode",
    "an escalation event is never deleted"
  ]
}
```

#### 2.1.12 EntitlementDecision

```json
{
  "name": "EntitlementDecision",
  "kind": "entity",
  "description": "The evidence-based determination of warranty, contract, goodwill, or chargeable coverage for a ticket.",
  "identity": ["tenant_id", "decision_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "decision_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "source", "type": "enum(CONTRACT|WARRANTY|GOODWILL|MANUAL|NONE)", "required": true},
    {"name": "contract_id", "type": "uuid", "required": false},
    {"name": "warranty_id", "type": "uuid", "required": false},
    {"name": "coverage_status", "type": "enum(ENTITLED_CONTRACT|ENTITLED_WARRANTY|GOODWILL|CHARGEABLE|UNVERIFIED|EXPIRED|EXCLUDED)", "required": true},
    {"name": "coverage_start", "type": "date", "required": false},
    {"name": "coverage_end", "type": "date", "required": false},
    {"name": "remaining_units", "type": "decimal(12,2)", "required": false},
    {"name": "consumed_units", "type": "decimal(12,2)", "required": false},
    {"name": "credit_status", "type": "enum(GOOD|HOLD|UNKNOWN)", "required": true},
    {"name": "chargeable_amount", "type": "money", "required": false},
    {"name": "override", "type": "bool", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "chargeable_authorized", "type": "bool", "required": true},
    {"name": "authorized_by", "type": "string(80)", "required": false},
    {"name": "customer_authorized_at", "type": "datetime", "required": false},
    {"name": "reason", "type": "string(1000)", "required": true},
    {"name": "decided_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "superseded_by_decision_id", "type": "ref(EntitlementDecision)", "required": false},
    {"name": "degraded_mode", "type": "string(40)", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "a CONTRACT decision has a contract_id",
    "a WARRANTY decision has a warranty_id",
    "a CHARGEABLE or GOODWILL decision has a reason",
    "an override has an approved_by actor",
    "a chargeable_authorized decision has an authorized_by actor and a customer_authorized_at time",
    "chargeable_amount is non-negative and has a currency",
    "consumed_units is non-negative when present",
    "a superseded decision is immutable and cannot be the current decision",
    "one current decision exists per ticket"
  ]
}
```

#### 2.1.13 KnowledgeArticle

```json
{
  "name": "KnowledgeArticle",
  "kind": "entity",
  "description": "A versioned, reviewed article for internal or customer use, with an audience and review date.",
  "identity": ["tenant_id", "article_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "article_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "article_code", "type": "string(40)", "required": true},
    {"name": "title", "type": "string(200)", "required": true},
    {"name": "body", "type": "string(32000)", "required": true},
    {"name": "audience", "type": "enum(INTERNAL|CUSTOMER|PARTNER)", "required": true},
    {"name": "status", "type": "enum(DRAFT|IN_REVIEW|PUBLISHED|RETIRED)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "author_ref", "type": "string(80)", "required": true},
    {"name": "reviewer_ref", "type": "string(80)", "required": false},
    {"name": "published_at", "type": "datetime", "required": false},
    {"name": "next_review_on", "type": "date", "required": false},
    {"name": "keywords", "type": "array(string(60))", "required": true},
    {"name": "linked_product_ids", "type": "array(uuid)", "required": true},
    {"name": "language", "type": "string(10)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "article_code is unique within the tenant",
    "a PUBLISHED article has a reviewer_ref, a published_at, and a next_review_on date",
    "the author and the reviewer of a PUBLISHED article are different actors",
    "a RETIRED article is not suggested for a new ticket",
    "a new version supersedes the prior version without deleting it"
  ]
}
```

#### 2.1.14 CannedResponse

```json
{
  "name": "CannedResponse",
  "kind": "entity",
  "description": "An approved message template with declared variables, audience, language, and version.",
  "identity": ["tenant_id", "response_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "response_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "response_code", "type": "string(40)", "required": true},
    {"name": "title", "type": "string(120)", "required": true},
    {"name": "body_template", "type": "string(8000)", "required": true},
    {"name": "variables", "type": "array(string(40))", "required": true},
    {"name": "audience", "type": "enum(INTERNAL|CUSTOMER)", "required": true},
    {"name": "language", "type": "string(10)", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|RETIRED)", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "version", "type": "string(20)", "required": true}
  ],
  "invariants": [
    "response_code and language are unique together within the tenant",
    "an ACTIVE response has an approved_by actor",
    "every variable used in the template is declared",
    "every declared variable is resolvable from the ticket or customer context at send time",
    "a retired response is not offered to an agent"
  ]
}
```

#### 2.1.15 SatisfactionSurvey

```json
{
  "name": "SatisfactionSurvey",
  "kind": "entity",
  "description": "A one-per-resolution-cycle invitation and response measuring customer satisfaction.",
  "identity": ["tenant_id", "survey_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "survey_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "resolution_cycle", "type": "integer", "required": true},
    {"name": "invited_contact_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(PENDING|SENT|RESPONDED|EXPIRED|SUPPRESSED)", "required": true},
    {"name": "sent_at", "type": "datetime", "required": false},
    {"name": "responded_at", "type": "datetime", "required": false},
    {"name": "score", "type": "integer", "required": false},
    {"name": "comment", "type": "string(2000)", "required": false},
    {"name": "response_reference", "type": "string(120)", "required": false},
    {"name": "low_score_review_id", "type": "ref(QualityReview)", "required": false}
  ],
  "invariants": [
    "one survey exists per ticket and resolution_cycle",
    "a SENT survey has an invited_contact_id",
    "score is between 1 and 5 when present",
    "a RESPONDED survey has a sent_at, a responded_at, and a score",
    "responded_at is not earlier than sent_at",
    "a SUPPRESSED survey records the suppression reason in response_reference"
  ]
}
```

#### 2.1.16 ReturnRequest

```json
{
  "name": "ReturnRequest",
  "kind": "entity",
  "description": "A request to SAL for a return, repair, replacement, or credit arising from a support ticket.",
  "identity": ["tenant_id", "return_request_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "return_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "product_id", "type": "uuid", "required": false},
    {"name": "serial_number", "type": "string(80)", "required": false},
    {"name": "request_type", "type": "enum(RETURN|CREDIT|REPAIR|REPLACEMENT)", "required": true},
    {"name": "reason_code", "type": "string(40)", "required": true},
    {"name": "quantity", "type": "decimal(12,3)", "required": true},
    {"name": "requested_amount", "type": "money", "required": false},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|ACCEPTED|REJECTED|COMPLETED|CANCELLED)", "required": true},
    {"name": "sal_reference", "type": "string(120)", "required": false},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "outcome_at", "type": "datetime", "required": false},
    {"name": "degraded_mode", "type": "string(40)", "required": false},
    {"name": "rejection_reason", "type": "string(1000)", "required": false}
  ],
  "invariants": [
    "quantity is greater than zero",
    "one active request exists per ticket, product, serial number, and request_type",
    "an ACCEPTED or COMPLETED request has a sal_reference",
    "a REJECTED request has a rejection_reason",
    "HLP creates no stock movement and no invoice from a return request"
  ]
}
```

#### 2.1.17 TicketAuditEvent

```json
{
  "name": "TicketAuditEvent",
  "kind": "entity",
  "description": "An append-only record of a business action on a ticket or a related support object.",
  "identity": ["tenant_id", "audit_event_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "audit_event_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": false},
    {"name": "object_type", "type": "string(60)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "action", "type": "string(60)", "required": true},
    {"name": "actor_role", "type": "string(80)", "required": true},
    {"name": "actor_ref", "type": "string(80)", "required": true},
    {"name": "occurred_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "prior_state", "type": "string(2000)", "required": false},
    {"name": "new_state", "type": "string(2000)", "required": false},
    {"name": "reason", "type": "string(1000)", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "the audit trail is append-only; no event is updated or deleted",
    "a status change, override, merge, reopen, entitlement decision, survey suppression, and retention action records a reason",
    "every audit event identifies the actor role and the tenant",
    "the evidence hash covers the prior and new state"
  ]
}
```

#### 2.1.18 QualityReview

```json
{
  "name": "QualityReview",
  "kind": "entity",
  "description": "An independent review of a low satisfaction score, with root cause, corrective action, owner, and closure evidence.",
  "identity": ["tenant_id", "quality_review_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "quality_review_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "survey_id", "type": "ref(SatisfactionSurvey)", "required": true, "immutable": true},
    {"name": "score", "type": "integer", "required": true, "immutable": true},
    {"name": "resolving_agent_ref", "type": "string(80)", "required": true, "immutable": true},
    {"name": "assigned_reviewer_ref", "type": "string(80)", "required": true},
    {"name": "status", "type": "enum(OPEN|IN_REVIEW|CLOSED|CANCELLED)", "required": true},
    {"name": "root_cause", "type": "string(1000)", "required": false},
    {"name": "corrective_action", "type": "string(2000)", "required": false},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "closed_at", "type": "datetime", "required": false},
    {"name": "closure_basis", "type": "enum(CUSTOMER_CONFIRMED|AUTO|MANAGEMENT)", "required": false},
    {"name": "outcome", "type": "string(1000)", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "score is between 1 and 5",
    "the assigned reviewer is not the resolving agent",
    "one open quality review exists per survey",
    "a CLOSED review has a root cause, a corrective action, an outcome, and a closed_at",
    "a quality review is never deleted"
  ],
  "lifecycle": "HLP-SM-006"
}
```

#### 2.1.19 SupportAgent

```json
{
  "name": "SupportAgent",
  "kind": "entity",
  "description": "An operational assignment profile for a support worker: skills, availability, workload, and rotation position. It is not an employment record.",
  "identity": ["tenant_id", "agent_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "agent_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "agent_ref", "type": "string(80)", "required": true},
    {"name": "display_name", "type": "string(120)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE|ON_LEAVE)", "required": true},
    {"name": "skills", "type": "array(string(40))", "required": true},
    {"name": "max_open_override", "type": "integer", "required": false},
    {"name": "last_assigned_at", "type": "datetime", "required": false},
    {"name": "rotation_position", "type": "integer", "required": true}
  ],
  "invariants": [
    "agent_ref is unique within the tenant",
    "an ACTIVE agent has at least one skill",
    "max_open_override is positive when present",
    "an INACTIVE agent receives no new ticket"
  ]
}
```

#### 2.1.20 KnowledgeLink

```json
{
  "name": "KnowledgeLink",
  "kind": "entity",
  "description": "The use of a specific knowledge article version on a ticket, with usefulness feedback.",
  "identity": ["tenant_id", "knowledge_link_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "knowledge_link_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ticket_id", "type": "ref(Ticket)", "required": true, "immutable": true},
    {"name": "article_id", "type": "ref(KnowledgeArticle)", "required": true, "immutable": true},
    {"name": "article_version", "type": "string(20)", "required": true, "immutable": true},
    {"name": "helpful", "type": "bool", "required": false},
    {"name": "linked_by", "type": "string(80)", "required": true, "immutable": true},
    {"name": "linked_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "feedback_at", "type": "datetime", "required": false},
    {"name": "feedback_note", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "one link exists per ticket, article, and version",
    "the article version is the version that was published when the link was created",
    "helpful is set at most once per link",
    "a retired article remains readable on a historical link"
  ]
}
```

#### 2.1.21 ProvisionalContact

```json
{
  "name": "ProvisionalContact",
  "kind": "entity",
  "description": "A locally created contact for a requester not yet verified in MDM, pending review.",
  "identity": ["tenant_id", "provisional_contact_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "provisional_contact_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "name", "type": "string(200)", "required": true},
    {"name": "email", "type": "string(320)", "required": false},
    {"name": "phone", "type": "string(40)", "required": false},
    {"name": "source_channel", "type": "enum(PORTAL|EMAIL|PHONE|CHAT|PARTNER|WALK_IN|IMPORT)", "required": true},
    {"name": "status", "type": "enum(PENDING|VERIFIED|REJECTED)", "required": true},
    {"name": "verified_contact_id", "type": "uuid", "required": false},
    {"name": "verified_at", "type": "datetime", "required": false},
    {"name": "verified_by", "type": "string(80)", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "name and at least one of email or phone is present",
    "a PENDING provisional contact cannot authorize chargeable service or a return",
    "a VERIFIED provisional contact records the MDM contact reference",
    "one active provisional contact exists per customer and email or phone"
  ]
}
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by HLP | Freshness | Fallback |
|---|---|---|---|---|
| Customer | MDM | customer ID, legal name, status, tier, language, account manager | Daily or on change | Manual customer import |
| Contact | MDM | contact ID, customer ID, name, email, phone, role, preferred language, survey consent, status | Daily or on change | `ProvisionalContact` in `PENDING` status with a verification task |
| Installed product | MDM | product ID, customer ID, product code, description, serial number, delivery date, location | On change | Manual product and serial register |
| Warranty registration | ACR | warranty ID, customer, product, serial, coverage type, start, end, exclusions, status | On change and at decision | Manual warranty register |
| Service contract | ACR | contract ID, customer, covered products, start, end, included hours, hours used, response multiplier, exclusions, status | On change and at decision | Manual contract register |
| Credit standing | ACR | customer, credit status, credit limit, outstanding, currency, as-of date | At chargeable approval | Manual credit confirmation |
| CRM interaction | CRM | interaction ID, customer, contact, channel, subject, occurred at, owner, status | On demand | No interaction context; ticket proceeds |
| Document reference | DOC | document ID, file name, media type, classification, hash, retention until, status | On store or retrieve | Local attachment store |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `Ticket` → `TicketMessage` | one to many | A ticket has one or more messages; an internal note is never customer-visible. |
| `Ticket` → `TicketAttachment` | one to many | Attachments belong to one ticket and carry a classification and hash. |
| `Ticket` → `TicketLink` | one to many | A ticket may be linked to many others, in either direction. |
| `Ticket` → `SlaClock` | one to many | A ticket has at most one active response clock and one active resolution clock. |
| `Queue` → `Ticket` | one to many | A queue owns many tickets; a ticket has at most one current queue. |
| `Queue` → `RoutingRule` | one to many | A queue has ordered routing rules that select a target queue. |
| `Queue` → `SupportAgent` | many to many | An agent is eligible for a queue through the required skill; the queue limit applies per agent. |
| `SupportAgent` → `Ticket` | one to many | An agent may own many open and historical tickets. |
| `ProvisionalContact` → `Ticket` | one to many | A provisional contact may raise several tickets until it is verified or rejected. |
| `SlaPolicy` → `SlaClock` | one to many | Every clock cites the policy version used to calculate its target. |
| `BusinessCalendar` → `Queue` | one to many | A queue uses one calendar at a time; historical clocks retain the calendar version. |
| `EscalationRule` → `EscalationEvent` | one to many | A rule can trigger many events; an event cites exactly one rule. |
| `Ticket` → `EntitlementDecision` | one to many | A ticket has one current decision and any number of superseded decisions. |
| `Ticket` → `SatisfactionSurvey` | one to many | A ticket has at most one survey per resolution cycle. |
| `SatisfactionSurvey` → `QualityReview` | one to one | A low-score survey has at most one open quality review. |
| `Ticket` → `KnowledgeLink` | one to many | A ticket may use several article versions; each link records the version and feedback. |
| `KnowledgeArticle` → `KnowledgeLink` | one to many | One article version may be used on many tickets. |
| `Ticket` → `ReturnRequest` | one to many | A ticket may raise return, repair, replacement, or credit requests. |
| `Ticket` → `TicketAuditEvent` | one to many | Every material action on a ticket produces an append-only audit event. |

### 2.4 State Machines and Lifecycles

| ID | Lifecycle | Owner entity |
|---|---|---|
| HLP-SM-001 | Ticket lifecycle | `Ticket` |
| HLP-SM-002 | SLA clock lifecycle | `SlaClock` |
| HLP-SM-003 | Knowledge article lifecycle | `KnowledgeArticle` |
| HLP-SM-004 | Satisfaction survey lifecycle | `SatisfactionSurvey` |
| HLP-SM-005 | Return request lifecycle | `ReturnRequest` |
| HLP-SM-006 | Quality review lifecycle | `QualityReview` |

#### 2.4.1 Ticket

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Capture | Customer, contact, subject, description, channel, category, and service item valid | `NEW` | Ticket number, audit event, `evt.hlp.ticket.created` |
| `NEW` | Triage | Classification confirmed, queue selected, priority and severity set | `OPEN` | Queue assignment, SLA policy selected, clocks started |
| `OPEN` | Assign | Eligible owner or team found | `IN_PROGRESS` | Ownership recorded, `evt.hlp.ticket.assigned` |
| `IN_PROGRESS` | Request customer information | Customer-visible outbound message sent | `PENDING_CUSTOMER` | Resolution clock paused |
| `PENDING_CUSTOMER` | Customer replies | Inbound message received | `IN_PROGRESS` | Resolution clock resumed |
| `IN_PROGRESS` | Wait for third party | Third-party dependency recorded | `PENDING_THIRD_PARTY` | Resolution clock paused |
| `PENDING_THIRD_PARTY` | Third party responds | Dependency resolved | `IN_PROGRESS` | Resolution clock resumed |
| Any active state | Hold | Hold reason and approver recorded | `ON_HOLD` | Resolution clock paused; response clock continues |
| `ON_HOLD` | Resume | Hold reason cleared | Previous active state | Resolution clock resumed |
| `IN_PROGRESS` | Resolve | Resolution code, root cause, summary, and entitlement confirmation complete | `RESOLVED` | Resolution clock stopped; survey eligible; `evt.hlp.ticket.resolved` |
| `RESOLVED` | Close | Customer confirmation or auto-close date reached | `CLOSED` | Closure evidence; survey decision completed; `evt.hlp.ticket.closed` |
| `RESOLVED` or `CLOSED` | Reopen | Within reopen window and reason recorded | `REOPENED` | Reopen count, new resolution clock, `evt.hlp.ticket.reopened` |
| `REOPENED` | Resume work | Owner assigned | `IN_PROGRESS` | Reopen cycle continues |
| Any non-terminal state | Merge | Duplicate confirmed and merge approved | `MERGED` | Messages and attachments linked to canonical; `evt.hlp.ticket.merged` |
| `NEW`, `OPEN`, or `IN_PROGRESS` | Cancel | Reason recorded and no open work pending | `CANCELLED` | Clocks cancelled; audit event |

#### 2.4.2 SLA Clock

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Start | Policy and target resolved | `RUNNING` | Due time calculated |
| `RUNNING` | Pause | Ticket enters a configured pause status | `PAUSED` | Pause start recorded |
| `PAUSED` | Resume | Ticket leaves the pause status | `RUNNING` | Paused minutes accumulated |
| `RUNNING` | Meet | Response sent or resolution recorded at or before due | `MET` | Attainment recorded |
| `RUNNING` | Breach | Consumed minutes exceed target | `BREACHED` | Breach event and escalation |
| `RUNNING` or `PAUSED` | Cancel | Ticket merged or cancelled and the clock has not breached | `CANCELLED` | Clock excluded from attainment; a breached clock stays `BREACHED` |

#### 2.4.3 Knowledge Article

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Author and audience known | `DRAFT` | Version created |
| `DRAFT` | Submit for review | Content complete and classification set | `IN_REVIEW` | Reviewer assigned |
| `IN_REVIEW` | Publish | Independent reviewer approves | `PUBLISHED` | Published date, next review date, `evt.hlp.knowledge.published` |
| `IN_REVIEW` | Return | Reviewer rejects with reason | `DRAFT` | Review comments recorded |
| `PUBLISHED` | Create new version | Review date reached or content change requested | `DRAFT` | New draft version; published version remains available |
| `PUBLISHED` | Retire | Superseded or no longer valid | `RETIRED` | Removed from suggestion and customer view |

#### 2.4.4 Satisfaction Survey

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Prepare | Resolution cycle complete and survey decision evaluated | `PENDING` | Survey record created |
| `PENDING` | Send | Ticket resolved or closed and invitation not yet sent | `SENT` | Invitation sent once |
| `PENDING` | Suppress | No consent, no contact, or policy exclusion | `SUPPRESSED` | Reason recorded |
| `SENT` | Respond | Valid score received within window | `RESPONDED` | Score, comment, and timestamp recorded |
| `SENT` | Expire | Response window passed | `EXPIRED` | Survey excluded from CSAT |

#### 2.4.5 Return Request

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Ticket and reason known | `DRAFT` | Request prepared |
| `DRAFT` | Submit | Evidence complete and customer authorized | `SUBMITTED` | Request sent to SAL |
| `SUBMITTED` | Accept | SAL accepts | `ACCEPTED` | SAL reference recorded |
| `SUBMITTED` | Reject | SAL rejects with reason | `REJECTED` | Reason recorded; customer informed |
| `ACCEPTED` | Complete | Return, repair, replacement, or credit completed | `COMPLETED` | Outcome reference recorded |
| `DRAFT` or `SUBMITTED` | Cancel | No longer required | `CANCELLED` | Request closed with reason |

#### 2.4.6 Quality Review

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open | Survey score at or below the threshold | `OPEN` | Independent reviewer assigned |
| `OPEN` | Start review | Reviewer accepts the assignment | `IN_REVIEW` | Root-cause analysis begins |
| `IN_REVIEW` | Close | Root cause, corrective action, and outcome recorded | `CLOSED` | Due date and evidence retained |
| `OPEN` or `IN_REVIEW` | Cancel | Duplicate or invalid review with a reason | `CANCELLED` | Reason recorded; survey retained |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| HLP-INV-001 | Every ticket has a number, a customer, a contact, a channel, a category, a service item, a priority, a severity, and a status. |
| HLP-INV-002 | Every triaged ticket cites the routing decision and the SLA policy version used. |
| HLP-INV-003 | A closed ticket is immutable except for a new message, reopen, survey, retention, and audit actions. |
| HLP-INV-004 | A merged ticket preserves its messages, attachments, and links and cannot accept new messages. |
| HLP-INV-005 | One current entitlement decision exists per ticket; a prior decision is superseded, never overwritten. |
| HLP-INV-006 | A chargeable service starts only after the required operational approval and credit clearance. |
| HLP-INV-007 | A resolution clock pauses only in a configured pause status; a response clock never pauses. |
| HLP-INV-008 | Every SLA due time reconciles to the target, the calendar, and the recorded pauses. |
| HLP-INV-009 | A breach is never erased by a later priority reduction, merge, or reopen. |
| HLP-INV-010 | One satisfaction survey exists per ticket and resolution cycle. |
| HLP-INV-011 | A published knowledge article has an independent reviewer and a next review date. |
| HLP-INV-012 | HLP posts no journal entry, creates no stock movement, and calculates no payroll. |
| HLP-INV-013 | Every money, percentage, quantity, and service-unit value is an exact decimal stored as `NUMERIC`; durations are integer minutes. |
| HLP-INV-014 | Every tenant-scoped record begins its primary key with `tenant_id`. |

---
## 3. Functional Requirements

### 3.1 Intake and Triage

#### HLP-FR-001 — Capture a support ticket

- **Priority:** Must
- **Actors:** Support Agent, Customer / Requester
- **Statement:** The module shall record a support ticket with subject, description, channel, customer,
  contact, an initial category and service item (which may be the configured default), initial priority
  and severity, language, and source reference before triage begins.
- **Preconditions:** The customer is active; the contact is authorized for the customer or is recorded
  as provisional; the category and service item are active, or the configured default applies.
- **Trigger:** A request arrives through a supported channel.
- **Outcome:** A `Ticket` exists in status `NEW` with a unique ticket number and a creation audit event.
- **Rules:** HLP-BR-001, HLP-BR-002
- **Acceptance criteria:**
  1. Given an active customer and contact, when a portal request is captured with a valid category, then
     a `NEW` ticket exists with channel `PORTAL`, a ticket number, and one audit event.
  2. Given a missing subject, customer, or contact, when capture is attempted, then the module rejects
     it with HLP-E-001 and creates no ticket.
  3. Given the same channel source reference within the duplicate window, when capture is attempted,
     then the module rejects it with HLP-E-004 and preserves the existing ticket.

#### HLP-FR-002 — Record the channel, requester, and consent

- **Priority:** Must
- **Actors:** Support Agent, Customer / Requester
- **Statement:** The module shall record the request channel, the requester, the contact, the preferred
  language, and the survey consent status, and shall distinguish an authorized contact from a
  provisional contact that still requires MDM verification.
- **Preconditions:** The customer is identified.
- **Trigger:** Ticket capture or a contact change.
- **Outcome:** Channel and requester recorded; an unknown contact creates a `ProvisionalContact` in
  `PENDING` status and a verification flag.
- **Rules:** HLP-BR-002, HLP-BR-039
- **Acceptance criteria:**
  1. Given a contact linked to the customer in MDM, when the ticket is captured, then the contact is
     recorded as authorized and the channel is recorded.
  2. Given an unknown contact at a known customer, when the ticket is captured, then a
     `ProvisionalContact` is created in `PENDING` status, the ticket is flagged, and verification is
     requested.
  3. Given a contact who has withdrawn survey consent, when the ticket is resolved, then the consent
     status is carried to the survey decision.

#### HLP-FR-003 — Classify a ticket

- **Priority:** Must
- **Actors:** Support Agent, Support Team Lead
- **Statement:** The module shall classify a ticket with an active category, an active service item, an
  optional product and serial number, and descriptive tags, and shall require classification before the
  ticket moves to `OPEN`.
- **Preconditions:** The ticket exists in `NEW`.
- **Trigger:** Triage.
- **Outcome:** A classified ticket with the category and service item recorded in its history.
- **Rules:** HLP-BR-003
- **Acceptance criteria:**
  1. Given active category and service item values, when triage is completed, then the ticket moves to
     `OPEN` and the classification is recorded.
  2. Given a category that is not active for the tenant, when classification is attempted, then the
     module rejects it with HLP-E-001.
  3. Given a reclassification after `OPEN`, when the category changes, then the prior value, the new
     value, the actor, and the reason are recorded in the audit trail.

#### HLP-FR-004 — Assign priority and severity

- **Priority:** Must
- **Actors:** Support Agent, Support Team Lead
- **Statement:** The module shall derive priority from the configured impact and urgency matrix, record
  severity independently as the technical or operational impact, and require a reason when an actor
  overrides the derived priority.
- **Preconditions:** The ticket is classified and the impact and urgency values are known.
- **Trigger:** Triage or a material change in business impact.
- **Outcome:** A ticket with priority `P1` to `P4`, severity `S1` to `S4`, and recorded derivation or
  override evidence.
- **Rules:** HLP-BR-004, HLP-BR-025
- **Acceptance criteria:**
  1. Given impact `HIGH` and urgency `CRITICAL`, when triage is completed, then the matrix yields `P1`
     and the derivation is recorded.
  2. Given an override from `P3` to `P1` without a reason, when saved, then the module rejects it with
     HLP-E-016.
  3. Given severity `S1` on a `P3` ticket, when triage is completed, then the severity remains `S1` and
     does not silently change the commercial priority.

#### HLP-FR-005 — Link the customer, contact, and installed product

- **Priority:** Must
- **Actors:** Support Agent
- **Statement:** The module shall link the ticket to the customer, the contact, and the installed
  product where one is identified, validate that the serial number belongs to the customer, and snapshot
  the linked values used for the support decision.
- **Preconditions:** The customer exists; the installed-product view is available or a manual serial
  register is used.
- **Trigger:** Ticket capture or triage.
- **Outcome:** A ticket with a validated customer, contact, product, and serial snapshot, or with no
  product and no serial for a service request.
- **Rules:** HLP-BR-005, HLP-BR-039
- **Acceptance criteria:**
  1. Given a serial number registered to the customer, when the ticket is linked, then the product and
     serial snapshot are recorded.
  2. Given a serial number registered to another customer, when linked, then the module rejects it with
     HLP-E-003.
  3. Given a service request with no product, when linked, then the ticket records no product and no
     serial number and remains valid.

#### HLP-FR-006 — Detect and merge duplicate tickets

- **Priority:** Should
- **Actors:** Support Team Lead, Support Agent
- **Statement:** The module shall detect a probable duplicate by customer, product, serial number,
  category, source reference, and subject similarity within the configured window, and shall merge a
  confirmed duplicate into a canonical ticket while preserving all messages, attachments, links, and
  audit events under their original ticket reference and making them visible from the canonical ticket.
- **Preconditions:** Both tickets exist, are not merged, and belong to the same tenant.
- **Trigger:** Duplicate detection or a manual merge request.
- **Outcome:** The duplicate is `MERGED`, points to the canonical ticket, and stops accepting messages;
  the canonical ticket retains its service levels.
- **Rules:** HLP-BR-006, HLP-BR-007
- **Acceptance criteria:**
  1. Given two tickets for the same customer, product, and source reference within 72 hours, when the
     team lead confirms the merge, then the duplicate is `MERGED`, its messages are visible on the
     canonical ticket, and one `evt.hlp.ticket.merged` event is published.
  2. Given tickets for two different customers, when a merge is attempted without approval, then the
     module rejects it with HLP-E-006.
  3. Given a ticket that is already `MERGED`, when another merge is attempted, then the module rejects
     it with HLP-E-005.

#### HLP-FR-007 — Link related tickets

- **Priority:** Should
- **Actors:** Support Agent, Support Team Lead
- **Statement:** The module shall link tickets with a typed relationship (related, parent, child, caused
  by, blocked by, or duplicate) and a reason, shall prevent self-links and cycles, and shall leave the
  linked tickets' service levels and ownership unchanged.
- **Preconditions:** Both tickets exist in the same tenant.
- **Trigger:** Related incident, recurring fault, or dependency.
- **Outcome:** A `TicketLink` exists and both tickets show the relationship.
- **Rules:** HLP-BR-007
- **Acceptance criteria:**
  1. Given two open tickets for the same product, when linked as `RELATED`, then both tickets show the
     link and neither status nor SLA changes.
  2. Given a link that would create a cycle, when saved, then the module rejects it with HLP-E-007.
  3. Given a `MERGED` ticket, when it is selected as a parent, then the module rejects the link with
     HLP-E-005.

#### HLP-FR-008 — Register attachments and evidence

- **Priority:** Must
- **Actors:** Support Agent, Customer / Requester
- **Statement:** The module shall register each attachment with its file name, media type, size,
  classification, content hash, uploader, and retention date, store the content in DOC when available
  or in the local store otherwise, and withhold an attachment that fails classification or content
  policy.
- **Preconditions:** The ticket exists and the uploader is authorized.
- **Trigger:** Attachment upload or retrieval.
- **Outcome:** A `TicketAttachment` in `REGISTERED`, `AVAILABLE`, or `WITHHELD` status with a hash.
- **Rules:** HLP-BR-008, HLP-BR-041
- **Acceptance criteria:**
  1. Given a PDF classified `INTERNAL`, when uploaded, then the attachment is `AVAILABLE` with a
     content hash and a DOC reference.
  2. Given an attachment without a classification, when uploaded, then the module rejects it with
     HLP-E-008.
  3. Given DOC unavailable, when an attachment is uploaded, then the local store is used and the
     attachment is marked as locally stored in the degraded-mode record.

### 3.2 Queues, Assignment, and Escalation

#### HLP-FR-009 — Define queues and routing rules

- **Priority:** Must
- **Actors:** Support Administrator, Support Team Lead
- **Statement:** The module shall define a queue with a code, owner role, business calendar, default SLA
  policy, assignment mode, workload limit, and escalation matrix, and shall define ordered routing rules
  that select a target queue and optional required skill.
- **Preconditions:** The business calendar, SLA policy, and escalation matrix exist or are explicitly
  absent.
- **Trigger:** New queue, service change, or routing review.
- **Outcome:** An `ACTIVE` queue and an ordered set of `RoutingRule` records.
- **Rules:** HLP-BR-009, HLP-BR-010
- **Acceptance criteria:**
  1. Given an active calendar and owner role, when a queue is created, then it is `ACTIVE` and available
     for routing.
  2. Given a ticket that matches the first active rule, when routed, then the target queue and required
     skill from that rule are recorded.
  3. Given an `INACTIVE` queue, when a ticket is routed to it, then the module rejects the routing with
     HLP-E-009.

#### HLP-FR-010 — Route a ticket

- **Priority:** Must
- **Actors:** Support Agent, Support Administrator
- **Statement:** The module shall evaluate active routing rules in ascending sequence, select the first
  matching target queue and required skill, fall back to the configured default queue when no rule
  matches, and record the routing decision and rule on the ticket.
- **Preconditions:** The ticket is classified and its channel, category, service item, customer tier,
  product, language, severity, and contract are known.
- **Trigger:** Triage or reclassification.
- **Outcome:** A routed ticket with a queue, required skill, and routing evidence.
- **Rules:** HLP-BR-010, HLP-BR-009
- **Acceptance criteria:**
  1. Given two active rules where the first matches, when routing runs, then the first rule's target
     queue is selected and the second rule is not evaluated.
  2. Given no matching rule and an active default queue, when routing runs, then the default queue is
     selected and the fallback is recorded.
  3. Given no matching rule and no default queue, when routing runs, then the module rejects it with
     HLP-E-009 and leaves the ticket in `NEW`.

#### HLP-FR-011 — Assign an owner

- **Priority:** Must
- **Actors:** Support Team Lead, Support Agent
- **Statement:** The module shall assign an eligible owner using the queue's assignment mode, required
  skill, active workload, and configured maximum open tickets, and shall record the assignment method
  and reason.
- **Preconditions:** The ticket is `OPEN`, the queue is active, and at least one eligible agent exists.
- **Trigger:** Routing, manual assignment, or reassignment.
- **Outcome:** A ticket in `IN_PROGRESS` with an accountable owner and an assignment audit event.
- **Rules:** HLP-BR-011
- **Acceptance criteria:**
  1. Given three eligible agents with 12, 8, and 8 open tickets and a limit of 15, when load-based
     assignment runs, then one of the two agents at 8 is selected and the workload evidence is recorded.
  2. Given all eligible agents at the maximum open-ticket limit, when assignment is attempted, then the
     module rejects it with HLP-E-011 and leaves the ticket unassigned.
  3. Given a manual reassignment, when saved, then the prior owner, new owner, actor, and reason are
     recorded.

#### HLP-FR-012 — Maintain an escalation matrix

- **Priority:** Must
- **Actors:** Service Manager, Support Administrator
- **Statement:** The module shall maintain effective-dated escalation matrices with up to three levels,
  where each level defines a trigger, threshold, notified role, action, and acknowledgement window, and
  shall reject a matrix whose thresholds do not increase by level.
- **Preconditions:** The queue exists and the notified roles are configured.
- **Trigger:** Service review or escalation policy change.
- **Outcome:** An `ACTIVE` escalation matrix with ordered levels.
- **Rules:** HLP-BR-012, HLP-BR-013
- **Acceptance criteria:**
  1. Given levels at 80%, 100%, and 150% of the resolution target, when the matrix is activated, then
     all three levels are available to the queue.
  2. Given a level 2 threshold of 70% after a level 1 threshold of 80%, when saved, then the module
     rejects the matrix with HLP-E-014.
  3. Given an effective-dated matrix change, when a new ticket is triaged, then the new matrix applies
     and existing tickets retain the matrix version they started with.

#### HLP-FR-013 — Escalate a ticket

- **Priority:** Must
- **Actors:** Support Team Lead, Service Manager, Customer Account Manager
- **Statement:** The module shall raise an escalation when a threshold, severity age, lack of response,
  or repeat reopen condition is met, notify the configured role, record the acknowledgement, and raise
  the next level when the acknowledgement window expires unresolved.
- **Preconditions:** An active escalation matrix applies to the ticket.
- **Trigger:** SLA threshold, severity age, no response, or repeat reopen.
- **Outcome:** An `EscalationEvent` in `OPEN`, `ACKNOWLEDGED`, or `CLOSED` status and a published
  `evt.hlp.ticket.escalated` event.
- **Rules:** HLP-BR-013, HLP-BR-012
- **Acceptance criteria:**
  1. Given a `P1` ticket with no response after 30 business minutes, when the severity-age trigger
     fires, then a level 1 escalation is opened and the queue lead is notified.
  2. Given an unacknowledged level 1 escalation at the end of its acknowledgement window, when the
     window expires, then a level 2 escalation is opened and the service manager is notified.
  3. Given an acknowledged escalation, when the ticket is resolved, then the escalation is closed with
     an outcome and the resolution evidence.

### 3.3 Entitlement and Warranty

#### HLP-FR-014 — Determine entitlement

- **Priority:** Must
- **Actors:** Support Agent, Service Manager
- **Statement:** The module shall determine entitlement at the first substantive support action from the
  ACR warranty, service-contract, and credit views or from the manual register, and shall record the
  source, coverage status, coverage dates, remaining units, credit status, reason, and evidence hash.
- **Preconditions:** The customer, product, and serial number are identified, or the ticket is marked as
  a no-product service request.
- **Trigger:** Triage, first substantive response, or a coverage dispute.
- **Outcome:** A current `EntitlementDecision` with status `ENTITLED_CONTRACT`, `ENTITLED_WARRANTY`,
  `GOODWILL`, `CHARGEABLE`, `UNVERIFIED`, `EXPIRED`, or `EXCLUDED`.
- **Rules:** HLP-BR-014, HLP-BR-039
- **Acceptance criteria:**
  1. Given an active service contract covering the product with 33.5 hours remaining, when entitlement
     is determined, then the decision is `ENTITLED_CONTRACT` with the contract reference and 33.5
     remaining units.
  2. Given ACR unavailable and no manual register entry, when entitlement is determined, then the
     decision is `UNVERIFIED` and the module raises HLP-E-017.
  3. Given a superseding decision, when a new decision is recorded, then the prior decision is
     superseded and both remain readable.

#### HLP-FR-015 — Validate warranty coverage

- **Priority:** Must
- **Actors:** Support Agent, Service Manager
- **Statement:** The module shall validate a warranty by registered serial number, coverage start and end
  date, the configured grace period, coverage type, and recorded exclusions, and shall not treat an
  expired, excluded, or unregistered product as entitled; it shall record `EXPIRED` or `EXCLUDED` and
  require a chargeable authorization.
- **Preconditions:** A warranty view or manual warranty record exists for the serial number.
- **Trigger:** Entitlement determination.
- **Outcome:** A warranty coverage determination with start, end, grace, exclusion, and reason.
- **Rules:** HLP-BR-015, HLP-BR-014
- **Acceptance criteria:**
  1. Given a warranty ending 2026-11-30 and a 30-day grace period, when a failure is reported on
     2026-12-09, then the coverage is `ENTITLED_WARRANTY` and the grace use is recorded.
  2. Given a warranty that ended 2026-10-01, when the ticket is triaged on 2026-12-09, then the coverage
     is `EXPIRED` and the customer is offered chargeable service.
  3. Given physical damage recorded as a warranty exclusion, when coverage is determined, then the
     decision is `EXCLUDED` and a chargeable authorization is required.

#### HLP-FR-016 — Validate service-contract coverage

- **Priority:** Must
- **Actors:** Support Agent, Service Manager
- **Statement:** The module shall validate service-contract coverage by covered product, effective
  dates, included service hours or units, exclusions, and the response multiplier, and shall record the
  units consumed by covered work for reconciliation without writing the ACR contract balance.
- **Preconditions:** A service-contract view or manual contract record exists for the customer.
- **Trigger:** Entitlement determination or contract change.
- **Outcome:** A contract coverage determination with remaining units, consumed units, and the
  applicable response multiplier.
- **Rules:** HLP-BR-016, HLP-BR-014
- **Acceptance criteria:**
  1. Given a contract with 40 included hours and 6.5 hours used, when covered work is determined, then
     the decision records 33.5 remaining hours, the covered consumption, and a multiplier of 0.50.
  2. Given a contract with zero remaining hours, when new work is requested, then the coverage is
     `CHARGEABLE` and HLP-E-019 is raised.
  3. Given work that is excluded by the contract, when coverage is determined, then the decision is
     `EXCLUDED` and the exclusion clause is recorded.

#### HLP-FR-017 — Handle an entitlement exception or goodwill

- **Priority:** Should
- **Actors:** Service Manager, Customer Account Manager
- **Statement:** The module shall allow an authorized actor to override an expired or excluded
  entitlement as goodwill within a configured monetary limit, with a reason and approval, and shall record
  the override as a `GOODWILL` decision without a chargeable amount.
- **Preconditions:** An entitlement decision exists and is `EXPIRED`, `EXCLUDED`, or `CHARGEABLE`.
- **Trigger:** Customer relationship, service recovery, or management decision.
- **Outcome:** A superseding `GOODWILL` decision with an approver, a reason, and an audit event.
- **Rules:** HLP-BR-017
- **Acceptance criteria:**
  1. Given a chargeable repair estimated at AED 400 and an override limit of AED 500, when the service
     manager approves goodwill, then the decision is `GOODWILL` and the chargeable amount is zero.
  2. Given an estimated AED 900 repair and an override limit of AED 500, when goodwill is requested,
     then the module rejects it with HLP-E-020.
  3. Given a goodwill decision, when a later contract is found to cover the work, then the goodwill
     decision is superseded and the contract decision becomes current.

#### HLP-FR-018 — Check credit standing for chargeable service

- **Priority:** Should
- **Actors:** Finance Credit Controller, Service Manager
- **Statement:** The module shall read the customer credit standing from ACR or the manual register and
  shall block a chargeable service from starting when the credit status is `HOLD`, while leaving
  warranty and contract service unaffected.
- **Preconditions:** The entitlement decision is `CHARGEABLE` or `EXCLUDED`.
- **Trigger:** Chargeable approval or a change in credit status.
- **Outcome:** A recorded credit status and, on hold, a blocked chargeable authorization.
- **Rules:** HLP-BR-018
- **Acceptance criteria:**
  1. Given a customer with credit status `HOLD`, when chargeable service is requested, then the module
     blocks it with HLP-E-021 and records the credit evidence.
  2. Given credit status `UNKNOWN`, when chargeable service is requested, then the module requires the
     finance credit controller's confirmation before approval.
  3. Given a warranty repair for a customer on credit hold, when the repair is authorized, then the
     warranty work proceeds and only chargeable work is blocked.

#### HLP-FR-019 — Approve chargeable service

- **Priority:** Must
- **Actors:** Support Team Lead, Service Manager, Finance Credit Controller
- **Statement:** The module shall record the estimated chargeable amount and currency, require approval
  at the configured threshold, record the customer's authorization, and prevent chargeable work from
  starting without an approved decision and acceptable credit standing.
- **Preconditions:** The entitlement decision is `CHARGEABLE` or `EXCLUDED`; the estimated amount is
  recorded.
- **Trigger:** Customer requests chargeable repair or service.
- **Outcome:** An approved chargeable authorization with amount, currency, approver, customer consent,
  and audit evidence.
- **Rules:** HLP-BR-019, HLP-BR-018
- **Acceptance criteria:**
  1. Given an estimated AED 800 chargeable repair and an approval threshold of AED 1,000, when the team
     lead approves, then the authorization is complete.
  2. Given an estimated AED 1,200 repair, when the team lead attempts approval, then the module rejects
     it with HLP-E-022 and requires the service manager and finance credit controller.
  3. Given an approved chargeable authorization, when the work is resolved, then the resolution records
     the authorization reference and no invoice is created by HLP.

### 3.4 Service Levels and Calendars

#### HLP-FR-020 — Define an SLA policy

- **Priority:** Must
- **Actors:** Service Manager, Support Administrator
- **Statement:** The module shall define an effective-dated SLA policy with a scope type and reference,
  a calendar mode, a business calendar when business hours apply, pause statuses, response and
  resolution targets, a version, and a status.
- **Preconditions:** The referenced calendar and scope entity exist.
- **Trigger:** New service offering, contract change, or annual review.
- **Outcome:** A versioned `SlaPolicy` in `DRAFT`, `ACTIVE`, or `RETIRED` status.
- **Rules:** HLP-BR-020
- **Acceptance criteria:**
  1. Given a contract-scoped policy with a 120-minute response target and a 960-minute resolution
     target, when activated, then it is available to matching tickets and its version is cited.
  2. Given a policy with no positive target, when saved, then the module rejects it with HLP-E-012.
  3. Given overlapping active policies, when a ticket is triaged, then the most specific scope wins and
     the tie is resolved by the latest effective date.

#### HLP-FR-021 — Set response and resolution targets

- **Priority:** Must
- **Actors:** Service Manager
- **Statement:** The module shall start the response target at ticket creation and stop it at the first
  customer-visible outbound response, and shall start the resolution target at ticket creation and stop
  it at resolution, using business minutes or 24x7 minutes according to the policy.
- **Preconditions:** An active SLA policy applies to the ticket.
- **Trigger:** Triage and first response.
- **Outcome:** Response and resolution clocks with due times and attainment.
- **Rules:** HLP-BR-021, HLP-BR-022
- **Acceptance criteria:**
  1. Given a 120-minute response target, when the first customer-visible response is sent after 110
     business minutes, then the response clock is `MET`.
  2. Given the same target, when the first response is sent after 130 business minutes, then the clock
     is `BREACHED` and one breach event is recorded.
  3. Given an internal note at 60 minutes and a customer-visible response at 150 minutes, when the
     response clock is evaluated, then the internal note does not stop the clock and the response is a
     breach.

#### HLP-FR-022 — Apply the business calendar

- **Priority:** Must
- **Actors:** Support Administrator, Service Manager
- **Statement:** The module shall count service-level time only during the configured working days,
  working hours, time zone, and non-holiday periods, shall apply exception days as overrides, and shall
  ignore the calendar when the policy is `CALENDAR_24X7`.
- **Preconditions:** The policy references an active business calendar when its mode is
  `BUSINESS_HOURS`.
- **Trigger:** Clock start, pause, resume, or due-time calculation.
- **Outcome:** A due time and consumed minutes that reconcile to the calendar.
- **Rules:** HLP-BR-022
- **Acceptance criteria:**
  1. Given a Monday-to-Friday 09:00-17:00 calendar, when a 240-minute target starts on Friday at 16:00,
     then the due time is Monday 12:00.
  2. Given a public holiday on Monday, when the same target is calculated, then the due time moves to
     Tuesday 12:00.
  3. Given a `CALENDAR_24X7` policy, when a 240-minute target starts at 16:00, then the due time is
     20:00 on the same day regardless of the calendar.

#### HLP-FR-023 — Pause and resume SLA clocks

- **Priority:** Must
- **Actors:** Support Agent, Support Team Lead
- **Statement:** The module shall pause only the resolution clock when the ticket enters a configured
  pause status, record each pause interval, resume the clock when the status ends, never pause the
  response clock, and flag a pause that exceeds the configured maximum pause duration for review.
- **Preconditions:** An active resolution clock exists and the policy defines pause statuses.
- **Trigger:** Status change to or from `PENDING_CUSTOMER`, `PENDING_THIRD_PARTY`, or `ON_HOLD`.
- **Outcome:** An updated clock with paused minutes and pause evidence, or a review flag when the pause
  exceeds the maximum.
- **Rules:** HLP-BR-023
- **Acceptance criteria:**
  1. Given a ticket moved to `PENDING_CUSTOMER`, when the status changes, then the resolution clock is
     `PAUSED` and the pause start is recorded.
  2. Given a ticket moved to `PENDING_CUSTOMER` at 30 consumed minutes and resumed after two business
     hours, when the clock resumes, then 120 paused minutes are recorded and not counted as consumed.
  3. Given a pause longer than 30 days, when the threshold is crossed, then the ticket is flagged for
     review and the pause remains visible in the SLA evidence.

#### HLP-FR-024 — Detect and record an SLA breach

- **Priority:** Must
- **Actors:** Support Team Lead, Service Manager
- **Statement:** The module shall detect a response or resolution breach when the consumed business
  minutes exceed the target or the clock is met after the due time, record the breach once per clock,
  publish a breach event, and make the breach available to escalation.
- **Preconditions:** A running or paused clock exists.
- **Trigger:** Clock evaluation at due time or at stop.
- **Outcome:** A `BREACHED` clock, a breach record, and a published `evt.hlp.sla.breached` event.
- **Rules:** HLP-BR-024, HLP-BR-013
- **Acceptance criteria:**
  1. Given a 960-minute resolution target and 1,080 consumed minutes at resolution, when the clock
     stops, then it is `BREACHED` with 120 excess minutes.
  2. Given a clock met at 950 consumed minutes, when it stops, then it is `MET` and no breach event is
     published.
  3. Given a breach followed by a priority reduction, when the clock is recalculated, then the breach
     record remains and the breach minutes are preserved.

#### HLP-FR-025 — Recalculate service levels after a priority change

- **Priority:** Should
- **Actors:** Support Team Lead, Service Manager
- **Statement:** The module shall recalculate the due times of open clocks from the original start when
  priority or scope changes, retain the already consumed business minutes, apply the new target, and
  record a breach immediately when the consumed minutes already exceed the new target; a response clock
  that already met its target is not retroactively breached.
- **Preconditions:** An active clock exists and a new policy or target applies.
- **Trigger:** Priority change, contract change, or reclassification.
- **Outcome:** Recalculated clocks with the prior due time, new due time, and reason.
- **Rules:** HLP-BR-025, HLP-BR-004
- **Acceptance criteria:**
  1. Given a `P3` ticket with a 960-minute target changed to `P1` with a 240-minute target at 300
     consumed minutes, when the change is saved, then the resolution clock is `BREACHED` immediately
     and the new due time is in the past.
  2. Given a priority change from `P3` to `P2` at 100 consumed minutes with a new 480-minute target,
     when recalculated, then the due time is 380 business minutes after the current position and a
     response clock that already met its target remains `MET`.
  3. Given a priority change without a reason, when saved, then the module rejects it with HLP-E-016.

### 3.5 Ticket Lifecycle and Resolution

#### HLP-FR-026 — Manage the ticket status lifecycle

- **Priority:** Must
- **Actors:** Support Agent, Support Team Lead
- **Statement:** The module shall permit only the configured status transitions, require a reason for
  cancellation, hold, merge, and reopen, and prevent any status change on a `MERGED` or `CANCELLED`
  ticket.
- **Preconditions:** The ticket exists in a non-terminal or reopenable state.
- **Trigger:** Work progress, customer response, hold, resolution, closure, merge, or cancellation.
- **Outcome:** A status change with prior state, new state, actor, timestamp, and reason where required.
- **Rules:** HLP-BR-026
- **Acceptance criteria:**
  1. Given an `IN_PROGRESS` ticket, when the agent resolves it with a valid resolution code, then the
     status becomes `RESOLVED`.
  2. Given a `NEW` ticket, when a direct transition to `RESOLVED` is attempted without triage, then the
     module rejects it with HLP-E-033.
  3. Given a `MERGED` ticket, when a status change is attempted, then the module rejects it with
     HLP-E-005.

#### HLP-FR-027 — Record work notes and customer communication

- **Priority:** Must
- **Actors:** Support Agent, Customer / Requester
- **Statement:** The module shall record inbound, outbound, and internal messages with direction,
  channel, author, recipient, customer visibility, content, and hash, and shall never expose an internal
  note to the customer.
- **Preconditions:** The ticket exists and is not `MERGED` or `CANCELLED`.
- **Trigger:** Customer message, agent reply, or internal note.
- **Outcome:** An immutable `TicketMessage` with the correct visibility and, for an outbound message,
  a recipient.
- **Rules:** HLP-BR-027, HLP-BR-021
- **Acceptance criteria:**
  1. Given an agent sends a customer-visible reply, when saved, then the message is `OUTBOUND`, has a
     recipient, and stops the response clock.
  2. Given an internal note, when saved, then it is `INTERNAL` and is not present in the customer view
     or any customer-visible export.
  3. Given a message edited after sending, when the change is attempted, then the module rejects it with
     HLP-E-031 and a new corrective message is required.

#### HLP-FR-028 — Resolve a ticket

- **Priority:** Must
- **Actors:** Support Agent, Support Team Lead
- **Statement:** The module shall resolve a ticket only when a resolution code, a resolution summary, a
  root-cause category, and the required entitlement or chargeable authorization are recorded, and shall
  stop the resolution clock at the resolution time.
- **Preconditions:** The ticket is `IN_PROGRESS`, `PENDING_CUSTOMER`, `PENDING_THIRD_PARTY`, or
  `REOPENED`; the required coverage decision is current.
- **Trigger:** The support work is complete.
- **Outcome:** A `RESOLVED` ticket with resolution evidence and a stopped resolution clock.
- **Rules:** HLP-BR-028, HLP-BR-021
- **Acceptance criteria:**
  1. Given a covered repair with a valid resolution code, root-cause category, and summary, when
     resolved, then the ticket is `RESOLVED` and the resolution clock stops at the resolution time.
  2. Given a missing resolution code, when resolution is attempted, then the module rejects it with
     HLP-E-023.
  3. Given chargeable work without an approved authorization, when resolution is attempted, then the
     module rejects it with HLP-E-022.

#### HLP-FR-029 — Close a ticket

- **Priority:** Must
- **Actors:** Support Agent, Customer / Requester, Support Team Lead
- **Statement:** The module shall close a ticket only from `RESOLVED`, record the closure basis
  (customer confirmation, automatic closure, or management closure), and trigger the satisfaction
  survey decision.
- **Preconditions:** The ticket is `RESOLVED` and the resolution evidence is complete.
- **Trigger:** Customer confirmation or the auto-close date.
- **Outcome:** A `CLOSED` ticket with closure evidence and a survey record for the resolution cycle in
  `PENDING`, `SENT`, `RESPONDED`, `EXPIRED`, or `SUPPRESSED` status.
- **Rules:** HLP-BR-029, HLP-BR-035
- **Acceptance criteria:**
  1. Given a `RESOLVED` ticket with customer confirmation, when closed, then the status is `CLOSED`, the
     closure basis is recorded, and one survey record exists for the resolution cycle.
  2. Given an `IN_PROGRESS` ticket, when closure is attempted, then the module rejects it with
     HLP-E-033.
  3. Given a closure, when a customer-visible message arrives afterwards, then the ticket remains
     `CLOSED` and the message is recorded for the reopen decision.

#### HLP-FR-030 — Auto-close an inactive resolved ticket

- **Priority:** Could
- **Actors:** Support Team Lead
- **Statement:** The module shall automatically close a `RESOLVED` ticket after the configured inactive
  days when no customer objection is recorded, notify the customer before closure, and exclude tickets
  with an open legal hold or an open quality review.
- **Preconditions:** The ticket is `RESOLVED` and the auto-close setting is enabled.
- **Trigger:** Scheduled inactivity check.
- **Outcome:** A `CLOSED` ticket with closure basis `AUTO` or an exclusion reason.
- **Rules:** HLP-BR-030, HLP-BR-029
- **Acceptance criteria:**
  1. Given a `RESOLVED` ticket with seven days of inactivity and an auto-close period of seven days,
     when the check runs, then the ticket is `CLOSED` with basis `AUTO`.
  2. Given customer activity on day six, when the check runs, then the inactivity date is reset and the
     ticket remains `RESOLVED`.
  3. Given an open legal hold, when the check runs, then the ticket is excluded and the reason is
     recorded.

#### HLP-FR-031 — Reopen a ticket

- **Priority:** Must
- **Actors:** Support Agent, Customer / Requester, Support Team Lead
- **Statement:** The module shall reopen a `RESOLVED` or `CLOSED` ticket within the configured window
  with a reason, increment the reopen count, start a new resolution cycle and clock, preserve the prior
  resolution evidence, and reject a reopen outside the window or for a merged or cancelled ticket.
- **Preconditions:** The ticket is `RESOLVED` or `CLOSED`; the reopen window has not expired.
- **Trigger:** Customer reports that the issue persists or recurs.
- **Outcome:** A `REOPENED` ticket with a new resolution clock and a preserved prior cycle.
- **Rules:** HLP-BR-031
- **Acceptance criteria:**
  1. Given a ticket closed three days ago with a 14-day reopen window, when reopened with a reason, then
     the status is `REOPENED`, the reopen count increases, and a 240-minute resolution clock starts.
  2. Given a ticket closed 20 days ago, when reopen is attempted, then the module rejects it with
     HLP-E-024 and offers a new linked ticket.
  3. Given a `MERGED` ticket, when reopen is attempted, then the module rejects it with HLP-E-025.

### 3.6 Knowledge and Canned Responses

#### HLP-FR-032 — Author a knowledge article

- **Priority:** Must
- **Actors:** Support Agent, Knowledge Manager
- **Statement:** The module shall create a versioned knowledge article with title, body, audience,
  language, keywords, linked products, author, owner role, and evidence hash in `DRAFT` status.
- **Preconditions:** The author is authorized for the audience and product scope.
- **Trigger:** Recurring issue, new procedure, or content gap.
- **Outcome:** A `DRAFT` `KnowledgeArticle` with a version and an owner.
- **Rules:** HLP-BR-032
- **Acceptance criteria:**
  1. Given a valid title, body, audience `CUSTOMER`, and language, when drafted, then the article is
     `DRAFT` with version 1.0.0.
  2. Given a missing audience, when saved, then the module rejects it with HLP-E-001.
  3. Given an edit to a published article, when saved, then a new draft version is created and the
     published version remains available.

#### HLP-FR-033 — Review and publish a knowledge article

- **Priority:** Must
- **Actors:** Knowledge Manager, Quality Reviewer
- **Statement:** The module shall require an independent reviewer to approve an article before
  publication, record the reviewer, publication date, and next review date, and prevent the author from
  approving their own article.
- **Preconditions:** The article is `IN_REVIEW` and a reviewer other than the author is assigned.
- **Trigger:** Review decision.
- **Outcome:** A `PUBLISHED` article with reviewer evidence, or a return to `DRAFT` with comments.
- **Rules:** HLP-BR-032, HLP-BR-033
- **Acceptance criteria:**
  1. Given an article in review by an independent reviewer, when approved, then it is `PUBLISHED` with
     the reviewer, publication date, and a next review date 12 months later.
  2. Given the author attempting to approve their own article, when publication is attempted, then the
     module rejects it with HLP-E-028.
  3. Given a rejected review, when returned, then the article is `DRAFT` with review comments and no
     publication date.

#### HLP-FR-034 — Link knowledge to a ticket

- **Priority:** Must
- **Actors:** Support Agent
- **Statement:** The module shall suggest published articles by category, service item, product,
  keywords, and language, allow the agent to link a specific article version to a ticket, record whether
  the article helped, and exclude retired or unauthorized articles.
- **Preconditions:** The ticket exists and at least one published article is available.
- **Trigger:** Triage, research, or resolution.
- **Outcome:** A `KnowledgeLink` with the article version, usefulness, and actor evidence.
- **Rules:** HLP-BR-033
- **Acceptance criteria:**
  1. Given a published customer article matching the ticket's product and keywords, when linked, then
     the article version and usefulness are recorded on the ticket.
  2. Given a retired article, when a link is attempted, then the module rejects it with HLP-E-029.
  3. Given an article marked not useful, when the ticket is resolved, then the feedback is recorded and
     the article's not-useful count increases.

#### HLP-FR-035 — Provide canned responses

- **Priority:** Should
- **Actors:** Support Agent, Support Team Lead
- **Statement:** The module shall offer active canned responses in the ticket's language, resolve every
  declared variable from the ticket or customer context, require the agent to review the resolved text
  before sending, and reject a response with an unresolved variable.
- **Preconditions:** The ticket exists and an active response matches the category and language.
- **Trigger:** Agent reply.
- **Outcome:** A sent message based on the approved template with the template and version recorded.
- **Rules:** HLP-BR-034
- **Acceptance criteria:**
  1. Given an active template with a `customer_name` variable, when used on a ticket with a known
     customer, then the variable resolves and the message can be sent.
  2. Given an unresolved variable, when the agent attempts to send, then the module rejects it with
     HLP-E-001.
  3. Given a retired template, when searched, then it is not offered and the agent must use an active
     template.

### 3.7 Satisfaction and Quality

#### HLP-FR-036 — Issue a satisfaction survey

- **Priority:** Must
- **Actors:** Support Agent, Support Team Lead
- **Statement:** The module shall issue at most one satisfaction survey per resolution cycle to the
  invited contact after resolution, when survey consent is present, and shall suppress the survey with
  a recorded reason when consent is absent or the contact is unavailable. A manual suppression of a
  consented contact requires team-lead approval. An automatic decision at closure reuses an existing
  survey for the cycle instead of raising a duplicate error.
- **Preconditions:** The ticket is `RESOLVED` or `CLOSED`; the contact and consent status are known.
- **Trigger:** Resolution or closure.
- **Outcome:** A `SatisfactionSurvey` in `SENT`, `PENDING`, or `SUPPRESSED` status.
- **Rules:** HLP-BR-035, HLP-BR-036
- **Acceptance criteria:**
  1. Given a resolved ticket and a consented contact, when the survey is issued, then one survey is
     `SENT` and the send time is recorded.
  2. Given a survey already sent for the same resolution cycle, when issuance is attempted again, then
     the module rejects it with HLP-E-026.
  3. Given a contact without survey consent, when the survey decision runs, then the survey is
     `SUPPRESSED` and the suppression reason cites HLP-E-034.

#### HLP-FR-037 — Capture a survey response and CSAT

- **Priority:** Must
- **Actors:** Customer / Requester
- **Statement:** The module shall capture a score from 1 to 5 and an optional comment within the
  response window, reject a response after expiry, calculate CSAT and the top-two-box percentage, and
  publish the response event while restricting the respondent identity to the Quality Reviewer and the
  Data Protection Officer.
- **Preconditions:** A survey is `SENT` and the response reference is valid.
- **Trigger:** Customer submits the survey.
- **Outcome:** A `RESPONDED` survey with score, comment, timestamp, CSAT input, and event.
- **Rules:** HLP-BR-036
- **Acceptance criteria:**
  1. Given a valid survey and a score of 5, when submitted, then the survey is `RESPONDED`, the score is
     recorded, and one `evt.hlp.survey.responded` event is published.
  2. Given a response after the 14-day window, when submitted, then the module rejects it with
     HLP-E-027 and leaves the survey `EXPIRED`.
  3. Given five responses with scores 5, 4, 4, 3, and 2, when CSAT is calculated, then the score is
     3.60 and the top-two-box percentage is 60.00%.

#### HLP-FR-038 — Review low satisfaction

- **Priority:** Should
- **Actors:** Quality Reviewer, Support Team Lead, Service Manager
- **Statement:** The module shall open a quality review when a survey score is at or below the configured
  threshold, assign it to a reviewer who is not the resolving agent, require a root cause and a
  corrective action, and close the review with evidence.
- **Preconditions:** A survey response exists with a score at or below the threshold.
- **Trigger:** Low-score response.
- **Outcome:** A `QualityReview` with an owner, root cause, corrective action, due date, and closure
  evidence.
- **Rules:** HLP-BR-037
- **Acceptance criteria:**
  1. Given a score of 2 and a threshold of 3, when the response is recorded, then a quality review is
     opened and assigned to the team lead, not the resolving agent.
  2. Given a review assigned to the resolving agent, when assignment is attempted, then the module
     rejects it with HLP-E-037 and requires an independent reviewer.
  3. Given a review closed with a corrective action, when closed, then the action, owner, and due date
     are recorded and linked to the ticket.

### 3.8 Returns and Interface Handoffs

#### HLP-FR-039 — Request a return or credit from SAL

- **Priority:** Must
- **Actors:** Support Agent, Service Manager
- **Statement:** The module shall create a return, repair, replacement, or credit request with the
  customer, product, serial number, reason, quantity, estimated amount, and evidence, submit it to SAL,
  and record the SAL reference and outcome without creating any stock movement, invoice, or journal.
- **Preconditions:** The ticket is resolved or in progress; the entitlement decision is current; the
  customer authorizes the request.
- **Trigger:** Faulty product, repeat failure, or service dispute.
- **Outcome:** A `ReturnRequest` in `SUBMITTED`, `ACCEPTED`, `REJECTED`, `COMPLETED`, or `CANCELLED`
  status with a SAL reference where applicable.
- **Rules:** HLP-BR-038, HLP-BR-019
- **Acceptance criteria:**
  1. Given a covered failure and customer authorization, when a replacement request is submitted, then
     SAL returns a reference and the request is `ACCEPTED`.
  2. Given a SAL rejection with a reason, when recorded, then the request is `REJECTED` with
     HLP-E-030 and the customer is informed.
  3. Given an accepted return request, when the outcome is recorded, then no stock movement and no
     invoice exist in HLP.

#### HLP-FR-040 — Consume customer and contact data

- **Priority:** Must
- **Actors:** Support Agent, Support Administrator
- **Statement:** The module shall consume the customer, contact, and installed-product data needed for
  intake from MDM, record the source and freshness, retain a snapshot for the support decision, and
  reject a ticket for an unknown or inactive customer.
- **Preconditions:** MDM is available or a manual import is used.
- **Trigger:** Daily sync, ticket capture, or a master-data change.
- **Outcome:** A current local view with a freshness marker and a ticket snapshot.
- **Rules:** HLP-BR-039
- **Acceptance criteria:**
  1. Given an active customer and contact, when the daily sync runs, then the local view is current and
     the ticket can be linked.
  2. Given an unknown or inactive customer, when capture is attempted, then the module rejects it with
     HLP-E-002.
  3. Given stale customer data, when a ticket is captured, then the ticket is accepted with a stale
     marker and the snapshot records the source version.

#### HLP-FR-041 — Operate in standalone and degraded modes

- **Priority:** Must
- **Actors:** Support Administrator, Support Agent
- **Statement:** The module shall operate in a standalone mode with a manual customer and contact
  import, a manual warranty and contract register, local attachment storage, no CRM context, and manual
  SAL outcomes, and shall mark every affected record with the degraded mode used.
- **Preconditions:** One or more peers are absent, or a standalone deployment is configured.
- **Trigger:** Standalone deployment or peer outage.
- **Outcome:** Tickets, entitlement decisions, attachments, and return requests continue with visible
  degraded markers.
- **Rules:** HLP-BR-040
- **Acceptance criteria:**
  1. Given no MDM, when a customer and contact file is imported, then tickets can be captured and the
     imported source is recorded.
  2. Given no ACR, when a manual warranty record is entered with an approver, then entitlement is
     determined and marked as manually sourced.
  3. Given no DOC, when an attachment is uploaded, then the local store is used and the attachment is
     marked as locally stored.

#### HLP-FR-042 — Publish ticket events and consume peer events

- **Priority:** Must
- **Actors:** Support Administrator
- **Statement:** The module shall publish the ticket, SLA, knowledge, and survey events defined in §7.4
  once per business fact, consume the peer events in §7.5, and ignore a duplicate event while flagging
  an out-of-order event for review.
- **Preconditions:** The business fact is committed and the event contract is active.
- **Trigger:** Ticket creation, assignment, escalation, breach, resolution, closure, reopen, merge,
  knowledge publication, survey response, or return request.
- **Outcome:** One event per fact with an idempotency key and recorded consumer acknowledgements.
- **Rules:** HLP-BR-042
- **Acceptance criteria:**
  1. Given a committed resolution, when the event is published, then exactly one
     `evt.hlp.ticket.resolved` event exists with the ticket key.
  2. Given a replay of the same event, when consumed, then the module records a duplicate and applies no
     second change.
  3. Given an event older than the current ticket version, when consumed, then it is flagged as
     out-of-order and does not overwrite newer data.

### 3.9 Audit, Retention, and Reporting

#### HLP-FR-043 — Retain and audit ticket evidence

- **Priority:** Must
- **Actors:** Internal Auditor, Data Protection Officer, Support Administrator
- **Statement:** The module shall retain ticket, message, attachment, entitlement, survey, knowledge,
  and return evidence for the configured period, apply legal hold, anonymize personal data at the end
  of retention while preserving aggregate service statistics, and prevent deletion of an open or held
  record.
- **Preconditions:** The retention period has been evaluated and no legal hold applies.
- **Trigger:** Retention review, legal hold, or deletion request.
- **Outcome:** A retained record, an anonymized record, or a blocked deletion with an audit event.
- **Rules:** HLP-BR-041
- **Acceptance criteria:**
  1. Given a ticket closed seven years ago with no hold, when retention runs, then personal data is
     anonymized and the ticket number, dates, category, and SLA outcome remain.
  2. Given an open legal hold, when deletion is attempted, then the module blocks it with HLP-E-032 and
     records the hold reference.
  3. Given an audit event, when a change is attempted, then the module rejects it with HLP-E-031.

#### HLP-FR-044 — Produce support reports

- **Priority:** Must
- **Actors:** Support Team Lead, Service Manager, Internal Auditor
- **Statement:** The module shall produce the reports in §8 with the stated grain, parameters, and
  columns, shall reconcile each total to its source tickets, clocks, surveys, or requests, and shall
  apply the policy and calendar version effective on the ticket date.
- **Preconditions:** The reporting period and filters are valid.
- **Trigger:** Scheduled or requested reporting.
- **Outcome:** A report with a control total and a reconciliation reference.
- **Rules:** HLP-BR-042, HLP-BR-024
- **Acceptance criteria:**
  1. Given 100 eligible resolved tickets and 92 met resolution clocks, when the SLA compliance report
     runs, then it shows 92.00%, excludes cancelled tickets, and attributes a merged duplicate to the
     canonical ticket.
  2. Given a report total that differs from its source tickets, when generated, then the module raises
     HLP-E-035 and does not present the total as final.
  3. Given a historical ticket, when reported, then the SLA policy and calendar versions used at the
     time are shown.

---
## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| HLP-BR-001 | A ticket has a unique number and the required customer, contact, channel, subject, description, category, service item, priority, severity, and status values. | Intake | Capture | HLP-E-001 |
| HLP-BR-002 | The channel, requester, contact, preferred language, and survey consent are recorded; an unknown contact is provisional, requires verification, and cannot authorize chargeable service or a return. | Intake | Capture | HLP-E-003 |
| HLP-BR-003 | A ticket is classified with an active category and service item before it moves to `OPEN`. | Triage | Triage | HLP-E-001 |
| HLP-BR-004 | Priority is derived from impact and urgency; severity is independent; an override requires a reason. | Triage | Triage and change | HLP-E-016 |
| HLP-BR-005 | The customer, contact, product, and serial number are linked and the serial number must belong to the customer. | Intake | Capture and triage | HLP-E-003 |
| HLP-BR-006 | A probable duplicate is detected within the configured window; a merge preserves evidence and requires approval when customers differ. | Lifecycle | Merge | HLP-E-006 |
| HLP-BR-007 | A link has a type and a reason, cannot self-link, cannot create a cycle, and does not change ownership or service levels. | Lifecycle | Link | HLP-E-007 |
| HLP-BR-008 | An attachment has a classification, a content hash, and an owner; restricted content is visible only to authorized roles. | Evidence | Upload | HLP-E-008 |
| HLP-BR-009 | An active queue has a unique code, an owner role, a business calendar, a workload limit, and an escalation matrix or an explicit default. | Routing | Save | HLP-E-009 |
| HLP-BR-010 | Routing rules are effective-dated and evaluated in ascending sequence; the first match wins and the default queue is the fallback. | Routing | Triage | HLP-E-009 |
| HLP-BR-011 | Assignment uses an eligible owner, the required skill, the active workload, and the configured maximum open tickets. | Assignment | Assignment | HLP-E-011 |
| HLP-BR-012 | An escalation matrix has at most three levels, and the threshold increases strictly with the level. | Escalation | Save | HLP-E-014 |
| HLP-BR-013 | An escalation is notified, acknowledged within its window, and raised to the next level when unresolved at the end of the window. | Escalation | Runtime | HLP-E-014 |
| HLP-BR-014 | Entitlement is determined from contract, then warranty, then goodwill or manual evidence, and the decision is snapshotted and superseded rather than overwritten. | Entitlement | First substantive action | HLP-E-017 |
| HLP-BR-015 | Warranty coverage requires a registered serial number, a date inside coverage plus grace, no exclusion, and the applicable coverage type. | Entitlement | Decision | HLP-E-018 |
| HLP-BR-016 | Contract coverage requires a covered product or a customer-level service scope, an effective date inside the contract, remaining units, and no exclusion; the response multiplier applies to the targets. | Entitlement | Decision | HLP-E-019 |
| HLP-BR-017 | Goodwill is an override within the configured monetary limit with a reason and an authorized approver; it carries no chargeable amount. | Entitlement | Override | HLP-E-020 |
| HLP-BR-018 | Chargeable work requires acceptable credit standing; a credit hold blocks chargeable work but never warranty or contract work. | Entitlement | Approval | HLP-E-021 |
| HLP-BR-019 | Chargeable work requires an estimated amount, the configured approval, and customer authorization before it starts. | Commercial | Approval | HLP-E-022 |
| HLP-BR-020 | The SLA policy is selected by scope specificity and effective date; the most specific active policy wins and the version is cited on the ticket. | Service level | Triage and change | HLP-E-012 |
| HLP-BR-021 | The response clock starts at creation and stops at the first customer-visible outbound message; the resolution clock starts at creation and stops at resolution. | Service level | Runtime | HLP-E-015 |
| HLP-BR-022 | Service-level time is counted only inside the business calendar, with exception days overriding the weekly pattern; a 24x7 policy ignores the calendar. | Service level | Runtime | HLP-E-013 |
| HLP-BR-023 | Only the resolution clock pauses, and only in a configured pause status; each pause is recorded and a pause beyond the maximum is flagged. | Service level | Status change | HLP-E-015 |
| HLP-BR-024 | A breach is recorded once per clock when consumed minutes exceed the target or the clock stops after the due time; a breach is never erased. | Service level | Runtime | HLP-E-015 |
| HLP-BR-025 | A priority or scope change recalculates open clocks from the original start, keeps consumed minutes, records an immediate breach where applicable, and never retroactively breaches a met response. | Service level | Change | HLP-E-016 |
| HLP-BR-026 | Only the permitted lifecycle transitions are allowed; a merged or cancelled ticket accepts no further status change. | Lifecycle | Runtime | HLP-E-033 |
| HLP-BR-027 | A message records direction, channel, author, visibility, content, and hash; an internal note is never customer-visible. | Communication | Message | HLP-E-031 |
| HLP-BR-028 | A resolution records a resolution code, summary, root-cause category, resolver, time, and the required coverage or chargeable authorization. | Resolution | Resolve | HLP-E-023 |
| HLP-BR-029 | A ticket closes only from `RESOLVED`, records the closure basis, and triggers the survey decision. | Lifecycle | Close | HLP-E-033 |
| HLP-BR-030 | An inactive resolved ticket auto-closes after the configured days unless a legal hold or an open quality review applies. | Lifecycle | Scheduled | HLP-E-032 |
| HLP-BR-031 | A reopen occurs within the configured window with a reason, increments the count, starts a new resolution cycle, and preserves the prior evidence. | Lifecycle | Reopen | HLP-E-024 |
| HLP-BR-032 | A knowledge article has a version, an audience, an owner, an independent reviewer, a publication date, and a next review date. | Knowledge | Publish | HLP-E-028 |
| HLP-BR-033 | Only a published article in the user's audience and language is suggested or linked; a retired article remains on historical links only. | Knowledge | Link | HLP-E-029 |
| HLP-BR-034 | A canned response is approved, has declared variables, resolves every variable at send time, and is reviewed by the agent before sending. | Knowledge | Send | HLP-E-001 |
| HLP-BR-035 | One survey exists per ticket and resolution cycle, is issued after resolution, and is suppressed with a reason when consent is absent. | Satisfaction | Resolve and close | HLP-E-026 |
| HLP-BR-036 | A survey accepts a score from 1 to 5 only inside the response window; CSAT and top-two-box exclude expired and suppressed surveys, and respondent identity is visible only to the Quality Reviewer and Data Protection Officer. | Satisfaction | Response | HLP-E-027 |
| HLP-BR-037 | A low score opens an independent quality review with a root cause, a corrective action, an owner, and a due date. | Quality | Review | HLP-E-037 |
| HLP-BR-038 | A return or credit request cites the ticket, customer, product, reason, quantity, and evidence; SAL decides the outcome and HLP creates no stock or accounting effect. | Returns | Request | HLP-E-030 |
| HLP-BR-039 | MDM and ACR data is consumed with a source and freshness marker; the ticket keeps the decision snapshot. | Interface | Sync and decision | HLP-E-002 |
| HLP-BR-040 | A degraded mode is recorded on every affected ticket, entitlement decision, attachment, and return request. | Degraded mode | All | HLP-E-017 |
| HLP-BR-041 | Ticket evidence is retained for the configured period, protected by legal hold, and anonymized rather than deleted at retention end. | Retention | Retention | HLP-E-032 |
| HLP-BR-042 | Each business fact publishes one event, each consumed event is idempotent, and each report total reconciles to its source. | Interface and reporting | Runtime | HLP-E-035 |

### 4.2 Calculation Rules

#### HLP-CALC-001 — Business elapsed minutes

**Formula:**

```text
elapsed_business_minutes(start, end, calendar) =
  SUM over every working interval [i_start, i_end) in [start, end):
    (i_end − i_start) in minutes
```

Working intervals are the calendar's daily start and end on working days, with holidays removed and
exception days replacing the weekly pattern. `ADD_BUSINESS_MINUTES(start, n, calendar)` walks the same
intervals and returns the timestamp at which `n` working minutes have elapsed for a positive `n`.

**Rounding:** Whole minutes; seconds are rounded half-up to the next whole minute at interval
boundaries.

**Example:** A Monday-to-Friday 09:00-17:00 calendar; start Friday 16:00, end Monday 10:00 → 60
minutes on Friday plus 60 minutes on Monday = 120 business minutes.

**Edge cases:** A start equal to the end returns 0. An end before the start is an error. A holiday or a
non-working exception day contributes 0. A daylight-saving transition uses the calendar's configured
time zone and counts wall-clock working minutes.

#### HLP-CALC-002 — Response due time and first response time

**Formula:**

```text
response_due_at = ADD_BUSINESS_MINUTES(created_at, response_target_minutes, calendar)
first_response_minutes = elapsed_business_minutes(created_at, first_customer_visible_outbound_at, calendar)
response_met = first_response_minutes <= response_target_minutes
```

**Rounding:** Whole minutes, half-up at the second boundary.

**Example:** Created Monday 09:00 with a 120-minute target → due Monday 11:00. First customer-visible
response at Monday 10:15 → 75 minutes, so the response is met.

**Edge cases:** A response at exactly the due time is met. A target of 0 means the response is due at
creation. An internal note does not count as a response. A response sent while the ticket is paused
still stops the response clock, because the response clock never pauses.

#### HLP-CALC-003 — Resolution due time and resolution time

**Formula:**

```text
resolution_due_at = ADD_BUSINESS_MINUTES(created_at, resolution_target_minutes, calendar)
resolution_minutes = elapsed_business_minutes(created_at, resolved_at, calendar) − paused_business_minutes
resolution_met = resolved_at <= resolution_due_at
```

**Rounding:** Whole minutes, half-up at the second boundary. Paused minutes are subtracted once and
only for pause intervals recorded on the resolution clock.

**Example:** Created Monday 09:00 with a 960-minute target → due Tuesday 17:00. Resolved Wednesday
11:00 → 1,080 consumed minutes, 120 minutes over target, so the resolution is breached.

**Edge cases:** A resolution at exactly the due time is met. A paused interval that spans a holiday
counts zero paused minutes inside the holiday. A reopen starts a new cycle with a new target; the prior
cycle's met or breached result remains.

#### HLP-CALC-004 — SLA attainment

**Formula:**

```text
attainment_percent = ROUND_HALF_UP(
  COUNT(clocks WHERE state = MET) / COUNT(clocks WHERE state IN (MET, BREACHED)) × 100, 2)
```

**Rounding:** Two decimal places, half-up. The result is a percentage, not a fraction.

**Example:** 100 eligible resolution clocks, 92 `MET` and 8 `BREACHED` → 92.00%.

**Edge cases:** A period with no eligible clocks returns no value, not 0.00%. Cancelled clocks are
excluded. A clock on a merged ticket is attributed to the canonical ticket and counted once. Reopened
tickets contribute their latest resolution cycle to the current period and their earlier cycle to the
earlier period.

#### HLP-CALC-005 — CSAT and top-two-box

**Formula:**

```text
csat = ROUND_HALF_UP(SUM(score) / COUNT(responded surveys), 2)
top_two_box_percent = ROUND_HALF_UP(
  COUNT(responded surveys WHERE score >= 4) / COUNT(responded surveys) × 100, 2)
```

**Rounding:** Two decimal places, half-up. Scores are integers from 1 to 5.

**Example:** Scores 5, 4, 4, 3, and 2 → 18 / 5 = 3.60 CSAT; 3 of 5 scores are 4 or 5 → 60.00%
top-two-box.

**Edge cases:** Expired and suppressed surveys are excluded. A ticket with no response contributes
nothing. If no survey has a response, CSAT is not reported as zero; the report shows "no responses".

#### HLP-CALC-006 — Entitlement coverage and remaining units

**Formula:**

```text
remaining_units = MAX(0, included_units − consumed_units)
remaining_warranty_days = MAX(0, coverage_end + grace_days − decision_date)
chargeable_amount = ROUND_HALF_UP(provided_estimate, MINOR_UNITS(currency))
```

**Rounding:** Units to two decimal places; warranty days to whole days; a provided chargeable estimate
to the currency's minor units.

**Example:** A contract includes 40.00 hours and 6.50 hours are consumed → 33.50 hours remaining. A
warranty ending 2026-11-30 with 30 grace days, decided on 2026-12-09 → 21 remaining days.

**Edge cases:** An overlapping contract and warranty resolve to the contract because it is more
specific. Negative remaining units are reported as zero and the coverage is exhausted. A leap day is
counted as one calendar day. A missing commercial estimate leaves the chargeable amount unset and blocks
chargeable approval; HLP does not derive a price.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| HLP-VR-001 | Ticket number is unique and every required intake field is present. | HLP-E-001 |
| HLP-VR-002 | Customer is active and the contact belongs to the customer or is provisional. | HLP-E-002, HLP-E-003 |
| HLP-VR-003 | Serial number belongs to the linked customer. | HLP-E-003 |
| HLP-VR-004 | Channel source reference is unique within the duplicate window. | HLP-E-004 |
| HLP-VR-005 | Merge target is not merged, cancelled, or the same ticket. | HLP-E-005, HLP-E-006 |
| HLP-VR-006 | Ticket link has a valid type, a reason, and no cycle. | HLP-E-007 |
| HLP-VR-007 | Attachment has a classification, a hash, and a positive size. | HLP-E-008 |
| HLP-VR-008 | Queue is active and the routing target exists. | HLP-E-009 |
| HLP-VR-009 | SLA policy has a positive target and an active calendar when required. | HLP-E-012, HLP-E-013 |
| HLP-VR-010 | Escalation levels are unique and thresholds increase. | HLP-E-014 |
| HLP-VR-011 | Clock transition is permitted and the due time is consistent with the target. | HLP-E-015 |
| HLP-VR-012 | Entitlement decision cites its source and evidence hash. | HLP-E-017 |
| HLP-VR-013 | Chargeable amount is non-negative and has a currency. | HLP-E-022 |
| HLP-VR-014 | Resolution has a code and summary before the status becomes `RESOLVED`. | HLP-E-023 |
| HLP-VR-015 | Survey score is an integer from 1 to 5 and is inside the response window. | HLP-E-027 |
| HLP-VR-016 | Knowledge article has an independent reviewer before publication. | HLP-E-028 |
| HLP-VR-017 | Return quantity is positive and the SAL reference is recorded for an accepted request. | HLP-E-030 |
| HLP-VR-018 | Retention action respects the retention date and any legal hold. | HLP-E-032 |

### 4.4 Error Catalog

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| HLP-E-001 | A required ticket, article, response, or survey field is missing or invalid. | "A required support field is missing or not valid for this record." | Complete the field with an active value. |
| HLP-E-002 | The customer is unknown or inactive. | "The customer cannot be identified as active." | Select an active customer or request MDM verification. |
| HLP-E-003 | The contact does not belong to the customer, or the serial number belongs to another customer. | "The contact or serial number is not authorized for this customer." | Correct the link or obtain authorization. |
| HLP-E-004 | The channel source reference already exists within the duplicate window. | "A ticket with this source reference already exists." | Open the existing ticket or link the new request. |
| HLP-E-005 | The ticket is already merged or is being used as a merge target incorrectly. | "This ticket has been merged and cannot be changed." | Use the canonical ticket. |
| HLP-E-006 | A merge would combine different customers without approval. | "Merging tickets for different customers requires approval." | Obtain service-manager approval or keep the tickets linked. |
| HLP-E-007 | A link would create a cycle or link a ticket to itself. | "The ticket relationship is not valid." | Choose a different link type or target. |
| HLP-E-008 | An attachment lacks a classification or a content hash. | "The attachment cannot be accepted without a classification and hash." | Classify the file and retry. |
| HLP-E-009 | The queue is inactive or no routing target exists. | "No active queue can accept this ticket." | Activate a queue or correct the routing rule. |
| HLP-E-010 | No eligible agent or routing target can be found. | "No eligible owner is available for this ticket." | Broaden the skill, capacity, or queue assignment. |
| HLP-E-011 | The agent's open-ticket limit would be exceeded. | "The owner has reached the open-ticket limit." | Choose another owner or raise the limit. |
| HLP-E-012 | No effective SLA policy or positive target is available. | "No effective service level applies to this ticket." | Activate a policy or correct the scope. |
| HLP-E-013 | The business calendar is missing, inactive, or invalid. | "The business calendar is not valid for service-level counting." | Correct the calendar or choose another one. |
| HLP-E-014 | The escalation matrix is invalid or an acknowledgement rule is missing. | "The escalation matrix is not valid." | Correct the levels, thresholds, or notification roles. |
| HLP-E-015 | The SLA clock transition is not permitted. | "The service-level clock cannot move to this state." | Review the status change and clock history. |
| HLP-E-016 | A priority, severity, or scope override has no reason. | "A reason is required for this service-level change." | Record the reason and retry. |
| HLP-E-017 | The entitlement source is unavailable and no manual evidence exists. | "Entitlement cannot be verified; chargeable work is blocked." | Enter manual evidence or restore ACR access. |
| HLP-E-018 | The warranty is expired or an exclusion applies. | "The product is not covered by an active warranty." | Offer chargeable service or record a goodwill decision. |
| HLP-E-019 | The service contract has no remaining units or does not cover the product. | "The service contract does not cover this work or has no remaining units." | Obtain a chargeable authorization or contract extension. |
| HLP-E-020 | An entitlement override exceeds the approver's limit. | "The goodwill amount exceeds your approval limit." | Route to an approver with sufficient authority. |
| HLP-E-021 | The customer is on credit hold for chargeable work. | "Chargeable service is blocked by the customer's credit standing." | Obtain credit clearance or use a prepayment route. |
| HLP-E-022 | Chargeable work lacks the required approval or authorization. | "Chargeable service requires approval before work can proceed." | Obtain the approval and customer authorization. |
| HLP-E-023 | A resolution has no resolution code, summary, or root cause. | "A resolution code, root cause, and summary are required." | Complete the resolution evidence. |
| HLP-E-024 | The reopen window has expired. | "The reopen window for this ticket has expired." | Create a new ticket and link it to the closed one. |
| HLP-E-025 | A merged or cancelled ticket cannot be reopened. | "This ticket cannot be reopened in its current state." | Raise a new ticket and link it. |
| HLP-E-026 | A survey already exists for the resolution cycle. | "A satisfaction survey has already been issued for this resolution." | Use the existing survey. |
| HLP-E-027 | The survey response arrived after the response window. | "The survey response window has closed." | Record the late feedback as a new support request. |
| HLP-E-028 | A knowledge article is published without an independent review or with the author as reviewer. | "An independent review is required before publication." | Assign another reviewer. |
| HLP-E-029 | A retired, draft, or unauthorized article is linked or suggested. | "This knowledge article is not available for this ticket." | Choose a published article in the correct audience. |
| HLP-E-030 | SAL rejected the return or credit request. | "The return or credit request was declined." | Record the reason and inform the customer. |
| HLP-E-031 | An immutable message, audit event, decision, or stopped clock evidence is being changed. | "This record is immutable; a corrective record is required." | Create a new message, decision, or audit event. |
| HLP-E-032 | Retention or legal hold blocks deletion or anonymization. | "The record is protected by retention or a legal hold." | Record the hold and retry after release. |
| HLP-E-033 | The requested status transition is not permitted. | "The ticket cannot move to this status from its current status." | Follow the permitted lifecycle. |
| HLP-E-034 | Survey issuance is suppressed because consent or a valid contact is missing. | "The customer cannot be invited to a satisfaction survey." | Record the suppression reason or obtain consent. |
| HLP-E-035 | A report total does not reconcile to its source records. | "The report total does not reconcile; the report is not final." | Investigate the source records and regenerate. |
| HLP-E-036 | A peer module rejected an outbound handoff. | "The receiving module rejected the handoff." | Correct the request, retain the response, and retry. |
| HLP-E-037 | A quality review is assigned to the resolving agent or another conflicted actor. | "The quality review requires an independent reviewer." | Assign the review to the team lead or quality reviewer. |

---
## 5. Algorithms

### 5.1 HLP-ALG-001 — Select the SLA policy and targets

**Inputs:** Ticket, active SLA policies, customer tier, service contract, ticket creation date.

**Outputs:** Selected policy version, response target, resolution target, and applied multiplier.

**Preconditions:** The ticket has a customer, queue, category, priority, and creation date.

**Postconditions:** Exactly one active policy version is cited on the ticket, and both targets are
positive whole minutes.

```text
STEPS:
  1. LET candidates := policies WHERE status = ACTIVE
       AND effective_from <= ticket.created_on
       AND (effective_to IS NULL OR effective_to >= ticket.created_on)
  2. FOR EACH policy IN candidates:
       IF policy.scope matches the ticket context THEN
         LET score := SPECIFICITY(policy.scope_type)
         APPEND {policy, score} TO matches
  3. IF matches is empty THEN RAISE HLP-E-012
  4. ORDER matches BY score DESC, policy.effective_from DESC, policy.version DESC
  5. LET chosen := matches[0].policy
  6. LET multiplier := 1.00
  7. IF a service contract covers the ticket AND contract.status = ACTIVE
       AND contract.start <= ticket.created_on <= contract.end THEN
         LET multiplier := contract.response_multiplier
  8. LET response_target := ROUND_HALF_UP(chosen.response_target_minutes * multiplier, 0)
  9. LET resolution_target := ROUND_HALF_UP(chosen.resolution_target_minutes * multiplier, 0)
 10. IF response_target < 1 OR resolution_target < 1 THEN RAISE HLP-E-012
 11. RETURN chosen, response_target, resolution_target, multiplier

SPECIFICITY:
  CONTRACT = 50, CUSTOMER_TIER = 40, QUEUE = 30, CATEGORY = 20, PRIORITY = 10, TENANT = 0
```

**Errors:** HLP-E-012 if no active policy or a non-positive target remains.

**Example:** A contract-scoped policy has a 240-minute response target and a 960-minute resolution
target. The covering contract has a response multiplier of 0.50. The applied targets are 120 and 480
minutes. A ticket with no contract uses multiplier 1.00 and the same policy at 240 and 960 minutes.

### 5.2 HLP-ALG-002 — Compute an SLA clock and due time

**Inputs:** Clock start, target minutes, calendar mode, business calendar, pause intervals, stop time.

**Outputs:** Due time, consumed business minutes, paused business minutes, and clock state.

**Preconditions:** The target is positive and the calendar is valid when the mode is `BUSINESS_HOURS`.

**Postconditions:** `consumed + paused` equals the elapsed calendar time inside working intervals, and
the state is one of `RUNNING`, `PAUSED`, `MET`, `BREACHED`, or `CANCELLED`.

```text
STEPS:
  1. IF mode = BUSINESS_HOURS THEN LET cal := active calendar
     ELSE LET cal := 24x7 calendar in the queue time zone
  2. LET due := ADD_BUSINESS_MINUTES(start, target, cal)
  3. LET until := stop_time IF present ELSE evaluation_time
  4. LET active_minutes := elapsed_business_minutes(start, until, cal)
  5. LET paused_minutes := 0
  6. FOR EACH pause IN pauses WHERE pause.start < until:
       LET pause_end := MIN(pause.end, until) IF pause.end present ELSE until
       LET paused_minutes := paused_minutes
         + elapsed_business_minutes(pause.start, pause_end, cal)
  7. LET consumed := MAX(0, active_minutes - paused_minutes)
  8. IF stop_time present THEN
       IF stop_time <= due THEN state := MET ELSE state := BREACHED
     ELSE IF evaluation_time > due THEN state := BREACHED
     ELSE IF current_pause_open THEN state := PAUSED
     ELSE state := RUNNING
  9. RETURN due, consumed, paused_minutes, state
```

**Errors:** HLP-E-013 for a missing or invalid calendar; HLP-E-015 for an impossible pause or stop
sequence.

**Example:** A 240-minute target starts Friday 16:00 on a 09:00-17:00 weekday calendar. 60 minutes are
consumed on Friday and 180 on Monday, so the due time is Monday 12:00. If the clock pauses Friday at
16:30 and resumes Monday at 09:30, 30 minutes are consumed before the pause and the due time becomes
Monday 13:00.

### 5.3 HLP-ALG-003 — Route and assign a ticket

**Inputs:** Ticket, ordered routing rules, queues, agent skills, agent open-ticket counts, workload
limits, rotation state.

**Outputs:** Target queue, required skill, selected owner, and routing evidence.

**Preconditions:** The ticket is classified and its queue context is known.

**Postconditions:** The ticket has one active queue and, when an eligible agent exists, one owner; the
routing rule and assignment method are recorded.

```text
STEPS:
  1. LET matched := none
  2. FOR EACH rule IN active routing rules ORDER BY sequence ASC:
       IF rule.condition matches ticket AND rule.status = ACTIVE
          AND rule effective on ticket.created_on THEN
            LET matched := rule
            BREAK
  3. IF matched present THEN LET queue := matched.target_queue
     ELSE LET queue := configured default queue
  4. IF queue missing OR queue.status <> ACTIVE THEN RAISE HLP-E-009
  5. LET required_skill := matched.required_skill IF present ELSE queue.default_skill_code
  6. LET eligible := agents WHERE status = ACTIVE
       AND skill CONTAINS required_skill
       AND open_tickets < queue.max_open_tickets
  7. IF eligible is empty THEN RAISE HLP-E-011
  8. ORDER eligible BY open_tickets ASC, last_assigned_at ASC, rotation_position ASC
  9. LET owner := eligible[0]
 10. RECORD routing_rule_id, queue, required_skill, owner, assignment_method
 11. RETURN queue, required_skill, owner
```

**Errors:** HLP-E-009 for no active queue; HLP-E-010 when no eligible routing target exists; HLP-E-011
when every eligible agent is at the workload limit.

**Example:** Three eligible agents have 12, 8, and 8 open tickets against a limit of 15. The two agents
at 8 are ordered by their last assignment time, and the earlier one is selected. The routing rule and
the workload evidence are recorded on the ticket.

### 5.4 HLP-ALG-004 — Evaluate entitlement

**Inputs:** Ticket, customer, product, serial number, decision date, contract view, warranty view,
credit view, manual register, prior decision.

**Outputs:** A current `EntitlementDecision` with source, coverage status, dates, remaining units,
credit status, and evidence hash.

**Preconditions:** The customer is identified; the product and serial are known or the ticket is a
no-product service request.

**Postconditions:** Exactly one current decision exists; any prior decision is superseded; a chargeable
decision has a reason and no work has started without approval.

```text
STEPS:
  1. IF the contract view is available THEN LET contract := matching active contract
     ELSE LET contract := manual contract register entry
  2. IF contract present AND (contract.covers(product)
         OR (product is absent AND contract.covers(ticket.customer)))
       AND contract.start <= decision_date <= contract.end
       AND contract.remaining_units > 0
       AND NO exclusion applies THEN
         LET decision := ENTITLED_CONTRACT
         LET remaining := contract.remaining_units
  3. ELSE IF the warranty view is available THEN LET warranty := warranty FOR serial
     ELSE LET warranty := manual warranty register entry
  4. IF decision is unset AND warranty present AND warranty.registered
       AND warranty.start <= decision_date
       AND decision_date <= warranty.end + configured grace days
       AND NO exclusion applies THEN
         LET decision := ENTITLED_WARRANTY
  5. IF decision is unset AND warranty present AND warranty.end + grace < decision_date THEN
       LET decision := EXPIRED
  6. IF decision is unset AND warranty present AND an exclusion applies THEN
       LET decision := EXCLUDED
  7. IF decision is unset AND contract present AND contract.remaining_units = 0 THEN
       LET decision := CHARGEABLE AND RAISE HLP-E-019
  8. IF decision is unset THEN LET decision := CHARGEABLE
  9. IF the ACR source was unavailable AND no manual entry exists THEN
       LET decision := UNVERIFIED AND RAISE HLP-E-017
 10. LET credit := credit view status IF available ELSE manual credit confirmation
 11. LET reason := the deciding clause, dates, exclusion, or manual approval reference
 12. SUPERSEDE the prior decision; STORE the new decision with an evidence hash
 13. RETURN decision
```

**Errors:** HLP-E-017 when no entitlement source or manual evidence exists; HLP-E-018 for an expired or
excluded warranty; HLP-E-019 for an exhausted contract.

**Example:** A contract includes 40.00 service hours and 6.50 are consumed, so 33.50 remain and the
decision is `ENTITLED_CONTRACT`. A warranty ending 2026-11-30 with 30 grace days, evaluated on
2026-12-09, is inside grace and the decision is `ENTITLED_WARRANTY`. A warranty that ended 2026-10-01
is `EXPIRED` and requires a chargeable authorization.

### 5.5 HLP-ALG-005 — Evaluate and raise an escalation

**Inputs:** Ticket, active resolution clock, escalation matrix, prior escalation events, evaluation time.

**Outputs:** A new, acknowledged, or closed escalation event and the notified role.

**Preconditions:** The ticket is active and an escalation matrix applies.

**Postconditions:** The highest applicable level has one open event; an acknowledged event is not
duplicated; a resolved ticket has no open escalation.

```text
STEPS:
  1. IF ticket.status IN (RESOLVED, CLOSED, MERGED, CANCELLED) THEN
       CLOSE every open escalation WITH outcome "ticket terminal"
       RETURN no new escalation
  2. LET ratio := 0
  3. IF resolution clock present AND clock.target_minutes > 0 THEN
       LET ratio := ROUND_HALF_UP(clock.consumed / clock.target_minutes * 100, 2)
  4. LET desired := 0
  5. FOR EACH rule IN matrix ORDER BY level DESC:
       IF rule.trigger = SLA_THRESHOLD AND ratio >= rule.threshold_percent THEN
         LET desired := rule.level AND BREAK
  6. FOR EACH rule IN matrix WHERE trigger = SEVERITY_AGE:
       IF ticket.severity IN (S1, S2)
           AND elapsed_business_minutes(ticket.created_at, evaluation_time)
               >= rule.threshold_minutes THEN
         LET desired := MAX(desired, rule.level)
  7. FOR EACH rule IN matrix WHERE trigger = NO_RESPONSE:
       IF ticket.first_responded_at IS NULL
           AND elapsed_business_minutes(ticket.created_at, evaluation_time)
               >= rule.threshold_minutes THEN
         LET desired := MAX(desired, rule.level)
  8. FOR EACH rule IN matrix WHERE trigger = REOPEN_COUNT:
       IF ticket.reopen_count >= rule.threshold_count THEN
         LET desired := MAX(desired, rule.level)
  9. IF ticket.priority = P1 AND ticket.first_responded_at IS NULL
       AND elapsed_business_minutes(ticket.created_at, evaluation_time) >= critical_minutes THEN
         LET desired := MAX(desired, 1)
 10. IF desired = 0 THEN RETURN no escalation
 11. LET existing := highest open escalation FOR ticket
 12. IF existing present AND existing.level > desired THEN RETURN
 13. IF existing present AND existing.level = desired THEN
       IF existing.status = OPEN AND evaluation_time > existing.triggered_at
           + existing.acknowledgement_minutes AND a higher level exists THEN
             RAISE the higher level and notify its roles
       RETURN
 14. RAISE the desired level; RECORD the trigger, ratio, and notified roles
 15. RETURN the escalation event
```

**Errors:** HLP-E-014 when the matrix or a notification role is invalid.

**Example:** A 480-minute resolution target with a 384-minute consumption reaches 80.00% and raises
level 1. At 480 minutes it reaches 100.00% and raises level 2. At 720 minutes it reaches 150.00% and
raises level 3. A `P1` ticket with no customer-visible response after 30 business minutes raises level
1 independently of the percentage.

### 5.6 HLP-ALG-006 — Merge a duplicate ticket

**Inputs:** Duplicate ticket, canonical ticket, actor, approval when customers differ.

**Outputs:** Merged duplicate, updated canonical evidence, and a published merge event.

**Preconditions:** Both tickets exist in the same tenant and neither is merged or cancelled.

**Postconditions:** The duplicate is `MERGED` with `merged_into_ticket_id`; its messages,
attachments, links, and surveys remain attached to their original ticket and are visible from the
canonical ticket; the canonical ticket keeps its service levels.

```text
STEPS:
  1. IF duplicate.id = canonical.id THEN RAISE HLP-E-005
  2. IF duplicate.customer <> canonical.customer AND approval absent THEN RAISE HLP-E-006
  3. IF duplicate.status IN (MERGED, CANCELLED) THEN RAISE HLP-E-005
  4. KEEP duplicate messages and attachments attached to the duplicate; EXPOSE them from the
       canonical view through merged_into_ticket_id
  5. CREATE equivalent links from canonical to each target of the duplicate, skipping an
       identical link that already exists; KEEP the duplicate links for history
  6. IF duplicate has a survey for the same cycle AND canonical has no survey for that cycle THEN
       KEEP the duplicate survey and include it in the canonical reporting view
     ELSE IF duplicate has a PENDING or SENT survey THEN
       SUPPRESS it WITH reason "merged"
  7. LET canonical.first_responded_at := MIN(canonical.first_responded_at,
       duplicate.first_responded_at) WHEN both present
  8. SET duplicate.status := MERGED, duplicate.merged_into_ticket_id := canonical.id
  9. CANCEL duplicate clocks that have not breached; RETAIN breached clocks and all evidence
 10. RECORD audit events on both tickets; PUBLISH evt.hlp.ticket.merged
 11. RETURN canonical and duplicate
```

**Errors:** HLP-E-005 for an invalid or already merged ticket; HLP-E-006 for an unapproved
cross-customer merge; HLP-E-007 if creating an equivalent link would create a link cycle.

**Example:** The canonical ticket is created at 09:00 and the duplicate at 09:20. The duplicate
receives a customer-visible response at 09:30 and the canonical receives none before the 10:00 merge.
After the merge, the canonical first response is 09:30, so a 120-minute response target is met at 30
consumed minutes.

---

## 6. End-to-End Processes

### 6.1 HLP-PROC-001 — Intake to resolution

**Trigger:** A customer or system raises a support request.

1. Capture the ticket from the channel and identify the customer, contact, product, and serial.
2. Validate the required fields, customer status, contact authorization, and source reference.
3. Classify the category and service item, derive priority from impact and urgency, and record severity.
4. Run routing and assignment; select the SLA policy and start the response and resolution clocks.
5. Determine entitlement and, where the work is chargeable, obtain credit clearance and approval.
6. Work the ticket, recording customer-visible messages, internal notes, knowledge links, and
   attachments; pause the resolution clock when waiting on the customer or a third party.
7. Resolve with a resolution code, summary, root cause, and the required entitlement or chargeable
   evidence; stop the resolution clock.
8. Close on customer confirmation or auto-close; issue or suppress the satisfaction survey.
9. Retain the audit trail, messages, attachments, and decisions for the configured period.

**Outcome:** A resolved or closed ticket with a complete service-level, entitlement, and communication
history.

**Controls:** Mandatory classification before `OPEN`, mandatory resolution evidence, independent review
for low satisfaction, and immutable audit events.

**Interfaces:** EXT-HLP-MDM-01, EXT-HLP-ACR-01, EXT-HLP-DOC-01.

### 6.2 HLP-PROC-002 — Service-level breach and escalation

**Trigger:** A clock approaches or passes its target, or a critical ticket has no response.

1. Evaluate the active clocks against the policy, calendar, and pauses.
2. At the warning threshold, notify the queue lead without changing the clock state.
3. At the due time, mark the clock `BREACHED`, record the breach once, and publish
   `evt.hlp.sla.breached`.
4. Evaluate the escalation matrix and raise the applicable level.
5. If the level is not acknowledged within its window, raise the next level and notify the service
   manager and customer account manager.
6. Resolve the ticket; close the escalation with an outcome and retain the breach evidence.
7. Review the breach in the monthly service review and record any corrective action.

**Outcome:** A recorded breach, an acknowledged escalation, and a management outcome.

**Controls:** Breach records are never erased; a priority reduction after a breach does not remove the
breach; an unacknowledged escalation cannot be closed without a reason.

**Interfaces:** EXT-HLP-CRM-02 for account-team notification when CRM is present.

### 6.3 HLP-PROC-003 — Entitlement and chargeable service

**Trigger:** A ticket concerns a product fault, a coverage claim, or chargeable work.

1. Read the warranty, service contract, and credit standing from ACR or the manual register.
2. Evaluate the contract first, then the warranty, then goodwill or manual evidence.
3. Record the current entitlement decision with its source, dates, remaining units, and evidence hash.
4. If covered, proceed without charge and consume contract units on completion.
5. If expired, excluded, or exhausted, record the reason and offer chargeable service.
6. Estimate the chargeable amount, check credit standing, and obtain approval at the configured
   threshold.
7. Record customer authorization and start the work only after approval.
8. Resolve and record the authorization reference; do not create an invoice or a journal.

**Outcome:** An evidence-based entitlement decision and, when required, an approved chargeable
authorization.

**Controls:** No self-approval; goodwill within the approver's limit; credit hold blocks chargeable
work only; every decision supersedes but never overwrites the prior one.

**Interfaces:** EXT-HLP-ACR-01, EXT-HLP-SAL-01 when a return or credit is also required.

### 6.4 HLP-PROC-004 — Return and credit handoff

**Trigger:** A faulty product, repeat failure, or service dispute requires a return, repair,
replacement, or credit.

1. Confirm the entitlement and the customer's authorization.
2. Create the return request with the ticket, product, serial, reason, quantity, estimated amount, and
   evidence references.
3. Submit the request to SAL and record the submission time.
4. Record the SAL decision and reference; on rejection, record the reason and inform the customer.
5. On acceptance, track completion and record the outcome reference.
6. Link the outcome to the ticket and close the request.
7. Retain the request, decision, and evidence; create no stock movement, invoice, or journal.

**Outcome:** A completed or rejected return request with a SAL reference and an auditable handoff.

**Controls:** One active request per ticket, product, serial, and type; no promise of a return or credit
before the SAL decision; rejection reasons are mandatory.

**Interfaces:** EXT-HLP-SAL-01, EXT-HLP-DOC-01.

### 6.5 HLP-PROC-005 — Knowledge publication and reuse

**Trigger:** A recurring issue, a new procedure, or a content gap identified during resolution.

1. Draft the article with the audience, language, product links, keywords, and owner.
2. Submit it for review and assign a reviewer other than the author.
3. Review the content, classification, and customer suitability; publish or return with comments.
4. Record the publication date and the next review date.
5. Suggest the published article during triage and link the version used to the ticket.
6. Record whether the article helped and adjust the article's usefulness evidence.
7. At the review date, re-review, update with a new version, or retire the article.
8. Keep historical links to the version that was used, even after retirement.

**Outcome:** A published, reviewed article with a use history, or a retired article with preserved
historical links.

**Controls:** Independent review, next-review date, no customer publication without approval, and no
deletion of a version that is cited by a ticket.

**Interfaces:** EXT-HLP-DOC-01 for article evidence where DOC is present.

### 6.6 HLP-PROC-006 — Satisfaction and quality review

**Trigger:** A ticket is resolved and the survey decision is evaluated.

1. Check the contact, consent, and whether a survey already exists for the resolution cycle.
2. Send one survey within the response window or suppress it with a reason.
3. Capture the score and comment; calculate CSAT and top-two-box.
4. If the score is at or below the threshold, open a quality review independent of the resolving agent.
5. Record the root cause, corrective action, owner, and due date.
6. Close the review with evidence and link it to the ticket and the survey.
7. Include the result in the service review and the knowledge-gap analysis.
8. Exclude expired and suppressed surveys from CSAT and retain them for audit.

**Outcome:** A survey result, a CSAT contribution, and, where required, a closed quality review with a
corrective action.

**Controls:** One survey per cycle; no survey before resolution; the resolving agent cannot review their
own low score; the score is never edited.

**Interfaces:** EXT-HLP-CRM-02 for account-team visibility when CRM is present.

---
## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: MDM, represented by the local view in §2.2 and the contract in §7.2.
Optional peers: ACR, CRM, SAL, and DOC. Their contracts are in §7.2 and §7.3, and their degraded modes
are in §7.7. Every external entity used normatively has a local view in §2.2. Every event, status,
error, and convention used normatively is defined in this file.

HLP owns tickets, messages, attachments, links, queues, routing rules, SLA policies, business
calendars, SLA clocks, escalation rules and events, entitlement decisions, knowledge articles, canned
responses, satisfaction surveys, return requests, and ticket audit events. It does not own the customer
or contact master, warranty, service contract, credit position, CRM interaction, document content,
return authorization, credit note, stock, payroll, or journal.

| Data | Owner | HLP access | HLP write behavior |
|---|---|---|---|
| Tickets, messages, attachments, links, queues, routing, SLA, clocks, escalations, entitlement decisions, knowledge, canned responses, surveys, return requests, audit events | HLP | Read and write | HLP is the sole writer. |
| Customer, contact, installed product | MDM | Read-only view | Never written by HLP; a provisional contact request is a local flag, not a master-data write. |
| Warranty registration, service contract, credit standing | ACR | Read-only view | Never written by HLP. |
| CRM interaction and account context | CRM | Read-only view | Never written by HLP. |
| Ticket outcome and satisfaction signal | HLP | Publish only | CRM stores its own copy; HLP never writes CRM records. |
| Return, repair, replacement, and credit decision | SAL | Request and outcome reference | Never written by HLP; HLP creates no stock movement or invoice. |
| Document content and retention | DOC | Store, retrieve, and reference | HLP owns metadata and classification; DOC owns content. |
| Journals, accounts, periods | GNL | None | HLP posts nothing. |

### 7.2 Required Inbound Interfaces

#### EXT-HLP-MDM-01 — Consume customer, contact, and installed-product master data (v1.0.0)

- **Direction:** Inbound request/response (MDM → HLP).
- **Dependency:** Required.
- **Owner:** Master Data Management.
- **Consumer:** HLP.
- **Purpose:** Supply the customer, contact, and installed-product records needed to capture, link, and
  route a ticket, including the serial number, delivery date, and account manager.
- **Trigger:** Ticket capture, daily synchronization, or a master-data change.
- **Request:**

```json
{
  "tenant_id": "uuid",
  "as_of": "2026-12-09",
  "customer_ids": [],
  "include_contacts": true,
  "include_products": true
}
```

- **Response:**

```json
{
  "customers": [
    {"customer_id": "uuid", "legal_name": "Example Trading LLC", "status": "ACTIVE",
     "tier": "GOLD", "language": "en", "account_manager_ref": "AM-014"}
  ],
  "contacts": [
    {"contact_id": "uuid", "customer_id": "uuid", "name": "Named Contact",
     "email": "contact@example.test", "phone": "+971500000000", "role": "OPERATIONS",
     "preferred_language": "en", "survey_consent": true, "status": "ACTIVE"}
  ],
  "products": [
    {"product_id": "uuid", "customer_id": "uuid", "product_code": "PUMP-10",
     "serial_number": "SN-0001", "delivery_date": "2025-04-01", "location": "Dubai"}
  ],
  "hash": "hex64"
}
```

- **Success result:** The local customer, contact, and product view is current and hashed, and a ticket
  can cite the snapshot.
- **Business errors:** HLP-E-002 unknown or inactive customer; HLP-E-003 contact not authorized;
  HLP-E-036 peer rejection.
- **Idempotency:** The key is `tenant_id`, `as_of`, and the requested entity set; a replay returns the
  same records and hash and creates no duplicate snapshot.
- **Timing:** Before ticket capture and daily thereafter; a stale view is flagged but does not block
  capture.
- **Standalone stub:** A manual customer, contact, and installed-product import file with the same
  fields and a control hash; an unknown customer is rejected with HLP-E-002.
- **Data ownership:** MDM owns the master data. HLP stores a local view, a freshness marker, and the
  ticket snapshot; HLP never writes MDM.
- **Conformance scenarios:**
  1. An active customer and authorized contact are returned; a ticket can be captured and linked.
  2. An inactive customer is returned; capture is rejected with HLP-E-002 and no ticket exists.
  3. The same `as_of` request is replayed; the same hash is returned and no duplicate snapshot is
     created.

**Optional inbound interfaces.** The following two contracts are Optional. When either peer is absent,
HLP uses the degraded mode in §7.7 and records that mode on the affected ticket.

#### EXT-HLP-ACR-01 — Read warranty, service-contract, and credit entitlement (v1.0.0)

- **Direction:** Inbound response (ACR → HLP).
- **Dependency:** Optional; the manual warranty, contract, and credit register is the fallback.
- **Owner:** Accounts Receivable.
- **Consumer:** HLP.
- **Purpose:** Supply the warranty, service-contract coverage, remaining units, response multiplier,
  exclusions, and credit standing used to determine entitlement and chargeable approval.
- **Trigger:** First substantive support action, contract change, credit change, or a coverage dispute.
- **Request:**

```json
{
  "tenant_id": "uuid",
  "customer_id": "uuid",
  "product_id": "uuid",
  "serial_number": "SN-0001",
  "as_of": "2026-12-09"
}
```

- **Response:**

```json
{
  "warranty": {
    "warranty_id": "uuid", "coverage_type": "MANUFACTURER", "start": "2025-04-01",
    "end": "2027-03-31", "exclusions": ["PHYSICAL_DAMAGE"], "status": "ACTIVE"
  },
  "contract": {
    "contract_id": "uuid", "start": "2026-01-01", "end": "2026-12-31",
    "included_hours": "40.00", "consumed_hours": "6.50", "response_multiplier": "0.50",
    "exclusions": ["CONSUMABLES"], "status": "ACTIVE"
  },
  "credit": {"credit_status": "GOOD", "credit_limit": "50000.00", "currency": "AED",
    "outstanding": "12500.00", "as_of": "2026-12-09"},
  "hash": "hex64"
}
```

- **Success result:** One entitlement bundle with a content hash is available and the decision can cite
  it.
- **Business errors:** HLP-E-017 source unavailable; HLP-E-018 expired or excluded warranty;
  HLP-E-019 exhausted contract; HLP-E-021 credit hold.
- **Idempotency:** The key is `tenant_id`, `customer_id`, `serial_number`, and `as_of`; a replay returns
  the same bundle and hash.
- **Timing:** At the first substantive action and before any chargeable approval; a contract or credit
  change re-evaluates open tickets but never rewrites a historical decision.
- **Standalone stub:** A manual warranty, service-contract, and credit register with the same fields,
  an approver, and an evidence reference.
- **Data ownership:** ACR owns the warranty, contract, and credit records. HLP stores the decision
  snapshot and hash and never writes ACR.
- **Conformance scenarios:**
  1. An active contract with 33.50 remaining hours and a 0.50 multiplier returns a bundle; HLP records
     `ENTITLED_CONTRACT` and applies the multiplier.
  2. A warranty that ended beyond the grace period returns `EXPIRED`; HLP records the expiry and offers
     chargeable service.
  3. ACR is unavailable and the manual register is empty; HLP records `UNVERIFIED`, raises HLP-E-017,
     and blocks chargeable approval.

#### EXT-HLP-CRM-01 — Read customer interaction context (v1.0.0)

- **Direction:** Inbound response (CRM → HLP).
- **Dependency:** Optional; HLP proceeds without interaction context.
- **Owner:** Customer Relationship Management.
- **Consumer:** HLP.
- **Purpose:** Supply recent interactions, customer and contact context, the account manager, and open
  commercial context so an agent can see the relationship before responding or escalating.
- **Trigger:** Ticket capture, escalation, or an agent request.
- **Request:** `{"tenant_id": "uuid", "customer_id": "uuid", "contact_id": "uuid", "since": "2026-11-01"}`
- **Response:**

```json
{
  "interactions": [
    {"interaction_id": "uuid", "channel": "MEETING", "subject": "Quarterly review",
     "occurred_at": "2026-11-20T10:00:00+04:00", "owner_ref": "AM-014", "status": "CLOSED"}
  ],
  "contact_context": {"preferred_channel": "EMAIL", "relationship_owner_ref": "AM-014"},
  "account_manager_ref": "AM-014",
  "open_opportunity_ref": "OPP-2201",
  "hash": "hex64"
}
```

- **Success result:** Context is attached to the ticket with its source and freshness.
- **Business errors:** HLP-E-002 unknown customer; HLP-E-036 peer rejection.
- **Idempotency:** The key is `tenant_id`, `customer_id`, and `since`; a replay returns the same context
  and creates no duplicate attachment.
- **Timing:** On demand before a response or escalation; absence never blocks the ticket.
- **Standalone stub:** A manual interaction log with the same fields.
- **Data ownership:** CRM owns the interactions and account context; HLP stores a read-only snapshot.
- **Conformance scenarios:**
  1. A recent interaction is returned and shown as context on the ticket.
  2. CRM is absent; the ticket proceeds and the degraded mode is recorded.
  3. A replay of the same request returns the same hash and no duplicate context record.

### 7.3 Provided Outbound Interfaces

#### EXT-HLP-CRM-02 — Publish ticket outcome and satisfaction to CRM (v1.0.0)

- **Direction:** Outbound notification (HLP → CRM).
- **Dependency:** Optional; the event remains queued and is retried.
- **Owner:** HLP.
- **Consumer:** CRM.
- **Purpose:** Give the account team the ticket outcome, escalation, reopen, and satisfaction signal for
  the customer relationship.
- **Trigger:** Ticket resolved, closed, escalated, reopened, or survey responded.
- **Request:**

```json
{
  "event_id": "uuid",
  "event": "evt.hlp.ticket.resolved",
  "tenant_id": "uuid",
  "ticket_id": "uuid",
  "ticket_number": "HLP-2026-001042",
  "customer_id": "uuid",
  "priority": "P2",
  "resolution_code": "FIXED",
  "sla_outcome": "MET",
  "csat_score": null,
  "occurred_at": "2026-12-09T10:15:00+04:00"
}
```

- **Response:** `{"status": "ACCEPTED", "consumer_ref": "CRM-ACT-7781"}` or
  `{"status": "REJECTED", "reason": "unknown customer"}`.
- **Success result:** CRM acknowledges the event with a consumer reference; HLP stores the
  acknowledgement.
- **Business errors:** HLP-E-036 peer rejection; HLP-E-002 unknown customer.
- **Idempotency:** The key is `event_id` and `tenant_id`; CRM deduplicates, and a replay returns the
  original acknowledgement.
- **Timing:** After the HLP transaction commits; a CRM outage queues the event without blocking support.
- **Standalone stub:** An outbound event file with the same fields and a manual acknowledgement.
- **Data ownership:** HLP owns the ticket facts; CRM stores its own copy and never writes back a status.
- **Conformance scenarios:**
  1. A resolved ticket is published and CRM returns an acknowledgement.
  2. A duplicate replay returns the original acknowledgement and creates no second CRM activity.
  3. CRM is unavailable; the event is queued, the ticket remains valid, and the degraded mode is
     recorded.

#### EXT-HLP-SAL-01 — Request a return, repair, replacement, or credit (v1.0.0)

- **Direction:** Outbound request/response (HLP → SAL).
- **Dependency:** Optional; a manual SAL decision is the fallback.
- **Owner:** HLP for the request; SAL for the decision.
- **Consumer:** Sales and Order Management.
- **Purpose:** Ask SAL to authorize a return, repair, replacement, or credit for a faulty or disputed
  product, and record SAL's decision and reference.
- **Trigger:** HLP-FR-039 or a repeat failure requiring a commercial remedy.
- **Request:**

```json
{
  "return_request_id": "uuid",
  "ticket_id": "uuid",
  "customer_id": "uuid",
  "product_id": "uuid",
  "serial_number": "SN-0001",
  "request_type": "REPLACEMENT",
  "reason_code": "REPEAT_FAILURE",
  "quantity": "1.000",
  "requested_amount": {"amount": "0.00", "currency": "AED"},
  "evidence_refs": ["DOC-9912", "HLP-2026-001042"],
  "requested_at": "2026-12-09T11:00:00+04:00"
}
```

- **Response:** `{"status": "ACCEPTED", "sal_reference": "SAL-RMA-5521"}` or
  `{"status": "REJECTED", "reason": "outside return window"}`.
- **Success result:** HLP records the SAL reference or rejection reason and updates the return request.
- **Business errors:** HLP-E-030 SAL rejection; HLP-E-036 peer rejection; HLP-E-022 chargeable
  approval required.
- **Idempotency:** The key is `return_request_id` and its version; a replay returns the same SAL decision
  and creates no second return authorization.
- **Timing:** Before HLP promises a return, repair, replacement, or credit; SAL may take the decision
  asynchronously.
- **Standalone stub:** A manual SAL decision register with the same fields and a reference.
- **Data ownership:** SAL owns the return authorization, credit note, repair order, and stock movement.
  HLP stores the request and the outcome reference only.
- **Conformance scenarios:**
  1. A replacement request is accepted and SAL returns a return-authorization reference.
  2. SAL rejects the request with a reason; HLP records `REJECTED`, raises HLP-E-030, and informs the
     customer.
  3. The same request is replayed; SAL returns the same decision and no second authorization is
     created.

#### EXT-HLP-DOC-01 — Store and retrieve ticket documents (v1.0.0)

- **Direction:** Outbound request/response (HLP → DOC).
- **Dependency:** Optional; the local attachment store is the fallback.
- **Owner:** Document Management.
- **Consumer:** DOC.
- **Purpose:** Store ticket attachments and knowledge evidence with classification, hash, and retention,
  and retrieve them for an authorized actor.
- **Trigger:** Attachment upload, article publication, or evidence retrieval.
- **Request:**

```json
{
  "tenant_id": "uuid",
  "ticket_id": "uuid",
  "file_name": "diagnostic-report.pdf",
  "media_type": "application/pdf",
  "classification": "INTERNAL",
  "content_hash": "hex64",
  "byte_size": 48213,
  "retention_until": "2033-12-09",
  "content_ref": "local-upload-8821"
}
```

- **Response:** `{"document_id": "DOC-9912", "status": "AVAILABLE", "retention_until": "2033-12-09"}`
- **Success result:** HLP records the DOC reference on the attachment and can retrieve the content for an
  authorized actor.
- **Business errors:** HLP-E-008 missing classification or hash; HLP-E-036 peer rejection.
- **Idempotency:** The key is `tenant_id`, `ticket_id`, and `content_hash`; a replay returns the same
  `document_id` and stores no duplicate content.
- **Timing:** At upload and at article publication; retrieval is on demand.
- **Standalone stub:** A local attachment store with the same metadata, a content hash, and a retention
  date.
- **Data ownership:** DOC owns the content and its storage retention. HLP owns the attachment metadata,
  classification, and link.
- **Conformance scenarios:**
  1. A classified PDF is stored and DOC returns a document reference.
  2. The same content hash is uploaded again; DOC returns the same document and no duplicate exists.
  3. DOC is unavailable; HLP stores the content locally, marks the attachment as locally stored, and
     retries the DOC link later.

### 7.4 Published Events

Every event has the tenant, the ticket or article key, an event ID, a version, an occurred-at timestamp,
and a payload hash. The ordering key is `tenant_id` plus the business object ID. The idempotency key is
the event ID; a consumer replay is ignored.

| Event | Version | Trigger | Payload | Consumers |
|---|---|---|---|---|
| `evt.hlp.ticket.created` | 1.0.0 | Ticket committed as `NEW`. | tenant, ticket, customer, channel, category, priority, queue | CRM, reporting, audit |
| `evt.hlp.ticket.assigned` | 1.0.0 | Owner or team assigned. | tenant, ticket, queue, owner, assignment method | CRM, workload reporting |
| `evt.hlp.ticket.priority_changed` | 1.0.0 | Priority or severity changed. | tenant, ticket, old value, new value, reason | CRM, SLA reporting |
| `evt.hlp.ticket.escalated` | 1.0.0 | Escalation event opened. | tenant, ticket, level, rule, owner role, reason | CRM, service management |
| `evt.hlp.sla.breached` | 1.0.0 | Response or resolution clock breached. | tenant, ticket, target type, due time, consumed minutes | CRM, service management |
| `evt.hlp.ticket.resolved` | 1.0.0 | Ticket committed as `RESOLVED`. | tenant, ticket, resolution code, entitlement, chargeable amount | CRM, reporting, audit |
| `evt.hlp.ticket.closed` | 1.0.0 | Ticket committed as `CLOSED`. | tenant, ticket, closure basis, survey status | CRM, reporting |
| `evt.hlp.ticket.reopened` | 1.0.0 | Ticket reopened. | tenant, ticket, reopen count, reason, prior cycle | CRM, quality |
| `evt.hlp.ticket.merged` | 1.0.0 | Duplicate merged into a canonical ticket. | tenant, canonical ticket, merged ticket, moved counts | CRM, audit |
| `evt.hlp.knowledge.published` | 1.0.0 | Article published. | tenant, article, version, audience, product links | CRM, knowledge reporting |
| `evt.hlp.survey.responded` | 1.0.0 | Valid survey response recorded. | tenant, ticket, cycle, score, comment present flag | CRM, quality |
| `evt.hlp.return.requested` | 1.0.0 | Return request submitted to SAL. | tenant, return request, ticket, request type, SAL status | SAL, reporting |

```json
{
  "event": "evt.hlp.ticket.created",
  "version": "1.0.0",
  "event_id": "uuid",
  "tenant_id": "uuid",
  "occurred_at": "2026-12-09T09:00:00+04:00",
  "key": "tenant_id + ticket_id",
  "payload": {
    "ticket_id": "uuid",
    "ticket_number": "HLP-2026-001042",
    "customer_id": "uuid",
    "channel": "PORTAL",
    "category_code": "TECHNICAL",
    "priority": "P2",
    "queue_id": "uuid",
    "created_at": "2026-12-09T09:00:00+04:00"
  }
}
```

```json
{
  "event": "evt.hlp.survey.responded",
  "version": "1.0.0",
  "event_id": "uuid",
  "tenant_id": "uuid",
  "occurred_at": "2026-12-10T14:00:00+04:00",
  "key": "tenant_id + survey_id",
  "payload": {
    "survey_id": "uuid",
    "ticket_id": "uuid",
    "resolution_cycle": 1,
    "score": 5,
    "comment_present": true,
    "responded_at": "2026-12-10T14:00:00+04:00"
  }
}
```

Duplicate behavior: a consumer that receives the same `event_id` twice applies the first and ignores the
second. Out-of-order behavior: a consumer that receives an older ticket version does not overwrite a
newer state and records the event for review. Unknown events are ignored with an audit record.

### 7.5 Consumed Events

| Event | Source | Reaction |
|---|---|---|
| `evt.mdm.customer.updated` | MDM | Refresh the customer view; flag open tickets whose snapshot is stale. |
| `evt.mdm.contact.updated` | MDM | Refresh the contact, consent, and language; re-evaluate pending surveys. |
| `evt.mdm.customer.merged` | MDM | Re-point the local customer reference and the open tickets; audit the change. |
| `evt.crm.interaction.logged` | CRM | Attach the interaction context to the open ticket when it concerns the same customer. |
| `evt.acr.warranty.registered` | ACR | Re-evaluate entitlement for open tickets with the same serial number. |
| `evt.acr.contract.updated` | ACR | Re-evaluate coverage and the response multiplier for affected open tickets. |
| `evt.acr.credit.status_changed` | ACR | Re-check chargeable approvals; a hold blocks new chargeable work. |
| `evt.sal.return.approved` | SAL | Mark the return request `ACCEPTED` and record the SAL reference. |
| `evt.sal.return.rejected` | SAL | Mark the return request `REJECTED`, record the reason, and notify the customer. |
| `evt.doc.document.stored` | DOC | Link the stored document to the attachment and clear the local-store marker. |

Duplicate behavior: a consumed event with the same event ID is ignored. Out-of-order behavior: an event
older than the current object version is recorded as out-of-order and does not regress the object.
Unknown events are ignored and audited; they never create a ticket or change a status.

### 7.6 General Ledger Posting Contract

**HLP posts no journal entries.** It owns no ledger account, posting template, accounting period, or
reconciliation balance. A support ticket, an SLA breach, a goodwill decision, a chargeable
authorization, a return request, and a satisfaction survey have **no accounting consequence in HLP**.
If a consumer asks HLP for a journal, the answer is always "not owned".

**SAL and ACR handoff.** ACR owns the warranty registration, the service contract, the credit standing,
and the customer receivable. HLP reads those records through EXT-HLP-ACR-01 and stores an
`EntitlementDecision` snapshot. HLP never writes a warranty, contract, credit limit, open item, or
receivable.

SAL owns the return authorization, repair order, replacement order, credit note, and any stock movement.
HLP sends a `ReturnRequest` through EXT-HLP-SAL-01 and records the SAL reference and outcome. HLP never
creates a stock movement, an invoice, a credit note, or a journal. When SAL accepts a return or credit,
SAL and ACR perform the commercial and accounting processing; HLP only reflects the reference on the
ticket.

Chargeable service authorization in HLP is an **operational approval to proceed**, not a receivable. The
estimated amount and currency are recorded for approval and reporting; invoicing and revenue belong to
SAL and ACR, and any resulting journal belongs to GNL. HLP creates no payroll, no stock, and no
accounting entry.

### 7.7 Standalone and Degraded Modes

| Missing peer | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| MDM | Manual customer, contact, and installed-product import; unknown customer rejected. | Master-data snapshot and freshness marker. | Allowed for a single tenant; visibly flagged. |
| ACR | Manual warranty, contract, and credit register; entitlement `UNVERIFIED` until evidence is entered; chargeable work blocked without evidence. | Manual register entry, approver, and decision snapshot. | Allowed; chargeable work requires manual credit clearance. |
| CRM | No interaction or account context; ticket and escalation proceed. | Ticket and escalation evidence. | Allowed; context is advisory. |
| SAL | Manual return, repair, replacement, and credit decision register. | Request, manual reference, and outcome. | Allowed; no stock or invoice effect in HLP. |
| DOC | Local attachment store with metadata, hash, classification, and retention. | Attachment metadata and content reference. | Allowed; the local store is flagged and migration to DOC is queued. |

A degraded mode is visible on every affected ticket, entitlement decision, attachment, and return
request. HLP never presents a manual entry as an ACR, SAL, CRM, DOC, or MDM record. When a peer returns,
queued events and manual records are reconciled without creating duplicates.

### 7.8 Contract Test Scenarios

1. **Required customer view:** An active customer and contact are accepted; an inactive customer is
   rejected with HLP-E-002.
2. **Duplicate capture:** The same channel source reference within 72 hours is rejected with HLP-E-004.
3. **SLA calendar:** A 240-minute target starting Friday 16:00 on a 09:00-17:00 calendar is due Monday
   12:00.
4. **SLA pause:** A pause from Friday 16:30 to Monday 09:30 moves the due time to Monday 13:00.
5. **Response breach:** A first customer-visible response at 130 minutes against a 120-minute target is
   `BREACHED`; an internal note at 60 minutes does not stop the clock.
6. **Escalation:** At 80%, 100%, and 150% of a 480-minute target, levels 1, 2, and 3 are raised once
   each, and an unacknowledged level 1 raises level 2.
7. **Entitlement:** A contract with 33.50 remaining hours returns `ENTITLED_CONTRACT`; an expired
   warranty beyond grace returns `EXPIRED`.
8. **Credit hold:** A chargeable request for a customer on credit hold is blocked with HLP-E-021 while a
   warranty repair proceeds.
9. **Merge:** A duplicate merged into a canonical ticket preserves messages and the earliest response.
10. **Reopen:** A ticket closed three days ago reopens with a new 240-minute resolution clock; a ticket
    closed 20 days ago is rejected with HLP-E-024.
11. **Survey:** The first survey for a resolution cycle is sent; a second is rejected with HLP-E-026;
    five scores 5, 4, 4, 3, 2 produce CSAT 3.60 and top-two-box 60.00%.
12. **Return handoff:** SAL accepts a replacement request and returns a reference; a rejection records
    HLP-E-030 and creates no stock movement.

---
## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| HLP-RPT-001 | Ticket register | Ticket | Period, queue, status, priority, channel | Ticket number, customer, category, owner, created, resolved, closed, entitlement, status | Reconciles the ticket count to the ticket-created audit events. |
| HLP-RPT-002 | Backlog and aging | Ticket open at as-of date | As-of date, queue, priority, owner | Ticket, age, age bucket, paused days, next action, resolution due, breach risk | Reconciles open tickets to the backlog balance. |
| HLP-RPT-003 | SLA compliance | Clock | Period, queue, target type, priority | Eligible clocks, met, breached, attainment %, breach minutes | Proves attainment equals met divided by eligible clocks. |
| HLP-RPT-004 | Response and resolution performance | Queue × period | Period, queue, priority | Mean first response, mean resolution, 90th percentile, met, breached | Reconciles performance to the clocks and excludes cancelled clocks. |
| HLP-RPT-005 | Agent and queue workload | Agent × day | Date, queue, team | Open at start, new, assigned, closed, overdue, paused, utilisation | Balances assignment and shows the workload cap. |
| HLP-RPT-006 | Escalation register | Escalation event | Period, level, queue | Ticket, trigger, level, notified role, acknowledged, age, outcome | Proves every breach has an escalation decision. |
| HLP-RPT-007 | Entitlement and warranty usage | Entitlement decision | Period, source, coverage status | Ticket, customer, product, serial, coverage, remaining units, override, approver | Reconciles decisions to contract consumption and goodwill approvals. |
| HLP-RPT-008 | Chargeable service and return status | Return request | Period, status, request type | Ticket, amount, currency, approval, credit status, SAL reference, age | Reconciles submitted requests to SAL decisions. |
| HLP-RPT-009 | Knowledge usage and feedback | Article × period | Period, audience, product | Article, version, links, helpful, not helpful, review due, status | Proves article use and review compliance. |
| HLP-RPT-010 | Satisfaction and CSAT | Survey | Period, queue, contact | Sent, responded, expired, suppressed, CSAT, top-two-box, low-score reviews | Reconciles sent surveys to responses and exclusions. |
| HLP-RPT-011 | Reopen, merge, and link audit | Lifecycle event | Period, queue, event type | Ticket, related ticket, actor, reason, count, prior cycle | Proves lifecycle integrity and merge traceability. |
| HLP-RPT-012 | Retention and evidence index | Record | Period, object type, retention status | Object, retention until, legal hold, anonymized, evidence hash, last action | Proves retention, hold, and anonymization compliance. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and shows the period, the time zone, and the policy or
   calendar version used.
2. A closed support period is frozen for reporting; a late change is reported as an adjustment and does
   not silently change the closed figure.
3. An SLA report counts only clocks that were eligible in the period; cancelled and duplicate records
   are excluded, a merged duplicate's clocks are attributed to the canonical ticket, and exclusions are
   disclosed in a footnote count.
4. A survey report excludes suppressed and expired surveys from CSAT and top-two-box but shows their
   counts separately. A survey on a merged duplicate is attributed to the canonical ticket; if both
   tickets have a survey for the same cycle, only the canonical survey is used and the duplicate is
   disclosed.
5. A report that cannot reconcile its total raises HLP-E-035 and is marked "not final"; it is never
   presented as a reconciled figure.

### 8.2 Report Purpose, Totals, and Recipients

| ID | Business question | Totals and subtotals | Drill-down target | Typical recipients |
|---|---|---|---|---|
| HLP-RPT-001 | How many tickets were captured, and in what state? | Total by status, queue, priority, and channel. | Ticket | Support Team Lead, Service Manager |
| HLP-RPT-002 | How old is the open backlog and where is it stuck? | Total open, total overdue, subtotal by age bucket and owner. | Ticket | Support Team Lead |
| HLP-RPT-003 | Are response and resolution targets being met? | Eligible, met, breached, attainment %, breach minutes. | SLA clock | Service Manager, Customer Account Manager |
| HLP-RPT-004 | How fast are we responding and resolving? | Mean and 90th percentile by queue and priority. | SLA clock | Service Manager |
| HLP-RPT-005 | Who is overloaded or underused? | Open, new, closed, overdue, and utilisation by agent and queue. | Agent workload detail | Support Team Lead |
| HLP-RPT-006 | Are escalations acknowledged and closed? | Total by level, acknowledgement rate, average age. | Escalation event | Service Manager |
| HLP-RPT-007 | What coverage is being granted and consumed? | Total by coverage status, overrides, remaining units. | Entitlement decision | Service Manager, Finance Credit Controller |
| HLP-RPT-008 | Where are returns and credits stuck? | Submitted, accepted, rejected, completed, amount by status. | Return request | Service Manager, SAL liaison |
| HLP-RPT-009 | Is knowledge being used and is it effective? | Links, helpful, not useful, articles due for review. | Knowledge article | Knowledge Manager |
| HLP-RPT-010 | How satisfied are customers? | Sent, responded, expired, suppressed, CSAT, top-two-box. | Survey response | Service Manager, Quality Reviewer |
| HLP-RPT-011 | Are reopen, merge, and link controls followed? | Total by event type, actor, and reason. | Ticket lifecycle event | Internal Auditor |
| HLP-RPT-012 | Are retention, hold, and anonymization controls working? | Total held, anonymized, due, and overdue. | Retained record | Data Protection Officer, Internal Auditor |

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Ticket resolution | Support Agent | Support Team Lead (quality sample) | Support Agent | Internal Auditor |
| Entitlement override | Support Agent | Service Manager within limit | Support Agent | Internal Auditor |
| Chargeable service | Support Agent | Support Team Lead below threshold; Service Manager and Finance Credit Controller above | Support Agent | Internal Auditor |
| Cross-customer merge | Support Team Lead | Service Manager and Customer Account Manager | Support Team Lead | Internal Auditor |
| Knowledge publication | Author | Knowledge Manager or independent reviewer | Knowledge Manager | Internal Auditor |
| Manual survey suppression of a consented contact | Support Agent | Support Team Lead | Support Team Lead | Internal Auditor |
| Retention deletion or anonymization | Support Administrator | Data Protection Officer | Support Administrator | Internal Auditor |
| SLA policy change | Support Administrator | Service Manager | Support Administrator | Internal Auditor |
| Return or credit request | Support Agent | Service Manager above the chargeable threshold | Support Agent | Internal Auditor |

No actor may approve their own resolution, entitlement override, chargeable authorization, knowledge
article, quality review, or retention action. The resolving agent may not review a low satisfaction
score for their own ticket. The author of a knowledge article may not be its approver.

### 9.2 Approval Matrix

| Item | Support Team Lead | Service Manager | Customer Account Manager | Finance Credit Controller | Knowledge Manager | Data Protection Officer |
|---|---|---|---|---|---|---|
| Chargeable service at or below the threshold | Required | Advisory | Not required | Advisory | Not required | Not required |
| Chargeable service above the threshold | Advisory | Required | Advisory | Required | Not required | Not required |
| Entitlement override at or below the limit | Advisory | Required | Advisory | Not required | Not required | Not required |
| Entitlement override above the limit | Not required | Required | Required | Advisory | Not required | Not required |
| Cross-customer merge | Advisory | Required | Required | Not required | Not required | Not required |
| Knowledge publication | Not required | Not required | Not required | Not required | Required | Not required |
| Manual survey suppression of a consented contact | Required | Advisory | Not required | Not required | Not required | Advisory |
| Retention deletion or anonymization | Not required | Advisory | Not required | Not required | Not required | Required |
| SLA policy change | Advisory | Required | Not required | Not required | Not required | Not required |

Delegation is allowed only for a named deputy with the same role and for a stated period; the delegate
and the original approver are both recorded. An approval is invalid when the approver is the requester,
the resolver, or the author of the item under approval.

### 9.3 Audit Trail

Every capture, classification, priority change, assignment, routing decision, SLA start, pause, resume,
stop, breach, escalation, entitlement decision, override, chargeable approval, message, attachment,
merge, link, reopen, closure, knowledge publication, survey issuance, survey response, suppression,
return request, retention action, and configuration change records the tenant, object, actor role, actor
reference, timestamp, prior state, new state, reason where required, and evidence hash.

The trail is append-only. A `TicketMessage`, an `EntitlementDecision`, an `SlaClock` stop, a survey
response, and a `TicketAuditEvent` are immutable after commit; a correction creates a linked record.
The audit trail is available to the Internal Auditor and the Data Protection Officer under the
configured access rules and is never edited by a support role. The actor reference in the trail is a
role-scoped pseudonymous reference, not a personal name, so the trail remains immutable when personal
data is anonymized at retention end.

### 9.4 Reconciliation and Period Controls

1. **Ticket balance:** open at period start + created + reopened − closed − cancelled − merged = open at
   period end, counting lifecycle events (a reopen and a second closure each count once). A variance is
   investigated before the report is final.
2. **SLA clocks:** eligible clocks = met + breached; for each clock, due time = start + target + recorded
   pauses. A clock that fails the equation is quarantined for review.
3. **Surveys:** sent = responded + expired + still open; suppressed and not-sent surveys are reported
   separately. Responded surveys equal the CSAT denominator.
4. **Entitlement:** current decisions + superseded decisions = all decisions; covered work records its
   consumed units once for reconciliation, ACR remains the balance owner, and goodwill approvals never
   carry a chargeable amount.
5. **Returns:** submitted = accepted + rejected + still open; completed requests have a SAL reference.
6. **Support reporting period:** HLP closes a monthly operational reporting period. Closing freezes the
   report extract; a late ticket or survey change is reported as an adjustment in the next period.
   HLP has no accounting period and does not participate in the GNL close.
7. **Retention review:** the Data Protection Officer reviews retention, legal holds, and anonymization
   quarterly; an open hold blocks deletion and is reported.

### 9.5 Compliance and Retention

| Record | Default retention | Legal hold | Notes |
|---|---|---|---|
| Ticket and ticket messages | 7 years after closure | Yes | The ticket number, dates, category, SLA outcome, and audit trail survive anonymization. |
| Ticket attachments and evidence | 7 years after closure | Yes | Content follows DOC retention; HLP keeps metadata, classification, and hash. |
| Entitlement decision and coverage evidence | 7 years after the decision | Yes | Includes the source, approver, and reason for an override. |
| Satisfaction survey and comment | 3 years after the response or expiry | Yes | Personal data is minimized; aggregate CSAT is retained. |
| Knowledge article and versions | 5 years after retirement | Yes | A version cited by a ticket is retained with the ticket. |
| Return request and SAL outcome | 7 years after completion | Yes | HLP holds the request and reference, not the stock or invoice. |
| Ticket audit event | 10 years | Yes | Append-only; available for reconstruction. |
| Legal hold register | Life of the hold plus 7 years | Not applicable | Holds override deletion and are themselves audited. |

Retention periods are configuration. A jurisdiction may require a longer period; the longer period
applies and is recorded with the jurisdiction and effective date. Personal data is minimized at
collection, masked in broad reports, and anonymized at the end of retention; the audit trail keeps the
role and the pseudonymous actor reference rather than a personal name. The Data Protection Officer
approves the retention policy, survey consent, cross-border access, and any exception.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|
| HLP-CFG-001 | Default queue | string(40) | `SERVICE` | Tenant | Fallback queue when no routing rule matches. | Immediate |
| HLP-CFG-002 | Default priority | enum | `P3` | Tenant | Priority when impact and urgency are not yet classified. | Immediate |
| HLP-CFG-003 | Default severity | enum | `S3` | Tenant | Severity when no technical impact is recorded. | Immediate |
| HLP-CFG-004 | Default category | string(40) | `GENERAL` | Tenant | Initial category for a captured ticket when the channel does not supply one; triage must confirm it. | Immediate |
| HLP-CFG-005 | Auto-assignment enabled | bool | `true` | Tenant | Whether routing assigns an owner automatically. | Immediate |
| HLP-CFG-006 | Maximum open tickets per agent | integer | `20` | Queue | Assignment cap and workload warning. | Immediate |
| HLP-CFG-007 | Duplicate detection window | hours | `72` | Tenant | Window for source-reference and subject duplicate detection. | Immediate |
| HLP-CFG-008 | Cross-customer merge approval | bool | `true` | Tenant | Whether merging different customers requires approval. | Immediate |
| HLP-CFG-009 | Default response target | minutes | `240` | Tenant | Response target when a policy does not override it. | Effective-dated |
| HLP-CFG-010 | Default resolution target | minutes | `1440` | Tenant | Resolution target when a policy does not override it. | Effective-dated |
| HLP-CFG-011 | Default business calendar | reference | `CAL-STD` | Tenant | Calendar used when a queue has no explicit calendar. | Effective-dated |
| HLP-CFG-012 | SLAs pause statuses | list | `PENDING_CUSTOMER, PENDING_THIRD_PARTY, ON_HOLD` | Tenant | Statuses that pause the resolution clock. | Effective-dated |
| HLP-CFG-013 | Maximum pause days | days | `30` | Tenant | A longer pause is flagged for review. | Immediate |
| HLP-CFG-014 | Breach warning threshold | percent | `80.00` | Tenant | Warning before the due time; does not change the clock state. | Immediate |
| HLP-CFG-015 | Escalation level 1 threshold | percent | `80.00` | Tenant | Level 1 escalation trigger. | Effective-dated |
| HLP-CFG-016 | Escalation level 2 threshold | percent | `100.00` | Tenant | Level 2 escalation trigger. | Effective-dated |
| HLP-CFG-017 | Escalation level 3 threshold | percent | `150.00` | Tenant | Level 3 escalation trigger. | Effective-dated |
| HLP-CFG-018 | Critical priority response minutes | minutes | `30` | Tenant | Level 1 escalation when a `P1` ticket has no response. | Effective-dated |
| HLP-CFG-019 | Reopen window | days | `14` | Tenant | Period after resolution or closure in which a reopen is allowed. | Effective-dated |
| HLP-CFG-020 | Reopen resolution target | minutes | `240` | Tenant | Resolution target for the reopen cycle. | Effective-dated |
| HLP-CFG-021 | Auto-close inactive days | days | `7` | Tenant | Inactivity after which a resolved ticket closes automatically. | Immediate |
| HLP-CFG-022 | Warranty grace days | days | `30` | Country | Days after warranty end still treated as covered. | Effective-dated |
| HLP-CFG-023 | Entitlement override limit | money | `500.00 AED` | Tenant | Maximum goodwill amount a service manager may approve. | Effective-dated |
| HLP-CFG-024 | Chargeable approval threshold | money | `1000.00 AED` | Tenant | Amount at or above which service manager and credit approval are required. | Effective-dated |
| HLP-CFG-025 | Survey response window | days | `14` | Tenant | Period in which a survey response is accepted. | Effective-dated |
| HLP-CFG-026 | Low CSAT threshold | integer | `3` | Tenant | Score at or below which a quality review opens. | Effective-dated |
| HLP-CFG-027 | Knowledge review interval | months | `12` | Tenant | Period before a published article must be reviewed again. | Effective-dated |
| HLP-CFG-028 | Ticket retention | years | `7` | Country | Period before ticket personal data is anonymized. | Effective-dated |
| HLP-CFG-029 | Survey retention | years | `3` | Country | Period before survey data is anonymized. | Effective-dated |
| HLP-CFG-030 | Audit retention | years | `10` | Tenant | Period for the append-only audit trail. | Effective-dated |

A configuration change is approved by the Service Manager or by the role accountable for the parameter
under §9, is effective-dated, and is cited in the ticket, clock, decision, or report that it affects. A
change never rewrites a historical calculation.

---
## 11. Edge Cases and Error Handling

1. **A customer replies after closure.** If the ticket is inside the reopen window, it reopens with a new
   resolution cycle. If the window has expired, a new ticket is created and linked as `RELATED`; the
   closed ticket is not edited.
2. **Two contacts raise the same issue.** The duplicate is detected within the window and merged into the
   canonical ticket; both contacts remain visible in the message history.
3. **A pause crosses a holiday.** The holiday contributes no business minutes to either the active or
   the paused total, and the due time moves to the next working interval.
4. **A priority is reduced after a breach.** The breach record and excess minutes remain; the
   recalculated target applies only to future work on the current clock.
5. **A warranty expires during a repair.** The coverage in force when the decision was made governs the
   ticket; a later extension or renewal creates a superseding decision for future work.
6. **Contract hours run out mid-ticket.** The covered portion proceeds under the contract and the
   remainder requires a chargeable authorization before it starts.
7. **ACR is unavailable at month end.** The manual register is used, the decision is marked manually
   sourced, and chargeable work stays blocked until the evidence is verified.
8. **A knowledge article is retired while linked.** The historical link keeps the version used; the
   article is no longer suggested for new tickets.
9. **A survey arrives after the window.** It is rejected with HLP-E-027; the customer's feedback is
   recorded as a new support request and linked to the closed ticket.
10. **A customer disputes a survey score.** The score is not edited; a quality review records the
    dispute, the evidence, and the outcome as a new comment on the review.
11. **A merged ticket had a pending survey.** If the canonical ticket has no survey for the cycle, the
    duplicate survey is kept and included in the canonical reporting view; otherwise it is suppressed
    with reason `merged`.
12. **A ticket is reopened after a survey response.** A new resolution cycle is created and may issue a
    new survey; the prior response remains attached to the prior cycle.
13. **An agent leaves the team.** Open tickets are reassigned with a reason and the prior owner remains in
    the audit trail.
14. **A legal hold is placed during retention review.** Deletion and anonymization are blocked with
    HLP-E-032, the hold reference is recorded, and the review outcome is retained.
15. **An attachment is suspected malicious.** The attachment is `WITHHELD`, its content is not served,
    the uploader and hash are retained, and the security procedure is recorded outside this module.
16. **A tenant has queues in different time zones.** Each queue uses its calendar time zone; the ticket
    records the calendar version and the due time in the queue zone.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. MDM is the master of customer, contact, and installed-product data; HLP stores a local view and a
   decision snapshot.
2. ACR is the master of warranty, service-contract, and credit-standing data; HLP never writes those
   records.
3. SAL is the master of return authorization, repair, replacement, credit notes, and stock movement;
   HLP records the request and the outcome reference.
4. DOC is the master of document content and storage retention; HLP owns attachment metadata and
   classification.
5. CRM is the master of interactions and account context; HLP publishes service outcomes but does not
   write CRM records.
6. HLP posts no journal, creates no stock movement, and calculates no payroll.
7. Service-level targets, warranty terms, and chargeable thresholds are business policy configured by
   the tenant and approved under §9.2; they are not legal advice.
8. One satisfaction survey is issued per ticket and resolution cycle; a reopen creates a new cycle.
9. A business calendar is maintained per queue time zone and is versioned when a holiday or working
   pattern changes.
10. Reported CSAT is based on valid responses only; expired and suppressed surveys are disclosed
    separately.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| HLP-OQ-001 | Should the response clock pause while waiting for the customer, or only the resolution clock? | Attainment comparability and fairness to the agent. | Keep the response clock running; pause only the resolution clock, as stated in HLP-BR-021 and HLP-BR-023. |
| HLP-OQ-002 | On reopen, should the original resolution target be restored, a new full target apply, or a shorter reopen target apply? | Reopen performance and customer expectation. | Use the configured 240-minute reopen target; review after two quarters of data. |
| HLP-OQ-003 | Who may approve a manual warranty or contract entry when ACR is absent? | Entitlement integrity in standalone mode. | Require Service Manager plus Finance Credit Controller for chargeable work; document in the manual register. |
| HLP-OQ-004 | Should a credit hold block warranty service when the repair creates a chargeable add-on? | Customer experience versus credit risk. | Warranty work proceeds; only the chargeable add-on is blocked, subject to the credit controller's decision. |
| HLP-OQ-005 | May tickets for related legal entities be merged across customer records? | Duplicate handling in group accounts. | Allow only with Service Manager and Customer Account Manager approval; retain both customer snapshots. |
| HLP-OQ-006 | Should survey responses be anonymous to the resolving agent? | Coaching value versus candour. | Default to anonymous to the agent and identified to the Quality Reviewer; configure per tenant. |
| HLP-OQ-007 | Must a customer-visible knowledge article be localized before publication? | Customer reach and review effort. | Publish per approved language; do not machine-publish an unreviewed translation. |
| HLP-OQ-008 | What retention period applies to support records in each jurisdiction? | Privacy compliance and storage cost. | Set the country retention parameter with the Data Protection Officer; never shorten below the contractual period. |
| HLP-OQ-009 | Who owns the rate card used to estimate a chargeable service amount? | Chargeable approval and customer expectation. | SAL owns the price; HLP records the estimate supplied at approval and does not calculate a price. |
| HLP-OQ-010 | Is customer confirmation required before a ticket closes, or is silence after the notice sufficient? | Closure speed and reopen volume. | Allow auto-close after the configured notice; keep the reopen path available. |
| HLP-OQ-011 | How should after-hours escalation reach an on-call manager? | Critical-incident response. | Use the escalation role and the on-call roster; record the notification and acknowledgement in HLP. |
| HLP-OQ-012 | Should a merged duplicate's response count toward the canonical first response? | Response attainment fairness. | Yes, when it is earlier and customer-visible; the canonical clock uses the earliest response, as in HLP-ALG-006. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Helpdesk documentation, Odoo 18.0 | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/services/helpdesk.html | Ticket, team, and support concepts | 2026-12-09 |
| S2 | Service level agreements (SLA), Odoo 18.0 | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/services/helpdesk/overview/sla.html | SLA policy, target, and deadline concepts | 2026-12-09 |
| S3 | Receiving tickets, Odoo 18.0 | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/services/helpdesk/overview/receiving_tickets.html | Multichannel intake and ticket creation concepts | 2026-12-09 |
| S4 | Support Issues, ERPNext documentation | Frappe Technologies | https://docs.frappe.io/erpnext/support-issues | Ticket status, response time, and resolution time concepts | 2026-12-09 |
| S5 | Service Level Agreement, ERPNext documentation | Frappe Technologies | https://docs.frappe.io/erpnext/service-level-agreement | SLA and support-priority concepts | 2026-12-09 |
| S6 | About SLA policies and how they work | Zendesk | https://support.zendesk.com/hc/en-us/articles/5600997516058-About-SLA-policies-and-how-they-work | Policy conditions, targets, and business-hours concepts | 2026-12-09 |
| S7 | Create and edit an SLA, Jira Service Management Cloud | Atlassian | https://support.atlassian.com/jira-service-management-cloud/docs/create-an-sla/ | SLA goals, conditions, and time-metric concepts | 2026-12-09 |
| S8 | ITIL service management best practice | Axelos | https://www.axelos.com/certifications/itil-service-management | Service lifecycle, escalation, and continual improvement concepts | 2026-12-09 |

No source code, repository, database schema, private API, or vendor internal design document was used.
The sources informed terminology and common service-management practice; the requirements are the
project's own business analysis.

### 13.2 Derivation Notes

1. **(S)** Public helpdesk documentation describes tickets, teams, channels, and service-level policies
   as separate but related concepts; HLP restates them as locally owned entities with explicit
   lifecycles. This informed HLP-FR-001 through HLP-FR-013 and HLP-FR-020 through HLP-FR-025.
2. **(S)** Public SLA documentation distinguishes response and resolution targets and measures them
   against business hours or calendar time. HLP makes the calendar, pause, and attainment rules explicit
   in HLP-CALC-001 through HLP-CALC-004.
3. **(S)** Public support documentation describes an issue status moving from open to replied and
   resolved, and tracks response and resolution time. HLP formalizes the lifecycle in §2.4.1 and adds
   merge, reopen, hold, and cancellation states.
4. **(D)** The priority and severity split is the project's own design: priority expresses commercial
   urgency, severity expresses technical impact, and neither silently overrides the other.
5. **(D)** The entitlement order (contract, warranty, goodwill, chargeable) is derived from common
   service-contract practice and the ownership boundary that places the warranty and contract in ACR.
6. **(D)** The return and credit handoff is deliberately thin: HLP requests, SAL decides, and HLP records
   the reference. This keeps stock and accounting effects out of the support module.
7. **(D)** The survey and quality-review design separates CSAT measurement from performance management:
   the resolving agent never reviews their own low score, and scores are never edited.
8. **(D)** The degraded-mode design assumes a standalone implementation must still accept tickets,
   determine coverage from a manual register, store attachments locally, and record manual SAL outcomes.
9. **(D)** No vendor source code, repository, database schema, or internal design was used. The model is
   derived from public documentation, public service-management guidance, and first-principles support
   analysis.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| HLP-FR-001 | Capture a support ticket | Must | 3.1 |
| HLP-FR-002 | Record the channel, requester, and consent | Must | 3.1 |
| HLP-FR-003 | Classify a ticket | Must | 3.1 |
| HLP-FR-004 | Assign priority and severity | Must | 3.1 |
| HLP-FR-005 | Link the customer, contact, and installed product | Must | 3.1 |
| HLP-FR-006 | Detect and merge duplicate tickets | Should | 3.1 |
| HLP-FR-007 | Link related tickets | Should | 3.1 |
| HLP-FR-008 | Register attachments and evidence | Must | 3.1 |
| HLP-FR-009 | Define queues and routing rules | Must | 3.2 |
| HLP-FR-010 | Route a ticket | Must | 3.2 |
| HLP-FR-011 | Assign an owner | Must | 3.2 |
| HLP-FR-012 | Maintain an escalation matrix | Must | 3.2 |
| HLP-FR-013 | Escalate a ticket | Must | 3.2 |
| HLP-FR-014 | Determine entitlement | Must | 3.3 |
| HLP-FR-015 | Validate warranty coverage | Must | 3.3 |
| HLP-FR-016 | Validate service-contract coverage | Must | 3.3 |
| HLP-FR-017 | Handle an entitlement exception or goodwill | Should | 3.3 |
| HLP-FR-018 | Check credit standing for chargeable service | Should | 3.3 |
| HLP-FR-019 | Approve chargeable service | Must | 3.3 |
| HLP-FR-020 | Define an SLA policy | Must | 3.4 |
| HLP-FR-021 | Set response and resolution targets | Must | 3.4 |
| HLP-FR-022 | Apply the business calendar | Must | 3.4 |
| HLP-FR-023 | Pause and resume SLA clocks | Must | 3.4 |
| HLP-FR-024 | Detect and record an SLA breach | Must | 3.4 |
| HLP-FR-025 | Recalculate service levels after a priority change | Should | 3.4 |
| HLP-FR-026 | Manage the ticket status lifecycle | Must | 3.5 |
| HLP-FR-027 | Record work notes and customer communication | Must | 3.5 |
| HLP-FR-028 | Resolve a ticket | Must | 3.5 |
| HLP-FR-029 | Close a ticket | Must | 3.5 |
| HLP-FR-030 | Auto-close an inactive resolved ticket | Could | 3.5 |
| HLP-FR-031 | Reopen a ticket | Must | 3.5 |
| HLP-FR-032 | Author a knowledge article | Must | 3.6 |
| HLP-FR-033 | Review and publish a knowledge article | Must | 3.6 |
| HLP-FR-034 | Link knowledge to a ticket | Must | 3.6 |
| HLP-FR-035 | Provide canned responses | Should | 3.6 |
| HLP-FR-036 | Issue a satisfaction survey | Must | 3.7 |
| HLP-FR-037 | Capture a survey response and CSAT | Must | 3.7 |
| HLP-FR-038 | Review low satisfaction | Should | 3.7 |
| HLP-FR-039 | Request a return or credit from SAL | Must | 3.8 |
| HLP-FR-040 | Consume customer and contact data | Must | 3.8 |
| HLP-FR-041 | Operate in standalone and degraded modes | Must | 3.8 |
| HLP-FR-042 | Publish ticket events and consume peer events | Must | 3.8 |
| HLP-FR-043 | Retain and audit ticket evidence | Must | 3.9 |
| HLP-FR-044 | Produce support reports | Must | 3.9 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Backlog** | Tickets that are open at a point in time and still require work or a customer response. |
| **Breach** | A clock whose consumed minutes exceed its target, or which stops after its due time. |
| **Business calendar** | The working days, hours, time zone, holidays, and exception days used to count service-level time. |
| **Canned response** | An approved, variable-bearing message template used for a consistent agent reply. |
| **Chargeable service** | Work not covered by warranty or contract and authorized before it starts. |
| **CSAT** | The arithmetic mean of valid satisfaction scores from 1 to 5, reported to two decimals. |
| **Due time** | The timestamp at which a response or resolution target elapses in the applicable calendar. |
| **Entitlement** | The determined right to service: contract, warranty, goodwill, chargeable, unverified, expired, or excluded. |
| **Escalation** | A recorded management action triggered by a service-level threshold, severity age, no response, or repeat reopen. |
| **Grace period** | Configured days after warranty end during which coverage is still honoured. |
| **Knowledge article** | A versioned, reviewed explanation or procedure for an internal or customer audience. |
| **Merge** | Consolidating a duplicate ticket into a canonical ticket while preserving its evidence. |
| **Pause** | A period in which the resolution clock does not accumulate business minutes. |
| **Priority** | The commercial urgency of a ticket, from `P1` to `P4`. |
| **Queue** | A work group with an owner role, calendar, default service level, and assignment mode. |
| **Reopen** | Returning a resolved or closed ticket to active work within the configured window. |
| **Resolution target** | The business minutes allowed from creation to resolution. |
| **Response target** | The business minutes allowed from creation to the first customer-visible response. |
| **Retention** | The configured period for keeping a record before anonymization or deletion, subject to legal hold. |
| **Chargeable authorization** | The recorded approval and customer consent that allow chargeable work to start; it is not an invoice. |
| **Return request** | A request to SAL for a return, repair, replacement, or credit. |
| **Quality review** | An independent review of a low satisfaction score, with root cause, corrective action, and outcome. |
| **Service contract** | A time-bounded ACR agreement with included hours, coverage, and a response multiplier. |
| **Severity** | The technical or operational impact of a fault, from `S1` to `S4`. |
| **SLA** | A service level agreement that defines response and resolution targets, calendar, and pause rules. |
| **SLA attainment** | The percentage of eligible clocks that were met in a period. |
| **SLA clock** | The recorded state of one target for one ticket, from start to met or breach. |
| **Ticket** | A single support request with its customer, classification, ownership, service level, and history. |
| **Top-two-box** | The percentage of survey responses scoring 4 or 5. |
| **Warranty** | A time-bounded product guarantee registered by ACR for a serial number. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create customers, contacts, provisional contacts, installed products, queues, and routing rules
      from the import stubs.
- [ ] Implement ticket capture, classification, priority and severity, and attachment metadata.
- [ ] Implement the business calendar, SLA policy, response and resolution clocks, pauses, and breach.
- [ ] Implement routing, assignment, workload limits, escalation matrices, and acknowledgements.
- [ ] Implement entitlement from the manual register, warranty grace, contract units, and goodwill.
- [ ] Implement chargeable approval, credit hold, and customer authorization.
- [ ] Implement the ticket lifecycle, messages, merge, link, reopen, and closure.
- [ ] Implement knowledge articles, independent review, publication, suggestion, and canned responses.
- [ ] Implement survey issuance, response, CSAT, top-two-box, and low-score quality review.
- [ ] Implement the SAL return request and the MDM, ACR, CRM, and DOC interface stubs.
- [ ] Implement retention, legal hold, anonymization, and the append-only audit trail.
- [ ] Implement the reports in §8 and the controls in §9.
- [ ] Recompute HLP-CALC-001 through HLP-CALC-006 and the worked examples in §5.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** Every HLP table uses `NUMERIC` for money, percentages, quantities, and
   service units, and integer minutes for durations. No `money`, `real`, `double precision`, `float4`,
   or `float8` is used for a business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Chargeable amounts, goodwill limits, response
   multipliers, contract hours, and CSAT values use exact decimal arithmetic. JSON payloads carry
   decimals as strings; binary floating point is prohibited.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
   Cross-tenant references are not permitted.
4. **Tenant-scoped natural keys.** Representative natural keys are `(tenant_id, ticket_number)`,
   `(tenant_id, queue_code)`, `(tenant_id, policy_code, version)`, `(tenant_id, article_code, version)`,
   and `(tenant_id, response_code, language)`.
5. **Immutability and evidence.** Messages, entitlement decisions, stopped clock evidence, survey
   responses, and audit events are immutable after commit; a correction creates a linked record. Audit
   hashes use the configured digest method.
6. **Dates and times.** Business dates are ISO 8601 Gregorian dates. Timestamps are stored with an offset
   and converted to the queue calendar's configured time zone for service-level counting.
7. **No accounting or stock effect.** HLP has no journal, account, posting period, stock movement, or
   payroll record. Chargeable authorization and return requests are operational records only.
8. **Global reference data.** ISO 4217 currency codes, ISO 3166 country codes, and IANA time-zone
   identifiers are global reference data. Tenant calendars, policies, queues, categories, surveys, and
   knowledge articles are tenant-scoped and carry `tenant_id`.
9. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, the calculations in §4.2 and §5, and the report reconciliation in §9.4. A failed
   reconciliation is a build failure, not a reporting variance.

---

*End of specification.*

