---
module_id: GED
module_name: GCC Employee Documents
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [HRS]
  optional: [PYR, CSB, GOV]
provides_to: [HRS, PYR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# GCC Employee Documents — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial specification of the GCC Employee Documents module (GED): document catalog and country packs, employee and dependent register, capture and versions, dual-calendar expiry, alerts, renewal, verification, work eligibility, confidentiality, retention, and compliance reporting. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

## 1. Purpose and Scope

### 1.1 Purpose

The GCC Employee Documents (GED) module is the statutory document register for employees and their
dependents across the Gulf Cooperation Council (GCC) states in scope: the United Arab Emirates
(UAE), the Kingdom of Saudi Arabia (KSA), Qatar, the Kingdom of Bahrain, the Sultanate of Oman, and
the State of Kuwait. It answers one operational question for every person on the payroll or
awaiting onboarding: *which statutory documents must this person hold, which are held and verified,
which are missing or expired, what must be renewed, and may the person work and be paid today?*

GED owns the document catalog, the requirement rules that bind documents to a country, legal
entity, employee category, role and dependent relationship, the employee and dependent document
records, their copies and versions, verification evidence, alert and renewal workflow, work
eligibility decisions and overrides, confidentiality and access evidence, retention and legal hold,
and compliance reporting. It does not own the employment relationship, pay, bank accounts, or
government portals.

The module is designed for a group operating several legal entities in several GCC states with a
shared service centre. Country requirements differ and change; therefore every document rule,
validity period, minimum-validity threshold, grace period, alert offset, fee currency, retention
period and blocking policy is effective-dated configuration with a stated jurisdiction, not a
hard-coded universal rule.

### 1.2 Business Outcomes

1. **No undocumented worker.** Every active employee has a resolved document checklist, and every
   mandatory document is either valid, verified, or visibly excepted with an authorized override.
2. **No surprise expiry.** A document that will expire within the configured horizon raises an alert
   at each configured offset and produces an owned renewal task at the configured lead time, before
   the minimum-validity threshold is breached.
3. **Provable compliance.** For any legal entity, country, employee category or date, management can
   produce a point-in-time compliance snapshot showing the population, the requirement set, the
   status of every document, and the evidence behind every verification and override.
4. **Controlled confidentiality.** Identifiers are masked by default, access is purpose-bound and
   logged, restricted documents are visible only to authorized roles, and original identity
   documents are never retained in custody.
5. **Defensible retention.** Documents are kept for the configured statutory period, disposal is
   suspended by legal hold, and every disposal leaves an auditable certificate rather than a silent
   deletion.
6. **Predictable renewal cost.** Government fees are recorded per submission in the currency paid,
   reported by country and period, and never converted into a single unqualified total.
7. **Graceful degradation.** The register remains usable when the HRS master, payroll, bank
   verification, or government portal channel is unavailable, with the loss of capability stated in
   business terms and the missing step retained for later completion.

### 1.3 In Scope

The module provides the following capabilities:

1. **Document catalog and country packs** — document types, issuing authorities, validity,
   minimum validity, attestation and translation requirements, copy requirements, confidentiality
   class, retention class, and effective-dated requirement rules by country, legal entity, employee
   category, role and dependent relationship.
2. **Employee and dependent register** — the document-holding profile of each employee and
   dependent, including sponsorship, nationality, employee category, worksite, job/role, employment
   status, dependent relationship and eligibility.
3. **Capture, copies and versions** — metadata capture with masked identifiers, front/back and
   multi-page copies, source and received date, version history, integrity hash, supersession, and
   duplicate detection.
4. **Dual-calendar expiry** — Gregorian and Hijri issue and expiry dates where the jurisdiction
   uses Hijri, minimum-validity tests for business actions, grace periods, and expiry status.
5. **Alerts and escalation** — configurable offsets (default 90, 60, 30, 14, 7 and 1 days),
   ownership, acknowledgement, snooze limits, escalation, and daily digest.
6. **Renewal workflow** — renewal task creation at the configured lead time, required-document
   preparation, government submission evidence, portal references, appointments, fees, approval,
   capture of the renewed document, archive of the prior version, and closure.
7. **Verification** — authenticity checks, attestation and certified-translation evidence,
   issuing-authority validation, rejection and rectification, and re-verification due dates.
8. **Work eligibility and blocking** — a per-person eligibility status derived from blocking
   documents, enforcement or advisory blocking at onboarding, payroll, site access and travel
   request points, authorized override with evidence and expiry, and block/unblock publication.
9. **Confidentiality and access** — classification, role- and purpose-based access, masking,
   download/print/access logging, consent and data-subject requests, and cross-border handling
   policy stated as business rules.
10. **Retention, legal hold and disposal** — retention schedules by jurisdiction and document
    category, legal hold, disposal eligibility, approval and disposal evidence.
11. **Compliance reporting** — expiry, missing-document, renewal, verification, block/override,
    fee, access, retention and statutory inspection reports.

#### 1.3.1 MVP Requirements

The MVP is the first production release. It **must** deliver all of the following; an item that is
not delivered is a go-live blocker.

| # | MVP requirement | Acceptance evidence |
|---|---|---|
| MVP-1 | A configurable country/document-type catalog for the UAE, Saudi Arabia, Qatar, Bahrain, Oman and Kuwait, covering every document listed in §1.3.2. | Each country pack is active with its listed types and an effective date; a test person in each country resolves a requirement set. |
| MVP-2 | Employee and dependent document records with copies, versions and masked identifiers. | An employee and a dependent each hold a multi-version document; the prior version is retained; identifiers are masked in every report and export. |
| MVP-3 | Issue and expiry capture in Gregorian and, where used, Hijri calendars, with minimum-validity and grace rules. | A dual-calendar record produces the configured status and days remaining; a minimum-validity failure blocks the business action with the shortfall stated in days. |
| MVP-4 | Automated expiry alerts at configurable intervals and an owned renewal task workflow. | Alerts appear at every configured offset that falls after capture; escalation occurs when an alert is not acknowledged; a renewal task progresses to completion. |
| MVP-5 | A per-person and per-country checklist showing missing, expiring, expired and verified documents. | The checklist reconciles to the requirement set and to the document records for the same date. |
| MVP-6 | Work-eligibility blocking with authorized override and audit evidence, in enforced and advisory modes. | An expired blocking document produces a block; an approved override permits work until its expiry; the block returns automatically afterwards. |
| MVP-7 | Confidentiality classes, role-based access, masking, and download/print/access logging. | A restricted document is invisible to an unauthorized role; every view, download and print of a restricted copy is logged with actor, purpose and time. |
| MVP-8 | Retention schedules, legal hold and disposal with evidence. | A disposed record has an approval, a certificate and an audit entry; a held record cannot be disposed. |
| MVP-9 | Reports: expiry dashboard, missing-document register, renewal pipeline, compliance by entity/country, verification status, block/override register, fee report, access audit, retention due, and inspection pack. | Each report in §8 is available with its stated grain and reconciles to the underlying records. |
| MVP-10 | Manual government-portal submission evidence capture; no direct portal integration is required. | A submission is recorded with portal reference, submission date, fee, receipt and appointment; the renewal task can complete without any live portal connection. |

The MVP does **not** include: direct government-portal integration or automated status polling;
automated visa or permit application preparation; biometric enrolment; insurance policy
administration; payroll calculation; general-ledger posting; forensic document authentication;
mobile applications; or employee self-service beyond the document submission and acknowledgement
actions defined in §3.

#### 1.3.2 Country MVP Document Sets

The following sets are the MVP baseline. They are configuration defaults, not statements of law.
Each requirement carries the jurisdiction and an effective date, and must be verified against the
issuing authority before deployment. `R` = required for the stated population; `C` = conditional
(role, category, dependent age, or election).

| Country | Employee document set | Dependent document set |
|---|---|---|
| **UAE** | Passport `R`; residence visa `R`; Emirates ID `R`; MoHRE work permit `R`; employment contract `R`; medical insurance `R`; medical fitness `R`; bank/IBAN evidence (WPS) `R`; education certificate and attestation `C` (role-dependent); police clearance `C` (role-dependent); ILOE registration `C` (where applicable); professional licence `C` (regulated role). | Passport `R`; residence visa `R`; Emirates ID `R`; medical insurance `R`; medical fitness `C` (age/authority-dependent). |
| **Saudi Arabia** | Passport `R`; Iqama `R`; work permit `R`; Qiwa-registered employment contract `R`; GOSI registration `R`; medical insurance `R`; bank/IBAN evidence (Mudad) `R`; medical fitness `R`; education certificate and attestation `C`; Muqeem exit/re-entry reference `C`; professional licence `C`. | Passport `R`; Iqama `R`; medical insurance `R`; medical fitness `C`. |
| **Qatar** | Passport `R`; QID/residence permit `R`; work permit `R`; authenticated employment contract `R`; medical fitness and health card `R`; bank account evidence `R`; education certificate and attestation `C`; professional licence `C`. | Passport `R`; residence permit (QID) `R`; health card `R`. |
| **Bahrain** | Passport `R`; CPR `R`; LMRA work permit `R`; employment contract `R`; medical insurance `R`; bank account evidence `R`; education certificate and attestation `C`. | Passport `R`; CPR `R`; medical insurance `C` (captured where the dependent is sponsored). |
| **Oman** | Passport `R`; resident card `R`; labour clearance/work permit `R`; employment contract `R`; medical insurance `R`; bank account evidence `R`; attested education certificate `C`; professional licence `C`. | Passport `R`; residence card `R`; medical insurance `C`. |
| **Kuwait** | Passport `R`; civil ID `R`; work permit `R`; employment contract `R`; medical insurance `R`; bank account evidence `R`; education certificate and attestation `C`; professional licence `C`. | Passport `R`; civil ID/residence `R`; medical insurance `C`. |

Conditional documents become required when the resolved requirement rule matches the person's
employee category, job family, role, worksite, or dependent age on the evaluation date. A person
with no matching conditional rule is not asked for the document, and the absence is not a
compliance failure.

### 1.4 Out of Scope

- **Employment relationship and pay.** Hiring decisions, job offers, compensation, payroll
  calculation, deductions, end-of-service benefits and payslips are outside GED. GED supplies a
  work-eligibility status and document evidence only.
- **General-ledger posting.** GED posts no journal, defines no account purpose, and calculates no
  accrual or liability. Government fees are cost evidence, not accounting entries.
- **Government portal integration.** Direct machine-to-machine submission, status polling and
  credential management for government portals are outside the MVP. Submission evidence is
  captured manually or by file export.
- **Immigration and legal advice.** GED records requirements and evidence; it does not decide
  whether a visa must be granted, whether an employee may enter a country, or whether a medical
  condition is fitness to work.
- **Medical adjudication.** The module records the existence and validity of a medical fitness
  document and its issuing authority. It does not interpret clinical results.
- **Document image forensics.** The module records integrity hashes and verification evidence. It
  does not perform forensic examination of a copy, signature or seal.
- **Physical custody of originals.** GED does not operate a safe or retain original passports,
  identity cards or permit cards. Retaining an employee's original identity document is prohibited
  by the business rules in §4.
- **Insurance policy administration.** Policy terms, coverage, claims and premiums are outside GED;
  only the existence, validity and evidence of the mandatory medical insurance document are in
  scope.
- **Training, qualifications and professional licensing.** GED records the licence or certificate
  as a document. It does not assess competence, run training, or renew a professional licence with
  the regulator.
- **Technology and security implementation.** Storage topology, encryption, authentication
  mechanisms, retention media and portal protocols are outside scope; only business access rules,
  masking, logging obligations and retention policy are specified.
- **Employee self-service user experience, notifications technology, and mobile applications.**

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| **HRS Administrator** | Maintains the document register, captures documents and copies, prepares checklists, initiates renewals, and acknowledges alerts. The default document owner for an employee. |
| **Government Relations Officer (PRO)** | Handles government submissions, appointments, portal references, receipts and fee evidence; confirms completion of a renewal; owns the relationship with the issuing authority. |
| **Employee** | Supplies documents and copies, confirms receipt of an original document returned by the employer, submits a renewal request, and acknowledges a personal data request. |
| **Line Manager** | Receives escalation for a team member's expiring or expired blocking document; confirms operational restrictions such as site access. |
| **HRS Compliance Manager** | Owns the country requirement packs, approves overrides of work-eligibility blocks, reviews compliance snapshots, and approves requirement changes. |
| **Payroll Liaison** | Receives the work-eligibility status and block list, confirms whether a payroll hold is applied, and reconciles the block list to the payroll population. |
| **Data Protection Officer (DPO)** | Approves restricted-data access purposes, handles data-subject requests, reviews cross-border handling, reviews legal-hold scope and co-approves retention disposal. |
| **Legal Counsel** | Places and releases legal holds, advises on retention conflicts, and advises on disposal where litigation or investigation is possible. |
| **Records Manager** | Maintains retention schedules and executes approved disposal with evidence. |
| **Internal Auditor** | Reviews access logs, overrides, verification evidence, requirement changes and disposal certificates without changing records. |
| **Government Portal** (external actor) | Receives submissions or supplies reference numbers, receipts and appointment evidence. It is not integrated for automated processing in the MVP. |
| **Bank Verification Service** (external actor, optional) | Confirms an IBAN or account-holder match when the Cash and Bank peer is present; otherwise the evidence is a manual bank letter. |

Actors are roles, not job titles. One person may hold more than one role only where §9.1 permits;
the segregation-of-duties rules in §9.1 override convenience.

### 1.6 Definitions Used in This Specification

| Term | Meaning in this specification |
|---|---|
| **Document type** | A catalog entry describing a kind of statutory document, for example `PASSPORT` or `EMIRATES_ID`, with its authority, validity convention, evidence requirements and confidentiality class. |
| **Document requirement** | An effective-dated rule that makes a document type mandatory, conditional or optional for a population defined by country, legal entity, employee category, role and dependent relationship. |
| **Requirement set** | The resolved list of document requirements applicable to one person on one evaluation date. |
| **Document record** | The module's record of one document held by one holder. It is an `EmployeeDocument` when the holder is an employee and a `DependentDocument` when the holder is a dependent. |
| **Document version** | One issued instance of a document, identified by its number, issue date, expiry date and issuing authority. A renewal creates a new version; the prior version is superseded, never overwritten. |
| **Document copy** | A captured image or file of one page or side of a document version, with an integrity hash and access classification. |
| **Holder** | The employee or dependent to whom a document record belongs. |
| **Dependent** | A family member sponsored by, or financially associated with, an employee for whom statutory dependent documents are administered. |
| **Masked number** | The display form of a document or identity number that reveals only the configured leading and trailing characters. The full number is restricted data. |
| **Issuing authority** | The government body, insurer, bank, employer or other issuer named on the document, for example MoHRE, ICP, HRSD, Qiwa, LMRA, ROP, PAM, GOSI, or an insurance company. |
| **Minimum validity** | The remaining validity a document must have on a stated business action date for that action to proceed, expressed in months or days. |
| **Grace period** | A configured number of days after expiry during which the document is treated as `IN_GRACE` rather than `EXPIRED`, and during which blocking may be deferred. |
| **Attestation** | Authentication or legalisation of a document by the issuing authority, a chamber of commerce, an embassy or a foreign ministry, as required by the destination country. |
| **Certified translation** | A translation of a document into the language required by the receiving authority, accompanied by the translator's or translation office's certification. |
| **Verification** | A recorded business judgement that a document is authentic and acceptable, based on stated evidence, method and verifier. A captured copy is not a verified document. |
| **Re-verification** | A further verification required at a stated due date or after a stated event, for example a change of authority or a new version. |
| **Expiry status** | One of `VALID`, `EXPIRING`, `IN_GRACE`, `EXPIRED`, `MISSING` or `REJECTED` for a requirement on an evaluation date. |
| **Days remaining** | The signed number of calendar days from the evaluation date to the expiry date. A negative value counts days since expiry. |
| **Blocking document** | A document requirement whose failure prevents or restricts work eligibility, as configured by blocking level. |
| **Work eligibility** | The module's decision, for one employee on one date, of `CLEAR`, `AT_RISK`, `BLOCKED` or `OVERRIDDEN`, derived from blocking documents. |
| **Override** | An authorized, time-limited, evidenced permission to work despite a blocking document failure. |
| **Compliance snapshot** | An immutable point-in-time record of a population's requirement set, document statuses, score and exceptions on a stated date. |
| **Compliance score** | The percentage of applicable mandatory requirements that are satisfied on the evaluation date, as defined in GED-CALC-006. |
| **Renewal task** | An owned workflow object that tracks preparation, government submission, decision, capture of the renewed document and closure. |
| **Renewal submission** | The evidence of a government submission: channel, date, portal reference, receipt, appointment, fee and status. |
| **Portal reference** | The identifier issued by a government portal or authority for a submission, appointment or decision. |
| **Government fee** | The amount paid to a government authority or service provider for a submission, recorded in the currency paid, with receipt evidence. |
| **Legal hold** | A directive that suspends disposal of identified records for litigation, investigation or regulatory request. |
| **Retention schedule** | The policy that states how long a document category is kept, from which trigger event, and which authority or policy justifies it. |
| **Confidentiality class** | One of `PUBLIC`, `INTERNAL`, `CONFIDENTIAL` or `RESTRICTED`, determining who may see a document record, copy or report. |
| **Access purpose** | A coded business reason, for example `ONBOARDING`, `AUDIT`, `PAYROLL`, `LEGAL_REQUEST`, required when restricted data is viewed, downloaded or printed. |
| **Data-subject request** | A request by an employee or dependent to access, correct, restrict or erase personal data, handled under the applicable data-protection policy. |
| **Hijri date** | A date in the Islamic lunar calendar, expressed as `YYYY-MM-DD` in Hijri year, month and day, and always accompanied by the conversion-table version used. |
| **Dual-calendar tolerance** | The permitted difference, in days, between the Hijri-derived Gregorian expiry and the Gregorian expiry printed on the document before the record is treated as a date conflict. |
| **HRS master** | The authoritative employee and dependent record owned by the human-resources domain. GED reads and snapshots it; it does not write it. |
| **Manual master mode** | A production-permitted mode in which employee and dependent data is imported or maintained locally because the HRS master interface is unavailable, subject to reconciliation and review. |
| **PRO** | Government Relations Officer; the role that performs government submissions and obtains portal evidence. |

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


GED owns the entities below. The catalog number (`E-nn`) is a local reference used in requirements,
rules and algorithms; the PascalCase name is the canonical business name. Entities are scoped to a
legal entity, a country or the group as their definitions state. Money is stored as
`{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`; dates are ISO 8601 calendar dates
unless marked as Hijri. *(Shared definition, locally restated.)*

| Ref | Entity | Kind | Purpose |
|---|---|---|---|
| E-01 | `DocumentType` | Configuration | Catalog of statutory document kinds, their authority, validity convention and evidence requirements. |
| E-02 | `DocumentRequirement` | Configuration | Effective-dated rule binding a document type to a population. |
| E-03 | `CountryDocumentRule` | Configuration | Country pack: calendar use, defaults, data-protection regime, fee currency and blocking policy. |
| E-04 | `EmployeeDocument` | Aggregate root | A document held by an employee. |
| E-05 | `DependentDocument` | Aggregate root | A document held by a dependent. |
| E-06 | `Dependent` | Entity | A dependent registered against an employee. |
| E-07 | `DocumentVersion` | Entity | One issued instance of a document; the unit of history. |
| E-08 | `DocumentCopy` | Entity | A captured page or side of a document version. |
| E-09 | `VerificationRecord` | Evidence | The evidence and decision that a version is authentic and acceptable. |
| E-10 | `RenewalTask` | Aggregate root | An owned renewal workflow for one document. |
| E-11 | `RenewalSubmission` | Evidence | A government submission, portal reference, appointment and decision. |
| E-12 | `GovernmentFee` | Evidence | A fee paid for a submission, in the currency paid. |
| E-13 | `DocumentChecklist` | Snapshot | The resolved requirement set and status for one person on one date. |
| E-14 | `ChecklistItem` | Snapshot | One requirement's status within a checklist. |
| E-15 | `DocumentAlert` | Workflow | A scheduled or sent expiry alert with acknowledgement and escalation. |
| E-16 | `WorkEligibilityDecision` | Decision | The per-employee eligibility decision on a date. |
| E-17 | `EligibilityOverride` | Decision | An authorized, time-limited exception to a blocking decision. |
| E-18 | `ComplianceSnapshot` | Evidence | An immutable point-in-time compliance population record. |
| E-19 | `DocumentAccessLog` | Log | Immutable evidence of access to restricted documents. |
| E-20 | `RetentionPolicy` | Policy | Retention period, trigger and disposition for a document category. |
| E-21 | `LegalHold` | Policy | A directive that suspends disposal of identified records. |

#### Common document attributes (embedded object, not an entity)

`EmployeeDocument` and `DependentDocument` embed the same `CommonDocumentAttributes` object. It is a
value object: it has no independent identity and is not counted in the entity catalog. Defining it
once keeps the two holder-specific aggregates consistent.

```json
{
  "name": "CommonDocumentAttributes",
  "kind": "embedded_value_object",
  "description": "Attributes shared by employee-held and dependent-held document records.",
  "fields": [
    {"name": "document_number", "type": "string(80)", "required": false,
     "description": "Full number as printed. Restricted data, never shown unmasked except under an approved unmask action."},
    {"name": "masked_number", "type": "string(40)", "required": true,
     "description": "Derived display form per GED-CALC-001; stored so reports cannot accidentally use the full number."},
    {"name": "number_hash", "type": "string(64)", "required": false,
     "description": "Salted hash of the normalised number, used for duplicate detection without exposing the number; null when the document has no number."},
    {"name": "issuing_authority", "type": "string(120)", "required": true},
    {"name": "issue_date", "type": "date", "required": false},
    {"name": "expiry_date", "type": "date", "required": false,
     "description": "Authoritative Gregorian expiry used for blocking; null only when the type has no expiry."},
    {"name": "expiry_date_hijri", "type": "string(10)", "required": false,
     "description": "Hijri expiry in YYYY-MM-DD Hijri form, when the document or jurisdiction uses Hijri."},
    {"name": "hijri_table_version", "type": "string(40)", "required": false,
     "description": "Conversion-table version used to derive or validate the Gregorian expiry."},
    {"name": "expiry_date_source", "type": "enum(PRINTED_GREGORIAN|HIJRI_DERIVED|DUAL_AGREED|DUAL_CONFLICT|MANUAL_ENTRY)",
     "required": true},
    {"name": "verification_status", "type": "enum(PENDING|IN_REVIEW|VERIFIED|REJECTED|REVERIFICATION_DUE)",
     "required": true},
    {"name": "validity_status", "type": "enum(VALID|EXPIRING|IN_GRACE|EXPIRED|REJECTED)",
     "required": true, "description": "Derived daily by GED-ALG-002; MISSING exists only on a checklist item."},
    {"name": "record_status", "type": "enum(ACTIVE|SUPERSEDED|REVOKED|ARCHIVED|DISPOSED)", "required": true},
    {"name": "current_version_id", "type": "ref(DocumentVersion)", "required": false},
    {"name": "version_count", "type": "int", "required": true},
    {"name": "confidentiality_class", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "retention_class", "type": "string(32)", "required": true},
    {"name": "legal_hold_flag", "type": "bool", "required": true},
    {"name": "blocking_level", "type": "enum(NONE|ADVISORY|HARD)", "required": true,
     "description": "Snapshot of the resolved requirement's blocking level at capture."},
    {"name": "source", "type": "enum(SCAN|UPLOAD|PORTAL|GOVERNMENT_FILE|MANUAL)", "required": true},
    {"name": "received_date", "type": "date", "required": true},
    {"name": "verified_at", "type": "datetime", "required": false},
    {"name": "reverification_due_date", "type": "date", "required": false}
  ],
  "invariants": [
    "document_number IS NULL IMPLIES masked_number = 'N/A'; otherwise masked_number = MASK(document_number)",
    "document_number IS NULL IMPLIES number_hash IS NULL; otherwise number_hash = HASH(normalise(document_number))",
    "current_version_id IS NOT NULL IMPLIES document_number = current_version.document_number",
    "current_version_id IS NOT NULL IMPLIES masked_number = current_version.masked_number",
    "issue_date IS NULL OR expiry_date IS NULL OR expiry_date >= issue_date",
    "expiry_date IS NULL only when the document type has_expiry = false",
    "current_version_id references a DocumentVersion with status CURRENT and document_id = this record",
    "version_count = COUNT(DocumentVersion WHERE document_id = this record)",
    "legal_hold_flag = true IMPLIES record_status <> DISPOSED",
    "verification_status = VERIFIED IMPLIES a VerificationRecord with outcome VERIFIED exists for current_version_id"
  ]
}
```

#### E-01 `DocumentType`

```json
{
  "name": "DocumentType",
  "kind": "configuration",
  "description": "A kind of statutory document that can be required or captured, with its default validity and evidence conventions.",
  "identity": ["document_type_id"],
  "fields": [
    {"name": "document_type_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(32)", "required": true, "immutable": true,
     "description": "Stable code unique within country_code, for example EMIRATES_ID, IQAMA, QID, CPR, CIVIL_ID."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true,
     "description": "ISO 3166-1 alpha-2 code, or XX for a group-wide type with no country restriction."},
    {"name": "applies_to", "type": "enum(EMPLOYEE|DEPENDENT|BOTH)", "required": true},
    {"name": "employee_categories", "type": "array(enum(NATIONAL|GCC_NATIONAL|EXPATRIATE|DOMESTIC))",
     "required": false, "description": "Empty means all categories."},
    {"name": "issuing_authority", "type": "string(120)", "required": true},
    {"name": "authority_type", "type": "enum(GOVERNMENT|INSURER|BANK|EMPLOYER|EDUCATOR|OTHER)", "required": true},
    {"name": "identifier_kind", "type": "enum(NONE|PASSPORT|NATIONAL_ID|RESIDENCE_ID|PERMIT|POLICY|ACCOUNT|OTHER)",
     "required": true},
    {"name": "has_expiry", "type": "bool", "required": true},
    {"name": "validity_months_default", "type": "int", "required": false,
     "description": "Expected issued validity used to sanity-check captured dates; not a substitute for the printed date."},
    {"name": "min_validity_months_default", "type": "int", "required": false},
    {"name": "grace_days_default", "type": "int", "required": true},
    {"name": "required_copy_sides", "type": "enum(FRONT_ONLY|FRONT_BACK|ALL_PAGES|NOT_REQUIRED)", "required": true},
    {"name": "attestation_required", "type": "bool", "required": true},
    {"name": "translation_required", "type": "bool", "required": true},
    {"name": "translation_language", "type": "enum(NONE|AR|EN|AR_AND_EN)", "required": true},
    {"name": "verification_method", "type": "enum(MANUAL_AUTHORITY_CHECK|PORTAL_CHECK|ISSUER_CONFIRMATION|NOT_REQUIRED)",
     "required": true},
    {"name": "reverification_months", "type": "int", "required": false},
    {"name": "confidentiality_class", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "retention_class", "type": "string(32)", "required": true},
    {"name": "blocking_capable", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|APPROVED|ACTIVE|SUPERSEDED|INACTIVE)", "required": true}
  ],
  "invariants": [
    "code is unique within country_code among ACTIVE types",
    "only ACTIVE types are used in requirement resolution",
    "effective_to IS NULL OR effective_to > effective_from",
    "has_expiry = false IMPLIES min_validity_months_default IS NULL AND grace_days_default = 0",
    "blocking_capable = false IMPLIES no DocumentRequirement with blocking_level = HARD references this type"
  ],
  "lifecycle": "GED-SM-007"
}
```

#### E-02 `DocumentRequirement`

```json
{
  "name": "DocumentRequirement",
  "kind": "configuration",
  "description": "An effective-dated rule that makes a document type mandatory, conditional or optional for a population defined by country, legal entity, employee category, role and dependent relationship.",
  "identity": ["requirement_id"],
  "fields": [
    {"name": "requirement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "requirement_code", "type": "string(40)", "required": true, "immutable": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": false,
     "description": "Null means every legal entity registered in the country."},
    {"name": "holder_type", "type": "enum(EMPLOYEE|DEPENDENT)", "required": true},
    {"name": "employee_category", "type": "enum(NATIONAL|GCC_NATIONAL|EXPATRIATE|DOMESTIC|ANY)", "required": true},
    {"name": "job_family", "type": "string(40)", "required": false},
    {"name": "role_code", "type": "string(40)", "required": false},
    {"name": "worksite_type", "type": "enum(ANY|OFFICE|SITE|REMOTE|CLIENT_SITE)", "required": true},
    {"name": "dependent_relationship", "type": "enum(SPOUSE|CHILD|PARENT|OTHER|ANY)", "required": false},
    {"name": "dependent_age_min", "type": "int", "required": false},
    {"name": "dependent_age_max", "type": "int", "required": false},
    {"name": "document_type_id", "type": "ref(DocumentType)", "required": true},
    {"name": "necessity", "type": "enum(MANDATORY|CONDITIONAL|OPTIONAL)", "required": true},
    {"name": "condition", "type": "array(object)", "required": false,
     "description": "For CONDITIONAL: all predicates must be true. Predicate = {attribute, operator, value}; attributes employee_category, job_family, role_code, worksite_type, dependent_age, nationality, sponsorship_type; operators EQ, NE, IN, NOT_IN, GTE, LTE."},
    {"name": "min_validity_months_override", "type": "int", "required": false},
    {"name": "grace_days_override", "type": "int", "required": false},
    {"name": "renewal_lead_days", "type": "int", "required": true},
    {"name": "blocking_level", "type": "enum(NONE|ADVISORY|HARD)", "required": true},
    {"name": "blocking_scope", "type": "array(enum(ONBOARDING|PAYROLL|SITE_ACCESS|TRAVEL_REQUEST))",
     "required": true},
    {"name": "evidence_required", "type": "array(enum(COPY|ATTESTATION|TRANSLATION|PORTAL_REFERENCE|RECEIPT|BANK_CONFIRMATION))",
     "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|APPROVED|ACTIVE|SUPERSEDED|INACTIVE)", "required": true},
    {"name": "policy_source_note", "type": "string(300)", "required": true},
    {"name": "review_date", "type": "date", "required": true}
  ],
  "invariants": [
    "necessity = CONDITIONAL IMPLIES condition has at least one predicate",
    "necessity <> CONDITIONAL IMPLIES condition IS NULL OR condition is empty",
    "holder_type = EMPLOYEE IMPLIES dependent_relationship IS NULL AND dependent_age_min IS NULL AND dependent_age_max IS NULL",
    "holder_type = DEPENDENT IMPLIES employee_category = ANY",
    "blocking_level = HARD IMPLIES DocumentType.blocking_capable = true",
    "blocking_level <> NONE IMPLIES blocking_scope is not empty",
    "for a given population key and document type, ACTIVE effective periods do not overlap",
    "only ACTIVE requirements are resolved into a checklist",
    "effective_to IS NULL OR effective_to > effective_from",
    "review_date >= effective_from"
  ],
  "lifecycle": "GED-SM-007"
}
```

#### E-03 `CountryDocumentRule`

```json
{
  "name": "CountryDocumentRule",
  "kind": "configuration",
  "description": "The country pack that supplies calendar, default, fee-currency, retention and blocking policy for one jurisdiction and effective period.",
  "identity": ["country_rule_id"],
  "fields": [
    {"name": "country_rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "country_name", "type": "string(80)", "required": true},
    {"name": "legal_framework_note", "type": "string(300)", "required": true,
     "description": "Business description of the residence, labour and identity regime; not legal advice."},
    {"name": "hijri_used", "type": "bool", "required": true},
    {"name": "hijri_calendar_code", "type": "string(40)", "required": false,
     "description": "Named conversion authority, for example SA_UMM_AL_QURA."},
    {"name": "hijri_table_version", "type": "string(40)", "required": false},
    {"name": "dual_calendar_tolerance_days", "type": "int", "required": true},
    {"name": "default_grace_days", "type": "int", "required": true},
    {"name": "default_min_validity_months", "type": "int", "required": true},
    {"name": "default_renewal_lead_days", "type": "int", "required": true},
    {"name": "default_blocking_mode", "type": "enum(ADVISORY|ENFORCED)", "required": true},
    {"name": "allowed_submission_channels", "type": "array(enum(PORTAL|TYPING_CENTRE|AUTHORITY_COUNTER|EMPLOYER_BATCH|MANUAL))",
     "required": true, "min_items": 1},
    {"name": "dependent_age_max", "type": "int", "required": true,
     "description": "Configured maximum dependent age for eligibility; a policy default that must be verified per country."},
    {"name": "single_spouse_only", "type": "bool", "required": true},
    {"name": "retention_default_years", "type": "int", "required": true},
    {"name": "fee_currency", "type": "string(3)", "required": true},
    {"name": "data_protection_regime", "type": "string(80)", "required": true},
    {"name": "cross_border_policy", "type": "enum(LOCAL_ONLY|ADEQUACY|CONSENT|CONTRACT)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|APPROVED|ACTIVE|SUPERSEDED|INACTIVE)", "required": true},
    {"name": "review_date", "type": "date", "required": true}
  ],
  "invariants": [
    "only the ACTIVE rule for a country is evaluated",
    "hijri_used = true IMPLIES hijri_calendar_code IS NOT NULL AND hijri_table_version IS NOT NULL",
    "hijri_used = false IMPLIES dual_calendar_tolerance_days = 0",
    "dependent_age_max BETWEEN 0 AND 120",
    "one ACTIVE rule per country_code at any date",
    "effective_to IS NULL OR effective_to > effective_from"
  ],
  "lifecycle": "GED-SM-007"
}
```

#### E-04 `EmployeeDocument`

```json
{
  "name": "EmployeeDocument",
  "kind": "aggregate_root",
  "description": "A statutory document held by an employee, with its current version, history and verification state.",
  "identity": ["document_id"],
  "fields": [
    {"name": "document_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_type_id", "type": "ref(DocumentType)", "required": true, "immutable": true},
    {"name": "requirement_id", "type": "ref(DocumentRequirement)", "required": false,
     "description": "Null for a voluntary document captured outside a requirement."},
    {"name": "employee_id", "type": "ref(EmployeeView)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "employee_category_snapshot", "type": "enum(NATIONAL|GCC_NATIONAL|EXPATRIATE|DOMESTIC)", "required": true},
    {"name": "holder_name_snapshot", "type": "string(160)", "required": true},
    {"name": "nationality_snapshot", "type": "string(2)", "required": true},
    {"name": "common", "type": "object(CommonDocumentAttributes)", "required": true},
    {"name": "notes", "type": "string(500)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "updated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "employee_id belongs to legal_entity_id on received_date",
    "country_code = the country of legal_entity_id on received_date",
    "common.current_version_id references a version whose document_id = document_id",
    "a document with record_status DISPOSED exposes no copy and no unmasked number"
  ],
  "lifecycle": "GED-SM-001"
}
```

#### E-05 `DependentDocument`

```json
{
  "name": "DependentDocument",
  "kind": "aggregate_root",
  "description": "A statutory document held by a dependent of an employee.",
  "identity": ["document_id"],
  "fields": [
    {"name": "document_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_type_id", "type": "ref(DocumentType)", "required": true, "immutable": true},
    {"name": "requirement_id", "type": "ref(DocumentRequirement)", "required": false},
    {"name": "dependent_id", "type": "ref(Dependent)", "required": true, "immutable": true},
    {"name": "sponsor_employee_id", "type": "ref(EmployeeView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "relationship_snapshot", "type": "enum(SPOUSE|CHILD|PARENT|OTHER)", "required": true},
    {"name": "holder_name_snapshot", "type": "string(160)", "required": true},
    {"name": "nationality_snapshot", "type": "string(2)", "required": true},
    {"name": "common", "type": "object(CommonDocumentAttributes)", "required": true},
    {"name": "notes", "type": "string(500)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "updated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "dependent_id belongs to sponsor_employee_id and the dependency is ACTIVE on received_date",
    "relationship_snapshot = Dependent.relationship on received_date",
    "common.current_version_id references a version whose document_id = document_id"
  ],
  "lifecycle": "GED-SM-001"
}
```

#### E-06 `Dependent`

```json
{
  "name": "Dependent",
  "kind": "entity",
  "description": "A family member registered against an employee for document administration and dependent eligibility.",
  "identity": ["dependent_id"],
  "fields": [
    {"name": "dependent_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(EmployeeView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "full_name", "type": "string(160)", "required": true},
    {"name": "relationship", "type": "enum(SPOUSE|CHILD|PARENT|OTHER)", "required": true},
    {"name": "date_of_birth", "type": "date", "required": true},
    {"name": "gender", "type": "enum(FEMALE|MALE|UNDISCLOSED)", "required": false},
    {"name": "nationality", "type": "string(2)", "required": true},
    {"name": "passport_number_masked", "type": "string(40)", "required": false},
    {"name": "residence_country", "type": "string(2)", "required": true},
    {"name": "sponsorship_type", "type": "enum(EMPLOYEE_SPONSORED|SELF|OTHER|NONE)", "required": true},
    {"name": "residency_status", "type": "enum(RESIDENT|VISITOR|NOT_RESIDENT|UNKNOWN)", "required": true},
    {"name": "insurance_required", "type": "bool", "required": true},
    {"name": "eligibility_status", "type": "enum(ELIGIBLE|INELIGIBLE|PENDING|EXITED)", "required": true},
    {"name": "eligibility_reason", "type": "string(300)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE|EXITED)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "updated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "date_of_birth < current date",
    "date_of_birth is not earlier than 120 years before current date",
    "effective_to IS NULL OR effective_to >= effective_from",
    "status = EXITED IMPLIES eligibility_status = EXITED",
    "a dependent with residency_status NOT_RESIDENT cannot hold an ACTIVE residence-type DependentDocument",
    "when the configured spouse limit is one, at most one ACTIVE dependent with relationship SPOUSE exists per employee"
  ],
  "lifecycle": "ACTIVE -> INACTIVE; ACTIVE -> EXITED (terminal)"
}
```

#### E-07 `DocumentVersion`

```json
{
  "name": "DocumentVersion",
  "kind": "entity",
  "description": "One issued instance of a document. A renewal or replacement creates a new version; the prior version is superseded and immutable.",
  "identity": ["version_id"],
  "fields": [
    {"name": "version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "uuid", "required": true, "immutable": true,
     "description": "Parent EmployeeDocument or DependentDocument; the holder type is resolved from the parent."},
    {"name": "version_no", "type": "int", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(80)", "required": false, "description": "Restricted."},
    {"name": "masked_number", "type": "string(40)", "required": true},
    {"name": "issuing_authority", "type": "string(120)", "required": true},
    {"name": "issue_date", "type": "date", "required": false},
    {"name": "expiry_date", "type": "date", "required": false},
    {"name": "expiry_date_hijri", "type": "string(10)", "required": false},
    {"name": "hijri_table_version", "type": "string(40)", "required": false},
    {"name": "received_date", "type": "date", "required": true},
    {"name": "source", "type": "enum(SCAN|UPLOAD|PORTAL|GOVERNMENT_FILE|MANUAL)", "required": true},
    {"name": "copy_set_complete", "type": "bool", "required": true},
    {"name": "integrity_hash", "type": "string(64)", "required": true,
     "description": "Composite hash of the ordered copy hashes for this version."},
    {"name": "verification_id", "type": "ref(VerificationRecord)", "required": false},
    {"name": "supersedes_version_id", "type": "ref(DocumentVersion)", "required": false, "immutable": true},
    {"name": "superseded_by_version_id", "type": "ref(DocumentVersion)", "required": false},
    {"name": "status", "type": "enum(CURRENT|SUPERSEDED|REVOKED)", "required": true},
    {"name": "created_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "version_no is unique within document_id and increases by exactly 1",
    "document_number IS NULL IMPLIES masked_number = 'N/A'",
    "exactly one version per document_id has status CURRENT",
    "supersedes_version_id IS NULL for version_no = 1, and for version_no > 1 it references version_no - 1",
    "status = SUPERSEDED IMPLIES superseded_by_version_id IS NOT NULL",
    "integrity_hash does not change after the version leaves DRAFT capture state"
  ],
  "lifecycle": "GED-SM-001"
}
```

#### E-08 `DocumentCopy`

```json
{
  "name": "DocumentCopy",
  "kind": "entity",
  "description": "A captured page or side of a document version, with integrity hash and access classification.",
  "identity": ["copy_id"],
  "fields": [
    {"name": "copy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(DocumentVersion)", "required": true, "immutable": true},
    {"name": "side", "type": "enum(FRONT|BACK|PAGE|SINGLE)", "required": true},
    {"name": "page_no", "type": "int", "required": true, "description": "1-based; 1 for SINGLE and FRONT."},
    {"name": "content_type", "type": "string(40)", "required": true},
    {"name": "content_ref", "type": "string(200)", "required": true,
     "description": "Business reference to the stored copy; the storage mechanism is out of scope."},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "file_size_bytes", "type": "int", "required": true},
    {"name": "captured_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "captured_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "source", "type": "enum(SCAN|UPLOAD|PORTAL|GOVERNMENT_FILE|MANUAL)", "required": true},
    {"name": "legibility", "type": "enum(READABLE|PARTIAL|ILLEGIBLE)", "required": true},
    {"name": "classification", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|REPLACED|QUARANTINED)", "required": true}
  ],
  "invariants": [
    "page_no >= 1",
    "content_hash unchanged after capture; a re-scan creates a new copy",
    "version has exactly one ACTIVE copy for each required side/page",
    "classification is at least as restrictive as the parent document's confidentiality_class",
    "status = QUARANTINED IMPLIES the parent version copy_set_complete = false"
  ],
  "lifecycle": "ACTIVE -> REPLACED; ACTIVE -> QUARANTINED -> ACTIVE or REPLACED"
}
```

#### E-09 `VerificationRecord`

```json
{
  "name": "VerificationRecord",
  "kind": "evidence",
  "description": "The evidence and decision that a document version is authentic and acceptable for business use.",
  "identity": ["verification_id"],
  "fields": [
    {"name": "verification_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(DocumentVersion)", "required": true, "immutable": true},
    {"name": "method", "type": "enum(MANUAL_AUTHORITY_CHECK|PORTAL_CHECK|ISSUER_CONFIRMATION|ATTESTATION_REVIEW|TRANSLATION_REVIEW|BANK_CONFIRMATION)",
     "required": true},
    {"name": "verifier_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "verifier_role", "type": "string(40)", "required": true},
    {"name": "verified_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "outcome", "type": "enum(VERIFIED|REJECTED|PARTIAL)", "required": true},
    {"name": "authority_reference", "type": "string(80)", "required": false},
    {"name": "evidence_copy_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "attestation_verified", "type": "bool", "required": true},
    {"name": "translation_verified", "type": "bool", "required": true},
    {"name": "rejection_reason_code", "type": "string(40)", "required": false},
    {"name": "rejection_note", "type": "string(500)", "required": false},
    {"name": "reverification_due_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|SUPERSEDED|REVOKED)", "required": true}
  ],
  "invariants": [
    "verifier_id <> DocumentCopy.captured_by for the same version",
    "outcome = VERIFIED IMPLIES attestation_verified = true when the type requires attestation",
    "outcome = VERIFIED IMPLIES translation_verified = true when the type requires translation",
    "outcome = REJECTED IMPLIES rejection_reason_code IS NOT NULL AND rejection_note IS NOT NULL",
    "version_id.status = CURRENT when the record is created",
    "verification evidence is immutable; a correction creates a new VerificationRecord"
  ],
  "lifecycle": "GED-SM-002"
}
```

#### E-10 `RenewalTask`

```json
{
  "name": "RenewalTask",
  "kind": "aggregate_root",
  "description": "An owned workflow that takes an expiring or expired document from preparation through government submission to capture of the renewed version.",
  "identity": ["renewal_task_id"],
  "fields": [
    {"name": "renewal_task_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "task_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "document_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "holder_type", "type": "enum(EMPLOYEE|DEPENDENT)", "required": true},
    {"name": "employee_id", "type": "ref(EmployeeView)", "required": true,
     "description": "The holder for an employee document; the sponsor for a dependent document."},
    {"name": "dependent_id", "type": "ref(Dependent)", "required": false,
     "description": "Set when holder_type = DEPENDENT."},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "document_type_id", "type": "ref(DocumentType)", "required": true},
    {"name": "trigger", "type": "enum(ALERT|MANUAL|EXPIRY|LEGAL_CHANGE|EMPLOYEE_REQUEST)", "required": true},
    {"name": "owner_role", "type": "string(40)", "required": true},
    {"name": "owner_actor_id", "type": "uuid", "required": false},
    {"name": "target_submission_date", "type": "date", "required": true},
    {"name": "due_date", "type": "date", "required": true, "description": "Expiry date of the version being renewed."},
    {"name": "required_items", "type": "array(object)", "required": true,
     "description": "Each item = {document_type_id, necessity, status}; status is SATISFIED, MISSING or NOT_REQUIRED."},
    {"name": "status", "type": "enum(OPEN|IN_PREPARATION|SUBMITTED|AWAITING_GOVERNMENT|COMPLETED|STALLED|CANCELLED)",
     "required": true},
    {"name": "priority", "type": "enum(LOW|NORMAL|HIGH|CRITICAL)", "required": true},
    {"name": "submission_id", "type": "ref(RenewalSubmission)", "required": false},
    {"name": "stall_reason", "type": "string(300)", "required": false},
    {"name": "cancellation_reason", "type": "string(300)", "required": false},
    {"name": "completed_at", "type": "datetime", "required": false},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "updated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "target_submission_date = due_date - DocumentRequirement.renewal_lead_days",
    "at most one renewal task per document_id in status OPEN, IN_PREPARATION, SUBMITTED or AWAITING_GOVERNMENT",
    "holder_type = DEPENDENT IMPLIES dependent_id IS NOT NULL",
    "holder_type = EMPLOYEE IMPLIES dependent_id IS NULL",
    "status = COMPLETED IMPLIES the parent document's current version has an ACTIVE VerificationRecord with outcome VERIFIED",
    "status = CANCELLED IMPLIES cancellation_reason IS NOT NULL",
    "status = STALLED IMPLIES stall_reason IS NOT NULL",
    "priority CRITICAL only when days to due_date <= the smallest configured alert offset"
  ],
  "lifecycle": "GED-SM-003"
}
```

#### E-11 `RenewalSubmission`

```json
{
  "name": "RenewalSubmission",
  "kind": "evidence",
  "description": "The evidence of one government submission for a renewal task, including portal reference, appointment, decision and supporting copies.",
  "identity": ["submission_id"],
  "fields": [
    {"name": "submission_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "renewal_task_id", "type": "ref(RenewalTask)", "required": true, "immutable": true},
    {"name": "channel", "type": "enum(PORTAL|TYPING_CENTRE|AUTHORITY_COUNTER|EMPLOYER_BATCH|MANUAL)", "required": true},
    {"name": "submitted_at", "type": "date", "required": true},
    {"name": "portal_reference", "type": "string(60)", "required": false},
    {"name": "appointment_date", "type": "datetime", "required": false},
    {"name": "authority_status", "type": "enum(SUBMITTED|UNDER_REVIEW|APPROVED|REJECTED|ADDITIONAL_INFO|COLLECTED|UNKNOWN)",
     "required": true},
    {"name": "status_updated_at", "type": "datetime", "required": true},
    {"name": "evidence_copy_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "receipt_number", "type": "string(40)", "required": false},
    {"name": "notes", "type": "string(500)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "updated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "portal_reference IS NOT NULL when the configured portal-reference rule applies to the channel",
    "authority_status = APPROVED AND channel IN (PORTAL, TYPING_CENTRE, EMPLOYER_BATCH) IMPLIES portal_reference IS NOT NULL",
    "at most one submission per renewal_task_id in status SUBMITTED, UNDER_REVIEW, ADDITIONAL_INFO or APPROVED",
    "authority_status may move backwards only through a recorded reopening with a reason",
    "evidence_copy_ids reference copies of receipts, acknowledgements or decision letters, not the document being renewed"
  ],
  "lifecycle": "GED-SM-003"
}
```

#### E-12 `GovernmentFee`

```json
{
  "name": "GovernmentFee",
  "kind": "evidence",
  "description": "A fee paid to a government authority or service provider for a submission, recorded in the currency paid.",
  "identity": ["fee_id"],
  "fields": [
    {"name": "fee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "submission_id", "type": "ref(RenewalSubmission)", "required": true, "immutable": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "fee_type", "type": "enum(WORK_PERMIT|RESIDENCE|ID_CARD|MEDICAL|INSURANCE|ATTESTATION|TRANSLATION|SERVICE|REFUND|OTHER)",
     "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "paid_date", "type": "date", "required": true},
    {"name": "paid_by", "type": "enum(EMPLOYER|EMPLOYEE|INSURER|OTHER)", "required": true},
    {"name": "receipt_number", "type": "string(40)", "required": true},
    {"name": "receipt_copy_id", "type": "ref(DocumentCopy)", "required": false},
    {"name": "reimbursement_status", "type": "enum(NOT_APPLICABLE|PENDING|REIMBURSED|ABSORBED)", "required": true},
    {"name": "cost_center_code", "type": "string(32)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "amount.amount > 0",
    "amount.currency = CountryDocumentRule.fee_currency unless a recorded exception justifies another currency",
    "paid_date >= RenewalSubmission.submitted_at",
    "receipt_number is unique per country_code and calendar year of paid_date",
    "fees in different currencies are never added; totals are reported per currency"
  ],
  "lifecycle": "immutable fee evidence; REFUND is a separate line and does not change the original fee"
}
```

#### E-13 `DocumentChecklist`

```json
{
  "name": "DocumentChecklist",
  "kind": "snapshot",
  "description": "The resolved requirement set and document status for one employee on one evaluation date.",
  "identity": ["checklist_id"],
  "fields": [
    {"name": "checklist_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(EmployeeView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "employee_category", "type": "enum(NATIONAL|GCC_NATIONAL|EXPATRIATE|DOMESTIC)", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "requirement_set_hash", "type": "string(64)", "required": true},
    {"name": "items", "type": "array(ref(ChecklistItem))", "required": true},
    {"name": "item_count", "type": "int", "required": true},
    {"name": "summary", "type": "object", "required": true,
     "description": "{mandatory_count, satisfied_count, expiring_count, expired_count, missing_count, rejected_count, score_percent, eligibility_status}."},
    {"name": "generated_at", "type": "datetime", "required": true},
    {"name": "generated_by", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(CURRENT|STALE|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "item_count = COUNT(items) = number of applicable requirements on as_of_date",
    "summary.mandatory_count = COUNT(items WHERE necessity <> OPTIONAL)",
    "summary.score_percent = GED-CALC-006 result for the same items",
    "summary.eligibility_status = WorkEligibilityDecision.status for the same employee and date",
    "at most one checklist per employee and as_of_date has status CURRENT"
  ],
  "lifecycle": "CURRENT -> STALE -> SUPERSEDED; a regenerated checklist never edits the prior snapshot"
}
```

#### E-14 `ChecklistItem`

```json
{
  "name": "ChecklistItem",
  "kind": "snapshot",
  "description": "One requirement's evaluation within a checklist.",
  "identity": ["item_id"],
  "fields": [
    {"name": "item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "checklist_id", "type": "ref(DocumentChecklist)", "required": true, "immutable": true},
    {"name": "requirement_id", "type": "ref(DocumentRequirement)", "required": true},
    {"name": "document_type_id", "type": "ref(DocumentType)", "required": true},
    {"name": "document_id", "type": "uuid", "required": false},
    {"name": "document_version_id", "type": "ref(DocumentVersion)", "required": false},
    {"name": "applicable", "type": "bool", "required": true},
    {"name": "necessity", "type": "enum(MANDATORY|CONDITIONAL|OPTIONAL)", "required": true},
    {"name": "expiry_status", "type": "enum(VALID|EXPIRING|IN_GRACE|EXPIRED|MISSING|REJECTED)", "required": false},
    {"name": "verification_status", "type": "enum(PENDING|IN_REVIEW|VERIFIED|REJECTED|REVERIFICATION_DUE)", "required": false},
    {"name": "days_remaining", "type": "int", "required": false},
    {"name": "blocking", "type": "bool", "required": true},
    {"name": "exception_reference", "type": "ref(EligibilityOverride)", "required": false},
    {"name": "evaluated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "applicable = false IMPLIES expiry_status IS NULL AND document_id IS NULL",
    "expiry_status = MISSING IMPLIES document_id IS NULL",
    "expiry_status <> MISSING AND applicable = true IMPLIES document_id IS NOT NULL",
    "blocking = true IMPLIES DocumentRequirement.blocking_level = HARD",
    "days_remaining = expiry_date - Checklist.as_of_date when a document and expiry exist"
  ],
  "lifecycle": "immutable snapshot item; no state transition"
}
```

#### E-15 `DocumentAlert`

```json
{
  "name": "DocumentAlert",
  "kind": "workflow",
  "description": "A scheduled or sent expiry alert for one document version and offset, with ownership, acknowledgement and escalation.",
  "identity": ["alert_id"],
  "fields": [
    {"name": "alert_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_version_id", "type": "ref(DocumentVersion)", "required": true, "immutable": true},
    {"name": "requirement_id", "type": "ref(DocumentRequirement)", "required": false},
    {"name": "alert_kind", "type": "enum(PRE_EXPIRY|GRACE_END|POST_EXPIRY)", "required": true},
    {"name": "offset_days", "type": "int", "required": true},
    {"name": "scheduled_date", "type": "date", "required": true, "immutable": true},
    {"name": "sent_at", "type": "datetime", "required": false},
    {"name": "recipients", "type": "array(object)", "required": true, "min_items": 1,
     "description": "Each recipient = {role, actor_id, channel}; channel is EMAIL, WORKLIST or DIGEST."},
    {"name": "status", "type": "enum(PENDING|SENT|ACKNOWLEDGED|SNOOZED|ESCALATED|CLOSED)", "required": true},
    {"name": "acknowledged_by", "type": "uuid", "required": false},
    {"name": "acknowledged_at", "type": "datetime", "required": false},
    {"name": "snooze_until", "type": "date", "required": false},
    {"name": "snooze_reason", "type": "string(300)", "required": false},
    {"name": "snooze_count", "type": "int", "required": true},
    {"name": "escalation_level", "type": "int", "required": true},
    {"name": "next_escalation_date", "type": "date", "required": false},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "alert_kind = PRE_EXPIRY IMPLIES scheduled_date = expiry_date - offset_days",
    "alert_kind = GRACE_END IMPLIES scheduled_date = expiry_date + grace_days",
    "alert_kind = POST_EXPIRY IMPLIES scheduled_date = expiry_date + 1",
    "one alert per document_version_id, alert_kind and offset_days",
    "status = ACKNOWLEDGED IMPLIES acknowledged_by IS NOT NULL",
    "snooze_count <= configured maximum",
    "status = ESCALATED IMPLIES escalation_level >= 1"
  ],
  "lifecycle": "GED-SM-004"
}
```

#### E-16 `WorkEligibilityDecision`

```json
{
  "name": "WorkEligibilityDecision",
  "kind": "decision",
  "description": "The immutable per-employee eligibility decision for one date, derived from blocking documents.",
  "identity": ["decision_id"],
  "fields": [
    {"name": "decision_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(EmployeeView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(CLEAR|AT_RISK|BLOCKED|OVERRIDDEN)", "required": true},
    {"name": "blocking_reasons", "type": "array(object)", "required": true,
     "description": "Each reason = {requirement_id, document_type_code, failure, days_remaining, blocking_level}."},
    {"name": "hard_failure_count", "type": "int", "required": true},
    {"name": "advisory_failure_count", "type": "int", "required": true},
    {"name": "override_id", "type": "ref(EligibilityOverride)", "required": false},
    {"name": "override_expires_on", "type": "date", "required": false},
    {"name": "decision_hash", "type": "string(64)", "required": true},
    {"name": "published_at", "type": "datetime", "required": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "status = CLEAR IMPLIES hard_failure_count = 0 AND advisory_failure_count = 0",
    "status = AT_RISK IMPLIES hard_failure_count = 0 AND advisory_failure_count > 0",
    "status = BLOCKED IMPLIES hard_failure_count > 0 AND override_id IS NULL",
    "status = OVERRIDDEN IMPLIES hard_failure_count > 0 AND override_id references an APPROVED override covering as_of_date and every blocked scope",
    "decision_hash is recomputable from the inputs and does not change after publication",
    "one decision per employee and as_of_date is published; later recalculation supersedes by publication time"
  ],
  "lifecycle": "immutable decision; a later publication supersedes it, and no decision is edited in place"
}
```

#### E-17 `EligibilityOverride`

```json
{
  "name": "EligibilityOverride",
  "kind": "decision",
  "description": "An authorized, evidenced and time-limited permission to work despite a failed blocking requirement.",
  "identity": ["override_id"],
  "fields": [
    {"name": "override_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(EmployeeView)", "required": true, "immutable": true},
    {"name": "decision_id", "type": "ref(WorkEligibilityDecision)", "required": true, "immutable": true},
    {"name": "scope", "type": "array(enum(ONBOARDING|PAYROLL|SITE_ACCESS|TRAVEL_REQUEST))", "required": true, "min_items": 1},
    {"name": "reason_code", "type": "enum(MEDICAL_APPOINTMENT|GOVERNMENT_DELAY|DOCUMENT_IN_TRANSIT|EMERGENCY_OPERATION|OTHER)",
     "required": true},
    {"name": "justification", "type": "string(500)", "required": true},
    {"name": "evidence_copy_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "requested_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "requested_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "rejection_reason", "type": "string(300)", "required": false},
    {"name": "starts_on", "type": "date", "required": true},
    {"name": "expires_on", "type": "date", "required": true},
    {"name": "status", "type": "enum(REQUESTED|APPROVED|REJECTED|EXPIRED|REVOKED)", "required": true},
    {"name": "revoked_by", "type": "uuid", "required": false},
    {"name": "revoked_at", "type": "datetime", "required": false},
    {"name": "revocation_reason", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "approved_by <> requested_by",
    "expires_on >= starts_on",
    "expires_on - starts_on <= configured maximum override duration",
    "status = APPROVED IMPLIES evidence_copy_ids is not empty AND justification is not empty AND approved_by IS NOT NULL",
    "status = REJECTED IMPLIES rejection_reason IS NOT NULL",
    "at most one APPROVED override per employee and scope overlaps on any date",
    "an APPROVED override that reaches expires_on without revocation becomes EXPIRED"
  ],
  "lifecycle": "GED-SM-005"
}
```

#### E-18 `ComplianceSnapshot`

```json
{
  "name": "ComplianceSnapshot",
  "kind": "evidence",
  "description": "An immutable point-in-time compliance record for a population, used for management reporting and statutory inspection.",
  "identity": ["snapshot_id"],
  "fields": [
    {"name": "snapshot_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "scope", "type": "enum(GROUP|LEGAL_ENTITY|COUNTRY|EMPLOYEE_CATEGORY)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": false},
    {"name": "country_code", "type": "string(2)", "required": false},
    {"name": "employee_category", "type": "enum(NATIONAL|GCC_NATIONAL|EXPATRIATE|DOMESTIC)", "required": false},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "population_count", "type": "int", "required": true},
    {"name": "requirement_count", "type": "int", "required": true},
    {"name": "valid_count", "type": "int", "required": true},
    {"name": "expiring_count", "type": "int", "required": true},
    {"name": "grace_count", "type": "int", "required": true},
    {"name": "expired_count", "type": "int", "required": true},
    {"name": "missing_count", "type": "int", "required": true},
    {"name": "rejected_count", "type": "int", "required": true},
    {"name": "score_percent", "type": "decimal(5,2)", "required": true},
    {"name": "exception_count", "type": "int", "required": true},
    {"name": "generated_by", "type": "uuid", "required": true},
    {"name": "generated_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "valid_count + expiring_count + grace_count + expired_count + missing_count + rejected_count = requirement_count",
    "score_percent = ROUND_HALF_UP((valid_count + expiring_count) * 100 / requirement_count, 2) when requirement_count > 0",
    "requirement_count = 0 IMPLIES score_percent = 100.00",
    "as_of_date <= DATE(generated_at)",
    "population_count >= 1",
    "the snapshot is immutable; a correction creates a new snapshot with a later generated_at"
  ],
  "lifecycle": "immutable snapshot; a correction creates a new snapshot, and the prior one is never edited"
}
```

#### E-19 `DocumentAccessLog`

```json
{
  "name": "DocumentAccessLog",
  "kind": "log",
  "description": "Immutable evidence of a view, download, print, export, unmask or share of document data.",
  "identity": ["access_id"],
  "fields": [
    {"name": "access_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "actor_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "actor_role", "type": "string(40)", "required": true},
    {"name": "action", "type": "enum(VIEW|DOWNLOAD|PRINT|EXPORT|UNMASK|SHARE)", "required": true},
    {"name": "document_id", "type": "uuid", "required": false},
    {"name": "copy_id", "type": "ref(DocumentCopy)", "required": false},
    {"name": "holder_person_id", "type": "uuid", "required": true},
    {"name": "purpose_code", "type": "string(40)", "required": true},
    {"name": "justification", "type": "string(300)", "required": false},
    {"name": "occurred_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "channel", "type": "enum(SELF_SERVICE|HR_WORKSPACE|REPORT|EXPORT|AUDIT)", "required": true},
    {"name": "result", "type": "enum(ALLOWED|DENIED)", "required": true}
  ],
  "invariants": [
    "action = UNMASK or SHARE IMPLIES purpose_code IS NOT NULL AND justification IS NOT NULL",
    "result = DENIED is logged with the same completeness as ALLOWED",
    "the log is append-only; no update or delete is permitted before retention expiry",
    "a RESTRICTED document view is logged even when the viewer is the data subject"
  ],
  "lifecycle": "append-only; no update or delete before the access-log retention period ends"
}
```

#### E-20 `RetentionPolicy`

```json
{
  "name": "RetentionPolicy",
  "kind": "policy",
  "description": "The retention period, trigger event, disposition method and legal basis for a document category in a jurisdiction.",
  "identity": ["policy_id"],
  "fields": [
    {"name": "policy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "document_type_id", "type": "ref(DocumentType)", "required": false},
    {"name": "document_category", "type": "string(40)", "required": true},
    {"name": "trigger_event", "type": "enum(TERMINATION|LAST_USE|EXPIRY|CREATION|CONTRACT_END|DEPENDENT_EXIT)", "required": true},
    {"name": "retention_years", "type": "int", "required": true},
    {"name": "retention_months", "type": "int", "required": true},
    {"name": "disposition", "type": "enum(DELETE|ANONYMIZE|ARCHIVE)", "required": true},
    {"name": "legal_basis_note", "type": "string(300)", "required": true},
    {"name": "review_date", "type": "date", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true}
  ],
  "invariants": [
    "retention_years * 12 + retention_months > 0",
    "document_type_id IS NULL OR document_type_id belongs to country_code or XX",
    "one ACTIVE policy per country_code, document_category and document_type_id at any date",
    "effective_to IS NULL OR effective_to > effective_from",
    "review_date >= effective_from"
  ],
  "lifecycle": "ACTIVE -> INACTIVE; a superseded policy remains available for historical evaluation"
}
```

#### E-21 `LegalHold`

```json
{
  "name": "LegalHold",
  "kind": "policy",
  "description": "A directive that suspends disposal of identified employee or document records for litigation, investigation or regulatory request.",
  "identity": ["hold_id"],
  "fields": [
    {"name": "hold_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "hold_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "scope", "type": "object", "required": true,
     "description": "{legal_entity_id, country_code, employee_ids[], document_ids[], document_type_codes[]}; at least one selector must be present."},
    {"name": "reason", "type": "enum(LITIGATION|INVESTIGATION|REGULATOR_REQUEST|INTERNAL_AUDIT)", "required": true},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "authority_reference", "type": "string(80)", "required": false},
    {"name": "placed_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "placed_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "status", "type": "enum(ACTIVE|RELEASED)", "required": true},
    {"name": "released_by", "type": "uuid", "required": false},
    {"name": "released_at", "type": "datetime", "required": false},
    {"name": "release_reason", "type": "string(300)", "required": false},
    {"name": "review_date", "type": "date", "required": true}
  ],
  "invariants": [
    "scope contains at least one employee, document, document type or legal-entity selector",
    "status = RELEASED IMPLIES released_by IS NOT NULL AND release_reason IS NOT NULL",
    "released_by holds the Legal Counsel role",
    "an ACTIVE hold prevents disposition of every record in scope",
    "one ACTIVE hold per authority_reference"
  ],
  "lifecycle": "GED-SM-006"
}
```

### 2.2 External Entity Views

The module reads the following data owned by other business domains. Each view states the fields GED
relies on, the owner, the freshness expectation and the fallback that keeps GED operational. No view
permits GED to write the owner's data.

```json
{
  "name": "EmployeeView",
  "owner": "Human Resources (employee master)",
  "purpose": "Identify the employee, legal entity, country, employee category, role and employment status that determine the document requirement set.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "employee_number", "type": "string(32)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "display_name", "type": "string(160)", "required": true},
    {"name": "nationality", "type": "string(2)", "required": true},
    {"name": "employee_category", "type": "enum(NATIONAL|GCC_NATIONAL|EXPATRIATE|DOMESTIC)", "required": true},
    {"name": "job_id", "type": "uuid", "required": false},
    {"name": "job_title", "type": "string(120)", "required": false},
    {"name": "job_family", "type": "string(40)", "required": false},
    {"name": "role_code", "type": "string(40)", "required": false},
    {"name": "worksite_type", "type": "enum(OFFICE|SITE|REMOTE|CLIENT_SITE)", "required": false},
    {"name": "hire_date", "type": "date", "required": true},
    {"name": "termination_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|ON_LEAVE|SUSPENDED|TERMINATED)", "required": true},
    {"name": "sponsorship_type", "type": "enum(EMPLOYER|SELF|FAMILY|GOVERNMENT|OTHER)", "required": true}
  ],
  "freshness": "Read when an employee is registered in GED, when the requirement set is resolved, and at each daily eligibility run. GED stores an immutable identity snapshot on each document record.",
  "fallback": "Manual master mode: HRS Administrators import or maintain the same fields locally, flagged source = MANUAL; records are reconciled when the HRS master becomes available (GED-FR-041)."
}
```

```json
{
  "name": "DependentView",
  "owner": "Human Resources (employee and dependent master)",
  "purpose": "Identify dependents, their relationship, age, nationality, sponsorship and residency status for dependent document requirements.",
  "fields": [
    {"name": "dependent_id", "type": "uuid", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "full_name", "type": "string(160)", "required": true},
    {"name": "relationship", "type": "enum(SPOUSE|CHILD|PARENT|OTHER)", "required": true},
    {"name": "date_of_birth", "type": "date", "required": true},
    {"name": "nationality", "type": "string(2)", "required": true},
    {"name": "sponsorship_type", "type": "enum(EMPLOYEE_SPONSORED|SELF|OTHER|NONE)", "required": true},
    {"name": "residency_status", "type": "enum(RESIDENT|VISITOR|NOT_RESIDENT|UNKNOWN)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE|EXITED)", "required": true}
  ],
  "freshness": "Read at dependent registration and at each daily eligibility run; the dependent record is updated when the employee reports a change.",
  "fallback": "Manual master mode: dependent data is entered locally with the same fields and reconciled to HRS."
}
```

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master (external to GED)",
  "purpose": "Determine the country, name and status of the employing legal entity, and therefore the applicable country pack.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country_code", "type": "string(2)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true}
  ],
  "freshness": "Read when an employee is registered and when a country pack is resolved. GED stores legal_entity_id and country_code on the document record.",
  "fallback": "A local legal-entity register holds the same fields and is maintained by GED configuration. It is the authority in manual master mode."
}
```

```json
{
  "name": "BankAccountView",
  "owner": "Cash and Bank (bank account master)",
  "purpose": "Confirm that the IBAN or account evidence captured against an employee matches an active bank account and, where available, that the account is verified.",
  "fields": [
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "iban_masked", "type": "string(40)", "required": true},
    {"name": "account_holder_name", "type": "string(160)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "verification_status", "type": "enum(UNVERIFIED|PENDING|VERIFIED|FAILED)", "required": true},
    {"name": "verified_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE|CLOSED)", "required": true}
  ],
  "freshness": "Read when bank/IBAN evidence is captured, renewed or re-verified, and at the monthly reconciliation.",
  "fallback": "Manual bank letter: the PRO or HRS Administrator captures the bank letter as the evidence copy and records the verification method BANK_CONFIRMATION with the letter reference."
}
```

```json
{
  "name": "GovernmentPortalView",
  "owner": "Government authority or its portal (external)",
  "purpose": "Identify the channel, reference format and status vocabulary needed to record a manual submission and its evidence.",
  "fields": [
    {"name": "portal_code", "type": "string(24)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "authority_name", "type": "string(120)", "required": true},
    {"name": "service_name", "type": "string(120)", "required": true},
    {"name": "submission_channel", "type": "enum(PORTAL|TYPING_CENTRE|AUTHORITY_COUNTER|EMPLOYER_BATCH|MANUAL)", "required": true},
    {"name": "reference_format", "type": "string(80)", "required": false},
    {"name": "status_vocabulary", "type": "array(string(40))", "required": true},
    {"name": "active", "type": "bool", "required": true}
  ],
  "freshness": "Read when a renewal submission is recorded. The portal's live status is not polled in the MVP; the PRO records the status and evidence.",
  "fallback": "Manual submission register: the PRO records the same fields from the acknowledgement, receipt or appointment letter, with the evidence copy attached."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `DocumentType` → `DocumentRequirement` | 1 : many | A type can be required by many populations and effective periods. |
| `DocumentRequirement` → `EmployeeDocument` / `DependentDocument` | 1 : many | A document record references the requirement it satisfies; voluntary records have no requirement. |
| `EmployeeView` → `EmployeeDocument` | 1 : many | An employee may hold many documents, at most one CURRENT version per type and requirement. |
| `EmployeeView` → `Dependent` | 1 : many | A dependent belongs to exactly one sponsoring employee. |
| `Dependent` → `DependentDocument` | 1 : many | A dependent may hold many documents. |
| `EmployeeDocument` / `DependentDocument` → `DocumentVersion` | 1 : many | Versions are ordered; exactly one is CURRENT. |
| `DocumentVersion` → `DocumentCopy` | 1 : many | One copy per required side or page; copies are immutable. |
| `DocumentVersion` → `VerificationRecord` | 1 : 0..many | At least one VERIFIED record is required before the document is usable for blocking. |
| `EmployeeDocument` → `RenewalTask` | 1 : 0..many | At most one open task at a time. |
| `RenewalTask` → `RenewalSubmission` | 1 : 0..many | Multiple attempts allowed; at most one active. |
| `RenewalSubmission` → `GovernmentFee` | 1 : 0..many | Fees are recorded per receipt; one submission may have several fee lines. |
| `EmployeeView` → `DocumentChecklist` → `ChecklistItem` | 1 : many : many | A checklist is a dated snapshot; items are immutable after generation. |
| `EmployeeDocument` → `DocumentAlert` | 1 : many | One alert per offset and version; closed on renewal or cancellation. |
| `EmployeeView` → `WorkEligibilityDecision` | 1 : many | One published decision per employee and date. |
| `WorkEligibilityDecision` → `EligibilityOverride` | 1 : 0..many | An override references the decision that triggered it. |
| `ComplianceSnapshot` → `EmployeeView` / `DocumentChecklist` | many : 1 | A snapshot aggregates checklists; it does not own them. |
| `DocumentAccessLog` → `EmployeeDocument` / `DependentDocument` / `DocumentCopy` | many : 1 | Log entries reference the accessed object and holder. |
| `RetentionPolicy` → `DocumentType` | many : 0..1 | A policy can apply to a type or to a broader category. |
| `LegalHold` → `EmployeeDocument` / `DependentDocument` / `Dependent` | many : many | A hold selects records by employee, document, type or legal entity. |

### 2.4 State Machines and Lifecycles

#### GED-SM-001 — Document record and version lifecycle

The states below describe the combined business state of a document record; the
`verification_status` and `record_status` fields in `CommonDocumentAttributes` carry the components.
A record is usable for eligibility only when its current version is `VERIFIED` and its record status
is `ACTIVE`. `CAPTURED` corresponds to `verification_status = PENDING` with no active verification
record; `VERIFIED` and `REJECTED` correspond to the verification status of the same name.

| State | Meaning |
|---|---|
| `CAPTURED` | A version exists with its metadata and at least one copy; not yet verified. |
| `VERIFIED` | The current version has a VERIFIED record; the document is usable for eligibility. |
| `REJECTED` | The current version failed verification; it cannot satisfy a requirement. |
| `SUPERSEDED` | A newer version is current; the old version is retained as history. |
| `REVOKED` | The authority or employer has cancelled the document; it no longer satisfies a requirement. |
| `ARCHIVED` | The record is inactive but retained under a retention policy. |
| `DISPOSED` | The record and its copies have been disposed under an approved retention action. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Capture a document version | Holder active; type active; required copies present | `CAPTURED` | Version 1 created; hash stored; duplicate check run; `evt.ged.document.captured` |
| `CAPTURED` | Submit for verification | Verifier assigned | `CAPTURED` | Verification record PENDING/IN_REVIEW; no status change |
| `CAPTURED` | Verify | Verifier <> capturer; evidence complete; attestation/translation complete where required | `VERIFIED` | Document becomes usable; reverification date set; `evt.ged.document.verified` |
| `CAPTURED` | Reject | Rejection reason and note recorded | `REJECTED` | Requirement remains unsatisfied; rectification task recommended; `evt.ged.document.rejected` |
| `REJECTED` | Capture a corrected version | Prior rejected version retained | `CAPTURED` | New version; prior version SUPERSEDED |
| `VERIFIED` | Renew or replace | New version captured and verified | `CAPTURED` then `VERIFIED` | Prior version SUPERSEDED; history preserved; `evt.ged.document.renewed` |
| `VERIFIED` | Authority cancels the document | Cancellation evidence recorded | `REVOKED` | Eligibility recalculated; alert created if the requirement is blocking |
| `VERIFIED` / `REJECTED` / `REVOKED` | Retention disposal approved | No active legal hold; retention eligible; approval recorded | `DISPOSED` | Copies removed; disposal certificate; access log retained; no unmasked number remains |

Terminal states: `DISPOSED`; `SUPERSEDED` is terminal for a version but not for the document record.
A rejected document may be re-captured; a revoked document may be replaced by a new document record
or a new version if the authority reissues it.

#### GED-SM-002 — Verification lifecycle

This lifecycle describes the verification state carried on `CommonDocumentAttributes.verification_status`.
`VerificationRecord.status` separately records whether the evidence itself is ACTIVE, SUPERSEDED or
REVOKED; a new verification supersedes the prior record without deleting it.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Create verification | Verifier assigned; version CURRENT | `PENDING` | Evidence list opened; clock starts for the verification service target |
| `PENDING` | Start review | Verifier has the required role and purpose | `IN_REVIEW` | Access logged; attestation and translation checks recorded |
| `IN_REVIEW` | Verify | Evidence complete; SoD satisfied | `VERIFIED` | Document usable; `reverification_due_date` set |
| `IN_REVIEW` | Reject | Reason code and note recorded | `REJECTED` | Document unusable; rectification required |
| `VERIFIED` | Re-verification due | Due date reached or authority changed | `REVERIFICATION_DUE` | Alert raised to the verifier; document remains usable until the configured re-verification expiry |
| `REVERIFICATION_DUE` | Re-verify | New evidence accepted | `VERIFIED` | New due date; prior record retained |
| `REVERIFICATION_DUE` | Reject | Evidence fails | `REJECTED` | Eligibility recalculated |

Terminal states: `REJECTED` until corrected; `VERIFIED` for the life of the version.

#### GED-SM-003 — Renewal task lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Create renewal task | Document exists; lead time reached or manual trigger authorized | `OPEN` | Owner assigned; required items listed; target submission date set |
| `OPEN` | Start preparation | Owner accepts | `IN_PREPARATION` | Checklist items tracked; alert acknowledged |
| `IN_PREPARATION` | Record submission | Portal reference or receipt recorded; required items satisfied | `SUBMITTED` | Submission evidence stored; fee recorded; status date set |
| `SUBMITTED` | Authority acknowledges | Portal reference present | `AWAITING_GOVERNMENT` | Appointment and status tracked |
| `AWAITING_GOVERNMENT` | Authority approves | Approval evidence stored | `AWAITING_GOVERNMENT` | New document capture requested |
| `AWAITING_GOVERNMENT` | Capture renewed document | New version verified | `COMPLETED` | Prior version SUPERSEDED; alerts closed; eligibility recalculated; `evt.ged.document.renewed` |
| `IN_PREPARATION` / `SUBMITTED` / `AWAITING_GOVERNMENT` | Stall | Reason recorded; authority delay or missing evidence | `STALLED` | Escalation to HRS Compliance Manager; alert remains open |
| `STALLED` | Resume | Reason resolved | previous state | Owner and dates updated |
| any open state | Cancel | Reason recorded; replacement task or exit evidence | `CANCELLED` | Alerts closed with reason; no completion event |

Terminal states: `COMPLETED`, `CANCELLED`. A completed task cannot be reopened; a new task is created
for a further renewal.

#### GED-SM-004 — Alert lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Schedule alert | Document has an expiry and an active requirement | `PENDING` | Scheduled date and recipients recorded |
| `PENDING` | Send | Scheduled date reached; document still current | `SENT` | Recipients notified; digest entry created |
| `SENT` | Acknowledge | Actor has the owner or PRO role | `ACKNOWLEDGED` | Acknowledgement evidence; escalation cancelled |
| `SENT` | Snooze | Reason recorded; snooze count below maximum; new date before expiry | `SNOOZED` | New send date; escalation paused |
| `SNOOZED` | Send again | New date reached | `SENT` | Alert is sent again; the snooze count was incremented when the snooze was recorded |
| `SENT` | Escalate | No acknowledgement by the configured day | `ESCALATED` | Next-level recipient; escalation level increments |
| `ESCALATED` | Acknowledge | Escalation recipient acts | `ACKNOWLEDGED` | Escalation stops |
| any | Close | Renewal completed, document revoked, employee terminated, or requirement no longer applies | `CLOSED` | Closure reason recorded |

Terminal state: `CLOSED`.

#### GED-SM-005 — Work eligibility and override lifecycle

| State | Meaning |
|---|---|
| `CLEAR` | No blocking or advisory failure. |
| `AT_RISK` | A blocking document is expiring within the alert horizon, or an advisory requirement fails; work may continue. |
| `BLOCKED` | At least one HARD blocking requirement fails and no active override covers the employee. |
| `OVERRIDDEN` | A HARD failure exists but an approved override covers the employee, the date and every blocked scope. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `CLEAR` | Daily evaluation finds a HARD failure | Blocking document expired beyond grace, missing or rejected | `BLOCKED` | Block published; `evt.ged.compliance.blocked`; PYR block list updated |
| `CLEAR` | Daily evaluation finds an advisory failure or an expiring blocking document | Within alert horizon | `AT_RISK` | Advisory notice to owner; no block |
| `AT_RISK` | Document expires | Grace period ended | `BLOCKED` | Block published |
| `BLOCKED` | Override approved | Approver authorized; evidence complete; duration within limit | `OVERRIDDEN` | Override published; payroll block released for the approved scope; `evt.ged.compliance.unblocked` |
| `OVERRIDDEN` | Override expires or is revoked | Date passed or revocation recorded | `BLOCKED` | Block re-published; new event |
| `BLOCKED` / `OVERRIDDEN` | Document becomes valid and verified | New version verified | `CLEAR` | Block removed; `evt.ged.compliance.unblocked`; PYR updated |
| any | Employee terminated | Termination date reached | `CLEAR` | Decisions stop; record retained for retention period |

#### GED-SM-006 — Retention and legal hold lifecycle

This is a business view of retention. `legal_hold_flag` carries `ON_HOLD`; `record_status = DISPOSED`
carries `DISPOSED`; `DISPOSAL_PENDING` is derived from an approved disposal batch that has not yet
executed. A record remains `RETAINED` while no hold applies and no disposal is approved.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Retention clock starts | Trigger event recorded | `RETAINED` | Retention end date calculated |
| `RETAINED` | Legal hold placed | Hold scope matches the record; Legal Counsel approval | `ON_HOLD` | Disposal blocked; hold reference recorded |
| `ON_HOLD` | Legal hold released | Legal Counsel release; release reason | `RETAINED` | Disposal may resume when eligible |
| `RETAINED` | Disposal eligible | Retention end date passed; no hold; approval recorded | `DISPOSAL_PENDING` | Disposal certificate prepared; records flagged |
| `DISPOSAL_PENDING` | Dispose | Records Manager and DPO approvals present; no hold; certificate signed | `DISPOSED` | Copies removed; masked metadata retained as evidence; audit entry |
| `DISPOSAL_PENDING` | Hold placed before disposal | Legal Counsel approval | `ON_HOLD` | Disposal cancelled; certificate voided |

#### GED-SM-007 — Configuration lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Draft a catalog or rule change | HRS Compliance Manager authorized; country pack exists | `DRAFT` | No effect on live evaluation |
| `DRAFT` | Approve | HRS Compliance Manager approval; legal review date set | `APPROVED` | Effective dates fixed; change record stored |
| `APPROVED` | Activate | Effective date reached | `ACTIVE` | Evaluation uses the new rule; prior rule becomes `SUPERSEDED` from the same date |
| `ACTIVE` | Supersede | New version activated | `SUPERSEDED` | Historical evaluation retains the old rule |
| `ACTIVE` | Deactivate | Country pack disabled or type retired | `INACTIVE` | New checklists exclude the rule; existing records retained |

### 2.5 Key Invariants

| ID | Invariant | Checked |
|---|---|---|
| GED-INV-001 | Every active employee in a country with an active country pack has exactly one CURRENT checklist for the current evaluation date. | Continuously, at the daily run |
| GED-INV-002 | A requirement is satisfied only by a document whose current version is VERIFIED and whose validity status is VALID or EXPIRING on the evaluation date. A captured but unverified copy never satisfies a requirement. | At eligibility calculation |
| GED-INV-003 | No document record has two CURRENT versions. | At version capture |
| GED-INV-004 | A document copy's hash never changes after capture; a replacement creates a new copy. | At copy capture and verification |
| GED-INV-005 | A verifier cannot be the capturer of the same version, and an override approver cannot be the requester. | At verification and override approval |
| GED-INV-006 | A HARD blocking failure produces `BLOCKED` unless an APPROVED override covers the employee, scope and date. | At every eligibility calculation |
| GED-INV-007 | A document with an active legal hold cannot be disposed, anonymised or archived in a way that removes its content. | At disposal execution |
| GED-INV-008 | Fees are summed only within one currency; no report presents a cross-currency total without a stated conversion. | At report generation |
| GED-INV-009 | A Hijri expiry and its Gregorian counterpart are stored together with the conversion-table version; a conflict above tolerance is a data-quality exception, not a silent choice. | At capture and daily evaluation |
| GED-INV-010 | A document number is never displayed or exported unmasked except through an authorized UNMASK action that is logged. | Continuously |
| GED-INV-011 | A completed renewal task leaves the prior version SUPERSEDED and the new version CURRENT and VERIFIED. | At task completion |
| GED-INV-012 | Every compliance snapshot count reconciles to the checklist items it summarises, and its hash is reproducible. | At snapshot generation |

## 3. Functional Requirements

Priority uses MoSCoW. Every requirement has at least one positive acceptance path and one business
failure path. Numeric examples use the calculation rules in §4.2 and the algorithms in §5.

### 3.1 Document Catalog and Country Packs

#### GED-FR-001 — Maintain the document type catalog

- **Priority:** Must
- **Actors:** HRS Compliance Manager
- **Statement:** The module shall maintain an effective-dated catalog of document types per
  country, recording the issuing authority, identifier kind, expiry convention, copy requirement,
  attestation and translation requirement, verification method, confidentiality class, retention
  class and blocking capability.
- **Preconditions:** The country is enabled and the actor holds the HRS Compliance Manager role.
- **Trigger:** A new statutory document, a change of authority, or an annual policy review.
- **Outcome:** A `DocumentType` in status `ACTIVE` from its effective date, or `INACTIVE` when
  retired; prior versions remain available for historical evaluation.
- **Rules:** GED-BR-001, GED-BR-002
- **Acceptance criteria:**
  1. Given the UAE country pack, when the actor creates `EMIRATES_ID` with issuing authority ICP,
     expiry required, front-and-back copies, `RESTRICTED` confidentiality and blocking-capable
     true, then the type is selectable by a UAE requirement from its effective date.
  2. Given an existing ACTIVE `EMIRATES_ID` in the UAE, when a second type with the same code and
     country is created, then the module rejects it with GED-E-001 and leaves the existing type
     unchanged.
  3. Given a type configured with `has_expiry = false`, when a minimum validity or grace period is
     entered, then the module rejects the configuration with GED-E-003.

#### GED-FR-002 — Bind document requirements to populations

- **Priority:** Must
- **Actors:** HRS Compliance Manager
- **Statement:** The module shall bind each document requirement to a population defined by
  country, optional legal entity, holder type, employee category, job family, role, worksite type
  and dependent relationship or age band, with an effective period, renewal lead time, blocking
  level, blocking scope and required evidence.
- **Preconditions:** The document type is ACTIVE on the requirement's effective date.
- **Trigger:** A statutory change, a new legal entity, a new role family, or a policy review.
- **Outcome:** A `DocumentRequirement` that resolves into requirement sets from its effective date.
- **Rules:** GED-BR-002, GED-BR-003, GED-BR-004
- **Acceptance criteria:**
  1. Given a UAE requirement for `EXPATRIATE` employees in legal entity `LE-AE-01` requiring
     `MEDICAL_INSURANCE` with blocking level `HARD`, when an expatriate employee of that entity is
     evaluated, then the requirement appears as mandatory and blocking.
  2. Given an existing ACTIVE requirement for the same population key and document type, when a
     second overlapping requirement is saved with overlapping dates, then the module rejects it with
     GED-E-002 and preserves the first.
  3. Given a `NATIONAL` employee in the same entity, when the requirement is restricted to
     `EXPATRIATE`, then the requirement is not applicable and is excluded from the mandatory count.

#### GED-FR-003 — Activate and effective-date country packs

- **Priority:** Must
- **Actors:** HRS Compliance Manager, Legal Counsel
- **Statement:** The module shall activate a country pack with a named legal framework note,
  Hijri-calendar use and table version, dual-calendar tolerance, default grace and minimum validity,
  default renewal lead time, blocking mode, dependent age limit and spouse rule, retention default,
  fee currency, data-protection regime and cross-border policy, each effective from a stated date.
- **Preconditions:** At least one legal entity is registered in the country.
- **Trigger:** Country go-live, regulatory change, or annual review.
- **Outcome:** A `CountryDocumentRule` in status `ACTIVE`; the prior rule becomes `SUPERSEDED` from
  the new effective date.
- **Rules:** GED-BR-002, GED-BR-028
- **Acceptance criteria:**
  1. Given the Saudi pack is activated from 2027-01-01 with `hijri_used = true`, table
     `SA_UMM_AL_QURA` version `2027.1` and fee currency SAR, when an Iqama is captured on or after
     2027-01-01, then Hijri capture is required and the fee default is SAR.
  2. Given a new pack version effective 2027-07-01, when a document is evaluated on 2027-06-30,
     then the prior rule is used and the new rule is not applied retrospectively.
  3. Given `hijri_used = true` with no table version, when the pack is activated, then the module
     rejects it with GED-E-003.

#### GED-FR-004 — Determine role- and category-conditional documents

- **Priority:** Must
- **Actors:** HRS Compliance Manager, HRS Administrator
- **Statement:** The module shall evaluate conditional requirements against the employee's category,
  job family, role code, worksite type, nationality, sponsorship type and dependent age on the
  evaluation date, and shall include a conditional document only when every predicate is true.
- **Preconditions:** A conditional requirement exists with at least one predicate.
- **Trigger:** Employee registration, job or role change, dependent age change, or daily evaluation.
- **Outcome:** The requirement is `APPLICABLE` and mandatory for the person, or `NOT_APPLICABLE`
  and excluded from the checklist.
- **Rules:** GED-BR-004
- **Acceptance criteria:**
  1. Given a UAE requirement for `POLICE_CLEARANCE` where `role_code IN (DRIVER, SECURITY)`, when a
     `DRIVER` is evaluated, then the document is applicable and blocking.
  2. Given the same requirement, when an `ACCOUNTANT` is evaluated, then the document is not
     applicable and does not reduce the compliance score.
  3. Given a dependent child aged 17 on 2026-12-07 and a dependent requirement with maximum age 18,
     when evaluated on 2027-12-08, then the requirement is not applicable and the dependent
     eligibility review returns `INELIGIBLE` with reason `AGE_LIMIT`; no new dependent checklist is
     created.

### 3.2 Employee and Dependent Register

#### GED-FR-005 — Register an employee document profile

- **Priority:** Must
- **Actors:** HRS Administrator
- **Statement:** The module shall register an employee document profile from the HRS master,
  snapshotting employee identifier, legal entity, country, employee category, nationality, job,
  role, worksite and sponsorship, and shall resolve the applicable requirement set for the
  registration date.
- **Preconditions:** The employee exists in the HRS master, or manual master mode is active.
- **Trigger:** Hire, transfer, rehire, or manual registration.
- **Outcome:** An employee profile and a CURRENT `DocumentChecklist` for the employee.
- **Rules:** GED-BR-027
- **Interfaces:** EXT-GED-HRS-01
- **Acceptance criteria:**
  1. Given an expatriate hired into a UAE legal entity on 2027-02-01, when the profile is
     registered, then a checklist is generated with the UAE expatriate requirement set and the
     employee appears in the missing-document register until each mandatory document is verified.
  2. Given an employee identifier that the HRS master does not return, when registration is
     attempted, then the module raises GED-E-025 and creates no profile.
  3. Given a terminated employee, when the profile is refreshed, then no new alerts are scheduled
     and existing alerts are closed with reason `EMPLOYEE_TERMINATED`.

#### GED-FR-006 — Register dependents and dependent eligibility

- **Priority:** Must
- **Actors:** HRS Administrator, Employee
- **Statement:** The module shall register each dependent with relationship, date of birth,
  nationality, sponsorship, residency status and insurance requirement, and shall determine
  dependent eligibility and the dependent document requirement set on the registration date.
- **Preconditions:** The sponsoring employee profile exists and is active.
- **Trigger:** Employee declaration, family status change, or annual dependent review.
- **Outcome:** A `Dependent` record with eligibility status and, when eligible, a dependent
  checklist.
- **Rules:** GED-BR-004, GED-BR-027
- **Interfaces:** EXT-GED-HRS-01
- **Acceptance criteria:**
  1. Given a spouse sponsored by a UAE expatriate, when registered with residency status
     `RESIDENT`, then eligibility is `ELIGIBLE` and the dependent requirement set includes passport,
     residence visa, Emirates ID and medical insurance.
  2. Given a child whose date of birth makes the child older than the configured dependent age
     limit, when registered, then eligibility is `INELIGIBLE` with reason `AGE_LIMIT` and no
     dependent checklist is created.
  3. Given two ACTIVE spouses for the same employee when the country pack limits one spouse, when
     the second is registered, then the module rejects it with GED-E-003.

#### GED-FR-007 — Generate a per-person document checklist

- **Priority:** Must
- **Actors:** HRS Administrator, Line Manager, Employee
- **Statement:** The module shall generate a `DocumentChecklist` for an employee on a stated
  evaluation date that lists every applicable requirement with the satisfying document, expiry
  status, verification status, days remaining and blocking flag, and a summary of mandatory,
  satisfied, expiring, expired, missing and rejected counts.
- **Preconditions:** The employee profile and requirement set exist.
- **Trigger:** Registration, daily evaluation, document change, or on-demand inquiry.
- **Outcome:** A CURRENT checklist whose items reconcile to the requirement set and document
  records for the same date.
- **Rules:** GED-BR-005, GED-BR-016
- **Acceptance criteria:**
  1. Given a UAE expatriate with eight mandatory requirements, when the checklist is generated on
     2026-12-07 with six valid, one expiring and one expired document, then the checklist shows
     `mandatory_count = 8`, `score_percent = 87.50` and `eligibility_status = BLOCKED`.
  2. Given a requirement with no captured document, when the checklist is generated, then the item
     has `expiry_status = MISSING`, no document identifier and `blocking = true` when the
     requirement is HARD.
  3. Given a checklist generated on 2026-12-07 and a new document verified on 2026-12-08, when the
     checklist is regenerated, then the 2026-12-07 checklist remains immutable and the new one is
     CURRENT.

#### GED-FR-008 — Operate manual master mode

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Compliance Manager, DPO
- **Statement:** The module shall support manual creation and maintenance of employee and dependent
  master data when the HRS interface is unavailable, flagging every affected record `source =
  MANUAL`, requiring a reason, and scheduling reconciliation within the configured review period.
- **Preconditions:** Manual master mode is permitted by configuration and approved by the HRS
  Compliance Manager.
- **Trigger:** HRS interface unavailable at registration, or a country go-live before HRS coverage.
- **Outcome:** Locally maintained employee and dependent profiles with a reconciliation obligation
  and a visible data-source flag in reports.
- **Rules:** GED-BR-027
- **Interfaces:** EXT-GED-HRS-01
- **Acceptance criteria:**
  1. Given manual master mode active, when an HRS Administrator registers an employee with a
     documented reason, then the profile is created with `source = MANUAL` and a reconciliation due
     date 90 days after creation.
  2. Given a manual record older than the configured review period without reconciliation, when the
     daily run executes, then GED-E-024 is raised to the HRS Compliance Manager and the record
     remains usable but flagged.
  3. Given the HRS interface becomes available, when reconciliation runs, then each manual record is
     matched by employee number and the flag is cleared only when all critical fields agree.

### 3.3 Capture, Copies and Versions

#### GED-FR-009 — Capture document metadata with masked identifier

- **Priority:** Must
- **Actors:** HRS Administrator, PRO, Employee
- **Statement:** The module shall capture the document type, requirement, number where the type
  carries one, issuing authority, issue and expiry dates, source, received date and confidentiality
  class for a holder, storing the full number as restricted data and a derived masked number for
  display and reporting.
- **Preconditions:** The holder is active; the document type is ACTIVE; the actor is authorized for
  the confidentiality class.
- **Trigger:** Receipt of a new document or a replacement.
- **Outcome:** A `DocumentVersion` in `CAPTURED` state with version 1 and a masked number; no
  requirement is satisfied until verification.
- **Rules:** GED-BR-005, GED-BR-006, GED-CALC-001
- **Acceptance criteria:**
  1. Given an Emirates ID number `784198512345678`, when captured, then the stored masked number is
     `78******5678` and the full number is visible only to a `RESTRICTED`-authorized role.
  2. Given issuance on 2027-03-01 and expiry on 2027-02-28, when capture is attempted, then the
     module rejects it with GED-E-005 and stores nothing.
  3. Given a required field missing, when capture is attempted, then the module rejects it with
     GED-E-004 and lists every missing field in business terms.

#### GED-FR-010 — Capture copies and integrity evidence

- **Priority:** Must
- **Actors:** HRS Administrator, Employee
- **Statement:** The module shall capture the required front, back or all pages of a document
  version, record the source, capture time, capturer, legibility and a content hash for every copy,
  and compute a composite version hash from the ordered copy hashes.
- **Preconditions:** A document version exists in `CAPTURED` state.
- **Trigger:** Scan, upload or portal download of a copy.
- **Outcome:** `DocumentCopy` records whose count and sides satisfy the document type; the version's
  `copy_set_complete` becomes true only when every required side or page is present.
- **Rules:** GED-BR-006, GED-BR-011
- **Acceptance criteria:**
  1. Given a type requiring front and back, when both copies are captured, then
     `copy_set_complete = true` and the composite hash is stable on re-read.
  2. Given the same document type with only the front captured, when verification is attempted,
     then the module rejects it with GED-E-006 and the document remains unverified.
  3. Given a stored copy whose content hash differs from the captured hash, when the version is
     opened for verification, then the module raises GED-E-007, quarantines the copy and blocks
     verification until re-capture.

#### GED-FR-011 — Create a new version and supersede the prior version

- **Priority:** Must
- **Actors:** HRS Administrator, PRO
- **Statement:** The module shall create a new `DocumentVersion` for a renewal or replacement,
  increment the version number, link it to the version it supersedes, mark the prior version
  `SUPERSEDED`, and preserve every prior version and its copies unchanged.
- **Preconditions:** The document record exists; a renewal task is open or a replacement reason is
  recorded.
- **Trigger:** Capture of a renewed or replacement document.
- **Outcome:** Exactly one CURRENT version; prior versions retained as history and shown on the
  document history.
- **Rules:** GED-BR-006, GED-BR-007
- **Acceptance criteria:**
  1. Given a passport at version 1 expiring 2027-06-30, when a renewed passport is captured with
     issue date 2027-03-01 and expiry 2037-03-01, then version 2 is CURRENT, version 1 is
     `SUPERSEDED`, and both remain retrievable.
  2. Given an attempt to edit version 1 after supersession, when the change is submitted, then the
     module rejects it as an immutable historical version with GED-E-005 and no historical value
     changes.
  3. Given a version 2 capture without a linked version 1, when the version is saved, then the
     module rejects it with GED-E-005 and preserves version 1.

#### GED-FR-012 — Detect duplicate and conflicting documents

- **Priority:** Must
- **Actors:** HRS Administrator
- **Statement:** The module shall detect a duplicate document number for the same holder and type
  within the configured duplicate window, and shall detect a second CURRENT document of the same
  type and requirement with overlapping validity.
- **Preconditions:** A document number and type are captured.
- **Trigger:** Capture or version creation.
- **Outcome:** A duplicate or conflict warning that blocks automatic requirement satisfaction until
  resolved by an authorized actor with a recorded reason.
- **Rules:** GED-BR-008, GED-BR-009
- **Acceptance criteria:**
  1. Given the same Iqama number captured twice for the same holder within 30 days, when the second
     capture is saved, then the module raises GED-E-008, keeps the second record in `CAPTURED`
     state, and flags it for duplicate resolution.
  2. Given two current UAE residence visas for the same holder with validity 2027-01-01 to
     2027-12-31 and 2027-06-01 to 2028-05-31, when the second is verified, then the module raises
     GED-E-009 and requires the earlier record to be superseded or revoked with evidence.
  3. Given a duplicate warning resolved with reason `REISSUED_DOCUMENT` and evidence, when the
     reviewer confirms, then the record proceeds to verification and the resolution is audited.

### 3.4 Dates, Expiry and Status

#### GED-FR-013 — Capture Gregorian and Hijri dates with conversion evidence

- **Priority:** Must
- **Actors:** HRS Administrator, PRO
- **Statement:** When the country pack uses Hijri or the document prints a Hijri date, the module
  shall capture both the Hijri and Gregorian expiry, record the conversion-table version, and
  resolve the authoritative Gregorian expiry using the dual-calendar tolerance rule.
- **Preconditions:** The country pack has `hijri_used = true` and an active table version.
- **Trigger:** Capture of an Iqama, residence permit, licence or other document printed with a
  Hijri date.
- **Outcome:** `expiry_date_hijri`, `hijri_table_version`, `expiry_date` and `expiry_date_source`
  are recorded; a conflict above tolerance is a data-quality exception.
- **Rules:** GED-BR-012, GED-BR-013, GED-CALC-005
- **Acceptance criteria:**
  1. Given a Saudi document with Hijri expiry 1448-03-15, table row mapping it to 2026-08-28, and a
     printed Gregorian expiry of 2026-08-29, when captured with tolerance 1 day, then the
     authoritative expiry is 2026-08-29, the source is `DUAL_AGREED`, and no exception is raised.
  2. Given the same Hijri date with a printed Gregorian expiry of 2026-09-05, when captured, then
     the difference of 8 days exceeds tolerance, GED-E-011 is raised, and blocking uses the earlier
     date 2026-08-28 until verification resolves the conflict.
  3. Given a Hijri date of 1449-05-30 and a table that defines month 5 of 1449 as 29 days, when the
     date is entered, then the module rejects it with GED-E-005 and requires the authority's
     printed date.

#### GED-FR-014 — Calculate validity status and days remaining

- **Priority:** Must
- **Actors:** System (daily evaluation); HRS Administrator, Line Manager (inquiry)
- **Statement:** The module shall calculate, for every document with an expiry, the signed days
  remaining from the evaluation date and a validity status of `VALID`, `EXPIRING`, `IN_GRACE` or
  `EXPIRED` using the configured alert horizon and grace period.
- **Preconditions:** The document has an authoritative Gregorian expiry.
- **Trigger:** Daily evaluation, document change, or inquiry.
- **Outcome:** Updated `validity_status` on the record and a computed `days_remaining` exposed to
  checklists, alerts and eligibility for the evaluation date.
- **Rules:** GED-CALC-002, GED-CALC-004
- **Acceptance criteria:**
  1. Given a residence visa expiring 2027-06-30, when evaluated on 2026-12-07, then
     `days_remaining = 205` and status `VALID` because 205 is greater than the 90-day horizon.
  2. Given the same visa, when evaluated on 2027-04-02, then `days_remaining = 89` and status
     `EXPIRING`.
  3. Given a document expiring 2026-12-31 with a 30-day grace period, when evaluated on 2027-01-15,
     then `days_remaining = -15`, 15 days of grace remain, and status `IN_GRACE`; on 2027-01-31 the
     status is `EXPIRED`.

#### GED-FR-015 — Test minimum validity for a business action

- **Priority:** Must
- **Actors:** HRS Administrator, PRO
- **Statement:** The module shall test, at a stated business action date, whether a document's
  remaining validity meets the configured minimum validity for that action, and shall report pass
  or fail with the shortfall in days.
- **Preconditions:** The document has an expiry and the requirement or type defines a minimum
  validity.
- **Trigger:** Visa renewal, permit submission, onboarding, travel request, or audit inquiry.
- **Outcome:** A pass/fail result with required expiry date and shortfall; a fail blocks the action
  when the requirement is blocking.
- **Rules:** GED-BR-015, GED-CALC-003
- **Acceptance criteria:**
  1. Given a passport expiring 2027-01-31 and a UAE residence renewal submitted on 2026-09-01 with
     a six-month minimum validity, when tested, then the required expiry is 2027-03-01, the shortfall
     is 29 days, and the action is blocked with GED-E-012.
  2. Given a passport expiring 2027-04-30 under the same action, when tested, then the action
     passes and the result records 241 days of remaining validity at the action date.
  3. Given an action date of 2026-08-31 and a six-month minimum, when the required expiry is
     calculated, then it is 2027-02-28 under the month-end clamp rule.

#### GED-FR-016 — Apply grace periods and post-grace blocking

- **Priority:** Must
- **Actors:** HRS Compliance Manager, HRS Administrator
- **Statement:** The module shall apply the configured grace period after expiry, report
  `IN_GRACE` until the grace end date, and treat the document as `EXPIRED` from the first day after
  the grace end date, blocking where the requirement is `HARD`.
- **Preconditions:** The document type or requirement has a grace period greater than zero.
- **Trigger:** Expiry date reached.
- **Outcome:** A grace-end alert, a grace status in the checklist, and a block that starts only
  after grace ends.
- **Rules:** GED-BR-014, GED-CALC-004
- **Acceptance criteria:**
  1. Given a medical fitness document expiring 2026-12-31 with a 30-day grace period, when
     evaluated on 2027-01-15, then the status is `IN_GRACE` and no block is published.
  2. Given the same document, when evaluated on 2027-01-31, then the status is `EXPIRED`, a HARD
     block is published, and `evt.ged.compliance.blocked` is emitted.
  3. Given a grace period of 45 days requested where the configured maximum is 30 days, when the
     requirement is saved, then the module rejects it with GED-E-003.

### 3.5 Verification

#### GED-FR-017 — Record verification of a document version

- **Priority:** Must
- **Actors:** HRS Administrator (verifier), PRO
- **Statement:** The module shall record a verification decision for a document version with the
  method, verifier, verification time, authority reference, supporting evidence copies, attestation
  and translation checks, outcome and re-verification due date, and shall prevent the capturer from
  verifying the same version.
- **Preconditions:** The version is CURRENT, the copy set is complete, and the verifier holds a
  verification role.
- **Trigger:** Completion of an authenticity check or authority confirmation.
- **Outcome:** A `VerificationRecord` with outcome `VERIFIED`, `REJECTED` or `PARTIAL`; the document
  becomes usable only on `VERIFIED`.
- **Rules:** GED-BR-005, GED-BR-011
- **Acceptance criteria:**
  1. Given a UAE residence visa copy set captured by actor A on 2026-12-07, when actor B verifies it
     against the ICP record and records authority reference `ICP-2026-77821`, then the document is
     `VERIFIED`, usable for eligibility, and the re-verification due date is 12 months later.
  2. Given the same version, when actor A (the capturer) attempts verification, then the module
     rejects it with GED-E-014 and leaves the document unverified.
  3. Given a rejection without a reason code, when the verifier submits, then the module rejects the
     submission with GED-E-004 and does not change the document status.

#### GED-FR-018 — Verify attestation and certified translation

- **Priority:** Must
- **Actors:** HRS Administrator, PRO
- **Statement:** When a document type requires attestation or certified translation, the module
  shall require separate evidence and a recorded check for each before the version can be verified.
- **Preconditions:** The document type or requirement lists `ATTESTATION` or `TRANSLATION` in its
  required evidence.
- **Trigger:** Verification of an education certificate, qualification, police clearance or other
  attestable document.
- **Outcome:** Attestation and translation evidence are linked to the verification; the version
  cannot be `VERIFIED` while either is missing.
- **Rules:** GED-BR-011
- **Acceptance criteria:**
  1. Given a Saudi education certificate requiring attestation and Arabic translation, when both the
     attested copy and the certified translation are linked and checked, then the version can be
     verified.
  2. Given the same certificate with attestation but no certified translation, when verification is
     attempted, then the module rejects it with GED-E-015 and lists the missing translation.
  3. Given an attestation from an authority not recognised for the destination country, when the
     verifier records the check, then the outcome must be `REJECTED` with reason
     `ATTESTATION_AUTHORITY_NOT_RECOGNISED`.

#### GED-FR-019 — Reject and rectify a document

- **Priority:** Must
- **Actors:** HRS Administrator, Employee
- **Statement:** The module shall record a rejection with a reason code, note and evidence, keep the
  rejected version on file, and allow a corrected version to be captured and verified without
  deleting the rejection history.
- **Preconditions:** A verification decision with outcome `REJECTED` exists.
- **Trigger:** Rejection by the verifier or correction supplied by the employee.
- **Outcome:** The requirement remains unsatisfied until a corrected version is verified; the
  rejection and correction are both auditable.
- **Rules:** GED-BR-006, GED-BR-011
- **Acceptance criteria:**
  1. Given a rejected Emirates ID copy with reason `ILLEGIBLE`, when a readable copy is captured as
     version 2 and verified, then the requirement becomes satisfied and version 1 remains visible as
     rejected history.
  2. Given a rejection, when the same version is resubmitted without a new copy, then the module
     rejects the resubmission with GED-E-004 and requires a new version.
  3. Given a rejection resolved by a corrected version, when the daily evaluation runs, then the
     compliance score increases by the weight of the corrected requirement.

### 3.6 Alerts and Escalation

#### GED-FR-020 — Schedule expiry alerts at configured offsets

- **Priority:** Must
- **Actors:** HRS Administrator, PRO
- **Statement:** The module shall schedule one alert per document version and offset at the
  configured pre-expiry offsets, plus a grace-end alert when a grace period applies and a
  post-expiry alert on the first day after expiry, using the authoritative Gregorian expiry.
- **Preconditions:** The document has an expiry and an active requirement.
- **Trigger:** Capture or renewal of a version, or a change of alert configuration.
- **Outcome:** `DocumentAlert` records in status `PENDING` with scheduled dates and recipients.
- **Rules:** GED-BR-022, GED-CALC-002
- **Acceptance criteria:**
  1. Given a document expiring 2027-06-30 and offsets 90, 60, 30, 14, 7 and 1, when the version is
     verified on 2026-12-07, then alerts are scheduled for 2027-04-01, 2027-05-01, 2027-05-31,
     2027-06-16, 2027-06-23 and 2027-06-29.
  2. Given the same document renewed and verified on 2027-03-01, when the renewal completes, then
     all pending alerts for version 1 are closed with reason `RENEWED` and no further alert is sent.
  3. Given a document type with no expiry, when the document is captured, then no alert is
     scheduled and the checklist does not treat the document as expiring.

#### GED-FR-021 — Route and escalate unacknowledged alerts

- **Priority:** Must
- **Actors:** HRS Administrator, PRO, Line Manager, HRS Compliance Manager
- **Statement:** The module shall route each alert to the configured document owner and PRO, and
  shall escalate an unacknowledged alert to the line manager after the configured first escalation
  interval and to the HRS Compliance Manager after the second, recording each escalation.
- **Preconditions:** An alert is in status `SENT`.
- **Trigger:** Passage of the escalation interval without acknowledgement.
- **Outcome:** Escalation level increments, new recipients are notified, and the escalation is
  auditable.
- **Rules:** GED-BR-022
- **Acceptance criteria:**
  1. Given a 30-day alert sent on 2027-05-31 and a first escalation interval of three days, when it
     is not acknowledged by 2027-06-03, then it escalates to the line manager and
     `next_escalation_date` becomes 2027-06-07.
  2. Given continued non-acknowledgement, when 2027-06-07 is reached, then it escalates to the HRS
     Compliance Manager with level 2 and remains open.
  3. Given acknowledgement on 2027-06-01, when the daily escalation run executes, then no
     escalation occurs and the alert status is `ACKNOWLEDGED`.

#### GED-FR-022 — Acknowledge or snooze an alert

- **Priority:** Must
- **Actors:** HRS Administrator, PRO, Line Manager
- **Statement:** The module shall allow an authorized recipient to acknowledge an alert with
  evidence, or to snooze it with a reason for no more than the configured maximum snooze period and
  number of times.
- **Preconditions:** The alert is `SENT`, `ESCALATED` or `SNOOZED`.
- **Trigger:** Recipient action.
- **Outcome:** `ACKNOWLEDGED` with actor and time, or `SNOOZED` with a new send date and incremented
  snooze count.
- **Rules:** GED-BR-022
- **Acceptance criteria:**
  1. Given a sent alert, when the owner acknowledges it with a note that the renewal was submitted
     on 2027-02-10, then the status is `ACKNOWLEDGED`, escalation stops, and the note is retained.
  2. Given the same alert, when the owner snoozes it from 2027-05-31 to 2027-06-07 with reason
     `AWAITING_GOVERNMENT`, then the new send date is 2027-06-07 and the snooze count is 1.
  3. Given a third snooze attempt where the configured maximum is two, when submitted, then the
     module rejects it with GED-E-019 and offers escalation instead.

### 3.7 Renewal Workflow

#### GED-FR-023 — Create a renewal task at the lead time

- **Priority:** Must
- **Actors:** HRS Administrator, PRO
- **Statement:** The module shall create a renewal task at the configured lead time before expiry,
  assign an owner, list the documents and evidence required for the submission, and set the target
  submission date.
- **Preconditions:** The document is CURRENT and its requirement has a renewal lead time.
- **Trigger:** Lead-time date reached, manual initiation, or a legal change.
- **Outcome:** A `RenewalTask` in status `OPEN` with a unique task number and no duplicate open task
  for the same document.
- **Rules:** GED-BR-019, GED-CALC-002
- **Acceptance criteria:**
  1. Given a passport expiring 2027-06-30 and a lead time of 180 days, when the daily run executes
     on 2027-01-01, then a task is created with `target_submission_date = 2027-01-01`, owner PRO and
     priority `NORMAL`.
  2. Given an open task for the same document, when another task creation is attempted, then the
     module rejects it with GED-E-016 and returns the existing task.
  3. Given an employee terminated before the lead-time date, when the daily run executes, then no
     renewal task is created and the reason is recorded.

#### GED-FR-024 — Record a government submission and portal reference

- **Priority:** Must
- **Actors:** PRO
- **Statement:** The module shall record a government submission with channel, submission date,
  portal reference, appointment, authority status and supporting evidence, and shall require a
  portal reference for channels where the country pack mandates one.
- **Preconditions:** The renewal task is `IN_PREPARATION` and required items are satisfied or
  excepted.
- **Trigger:** Submission to a portal, typing centre or authority counter.
- **Outcome:** A `RenewalSubmission` and a task in `SUBMITTED` or `AWAITING_GOVERNMENT`.
- **Rules:** GED-BR-020
- **Acceptance criteria:**
  1. Given a MoHRE renewal submitted on 2027-02-10 with reference `MOHRE-2027-004512` and an
     appointment on 2027-02-18, when recorded, then the task is `SUBMITTED`, the reference and
     appointment are stored, and the receipt copy is linked.
  2. Given the same channel with the portal reference left blank, when saved, then the module
     rejects it with GED-E-017 and keeps the task `IN_PREPARATION`.
  3. Given an authority status `REJECTED` recorded on 2027-02-20 with a reason, when saved, then the
     task becomes `STALLED` and a corrective action is required before a new submission.

#### GED-FR-025 — Record government fees and receipts

- **Priority:** Must
- **Actors:** PRO
- **Statement:** The module shall record each government fee with type, amount and currency,
  payment date, payer, receipt number and receipt evidence, and shall reject a currency that is not
  the country pack's fee currency unless an exception is recorded.
- **Preconditions:** A submission exists.
- **Trigger:** Payment of a government or service fee.
- **Outcome:** `GovernmentFee` records that reconcile to receipts and are reportable by currency
  without conversion.
- **Rules:** GED-BR-021, GED-CALC-007
- **Acceptance criteria:**
  1. Given two UAE fees of AED 3,450.00 and AED 1,250.00, when recorded against one submission,
     then the fee report shows AED 4,700.00 and the individual receipts remain linked.
  2. Given a Bahrain fee recorded as BHD 390.000 and another as BHD 120.500, when aggregated, then
     the total is BHD 510.500 with three decimal places.
  3. Given a UAE fee entered in SAR, when saved, then the module raises GED-E-018 and requires
     either correction to AED or a recorded exception with approval.

#### GED-FR-026 — Complete a renewal and archive the prior version

- **Priority:** Must
- **Actors:** HRS Administrator, PRO
- **Statement:** The module shall complete a renewal only when the renewed document is captured,
  verified and linked to the prior version, and shall then supersede the prior version, close the
  alerts, complete the task and recalculate eligibility.
- **Preconditions:** The task is `AWAITING_GOVERNMENT` or `SUBMITTED`; the new version is verified.
- **Trigger:** Receipt of the renewed document.
- **Outcome:** New version CURRENT, prior version SUPERSEDED, task `COMPLETED`, alerts closed,
  eligibility republished.
- **Rules:** GED-BR-007, GED-BR-020
- **Acceptance criteria:**
  1. Given a passport renewed with version 2 verified on 2027-03-05, when the renewal is completed,
     then version 1 is `SUPERSEDED`, the task is `COMPLETED`, and all pre-expiry alerts close with
     reason `RENEWED`.
  2. Given an attempt to complete the task while version 2 is still `CAPTURED`, when submitted, then
     the module rejects it with GED-E-004 and the task remains open.
  3. Given an employee blocked because the old passport had expired, when the new version is
     verified, then eligibility recalculates to `CLEAR` and `evt.ged.compliance.unblocked` is
     published.

#### GED-FR-027 — Manage stalled, cancelled and repeated submissions

- **Priority:** Must
- **Actors:** PRO, HRS Compliance Manager
- **Statement:** The module shall record a stall with a reason and escalation, allow a cancelled
  renewal with a reason, and permit a new submission after a rejection while retaining every prior
  submission and its evidence.
- **Preconditions:** A renewal task exists.
- **Trigger:** Authority delay, rejection, withdrawal, employee exit, or cancellation.
- **Outcome:** Task status reflects reality; all prior submissions remain in history; the reason is
  auditable.
- **Rules:** GED-BR-020
- **Acceptance criteria:**
  1. Given a submission rejected on 2027-02-20, when a corrected submission with a new reference is
     recorded on 2027-03-01, then the task returns to `SUBMITTED`, both submissions are retained,
     and the earlier reference remains visible.
  2. Given an employee who resigns during renewal, when the task is cancelled with reason
     `EMPLOYEE_EXIT`, then the task is `CANCELLED`, pending alerts close and no completion event is
     emitted.
  3. Given a task stalled for more than the configured escalation period, when the daily run
     executes, then it escalates to the HRS Compliance Manager and appears on the renewal pipeline
     report as stalled.

### 3.8 Work Eligibility and Blocking

#### GED-FR-028 — Determine work eligibility for an employee

- **Priority:** Must
- **Actors:** System (daily evaluation); HRS Compliance Manager (review)
- **Statement:** The module shall determine `CLEAR`, `AT_RISK`, `BLOCKED` or `OVERRIDDEN` for each
  active employee on each evaluation date from the hard and advisory failures of blocking
  requirements, and shall publish the decision with its reasons.
- **Preconditions:** A CURRENT checklist exists for the employee and date.
- **Trigger:** Daily evaluation, document change, override decision, or on-demand inquiry.
- **Outcome:** A `WorkEligibilityDecision` with failure counts, reasons, override reference and a
  reproducible decision hash.
- **Rules:** GED-BR-016, GED-BR-018, GED-CALC-006
- **Acceptance criteria:**
  1. Given eight mandatory requirements with six valid, one expiring and one expired blocking
     medical fitness document, when evaluated on 2026-12-07, then the status is `BLOCKED`,
     `hard_failure_count = 1`, `advisory_failure_count = 0` and the compliance score is 87.50.
  2. Given all eight requirements valid and verified, when evaluated, then the status is `CLEAR` and
     no block is published.
  3. Given only an advisory requirement failing while all HARD requirements pass, when evaluated,
     then the status is `AT_RISK`, the employee remains eligible to work, and the owner is notified.

#### GED-FR-029 — Enforce or advise blocking at business control points

- **Priority:** Must
- **Actors:** HRS Administrator, Payroll Liaison, Line Manager, HRS Compliance Manager
- **Statement:** The module shall, for each failing blocking requirement, declare the employee
  ineligible for the configured control points — onboarding, payroll, site access and travel request
  — and shall publish that declaration as enforced or advisory according to the legal entity's
  configured blocking mode.
- **Preconditions:** A `BLOCKED` decision exists and the legal entity has a blocking mode.
- **Trigger:** Eligibility decision publication.
- **Outcome:** In `ENFORCED` mode, the control point receives an enforceable block and reason; in
  `ADVISORY` mode, the control point receives a warning and the block is reported but not applied.
- **Rules:** GED-BR-016, GED-BR-018
- **Interfaces:** EXT-GED-PYR-01
- **Acceptance criteria:**
  1. Given an enforced UAE legal entity and a medical fitness document that expired on 2026-12-02
     with no grace, when evaluated on 2026-12-03, then the employee is `BLOCKED` for payroll and
     site access and the payroll block list includes the employee before the next payroll cutoff.
  2. Given an advisory legal entity in the same situation, when evaluated, then the employee shows
     `BLOCKED` in GED but no enforceable payroll block is published, and the advisory list is
     exported to the Payroll Liaison.
  3. Given a travel request control point and a `BLOCKED` employee, when the request is evaluated,
     then the response states the blocking document and days since expiry.

#### GED-FR-030 — Override a work-eligibility block

- **Priority:** Must
- **Actors:** HRS Compliance Manager (approver), HRS Administrator (requester)
- **Statement:** The module shall allow an authorized approver to grant a time-limited override of a
  block for a defined scope and reason, with evidence, and shall require re-blocking when the
  override expires or is revoked.
- **Preconditions:** A `BLOCKED` decision exists; the requester is not the approver.
- **Trigger:** Document delay, medical appointment, document in transit, or emergency operation.
- **Outcome:** An `EligibilityOverride` in status `APPROVED`, a decision status `OVERRIDDEN` for the
  covered dates, and an automatic return to `BLOCKED` after expiry.
- **Rules:** GED-BR-017, GED-BR-018
- **Interfaces:** EXT-GED-PYR-01
- **Acceptance criteria:**
  1. Given a medical fitness block from 2026-12-03, when the HRS Compliance Manager approves an
     override from 2026-12-07 to 2026-12-21 for payroll and site access, with the appointment
     confirmation as evidence, then the status is `OVERRIDDEN` for those dates and payroll receives
     the override expiry.
  2. Given the same request, when the requester attempts to approve it, then the module rejects it
     with GED-E-014.
  3. Given a requested override of 45 days where the maximum is 30, when submitted, then the module
     rejects it with GED-E-019.
  4. Given an override approved through an unauthorized role, when the decision is saved, then the
     module rejects it with GED-E-020.
  5. Given an override that expires on 2026-12-21 and no new document, when evaluated on
     2026-12-22, then the status returns to `BLOCKED` and a new block event is published.

#### GED-FR-031 — Publish eligibility changes and the daily block list

- **Priority:** Must
- **Actors:** Payroll Liaison, HRS Administrator
- **Statement:** The module shall publish a daily block list and block or unblock events containing
  the employee, legal entity, status, reasons, blocking documents and override expiry, and shall
  make publication idempotent by decision identity.
- **Preconditions:** The daily evaluation has completed.
- **Trigger:** Daily schedule, or a status change outside the schedule.
- **Outcome:** A block list per legal entity and `evt.ged.compliance.blocked` or
  `evt.ged.compliance.unblocked` events; duplicate publication of the same decision is ignored.
- **Rules:** GED-BR-018
- **Interfaces:** EXT-GED-PYR-01
- **Acceptance criteria:**
  1. Given 120 employees in a UAE entity with three blocked employees, when the daily list is
     published, then the list contains exactly the three employees with reasons and override
     expiries where applicable.
  2. Given a decision already published, when the same decision is published again, then the
     consumer receives the same decision identifier, no duplicate block is created, and the
     publication is recorded as a replay.
  3. Given an unblock at 2026-12-16, when the list is published, then the employee is removed from
     the block list and `evt.ged.compliance.unblocked` includes the resolution `DOCUMENT_VERIFIED`.

### 3.9 Confidentiality and Access

#### GED-FR-032 — Classify documents and enforce role-based access

- **Priority:** Must
- **Actors:** DPO, HRS Compliance Manager, HRS Administrator, PRO, Internal Auditor
- **Statement:** The module shall assign every document record and copy a confidentiality class
  and shall permit access only to roles authorized for that class and for a stated business purpose,
  denying access otherwise.
- **Preconditions:** The confidentiality class is set on the type and may be raised, never lowered,
  on the record.
- **Trigger:** View, download, print, export or share of a document or copy.
- **Outcome:** Access allowed with a recorded purpose, or denied and logged; restricted classes are
  limited to the roles and conditions in the access matrix in §9.6.
- **Rules:** GED-BR-024, GED-BR-030
- **Acceptance criteria:**
  1. Given a `RESTRICTED` medical fitness document, when a Line Manager without the restricted role
     attempts to open the copy, then access is denied with GED-E-023 and the denial is logged.
  2. Given the same document, when the DPO opens it with purpose `LEGAL_REQUEST` and a recorded
     justification, then access is allowed and logged.
  3. Given a `CONFIDENTIAL` employment contract, when a PRO with purpose `GOVERNMENT_SUBMISSION`
     opens it, then access is allowed, the access is logged, and any report that includes the copy
     shows its class as `CONFIDENTIAL`.

#### GED-FR-033 — Mask identifiers in displays, reports and exports

- **Priority:** Must
- **Actors:** HRS Administrator, DPO
- **Statement:** The module shall display and export document and identity numbers only in masked
  form, and shall permit unmasking only through a separately authorized action with a recorded
  purpose and justification.
- **Preconditions:** The identifier is classified `CONFIDENTIAL` or `RESTRICTED`.
- **Trigger:** Any display, report, export, notification or event payload.
- **Outcome:** Masked values follow GED-CALC-001; an unmask authorization applies only to the stated
  record and purpose, and every unmask action is logged.
- **Rules:** GED-BR-010, GED-BR-024
- **Acceptance criteria:**
  1. Given the Emirates ID `784198512345678`, when it appears on the expiry dashboard, then the
     displayed value is `78******5678`.
  2. Given a payroll block list export, when it is produced, then it contains the masked number and
     no full document number.
  3. Given an unmask request without justification, when submitted, then the module rejects it with
     GED-E-023 and leaves the value masked.

#### GED-FR-034 — Log access, download, print, export and unmask

- **Priority:** Must
- **Actors:** Internal Auditor, DPO
- **Statement:** The module shall create an immutable access log entry for every view, download,
  print, export, unmask and share of document data, including denied attempts, recording actor,
  role, action, holder, document or copy, purpose, time and result.
- **Preconditions:** An access attempt occurs.
- **Trigger:** The access action, whether allowed or denied.
- **Outcome:** A `DocumentAccessLog` entry that cannot be modified or deleted before its retention
  period ends.
- **Rules:** GED-BR-010, GED-BR-024
- **Acceptance criteria:**
  1. Given a restricted copy viewed by the HRS Compliance Manager, when the view completes, then a
     log entry exists with action `VIEW`, purpose `COMPLIANCE_REVIEW`, actor and timestamp.
  2. Given an attempted deletion of an access log entry, when submitted, then the module rejects it
     as an immutable log and records the attempt.
  3. Given a quarterly DPO review of unmask actions, when the access report is run, then every
     `UNMASK` entry shows a justification and the corresponding approval reference.

#### GED-FR-035 — Handle consent and data-subject requests

- **Priority:** Must
- **Actors:** DPO, Employee, HRS Administrator
- **Statement:** The module shall record consent for document processing where consent is the
  lawful basis, and shall support data-subject requests to access, correct, restrict or erase
  personal data within the configured response target, refusing only where retention, legal hold or
  another documented obligation applies.
- **Preconditions:** The request is verified as coming from the data subject or an authorized
  representative.
- **Trigger:** Employee request, DPO instruction, or a legal obligation.
- **Outcome:** A request record with decision, response date and reason; correction creates a new
  document or master-data change; erasure is refused or deferred with a stated basis when retention
  or hold applies.
- **Rules:** GED-BR-023, GED-BR-026
- **Acceptance criteria:**
  1. Given a verified access request from an employee, when the DPO responds within the configured
     30-day target, then the response lists the employee's documents, holders, versions and access
     log summary in masked form and is recorded as completed.
  2. Given a correction request for a misspelt name, when the correction is approved, then a new
     version or a master-data change is recorded with the evidence and the prior value remains in
     history.
  3. Given an erasure request for a document under an active legal hold, when assessed, then the
     request is refused for the held records with reason `LEGAL_HOLD`, the remaining records are
     handled separately, and the refusal is communicated.

### 3.10 Retention, Legal Hold and Disposal

#### GED-FR-036 — Apply retention schedules and calculate disposal eligibility

- **Priority:** Must
- **Actors:** Records Manager, DPO
- **Statement:** The module shall assign a retention policy to every document category, calculate
  the retention end date from the configured trigger event, and identify records eligible for
  disposal only when the retention end date has passed and no legal hold applies.
- **Preconditions:** An ACTIVE retention policy exists for the country and category.
- **Trigger:** Termination, expiry, creation, contract end, dependent exit, or a scheduled
  retention run.
- **Outcome:** A retention end date and disposal eligibility status per record, with the policy
  reference and legal basis.
- **Rules:** GED-BR-023, GED-CALC-008
- **Acceptance criteria:**
  1. Given an employee terminated on 2026-11-30 and a seven-year retention policy triggered by
     termination, when the retention date is calculated, then the retention end is 2033-11-30 and
     disposal becomes eligible on 2033-12-01.
  2. Given a record with no matching retention policy, when the retention run executes, then
     GED-E-022 is raised and the record is retained by default.
  3. Given a record with an active legal hold, when the retention run executes, then the record is
     excluded from the eligible list and shows `ON_HOLD`.

#### GED-FR-037 — Place and release legal holds

- **Priority:** Must
- **Actors:** Legal Counsel, DPO, Records Manager
- **Statement:** The module shall place a legal hold on records selected by employee, document,
  document type, legal entity or country, block disposal while the hold is active, and release the
  hold only with Legal Counsel approval and a release reason.
- **Preconditions:** A litigation, investigation, regulator request or internal audit is notified.
- **Trigger:** Legal Counsel instruction.
- **Outcome:** A `LegalHold` in status `ACTIVE` or `RELEASED`; affected records show
  `legal_hold_flag = true` and cannot be disposed.
- **Rules:** GED-BR-023
- **Acceptance criteria:**
  1. Given a litigation hold placed on 2027-02-01 covering an employee and all document types, when
     the retention run executes, then every record in scope is `ON_HOLD` and none is eligible for
     disposal.
  2. Given a hold release requested by an HRS Administrator, when submitted, then the module rejects
     it with GED-E-020 because only Legal Counsel may release a hold.
  3. Given a released hold with a reason, when the retention run executes on the next day, then the
     records return to `RETAINED` and become eligible only if their retention end has passed.

#### GED-FR-038 — Dispose of records with evidence

- **Priority:** Must
- **Actors:** Records Manager, DPO, Legal Counsel
- **Statement:** The module shall dispose of eligible records only after dual approval by the
  Records Manager and DPO, shall remove copies and unmasked identifiers, retain a masked disposal
  record and certificate, and shall record the action in the audit trail.
- **Preconditions:** The record is eligible, no legal hold is active, and both approvals exist.
- **Trigger:** Approved retention disposal run.
- **Outcome:** Record status `DISPOSED`; copies removed; disposal certificate with record count,
  policy reference and approvals; audit entry; access logs retained for their own period.
- **Rules:** GED-BR-023, GED-BR-029
- **Acceptance criteria:**
  1. Given 25 eligible records with both approvals, when disposal executes, then 25 certificate
     lines are produced, all copies are removed, and a summary certificate records 25 records.
  2. Given one record under an active hold in the same batch, when disposal executes, then the
     batch excludes that record, reports one exclusion, and raises GED-E-021 for the excluded record.
  3. Given a disposal without DPO approval, when submitted, then the module rejects it with
     GED-E-004 and disposes nothing.

### 3.11 Compliance Snapshots and Reporting

#### GED-FR-039 — Generate an immutable compliance snapshot

- **Priority:** Must
- **Actors:** HRS Compliance Manager, Internal Auditor
- **Statement:** The module shall generate an immutable compliance snapshot for a legal entity,
  country, employee category or group on a stated date, recording population, requirement and
  status counts, score, exceptions and a content hash.
- **Preconditions:** The checklists for the scope and date are CURRENT or can be regenerated.
- **Trigger:** Month-end, statutory inspection, audit request, or management review.
- **Outcome:** A `ComplianceSnapshot` whose counts sum to the requirement total and whose score is
  reproducible.
- **Rules:** GED-BR-028, GED-CALC-006
- **Acceptance criteria:**
  1. Given 120 employees with eight mandatory requirements each, 840 valid, 36 expiring, 12 in
     grace, 48 expired, 18 missing and 6 rejected, when the snapshot is generated, then the
     requirement count is 960, the counts sum to 960, and the score is 91.25.
  2. Given a document verified the day after the snapshot date, when the snapshot is viewed again,
     then its values and hash are unchanged; a corrected snapshot is generated separately with a new
     identifier.
  3. Given a snapshot whose counts do not reconcile to its checklist items, when generation is
     attempted, then the module rejects it with GED-E-004 and publishes no snapshot.

#### GED-FR-040 — Produce the statutory inspection pack

- **Priority:** Must
- **Actors:** HRS Compliance Manager, Internal Auditor, DPO
- **Statement:** The module shall produce an inspection pack for a legal entity, country and period
  containing the population, requirement set, document status summary, exceptions and overrides,
  verification evidence index, access-log summary and retention status, in masked form.
- **Preconditions:** A compliance snapshot exists for the period end.
- **Trigger:** Labour or immigration inspection, internal audit, or management request.
- **Outcome:** A pack whose contents reconcile to the snapshot and the underlying records, with an
  evidence index that names each document version and verification reference.
- **Rules:** GED-BR-028
- **Acceptance criteria:**
  1. Given a UAE legal entity with 25 employees and a snapshot at 2026-12-31, when the pack is
     produced, then it contains 25 employee checklist summaries, the requirement set and an index of
     every verified document version.
  2. Given an employee with an active override, when the pack is produced, then the override, its
     approver, evidence reference and expiry are included in the exceptions section.
  3. Given a request for unmasked numbers in the pack, when approved by the DPO, then the pack
     contains the unmasked values, is marked `RESTRICTED`, and every export is logged.
  4. Given a pack requested for a period with no compliance snapshot, when requested, then the
     module rejects it with GED-E-004 and states the missing snapshot date.

### 3.12 Interfaces and Reconciliation

#### GED-FR-041 — Synchronise and reconcile with the HRS master

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Compliance Manager
- **Statement:** The module shall consume employee, dependent and employment changes from the HRS
  master, apply them from their effective date, and reconcile the GED population to the HRS
  population at the configured frequency with count and critical-field tolerance.
- **Preconditions:** The HRS interface or manual master mode is available.
- **Trigger:** HRS event, scheduled sync, or monthly reconciliation.
- **Outcome:** Updated GED profiles and a reconciliation result listing missing, extra and mismatched
  records; critical mismatches raise exceptions regardless of count tolerance.
- **Rules:** GED-BR-027
- **Interfaces:** EXT-GED-HRS-01
- **Acceptance criteria:**
  1. Given 1,200 HRS employees and 1,198 GED profiles, when the monthly reconciliation runs with a
     0.5% count tolerance, then the two missing records are listed, the count difference of 0.17% is
     within tolerance, and the reconciliation completes with exceptions.
  2. Given an employee terminated in HRS on 2026-11-30 but still active in GED, when reconciliation
     runs, then a critical mismatch is raised even though the count is within tolerance, and the
     employee's future alerts are stopped.
  3. Given a dependent removed from HRS, when the change is applied, then the dependent is exited in
     GED, open dependent documents are retained under retention, and no new dependent alerts are
     created.

#### GED-FR-042 — Publish document and eligibility events

- **Priority:** Must
- **Actors:** System; HRS and Payroll consumers
- **Statement:** The module shall publish business events for document capture, verification,
  rejection, expiring, expiry, renewal, and compliance block or unblock, with a canonical name,
  version, occurred time, ordering key and idempotency key.
- **Preconditions:** The business transaction has committed.
- **Trigger:** The corresponding state transition.
- **Outcome:** Events available to consumers with the payload defined in §7.4; a replay uses the
  same event identifier and does not create a second business fact.
- **Rules:** GED-BR-031
- **Interfaces:** EXT-GED-PYR-01; published events in §7.4
- **Acceptance criteria:**
  1. Given a renewed passport verified as version 2, when the transaction commits, then
     `evt.ged.document.renewed` is published with the document, employee, version, expiry and prior
     version identifiers.
  2. Given a publication retry after a transport failure, when the same event is published again,
     then the event identifier is unchanged and the consumer can discard the duplicate.
  3. Given a document that expires at the end of the day, when the daily run executes, then
     `evt.ged.document.expired` is published once and the block decision is published separately.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GED-BR-001 | A document type code is unique within its country, and every type records its authority, expiry convention, copy requirement, confidentiality class, retention class and blocking capability before activation. | All document types | Configuration save and activation | GED-E-001, GED-E-003 |
| GED-BR-002 | Every requirement and country rule carries an effective-from date, a review date and a policy source note; no rule is timeless, and an activation never changes a past evaluation. | All configuration | Configuration save and activation | GED-E-003 |
| GED-BR-003 | Two ACTIVE requirements for the same population key and document type may not have overlapping effective periods. | Document requirements | Configuration save | GED-E-002 |
| GED-BR-004 | A conditional requirement applies only when every predicate is true for the person on the evaluation date; a non-matching conditional requirement is not applicable and is excluded from mandatory counts. | Requirement resolution | Every checklist generation | — |
| GED-BR-005 | A captured copy is not a verified document. Only a CURRENT version with a VERIFIED verification record satisfies a requirement. | Verification and eligibility | Continuous | — |
| GED-BR-006 | A document version and its copies are immutable after capture; a correction or renewal creates a new version and leaves the prior version and its verification history intact. | Document versions and copies | Every capture and verification | GED-E-005 |
| GED-BR-007 | Exactly one version of a document is CURRENT; a new current version supersedes the prior one and records the supersession link. | Document versions | Version capture | GED-E-005 |
| GED-BR-008 | A document number may not be captured twice for the same holder and document type within the configured duplicate window without a recorded resolution. | Document capture | Capture and version creation | GED-E-008 |
| GED-BR-009 | Two CURRENT documents of the same document type and requirement may not have overlapping validity for the same holder; one must be superseded or revoked with evidence. | Document verification | Verification | GED-E-009 |
| GED-BR-010 | Document and identity numbers are stored as restricted data and displayed, reported, exported and published only in masked form; unmasking requires an authorized role, purpose and justification and is logged. | All outputs | Every access and export | GED-E-023 |
| GED-BR-011 | Verification requires the complete copy set, the evidence listed by the type, a verifier different from the capturer, and attestation and translation checks where required. | Verification | Verification decision | GED-E-014, GED-E-015 |
| GED-BR-012 | When Hijri is used, the Hijri expiry, Gregorian expiry and conversion-table version are stored together; a record without the table version cannot be verified. | Documents with Hijri dates | Capture and verification | GED-E-010 |
| GED-BR-013 | When the Hijri-derived and printed Gregorian expiries differ by more than the dual-calendar tolerance, the record is a date conflict, the earlier date governs blocking, and verification is required to resolve it. | Documents with Hijri dates | Capture and verification | GED-E-011 |
| GED-BR-014 | A grace period is configured, never assumed; it is capped by the configured maximum, runs from the day after expiry, and does not extend the document's printed validity. | All documents with expiry | Capture and daily evaluation | GED-E-003 |
| GED-BR-015 | Minimum validity is tested against the date of the business action, not the date of data entry, and a failure states the required expiry date and the shortfall in days. | Minimum-validity tests | Business action | GED-E-012 |
| GED-BR-016 | A HARD blocking failure makes an employee ineligible for the configured control points; an ADVISORY failure warns but never blocks. A failure within grace does not block until grace ends. | Work eligibility | Every evaluation | GED-E-013 |
| GED-BR-017 | An override requires an approver other than the requester, a reason, evidence, a defined scope, and an end date within the configured maximum; otherwise it is rejected. | Overrides | Override approval | GED-E-019, GED-E-020, GED-E-014 |
| GED-BR-018 | An override changes neither the compliance score nor the verification status; when it expires or is revoked, the block applies again from that date and a new block event is published. | Overrides and eligibility | Every evaluation | GED-E-013 |
| GED-BR-019 | A renewal task is created at the configured lead time, and only one task per document may be open at a time. | Renewal | Daily evaluation | GED-E-016 |
| GED-BR-020 | A submission must carry a portal reference where the channel requires one, and a renewal cannot complete until the renewed version is verified. | Renewal | Submission and completion | GED-E-017, GED-E-004 |
| GED-BR-021 | A government fee is recorded in the country pack's fee currency with a receipt; fees in different currencies are never added, and refunds are recorded as refund lines rather than negative fees. | Fees | Fee capture and reporting | GED-E-018, GED-E-004 |
| GED-BR-022 | Alerts are scheduled at every configured offset for each version, one per version and offset; snoozes require a reason, are limited in number and duration, and unacknowledged alerts escalate on the configured intervals. | Alerts | Daily alert run | GED-E-019 |
| GED-BR-023 | Retention follows the configured schedule and trigger; a record with no matching policy is retained by default, and no record under an active legal hold may be disposed, anonymised or archived in a way that removes its content. | Retention | Retention run and disposal | GED-E-021, GED-E-022 |
| GED-BR-024 | Access to a document requires a role authorized for its confidentiality class and a stated purpose; access to a dependent's restricted document additionally requires the sponsoring employee relationship, the DPO role or an approved legal request. | Access | Every access attempt | GED-E-023 |
| GED-BR-025 | The employer never takes or records custody of an employee's or dependent's original passport, identity card, residence card or permit card; only copies and a return acknowledgement may be recorded. | Custody | Onboarding and document handling | GED-E-003 |
| GED-BR-026 | A data-subject request is answered within the configured target; erasure is refused or deferred only where retention, legal hold, an investigation or another documented obligation applies, and the refusal states the basis. | Data protection | Request handling | GED-E-021, GED-E-022 |
| GED-BR-027 | A manually maintained employee or dependent record is flagged `MANUAL`, carries a reason, and must be reconciled to the HRS master within the configured review period. | Manual master mode | Registration and reconciliation | GED-E-024 |
| GED-BR-028 | A compliance snapshot is immutable, reconciles to its checklist items, and is never recalculated by a later requirement change; a correction creates a new snapshot. | Compliance reporting | Snapshot generation | GED-E-004 |
| GED-BR-029 | Disposal requires dual approval by the Records Manager and the DPO, a passed retention date, no active hold, and a disposal certificate retained after the content is removed. | Disposal | Disposal run | GED-E-004, GED-E-021 |
| GED-BR-030 | A confidentiality class may be raised on a document record but never lowered; a copy inherits at least the parent's class. | Confidentiality | Capture and reclassification | GED-E-003 |
| GED-BR-031 | Every published event has a canonical name, version, occurred time, ordering key and idempotency key; a replay of the same event identifier does not create a second business fact. | Events | Publication | GED-E-004 |

### 4.2 Calculation Rules

Sign convention used throughout: `days_remaining` is negative after expiry and zero on the expiry
date; shortfall, grace days remaining and fee amounts are non-negative; a `REFUND` fee is a positive
amount subtracted in the net total; scores run from 0.00 to 100.00. Rounding is half-up at the stated
step only; no intermediate value is rounded unless the calculation says so.

#### GED-CALC-001 — Mask and hash an identifier

- **Inputs:** `raw_number` (string), `identifier_kind` (enum), mask configuration
  (`keep_first = 2`, `keep_last = 4`, `mask_length = 6`, `mask_char = *`), stored hash salt.
- **Normalisation:** remove spaces, hyphens and slashes; convert letters to upper case; reject an
  empty result.
- **Formula:**
  - If `LENGTH(normalised) >= 8`: `masked = first 2 + mask_char repeated 6 + last 4`.
  - If `4 <= LENGTH(normalised) < 8`: `masked = first 1 + mask_char repeated 6 + last 3`.
  - If `LENGTH(normalised) < 4`: `masked = mask_char repeated 6 + last 2`.
  - `number_hash = HASH(salt || normalised)`, using a deterministic collision-resistant hash
    configured for the deployment.
- **Rounding:** none.
- **Worked example:** Emirates ID `784-1985-1234567-8` normalises to `784198512345678` (15 digits);
  the masked value is `78******5678`. Passport `A12345678` normalises to `A12345678`; the masked
  value is `A1******5678`.
- **Edge cases:** a document with no number stores `masked_number = 'N/A'` and no hash; a number
  shorter than four characters reveals only the last two; a number with Arabic-Indic digits is
  converted to Western digits before normalisation; the full number is stored only in the restricted
  field and is never used as a report key.

#### GED-CALC-002 — Expiry offsets, days remaining and validity status

- **Inputs:** `expiry_date` (date), `as_of_date` (date), `alert_offsets` (ordered list of days,
  default 90, 60, 30, 14, 7, 1), `renewal_lead_days` (int), `grace_days` (int), `expiry_horizon_days`
  (int, default 90).
- **Formulas:**
  - `days_remaining = expiry_date - as_of_date`, in calendar days; the result is negative after
    expiry and zero on the expiry date.
  - `alert_date(offset) = expiry_date - offset` days.
  - `renewal_start_date = expiry_date - renewal_lead_days` days.
  - `grace_end_date = expiry_date + grace_days` days.
  - Status:
    - no expiry date → `VALID` (non-expiring document);
    - `days_remaining > expiry_horizon_days` → `VALID`;
    - `0 <= days_remaining <= expiry_horizon_days` → `EXPIRING`;
    - `days_remaining < 0` and `grace_days > 0` and `-days_remaining <= grace_days` → `IN_GRACE`;
    - otherwise → `EXPIRED`.
- **Rounding:** none; dates are whole calendar days. The calculation uses the Gregorian date, not a
  timestamp, so time zones do not change the day count.
- **Worked example:** expiry 2027-06-30, as_of 2026-12-07 → `days_remaining = 205`, status `VALID`.
  The same document on 2027-04-02 → 89 days, `EXPIRING`. Alerts are 2027-04-01, 2027-05-01,
  2027-05-31, 2027-06-16, 2027-06-23 and 2027-06-29. A renewal lead time of 180 days gives a start
  date of 2027-01-01.
- **Edge cases:** a 29 February expiry in a non-leap year is invalid input; month-end and year-end
  are handled by calendar subtraction, not by assuming 30-day months; a document expiring today has
  `days_remaining = 0` and is `EXPIRING` (not `IN_GRACE`); a negative grace period is invalid.

#### GED-CALC-003 — Minimum-validity test and shortfall

- **Inputs:** `document_expiry` (date), `action_date` (date), `min_validity_months` (int) or
  `min_validity_days` (int).
- **Formulas:**
  - `required_expiry = ADD_MONTHS(action_date, min_validity_months)` using the month-end clamp: if
    the target month has fewer days than the action day, use the last day of the target month. If the
    rule is expressed in days, `required_expiry = action_date + min_validity_days`.
  - Pass when `document_expiry >= required_expiry`.
  - `shortfall_days = required_expiry - document_expiry` when the test fails; otherwise 0.
  - `remaining_validity_days = document_expiry - action_date`.
- **Rounding:** none; the comparison is by calendar date.
- **Worked example:** passport expiry 2027-01-31, UAE residence renewal on 2026-09-01, minimum six
  months. Required expiry = 2027-03-01. The passport fails; the shortfall is 29 days. With a passport
  expiry of 2027-04-30 the test passes and the remaining validity is 241 days.
- **Edge cases:** action on 2026-08-31 plus six months clamps to 2027-02-28, and a passport expiring
  exactly on 2027-02-28 passes; a document without expiry passes; a minimum expressed in days takes
  precedence over the month rule when both are configured.

#### GED-CALC-004 — Grace period and post-grace blocking

- **Inputs:** `expiry_date`, `grace_days` (int, 0..configured maximum), `as_of_date`.
- **Formulas:**
  - `grace_end_date = expiry_date + grace_days`.
  - `grace_days_remaining = grace_end_date - as_of_date` when `as_of_date` is after expiry and on or
    before the grace end; otherwise 0.
  - Status is `IN_GRACE` while `expiry_date < as_of_date <= grace_end_date`; the first blocking day
    is `grace_end_date + 1`.
- **Rounding:** none.
- **Worked example:** expiry 2026-12-31, grace 30 days, grace end 2027-01-30. On 2027-01-15 the
  status is `IN_GRACE` with `days_remaining = -15` and 15 grace days remaining. On 2027-01-31 the
  status is `EXPIRED` and a HARD block starts.
- **Edge cases:** grace 0 means blocking starts on the day after expiry; a grace period longer than
  the configured maximum is rejected; grace does not change the printed expiry, the minimum-validity
  calculation or the compliance score.

#### GED-CALC-005 — Dual-calendar expiry resolution

- **Inputs:** `hijri_expiry` (Hijri date), `hijri_calendar_code` and `hijri_table_version`,
  `printed_gregorian_expiry` (optional date), `tolerance_days` (int, default 1).
- **Conversion:** `table_gregorian = CONVERT_HIJRI(hijri_expiry, table_version)`. The conversion is
  table lookup, not astronomical arithmetic; an unknown table version is an error, not an estimate.
- **Formulas:**
  - No printed Gregorian date: `authoritative_expiry = table_gregorian`, source `HIJRI_DERIVED`.
  - Printed date present: `delta = ABS(printed_gregorian_expiry - table_gregorian)` in days.
    - `delta <= tolerance_days`: `authoritative_expiry = printed_gregorian_expiry`, source
      `DUAL_AGREED`.
    - `delta > tolerance_days`: `authoritative_expiry = MIN(printed_gregorian_expiry,
      table_gregorian)`, source `DUAL_CONFLICT`, and a date-conflict exception is raised.
- **Rounding:** none; dates are whole days.
- **Worked example:** Hijri expiry 1448-03-15 maps to 2026-08-28; the printed Gregorian expiry is
  2026-08-29. Delta = 1 day, within tolerance, so the authoritative expiry is 2026-08-29 and the
  source is `DUAL_AGREED`. If the printed date were 2026-09-05, delta = 8 days, so the authoritative
  expiry for blocking is 2026-08-28 and GED-E-011 is raised.
- **Edge cases:** a missing table version is GED-E-010; a Hijri date whose day exceeds the table's
  month length is invalid; the tolerance applies only to the Gregorian pairing, never to the Hijri
  date itself; a document with only a Hijri date and no printed Gregorian date remains valid evidence
  when the table is authoritative for the country.

#### GED-CALC-006 — Compliance score

- **Inputs:** applicable requirement items for one employee or population on an evaluation date;
  each item has a necessity, a verification status and a validity status.
- **Formula:**
  - `mandatory_count = COUNT(items WHERE necessity IN (MANDATORY, CONDITIONAL) AND applicable = true)`.
  - `satisfied_count = COUNT(items WHERE mandatory AND verification_status = VERIFIED AND validity_status IN (VALID, EXPIRING))`.
  - `score_percent = ROUND_HALF_UP(satisfied_count * 100 / mandatory_count, 2)`, or `100.00` when
    `mandatory_count = 0`.
  - `IN_GRACE` is **not** satisfied for the score, even though it may not yet block. `MISSING`,
    `REJECTED`, `EXPIRED`, `PENDING` and `IN_REVIEW` are not satisfied. Optional items are excluded
    from both the numerator and the denominator.
- **Rounding:** half-up to two decimal places at the final step only.
- **Worked example:** eight mandatory requirements, six `VALID` and verified, one `EXPIRING` and
  verified, one `EXPIRED`. Satisfied = 7; score = 7 × 100 / 8 = 87.50. At population level, 960
  requirement instances with 840 valid and 36 expiring give 876 × 100 / 960 = 91.25.
- **Edge cases:** a document that is `VERIFIED` but `EXPIRED` is not satisfied; a captured but
  unverified document is not satisfied; an override does not increase the score; a conditional
  requirement that is not applicable is excluded even if the document is missing.

#### GED-CALC-007 — Government fee aggregation by currency

- **Inputs:** fee records with `amount = {amount, currency}`, `fee_type`, `paid_date`, country.
- **Formula:** for each currency `c`:
  - `gross(c) = SUM(amount WHERE currency = c AND fee_type <> REFUND)`.
  - `refunds(c) = SUM(amount WHERE currency = c AND fee_type = REFUND)`.
  - `net(c) = gross(c) - refunds(c)`.
  - Round each total once to `MINOR_UNITS(c)`; never convert between currencies and never present a
    single total across currencies.
- **Rounding:** half-up to the currency's ISO 4217 minor units: AED, SAR and QAR 2; BHD, OMR and KWD
  3; USD 2.
- **Worked example:** AED 3,450.00 + AED 1,250.00 = AED 4,700.00; a refund of AED 250.00 gives AED
  4,450.00 net. BHD 390.000 + BHD 120.500 = BHD 510.500. QAR 100.00 + QAR 100.00 = QAR 200.00.
  OMR 50.000 + OMR 20.000 = OMR 70.000. KWD 30.000 + KWD 10.000 = KWD 40.000.
- **Edge cases:** a fee in a currency other than the country pack's currency is an exception
  (GED-E-018), not silently converted; a refund without a receipt is rejected; fees with different
  reporting periods are grouped by `paid_date`, not by submission date.

#### GED-CALC-008 — Retention end date and disposal eligibility

- **Inputs:** `trigger_date` (date), `retention_years` (int), `retention_months` (int),
  `trigger_event`, active legal holds, snapshot date.
- **Formula:**
  - `retention_end = ADD_MONTHS(trigger_date, retention_years * 12 + retention_months)` with the
    month-end clamp.
  - `disposal_eligible_from = retention_end + 1 day`.
  - A record is eligible only when `as_of_date >= disposal_eligible_from`, no ACTIVE legal hold
    covers it, and a matching ACTIVE retention policy exists.
- **Rounding:** none.
- **Worked example:** employee terminated 2026-11-30, seven-year retention triggered by termination:
  retention end 2033-11-30, disposal eligible from 2033-12-01. A legal hold placed 2027-02-01 keeps
  the record `ON_HOLD` after 2033-12-01 until released.
- **Edge cases:** a 29 February trigger plus a whole-year retention clamps to 28 February; no policy
  means retain, not dispose; a released hold does not shorten the retention period; disposal is
  blocked if any copy is referenced by an open investigation or access request.

### 4.3 Validation Rules

| ID | Validation | Applies to | Failure |
|---|---|---|---|
| GED-VAL-001 | Required fields are present and non-empty; a conditional field is required when its condition is true. | All entities | GED-E-004 |
| GED-VAL-002 | Dates use ISO 8601 `YYYY-MM-DD`; Hijri dates use the same form and are accompanied by a table version. | Dates | GED-E-005, GED-E-010 |
| GED-VAL-003 | Money uses `{amount, currency}` with a decimal string amount and an ISO 4217 currency; the amount scale does not exceed the currency's minor units plus two internal digits. | Fees and money fields | GED-E-018 |
| GED-VAL-004 | Document numbers are normalised before masking and hashing; only letters, digits and approved separators are accepted. | Document capture | GED-E-004 |
| GED-VAL-005 | Enumerated fields contain only the values defined in this specification; unknown values are rejected, not mapped silently. | All enums | GED-E-003 |
| GED-VAL-006 | An effective period has `effective_from <= effective_to`; a null `effective_to` means open-ended. | Configuration | GED-E-003 |
| GED-VAL-007 | A hash is a hexadecimal string of the configured length; a mismatch is a data-integrity failure. | Copies and snapshots | GED-E-007 |
| GED-VAL-008 | An override has `starts_on <= expires_on`, a duration within the configured maximum, and at least one scope. | Overrides | GED-E-019 |
| GED-VAL-009 | A legal hold scope contains at least one selector and a reason; a release has an authorized release reason. | Legal holds | GED-E-021 |
| GED-VAL-010 | A submission's channel belongs to the country pack's allowed channels, and a portal reference matches the configured format when the channel requires it. | Renewal submissions | GED-E-017 |
| GED-VAL-011 | A fee has a positive amount, a receipt number and a paid date on or after the submission date. | Fees | GED-E-004 |
| GED-VAL-012 | A checklist item count equals the number of applicable requirements, and a snapshot's status counts sum to its requirement count. | Checklists and snapshots | GED-E-004 |

### 4.4 Error Catalog

Error classes use the canonical vocabulary: `VALIDATION`, `POLICY`, `DUPLICATE`, `APPROVAL`,
`IMMUTABLE`, `DEPENDENCY`, `COMPLIANCE`.

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| GED-E-001 | `DUPLICATE` | A document type code already exists in the country. | "This document type code already exists for the country." | Open the existing type or choose a different code. |
| GED-E-002 | `VALIDATION` | An active requirement overlaps the same population and document type. | "An active requirement already covers this population and document type for the overlapping dates." | Adjust the population or effective dates, or supersede the existing requirement. |
| GED-E-003 | `VALIDATION` | A catalog, country, requirement or confidentiality rule is internally inconsistent. | "The rule is inconsistent and cannot be activated." | Correct the rule as indicated; approval is required for a policy exception. |
| GED-E-004 | `VALIDATION` | Required data, approval, evidence or reconciliation is missing or inconsistent. | "Required information is missing or does not reconcile." | Complete the missing information and resubmit. |
| GED-E-005 | `IMMUTABLE` | A date sequence, version chain or historical edit is invalid. | "The dates or version history are not valid; historical records cannot be changed." | Correct the capture or create a new version. |
| GED-E-006 | `VALIDATION` | The required copy set is incomplete. | "The required pages or sides of this document have not been captured." | Capture the missing copy and resubmit for verification. |
| GED-E-007 | `COMPLIANCE` | A copy hash does not match the captured hash. | "The document copy has failed its integrity check." | Quarantine the copy, re-capture, and record the integrity exception. |
| GED-E-008 | `DUPLICATE` | The same document number exists for the holder and type within the duplicate window. | "This document number is already recorded for this person and document type." | Open the existing record or record a documented duplicate resolution. |
| GED-E-009 | `POLICY` | Two current documents of the same type have overlapping validity. | "Another current document of this type covers the same period." | Supersede or revoke the earlier record with evidence. |
| GED-E-010 | `DEPENDENCY` | The Hijri conversion table or version is unavailable. | "The Hijri calendar version required for this document is not available." | Activate the correct table version or record the printed Gregorian date with authority evidence. |
| GED-E-011 | `COMPLIANCE` | The Hijri-derived and printed Gregorian expiries differ beyond tolerance. | "The Hijri and Gregorian expiry dates conflict beyond tolerance." | Verify against the issuing authority; the earlier date governs until resolved. |
| GED-E-012 | `POLICY` | A document does not meet the minimum validity for the action. | "The document does not meet the minimum validity required for this action." | Renew or replace the document; the shortfall is stated in days. |
| GED-E-013 | `COMPLIANCE` | A blocking document is expired beyond grace or missing. | "A mandatory document is not valid and the employee is not eligible for the selected control point." | Renew the document or request an authorized override. |
| GED-E-014 | `APPROVAL` | The verifier is the capturer, or the approver is the requester. | "The same person cannot perform both actions." | Assign a different verifier or approver. |
| GED-E-015 | `COMPLIANCE` | Attestation or certified translation required by the type is missing. | "The required attestation or certified translation is missing." | Obtain and link the evidence, then verify again. |
| GED-E-016 | `DUPLICATE` | An open renewal task already exists for the document. | "A renewal task is already open for this document." | Continue the existing task or cancel it with a reason. |
| GED-E-017 | `VALIDATION` | The portal reference is missing for a channel that requires it. | "A portal or authority reference is required for this submission channel." | Record the reference or change the channel. |
| GED-E-018 | `VALIDATION` | The fee currency does not match the country pack. | "The fee currency does not match the country's fee currency." | Correct the currency or record an approved exception. |
| GED-E-019 | `POLICY` | An override, snooze or other time-limited exception exceeds its limit or has invalid dates. | "The requested duration exceeds the permitted limit or the dates are invalid." | Shorten the period or escalate for a policy exception. |
| GED-E-020 | `APPROVAL` | The approver is not authorized for the decision. | "The selected approver is not authorized for this decision." | Route to the authorized role. |
| GED-E-021 | `COMPLIANCE` | An active legal hold prevents the requested disposal or erasure. | "This record is under legal hold and cannot be disposed of or erased." | Retain the record and refer to Legal Counsel. |
| GED-E-022 | `POLICY` | The retention period has not ended, no policy exists, or approval is missing. | "The record is not eligible for disposal under the retention policy." | Retain the record or correct the retention policy. |
| GED-E-023 | `POLICY` | The actor lacks the required role, purpose or justification. | "You are not authorized to access this document for the stated purpose." | Request access through the authorized role or record the purpose and justification. |
| GED-E-024 | `POLICY` | A manually maintained record is overdue for reconciliation. | "This manual record is overdue for reconciliation with the HRS master." | Reconcile the record and clear the flag. |
| GED-E-025 | `DEPENDENCY` | The HRS master record cannot be found or is ambiguous. | "The employee or dependent record could not be confirmed in the HRS master." | Correct the identifier or use manual master mode with approval. |

## 5. Algorithms

### 5.1 GED-ALG-001 — Resolve the requirement set for a person

```text
ALGORITHM GED-ALG-001 — Resolve the requirement set

INPUT:
  person: EmployeeView or DependentView
  sponsor: EmployeeView                         // present for a dependent
  as_of_date: date
  entity: LegalEntityView
  requirements: list<DocumentRequirement>
  types: list<DocumentType>
OUTPUT:
  requirement_set: list<ResolvedRequirement>    // one per document type
  excluded: list<{requirement_id, reason}>

PRECONDITIONS:
  - entity.status = ACTIVE
  - person belongs to entity on as_of_date

POSTCONDITIONS:
  - every item is applicable on as_of_date
  - no document type appears twice in requirement_set
  - excluded contains every requirement filtered out, with a reason

STEPS:
  1. LET candidates := requirements WHERE status = ACTIVE
       AND country_code = entity.registration_country_code
       AND (legal_entity_id IS NULL OR legal_entity_id = entity.legal_entity_id)
       AND effective_from <= as_of_date
       AND (effective_to IS NULL OR effective_to >= as_of_date)
  2. FOR EACH r IN candidates:
       IF r.holder_type <> holder_type(person) THEN exclude(r, "HOLDER_TYPE"); CONTINUE
       IF holder_type(person) = EMPLOYEE:
         IF r.employee_category <> ANY AND r.employee_category <> person.employee_category
           THEN exclude(r, "EMPLOYEE_CATEGORY"); CONTINUE
         IF r.job_family IS NOT NULL AND r.job_family <> person.job_family
           THEN exclude(r, "JOB_FAMILY"); CONTINUE
         IF r.role_code IS NOT NULL AND r.role_code <> person.role_code
           THEN exclude(r, "ROLE"); CONTINUE
         IF r.worksite_type <> ANY AND r.worksite_type <> person.worksite_type
           THEN exclude(r, "WORKSITE"); CONTINUE
       IF holder_type(person) = DEPENDENT:
         IF r.dependent_relationship <> ANY
            AND r.dependent_relationship <> person.relationship
           THEN exclude(r, "RELATIONSHIP"); CONTINUE
         LET age := AGE_IN_YEARS(person.date_of_birth, as_of_date)
         IF r.dependent_age_min IS NOT NULL AND age < r.dependent_age_min
           THEN exclude(r, "AGE_MIN"); CONTINUE
         IF r.dependent_age_max IS NOT NULL AND age >= r.dependent_age_max
           THEN exclude(r, "AGE_MAX"); CONTINUE
       IF r.necessity = CONDITIONAL:
         IF NOT ALL(predicate TRUE FOR person ON as_of_date FOR predicate IN r.condition)
           THEN exclude(r, "CONDITION_NOT_MET"); CONTINUE
       APPEND resolve(r) TO eligible
  3. GROUP eligible BY document_type_id
  4. FOR EACH group:
       LET chosen := the requirement with the highest specificity:
         (legal_entity_id IS NOT NULL) DESC,
         (role_code IS NOT NULL) DESC,
         (job_family IS NOT NULL) DESC,
         effective_from DESC
       IF more than one requirement has the same specificity and effective_from
         THEN RAISE GED-E-003
       APPEND chosen TO requirement_set
       FOR EACH other IN group EXCEPT chosen:
         APPEND {other.requirement_id, "MORE_SPECIFIC_RULE_APPLIES"} TO excluded
  5. ORDER requirement_set BY necessity (MANDATORY, CONDITIONAL, OPTIONAL), document_type.code
  6. RETURN requirement_set, excluded

ERRORS:
  - GED-E-003 if a CONDITIONAL requirement has no predicate or an unknown attribute
  - GED-E-003 if two equally specific ACTIVE requirements conflict and neither is superseded
```

**Worked example.** A UAE expatriate driver in legal entity `LE-AE-01` is evaluated on 2026-12-07.
The country catalog has 13 requirements. Two belong to another legal entity and are excluded by
scope; one is for `NATIONAL` only and is excluded by category; one is `OPTIONAL` ILOE for a category
the employee does not meet and is excluded by condition; one education attestation is conditional on
a degree-required job family and is also excluded. The remaining eight are: passport,
residence visa, Emirates ID, MoHRE work permit, employment contract, medical insurance, medical
fitness and bank/IBAN. The driver role matches the conditional police-clearance requirement, which
becomes the ninth. Result: nine applicable requirements, all blocking except bank/IBAN, which is
blocking for payroll only.

### 5.2 GED-ALG-002 — Evaluate document validity and requirement satisfaction

```text
ALGORITHM GED-ALG-002 — Evaluate document validity

INPUT:
  record: EmployeeDocument or DependentDocument
  verification_records: list<VerificationRecord>
  as_of_date: date
  expiry_horizon_days: int
  grace_days: int
OUTPUT:
  validity_status: enum(VALID|EXPIRING|IN_GRACE|EXPIRED)
  days_remaining: int or NULL
  verified: bool
  satisfied: bool

PRECONDITIONS:
  - record.common.expiry_date IS NOT NULL OR the type has no expiry

POSTCONDITIONS:
  - satisfied = verified AND validity_status IN (VALID, EXPIRING)
  - days_remaining is negative after expiry and zero on expiry

STEPS:
  1. LET verified := EXISTS(v IN record.versions
       WHERE v.status = CURRENT
       AND EXISTS(vr IN verification_records
                  WHERE vr.version_id = v.version_id
                  AND vr.outcome = VERIFIED AND vr.status = ACTIVE))
  2. IF record.common.expiry_date IS NULL THEN
       RETURN VALID, NULL, verified, verified
  3. LET days := record.common.expiry_date - as_of_date
  4. IF days > expiry_horizon_days THEN LET status := VALID
     ELSE IF days >= 0 THEN LET status := EXPIRING
     ELSE IF grace_days > 0 AND (-days) <= grace_days THEN LET status := IN_GRACE
     ELSE LET status := EXPIRED
  5. LET satisfied := verified AND status IN (VALID, EXPIRING)
  6. RETURN status, days, verified, satisfied

ERRORS:
  - GED-E-005 if expiry_date < issue_date
  - GED-E-011 if the record has an unresolved dual-calendar conflict and is used for blocking
```

**Worked example.** A residence visa expires 2027-06-30. On 2026-12-07, days = 205, status `VALID`,
and the version is verified, so satisfied = true. On 2027-04-02, days = 89, status `EXPIRING`,
satisfied = true. On 2027-07-01 with grace 30, days = -1, status `IN_GRACE`, satisfied = false. On
2027-07-31, days = -31, status `EXPIRED`, satisfied = false and the requirement is a hard failure.

### 5.3 GED-ALG-003 — Generate the alert schedule and escalation

```text
ALGORITHM GED-ALG-003 — Alert schedule and escalation

INPUT:
  record: document record with current version
  expiry_date: date
  received_date: date
  as_of_date: date
  alert_offsets: list<int>                      // default 90, 60, 30, 14, 7, 1
  grace_days: int
  escalation_intervals: {level1_days, level2_days}
  recipients: list<{role, actor_id, channel}>
OUTPUT:
  alerts: list<DocumentAlert>
  escalations: list<{alert_id, level, due_date, recipients}>

PRECONDITIONS:
  - expiry_date IS NOT NULL
  - alert_offsets is strictly descending and contains no duplicates

POSTCONDITIONS:
  - one PRE_EXPIRY alert per offset whose date is on or after received_date
  - one GRACE_END alert when grace_days > 0 and the grace end is on or after received_date
  - one POST_EXPIRY alert on expiry_date + 1
  - no alert exists twice for the same version, kind and offset

STEPS:
  1. FOR EACH offset IN alert_offsets:
       LET scheduled := expiry_date - offset
       IF scheduled < received_date THEN CONTINUE     // do not raise an alert for a date already past at capture
       APPEND new Alert{PRE_EXPIRY, offset, scheduled, status PENDING} TO alerts
  2. IF grace_days > 0 AND expiry_date + grace_days >= received_date THEN
       APPEND new Alert{GRACE_END, 0, expiry_date + grace_days, PENDING} TO alerts
  3. APPEND new Alert{POST_EXPIRY, 0, expiry_date + 1, PENDING} TO alerts
  4. FOR EACH alert IN alerts:
       SET recipients := recipients_for(alert.kind, record, configuration)
       SET escalation_level := 0
       SET next_escalation_date := NULL
  5. WHEN an alert is SENT and remains unacknowledged:
       LET sent := DATE(alert.sent_at)
       LET first := sent + escalation_intervals.level1_days
       IF as_of_date >= first AND escalation_level = 0 THEN
         escalate(alert, level 1, line_manager)
         SET next_escalation_date := sent + escalation_intervals.level2_days
       ELSE IF escalation_level = 1 AND as_of_date >= next_escalation_date THEN
         escalate(alert, level 2, hr_compliance_manager)
  6. RETURN alerts, escalations

ERRORS:
  - GED-E-003 if an offset is zero or negative for a PRE_EXPIRY alert
  - GED-E-019 if a snooze date is after expiry or exceeds the snooze limit
```

**Worked example.** A visa expiring 2027-06-30 is verified on 2026-12-07. All six pre-expiry alerts
are scheduled: 2027-04-01, 2027-05-01, 2027-05-31, 2027-06-16, 2027-06-23 and 2027-06-29, plus a
post-expiry alert on 2027-07-01 and, with 30 days of grace, a grace-end alert on 2027-07-30. The
30-day alert is sent on 2027-05-31; with escalation intervals of 3 and 7 days it escalates to the
line manager on 2027-06-03 and to the HRS Compliance Manager on 2027-06-07. If the same visa is
verified on 2027-05-20, the 90-day and 60-day alerts are skipped because their dates precede
capture, and four pre-expiry alerts remain.

### 5.4 GED-ALG-004 — Create and progress a renewal task

```text
ALGORITHM GED-ALG-004 — Renewal task

INPUT:
  record: document record
  requirement: resolved requirement
  as_of_date: date
  existing_tasks: list<RenewalTask>
OUTPUT:
  task: RenewalTask or NULL
  action: enum(CREATED|ADVANCED|COMPLETED|CANCELLED|NONE)
  required_items: list<{document_type_id, necessity, status}>

PRECONDITIONS:
  - record has a CURRENT version and an expiry
  - requirement.renewal_lead_days >= 0

POSTCONDITIONS:
  - at most one open task per document
  - target_submission_date = expiry_date - renewal_lead_days
  - COMPLETED implies a verified CURRENT version newer than the version being renewed

STEPS:
  1. LET open := existing_tasks WHERE status IN (OPEN, IN_PREPARATION, SUBMITTED, AWAITING_GOVERNMENT)
  2. IF open is not empty THEN
       LET task := open[0]
       ADVANCE(task)                                  // see steps 6-9
       RETURN task, ADVANCED, task.required_items
  3. LET start := record.expiry_date - requirement.renewal_lead_days
  4. IF as_of_date < start THEN RETURN NULL, NONE, []
  5. LET task := new RenewalTask{
       status OPEN,
       target_submission_date start,
       due_date record.expiry_date,
       priority PRIORITY(days_to_expiry),
       required_items RESOLVE_RENEWAL_ITEMS(record, requirement)}
     APPEND required_items TO task
     RETURN task, CREATED, required_items
  6. WHEN task.status = OPEN AND owner accepts:
       SET status := IN_PREPARATION
  7. WHEN submission is recorded:
       SET status := SUBMITTED
       SET submission_id := new submission
  8. WHEN task.submission.authority_status = APPROVED:
       SET status := AWAITING_GOVERNMENT
       REQUEST capture of the renewed document
  9. WHEN a newer version is captured AND verified:
       SET status := COMPLETED
       CLOSE alerts for the prior version with reason RENEWED
       RECALCULATE eligibility
 10. WHEN the employee exits or the renewal is withdrawn:
       SET status := CANCELLED, cancellation_reason := reason
       CLOSE alerts with the same reason

ERRORS:
  - GED-E-016 if a second open task is created for the same document
  - GED-E-004 if completion is attempted without a verified newer version
  - GED-E-017 if a submission lacks a portal reference for a channel that requires one
```

**Worked example.** A passport expires 2027-06-30 and the requirement has a 180-day lead time. On
2027-01-01 the task opens with target submission 2027-01-01. The PRO submits on 2027-02-10 with
reference `MOHRE-2027-004512` and an appointment on 2027-02-18; the task is `SUBMITTED`. The
authority approves on 2027-02-24 and the task is `AWAITING_GOVERNMENT`. A renewed passport (issue
2027-03-01, expiry 2037-03-01) is verified on 2027-03-05; the task completes, version 1 is
superseded, all alerts for version 1 close, and eligibility is recalculated.

### 5.5 GED-ALG-005 — Compute work eligibility and blocking

```text
ALGORITHM GED-ALG-005 — Work eligibility

INPUT:
  employee_id: uuid
  as_of_date: date
  items: list<ChecklistItem>
  overrides: list<EligibilityOverride>
  blocking_mode: enum(ADVISORY|ENFORCED)
OUTPUT:
  decision: WorkEligibilityDecision
  block_list_entry: BlockListEntry or NULL

PRECONDITIONS:
  - items cover every applicable requirement on as_of_date

POSTCONDITIONS:
  - BLOCKED implies at least one HARD failure and no covering override
  - OVERRIDDEN implies at least one HARD failure and one covering APPROVED override
  - AT_RISK implies no HARD failure and at least one advisory failure or expiring hard document
  - CLEAR implies no failure at all
  - decision_hash is reproducible from the inputs

STEPS:
  1. LET hard := items WHERE blocking = true AND expiry_status IN (EXPIRED, MISSING, REJECTED)
  2. LET advisory := items WHERE blocking = false AND necessity <> OPTIONAL
       AND expiry_status IN (EXPIRED, MISSING, REJECTED)
  3. LET expiring_hard := items WHERE blocking = true
       AND expiry_status IN (EXPIRING, IN_GRACE)
  4. LET blocked_scopes := UNION(requirement(item.requirement_id).blocking_scope FOR item IN hard)
  5. LET active_override := FIRST(overrides WHERE status = APPROVED
       AND starts_on <= as_of_date AND expires_on >= as_of_date
       AND blocked_scopes SUBSET OF override.scope)
  6. IF hard is not empty AND active_override EXISTS THEN
       SET status := OVERRIDDEN; SET override_id := active_override.override_id
     ELSE IF hard is not empty THEN
       SET status := BLOCKED
     ELSE IF advisory is not empty OR expiring_hard is not empty THEN
       SET status := AT_RISK
     ELSE SET status := CLEAR
  7. LET reasons := hard UNION advisory UNION expiring_hard
  8. SET decision_hash := HASH(employee_id || as_of_date || status || reasons || override_id)
  9. IF status IN (BLOCKED, OVERRIDDEN) AND blocking_mode = ENFORCED THEN
       CREATE block_list_entry WITH scope per requirement.blocking_scope
     ELSE IF status IN (BLOCKED, OVERRIDDEN) THEN
       CREATE advisory_list_entry
 10. PUBLISH decision; RETURN decision, block_list_entry

ERRORS:
  - GED-E-014 if the override approver is the requester
  - GED-E-019 if the override period is invalid or too long
  - a HARD failure in ENFORCED mode is a business decision, not an error; it returns BLOCKED
```

**Worked example.** Eight mandatory items: six `VALID` and verified, one `EXPIRING` and verified
(medical insurance), one `EXPIRED` and unverified (medical fitness, expired 2026-12-02). `hard` has
one item, `advisory` is empty, `expiring_hard` has one item. With no override the status is
`BLOCKED`, and in `ENFORCED` mode the employee enters the payroll and site-access block list. An
override from 2026-12-07 to 2026-12-21 changes the status to `OVERRIDDEN` for those dates; on
2026-12-22 the override no longer covers the date and the status returns to `BLOCKED`. A partial
override that covers payroll but not site access does not produce `OVERRIDDEN`: the employee remains
`BLOCKED` for the uncovered scope, and the block list records the partial override against the
covered scope only.

### 5.6 GED-ALG-006 — Capture a version, verify integrity and supersede

```text
ALGORITHM GED-ALG-006 — Capture version and integrity

INPUT:
  record: document record
  metadata: {document_number, issuing_authority, issue_date, expiry_date, expiry_hijri, source}
  copies: ordered list<{side, page_no, content_ref, content_hash, content_type, legibility}>
  actor: uuid
OUTPUT:
  version: DocumentVersion
  duplicate_flag: bool
  prior_version: DocumentVersion or NULL

PRECONDITIONS:
  - required metadata present and dates valid
  - every copy hash matches the stored copy

POSTCONDITIONS:
  - version_no = prior version_no + 1, or 1 for a new record
  - exactly one CURRENT version
  - prior version status = SUPERSEDED with superseded_by_version_id = new version
  - composite integrity_hash = HASH(concatenated copy hashes in page order)

STEPS:
  1. VALIDATE metadata
  2. IF metadata.document_number IS NOT NULL THEN
       LET normalised := NORMALISE(metadata.document_number)
       LET masked := MASK(normalised)
       LET number_hash := HASH(salt || normalised)
     ELSE LET masked := 'N/A'; LET number_hash := NULL
  3. LET duplicate := number_hash IS NOT NULL AND EXISTS(other IN document_records
       WHERE other.holder_id = record.holder_id
       AND other.document_type_id = record.document_type_id
       AND other.number_hash = number_hash
       AND other.created_at >= now - duplicate_window_days)
  4. IF duplicate THEN RAISE GED-E-008; SET duplicate_flag := true
  5. LET prior := record.current_version
  6. LET version_no := 1 IF prior IS NULL ELSE prior.version_no + 1
  7. VERIFY every copy hash; IF any mismatch THEN RAISE GED-E-007
  8. LET composite := HASH(JOIN(copy.content_hash ORDER BY page_no, side))
  9. CREATE version{version_no, status CURRENT, integrity_hash composite,
       supersedes_version_id (prior.version_id IF prior IS NOT NULL ELSE NULL),
       masked_number masked}
 10. IF prior IS NOT NULL THEN
       SET prior.status := SUPERSEDED
       SET prior.superseded_by_version_id := version.version_id
 11. SET record.current_version_id := version.version_id
     SET record.version_count := version_no
     SET record.masked_number := masked
 12. RETURN version, duplicate_flag, prior

ERRORS:
  - GED-E-004 if required metadata or a required copy is missing
  - GED-E-005 if expiry is before issue or the version chain is broken
  - GED-E-006 if the required copy set is incomplete
  - GED-E-007 if a copy hash does not match
  - GED-E-008 if a duplicate number is found within the window
```

**Worked example.** A passport record has version 1, issued 2017-03-01, expiring 2027-06-30. A
renewed passport is captured with issue date 2027-03-01 and expiry 2037-03-01. Version 2 is created,
the composite hash is computed from the front and back hashes, version 1 becomes `SUPERSEDED`, and
the record's current version becomes version 2. The duplicate check compares the new number hash;
because the number differs, no duplicate flag is raised. Version 1 remains readable and its
verification history is unchanged.

### 5.7 GED-ALG-007 — Evaluate dependent eligibility and checklist

```text
ALGORITHM GED-ALG-007 — Dependent eligibility

INPUT:
  dependent: DependentView
  sponsor: EmployeeView
  entity: LegalEntityView
  country: CountryDocumentRule
  as_of_date: date
  requirements: list<DocumentRequirement>
  types: list<DocumentType>
OUTPUT:
  eligibility: enum(ELIGIBLE|INELIGIBLE|PENDING)
  reason_code: string or NULL
  checklist: DocumentChecklist or NULL

PRECONDITIONS:
  - the dependent and sponsoring employee records exist
  - country.dependent_age_max is configured

POSTCONDITIONS:
  - ELIGIBLE implies a checklist exists with dependent requirements
  - INELIGIBLE implies no checklist and a reason code
  - one active spouse per employee when the country pack limits one spouse

STEPS:
  1. LET age := AGE_IN_YEARS(dependent.date_of_birth, as_of_date)
  2. IF dependent.status = EXITED OR (dependent.effective_to IS NOT NULL
       AND dependent.effective_to < as_of_date) THEN
       RETURN INELIGIBLE, "EXITED", NULL
  3. IF dependent.relationship = CHILD AND age >= country.dependent_age_max THEN
       RETURN INELIGIBLE, "AGE_LIMIT", NULL
  4. IF dependent.relationship = SPOUSE AND country.single_spouse_only = true
       AND EXISTS(other ACTIVE SPOUSE for sponsor
                  WHERE other.dependent_id <> dependent.dependent_id) THEN
       RETURN INELIGIBLE, "SPOUSE_LIMIT", NULL
  5. IF sponsor.status IN (SUSPENDED, TERMINATED) THEN
       RETURN INELIGIBLE, "SPONSOR_NOT_ACTIVE", NULL
  6. LET set := GED-ALG-001(dependent, sponsor, as_of_date, entity, requirements, types)
  7. IF set.requirement_set is empty THEN RETURN INELIGIBLE, "NO_REQUIREMENT", NULL
  8. LET checklist := GENERATE_CHECKLIST(dependent, set, as_of_date)
  9. RETURN ELIGIBLE, NULL, checklist

ERRORS:
  - GED-E-003 if the country pack has an invalid dependent age limit
  - GED-E-004 if the dependent's date of birth is missing
```

**Worked example.** A child born 2009-06-15 is evaluated on 2026-12-07 at age 17. With a dependent
maximum age of 18, the child is `ELIGIBLE` and receives the UAE dependent checklist: passport,
residence visa, Emirates ID and medical insurance. On 2027-06-15 the child turns 18; the next daily
evaluation returns `INELIGIBLE` with reason `AGE_LIMIT`, creates no new checklist, and the existing
dependent documents remain under retention.

### 5.8 GED-ALG-008 — Aggregate government fees and detect anomalies

```text
ALGORITHM GED-ALG-008 — Fee aggregation

INPUT:
  fees: list<GovernmentFee>
  country: CountryDocumentRule
  period_start: date
  period_end: date
OUTPUT:
  totals: map<currency, {gross, refunds, net}>
  exceptions: list<{fee_id, code, description}>

PRECONDITIONS:
  - every fee has a positive amount
  - period_start <= period_end

POSTCONDITIONS:
  - no total mixes currencies
  - net(c) = gross(c) - refunds(c) for every currency
  - every exception names the fee and the reason

STEPS:
  1. LET in_period := fees WHERE paid_date BETWEEN period_start AND period_end
  2. FOR EACH fee IN in_period:
       IF fee.amount.currency <> country.fee_currency THEN
         APPEND {fee.fee_id, "CURRENCY", "Fee currency differs from the country pack"} TO exceptions
       IF NOT EXISTS(receipt copy OR receipt number) THEN
         APPEND {fee.fee_id, "RECEIPT", "Receipt evidence missing"} TO exceptions
       IF duplicate receipt_number within country and calendar year of paid_date THEN
         APPEND {fee.fee_id, "DUPLICATE_RECEIPT", "Receipt already recorded"} TO exceptions
  3. GROUP in_period BY amount.currency
  4. FOR EACH currency c:
       LET gross := SUM(amount.amount WHERE fee_type <> REFUND)
       LET refunds := SUM(amount.amount WHERE fee_type = REFUND)
       LET net := gross - refunds
       SET totals[c] := {gross, refunds, net}
  5. RETURN totals, exceptions

ERRORS:
  - GED-E-018 if a fee currency does not match the country pack
  - GED-E-004 if a receipt is missing
```

**Worked example.** A UAE entity records AED 3,450.00 for a work permit and AED 1,250.00 for a
residence renewal, then a refund of AED 250.00. Gross = AED 4,700.00, refunds = AED 250.00, net =
AED 4,450.00. A Bahrain entity records BHD 390.000 and BHD 120.500, giving net BHD 510.500. A Qatari
fee entered as USD instead of QAR is listed as a `CURRENCY` exception and is not added to the QAR
total.

### 5.9 GED-ALG-009 — Evaluate retention and legal hold

```text
ALGORITHM GED-ALG-009 — Retention eligibility

INPUT:
  record: document or dependent record
  policies: list<RetentionPolicy>
  holds: list<LegalHold>
  approvals: {records_manager, dpo}
  as_of_date: date
OUTPUT:
  state: enum(RETAINED|ON_HOLD|DISPOSAL_PENDING|DISPOSED)
  retention_end: date or NULL
  eligible_from: date or NULL
  reason: string or NULL

PRECONDITIONS:
  - the record has a known trigger event date or the trigger is CREATION

POSTCONDITIONS:
  - ON_HOLD implies at least one ACTIVE hold covers the record
  - DISPOSAL_PENDING implies eligible_from <= as_of_date, no active hold, and two approvals
  - no policy implies RETAINED with reason NO_POLICY

STEPS:
  1. LET policy := FIRST(policies WHERE status = ACTIVE
       AND country_code = record.country_code
       AND (document_type_id = record.document_type_id OR document_type_id IS NULL)
       AND effective_from <= as_of_date
       AND (effective_to IS NULL OR effective_to >= as_of_date)
       ORDER BY document_type_id DESC, effective_from DESC)
  2. IF policy IS NULL THEN RETURN RETAINED, NULL, NULL, "NO_POLICY"
  3. LET trigger_date := TRIGGER_DATE(record, policy.trigger_event)
  4. IF trigger_date IS NULL THEN RETURN RETAINED, NULL, NULL, "TRIGGER_NOT_REACHED"
  5. LET retention_end := ADD_MONTHS(trigger_date, policy.retention_years * 12 + policy.retention_months)
  6. LET eligible_from := retention_end + 1 day
  7. IF EXISTS(hold IN holds WHERE hold.status = ACTIVE AND COVERS(hold.scope, record)) THEN
       RETURN ON_HOLD, retention_end, eligible_from, "LEGAL_HOLD"
  8. IF as_of_date < eligible_from THEN
       RETURN RETAINED, retention_end, eligible_from, "NOT_DUE"
  9. IF approvals.records_manager AND approvals.dpo ARE PRESENT THEN
       RETURN DISPOSAL_PENDING, retention_end, eligible_from, NULL
 10. RETURN RETAINED, retention_end, eligible_from, "APPROVAL_MISSING"

ERRORS:
  - GED-E-021 if disposal is attempted while a hold is active
  - GED-E-022 if the retention period has not ended or no policy exists
```

**Worked example.** An employee terminated 2026-11-30; the applicable policy is seven years triggered
by termination. Retention end = 2033-11-30 and eligible from 2033-12-01. A litigation hold placed
2027-02-01 covering the employee keeps every document `ON_HOLD`. The hold is released 2028-03-01;
from 2033-12-01, with Records Manager and DPO approval, the records move to `DISPOSAL_PENDING` and
then `DISPOSED` with a certificate.

## 6. End-to-End Processes

### 6.1 GED-PROC-001 — Onboard an employee to document compliance

| Element | Description |
|---|---|
| **Trigger** | An employee is hired or transferred into a legal entity in an enabled country. |
| **Actors** | HRS Administrator, PRO, Employee, Payroll Liaison, HRS Compliance Manager. |
| **Inputs** | HRS employee record, legal entity, country pack, job and role, nationality, employee category, worksite, dependent declarations. |
| **Outcome** | A CURRENT employee checklist, every mandatory document captured and verified or excepted, and a published eligibility decision before the payroll cutoff. |

**Steps**

1. GED receives the hire or transfer from the HRS master through `EXT-GED-HRS-01`, or the HRS
   Administrator registers the employee in manual master mode with a reason and a reconciliation due
   date.
2. GED resolves the requirement set with GED-ALG-001 for the hire date and creates the first
   `DocumentChecklist`. Conditional documents (police clearance, education attestation, professional
   licence) are included only when their predicates match.
3. The employee supplies the documents; the HRS Administrator captures metadata and copies, and the
   module masks identifiers and computes integrity hashes.
4. A verifier other than the capturer verifies each version. A captured copy does not satisfy the
   requirement until verification is `VERIFIED`. Attestation and translation are checked where the
   type requires them.
5. GED computes the eligibility decision. If a HARD document is missing or expired, the employee is
   `BLOCKED`; if an override is approved, the status is `OVERRIDDEN` until the override expires. A
   missing advisory document produces `AT_RISK` but does not block.
6. The block list is published to Payroll before the cutoff. Onboarding may proceed on a `CLEAR` or
   `OVERRIDDEN` decision; in an enforced legal entity it may not proceed on `BLOCKED`, and in an
   advisory legal entity it may proceed only with a recorded warning.
7. The checklist becomes `CURRENT`; the employee appears on the missing-document register until every
   mandatory item is verified.

**Exceptions**

- HRS master record not found → GED-E-025; use manual master mode with approval, do not create a
  duplicate profile.
- Document expired or below minimum validity → GED-E-012 or GED-E-013; the employee remains blocked
  until renewal or override.
- Duplicate document number → GED-E-008; resolve before verification, not by deleting the earlier
  record.
- Country pack not active → the employee cannot be registered in that country; the HRS Compliance
  Manager must activate the pack first.

### 6.2 GED-PROC-002 — Renew an expiring document

| Element | Description |
|---|---|
| **Trigger** | The renewal lead-time date is reached, or an authorized manual renewal is requested. |
| **Actors** | HRS Administrator, PRO, HRS Compliance Manager, Employee, Payroll Liaison. |
| **Inputs** | Document record, requirement, lead time, renewal checklist, portal channel, fee currency. |
| **Outcome** | A verified new version, a completed renewal task, closed alerts, and a recalculated eligibility decision. |

**Steps**

1. At the lead-time date, GED creates the renewal task with the target submission date and the
   required items (GED-ALG-004). A second open task for the same document is rejected.
2. The owner acknowledges the first alert and prepares the pack: current copy, photographs, medical
   fitness, insurance evidence and any attestation required by the authority.
3. The PRO submits through the government portal, typing centre or counter and records the
   submission date, portal reference, appointment, receipt and fee. The task moves to `SUBMITTED`,
   then `AWAITING_GOVERNMENT` when the authority acknowledges.
4. If the authority requests more information, the task moves to `STALLED` with a reason and
   escalates; the alert remains open. If the authority rejects, the PRO records the rejection and
   prepares a corrected submission while retaining the rejected submission.
5. When the renewed document is received, the HRS Administrator captures it as a new version, links it
   to the version being renewed, and a different actor verifies it.
6. Completion requires the verified new version. The prior version becomes `SUPERSEDED`, alerts for
   the prior version close with reason `RENEWED`, and the task becomes `COMPLETED`.
7. GED recalculates eligibility and publishes the unblock if the employee was blocked. Payroll
   receives the new status before its next cutoff.

**Exceptions**

- Renewal not completed before expiry → grace applies if configured; otherwise the employee is
  blocked and the escalation reaches the HRS Compliance Manager.
- Fee currency mismatch → GED-E-018; correct the currency or record an approved exception before the
  fee is reported.
- Portal reference missing → GED-E-017; the task cannot move to `SUBMITTED`.
- Employee exits during renewal → the task is cancelled with reason `EMPLOYEE_EXIT`; the documents
  remain under retention.

### 6.3 GED-PROC-003 — Monthly expiry and compliance close

| Element | Description |
|---|---|
| **Trigger** | Monthly close calendar, or the first working day of the month. |
| **Actors** | HRS Administrator, HRS Compliance Manager, Payroll Liaison, DPO, Internal Auditor. |
| **Inputs** | Daily decisions, checklists, alerts, renewal pipeline, override register, access log, HRS reconciliation. |
| **Outcome** | A signed compliance snapshot, reconciled exceptions, and a management pack for the month. |

**Steps**

1. The daily run has kept validity statuses current; at month end GED regenerates checklists for the
   active population so the close uses one evaluation date.
2. GED reconciles the GED population to the HRS master and lists missing, extra and mismatched
   records. Critical mismatches are exceptions regardless of the count tolerance.
3. GED reconciles the block list to the payroll population, confirms that every blocked employee was
   either held or covered by an override, and records the Payroll Liaison's confirmation.
4. The HRS Compliance Manager reviews open alerts, stalled renewals, expiring documents and overrides
   due to expire in the next month.
5. GED generates the immutable compliance snapshot for each legal entity and country, and a group
   snapshot. Counts must sum to the requirement total; a mismatch blocks the snapshot.
6. The DPO reviews unmask, export and share actions and confirms that every restricted access had a
   purpose and justification. Exceptions are recorded.
7. The Internal Auditor samples verification records and confirms segregation of duties. The month's
   pack is approved and retained.

**Exceptions**

- Snapshot does not reconcile → GED-E-004; no snapshot is published until the checklist population
  and counts agree.
- Overdue manual-master reconciliation → GED-E-024; the HRS Compliance Manager decides whether to
  continue manual mode.
- Unresolved access exception → the DPO records a finding and the access remains under review.

### 6.4 GED-PROC-004 — Register and maintain a dependent

| Element | Description |
|---|---|
| **Trigger** | Employee declares a spouse, child or parent; a dependent reaches an age limit; a dependent exits. |
| **Actors** | Employee, HRS Administrator, PRO, DPO. |
| **Inputs** | Relationship, date of birth, nationality, sponsorship, residency status, dependent documents. |
| **Outcome** | A dependent record with eligibility, a dependent checklist, verified documents and correct retention on exit. |

**Steps**

1. The employee declares the dependent and provides identity and relationship evidence. The HRS
   Administrator registers the dependent and confirms the sponsorship type.
2. GED evaluates eligibility (GED-ALG-007): relationship allowed, age below the country limit,
   spouse limit, sponsor active, residency status consistent with the documents.
3. If eligible, GED resolves the dependent requirement set and creates the dependent checklist:
   passport, residence permit or ID, medical insurance and any country-specific medical fitness.
4. Documents are captured and verified with the same version, masking, access and integrity rules as
   employee documents. A dependent's restricted documents are visible only to the sponsoring
   employee, authorized HRS roles, the DPO and Legal Counsel.
5. Alerts are scheduled for the dependent's documents and routed to the sponsoring employee's HRS
   Administrator and PRO.
6. When the dependent turns the age limit, GED returns `INELIGIBLE` with reason `AGE_LIMIT`, stops
   new alerts, and retains existing documents under the dependent retention policy.
7. When the dependent exits, the record becomes `EXITED`, open alerts close, and document retention
   runs from the exit date.

**Exceptions**

- Duplicate dependent registration → GED-E-008 or a duplicate-person check; merge only with DPO
  approval and evidence.
- Dependent document belongs to a different sponsor → the document cannot satisfy the requirement;
  record the discrepancy and escalate.
- Employee requests deletion of a dependent's documents while retention applies → refuse or defer
  with reason and record the request.

### 6.5 GED-PROC-005 — Legal hold, data-subject request and disposal

| Element | Description |
|---|---|
| **Trigger** | Litigation, investigation, regulator request, data-subject request, or a retention disposal run. |
| **Actors** | Legal Counsel, DPO, Records Manager, HRS Administrator, Internal Auditor. |
| **Inputs** | Hold scope, request details, retention schedule, disposal approvals. |
| **Outcome** | Records preserved or disposed with evidence; the data-subject request answered with a documented basis. |

**Steps**

1. Legal Counsel places a legal hold with a scope, reason, authority reference and review date. GED
   marks every record in scope `ON_HOLD` and blocks disposal, anonymisation and content-removing
   archive.
2. The DPO assesses any related data-subject request. Access and correction proceed subject to
   identity verification; erasure is refused or deferred for held or retention-bound records with a
   stated basis.
3. The Records Manager runs the retention report and identifies records whose retention end has
   passed and which are not on hold.
4. The Records Manager and DPO approve disposal for the eligible population. GED prepares a disposal
   certificate listing the record count, policy reference, approvals and date.
5. Disposal removes copies and unmasked identifiers, sets the record status `DISPOSED`, and retains
   the masked metadata, certificate and access log for their own retention period.
6. Legal Counsel releases the hold when the matter closes, with a release reason; records return to
   `RETAINED` and become eligible only if their retention end has passed.
7. The Internal Auditor reviews the hold register, disposal certificates and access log sample.

**Exceptions**

- Disposal attempted during an active hold → GED-E-021; the batch excludes the record and reports it.
- No retention policy or period not reached → GED-E-022; retain by default.
- Hold scope empty or authority reference duplicated → GED-E-003 or GED-E-021; the hold is not
  activated.
- Data-subject request conflicts with another person's privacy → the DPO redacts third-party data
  and documents the redaction.

### 6.6 GED-PROC-006 — Change a country requirement pack

| Element | Description |
|---|---|
| **Trigger** | Regulatory change, new authority process, new legal entity, or annual review. |
| **Actors** | HRS Compliance Manager, Legal Counsel, DPO, PRO, HRS Administrator. |
| **Inputs** | Changed requirement, source note, effective date, review date, impact analysis. |
| **Outcome** | A new effective-dated rule; historical evaluations and snapshots unchanged; affected employees identified. |

**Steps**

1. The HRS Compliance Manager drafts the change with the jurisdiction, source note, effective date and
   review date. The rule is not active until approved.
2. GED performs an impact analysis: how many employees, dependents, legal entities and documents are
   affected; which new documents become mandatory; which alerts and renewal tasks are created.
3. Legal Counsel reviews the change for legal consistency; the DPO reviews any new personal-data
   collection or cross-border implication.
4. The change is approved and activated from the effective date. Existing checklists are regenerated
   from that date; past checklists and compliance snapshots are not recalculated.
5. GED creates alerts and renewal tasks for newly required or newly blocking documents, allowing the
   configured lead time before the first enforcement date.
6. The PRO and HRS Administrators are informed of the operational steps and the evidence required.
7. At the review date, the HRS Compliance Manager confirms the rule is still current or starts a new
   change.

**Exceptions**

- Retrospective effective date → requires explicit Legal Counsel approval and is recorded as a
  policy exception; without that approval the change is rejected with GED-E-003, and it never
  rewrites a published snapshot.
- Overlapping active requirements → GED-E-002; the earlier rule must be superseded first.
- New document type without an issuing authority or evidence requirement → GED-E-003; the change
  cannot activate.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: **Human Resources (HRS)**; its contract is defined in §7.2. Optional
peers: **Payroll (PYR)**, **Cash and Bank (CSB)**, and **Government portal channels (GOV)**; their
contracts are defined in §7.3, and degraded modes are defined in §7.7. Every external entity has a
local view in §2.2, every interface has a local contract, stub and conformance scenario in §7.2,
§7.3 and §7.8, and every event is defined in §7.4 and §7.5.

**GED owns:** document types, requirements, country packs, employee and dependent document records,
versions, copies, verification records, checklists, renewal tasks and submissions, government fees,
alerts, work-eligibility decisions and overrides, compliance snapshots, access logs, retention
policies, legal holds, and the dependent register.

**GED reads or snapshots:** employee and dependent master data from HRS; legal-entity identity from
the organization master (or the local legal-entity register); optional bank-account verification from
CSB; optional block-acceptance confirmation from PYR; manual government portal evidence from the PRO.

| Boundary question | This module's answer |
|---|---|
| Who owns the employee and dependent master? | **Human Resources**. GED reads, snapshots and never writes it. In manual master mode GED holds a local, flagged copy and reconciles it. |
| Who calculates pay or decides a payroll deduction? | **Payroll**. GED publishes work-eligibility status and reasons; it does not calculate pay, deductions, or net pay. |
| Who posts journals? | **Nobody in GED.** GED posts no journal, defines no account purpose, and calculates no liability. Government fees are cost evidence only. |
| Who owns government portals? | The **government authority**. GED produces a submission pack and records the resulting evidence; it does not operate portal credentials or poll status in the MVP. |
| Who owns the bank account? | **Cash and Bank** when present; otherwise the employee's bank letter is evidence captured by GED. GED never changes a bank account. |
| What happens with no HRS? | Manual master mode: local employee and dependent records, flagged `MANUAL`, with a reconciliation obligation. Production-allowed with approval. |
| What happens with no PYR? | Blocking is advisory: GED still computes and reports the block, exports the list, and does not enforce a payroll hold. |
| What happens with no CSB? | IBAN verification is manual: a bank letter is captured and recorded as `BANK_CONFIRMATION` evidence. |
| What happens with no portal channel? | The PRO records submission, reference, receipt and appointment manually; the renewal workflow still completes. |

### 7.2 Required Inbound Interfaces

HRS is **Required** for full production behavior. Manual master mode is an approved exception with a
reconciliation obligation, not an alternative operating model.

#### EXT-GED-HRS-01 — Employee and dependent master (v1.0.0)

- **Direction:** Inbound request and response. GED requests a master snapshot; HRS returns employees
  and dependents. HRS also publishes change events (§7.5).
- **Provider contract:** HRS's `EXT-HRS-GED-01` (the adapter maps the two local identifiers).
- **Dependency:** **Required for full production**; manual master mode is the approved fallback.
- **Owner:** Human Resources owns the data and the interface; GED is the consumer.
- **Purpose:** Supply the employee and dependent identity, legal entity, category, nationality, job,
  role, worksite, sponsorship and status needed to resolve document requirements.
- **Trigger:** Employee registration, daily synchronisation, monthly reconciliation, or a manual
  refresh after an HRS event.
- **Request contract:**

```json
{
  "request_id": "uuid",
  "as_of": "2026-12-07",
  "legal_entity_ids": ["uuid"],
  "employee_ids": ["uuid"],
  "include_dependents": true,
  "changed_since": "2026-12-01T00:00:00+04:00",
  "page_token": null
}
```

- **Response contract:**

```json
{
  "request_id": "uuid",
  "generated_at": "2026-12-07T08:00:00+04:00",
  "employees": [
    {
      "employee_id": "uuid",
      "employee_number": "E-1001",
      "legal_entity_id": "uuid",
      "display_name": "A. Resident",
      "nationality": "IN",
      "employee_category": "EXPATRIATE",
      "job_id": "uuid",
      "job_title": "Driver",
      "job_family": "OPERATIONS",
      "role_code": "DRIVER",
      "worksite_type": "SITE",
      "hire_date": "2025-04-01",
      "termination_date": null,
      "status": "ACTIVE",
      "sponsorship_type": "EMPLOYER",
      "record_version": 7,
      "effective_from": "2026-11-01"
    }
  ],
  "dependents": [
    {
      "dependent_id": "uuid",
      "employee_id": "uuid",
      "full_name": "D. Resident",
      "relationship": "CHILD",
      "date_of_birth": "2012-09-20",
      "nationality": "IN",
      "sponsorship_type": "EMPLOYEE_SPONSORED",
      "residency_status": "RESIDENT",
      "effective_from": "2025-06-01",
      "effective_to": null,
      "status": "ACTIVE",
      "record_version": 2
    }
  ],
  "next_page_token": null
}
```

- **Success result:** All requested records returned with `record_version` and effective dates; GED
  applies each record from its effective date and stores the source reference.
- **Business errors:** Locally defined peer errors:
  - `EXT-GED-HRS-101` — the employee or dependent is not found in the HRS master.
  - `EXT-GED-HRS-102` — the legal entity is not in the HRS scope or is inactive.
  - `EXT-GED-HRS-103` — the returned record version is older than the version GED already holds.
  - `EXT-GED-HRS-104` — the employee number is duplicated across active records.
  - `EXT-GED-HRS-105` — the HRS master is unavailable or the request timed out.
- **Error mapping:** `EXT-GED-HRS-101` is shown to the actor as GED-E-025; an unavailable master
  (`EXT-GED-HRS-105`) is shown as a dependency notice and leaves existing records usable.
- **Idempotency:** `request_id` identifies the request; replaying it returns the same snapshot and
  does not create duplicate profiles. Record application is idempotent by `employee_id` plus
  `record_version`.
- **Timing:** Before a new profile is created; daily before the alert and eligibility run; monthly
  before reconciliation. GED never blocks an existing employee's document work because the HRS
  interface is temporarily unavailable; it uses the last successful snapshot.
- **Standalone stub:** A local fixture containing at least three employees (UAE expatriate, Saudi
  national, Qatar expatriate) and two dependents (one spouse, one child), with record versions and
  effective dates. The stub returns the fixture for any request and rejects an unknown employee with
  `EXT-GED-HRS-101`. A manual import accepts the same JSON shape from a file or manual entry.
- **Data ownership:** HRS owns the master. GED stores only the fields in the response plus an
  immutable snapshot on each document record. GED must not assume HRS holds document requirements,
  document status, or verification results.
- **Conformance scenarios:**
  1. Request one UAE employee with dependents → response contains the employee and both dependents,
     and GED creates one profile and two dependent records.
  2. Request an unknown employee → response returns `EXT-GED-HRS-101`, GED creates nothing and shows
     the business message.
  3. Request a record whose `record_version` is older than the stored version → GED ignores the older
     record, keeps the newer data, and records a stale-response exception.

### 7.3 Provided Outbound Interfaces

All outbound interfaces are **Optional** and versioned `1.0.0`. GED must pass its acceptance suite
against each stub before the peer exists. Peer errors are defined locally in this section.

| Peer error | Local meaning |
|---|---|
| `EXT-GED-PYR-101` | Payroll does not know the employee or the employee is not in an active pay group. |
| `EXT-GED-PYR-102` | The payroll period is closed for eligibility changes. |
| `EXT-GED-PYR-103` | The publication is older than the last accepted publication for the legal entity. |
| `EXT-GED-PYR-104` | The publication identifier has already been accepted. |
| `EXT-GED-CSB-101` | The bank account or IBAN is not found. |
| `EXT-GED-CSB-102` | The account-holder name does not match the employee. |
| `EXT-GED-CSB-103` | The bank-verification service is unavailable. |
| `EXT-GED-GOV-101` | A mandatory document is missing from the submission pack. |
| `EXT-GED-GOV-102` | The portal reference does not match the authority's format. |
| `EXT-GED-GOV-103` | The portal or channel is unavailable. |
| `EXT-GED-GOV-104` | The fee currency does not match the authority's currency. |

#### EXT-GED-PYR-01 — Work eligibility and payroll block (v1.0.0)

- **Direction:** Outbound request, GED → PYR; response PYR → GED.
- **Dependency:** Optional.
- **Owner:** Payroll accepts and applies the block; GED owns the decision.
- **Purpose:** Publish the work-eligibility status and blocking reasons so payroll can hold or
  release pay, and so the Payroll Liaison can reconcile the block list to the payroll population.
- **Trigger:** Daily eligibility run, block or unblock, override approval or expiry, or an authorized
  on-demand publication.
- **Request contract:**

```json
{
  "publication_id": "uuid",
  "legal_entity_id": "uuid",
  "as_of": "2026-12-07",
  "cutoff_date": "2026-12-20",
  "control_points": ["PAYROLL", "SITE_ACCESS"],
  "employees": [
    {
      "employee_id": "uuid",
      "status": "BLOCKED",
      "reasons": [
        {"document_type_code": "MEDICAL_FITNESS", "failure": "EXPIRED",
         "days_remaining": -5, "blocking_level": "HARD"}
      ],
      "override_id": null,
      "override_expires_on": null
    }
  ]
}
```

- **Response contract:**

```json
{
  "publication_id": "uuid",
  "accepted_at": "2026-12-07T09:15:00+04:00",
  "accepted_count": 118,
  "rejected_count": 0,
  "rejections": []
}
```

- **Success result:** PYR accepts the publication and applies the block from the next payroll cutoff.
- **Business errors:** `EXT-GED-PYR-101` to `EXT-GED-PYR-104` above.
- **Idempotency:** `publication_id` is unique per legal entity and date; a replay returns the
  original acceptance and applies no second block.
- **Timing:** Before the payroll cutoff for the legal entity, derived from `GED-CFG-028`; a
  publication after cutoff is rejected with `EXT-GED-PYR-102` and the block applies from the following
  period, which GED reports as a control failure.
- **Standalone stub:** A local block-list file and a stub receiver that validates the payload,
  stores the latest accepted publication and returns deterministic acceptance. The stub does not
  calculate pay; it records the block for reconciliation.
- **Data ownership:** PYR owns the payroll result. GED must not assume that a block caused a
  deduction or that payroll has applied a hold; the Payroll Liaison confirms application.
- **Conformance scenarios:**
  1. Publish a block for one employee before cutoff → accepted; a replay of the same publication
     returns the same acceptance and one block.
  2. Publish after cutoff → `EXT-GED-PYR-102`; GED keeps the decision, reports a control failure and
     retries at the next period.
  3. Publish an unknown employee → `EXT-GED-PYR-101`; the rest of the publication is rejected
     atomically and no partial block is applied.

#### EXT-GED-CSB-01 — Bank/IBAN evidence verification (v1.0.0)

- **Direction:** Outbound request, GED → CSB; response CSB → GED.
- **Dependency:** Optional.
- **Owner:** Cash and Bank owns the bank account; GED owns the document evidence.
- **Purpose:** Confirm that the IBAN recorded for the bank/IBAN document matches an active account and
  account holder, so the evidence can be verified.
- **Trigger:** Capture or renewal of a bank/IBAN document, or re-verification.
- **Request contract:**

```json
{
  "request_id": "uuid",
  "employee_id": "uuid",
  "iban": "AE070331234567890123456",
  "account_holder_name": "A. RESIDENT",
  "country_code": "AE"
}
```

- **Response contract:**

```json
{
  "request_id": "uuid",
  "verification_status": "VERIFIED",
  "matched_name": "A. RESIDENT",
  "reference": "CSB-VER-2026-00412",
  "verified_at": "2026-12-07T10:00:00+04:00"
}
```

- **Success result:** `VERIFIED` with a reference; GED records a `BANK_CONFIRMATION` verification.
- **Business errors:** `EXT-GED-CSB-101`, `EXT-GED-CSB-102`, `EXT-GED-CSB-103`.
- **Idempotency:** `request_id`; a replay returns the original result and does not re-verify.
- **Timing:** At capture or renewal; a pending result does not block other documents, but the
  bank/IBAN requirement remains unsatisfied until verified.
- **Standalone stub:** Returns `PENDING` for every request and instructs the actor to capture a bank
  letter; the manual letter reference becomes the verification evidence.
- **Data ownership:** CSB owns the account and verification result. GED stores only the masked IBAN,
  the verification status, reference and date; it never changes the account.
- **Conformance scenarios:**
  1. IBAN matches an active account → `VERIFIED`; the document can be verified.
  2. Account-holder name differs → `FAILED` with `EXT-GED-CSB-102`; GED records a rejection and the
     requirement remains unsatisfied.
  3. CSB unavailable → `EXT-GED-CSB-103`; GED switches to manual bank-letter evidence and retains the
     request for later completion.

#### EXT-GED-GOV-01 — Government submission pack and evidence (v1.0.0)

- **Direction:** Outbound pack, GED → government channel; evidence returns manually from the
  authority to the PRO and is recorded in GED.
- **Dependency:** Optional (manual channel is the MVP default).
- **Owner:** The government authority owns the portal, reference and decision; GED owns the pack and
  the recorded evidence.
- **Purpose:** Assemble the submission pack, export it for the portal or counter, and capture the
  reference, receipt, appointment and decision that come back.
- **Trigger:** Renewal task moves to submission, or an authorized resubmission.
- **Request contract:**

```json
{
  "submission_pack_id": "uuid",
  "country_code": "AE",
  "authority_code": "MOHRE",
  "service_code": "WORK_PERMIT_RENEWAL",
  "holder_type": "EMPLOYEE",
  "employee_id": "uuid",
  "dependent_id": null,
  "renewal_task_id": "uuid",
  "documents": [
    {"document_type_code": "PASSPORT", "version_no": 2, "copy_id": "uuid", "expiry_date": "2037-03-01"}
  ],
  "fees": [{"fee_type": "WORK_PERMIT", "amount": {"amount": "3450.00", "currency": "AED"}}],
  "appointment_requested": true
}
```

- **Response contract:**

```json
{
  "submission_pack_id": "uuid",
  "content_hash": "hex",
  "generated_at": "2027-02-10T08:30:00+04:00",
  "document_count": 6,
  "fee_total": {"amount": "3450.00", "currency": "AED"},
  "status": "EXPORTED"
}
```

- **Success result:** A pack that passes local completeness and currency checks; the PRO records the
  portal reference, receipt and appointment in `RenewalSubmission`.
- **Business errors:** `EXT-GED-GOV-101` to `EXT-GED-GOV-104` above.
- **Idempotency:** `submission_pack_id` identifies the pack; regenerating the same pack produces the
  same content hash. A resubmission after rejection uses a new pack identifier and retains the prior
  one.
- **Timing:** Before the authority's submission window; the pack is generated from the verified
  current versions only.
- **Standalone stub:** A local export file with the same content, and a manual evidence register for
  reference, receipt, appointment and status. No live portal connection is required.
- **Data ownership:** The authority owns the decision. GED records the evidence and must not assume
  approval until the approval evidence is recorded.
- **Conformance scenarios:**
  1. Complete pack with valid documents and fees → exported; the PRO records reference
     `MOHRE-2027-004512` and the task moves to `SUBMITTED`.
  2. Pack missing a mandatory medical fitness document → `EXT-GED-GOV-101`; GED blocks export and
     lists the missing document.
  3. Portal unavailable → `EXT-GED-GOV-103`; GED retains the pack, the PRO submits at the counter,
     and the same evidence fields are recorded manually.

### 7.4 Published Events

All events are business facts in the past tense, versioned `1.0.0`, and published after the
transaction commits. The ordering key is `employee_id` unless stated; the idempotency key is
`event_id`. For a dependent document, `employee_id` is the sponsoring employee and `dependent_id`
identifies the dependent. Payloads never carry full document images or unmasked identifiers.

```json
{
  "event": "evt.ged.document.captured",
  "version": "1.0.0",
  "trigger": "A new document version is captured in CAPTURED state",
  "key": "employee_id",
  "payload": {
    "event_id": "uuid",
    "document_id": "uuid",
    "document_type_code": "PASSPORT",
    "employee_id": "uuid",
    "dependent_id": null,
    "legal_entity_id": "uuid",
    "version_no": 2,
    "masked_number": "A1******5678",
    "expiry_date": "2037-03-01",
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.ged.document.verified",
  "version": "1.0.0",
  "trigger": "A document version is verified",
  "key": "employee_id",
  "payload": {
    "event_id": "uuid",
    "document_id": "uuid",
    "document_type_code": "EMIRATES_ID",
    "employee_id": "uuid",
    "dependent_id": null,
    "legal_entity_id": "uuid",
    "version_no": 1,
    "verification_id": "uuid",
    "verification_method": "PORTAL_CHECK",
    "expiry_date": "2031-05-31",
    "reverification_due_date": "2027-05-31",
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.ged.document.rejected",
  "version": "1.0.0",
  "trigger": "A document version fails verification",
  "key": "employee_id",
  "payload": {
    "event_id": "uuid",
    "document_id": "uuid",
    "document_type_code": "EDUCATION_ATTESTATION",
    "employee_id": "uuid",
    "dependent_id": null,
    "legal_entity_id": "uuid",
    "version_no": 1,
    "verification_id": "uuid",
    "rejection_reason_code": "ATTESTATION_AUTHORITY_NOT_RECOGNISED",
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.ged.document.expiring",
  "version": "1.0.0",
  "trigger": "A document reaches a configured pre-expiry alert offset",
  "key": "employee_id",
  "payload": {
    "event_id": "uuid",
    "document_id": "uuid",
    "document_type_code": "RESIDENCE_VISA",
    "employee_id": "uuid",
    "dependent_id": null,
    "legal_entity_id": "uuid",
    "offset_days": 30,
    "expiry_date": "2027-06-30",
    "days_remaining": 30,
    "blocking_level": "HARD",
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.ged.document.expired",
  "version": "1.0.0",
  "trigger": "A document passes its expiry and any configured grace period",
  "key": "employee_id",
  "payload": {
    "event_id": "uuid",
    "document_id": "uuid",
    "document_type_code": "MEDICAL_FITNESS",
    "employee_id": "uuid",
    "dependent_id": null,
    "legal_entity_id": "uuid",
    "expiry_date": "2026-12-31",
    "grace_end_date": "2027-01-30",
    "blocking_level": "HARD",
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.ged.document.renewed",
  "version": "1.0.0",
  "trigger": "A renewal task completes with a verified new version",
  "key": "employee_id",
  "payload": {
    "event_id": "uuid",
    "document_id": "uuid",
    "document_type_code": "PASSPORT",
    "employee_id": "uuid",
    "dependent_id": null,
    "legal_entity_id": "uuid",
    "new_version_no": 2,
    "prior_version_no": 1,
    "new_expiry_date": "2037-03-01",
    "renewal_task_id": "uuid",
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.ged.compliance.blocked",
  "version": "1.0.0",
  "trigger": "An employee's eligibility becomes BLOCKED",
  "key": "employee_id",
  "payload": {
    "event_id": "uuid",
    "decision_id": "uuid",
    "employee_id": "uuid",
    "legal_entity_id": "uuid",
    "country_code": "AE",
    "blocking_reasons": [
      {"document_type_code": "MEDICAL_FITNESS", "failure": "EXPIRED", "days_remaining": -5}
    ],
    "blocking_scope": ["PAYROLL", "SITE_ACCESS"],
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.ged.compliance.unblocked",
  "version": "1.0.0",
  "trigger": "An employee's eligibility returns to CLEAR or the block is replaced by an override",
  "key": "employee_id",
  "payload": {
    "event_id": "uuid",
    "decision_id": "uuid",
    "employee_id": "uuid",
    "legal_entity_id": "uuid",
    "resolution": "DOCUMENT_VERIFIED",
    "override_id": null,
    "occurred_at": "datetime"
  }
}
```

**Duplicate and ordering behavior.** A consumer that receives the same `event_id` twice ignores the
second copy. GED publishes events for one employee in the order of the underlying transitions;
where a consumer receives an older event after a newer one, it applies the event with the later
`occurred_at` and treats the older one as informational. Consumers must tolerate unknown optional
payload fields within the major version.

### 7.5 Consumed Events

| Event | Producer | Trigger | GED action | Duplicate / out-of-order behavior |
|---|---|---|---|---|
| `evt.hrs.employee.hired` | HRS | A new employment is effective | Create or refresh the GED employee profile; resolve the requirement set; generate the first checklist. | Duplicate by `event_id` is ignored. An event with an effective date earlier than the last applied date is applied as a correction only if it carries a higher `record_version`; otherwise it is logged and ignored. |
| `evt.hrs.employee.changed` | HRS | Legal entity, category, job, role, worksite, nationality or sponsorship changes | Re-resolve requirements from the effective date; regenerate the checklist; create or close conditional requirements. | Same as above. A change that removes a requirement does not delete captured documents; they become voluntary or archived under retention. |
| `evt.hrs.employee.terminated` | HRS | Employment ends | Stop new alerts and renewal tasks; retain records under the retention policy; close open overrides; publish the final eligibility state as not applicable. | Duplicate is ignored. A termination followed by a rehire with a later effective date creates a new active period and new checklists. |

Consumed payload minimum: `event_id`, `employee_id`, `legal_entity_id`, `effective_date`,
`record_version`, `occurred_at`. An unknown HRS event is logged and ignored; it never blocks document
processing. If the HRS event stream is unavailable, GED continues with the last snapshot and the
manual master mode rules in §7.7.

### 7.6 General Ledger Posting Contract

**GED posts no journal entry.** This module has no accounting consequence that it owns. It defines
no journal schema, no account purpose, no debit or credit, no posting date, no period selection, no
posting template, no reversal, no rounding residual and no exchange-rate conversion. There is
therefore no GED journal to accept in a ledger and no GED posting to reverse.

What GED exports instead:

1. **Work-eligibility status and block reasons** to Payroll through `EXT-GED-PYR-01`. Payroll decides
   whether and how a hold affects pay. GED does not calculate a deduction, an unpaid amount, a
   suspension or a final settlement.
2. **Compliance snapshot and inspection pack** to HRS, Internal Audit and the DPO. These are
   operational and compliance evidence, not financial statements.
3. **Fee evidence extract** for finance review. It is a report, not a journal, and carries no
   accounting date or account code:

```json
{
  "extract_id": "uuid",
  "period_start": "2026-10-01",
  "period_end": "2026-12-31",
  "lines": [
    {
      "fee_id": "uuid",
      "submission_id": "uuid",
      "employee_id": "uuid",
      "legal_entity_id": "uuid",
      "country_code": "AE",
      "fee_type": "WORK_PERMIT",
      "amount": {"amount": "3450.00", "currency": "AED"},
      "paid_date": "2026-11-18",
      "paid_by": "EMPLOYER",
      "receipt_number": "MOHRE-RCPT-88213",
      "cost_center_code": "CC-OPS-01"
    }
  ],
  "totals_by_currency": [
    {"currency": "AED", "gross": "4700.00", "refunds": "250.00", "net": "4450.00"}
  ]
}
```

4. **Document evidence index** for auditors and authorities, containing document identifiers,
   versions, verification references and masked numbers.

If a fee must be accrued, reimbursed or charged to a cost centre, the finance module that owns the
expense or payable records it. GED supplies the fee extract and the receipt evidence; it does not
create the accrual, the payable, the reimbursement or the journal. GED also does not produce payroll
inputs, labor-allocation dimensions, tax determinations or statutory contribution calculations.

### 7.7 Standalone and Degraded Modes

| Dependency absent | Capability lost | What still works | How the actor is informed | What is retained for later completion | Production allowed |
|---|---|---|---|---|---|
| **HRS master** | Automatic employee and dependent updates, authoritative HRS identity and reconciliation baseline. | Document register, checklists, capture, verification, alerts, renewal, eligibility, reports and retention all work from manually maintained profiles. | Profiles show `source = MANUAL`; the reconciliation report lists unreconciled records; a visible business notice states that master data is manual. | Manual profiles with reason and effective dates; a pending reconciliation list keyed by employee number; the last HRS snapshot. | Yes, with HRS Compliance Manager approval and DPO review; each manual record has the configured reconciliation review date (default 90 days). |
| **Payroll (PYR)** | Automatic payroll hold and payroll-population reconciliation. | Eligibility is still computed; the block list is exported; all document and renewal functions continue. | The Payroll Liaison receives an advisory list and the blocking mode `ADVISORY`; the employee's record shows that no payroll enforcement is active. | The latest block list, decision identifiers, reasons and override expiries, retained for export and later reconciliation. | Yes; advisory blocking is the declared production mode when PYR is absent. |
| **Cash and Bank (CSB)** | Automated IBAN and account-holder verification. | Bank/IBAN documents are captured; the requirement remains unsatisfied until manual evidence is verified. | The PRO sees that manual verification is required and is prompted for a bank letter reference. | The IBAN evidence copy, the bank letter reference and the pending verification request. | Yes; manual bank-letter verification is production-allowed. |
| **Government portal (GOV)** | Live submission, status polling and automated reference capture. | Renewal tasks, pack generation, manual submission evidence, fee capture, completion and reporting all work. | The PRO sees that manual submission is active; the submission record requires a reference, receipt and status entered from the authority's response. | The generated pack, its content hash, the submission record and the evidence copies. | Yes; manual submission is the MVP default. |
| **Document copy store** | Retrieval of existing copies; new captures cannot be stored. | Metadata, verification of already-loaded copies, alerts, eligibility, reports and retention decisions continue. | The actor is told that copies are temporarily unavailable and that capture is queued or deferred. | Capture metadata and a pending-copy queue; no verification is completed without the copy. | Yes for existing records; capture is degraded until the store returns. |

A Required dependency (HRS) still has a full local stub for development and acceptance. The stub
uses the fixture in §7.2 and the manual import path; it does not require the HRS module to exist.

### 7.8 Contract Test Scenarios

| ID | Interface | Given | When | Then |
|---|---|---|---|---|
| CTS-GED-001 | `EXT-GED-HRS-01` | HRS fixture with one UAE employee and two dependents | GED requests the snapshot | One profile and two dependent records exist; checklist generated; source reference stored |
| CTS-GED-002 | `EXT-GED-HRS-01` | Unknown employee identifier | GED requests the record | `EXT-GED-HRS-101` returned; no profile created; business message shown |
| CTS-GED-003 | `EXT-GED-HRS-01` | Stored record version 7, response version 6 | GED applies the response | Older record ignored; version 7 retained; stale-response exception logged |
| CTS-GED-004 | `EXT-GED-PYR-01` | One blocked employee, publication before cutoff | GED publishes the block list | Accepted once; block list contains the employee with reasons; replay returns the same acceptance |
| CTS-GED-005 | `EXT-GED-PYR-01` | Publication after the payroll cutoff | GED publishes | `EXT-GED-PYR-102`; no block applied; control failure reported and retry scheduled |
| CTS-GED-006 | `EXT-GED-PYR-01` | Publication with one unknown employee and two valid employees | GED publishes | Atomic rejection with `EXT-GED-PYR-101`; no partial block applied |
| CTS-GED-007 | `EXT-GED-CSB-01` | Active account with matching holder | GED requests IBAN verification | `VERIFIED`; bank/IBAN document can be verified; reference stored |
| CTS-GED-008 | `EXT-GED-CSB-01` | Account-holder name mismatch | GED requests verification | `FAILED` with `EXT-GED-CSB-102`; document rejected; requirement unsatisfied |
| CTS-GED-009 | `EXT-GED-CSB-01` | CSB unavailable | GED requests verification | `EXT-GED-CSB-103`; manual bank-letter path offered; request retained |
| CTS-GED-010 | `EXT-GED-GOV-01` | Complete pack with verified documents and AED fees | GED exports the pack | Pack generated; submission recorded with portal reference; task `SUBMITTED` |
| CTS-GED-011 | `EXT-GED-GOV-01` | Pack missing medical fitness | GED exports the pack | `EXT-GED-GOV-101`; export blocked; missing document listed |
| CTS-GED-012 | `EXT-GED-GOV-01` | Portal unavailable at submission | PRO records manual submission | `EXT-GED-GOV-103`; pack retained; reference and receipt recorded manually; task progresses |
| CTS-GED-013 | Published events | Document version 2 verified | GED publishes | `evt.ged.document.verified` and `evt.ged.document.renewed` carry version 2 and prior version 1; no unmasked number |
| CTS-GED-014 | Published events | Duplicate publication attempt of the same decision | GED retries | Same `event_id`; consumer discards duplicate; one business fact |
| CTS-GED-015 | Consumed events | HRS termination event arrives after a later rehire event | GED applies events | Later effective date wins; termination does not close the rehire; correction recorded if needed |
| CTS-GED-016 | Degraded HRS mode | HRS interface unavailable at registration | HRS Administrator uses manual master mode | Manual profile flagged; reconciliation due in 90 days; document workflow proceeds |

## 8. Reports and Inquiries

Every report is business-observable and uses masked identifiers unless an approved unmask action is
recorded. Money appears only where a fee is reported, and totals are per currency.

#### GED-RPT-001 — Expiry dashboard

- **Business question:** Which employee and dependent documents expire in the selected horizon, by
  legal entity, country, type and owner, and what is the next action?
- **Grain:** One row per document version with an expiry.
- **Parameters:** legal entity, country, document type, employee category, blocking level, expiry
  from/to, owner role, status.
- **Columns:** holder (masked), entity, country, document type, masked number, expiry, days
  remaining, validity status, verification status, blocking level, owner, last alert date.
- **Totals:** counts by status, by month and by country; no monetary totals.
- **Drill-down:** Document record, version history, checklist item.
- **Recipients:** HRS Administrator, PRO, HRS Compliance Manager.
- **Reconciliation:** Row count equals the number of current document versions with an expiry in the
  selected horizon; statuses match the daily evaluation for the selected date.

#### GED-RPT-002 — Missing-document register

- **Business question:** Which mandatory or conditional documents are missing for active employees
  and dependents, and who owns the follow-up?
- **Grain:** One row per employee requirement with no satisfying document.
- **Parameters:** entity, country, employee category, document type, owner, blocking level,
  ageing bucket.
- **Columns:** holder (masked), entity, country, document type, necessity, blocking level, days
  since registration, owner, last action, next escalation date.
- **Totals:** counts by country, entity, type and ageing bucket.
- **Drill-down:** Checklist item, employee profile, renewal task if created.
- **Recipients:** HRS Administrator, HRS Compliance Manager, Line Manager (own team only).
- **Reconciliation:** Count reconciles to the sum of `MISSING` items in current checklists for the
  selected population.

#### GED-RPT-003 — Compliance by entity, country and employee category

- **Business question:** What percentage of mandatory requirements is satisfied, and where are the
  exceptions concentrated?
- **Grain:** One row per legal entity, country and employee category for a snapshot date.
- **Parameters:** group, entity, country, category, snapshot date, include dependents.
- **Columns:** population, requirement count, valid, expiring, in grace, expired, missing, rejected,
  score percent, override count, open renewals.
- **Totals:** group and country subtotals; score recalculated from counts, not averaged.
- **Drill-down:** Compliance snapshot, exception list, employee checklist.
- **Recipients:** HRS Compliance Manager, executive management, Internal Auditor.
- **Reconciliation:** Counts sum to the requirement total; score matches GED-CALC-006.

#### GED-RPT-004 — Renewal pipeline

- **Business question:** Where is every renewal in the process, what is late, and what will expire
  before completion?
- **Grain:** One row per renewal task.
- **Parameters:** entity, country, status, owner, priority, due date range, stalled only.
- **Columns:** task number, holder (masked), document type, expiry, target submission, days to
  expiry, status, submission reference, authority status, fee total (currency), owner, next action.
- **Totals:** counts by status and days-to-expiry bucket; fees per currency.
- **Drill-down:** Renewal task, submission, fee records, document version.
- **Recipients:** PRO, HRS Compliance Manager, Payroll Liaison (blocked employees only).
- **Reconciliation:** Every open task maps to a CURRENT document; completed tasks map to a CURRENT
  verified version.

#### GED-RPT-005 — Alert and escalation log

- **Business question:** Which alerts were sent, acknowledged, snoozed or escalated, and where did
  escalation fail?
- **Grain:** One row per alert action, with a summary per alert.
- **Parameters:** date range, entity, country, alert kind, status, escalation level, owner.
- **Columns:** alert identifier, holder (masked), document type, offset, scheduled date, sent date,
  status, acknowledged by/at, snooze count, escalation level, next escalation date.
- **Totals:** counts by status, level and response-time bucket.
- **Drill-down:** Document record, renewal task, acknowledgement evidence.
- **Recipients:** HRS Compliance Manager, Internal Auditor.
- **Reconciliation:** Every sent alert maps to a document version; no alert exists for a superseded
  version without a closure reason.

#### GED-RPT-006 — Employee document checklist

- **Business question:** What is the complete document position for one employee on a date?
- **Grain:** One row per applicable requirement for one employee.
- **Parameters:** employee, as-of date, include optional, include history.
- **Columns:** document type, necessity, applicability, document version, masked number, issue,
  expiry, days remaining, validity, verification, blocking, exception/override, evidence count.
- **Totals:** mandatory, satisfied, expiring, expired, missing, rejected, score, eligibility.
- **Drill-down:** Document record, verification record, renewal task.
- **Recipients:** HRS Administrator, Line Manager (own team), employee (own record).
- **Reconciliation:** Item count equals the resolved requirement set; summary matches the decision.

#### GED-RPT-007 — Dependent register and compliance

- **Business question:** Which dependents are registered, eligible, and compliant with their
  dependent document requirements?
- **Grain:** One row per dependent.
- **Parameters:** entity, country, relationship, age band, eligibility, compliance status, sponsor.
- **Columns:** dependent (masked), sponsor (masked), relationship, age, nationality, sponsorship,
  residency status, eligibility, mandatory count, satisfied, missing, expired, score.
- **Totals:** counts by relationship, age band and compliance status.
- **Drill-down:** Dependent record, dependent checklist, documents.
- **Recipients:** HRS Administrator, HRS Compliance Manager, DPO.
- **Reconciliation:** Dependent count reconciles to the dependent register; eligible dependents have
  a CURRENT checklist.

#### GED-RPT-008 — Verification and attestation status

- **Business question:** Which documents are waiting for verification, which were rejected, and
  which attestations or translations are outstanding?
- **Grain:** One row per document version awaiting or holding a verification decision.
- **Parameters:** entity, country, type, verifier, outcome, method, due date, attestation required.
- **Columns:** holder (masked), type, version, captured by/at, verifier, method, outcome, authority
  reference, attestation checked, translation checked, rejection reason, re-verification due.
- **Totals:** counts by outcome, method and ageing bucket.
- **Drill-down:** Verification record, document copy, rejection note.
- **Recipients:** HRS Administrator, HRS Compliance Manager, Internal Auditor.
- **Reconciliation:** Every CURRENT version has at most one ACTIVE verification; every rejected
  version has a reason and no satisfying status.

#### GED-RPT-009 — Work-eligibility block and override register

- **Business question:** Who is blocked or overridden today, why, and who approved the exception?
- **Grain:** One row per eligibility decision or override.
- **Parameters:** entity, country, status, scope, date range, approver, expiring overrides.
- **Columns:** employee (masked), entity, country, status, blocking documents, days since expiry,
  decision date, override identifier, approver, start/end, scope, evidence count, publication status.
- **Totals:** counts by status and control point.
- **Drill-down:** Decision, override, checklist, document.
- **Recipients:** HRS Compliance Manager, Payroll Liaison, Internal Auditor.
- **Reconciliation:** Every `BLOCKED` decision has at least one HARD failure; every `OVERRIDDEN`
  decision has an APPROVED override covering the date.

#### GED-RPT-010 — Government submission status

- **Business question:** What is the status of every government submission, and which references or
  decisions are outstanding?
- **Grain:** One row per submission.
- **Parameters:** country, authority, service, channel, status, submitted date range, PRO.
- **Columns:** submission identifier, task, holder (masked), authority, service, channel, submitted
  date, portal reference, appointment, authority status, status updated, receipt, fee total.
- **Totals:** counts by status and authority; fees per currency.
- **Drill-down:** Renewal submission, evidence copies, renewal task.
- **Recipients:** PRO, HRS Compliance Manager.
- **Reconciliation:** Every approved submission has a portal reference and a linked renewed version;
  every rejected submission has a corrective task.

#### GED-RPT-011 — Government fee and cost report

- **Business question:** What did document renewals cost by country, period, fee type and payer, in
  the currency actually paid?
- **Grain:** One row per fee record, with subtotals by country and currency.
- **Parameters:** period, entity, country, fee type, payer, reimbursement status, cost centre.
- **Columns:** fee identifier, submission, employee (masked), country, fee type, amount and currency,
  paid date, payer, receipt, reimbursement status, cost centre.
- **Totals:** gross, refunds and net per currency; no cross-currency total.
- **Drill-down:** Submission, receipt copy, employee document.
- **Recipients:** PRO, HRS Compliance Manager, finance liaison.
- **Reconciliation:** Sum of fee records per currency equals the receipt evidence total; refunds are
  reported separately; no unlinked fee.

#### GED-RPT-012 — Document access and unmask audit

- **Business question:** Who accessed restricted documents, for what purpose, and were any access
  rules or justifications missing?
- **Grain:** One row per access log entry.
- **Parameters:** date range, actor, role, action, purpose, document type, result, entity.
- **Columns:** access identifier, actor, role, action, holder (masked), document type, purpose,
  justification, occurred at, channel, result.
- **Totals:** counts by action, role and result; unmask and share counts.
- **Drill-down:** Document record, copy, DPO approval if any.
- **Recipients:** DPO, Internal Auditor.
- **Reconciliation:** Every `UNMASK` and `SHARE` has a purpose and justification; every denied
  attempt is present; log count reconciles to the access-log retention total.

#### GED-RPT-013 — Retention and legal-hold disposition due

- **Business question:** Which records are due for disposal, which are on hold, and which lack a
  retention policy?
- **Grain:** One row per record approaching or past its retention end.
- **Parameters:** entity, country, category, trigger event, retention end range, hold status,
  approval status.
- **Columns:** holder (masked), document type, category, trigger event, trigger date, retention end,
  eligible from, hold reference, approval state, disposition method.
- **Totals:** counts by disposition year and hold status.
- **Drill-down:** Retention policy, legal hold, disposal certificate.
- **Recipients:** Records Manager, DPO, Legal Counsel.
- **Reconciliation:** Every eligible record has a policy; every held record has an active hold
  reference; no disposed record appears as eligible.

#### GED-RPT-014 — Statutory inspection pack index

- **Business question:** What evidence is available for a labour or immigration inspection of a legal
  entity for a period?
- **Grain:** One row per employee or dependent document version included in the pack.
- **Parameters:** entity, country, period, include dependents, masked or unmasked (approved).
- **Columns:** employee (masked), document type, version, issue, expiry, verification reference,
  authority, status, evidence copy count, exception reference.
- **Totals:** population, requirement count, verified count, exception count.
- **Drill-down:** Compliance snapshot, verification record, document copy.
- **Recipients:** HRS Compliance Manager, Internal Auditor, authority liaison.
- **Reconciliation:** Pack index count equals the snapshot requirement count for the same scope and
  date; every exception has an override or a documented reason.

#### GED-RPT-015 — Document version and integrity exceptions

- **Business question:** Which document versions have integrity, duplicate, date-conflict or
  version-chain exceptions that need correction?
- **Grain:** One row per exception.
- **Parameters:** entity, country, exception type, date range, resolution status.
- **Columns:** holder (masked), document type, version, exception type, detected at, description,
  resolution, resolved by/at.
- **Totals:** counts by exception type and ageing bucket.
- **Drill-down:** Document version, copies, verification record.
- **Recipients:** HRS Administrator, HRS Compliance Manager, Internal Auditor.
- **Reconciliation:** Every open exception maps to a document version; no exception remains open on a
  `VERIFIED` version without a resolution note.

#### GED-RPT-016 — Country rule change impact

- **Business question:** If a requirement or country rule changes, who and what is affected from the
  effective date?
- **Grain:** One row per affected employee, dependent or document type.
- **Parameters:** country, requirement, proposed effective date, legal entity, category.
- **Columns:** population affected, new documents required, documents becoming blocking, employees
  without the document, dependents affected, renewals to create, earliest enforcement date.
- **Totals:** counts by entity, category and document type.
- **Drill-down:** Requirement, employee checklist, renewal task.
- **Recipients:** HRS Compliance Manager, Legal Counsel, PRO.
- **Reconciliation:** Impact count equals the difference between the requirement sets before and
  after the effective date for the same population.

#### GED-RPT-017 — Data-subject request register

- **Business question:** Which data-subject requests are open, what was decided, and within what
  period?
- **Grain:** One row per request.
- **Parameters:** date range, request type, status, entity, decision basis.
- **Columns:** request identifier, requester (masked), type, received date, due date, status,
  decision, basis, responded date, records affected.
- **Totals:** counts by type and status; overdue count.
- **Drill-down:** Employee, dependent, document records, legal hold.
- **Recipients:** DPO, Legal Counsel, HRS Compliance Manager.
- **Reconciliation:** Every request has a decision and a response date or an open-status reason; every
  refusal names a basis.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Capability pair | Rule | Enforcement |
|---|---|---|
| Capture a document copy / Verify the same version | The same actor may not perform both on the same version. | Blocked at verification with GED-E-014; exception requires DPO and HRS Compliance Manager approval and is audited. |
| Request an override / Approve the override | The requester may not approve their own override. | Blocked at approval with GED-E-014; approver must hold the HRS Compliance Manager role. |
| Place a legal hold / Release the legal hold | The placer may not release their own hold without a second Legal Counsel reviewer. | Release requires Legal Counsel; a second reviewer is required for a hold placed by the same counsel. |
| Approve disposal / Execute disposal | The Records Manager executes after DPO approval; neither may be the sole approver. | Dual approval in GED-BR-029; missing approval is GED-E-004. |
| Maintain the country pack / Approve the country pack | The author of a requirement change may not be its sole approver. | HRS Compliance Manager approval plus Legal Counsel review; self-approval is rejected. |
| Unmask an identifier / Approve unmasking | Unmasking requires an authorized role and a purpose; bulk unmask requires DPO approval. | Logged with purpose and justification; missing purpose is GED-E-023. |
| Configure retention / Dispose records | The policy author may not be the sole disposal approver. | Records Manager and DPO separation; legal hold review by Legal Counsel. |
| Register a manual master record / Reconcile it | The reconciler should differ from the creator where staffing allows. | Reconciliation report records both actors; a same-actor reconciliation is flagged for review. |

### 9.2 Approval Matrix

| Decision | Approver | Threshold / limit | Evidence | Delegation |
|---|---|---|---|---|
| Work-eligibility override | HRS Compliance Manager | Maximum 30 calendar days per override; scope limited to configured control points; one active override per employee and scope | Reason, justification, appointment or government-delay evidence, start and end dates | Delegation allowed to a named deputy with the same role, recorded in the approval |
| Country pack or requirement change | HRS Compliance Manager plus Legal Counsel review | Any new mandatory document, blocking change, retention change or fee-currency change | Policy source note, effective date, review date, impact report | No delegation for a blocking-level change |
| Legal hold placement | Legal Counsel | Any scope; review date required | Matter reference, reason, scope | No delegation |
| Legal hold release | Legal Counsel (second reviewer where the placer is the same) | Any release | Release reason, matter closure evidence | No delegation |
| Retention disposal | Records Manager and DPO | Batch of any size; legal hold check mandatory | Retention report, disposal certificate, hold clearance | No delegation |
| Unmask or bulk export of restricted data | DPO | Single record or batch; purpose required | Purpose, justification, recipient, period | Delegation to a named DPO deputy |
| Manual master mode | HRS Compliance Manager and DPO | Maximum 90 days before reconciliation review | Reason, population, reconciliation plan | No delegation |
| Requirement change with retrospective date | HRS Compliance Manager, Legal Counsel and DPO | Exceptional; never rewrites a published snapshot | Legal basis, impact, communication plan | No delegation |

### 9.3 Audit Trail

| Business fact | Evidence retained | Immutability | Who may view |
|---|---|---|---|
| Document capture | Version, metadata, masked number, copy hashes, capturer, time, source | Version and copies immutable after capture | HRS Administrator, HRS Compliance Manager, Internal Auditor, DPO |
| Verification | Verifier, method, authority reference, evidence copies, attestation and translation checks, outcome, time | Immutable; correction creates a new record | HRS Compliance Manager, Internal Auditor, DPO |
| Rejection and rectification | Reason, note, prior and corrected versions | Both versions retained | HRS Administrator, HRS Compliance Manager, Internal Auditor |
| Renewal | Task, submission, portal reference, receipt, appointment, fees, completion evidence | Submission and fee evidence immutable | PRO, HRS Compliance Manager, Internal Auditor |
| Alert and escalation | Recipients, send time, acknowledgement, snooze reason, escalation level | Append-only event history | HRS Compliance Manager, Internal Auditor |
| Eligibility decision and override | Decision hash, reasons, approver, evidence, dates, publication | Decision immutable; override status changes are appended | HRS Compliance Manager, Payroll Liaison, Internal Auditor, DPO |
| Access and unmask | Actor, role, action, purpose, justification, time, result | Append-only; retained per policy | DPO, Internal Auditor, Legal Counsel |
| Requirement change | Before/after rule, approver, source note, effective date, impact | Prior version retained and effective-dated | HRS Compliance Manager, Internal Auditor, Legal Counsel |
| Legal hold and disposal | Hold scope, approvals, certificate, record count, disposition method | Immutable certificate; hold release appended | Legal Counsel, DPO, Records Manager, Internal Auditor |

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| GED employee population vs HRS master | Monthly and on demand | Count difference ≤ 0.5%; zero critical-field mismatches (status, legal entity, category, termination date) | List missing, extra and mismatched records; correct through the HRS interface or manual master mode; critical mismatch is an exception regardless of count |
| GED dependent population vs HRS dependents | Monthly | Same as employee population | Exit or correct the dependent; retain documents under retention |
| Block list vs payroll population | Each payroll cycle | Zero blocked employees missing from the payroll hold or override list | Payroll Liaison confirms application; a miss is a control failure and is escalated |
| Checklist items vs requirement set | Every generation | Zero | Regenerate; investigate a configuration change that was not effective-dated |
| Compliance snapshot counts vs checklist items | Every snapshot | Zero | Block the snapshot with GED-E-004; correct the population or the items |
| Fee records vs receipt evidence | Monthly | Zero amount difference per currency | Correct or link the receipt; unreconciled fees are reported |
| Document version count vs current version | On demand | Zero | Repair the version chain through a new version, never by editing history |
| Access log completeness vs restricted access count | Quarterly | Zero missing entries | Investigate; a missing log entry is a DPO finding |
| Retention eligible list vs active holds | Each disposal run | Zero held records in the eligible list | Exclude and raise GED-E-021; review the hold scope |

**Period controls.** GED has no accounting period. Its compliance period is the snapshot date:
a snapshot is final once generated and is never recalculated. Requirement changes take effect from
their effective date and do not alter a snapshot for an earlier date. A correction after the snapshot
date is a new snapshot with a new identifier and a reason. The monthly compliance close is complete
when the snapshot, the HRS reconciliation, the block-list reconciliation and the DPO access review are
recorded.

### 9.5 Compliance and Retention

Retention periods are jurisdiction- and category-specific configuration, not universal truths. The
defaults below are the MVP starting points and must be reviewed by Legal Counsel and the DPO before
activation.

| Jurisdiction | Default retention (employee documents) | Trigger | Notes |
|---|---|---|---|
| UAE | 7 years | Termination or last use, whichever is later | Aligns with common labour and tax record-keeping practice; verify against the applicable labour, immigration and data-protection requirements. |
| Saudi Arabia | 7 years | Termination or last use | Verify against HRSD, GOSI, Qiwa and ZATCA record obligations; a shorter period may apply to some categories. |
| Qatar | 7 years | Termination or last use | Verify against the Labour Law and data-protection guidance. |
| Bahrain | 7 years | Termination or last use | Verify against LMRA and data-protection requirements. |
| Oman | 7 years | Termination or last use | Verify against the Labour Law and Royal Oman Police requirements. |
| Kuwait | 7 years | Termination or last use | Verify against the Public Authority for Manpower and data-protection requirements. |

Retention rules:

1. A document is retained for the longer of the document-type retention and the country default when
   the two conflict, unless Legal Counsel records a specific exception.
2. Legal hold overrides retention and blocks disposal, anonymisation and any archive that removes
   content.
3. Data-subject erasure is refused or deferred where retention, legal hold, an investigation or a
   legal claim applies; the refusal states the basis and is recorded.
4. Cross-border transfer of document data is permitted only under the country pack's
   `cross_border_policy`: `LOCAL_ONLY`, `ADEQUACY`, `CONSENT` or `CONTRACT`. The DPO records the
   basis for each transfer route.
5. Consent, where used as the basis, is recorded with date, scope, channel and withdrawal; withdrawal
   does not retroactively invalidate a statutory retention obligation.
6. Access logs are retained for the configured period after the underlying document is disposed, so
   that disposal and access can still be audited.
7. Disposal certificates, legal-hold records and compliance snapshots are retained for the period
   configured for governance records, independently of the disposed documents.

### 9.6 Access Matrix by Confidentiality Class

The matrix is business access policy; it does not prescribe authentication or encryption. "Metadata"
means the document type, status, dates and masked number. "Copy" means the captured page or file.
"Unmask" is a separate action that requires the purpose and justification rules in GED-BR-010.

| Role | PUBLIC | INTERNAL | CONFIDENTIAL | RESTRICTED |
|---|---|---|---|---|
| HRS Administrator | Metadata and copy | Metadata and copy for assigned employees | Metadata and copy for assigned employees, with purpose | Metadata and copy for assigned employees, with purpose `ONBOARDING` or `RENEWAL`; unmask prohibited |
| PRO | Metadata and copy | Metadata and copy | Metadata and copy for a government submission, with purpose | No access |
| HRS Compliance Manager | Metadata and copy | Metadata and copy | Metadata and copy, with purpose | Metadata and copy, with purpose `COMPLIANCE_REVIEW` or `LEGAL_REQUEST` |
| Payroll Liaison | Metadata only | Masked eligibility status only | No access | No access |
| Line Manager | Metadata only | Metadata for own team | Masked status for own team; no copy | No access |
| Employee | Own records: metadata and copy | Own and sponsored dependent records: metadata and copy | Own and sponsored dependent records: metadata and copy | Own and sponsored dependent records: metadata and copy, logged |
| DPO | Metadata and copy | Metadata and copy | Metadata and copy | Metadata and copy, with purpose `DPO_REVIEW` or `LEGAL_REQUEST` |
| Legal Counsel | Metadata and copy | Metadata and copy | Metadata and copy | Metadata and copy, with purpose `LEGAL_REQUEST` |
| Internal Auditor | Metadata and copy, read-only | Metadata and copy, read-only | Metadata and copy, read-only, with purpose `AUDIT` | Metadata and copy, read-only, with purpose `AUDIT`; unmask requires DPO approval |
| Records Manager | Metadata only | Metadata only | Metadata only | Metadata only; copy only during an approved disposal |
| System (eligibility and alerts) | No human display | No human display | No human display | No human display |

Rules:

1. A role with no access receives a denial and the denial is logged; the actor is told to request
   access through the authorized role.
2. A user holding several roles receives the union of their permissions, but the segregation-of-duties
   rules in §9.1 still apply to the same transaction.
3. A Line Manager's "own team" is determined from the HRS reporting line on the access date; a manager
   who changes team loses access to the prior team's documents.
4. An Employee's access to a dependent's record requires an active sponsorship relationship; a former
   spouse or an exited dependent is not accessible without DPO approval.
5. Cross-border access is permitted only where the country pack's `cross_border_policy` allows the
   route; the DPO records the basis.
6. Emergency access outside the matrix requires DPO approval, a stated purpose and a review within
   the configured access-review period.

## 10. Configuration Parameters

Configuration is business policy. Each parameter has a scope (group, legal entity or country) and an
effective date; a change applies from that date and does not rewrite past evaluations or snapshots.
Defaults are starting points, not statements of law.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective |
|---|---|---|---|---|---|---|---|
| GED-CFG-001 | Enabled country packs | `array(string(2))` | `[AE, SA, QA, BH, OM, KW]` | Any configured ISO country with an active pack | Group | Countries in which employees and dependents can be registered and requirements resolved | Immediate on activation |
| GED-CFG-002 | Alert offsets | `array(int)` days | `[90, 60, 30, 14, 7, 1]` | 1..365, strictly descending, no duplicates | Country or group | Dates on which pre-expiry alerts are scheduled | Next scheduling run |
| GED-CFG-003 | Alert send time and daily digest | `time` and `time` | Send 08:00; digest 09:00 local | 00:00..23:59 | Group | When alerts are sent and when the daily digest is produced | Next day |
| GED-CFG-004 | Escalation intervals | `object` days | Level 1 = 3; level 2 = 7 | 1..60 each, level 2 > level 1 | Group or legal entity | Days after sending before escalation to line manager and HRS Compliance Manager | Next escalation run |
| GED-CFG-005 | Snooze limits | `object` | Max 14 days; max 2 snoozes | 1..30 days; 0..5 snoozes | Group | Maximum snooze duration and count before rejection with GED-E-019 | Immediate |
| GED-CFG-006 | Expiry horizon | `int` days | 90 | 1..365 | Country | Days before expiry at which a document becomes `EXPIRING` | Next evaluation |
| GED-CFG-007 | Default minimum validity | `map<document_type_code, int>` months | Passport 6; residence 3; work permit 3 | 0..60 per type | Country or legal entity | Remaining validity required at a business action when the requirement does not override it | Next action |
| GED-CFG-008 | Grace period default and maximum | `object` days | Default 0; maximum 30 | 0..90 | Country or document type | Grace after expiry before blocking; a longer request is rejected | Next evaluation |
| GED-CFG-009 | Renewal lead time | `int` days | 180 | 1..365 | Document type or country | When a renewal task is created before expiry | Next daily run |
| GED-CFG-010 | Blocking mode | `enum(ADVISORY, ENFORCED)` | `ADVISORY` | As listed | Legal entity | Whether a block is enforceable at payroll and site access or advisory only | Immediate |
| GED-CFG-011 | Blocking control points | `array(enum)` | `[ONBOARDING, PAYROLL, SITE_ACCESS, TRAVEL_REQUEST]` | Any subset | Legal entity | Business points at which a HARD failure makes the employee ineligible | Immediate |
| GED-CFG-012 | Override limit and approver | `object` | Max 30 days; HRS Compliance Manager | 1..90 days; configured role | Legal entity | Maximum override duration and the role authorized to approve | Immediate |
| GED-CFG-013 | Hijri calendar and table version | `object` | None; must be activated | `SA_UMM_AL_QURA`, `AE_OFFICIAL`, other configured tables | Country | Conversion table used for Hijri dates and the version recorded on each document | Next capture |
| GED-CFG-014 | Dual-calendar tolerance | `int` days | 1 | 0..7 | Country | Permitted difference between Hijri-derived and printed Gregorian expiry before a conflict | Next evaluation |
| GED-CFG-015 | Masking rule | `object` | Keep first 2, keep last 4, 6 mask characters | First 0..4; last 2..6; mask 4..8 | Group | Display form of every identifier in reports, exports and events | Immediate |
| GED-CFG-016 | Default confidentiality by document type | `map<string, enum>` | Identity and medical `RESTRICTED`; contract and bank `CONFIDENTIAL`; education `INTERNAL` | `PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `RESTRICTED` | Country or type | Access class assigned when a document record is created | Next capture |
| GED-CFG-017 | Access purpose codes | `array(string(40))` | `ONBOARDING`, `RENEWAL`, `PAYROLL`, `GOVERNMENT_SUBMISSION`, `COMPLIANCE_REVIEW`, `AUDIT`, `LEGAL_REQUEST`, `DPO_REVIEW`, `SELF_SERVICE` | Configured list | Group | Purposes that may justify access; an unlisted purpose is rejected | Immediate |
| GED-CFG-018 | Access log retention | `int` months | 24 | 6..120 | Group or country | How long access and unmask logs are kept after the document is disposed | Next retention run |
| GED-CFG-019 | Retention years by category | `map<string, int>` years | 7 for employee and dependent documents | 1..30 | Country and category | Retention end used by GED-CALC-008 | Next retention run |
| GED-CFG-020 | Disposal approvers | `array(role)` | Records Manager and DPO | Configured roles; minimum two distinct roles | Group | Roles that must approve a disposal | Immediate |
| GED-CFG-021 | Manual master mode | `object` | Allowed true; review 90 days | Allowed true/false; review 1..365 days | Legal entity or country | Whether local master data may be created and when reconciliation is overdue | Immediate |
| GED-CFG-022 | HRS reconciliation | `object` | Monthly; count tolerance 0.5%; zero critical mismatches | Frequency 1..12 months; tolerance 0..5% | Group | Population comparison and exception thresholds | Next run |
| GED-CFG-023 | Compliance score bands | `object` | Green ≥ 95; amber 80–94.99; red < 80 | 0..100, green > amber | Group or entity | Colour-equivalent business banding in reports and management review | Next snapshot |
| GED-CFG-024 | Duplicate detection window | `int` days | 30 | 1..365 | Group | Period within which a repeated number is treated as a duplicate | Next capture |
| GED-CFG-025 | Fee currency by country | `map<string(2), string(3)>` | AE AED; SA SAR; QA QAR; BH BHD; OM OMR; KW KWD | ISO 4217 codes | Country | Expected currency for government fees and fee reporting | Immediate |
| GED-CFG-026 | Portal reference requirement | `map<channel, bool>` | Required for PORTAL, TYPING_CENTRE, EMPLOYER_BATCH; optional for COUNTER and MANUAL | true/false per channel | Country and authority | Whether a submission without a reference is rejected with GED-E-017 | Next submission |
| GED-CFG-027 | Re-verification interval | `int` months | 12 | 1..60 | Document type or country | Due date for the next verification after a successful verification | Next verification |
| GED-CFG-028 | Payroll cutoff day | `int` day of month | 20 | 1..28 | Legal entity | Latest day by which a block publication must be accepted for the current payroll period | Next payroll cycle |

## 11. Edge Cases and Error Handling

| ID | Edge case | Expected business behavior | Error / evidence |
|---|---|---|---|
| GED-EC-001 | A Hijri month has 29 days but the document prints day 30 | The Hijri date is invalid for the active table; the document cannot be captured until the printed date is confirmed | GED-E-005 |
| GED-EC-002 | A document expires on 29 February in a leap year | The date is valid only in a leap year; the next year's calculation uses 28 February for month-based minimum validity | GED-E-005 if the date is invalid |
| GED-EC-003 | A document expires on a public holiday or weekend | The expiry date and alert dates do not move; the renewal target date remains the calendar date and the owner plans submission before it | Alert log records the calendar date |
| GED-EC-004 | An employee terminates during a renewal | The task is cancelled with `EMPLOYEE_EXIT`; pending alerts close; documents remain under retention; no completion event is emitted | Task cancellation reason |
| GED-EC-005 | A passport is reissued before the old renewal task completes | A new version is captured; the open task is completed or cancelled with a reason; the old version is superseded, never deleted | GED-BR-006, GED-BR-007 |
| GED-EC-006 | The same document number is captured for two legal entities | The duplicate check is per holder and type, not per entity; the record is flagged and resolved with evidence before verification | GED-E-008 |
| GED-EC-007 | A dependent turns 18 during the month | Eligibility changes on the birthday; the next daily run makes the dependent ineligible and stops new alerts; existing documents remain under retention | GED-ALG-007 |
| GED-EC-008 | The sponsoring employee terminates while a dependent remains in the country | The dependent is flagged `SPONSOR_NOT_ACTIVE`; dependent document renewals are blocked for the sponsor's account and routed to the HRS Compliance Manager | GED-ALG-007, GED-E-013 |
| GED-EC-009 | An employee transfers between legal entities in the same country | The requirement set is re-resolved for the new entity; existing documents remain valid unless the new entity requires an additional document; the checklist is regenerated | HRS change event |
| GED-EC-010 | A requirement change is effective mid-month | It applies from its effective date; the snapshot for the prior month is unchanged; a new snapshot is created for the new period | GED-BR-002, GED-BR-028 |
| GED-EC-011 | The authority rejects a submission for a reason not in the configured list | The PRO records the reason as free text and links the rejection letter; the task is `STALLED`; the controlled vocabulary is reviewed | Submission evidence |
| GED-EC-012 | A fee is refunded after the submission closes | A `REFUND` fee line is recorded with a receipt; the net fee is reduced; the original fee remains visible | GED-CALC-007 |
| GED-EC-013 | The copy store is unavailable during capture | Metadata is saved in `CAPTURED` state only when the copy hash and reference exist; otherwise capture is queued and verification is not started | GED-E-006, GED-E-007 |
| GED-EC-014 | A document expires at 23:59 on the evaluation date | The date-based calculation treats the document as expiring that day and expired from the next day; no time-zone conversion changes the day count | GED-CALC-002 |
| GED-EC-015 | A manual master record conflicts with a later HRS record | The HRS record wins when it has a higher `record_version` and a valid effective date; the conflict and resolution are recorded; the manual flag is cleared | GED-E-024 |
| GED-EC-016 | An employee is rehired after a termination | A new active period is created; prior documents remain under retention; the checklist is regenerated for the new hire date; prior alerts do not reopen | HRS rehire event |
| GED-EC-017 | An employer is asked to hold an employee's original passport or ID | The request is refused; the module records only copies and a return acknowledgement; no custody field exists for originals | GED-BR-025 |
| GED-EC-018 | Two active spouse dependents are registered where the country permits one | The second registration is rejected with a reason; an existing legacy record is flagged for DPO and HRS review, not silently deleted | GED-E-003 |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. Each legal entity operates in one country for document purposes; a cross-border entity is
   modelled as separate legal entities or a country-specific requirement override.
2. The HRS master is the authoritative source of employment and dependent data; where it is absent,
   manual master mode is an approved, time-limited production mode.
3. Government portals are accessed by a human PRO in the MVP; the module records evidence rather than
   integrating directly.
4. The country document sets in §1.3.2 are the MVP baseline and will be verified with the relevant
   authority before each country go-live.
5. Fees are recorded from receipts in the currency paid; GED does not convert them and does not
   determine who bears the cost.
6. A document copy is evidence, not a legal determination; verification is a business judgement by an
   authorized role.
7. The organization has a data-protection framework that names a DPO and a lawful basis for each
   processing purpose; GED records the basis but does not replace the framework.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| GED-OQ-001 | Which Hijri conversion table and update authority should be used for each country, and who approves a table version change? | Expiry dates, blocking and alerts for Saudi and other Hijri-using documents | Legal Counsel and the HRS Compliance Manager approve a named table per country; the table version is configuration and every change is effective-dated and audited. |
| GED-OQ-002 | Should payroll blocking be enforced or advisory in each legal entity at go-live? | Employee pay, legal risk and employee relations | Start advisory where payroll integration is absent; move to enforced only after the block-list reconciliation has run for two full payroll cycles with zero misses. |
| GED-OQ-003 | What retention period applies to each document category in each country, and which authority or policy justifies it? | Disposal timing, storage cost, data-protection compliance | Legal Counsel confirms a retention matrix before disposal is enabled; until then the seven-year default applies and disposal is manual. |
| GED-OQ-004 | What dependent age and spouse limits apply in each country, and do they differ by nationality or residency type? | Dependent eligibility and dependent document sets | Configure per country pack with a review date; verify against the residence authority and record the source. |
| GED-OQ-005 | Is ILOE registration required for all UAE private-sector employees or only for the categories that elect it? | UAE document set and compliance score | Treat ILOE as conditional, capture the election evidence, and confirm the exemption list with the HRS Compliance Manager. |
| GED-OQ-006 | Which cross-border transfer basis applies to group reporting and shared-service access? | Access design, DPO approval, vendor arrangements | The DPO maps each route to `LOCAL_ONLY`, `ADEQUACY`, `CONSENT` or `CONTRACT`; GED enforces the route by country pack. |
| GED-OQ-007 | Should the post-MVP roadmap include direct portal integration and automated status polling? | Renewal effort, evidence quality, cost | Evaluate after MVP with the PRO; the manual evidence model is the acceptance baseline and must remain supported. |
| GED-OQ-008 | May an employer ever hold an original document for a short, documented government process? | Custody rule and legal risk | Default is no custody; any exception requires Legal Counsel approval, a receipt, a return date and an audit record, and is not a GED data field. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

Access date for all sources: **2026-12-07**. Only pages actually opened are listed. No source code,
repository, database schema, private API or vendor internal document was used.

| Ref | Source | Publisher | URL | What it informed |
|---|---|---|---|---|
| S-01 | Work permits (updated 19 Oct 2026) | UAE Government (u.ae), content from MoHRE | https://u.ae/en/information-and-services/jobs/Sector-of-employment/employment-in-the-private-sector/work-permits | The 13 UAE work-permit types, two-year validity for the main permits, minimum age and licensing conditions, renewal and cancellation evidence, the AED 250–3,450 fee range by establishment classification, and the suspension of new permits for violating firms. |
| S-02 | Getting a health insurance (updated 09 Nov 2026) | UAE Government (u.ae) | https://u.ae/en/information-and-services/health-and-fitness/healthcare-access-and-insurance/getting-a-health-insurance | Health insurance as a prerequisite for issuing or renewing private-sector residence permits from 1 January 2025, the two-year policy term, the AED 320 basic package, age limits, dependent coverage and the emirate rollout. |
| S-03 | Emirates ID (updated 17 Feb 2026) | UAE Government (u.ae) | https://u.ae/en/information-and-services/visa-and-emirates-id/emirates-id | The 15-digit identity number, renewal up to six months before expiry, the AED 20 per day late-renewal fee capped at AED 1,000, the one-month change-notification rule, cancellation linked to residence cancellation, and the prohibition on employers withholding the card. |
| S-04 | Payment of salaries/wages (updated 14 Oct 2026) | UAE Government (u.ae) | https://u.ae/en/information-and-services/jobs/Sector-of-employment/employment-in-the-private-sector/payment-of-wages | WPS salary due date, the 85% timely-payment rule, the day-5 suspension of new work permits, the penalty timeline, and the bank/exchange-house channel that makes bank/IBAN evidence operationally relevant. |
| S-05 | Data protection laws (updated 04 Dec 2025) | UAE Government (u.ae) | https://u.ae/en/about-the-uae/digital-uae/data/data-protection-laws | Federal Decree-Law No. 45 of 2021 on personal data protection, in force 2 January 2022: consent, correction and restriction rights, and cross-border transfer requirements. |
| S-06 | Issue and Renew Work license | Saudi Ministry of Human Resources and Social Development (HRSD) | https://www.hrsd.gov.sa/en/ministry-services/services/70093 | The Qiwa work-permit service as a condition for issuing or renewing regular residency, the SAR 100 service fee, Sadad payment and the employer-facing process. |
| S-07 | Residence medical exam and fingerprints in Qatar (last reviewed 13 Oct 2026) | QatarSteps (independent practitioner guide; not a government site) | https://qatarsteps.com/en/guides/medical-and-fingerprints | Qatar residence medical examination at the Medical Commission, the QAR 100 fee, electronic results to the MOI, usual exemption of routine QID renewals from a new medical, and the QID/health-card sequence. Used as secondary corroboration only. |
| S-08 | Employment Work Permit — Documents Required for Residency Visa in Bahrain (2026) (last verified 2026-06) | Wathim (independent practitioner guide; not a government site) | https://www.wathim.com/checklists/residency-visa/bahrain/employment | Bahrain's split between the LMRA work permit and the iGA CPR card, medical fitness completed after arrival, and an indicative 2–4 week processing window. Used as secondary corroboration only. |

**Availability note.** The Qatar Hukoomi service page returned an HTTP 403 maintenance page, the
Bahrain LMRA site and the Kuwait Public Authority for Manpower site could not be fetched, the Qiwa
site rejected the request, and the Oman Ministry of Labour home page returned navigation without
service content. No fact from those unavailable pages is presented as sourced. The Qatar, Bahrain,
Oman and Kuwait document sets and processes in this specification are derived business analysis from
the project's research baseline and general domain knowledge; they are flagged for verification
against the relevant authority before deployment, and the two secondary guides above were used only
to corroborate process sequence and terminology.

### 13.2 Derivation Notes

| Topic | Basis | Note |
|---|---|---|
| UAE work-permit types, validity and fee range | **S** (S-01) | Used to define permit-related document types and the need for establishment classification and fee evidence; the specification does not hard-code the fee schedule. |
| UAE health insurance as a residence prerequisite | **S** (S-02) | Justifies `MEDICAL_INSURANCE` as mandatory for UAE private-sector residence and dependents; the exact policy term and coverage remain configuration. |
| Emirates ID renewal, late fee and no-withholding rule | **S** (S-03) | Informs the Emirates ID document type, re-verification and the prohibition on employer custody of originals. |
| WPS due date and work-permit suspension | **S** (S-04) | Informs the bank/IBAN evidence requirement and the payroll-blocking context; GED does not calculate WPS. |
| Personal-data rights and cross-border transfer | **S** (S-05) | Informs confidentiality, access purpose, data-subject request and cross-border policy fields. |
| Saudi work permit through Qiwa and SAR 100 fee | **S** (S-06) | Informs the Saudi work-permit, Qiwa-contract and fee-evidence requirements. |
| Qatar medical/QID sequence and Bahrain LMRA/CPR split | **S** (S-07, S-08, secondary) | Informs process order and dependent/medical document categories; flagged for official confirmation. |
| UAE, Saudi, Qatar, Bahrain, Oman and Kuwait document sets | **S + D** | The UAE and Saudi sets are anchored in S-01, S-02, S-03, S-06 and the project baseline; the Qatar, Bahrain, Oman and Kuwait sets are derived and require authority verification. |
| Requirement resolution by country, entity, category, role and dependent relationship | **D** | Business analysis; no source prescribes this model. |
| Minimum validity, grace, alert offsets and renewal lead times | **D** | Configuration policy, not statutory constants; defaults are illustrative and must be reviewed. |
| Hijri/Gregorian coexistence and conflict tolerance | **D** | The table-lookup rule and tolerance are a design decision to avoid unauditable astronomical conversion; the conversion authority is an open question. |
| Work eligibility, blocking and override | **D** | Derived from the business need to prevent undocumented work while preserving an evidenced exception path. |
| Compliance score and snapshot | **D** | Management and inspection evidence; the formula is locally defined and has no third-party claim. |
| Retention periods | **D** | Defaults reflect common GCC record-keeping practice but are not legal advice; retention is an open question for Legal Counsel. |
| Masking and access logging | **D** | Business confidentiality design informed by S-05; no technical security mechanism is specified. |
| No GNL posting | **D** | GED owns no accounting event; fees are cost evidence and eligibility is operational. |
| Fee arithmetic examples | **D** | Amounts are illustrative examples used to demonstrate currency scale and refund handling; they are not quoted official fees except where the source range is cited. |

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| GED-FR-001 | Maintain the document type catalog | Must | 3.1 |
| GED-FR-002 | Bind document requirements to populations | Must | 3.1 |
| GED-FR-003 | Activate and effective-date country packs | Must | 3.1 |
| GED-FR-004 | Determine role- and category-conditional documents | Must | 3.1 |
| GED-FR-005 | Register an employee document profile | Must | 3.2 |
| GED-FR-006 | Register dependents and dependent eligibility | Must | 3.2 |
| GED-FR-007 | Generate a per-person document checklist | Must | 3.2 |
| GED-FR-008 | Operate manual master mode | Must | 3.2 |
| GED-FR-009 | Capture document metadata with masked identifier | Must | 3.3 |
| GED-FR-010 | Capture copies and integrity evidence | Must | 3.3 |
| GED-FR-011 | Create a new version and supersede the prior version | Must | 3.3 |
| GED-FR-012 | Detect duplicate and conflicting documents | Must | 3.3 |
| GED-FR-013 | Capture Gregorian and Hijri dates with conversion evidence | Must | 3.4 |
| GED-FR-014 | Calculate validity status and days remaining | Must | 3.4 |
| GED-FR-015 | Test minimum validity for a business action | Must | 3.4 |
| GED-FR-016 | Apply grace periods and post-grace blocking | Must | 3.4 |
| GED-FR-017 | Record verification of a document version | Must | 3.5 |
| GED-FR-018 | Verify attestation and certified translation | Must | 3.5 |
| GED-FR-019 | Reject and rectify a document | Must | 3.5 |
| GED-FR-020 | Schedule expiry alerts at configured offsets | Must | 3.6 |
| GED-FR-021 | Route and escalate unacknowledged alerts | Must | 3.6 |
| GED-FR-022 | Acknowledge or snooze an alert | Must | 3.6 |
| GED-FR-023 | Create a renewal task at the lead time | Must | 3.7 |
| GED-FR-024 | Record a government submission and portal reference | Must | 3.7 |
| GED-FR-025 | Record government fees and receipts | Must | 3.7 |
| GED-FR-026 | Complete a renewal and archive the prior version | Must | 3.7 |
| GED-FR-027 | Manage stalled, cancelled and repeated submissions | Must | 3.7 |
| GED-FR-028 | Determine work eligibility for an employee | Must | 3.8 |
| GED-FR-029 | Enforce or advise blocking at business control points | Must | 3.8 |
| GED-FR-030 | Override a work-eligibility block | Must | 3.8 |
| GED-FR-031 | Publish eligibility changes and the daily block list | Must | 3.8 |
| GED-FR-032 | Classify documents and enforce role-based access | Must | 3.9 |
| GED-FR-033 | Mask identifiers in displays, reports and exports | Must | 3.9 |
| GED-FR-034 | Log access, download, print, export and unmask | Must | 3.9 |
| GED-FR-035 | Handle consent and data-subject requests | Must | 3.9 |
| GED-FR-036 | Apply retention schedules and calculate disposal eligibility | Must | 3.10 |
| GED-FR-037 | Place and release legal holds | Must | 3.10 |
| GED-FR-038 | Dispose of records with evidence | Must | 3.10 |
| GED-FR-039 | Generate an immutable compliance snapshot | Must | 3.11 |
| GED-FR-040 | Produce the statutory inspection pack | Must | 3.11 |
| GED-FR-041 | Synchronise and reconcile with the HRS master | Must | 3.12 |
| GED-FR-042 | Publish document and eligibility events | Must | 3.12 |

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Access purpose** | A coded business reason required when restricted document data is viewed, downloaded, printed, exported, unmasked or shared. |
| **Attestation** | Authentication or legalisation of a document by an issuing authority, chamber of commerce, embassy or foreign ministry, as required by the destination country. |
| **Blocking document** | A document requirement whose failure makes an employee ineligible for one or more configured control points. |
| **Civil ID** | The Kuwaiti identity card issued through the Public Authority for Civil Information; the document type `CIVIL_ID` in the Kuwait pack. |
| **Compliance score** | The percentage of applicable mandatory requirements that are satisfied and verified on an evaluation date, calculated by GED-CALC-006. |
| **Compliance snapshot** | An immutable point-in-time record of a population's requirement set, status counts, score and exceptions for a stated date. |
| **Country pack** | The `CountryDocumentRule` and associated requirement configuration for one jurisdiction and effective period. |
| **CPR** | The Bahraini Central Population Registry card; the document type `CPR` in the Bahrain pack. |
| **Dependent** | A spouse, child, parent or other family member registered against an employee for document administration and eligibility. |
| **Document copy** | A captured page or side of a document version, with a content hash and confidentiality class. |
| **Document record** | The module's record of one document held by one holder; an `EmployeeDocument` or a `DependentDocument`. |
| **Document requirement** | An effective-dated rule making a document type mandatory, conditional or optional for a population. |
| **Document type** | A catalog entry describing a kind of statutory document, its authority, validity convention and evidence requirements. |
| **Document version** | One issued instance of a document; the unit of history and supersession. |
| **Dual-calendar tolerance** | The permitted difference in days between a Hijri-derived Gregorian expiry and the Gregorian expiry printed on the document. |
| **Emirates ID** | The UAE federal identity card issued by ICP; the document type `EMIRATES_ID` in the UAE pack. |
| **Evidence** | A copy, receipt, portal reference, appointment letter, verification note or other recorded proof supporting a business fact. |
| **GED** | GCC Employee Documents, the module specified by this document. |
| **GOSI** | The Saudi General Organization for Social Insurance; the registration document type `GOSI_REGISTRATION`. |
| **Government fee** | An amount paid to a government authority or service provider for a submission, recorded in the currency paid. |
| **Grace period** | A configured number of days after expiry during which a document is `IN_GRACE` and blocking may be deferred. |
| **Hijri date** | A date in the Islamic lunar calendar, expressed as `YYYY-MM-DD` and always paired with a conversion-table version. |
| **Holder** | The employee or dependent to whom a document record belongs. |
| **ILOE** | The UAE Involuntary Loss of Employment scheme; the conditional document type `ILOE` where the employee is covered. |
| **Iqama** | The Saudi residence permit; the document type `IQAMA` in the Saudi pack. |
| **Legal hold** | A directive that suspends disposal of identified records for litigation, investigation, regulatory request or internal audit. |
| **LMRA** | The Bahraini Labour Market Regulatory Authority, which issues the work permit in the Bahrain pack. |
| **Masked number** | The display form of an identifier that reveals only the configured leading and trailing characters. |
| **Minimum validity** | The remaining validity a document must have on a business action date for that action to proceed. |
| **MoHRE** | The UAE Ministry of Human Resources and Emiratisation, issuer of the work permit and WPS policy owner. |
| **Muqeem** | The Saudi residency and permit services platform referenced for exit/re-entry evidence. |
| **Mudad** | The Saudi wage-protection platform referenced for bank/IBAN evidence. |
| **Override** | An authorized, evidenced and time-limited permission to work despite a failed blocking requirement. |
| **Portal reference** | The identifier issued by a government portal or authority for a submission, appointment or decision. |
| **PRO** | Government Relations Officer; the role that performs government submissions and obtains portal evidence. |
| **QID** | The Qatar identity/residence permit card; the document type `QID` in the Qatar pack. |
| **Qiwa** | The Saudi labour platform used for work permits and contract registration. |
| **Renewal submission** | The evidence of one government submission, including channel, reference, appointment, receipt and status. |
| **Renewal task** | The owned workflow that takes an expiring or expired document through preparation and submission to capture and verification of the renewed version. |
| **Requirement set** | The resolved list of document requirements applicable to one person on one evaluation date. |
| **Resident card** | The Omani residence identity card issued through the Royal Oman Police; `RESIDENT_CARD` in the Oman pack. |
| **Retention schedule** | The policy that states how long a document category is kept, from which trigger, and with what disposition method and legal basis. |
| **ROP** | The Royal Oman Police, which issues the resident card and employment visa in the Oman pack. |
| **Work eligibility** | The module's decision for one employee on one date: `CLEAR`, `AT_RISK`, `BLOCKED` or `OVERRIDDEN`. |
| **WPS** | The UAE Wage Protection System, which links salary payment to bank account evidence and establishment compliance. |

## Appendix C. Standalone Build Checklist

A team implementing GED with no other module specification must be able to build and accept the
module using this file plus the test doubles listed below.

| # | Build item | Provided in this specification | Acceptance evidence |
|---|---|---|---|
| 1 | Domain model and invariants | §2.1–§2.5 | Every owned entity has fields, types, invariants and a lifecycle; every invariant is testable. |
| 2 | External entity views | §2.2 | Five local views with owner, freshness and fallback; no peer specification required. |
| 3 | Requirement resolution | GED-ALG-001, GED-FR-002, GED-FR-004 | A UAE expatriate driver resolves nine requirements; a national resolves the correct subset. |
| 4 | Dual-calendar expiry | GED-CALC-002 to GED-CALC-005, GED-FR-013 to GED-FR-016 | Gregorian/Hijri examples produce the stated dates; a conflict above tolerance raises GED-E-011. |
| 5 | Capture and versioning | GED-ALG-006, GED-FR-009 to GED-FR-012 | A renewed passport creates version 2, supersedes version 1, and preserves both. |
| 6 | Alerts and escalation | GED-ALG-003, GED-FR-020 to GED-FR-022 | Six pre-expiry alerts appear on the stated dates; escalation occurs on days 3 and 7. |
| 7 | Renewal workflow | GED-ALG-004, GED-FR-023 to GED-FR-027 | A task created 2027-01-01 completes after a verified version 2 and closes the alerts. |
| 8 | Eligibility and blocking | GED-ALG-005, GED-FR-028 to GED-FR-031 | A score of 87.50 with one expired HARD document produces `BLOCKED`; an override produces `OVERRIDDEN` and re-blocks on expiry. |
| 9 | HRS interface and stub | EXT-GED-HRS-01, §7.8 CTS-GED-001 to CTS-GED-003 | The fixture creates one employee and two dependents; an unknown identifier raises `EXT-GED-HRS-101`. |
| 10 | PYR interface and stub | EXT-GED-PYR-01, §7.8 CTS-GED-004 to CTS-GED-006 | A block list is accepted once, replayed idempotently, and rejected atomically when one employee is unknown. |
| 11 | CSB and government stubs | EXT-GED-CSB-01, EXT-GED-GOV-01, §7.8 CTS-GED-007 to CTS-GED-012 | Manual bank-letter and manual submission modes complete without the peers. |
| 12 | Reports | §8, GED-RPT-001 to GED-RPT-017 | Each report has a grain, parameters, columns, totals and reconciliation statement; counts reconcile to the records. |
| 13 | Controls and retention | §9.1–§9.5, GED-ALG-009 | Capture and verify are segregated; a legal hold blocks disposal; a disposal certificate records 25 records. |
| 14 | Configuration | §10, GED-CFG-001 to GED-CFG-027 | Each parameter has a default, allowed values, scope, effect and effective timing. |
| 15 | Errors and edge cases | §4.4, §11 | Every error has a business message and recovery; the 18 edge cases are handled. |
| 16 | Event contract | §7.4, §7.5 | Eight published events and three consumed events have payloads, keys and duplicate behavior. |
| 17 | No GNL posting | §7.6 | The build produces no journal, account purpose, debit/credit or posting date; the fee extract is a report only. |
| 18 | No normative cross-specification reference | Whole document | A reader with only this file can answer the five self-containment questions in the standard's review test. |
| 19 | Source and IP discipline | §13 | Six official and two secondary sources are recorded with URLs and access dates; no source code or schema document was used. |

*End of GCC Employee Documents functional specification.*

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

**Global data in this module:** document-type definitions may be global; employee/dependent documents, requirements, renewals, and snapshots are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| EmployeeDocument | `(tenant_id, employee_id, document_type_code, document_number, version)` |
| DocumentRequirement | `(tenant_id, country_code, employee_category, document_type_code, effective_from)` |
| RenewalTask | `(tenant_id, employee_document_id, task_number)` |
| Dependent | `(tenant_id, employee_id, dependent_id)` |
| ComplianceSnapshot | `(tenant_id, employee_id, as_of_date)` |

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

