---
module_id: CRM
module_name: Customer Relationship Management
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [MDM, SAL]
  optional: [ACR, HLP, DOC, HRS]
provides_to: [SAL, ACR, HLP, DOC]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Customer Relationship Management — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial published specification of the Customer Relationship Management module (CRM): relationship accounts and contacts over the master-data golden record, leads and lead scoring, conversion, opportunities and pipeline, forecasting, activities, territories, quotation handoff, customer 360, campaigns, consent, duplicate merge, audit, and retention. |
| 1.0.0 | 2026-12-08 | ERP Functional Specs project | Internal scope and peer-boundary draft; superseded before publication. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Customer Relationship Management module (CRM) owns the **relationship layer** of the commercial
domain. It records who is interested in what the organization sells, how that interest is qualified,
which opportunity is being pursued, who owns the relationship, what has been promised and when, what
the customer has consented to, and how the relationship is progressing. It converts a qualified
opportunity into a request for a Sales and Order Management (SAL) quotation and tracks the outcome
back to the opportunity.

CRM is deliberately separated from the **master data** of the customer. Master Data Management (MDM)
owns the legal identity, registration data, addresses, tax registrations, payment terms, and the
contact record of a customer or prospect. CRM owns the **relationship extension**: the account owner,
segment, tier, hierarchy position, buying committee, relationship health, consent and channel
preferences, activities, opportunities, forecasts, and campaigns. CRM references the MDM golden
record; it never rewrites the legal identity.

CRM is also separated from **transaction and accounting** modules. SAL owns quotations, prices,
discounts, taxes, orders, and fulfilment. Accounts Receivable (ACR) owns credit limits, exposure,
invoices, dunning, and collections. Helpdesk (HLP) owns support tickets. Document Management (DOC)
owns stored documents. CRM reads a small, locally defined view of each and never writes their data.
**CRM posts no journal entries** and owns no ledger account, posting template, or accounting period.

The module is **privacy-aware by design**. A lead is a person or an organization that has not yet
become a customer, and much of the data is personal data. Consent, purpose limitation, channel
preferences, suppression, retention, and data-subject rights are first-class business controls, not
optional add-ons.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Every lead has an owner, a source, a score, and a next action | Every open lead has an owner, a source, a score grade, and at least one planned or completed activity. |
| Qualification is consistent and explainable | Every qualified lead records the need, authority, budget, timing, and fit evidence used. |
| The pipeline is trustworthy | Every open opportunity has a stage, a probability, an expected value, a close date, and a forecast category. |
| Conversion to a quotation is controlled and idempotent | Every conversion request has a stable key, a single SAL quotation, and a reconciliation result. |
| Forecasts are comparable over time | Every forecast period has a frozen snapshot per scope and a variance explanation. |
| Relationship records are not duplicated | Every duplicate candidate is reviewed, and every merge is approved, evidenced, and reversible. |
| Contact is lawful and respectful | Every marketing contact has a consent decision, a channel preference, and a suppression check. |
| The customer 360 view is complete and sourced | Every 360 view shows opportunities, activities, credit context, support context, and documents with source and freshness. |
| The module works before its peers exist | A standalone customer registry, a quotation-request file export, and fixture credit/support views allow independent acceptance. |

### 1.3 In Scope

1. **Relationship accounts.** The CRM extension of an MDM customer or prospect: owner, sales team,
   segment, tier, industry, region, relationship start, hierarchy, health, and status.
2. **Relationship contacts.** The CRM extension of an MDM contact: buying-committee role, influence,
   preferred channel and language, consent status, and last contact.
3. **Leads.** Capture from web, event, referral, campaign, partner, inbound call, outbound list, and
   import; source, campaign, owner, territory, contact channels, and status.
4. **Lead scoring.** Effective-dated scoring models with weighted criteria, score grades, hot/warm/cold
   thresholds, and model governance.
5. **Qualification and disqualification.** Need, authority, budget, timing, and fit evidence; reason
   codes; recycling; audit.
6. **Lead conversion.** Atomic creation or linking of the account, contact, and opportunity, with
   conversion evidence and duplicate protection.
7. **Opportunities and pipeline stages.** Stage definitions, entry and exit criteria, stage progression,
   probability, expected value, close date, win, loss, and abandonment.
8. **Pipeline forecasting.** Forecast categories, owner and team roll-up, submission, freezing,
   versioning, and variance analysis.
9. **Activities.** Calls, meetings, tasks, e-mails, visits, demonstrations, and follow-ups; scheduling,
   completion, outcomes, overdue escalation, and interaction logs.
10. **Territories and assignment.** Effective-dated territory rules, deterministic assignment, owner
    delegation, and reassignment evidence.
11. **Quotation handoff to SAL.** Opportunity context, requested lines, idempotent request, quotation
    and order status tracking, and reconciliation.
12. **Customer 360.** A sourced view of the relationship, commercial context, credit context, support
    context, and documents.
13. **Campaigns (basic).** Campaign definition, membership, responses, attribution, cost, and return.
14. **Consent and preferences.** Purpose- and channel-specific consent, lawful basis, evidence,
    withdrawal, objection, frequency caps, and suppression.
15. **Duplicate and merge handling.** Duplicate detection for leads, accounts, and contacts; review;
    field-level survivorship; merge evidence; restore.
16. **Audit, retention, and data-subject rights.** Append-only audit, retention and disposal, legal
    hold, and access, rectification, erasure, and objection requests.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Legal name, registration number, tax registration, addresses, and the canonical contact identity of a customer | Owned by MDM. CRM references the golden record and stores only the relationship extension. |
| Prices, price lists, discounts, taxes, quotation validity, order confirmation, delivery, and invoicing | Owned by SAL and the tax modules. CRM requests a quotation and reads the outcome. |
| Credit limits, credit exposure, credit holds, invoices, receipts, dunning, and collections | Owned by ACR. CRM reads an advisory credit view only. |
| Support tickets, service levels, knowledge articles, and customer support workflow | Owned by HLP. CRM reads a support-history view only. |
| Document storage, versioning, retention of the stored file, and e-signature evidence | Owned by DOC. CRM stores document references and metadata. |
| Supplier, procurement, inventory, manufacturing, payroll, and employee master data | Owned by other modules or outside the CRM domain. |
| Journal entries, account determination, accounting periods, and financial statements | Owned by General Ledger (GNL). CRM posts nothing. |
| Marketing automation execution, bulk e-mail delivery, journey orchestration, and advertising platforms | Execution channels are external. CRM owns campaign membership, consent, and attribution. |
| Sales compensation calculation and commission payment | Owned by SAL and Payroll (PYR). CRM does not calculate pay. |
| User-interface layout, database schema, API protocol, and infrastructure | Project-wide exclusion. CRM defines business objects, rules, events, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Sales Representative** | Captures and works leads, qualifies, creates and progresses opportunities, schedules and completes activities, requests quotations, and records wins and losses. |
| **Sales Manager** | Reviews pipeline, approves probability overrides and stage-gate exceptions, approves committed forecast entries, and reviews team forecasts. |
| **CRM Administrator** | Maintains pipelines, stages, scoring models, territories, assignment rules, campaign configuration, and retention settings. |
| **Marketing Manager** | Owns campaigns, membership, budget, responses, and campaign return. |
| **Data Steward** | Reviews duplicate candidates, prepares merge cases, and maintains relationship data quality. |
| **Data Protection Officer** | Approves consent notices, lawful-basis decisions, retention rules, suppression policy, and data-subject responses. |
| **Sales Operations Analyst** | Produces pipeline, forecast, conversion, campaign, and data-quality reports; reconciles CRM to SAL. |
| **Internal Auditor** | Samples qualification evidence, conversions, merges, consent decisions, forecasts, and retention actions. |
| **Customer** | Provides or withdraws consent, responds to contact, requests access, rectification, erasure, or objection, and accepts or rejects an offer through SAL. |
| **MDM Steward** | Owns the customer and contact golden record and resolves master-data conflicts raised by CRM. |
| **System Actor (SAL, ACR, HLP, DOC, HRS)** | Supplies or receives the interface data defined in §7 without human intervention. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **CRM** | The Customer Relationship Management module specified in this document. |
| **Relationship account** | The CRM-owned extension of an MDM customer or prospect; it holds ownership, segment, tier, hierarchy, health, and status. |
| **Relationship contact** | The CRM-owned buying-committee extension of an MDM contact. |
| **Lead** | An unqualified person or organization that may become a customer, captured with a source and at least one contact channel. |
| **Lead score** | A 0–100 value calculated from an effective-dated scoring model, used to prioritize leads. |
| **Score grade** | The band derived from the score: `HOT`, `WARM`, `COLD`, or `UNSCORED`. |
| **Qualification** | The recorded assessment of need, authority, budget, timing, and fit that permits conversion. |
| **Conversion** | The controlled act of turning a qualified lead into a relationship account, relationship contact, and opportunity, linking or creating the MDM records as needed. |
| **Opportunity** | A qualified revenue pursuit for an account, with a stage, probability, expected value, and close date. |
| **Pipeline** | The ordered set of stages through which an opportunity moves before it is won or lost. |
| **Stage gate** | The entry criteria that must be satisfied before an opportunity may enter a stage. |
| **Probability** | The percentage likelihood that an open opportunity will be won, defaulted from the stage or overridden with authority. |
| **Expected value** | The money amount the opportunity is expected to be worth if won, in the opportunity currency. |
| **Weighted value** | Expected value multiplied by probability, used for pipeline and forecast totals. |
| **Close date** | The business date on which the opportunity is expected to be won or lost. |
| **Forecast category** | The confidence band reported for an open opportunity: `PIPELINE`, `BEST_CASE`, `COMMITTED`, or `OMITTED`. |
| **Forecast snapshot** | A frozen, versioned roll-up of forecast categories and weighted values for a period and scope. |
| **Activity** | A planned or completed call, meeting, task, e-mail, visit, demonstration, or follow-up linked to one relationship record. |
| **Territory** | An effective-dated set of geographic, firmographic, or account rules that determines record ownership. |
| **Campaign** | A bounded marketing activity with a budget, a target segment, membership, responses, and attributed revenue. |
| **Consent** | A recorded, purpose- and channel-specific permission decision for a contact or lead, with a lawful basis and evidence. |
| **Suppression** | A durable instruction that a person or channel must not be contacted, derived from withdrawal, objection, or a do-not-contact decision. |
| **Duplicate candidate** | A pair of relationship records that a matching rule considers potentially the same entity. |
| **Merge case** | A reviewed, approved, and evidenced merge of two relationship records with field-level survivorship. |
| **Customer 360** | A sourced relationship view combining CRM records with credit, support, and document context from peer modules. |
| **Lead source** | The business origin of a lead, such as web, event, referral, campaign, partner, inbound call, outbound, or import. |
| **Data-subject request** | A request from a person to access, rectify, erase, receive, or object to the processing of their personal data. |
| **HRS** | The Human Resources System module that owns the sales employee record, manager hierarchy, sales team, and employment status used for assignment and escalation. |

---

## 2. Domain Model

### 2.1 Owned Entities

CRM owns relationship accounts, relationship contacts, leads, scoring models, opportunities, pipeline
stages, activities, territories, conversion requests, forecast snapshots, campaigns, campaign members,
consent records, duplicate candidates, merge cases, and data-subject requests. It does not own the
customer or contact golden record, prices, quotations, orders, invoices, credit decisions, support
tickets, stored documents, or journals.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key and every tenant-scoped unique key, foreign key, and index. Global reference
entities are listed in Appendix D. Every monetary, percentage, rate, quantity, and duration value is an
exact decimal equivalent to Java `BigDecimal`, stored as PostgreSQL `NUMERIC`; binary floating point is
not used.

#### 2.1.1 RelationshipAccount

```json
{
  "name": "RelationshipAccount",
  "description": "The CRM-owned relationship extension of an MDM customer or prospect; health is derived from opportunity momentum, overdue activities, support severity, and credit status, and is UNKNOWN until first assessed.",
  "identity": ["tenant_id", "account_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "account_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "account_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "partner_id", "type": "uuid", "required": false, "description": "MDM customer golden record; absent only while PROVISIONAL."},
    {"name": "account_name_snapshot", "type": "string(200)", "required": true, "description": "Name copied from MDM for display and evidence; never used to overwrite MDM."},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "sales_team_id", "type": "uuid", "required": false},
    {"name": "segment", "type": "enum(ENTERPRISE|MIDMARKET|SMB|GOVERNMENT|OTHER)", "required": true},
    {"name": "tier", "type": "enum(A|B|C|D)", "required": true},
    {"name": "industry_code", "type": "string(20)", "required": false},
    {"name": "region_code", "type": "string(20)", "required": false},
    {"name": "parent_account_id", "type": "ref(RelationshipAccount)", "required": false},
    {"name": "relationship_since", "type": "date", "required": false},
    {"name": "health", "type": "enum(GREEN|AMBER|RED|UNKNOWN)", "required": true},
    {"name": "health_assessed_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(PROVISIONAL|ACTIVE|DORMANT|INACTIVE|MERGED)", "required": true},
    {"name": "merged_into_id", "type": "ref(RelationshipAccount)", "required": false},
    {"name": "source", "type": "enum(LEAD_CONVERSION|MDM_SYNC|MANUAL|IMPORT|CAMPAIGN)", "required": true},
    {"name": "data_quality_score", "type": "decimal(5,2)", "required": true},
    {"name": "last_activity_at", "type": "datetime", "required": false},
    {"name": "version", "type": "integer", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "partner_id is unique within the tenant when present",
    "an ACTIVE, DORMANT, or INACTIVE account has a partner_id",
    "a MERGED account has merged_into_id and is not assignable",
    "parent_account_id is never the account itself and never creates a cycle",
    "data_quality_score is between 0.00 and 100.00",
    "health is UNKNOWN until the first assessment is recorded",
    "version increases by one for every applied change"
  ],
  "lifecycle": "CRM-SM-001"
}
```

#### 2.1.2 RelationshipContact

```json
{
  "name": "RelationshipContact",
  "description": "The CRM-owned buying-committee extension of an MDM contact.",
  "identity": ["tenant_id", "contact_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "contact_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "partner_id", "type": "uuid", "required": true},
    {"name": "mdm_contact_id", "type": "uuid", "required": false},
    {"name": "full_name_snapshot", "type": "string(160)", "required": true},
    {"name": "job_title_snapshot", "type": "string(120)", "required": false},
    {"name": "buying_role", "type": "enum(DECISION_MAKER|CHAMPION|INFLUENCER|BLOCKER|USER|TECHNICAL|FINANCE|EXECUTIVE|OTHER)", "required": true},
    {"name": "influence", "type": "enum(HIGH|MEDIUM|LOW)", "required": true},
    {"name": "preferred_channel", "type": "enum(EMAIL|PHONE|SMS|WHATSAPP|IN_PERSON|NONE)", "required": true},
    {"name": "preferred_language", "type": "string(10)", "required": false},
    {"name": "do_not_contact", "type": "bool", "required": true},
    {"name": "consent_status", "type": "enum(GRANTED|WITHDRAWN|PENDING|NOT_REQUIRED|UNKNOWN)", "required": true},
    {"name": "last_contacted_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE|MERGED)", "required": true},
    {"name": "merged_into_id", "type": "ref(RelationshipContact)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "one active CRM extension exists per MDM contact",
    "a MERGED contact has merged_into_id and is not selectable for a new activity",
    "do_not_contact blocks every outbound channel regardless of consent status",
    "consent_status is a summary of the current ConsentRecord and is never edited directly",
    "preferred_channel NONE is allowed only with do_not_contact true"
  ]
}
```

#### 2.1.3 Lead

```json
{
  "name": "Lead",
  "description": "An unqualified person or organization that may become a customer, with source, score, qualification, and conversion links.",
  "identity": ["tenant_id", "lead_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "lead_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "lead_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "company_name", "type": "string(200)", "required": false},
    {"name": "contact_name", "type": "string(160)", "required": true},
    {"name": "job_title", "type": "string(120)", "required": false},
    {"name": "email", "type": "string(254)", "required": false},
    {"name": "phone", "type": "string(40)", "required": false},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "source", "type": "enum(WEB|EVENT|REFERRAL|CAMPAIGN|PARTNER|INBOUND_CALL|OUTBOUND|IMPORT|OTHER)", "required": true},
    {"name": "campaign_id", "type": "ref(Campaign)", "required": false},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "territory_id", "type": "ref(Territory)", "required": false},
    {"name": "status", "type": "enum(NEW|WORKING|QUALIFIED|DISQUALIFIED|CONVERTED|RECYCLED)", "required": true},
    {"name": "score", "type": "integer", "required": true},
    {"name": "score_grade", "type": "enum(HOT|WARM|COLD|UNSCORED)", "required": true},
    {"name": "score_model_id", "type": "ref(LeadScoreModel)", "required": false},
    {"name": "qualification", "type": "object(need_confirmed, authority_confirmed, budget_confirmed, timing_confirmed, fit_score, evidence_ref)", "required": false},
    {"name": "product_interest", "type": "string(240)", "required": false},
    {"name": "estimated_value", "type": "money", "required": false},
    {"name": "target_close_date", "type": "date", "required": false},
    {"name": "disqualification_reason", "type": "enum(NO_NEED|NO_BUDGET|NO_AUTHORITY|BAD_TIMING|COMPETITOR|DUPLICATE|UNREACHABLE|OTHER)", "required": false},
    {"name": "consent_status", "type": "enum(GRANTED|WITHDRAWN|PENDING|NOT_REQUIRED|UNKNOWN)", "required": true},
    {"name": "first_response_at", "type": "datetime", "required": false},
    {"name": "converted_account_id", "type": "ref(RelationshipAccount)", "required": false},
    {"name": "converted_contact_id", "type": "ref(RelationshipContact)", "required": false},
    {"name": "converted_opportunity_id", "type": "ref(Opportunity)", "required": false},
    {"name": "conversion_id", "type": "ref(ConversionRequest)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "converted_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "at least one of email or phone is present",
    "score is between 0 and 100 and score_grade is derived from the active thresholds",
    "a QUALIFIED lead has need, authority, budget, and timing confirmed and fit_score at or above the configured minimum",
    "a DISQUALIFIED lead has a disqualification_reason",
    "a CONVERTED lead has conversion_id, converted_account_id, converted_contact_id, and converted_opportunity_id",
    "a CONVERTED lead had a positive estimated_value and a target_close_date at conversion",
    "a CONVERTED lead is immutable except for audit annotations"
  ],
  "lifecycle": "CRM-SM-002"
}
```

#### 2.1.4 LeadScoreModel

```json
{
  "name": "LeadScoreModel",
  "description": "An effective-dated, versioned set of weighted scoring criteria for a segment, region, or campaign population; criterion types are FIRMOGRAPHIC, ENGAGEMENT, FIT, AUTHORITY, BUDGET, and TIMING.",
  "identity": ["tenant_id", "model_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "model_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "model_code", "type": "string(40)", "required": true},
    {"name": "version", "type": "integer", "required": true},
    {"name": "scope", "type": "object(segment, region_code, source)", "required": false},
    {"name": "criteria", "type": "array(object(criterion_code, criterion_type, weight, rule))", "required": true, "min_items": 1},
    {"name": "hot_threshold", "type": "integer", "required": true},
    {"name": "warm_threshold", "type": "integer", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUPERSEDED|RETIRED)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "criterion weights sum to exactly 100.00",
    "0 <= warm_threshold < hot_threshold <= 100",
    "one ACTIVE model exists per scope and date",
    "an ACTIVE model has an approver and a content hash",
    "a SUPERSEDED model remains readable for score reconstruction"
  ]
}
```

#### 2.1.5 Opportunity

```json
{
  "name": "Opportunity",
  "description": "A qualified revenue pursuit for an account, with stage, probability, expected value, close date, forecast category, and outcome.",
  "identity": ["tenant_id", "opportunity_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "opportunity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "opportunity_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "name", "type": "string(200)", "required": true},
    {"name": "account_id", "type": "ref(RelationshipAccount)", "required": true},
    {"name": "primary_contact_id", "type": "ref(RelationshipContact)", "required": false},
    {"name": "stage_id", "type": "ref(PipelineStage)", "required": true},
    {"name": "stage_entered_at", "type": "datetime", "required": true},
    {"name": "probability", "type": "decimal(5,2)", "required": true},
    {"name": "expected_value", "type": "money", "required": true},
    {"name": "close_date", "type": "date", "required": true},
    {"name": "forecast_category", "type": "enum(PIPELINE|BEST_CASE|COMMITTED|OMITTED|WON|LOST)", "required": true},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "territory_id", "type": "ref(Territory)", "required": false},
    {"name": "campaign_id", "type": "ref(Campaign)", "required": false},
    {"name": "source", "type": "enum(LEAD_CONVERSION|ACCOUNT|CAMPAIGN|PARTNER|MANUAL|IMPORT)", "required": true},
    {"name": "status", "type": "enum(OPEN|WON|LOST|ABANDONED)", "required": true},
    {"name": "win_reason", "type": "string(240)", "required": false},
    {"name": "loss_reason", "type": "enum(PRICE|COMPETITOR|NO_BUDGET|NO_DECISION|TIMING|PRODUCT_FIT|RELATIONSHIP|OTHER)", "required": false},
    {"name": "competitor", "type": "string(160)", "required": false},
    {"name": "order_evidence_ref", "type": "string(120)", "required": false},
    {"name": "quotation_request_id", "type": "ref(ConversionRequest)", "required": false},
    {"name": "sal_quotation_id", "type": "uuid", "required": false},
    {"name": "sal_order_id", "type": "uuid", "required": false},
    {"name": "last_activity_at", "type": "datetime", "required": false},
    {"name": "version", "type": "integer", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "an OPEN opportunity has probability between 0.00 and 100.00",
    "expected_value.amount is positive and the currency never changes after the first quotation request",
    "close_date is not before the opportunity creation date",
    "a WON opportunity has sal_order_id or an approved order_evidence_ref, and forecast_category is WON",
    "a LOST opportunity has a loss_reason, and forecast_category is LOST",
    "a WON, LOST, or ABANDONED opportunity is immutable except for audit annotations"
  ],
  "lifecycle": "CRM-SM-003"
}
```

#### 2.1.6 PipelineStage

```json
{
  "name": "PipelineStage",
  "description": "A stage in a named sales pipeline, with sequence, default probability, forecast category, and entry and exit criteria.",
  "identity": ["tenant_id", "stage_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "stage_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pipeline_code", "type": "string(40)", "required": true},
    {"name": "stage_code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "sequence", "type": "integer", "required": true},
    {"name": "default_probability", "type": "decimal(5,2)", "required": true},
    {"name": "default_forecast_category", "type": "enum(PIPELINE|BEST_CASE|COMMITTED|OMITTED)", "required": true},
    {"name": "entry_criteria", "type": "array(string(240))", "required": false},
    {"name": "exit_criteria", "type": "array(string(240))", "required": false},
    {"name": "is_won", "type": "bool", "required": true},
    {"name": "is_lost", "type": "bool", "required": true},
    {"name": "status", "type": "enum(ACTIVE|RETIRED)", "required": true}
  ],
  "invariants": [
    "stage_code is unique within a pipeline",
    "sequence is unique within a pipeline",
    "exactly one won stage and one lost stage exist per pipeline",
    "default_probability is between 0.00 and 100.00",
    "a RETIRED stage accepts no new opportunity"
  ]
}
```

#### 2.1.7 Activity

```json
{
  "name": "Activity",
  "description": "A planned or completed call, meeting, task, e-mail, visit, demonstration, or follow-up linked to one relationship record.",
  "identity": ["tenant_id", "activity_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "activity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "activity_type", "type": "enum(CALL|MEETING|TASK|EMAIL|VISIT|DEMO|FOLLOW_UP)", "required": true},
    {"name": "subject", "type": "string(200)", "required": true},
    {"name": "related_object_type", "type": "enum(LEAD|OPPORTUNITY|ACCOUNT|CONTACT)", "required": true},
    {"name": "related_object_id", "type": "uuid", "required": true},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "due_at", "type": "datetime", "required": true},
    {"name": "duration_minutes", "type": "integer", "required": false},
    {"name": "status", "type": "enum(PLANNED|COMPLETED|CANCELLED|OVERDUE)", "required": true},
    {"name": "outcome", "type": "enum(CONNECTED|NO_ANSWER|LEFT_MESSAGE|MEETING_HELD|RESCHEDULED|NOT_INTERESTED|OTHER)", "required": false},
    {"name": "notes", "type": "string(2000)", "required": false},
    {"name": "attendees", "type": "array(uuid)", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false},
    {"name": "completed_at", "type": "datetime", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "a COMPLETED activity has an outcome and completed_at",
    "an activity has exactly one related object",
    "OVERDUE is derived when due_at is in the past and status is PLANNED",
    "a CANCELLED activity records a reason in notes",
    "an activity linked to a MERGED record is re-pointed to the survivor"
  ],
  "lifecycle": "CRM-SM-004"
}
```

#### 2.1.8 Territory

```json
{
  "name": "Territory",
  "description": "An effective-dated set of geographic, firmographic, or account rules that determines record ownership.",
  "identity": ["tenant_id", "territory_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "territory_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "territory_code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "priority", "type": "integer", "required": true},
    {"name": "rules", "type": "array(object(dimension, operator, values))", "required": true, "min_items": 1},
    {"name": "owner_pool", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|RETIRED)", "required": true}
  ],
  "invariants": [
    "territory_code is unique within the tenant",
    "priority is unique per tenant and evaluated from lowest number to highest",
    "rules are not empty and each rule has at least one value",
    "owner_pool contains active internal users",
    "effective_to is later than effective_from when present"
  ]
}
```

#### 2.1.9 ConversionRequest

```json
{
  "name": "ConversionRequest",
  "description": "A controlled, idempotent request from CRM to a peer module, recording the payload hash, status, attempts, and target reference.",
  "identity": ["tenant_id", "conversion_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "conversion_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "conversion_type", "type": "enum(LEAD_CONVERSION|SAL_QUOTATION|MDM_CUSTOMER|MDM_CONTACT)", "required": true},
    {"name": "source_object_type", "type": "enum(LEAD|OPPORTUNITY)", "required": true},
    {"name": "source_object_id", "type": "uuid", "required": true},
    {"name": "idempotency_key", "type": "string(160)", "required": true, "immutable": true},
    {"name": "payload_hash", "type": "string(64)", "required": true, "immutable": true},
    {"name": "status", "type": "enum(PENDING|SENT|ACCEPTED|REJECTED|FAILED|RECONCILED)", "required": true},
    {"name": "attempts", "type": "integer", "required": true},
    {"name": "target_id", "type": "uuid", "required": false},
    {"name": "target_number", "type": "string(40)", "required": false},
    {"name": "last_error_code", "type": "string(40)", "required": false},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "completed_at", "type": "datetime", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "idempotency_key is unique per tenant and conversion_type",
    "an ACCEPTED or RECONCILED request has target_id",
    "a REJECTED or FAILED request has last_error_code",
    "payload_hash never changes for a conversion_id",
    "a replay with the same key and hash returns the original result and does not create a second target"
  ],
  "lifecycle": "CRM-SM-005"
}
```

#### 2.1.10 ForecastSnapshot

```json
{
  "name": "ForecastSnapshot",
  "description": "A frozen, versioned roll-up of forecast categories and weighted pipeline values for a period and scope.",
  "identity": ["tenant_id", "snapshot_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "snapshot_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "period_code", "type": "string(20)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "scope", "type": "object(owner_id, team_id, territory_id)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "as_of", "type": "date", "required": true},
    {"name": "category_totals", "type": "object(pipeline, best_case, committed, omitted)", "required": true},
    {"name": "weighted_total", "type": "money", "required": true},
    {"name": "opportunity_count", "type": "integer", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|FROZEN|SUPERSEDED)", "required": true},
    {"name": "submitted_by", "type": "uuid", "required": false},
    {"name": "frozen_at", "type": "datetime", "required": false},
    {"name": "version", "type": "integer", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "one FROZEN snapshot exists per period, scope, currency, and version",
    "category totals are non-negative and weighted_total does not exceed their sum",
    "a FROZEN or SUPERSEDED snapshot is immutable",
    "weighted_total currency equals the snapshot currency",
    "content_hash covers every total and the opportunity identifiers included"
  ],
  "lifecycle": "CRM-SM-006"
}
```

#### 2.1.11 Campaign

```json
{
  "name": "Campaign",
  "description": "A bounded marketing activity with a budget, target segment, membership, responses, and attributed revenue.",
  "identity": ["tenant_id", "campaign_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "campaign_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "campaign_code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "campaign_type", "type": "enum(EMAIL|EVENT|WEBINAR|TRADE_SHOW|CONTENT|PARTNER|OUTBOUND|OTHER)", "required": true},
    {"name": "objective", "type": "string(400)", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "budget", "type": "money", "required": true},
    {"name": "target_segment", "type": "object(segment, region_code, industry_code)", "required": false},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "attribution_model", "type": "enum(FIRST_TOUCH|LAST_TOUCH|EVEN)", "required": true},
    {"name": "attribution_window_days", "type": "integer", "required": true},
    {"name": "status", "type": "enum(PLANNED|ACTIVE|COMPLETED|CANCELLED)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "campaign_code is unique within the tenant",
    "end_date is on or after start_date",
    "budget.amount is not negative",
    "a COMPLETED campaign is immutable except for notes and attribution corrections"
  ],
  "lifecycle": "CRM-SM-007"
}
```

#### 2.1.12 CampaignMember

```json
{
  "name": "CampaignMember",
  "description": "The membership of a lead, contact, or account in a campaign, with response, status, and attribution weight.",
  "identity": ["tenant_id", "member_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "member_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "campaign_id", "type": "ref(Campaign)", "required": true},
    {"name": "member_type", "type": "enum(LEAD|CONTACT|ACCOUNT)", "required": true},
    {"name": "member_ref", "type": "uuid", "required": true},
    {"name": "added_at", "type": "datetime", "required": true},
    {"name": "response", "type": "enum(NO_RESPONSE|OPENED|CLICKED|REGISTERED|ATTENDED|RESPONDED|OPTED_OUT)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|REMOVED|CONVERTED)", "required": true},
    {"name": "attribution_weight", "type": "decimal(5,2)", "required": true},
    {"name": "attributed_opportunity_id", "type": "ref(Opportunity)", "required": false},
    {"name": "removed_reason", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "one active membership exists per campaign, member_type, and member_ref",
    "attribution_weight is between 0.00 and 100.00",
    "an OPTED_OUT membership is REMOVED and blocks further campaign contact",
    "a CONVERTED membership cites the attributed opportunity when one exists"
  ]
}
```

#### 2.1.13 ConsentRecord

```json
{
  "name": "ConsentRecord",
  "description": "A purpose- and channel-specific consent, lawful-basis, withdrawal, or objection decision for a contact or lead.",
  "identity": ["tenant_id", "consent_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "consent_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subject_type", "type": "enum(CONTACT|LEAD)", "required": true},
    {"name": "subject_id", "type": "uuid", "required": true},
    {"name": "purpose", "type": "enum(MARKETING|SALES_CONTACT|PROFILING|EVENT_INVITATION|THIRD_PARTY_SHARING)", "required": true},
    {"name": "channel", "type": "enum(EMAIL|PHONE|SMS|WHATSAPP|POST|IN_PERSON)", "required": true},
    {"name": "lawful_basis", "type": "enum(CONSENT|LEGITIMATE_INTEREST|CONTRACT|LEGAL_OBLIGATION)", "required": true},
    {"name": "status", "type": "enum(GRANTED|WITHDRAWN|EXPIRED|PENDING|NOT_REQUIRED)", "required": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "source", "type": "enum(WEB_FORM|CONTRACT|VERBAL|EVENT|IMPORT|CUSTOMER_PORTAL|OTHER)", "required": true},
    {"name": "captured_at", "type": "datetime", "required": true},
    {"name": "expires_on", "type": "date", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": true},
    {"name": "withdrawal_reason", "type": "string(240)", "required": false},
    {"name": "withdrawn_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "one current record exists per subject, purpose, and channel",
    "a GRANTED record has evidence_ref",
    "a WITHDRAWN record has withdrawn_at and a withdrawal_reason",
    "a MARKETING record is GRANTED only with lawful_basis CONSENT unless an approved legitimate-interest decision is recorded",
    "a record past expires_on is EXPIRED and is not treated as consent"
  ],
  "lifecycle": "CRM-SM-008"
}
```

#### 2.1.14 DuplicateCandidate

```json
{
  "name": "DuplicateCandidate",
  "description": "A pair of relationship records that a matching rule considers potentially the same entity.",
  "identity": ["tenant_id", "candidate_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "candidate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entity_type", "type": "enum(ACCOUNT|CONTACT|LEAD)", "required": true},
    {"name": "left_id", "type": "uuid", "required": true},
    {"name": "right_id", "type": "uuid", "required": true},
    {"name": "match_score", "type": "decimal(5,2)", "required": true},
    {"name": "rule_version", "type": "string(20)", "required": true},
    {"name": "matched_fields", "type": "array(string(40))", "required": true},
    {"name": "status", "type": "enum(OPEN|CONFIRMED|DISMISSED|MERGED)", "required": true},
    {"name": "detected_at", "type": "datetime", "required": true},
    {"name": "reviewed_by", "type": "uuid", "required": false},
    {"name": "reviewed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "left_id and right_id are different",
    "match_score is between 0.00 and 100.00",
    "one OPEN candidate exists per record pair and entity type",
    "a MERGED candidate cites an executed merge case in the merge register"
  ]
}
```

#### 2.1.15 RelationshipMergeCase

```json
{
  "name": "RelationshipMergeCase",
  "description": "A reviewed, approved, and evidenced merge of two relationship records with field-level survivorship.",
  "identity": ["tenant_id", "case_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entity_type", "type": "enum(ACCOUNT|CONTACT|LEAD)", "required": true},
    {"name": "candidate_id", "type": "ref(DuplicateCandidate)", "required": true},
    {"name": "survivor_id", "type": "uuid", "required": true},
    {"name": "merged_id", "type": "uuid", "required": true},
    {"name": "match_score", "type": "decimal(5,2)", "required": true},
    {"name": "matched_fields", "type": "array(string(40))", "required": true},
    {"name": "survivorship", "type": "array(object(field, source_record, value))", "required": true, "min_items": 1},
    {"name": "status", "type": "enum(OPEN|APPROVED|REJECTED|EXECUTED|RESTORED)", "required": true},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "executed_at", "type": "datetime", "required": false},
    {"name": "restored_at", "type": "datetime", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false},
    {"name": "snapshot_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "survivor_id and merged_id are different",
    "approved_by is present and differs from requested_by for an APPROVED or EXECUTED case",
    "an EXECUTED case has executed_at, evidence_ref, and a pre-merge snapshot hash",
    "a RESTORED case keeps the merge evidence and restores the merged record to its prior values",
    "a merge is blocked while a legal hold applies to either record"
  ]
}
```

#### 2.1.16 DataSubjectRequest

```json
{
  "name": "DataSubjectRequest",
  "description": "A request from a person to access, rectify, erase, receive, or object to the processing of their personal data.",
  "identity": ["tenant_id", "request_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subject_type", "type": "enum(CONTACT|LEAD)", "required": true},
    {"name": "subject_id", "type": "uuid", "required": true},
    {"name": "request_type", "type": "enum(ACCESS|RECTIFICATION|ERASURE|OBJECTION|PORTABILITY)", "required": true},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "due_at", "type": "date", "required": true},
    {"name": "status", "type": "enum(OPEN|IN_PROGRESS|COMPLETED|REJECTED)", "required": true},
    {"name": "rejection_reason", "type": "string(240)", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false},
    {"name": "completed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "due_at is calculated from received_at and the configured response period for the jurisdiction",
    "a COMPLETED request has evidence_ref and completed_at",
    "a REJECTED request has a rejection_reason",
    "an ERASURE request is blocked while a legal hold or a statutory retention obligation applies"
  ]
}
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by CRM | Freshness | Fallback |
|---|---|---|---|---|
| CustomerView | MDM | partner_id, partner_number, legal_name, status, group_id, default_currency, registration_country, addresses, tax_registration_status, record_hash | On change and daily | Manual customer registry with the same fields; provisional account only |
| ContactView | MDM | contact_id, partner_id, full_name, job_title, e-mail, phone, consent_to_contact, status, record_hash | On change and daily | Manual contact registry linked to the provisional account |
| SalesEmployeeView | HRS | employee_id, user_id, manager_id, sales_team_id, territory_id, employment_status | Daily | Manual sales roster |
| QuotationView | SAL | quotation_id, quotation_number, status, currency, gross_total, valid_until, order_id, record_hash | On request and on change | Quotation-request file export; status tracked manually |
| OrderView | SAL | order_id, order_number, status, currency, gross_total, confirmed_at | On change | Manual order reference |
| CreditView | ACR | customer_id, currency, credit_limit, exposure, overdue_amount, credit_status, checked_at, view_hash | On request; maximum configured age | Credit context shown as UNKNOWN |
| SupportHistoryView | HLP | account_id, open_ticket_count, last_ticket_at, last_severity, last_customer_satisfaction, view_hash | On request | Support context shown as unavailable |
| DocumentView | DOC | document_id, document_type, version, content_hash, retention_class, stored_at | On request | Document metadata register with local reference only |

All external views are read-only in CRM. CRM never writes the owning module's data. A view older than its
configured freshness is shown with its age and is not used for a binding decision.

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `RelationshipAccount` → `RelationshipContact` | one to many | An account has many buying-committee contacts. |
| `RelationshipAccount` → `Opportunity` | one to many | An account has many opportunities over time. |
| `Lead` → `Opportunity` | one to one at conversion | A converted lead produces exactly one opportunity. |
| `LeadScoreModel` → `Lead` | one to many | Every scored lead cites the model version used. |
| `PipelineStage` → `Opportunity` | one to many | Every opportunity is in exactly one stage. |
| `Opportunity` → `Activity` | one to many | An opportunity has many calls, meetings, and tasks. |
| `Territory` → `RelationshipAccount` | one to many | A territory owns many accounts. |
| `Territory` → `Opportunity` | one to many | A territory owns many opportunities. |
| `Opportunity` → `ConversionRequest` | one to many | An opportunity may have a quotation request per version. |
| `Campaign` → `CampaignMember` | one to many | A campaign has many members. |
| `CampaignMember` → `Opportunity` | zero to one | A converted member may be attributed to one opportunity. |
| `ConsentRecord` → `RelationshipContact` or `Lead` | one to many | A subject has one current record per purpose and channel. |
| `DuplicateCandidate` → `RelationshipMergeCase` | one to one | A confirmed candidate produces at most one merge case. |
| `RelationshipMergeCase` → `RelationshipAccount`, `RelationshipContact`, or `Lead` | one to one | A case merges one pair of the same entity type. |
| `DataSubjectRequest` → `RelationshipContact` or `Lead` | one to many | A subject may raise several requests over time. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 Relationship Account (CRM-SM-001)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create provisional | No MDM customer exists and standalone mode is permitted | `PROVISIONAL` | Account created with a visible provisional flag |
| `PROVISIONAL` | Link MDM customer | MDM returns an active customer and the partner is not already linked | `ACTIVE` | Partner reference stored; flag cleared |
| `ACTIVE` | Mark dormant | No activity for the configured dormancy period | `DORMANT` | Dormancy date recorded |
| `DORMANT` | Reactivate | New activity or opportunity | `ACTIVE` | Reactivation recorded |
| `ACTIVE` or `DORMANT` | Deactivate | No open opportunity and no open activity | `INACTIVE` | Removed from assignment pools |
| `INACTIVE` | Reactivate | Owner assigned and no open dispute | `ACTIVE` | Account returns to assignment pools |
| any | Merge | Approved merge case | `MERGED` | Tombstone retained; references re-pointed to the survivor |

#### 2.4.2 Lead (CRM-SM-002)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Capture | Source and at least one contact channel present | `NEW` | Lead numbered; score requested |
| `NEW` | Start work | Owner accepts | `WORKING` | First-response clock starts |
| `WORKING` | Qualify | Need, authority, budget, timing, and fit confirmed | `QUALIFIED` | Qualification evidence stored |
| `NEW` or `WORKING` | Disqualify | Reason code recorded | `DISQUALIFIED` | Lead removed from active pipeline; reason stored |
| `QUALIFIED` | Disqualify | Reason code recorded and manager informed | `DISQUALIFIED` | Qualified pursuit ended before conversion |
| `QUALIFIED` | Convert | Conversion succeeds | `CONVERTED` | Account, contact, and opportunity linked |
| `DISQUALIFIED` | Recycle | Recycle reason and new owner recorded | `RECYCLED` | Lead returns to `NEW` after the configured cooling period |
| `RECYCLED` | Reopen | Cooling period elapsed | `NEW` | Lead re-enters the working queue with its prior history |

#### 2.4.3 Opportunity (CRM-SM-003)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Active account and active stage | `OPEN` | Number issued; stage entered time set |
| `OPEN` | Advance stage | Entry criteria met | `OPEN` | Stage, probability, and forecast category updated |
| `OPEN` | Win | SAL order confirmed or approved manual evidence | `WON` | Win reason, close time, forecast category WON |
| `OPEN` | Lose | Loss reason recorded | `LOST` | Loss reason, competitor, close time, forecast category LOST |
| `OPEN` | Abandon | No response after the configured period and manager approval | `ABANDONED` | Removed from open pipeline |
| `WON` | Reverse | Approved correction with evidence | `OPEN` | Reversal reason and audit |

#### 2.4.4 Activity (CRM-SM-004)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Schedule | Owner and related record valid | `PLANNED` | Reminder set |
| `PLANNED` | Due date passes | No completion | `OVERDUE` | Escalation timer starts |
| `PLANNED` or `OVERDUE` | Complete | Outcome recorded | `COMPLETED` | Completion time and outcome stored |
| `PLANNED` or `OVERDUE` | Cancel | Reason recorded | `CANCELLED` | Removed from open activity list |
| `COMPLETED` | Correct | Approved correction | `COMPLETED` | New version; prior outcome retained |

#### 2.4.5 Conversion Request (CRM-SM-005)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Opportunity qualified and payload complete | `PENDING` | Idempotency key and payload hash stored |
| `PENDING` | Send | Peer available | `SENT` | Attempt count incremented |
| `SENT` | Accept | Peer returns a target reference | `ACCEPTED` | Target ID and number stored |
| `SENT` | Reject | Peer returns a business error | `REJECTED` | Error code stored; no target created |
| `SENT` | Fail | Transport or timeout failure | `FAILED` | Retry eligible with the same key |
| `ACCEPTED` | Reconcile | Target status confirmed | `RECONCILED` | Reconciliation evidence stored |

#### 2.4.6 Forecast Snapshot (CRM-SM-006)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Period and scope selected | `DRAFT` | Current totals calculated |
| `DRAFT` | Submit | Owner confirms | `SUBMITTED` | Submitted-by recorded |
| `SUBMITTED` | Freeze | Manager review complete and period cut-off reached | `FROZEN` | Immutable version and hash |
| `FROZEN` | Supersede | A later approved version exists | `SUPERSEDED` | Prior version retained for comparison |

#### 2.4.7 Campaign (CRM-SM-007)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Plan | Budget, dates, owner, and objective present | `PLANNED` | Campaign available for membership |
| `PLANNED` | Activate | Start date reached and approval recorded | `ACTIVE` | Contact eligibility enforced for every member |
| `ACTIVE` | Complete | End date reached | `COMPLETED` | Attribution calculated; campaign closed |
| `PLANNED` or `ACTIVE` | Cancel | Reason recorded | `CANCELLED` | Membership retained for audit |

#### 2.4.8 Consent Record (CRM-SM-008)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Capture | Source, purpose, channel, and evidence present | `GRANTED` or `PENDING` | Consent history opened |
| `PENDING` | Confirm | Evidence validated | `GRANTED` | Contact eligibility updated |
| `GRANTED` | Withdraw | Subject withdraws | `WITHDRAWN` | Suppression applied; reason and time stored |
| `GRANTED` | Expire | Expiry date reached | `EXPIRED` | Contact eligibility recalculated |
| `WITHDRAWN` | Re-consent | New evidence captured | `GRANTED` | New record; prior withdrawal retained |

**Terminal states.** A lead in `CONVERTED`, an opportunity in `WON`, `LOST`, or `ABANDONED` (except an
approved reversal), a campaign in `COMPLETED` or `CANCELLED`, a merge case in `RESTORED`, and a conversion
request in `RECONCILED` are terminal for normal business use. A later change requires the explicit
reversal, restore, or new-record path stated in the relevant table.

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| CRM-INV-001 | A relationship account references at most one MDM customer golden record, and CRM never changes legal identity in MDM. |
| CRM-INV-002 | Every lead has a source, at least one contact channel, an owner, and a score grade. |
| CRM-INV-003 | A lead is converted at most once; the conversion request is idempotent. |
| CRM-INV-004 | Every opportunity has an active account, a stage, a probability, an expected value, a close date, and a forecast category. |
| CRM-INV-005 | A WON opportunity has confirmed order evidence; a LOST opportunity has a loss reason. |
| CRM-INV-006 | A closed opportunity is immutable; a correction creates a linked version or reversal. |
| CRM-INV-007 | A forecast snapshot is frozen per period and scope and is never edited after freezing. |
| CRM-INV-008 | A merge is approved by an actor other than the requester and is reversible within the retention window. |
| CRM-INV-009 | A merged record is retained as a tombstone and every reference is re-pointed to the survivor. |
| CRM-INV-010 | Marketing contact requires a GRANTED consent or an approved lawful basis, and a suppression check. |
| CRM-INV-011 | A withdrawn consent or do-not-contact instruction overrides every campaign and activity selection. |
| CRM-INV-012 | Every external view is read-only and carries its source and freshness. |
| CRM-INV-013 | CRM posts no journal entries and owns no accounting period or ledger account. |
| CRM-INV-014 | Money and percentages are exact decimals stored as `NUMERIC`; currency is never mixed in a total. |
| CRM-INV-015 | Every tenant-scoped record begins its primary key with `tenant_id`. |

## 3. Functional Requirements

### 3.1 Relationship Accounts and Contacts

#### CRM-FR-001 — Create a relationship account

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall create a relationship account linked to an active MDM customer golden
  record, with an account number, owner, sales team, segment, tier, industry, region, relationship
  start date, and source, before any opportunity or campaign can reference the account.
- **Preconditions:** The MDM customer exists and is active in the legal entity, or standalone provisional
  mode is enabled and visibly flagged.
- **Trigger:** A customer or prospect is accepted into the relationship portfolio.
- **Outcome:** A `RelationshipAccount` exists in `ACTIVE` status with a `partner_id`, or in
  `PROVISIONAL` status without one.
- **Rules:** CRM-BR-001, CRM-BR-004
- **Interfaces:** EXT-CRM-MDM-01
- **Acceptance criteria:**
  1. Given an active MDM customer with partner number `CUS-000118`, when the account is created with
     segment `MIDMARKET` and tier `B`, then the account is `ACTIVE`, stores the partner reference, and
     shows the copied account name.
  2. Given the same MDM customer already linked to another relationship account, when a second account
     is created, then the module rejects it with CRM-E-001 and preserves the first account.
  3. Given an MDM customer that is inactive in the legal entity, when account creation is attempted,
     then the module rejects it with CRM-E-002 and creates no account.

#### CRM-FR-002 — Maintain a relationship contact

- **Priority:** Must
- **Actors:** Sales Representative, Data Steward
- **Statement:** The module shall record the CRM buying-committee extension of an MDM contact, including
  the buying role, influence, preferred channel, preferred language, do-not-contact instruction, and
  last contact time, without changing the contact identity in MDM.
- **Preconditions:** The relationship account exists and the MDM contact belongs to the same customer.
- **Trigger:** A new buying-committee member is identified or an existing contact's role changes.
- **Outcome:** A `RelationshipContact` exists in `ACTIVE` status linked to the account and the MDM
  contact.
- **Rules:** CRM-BR-004, CRM-BR-005
- **Interfaces:** EXT-CRM-MDM-01
- **Acceptance criteria:**
  1. Given an active MDM contact with an e-mail address, when the extension is recorded with buying role
     `CHAMPION` and influence `HIGH`, then the contact is `ACTIVE` and the role is visible on the account.
  2. Given an MDM contact that already has an active CRM extension, when a second extension is created,
     then the module rejects it with CRM-E-003.
  3. Given a contact marked do-not-contact, when an outbound activity is scheduled, then the module
     blocks the activity with CRM-E-029.

#### CRM-FR-003 — Maintain the account hierarchy and ownership

- **Priority:** Must
- **Actors:** Sales Manager, CRM Administrator
- **Statement:** The module shall maintain a parent-child account hierarchy and assign each account an
  active owner and an optional sales team, rejecting any hierarchy that creates a cycle and preserving
  the prior owner on every reassignment.
- **Preconditions:** The parent account and the new owner are active.
- **Trigger:** A group structure changes, an account is transferred, or a sales team is reorganised.
- **Outcome:** The account records `parent_account_id`, `owner_id`, and `sales_team_id`, and the prior
  ownership is retained in the audit trail.
- **Rules:** CRM-BR-002, CRM-BR-003, CRM-BR-004
- **Acceptance criteria:**
  1. Given accounts A, B, and C, when C is made a child of B and B a child of A, then the hierarchy is
     accepted and the 360 view shows the chain.
  2. Given A is already the parent of B, when B is set as the parent of A, then the module rejects the
     change with CRM-E-035 and leaves the hierarchy unchanged.
  3. Given an owner whose employment status is inactive, when the account is reassigned to that owner,
     then the module rejects it with CRM-E-021.

### 3.2 Leads and Lead Scoring

#### CRM-FR-004 — Capture a lead

- **Priority:** Must
- **Actors:** Sales Representative, Marketing Manager, System Actor
- **Statement:** The module shall capture a lead with a contact name, at least one contact channel, a
  country, a source, an owner, and an optional campaign, and shall issue a unique lead number and
  request an initial score.
- **Preconditions:** The source is configured and the owner is an active internal user.
- **Trigger:** An inbound enquiry, event response, referral, partner registration, outbound contact, or
  import is received.
- **Outcome:** A `Lead` exists in `NEW` status with a lead number and a score grade.
- **Rules:** CRM-BR-006, CRM-BR-007
- **Acceptance criteria:**
  1. Given a web enquiry with an e-mail address, source `WEB`, and country `AE`, when the lead is
     captured, then the status is `NEW`, a lead number is issued, and a score request is recorded.
  2. Given a lead with neither e-mail nor phone, when capture is attempted, then the module rejects it
     with CRM-E-004.
  3. Given a source that is not configured for the tenant, when capture is attempted, then the module
     rejects it with CRM-E-005.

#### CRM-FR-005 — Score a lead

- **Priority:** Must
- **Actors:** Sales Representative, CRM Administrator
- **Statement:** The module shall calculate a lead score from 0 to 100 using the active scoring model,
  record the model version and criterion contributions, and derive the score grade from the configured
  hot and warm thresholds.
- **Preconditions:** An active scoring model applies to the lead's scope and date.
- **Trigger:** Lead capture, a change to a scored field, a new activity, or a model activation.
- **Outcome:** The lead has a score, a score grade, a model reference, and a stored score breakdown.
- **Rules:** CRM-BR-007, CRM-CALC-001
- **Acceptance criteria:**
  1. Given contributions of fit 20, engagement 24, authority 15, budget 10, and timing 5, when the lead
     is scored with hot at 80 and warm at 50, then the score is 74 and the grade is `WARM`.
  2. Given contributions that total 82, when the lead is scored, then the grade is `HOT`.
  3. Given no active scoring model for the lead's segment and region, when scoring is requested, then
     the module rejects it with CRM-E-006 and leaves the grade `UNSCORED`.

#### CRM-FR-006 — Qualify a lead

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall qualify a lead only when need, authority, budget, and timing are each
  confirmed and the fit score is at or above the configured minimum, and shall retain the qualification
  evidence with the lead.
- **Preconditions:** The lead is `NEW` or `WORKING` and all five criteria have been assessed.
- **Trigger:** The sales representative completes discovery and records the qualification evidence.
- **Outcome:** The lead is `QUALIFIED` with a qualification record and an evidence reference.
- **Rules:** CRM-BR-008
- **Acceptance criteria:**
  1. Given need, authority, budget, and timing confirmed and fit score 70 against a minimum of 60, when
     qualification is recorded, then the lead becomes `QUALIFIED`.
  2. Given budget not confirmed, when qualification is attempted, then the module rejects it with
     CRM-E-007 and keeps the lead `WORKING`.
  3. Given fit score 55 against a minimum of 60, when qualification is attempted, then the module
     rejects it with CRM-E-007.

#### CRM-FR-007 — Disqualify a lead

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall disqualify a lead with a reason code, a reason note, and the actor and
  time of the decision, remove it from the active pipeline, and retain it for recycling and analysis.
- **Preconditions:** The lead is `NEW`, `WORKING`, or `QUALIFIED`.
- **Trigger:** The lead is out of scope, unreachable, duplicated, or has no budget or authority.
- **Outcome:** The lead is `DISQUALIFIED` with a reason code and an audit entry.
- **Rules:** CRM-BR-009
- **Acceptance criteria:**
  1. Given a lead with reason `NO_BUDGET`, when disqualification is recorded, then the lead is
     `DISQUALIFIED` and no longer appears in the open pipeline.
  2. Given no reason code, when disqualification is attempted, then the module rejects it with CRM-E-008.
  3. Given a disqualified lead, when it is recycled after the configured cooling period, then the lead
     returns to `NEW` with the prior reason retained.

#### CRM-FR-008 — Maintain a lead-scoring model

- **Priority:** Should
- **Actors:** CRM Administrator, Sales Manager
- **Statement:** The module shall maintain effective-dated, versioned lead-scoring models whose criterion
  weights sum to 100.00, whose hot and warm thresholds are ordered, and whose activation requires
  approval and records a content hash.
- **Preconditions:** At least one criterion is defined and the thresholds are valid.
- **Trigger:** A scoring policy is introduced or revised.
- **Outcome:** A `LeadScoreModel` exists in `DRAFT` or `ACTIVE`, and prior models are `SUPERSEDED` but
  remain readable.
- **Rules:** CRM-BR-007
- **Acceptance criteria:**
  1. Given criteria with weights 25, 30, 20, 15, and 10, when the model is activated, then it is `ACTIVE`
     with a content hash and the approver recorded.
  2. Given weights that total 95.00, when activation is attempted, then the module rejects it with
     CRM-E-006.
  3. Given a superseded model, when a historical lead is reopened, then its score can be reconstructed
     from the superseded model version.

### 3.3 Conversion and Duplicate Handling

#### CRM-FR-009 — Convert a qualified lead

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager, MDM Steward
- **Statement:** The module shall convert a qualified lead into exactly one relationship account, one
  relationship contact, and one opportunity, creating or linking the MDM customer and contact through
  the defined interface, and shall record a single conversion request with a stable idempotency key.
- **Preconditions:** The lead is `QUALIFIED`; no conversion request exists for the lead; the account and
  contact data pass duplicate checks.
- **Trigger:** The sales representative accepts the qualified lead for pursuit.
- **Outcome:** The lead is `CONVERTED` and links to the account, contact, opportunity, and conversion
  request.
- **Rules:** CRM-BR-010, CRM-BR-011, CRM-BR-012
- **Interfaces:** EXT-CRM-MDM-01, EXT-CRM-MDM-02
- **Acceptance criteria:**
  1. Given a qualified lead with a new company and contact, when conversion succeeds, then exactly one
     account, one contact, and one opportunity are created and the lead is `CONVERTED`.
  2. Given a converted lead, when conversion is requested again with the same idempotency key, then the
     module returns the original account, contact, and opportunity without creating duplicates.
  3. Given a converted lead, when conversion is requested with a different payload, then the module
     rejects it with CRM-E-010 and preserves the original links.

#### CRM-FR-010 — Detect duplicate relationship records

- **Priority:** Must
- **Actors:** Data Steward, System Actor
- **Statement:** The module shall evaluate a duplicate matching rule on every new or changed lead,
  account, and contact, record a duplicate candidate above the configured threshold, and never merge
  records automatically.
- **Preconditions:** The matching rule version is active and the tenant has at least two comparable
  records.
- **Trigger:** A record is created or a matching field changes.
- **Outcome:** A `DuplicateCandidate` exists in `OPEN` status with a score, matched fields, and rule
  version, or no candidate is opened.
- **Rules:** CRM-BR-013, CRM-CALC-006
- **Acceptance criteria:**
  1. Given two accounts with the same legal name, the same tax registration, and the same e-mail domain,
     when the second is saved, then a candidate is opened with score 80.00 and matched fields listed.
  2. Given two contacts whose match score is 60.00 against a threshold of 80.00, when the second is
     saved, then no candidate is opened.
  3. Given an open candidate, when neither record is reviewed, then no merge occurs and both records
     remain selectable.

#### CRM-FR-011 — Review and execute a relationship merge

- **Priority:** Must
- **Actors:** Data Steward, Sales Manager, CRM Administrator
- **Statement:** The module shall review a duplicate candidate, choose a survivor, apply field-level
  survivorship, require approval by an actor other than the requester, and execute the merge with a
  pre-merge snapshot and full reference re-pointing.
- **Preconditions:** The candidate is `CONFIRMED`; both records are the same entity type; no legal hold
  applies; the match score is at or above the configured merge threshold.
- **Trigger:** The data steward confirms that two records represent the same entity.
- **Outcome:** A `RelationshipMergeCase` is `EXECUTED`, the survivor holds the chosen values, the merged
  record is a tombstone, and all references point to the survivor.
- **Rules:** CRM-BR-014, CRM-BR-015, CRM-BR-016, CRM-CALC-006
- **Acceptance criteria:**
  1. Given an account candidate with score 92.00 and a survivor chosen by the data steward, when a
     different sales manager approves, then the merge executes and the merged account becomes `MERGED`.
  2. Given the requester is also the only approver, when approval is attempted, then the module rejects
     it with CRM-E-026.
  3. Given either record is under legal hold, when merge execution is attempted, then the module rejects
     it with CRM-E-027 and changes nothing.

#### CRM-FR-012 — Restore a merged relationship record

- **Priority:** Should
- **Actors:** CRM Administrator, Internal Auditor
- **Statement:** The module shall restore a merged record within the configured restore window using the
  pre-merge snapshot, re-point the restored record's references, and retain the original merge evidence.
- **Preconditions:** The merge case is `EXECUTED` and within the restore window; no legal hold blocks the
  restore.
- **Trigger:** A merge is found to be incorrect or is disputed by the business.
- **Outcome:** The merge case is `RESTORED`, the record is active again, and the survivor keeps the
  references that were not restored.
- **Rules:** CRM-BR-015, CRM-BR-016
- **Acceptance criteria:**
  1. Given an executed merge within the restore window, when restore is approved, then the merged record
     returns to `ACTIVE` with its pre-merge values and the case is `RESTORED`.
  2. Given a restore outside the configured window, when restore is attempted, then the module rejects
     it with CRM-E-033.
  3. Given a restore without an evidence reference, when execution is attempted, then the module rejects
     it with CRM-E-034.

### 3.4 Opportunities and Pipeline

#### CRM-FR-013 — Create an opportunity

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall create an opportunity for an active relationship account with a name,
  pipeline stage, owner, expected value, currency, close date, probability, forecast category, and
  source, and shall issue a unique opportunity number.
- **Preconditions:** The account is `ACTIVE` and the pipeline has an active first stage.
- **Trigger:** A qualified lead is converted or an account identifies a new revenue pursuit.
- **Outcome:** An `Opportunity` exists in `OPEN` status with a number and a stage entry time.
- **Rules:** CRM-BR-017, CRM-BR-020, CRM-BR-025
- **Acceptance criteria:**
  1. Given an active account, when an opportunity is created with AED 150,000.00 expected value, 40%
     probability, and close date 2027-03-31, then it is `OPEN` with forecast category `PIPELINE`.
  2. Given an expected value of AED 0.00, when creation is attempted, then the module rejects it with
     CRM-E-015.
  3. Given an account in `MERGED` status, when an opportunity is created for it, then the module rejects
     it with CRM-E-002.

#### CRM-FR-014 — Progress an opportunity through stages

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall move an opportunity between pipeline stages only when the target
  stage's entry criteria are satisfied, recording the prior stage, the new stage, the actor, the time,
  and the reason for the change.
- **Preconditions:** The opportunity is `OPEN`, the target stage is `ACTIVE`, and the stage belongs to
  the same pipeline.
- **Trigger:** A sales milestone is reached or a stage is corrected.
- **Outcome:** The opportunity records the new stage, the stage entry time, the default probability, and
  the default forecast category, with a stage history entry.
- **Rules:** CRM-BR-018, CRM-BR-019, CRM-BR-025
- **Acceptance criteria:**
  1. Given an opportunity in `Qualification` whose proposal has been sent, when it is moved to
     `Proposal`, then the stage history records both stages and the configured default probability.
  2. Given a target stage whose entry criterion requires a confirmed primary contact and no contact is
     set, when the stage change is attempted, then the module rejects it with CRM-E-013.
  3. Given a stage change that reduces the probability by more than the override limit, when the change
     is saved without a reason, then the module rejects it with CRM-E-014.

#### CRM-FR-015 — Calculate stage probability

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall default an opportunity's probability from its stage and shall accept
  an override only within the configured limit and with a reason and the required approval.
- **Preconditions:** The opportunity is `OPEN` and the stage has a default probability.
- **Trigger:** A stage change or an explicit probability override.
- **Outcome:** The opportunity has a probability between 0.00 and 100.00 and a recorded override reason
  where the value differs from the stage default.
- **Rules:** CRM-BR-019, CRM-CALC-002
- **Acceptance criteria:**
  1. Given a stage default of 40.00%, when the opportunity enters the stage, then probability is 40.00%.
  2. Given a stage default of 40.00% and an override to 55.00% with a reason and manager approval, when
     saved, then the override is recorded and the weighted value uses 55.00%.
  3. Given a probability of 120.00%, when saved, then the module rejects it with CRM-E-014.

#### CRM-FR-016 — Set expected value and close date

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall record a positive expected value in a single currency and a close date
  that is not earlier than the opportunity creation date, and shall not allow the currency to change
  after the first quotation request.
- **Preconditions:** The opportunity is `OPEN` and the currency is configured.
- **Trigger:** Opportunity creation or a forecast update.
- **Outcome:** The opportunity stores an exact decimal expected value, its ISO 4217 currency, and the
  close date.
- **Rules:** CRM-BR-020, CRM-BR-021
- **Acceptance criteria:**
  1. Given an expected value of AED 150,000.00 and close date 2027-03-31, when saved, then the amount is
     stored as an exact decimal string and the close date is unchanged.
  2. Given a negative expected value, when saved, then the module rejects it with CRM-E-015.
  3. Given a close date of 2026-12-01 and an opportunity created on 2026-12-09, when saved, then the
     module rejects it with CRM-E-016.

#### CRM-FR-017 — Record a won opportunity

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall close an opportunity as won only when a confirmed SAL order is linked
  or an approved manual-win evidence is recorded, and shall set the forecast category to `WON`, the win
  reason, and the close time.
- **Preconditions:** The opportunity is `OPEN`; the order is confirmed or manual-win approval is
  recorded.
- **Trigger:** The customer confirms the order or the approved manual evidence is accepted.
- **Outcome:** The opportunity is `WON` with order or manual evidence and is immutable.
- **Rules:** CRM-BR-022, CRM-BR-024
- **Interfaces:** EXT-CRM-SAL-01
- **Acceptance criteria:**
  1. Given a confirmed SAL order `ORD-2027-0042`, when the opportunity is closed as won, then status is
     `WON`, forecast category is `WON`, and the order reference is stored.
  2. Given no order and no approved manual evidence, when the opportunity is closed as won, then the
     module rejects it with CRM-E-017.
  3. Given a won opportunity, when the expected value is edited, then the module rejects the change with
     CRM-E-043 and requires a linked reversal.

#### CRM-FR-018 — Record a lost opportunity

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall close an opportunity as lost with a loss reason, a competitor when
  known, and a reason note, and shall set the forecast category to `LOST` and the close time.
- **Preconditions:** The opportunity is `OPEN`.
- **Trigger:** The customer declines, a competitor wins, the budget is withdrawn, or the pursuit is
  abandoned.
- **Outcome:** The opportunity is `LOST` with a loss reason and is immutable.
- **Rules:** CRM-BR-023, CRM-BR-024
- **Acceptance criteria:**
  1. Given loss reason `PRICE` and competitor `Competitor A`, when the opportunity is closed, then
     status is `LOST`, forecast category is `LOST`, and both values are stored.
  2. Given no loss reason, when the opportunity is closed, then the module rejects it with CRM-E-018.
  3. Given a lost opportunity, when a re-opened pursuit is needed, then a new opportunity is created and
     linked to the original as its predecessor.

### 3.5 Pipeline Forecasting

#### CRM-FR-019 — Assign a forecast category

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall assign each open opportunity one forecast category from `PIPELINE`,
  `BEST_CASE`, `COMMITTED`, or `OMITTED`, default it from the stage, and require manager approval before
  an opportunity is reported as `COMMITTED`.
- **Preconditions:** The opportunity is `OPEN` and the owner is active.
- **Trigger:** A stage change, a forecast review, or an explicit category change.
- **Outcome:** The opportunity records the forecast category, the category change reason, and the
  approver where required.
- **Rules:** CRM-BR-025, CRM-BR-026
- **Acceptance criteria:**
  1. Given an opportunity in a stage whose default is `BEST_CASE`, when the stage is entered, then the
     forecast category is `BEST_CASE`.
  2. Given an opportunity is moved to `COMMITTED` with a recorded customer commitment and manager
     approval, when saved, then the category is `COMMITTED` and the approver is stored.
  3. Given an opportunity is moved to `COMMITTED` without approval, when saved, then the module rejects
     it with CRM-E-020.

#### CRM-FR-020 — Submit and freeze a forecast snapshot

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager, Sales Operations Analyst
- **Statement:** The module shall build a forecast snapshot for a period and scope, allow the owner to
  submit it, and freeze it into an immutable version with a content hash and the submitting actor.
- **Preconditions:** The forecast period is open and all included opportunities have a forecast category.
- **Trigger:** The configured forecast submission date or an authorised early submission.
- **Outcome:** A `ForecastSnapshot` is `FROZEN` with category totals, weighted total, count, version, and
  hash; a later change creates a new version and supersedes the prior one.
- **Rules:** CRM-BR-027, CRM-BR-028, CRM-CALC-003
- **Acceptance criteria:**
  1. Given open opportunities worth AED 260,000.00 in unweighted categories and a weighted total of
     AED 268,000.00 including committed upside, when the snapshot is frozen, then the totals and hash are
     stored and the status is `FROZEN`.
  2. Given a frozen snapshot, when an opportunity amount changes and the snapshot is edited, then the
     module rejects the edit with CRM-E-019 and requires a new version.
  3. Given a new version is frozen for the same period and scope, then the prior version becomes
     `SUPERSEDED` and remains available for comparison.

#### CRM-FR-021 — Roll up the pipeline forecast

- **Priority:** Must
- **Actors:** Sales Manager, Sales Operations Analyst
- **Statement:** The module shall roll up open opportunities by forecast category, owner, team, territory,
  and period using weighted values in one currency, and shall show the committed, best-case, pipeline,
  and omitted subtotals with the opportunity count.
- **Preconditions:** The opportunities are `OPEN` and share the snapshot currency.
- **Trigger:** Forecast review, snapshot submission, or an on-demand inquiry.
- **Outcome:** A roll-up with category subtotals, a weighted total, an opportunity count, and a variance
  against the prior frozen snapshot.
- **Rules:** CRM-BR-028, CRM-CALC-002, CRM-CALC-003
- **Acceptance criteria:**
  1. Given four opportunities weighted at AED 36,000.00, 40,000.00, 180,000.00, and 12,000.00, when the
     roll-up runs, then the weighted total is AED 268,000.00 and the committed subtotal is
     AED 180,000.00.
  2. Given a prior frozen total of AED 250,000.00, when the current total is AED 268,000.00, then the
     variance is AED 18,000.00 or 7.2%.
  3. Given opportunities in AED and USD in the same scope, when the roll-up runs, then the module
     refuses to add them and reports each currency separately.

### 3.6 Activities

#### CRM-FR-022 — Schedule an activity

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall schedule a call, meeting, task, e-mail, visit, demonstration, or
  follow-up with one owner, one due date, one related relationship record, and an optional attendee
  list, and shall reject scheduling for a suppressed contact.
- **Preconditions:** The owner is active, the related record exists and is not merged, and the contact is
  not suppressed for the selected channel.
- **Trigger:** A next step is agreed with the customer or an internal follow-up is required.
- **Outcome:** An `Activity` exists in `PLANNED` status with a reminder and an audit entry.
- **Rules:** CRM-BR-029, CRM-BR-040
- **Acceptance criteria:**
  1. Given an active opportunity and an active owner, when a meeting is scheduled for 2026-12-15 at
     10:00, then the activity is `PLANNED` and linked to the opportunity.
  2. Given a related record that has been merged, when the activity is scheduled, then the module rejects
     it with CRM-E-021.
  3. Given a contact with a withdrawn consent and do-not-contact set, when an outbound call is scheduled,
     then the module rejects it with CRM-E-029.

#### CRM-FR-023 — Complete an activity

- **Priority:** Must
- **Actors:** Sales Representative
- **Statement:** The module shall complete an activity with an outcome, a completion time, optional
  notes, and an optional evidence reference, and shall update the related record's last-activity time.
- **Preconditions:** The activity is `PLANNED` or `OVERDUE` and the actor is the owner or a manager.
- **Trigger:** The call, meeting, task, or visit is finished.
- **Outcome:** The activity is `COMPLETED` with an outcome and completion time; the related record's
  last-activity time is updated.
- **Rules:** CRM-BR-030
- **Acceptance criteria:**
  1. Given a planned call, when it is completed with outcome `CONNECTED` and notes, then the status is
     `COMPLETED`, the completion time is stored, and the opportunity's last activity is updated.
  2. Given a completed activity, when completion is submitted again, then the module rejects it with
     CRM-E-022.
  3. Given a completed meeting without an outcome, when completion is attempted, then the module rejects
     it with CRM-E-022.

#### CRM-FR-024 — Escalate an overdue activity

- **Priority:** Should
- **Actors:** Sales Manager, System Actor
- **Statement:** The module shall mark a planned activity `OVERDUE` when its due date passes and shall
  escalate it to the owner's manager after the configured escalation period, recording the escalation
  once per activity.
- **Preconditions:** The activity is `PLANNED` and its due date has passed.
- **Trigger:** The periodic overdue check or the due date.
- **Outcome:** The activity is `OVERDUE`, an escalation record exists, and the manager sees it in the
  overdue report.
- **Rules:** CRM-BR-031
- **Acceptance criteria:**
  1. Given a call due on 2026-12-01 and an escalation period of 2 days, when the check runs on
     2026-12-04, then the activity is `OVERDUE` and one escalation is recorded.
  2. Given the same overdue activity, when the check runs again on 2026-12-05, then no second escalation
     is recorded.
  3. Given an activity completed before the escalation check, when the check runs, then no escalation is
     recorded.

#### CRM-FR-025 — Log a customer interaction

- **Priority:** Should
- **Actors:** Sales Representative
- **Statement:** The module shall append an interaction entry to a lead, account, contact, or
  opportunity with the channel, direction, time, summary, and optional evidence, and shall not allow an
  existing entry to be overwritten.
- **Preconditions:** The related record exists and the actor is authorised for it.
- **Trigger:** An e-mail, call, meeting, visit, or message is exchanged with the customer.
- **Outcome:** An append-only interaction entry exists and the record's last-activity time is updated.
- **Rules:** CRM-BR-032
- **Acceptance criteria:**
  1. Given an inbound e-mail from a contact, when the interaction is logged, then an entry is appended
     with channel `EMAIL`, direction `INBOUND`, and the time.
  2. Given an existing interaction entry, when a correction is made, then a new entry is appended and
     the original remains readable.
  3. Given an interaction without an evidence reference where evidence is required, when saved, then the
     module rejects it with CRM-E-034.

### 3.7 Territories and Assignment

#### CRM-FR-026 — Define a territory

- **Priority:** Must
- **Actors:** CRM Administrator, Sales Manager
- **Statement:** The module shall define an effective-dated territory with a code, priority, one or more
  rules on country, region, industry, segment, revenue band, or existing account, and an owner pool of
  active users.
- **Preconditions:** The dimensions and values used by the rules are configured.
- **Trigger:** A sales coverage model is introduced or revised.
- **Outcome:** A `Territory` exists in `ACTIVE` status with a unique priority and effective dates.
- **Rules:** CRM-BR-033, CRM-BR-034
- **Acceptance criteria:**
  1. Given a territory for country `AE`, segment `MIDMARKET`, and priority 10, when it is activated, then
     it is `ACTIVE` and eligible for assignment.
  2. Given another active territory with the same priority and overlapping rules, when activation is
     attempted, then the module rejects it with CRM-E-023.
  3. Given a territory whose owner pool contains an inactive user, when activation is attempted, then
     the module rejects it with CRM-E-021.

#### CRM-FR-027 — Assign records by territory rule

- **Priority:** Must
- **Actors:** CRM Administrator, System Actor
- **Statement:** The module shall evaluate active territory rules in priority order on lead or account
  creation and on a rule change, assign the record to exactly one territory and owner pool, and place an
  unmatched record in the unassigned queue.
- **Preconditions:** At least one active territory exists and the record has the dimensions the rules use.
- **Trigger:** Record creation, a change to a matching dimension, or a territory activation.
- **Outcome:** The record has one territory and one owner from that territory's pool, or is explicitly
  unassigned.
- **Rules:** CRM-BR-033, CRM-BR-034
- **Acceptance criteria:**
  1. Given territory priority 10 for `AE` and priority 20 for `MIDMARKET`, when an AE midmarket lead is
     created, then it is assigned to the priority 10 territory.
  2. Given no territory rule matches a lead, when the lead is created, then it is placed in the
     unassigned queue with CRM-E-024 recorded as the reason.
  3. Given a territory rule changes, when the reassignment runs, then existing records are re-evaluated
     and each change is audited.

#### CRM-FR-028 — Delegate and reassign ownership

- **Priority:** Should
- **Actors:** Sales Manager, CRM Administrator
- **Statement:** The module shall reassign an account, lead, or opportunity to another active owner with
  a reason and an effective date, preserve the prior owner, and support temporary delegation to a deputy
  during absence.
- **Preconditions:** The record is not closed or merged and the new owner is active.
- **Trigger:** A salesperson leaves, changes team, or is absent.
- **Outcome:** The record has a new owner, a prior-owner history entry, and, for delegation, an end date
  after which ownership returns automatically.
- **Rules:** CRM-BR-004, CRM-BR-035
- **Acceptance criteria:**
  1. Given an opportunity owned by a departing salesperson, when it is reassigned with reason
     `TEAM_CHANGE`, then the new owner is recorded and the prior owner remains in history.
  2. Given a delegation ending on 2026-12-31, when the date passes, then ownership returns to the
     original owner and both periods are audited.
  3. Given an inactive proposed owner, when reassignment is attempted, then the module rejects it with
     CRM-E-021.

### 3.8 SAL Quotation Handoff

#### CRM-FR-029 — Request a quotation for an opportunity

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall send a quotation request to SAL for an open opportunity with the
  account, primary contact, legal entity, currency, expected value, close date, requested validity,
  requirements, and optional interest lines, and shall record the request with a stable idempotency key.
- **Preconditions:** The opportunity is `OPEN`, the account is `ACTIVE`, and no accepted request already
  exists for the same opportunity payload.
- **Trigger:** The customer asks for an offer or the sales representative is ready to quote.
- **Outcome:** A `ConversionRequest` is `SENT` or `ACCEPTED`, and the opportunity stores the SAL
  quotation reference.
- **Rules:** CRM-BR-036, CRM-BR-037
- **Interfaces:** EXT-CRM-SAL-01, EXT-CRM-ACR-01
- **Acceptance criteria:**
  1. Given an open opportunity worth AED 150,000.00 with close date 2027-03-31, when the quotation is
     requested, then SAL returns quotation number `QUO-2027-0117` and the opportunity stores it.
  2. Given the same request payload is sent again with the same idempotency key, when SAL processes it,
     then the same quotation is returned and no second quotation is created.
  3. Given the customer is on credit hold and the credit check is configured as blocking, when the
     request is sent, then the module records CRM-E-012 and does not send the request.

#### CRM-FR-030 — Reconcile the SAL quotation and order outcome

- **Priority:** Must
- **Actors:** Sales Representative, Sales Operations Analyst
- **Statement:** The module shall track the SAL quotation status and order status against the
  opportunity, record the quotation total and validity as read-only values, and flag a reconciliation
  mismatch when SAL reports a quotation or order that does not match the request.
- **Preconditions:** A quotation request has been accepted and the opportunity is `OPEN`.
- **Trigger:** SAL reports a quotation created, accepted, rejected, expired, or an order confirmed, or a
  scheduled reconciliation runs.
- **Outcome:** The opportunity stores the SAL status, quotation total, order reference, and last
  reconciled time, and any mismatch opens a reconciliation case.
- **Rules:** CRM-BR-037, CRM-BR-038
- **Interfaces:** EXT-CRM-SAL-01
- **Acceptance criteria:**
  1. Given SAL reports quotation `QUO-2027-0117` as accepted for AED 150,000.00, when reconciliation
     runs, then the opportunity shows the accepted status and the read-only total.
  2. Given SAL reports an order total of AED 140,000.00 against an opportunity expected value of
     AED 150,000.00, when reconciliation runs, then a mismatch case is opened with CRM-E-039.
  3. Given SAL reports a confirmed order, when reconciliation runs, then the opportunity remains `OPEN`
     until the win is recorded through CRM-FR-017.

#### CRM-FR-031 — Retry a failed conversion idempotently

- **Priority:** Must
- **Actors:** Sales Representative, System Actor
- **Statement:** The module shall retry a failed or timed-out conversion request with the original
  idempotency key and payload hash, increment the attempt count, and return the original result when the
  peer has already accepted the request.
- **Preconditions:** The request is `FAILED` or `SENT` without a response and the retry limit has not
  been reached.
- **Trigger:** A transport failure, timeout, or manual retry.
- **Outcome:** The request is `ACCEPTED`, `REJECTED`, or `FAILED` with the attempt count and last error
  recorded, and no duplicate target exists.
- **Rules:** CRM-BR-036
- **Interfaces:** EXT-CRM-SAL-01, EXT-CRM-MDM-02
- **Acceptance criteria:**
  1. Given a timed-out request, when the retry succeeds, then the target ID is stored once and the
     attempt count is 2.
  2. Given a request that the peer already accepted, when the retry is sent with the same key, then the
     peer returns the original target and no second target is created.
  3. Given a retry with a changed payload, when the request is sent, then the module rejects it with
     CRM-E-010 and keeps the original request.

### 3.9 Customer 360

#### CRM-FR-032 — Assemble the customer 360 view

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager, Sales Operations Analyst
- **Statement:** The module shall assemble a customer 360 view for an account that combines the
  relationship profile, contacts, open and closed opportunities, activities, forecasts, campaigns,
  consent status, credit context, support context, and document references, showing the source and
  freshness of every external element.
- **Preconditions:** The account is `ACTIVE` or `DORMANT` and the viewer is authorised for the account.
- **Trigger:** An account review, a customer meeting, or a data-quality review.
- **Outcome:** A read-only 360 view with internally owned and externally sourced sections, each marked
  with its source, as-of time, and availability.
- **Rules:** CRM-BR-042
- **Interfaces:** EXT-CRM-MDM-01, EXT-CRM-ACR-01, EXT-CRM-HLP-01, EXT-CRM-DOC-01
- **Acceptance criteria:**
  1. Given an active account with two open opportunities and one open support ticket, when the 360 view
     is opened, then all sections appear with the CRM data and the HLP source and as-of time.
  2. Given ACR does not return a credit view, when the 360 view is opened, then the credit section shows
     `UNKNOWN` with CRM-E-042 and the rest of the view remains usable.
  3. Given the MDM customer record is unavailable, when the 360 view is opened, then the account profile
     shows the last snapshot with its age and CRM-E-040, and no MDM write is attempted.

### 3.10 Consent and Preferences

#### CRM-FR-033 — Record consent and channel preferences

- **Priority:** Must
- **Actors:** Sales Representative, Marketing Manager, Data Protection Officer
- **Statement:** The module shall record consent per person, purpose, channel, jurisdiction, and lawful
  basis, with the source, capture time, expiry, and evidence reference, and shall keep the full consent
  history.
- **Preconditions:** The subject is a lead or contact and the purpose and channel are configured.
- **Trigger:** A web form, contract, verbal approval, event registration, import, or customer-portal
  action records a consent decision.
- **Outcome:** A `ConsentRecord` is `GRANTED`, `PENDING`, `WITHDRAWN`, `EXPIRED`, or `NOT_REQUIRED`, and
  the contact's eligibility is recalculated.
- **Rules:** CRM-BR-039, CRM-BR-041
- **Interfaces:** EXT-CRM-DOC-01
- **Acceptance criteria:**
  1. Given a web-form marketing consent for e-mail with an evidence reference, when it is recorded, then
     the status is `GRANTED` and the contact becomes eligible for e-mail marketing.
  2. Given a marketing consent without evidence, when it is recorded, then the module rejects it with
     CRM-E-028.
  3. Given a consent that expired on 2026-11-30, when the eligibility check runs on 2026-12-09, then the
     record is `EXPIRED` and the contact is not eligible.

#### CRM-FR-034 — Enforce contact eligibility

- **Priority:** Must
- **Actors:** Sales Representative, Marketing Manager, System Actor
- **Statement:** The module shall evaluate contact eligibility before any outbound marketing contact or
  campaign selection using consent, purpose, channel, jurisdiction, do-not-contact, suppression, and the
  configured frequency cap, and shall record the decision.
- **Preconditions:** The subject, purpose, and channel are known and the consent register is current.
- **Trigger:** A campaign selection, an activity scheduling, or a manual eligibility inquiry.
- **Outcome:** An eligibility decision of `ELIGIBLE`, `BLOCKED_CONSENT`, `BLOCKED_SUPPRESSION`,
  `BLOCKED_FREQUENCY`, or `UNKNOWN`, with the reasons and the decision time.
- **Rules:** CRM-BR-039, CRM-BR-040, CRM-CALC-007
- **Acceptance criteria:**
  1. Given a contact with a granted e-mail marketing consent, no suppression, and two contacts in the
     last 30 days against a cap of 4, when eligibility is evaluated, then the decision is `ELIGIBLE`.
  2. Given a withdrawn consent, when eligibility is evaluated for marketing, then the decision is
     `BLOCKED_CONSENT` and the reason is recorded.
  3. Given five marketing contacts in the last 30 days against a cap of 4, when a sixth is attempted,
     then the decision is `BLOCKED_FREQUENCY` with CRM-E-030.

#### CRM-FR-035 — Withdraw consent and record an objection

- **Priority:** Must
- **Actors:** Data Protection Officer, CRM Administrator, Customer
- **Statement:** The module shall withdraw consent or record an objection on request, apply suppression
  to every channel and purpose covered by the request, remove the subject from active campaign
  selections, and retain the withdrawal evidence.
- **Preconditions:** The subject and the consent or objection scope are identified.
- **Trigger:** The customer withdraws consent, objects to marketing, or asks not to be contacted.
- **Outcome:** The consent record is `WITHDRAWN` or the subject is suppressed, the effective time and
  reason are stored, and all future eligibility decisions are blocked.
- **Rules:** CRM-BR-040, CRM-BR-041
- **Acceptance criteria:**
  1. Given a granted marketing consent, when the customer withdraws it, then the record is `WITHDRAWN`
     with a time and reason and the next eligibility decision is `BLOCKED_CONSENT`.
  2. Given an active campaign containing the subject, when withdrawal is processed, then the member is
     `REMOVED` and no further campaign contact is attempted.
  3. Given a withdrawal request with no reason, when it is recorded, then the module rejects it with
     CRM-E-029.

### 3.11 Campaigns

#### CRM-FR-036 — Create a campaign

- **Priority:** Should
- **Actors:** Marketing Manager, Sales Manager
- **Statement:** The module shall create a campaign with a code, name, type, objective, start date, end
  date, budget, currency, owner, target segment, attribution model, and attribution window.
- **Preconditions:** The owner is active and the budget currency is configured.
- **Trigger:** A marketing plan is approved.
- **Outcome:** A `Campaign` exists in `PLANNED` status with a unique code.
- **Rules:** CRM-BR-043
- **Acceptance criteria:**
  1. Given a trade-show campaign from 2027-01-10 to 2027-01-14 with a budget of AED 40,000.00, when it is
     created, then it is `PLANNED` with a unique code.
  2. Given an end date earlier than the start date, when the campaign is saved, then the module rejects
     it with CRM-E-031.
  3. Given a budget of AED -1.00, when the campaign is saved, then the module rejects it with CRM-E-031.

#### CRM-FR-037 — Manage campaign membership

- **Priority:** Should
- **Actors:** Marketing Manager, Sales Representative
- **Statement:** The module shall add leads, contacts, or accounts to a campaign, record their response,
  enforce consent and suppression at selection, and remove a member who opts out.
- **Preconditions:** The campaign is `PLANNED` or `ACTIVE` and the member is not suppressed.
- **Trigger:** A target list is selected, a response is received, or a member opts out.
- **Outcome:** A `CampaignMember` exists with a response and status, or the member is `REMOVED` with a
  reason.
- **Rules:** CRM-BR-040, CRM-BR-044
- **Acceptance criteria:**
  1. Given 2,000 eligible contacts, when they are added to an active campaign, then 2,000 members exist
     with response `NO_RESPONSE`.
  2. Given a contact with a withdrawn consent, when the contact is selected for a campaign, then the
     member is excluded with CRM-E-029 and the exclusion is counted.
  3. Given a member who opts out, when the response is recorded, then the member is `REMOVED` and cannot
     be re-added to the same campaign.

#### CRM-FR-038 — Attribute and measure campaign return

- **Priority:** Should
- **Actors:** Marketing Manager, Sales Operations Analyst
- **Statement:** The module shall attribute won opportunity revenue to campaigns using the configured
  first-touch, last-touch, or even model and attribution window, and shall calculate campaign cost,
  attributed revenue, and return in the campaign currency.
- **Preconditions:** The campaign is `COMPLETED` or an interim attribution run is requested and the
  opportunity is `WON`.
- **Trigger:** Campaign completion or a periodic attribution run.
- **Outcome:** Each winning opportunity has an attribution record with campaign, weight, attributed
  revenue, and the model version, and the campaign shows cost, revenue, and return.
- **Rules:** CRM-BR-044, CRM-CALC-004
- **Acceptance criteria:**
  1. Given a campaign cost of AED 40,000.00 and attributed revenue of AED 260,000.00, when return is
     calculated, then the return is 5.50 or 550.0%.
  2. Given an opportunity won 120 days after the campaign ended and an attribution window of 90 days,
     when attribution runs, then the opportunity is excluded and CRM-E-032 is recorded.
  3. Given two campaigns touching the same opportunity under the even model, when attribution runs, then
     each campaign receives 50.00% of the attributed revenue.

### 3.12 Audit, Retention, and Standalone Operation

#### CRM-FR-039 — Audit relationship changes

- **Priority:** Must
- **Actors:** Internal Auditor, CRM Administrator
- **Statement:** The module shall record an append-only audit entry for every create, change, stage
  transition, probability override, conversion, merge, restore, consent decision, export, and deletion,
  with the actor, role, time, object, prior and new values, reason, and evidence reference.
- **Preconditions:** The audited action has been authorised.
- **Trigger:** Any audited business action.
- **Outcome:** An immutable audit entry exists and the affected record shows its last change.
- **Rules:** CRM-BR-045
- **Acceptance criteria:**
  1. Given a probability override from 40.00% to 55.00%, when it is saved, then an audit entry records
     both values, the actor, the reason, and the approval.
  2. Given a merge execution, when it completes, then the audit entry includes the pre-merge snapshot
     hash and both record identifiers.
  3. Given an audit entry, when an actor attempts to edit it, then the module rejects the edit with
     CRM-E-034.

#### CRM-FR-040 — Retain and dispose relationship data

- **Priority:** Must
- **Actors:** CRM Administrator, Data Protection Officer, Internal Auditor
- **Statement:** The module shall retain each relationship record class for its configured period,
  apply legal hold, dispose of expired records with evidence, and anonymise retained analytics where the
  purpose no longer requires personal data.
- **Preconditions:** The retention policy is approved and effective for the jurisdiction.
- **Trigger:** The retention review date, a legal hold, or a disposal request.
- **Outcome:** Records are retained, anonymised, or disposed with a retention evidence entry; a held
  record is never disposed.
- **Rules:** CRM-BR-046
- **Acceptance criteria:**
  1. Given a lead with no activity for 24 months and a lead retention period of 24 months, when the
     retention run executes, then the lead is anonymised or disposed and the evidence is stored.
  2. Given a record under legal hold, when the retention run reaches its date, then the record is
     retained and the hold is recorded.
  3. Given a disposal without an evidence reference, when it is attempted, then the module rejects it
     with CRM-E-034.

#### CRM-FR-041 — Produce a data-subject extract

- **Priority:** Must
- **Actors:** Data Protection Officer, CRM Administrator
- **Statement:** The module shall produce an extract of a person's relationship data for access,
  rectification, erasure, portability, or objection within the configured response period, and shall
  record the request, decision, evidence, and completion.
- **Preconditions:** The subject is identified and the request is recorded.
- **Trigger:** A data-subject request is received.
- **Outcome:** A `DataSubjectRequest` is `COMPLETED` or `REJECTED` with an evidence reference within the
  due date.
- **Rules:** CRM-BR-046, CRM-BR-047
- **Acceptance criteria:**
  1. Given an access request received on 2026-12-09 with a 30-day response period, when it is recorded,
     then the due date is 2027-01-08.
  2. Given an erasure request for a record under legal hold, when the request is processed, then it is
     `REJECTED` with a reason and CRM-E-033.
  3. Given a request completed after its due date, when the register is reviewed, then it is flagged
     with CRM-E-037.

#### CRM-FR-042 — Publish CRM events

- **Priority:** Must
- **Actors:** System Actor
- **Statement:** The module shall publish the events in §7.4 exactly once per business fact, with a
  stable event identifier, tenant, version, occurrence time, ordering key, and payload, and shall reject
  a duplicate event identifier with a different payload.
- **Preconditions:** The business fact has been committed.
- **Trigger:** Lead, opportunity, activity, conversion, merge, consent, or campaign state changes.
- **Outcome:** One event is available to consumers per business fact, and the event ID is retained with
  the originating record.
- **Rules:** CRM-BR-048
- **Acceptance criteria:**
  1. Given an opportunity becomes `WON`, when the transaction commits, then one
     `evt.crm.opportunity.won` event is published with the opportunity, account, amount, currency, and
     close date.
  2. Given the same event is replayed, when the consumer receives it, then the consumer can recognise
     the duplicate by event ID and no second business effect occurs.
  3. Given two events with the same identifier and different payloads, when the second is published,
     then the module rejects it with CRM-E-038.

#### CRM-FR-043 — Operate in standalone and degraded mode

- **Priority:** Must
- **Actors:** CRM Administrator, Sales Manager
- **Statement:** The module shall operate without SAL, ACR, HLP, DOC, or HRS by using the defined local
  stubs, visibly marking the degraded mode on every affected record and result, and retaining the data
  needed to complete the interaction when the peer returns.
- **Preconditions:** A required peer is unavailable beyond its freshness tolerance, or standalone
  acceptance is in progress.
- **Trigger:** Peer unavailability, a stub mode activation, or a failed interface call.
- **Outcome:** The affected capability remains usable within its stated degraded behavior, every result
  shows the degraded mode and source, and no peer data is fabricated as if it were authoritative.
- **Rules:** CRM-BR-037, CRM-BR-042
- **Acceptance criteria:**
  1. Given SAL is unavailable, when a quotation is requested, then the module stores the request as
     `FAILED`, exports a quotation-request file, and shows the opportunity as pending quotation with
     CRM-E-041.
  2. Given ACR is unavailable, when the 360 view is opened, then the credit section is `UNKNOWN` and the
     rest of the view remains usable.
  3. Given MDM is unavailable during lead conversion, when the conversion is attempted, then the module
     blocks conversion with CRM-E-040 and creates no provisional account unless standalone mode is
     explicitly enabled.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| CRM-BR-001 | A relationship account references at most one MDM customer golden record; CRM never creates or changes the legal identity in MDM. | Accounts | Save | CRM-E-001, CRM-E-002 |
| CRM-BR-002 | A `MERGED` or `INACTIVE` account is not used for a new opportunity, campaign, or activity. | Accounts | Save | CRM-E-002 |
| CRM-BR-003 | The account hierarchy contains no cycle and every parent belongs to the same tenant. | Accounts | Save | CRM-E-035 |
| CRM-BR-004 | An account owner or sales-team member is an active internal user. | Accounts | Save | CRM-E-021 |
| CRM-BR-005 | One active CRM extension exists per MDM contact, and the extension never changes MDM contact identity. | Contacts | Save | CRM-E-003 |
| CRM-BR-006 | A lead has a configured source and at least one contact channel. | Leads | Save | CRM-E-004, CRM-E-005 |
| CRM-BR-007 | A lead score is an integer from 0 to 100 calculated with an active model whose weights total 100.00. | Leads | Calculate | CRM-E-006 |
| CRM-BR-008 | A lead is `QUALIFIED` only when need, authority, budget, and timing are confirmed and fit is at or above the configured minimum. | Leads | Qualify | CRM-E-007 |
| CRM-BR-009 | A disqualification records a reason code, a note, and the deciding actor. | Leads | Disqualify | CRM-E-008 |
| CRM-BR-010 | A converted lead is immutable; later changes are made on the converted records. | Leads | Save | CRM-E-009 |
| CRM-BR-011 | A lead is converted at most once and a replay returns the original result. | Leads | Convert | CRM-E-009 |
| CRM-BR-012 | Lead conversion creates or links the account, contact, and opportunity atomically, or changes nothing. | Leads | Convert | CRM-E-010, CRM-E-011 |
| CRM-BR-013 | Duplicate detection runs on create and on change of any matching field and never merges automatically. | Duplicates | Save | CRM-E-036 |
| CRM-BR-014 | A merge requires a confirmed candidate, a score at or above the merge threshold, and approval by an actor other than the requester. | Duplicates | Merge | CRM-E-026, CRM-E-036 |
| CRM-BR-015 | Merge survivorship is field by field, the merged record becomes a tombstone, and a restore uses the pre-merge snapshot. | Duplicates | Merge | CRM-E-034 |
| CRM-BR-016 | A merge or restore is blocked while a legal hold applies to either record. | Duplicates | Merge | CRM-E-027 |
| CRM-BR-017 | An opportunity belongs to one active account and exactly one active stage of one pipeline. | Opportunities | Save | CRM-E-002 |
| CRM-BR-018 | A stage change satisfies the target stage entry criteria and records the reason and history. | Opportunities | Stage | CRM-E-013 |
| CRM-BR-019 | Probability defaults from the stage; an override stays within the configured limit and requires a reason and approval. | Opportunities | Save | CRM-E-014 |
| CRM-BR-020 | Expected value is a positive exact money amount; its currency never changes after the first quotation request. | Opportunities | Save | CRM-E-015 |
| CRM-BR-021 | A close date is not earlier than the opportunity creation date while the opportunity is open. | Opportunities | Save | CRM-E-016 |
| CRM-BR-022 | A `WON` opportunity has a confirmed SAL order or an approved manual-win evidence reference. | Opportunities | Close | CRM-E-017 |
| CRM-BR-023 | A `LOST` opportunity records a loss reason, a reason note, and a competitor where known. | Opportunities | Close | CRM-E-018 |
| CRM-BR-024 | A `WON`, `LOST`, or `ABANDONED` opportunity is immutable; a correction creates a linked reversal. | Opportunities | Save | CRM-E-043 |
| CRM-BR-025 | An open opportunity has exactly one forecast category: `PIPELINE`, `BEST_CASE`, `COMMITTED`, or `OMITTED`. | Forecast | Save | CRM-E-020 |
| CRM-BR-026 | A `COMMITTED` opportunity has a recorded customer commitment and manager approval when above the threshold. | Forecast | Save | CRM-E-020 |
| CRM-BR-027 | A forecast snapshot is frozen per period, scope, currency, and version and is never edited after freezing. | Forecast | Freeze | CRM-E-019 |
| CRM-BR-028 | Forecast totals use weighted values in one currency, and different currencies are never added. | Forecast | Calculate | CRM-E-015 |
| CRM-BR-029 | An activity has one owner, one due date, and exactly one related relationship record. | Activities | Save | CRM-E-021 |
| CRM-BR-030 | A completed activity records an outcome and a completion time. | Activities | Complete | CRM-E-022 |
| CRM-BR-031 | An overdue activity escalates to the owner's manager after the configured period and only once. | Activities | Monitor | CRM-E-021 |
| CRM-BR-032 | An interaction log is append-only; a correction adds a new entry and never overwrites the prior entry. | Activities | Save | CRM-E-034 |
| CRM-BR-033 | Territory rules are effective-dated and evaluated in ascending priority order. | Territories | Save | CRM-E-023 |
| CRM-BR-034 | Every assignable record resolves to exactly one territory and owner pool, or to the unassigned queue. | Territories | Assign | CRM-E-024 |
| CRM-BR-035 | A reassignment or delegation preserves the prior owner, the reason, and the effective period. | Territories | Reassign | CRM-E-021 |
| CRM-BR-036 | A conversion request is idempotent by key and payload hash, and a replay returns the original result. | Handoff | Send | CRM-E-010, CRM-E-011 |
| CRM-BR-037 | CRM never prices, taxes, discounts, confirms, fulfils, or invoices; those decisions belong to SAL and ACR. | Handoff | All | CRM-E-011 |
| CRM-BR-038 | A SAL status change never silently changes the opportunity amount, close date, stage, or outcome. | Handoff | Reconcile | CRM-E-039 |
| CRM-BR-039 | Marketing contact requires a granted consent for the purpose and channel, or an approved lawful basis. | Consent | Select | CRM-E-028 |
| CRM-BR-040 | Withdrawn consent, objection, and do-not-contact override every campaign and activity selection. | Consent | Select | CRM-E-029 |
| CRM-BR-041 | Consent evidence is retained for the configured period after withdrawal or expiry. | Consent | Retention | CRM-E-033 |
| CRM-BR-042 | The 360 view shows every external element with its source and freshness and never writes it back. | Customer 360 | View | CRM-E-042 |
| CRM-BR-043 | A campaign has a valid code, objective, start and end date, budget, currency, owner, and attribution model. | Campaigns | Save | CRM-E-031 |
| CRM-BR-044 | Attribution uses the configured model and window, and a member is attributed once per opportunity. | Campaigns | Attribute | CRM-E-032 |
| CRM-BR-045 | Every create, change, transition, override, conversion, merge, consent decision, export, and deletion is audited. | Audit | All | CRM-E-034 |
| CRM-BR-046 | Retention, legal hold, erasure, and anonymisation follow the approved policy for the jurisdiction. | Retention | Retention | CRM-E-033 |
| CRM-BR-047 | A data-subject request is completed or rejected within the configured response period and with evidence. | Privacy | Request | CRM-E-037 |
| CRM-BR-048 | Each business fact publishes one event with a stable identifier, version, and payload. | Events | Publish | CRM-E-038 |

### 4.2 Calculation Rules

#### CRM-CALC-001 — Lead score

**Formula:**

```text
score = ROUND_HALF_UP(fit_points + engagement_points + authority_points
                      + budget_points + timing_points, 0)
fit_points        ∈ 0..25
engagement_points ∈ 0..30
authority_points  ∈ 0..20
budget_points     ∈ 0..15
timing_points     ∈ 0..10
```

**Inputs:** The lead's assessed criterion values and the active scoring model.

**Rounding:** Half-up to an integer at the end of the sum; criterion points are integers.

**Grade:** `HOT` when score ≥ hot threshold, `WARM` when score ≥ warm threshold, otherwise `COLD`;
`UNSCORED` when no active model applies.

**Example:** Fit 20, engagement 24, authority 15, budget 10, timing 5 → 74; with hot 80 and warm 50 the
grade is `WARM`.

**Edge cases:** A missing criterion scores 0 and is flagged as incomplete. A criterion point above its
weight is rejected. A model whose weights do not total 100.00 is not activated.

#### CRM-CALC-002 — Weighted pipeline value

**Formula:**

```text
weighted_value = ROUND_HALF_UP(expected_value.amount × probability / 100,
                               MINOR_UNITS(expected_value.currency))
```

**Inputs:** Expected value as exact money, probability as a percentage from 0.00 to 100.00.

**Rounding:** Half-up at the currency's ISO 4217 minor units; probability is not rounded before use.

**Example:** AED 120,000.00 at 40.00% → AED 48,000.00.

**Edge cases:** Probability 0.00 produces 0.00; 100.00 produces the full amount. Values in different
currencies are never summed; each currency is reported separately.

#### CRM-CALC-003 — Forecast roll-up and variance

**Formula:**

```text
category_total(c) = SUM(expected_value.amount FOR open opportunities IN category c)
weighted_total    = SUM(weighted_value FOR open opportunities IN scope)
variance          = current_weighted_total − prior_frozen_weighted_total   // same currency
variance_pct      = ROUND_HALF_UP((variance / prior_frozen_weighted_total) × 100, 2)
```

**Inputs:** Open opportunities in the period and scope, their forecast category and weighted value, and
the prior frozen snapshot.

**Rounding:** Category totals at currency minor units; variance percentage at two decimal places.

**Example:** AED 36,000.00 + 40,000.00 + 180,000.00 + 12,000.00 = AED 268,000.00 against a prior
AED 250,000.00 → variance AED 18,000.00 and 7.20%.

**Edge cases:** When the prior total is zero, the percentage is not calculated and only the absolute
variance is shown. `OMITTED` opportunities contribute nothing. Closed opportunities are excluded.

#### CRM-CALC-004 — Campaign return

**Formula:**

```text
attributed_revenue = SUM(attributed opportunity revenue FOR the campaign)
return_ratio       = ROUND_HALF_UP((attributed_revenue − campaign_cost) / campaign_cost, 2)
return_pct         = ROUND_HALF_UP(return_ratio × 100, 1)
```

**Inputs:** Campaign cost in the campaign currency and attributed won-opportunity revenue in the same
currency. An opportunity in another currency is reported separately and excluded from the ratio.

**Rounding:** Ratio at two decimal places; percentage at one decimal place.

**Example:** Cost AED 40,000.00, attributed revenue AED 260,000.00 → ratio 5.50 and return 550.0%.

**Edge cases:** A zero cost returns no ratio and reports revenue only. A negative ratio is allowed and
reported as a loss. Revenue in another currency is reported separately and is not converted by CRM; a
tenant that requires conversion supplies the approved converted amount and its rate evidence.

#### CRM-CALC-005 — Opportunity age and staleness

**Formula:**

```text
age_days            = as_of − created_date
days_since_activity = as_of − DATE(last_activity_at), or age_days when no activity exists
stale               = status = OPEN
                      AND days_since_activity > stale_days
                      AND no activity is due after as_of
```

**Inputs:** Opportunity creation date, last activity time, open status, future activity count, and the
configured stale threshold.

**Rounding:** Whole calendar days.

**Example:** Created 2026-10-01, as of 2026-12-09 → 69 days; last activity 2026-11-01 → 38 days against a
threshold of 21 → stale.

**Edge cases:** A future planned activity prevents staleness. Closed opportunities are excluded. A time
zone difference uses the tenant's business calendar date.

#### CRM-CALC-006 — Duplicate match score

**Formula:**

```text
match_score = legal_name_match × 40 + tax_registration_match × 25
            + email_domain_match × 15 + phone_match × 10 + address_match × 10
```

**Inputs:** Normalised field values for the two records, where a match contributes the full field weight
and a mismatch contributes zero. Normalisation removes case, punctuation, spacing, and legal suffixes.

**Rounding:** Two decimal places; the score is a percentage from 0.00 to 100.00.

**Example:** Matching legal name (40), tax registration (25), and e-mail domain (15) → 80.00.

**Edge cases:** A missing field scores zero and is listed as unmatched. An exact tax-registration match is
strong evidence and is shown first in the matched-field list. A score below the candidate threshold opens
no candidate.

#### CRM-CALC-007 — Contact frequency eligibility

**Formula:**

```text
window_start = as_of − 29 days
contact_count = COUNT(marketing contacts FOR subject, purpose, channel
                      WHERE contacted_at BETWEEN window_start AND as_of)
eligible = contact_count < frequency_cap
```

**Inputs:** The subject, purpose, channel, contact history, and configured frequency cap.

**Rounding:** Whole contact events; the window is 30 calendar days inclusive.

**Example:** Four marketing contacts in the window against a cap of 4 → the fifth contact is not eligible.

**Edge cases:** Consent and suppression are checked before frequency. A withdrawn consent blocks
immediately regardless of count. Different purposes are counted separately. A transactional message is
not marketing and is outside the cap.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| CRM-VR-001 | The MDM partner reference is unique across active relationship accounts. | CRM-E-001 |
| CRM-VR-002 | The MDM customer is active and shared with the legal entity before the account becomes `ACTIVE`. | CRM-E-002 |
| CRM-VR-003 | The MDM contact belongs to the account's customer and has no other active CRM extension. | CRM-E-003 |
| CRM-VR-004 | A lead has at least one of e-mail or phone and a configured source. | CRM-E-004, CRM-E-005 |
| CRM-VR-005 | Score is an integer from 0 to 100 and the model weights total 100.00. | CRM-E-006 |
| CRM-VR-006 | Qualification has all four confirmations and a fit score at or above the minimum. | CRM-E-007 |
| CRM-VR-007 | Probability is between 0.00 and 100.00 and an override has a reason. | CRM-E-014 |
| CRM-VR-008 | Expected value is positive and its currency is an ISO 4217 code. | CRM-E-015 |
| CRM-VR-009 | Close date is not earlier than the creation date. | CRM-E-016 |
| CRM-VR-010 | The target stage belongs to the same pipeline and all entry criteria are met. | CRM-E-013 |
| CRM-VR-011 | Merge records are the same entity type and are not the same record. | CRM-E-025, CRM-E-026 |
| CRM-VR-012 | The merge approver differs from the requester. | CRM-E-026 |
| CRM-VR-013 | A granted consent has an evidence reference and a lawful basis. | CRM-E-028 |
| CRM-VR-014 | Campaign end date is on or after the start date and the budget is not negative. | CRM-E-031 |
| CRM-VR-015 | A data-subject request has a due date and a decision within the period. | CRM-E-037 |
| CRM-VR-016 | Every tenant-scoped record carries `tenant_id` and every money value is an exact decimal. | CRM-E-034 |

### 4.4 Error Catalog

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| CRM-E-001 | The MDM customer is already linked to another relationship account. | "This customer is already linked to an active relationship account." | Open the existing account or resolve the duplicate through a merge case. |
| CRM-E-002 | The MDM customer is inactive, merged, or not shared with the legal entity. | "The customer is not available for a new relationship record." | Ask the MDM steward to correct the customer status or sharing. |
| CRM-E-003 | The contact is not linked to a unique active MDM contact. | "The contact is missing, inactive, or already linked to another relationship record." | Select the correct contact or ask the MDM steward to create it. |
| CRM-E-004 | The lead has neither an e-mail address nor a phone number. | "A lead needs at least one contact channel." | Add an e-mail address or phone number. |
| CRM-E-005 | The lead source is missing or not configured. | "The lead source is not valid for this tenant." | Select a configured source or ask the administrator to add it. |
| CRM-E-006 | No active scoring model applies, or its weights are invalid. | "Lead scoring is unavailable or the model is invalid." | Activate a valid scoring model for the scope and date. |
| CRM-E-007 | Qualification criteria are incomplete or fit is below the minimum. | "The lead does not meet the qualification criteria." | Complete the missing evidence or keep the lead in progress. |
| CRM-E-008 | The disqualification reason is missing. | "A disqualification reason is required." | Record a reason code and a note. |
| CRM-E-009 | The lead is already converted. | "This lead has already been converted." | Open the converted account and opportunity. |
| CRM-E-010 | The conversion payload conflicts with the original request. | "The conversion request does not match the original request." | Use the original payload or create a new authorised request. |
| CRM-E-011 | The peer module rejected the conversion. | "The quotation or master-data request was rejected." | Correct the data or resolve the peer error, then retry. |
| CRM-E-012 | A credit hold blocks the quotation request. | "The customer is on credit hold; a quotation cannot be requested." | Ask ACR or the credit controller to review the hold. |
| CRM-E-013 | A stage entry criterion is not satisfied. | "The opportunity does not meet the requirements for this stage." | Complete the missing criterion or choose another stage. |
| CRM-E-014 | Probability is outside 0.00–100.00 or the override exceeds the permitted change. | "The probability is invalid or the override is not authorised." | Correct the probability or obtain an approved override. |
| CRM-E-015 | Expected value is not positive or the currency conflicts with the opportunity. | "The expected value or currency is invalid." | Correct the amount and currency. |
| CRM-E-016 | The close date is earlier than the creation date. | "The close date cannot be before the opportunity was created." | Correct the close date. |
| CRM-E-017 | A win has no confirmed order or approved manual evidence. | "A won opportunity requires a confirmed order or approved evidence." | Link the order or record the manual-win approval. |
| CRM-E-018 | A loss has no reason. | "A lost opportunity requires a loss reason." | Record the reason and, where known, the competitor. |
| CRM-E-019 | The forecast snapshot is frozen. | "This forecast version is frozen and cannot be edited." | Create a new forecast version. |
| CRM-E-020 | A committed forecast entry lacks the required approval. | "A committed forecast entry requires manager approval." | Obtain approval or use another forecast category. |
| CRM-E-021 | The owner, assignee, escalation manager, or related record is invalid or inactive. | "The selected owner or related record is not available." | Select an active owner and a valid record. |
| CRM-E-022 | The activity is already completed or cancelled, or the outcome is missing. | "The activity cannot be completed in its current state." | Reopen through an approved correction or record the outcome. |
| CRM-E-023 | Territory rules overlap with the same priority. | "Two active territories have the same priority and overlapping rules." | Change the priority or narrow the rules. |
| CRM-E-024 | No territory matches the record. | "No territory matched; the record is unassigned." | Assign a territory manually or extend the rules. |
| CRM-E-025 | The merge mixes different entity types. | "Only records of the same type can be merged." | Select records of the same type. |
| CRM-E-026 | The merge requester also approves, or the survivor is invalid. | "The merge approval is not valid." | Use a different approver and a valid survivor. |
| CRM-E-027 | A legal hold blocks the merge or restore. | "The record is under legal hold and cannot be merged or restored." | Ask the Data Protection Officer to review the hold. |
| CRM-E-028 | Consent is missing or the evidence is absent for the purpose and channel. | "Consent is not recorded for this purpose and channel." | Capture valid consent and evidence before contacting. |
| CRM-E-029 | The subject is suppressed, has objected, or the withdrawal reason is missing. | "The contact is suppressed or the withdrawal is incomplete." | Respect the suppression and record the reason. |
| CRM-E-030 | The contact frequency cap is exceeded. | "The contact frequency limit has been reached for this period." | Wait until the window clears or use another approved channel. |
| CRM-E-031 | Campaign dates or budget are invalid. | "The campaign dates or budget are invalid." | Correct the dates and budget. |
| CRM-E-032 | The attribution window is closed. | "The opportunity is outside the campaign attribution window." | Use the configured window or record a manual exception. |
| CRM-E-033 | Retention, legal hold, or the restore window blocks the operation. | "The operation is blocked by a retention or hold rule." | Review the retention policy with the Data Protection Officer. |
| CRM-E-034 | Required evidence is missing, or an audit entry is being edited. | "Required evidence is missing or the record is not editable." | Add the evidence; audit entries are append-only. |
| CRM-E-035 | The account hierarchy would create a cycle. | "The hierarchy change would create a cycle." | Choose a different parent. |
| CRM-E-036 | The duplicate score is below the merge threshold. | "The duplicate score is too low to merge." | Review the records manually or dismiss the candidate. |
| CRM-E-037 | A data-subject request passed its due date. | "The data-subject request is overdue." | Complete the request and record the reason for delay. |
| CRM-E-038 | A duplicate event identifier carries a different payload. | "An event with this identifier already exists with different content." | Correct the event or use a new identifier. |
| CRM-E-039 | The SAL quotation or order does not reconcile to the opportunity request. | "The quotation or order does not match the opportunity request." | Investigate the difference and record the resolution. |
| CRM-E-040 | The MDM golden record is unavailable. | "Customer master data is unavailable." | Retry later or use the approved standalone registry. |
| CRM-E-041 | SAL is unavailable. | "Sales is unavailable; the quotation request is pending." | Retain the request and retry or export the request file. |
| CRM-E-042 | An external context view is unavailable or stale. | "This section is currently unavailable or out of date." | Retry later; the remaining view stays usable. |
| CRM-E-043 | The record is closed or otherwise immutable. | "This record is closed and cannot be changed." | Create a linked reversal or a new record. |
| CRM-E-044 | An open duplicate candidate blocks conversion or merge. | "Resolve the open duplicate before continuing." | Review the candidate and merge or dismiss it. |

## 5. Algorithms

### 5.1 CRM-ALG-001 — Score and grade a lead

**Inputs:** Lead record, active scoring model, assessed criterion points, activity summary.

**Outputs:** Integer score, score grade, criterion breakdown, and model version.

**Preconditions:** The lead has a source and at least one contact channel; the model is `ACTIVE` for the
lead's scope and date.

**Postconditions:** The lead stores the score, grade, model reference, and breakdown; the grade matches
the configured thresholds.

```text
STEPS:
  1. LET model := ACTIVE model FOR lead.scope ON as_of
     IF model = null THEN RAISE CRM-E-006
  2. IF SUM(model.criteria.weight) <> 100.00 THEN RAISE CRM-E-006
  3. LET points := {}
  4. FOR EACH criterion IN model.criteria:
       LET value := assessed_points(lead, criterion.criterion_code)
       IF value < 0 OR value > criterion.weight THEN RAISE CRM-E-006
       SET points[criterion.criterion_code] := value
  5. LET score := ROUND_HALF_UP(SUM(points), 0)
  6. IF score >= model.hot_threshold THEN LET grade := HOT
     ELSE IF score >= model.warm_threshold THEN LET grade := WARM
     ELSE LET grade := COLD
  7. STORE lead.score := score, lead.score_grade := grade,
       lead.score_model_id := model.model_id, lead.breakdown := points
  8. RETURN {score, grade, points, model.version}
```

**Errors:** CRM-E-006, CRM-E-034.

**Example:** Fit 20, engagement 24, authority 15, budget 10, timing 5 → 74; hot 80 and warm 50 → `WARM`.

### 5.2 CRM-ALG-002 — Qualify and convert a lead

**Inputs:** Qualified lead, qualification evidence, duplicate candidates, MDM availability, conversion
key.

**Outputs:** Relationship account, relationship contact, opportunity, conversion request, or a rejection
with no partial records.

**Preconditions:** The lead is `QUALIFIED` and no conversion request exists for it.

**Postconditions:** The lead is `CONVERTED` and links to exactly one account, contact, and opportunity;
a replay returns the same result.

```text
STEPS:
  1. IF lead.status = CONVERTED THEN RAISE CRM-E-009
     IF lead.status <> QUALIFIED THEN RAISE CRM-E-007
  2. IF EXISTS conversion FOR lead THEN RETURN original_conversion
  3. IF NOT mdm_available AND NOT standalone_mode THEN RAISE CRM-E-040
  4. LET candidates := CRM-ALG-003(LEAD, lead)
     IF any candidate OPEN THEN RAISE CRM-E-044
  5. LET account_name := COALESCE(lead.company_name, lead.contact_name)
     IF lead.estimated_value = null OR lead.estimated_value.amount <= 0 THEN RAISE CRM-E-015
     IF lead.target_close_date = null THEN RAISE CRM-E-016
  6. LET partner := find_mdm_customer(account_name, lead.country_code, lead.email)
     IF partner = null THEN
       LET partner := request_mdm_customer(lead, idempotency_key = lead_id + ":MDM_CUSTOMER")
       IF partner.status <> ACCEPTED THEN RAISE CRM-E-011
  7. LET contact := find_mdm_contact(partner, lead.email, lead.phone)
     IF contact = null THEN
       LET contact := request_mdm_contact(partner, lead, idempotency_key = lead_id + ":MDM_CONTACT")
       IF contact.status <> ACCEPTED THEN RAISE CRM-E-011
  8. CREATE account(partner, owner := lead.owner, source := LEAD_CONVERSION)
  9. CREATE relationship_contact(contact, account, buying_role := OTHER)
 10. CREATE opportunity(account, name := account_name + " — " + lead.product_interest,
       stage := first_active_stage, owner := lead.owner, source := LEAD_CONVERSION,
       expected_value := lead.estimated_value, close_date := lead.target_close_date)
 11. CREATE conversion_request(LEAD_CONVERSION, key := lead_id + ":CONVERT",
       payload_hash := hash(lead), status := ACCEPTED, target := opportunity)
 12. SET lead.status := CONVERTED; SET lead.converted_* := created records
 13. EMIT evt.crm.lead.converted
 14. RETURN {account, contact, opportunity, conversion}
```

**Errors:** CRM-E-007, CRM-E-009, CRM-E-010, CRM-E-011, CRM-E-015, CRM-E-016, CRM-E-040, CRM-E-044.

**Example:** Lead L-1042 with no existing customer creates customer `CUS-000231`, contact `CON-000918`,
and opportunity `OPP-2027-0044` worth AED 150,000.00; a replay with the same key returns the same three
records.

### 5.3 CRM-ALG-003 — Detect duplicate relationship records

**Inputs:** Entity type, candidate record, comparison set, active matching rule, candidate threshold.

**Outputs:** Zero or more duplicate candidates with score, matched fields, and rule version.

**Preconditions:** The matching rule is active and the comparison set excludes the record itself.

**Postconditions:** At most one `OPEN` candidate exists per record pair; no merge is executed.

```text
STEPS:
  1. LET rule := ACTIVE matching_rule FOR entity_type
  2. LET normalised := NORMALISE(record, rule)
  3. LET candidates := []
  4. FOR EACH other IN comparison_set WHERE other.id <> record.id
       AND other.entity_type = entity_type:
       LET score := CRM-CALC-006(normalised, NORMALISE(other, rule))
       IF score >= rule.candidate_threshold THEN
         IF NOT EXISTS OPEN candidate FOR pair(record, other) THEN
           CREATE candidate(entity_type, left := record.id, right := other.id,
             match_score := score, matched_fields := rule.matched_fields,
             rule_version := rule.version, status := OPEN)
         APPEND candidate TO candidates
  5. RETURN candidates
```

**Errors:** CRM-E-034.

**Example:** Two accounts matching legal name, tax registration, and e-mail domain score 80.00 and open a
candidate; a pair scoring 60.00 against a threshold of 80.00 opens none.

### 5.4 CRM-ALG-004 — Merge relationship records with survivorship

**Inputs:** Confirmed candidate, survivor choice, field-level survivorship choices, approver, legal-hold
status.

**Outputs:** Executed merge case, tombstone record, re-pointed references, and audit evidence.

**Preconditions:** Both records exist, are the same entity type, and are not the same record; the match
score is at or above the merge threshold; no legal hold applies.

**Postconditions:** The survivor holds the chosen values; the merged record is a tombstone; every
reference points to the survivor; the pre-merge snapshot is retained.

```text
STEPS:
  1. IF candidate.entity_type NOT IN (ACCOUNT, CONTACT, LEAD) THEN RAISE CRM-E-025
  2. IF candidate.left_id = candidate.right_id THEN RAISE CRM-E-026
  3. IF candidate.match_score < merge_threshold THEN RAISE CRM-E-036
  4. IF legal_hold(candidate.left_id) OR legal_hold(candidate.right_id) THEN RAISE CRM-E-027
  5. IF approver = requester THEN RAISE CRM-E-026
  6. LET snapshot := SNAPSHOT(candidate.left, candidate.right)
  7. FOR EACH field IN survivorship:
       SET survivor.field := source_record(field).value
  8. RE-POINT opportunities, activities, campaign_members, consent_records, conversion_requests,
       and data_subject_requests FROM merged_id TO survivor_id
  9. SET merged_record.status := MERGED; SET merged_record.merged_into_id := survivor_id
 10. SET candidate.status := MERGED
 11. CREATE merge_case(status := EXECUTED, approved_by := approver,
       snapshot_hash := hash(snapshot), evidence_ref := evidence)
 12. EMIT evt.crm.account.merged
 13. RETURN merge_case
```

**Errors:** CRM-E-025, CRM-E-026, CRM-E-027, CRM-E-036.

**Example:** Account `ACC-0031` is merged into `ACC-0007`; three opportunities worth AED 420,000.00,
eleven activities, and two campaign memberships are re-pointed, and `ACC-0031` becomes a tombstone with
the pre-merge hash.

### 5.5 CRM-ALG-005 — Build a pipeline forecast snapshot

**Inputs:** Period, scope, open opportunities, prior frozen snapshot, currency filter.

**Outputs:** Forecast snapshot with category totals, weighted total, count, version, and hash.

**Preconditions:** The period is open and every included opportunity has a forecast category and a
probability.

**Postconditions:** The snapshot is `FROZEN` with a content hash and immutable totals; one version exists
per period and scope.

```text
STEPS:
  1. LET opportunities := OPEN opportunities FOR period, scope
  2. LET by_currency := GROUP opportunities BY expected_value.currency
  3. FOR EACH currency IN by_currency:
       LET totals := {pipeline: 0, best_case: 0, committed: 0, omitted: 0}
       LET weighted := 0
       FOR EACH opportunity IN by_currency[currency]:
         IF opportunity.forecast_category = OMITTED THEN CONTINUE
         SET totals[category] := totals[category] + opportunity.expected_value.amount
         SET weighted := weighted + CRM-CALC-002(opportunity)
       CREATE snapshot(period, scope, currency, totals, weighted_total := weighted,
         opportunity_count := COUNT, status := FROZEN, version := next_version,
         content_hash := hash(totals + weighted + count))
  4. IF prior snapshot EXISTS FOR THE SAME currency THEN
       SET variance := current.weighted_total − prior.weighted_total
       SET variance_pct := CRM-CALC-003(current, prior)
  5. RETURN snapshots, variance, variance_pct
```

**Errors:** CRM-E-015, CRM-E-019.

**Example:** AED 36,000.00 + 40,000.00 + 180,000.00 + 12,000.00 = AED 268,000.00 against a prior
AED 250,000.00 → variance AED 18,000.00 and 7.20%.

### 5.6 CRM-ALG-006 — Request a SAL quotation idempotently

**Inputs:** Opportunity, primary contact, legal entity, request payload, credit-check policy, conversion
key.

**Outputs:** Conversion request with status, target quotation reference, attempt count, and last error.

**Preconditions:** The opportunity is `OPEN` and the account is `ACTIVE`.

**Postconditions:** One quotation exists per key and payload hash; a changed payload never reuses the
key; the opportunity stores the quotation reference only after acceptance.

```text
STEPS:
  1. LET payload := {account, contact, legal_entity, currency, expected_value, close_date,
       validity_days, requirements, interest_lines}
  2. LET hash := HASH(payload)
  3. LET existing := FIND conversion WHERE key = conversion_key
  4. IF existing <> null THEN
       IF existing.payload_hash = hash THEN RETURN existing
       ELSE RAISE CRM-E-010
  5. IF credit_check_required THEN
       LET credit := EXT-CRM-ACR-01(account.partner_id, legal_entity, currency, as_of)
       IF credit.credit_status IN (HOLD, BLOCKED) THEN RAISE CRM-E-012
  6. CREATE conversion(status := PENDING, key, hash, attempts := 0)
  7. TRY
       SET conversion.status := SENT; SET attempts := attempts + 1
       LET response := EXT-CRM-SAL-01(payload, idempotency_key = key)
       IF response.status = ACCEPTED THEN
         SET conversion.status := ACCEPTED; SET target_id := response.quotation_id
         SET opportunity.sal_quotation_id := response.quotation_id
       ELSE
         SET conversion.status := REJECTED; SET last_error_code := response.error_code
     CATCH transport_error
       SET conversion.status := FAILED; SET last_error_code := CRM-E-041
  8. RETURN conversion
```

**Errors:** CRM-E-010, CRM-E-011, CRM-E-012, CRM-E-041.

**Example:** Request `OPP-2027-0044:QUOTE:8f2c…` for AED 150,000.00 returns quotation `QUO-2027-0117`;
a replay returns the same quotation and a changed amount raises CRM-E-010.

### 5.7 CRM-ALG-007 — Evaluate contact eligibility

**Inputs:** Subject, purpose, channel, consent records, suppression flag, contact history, frequency cap,
as-of date.

**Outputs:** Decision, reasons, and decision time.

**Preconditions:** The subject is a lead or contact and the purpose and channel are configured.

**Postconditions:** A decision is recorded; a blocked decision prevents any outbound selection.

```text
STEPS:
  1. IF subject.do_not_contact OR suppression(subject) THEN
       RETURN {BLOCKED_SUPPRESSION, reason: OBJECTION}
  2. LET consent := CURRENT consent FOR subject, purpose, channel ON as_of
  3. IF consent = null OR consent.status IN (WITHDRAWN, EXPIRED) THEN
       RETURN {BLOCKED_CONSENT, reason: NO_VALID_CONSENT}
  4. IF consent.lawful_basis = CONSENT AND consent.evidence_ref = null THEN
       RETURN {BLOCKED_CONSENT, reason: MISSING_EVIDENCE}
  5. IF purpose = MARKETING THEN
       LET count := CRM-CALC-007(subject, purpose, channel, as_of)
       IF count >= frequency_cap THEN RETURN {BLOCKED_FREQUENCY, count}
  6. RETURN {ELIGIBLE, consent_id, checked_at}
```

**Errors:** CRM-E-028, CRM-E-029, CRM-E-030.

**Example:** A contact with granted e-mail marketing consent, no suppression, and two contacts in the last
30 days against a cap of 4 is `ELIGIBLE`; a fifth contact against a cap of 4 is `BLOCKED_FREQUENCY`.

---

## 6. End-to-End Processes

### 6.1 CRM-PROC-001 — Inbound lead to qualified opportunity

**Purpose:** Turn an inbound enquiry into a scored, owned, qualified lead and then into an account,
contact, and opportunity.

**Trigger:** A web form, event list, referral, partner registration, or inbound call.

| Step | Actor | Action | Requirement | Output |
|---|---|---|---|---|
| 1 | System Actor | Capture the lead and request a score | CRM-FR-004, CRM-FR-005 | Lead in `NEW` |
| 2 | System Actor | Assign by territory rule and notify the owner | CRM-FR-027 | Owner and territory |
| 3 | Sales Representative | Make first contact within the target time | CRM-FR-022 | First-response time |
| 4 | Sales Representative | Record need, authority, budget, timing, and fit | CRM-FR-006 | Qualification evidence |
| 5 | Sales Manager | Review high-value or exception qualification | CRM-FR-006 | Approval where required |
| 6 | Sales Representative | Convert the qualified lead | CRM-FR-009 | Account, contact, opportunity |
| 7 | System Actor | Publish `evt.crm.lead.converted` | CRM-FR-042 | Event |

**Outcome:** A qualified lead becomes one opportunity with an owner, a value, a close date, and a next
activity. **Control:** No conversion without qualification evidence and duplicate review.

### 6.2 CRM-PROC-002 — Opportunity to quotation and order

**Purpose:** Move a qualified opportunity through the pipeline, request a SAL quotation, track the
outcome, and record a win only with order evidence.

**Trigger:** The customer requests an offer.

| Step | Actor | Action | Requirement | Output |
|---|---|---|---|---|
| 1 | Sales Representative | Confirm stage criteria and forecast category | CRM-FR-014, CRM-FR-019 | Stage and category |
| 2 | Sales Representative | Request the quotation with requirements and interest lines | CRM-FR-029 | Conversion request |
| 3 | System Actor | Check credit context when configured | CRM-FR-029 | Credit decision or `UNKNOWN` |
| 4 | SAL | Create and issue the quotation | EXT-CRM-SAL-01 | Quotation reference |
| 5 | System Actor | Reconcile quotation status and total | CRM-FR-030 | Reconciliation result |
| 6 | SAL | Record customer acceptance and confirm the order | EXT-CRM-SAL-01 | Order reference |
| 7 | Sales Representative | Record the win with order evidence | CRM-FR-017 | `WON` opportunity |
| 8 | System Actor | Publish `evt.crm.opportunity.won` | CRM-FR-042 | Event |

**Outcome:** The opportunity is won with a confirmed order reference and the forecast is updated.
**Control:** CRM never prices or confirms the order; a mismatch opens CRM-E-039.

### 6.3 CRM-PROC-003 — Monthly pipeline forecast

**Purpose:** Produce a comparable, frozen forecast per period and scope and explain the variance.

**Trigger:** The configured forecast submission date.

| Step | Actor | Action | Requirement | Output |
|---|---|---|---|---|
| 1 | Sales Representative | Review open opportunities and forecast categories | CRM-FR-019 | Category decisions |
| 2 | Sales Representative | Submit the forecast | CRM-FR-020 | `SUBMITTED` snapshot |
| 3 | Sales Manager | Review committed entries and approve exceptions | CRM-FR-019 | Approvals |
| 4 | Sales Manager | Freeze the snapshot | CRM-FR-020 | `FROZEN` version |
| 5 | Sales Operations Analyst | Compare to the prior version and explain variance | CRM-FR-021 | Variance analysis |
| 6 | Internal Auditor | Sample committed evidence | CRM-FR-039 | Audit evidence |

**Outcome:** One frozen snapshot per period and scope, with a variance explanation. **Control:** A frozen
snapshot is never edited; a new version supersedes it.

### 6.4 CRM-PROC-004 — Duplicate review and merge

**Purpose:** Resolve duplicate accounts, contacts, or leads without losing relationship history.

**Trigger:** A duplicate candidate is opened or a user reports a duplicate.

| Step | Actor | Action | Requirement | Output |
|---|---|---|---|---|
| 1 | System Actor | Detect and score the candidate | CRM-FR-010 | `OPEN` candidate |
| 2 | Data Steward | Review the matched fields and confirm or dismiss | CRM-FR-011 | `CONFIRMED` or `DISMISSED` |
| 3 | Data Steward | Choose the survivor and field-level values | CRM-FR-011 | Survivorship plan |
| 4 | Sales Manager | Approve the merge | CRM-FR-011 | Approval |
| 5 | System Actor | Execute the merge and re-point references | CRM-FR-011 | `EXECUTED` case |
| 6 | CRM Administrator | Restore if the merge is disputed | CRM-FR-012 | `RESTORED` case |
| 7 | System Actor | Publish `evt.crm.account.merged` | CRM-FR-042 | Event |

**Outcome:** One surviving relationship record with complete history and an auditable merge case.
**Control:** The requester never approves; a legal hold blocks execution.

### 6.5 CRM-PROC-005 — Campaign to attributed revenue

**Purpose:** Plan a campaign, select eligible members, record responses, and attribute won revenue.

**Trigger:** An approved marketing plan.

| Step | Actor | Action | Requirement | Output |
|---|---|---|---|---|
| 1 | Marketing Manager | Create the campaign with budget and dates | CRM-FR-036 | `PLANNED` campaign |
| 2 | Marketing Manager | Select eligible members | CRM-FR-037, CRM-FR-034 | Campaign members |
| 3 | Sales Representative | Record responses and follow-up | CRM-FR-037 | Responses |
| 4 | Marketing Manager | Complete the campaign | CRM-FR-036 | `COMPLETED` campaign |
| 5 | System Actor | Attribute won revenue under the configured model | CRM-FR-038 | Attribution records |
| 6 | Sales Operations Analyst | Review cost, revenue, and return | CRM-FR-038 | Campaign return |

**Outcome:** Campaign cost, attributed revenue, and return with a member-level audit trail.
**Control:** Suppressed contacts are excluded before selection; attribution respects the window.

### 6.6 CRM-PROC-006 — Consent withdrawal and suppression

**Purpose:** Honour a withdrawal or objection quickly and prove that contact stopped.

**Trigger:** A customer withdraws consent, objects, or asks not to be contacted.

| Step | Actor | Action | Requirement | Output |
|---|---|---|---|---|
| 1 | Customer or Sales Representative | Submit the withdrawal or objection | CRM-FR-035 | Request |
| 2 | CRM Administrator | Record the withdrawal and reason | CRM-FR-035 | `WITHDRAWN` record |
| 3 | System Actor | Apply suppression to every covered channel | CRM-FR-034 | Blocked eligibility |
| 4 | System Actor | Remove the subject from active campaigns | CRM-FR-037 | `REMOVED` members |
| 5 | Data Protection Officer | Review evidence and retention | CRM-FR-039 | Audit evidence |
| 6 | System Actor | Publish `evt.crm.consent.changed` | CRM-FR-042 | Event |

**Outcome:** No further contact on the covered channels and a retained withdrawal record.
**Control:** Suppression cannot be overridden by a campaign or a sales activity.

### 6.7 CRM-PROC-007 — Data-subject request

**Purpose:** Respond to access, rectification, erasure, portability, or objection within the response
period.

**Trigger:** A data-subject request is received.

| Step | Actor | Action | Requirement | Output |
|---|---|---|---|---|
| 1 | CRM Administrator | Record the request and calculate the due date | CRM-FR-041 | `OPEN` request |
| 2 | Data Protection Officer | Confirm identity and scope | CRM-FR-041 | Verified request |
| 3 | CRM Administrator | Assemble or apply the extract, correction, or erasure | CRM-FR-041 | Extract or change |
| 4 | Data Protection Officer | Check legal hold and retention exceptions | CRM-FR-040 | Decision |
| 5 | CRM Administrator | Complete or reject with evidence | CRM-FR-041 | `COMPLETED` or `REJECTED` |
| 6 | Internal Auditor | Review overdue and rejected requests | CRM-FR-041 | Audit sample |

**Outcome:** A completed or reasoned rejection within the due date, with evidence.
**Control:** Erasure never overrides a legal hold or a statutory retention obligation.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: MDM and SAL, represented by the local views in §2.2 and the contracts in
§7.2 and §7.3. Optional peers: ACR, HLP, DOC, and HRS; their degraded modes are in §7.7. Every external
entity used normatively has a local view in §2.2. Every event, status, error, and convention used
normatively is defined in this file.

CRM owns the relationship extension, leads, scoring models, opportunities, pipeline stages, activities,
territories, conversion requests, forecast snapshots, campaigns, campaign members, consent records,
duplicate candidates, merge cases, and data-subject requests. It does not own customer identity, prices,
quotations, orders, invoices, credit decisions, support tickets, stored documents, employee records, or
journals.

| Data | Owner | CRM access | CRM write behavior |
|---|---|---|---|
| Relationship accounts, contacts, leads, opportunities, stages, activities, territories, forecasts, campaigns, consent, merge cases | CRM | Read and write | CRM is the sole writer. |
| Customer and contact golden record, addresses, tax registrations, payment terms | MDM | Read-only view; create request through EXT-CRM-MDM-02 | Never updated directly by CRM. |
| Quotation, order, price, discount, tax, delivery | SAL | Read-only view; quotation request through EXT-CRM-SAL-01 | Never priced or confirmed by CRM. |
| Credit limit, exposure, invoices, dunning, collections | ACR | Read-only view | Never written by CRM. |
| Support tickets, service levels, satisfaction | HLP | Read-only view | Never written by CRM. |
| Documents, versions, retention of the stored file | DOC | Store request and read reference | Metadata only in CRM. |
| Sales employee, manager, team, employment status | HRS | Read-only view | Never written by CRM. |
| Journals, ledger accounts, periods, financial statements | GNL | None | CRM posts nothing. |
| Supplier invoices | ACP | None | No interface. |
| Payroll and pay results | PYR | None | No interface. |

### 7.2 Required Inbound Interfaces

#### EXT-CRM-MDM-01 — Consume the customer and contact golden record (v1.0.0)

- **Direction:** Inbound request/response (MDM → CRM).
- **Dependency:** Required.
- **Owner:** MDM.
- **Consumer:** CRM.
- **Purpose:** Supply the customer and contact identity, status, currency, country, addresses, and
  record hash that CRM references from a relationship account or contact.
- **Trigger:** Account or contact creation, a scheduled daily refresh, or a resynchronisation request.
- **Request:** `{"tenant_id": "uuid", "legal_entity_id": "uuid", "as_of": "2026-12-09", "partner_ids": [], "contact_ids": []}`
- **Response:**

```json
{
  "snapshot_id": "uuid",
  "as_of": "2026-12-09",
  "records": [
    {
      "partner_id": "uuid",
      "partner_number": "CUS-000118",
      "legal_name": "Example Retail LLC",
      "status": "ACTIVE",
      "default_currency": "AED",
      "registration_country": "AE",
      "tax_registration_status": "VALID",
      "group_id": "uuid",
      "contacts": [
        {"contact_id": "uuid", "full_name": "Layla Hassan", "job_title": "Procurement Director", "email": "layla@example.com", "phone": "+971500000000", "status": "ACTIVE"}
      ],
      "record_hash": "hex64"
    }
  ],
  "snapshot_hash": "hex64"
}
```

- **Success result:** CRM stores the local customer and contact view, the snapshot hash, and the as-of
  time; the account remains `ACTIVE` only when the customer is active.
- **Business errors:** CRM-E-002 customer inactive; CRM-E-040 master data unavailable; CRM-E-034 hash or
  record count mismatch.
- **Idempotency:** The key is `snapshot_id`; a replay returns the same snapshot and stores no duplicate
  view.
- **Timing:** Before an account becomes `ACTIVE`, on change, and daily.
- **Standalone stub:** A manual customer and contact registry with the same fields and a deterministic
  hash; it supports active, inactive, and merged fixtures.
- **Data ownership:** MDM owns identity and contact data. CRM stores the local view, the snapshot hash,
  and its relationship extension and never writes MDM fields.
- **Conformance scenarios:**
  1. An active customer with one active contact is accepted, and the account shows the copied name and
     currency.
  2. A customer whose status is `INACTIVE` is accepted into the view but cannot back an `ACTIVE` account;
     CRM-E-002 is recorded.
  3. A replay with the same `snapshot_id` returns the same view and hash; a snapshot with a mismatched row
     count or hash is rejected with CRM-E-034 and the prior view stays current.

### 7.3 Provided Outbound Interfaces

#### EXT-CRM-MDM-02 — Request customer or contact creation (v1.0.0)

- **Direction:** Outbound request/response (CRM → MDM).
- **Dependency:** Required for conversion when no golden record exists.
- **Owner:** MDM.
- **Consumer:** CRM.
- **Purpose:** Ask MDM to create a customer or contact from a converted lead, or to link an existing
  record, before CRM creates the relationship account or contact.
- **Trigger:** A qualified lead is converted and no matching MDM record exists.
- **Request:**

```json
{
  "request_id": "uuid",
  "idempotency_key": "LEAD-1042:MDM_CUSTOMER",
  "legal_entity_id": "uuid",
  "party_type": "ORGANIZATION",
  "legal_name": "Example Retail LLC",
  "registration_country": "AE",
  "default_currency": "AED",
  "contact": {"full_name": "Layla Hassan", "email": "layla@example.com", "phone": "+971500000000"},
  "source_reference": "CRM-LEAD-1042"
}
```

- **Response:** `{"status": "ACCEPTED", "partner_id": "uuid", "partner_number": "CUS-000231", "contact_id": "uuid", "record_hash": "hex64"}`
- **Success result:** MDM creates or links the customer and contact and returns the golden-record
  identifiers.
- **Business errors:** CRM-E-010 payload conflict; CRM-E-011 MDM rejected the request; CRM-E-040 MDM
  unavailable.
- **Idempotency:** The key is `idempotency_key`; a replay returns the original partner and contact.
- **Timing:** Before the relationship account and contact are created in CRM.
- **Standalone stub:** A local registry that issues deterministic partner and contact identifiers from
  the idempotency key and rejects a changed payload.
- **Data ownership:** MDM owns the created record. CRM stores only the returned identifiers and its own
  extension.
- **Conformance scenarios:**
  1. A new company and contact are created once and returned with a partner number.
  2. A replay with the same key returns the same partner and contact and creates no duplicate.
  3. A replay with a changed legal name is rejected with CRM-E-010 and leaves the original record.

#### EXT-CRM-SAL-01 — Request a quotation and read its outcome (v1.0.0)

- **Direction:** Outbound request/response (CRM → SAL).
- **Dependency:** Required for quotation conversion.
- **Owner:** SAL.
- **Consumer:** CRM.
- **Purpose:** Ask SAL to create a quotation from an opportunity and return the quotation and order
  status without transferring pricing authority to CRM.
- **Trigger:** The sales representative requests a quotation or a scheduled reconciliation detects a
  status change.
- **Request:**

```json
{
  "request_id": "uuid",
  "idempotency_key": "OPP-2027-0044:QUOTE:8f2c",
  "opportunity_id": "uuid",
  "account_id": "uuid",
  "contact_id": "uuid",
  "legal_entity_id": "uuid",
  "currency": "AED",
  "expected_value": {"amount": "150000.00", "currency": "AED"},
  "close_date": "2027-03-31",
  "validity_days": 30,
  "requirements": "Two-year managed service with quarterly reviews",
  "interest_lines": [
    {"item_id": "uuid", "quantity": "12.0000", "uom_id": "uuid", "description": "Managed service seat"}
  ],
  "requested_by": "uuid"
}
```

- **Response:** `{"status": "ACCEPTED", "quotation_id": "uuid", "quotation_number": "QUO-2027-0117", "quotation_status": "DRAFT", "currency": "AED", "gross_total": {"amount": "150000.00", "currency": "AED"}, "valid_until": "2027-01-08", "order_id": null, "record_hash": "hex64"}`
- **Success result:** SAL creates one quotation and returns its identifier, number, status, total, and
  validity; CRM stores them as read-only references.
- **Business errors:** CRM-E-010 payload conflict; CRM-E-011 SAL rejected the request; CRM-E-012 credit
  hold; CRM-E-041 SAL unavailable.
- **Idempotency:** The key is `idempotency_key`; the same key and payload return the same quotation. A
  changed payload with the same key is rejected.
- **Timing:** Before the quotation is issued to the customer; status reconciliation runs daily and on
  demand.
- **Standalone stub:** A fixture SAL that accepts the payload, issues a deterministic quotation number,
  and returns draft, accepted, expired, rejected, and order-confirmed states from a scripted scenario.
- **Data ownership:** SAL owns prices, discounts, taxes, quotation validity, order confirmation, and
  fulfilment. CRM stores the quotation and order references and the requested context only.
- **Conformance scenarios:**
  1. A request for an AED 150,000.00 opportunity returns `QUO-2027-0117` in `DRAFT` and CRM stores the
     reference.
  2. A replay with the same key returns the same quotation and creates no second quotation.
  3. A request for a customer on credit hold returns `REJECTED` with CRM-E-012 and creates no quotation.

#### EXT-CRM-ACR-01 — Read the customer credit context (v1.0.0)

- **Direction:** Inbound response to an outbound request (CRM → ACR → CRM).
- **Dependency:** Optional; required only when the configured credit policy flags a quotation request.
- **Owner:** ACR.
- **Consumer:** CRM.
- **Purpose:** Supply an advisory credit status (`OK`, `WATCH`, `HOLD`, `BLOCKED`, or `UNKNOWN`), limit,
  exposure, and overdue amount for the customer so that the sales team sees risk before requesting a
  quotation.
- **Trigger:** A quotation request or a customer 360 view.
- **Request:** `{"customer_id": "uuid", "legal_entity_id": "uuid", "currency": "AED", "as_of": "2026-12-09"}`
- **Response:** `{"customer_id": "uuid", "credit_status": "OK", "credit_limit": {"amount": "50000.00", "currency": "AED"}, "exposure": {"amount": "42000.00", "currency": "AED"}, "overdue_amount": {"amount": "0.00", "currency": "AED"}, "checked_at": "2026-12-09T10:15:00+04:00", "view_hash": "hex64"}`
- **Success result:** CRM shows the credit context with its as-of time; it never changes a limit, hold, or
  exposure.
- **Business errors:** CRM-E-012 credit hold; CRM-E-042 ACR unavailable or stale.
- **Idempotency:** The key is `customer_id` and `as_of`; a replay returns the same view and hash.
- **Timing:** At quotation request when configured, and on the 360 view; a view older than the configured
  age is shown as stale.
- **Standalone stub:** A fixture credit profile with a configurable limit, exposure, overdue amount, and
  status; it returns `OK`, `WATCH`, `HOLD`, or `UNKNOWN`.
- **Data ownership:** ACR owns limits, exposure, invoices, dunning, and credit decisions. CRM stores the
  viewed status, amounts, and timestamp as advisory context only.
- **Conformance scenarios:**
  1. Limit AED 50,000.00, exposure AED 42,000.00, overdue AED 0.00 → `OK` and the 360 view shows the
     available credit.
  2. Status `HOLD` with a configured blocking policy blocks the quotation request with CRM-E-012.
  3. An unavailable ACR returns `UNKNOWN` with CRM-E-042 and the opportunity remains usable; a replay with
     the same `as_of` returns the same view and hash.

#### EXT-CRM-HLP-01 — Read the customer support history (v1.0.0)

- **Direction:** Inbound response to an outbound request (CRM → HLP → CRM).
- **Dependency:** Optional.
- **Owner:** HLP.
- **Consumer:** CRM.
- **Purpose:** Supply the open-ticket count, last ticket time, last severity, and last satisfaction score
  for the account so that the 360 view shows service context.
- **Trigger:** Customer 360 view or an account review.
- **Request:** `{"account_id": "uuid", "partner_id": "uuid", "as_of": "2026-12-09"}`
- **Response:** `{"open_ticket_count": 1, "last_ticket_at": "2026-12-02T09:30:00+04:00", "last_severity": "HIGH", "last_customer_satisfaction": "4.0", "view_hash": "hex64"}`
- **Success result:** CRM shows the support context with its as-of time and does not create or change a
  ticket.
- **Business errors:** CRM-E-042 HLP unavailable or stale.
- **Idempotency:** The key is `account_id` and `as_of`; a replay returns the same view and hash.
- **Timing:** On the 360 view; a view older than the configured age is shown as stale.
- **Standalone stub:** A fixture support history with open, closed, high-severity, and empty scenarios.
- **Data ownership:** HLP owns tickets, service levels, and satisfaction. CRM stores the summary and
  timestamp as advisory context only.
- **Conformance scenarios:**
  1. An account with one open high-severity ticket shows the count and last severity on the 360 view.
  2. An account with no tickets shows zero open tickets and no support signal.
  3. An unavailable HLP returns `UNKNOWN` with CRM-E-042 and the rest of the view remains usable; a replay
     with the same `as_of` returns the same view and hash.

#### EXT-CRM-DOC-01 — Store relationship documents and consent evidence (v1.0.0)

- **Direction:** Outbound request/response (CRM → DOC).
- **Dependency:** Optional; a local metadata register is the fallback.
- **Owner:** DOC.
- **Consumer:** CRM.
- **Purpose:** Store a proposal, signed acceptance, consent evidence, or correspondence and return a
  document identifier, version, content hash, and retention class.
- **Trigger:** A document is attached to an opportunity, campaign, or consent record.
- **Request:** `{"document_key": "CONSENT-2026-00417", "document_type": "CONSENT_EVIDENCE", "subject_type": "CONTACT", "subject_id": "uuid", "content_hash": "hex64", "retention_class": "CONSENT", "metadata": {"captured_at": "2026-12-09T09:00:00+04:00", "source": "WEB_FORM"}}`
- **Response:** `{"status": "STORED", "document_id": "uuid", "version": 1, "content_hash": "hex64", "stored_at": "2026-12-09T09:01:00+04:00"}`
- **Success result:** DOC stores the document and returns the identifier; CRM stores the reference and
  hash.
- **Business errors:** CRM-E-034 content hash mismatch; CRM-E-042 DOC unavailable.
- **Idempotency:** The key is `document_key` and `content_hash`; a replay returns the same document and
  version.
- **Timing:** At attachment or consent capture.
- **Standalone stub:** A metadata register that assigns deterministic document identifiers and stores the
  hash, type, subject, and retention class without storing the file.
- **Data ownership:** DOC owns the stored file, versioning, and retention execution. CRM owns the
  business reference and the consent decision.
- **Conformance scenarios:**
  1. Consent evidence with a matching hash is stored once and referenced on the consent record.
  2. A replay returns the same document and version and creates no duplicate.
  3. A hash mismatch is rejected with CRM-E-034, and the consent record remains without evidence until
     corrected.

#### EXT-CRM-HRS-01 — Read the sales employee and management hierarchy (v1.0.0)

- **Direction:** Inbound response to an outbound request (CRM → HRS → CRM).
- **Dependency:** Optional; a manual sales roster is the fallback.
- **Owner:** HRS.
- **Consumer:** CRM.
- **Purpose:** Supply the sales employee, user, manager, sales team, territory, and employment status
  used for ownership, escalation, and delegation.
- **Trigger:** Daily refresh, owner assignment, or an escalation check.
- **Request:** `{"employee_ids": [], "user_ids": [], "as_of": "2026-12-09"}`
- **Response:** `{"employees": [{"employee_id": "uuid", "user_id": "uuid", "manager_id": "uuid", "sales_team_id": "uuid", "territory_id": "uuid", "employment_status": "ACTIVE"}], "view_hash": "hex64"}`
- **Success result:** CRM refreshes the local sales roster and resolves owners and escalation managers.
- **Business errors:** CRM-E-021 owner or manager invalid; CRM-E-042 HRS unavailable.
- **Idempotency:** The key is `as_of` and the requested identifiers; a replay returns the same view.
- **Timing:** Daily and before an ownership or escalation decision.
- **Standalone stub:** A manual sales roster with employee, user, manager, team, and status fields.
- **Data ownership:** HRS owns the employee and reporting line. CRM stores the local view and uses it for
  assignment only.
- **Conformance scenarios:**
  1. An active sales employee with a manager is accepted and becomes assignable.
  2. An inactive employee is removed from assignment pools and existing owners are flagged.
  3. An unavailable HRS leaves the last view in place with its age and CRM-E-042; a replay with the same
     `as_of` returns the same roster.

### 7.4 Published Events

| Event | Trigger | Payload | Ordering key | Consumers |
|---|---|---|---|---|
| `evt.crm.lead.created` | A lead is captured. | `lead_id`, `lead_number`, `source`, `owner_id`, `country_code`, `created_at` | `tenant_id + lead_id` | SAL, audit |
| `evt.crm.lead.qualified` | A lead becomes qualified. | `lead_id`, `score`, `fit_score`, `owner_id`, `qualified_at` | `tenant_id + lead_id` | SAL, audit |
| `evt.crm.lead.converted` | A lead conversion commits. | `lead_id`, `account_id`, `contact_id`, `opportunity_id`, `conversion_id` | `tenant_id + lead_id` | SAL, ACR, audit |
| `evt.crm.opportunity.created` | An opportunity is created. | `opportunity_id`, `account_id`, `owner_id`, `expected_value`, `close_date` | `tenant_id + opportunity_id` | SAL, audit |
| `evt.crm.opportunity.stage_changed` | An opportunity changes stage. | `opportunity_id`, `from_stage`, `to_stage`, `probability`, `forecast_category`, `changed_at` | `tenant_id + opportunity_id` | SAL, audit |
| `evt.crm.opportunity.won` | An opportunity is won. | `opportunity_id`, `account_id`, `order_id`, `expected_value`, `close_date`, `closed_at` | `tenant_id + opportunity_id` | SAL, ACR, audit |
| `evt.crm.opportunity.lost` | An opportunity is lost. | `opportunity_id`, `account_id`, `loss_reason`, `competitor`, `closed_at` | `tenant_id + opportunity_id` | SAL, audit |
| `evt.crm.quotation.requested` | A quotation request is accepted or rejected. | `conversion_id`, `opportunity_id`, `sal_quotation_id`, `status`, `requested_at` | `tenant_id + conversion_id` | SAL, audit |
| `evt.crm.activity.completed` | An activity is completed. | `activity_id`, `related_object_type`, `related_object_id`, `owner_id`, `outcome`, `completed_at` | `tenant_id + activity_id` | HLP, audit |
| `evt.crm.account.merged` | A relationship merge executes. | `case_id`, `survivor_id`, `merged_id`, `entity_type`, `executed_at` | `tenant_id + case_id` | SAL, ACR, HLP, DOC, audit |
| `evt.crm.consent.changed` | A consent decision changes. | `subject_type`, `subject_id`, `purpose`, `channel`, `status`, `effective_at` | `tenant_id + subject_id + purpose + channel` | Marketing execution, audit |
| `evt.crm.campaign.completed` | A campaign is completed and attributed. | `campaign_id`, `cost`, `attributed_revenue`, `return_pct`, `completed_at` | `tenant_id + campaign_id` | Audit, sales operations |

Every event carries `event_id`, `event_type`, `version`, `tenant_id`, `occurred_at`, `key`, and
`payload`. A representative payload:

```json
{
  "event_id": "uuid",
  "event_type": "evt.crm.opportunity.won",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "occurred_at": "2026-12-09T11:30:00+04:00",
  "key": "tenant_id + opportunity_id",
  "payload": {
    "opportunity_id": "uuid",
    "account_id": "uuid",
    "order_id": "uuid",
    "expected_value": {"amount": "150000.00", "currency": "AED"},
    "close_date": "2027-03-31",
    "closed_at": "2026-12-09T11:30:00+04:00"
  }
}
```

### 7.5 Consumed Events

| Event | Source | Trigger | Reaction | Duplicate behavior |
|---|---|---|---|---|
| `evt.mdm.party.changed` | MDM | A customer version changes. | Refresh the local customer view and the account name snapshot; no identity write. | Same version is ignored. |
| `evt.mdm.party.merged` | MDM | A customer merge executes. | Re-point the relationship account to the survivor and open a CRM merge candidate when the account is duplicated. | Same merge is applied once. |
| `evt.mdm.party.deactivated` | MDM | A customer becomes inactive. | Mark the account `INACTIVE`, end open assignments, and block new opportunities. | Repeated deactivation is idempotent. |
| `evt.sal.quotation.created` | SAL | A quotation is created from a CRM request. | Link the quotation reference and refresh the 360 view. | Same quotation is linked once. |
| `evt.sal.quotation.accepted` | SAL | The customer accepts a quotation. | Update the opportunity quotation status and prompt the owner to record the win. | Same acceptance is ignored after the first. |
| `evt.sal.order.confirmed` | SAL | An order is confirmed. | Store the order reference and flag the opportunity as eligible for a win. | Same order is stored once. |
| `evt.acr.invoice.posted` | ACR | A customer invoice is posted. | Refresh the customer 360 revenue and credit context. | Same invoice is counted once. |
| `evt.acr.dunning.issued` | ACR | A dunning action is issued. | Flag the account health as `AMBER` or `RED` per policy and notify the owner. | Same dunning level is applied once per cycle. |
| `evt.hlp.ticket.opened` | HLP | A support ticket is opened. | Show the open ticket on the 360 view and flag account health. | Same ticket is counted once. |
| `evt.hlp.ticket.closed` | HLP | A support ticket is closed. | Refresh the 360 view and recalculate health. | Same closure is applied once. |
| `evt.doc.document.stored` | DOC | A document is stored. | Update the document reference and hash on the related record. | Same document version is ignored. |

**Event handling rules.** A consumer compares the event identifier with the last applied identifier and
ignores an exact duplicate. An event older than the last applied version for the same ordering key is
ignored and the current view is refreshed from the source. An unknown event type is retained in the
event log, is not applied, and is reported to the CRM Administrator. A consumed event never overwrites a
CRM-owned field; it changes only the local view or a derived flag.

### 7.6 General Ledger Posting Contract

**CRM posts no journal entries.** It owns no ledger account, journal, posting template, accounting
period, debit, credit, tax line, or reconciliation account. No CRM business event has an accounting
consequence, and no journal payload is defined by this specification.

The commercial handoff is a chain in which each module owns its own step:

1. **CRM → SAL.** CRM supplies the opportunity context, account and contact references, currency,
   expected value, close date, requirements, and optional interest lines through EXT-CRM-SAL-01. SAL owns
   pricing, discounts, tax determination, quotation validity, order confirmation, delivery, and the
   revenue handoff. CRM records the returned quotation and order references as read-only values.
2. **SAL → ACR.** SAL requests the customer invoice from ACR on its own contract. ACR owns the
   receivable, credit exposure, dunning, and the revenue and receivable posting to GNL. CRM neither
   requests nor observes that journal.
3. **CRM → ACR.** CRM reads the advisory credit context through EXT-CRM-ACR-01. A credit hold, limit, or
   exposure decision remains an ACR decision; CRM only records the viewed status and timestamp.

What CRM exports instead of a journal:

| Export | Content | Purpose |
|---|---|---|
| Forecast snapshot | Period, scope, currency, category totals, weighted total, version, hash | Management forecast evidence |
| Pipeline report | Opportunity, stage, probability, expected value, close date, owner | Sales management and audit |
| Conversion evidence | Conversion request, payload hash, peer target, attempts, result | Interface reconciliation |
| Consent evidence | Consent decision, purpose, channel, lawful basis, source, evidence reference | Privacy compliance |

If a consumer asks CRM for a journal, the answer is always "not owned". A journal request is routed to
SAL for a quotation or order consequence and to ACR for an invoice or credit consequence.

### 7.7 Standalone and Degraded Modes

| Missing peer | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| MDM | Manual customer and contact registry with deterministic identifiers; provisional accounts are visibly flagged. | Local view, snapshot hash, provisional flag, conversion request. | Standalone acceptance only; production conversion requires MDM. |
| SAL | Quotation-request file export; quotation and order status maintained manually with an evidence reference. | Request payload, export file hash, manual status, evidence. | Allowed; the opportunity is visibly marked as not integrated. |
| ACR | Credit context shown as `UNKNOWN`; no blocking credit check. | Last viewed credit status and age, or `UNKNOWN`. | Allowed; the sales team confirms credit with ACR outside CRM. |
| HLP | Support context shown as unavailable; account health uses CRM signals only. | Last support summary and age, or `UNKNOWN`. | Allowed. |
| DOC | Metadata-only document register with a local reference and hash. | Document type, subject, hash, retention class, local reference. | Allowed for development and for tenants without DOC. |
| HRS | Manual sales roster with employee, manager, team, and status. | Roster, effective date, owner history. | Allowed; the roster is maintained by the CRM Administrator. |

A degraded mode is visible on every affected record, report, and event. CRM never presents fixture or
manual data as authoritative peer data, and never fabricates a quotation, credit decision, ticket, or
document.

### 7.8 Contract Test Scenarios

1. **Golden record:** An active MDM customer is linked to a new account; a duplicate link raises
   CRM-E-001.
2. **Lead capture and score:** A web lead with fit 20, engagement 24, authority 15, budget 10, and
   timing 5 scores 74 and grades `WARM`.
3. **Qualification:** Missing budget evidence raises CRM-E-007; complete evidence with fit 70 qualifies.
4. **Conversion idempotency:** The first conversion creates one account, contact, and opportunity; a
   replay with the same key returns the same records; a changed payload raises CRM-E-010.
5. **Duplicate and merge:** A pair scoring 80.00 opens a candidate; approval by the requester raises
   CRM-E-026; a legal hold raises CRM-E-027; restore returns the pre-merge values.
6. **Pipeline value:** AED 120,000.00 at 40.00% weighs AED 48,000.00; a second currency is reported
   separately.
7. **Forecast freeze:** A snapshot with weighted total AED 268,000.00 freezes once; an edit raises
   CRM-E-019; a new version supersedes the old one.
8. **Quotation handoff:** SAL returns `QUO-2027-0117`; a replay returns the same quotation; a credit hold
   raises CRM-E-012.
9. **Consent:** A granted e-mail marketing consent makes the contact eligible; withdrawal makes the next
   decision `BLOCKED_CONSENT`; a fifth contact against a cap of 4 is `BLOCKED_FREQUENCY`.
10. **Campaign return:** Cost AED 40,000.00 and attributed revenue AED 260,000.00 produce a return of
    550.0%; an opportunity won outside the 90-day window is excluded with CRM-E-032.
11. **Data-subject request:** A request received on 2026-12-09 with a 30-day period is due on 2027-01-08;
    an erasure under legal hold is rejected with CRM-E-033.
12. **Degraded mode:** With SAL unavailable, a quotation request is stored as `FAILED`, a request file is
    exported, and CRM-E-041 is shown without losing the opportunity.

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| CRM-RPT-001 | Pipeline by stage and owner | Opportunity | Period, owner, team, territory, currency | Opportunity, account, stage, probability, expected value, weighted value, close date, age | Proves the open pipeline equals the sum of open opportunities. |
| CRM-RPT-002 | Forecast versus commit and actual | Period × scope | Period, scope, currency, version | Committed, best case, pipeline, omitted, weighted total, prior total, variance, variance % | Reconciles the frozen forecast to the opportunity roll-up. |
| CRM-RPT-003 | Lead funnel and conversion | Lead cohort | Period, source, owner, segment | Captured, working, qualified, converted, disqualified, conversion rate, median age | Proves each converted lead has one opportunity. |
| CRM-RPT-004 | Lead source and campaign return | Campaign or source | Period, campaign, source, currency | Members, responses, leads, opportunities, wins, cost, attributed revenue, return | Reconciles campaign cost and attributed revenue. |
| CRM-RPT-005 | Activity register and overdue | Activity | Period, owner, type, status | Subject, related record, due date, status, outcome, days overdue, escalation | Proves every open opportunity has a next action. |
| CRM-RPT-006 | Opportunity aging and stalled deals | Opportunity | As-of date, owner, stage, threshold | Opportunity, stage entered, last activity, age, days since activity, stale flag | Identifies stalled pipeline for review. |
| CRM-RPT-007 | Win/loss analysis | Closed opportunity | Period, owner, segment, reason | Opportunity, account, outcome, expected value, loss reason, competitor, cycle days | Proves closed opportunities have evidence. |
| CRM-RPT-008 | Account 360 summary | Account | Account, as-of date | Owner, segment, tier, health, open opportunities, last activity, open tickets, credit status, documents | Reconciles the 360 view to its sources. |
| CRM-RPT-009 | Duplicate and merge register | Candidate or merge case | Period, entity type, status | Records, score, matched fields, status, requester, approver, executed date, restore status | Proves every merge is approved and evidenced. |
| CRM-RPT-010 | Consent and contactability register | Subject × purpose × channel | Period, jurisdiction, purpose, channel | Subject, status, lawful basis, source, captured, expires, suppression, eligibility | Proves no ineligible subject is selected. |
| CRM-RPT-011 | Territory coverage and assignment | Territory × record | Period, territory, owner | Territory, priority, account count, opportunity value, unassigned count | Proves every assignable record has one owner or an unassigned reason. |
| CRM-RPT-012 | Conversion reconciliation CRM to SAL | Conversion request | Period, status, peer | Request, opportunity, payload hash, attempts, target, peer status, mismatch | Proves one target per request and no orphan quotation. |
| CRM-RPT-013 | Relationship data quality | Account or contact | Period, owner, segment | Missing fields, invalid codes, duplicate candidates, stale accounts, quality score | Drives data-quality remediation. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and shows its period, currency, and as-of time.
2. A report total reconciles to its source records; a mismatch is reported as a control exception, never
   smoothed.
3. A multi-currency report shows each currency separately and never adds amounts across currencies.
4. A historical report uses the stage, scoring model, consent record, territory, and campaign attribution
   effective on the reporting date. Opportunity age and staleness follow CRM-CALC-005.
5. A report never exposes consent evidence content, a full document, or personal data beyond the viewer's
   business need.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Account creation and ownership change | Sales Representative | Sales Manager | CRM Administrator | Internal Auditor |
| Lead qualification | Sales Representative | Sales Manager above threshold | Sales Representative | Internal Auditor |
| Probability override | Sales Representative | Sales Manager | Sales Representative | Internal Auditor |
| Quotation request | Sales Representative | Sales Manager above threshold | Sales Representative | Internal Auditor |
| Opportunity win with manual evidence | Sales Representative | Sales Manager | System Actor | Internal Auditor |
| Duplicate merge | Data Steward | CRM Administrator or Sales Manager, not the requester | Data Steward | Internal Auditor |
| Forecast freeze | Sales Representative | Sales Manager | Sales Operations Analyst | Internal Auditor |
| Campaign launch and budget | Marketing Manager | Sales Manager | Marketing Manager | Internal Auditor |
| Consent withdrawal | CRM Administrator | Data Protection Officer | CRM Administrator | Internal Auditor |
| Data-subject erasure | CRM Administrator | Data Protection Officer | CRM Administrator | Internal Auditor |

No actor may approve their own merge, probability override, manual win, committed forecast entry, or
data-subject decision. The Data Protection Officer is independent of sales management for consent and
privacy decisions.

### 9.2 Approval Matrix

| Item | Sales Representative | Sales Manager | CRM Administrator | Data Protection Officer | Sales Operations Analyst |
|---|---|---|---|---|---|
| Probability override within limit | Prepares | Required | Advisory | Not required | Not required |
| Probability override above limit | Prepares | Required | Required | Not required | Not required |
| Committed forecast above threshold | Prepares | Required | Advisory | Not required | Advisory |
| Manual win without SAL order | Prepares evidence | Required | Advisory | Not required | Advisory |
| Duplicate merge | Prepares | Approves when sales-owned | Approves otherwise | Not required | Not required |
| Campaign budget above threshold | Not required | Required | Advisory | Not required | Not required |
| Consent withdrawal | Records | Not required | Executes | Required | Not required |
| Data-subject erasure | Not required | Not required | Executes | Required | Not required |
| Retention disposal | Not required | Not required | Executes | Required | Not required |

### 9.3 Audit Trail

Every account, contact, lead, score, qualification, conversion, opportunity, stage transition,
probability override, forecast, activity, territory, campaign, consent, merge, restore, export, and
deletion records the actor, role, timestamp, tenant, object, prior and new values, reason, and evidence
reference. The audit trail is append-only. A converted lead, won or lost opportunity, frozen forecast,
executed merge, and consent decision are immutable; a correction creates a linked version, reversal, or
new record. Audit entries are retained for the configured period and are available to the Internal
Auditor and the Data Protection Officer.

### 9.4 Reconciliation and Period Controls

1. **Lead status:** captured = new + working + qualified + disqualified + converted + recycled.
2. **Pipeline:** open pipeline value = sum of open opportunity expected values, per currency; weighted
   value = sum of expected value × probability.
3. **Forecast:** frozen weighted total = the roll-up of the included opportunities at the snapshot time.
4. **Conversion:** total requests = accepted + rejected + failed + pending; every accepted request links
   exactly one SAL quotation, and a mismatch opens CRM-E-039.
5. **Consent:** every marketing-eligible contact has a current granted consent or an approved lawful basis;
   suppressed contacts are never eligible.
6. **Campaign:** attributed revenue = sum of attributed won opportunities within the attribution window;
   campaign cost is fully allocated.
7. **Period control:** forecast periods are opened, submitted, frozen, and superseded; a frozen version is
   never edited. Campaign periods are bounded by start and end dates. CRM has no accounting period and
   closes none.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Lead and qualification evidence | Configured lead retention months from last activity | Yes | Anonymise or dispose after the period. |
| Relationship account and contact extension | Life of the relationship plus the configured account retention period | Yes | The MDM golden record is retained by MDM. |
| Opportunity and conversion evidence | Configured period, not less than the commercial evidence period | Yes | Includes quotation and order references. |
| Activity and interaction log | Configured period | Yes | Append-only. |
| Consent and withdrawal evidence | Configured consent evidence period after withdrawal or expiry | Yes | Retained to prove lawful processing. |
| Campaign, membership, and attribution | Configured period | Yes | Includes cost and return. |
| Merge and restore evidence | Configured period | Yes | Includes pre-merge snapshot hash. |
| Data-subject request and response | Configured period | Yes | Includes decision, evidence, and overdue flag. |
| Audit trail | Configured period | Yes | Append-only. |

Lead, contact, and campaign data is personal data. Consent, notice, lawful basis, cross-border transfer,
and retention must be reviewed by the Data Protection Officer for each jurisdiction in which the tenant
operates. Retention periods are configuration, not universal legal advice.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| CRM-CFG-001 | Default opportunity currency | string(3) | AED | Tenant | Currency proposed for a new opportunity. |
| CRM-CFG-002 | Default pipeline | string(40) | STANDARD | Tenant | Pipeline assigned to a new opportunity. |
| CRM-CFG-003 | Lead candidate threshold | decimal(5,2) | 80.00 | Tenant | Minimum score for opening a duplicate candidate. |
| CRM-CFG-004 | Merge score threshold | decimal(5,2) | 85.00 | Tenant | Minimum score for a merge case. |
| CRM-CFG-005 | Lead hot threshold | integer | 80 | Tenant | Score at or above which a lead is `HOT`. |
| CRM-CFG-006 | Lead warm threshold | integer | 50 | Tenant | Score at or above which a lead is `WARM`. |
| CRM-CFG-007 | Qualification fit minimum | integer | 60 | Tenant | Minimum fit score for qualification. |
| CRM-CFG-008 | First-response target | duration (hours) | 24 | Tenant | Target time to first contact; reported, not blocking. |
| CRM-CFG-009 | Lead recycle cooling period | duration (days) | 90 | Tenant | Earliest date a disqualified lead may be recycled. |
| CRM-CFG-010 | Opportunity stale days | integer | 21 | Tenant | Days without activity before an opportunity is stale. |
| CRM-CFG-011 | Probability override limit | decimal(5,2) | 20.00 | Tenant | Maximum percentage-point change without higher approval. |
| CRM-CFG-012 | Forecast period | enum(MONTH/QUARTER) | QUARTER | Tenant | Forecast calendar. |
| CRM-CFG-013 | Forecast submission day | integer | 25 | Tenant | Day of the period when the forecast is due. |
| CRM-CFG-014 | Committed approval threshold | money | AED 100,000.00 | Tenant | Committed category above this value needs manager approval. |
| CRM-CFG-015 | Activity escalation days | integer | 2 | Tenant | Days overdue before manager escalation. |
| CRM-CFG-016 | Activity types | object | CALL, MEETING, TASK, EMAIL, VISIT, DEMO, FOLLOW_UP | Tenant | Allowed activity types. |
| CRM-CFG-017 | Territory evaluation order | enum(LOWEST_NUMBER_FIRST) | LOWEST_NUMBER_FIRST | Tenant | Order in which territory priorities are evaluated. |
| CRM-CFG-018 | Marketing consent required | bool | true | Jurisdiction | Whether marketing contact requires explicit consent. |
| CRM-CFG-019 | Contact frequency cap | integer | 4 | Tenant | Maximum marketing contacts per subject per 30 days. |
| CRM-CFG-020 | Attribution model | enum(FIRST_TOUCH/LAST_TOUCH/EVEN) | LAST_TOUCH | Tenant | Default campaign attribution model. |
| CRM-CFG-021 | Attribution window | duration (days) | 90 | Tenant | Maximum days from campaign end to won revenue. |
| CRM-CFG-022 | Consent evidence retention | duration (months) | 72 | Jurisdiction | Retention after withdrawal or expiry. |
| CRM-CFG-023 | Lead retention | duration (months) | 24 | Jurisdiction | Retention from the last lead activity. |
| CRM-CFG-024 | Account retention after inactivity | duration (months) | 60 | Jurisdiction | Retention of the CRM extension after the relationship ends. |
| CRM-CFG-025 | Data-subject response period | duration (days) | 30 | Jurisdiction | Due date for a data-subject request. |
| CRM-CFG-026 | Quotation request validity | duration (days) | 30 | Tenant | Validity passed to SAL with a quotation request. |
| CRM-CFG-027 | Credit check at quotation request | bool | false | Tenant | Whether a credit hold blocks a quotation request. |
| CRM-CFG-028 | Merge restore window | duration (days) | 30 | Tenant | Period in which a merge can be restored. |

Configuration changes are effective-dated, approved, and cited in every affected calculation, report, and
event. A jurisdiction-level value overrides a tenant default for subjects in that jurisdiction.

## 11. Edge Cases and Error Handling

1. **The same prospect arrives twice from two campaigns.** Two leads are captured with different sources.
   The duplicate rule opens a candidate against the existing lead; the second lead is linked to the
   candidate and is not converted until the duplicate is resolved.
2. **Lead conversion is requested while MDM is unavailable.** Conversion is blocked with CRM-E-040 and no
   provisional account is created unless standalone mode is explicitly enabled. When MDM returns, the
   conversion is retried with the original key.
3. **A merge is executed while open opportunities exist.** All opportunities, activities, campaign
   memberships, consent records, and conversion requests are re-pointed to the survivor in one business
   transaction; a failure rolls the whole merge back.
4. **An account hierarchy changes after opportunities exist.** Open opportunities stay with their account;
   the hierarchy only changes reporting and ownership, and the prior hierarchy is audited.
5. **A probability override is recorded after the forecast freeze.** The frozen snapshot does not change;
   the override affects the next version and is shown as a post-freeze adjustment.
6. **A SAL order total differs from the opportunity expected value.** The opportunity is not changed
   silently; a reconciliation case opens with CRM-E-039, and the owner records the commercial reason.
7. **A credit hold is discovered after the quotation request.** The request is not cancelled by CRM; the
   owner is notified, the credit context is refreshed, and SAL or ACR decides whether the order proceeds.
8. **A customer withdraws consent during an active campaign.** The member is removed immediately, the
   campaign selection is recalculated, and the campaign report shows the exclusion with its reason.
9. **An erasure request is received for a person with an open opportunity.** The erasure is assessed; the
   open commercial record may justify a documented retention exception, and the decision and evidence are
   stored.
10. **The forecast mixes AED and USD opportunities.** Each currency is reported separately; no converted
    total is produced unless an approved rate and rate date are recorded.
11. **A territory rule changes in the middle of a period.** Existing records are re-evaluated from the
    effective date; historical reports keep the territory that was effective on the record date.
12. **Two campaigns touch the same opportunity.** Attribution follows the configured model and window; an
    opportunity is attributed once per campaign and the total attributed revenue cannot exceed the
    opportunity revenue.
13. **The scoring model changes after a lead is captured.** The lead keeps the model version used at its
    last score; a re-score uses the active model and keeps the prior score in history.
14. **An owner leaves with open opportunities.** Reassignment is required before the owner is deactivated;
    any remaining records are reassigned to the manager with a reason and an audit entry.
15. **A consumed event arrives twice or out of order.** The event identifier and ordering key are checked;
    an exact duplicate is ignored and an older event does not overwrite a newer view.
16. **The same person is both a lead and a contact.** The duplicate rule links the records; consent is
    evaluated per purpose and channel across both records, and a withdrawal on one applies to both.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. MDM is the customer and contact master; CRM consumes a local view and never writes legal identity.
2. SAL is the only module that prices, quotes, confirms, and fulfils a sales order; ACR is the only module
   that owns credit and receivables.
3. A lead is personal data when it identifies a person, and a contact is personal data in every case;
   privacy controls therefore apply to both.
4. The organization sells through named sales teams with a manager hierarchy, and ownership is meaningful
   for accountability even when a territory also exists.
5. One consolidated CRM tenant serves all legal entities, with legal-entity filtering applied to
   opportunities, quotations, and reports.
6. Consent, notice, retention, and cross-border transfer rules are jurisdiction-specific and are supplied
   as approved configuration, not as universal requirements.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| CRM-OQ-001 | Which lawful basis applies to business-to-business marketing in each GCC jurisdiction? | Consent model, campaign eligibility, evidence. | Confirm with the Data Protection Officer and local counsel; configure per jurisdiction. |
| CRM-OQ-002 | How long may a lead be retained after its last activity? | Retention, erasure, pipeline history. | Set a jurisdiction-level retention period and anonymise rather than delete where analysis is needed. |
| CRM-OQ-003 | May CRM ask MDM to create a prospect before qualification, or only at conversion? | Master-data volume, duplicate risk, conversion flow. | Create only at conversion by default; allow early creation only with a steward-approved rule. |
| CRM-OQ-004 | Which forecast method and committed-entry authority apply to each sales team? | Forecast comparability and manager accountability. | Use one method per team, documented and effective-dated, with a named approver. |
| CRM-OQ-005 | Should attribution be first-touch, last-touch, or evenly shared? | Campaign return, budget decisions. | Choose one default per campaign type and record the model on every campaign. |
| CRM-OQ-006 | Are territories exclusive, or may overlay territories share credit? | Assignment, ownership, reporting. | Start exclusive; add overlay credit only with an approved rule and a clear primary owner. |
| CRM-OQ-007 | Does the account hierarchy belong to MDM or to CRM? | Duplicate hierarchy maintenance, consolidation reporting. | Keep the legal hierarchy in MDM and the relationship hierarchy in CRM, linked by partner reference. |
| CRM-OQ-008 | May a sales manager record a manual win when SAL is absent? | Revenue evidence, audit, forecast accuracy. | Allow only with manager approval and a stored order or contract reference; flag the record as manual. |
| CRM-OQ-009 | What consent, quiet-hour, and opt-out rules apply to WhatsApp and SMS? | Channel eligibility and campaign design. | Confirm per jurisdiction and per channel provider; store channel-specific consent. |
| CRM-OQ-010 | Which data-subject rights apply to leads that never became customers? | Access, erasure, objection, retention. | Apply the same request workflow; record any lawful retention exception with evidence. |
| CRM-OQ-011 | How long may a merge be reversed, and what happens after the restore window? | Data integrity, audit, dispute handling. | Keep a 30-day restore window by default; after that, require a governed data-correction case. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | CRM documentation, Odoo 18 | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/sales/crm.html | Lead and opportunity concepts, pipeline stages, activities, and forecast language | 2026-12-09 |
| S2 | Merge similar leads and opportunities, Odoo 18 | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/sales/crm/pipeline/merge_similar.html | Duplicate detection and merge concepts for relationship records | 2026-12-09 |
| S3 | Pipeline Analysis, Odoo 18 | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/sales/crm/performance/win_loss.html | Pipeline analysis, won and lost outcomes, and stage reporting | 2026-12-09 |
| S4 | Lead, ERPNext documentation | Frappe Technologies | https://docs.frappe.io/erpnext/lead | Lead capture, source, status, assignment, and conversion concepts | 2026-12-09 |
| S5 | Opportunity, ERPNext documentation | Frappe Technologies | https://docs.frappe.io/erpnext/opportunity | Opportunity amount, probability, source, lost reason, and quotation linkage | 2026-12-09 |
| S6 | Capture forecast category for opportunity | Microsoft | https://learn.microsoft.com/en-us/dynamics365/sales/capture-forecast-category-opportunity | Forecast categories, confidence levels, and automatic won/lost categories | 2026-12-09 |
| S7 | Data protection laws | UAE Government | https://u.ae/en/about-the-uae/digital-uae/data/data-protection-laws | Consent, objection, correction, restriction, and cross-border transfer concepts | 2026-12-09 |

No source code, repository, database schema, private interface, or internal vendor design document was
used. Feature names in the sources are descriptive; the requirements are original business analysis.

### 13.2 Derivation Notes

1. **(S)** Public CRM documentation describes a lead as an unqualified contact or organization and an
   opportunity as a qualified pursuit with an amount, probability, close date, and stage. CRM adopts the
   same business distinction but defines its own evidence, scoring, and conversion controls.
2. **(S)** Public documentation describes duplicate detection and merging of similar leads and
   opportunities, including the warning that merging is not automatically safe. CRM turns this into a
   reviewed candidate, an approval rule, field-level survivorship, and a reversible merge case.
3. **(S)** Public documentation describes forecast categories such as pipeline, best case, and committed,
   with won and lost derived from closing the opportunity. CRM adopts the confidence-band idea and adds
   frozen snapshots, versioning, and variance analysis.
4. **(S)** Public privacy guidance describes consent, objection, correction, restriction, and cross-border
   transfer rights. CRM implements these as purpose- and channel-specific consent records, suppression,
   retention, and a data-subject request workflow.
5. **(D)** The separation between the MDM golden record and the CRM relationship extension is the project's
   own boundary decision. It prevents CRM from becoming a second customer master and keeps legal identity
   under master-data governance.
6. **(D)** The conversion request, idempotency key, payload hash, and reconciliation case are the project's
   own design for a reliable commercial handoff between CRM and SAL.
7. **(D)** The lead score, weighted pipeline value, forecast variance, campaign return, staleness, duplicate
   match, and frequency-cap formulas are the project's own business calculations, stated with exact
   decimal and rounding rules.
8. **(D)** The territories, assignment rules, delegation, and ownership history are the project's own
   accountability model; they are deliberately independent of the MDM hierarchy.
9. **(D)** The distinction between consent, lawful basis, suppression, and frequency is the project's own
   privacy control model. It is stricter than a simple opt-in flag and is designed to survive audit.
10. **(D)** The no-journal boundary is deliberate: CRM supplies commercial context and evidence, while SAL
    and ACR own the priced transaction and its accounting consequence.

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| CRM-FR-001 | Create a relationship account | Must | 3.1 |
| CRM-FR-002 | Maintain a relationship contact | Must | 3.1 |
| CRM-FR-003 | Maintain the account hierarchy and ownership | Must | 3.1 |
| CRM-FR-004 | Capture a lead | Must | 3.2 |
| CRM-FR-005 | Score a lead | Must | 3.2 |
| CRM-FR-006 | Qualify a lead | Must | 3.2 |
| CRM-FR-007 | Disqualify a lead | Must | 3.2 |
| CRM-FR-008 | Maintain a lead-scoring model | Should | 3.2 |
| CRM-FR-009 | Convert a qualified lead | Must | 3.3 |
| CRM-FR-010 | Detect duplicate relationship records | Must | 3.3 |
| CRM-FR-011 | Review and execute a relationship merge | Must | 3.3 |
| CRM-FR-012 | Restore a merged relationship record | Should | 3.3 |
| CRM-FR-013 | Create an opportunity | Must | 3.4 |
| CRM-FR-014 | Progress an opportunity through stages | Must | 3.4 |
| CRM-FR-015 | Calculate stage probability | Must | 3.4 |
| CRM-FR-016 | Set expected value and close date | Must | 3.4 |
| CRM-FR-017 | Record a won opportunity | Must | 3.4 |
| CRM-FR-018 | Record a lost opportunity | Must | 3.4 |
| CRM-FR-019 | Assign a forecast category | Must | 3.5 |
| CRM-FR-020 | Submit and freeze a forecast snapshot | Must | 3.5 |
| CRM-FR-021 | Roll up the pipeline forecast | Must | 3.5 |
| CRM-FR-022 | Schedule an activity | Must | 3.6 |
| CRM-FR-023 | Complete an activity | Must | 3.6 |
| CRM-FR-024 | Escalate an overdue activity | Should | 3.6 |
| CRM-FR-025 | Log a customer interaction | Should | 3.6 |
| CRM-FR-026 | Define a territory | Must | 3.7 |
| CRM-FR-027 | Assign records by territory rule | Must | 3.7 |
| CRM-FR-028 | Delegate and reassign ownership | Should | 3.7 |
| CRM-FR-029 | Request a quotation for an opportunity | Must | 3.8 |
| CRM-FR-030 | Reconcile the SAL quotation and order outcome | Must | 3.8 |
| CRM-FR-031 | Retry a failed conversion idempotently | Must | 3.8 |
| CRM-FR-032 | Assemble the customer 360 view | Must | 3.9 |
| CRM-FR-033 | Record consent and channel preferences | Must | 3.10 |
| CRM-FR-034 | Enforce contact eligibility | Must | 3.10 |
| CRM-FR-035 | Withdraw consent and record an objection | Must | 3.10 |
| CRM-FR-036 | Create a campaign | Should | 3.11 |
| CRM-FR-037 | Manage campaign membership | Should | 3.11 |
| CRM-FR-038 | Attribute and measure campaign return | Should | 3.11 |
| CRM-FR-039 | Audit relationship changes | Must | 3.12 |
| CRM-FR-040 | Retain and dispose relationship data | Must | 3.12 |
| CRM-FR-041 | Produce a data-subject extract | Must | 3.12 |
| CRM-FR-042 | Publish CRM events | Must | 3.12 |
| CRM-FR-043 | Operate in standalone and degraded mode | Must | 3.12 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Account** | The CRM relationship extension of an MDM customer or prospect, holding owner, segment, tier, hierarchy, health, and status. |
| **Attribution** | The allocation of won opportunity revenue to one or more campaigns under a stated model and window. |
| **Best case** | A forecast category for an opportunity that is progressing but has no customer commitment. |
| **Buying role** | The part a contact plays in a purchase decision: decision maker, champion, influencer, blocker, user, technical, finance, executive, or other. |
| **Campaign** | A bounded marketing activity with a budget, a target segment, membership, responses, and attributed revenue. |
| **Campaign member** | A lead, contact, or account included in a campaign, with a response and an attribution weight. |
| **Committed** | A forecast category for an opportunity with a recorded customer commitment or contractual assurance. |
| **Consent** | A purpose- and channel-specific permission decision with a lawful basis, source, and evidence. |
| **Conversion request** | A controlled, idempotent request from CRM to a peer module, with a key, payload hash, status, attempts, and target reference. |
| **Customer 360** | A sourced relationship view combining CRM records with credit, support, and document context from peer modules. |
| **Data-subject request** | A request to access, rectify, erase, receive, or object to the processing of personal data. |
| **Duplicate candidate** | A pair of relationship records that a matching rule considers potentially the same entity. |
| **Expected value** | The money amount an opportunity is expected to be worth if won, in the opportunity currency. |
| **Forecast category** | The confidence band reported for an open opportunity: pipeline, best case, committed, or omitted. |
| **Forecast snapshot** | A frozen, versioned roll-up of forecast categories and weighted values for a period and scope. |
| **Idempotency key** | A stable business key that makes a repeated request return the original result instead of creating a second target. |
| **Lead** | An unqualified person or organization that may become a customer, with a source and at least one contact channel. |
| **Lead score** | A 0–100 value calculated from an effective-dated scoring model, used to prioritize leads. |
| **Merge case** | A reviewed, approved, and evidenced merge of two relationship records with field-level survivorship. |
| **Opportunity** | A qualified revenue pursuit for an account, with a stage, probability, expected value, and close date. |
| **Omitted** | A forecast category that excludes an opportunity from forecast totals. |
| **Payload hash** | A digest of the business content of a request, used to detect a changed replay. |
| **Pipeline** | The ordered set of stages through which an opportunity moves before it is won or lost. |
| **Probability** | The percentage likelihood that an open opportunity will be won. |
| **Relationship account** | The CRM-owned extension of an MDM customer or prospect, holding ownership, segment, tier, hierarchy, health, and status. |
| **Relationship contact** | The CRM-owned buying-committee extension of an MDM contact. |
| **Score grade** | The band derived from the score: hot, warm, cold, or unscored. |
| **Stage gate** | The entry criteria that must be satisfied before an opportunity may enter a stage. |
| **Suppression** | A durable instruction that a person, purpose, or channel must not be contacted. |
| **Territory** | An effective-dated set of rules that determines record ownership. |
| **Weighted value** | Expected value multiplied by probability, used for pipeline and forecast totals. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create relationship accounts and contacts linked to a customer registry, with owner, segment, tier,
      hierarchy, and buying roles.
- [ ] Implement lead capture, source configuration, scoring models, score grades, qualification,
      disqualification, and recycling.
- [ ] Implement duplicate detection, candidate review, merge survivorship, tombstone handling, restore, and
      audit evidence.
- [ ] Implement lead conversion with atomic account, contact, and opportunity creation and an idempotent
      conversion request.
- [ ] Implement pipeline stages, stage gates, probability, expected value, close date, win, loss, and
      abandonment.
- [ ] Implement forecast categories, submission, freezing, versioning, roll-up, and variance.
- [ ] Implement activities, outcomes, overdue escalation, and append-only interaction logs.
- [ ] Implement territories, deterministic assignment, delegation, and ownership history.
- [ ] Implement the quotation-request stub, status reconciliation, retry, and mismatch handling.
- [ ] Implement customer 360 with fixture credit, support, and document views, including source and
      freshness.
- [ ] Implement consent records, eligibility, suppression, frequency caps, withdrawal, and data-subject
      requests.
- [ ] Implement campaigns, membership, responses, attribution, cost, and return.
- [ ] Implement the reports in §8, the controls in §9, the configuration in §10, and the degraded modes in
      §7.7.
- [ ] Recompute the worked examples in §4 and §5, and pass the contract test scenarios in §7.8.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** CRM uses `NUMERIC` for money, percentages, rates, quantities, and durations.
   No `money`, `real`, `double precision`, `float4`, or `float8` is used for a business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Monetary and percentage arithmetic uses exact
   base-10 values. JSON payloads carry decimals as strings, and no binary floating point enters the
   calculation path.
3. **Tenant-leading keys.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index. No
   cross-tenant reference is permitted.
4. **Representative natural keys.** Examples are `(tenant_id, account_id)`, `(tenant_id, partner_id)` for
   an active relationship account, `(tenant_id, lead_number)`, `(tenant_id, opportunity_number)`,
   `(tenant_id, idempotency_key, conversion_type)`, and `(tenant_id, candidate_id)`.
5. **Immutability.** Converted leads, won, lost, or abandoned opportunities, frozen forecast snapshots,
   executed merge cases, and decided consent records are immutable. A correction creates a linked
   version, reversal, or new record.
6. **Dates and times.** Business dates are ISO 8601 Gregorian dates. Timestamps are stored with an offset
   and presented in the tenant's business time zone; a data-subject due date is calculated on the
   jurisdiction's calendar.
7. **Currency and country codes.** Currency codes are ISO 4217 and country codes are ISO 3166-1 alpha-2.
   Amounts in different currencies are never added or compared without a recorded conversion.
8. **No accounting footprint.** CRM has no journal, no posting template, no ledger account, and no accounting
   period. Its commercial outputs are the forecast snapshot, pipeline report, conversion
   evidence, and consent evidence described in §7.6.
9. **Conformance checks.** A build is accepted when it passes the structural specification check, the
   contract test scenarios in §7.8, the report reconciliation in §8.1, and the control reconciliation in
   §9.4.

