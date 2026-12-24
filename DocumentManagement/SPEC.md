---
module_id: DOC
module_name: Document Management
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL, ACP, ACR]
  optional: [HRS, GED]
provides_to: [GNL, ACP, ACR, SAL, PUR, INV, EXP, PRJ, HLP, CRM, SUB, HRS, GED]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Document Management — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial specification of the Document Management module (DOC): document types and templates, capture and metadata, folders and collections, versions and check-in/check-out, links to business objects, access and confidentiality, external sharing, e-signature evidence, retention, legal hold, disposal, import/export, search descriptors, and audit. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Document Management module (DOC) is the general document platform of the ERP. It registers,
classifies, versions, files, links, shares, retains, and disposes of business documents, and it
preserves the evidence that proves who did what to each document and when. A document is any
business record that is not owned by a more specific module: contracts and agreements, policies,
correspondence, certificates, meeting minutes, declarations, purchase and sales evidence, project
deliverables, helpdesk attachments, and the evidence attached to a financial posting.

DOC answers five operational questions for every business document: *what is it, which business
object does it belong to, which version is authoritative, who may see or change it, and how long
must it be kept before it may be disposed of?* It provides one controlled place for documents that
would otherwise be scattered across modules, mailboxes, and shared drives.

DOC is a **records, evidence, and access-control** module. It owns document metadata, content
evidence, versions, folders, collections, object links, access rules, retention schedules, legal
holds, disposition cases, disposal certificates, signature evidence, and audit. It does not own the
business transactions it documents, the employee/dependent statutory-document lifecycle, the
accounting entries that cite it, or the external signature provider that performs a signature
ceremony.

**Boundary with GED.** The GCC Employee Documents module (GED) remains the employee and dependent
statutory-document module. GED owns the statutory document catalog, requirement rules, expiry and
renewal lifecycle, verification, work eligibility, and the disposal of employee documents. DOC is the
general document platform and does not duplicate that lifecycle. DOC may hold a reference link to a
GED document for cross-reference and evidence context, but it never becomes the authoritative
register, never creates versions of a GED document, never changes its expiry or verification status,
and never disposes of it.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Every controlled document is discoverable | Every active document has a type, title, owner, classification, folder, and at least one content version. |
| The authoritative version is unambiguous | Every active document has exactly one designated current version; prior versions are retained and identifiable. |
| Documents are connected to the business | Every evidence document has at least one role-qualified link to the object it supports. |
| Confidentiality is enforced | A document is visible only to actors whose clearance and grant permit its classification; every restricted access is audited. |
| Revision is controlled | Concurrent editing is prevented by exclusive check-out; a new version names its base version and change class. |
| External sharing is accountable | Every external share has a recipient, purpose, approval where required, expiry, download limit, and revocation record. |
| Signatures are evidenced | Every completed signature request has per-signer evidence bound to the exact signed version hash. |
| Retention is defensible | Every record-governed document has a retention schedule, end date, and disposition decision; a legal hold always prevails. |
| Disposal is provable | Every disposal has an eligibility check, an approval, a certificate, and an audit trail; content is destroyed and evidence metadata is retained. |
| The module stands alone | Documents can be registered, versioned, linked, retained, and disposed of without GNL, ACP, ACR, HRS, or GED; degraded modes are visible. |

### 1.3 In Scope

1. **Document types and metadata.** An effective-dated type catalog with default classification,
   retention class, required metadata, numbering, and template references.
2. **Document templates.** Approved templates with merge fields, a data snapshot at generation, and
   template-version provenance.
3. **Document capture and registration.** Registration of a document with its type, title, owner,
   legal entity, classification, metadata, folder, and content evidence.
4. **Content evidence and provenance.** A content hash, source, receipt date, and origin reference for
   each version, so integrity and provenance can be proven.
5. **Folders and collections.** A controlled folder hierarchy for filing and curated collections that
   group documents without changing their filing location.
6. **Versions and check-in/check-out.** Major and minor versions, exclusive check-out, check-in,
   cancellation, current-version designation, and restore-as-new-version.
7. **Links to business objects.** Role-qualified links to objects owned by any ERP module, including
   evidence links from GNL, ACP, and ACR and employee references from HRS.
8. **Access control and confidentiality.** Classification levels, clearances, folder inheritance,
   explicit allow and deny entries, access review, and access evidence.
9. **External sharing.** Time-limited, purpose-bound sharing with external recipients, approval,
   download limits, revocation, and a share register.
10. **E-signature evidence.** Signature requests, signer order, ceremony references, per-signer
    evidence, verification, and invalidation when the signed content changes.
11. **Retention schedules.** Effective-dated schedules by jurisdiction and document category, with a
    trigger event, retention period, and disposition action.
12. **Legal hold.** Hold placement by document, type, folder, collection, or object link; suspension of
    disposal; release with legal approval; hold register.
13. **Disposition and disposal.** Eligibility, review, approval, execution, certificate, and retained
    evidence metadata.
14. **Import and export.** Manifest-driven batch import and export with item counts, hashes,
    duplicate handling, approval, and reconciliation.
15. **Search descriptors and index metadata.** A documented descriptor set, permission-aware search,
    index status, and index freshness monitoring.
16. **Audit.** Append-only evidence of registration, version, access, classification, share, link,
    hold, retention, import/export, and disposal actions.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Employee and dependent statutory documents, their expiry, renewal, verification, and work eligibility | Owned by GED. DOC may reference a GED document by link but never duplicates its lifecycle. |
| The employee master, contracts of employment, and employee records maintained by HRS | Owned by HRS. DOC may file a general workforce policy document, but employee statutory records stay in GED. |
| Accounting entries, journal preparation, posting, period close, and account determination | Owned by GNL. DOC posts nothing and defines no account. |
| Supplier and customer invoice calculation, tax determination, and settlement | Owned by ACP, ACR, and the tax modules. DOC stores evidence only. |
| Stock quantities, valuation, payroll calculation, and tax calculation | Not DOC capabilities. DOC calculates no stock, pay, or tax. |
| Signature cryptography, certificate issuance, identity proofing, and trust-service accreditation | Performed by the external signature provider. DOC records the business evidence and verification result. |
| Physical records custody, archive rooms, and courier logistics | Physical operations. DOC records the existence and location reference of a physical original. |
| Content editing, office-document authoring, and image manipulation | Out of scope. DOC controls versions of content produced elsewhere. |
| Storage topology, encryption, authentication mechanism, database schema, API protocol, and user-interface design | Project-wide exclusion. Only business metadata, rules, and evidence are specified. |
| Legal advice on retention, privilege, or data protection | External. DOC records the configured rule, legal basis, and approvals. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Records Manager** | Owns retention schedules, disposition policy, disposal execution, and the records register. |
| **Document Controller** | Registers documents, maintains types and templates, controls folders and collections, and monitors metadata quality. |
| **Document Owner** | A named business role accountable for a document's content, classification, access grants, and review. |
| **Author or Contributor** | Creates versions, checks documents in and out, and proposes classification or filing changes. |
| **Business Approver** | Approves a controlled revision, a reclassification, or an external share within the approval matrix. |
| **Compliance Officer** | Reviews classification, access, sharing, and retention exceptions; owns the access review. |
| **Legal Counsel** | Places and releases legal holds, approves disposal where litigation or investigation is possible, and confirms privilege flags. |
| **Data Protection Officer** | Reviews personal-data flags, external sharing of personal data, retention conflicts, and data-subject requests. |
| **Internal Auditor** | Reads documents, links, access evidence, holds, and disposal certificates without changing them. |
| **External Recipient** | Views or downloads a shared document under the terms of a share; never edits or re-shares it. |
| **Signature Provider** (external actor) | Performs the signature ceremony and returns signer evidence, certificate references, and timestamps. |
| **Business Object Owner** | The role in GNL, ACP, ACR, SAL, PUR, INV, EXP, PRJ, HLP, CRM, SUB, or HRS that owns the object a document is linked to. |

Actors are roles, not individuals. One person may hold more than one role only where §9.1 permits.

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **DOC** | The Document Management module. |
| **Document** | A business record registered in DOC with metadata, one or more versions, a classification, and a lifecycle. |
| **Document type** | An effective-dated catalog entry that defines the metadata, default classification, retention class, numbering, and template for a kind of document. |
| **Document version** | One content state of a document, identified by a version label and a content hash, immutable once current. |
| **Content evidence** | The content hash, size, format, source, and receipt time that prove which content a version holds. |
| **Current version** | The single version of a document that is authoritative for business use at a point in time. |
| **Check-out** | An exclusive, time-limited reservation that allows one actor to produce the next version of a document. |
| **Check-in** | The act of returning a checked-out document as a new version with content evidence. |
| **Folder** | A node in the controlled filing hierarchy; it carries a classification floor and access inheritance. |
| **Collection** | A curated group of documents assembled for a purpose, without changing their folder or access. |
| **Classification** | One of `PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, or `RESTRICTED`, determining the clearance required to access a document. |
| **Clearance** | The maximum classification an actor may access, granted by role or by explicit approval. |
| **Access control entry** | An allow or deny grant of a permission to an actor on a document or folder. |
| **Object link** | A role-qualified association between a document and a business object owned by another module. |
| **External share** | A time-limited, purpose-bound grant of view or download access to a named external recipient. |
| **Signature request** | A request to obtain one or more signatures on a pinned document version. |
| **Signature evidence** | The recorded signer, signed content hash, certificate reference, timestamp reference, and verification result for one signature. |
| **Retention schedule** | The policy that states the trigger event, retention period, disposition action, jurisdiction, and legal basis for a document category. |
| **Retention end date** | The last date on which a document must be retained under its schedule. |
| **Legal hold** | A directive that suspends disposal of identified documents for litigation, investigation, audit, or a regulatory request. |
| **Disposition case** | A review object that proposes and records the approval, rejection, or execution of a disposal action. |
| **Disposal** | The destruction of document content and the retention of metadata, audit evidence, and a disposal certificate. |
| **Search descriptor** | A metadata attribute that is eligible for search, filtering, or ranking, with a stated source and freshness. |
| **Index status** | The searchability state of a document: pending, indexed, excluded, or stale. |
| **Evidence package** | An export bundle that contains documents, metadata, a manifest, and hashes for audit or legal use. |
| **Degraded mode** | A visible manual mode used when a peer module or external provider is absent. |

---

## 2. Domain Model

### 2.1 Owned Entities

DOC owns document types, templates, documents, versions, folders, collections, object links, access
control entries, retention schedules, legal holds, external shares, signature requests, signature
evidence, disposition cases, disposal certificates, audit entries, and transfer batches. It does not
own the business objects it links to, the transactions it evidences, or the employee/dependent
statutory documents owned by GED.

**Tenancy and exact decimals.** Every tenant-scoped entity carries an immutable `tenant_id` (UUID)
as the leading component of its primary key, every natural unique key, every composite foreign key,
and every tenant-scoped index. Every monetary, rate, percentage, quantity, and size value is an
exact decimal equivalent to Java `BigDecimal`, stored as PostgreSQL `NUMERIC`; binary floating point
is not used. *(Shared definition, locally restated.)* The JSON notation is logical, not a database
schema; implementations may store the data differently while preserving the business content,
invariants, and history.

#### 2.1.1 DocumentType

```json
{
  "name": "DocumentType",
  "description": "An effective-dated catalog entry for a kind of document, with its metadata, classification, retention, numbering, and template defaults.",
  "identity": ["tenant_id", "document_type_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_type_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(40)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "description", "type": "string(500)", "required": false},
    {"name": "default_classification", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "retention_schedule_id", "type": "ref(RetentionSchedule)", "required": false},
    {"name": "required_metadata", "type": "array(string(60))", "required": true, "min_items": 1},
    {"name": "numbering_pattern", "type": "string(60)", "required": true},
    {"name": "version_scheme", "type": "enum(MAJOR_MINOR|SEQUENTIAL)", "required": true},
    {"name": "major_on_approval", "type": "bool", "required": true},
    {"name": "template_id", "type": "ref(DocumentTemplate)", "required": false},
    {"name": "status", "type": "enum(ACTIVE|DEPRECATED|RETIRED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "code is unique within the tenant among overlapping effective periods",
    "effective_to is empty or later than effective_from",
    "a RETIRED type is not used for a new document",
    "an ACTIVE type that is record-governed has a retention schedule",
    "required_metadata names are unique within the type"
  ],
  "lifecycle": "DOC-SM-001"
}
```

#### 2.1.2 DocumentTemplate

```json
{
  "name": "DocumentTemplate",
  "description": "An approved template with merge fields, content hash, and effective period used to generate controlled documents.",
  "identity": ["tenant_id", "template_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "template_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_type_id", "type": "ref(DocumentType)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "version_label", "type": "string(20)", "required": true},
    {"name": "merge_fields", "type": "array(string(60))", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(DRAFT|APPROVED|RETIRED)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "an APPROVED template has an approver and an approval time",
    "version_label is unique per document type",
    "merge_fields names are unique within the template",
    "content is immutable after approval; a change creates a new template version",
    "a RETIRED template generates no new document"
  ]
}
```

#### 2.1.3 Document

```json
{
  "name": "Document",
  "description": "A controlled business document with type, owner, classification, filing, retention, and one current version.",
  "identity": ["tenant_id", "document_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(40)", "required": true, "immutable": true},
    {"name": "title", "type": "string(200)", "required": true},
    {"name": "document_type_id", "type": "ref(DocumentType)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "owner_actor_id", "type": "string(80)", "required": true},
    {"name": "classification", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "sensitivity_flags", "type": "array(enum(PERSONAL_DATA|LEGAL_PRIVILEGE|COMMERCIAL_SECRET))", "required": true},
    {"name": "folder_id", "type": "ref(Folder)", "required": true},
    {"name": "current_version_id", "type": "ref(DocumentVersion)", "required": false},
    {"name": "retention_schedule_id", "type": "ref(RetentionSchedule)", "required": false},
    {"name": "retention_trigger_event", "type": "string(40)", "required": false},
    {"name": "retention_trigger_date", "type": "date", "required": false},
    {"name": "retention_end_date", "type": "date", "required": false},
    {"name": "legal_hold_flag", "type": "bool", "required": true},
    {"name": "status", "type": "enum(REGISTERED|ACTIVE|ARCHIVED|PENDING_DISPOSAL|DISPOSED|CANCELLED)", "required": true},
    {"name": "index_status", "type": "enum(PENDING|INDEXED|EXCLUDED|STALE)", "required": true},
    {"name": "created_by", "type": "string(80)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "document_number is unique within tenant and legal entity",
    "an ACTIVE document has exactly one designated current version, whose status is CURRENT or CHECKED_OUT",
    "classification is at least as restrictive as the folder classification floor",
    "retention_end_date is empty or not earlier than retention_trigger_date",
    "a DISPOSED document has no content version and retains its metadata",
    "a CANCELLED document has no current version"
  ],
  "lifecycle": "DOC-SM-002"
}
```

#### 2.1.4 DocumentVersion

```json
{
  "name": "DocumentVersion",
  "description": "One content state of a document, with content evidence, version label, source, and check-out lock; immutable once current.",
  "identity": ["tenant_id", "version_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "ref(Document)", "required": true},
    {"name": "version_label", "type": "string(20)", "required": true},
    {"name": "major", "type": "int", "required": true},
    {"name": "minor", "type": "int", "required": true},
    {"name": "content_ref", "type": "string(120)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "content_size_bytes", "type": "bigint", "required": true},
    {"name": "content_format", "type": "string(40)", "required": true},
    {"name": "source", "type": "enum(UPLOAD|TEMPLATE|IMPORT|SCAN|CHECKIN|EXTERNAL)", "required": true},
    {"name": "change_class", "type": "enum(INITIAL|EDITORIAL|SUBSTANTIVE)", "required": true},
    {"name": "base_version_id", "type": "ref(DocumentVersion)", "required": false},
    {"name": "status", "type": "enum(DRAFT|CHECKED_OUT|CURRENT|SUPERSEDED|WITHDRAWN)", "required": true},
    {"name": "checked_out_by", "type": "string(80)", "required": false},
    {"name": "checked_out_at", "type": "datetime", "required": false},
    {"name": "check_out_expires_at", "type": "datetime", "required": false},
    {"name": "created_by", "type": "string(80)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "version_label is unique within the document",
    "content_hash is a 64-character hexadecimal digest of the stored content",
    "exactly one version is designated current (CURRENT or CHECKED_OUT) per active document",
    "a CURRENT or SUPERSEDED version is immutable",
    "a CHECKED_OUT version has an owner and an expiry",
    "a new version names its base version unless it is the initial version"
  ],
  "lifecycle": "DOC-SM-003"
}
```

#### 2.1.5 Folder

```json
{
  "name": "Folder",
  "description": "A node in the controlled filing hierarchy with a classification floor and access inheritance.",
  "identity": ["tenant_id", "folder_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "folder_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(60)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "parent_folder_id", "type": "ref(Folder)", "required": false},
    {"name": "path", "type": "string(500)", "required": true},
    {"name": "classification_floor", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "default_retention_schedule_id", "type": "ref(RetentionSchedule)", "required": false},
    {"name": "owner_actor_id", "type": "string(80)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|ARCHIVED)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "code and path are unique within the tenant",
    "a folder is not its own ancestor",
    "the folder depth does not exceed the configured maximum",
    "a child folder has a classification floor at least as restrictive as its parent"
  ],
  "lifecycle": "DOC-SM-004"
}
```

#### 2.1.6 Collection

```json
{
  "name": "Collection",
  "description": "A curated or rule-based grouping of documents for a business purpose; it grants no access and changes no filing location.",
  "identity": ["tenant_id", "collection_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "collection_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "purpose", "type": "string(300)", "required": true},
    {"name": "owner_actor_id", "type": "string(80)", "required": true},
    {"name": "membership_mode", "type": "enum(CURATED|RULE_BASED)", "required": true},
    {"name": "criteria_description", "type": "string(500)", "required": false},
    {"name": "document_ids", "type": "array(uuid)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|ARCHIVED)", "required": true},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "code is unique within the tenant",
    "collection membership never grants access to a document",
    "a RULE_BASED collection has reproducible criteria",
    "an ARCHIVED collection is read-only"
  ]
}
```

#### 2.1.7 ObjectLink

```json
{
  "name": "ObjectLink",
  "description": "A role-qualified association between a document and a business object owned by another module.",
  "identity": ["tenant_id", "link_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "link_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "ref(Document)", "required": true},
    {"name": "object_type", "type": "string(60)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "link_role", "type": "enum(EVIDENCE|CONTRACT|REFERENCE|APPROVAL|CORRESPONDENCE|CERTIFICATE|OTHER)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "linked_by", "type": "string(80)", "required": true},
    {"name": "linked_at", "type": "datetime", "required": true},
    {"name": "source_event_id", "type": "string(120)", "required": false},
    {"name": "status", "type": "enum(ACTIVE|REMOVED)", "required": true},
    {"name": "removed_by", "type": "string(80)", "required": false},
    {"name": "removed_at", "type": "datetime", "required": false},
    {"name": "removal_reason", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "one ACTIVE link exists per document, object, and role",
    "a link never transfers ownership of the document or the object",
    "removal is logical and keeps the prior link for audit",
    "the object type and identifier are recorded as supplied by the owning module"
  ]
}
```

#### 2.1.8 AccessControlEntry

```json
{
  "name": "AccessControlEntry",
  "description": "An allow or deny grant of one permission to one actor on a document or folder.",
  "identity": ["tenant_id", "ace_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ace_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "scope_type", "type": "enum(DOCUMENT|FOLDER)", "required": true},
    {"name": "scope_id", "type": "uuid", "required": true},
    {"name": "actor_type", "type": "enum(ROLE|USER|GROUP|EXTERNAL)", "required": true},
    {"name": "actor_ref", "type": "string(80)", "required": true},
    {"name": "permission", "type": "enum(READ|DOWNLOAD|COMMENT|EDIT|MANAGE|SHARE)", "required": true},
    {"name": "effect", "type": "enum(ALLOW|DENY)", "required": true},
    {"name": "inherited", "type": "bool", "required": true},
    {"name": "inherited_from_scope_id", "type": "uuid", "required": false},
    {"name": "valid_from", "type": "datetime", "required": true},
    {"name": "valid_until", "type": "datetime", "required": false},
    {"name": "granted_by", "type": "string(80)", "required": true},
    {"name": "reason", "type": "string(200)", "required": true}
  ],
  "invariants": [
    "one active entry exists per scope, actor, and permission",
    "a DENY entry overrides any ALLOW entry for the same permission",
    "an entry outside its validity window has no effect",
    "an inherited entry cites the ancestor scope in inherited_from_scope_id"
  ]
}
```

#### 2.1.9 RetentionSchedule

```json
{
  "name": "RetentionSchedule",
  "description": "An effective-dated retention rule with trigger event, retention period, disposition action, jurisdiction, and legal basis.",
  "identity": ["tenant_id", "schedule_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "schedule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "jurisdiction", "type": "string(2)", "required": true},
    {"name": "document_category", "type": "string(60)", "required": true},
    {"name": "trigger_event", "type": "enum(CREATION|VERSION_SUPERSEDED|CONTRACT_END|OBJECT_CLOSED|FISCAL_YEAR_END|SIGNATURE_COMPLETED|EMPLOYMENT_END)", "required": true},
    {"name": "retention_years", "type": "int", "required": true},
    {"name": "retention_months", "type": "int", "required": true},
    {"name": "disposition_action", "type": "enum(DESTROY|ARCHIVE|REVIEW|TRANSFER)", "required": true},
    {"name": "legal_basis", "type": "string(300)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|SUPERSEDED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "code is unique within the tenant and effective period",
    "retention_years multiplied by 12 plus retention_months is greater than zero",
    "an ACTIVE schedule has a jurisdiction and a legal basis",
    "effective_to is empty or later than effective_from",
    "a superseded schedule remains readable for historical documents"
  ]
}
```

#### 2.1.10 LegalHold

```json
{
  "name": "LegalHold",
  "description": "A directive that suspends disposal of documents in a stated scope until it is formally released.",
  "identity": ["tenant_id", "hold_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "hold_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "hold_number", "type": "string(40)", "required": true},
    {"name": "matter_reference", "type": "string(120)", "required": true},
    {"name": "scope_type", "type": "enum(DOCUMENT|DOCUMENT_TYPE|FOLDER|COLLECTION|OBJECT_LINK)", "required": true},
    {"name": "scope_value", "type": "string(120)", "required": true},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "authority", "type": "string(200)", "required": true},
    {"name": "placed_by", "type": "string(80)", "required": true},
    {"name": "placed_at", "type": "datetime", "required": true},
    {"name": "status", "type": "enum(ACTIVE|RELEASED)", "required": true},
    {"name": "legal_approval_ref", "type": "string(120)", "required": false},
    {"name": "released_by", "type": "string(80)", "required": false},
    {"name": "released_at", "type": "datetime", "required": false},
    {"name": "release_reason", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "hold_number is unique within the tenant",
    "an ACTIVE hold blocks disposal for every document in its scope",
    "a hold remains in force after the retention end date until released",
    "release requires Legal Counsel approval and a reason",
    "a hold is never deleted"
  ]
}
```

#### 2.1.11 ExternalShare

```json
{
  "name": "ExternalShare",
  "description": "A time-limited, purpose-bound grant of access to a pinned document version for a named external recipient.",
  "identity": ["tenant_id", "share_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "share_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "share_reference", "type": "string(60)", "required": true},
    {"name": "document_id", "type": "ref(Document)", "required": true},
    {"name": "version_id", "type": "ref(DocumentVersion)", "required": true},
    {"name": "recipient_name", "type": "string(120)", "required": true},
    {"name": "recipient_organization", "type": "string(120)", "required": true},
    {"name": "recipient_contact", "type": "string(160)", "required": true},
    {"name": "purpose", "type": "string(300)", "required": true},
    {"name": "classification_at_share", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)", "required": true},
    {"name": "status", "type": "enum(PENDING_APPROVAL|ACTIVE|EXPIRED|REVOKED|DENIED)", "required": true},
    {"name": "valid_from", "type": "datetime", "required": true},
    {"name": "valid_until", "type": "datetime", "required": true},
    {"name": "max_downloads", "type": "int", "required": true},
    {"name": "download_count", "type": "int", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "revoked_by", "type": "string(80)", "required": false},
    {"name": "revoke_reason", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "share_reference is unique within the tenant",
    "the shared version is pinned at creation",
    "a RESTRICTED document requires business approval before the share becomes ACTIVE",
    "valid_until does not exceed the configured maximum share duration",
    "download_count never exceeds max_downloads",
    "an EXPIRED or REVOKED share grants no access"
  ],
  "lifecycle": "DOC-SM-006"
}
```

#### 2.1.12 SignatureRequest

```json
{
  "name": "SignatureRequest",
  "description": "A request to obtain one or more signatures on a pinned document version, with signer order and status.",
  "identity": ["tenant_id", "request_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "ref(Document)", "required": true},
    {"name": "version_id", "type": "ref(DocumentVersion)", "required": true},
    {"name": "signers", "type": "array(object)", "required": true, "min_items": 1},
    {"name": "signing_mode", "type": "enum(PARALLEL|SEQUENTIAL)", "required": true},
    {"name": "status", "type": "enum(DRAFT|SENT|PARTIALLY_SIGNED|COMPLETED|INVALIDATED|DECLINED|EXPIRED|CANCELLED)", "required": true},
    {"name": "requested_by", "type": "string(80)", "required": true},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "due_at", "type": "datetime", "required": false},
    {"name": "provider_ref", "type": "string(120)", "required": false},
    {"name": "completed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "each signer has a name, role, order, and contact reference",
    "the signed version is pinned and does not change during the request",
    "COMPLETED requires VALID evidence for every required signer",
    "an INVALIDATED request has at least one INVALID evidence record",
    "a CANCELLED request accepts no new evidence",
    "a DECLINED or EXPIRED request does not produce a completed signature"
  ],
  "lifecycle": "DOC-SM-007"
}
```

#### 2.1.13 SignatureEvidence

```json
{
  "name": "SignatureEvidence",
  "description": "The recorded evidence of one signer's signature on one pinned document version, with verification result.",
  "identity": ["tenant_id", "evidence_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "evidence_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_id", "type": "ref(SignatureRequest)", "required": true},
    {"name": "signer_ref", "type": "string(80)", "required": true},
    {"name": "signer_role", "type": "string(80)", "required": true},
    {"name": "signed_at", "type": "datetime", "required": true},
    {"name": "version_id", "type": "ref(DocumentVersion)", "required": true},
    {"name": "signed_content_hash", "type": "string(64)", "required": true},
    {"name": "certificate_ref", "type": "string(200)", "required": true},
    {"name": "timestamp_ref", "type": "string(200)", "required": false},
    {"name": "provider_ref", "type": "string(120)", "required": false},
    {"name": "verification_status", "type": "enum(PENDING|VALID|INVALID|UNVERIFIED)", "required": true},
    {"name": "verification_method", "type": "string(80)", "required": true},
    {"name": "verified_by", "type": "string(80)", "required": false},
    {"name": "verified_at", "type": "datetime", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "signed_content_hash equals the version content hash at the signing time",
    "evidence is immutable after it is recorded",
    "INVALID evidence cannot complete a signature request",
    "evidence_hash covers the signer, version, signed hash, certificate reference, and signed time"
  ]
}
```

#### 2.1.14 DispositionCase

```json
{
  "name": "DispositionCase",
  "description": "A review and decision record for the disposal of one eligible document.",
  "identity": ["tenant_id", "case_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "ref(Document)", "required": true},
    {"name": "retention_schedule_id", "type": "ref(RetentionSchedule)", "required": true},
    {"name": "eligibility_date", "type": "date", "required": true},
    {"name": "proposed_action", "type": "enum(DESTROY|ARCHIVE|TRANSFER)", "required": true},
    {"name": "status", "type": "enum(OPEN|UNDER_REVIEW|SUSPENDED|APPROVED|REJECTED|EXECUTED|CANCELLED)", "required": true},
    {"name": "reviewer", "type": "string(80)", "required": false},
    {"name": "approver", "type": "string(80)", "required": false},
    {"name": "decision_reason", "type": "string(300)", "required": false},
    {"name": "hold_check_at", "type": "datetime", "required": false},
    {"name": "executed_at", "type": "datetime", "required": false},
    {"name": "certificate_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "APPROVED requires no active legal hold and an eligibility date not later than the approval date",
    "EXECUTED has an execution time and a disposal certificate",
    "REJECTED or CANCELLED leaves the document in place",
    "a SUSPENDED case resumes only after its holds are released",
    "one open case exists per document at a time"
  ],
  "lifecycle": "DOC-SM-005"
}
```

#### 2.1.15 DisposalCertificate

```json
{
  "name": "DisposalCertificate",
  "description": "The immutable evidence that an approved disposal was executed for one document, with method, approver, and hashes.",
  "identity": ["tenant_id", "certificate_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "certificate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "case_id", "type": "ref(DispositionCase)", "required": true},
    {"name": "document_id", "type": "ref(Document)", "required": true},
    {"name": "method", "type": "enum(DESTROY|ARCHIVE|TRANSFER)", "required": true},
    {"name": "executed_at", "type": "datetime", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": true},
    {"name": "manifest_hash", "type": "string(64)", "required": true},
    {"name": "certificate_hash", "type": "string(64)", "required": true},
    {"name": "retained_evidence", "type": "array(string(60))", "required": true},
    {"name": "issued_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "exactly one certificate is issued per executed disposition case",
    "certificate_hash covers the case, document, method, executed time, and approver",
    "the certificate never contains the destroyed document content",
    "the certificate is retained for its configured evidence period and is never deleted"
  ]
}
```

#### 2.1.16 AuditEntry

```json
{
  "name": "AuditEntry",
  "description": "An append-only record of a document, access, link, hold, retention, import/export, or disposal event.",
  "identity": ["tenant_id", "audit_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "audit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "occurred_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "actor_id", "type": "string(80)", "required": true},
    {"name": "actor_role", "type": "string(80)", "required": true},
    {"name": "action", "type": "enum(VIEW|DOWNLOAD|PRINT|REGISTER|VERSION|CHECKOUT|CHECKIN|CLASSIFY|SHARE|REVOKE|LINK|UNLINK|HOLD|RELEASE|SIGNATURE|DISPOSE|IMPORT|EXPORT|ACCESS_CHANGE|CONFIG_CHANGE)", "required": true},
    {"name": "object_type", "type": "string(60)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "document_id", "type": "ref(Document)", "required": false},
    {"name": "before_summary", "type": "string(500)", "required": false},
    {"name": "after_summary", "type": "string(500)", "required": false},
    {"name": "reason", "type": "string(200)", "required": false},
    {"name": "source", "type": "string(60)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "an audit entry is never updated or deleted before its retention period ends",
    "every CONFIDENTIAL or RESTRICTED view and download creates an entry",
    "the evidence_hash covers the actor, action, object, time, and state summaries"
  ]
}
```

#### 2.1.17 TransferBatch

```json
{
  "name": "TransferBatch",
  "description": "A manifest-driven import or export batch with control totals, item counts, and reconciliation status.",
  "identity": ["tenant_id", "batch_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "batch_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "direction", "type": "enum(IMPORT|EXPORT)", "required": true},
    {"name": "manifest_hash", "type": "string(64)", "required": true},
    {"name": "item_count", "type": "int", "required": true},
    {"name": "success_count", "type": "int", "required": true},
    {"name": "error_count", "type": "int", "required": true},
    {"name": "status", "type": "enum(OPEN|VALIDATED|APPLIED|FAILED|CANCELLED)", "required": true},
    {"name": "source_system", "type": "string(120)", "required": false},
    {"name": "requested_by", "type": "string(80)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "completed_at", "type": "datetime", "required": false},
    {"name": "package_ref", "type": "string(120)", "required": false},
    {"name": "error_summary", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "item_count equals success_count plus error_count when the batch is completed",
    "an APPLIED import reconciles to its manifest hash and item count",
    "a replay of the same manifest is idempotent",
    "an export of a RESTRICTED document has an approver"
  ]
}
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by DOC | Freshness | Fallback |
|---|---|---|---|---|
| Business object | The module that owns the object (GNL, ACP, ACR, SAL, PUR, INV, EXP, PRJ, HLP, CRM, SUB, HRS) | object type, object identifier, legal entity, object number, status, closed date | At link creation and on change event | Manual object reference entered by the document controller |
| Employee reference | HRS | employee identifier, legal entity, status, manager | Daily or on change | Manual employee reference with evidence |
| Employee document reference | GED | document identifier, employee identifier, document type, expiry date, status | On request or on change event | Manual reference to the document number; no copy of the GED record |
| Journal evidence context | GNL | journal identifier, source document identifier, legal entity, posting date, status | After posting | Event payload or manual journal reference |
| Invoice evidence context | ACP, ACR | invoice identifier, invoice number, legal entity, counterparty, posting date | After posting | Event payload or manual invoice reference |
| Signature provider result | Signature Provider | ceremony reference, signer reference, result, certificate reference, signed time, signed hash | At ceremony completion | Manual upload of provider evidence with a recorded verification method |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `DocumentType` → `Document` | one to many | A document cites exactly one type. |
| `DocumentType` → `DocumentTemplate` | one to many | A type may have several approved template versions. |
| `Folder` → `Document` | one to many | A document has exactly one filing folder. |
| `Folder` → `Folder` | one to many | A folder may have child folders; cycles are prohibited. |
| `Collection` → `Document` | many to many | Membership grants no access and does not change filing. |
| `Document` → `DocumentVersion` | one to many | A document has at least one version and exactly one current version. |
| `Document` → `ObjectLink` | one to many | A document may support several business objects. |
| `Document` or `Folder` → `AccessControlEntry` | one to many | Every grant is scoped to exactly one document or folder. |
| `RetentionSchedule` → `Document` | one to many | A record-governed document cites one schedule. |
| `LegalHold` → `Document` | many to many | A hold applies to every document in its scope. |
| `Document` → `ExternalShare` | one to many | A share pins one version. |
| `SignatureRequest` → `SignatureEvidence` | one to many | One request produces one evidence record per signer. |
| `Document` → `DispositionCase` | one to many | At most one open case exists per document. |
| `DispositionCase` → `DisposalCertificate` | one to one | An executed case issues exactly one certificate. |
| `Document` → `AuditEntry` | one to many | Every controlled action produces an entry. |
| `TransferBatch` → `Document` | one to many | A batch imports or exports many documents. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 DOC-SM-001 — Document Type

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Code unique; metadata and classification defined | `ACTIVE` | Type available for registration |
| `ACTIVE` | Deprecate | No new use permitted; existing documents remain | `DEPRECATED` | New registrations blocked; history retained |
| `DEPRECATED` | Retire | All documents migrated or closed | `RETIRED` | No further use |

#### 2.4.2 DOC-SM-002 — Document

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Register | Type active; required metadata present; content evidence valid | `REGISTERED` | First version stored; audit entry |
| `REGISTERED` | Activate | Current version designated; folder and owner set | `ACTIVE` | Searchable; links permitted |
| `ACTIVE` | Archive | Business use ended; retention continues | `ARCHIVED` | Read-only; links visible |
| `ACTIVE` or `ARCHIVED` | Mark for disposal | Retention expired; no hold; review opened | `PENDING_DISPOSAL` | Disposition case opened; edits blocked |
| `PENDING_DISPOSAL` | Dispose | Case approved; hold rechecked; certificate issued | `DISPOSED` | Content destroyed; metadata and audit retained |
| `REGISTERED` or `ACTIVE` | Cancel | Registered in error; no legal dependency | `CANCELLED` | Reason recorded; versions withdrawn |

#### 2.4.3 DOC-SM-003 — Document Version and Check-out

Check-out changes the version status but preserves its designation as the document's current version.
A checked-out version remains the current version until a new version is checked in and designated.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Content evidence valid; base is current | `DRAFT` | Version stored; label assigned |
| `DRAFT` or `CURRENT` | Check out | No other active check-out | `CHECKED_OUT` | Exclusive lock; expiry set |
| `CHECKED_OUT` | Check in | Actor is lock owner; content evidence valid | `CURRENT` | Prior current becomes `SUPERSEDED`; audit entry |
| `CHECKED_OUT` | Cancel check-out | Actor is lock owner or lock expired | `CURRENT` or `DRAFT` | Lock released; reason recorded |
| `CHECKED_OUT` | Expire | Lock expiry passed | `CURRENT` or `DRAFT` | Lock released; owner notified |
| `CURRENT` | Supersede | A later version becomes current | `SUPERSEDED` | Read-only; retained |
| `DRAFT` | Withdraw | Draft abandoned | `WITHDRAWN` | Retained for audit |

#### 2.4.4 DOC-SM-004 — Folder

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Parent active; no cycle; depth within limit | `ACTIVE` | Folder available for filing |
| `ACTIVE` | Archive | No active document requires filing | `ARCHIVED` | Read-only; no new filing |

#### 2.4.5 DOC-SM-005 — Disposition Case

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open | Retention expired; no active hold | `OPEN` | Case created; reviewer assigned |
| `OPEN` | Review | Eligibility and links checked | `UNDER_REVIEW` | Evidence assembled |
| `UNDER_REVIEW` | Suspend | A hold is placed | `SUSPENDED` | Disposal blocked |
| `SUSPENDED` | Resume | All holds released | `UNDER_REVIEW` | Review continues |
| `UNDER_REVIEW` | Approve | Approver authorized; no hold; eligible | `APPROVED` | Disposal scheduled |
| `UNDER_REVIEW` | Reject | Business or legal reason | `REJECTED` | Document remains; review date set |
| `APPROVED` | Execute | Hold rechecked; certificate issued | `EXECUTED` | Content destroyed; metadata retained |
| `OPEN` or `UNDER_REVIEW` | Cancel | Case no longer required | `CANCELLED` | Document remains |

#### 2.4.6 DOC-SM-006 — External Share

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Request | Recipient, purpose, version, and expiry recorded | `PENDING_APPROVAL` | Approval request raised |
| — | Request | Classification below the approval threshold | `ACTIVE` | Recipient access begins at `valid_from` |
| `PENDING_APPROVAL` | Approve | Approval matrix satisfied | `ACTIVE` | Recipient access begins at `valid_from` |
| `PENDING_APPROVAL` | Deny | Business or legal reason | `DENIED` | No access; reason recorded |
| `ACTIVE` | Expire | `valid_until` reached | `EXPIRED` | Access ends; share retained |
| `ACTIVE` | Revoke | Owner or controller revokes | `REVOKED` | Access ends immediately; reason recorded |

#### 2.4.7 DOC-SM-007 — Signature Request

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Version pinned; signers and order defined | `DRAFT` | Request prepared |
| `DRAFT` | Send | Provider available or manual mode approved | `SENT` | Signers invited |
| `SENT` | Partial signature | At least one VALID evidence record | `PARTIALLY_SIGNED` | Progress recorded |
| `PARTIALLY_SIGNED` or `SENT` | Complete | VALID evidence for every required signer | `COMPLETED` | Completion event; document may be marked signature-verified |
| `COMPLETED` | Invalidate | The signed version hash no longer matches | `INVALIDATED` | Evidence marked invalid; invalidation event |
| `SENT` or `PARTIALLY_SIGNED` | Decline | A required signer declines | `DECLINED` | Reason recorded |
| `SENT` or `PARTIALLY_SIGNED` | Expire | Due time passed | `EXPIRED` | No further evidence accepted |
| `DRAFT` or `SENT` | Cancel | Requester cancels | `CANCELLED` | No completion |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| DOC-INV-001 | Every document has a type, title, owner, legal entity, classification, folder, and at least one version. |
| DOC-INV-002 | Every active document has exactly one designated current version; a checked-out current version remains designated. |
| DOC-INV-003 | A content version is immutable once it is `CURRENT` or `SUPERSEDED`. |
| DOC-INV-004 | A document's classification is never less restrictive than its folder's classification floor. |
| DOC-INV-005 | A DENY access control entry overrides every ALLOW entry for the same permission. |
| DOC-INV-006 | A link never changes ownership of the document or the linked business object. |
| DOC-INV-007 | A legal hold blocks disposal regardless of the retention end date. |
| DOC-INV-008 | Disposal never removes the audit trail, retention metadata, or disposal certificate. |
| DOC-INV-009 | A signature is valid only for the exact version hash that was signed. |
| DOC-INV-010 | An external share never exposes a version other than the pinned version. |
| DOC-INV-011 | Every CONFIDENTIAL or RESTRICTED view, download, share, and classification change is audited. |
| DOC-INV-012 | A GED-owned document reference is read-only in DOC and is never versioned, retained, or disposed of by DOC. |
| DOC-INV-013 | DOC posts no journal entry and owns no account, period, or posting template. |
| DOC-INV-014 | DOC calculates no stock, payroll, or tax amount. |
| DOC-INV-015 | Every numeric value used for size, percentage, or duration is an exact decimal stored as `NUMERIC`. |

---

## 3. Functional Requirements

### 3.1 Document Types and Templates

#### DOC-FR-001 — Register a document type

- **Priority:** Must
- **Actors:** Records Manager, Document Controller
- **Statement:** The module shall register an effective-dated document type with a unique code, name,
  default classification, retention schedule, required metadata set, numbering pattern, version
  numbering scheme, and major-on-approval indicator before any document of that type can be
  registered.
- **Preconditions:** The retention schedule exists when the type is record-governed; the code is not
  already used by an active type.
- **Trigger:** A new kind of controlled document is adopted.
- **Outcome:** An `ACTIVE` `DocumentType` available for registration from its effective date.
- **Rules:** DOC-BR-001, DOC-BR-002
- **Acceptance criteria:**
  1. Given a new type `CONTRACT` with default classification `CONFIDENTIAL` and a 10-year retention
     schedule, when registered, then the type is `ACTIVE` and can be selected for a document.
  2. Given an existing active code, when a second type with the same code is registered, then the
     module rejects it with DOC-E-001 and preserves the existing type.
  3. Given a record-governed type without a retention schedule, when registration is attempted, then
     the module rejects it with DOC-E-002.

#### DOC-FR-002 — Define required metadata for a document type

- **Priority:** Must
- **Actors:** Records Manager, Document Controller
- **Statement:** The module shall maintain, with effect from a stated date, the ordered set of
  metadata attributes that every document of a type must carry, and shall distinguish mandatory
  attributes from optional search descriptors.
- **Preconditions:** The document type exists and is not retired.
- **Trigger:** A metadata standard or business requirement changes.
- **Outcome:** A new effective version of the type's metadata set with a change reason.
- **Rules:** DOC-BR-003, DOC-BR-004
- **Acceptance criteria:**
  1. Given a type with mandatory attributes `counterparty`, `document_date`, and `reference_number`,
     when a document omits `document_date`, then registration is rejected with DOC-E-003.
  2. Given an added mandatory attribute effective 2027-01-01, when a document is registered on
     2026-12-31, then the prior metadata set applies and the document is accepted without the new
     attribute.
  3. Given an existing mandatory attribute removed from the set, when a historical document is
     viewed, then its captured value remains visible and is not deleted.

#### DOC-FR-003 — Publish a document template

- **Priority:** Must
- **Actors:** Document Controller, Business Approver
- **Statement:** The module shall publish an approved, versioned document template for a document type
  with its merge fields, content hash, effective period, approver, and approval time.
- **Preconditions:** The document type is active; every merge field is defined; the approver is
  authorized.
- **Trigger:** A new or revised standard document form is adopted.
- **Outcome:** An `APPROVED` `DocumentTemplate` that is immutable and effective-dated.
- **Rules:** DOC-BR-005, DOC-BR-006
- **Acceptance criteria:**
  1. Given an approved template version 3, when a document is generated, then the generated document
     cites template version 3 and its content hash.
  2. Given a template without approval, when generation is attempted, then the module rejects it with
     DOC-E-025.
  3. Given an approved template, when its content is changed, then a new template version is created
     and the approved version remains unchanged.

#### DOC-FR-004 — Generate a document from a template

- **Priority:** Should
- **Actors:** Document Controller, Author or Contributor
- **Statement:** The module shall generate a document from an approved template by resolving its
  merge fields from a named business object, recording the source values as a data snapshot, and
  registering the result as a new document version with template provenance.
- **Preconditions:** The template is approved and effective; the source object exists; the actor may
  create a document of the type.
- **Trigger:** A standard document is required for a business object.
- **Outcome:** A `Document` in `REGISTERED` with version 1.0 and a template data snapshot.
- **Rules:** DOC-BR-007
- **Acceptance criteria:**
  1. Given a template with merge fields `party_name` and `contract_date`, when generated for a
     contract dated 2026-12-09, then the version records both resolved values and the template
     version.
  2. Given a merge field with no value and no configured default, when generation is attempted, then
     the module rejects it with DOC-E-003 and creates no document.
  3. Given the same template and source values regenerated, when the actor confirms, then a new
     document is created and the prior document is not overwritten.

### 3.2 Document Capture and Metadata

#### DOC-FR-005 — Register a document

- **Priority:** Must
- **Actors:** Document Controller, Author or Contributor, Business Object Owner
- **Statement:** The module shall register a document with its type, title, legal entity, owner,
  classification, folder, mandatory metadata, and first content version, and shall assign a document
  number from the type's numbering pattern.
- **Preconditions:** The type is active and effective; the folder is active; the actor may create in
  the folder.
- **Trigger:** A business document is received, created, or attached to a transaction.
- **Outcome:** A `Document` in `REGISTERED` or `ACTIVE` with version 1.0 and a unique document number.
- **Rules:** DOC-BR-008, DOC-BR-009, DOC-BR-012
- **Acceptance criteria:**
  1. Given an active contract type and an active folder, when a signed contract is registered, then
     the document number follows the configured pattern and version 1.0 is current.
  2. Given a missing mandatory metadata attribute, when registration is attempted, then the module
     rejects it with DOC-E-003 and stores no document.
  3. Given the same content registered again for the same type and legal entity within the duplicate
     window, when registration is attempted, then the module rejects it with DOC-E-004 and shows the
     existing document.

#### DOC-FR-006 — Record content evidence

- **Priority:** Must
- **Actors:** Author or Contributor, Document Controller
- **Statement:** The module shall record, for every version, the exact content reference, content
  hash, size, content format, and receipt time, and shall verify the hash whenever the content is
  read for download, share, signature, or export.
- **Preconditions:** The content is available and readable.
- **Trigger:** Version creation, import, check-in, or export.
- **Outcome:** Immutable content evidence attached to the version.
- **Rules:** DOC-BR-009
- **Acceptance criteria:**
  1. Given a 2,048,000-byte PDF, when registered, then the version records its size, format, and
     64-character hash.
  2. Given content whose hash no longer matches the recorded hash, when download is attempted, then
     the module blocks the download with DOC-E-003 and raises an integrity case.
  3. Given a successful read, when the content is exported or shared, then the verified hash is
     cited in the export manifest or share record.

#### DOC-FR-007 — Record document provenance

- **Priority:** Must
- **Actors:** Document Controller, Author or Contributor
- **Statement:** The module shall record the source of each version as upload, template, import, scan,
  check-in, or external receipt, together with the origin reference, received date, and the actor or
  external party that supplied it.
- **Preconditions:** The version exists.
- **Trigger:** Capture of a document from any source.
- **Outcome:** Provenance fields completed on the version.
- **Rules:** DOC-BR-010
- **Acceptance criteria:**
  1. Given a scanned supplier invoice, when registered, then the source is `SCAN` and the received
     date and scanning actor are recorded.
  2. Given a document received from an external party, when registered, then the origin reference
     identifies the party and the receipt evidence.
  3. Given an imported document with no origin reference, when the import is validated, then the
     item is rejected with DOC-E-003.

#### DOC-FR-008 — Maintain document metadata

- **Priority:** Must
- **Actors:** Document Owner, Document Controller
- **Statement:** The module shall record every metadata change with the prior value, new value, actor,
  time, and reason, and shall recompute the metadata completeness score after each change.
- **Preconditions:** The document exists and is not disposed.
- **Trigger:** Correction, enrichment, or a change in the effective metadata set.
- **Outcome:** Updated metadata with a complete change history and a new completeness score.
- **Rules:** DOC-BR-011, DOC-BR-052
- **Acceptance criteria:**
  1. Given 9 required attributes of which 8 are present, when completeness is computed, then the
     score is 88.9 percent.
  2. Given a changed `reference_number`, when saved, then the prior value, new value, actor, and
     reason are retained in the audit trail.
  3. Given a completeness score below the configured threshold, when the change is saved, then the
     document is accepted only if the tenant permits a warning mode; otherwise it is rejected with
     DOC-E-030.

#### DOC-FR-009 — Detect a duplicate document

- **Priority:** Must
- **Actors:** Document Controller
- **Statement:** The module shall detect a duplicate by content hash, document type, and legal entity
  within the configured duplicate window, and shall not create a second active document for the same
  content without a recorded override.
- **Preconditions:** The content hash is available.
- **Trigger:** Registration, import, or check-in.
- **Outcome:** A duplicate warning with the existing document reference, or a rejected registration.
- **Rules:** DOC-BR-012
- **Acceptance criteria:**
  1. Given identical content already registered as the same type and legal entity, when registered
     again, then the module rejects it with DOC-E-004.
  2. Given identical content registered under a different type or legal entity, when registered, then
     the module allows it and records the related duplicate reference.
  3. Given an authorized override with a reason, when the duplicate is accepted, then the new
     document is created and the override records the existing document reference and reason.

### 3.3 Folders and Collections

#### DOC-FR-010 — Create a folder

- **Priority:** Must
- **Actors:** Document Controller, Records Manager
- **Statement:** The module shall create a folder with a unique code, name, parent, classification
  floor, default retention schedule, and owner, and shall reject a folder that would create a cycle
  or exceed the configured depth.
- **Preconditions:** The parent folder is active; the actor may manage folders.
- **Trigger:** A new filing area is required.
- **Outcome:** An `ACTIVE` `Folder` with a unique path.
- **Rules:** DOC-BR-013, DOC-BR-014
- **Acceptance criteria:**
  1. Given a parent folder `Legal`, when `Legal/Contracts` is created, then the child inherits the
     parent's classification floor or a stricter one.
  2. Given a proposed child equal to its own ancestor, when saved, then the module rejects it with
     DOC-E-026.
  3. Given a parent with a `CONFIDENTIAL` floor, when a child with `INTERNAL` floor is proposed, then
     the module rejects it with DOC-E-009.

#### DOC-FR-011 — File a document in a folder

- **Priority:** Must
- **Actors:** Document Controller, Document Owner
- **Statement:** The module shall file each document in exactly one active folder and shall apply the
  folder's classification floor and inherited access entries to the document.
- **Preconditions:** The document and folder exist; the actor may file in the folder.
- **Trigger:** Registration or re-filing.
- **Outcome:** The document cites the folder and inherits its floor and inherited grants.
- **Rules:** DOC-BR-015, DOC-BR-014
- **Acceptance criteria:**
  1. Given a document with classification `INTERNAL`, when filed in a `CONFIDENTIAL` folder, then the
     module requires the document classification to be raised or rejects the filing with DOC-E-009.
  2. Given an inherited read grant on the folder, when an actor opens the document, then the
     inherited grant is applied and cited in the access decision.
  3. Given a document with an external share, when it is re-filed, then the share remains pinned to
     its version and is not silently widened.

#### DOC-FR-012 — Maintain a collection

- **Priority:** Should
- **Actors:** Document Controller, Business Object Owner
- **Statement:** The module shall maintain a curated or rule-based collection of documents for a
  stated purpose without changing any document's folder, access, retention, or classification.
- **Preconditions:** The collection owner is authorized; all member documents exist.
- **Trigger:** An audit, case, project, or inspection requires a cross-folder document set.
- **Outcome:** An `ACTIVE` `Collection` with a reproducible membership and purpose.
- **Rules:** DOC-BR-016
- **Acceptance criteria:**
  1. Given a collection of 25 documents from 4 folders, when an actor without access to one document
     opens the collection, then that document is omitted and the remaining 24 are visible.
  2. Given a rule-based collection for `classification = RESTRICTED`, when membership is refreshed,
     then the member list is reproducible from the stated criteria.
  3. Given an archived collection, when a member is added, then the module rejects the change with
     DOC-E-008.

#### DOC-FR-013 — Move or re-file a document

- **Priority:** Should
- **Actors:** Document Controller, Records Manager
- **Statement:** The module shall move a document between folders while preserving its version
  history, object links, shares, retention dates, and audit trail, and shall record the prior and new
  folder, the actor, and the reason.
- **Preconditions:** The target folder is active; the move does not lower the classification floor.
- **Trigger:** Reorganization, legal transfer, or correction of filing.
- **Outcome:** The document cites the new folder with an audited move record.
- **Rules:** DOC-BR-017, DOC-BR-014
- **Acceptance criteria:**
  1. Given a document in `Finance/2026`, when moved to `Legal/Contracts`, then all links and retention
     dates are unchanged and the prior folder is retained in history.
  2. Given a target folder with a higher classification floor, when the document classification is
     lower, then the move is rejected with DOC-E-009 until reclassification.
  3. Given a document under legal hold, when moved, then the hold follows the document and disposal
     remains blocked.

### 3.4 Versions and Check-in/Check-out

#### DOC-FR-014 — Create a new document version

- **Priority:** Must
- **Actors:** Author or Contributor, Document Controller
- **Statement:** The module shall create a new version from the current version, record its base
  version and change class as editorial or substantive, assign the next version label, and store the
  new content evidence.
- **Preconditions:** The document is active; the base version is current; the actor may edit.
- **Trigger:** A controlled revision is required.
- **Outcome:** A `DRAFT` version with a base version and change class.
- **Rules:** DOC-BR-018, DOC-BR-022
- **Acceptance criteria:**
  1. Given current version 2.3 and change class `EDITORIAL`, when a new version is created, then its
     label is 2.4 and its base is 2.3.
  2. Given current version 2.4 and change class `SUBSTANTIVE`, when a new version is created, then
     its label is 3.0 and the major-on-approval rule is applied.
  3. Given a base version that is no longer current, when version creation is attempted, then the
     module rejects it with DOC-E-007.

#### DOC-FR-015 — Check out a document

- **Priority:** Must
- **Actors:** Author or Contributor
- **Statement:** The module shall grant an exclusive, time-limited check-out to one actor, record the
  lock owner, start time, expiry, and reason, and prevent another actor from checking out or checking
  in the same version.
- **Preconditions:** The document is active; no unexpired check-out exists.
- **Trigger:** An actor begins a controlled edit.
- **Outcome:** The version status is `CHECKED_OUT` with an exclusive lock.
- **Rules:** DOC-BR-019
- **Acceptance criteria:**
  1. Given no active check-out, when an authorized actor checks out version 3.0, then the lock owner
     and expiry are recorded.
  2. Given an unexpired check-out by another actor, when a second actor attempts a check-out, then the
     module rejects it with DOC-E-005.
  3. Given a lock whose expiry has passed, when the actor checks in, then the check-in is refused with
     DOC-E-006 and the lock is released for re-check-out.

#### DOC-FR-016 — Check in a document version

- **Priority:** Must
- **Actors:** Author or Contributor
- **Statement:** The module shall accept a check-in only from the lock owner before expiry, create a
  new version with content evidence and change class, supersede the prior current version, and
  release the lock.
- **Preconditions:** The actor holds an unexpired check-out on the version; content evidence is valid.
- **Trigger:** The controlled edit is complete.
- **Outcome:** A new `CURRENT` version and a `SUPERSEDED` prior version.
- **Rules:** DOC-BR-020, DOC-BR-022
- **Acceptance criteria:**
  1. Given an unexpired check-out owned by the actor, when the revised content is checked in as
     `SUBSTANTIVE`, then version 4.0 is current and version 3.2 is superseded.
  2. Given a check-in by an actor who does not hold the lock, when attempted, then the module rejects
     it with DOC-E-005.
  3. Given content evidence that fails verification, when checked in, then the module rejects it with
     DOC-E-003 and keeps the check-out open.

#### DOC-FR-017 — Cancel a check-out

- **Priority:** Should
- **Actors:** Author or Contributor, Document Controller
- **Statement:** The module shall allow the lock owner or a document controller to cancel a check-out
  with a reason, release the lock, and leave the prior version unchanged.
- **Preconditions:** A check-out exists on the version.
- **Trigger:** The edit is abandoned or the lock must be recovered.
- **Outcome:** The version returns to its prior status and the cancellation is audited.
- **Rules:** DOC-BR-021
- **Acceptance criteria:**
  1. Given a check-out owned by the actor, when cancelled with a reason, then the lock is released and
     no new version is created.
  2. Given a check-out owned by another actor, when a document controller cancels it, then the
     controller's authority and reason are recorded.
  3. Given a cancelled check-out, when the actor attempts a late check-in, then the module rejects it
     with DOC-E-005.

#### DOC-FR-018 — Designate the current version

- **Priority:** Must
- **Actors:** Document Owner, Business Approver
- **Statement:** The module shall designate one current version for an active document and shall mark
  the prior current version as superseded in the same business transaction.
- **Preconditions:** The target version belongs to the document and is not withdrawn.
- **Trigger:** Approval of a controlled revision or correction of an erroneous designation.
- **Outcome:** Exactly one current version; the prior version is superseded.
- **Rules:** DOC-BR-022
- **Acceptance criteria:**
  1. Given version 4.0 is approved, when it is designated current, then version 3.2 is superseded and
     version 4.0 is current.
  2. Given two documents in a batch, when one designation fails, then no partial designation occurs
     and both retain their prior state.
  3. Given a withdrawn version, when designated current, then the module rejects it with DOC-E-008.

#### DOC-FR-019 — Restore a prior version

- **Priority:** Should
- **Actors:** Document Owner, Document Controller
- **Statement:** The module shall restore a prior version by creating a new current version whose
  content is copied from the selected prior version, with a restore reason and a provenance link to
  the restored version.
- **Preconditions:** The selected version exists and is not withdrawn; the actor may edit.
- **Trigger:** A superseded version becomes authoritative again.
- **Outcome:** A new current version labelled with the next version number and a provenance link.
- **Rules:** DOC-BR-023, DOC-BR-022
- **Acceptance criteria:**
  1. Given current version 5.0, when version 3.0 is restored, then a new version 6.0 is current and
     cites version 3.0 as its restore source.
  2. Given the restore, when version history is viewed, then versions 3.0, 5.0, and 6.0 all remain
     visible and no version is deleted.
  3. Given a disposed document, when restore is attempted, then the module rejects it with DOC-E-008.

### 3.5 Links to Business Objects

#### DOC-FR-020 — Link a document to a business object

- **Priority:** Must
- **Actors:** Document Controller, Business Object Owner
- **Statement:** The module shall create a role-qualified link between a document and a business object
  owned by another module, recording the object type, object identifier, legal entity, link role,
  actor, time, and source event.
- **Preconditions:** The document is active or archived; the object type and role are permitted; no
  duplicate active link exists.
- **Trigger:** A document is attached to a transaction, contract, project, ticket, order, or employee
  reference.
- **Outcome:** An `ACTIVE` `ObjectLink` visible from both the document and the object reference.
- **Rules:** DOC-BR-024, DOC-BR-025
- **Acceptance criteria:**
  1. Given a posted supplier invoice in ACP, when its evidence document is linked with role
     `EVIDENCE`, then the link records the invoice identifier, legal entity, and source event.
  2. Given an existing active link for the same document, object, and role, when another is created,
     then the module rejects it with DOC-E-024.
  3. Given an object type that does not accept the requested role, when linking is attempted, then
     the module rejects it with DOC-E-024.

#### DOC-FR-021 — Define link roles and cardinality

- **Priority:** Must
- **Actors:** Records Manager, Document Controller
- **Statement:** The module shall maintain, per object type, the permitted link roles and the maximum
  number of active documents per role, and shall enforce them at link creation.
- **Preconditions:** The object type is registered in the link-role catalog.
- **Trigger:** A new module or object type is integrated, or a business rule changes.
- **Outcome:** An effective-dated link-role rule with permitted roles and cardinality limits.
- **Rules:** DOC-BR-025
- **Acceptance criteria:**
  1. Given object type `SUPPLIER_INVOICE` permits only `EVIDENCE` and `APPROVAL`, when a `CONTRACT`
     link is requested, then the module rejects it with DOC-E-024.
  2. Given a maximum of one `EVIDENCE` document, when a second evidence link is requested, then the
     module requires the first to be removed or rejects with DOC-E-024.
  3. Given a cardinality change effective 2027-01-01, when a link is created on 2026-12-31, then the
     prior rule applies.

#### DOC-FR-022 — Remove a document link

- **Priority:** Must
- **Actors:** Document Controller, Business Object Owner
- **Statement:** The module shall remove a link only with a reason and authority, mark it `REMOVED`
  rather than deleting it, and retain the prior link for audit.
- **Preconditions:** The link is active; the actor may manage links for the object.
- **Trigger:** Mis-filing, correction, or the end of the document's relevance to the object.
- **Outcome:** A `REMOVED` link with actor, time, and reason; the document itself is unchanged.
- **Rules:** DOC-BR-026
- **Acceptance criteria:**
  1. Given an active evidence link, when removed with reason `wrong invoice`, then the link is
     `REMOVED` and the document and invoice are otherwise unchanged.
  2. Given a removed link, when the document is viewed, then the removal is visible in the link
     history.
  3. Given a removal by an actor without authority, when attempted, then the module rejects it with
     DOC-E-024.

#### DOC-FR-023 — Reconcile object references

- **Priority:** Should
- **Actors:** Document Controller, Internal Auditor
- **Statement:** The module shall periodically reconcile active object links against the owning
  module's object status, flag links whose object is missing or closed, and route unresolved links to
  a document controller for resolution.
- **Preconditions:** The owning module supplies object status, by event or by a reconciliation view.
- **Trigger:** Scheduled reconciliation or an object-closed event.
- **Outcome:** A reconciliation result per link: `VALID`, `OBJECT_CLOSED`, or `OBJECT_MISSING`.
- **Rules:** DOC-BR-027
- **Acceptance criteria:**
  1. Given a link to an invoice that no longer exists in ACP, when reconciled, then the link is
     flagged `OBJECT_MISSING` and a resolution task is opened.
  2. Given a link to a closed project in PRJ, when reconciled, then the link remains `VALID` and the
     closure is recorded for retention review.
  3. Given an unresolved link at disposal review, when disposal is proposed, then the case is held
     with DOC-E-024 until the link is resolved or explicitly retained.

### 3.6 Access Control and Confidentiality

#### DOC-FR-024 — Grant document access

- **Priority:** Must
- **Actors:** Document Owner, Document Controller
- **Statement:** The module shall grant a permission on a document or folder to a role, user, group,
  or external actor with a reason and validity period, and shall deny access by default when no grant
  applies.
- **Preconditions:** The grantor has `MANAGE` permission on the scope; the actor and permission are
  valid.
- **Trigger:** A business need for access.
- **Outcome:** An `ALLOW` or `DENY` access control entry.
- **Rules:** DOC-BR-028
- **Acceptance criteria:**
  1. Given a folder grant of `READ` to role `Legal Counsel`, when a member of that role opens a child
     document, then the inherited grant applies.
  2. Given no grant for an actor, when the actor opens a document, then access is denied with
     DOC-E-011.
  3. Given a grant with `valid_until` 2026-12-31, when accessed on 2027-01-01, then the grant is
     ignored and access is denied unless another grant applies.

#### DOC-FR-025 — Inherit and deny access

- **Priority:** Must
- **Actors:** Document Owner, Compliance Officer
- **Statement:** The module shall apply folder access grants to descendant documents by inheritance and
  shall enforce an explicit `DENY` entry over any `ALLOW` entry for the same permission, including an
  inherited allow.
- **Preconditions:** The folder hierarchy and entries exist.
- **Trigger:** An access decision on a document or folder.
- **Outcome:** A deterministic allow or deny decision with the controlling entry cited.
- **Rules:** DOC-BR-029
- **Acceptance criteria:**
  1. Given an inherited `READ` allow and a document-level `READ` deny, when the actor opens the
     document, then access is denied with DOC-E-011.
  2. Given a deny on a parent folder removed on 2026-12-09, when the actor accesses on 2026-12-10,
     then the prior allow applies.
  3. Given a share grant and a document deny, when the external recipient attempts access, then the
     deny prevails and the attempt is audited.

#### DOC-FR-026 — Enforce classification clearance

- **Priority:** Must
- **Actors:** Compliance Officer, Document Owner
- **Statement:** The module shall compare the actor's clearance with the document classification and
  shall deny access when the clearance is lower, regardless of any allow grant.
- **Preconditions:** The actor has a configured clearance; the document has a classification.
- **Trigger:** Any view, download, share, or export.
- **Outcome:** Access permitted only when clearance is greater than or equal to classification.
- **Rules:** DOC-BR-030
- **Acceptance criteria:**
  1. Given a `RESTRICTED` document and `CONFIDENTIAL` clearance, when the actor opens it, then access
     is denied with DOC-E-010 and the attempt is audited.
  2. Given a `CONFIDENTIAL` document and `RESTRICTED` clearance, when the actor opens it, then access
     is allowed if a grant also applies.
  3. Given a clearance change from `INTERNAL` to `CONFIDENTIAL`, when the actor next accesses a
     `CONFIDENTIAL` document, then the new clearance applies immediately.

#### DOC-FR-027 — Reclassify a document

- **Priority:** Must
- **Actors:** Document Owner, Compliance Officer, Data Protection Officer
- **Statement:** The module shall reclassify a document only with approval, a reason, and an effective
  time, and shall re-evaluate every active external share and access grant against the new
  classification.
- **Preconditions:** The actor may propose reclassification; the approver is authorized for the
  target classification.
- **Trigger:** A change in sensitivity, legal privilege, or personal-data content.
- **Outcome:** The new classification with prior value, approver, reason, and share review results.
- **Rules:** DOC-BR-031
- **Acceptance criteria:**
  1. Given an `INTERNAL` document reclassified to `RESTRICTED`, when approved, then active shares are
     suspended pending re-approval and every access grant is re-evaluated.
  2. Given a reclassification requested by the document owner without approval, when saved, then the
     module rejects it with DOC-E-009.
  3. Given a downward reclassification, when the compliance officer records the reason, then the
     prior classification remains in the audit trail.

#### DOC-FR-028 — Review document access

- **Priority:** Should
- **Actors:** Compliance Officer, Document Owner
- **Statement:** The module shall produce a periodic access review for confidential and restricted
  documents, require the document owner to confirm or revoke each grant, and record the review
  outcome.
- **Preconditions:** The review period is due; the document owner is active.
- **Trigger:** Scheduled review or a reclassification.
- **Outcome:** A review record with confirmed, revoked, and newly requested grants.
- **Rules:** DOC-BR-032
- **Acceptance criteria:**
  1. Given a `RESTRICTED` document with five grants, when the owner completes the review, then each
     grant is confirmed or revoked with a reason.
  2. Given a grant not reviewed by the due date, when the review closes, then the grant is flagged and
     escalated to the compliance officer.
  3. Given a revoked grant, when the actor next accesses the document, then access is denied with
     DOC-E-011.

### 3.7 External Sharing

#### DOC-FR-029 — Create an external share

- **Priority:** Must
- **Actors:** Document Owner, Document Controller
- **Statement:** The module shall create an external share for a named recipient with a purpose, a
  pinned version, a validity period, and a download limit, and shall route it for approval when the
  classification or configuration requires approval.
- **Preconditions:** The document and version exist; the actor may share; the recipient is named.
- **Trigger:** An external party requires temporary access to a document.
- **Outcome:** A `PENDING_APPROVAL` or `ACTIVE` `ExternalShare`.
- **Rules:** DOC-BR-033, DOC-BR-034
- **Acceptance criteria:**
  1. Given an `INTERNAL` document and a 7-day default expiry, when shared with a named auditor, then
     the share is `ACTIVE` from the stated time until the expiry.
  2. Given a requested expiry of 45 days and a configured maximum of 30 days, when the share is
     saved, then the module rejects it with DOC-E-012.
  3. Given a `RESTRICTED` document, when a share is created without approval, then the share remains
     `PENDING_APPROVAL` and no access is granted.

#### DOC-FR-030 — Approve an external share

- **Priority:** Must
- **Actors:** Business Approver, Compliance Officer, Data Protection Officer
- **Statement:** The module shall require approval for an external share at or above the configured
  approval classification, record the approver and decision, and deny the share when approval is
  refused.
- **Preconditions:** The share is pending; the approver is authorized for the classification.
- **Trigger:** A pending share requires a decision.
- **Outcome:** An `ACTIVE` or `DENIED` share with approval evidence.
- **Rules:** DOC-BR-034
- **Acceptance criteria:**
  1. Given a `CONFIDENTIAL` document and a compliance officer approval, when approved, then the share
     becomes `ACTIVE` at its start time.
  2. Given a refusal with reason `insufficient purpose`, when recorded, then the share is `DENIED` and
     the recipient receives no access.
  3. Given a `RESTRICTED` document containing personal data, when the share is approved without the
     Data Protection Officer, then the module blocks approval with DOC-E-013.

#### DOC-FR-031 — Revoke or expire an external share

- **Priority:** Must
- **Actors:** Document Owner, Compliance Officer
- **Statement:** The module shall revoke a share immediately on request and shall expire a share
  automatically at its validity end, denying any further access and recording the reason and time.
- **Preconditions:** The share is active or pending.
- **Trigger:** Business need ends, a risk is identified, or the validity period elapses.
- **Outcome:** A `REVOKED` or `EXPIRED` share with no further access.
- **Rules:** DOC-BR-035
- **Acceptance criteria:**
  1. Given an active share, when revoked, then the next recipient access is denied with DOC-E-014 and
     the revocation is audited.
  2. Given a share whose `valid_until` is 2026-12-09 18:00, when the recipient accesses at 18:01, then
     the share is `EXPIRED` and access is denied.
  3. Given a share at its download limit, when the recipient attempts another download, then access is
     denied with DOC-E-014 and the owner is notified.

### 3.8 E-Signature Evidence

#### DOC-FR-032 — Request an e-signature

- **Priority:** Should
- **Actors:** Document Owner, Author or Contributor
- **Statement:** The module shall create a signature request for a pinned document version with one or
  more authorized signers, a signing order, a due time, and a completion rule.
- **Preconditions:** The version is current or approved for signature; every signer is authorized.
- **Trigger:** A document requires one or more signatures.
- **Outcome:** A `DRAFT` or `SENT` `SignatureRequest`.
- **Rules:** DOC-BR-036
- **Acceptance criteria:**
  1. Given a contract and two sequential signers, when the request is sent, then the second signer is
     invited only after the first valid signature.
  2. Given an unauthorized signer, when added to the request, then the module rejects it with
     DOC-E-017.
  3. Given a request with no signer, when sent, then the module rejects it with DOC-E-015.

#### DOC-FR-033 — Record e-signature evidence

- **Priority:** Must
- **Actors:** Signature Provider, Document Controller
- **Statement:** The module shall record per-signer evidence with the signer, role, signed time, pinned
  version, signed content hash, certificate reference, timestamp reference, provider reference, and
  an evidence hash.
- **Preconditions:** A signature request exists for the version; the provider returns a result.
- **Trigger:** A signer completes or declines the ceremony.
- **Outcome:** A `SignatureEvidence` record with `VALID`, `INVALID`, or `UNVERIFIED` status.
- **Rules:** DOC-BR-037
- **Acceptance criteria:**
  1. Given a completed ceremony on version 2.0, when evidence is recorded, then the signed content
     hash equals the version content hash and the status is `VALID`.
  2. Given a signed hash that differs from the version hash, when recorded, then the evidence is
     `INVALID` with DOC-E-016 and the request is not completed.
  3. Given a declined ceremony, when recorded, then the request is `DECLINED` and no completion event
     is published.

#### DOC-FR-034 — Verify e-signature evidence

- **Priority:** Must
- **Actors:** Document Controller, Internal Auditor
- **Statement:** The module shall verify signature evidence by comparing the signed hash with the
  version hash, checking the certificate and timestamp references, and recording the verifying actor,
  method, time, and result.
- **Preconditions:** Signature evidence exists.
- **Trigger:** Completion of a request, an audit, or a dispute.
- **Outcome:** A verification record with `VALID`, `INVALID`, or `UNVERIFIED` status.
- **Rules:** DOC-BR-038
- **Acceptance criteria:**
  1. Given evidence with a matching hash and valid certificate reference, when verified, then the
     result is `VALID` and the verifier is recorded.
  2. Given evidence whose certificate reference cannot be confirmed, when verified, then the result
     is `UNVERIFIED` and the document is flagged for manual review.
  3. Given a version whose content changed after signing, when verification runs, then the evidence
     becomes `INVALID` with DOC-E-016.

### 3.9 Retention, Legal Hold, and Disposal

#### DOC-FR-035 — Assign a retention schedule

- **Priority:** Must
- **Actors:** Records Manager, Document Controller
- **Statement:** The module shall assign a retention schedule to a record-governed document, record the
  trigger event and trigger date, calculate the retention end date, and prevent a later schedule
  change from extending or shortening a closed period without approval.
- **Preconditions:** An active schedule applies to the type, jurisdiction, and category.
- **Trigger:** Registration, a trigger event, or a retention policy change.
- **Outcome:** Retention fields populated and the document governed by the schedule version effective
  at the trigger date.
- **Rules:** DOC-BR-039
- **Acceptance criteria:**
  1. Given a 7-year schedule and trigger date 2026-12-31, when assigned, then the retention end date
     is 2033-12-31.
  2. Given a record-governed type with no applicable schedule, when registration is attempted, then
     the module rejects it with DOC-E-018.
  3. Given a schedule superseded after the trigger date, when the document is reviewed, then the
     schedule effective at the trigger date remains authoritative.

#### DOC-FR-036 — Place a legal hold

- **Priority:** Must
- **Actors:** Legal Counsel, Compliance Officer
- **Statement:** The module shall place a legal hold on a document, document type, folder, collection,
  or object link with a matter reference, reason, authority, and scope, and shall suspend every
  affected disposal.
- **Preconditions:** The scope resolves to at least one document; the actor is authorized.
- **Trigger:** Litigation, investigation, audit, or a regulatory request.
- **Outcome:** An `ACTIVE` `LegalHold`, `legal_hold_flag` set on affected documents, and suspended
  disposition cases.
- **Rules:** DOC-BR-040
- **Acceptance criteria:**
  1. Given an active hold on folder `Legal/Dispute-2026`, when a document in that folder reaches its
     retention end, then disposal is blocked with DOC-E-019.
  2. Given a hold placed on a document type, when a new document of that type is registered, then the
     hold applies from registration.
  3. Given a hold with an empty scope, when saved, then the module rejects it with DOC-E-019.

#### DOC-FR-037 — Release a legal hold

- **Priority:** Must
- **Actors:** Legal Counsel
- **Statement:** The module shall release a legal hold only with Legal Counsel approval, a release
  reason, and evidence that no other active hold applies to the same document, and shall resume
  suspended disposition reviews.
- **Preconditions:** The hold is active; legal approval is recorded.
- **Trigger:** The matter closes or the hold is no longer required.
- **Outcome:** A `RELEASED` hold and resumed or re-evaluated disposition cases.
- **Rules:** DOC-BR-041
- **Acceptance criteria:**
  1. Given one active hold and no other hold, when Legal Counsel releases it, then the document's
     hold flag is cleared and its case resumes review.
  2. Given two overlapping holds, when one is released, then the document remains held by the second
     and disposal stays blocked.
  3. Given a release requested by an actor other than Legal Counsel, when attempted, then the module
     rejects it with DOC-E-021.

#### DOC-FR-038 — Conduct a disposition review

- **Priority:** Must
- **Actors:** Records Manager, Legal Counsel, Business Approver
- **Statement:** The module shall open a disposition case for each eligible document, verify retention
  end, legal hold, object-link status, and classification, and require a reviewer and approver
  decision before disposal.
- **Preconditions:** The document is active or archived; the retention end date has passed.
- **Trigger:** Scheduled disposition review or a manual request.
- **Outcome:** A disposition case in `APPROVED`, `REJECTED`, `SUSPENDED`, or `CANCELLED`.
- **Rules:** DOC-BR-042
- **Acceptance criteria:**
  1. Given a document with retention end 2026-06-30 and no hold, when reviewed on 2026-12-09, then
     the case is eligible and can be approved.
  2. Given an open object link to an active contract, when reviewed, then the case is suspended with
     DOC-E-024 until the link is resolved.
  3. Given a rejection with reason `tax inquiry`, when recorded, then the document remains active and
     a new review date is set.

#### DOC-FR-039 — Dispose of a document

- **Priority:** Must
- **Actors:** Records Manager, Business Approver
- **Statement:** The module shall dispose of a document only after an approved case, a final legal-hold
  check, and a recorded disposal method, and shall destroy the content while retaining metadata,
  audit evidence, and a disposal certificate.
- **Preconditions:** The case is approved; the hold check is current; the actor is authorized.
- **Trigger:** Execution of an approved disposition.
- **Outcome:** A `DISPOSED` document with content removed, certificate issued, and audit entry.
- **Rules:** DOC-BR-043
- **Acceptance criteria:**
  1. Given an approved case and no hold, when disposal executes, then the content is destroyed, the
     document status is `DISPOSED`, and the certificate cites the case and approver.
  2. Given a hold placed after approval but before execution, when disposal is attempted, then the
     module blocks it with DOC-E-019 and suspends the case.
  3. Given a disposal without a certificate, when executed, then the module rejects it with DOC-E-029.

### 3.10 Import, Export, Search, and Audit

#### DOC-FR-040 — Import a document batch

- **Priority:** Should
- **Actors:** Document Controller, Records Manager
- **Statement:** The module shall import a document batch from a manifest, validate item count,
  metadata, content hashes, and duplicates, apply only validated items, and reconcile the result to
  the manifest.
- **Preconditions:** The manifest is well formed; the actor is authorized; the target types and folders
  exist.
- **Trigger:** Migration, bulk capture, or a periodic file transfer.
- **Outcome:** An `APPLIED` or `FAILED` `TransferBatch` with success and error counts.
- **Rules:** DOC-BR-044
- **Acceptance criteria:**
  1. Given a manifest of 1,000 items with 1,000 valid contents, when imported, then 1,000 documents
     are created and the batch reconciles to the manifest hash.
  2. Given a manifest stating 1,000 items but containing 999, when validated, then the batch fails
     with DOC-E-022 and no item is applied.
  3. Given the same manifest replayed, when imported again, then no duplicate document is created and
     the original result is returned.

#### DOC-FR-041 — Export a document package

- **Priority:** Must
- **Actors:** Records Manager, Internal Auditor, Legal Counsel
- **Statement:** The module shall export a selected set of documents with their metadata, version
  history, links, and a manifest of content hashes, and shall require approval for any package that
  contains a `RESTRICTED` document.
- **Preconditions:** The actor may read every selected document; approval is recorded where required.
- **Trigger:** Audit, legal disclosure, retention transfer, or system migration.
- **Outcome:** A reconciled export package and an `APPLIED` `TransferBatch` in export direction.
- **Rules:** DOC-BR-045
- **Acceptance criteria:**
  1. Given 50 readable documents, when exported, then the manifest lists 50 items with hashes and the
     batch success count is 50.
  2. Given a package containing a `RESTRICTED` document without approval, when export is attempted,
     then the module rejects it with DOC-E-023.
  3. Given a manifest hash that does not match the package content, when the package is verified, then
     the export fails with DOC-E-023 and no package is released.

#### DOC-FR-042 — Search documents by descriptors

- **Priority:** Must
- **Actors:** All authorized actors
- **Statement:** The module shall search documents by type, title, reference, date range, counterparty,
  tag, classification, status, folder, collection, object link, and signature status, and shall
  return only documents the actor may read.
- **Preconditions:** The actor is authenticated and has at least one readable scope.
- **Trigger:** A business inquiry or evidence lookup.
- **Outcome:** A permission-filtered result set with the descriptor values that matched.
- **Rules:** DOC-BR-046
- **Acceptance criteria:**
  1. Given 100 matching documents of which 12 are `RESTRICTED`, when an actor with
     `CONFIDENTIAL` clearance searches, then 88 results are returned and the 12 are omitted.
  2. Given a search by object link for invoice `INV-2026-0042`, when executed, then the linked
     evidence documents are returned.
  3. Given a search result, when opened, then the access decision is re-evaluated and may still deny
     with DOC-E-011.

#### DOC-FR-043 — Maintain search and index metadata

- **Priority:** Must
- **Actors:** Document Controller, Records Manager
- **Statement:** The module shall assign each document an index status, maintain the documented search
  descriptor set, update the index after registration, version, classification, or link change, and
  flag a document as stale when the update deadline passes.
- **Preconditions:** The document is active or archived.
- **Trigger:** A change to searchable metadata or content.
- **Outcome:** An index status of `PENDING`, `INDEXED`, `EXCLUDED`, or `STALE` with a freshness time.
- **Rules:** DOC-BR-047
- **Acceptance criteria:**
  1. Given a newly registered document, when indexing completes within the configured deadline, then
     its status is `INDEXED` and the indexed descriptor set is recorded.
  2. Given an index update not completed by the deadline, when monitored, then the status is `STALE`
     with DOC-E-027 and the document is excluded from ranking until refreshed.
  3. Given a `RESTRICTED` document, when indexed, then only the permitted descriptors are indexed and
     content is not exposed to unauthorized search.

#### DOC-FR-044 — Audit document access and changes

- **Priority:** Must
- **Actors:** Internal Auditor, Compliance Officer
- **Statement:** The module shall record an append-only audit entry for every registration, version,
  check-out, check-in, classification, access grant, view or download of a confidential or restricted
  document, share, link, hold, retention change, import, export, and disposal.
- **Preconditions:** The action is performed.
- **Trigger:** Any controlled action.
- **Outcome:** An immutable `AuditEntry` with actor, role, time, object, prior and new state, reason,
  source, and evidence hash.
- **Rules:** DOC-BR-048
- **Acceptance criteria:**
  1. Given a `RESTRICTED` document viewed by a compliance officer, when the view completes, then an
     entry records the actor, role, time, document, and purpose.
  2. Given an audit entry, when an actor attempts to alter or delete it, then the module rejects the
     change with DOC-E-028.
  3. Given a request for the audit trail of a disposed document, when produced, then the full trail
     remains available for its evidence retention period.

### 3.11 Interfaces and Degraded Modes

#### DOC-FR-045 — Accept evidence documents from finance modules

- **Priority:** Must
- **Actors:** Business Object Owner, Document Controller
- **Statement:** The module shall accept an evidence registration from GNL, ACP, or ACR, validate the
  supplied document hash and object reference, create or link the evidence document, and return a
  document reference that the source module can store.
- **Preconditions:** The source document exists in the calling module; the evidence type is permitted.
- **Trigger:** Journal posting, invoice posting, or an evidence request.
- **Outcome:** A DOC document linked with role `EVIDENCE` to the source object, or an idempotent
  reference to the existing one.
- **Rules:** DOC-BR-049, DOC-BR-024
- **Interfaces:** EXT-DOC-GNL-01, EXT-DOC-ACP-01, EXT-DOC-ACR-01
- **Acceptance criteria:**
  1. Given a posted journal in GNL and a PDF hash, when evidence is registered, then DOC returns the
     document identifier and the link cites the journal.
  2. Given the same source event and hash replayed, when registered again, then DOC returns the
     original document reference and creates no duplicate.
  3. Given an object reference that does not resolve in the source module, when registered, then DOC
     rejects it with DOC-E-024 and stores no evidence document.

#### DOC-FR-046 — Reference employee documents

- **Priority:** Must
- **Actors:** Document Controller, HRS Administrator, Records Manager
- **Statement:** The module shall reference an employee or dependent statutory document owned by GED
  by its GED identifier and shall treat that reference as read-only, without copying, versioning,
  retaining, or disposing of the GED record.
- **Preconditions:** The GED document exists and the actor may read it; the employee reference
  resolves in HRS.
- **Trigger:** A general document must be associated with an employee's statutory document for
  context.
- **Outcome:** A read-only `ObjectLink` with role `REFERENCE` to the GED document, with status
  refreshed from GED.
- **Rules:** DOC-BR-050
- **Interfaces:** EXT-DOC-GED-01, EXT-DOC-HRS-01
- **Acceptance criteria:**
  1. Given a GED residence-visa document, when linked to a general employment file, then DOC stores
     the GED identifier and status only and creates no copy.
  2. Given a GED document whose expiry changes, when the change event is consumed, then the displayed
     reference status refreshes and the GED record is not modified.
  3. Given a request to dispose of the GED record through DOC, when attempted, then DOC rejects it
     with DOC-E-008 and directs the request to GED.

#### DOC-FR-047 — Operate without peers

- **Priority:** Must
- **Actors:** Records Manager, Document Controller
- **Statement:** The module shall remain usable for registration, filing, versioning, linking,
  retention, and disposal when GNL, ACP, ACR, HRS, GED, or the external signature provider is absent,
  shall record the degraded mode on every affected result, and shall retain the data needed to
  complete the interaction later.
- **Preconditions:** The peer or provider is unavailable.
- **Trigger:** An interface failure or an environment without the peer.
- **Outcome:** A visible degraded-mode flag, retained evidence, and a completion task.
- **Rules:** DOC-BR-051
- **Acceptance criteria:**
  1. Given no ACP connection, when an accounts-payable evidence document is registered manually, then
     the document records `degraded: manual object reference` and remains linkable later.
  2. Given no signature provider, when a signature is captured manually, then the evidence records the
     manual verification method and is marked `UNVERIFIED` until confirmed.
  3. Given the peer returns later, when the retained interaction is completed, then the degraded flag
     is cleared and the audit trail shows both the manual and the confirmed step.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Enforcement | Error |
|---|---|---|---|---|
| DOC-BR-001 | A document type code is unique among overlapping effective periods within the tenant and is effective-dated. | Document types | Save | DOC-E-001 |
| DOC-BR-002 | An active record-governed type has a default classification, a numbering pattern, and a retention schedule. | Document types | Save | DOC-E-002 |
| DOC-BR-003 | The required metadata set of a type is ordered, uniquely named, and contains at least one mandatory attribute. | Document types | Save | DOC-E-003 |
| DOC-BR-004 | A change to a type's metadata set applies only from its effective date and never rewrites prior documents. | Document types | Save | DOC-E-002 |
| DOC-BR-005 | Only an approved and effective template generates a document. | Templates | Generation | DOC-E-025 |
| DOC-BR-006 | An approved template is immutable; a change creates a new template version. | Templates | Approval | DOC-E-025 |
| DOC-BR-007 | A generated document cites its template version and the resolved source data snapshot. | Templates | Generation | DOC-E-003 |
| DOC-BR-008 | A document has a type, title, legal entity, owner, classification, folder, and content evidence before it is active. | Registration | Save | DOC-E-003 |
| DOC-BR-009 | Each version records the exact content hash, size, format, and receipt time. | Content | Version creation | DOC-E-003 |
| DOC-BR-010 | Each version records its source and provenance, including the supplying actor or external party. | Content | Capture | DOC-E-003 |
| DOC-BR-011 | Every metadata change records the prior value, new value, actor, time, and reason. | Metadata | Save | DOC-E-028 |
| DOC-BR-012 | A duplicate is detected by content hash, type, and legal entity within the configured window. | Registration | Save | DOC-E-004 |
| DOC-BR-013 | Folder code and path are unique and the hierarchy contains no cycle. | Folders | Save | DOC-E-026 |
| DOC-BR-014 | A document or child folder is never less restrictive than its folder's classification floor. | Folders | Save | DOC-E-009 |
| DOC-BR-015 | A document is filed in exactly one active folder. | Folders | Save | DOC-E-009 |
| DOC-BR-016 | A collection grants no access, changes no filing location, and records a purpose. | Collections | Save | DOC-E-011 |
| DOC-BR-017 | A move preserves versions, links, shares, retention dates, holds, and audit history. | Folders | Move | DOC-E-009 |
| DOC-BR-018 | A new version names a current base version and a change class. | Versions | Create | DOC-E-007 |
| DOC-BR-019 | A check-out is exclusive, has an owner, an expiry, and a reason. | Versions | Check-out | DOC-E-005 |
| DOC-BR-020 | A check-in is accepted only from the lock owner before expiry and with valid content evidence. | Versions | Check-in | DOC-E-005 |
| DOC-BR-021 | A cancelled check-out releases the lock and creates no version. | Versions | Cancel | DOC-E-005 |
| DOC-BR-022 | An active document has exactly one designated current version; a superseded version is read-only. | Versions | Designation | DOC-E-008 |
| DOC-BR-023 | A restore creates a new version with a provenance link and deletes no history. | Versions | Restore | DOC-E-008 |
| DOC-BR-024 | A link is role-qualified, unique per document, object, and role, and never transfers ownership. | Links | Save | DOC-E-024 |
| DOC-BR-025 | Link roles and cardinality are defined per object type and enforced at creation. | Links | Save | DOC-E-024 |
| DOC-BR-026 | Link removal is logical, reasoned, authorized, and audited. | Links | Remove | DOC-E-024 |
| DOC-BR-027 | Active links are reconciled to the owning module's object status and unresolved links are routed for resolution. | Links | Reconciliation | DOC-E-024 |
| DOC-BR-028 | Access is denied by default when no valid grant applies. | Access | Decision | DOC-E-011 |
| DOC-BR-029 | A DENY entry overrides any ALLOW entry for the same permission, including an inherited allow. | Access | Decision | DOC-E-011 |
| DOC-BR-030 | An internal actor's clearance must be at least the document classification for access. | Access | Decision | DOC-E-010 |
| DOC-BR-031 | Reclassification requires approval, a reason, and re-evaluation of active shares and grants. | Classification | Approval | DOC-E-009 |
| DOC-BR-032 | Confidential and restricted access is reviewed periodically and each grant is confirmed or revoked. | Access | Review | DOC-E-011 |
| DOC-BR-033 | An external share names the recipient, purpose, pinned version, validity period, and download limit. | Sharing | Save | DOC-E-012 |
| DOC-BR-034 | A share at or above the configured approval classification requires approval by an authorized approver. | Sharing | Approval | DOC-E-013 |
| DOC-BR-035 | Revocation and expiry take effect immediately and are audited. | Sharing | Access | DOC-E-014 |
| DOC-BR-036 | A signature request pins one version and names authorized signers, order, and due time. | Signatures | Send | DOC-E-015 |
| DOC-BR-037 | Signature evidence records the signed hash, certificate reference, signed time, and evidence hash. | Signatures | Record | DOC-E-016 |
| DOC-BR-038 | Verification compares the signed hash with the version hash and records method, actor, and result. | Signatures | Verify | DOC-E-016 |
| DOC-BR-039 | A record-governed document has a retention schedule, trigger event, trigger date, and end date. | Retention | Save | DOC-E-018 |
| DOC-BR-040 | A legal hold suspends disposal for every document in its scope. | Hold | Lifecycle | DOC-E-019 |
| DOC-BR-041 | A hold release requires Legal Counsel approval and a reason. | Hold | Release | DOC-E-021 |
| DOC-BR-042 | A disposition case verifies retention end, hold, object links, and classification before a decision. | Disposition | Review | DOC-E-020 |
| DOC-BR-043 | Disposal requires an approved case, a current hold check, and a disposal certificate. | Disposition | Execute | DOC-E-019, DOC-E-029 |
| DOC-BR-044 | An import reconciles to its manifest and is idempotent by manifest hash. | Import | Apply | DOC-E-022 |
| DOC-BR-045 | An export is reconciled to its manifest and approved when it contains a RESTRICTED document. | Export | Release | DOC-E-023 |
| DOC-BR-046 | Search returns only documents the actor may read. | Search | Query | DOC-E-011 |
| DOC-BR-047 | Search descriptors are documented, indexed within the configured deadline, and flagged stale when overdue. | Search | Monitoring | DOC-E-027 |
| DOC-BR-048 | The audit trail is append-only and covers every controlled action. | Audit | All | DOC-E-028 |
| DOC-BR-049 | Finance evidence registration validates the source object and content hash before creating a link. | Interfaces | Intake | DOC-E-003, DOC-E-024 |
| DOC-BR-050 | A GED-owned document reference is read-only in DOC and is never versioned, retained, or disposed of by DOC. | Boundary | All | DOC-E-008 |
| DOC-BR-051 | A degraded mode is recorded on every affected result and retained for later completion. | Degraded mode | All | DOC-E-028 |
| DOC-BR-052 | Metadata completeness is computed from mandatory attributes only and compared with the configured threshold. | Metadata | Save | DOC-E-030 |

### 4.2 Calculation Rules

#### DOC-CALC-001 — Version label

**Formula:**

```text
IF type.version_scheme = SEQUENTIAL THEN
  label := "V" + PAD(next_sequence, 4)
ELSE
  IF current is empty THEN
    major := 1; minor := 0
  ELSE IF change_class = EDITORIAL THEN
    major := current.major; minor := current.minor + 1
  ELSE IF change_class = SUBSTANTIVE AND type.major_on_approval THEN
    major := current.major + 1; minor := 0
  ELSE
    major := current.major; minor := current.minor + 1
  END IF
  label := major + "." + minor
END IF
```

**Rounding:** None; version components and sequence numbers are integers.

**Example:** Current 2.3 with `EDITORIAL` → 2.4. Current 2.4 with `SUBSTANTIVE` and
`major_on_approval = true` → 3.0. A first version is 1.0. Under the `SEQUENTIAL` scheme the third
version is `V0003`.

**Edge cases:** A `SUBSTANTIVE` change on a type with `major_on_approval = false` increments the
minor and records the approval note. Editorial 9.9 becomes 9.10, not 10.0. A restored version uses
the next label, never a reused label.

#### DOC-CALC-002 — Retention end date

**Formula:**

```text
retention_end_date := ADD_CALENDAR(trigger_date, retention_years, retention_months)
disposal_eligible_date := retention_end_date + 1 day
```

`ADD_CALENDAR` adds whole years and then whole months to the trigger date, clamping the day to the
last day of the resulting month.

**Rounding:** None; the result is a calendar date in the tenant's configured time zone.

**Example:** Trigger 2026-12-31, retention 7 years 0 months → retention end 2033-12-31; disposal
eligible 2034-01-01.

**Edge cases:** 2028-02-29 plus 1 year → 2029-02-28. 2026-01-31 plus 1 month → 2026-02-28. A zero or
negative period is rejected by DOC-BR-039. The trigger date is immutable once recorded; an extension
requires an approved schedule change.

#### DOC-CALC-003 — Disposition eligibility date

**Formula:**

```text
IF an ACTIVE legal hold covers the document THEN eligible := false
ELSE IF an ACTIVE object link refers to an open object and the schedule depends on object closure
     THEN eligible := false
ELSE eligibility_date := MAX(retention_end_date + 1 day,
                              MAX(released_date + 1 day for holds released after retention_end_date))
     eligible := (review_date >= eligibility_date)
```

**Rounding:** Date arithmetic only.

**Example:** Retention end 2026-06-30; a hold released on 2026-10-15; review on 2026-12-09 →
eligibility date 2026-10-16 and the document is eligible.

**Edge cases:** A document with no schedule is not eligible. A disposed document is terminal. A new
hold placed after eligibility moves the document back to `SUSPENDED`.

#### DOC-CALC-004 — Metadata completeness

**Formula:**

```text
score_percent := ROUND_HALF_UP(100 × COUNT(present mandatory attributes)
                               / COUNT(mandatory attributes), 1)
```

**Rounding:** Half-up to one decimal place; the value is an exact decimal.

**Example:** 9 mandatory attributes with 8 present → `ROUND_HALF_UP(800 / 9, 1)` = 88.9 percent.

**Edge cases:** Optional attributes never reduce the score. A type with no mandatory attribute is
invalid by DOC-BR-003. A duplicated attribute name counts once. A missing value and an empty string
are both absent.

#### DOC-CALC-005 — External share expiry

**Formula:**

```text
IF requested_until is empty THEN
  valid_until := END_OF_DAY(valid_from + configured_default_days)
ELSE
  valid_until := MIN(requested_until, END_OF_DAY(valid_from + configured_maximum_days))
```

**Rounding:** To the second; the tenant's configured time zone determines the end of day.

**Example:** `valid_from` 2026-12-09 09:00, default 7 days → `valid_until` 2026-12-16 23:59:59.

**Edge cases:** A requested expiry before `valid_from` is rejected with DOC-E-012. A maximum of 30
days caps a 45-day request. The share is `EXPIRED` at the first instant after `valid_until`.

#### DOC-CALC-006 — Signature evidence integrity

**Formula:**

```text
valid := (signed_content_hash = version.content_hash)
         AND (signer_ref is an authorized signer of the request)
         AND (signed_at is inside the request window)
         AND (certificate_reference is confirmed)
evidence_hash := DIGEST(canonical(signer_ref, version_id, signed_content_hash,
                                  certificate_ref, signed_at))
```

**Rounding:** None. The digest uses the configured method and is a 64-character hexadecimal string.

**Example:** Version hash `a3…9f`; evidence signed hash `a3…9f`; authorized signer; certificate
confirmed → `VALID`. A different signed hash → `INVALID` with DOC-E-016.

**Edge cases:** A missing timestamp reference makes the evidence `UNVERIFIED`, not valid. A certificate
that cannot be checked leaves the evidence `UNVERIFIED` until manual confirmation. Evidence is never
rewritten; a re-verification adds a new result.

#### DOC-CALC-007 — Search index coverage

**Formula:**

```text
eligible := documents in ACTIVE or ARCHIVED status with index_status <> EXCLUDED
coverage_percent := ROUND_HALF_UP(100 × COUNT(index_status = INDEXED) / COUNT(eligible), 1)
```

**Rounding:** Half-up to one decimal place.

**Example:** 10,000 eligible documents and 9,850 indexed → 98.5 percent coverage.

**Edge cases:** A `STALE` document is counted as not indexed. A `RESTRICTED` document contributes its
permitted descriptors only. Zero eligible documents reports 100.0 percent with a zero population
count.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| DOC-VR-001 | Type code is unique and the effective period is valid. | DOC-E-001 |
| DOC-VR-002 | Record-governed type has a retention schedule and a numbering pattern. | DOC-E-002 |
| DOC-VR-003 | Mandatory metadata values are present and non-empty. | DOC-E-003 |
| DOC-VR-004 | Content hash is 64 hexadecimal characters and matches the stored content. | DOC-E-003 |
| DOC-VR-005 | Duplicate check completed before registration. | DOC-E-004 |
| DOC-VR-006 | Check-out owner and expiry are present. | DOC-E-005 |
| DOC-VR-007 | Base version is the current version. | DOC-E-007 |
| DOC-VR-008 | Target version is not withdrawn or disposed. | DOC-E-008 |
| DOC-VR-009 | Classification is permitted for the actor and the folder floor. | DOC-E-009 |
| DOC-VR-010 | Actor clearance is at least the document classification. | DOC-E-010 |
| DOC-VR-011 | Share expiry is within the configured maximum. | DOC-E-012 |
| DOC-VR-012 | Signature request has an authorized signer and a pinned version. | DOC-E-015, DOC-E-017 |
| DOC-VR-013 | Signed hash equals the pinned version hash. | DOC-E-016 |
| DOC-VR-014 | Retention schedule and trigger date are present for a governed document. | DOC-E-018 |
| DOC-VR-015 | Disposal case is approved and the hold check is current. | DOC-E-019, DOC-E-020 |
| DOC-VR-016 | Import manifest count and hash reconcile to the batch. | DOC-E-022 |
| DOC-VR-017 | Export approval exists for a RESTRICTED item. | DOC-E-023 |
| DOC-VR-018 | Object type, identifier, and role resolve at link creation. | DOC-E-024 |
| DOC-VR-019 | Folder parent chain contains no cycle and is within the depth limit. | DOC-E-026 |
| DOC-VR-020 | Index update is within the configured deadline. | DOC-E-027 |

### 4.4 Error Catalog

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| DOC-E-001 | Document type code already exists or its effective period is invalid. | "A document type with this code is already active for the stated period." | Use another code or amend the effective period of the existing type. |
| DOC-E-002 | Type is incomplete, or a record-governed type has no retention schedule. | "The document type is incomplete for its governing policy." | Complete the type or assign a retention schedule. |
| DOC-E-003 | A mandatory metadata attribute, content evidence, or provenance value is missing or invalid. | "Required document information is missing or the content evidence is invalid." | Supply the missing value or re-capture the content. |
| DOC-E-004 | Content hash matches an active document of the same type and legal entity within the duplicate window. | "This document appears to be a duplicate of an existing document." | Open the existing document or record an approved override. |
| DOC-E-005 | Check-out is held by another actor, or the check-in actor is not the lock owner. | "The document is checked out by another user." | Wait for the lock to expire or ask a document controller to cancel it. |
| DOC-E-006 | Check-out expiry has passed. | "The check-out has expired." | Release the expired lock and check the document out again. |
| DOC-E-007 | The base version is no longer current. | "The version you are editing has been superseded." | Rebase on the current version or ask the owner to review the conflict. |
| DOC-E-008 | The record is immutable, withdrawn, disposed, or owned by GED. | "This record cannot be changed in its current state." | Use a new version, restore, or route the request to the owning module. |
| DOC-E-009 | Classification is not permitted for the actor, or it is lower than the folder floor. | "The classification is not permitted for this document or folder." | Request approval for the classification or choose a permitted folder. |
| DOC-E-010 | Actor clearance is lower than the document classification. | "Your clearance does not permit access to this document." | Request a clearance review or an approved time-limited grant. |
| DOC-E-011 | No valid grant applies, or an explicit deny applies. | "You do not have access to this document." | Request access from the document owner. |
| DOC-E-012 | Share expiry exceeds the configured maximum or precedes its start. | "The sharing period is outside the permitted range." | Shorten the period or request a policy exception. |
| DOC-E-013 | A share at or above the configured approval classification lacks the required approval. | "This share requires approval before it can be activated." | Route the share to the authorized approver. |
| DOC-E-014 | Share is expired, revoked, denied, or at its download limit. | "This share is no longer valid." | Request a new share with a stated purpose. |
| DOC-E-015 | Signature request lacks a signer, a pinned version, or a due time. | "The signature request is incomplete." | Complete the signer and version details. |
| DOC-E-016 | Signed hash, certificate, timestamp, or evidence hash does not verify. | "The signature evidence does not match the signed document." | Re-verify with the provider; do not treat the document as signed. |
| DOC-E-017 | Signer is not authorized for the document or role. | "The signer is not authorized for this document." | Replace the signer or obtain an authorization. |
| DOC-E-018 | Retention schedule or trigger date is missing. | "A retention schedule is required for this document." | Assign an active schedule and record the trigger. |
| DOC-E-019 | An active legal hold covers the document, or the hold scope is empty. | "A legal hold prevents this action." | Keep the document and route the request to Legal Counsel. |
| DOC-E-020 | Retention has not ended, links remain open, or the case is not approved. | "The document is not eligible for disposal." | Complete retention, resolve links, or obtain approval. |
| DOC-E-021 | Hold release lacks Legal Counsel approval, reason, or a confirmed remaining-hold check. | "The legal hold cannot be released without legal approval." | Obtain Legal Counsel approval and record the reason. |
| DOC-E-022 | Import manifest count or hash does not reconcile. | "The import batch does not reconcile to its manifest." | Correct the manifest or the package and re-validate. |
| DOC-E-023 | Export contains a RESTRICTED item without approval, or package integrity fails. | "The export is not permitted or the package failed integrity verification." | Obtain approval or rebuild the package. |
| DOC-E-024 | Object reference does not resolve, the role is not permitted, the link is duplicated, or the link is unauthorized. | "The business object reference or link is not valid." | Correct the object reference or route the link for review. |
| DOC-E-025 | Template is not approved, not effective, or retired. | "The document template is not available for use." | Use an approved template version. |
| DOC-E-026 | Folder creates a cycle or exceeds the depth limit. | "The folder cannot be placed at this position." | Choose another parent folder. |
| DOC-E-027 | Search index update is overdue. | "Search information for this document is out of date." | Re-index the document and confirm coverage. |
| DOC-E-028 | Audit entry is missing, altered, or cannot be read. | "The audit evidence for this action is incomplete." | Escalate to the compliance officer and restore from the evidence record. |
| DOC-E-029 | Disposal certificate or execution evidence is incomplete. | "The disposal cannot be completed without a certificate." | Complete the certificate and approval evidence. |
| DOC-E-030 | Metadata completeness is below the configured threshold. | "Required document metadata is incomplete." | Complete the missing attributes or record an approved exception. |

---

## 5. Algorithms

### 5.1 DOC-ALG-001 — Register and classify a document

**Inputs:** Document type, title, legal entity, owner, folder, classification, metadata values,
content reference, content hash, source, actor, tenant metadata enforcement and threshold.

**Outputs:** A registered `Document` with version 1.0, or a business error.

**Preconditions:** The type is active and effective; the folder is active; the actor may create in
the folder.

**Postconditions:** A document and its initial version exist, content evidence is stored, the audit
trail has an entry, and no duplicate active document exists for the same content scope.

```text
STEPS:
  1. LET type := ACTIVE DocumentType FOR type_id AND effective_on(today)
     IF type = null THEN RAISE DOC-E-002
  2. LET folder := ACTIVE Folder FOR folder_id
     IF folder = null THEN RAISE DOC-E-009
  3. IF classification < folder.classification_floor THEN RAISE DOC-E-009
  4. LET required := type.required_metadata
     LET present := metadata values that are non-empty AND named in required
     LET completeness := ROUND_HALF_UP(100 × COUNT(present) / COUNT(required), 1)
     IF COUNT(present) < COUNT(required) THEN
        IF enforcement = STRICT THEN RAISE DOC-E-003
        ELSE RECORD warning DOC-E-030
     IF completeness < configured_threshold AND enforcement = STRICT THEN RAISE DOC-E-030
  5. IF content_hash IS EMPTY OR NOT valid_digest(content_hash) THEN RAISE DOC-E-003
  6. LET duplicate := FIND Document
        WHERE content_hash = content_hash
          AND document_type_id = type_id
          AND legal_entity_id = legal_entity_id
          AND status IN (REGISTERED, ACTIVE)
          AND within_window(created_at, configured_duplicate_window)
     IF duplicate EXISTS AND override IS EMPTY THEN RAISE DOC-E-004
  7. LET number := next_number(type.numbering_pattern, legal_entity_id)
  8. CREATE Document{status: REGISTERED, classification, index_status: PENDING, ...}
  9. CREATE DocumentVersion{document_id, version_label: "1.0", major: 1, minor: 0,
        content_hash, source, change_class: INITIAL, status: DRAFT, base_version_id: null}
 10. SET Document.current_version_id := version.version_id
 11. ASSIGN retention from type.retention_schedule_id when record-governed
     IF record-governed AND schedule = null THEN RAISE DOC-E-018
 12. APPEND AuditEntry{action: REGISTER, document_id, actor, time, evidence_hash}
 13. PUBLISH evt.doc.document.registered
 14. RETURN document
```

**Errors:** DOC-E-002, DOC-E-003, DOC-E-004, DOC-E-009, DOC-E-018, DOC-E-030.

**Example:** Type `CONTRACT` has 9 mandatory attributes; 8 are supplied, so completeness is 88.9
percent. The configured threshold is 100 percent with `STRICT` enforcement, so the registration is
rejected with DOC-E-003 until `document_date` is supplied. When supplied, version 1.0 is created and
the document is registered.

### 5.2 DOC-ALG-002 — Decide access to a document

**Inputs:** Actor, actor roles, clearance, document, folder ancestor chain, access control entries,
active external shares, requested action.

**Outputs:** An access decision of `ALLOW` or `DENY`, the controlling rule, and an audit obligation.

**Preconditions:** The document exists; the actor is identified.

**Postconditions:** A decision is returned without revealing content; every confidential denial and
every restricted access is audited.

```text
STEPS:
  1. IF actor = null THEN RETURN DENY(reason: unauthenticated)
  2. LET required_permission := READ when action IN (VIEW, PRINT) ELSE action
     LET entries := ACTIVE AccessControlEntries FOR document AND its folder ancestors
  3. IF ANY entry WHERE effect = DENY AND permission = required_permission
        AND actor matches entry.actor AND within_validity(entry)
     THEN RETURN DENY(entry, DOC-E-011)
  4. IF actor.type = EXTERNAL THEN
        LET share := ACTIVE ExternalShare FOR document
             WHERE recipient matches actor
               AND within_validity(share)
               AND download_count < max_downloads
               AND document.classification <= classification_at_share
        IF share = null THEN RETURN DENY(reason: no valid share, DOC-E-014)
        RETURN ALLOW(share, audit: required)
  5. IF clearance < document.classification THEN RETURN DENY(DOC-E-010)
  6. LET allowed := ANY entry WHERE effect = ALLOW AND permission = required_permission
        AND actor matches entry.actor AND within_validity(entry)
  7. IF document.owner_actor_id = actor.id AND action IN (READ, DOWNLOAD, EDIT, MANAGE)
     THEN RETURN ALLOW(owner)
  8. IF allowed THEN RETURN ALLOW(entry, audit: action IN (VIEW, DOWNLOAD, PRINT))
  9. RETURN DENY(reason: default deny, DOC-E-011)
```

**Errors:** DOC-E-010, DOC-E-011, DOC-E-014.

**Example:** A `RESTRICTED` document is requested by an actor with `CONFIDENTIAL` clearance and an
inherited `READ` allow from the folder. Step 3 finds no deny, step 5 denies because clearance is
lower, and the result is `DENY` with DOC-E-010. A compliance officer with `RESTRICTED` clearance and
the same inherited allow receives `ALLOW` and the access is audited.

### 5.3 DOC-ALG-003 — Compute retention and disposition eligibility

**Inputs:** Document, retention schedule, trigger date, active holds, active object links, review
date, released holds.

**Outputs:** Retention end date, eligibility date, eligibility decision, and blocking reasons.

**Preconditions:** The document has a retention schedule and a trigger date.

**Postconditions:** The document's retention fields are current and no disposal proceeds while a
blocking condition exists.

```text
STEPS:
  1. IF schedule = null OR trigger_date = null THEN RAISE DOC-E-018
  2. LET end := ADD_CALENDAR(trigger_date, schedule.retention_years,
                             schedule.retention_months)          // DOC-CALC-002
  3. SET document.retention_end_date := end
  4. LET holds := ACTIVE LegalHold WHERE document IN hold.scope
  5. IF holds IS NOT EMPTY THEN
        RETURN NOT_ELIGIBLE(eligibility_date: null, reason: DOC-E-019)
  6. LET open_links := ACTIVE ObjectLink WHERE document_id = document.id
        AND object status = OPEN AND schedule.trigger_event = OBJECT_CLOSED
     IF open_links IS NOT EMPTY THEN
        RETURN NOT_ELIGIBLE(reason: DOC-E-024)
  7. LET released_later := MAX(released_date + 1 day) FOR released holds
        WHERE released_date > end
  8. LET eligibility_date := MAX(end + 1 day, released_later)
  9. IF review_date < eligibility_date THEN
        RETURN NOT_ELIGIBLE(eligibility_date, reason: DOC-E-020)
 10. RETURN ELIGIBLE(eligibility_date)
```

**Errors:** DOC-E-018, DOC-E-019, DOC-E-020, DOC-E-024.

**Example:** Trigger date 2026-12-31 with a 7-year schedule produces retention end 2033-12-31 and
eligibility date 2034-01-01. A hold released on 2034-03-01 moves eligibility to 2034-03-02.

### 5.4 DOC-ALG-004 — Apply and release a legal hold

**Inputs:** Hold scope, matter reference, reason, authority, actor, release request and legal
approval.

**Outputs:** An active or released hold, updated document hold flags, and suspended or resumed
disposition cases.

**Preconditions:** The actor is authorized; the scope resolves to at least one document; a release
has Legal Counsel approval.

**Postconditions:** No document in an active hold scope can be disposed of; a release resumes review.

```text
STEPS:
  1. IF scope_value IS EMPTY THEN RAISE DOC-E-019
  2. LET documents := RESOLVE_SCOPE(scope_type, scope_value)
     IF documents IS EMPTY THEN RAISE DOC-E-019
  3. IF action = PLACE THEN
        CREATE LegalHold{status: ACTIVE, placed_by, placed_at, ...}
        FOR EACH document IN documents:
            SET document.legal_hold_flag := true
            FOR EACH open DispositionCase FOR document:
                SET case.status := SUSPENDED
        APPEND AuditEntry{action: HOLD}
        PUBLISH evt.doc.hold.placed
        RETURN hold
  4. IF action = RELEASE THEN
        IF legal_approval_ref IS EMPTY OR actor.role <> Legal Counsel THEN RAISE DOC-E-021
        SET hold.status := RELEASED; hold.released_at := now; hold.release_reason := reason
        FOR EACH document IN documents:
            IF NO OTHER ACTIVE hold covers document THEN
                SET document.legal_hold_flag := false
                FOR EACH SUSPENDED case FOR document:
                    SET case.status := UNDER_REVIEW
        APPEND AuditEntry{action: RELEASE}
        PUBLISH evt.doc.hold.released
        RETURN hold
```

**Errors:** DOC-E-019, DOC-E-021.

**Example:** A hold is placed on folder `Legal/Dispute-2026` containing 42 documents and 3 open
disposition cases. All 42 documents are flagged and all 3 cases are `SUSPENDED`. When Legal Counsel
releases the hold, the 3 cases return to `UNDER_REVIEW` and eligibility is recalculated.

### 5.5 DOC-ALG-005 — Publish a document version

**Inputs:** Document, checked-out version, content reference, content hash, change class, actor.

**Outputs:** A new current version and a superseded prior version.

**Preconditions:** The actor holds the check-out; the lock is unexpired; the content hash verifies.

**Postconditions:** Exactly one designated current version exists; the prior version is immutable and
retained.

```text
STEPS:
  1. LET current := DESIGNATED DocumentVersion FOR document
       WHERE status IN (CURRENT, CHECKED_OUT)
     IF current = null THEN RAISE DOC-E-007
  2. IF current.status = CHECKED_OUT AND current.checked_out_by <> actor THEN RAISE DOC-E-005
  3. IF current.status = CHECKED_OUT AND current.check_out_expires_at < now THEN RAISE DOC-E-006
  4. IF NOT verify_hash(content_ref, content_hash) THEN RAISE DOC-E-003
  5. LET label := CALCULATE_VERSION_LABEL(current, change_class,
                    document.type.version_scheme,
                    document.type.major_on_approval)              // DOC-CALC-001
  6. CREATE DocumentVersion{document_id, version_label: label, content_hash,
        change_class, status: CURRENT, base_version_id: current.version_id}
  7. SET current.status := SUPERSEDED
  8. SET document.current_version_id := new_version.version_id
  9. SET document.index_status := PENDING
 10. APPEND AuditEntry{action: VERSION, document_id, before: current.version_label,
        after: label, actor, evidence_hash}
 11. PUBLISH evt.doc.document.versioned
 12. RETURN new_version
```

**Errors:** DOC-E-003, DOC-E-005, DOC-E-006, DOC-E-007.

**Example:** Version 2.3 is checked out by the author. The author checks in an `EDITORIAL` change
whose hash verifies, producing version 2.4. Version 2.3 becomes `SUPERSEDED`; both remain readable.
A `SUBSTANTIVE` check-in after 2.4 produces 3.0 because `major_on_approval` is true.

### 5.6 DOC-ALG-006 — Validate e-signature evidence

**Inputs:** Signature request, pinned version, signer evidence, certificate confirmation, request
window.

**Outputs:** Evidence status `VALID`, `INVALID`, or `UNVERIFIED`; request status.

**Preconditions:** The request exists and the signer is expected.

**Postconditions:** Evidence is immutable; the request completes only when every required signer has
valid evidence.

```text
STEPS:
  1. IF request.status IN (CANCELLED, DECLINED, EXPIRED) THEN RAISE DOC-E-015
  2. IF signer_ref NOT IN request.signers THEN RAISE DOC-E-017
  3. IF evidence.signed_content_hash <> version.content_hash THEN
        SET evidence.verification_status := INVALID
        APPEND AuditEntry{action: SIGNATURE, reason: DOC-E-016}
        IF request.status = COMPLETED THEN
            SET request.status := INVALIDATED
            PUBLISH evt.doc.signature.invalidated
        RAISE DOC-E-016
  4. IF certificate_confirmed = false OR evidence.signed_at outside request.window THEN
        SET evidence.verification_status := UNVERIFIED
        RETURN request.status unchanged
  5. SET evidence.verification_status := VALID
     SET evidence.verified_by := actor; evidence.verified_at := now
  6. LET valid_count := COUNT(VALID evidence FOR request)
  7. IF valid_count = COUNT(request.signers) THEN
        SET request.status := COMPLETED; request.completed_at := now
        PUBLISH evt.doc.signature.completed
     ELSE
        SET request.status := PARTIALLY_SIGNED
  8. APPEND AuditEntry{action: SIGNATURE, object: evidence}
  9. RETURN evidence.verification_status
```

**Errors:** DOC-E-015, DOC-E-016, DOC-E-017.

**Example:** A request has two sequential signers. The first returns a matching hash and a confirmed
certificate, so the request becomes `PARTIALLY_SIGNED`. The second returns a matching hash, so the
request becomes `COMPLETED` and `evt.doc.signature.completed` is published. A later content change
makes both evidence records `INVALID` and publishes `evt.doc.signature.invalidated`.

### 5.7 DOC-ALG-007 — Build an export package

**Inputs:** Selected documents, descriptor fields, actor, approval reference, export purpose.

**Outputs:** A package manifest, a `TransferBatch` in export direction, and a package hash.

**Preconditions:** The actor may read every selected document; approval exists for any `RESTRICTED`
item.

**Postconditions:** The manifest count and hash reconcile to the package; no unreadable document is
included.

```text
STEPS:
  1. FOR EACH document IN selection:
        IF NOT permitted(actor, document, EXPORT) THEN RAISE DOC-E-011
        IF document.status = DISPOSED THEN SKIP
  2. IF ANY document.classification = RESTRICTED AND approval_ref IS EMPTY
     THEN RAISE DOC-E-023
  3. LET items := []
     FOR EACH document IN selection:
        LET version := DESIGNATED DocumentVersion FOR document
             WHERE status IN (CURRENT, CHECKED_OUT)
        APPEND {document_id, version_label, content_hash, size, metadata} TO items
  4. LET manifest := {tenant_id, generated_at, item_count: COUNT(items),
        items, purpose, approved_by}
  5. LET manifest_hash := DIGEST(canonical(manifest))
  6. LET package_ref := STORE_PACKAGE(items, manifest)
  7. CREATE TransferBatch{direction: EXPORT, manifest_hash, item_count: COUNT(items),
        success_count: COUNT(items), error_count: 0, status: APPLIED,
        approved_by, package_ref}
  8. APPEND AuditEntry{action: EXPORT, actor, evidence_hash: manifest_hash}
  9. PUBLISH evt.doc.document.exported
 10. RETURN package_ref, manifest_hash
```

**Errors:** DOC-E-011, DOC-E-023.

**Example:** An auditor exports 50 documents, 2 of them `RESTRICTED`, with approval reference
`LEGAL-2026-014`. The manifest lists 50 items and hash `7c…2a`; the batch records 50 successes and 0
errors. A package whose recomputed hash differs is rejected with DOC-E-023.

### 5.8 DOC-ALG-008 — Dispose of a document

**Inputs:** Approved disposition case, document, retention fields, active holds, actor, disposal
method, certificate input.

**Outputs:** A disposed document, a disposal certificate, retained evidence metadata, and an audit
entry.

**Preconditions:** The case is approved; eligibility is current; the actor is authorized.

**Postconditions:** Content is destroyed; metadata, audit trail, links, and certificate are retained;
no further version can be created.

```text
STEPS:
  1. IF case.status <> APPROVED THEN RAISE DOC-E-020
  2. IF case.eligibility_date > today THEN RAISE DOC-E-020
  3. LET holds := ACTIVE LegalHold WHERE document IN hold.scope
     IF holds IS NOT EMPTY THEN
        SET case.status := SUSPENDED
        RAISE DOC-E-019
  4. IF certificate_input IS EMPTY THEN RAISE DOC-E-029
  5. SET document.status := PENDING_DISPOSAL
  6. DESTROY content for every version of document
     SET version.status := WITHDRAWN FOR every version
  7. SET document.status := DISPOSED
     SET document.current_version_id := null
     SET document.legal_hold_flag := false
  8. CREATE DisposalCertificate{case_id, document_id, method, executed_at,
        approved_by, manifest_hash}
  9. SET case.status := EXECUTED; case.executed_at := now
     SET case.certificate_ref := certificate.certificate_id
 10. APPEND AuditEntry{action: DISPOSE, document_id, certificate_ref, evidence_hash}
 11. PUBLISH evt.doc.document.disposed
 12. RETURN certificate
```

**Errors:** DOC-E-019, DOC-E-020, DOC-E-029.

**Example:** A document with retention end 2026-06-30 and an approved case is disposed on 2026-12-09
after a final hold check. Its content and all versions are destroyed; its metadata, links, audit
trail, and certificate remain. The disposition case becomes `EXECUTED`.

---

## 6. End-to-End Processes

### 6.1 DOC-PROC-001 — Document intake and classification

| Step | Actor | Action | Evidence |
|---|---|---|---|
| 1 | Document Controller | Identify the document type and the effective metadata set. | Type version and effective date. |
| 2 | Author or Contributor | Capture the content and record its hash, size, format, and provenance. | Content evidence. |
| 3 | Document Controller | Complete mandatory metadata and compute completeness. | Metadata change history and score. |
| 4 | Document Owner | Confirm the classification and any sensitivity flags. | Classification decision. |
| 5 | Document Controller | File the document and create the required object links. | Folder, link, and audit entries. |
| 6 | Records Manager | Assign the retention schedule and trigger date where the type is governed. | Retention end date. |
| 7 | DOC | Index the permitted descriptors and publish the registration event. | Index status and `evt.doc.document.registered`. |

The process ends when the document is `ACTIVE`, searchable within the configured deadline, and linked
to at least one business object where the type requires a link.

### 6.2 DOC-PROC-002 — Controlled revision and approval

| Step | Actor | Action | Evidence |
|---|---|---|---|
| 1 | Author or Contributor | Check out the current version and state the reason. | Check-out lock. |
| 2 | Author or Contributor | Produce the new content and check it in with a change class. | New version and content hash. |
| 3 | Document Owner | Review the new version and classify the change as editorial or substantive. | Review note. |
| 4 | Business Approver | Approve a substantive change where the type requires approval. | Approval reference. |
| 5 | Document Owner | Designate the current version. | Superseded prior version. |
| 6 | DOC | Re-index, audit, and publish the version event. | `evt.doc.document.versioned`. |

An expired lock or a superseded base stops the process with DOC-E-006 or DOC-E-007 and requires a
rebase before approval.

### 6.3 DOC-PROC-003 — Finance evidence attachment

| Step | Actor | Action | Evidence |
|---|---|---|---|
| 1 | GNL, ACP, or ACR | Commit the journal or invoice and call DOC with the source event and content hash. | Source event and hash. |
| 2 | DOC | Validate the object reference, type, hash, and duplicate window. | Validation result. |
| 3 | DOC | Create the evidence document or return the existing idempotent reference. | Document and version identifiers. |
| 4 | DOC | Link the document with role `EVIDENCE` and publish the link event. | `ObjectLink` and `evt.doc.document.linked`. |
| 5 | Source module | Store the returned document reference on the transaction. | Stored reference. |
| 6 | Internal Auditor | Reconcile the evidence register to the transaction register. | Reconciliation report. |

If DOC is unavailable, the source module retains a pending evidence reference and completes the
registration later; the posting itself is never blocked by DOC.

### 6.4 DOC-PROC-004 — External sharing of a confidential document

| Step | Actor | Action | Evidence |
|---|---|---|---|
| 1 | Document Owner | Create the share with recipient, purpose, pinned version, expiry, and download limit. | Share request. |
| 2 | Compliance Officer | Confirm the purpose and classification. | Review note. |
| 3 | Data Protection Officer | Approve where personal data is included. | Approval reference. |
| 4 | Business Approver | Approve the share within the approval matrix. | Approval. |
| 5 | DOC | Activate the share at its start time and record recipient access. | Share status and access log. |
| 6 | Document Owner | Revoke the share at the end of the purpose or when the risk changes. | Revocation record and `evt.doc.share.revoked`. |

A share that reaches its expiry or download limit becomes unusable without further approval.

### 6.5 DOC-PROC-005 — Retention, legal hold, and disposal

| Step | Actor | Action | Evidence |
|---|---|---|---|
| 1 | Records Manager | Assign the schedule and trigger date at registration or at the trigger event. | Retention fields. |
| 2 | DOC | Calculate the retention end and open a review when due. | Disposition case. |
| 3 | Legal Counsel | Place a hold where litigation, investigation, or a regulatory request exists. | Hold record and suspended cases. |
| 4 | Records Manager | Review eligibility, links, and classification with the case reviewer. | Review evidence. |
| 5 | Business Approver | Approve or reject the proposed disposal. | Decision and reason. |
| 6 | Records Manager | Execute the approved disposal and issue the certificate. | Certificate and `evt.doc.document.disposed`. |
| 7 | Internal Auditor | Verify that metadata, audit, and certificates remain after content destruction. | Disposal audit report. |

A hold placed at any point before execution suspends the case. Disposal never proceeds on an
unresolved link or an expired approval.

### 6.6 DOC-PROC-006 — Signature ceremony

| Step | Actor | Action | Evidence |
|---|---|---|---|
| 1 | Document Owner | Create the request, pin the version, name signers, and set the order and due time. | Signature request. |
| 2 | DOC | Send the request directly or through the signature provider. | Provider reference or manual dispatch record. |
| 3 | Signature Provider | Perform the ceremony and return signer evidence. | Certificate and timestamp references. |
| 4 | DOC | Validate the signed hash against the pinned version and record evidence. | `SignatureEvidence`. |
| 5 | Document Controller | Verify the evidence and resolve any `UNVERIFIED` result. | Verification record. |
| 6 | DOC | Complete the request when every required signer is valid and publish the event. | `evt.doc.signature.completed`. |

If the version content changes after signing, the evidence becomes `INVALID`, the request becomes
`INVALIDATED`, and `evt.doc.signature.invalidated` is published.

### 6.7 DOC-PROC-007 — Import and migration

| Step | Actor | Action | Evidence |
|---|---|---|---|
| 1 | Document Controller | Prepare the manifest, metadata mapping, and content hashes. | Manifest. |
| 2 | DOC | Validate the manifest count, hashes, types, folders, and duplicates. | Validation result. |
| 3 | Records Manager | Approve the batch where the source or classification requires it. | Approval. |
| 4 | DOC | Apply valid items and record success and error counts. | `TransferBatch`. |
| 5 | Document Controller | Resolve rejected items and re-submit only the failures. | Corrected batch. |
| 6 | Internal Auditor | Reconcile the imported population to the manifest and source inventory. | Reconciliation report. |

A replayed manifest returns the original result and creates no duplicate. A manifest that does not
reconcile is rejected before any item is applied.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: GNL, ACP, and ACR, represented by the local views in §2.2 and the
contracts in §7.2. Optional peers: HRS and GED, and the external signature provider, represented by
the local views in §2.2 and the contracts in §7.2 and §7.3. Their degraded modes are in §7.7. Every
external entity used normatively has a local view in §2.2. Every event, status, error, and convention
used normatively is defined in this file.

DOC owns documents, versions, folders, collections, links, access entries, retention schedules,
holds, shares, signature evidence, disposition cases, disposal certificates, audit entries, and
transfer batches. It does not own the business objects it links to, the employees and statutory
documents owned by HRS and GED, or the journals and invoices owned by GNL, ACP, and ACR.

| Data | Owner | DOC access | DOC write behavior |
|---|---|---|---|
| Documents, versions, folders, collections, links, access entries, retention schedules, holds, shares, signature evidence, disposition cases, audit entries, transfer batches | DOC | Read and write | DOC is the sole writer. |
| Journal, journal line, posting date, period status | GNL | Read-only object reference | Never written by DOC; evidence only. |
| Supplier invoice, payment, supplier reference | ACP | Read-only object reference | Never written by DOC; evidence only. |
| Customer invoice, receipt, customer reference | ACR | Read-only object reference | Never written by DOC; evidence only. |
| Employee reference, legal entity, manager | HRS | Read-only view | Never written by DOC. |
| Employee and dependent statutory document, expiry, verification, work eligibility | GED | Read-only reference | Never written, versioned, retained, or disposed of by DOC. |
| Orders, projects, tickets, subscriptions, stock objects | SAL, PUR, INV, EXP, PRJ, HLP, CRM, SUB | Read-only object reference | Never written by DOC. |
| Signature ceremony result, certificate, timestamp | Signature Provider | Read-only evidence | DOC records the evidence and verification result. |
| Accounts, posting templates, accounting periods | GNL | None | DOC posts nothing and owns no account or period. |

Any module may attach a document through the role-qualified object-link contract in DOC-FR-020. The
three Required finance interfaces in §7.2 are the evidence-specific paths used by GNL, ACP, and ACR;
they do not transfer ownership of the document or the transaction.

### 7.2 Required Inbound Interfaces

#### EXT-DOC-GNL-01 — Register journal evidence (v1.0.0)

- **Direction:** Inbound request/response (GNL → DOC).
- **Dependency:** Required.
- **Owner:** General Ledger (GNL).
- **Consumer:** DOC.
- **Purpose:** Register the supporting document for a posted journal and return a document reference
  and evidence link that GNL can store on the journal.
- **Trigger:** A journal is committed as posted, or a user attaches evidence during posting.
- **Request:**
  `{"tenant_id": "uuid", "source_event_id": "string", "journal_id": "uuid", "legal_entity_id": "uuid", "document_type_code": "JOURNAL_EVIDENCE", "title": "string", "content_hash": "hex64", "content_format": "string", "classification": "INTERNAL", "posted_at": "datetime", "metadata": {}}`
- **Response:** `{"document_id": "uuid", "version_id": "uuid", "link_id": "uuid", "status": "Registered|Existing"}`
- **Success result:** A document exists with the supplied hash and an `EVIDENCE` link to the journal.
- **Business errors:** DOC-E-003 invalid content evidence; DOC-E-004 duplicate content; DOC-E-024
  unresolved or duplicate link.
- **Idempotency:** The key is `tenant_id + source_event_id + content_hash`; a replay returns the
  original document, version, and link and creates no duplicate.
- **Timing:** After the journal is committed. A DOC failure never reverses the posting; GNL retains a
  pending evidence reference for later completion.
- **Standalone stub:** Accept any well-formed request, validate the hash format, store the document
  and link, return deterministic identifiers, and reject a replay of the same key only by returning
  the original identifiers.
- **Data ownership:** GNL owns the journal; DOC stores the evidence document, link, and audit.
- **Conformance scenarios:**
  1. A posted journal with a valid PDF hash registers one document and one evidence link.
  2. A replay with the same source event and hash returns the same document and creates no duplicate.
  3. A request whose hash is not 64 hexadecimal characters is rejected with DOC-E-003 and stores
     nothing.

#### EXT-DOC-ACP-01 — Register payables evidence (v1.0.0)

- **Direction:** Inbound request/response (ACP → DOC).
- **Dependency:** Required.
- **Owner:** Accounts Payable (ACP).
- **Consumer:** DOC.
- **Purpose:** Register the supplier invoice, receipt, approval, or payment evidence attached to a
  payables transaction and return a document reference and evidence link.
- **Trigger:** Supplier invoice submission, approval, posting, or payment.
- **Request:**
  `{"tenant_id": "uuid", "source_event_id": "string", "invoice_id": "uuid", "legal_entity_id": "uuid", "document_type_code": "SUPPLIER_INVOICE_EVIDENCE", "title": "string", "content_hash": "hex64", "content_format": "string", "classification": "CONFIDENTIAL", "posted_at": "datetime", "metadata": {"supplier_ref": "string", "invoice_number": "string"}}`
- **Response:** `{"document_id": "uuid", "version_id": "uuid", "link_id": "uuid", "status": "Registered|Existing"}`
- **Success result:** The evidence document is registered and linked to the supplier invoice with the
  declared role.
- **Business errors:** DOC-E-003, DOC-E-004, DOC-E-009 classification floor, DOC-E-024.
- **Idempotency:** The key is `tenant_id + source_event_id + content_hash`; a replay returns the
  original result.
- **Timing:** At invoice submission or posting; the invoice status is not changed by DOC.
- **Standalone stub:** Accept the request, store the document with the supplied metadata, link it to
  the invoice reference, and return deterministic identifiers.
- **Data ownership:** ACP owns the invoice and its status; DOC owns the evidence document and link.
- **Conformance scenarios:**
  1. A supplier invoice with a scanned PDF registers one evidence document linked with role
     `EVIDENCE`.
  2. A second registration of the same content for the same supplier invoice is rejected with
     DOC-E-004.
  3. A `CONFIDENTIAL` evidence document filed in a `RESTRICTED` folder is rejected with DOC-E-009.

#### EXT-DOC-ACR-01 — Register receivables evidence (v1.0.0)

- **Direction:** Inbound request/response (ACR → DOC).
- **Dependency:** Required.
- **Owner:** Accounts Receivable (ACR).
- **Consumer:** DOC.
- **Purpose:** Register the customer purchase order, delivery evidence, approval, or correspondence
  attached to a receivable and return a document reference and evidence link.
- **Trigger:** Customer invoice issue, approval, or receipt.
- **Request:**
  `{"tenant_id": "uuid", "source_event_id": "string", "invoice_id": "uuid", "legal_entity_id": "uuid", "document_type_code": "CUSTOMER_INVOICE_EVIDENCE", "title": "string", "content_hash": "hex64", "content_format": "string", "classification": "INTERNAL", "posted_at": "datetime", "metadata": {"customer_ref": "string", "purchase_order_ref": "string"}}`
- **Response:** `{"document_id": "uuid", "version_id": "uuid", "link_id": "uuid", "status": "Registered|Existing"}`
- **Success result:** The evidence document is registered and linked to the customer invoice.
- **Business errors:** DOC-E-003, DOC-E-004, DOC-E-009, DOC-E-024.
- **Idempotency:** The key is `tenant_id + source_event_id + content_hash`; a replay returns the
  original result.
- **Timing:** At invoice issue or receipt; no accounting effect is created by DOC.
- **Standalone stub:** Accept the request, store the document and link, and return deterministic
  identifiers.
- **Data ownership:** ACR owns the invoice and receipt; DOC owns the evidence document and link.
- **Conformance scenarios:**
  1. A customer purchase order attached to an invoice registers one linked evidence document.
  2. A replay of the same source event returns the original identifiers.
  3. An evidence document whose object reference is unknown to the stub is rejected with DOC-E-024.

### 7.2.1 Optional Inbound Interfaces

#### EXT-DOC-HRS-01 — Resolve employee and legal-entity reference (v1.0.0)

- **Direction:** Inbound response (HRS → DOC).
- **Dependency:** Optional; manual reference is the fallback.
- **Owner:** Human Resources (HRS).
- **Consumer:** DOC.
- **Purpose:** Confirm that an employee reference used in a document link or metadata value is valid
  and belongs to the stated legal entity.
- **Trigger:** Link creation, metadata validation, or access review involving an employee reference.
- **Request:** `{"tenant_id": "uuid", "employee_id": "uuid", "as_of": "date"}`
- **Response:** `{"employee_id": "uuid", "legal_entity_id": "uuid", "status": "ACTIVE|INACTIVE", "hash": "hex64"}`
- **Success result:** The employee reference is current and belongs to the stated legal entity.
- **Business errors:** DOC-E-024 unresolved employee reference.
- **Idempotency:** The key is employee and as-of date; a replay returns the same response and hash.
- **Timing:** At link creation and at access review.
- **Standalone stub:** A manual employee-reference register with the same fields.
- **Data ownership:** HRS owns the employee reference; DOC stores the confirmed reference and hash.
- **Conformance scenarios:**
  1. An active employee in the stated legal entity resolves and the link is created.
  2. An employee from another legal entity is rejected with DOC-E-024.
  3. A stale response is flagged and the manual reference is required.

#### EXT-DOC-GED-01 — Resolve employee document reference (v1.0.0)

- **Direction:** Inbound response (GED → DOC).
- **Dependency:** Optional; manual document-number reference is the fallback.
- **Owner:** GCC Employee Documents (GED).
- **Consumer:** DOC.
- **Purpose:** Confirm that a referenced statutory employee or dependent document exists, return its
  type, expiry, and status for display, and confirm that DOC holds a reference only.
- **Trigger:** Creating a `REFERENCE` link to a GED document, or a GED change event.
- **Request:** `{"tenant_id": "uuid", "employee_document_id": "uuid", "as_of": "date"}`
- **Response:** `{"employee_document_id": "uuid", "employee_id": "uuid", "document_type": "string", "expiry_date": "date", "status": "VALID|EXPIRING|EXPIRED|MISSING", "hash": "hex64"}`
- **Success result:** The reference is confirmed and DOC stores the identifier and status only.
- **Business errors:** DOC-E-024 unresolved reference; DOC-E-008 attempt to change a GED record.
- **Idempotency:** The key is the employee document identifier and as-of date; a replay returns the
  same status and hash.
- **Timing:** At reference creation and on the GED change event.
- **Standalone stub:** A manual statutory-document reference register with the same fields.
- **Data ownership:** GED owns the statutory document and its lifecycle; DOC stores a read-only
  reference and never a copy.
- **Conformance scenarios:**
  1. An existing residence-visa document resolves and a read-only reference is created.
  2. A change to the GED expiry refreshes the displayed status without changing the GED record.
  3. A DOC request to dispose of the GED record is rejected with DOC-E-008.

### 7.3 Provided Outbound Interfaces

#### EXT-DOC-SIGN-01 — Request a signature ceremony (v1.0.0)

- **Direction:** Outbound request/response (DOC → external signature provider).
- **Dependency:** Optional; manual evidence capture is the fallback.
- **Owner:** DOC.
- **Consumer:** External signature provider.
- **Purpose:** Ask the provider to perform a signature ceremony for a pinned document version and
  return per-signer evidence, certificate references, and timestamps.
- **Trigger:** A signature request is sent.
- **Request:**
  `{"tenant_id": "uuid", "request_id": "uuid", "document_hash": "hex64", "signing_mode": "SEQUENTIAL", "signers": [{"signer_ref": "string", "role": "string", "order": 1, "contact_ref": "string"}], "due_at": "datetime"}`
- **Response:**
  `{"provider_ref": "string", "status": "SENT|COMPLETED|DECLINED|EXPIRED", "evidence": [{"signer_ref": "string", "signed_at": "datetime", "signed_content_hash": "hex64", "certificate_ref": "string", "timestamp_ref": "string"}]}`
- **Success result:** The ceremony completes and DOC records evidence that verifies against the
  pinned version hash.
- **Business errors:** DOC-E-015 incomplete request; DOC-E-016 evidence mismatch; DOC-E-017
  unauthorized signer.
- **Idempotency:** The key is `request_id + document_hash`; a replay returns the same provider
  reference and does not create a second ceremony.
- **Timing:** After the request is sent and before its due time; DOC remains usable while the provider
  is unavailable.
- **Standalone stub:** A manual ceremony register that accepts the same evidence fields, marks the
  verification method `MANUAL`, and supports the same validation rules.
- **Data ownership:** The provider owns the ceremony and certificate; DOC owns the request, evidence
  record, and verification result.
- **Conformance scenarios:**
  1. A two-signer sequential request completes and both evidence records verify.
  2. A returned signed hash that differs from the pinned hash is rejected with DOC-E-016.
  3. A replay of the same request returns the original provider reference and creates no second
     ceremony.

### 7.4 Published Events

| Event | Version | Trigger | Payload | Ordering and idempotency key | Consumers |
|---|---|---|---|---|---|
| `evt.doc.document.registered` | 1.0.0 | A document is registered. | tenant, document, type, legal entity, classification, folder, hash | `tenant_id + document_id`; idempotent by document | GNL, ACP, ACR, HRS, audit |
| `evt.doc.document.versioned` | 1.0.0 | A new current version is designated. | tenant, document, version label, content hash, change class | `tenant_id + document_id + version_id` | Linked object modules, audit |
| `evt.doc.document.classified` | 1.0.0 | A document is classified or reclassified. | tenant, document, prior and new classification, approver | `tenant_id + document_id + classified_at` | Compliance, audit |
| `evt.doc.document.checkedout` | 1.0.0 | A check-out is granted or expired. | tenant, document, version, lock owner, expiry | `tenant_id + version_id + checked_out_at` | Document owner, audit |
| `evt.doc.document.checkedin` | 1.0.0 | A check-in creates a version. | tenant, document, version, base version, hash | `tenant_id + version_id` | Document owner, audit |
| `evt.doc.document.linked` | 1.0.0 | An object link is created. | tenant, document, object type, object id, role | `tenant_id + link_id` | Owning object module, audit |
| `evt.doc.link.removed` | 1.0.0 | An object link is removed. | tenant, document, object type, object id, reason | `tenant_id + link_id + removed_at` | Owning object module, audit |
| `evt.doc.share.created` | 1.0.0 | A share is activated or requested. | tenant, document, version, recipient, purpose, expiry | `tenant_id + share_id` | Compliance, audit |
| `evt.doc.share.revoked` | 1.0.0 | A share is revoked or expires. | tenant, document, share, reason | `tenant_id + share_id + revoked_at` | Compliance, audit |
| `evt.doc.signature.completed` | 1.0.0 | Every required signer has valid evidence. | tenant, document, version, request, signer count | `tenant_id + request_id` | Document owner, linked object modules, audit |
| `evt.doc.signature.invalidated` | 1.0.0 | Signature evidence no longer verifies. | tenant, document, version, request, reason | `tenant_id + request_id + invalidated_at` | Document owner, audit |
| `evt.doc.hold.placed` | 1.0.0 | A legal hold becomes active. | tenant, hold, scope, matter reference | `tenant_id + hold_id` | Compliance, records, audit |
| `evt.doc.hold.released` | 1.0.0 | A legal hold is released. | tenant, hold, scope, release reason | `tenant_id + hold_id + released_at` | Records, audit |
| `evt.doc.retention.assigned` | 1.0.0 | A retention schedule and end date are recorded. | tenant, document, schedule, trigger date, end date | `tenant_id + document_id + schedule_id` | Records, audit |
| `evt.doc.document.exported` | 1.0.0 | An export package is released. | tenant, batch, item count, manifest hash | `tenant_id + batch_id` | Auditor, records |
| `evt.doc.document.disposed` | 1.0.0 | A disposal is executed. | tenant, document, case, certificate, method | `tenant_id + case_id` | Records, audit, compliance |

Event payloads never contain document content, unmasked personal data, or credentials. A consumer
that receives an unknown event version records it as unsupported and does not act on it.

### 7.5 Consumed Events

| Event | Source | Reaction |
|---|---|---|
| `evt.gnl.journal.posted` | GNL | Check whether the journal has a linked evidence document; create a missing-evidence task that cites the journal. |
| `evt.acp.invoice.posted` | ACP | Verify the invoice evidence link and refresh the evidence register. |
| `evt.acr.invoice.posted` | ACR | Verify the invoice evidence link and refresh the evidence register. |
| `evt.hrs.employee.changed` | HRS | Refresh the employee reference used by links and access review; never copy a GED document. |
| `evt.hrs.employee.terminated` | HRS | Re-evaluate employee-linked access and schedule an access review. |
| `evt.ged.document.expired` | GED | Refresh the status of a read-only GED reference; take no custody or disposal action. |

A duplicate event is ignored by its source event identifier. An out-of-order event is applied only if
its effective time is later than the stored state; otherwise it is retained for audit and not applied.
An unknown event is recorded and ignored.

### 7.6 General Ledger Posting Contract

**DOC posts no journal entries.** It owns no ledger account, posting template, exchange rate,
accounting period, or journal sequence. No DOC action creates a debit or a credit, and no DOC status
depends on a ledger period. Evidence registered in DOC supports a posting made by GNL, ACP, or ACR,
but the evidence itself is not an accounting entry and carries no amount.

If a consumer asks DOC for a journal, the answer is always "not owned." If a document must be
accounted for, the accounting module that owns the transaction posts it; DOC stores the evidence and
the link only. The only outputs DOC provides to finance modules are document identifiers, version
identifiers, evidence hashes, and link references through §7.2. DOC exports no journal, amount,
account, period, or exchange rate.

### 7.7 Standalone and Degraded Modes

| Missing peer or provider | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| GNL | Manual journal reference and evidence upload. | Journal reference, evidence document, and pending link. | Allowed; the accounting entry is made in GNL separately. |
| ACP | Manual supplier-invoice reference and evidence upload. | Invoice reference, document, and pending link. | Allowed; evidence is completed later. |
| ACR | Manual customer-invoice reference and evidence upload. | Invoice reference, document, and pending link. | Allowed; evidence is completed later. |
| HRS | Manual employee-reference register. | Employee reference, legal entity, and source note. | Allowed; reference is advisory until confirmed. |
| GED | Manual statutory-document reference by number. | GED identifier or document number and status note. | Allowed; DOC never becomes the statutory register. |
| Signature provider | Manual signature evidence capture and manual verification. | Signed document, certificate reference, verifier, and method. | Allowed; evidence remains `UNVERIFIED` until confirmed. |

A degraded mode is recorded on every affected document, link, share, or signature evidence record and
is visible in the audit trail. DOC never presents a manual reference as a confirmed peer response.

### 7.8 Contract Test Scenarios

1. **GNL evidence:** A posted journal with a valid PDF hash registers one document, one link, and one
   `evt.doc.document.linked`; a replay returns the same identifiers.
2. **Payables evidence:** A supplier invoice registers one `EVIDENCE` document; the same content for
   the same invoice is rejected with DOC-E-004.
3. **Receivables evidence:** A customer purchase order registers one linked document; an unknown
   invoice reference is rejected with DOC-E-024.
4. **Duplicate registration:** Identical content for the same type and legal entity within the window
   is rejected with DOC-E-004; a different type is accepted.
5. **Check-out conflict:** Actor A checks out version 2.0; Actor B is rejected with DOC-E-005; after
   expiry Actor B may check out and DOC-E-006 applies to the late check-in.
6. **Version label:** Current 2.3 with `EDITORIAL` becomes 2.4; current 2.4 with `SUBSTANTIVE` becomes
   3.0; a first version is 1.0.
7. **Access decision:** A `RESTRICTED` document with a `CONFIDENTIAL` clearance is denied with
   DOC-E-010; the same actor with `RESTRICTED` clearance and a valid grant is allowed.
8. **External share:** A 45-day request against a 30-day maximum is rejected with DOC-E-012; a
   `RESTRICTED` share without approval stays `PENDING_APPROVAL`.
9. **Signature:** Two valid signers complete the request with `evt.doc.signature.completed`; a
   mismatched signed hash produces DOC-E-016 and no completion.
10. **Retention and disposal:** Trigger 2026-12-31 with 7 years ends 2033-12-31 and is eligible
    2034-01-01; a hold placed before execution blocks with DOC-E-019; disposal retains metadata and
    the certificate.

---

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| DOC-RPT-001 | Document register | Document | Period, legal entity, type, folder, status | Number, title, type, owner, classification, folder, current version, index status | Reconciles the active document population. |
| DOC-RPT-002 | Metadata completeness | Document | Period, type, folder, threshold | Required count, present count, completeness percent, missing attributes | Drives metadata remediation. |
| DOC-RPT-003 | Version history | Document × version | Document, period | Version label, change class, base version, source, hash, status, current flag | Proves the authoritative version and its lineage. |
| DOC-RPT-004 | Check-out register | Check-out | Date range, folder, owner | Document, version, lock owner, start, expiry, state, cancellation reason | Identifies stale locks and unreturned edits. |
| DOC-RPT-005 | Object link register | Link | Period, object type, role, legal entity | Document, object type, object id, role, linked by, status, source event | Reconciles evidence links to business objects. |
| DOC-RPT-006 | Access rights register | Document × grant | Period, classification, folder | Scope, actor, permission, effect, validity, granted by, reason | Supports the access review. |
| DOC-RPT-007 | Confidential and restricted access log | Access event | Period, actor, document, action | Time, actor, role, document, classification, action, purpose, outcome | Proves controlled access. |
| DOC-RPT-008 | External share register | Share | Period, recipient, status | Document, version, recipient, purpose, classification, validity, downloads, approval, status | Reconciles external exposure. |
| DOC-RPT-009 | Signature evidence register | Evidence | Period, document, status | Request, signer, signed time, signed hash, certificate, verification status, verifier | Proves signature evidence and exceptions. |
| DOC-RPT-010 | Retention and disposition due | Document | Review date, jurisdiction, schedule | Document, type, trigger event, trigger date, retention end, eligibility date, hold flag, case status | Drives the disposition calendar. |
| DOC-RPT-011 | Legal hold register | Hold | Period, scope, status | Hold number, matter, scope, reason, authority, placed by, placed at, released by, released at | Proves disposal suspension. |
| DOC-RPT-012 | Disposal register | Disposition case | Period, method, approver | Document, eligibility date, approver, method, executed at, certificate, retained evidence | Proves lawful disposal. |
| DOC-RPT-013 | Import and export reconciliation | Batch | Period, direction, status | Manifest hash, item count, success, error, approvals, package reference | Proves batch completeness and idempotency. |
| DOC-RPT-014 | Search index coverage | Index status | Date, type, folder, classification | Eligible count, indexed count, stale count, excluded count, coverage percent | Proves search completeness and freshness. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and shows the reporting period, legal entity, and
   classification scope.
2. A report total reconciles to the underlying documents, links, cases, or batches; a mismatch is an
   error and must be investigated before the report is used as evidence.
3. A report never displays content that the requesting actor may not read; restricted rows are omitted
   and the omission count is shown.
4. A historical report uses the classification, retention schedule, and access grants effective on the
   report date, not the current configuration.
5. A report that includes personal data applies the configured masking and records the export action.
6. Every report supports drill-down to the underlying document, link, case, or batch. Typical
   recipients are the Records Manager, Compliance Officer, Internal Auditor, and the responsible
   Document Owner. A total or percentage is shown with its population count.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Document registration and classification | Document Controller | Document Owner | Document Controller | Internal Auditor |
| Controlled revision | Author or Contributor | Business Approver | Document Owner | Internal Auditor |
| Access grant | Document Owner | Compliance Officer (confidential or restricted) | Document Owner | Internal Auditor |
| Reclassification | Document Owner | Compliance Officer or Data Protection Officer | Compliance Officer | Internal Auditor |
| External share | Document Owner | Business Approver; Data Protection Officer when personal data | Document Owner | Internal Auditor |
| Retention schedule | Records Manager | Compliance Officer | Records Manager | Internal Auditor |
| Legal hold | Legal Counsel | Legal Counsel | Legal Counsel | Internal Auditor |
| Disposal | Records Manager | Business Approver and Legal Counsel where required | Records Manager | Internal Auditor |
| Import and export | Document Controller | Records Manager for restricted packages | Records Manager | Internal Auditor |

No actor may approve their own reclassification, external share, disposal, or restricted export. The
person who places a legal hold may release it only with a second Legal Counsel approval where the
matter value or the configured policy requires dual control.

### 9.2 Approval Matrix

| Item | Document owner | Business approver | Compliance officer | Data protection officer | Legal counsel | Records manager |
|---|---|---|---|---|---|---|
| Substantive revision | Review | Required | Advisory | Not required | Not required | Not required |
| Reclassification to CONFIDENTIAL | Request | Not required | Required | Advisory | Not required | Not required |
| Reclassification to RESTRICTED | Request | Not required | Required | Required when personal data | Advisory | Not required |
| External share of INTERNAL | Request | Not required | Not required | Not required | Not required | Not required |
| External share of CONFIDENTIAL | Request | Required | Required | Advisory | Not required | Not required |
| External share of RESTRICTED | Request | Required | Required | Required | Advisory | Not required |
| Legal hold | Not required | Not required | Advisory | Not required | Required | Advisory |
| Disposal | Advisory | Required | Advisory | Advisory | Required when privileged or under dispute | Required |
| Export of RESTRICTED package | Request | Not required | Advisory | Advisory | Required when privileged | Required |

Thresholds and approver roles are configuration. A delegation is valid only when it is recorded, time
limited, and approved by the role that owns the approval.

### 9.3 Audit Trail

Every document, version, check-out, check-in, classification, access grant, confidential view or
download, share, link, hold, retention change, import, export, and disposal records the actor, role,
time, tenant, object, prior state, new state, reason, source, and evidence hash. The trail is
append-only and is not deleted when content is disposed of.

A classified access decision records the controlling grant or denial. A denied restricted access is
recorded without revealing the title or content beyond the minimum needed to investigate. Audit
evidence is retained for the configured audit retention period and is produced in full for an audit,
legal hold, or regulatory request.

### 9.4 Reconciliation and Period Controls

1. **Document population:** registered + active + archived + pending disposal + disposed + cancelled
   equals the total registered population for the period.
2. **Versions:** exactly one designated current version per active document; it is `CURRENT` or
   `CHECKED_OUT`, and every superseded version has a successor and a content hash.
3. **Links:** every evidence document required by a finance object has an active link, or a
   missing-evidence task is open.
4. **Retention:** every record-governed document has a schedule, trigger date, and end date; the
   disposition-due count reconciles to the open cases.
5. **Holds:** every document with an active hold is excluded from disposal; the hold register
   reconciles to the suspended cases.
6. **Disposal:** executed cases equal issued certificates; retained metadata equals disposed documents.
7. **Index:** indexed + stale + pending + excluded equals the eligible document population.
8. **Period control:** retention and disposition run on the tenant's calendar. A retroactive
   schedule change requires Records Manager approval and never shortens a closed retention period
   without Legal Counsel approval.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Document content and versions | Per the applicable retention schedule | Yes | Destroyed only by an approved disposal. |
| Document metadata and version history | At least the content retention period plus the configured evidence period | Yes | Retained after content destruction as a tombstone. |
| Audit entries and access log | Configured audit retention period, not less than the evidence period | Yes | Append-only; includes denied access. |
| Legal holds and releases | Configured evidence period after release | Yes | Retained as legal evidence. |
| External shares and revocations | Configured evidence period | Yes | Includes recipient and purpose. |
| Signature requests and evidence | Configured evidence period, not less than the document retention period | Yes | Retained after the document is disposed. |
| Disposal certificates | Configured evidence period, not less than the audit retention period | Yes | Proves lawful disposal. |
| Import and export manifests | Configured evidence period | Yes | Proves completeness and reconciliation. |

Retention periods are effective-dated configuration with a jurisdiction and legal basis. The module
records the policy; it does not provide legal advice. A legal hold always prevails over a retention
end date. The GED statutory-document retention lifecycle remains with GED; DOC retains only its own
reference and audit record.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| DOC-CFG-001 | Default classification | enum(PUBLIC/INTERNAL/CONFIDENTIAL/RESTRICTED) | INTERNAL | Tenant | Classification applied when a type has no default. |
| DOC-CFG-002 | Classification levels | list(enum) | PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED | Tenant | Ordering and labels used by clearance rules. |
| DOC-CFG-003 | Clearance matrix | object | Role-to-clearance map | Tenant | Maximum classification per role. |
| DOC-CFG-004 | Required metadata enforcement | enum(STRICT/WARN) | STRICT | Tenant | Blocks or warns when mandatory metadata is incomplete. |
| DOC-CFG-005 | Metadata completeness threshold | decimal(5,2) | 100.00 | Document type | Minimum completeness percent. |
| DOC-CFG-006 | Duplicate detection scope | enum(HASH_TYPE_ENTITY/HASH_ONLY/NONE) | HASH_TYPE_ENTITY | Tenant | Fields compared during duplicate detection. |
| DOC-CFG-007 | Duplicate detection window | int (days) | 0 | Tenant | `0` means all time; a positive value limits the lookback. |
| DOC-CFG-008 | Check-out duration | int (hours) | 8 | Tenant | Time before an unused check-out expires. |
| DOC-CFG-009 | Version numbering scheme | enum(MAJOR_MINOR/SEQUENTIAL) | MAJOR_MINOR | Document type | Version label format. |
| DOC-CFG-010 | External share default expiry | int (days) | 7 | Tenant | Default share duration. |
| DOC-CFG-011 | External share maximum expiry | int (days) | 30 | Tenant | Hard cap on share duration. |
| DOC-CFG-012 | External share approval classification | enum(CONFIDENTIAL/RESTRICTED) | CONFIDENTIAL | Tenant | Lowest classification requiring share approval. |
| DOC-CFG-013 | External share download limit | int | 3 | Tenant | Maximum downloads per share. |
| DOC-CFG-014 | Signature requirement by classification | list(enum) | RESTRICTED | Tenant | Classifications whose documents require signature evidence. |
| DOC-CFG-015 | Signature evidence retention | int (years) | 10 | Tenant | Minimum retention of signature evidence. |
| DOC-CFG-016 | Retention review lead time | int (days) | 30 | Tenant | Days before retention end that review opens. |
| DOC-CFG-017 | Disposal approval level | enum(SINGLE/DUAL) | DUAL | Tenant | Whether disposal needs two approvers. |
| DOC-CFG-018 | Legal hold notice required | bool | true | Tenant | Requires a recorded notice to affected owners. |
| DOC-CFG-019 | Import maximum batch lines | int | 5000 | Tenant | Maximum items in one import batch. |
| DOC-CFG-020 | Export approval required | bool | true | Tenant | Requires approval for any export package. |
| DOC-CFG-021 | Index update deadline | int (hours) | 24 | Tenant | Maximum time before an index status becomes stale. |
| DOC-CFG-022 | Audit log retention | int (years) | 10 | Tenant | Minimum retention of audit evidence. |

Configuration changes are effective-dated, approved, and cited in every affected decision. A change
to the classification scheme, retention policy, or approval matrix requires a compliance review before
activation. Configuration never overrides a legal hold or a statutory retention obligation.

---

## 11. Edge Cases and Error Handling

1. **The document owner leaves the company while a document is checked out.** A document controller
   cancels the expired or abandoned check-out with a reason, the prior version remains current, and
   the access review reassigns ownership.
2. **Two business areas claim the same document.** The document is filed once, linked to both business
   objects with distinct roles, and added to a collection for the cross-area view; no second copy is
   created.
3. **Content no longer matches its hash after a storage migration.** The version is frozen, the
   download is blocked with DOC-E-003, and the integrity case is investigated before any restoration.
4. **A document is reclassified after an external share is active.** The share is suspended, the new
   classification is applied, and the share is re-approved or revoked with the recipient notified.
5. **A legal hold is placed after a disposal is approved but before execution.** Execution is blocked
   with DOC-E-019, the case becomes `SUSPENDED`, and the approval is re-evaluated after release.
6. **The retention schedule changes after the trigger date.** The schedule effective at the trigger
   date governs the document; the new schedule applies only to later triggers unless Legal Counsel
   approves a restatement.
7. **An employee terminates with open document links.** Employee-linked access is re-evaluated, the
   links remain for evidentiary value, and any personal-data review is recorded.
8. **A GED statutory document expires while a DOC document references it.** DOC refreshes the displayed
   GED status and takes no custody action; the renewal remains a GED process.
9. **An import manifest is replayed after a partial failure.** The replay is idempotent by manifest
   hash, successful items are returned as existing, and only failed items are re-applied.
10. **The signature provider is unavailable during a ceremony.** The request remains `SENT` or
    `PARTIALLY_SIGNED`, manual evidence may be recorded as `UNVERIFIED`, and the request is completed
    only after verification.
11. **A document subject to a disposal case is linked to a new legal matter.** A hold is placed, the
    case is suspended, and the disposal is cancelled if the matter remains open.
12. **A restricted document is indexed with an over-broad descriptor.** The index entry is corrected,
    the document is marked `STALE` and re-indexed, and the access log is reviewed for exposure.
13. **A tenant merges two legal entities.** Documents are re-filed and renumbered only by an approved
    migration; identifiers and audit history are retained and the prior legal entity remains visible.
14. **A folder is archived while it still contains active documents.** The archive is rejected until
    every document is moved, archived, or explicitly accepted as read-only by the Records Manager.
15. **A share recipient forwards content outside DOC.** DOC records the access, revokes the share, and
    raises a compliance incident; technical redistribution control is outside the business scope.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. Every linked business object has a stable identifier and a legal-entity reference supplied by its
   owning module.
2. Document content is hashed with the configured digest method at capture, check-in, share, and
   export, and the hash is treated as the content identity.
3. Retention periods, disposition actions, and legal bases are approved by the Records Manager and
   Legal Counsel for each jurisdiction and are maintained as effective-dated configuration.
4. The external signature provider performs identity proofing, certificate issuance, and the
   cryptographic ceremony; DOC records and verifies the returned business evidence.
5. GED remains the authoritative employee and dependent statutory-document register; DOC stores only a
   read-only reference to a GED document.
6. Business users accept that a signed version is immutable and that a later change requires a new
   version and a new signature request.
7. No DOC action has an accounting consequence; GNL, ACP, or ACR posts any accounting entry.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| DOC-OQ-001 | Is a four-level classification scheme sufficient for every tenant, or is a separate legal-privilege level required? | Access and classification design. | Keep four levels plus sensitivity flags; review with Legal Counsel before go-live. |
| DOC-OQ-002 | Which retention period and legal basis apply to each document category in each jurisdiction? | Retention and disposal. | Confirm with local counsel; configure by jurisdiction and review annually. |
| DOC-OQ-003 | Is an electronic signature legally equivalent to a handwritten signature for each document type and country? | Signature acceptance. | Confirm per jurisdiction and document type; record the legal basis and provider assurance level. |
| DOC-OQ-004 | At what point does a document become a declared record and therefore immutable? | Version and edit policy. | Declare on approval or on signature; make the declaration point a type-level policy. |
| DOC-OQ-005 | Should audit evidence be retained longer than the document it describes? | Storage and evidence. | Retain audit and disposal certificates for the configured evidence period, not less than the document period. |
| DOC-OQ-006 | How are physical originals and digitized copies linked and evidenced? | Provenance and disposal. | Record a physical-location reference and a digitization statement; never destroy a physical original through DOC. |
| DOC-OQ-007 | May restricted documents be shared cross-border or with external counsel without additional approval? | External sharing. | Require Data Protection Officer and Legal Counsel approval; record the transfer basis. |
| DOC-OQ-008 | Are email, chat, and collaboration content in scope as records? | Capture scope. | Start with exported messages as documents; decide a broader capture policy separately. |
| DOC-OQ-009 | May DOC hold a convenience copy of a GED document? | Boundary and duplication. | Default to no; if a copy is unavoidable, treat it as a separate DOC document with provenance and never as the statutory record. |
| DOC-OQ-010 | Are watermarking and download restrictions required for external shares beyond the download counter? | Share controls. | Confirm with Compliance; record a business control even if the rendering mechanism is out of scope. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Odoo 18 Documents documentation | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/productivity/documents.html | Folder and document organization, shared storage, deletion-delay concepts | 2026-12-09 |
| S2 | Odoo 18 Sign documentation | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/productivity/sign.html | Electronic signature ceremony, signer workflow, and legal-validity context | 2026-12-09 |
| S3 | Framework Attachments documentation | Frappe Technologies | https://docs.frappe.io/framework/user/en/desk/attachments | Attachment and file-manager concepts for business documents | 2026-12-09 |
| S4 | eIDAS Regulation | European Commission | https://digital-strategy.ec.europa.eu/en/policies/eidas-regulation | Electronic signature, trust service, timestamp, and evidence concepts | 2026-12-09 |
| S5 | Hash Functions | NIST Computer Security Resource Center | https://csrc.nist.gov/projects/hash-functions | Content integrity, message digest, and verification concepts | 2026-12-09 |
| S6 | Federal Records Management | U.S. National Archives and Records Administration | https://www.archives.gov/records-mgmt | Records scheduling, disposition, and legal-hold concepts | 2026-12-09 |
| S7 | Disposing of records | The National Archives (United Kingdom) | https://www.nationalarchives.gov.uk/information-management/manage-information/policy-process/disposal/ | Retention, responsible disposal, and disposal-evidence concepts | 2026-12-09 |

These sources inform terminology and common records-management practice. No source code, repository,
database schema, private interface, or internal design document was used.

### 13.2 Derivation Notes

1. **(D) Document platform, not a statutory register.** The module is derived from the business need
   for one controlled document platform across finance, procurement, sales, projects, and support,
   while GED remains the statutory employee-document register.
2. **(S/D) Folders and collections are different controls.** Public document-management documentation
   describes folders and shared spaces; the separation between filing folders and purpose-driven
   collections, and the rule that a collection grants no access, is this project's business analysis.
3. **(D) Classification and clearance are separate.** A document has a classification; an actor has a
   clearance; access also depends on grants and explicit denies. This three-part decision is derived
   from the need to combine confidentiality with need-to-know.
4. **(S/D) Signature evidence is bound to a version hash.** Public e-signature guidance describes
   signer identity, certificate, and timestamp evidence; binding that evidence to the exact signed
   content hash and invalidating it on later change is this project's evidence model.
5. **(S/D) Retention starts from a business trigger.** Public records-management guidance describes
   retention schedules and responsible disposal; the trigger-event model, calendar-month arithmetic,
   and eligibility date are derived for ERP transaction records.
6. **(S/D) A legal hold outranks retention.** Public records guidance treats legal hold as a suspension
   of disposal; the module implements it as an independent flag that survives the retention end date.
7. **(D) Disposal retains evidence.** Content is destroyed but metadata, audit, links, and the
   certificate remain, so the business can prove what was disposed of and why.
8. **(D) No accounting, stock, payroll, or tax calculation.** DOC evidences transactions owned by other
   modules and posts nothing. This boundary is derived from the module ownership map.
9. **(D) Degraded modes are first-class.** Every required or optional peer has a manual fallback with a
   visible flag and retained data, so the module can be built and accepted before its peers exist.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| DOC-FR-001 | Register a document type | Must | 3.1 |
| DOC-FR-002 | Define required metadata for a document type | Must | 3.1 |
| DOC-FR-003 | Publish a document template | Must | 3.1 |
| DOC-FR-004 | Generate a document from a template | Should | 3.1 |
| DOC-FR-005 | Register a document | Must | 3.2 |
| DOC-FR-006 | Record content evidence | Must | 3.2 |
| DOC-FR-007 | Record document provenance | Must | 3.2 |
| DOC-FR-008 | Maintain document metadata | Must | 3.2 |
| DOC-FR-009 | Detect a duplicate document | Must | 3.2 |
| DOC-FR-010 | Create a folder | Must | 3.3 |
| DOC-FR-011 | File a document in a folder | Must | 3.3 |
| DOC-FR-012 | Maintain a collection | Should | 3.3 |
| DOC-FR-013 | Move or re-file a document | Should | 3.3 |
| DOC-FR-014 | Create a new document version | Must | 3.4 |
| DOC-FR-015 | Check out a document | Must | 3.4 |
| DOC-FR-016 | Check in a document version | Must | 3.4 |
| DOC-FR-017 | Cancel a check-out | Should | 3.4 |
| DOC-FR-018 | Designate the current version | Must | 3.4 |
| DOC-FR-019 | Restore a prior version | Should | 3.4 |
| DOC-FR-020 | Link a document to a business object | Must | 3.5 |
| DOC-FR-021 | Define link roles and cardinality | Must | 3.5 |
| DOC-FR-022 | Remove a document link | Must | 3.5 |
| DOC-FR-023 | Reconcile object references | Should | 3.5 |
| DOC-FR-024 | Grant document access | Must | 3.6 |
| DOC-FR-025 | Inherit and deny access | Must | 3.6 |
| DOC-FR-026 | Enforce classification clearance | Must | 3.6 |
| DOC-FR-027 | Reclassify a document | Must | 3.6 |
| DOC-FR-028 | Review document access | Should | 3.6 |
| DOC-FR-029 | Create an external share | Must | 3.7 |
| DOC-FR-030 | Approve an external share | Must | 3.7 |
| DOC-FR-031 | Revoke or expire an external share | Must | 3.7 |
| DOC-FR-032 | Request an e-signature | Should | 3.8 |
| DOC-FR-033 | Record e-signature evidence | Must | 3.8 |
| DOC-FR-034 | Verify e-signature evidence | Must | 3.8 |
| DOC-FR-035 | Assign a retention schedule | Must | 3.9 |
| DOC-FR-036 | Place a legal hold | Must | 3.9 |
| DOC-FR-037 | Release a legal hold | Must | 3.9 |
| DOC-FR-038 | Conduct a disposition review | Must | 3.9 |
| DOC-FR-039 | Dispose of a document | Must | 3.9 |
| DOC-FR-040 | Import a document batch | Should | 3.10 |
| DOC-FR-041 | Export a document package | Must | 3.10 |
| DOC-FR-042 | Search documents by descriptors | Must | 3.10 |
| DOC-FR-043 | Maintain search and index metadata | Must | 3.10 |
| DOC-FR-044 | Audit document access and changes | Must | 3.10 |
| DOC-FR-045 | Accept evidence documents from finance modules | Must | 3.11 |
| DOC-FR-046 | Reference employee documents | Must | 3.11 |
| DOC-FR-047 | Operate without peers | Must | 3.11 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Access control entry** | An allow or deny grant of one permission to one actor on a document or folder. |
| **Check-in** | The return of a checked-out document as a new version with content evidence. |
| **Check-out** | An exclusive, time-limited reservation that allows one actor to produce the next version. |
| **Classification** | `PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, or `RESTRICTED`; the sensitivity of a document. |
| **Clearance** | The maximum classification an actor may access. |
| **Collection** | A curated or rule-based grouping of documents that grants no access and changes no filing. |
| **Content evidence** | The hash, size, format, source, and receipt time that identify a version's content. |
| **Current version** | The single authoritative version of an active document. |
| **Disposal** | Destruction of content with retention of metadata, audit, and a certificate. |
| **Disposal certificate** | The immutable evidence that an approved disposal was executed for one document. |
| **Disposition case** | The review and decision record for the disposal of one eligible document. |
| **Document** | A business record registered in DOC with metadata, versions, classification, and a lifecycle. |
| **Document type** | An effective-dated catalog entry defining a kind of document. |
| **Evidence package** | An export bundle with documents, metadata, a manifest, and hashes. |
| **External share** | A time-limited, purpose-bound grant of access to a named external recipient. |
| **Folder** | A node in the controlled filing hierarchy with a classification floor. |
| **Index status** | The searchability state: `PENDING`, `INDEXED`, `EXCLUDED`, or `STALE`. |
| **Legal hold** | A directive that suspends disposal of documents in a stated scope. |
| **Object link** | A role-qualified association between a document and an external business object. |
| **Retention end date** | The last date on which a document must be retained. |
| **Retention schedule** | The trigger event, period, disposition action, jurisdiction, and legal basis for a category. |
| **Search descriptor** | A metadata attribute eligible for search, filtering, or ranking. |
| **Signature evidence** | The signer, signed hash, certificate, timestamp, and verification result for one signature. |
| **Signature request** | A request for one or more signatures on a pinned document version. |
| **Degraded mode** | A visible manual mode used when a peer or provider is absent. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create the document type, metadata, numbering, and template registries with effective dating.
- [ ] Implement registration, content evidence, provenance, duplicate detection, and classification.
- [ ] Implement folders, classification floors, collections, and filing moves.
- [ ] Implement versions, check-out, check-in, cancellation, current designation, and restore.
- [ ] Implement object links, link roles, cardinality, removal, and reconciliation.
- [ ] Implement access entries, inheritance, deny precedence, clearance, and access review.
- [ ] Implement external shares, approval, expiry, download limits, and revocation.
- [ ] Implement signature requests, evidence, verification, and invalidation.
- [ ] Implement retention schedules, legal holds, disposition review, disposal, and certificates.
- [ ] Implement import, export, manifests, search descriptors, index status, and audit.
- [ ] Implement the reports in §8 and the controls in §9.
- [ ] Implement the configuration parameters in §10 and the degraded modes in §7.7.
- [ ] Recompute the worked examples in §4 and §5 and verify every arithmetic result.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All DOC tables use `NUMERIC` for exact decimals and integers for
   counts and duration components. No `money`, `real`, `double precision`, `float4`, or `float8` is
   used for a business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Metadata completeness percentages, coverage
   percentages, sizes, and any future monetary or rate value use exact decimal arithmetic; binary
   floating point is not used. JSON payloads carry decimals as strings.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
   Representative natural keys are `(tenant_id, code, effective_from)` on `DocumentType` and
   `RetentionSchedule`, `(tenant_id, code)` on `Folder`, and
   `(tenant_id, legal_entity_id, document_number)` on `Document`.
4. **Immutability.** Current and superseded versions, signature evidence, audit entries, and disposal
   certificates are immutable; a legal hold is never deleted, and its release is recorded as an
   append-only state change.
5. **Dates and times.** Business dates are ISO 8601 Gregorian; timestamps are stored with an offset and
   interpreted in the tenant's configured time zone for share expiry and retention.
6. **Hashes.** Content, evidence, manifest, and audit hashes use the configured digest method and are
   stored as 64-character hexadecimal strings.
7. **Boundary.** DOC stores no accounting, stock, payroll, or tax calculation and posts no journal.
   GED-owned statutory employee documents are referenced read-only and never duplicated.
8. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, the report reconciliation in §9.4, and the arithmetic recomputation in §4 and §5.

---








