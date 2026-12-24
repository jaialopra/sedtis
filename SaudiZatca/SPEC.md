---
module_id: ZAT
module_name: Saudi ZATCA E-Invoicing Compliance
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [ACR, ACP]
  optional: [VAT, MDM]
provides_to: [ACR, ACP, VAT]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Saudi ZATCA E-Invoicing Compliance — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial specification. Phase 1 and Phase 2 behaviour, UBL 2.1 KSA document model, hash and counter chain, clearance and reporting, continuity, corrections, records, and reconciliation. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the Saudi ZATCA (Zakat, Tax and Customs
Authority) e-invoicing compliance module, ZAT. ZAT owns the taxpayer's Fatoora compliance record: the
taxpayer profile and integration obligation, the e-invoicing generation solution (EGS) devices and
their cryptographic stamp identifiers (CSIDs), the issued electronic invoices and notes, the invoice
hash and counter chain, the clearance and reporting submissions, the evidence archive, and the
reconciliation of that register to the accounting and VAT records.

ZAT converts sales invoice data owned by Accounts Receivable (ACR) into documents that satisfy the
Saudi e-invoicing requirements, records and validates supplier e-invoices received through Accounts
Payable (ACP), submits documents to the ZATCA Fatoora platform where the taxpayer's phase requires it,
and proves what was issued, when, with which certificate, and with what outcome. ZAT does **not** calculate the commercial tax treatment, does **not** own the receivable or
payable, and does **not** post to the general ledger. Those remain with VAT, ACR, and ACP respectively;
§7.6 states the boundary explicitly.

The module is written to be implemented on its own. Every external entity, interface, event, status,
calculation, and error it relies on is defined in this document. Peer module identifiers appear only
to explain the business boundary and are never required to understand a normative statement.

### 1.2 Business Outcomes

1. Every taxable supply made by the taxpayer produces a structured electronic invoice or note that
   carries the content, language, identifiers, and security features required for the taxpayer's
   current phase.
2. Standard (business-to-business and business-to-government) documents are cleared by ZATCA before
   they are shared with the buyer, and the cleared content is what the buyer receives.
3. Simplified (business-to-consumer) documents are reported to ZATCA within the statutory reporting
   window, and the taxpayer can prove the time of issue, submission, and acceptance.
4. The invoice hash chain and invoice counter value are continuous per device; a gap, reuse, or break
   is detected, blocked, investigated, and evidenced rather than silently accepted.
5. The taxpayer can answer a ZATCA request for records with the exact signed XML, the human-readable
   form, the QR payload, the certificate used, and the platform response.
6. The e-invoice register reconciles to ACR, ACP, and the VAT return, and unexplained differences are
   visible before the return is filed.
7. Devices and certificates are onboarded, renewed, revoked, and retired under controlled evidence,
   so that a certificate expiry or environment mistake cannot silently invalidate issued documents.
8. A connectivity, platform, or device failure has a defined continuity path: what may still be
   issued, what must wait, what is queued, what is notified to ZATCA, and how the backlog is cleared.

### 1.3 In Scope

**Taxpayer and obligation**
- The taxpayer profile used on documents: legal entity, VAT registration number, commercial
  registration and alternative seller identifiers, Arabic and English names, address, and VAT group
  membership.
- The taxpayer's phase (Phase 1 Generation or Phase 2 Integration), integration wave label, and
  integration deadline, held as effective-dated configuration and never hard-coded.
- Rule-pack versions, code lists, and validation-rule effective dates.

**Devices, certificates, and onboarding**
- The EGS device register, its numbering scope, its single invoice sequence, and its counter.
- Compliance and production CSIDs, the certificates behind them, one-time-password onboarding
  evidence, compliance checks, renewal, revocation, replacement, and quarantine.
- Certificate validity monitoring and renewal lead time.

**Documents**
- Standard tax invoice, simplified tax invoice, standard and simplified credit notes, standard and
  simplified debit notes, export invoices, and the nominal and summary transaction flags.
- Document data: seller and buyer identity, VAT numbers, addresses, supply and issue dates, lines,
  quantities, unit prices, allowances and charges, tax categories and rates, exemption reasons,
  totals, payment means, and references to original documents.
- UBL 2.1 KSA profile XML, PDF/A-3 with embedded XML for the human-readable form, Arabic content,
  UUID, invoice reference number, invoice counter value (ICV), previous invoice hash (PIH), invoice
  hash, XAdES B-B cryptographic stamp, and the QR code.

**Phase behaviour**
- Phase 1: structured generation, 5-tag TLV QR, storage, and retrieval, with no transmission.
- Phase 2: signing, 9-tag QR, standard-document clearance before sharing, simplified-document
  reporting within 24 hours, warnings, rejections, retries, queues, and offline continuity.

**Control and evidence**
- Validation before issuance and before submission; duplicate detection.
- Immutable archive of the issued content and the platform response; retention and legal hold.
- Reconciliation of the e-invoice register to ACR, ACP, and VAT; exception aging; audit trail;
  segregation of duties and approvals.

### 1.3.1 Phase Behaviour Matrix

The phase is a property of the taxpayer and the issue date, not of the software release. A document
is generated under the rules effective for the taxpayer on its issue date.

| Dimension | Phase 1 — Generation (from 4 December 2021) | Phase 2 — Integration (from 1 January 2023, wave-based) |
|---|---|---|
| Legal basis in this specification | ZAT-BR-032, ZAT-FR-002 | ZAT-BR-003, ZAT-BR-013, ZAT-FR-029 to ZAT-FR-035 |
| Structured content | UBL 2.1 KSA profile XML or PDF/A-3 with embedded XML | UBL 2.1 KSA profile XML; PDF/A-3 with embedded XML for the human-readable copy |
| UUID and invoice number | Required | Required |
| ICV and PIH | Not required | Required, continuous per device |
| Invoice hash | Not required | Required |
| Cryptographic stamp | Not required | Required: taxpayer XAdES B-B stamp; ZATCA clearance stamp on cleared standard documents |
| QR | 5 tags: seller name, seller VAT number, issue timestamp, total including VAT, VAT total | 9 tags: the Phase 1 five plus invoice hash, digital signature, public key, certificate signature |
| Transmission to ZATCA | None | Standard: clearance before sharing. Simplified: reporting within 24 hours |
| Sharing with the buyer | Permitted after issue | Standard: only after clearance. Simplified: at issue, with reporting to follow |
| Evidence retained | XML, human-readable form, QR, issuance record | All Phase 1 evidence plus hash, stamp, submissions, responses, cleared payload |

A document is never re-labelled from Phase 1 to Phase 2 after issue. A Phase 1 document remains a
valid Phase 1 record; a reissue is a new document with new identifiers (ZAT-BR-034).

### 1.4 Out of Scope

- Determination of the VAT treatment, rate, exemption, or recoverability of a supply. ZAT consumes a
  tax determination or a locally maintained tax table; it does not overrule the tax owner.
- Calculation and filing of the VAT return, and the accounting for output or input tax.
- Capture, approval, matching, settlement, and posting of ACR and ACP documents; ZAT reads their data
  and reports status back but never writes their records.
- General ledger journals, period close, and financial statements. ZAT posts no journals (§7.6).
- Payment execution and bank reconciliation.
- Purchase-order, receipt, and three-way matching.
- Document-level allowances and charges; in this release they are allocated to lines before issue.
- Advance-payment invoices and prepayment adjustments under the ZATCA advanced-payment
  specification; a prepayment is represented by the invoice that recognises the supply.
- Self-billed invoicing and third-party invoicing on behalf of another supplier. These are deferred;
  the transaction code positions are validated as zero in this release (ZAT-OQ-004).
- E-invoicing regimes outside the Kingdom of Saudi Arabia.
- User-interface layout, navigation, visual design, and messaging presentation.
- Cryptographic algorithm implementation, key storage, hardware security modules, network
  protocols, endpoint addresses, and API authentication mechanics. ZAT specifies the business
  content and the business evidence of signing and transmission, not how cryptography is performed.
- Legal or tax advice. Open questions that need a legal or tax determination are recorded in §12.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| Accounts Receivable Specialist | Issues sales invoices and credit notes in ACR and requests their electronic issuance; cannot clear compliance exceptions alone. |
| Accounts Payable Specialist | Records supplier invoices and credit notes in ACP and requests validation of received e-invoices; cannot alter ZAT evidence. |
| E-Invoicing Administrator | Maintains devices, requests onboarding and renewal, monitors submissions, queues, and certificate expiry. |
| Certificate Custodian | Holds and controls access to CSID material and onboarding secrets in business terms; provides custody evidence. |
| Saudi Tax and Compliance Manager | Owns the taxpayer profile and rule-pack activation, approves corrections above threshold, manual fallbacks, waivers, and reconciliation sign-off. |
| Master Data Steward | Maintains the seller legal entity, addresses, VAT registration data, and buyer master data used by the taxpayer profile. |
| Accounts Receivable Supervisor | Oversees sales invoicing and correction requests; approves within delegated limits but never approves a correction the supervisor issued. |
| Accounts Payable Supervisor | Oversees supplier invoice intake and the purchase compliance review; cannot alter ZAT evidence. |
| Tax Accountant | Prepares the VAT return, reviews tax treatment and reconciliation, and compares the e-invoice population to the return. |
| Records Custodian | Maintains archive retrieval, legal-hold evidence, and the disposition schedule under Compliance Manager authority. |
| Internal Auditor | Reads the register, chain, submissions, approvals, and archive; cannot issue, submit, approve, or alter. |
| ZATCA (external authority) | Receives clearance and reporting submissions, returns validation outcomes and clearance stamps, issues CSIDs, and may request records. |

The module itself performs scheduled checks (deadline monitoring, certificate monitoring, queue
retry) and is named as an actor where a requirement is automated. It carries no human authority:
every approval it enforces is recorded against the human approver, and every automated action is
audited with a null actor and the triggering rule.

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| B2B / B2G | Business-to-business and business-to-government supplies; in this specification these use standard documents when the buyer is VAT-registered or is a government entity requiring a tax invoice. |
| B2C | Business-to-consumer supplies; these use simplified documents. |
| Clearance | ZATCA's verification, before sharing with the buyer, of a standard document, followed by ZATCA's cryptographic stamp on the accepted document. |
| Compliance CSID (CCSID) | The certificate issued to an EGS device for the compliance-check APIs only; it is never used for production clearance or reporting. |
| Cryptographic stamp | The XAdES B-B electronic signature applied to a document with the device's active production CSID, proving origin and integrity. |
| CSID | Cryptographic Stamp Identifier: the certificate that identifies an EGS device to ZATCA and is used for stamping and for authenticated submission. |
| EGS device | A unit of the e-invoicing generation solution that owns one invoice sequence, one counter, one chain, and one active production CSID. |
| E-invoice | A structured electronic tax invoice, simplified tax invoice, credit note, or debit note generated under the Saudi e-invoicing rules. |
| Fatoora platform | ZATCA's central platform that receives, validates, clears, stamps, and stores e-invoices and returns outcomes. |
| ICV (invoice counter value) | A tamper-resistant integer, per device, that increments once for every generated document and is recorded on the document; it is never reset, reused, or merged across devices. |
| Integration deadline | The date by which a taxpayer in a ZATCA integration wave must be able to clear and report through the platform. It is configured from the ZATCA notice, not derived or hard-coded. |
| Invoice hash | The base64-encoded SHA-256 digest of the canonical XML after removing the UBL extensions, the QR additional-document reference, and the signature block. |
| Invoice reference number (IRN) | The human-readable sequential invoice number assigned by the taxpayer from the device's sequence. |
| Manual portal fallback | A controlled procedure in which an authorised actor submits a document through a ZATCA-provided portal interface and records the portal evidence, used only where ZATCA permits it. |
| Nominal supply | A supply without consideration that is treated as a taxable supply under the VAT rules; flagged on the document and not treated as a zero-value sale. |
| PIH (previous invoice hash) | The invoice hash of the immediately preceding document generated by the same device, including a document that was rejected or not reported. |
| Phase 1 (Generation) | The e-invoicing stage effective from 4 December 2021: structured generation, QR, and record keeping, without platform transmission. |
| Phase 2 (Integration) | The wave-based integration stage effective from 1 January 2023: signing, clearance of standard documents, reporting of simplified documents, and the hash and counter chain. |
| Production CSID (PCSID) | The certificate issued by ZATCA for production clearance and reporting of a device's documents. |
| QR payload | The base64 encoding of the tag-length-value sequence printed on or attached to the human-readable document. |
| Rule pack | An effective-dated set of schema, validation rules, code lists, and message guidance issued by ZATCA and activated by the taxpayer. |
| Standard document | A standard tax invoice, standard credit note, or standard debit note (B2B/B2G). |
| Simplified document | A simplified tax invoice, simplified credit note, or simplified debit note (B2C). |
| Supply date | The date on which the supply took place, where it differs from the issue date; required for standard tax invoices and conditional for notes. |
| Tax currency | The currency in which the VAT amount must be expressed for ZATCA reporting; for this specification it is SAR. |
| Tax period | The VAT return period (month or quarter) configured for the legal entity. |
| TLV | Tag-Length-Value encoding: one byte tag, one byte length equal to the UTF-8 byte count of the value, then the value bytes. |
| Transaction code | The seven-position invoice type attribute `NNPNESB`: subtype (01 standard, 02 simplified), third party, nominal, export, summary, self-billed flags. |
| UUID | The 128-bit universally unique identifier assigned to each document and carried in the XML. |
| Wave | A ZATCA-defined group of taxpayers with a common integration deadline; ZAT remembers the wave label and deadline as data. |
| XAdES B-B | The baseline electronic signature profile required for the cryptographic stamp, carried inside the UBL extension and referencing the invoice signature. |

*(Shared definitions, locally restated: money is an exact decimal string with an ISO 4217 currency;
dates are ISO 8601 calendar dates; timestamps are ISO 8601 with offset; rates are quoted as one unit
of the source currency in units of the target currency; rounding is half-up unless a rule names
another mode; no monetary value is compared across currencies without conversion.)*

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


ZAT owns the records below. Each is a logical business object, not a database table. Identifiers are
immutable. A document that has been issued is immutable except through a new credit or debit note;
its status and evidence records may grow, but its signed content may not change. All amounts are
exact decimal strings; all timestamps carry an offset. A field marked `required` is mandatory once
the document leaves `Draft`; a draft may hold provisional values for fields that issuance fixes, and
the entity's invariants state when each becomes mandatory.

#### 2.1.1 ZatcaTaxpayer

```json
{
  "name": "ZatcaTaxpayer",
  "kind": "aggregate_root",
  "description": "The VAT-registered person on whose behalf documents are issued, and the identity data printed on them.",
  "identity": ["taxpayer_id"],
  "fields": [
    {"name": "taxpayer_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true, "immutable": true},
    {"name": "vat_registration_number", "type": "string(15)", "required": true,
     "description": "15 digits, beginning and ending with 3."},
    {"name": "vat_registration_status", "type": "enum(ACTIVE|SUSPENDED|DEREGISTERED|PENDING)", "required": true},
    {"name": "vat_registration_date", "type": "date", "required": true},
    {"name": "legal_name_ar", "type": "string(300)", "required": true},
    {"name": "legal_name_en", "type": "string(300)", "required": false},
    {"name": "trade_name_ar", "type": "string(300)", "required": false},
    {"name": "commercial_registration_number", "type": "string(20)", "required": true},
    {"name": "additional_seller_id", "type": "object", "required": true,
     "description": "{scheme: enum(CRN|MOM|MLS|700|SAG|OTH), value: string(20)} per ZAT-BR-014."},
    {"name": "registered_address", "type": "object", "required": true,
     "description": "{street: string(200), building_number: string(4), district: string(100), city: string(100), postal_code: string(5), country_code: 'SA'}"},
    {"name": "vat_group", "type": "object", "required": true,
     "description": "{is_member: bool, group_vat_number: string(15) | null, role: enum(NONE|GROUP_LEAD|GROUP_MEMBER)}"},
    {"name": "default_currency", "type": "string(3)", "required": true, "default": "SAR"},
    {"name": "contact_email", "type": "string(200)", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE|DEREGISTERED)", "required": true},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "updated_by", "type": "uuid", "required": true},
    {"name": "updated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "vat_registration_number matches '^3[0-9]{13}3$'",
    "vat_group.is_member = true implies vat_group.group_vat_number IS NOT NULL",
    "vat_group.role = GROUP_LEAD implies vat_group.is_member = true",
    "status = DEREGISTERED implies no new document may be issued"
  ],
  "lifecycle": "ZAT-SM-005"
}
```

#### 2.1.2 ZatcaObligation

```json
{
  "name": "ZatcaObligation",
  "kind": "aggregate_root",
  "description": "The taxpayer's ZATCA phase, integration wave, and deadline, held as effective-dated data rather than code.",
  "identity": ["obligation_id"],
  "fields": [
    {"name": "obligation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "taxpayer_id", "type": "ref(ZatcaTaxpayer)", "required": true, "immutable": true},
    {"name": "phase", "type": "enum(PHASE_1|PHASE_2)", "required": true},
    {"name": "wave_label", "type": "string(32)", "required": false,
     "description": "Free-text wave identifier from the ZATCA notice, for example a number or a target-group name. Never derived by the module."},
    {"name": "integration_deadline", "type": "date", "required": false,
     "description": "The deadline stated in the ZATCA notice for this taxpayer; null while only Phase 1 applies."},
    {"name": "notice_received_date", "type": "date", "required": false},
    {"name": "notice_reference", "type": "string(100)", "required": false},
    {"name": "status", "type": "enum(NOT_APPLICABLE|UPCOMING|DUE|ACTIVE|OVERDUE|SUSPENDED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "evidence", "type": "array(object)", "required": false,
     "description": "Each: attachment_id, notice_date, file_hash, recorded_by, recorded_at."},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "phase = PHASE_1 implies integration_deadline IS NULL or status IN (UPCOMING, DUE, OVERDUE)",
    "phase = PHASE_2 implies integration_deadline IS NOT NULL",
    "no two obligations for the same taxpayer overlap in effective_from..effective_to"
  ],
  "lifecycle": "ZAT-SM-005"
}
```

#### 2.1.3 ZatcaDevice

```json
{
  "name": "ZatcaDevice",
  "kind": "aggregate_root",
  "description": "An EGS unit that owns one invoice sequence, one counter, one hash chain, and one active production CSID.",
  "identity": ["device_id"],
  "fields": [
    {"name": "device_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "taxpayer_id", "type": "ref(ZatcaTaxpayer)", "required": true, "immutable": true},
    {"name": "device_code", "type": "string(32)", "required": true, "immutable": true,
     "description": "Business-readable device code, unique per taxpayer."},
    {"name": "egs_serial_number", "type": "string(64)", "required": true, "immutable": true,
     "description": "Manufacturer or solution-provider serial used in the certificate signing request."},
    {"name": "model_version", "type": "string(64)", "required": false},
    {"name": "site", "type": "string(100)", "required": false,
     "description": "Branch, warehouse, or POS location in business terms."},
    {"name": "environment", "type": "enum(SANDBOX|SIMULATION|PRODUCTION)", "required": true},
    {"name": "invoice_sequence_pattern", "type": "string(40)", "required": true,
     "description": "Pattern for the invoice reference number, for example 'BR1-INV-{seq:7}'."},
    {"name": "next_sequence_number", "type": "int", "required": true, "min": 1},
    {"name": "status", "type": "enum(REGISTERED|ONBOARDING|ACTIVE|QUARANTINED|RETIRED|REVOKED)", "required": true},
    {"name": "active_production_csid_id", "type": "ref(ZatcaCsid)", "required": false},
    {"name": "chain_started_at", "type": "datetime", "required": false},
    {"name": "last_issued_icv", "type": "int", "required": false},
    {"name": "last_issued_hash", "type": "string(88)", "required": false},
    {"name": "onboarding_evidence", "type": "array(object)", "required": false,
     "description": "Each: step (OTP_REQUESTED, CSR_SUBMITTED, COMPLIANCE_CHECKED, PCSID_ISSUED), reference, occurred_at, actor, attachment hash."},
    {"name": "quarantine_reason", "type": "string(500)", "required": false},
    {"name": "retired_reason", "type": "string(500)", "required": false},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "status = ACTIVE implies active_production_csid_id IS NOT NULL",
    "status IN (QUARANTINED, RETIRED, REVOKED) implies no new document is issued from the device",
    "next_sequence_number > MAX(EInvoice.invoice_number sequence) for the device",
    "last_issued_icv = MAX(EInvoice.icv) for the device"
  ],
  "lifecycle": "ZAT-SM-006"
}
```

#### 2.1.4 ZatcaCsid

```json
{
  "name": "ZatcaCsid",
  "kind": "aggregate_root",
  "description": "A compliance or production cryptographic stamp identifier issued to a device, with its validity and status.",
  "identity": ["csid_id"],
  "fields": [
    {"name": "csid_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "device_id", "type": "ref(ZatcaDevice)", "required": true, "immutable": true},
    {"name": "csid_type", "type": "enum(COMPLIANCE|PRODUCTION)", "required": true, "immutable": true},
    {"name": "environment", "type": "enum(SANDBOX|SIMULATION|PRODUCTION)", "required": true, "immutable": true},
    {"name": "certificate_id", "type": "ref(ZatcaCertificate)", "required": true},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "otp_requested_at", "type": "datetime", "required": false,
     "description": "Business evidence that a one-time password was requested; the password itself is never stored."},
    {"name": "otp_expires_at", "type": "datetime", "required": false},
    {"name": "csr_hash", "type": "string(64)", "required": true,
     "description": "SHA-256 of the certificate signing request evidence."},
    {"name": "issued_at", "type": "datetime", "required": false},
    {"name": "expires_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(REQUESTED|ISSUED|ACTIVE|RENEWAL_DUE|EXPIRED|REVOKED|REPLACED)", "required": true},
    {"name": "renewal_due_date", "type": "date", "required": false},
    {"name": "revoked_at", "type": "datetime", "required": false},
    {"name": "revocation_reason", "type": "enum(COMPROMISE|DEVICE_DISCONTINUED|DEVICE_LOST|DATA_INACCURATE|UNAUTHORISED_ONBOARDING|MAJOR_UPGRADE|RENEWAL|DEREGISTRATION|OTHER)", "required": false},
    {"name": "replaced_by_csid_id", "type": "ref(ZatcaCsid)", "required": false},
    {"name": "custody_evidence", "type": "object", "required": false,
     "description": "{custodian_id, custody_start, access_log_reference, handover_reference}"},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "csid_type = COMPLIANCE implies the CSID is never used for a production clearance or reporting submission",
    "status = ACTIVE implies expires_at > now()",
    "status = REPLACED implies replaced_by_csid_id IS NOT NULL",
    "status = REVOKED implies revocation_reason IS NOT NULL",
    "at most one CSID per device with csid_type = PRODUCTION and status = ACTIVE"
  ],
  "lifecycle": "ZAT-SM-003"
}
```

#### 2.1.5 ZatcaCertificate

```json
{
  "name": "ZatcaCertificate",
  "kind": "entity",
  "description": "The certificate behind a CSID: identity, issuer, public-key fingerprint, validity, and revocation evidence.",
  "identity": ["certificate_id"],
  "fields": [
    {"name": "certificate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "csid_id", "type": "ref(ZatcaCsid)", "required": true, "immutable": true},
    {"name": "serial_number", "type": "string(64)", "required": true, "immutable": true},
    {"name": "issuer", "type": "string(300)", "required": true},
    {"name": "subject", "type": "string(300)", "required": true},
    {"name": "subject_common_name", "type": "string(200)", "required": true},
    {"name": "organization_identifier", "type": "string(15)", "required": true,
     "description": "The VAT or group VAT registration number in the certificate subject."},
    {"name": "public_key_fingerprint_sha256", "type": "string(64)", "required": true},
    {"name": "signature_algorithm", "type": "string(40)", "required": true, "default": "ECDSA-SHA256"},
    {"name": "valid_from", "type": "datetime", "required": true},
    {"name": "valid_to", "type": "datetime", "required": true},
    {"name": "certificate_content_hash", "type": "string(64)", "required": true,
     "description": "Hash of the stored certificate evidence; the certificate itself is archived, not embedded here."},
    {"name": "status", "type": "enum(VALID|EXPIRING|EXPIRED|REVOKED|SUPERSEDED)", "required": true},
    {"name": "revocation_reason", "type": "string(200)", "required": false},
    {"name": "checked_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "valid_to > valid_from",
    "organization_identifier = ZatcaTaxpayer.vat_registration_number or the group VAT number of which the taxpayer is a member",
    "status = EXPIRING implies valid_to - now() <= the configured renewal lead time",
    "status = VALID implies valid_from <= now() < valid_to"
  ],
  "lifecycle": "ZAT-SM-003"
}
```

#### 2.1.6 ZatcaRulePack

```json
{
  "name": "ZatcaRulePack",
  "kind": "aggregate_root",
  "description": "An effective-dated, activated set of ZATCA schema, business rules, code lists, and message guidance used to validate documents.",
  "identity": ["rule_pack_id"],
  "fields": [
    {"name": "rule_pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version", "type": "string(32)", "required": true, "immutable": true},
    {"name": "jurisdiction", "type": "string(2)", "required": true, "default": "SA"},
    {"name": "schema_version", "type": "string(32)", "required": true,
     "description": "UBL 2.1 KSA profile schema version referenced by the pack."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUPERSEDED|WITHDRAWN)", "required": true},
    {"name": "rules", "type": "array(object)", "required": true,
     "description": "Each: rule_code (for example a KSA business rule identifier), severity (ERROR|WARNING), condition_summary, message_summary."},
    {"name": "code_lists", "type": "object", "required": true,
     "description": "Currency, country, VAT category, payment means, unit of measure, exemption reason, and invoice type code lists with version labels."},
    {"name": "checksum", "type": "string(64)", "required": true},
    {"name": "activated_by", "type": "uuid", "required": false},
    {"name": "activated_at", "type": "datetime", "required": false},
    {"name": "superseded_by", "type": "ref(ZatcaRulePack)", "required": false},
    {"name": "source_reference", "type": "string(200)", "required": true},
    {"name": "review_date", "type": "date", "required": true}
  ],
  "invariants": [
    "status = ACTIVE implies activated_by IS NOT NULL and activated_at IS NOT NULL",
    "at most one ACTIVE pack for the same schema_version and overlapping effective dates",
    "a document stores the rule_pack_id that was active at validation, and the result is not recalculated later"
  ],
  "lifecycle": "ZAT-SM-007"
}
```

#### 2.1.7 EInvoice

```json
{
  "name": "EInvoice",
  "kind": "aggregate_root",
  "description": "An issued electronic invoice or note, its identifiers, signed content, security features, and compliance status.",
  "identity": ["einvoice_id"],
  "fields": [
    {"name": "einvoice_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "taxpayer_id", "type": "ref(ZatcaTaxpayer)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true, "immutable": true},
    {"name": "device_id", "type": "ref(ZatcaDevice)", "required": true, "immutable": true},
    {"name": "source_module", "type": "enum(ACR|MANUAL_IMPORT)", "required": true, "immutable": true},
    {"name": "interface_mode", "type": "enum(NATIVE|STUB|MANUAL|LOCAL|SIMULATION)", "required": true, "default": "NATIVE"},
    {"name": "source_document_id", "type": "uuid", "required": false, "immutable": true},
    {"name": "source_document_number", "type": "string(64)", "required": false, "immutable": true},
    {"name": "document_type", "type": "enum(STANDARD_INVOICE|STANDARD_CREDIT_NOTE|STANDARD_DEBIT_NOTE|SIMPLIFIED_INVOICE|SIMPLIFIED_CREDIT_NOTE|SIMPLIFIED_DEBIT_NOTE)", "required": true, "immutable": true},
    {"name": "invoice_type_code", "type": "string(3)", "required": true, "immutable": true,
     "description": "388 invoice, 381 credit note, 383 debit note (UN/CEFACT 1001 subset)."},
    {"name": "transaction_code", "type": "string(7)", "required": true, "immutable": true,
     "description": "NNPNESB: subtype, third party, nominal, export, summary, self-billed."},
    {"name": "transaction_flags", "type": "object", "required": true,
     "description": "{third_party: bool, nominal: bool, export: bool, summary: bool, self_billed: bool}"},
    {"name": "invoice_number", "type": "string(32)", "required": true, "immutable": true,
     "description": "Invoice reference number from the device sequence."},
    {"name": "uuid", "type": "string(36)", "required": true, "immutable": true},
    {"name": "icv", "type": "int", "required": false, "immutable": true,
     "description": "Required for Phase 2; null for Phase 1."},
    {"name": "pih", "type": "string(88)", "required": false, "immutable": true,
     "description": "Previous invoice hash, base64; 44 characters after the first document, 88 for the seed."},
    {"name": "invoice_hash", "type": "string(44)", "required": false, "immutable": true},
    {"name": "phase", "type": "enum(PHASE_1|PHASE_2)", "required": true, "immutable": true},
    {"name": "issue_date", "type": "date", "required": true, "immutable": true},
    {"name": "issue_time", "type": "time", "required": true, "immutable": true},
    {"name": "issue_datetime", "type": "datetime", "required": true, "immutable": true},
    {"name": "supply_date", "type": "date", "required": false, "immutable": true},
    {"name": "supply_end_date", "type": "date", "required": false, "immutable": true},
    {"name": "currency", "type": "string(3)", "required": true, "immutable": true},
    {"name": "tax_currency", "type": "string(3)", "required": true, "immutable": true, "default": "SAR"},
    {"name": "tax_exchange_rate", "type": "rate", "required": false, "immutable": true,
     "description": "1 unit of invoice currency = rate units of SAR; required when currency <> SAR."},
    {"name": "seller_party_id", "type": "ref(EInvoiceParty)", "required": true, "immutable": true},
    {"name": "buyer_party_id", "type": "ref(EInvoiceParty)", "required": true, "immutable": true},
    {"name": "lines", "type": "array(EInvoiceLine)", "required": true, "min_items": 1, "immutable": true},
    {"name": "tax_breakdown", "type": "array(EInvoiceTaxBreakdown)", "required": true, "min_items": 1, "immutable": true},
    {"name": "totals", "type": "object", "required": true, "immutable": true,
     "description": "{line_extension_amount: money, allowance_total: money, charge_total: money, tax_exclusive_amount: money, tax_amount: money, tax_inclusive_amount: money, prepaid_amount: money, payable_amount: money, tax_amount_sar: money}"},
    {"name": "billing_references", "type": "array(string(64))", "required": false, "immutable": true,
     "description": "Original invoice numbers for credit and debit notes."},
    {"name": "correction_reason", "type": "string(500)", "required": false, "immutable": true},
    {"name": "payment_means_code", "type": "string(2)", "required": false, "immutable": true},
    {"name": "qr_id", "type": "ref(EInvoiceQr)", "required": false},
    {"name": "stamp_id", "type": "ref(EInvoiceStamp)", "required": false},
    {"name": "archive_id", "type": "ref(EInvoiceArchive)", "required": false},
    {"name": "rule_pack_id", "type": "ref(ZatcaRulePack)", "required": true, "immutable": true},
    {"name": "compliance_mode", "type": "enum(NORMAL|CLEARANCE_DISABLED_REPORTED|MANUAL_PORTAL)", "required": true, "default": "NORMAL"},
    {"name": "status", "type": "enum(Draft|Validated|Issued|PendingClearance|Cleared|PendingReporting|Reported|Rejected|NotReported|Cancelled|Archived)", "required": true},
    {"name": "sharing_status", "type": "enum(NOT_SHAREABLE|SHAREABLE|SHARED|SHARING_BLOCKED)", "required": true, "default": "NOT_SHAREABLE"},
    {"name": "correction_status", "type": "enum(NONE|CORRECTED_BY_CREDIT_NOTE|CORRECTED_BY_DEBIT_NOTE)", "required": true, "default": "NONE"},
    {"name": "validation_result", "type": "object", "required": false,
     "description": "{rule_pack_version, errors: [{code, message, field}], warnings: [...], validated_at}"},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "issued_by", "type": "uuid", "required": false},
    {"name": "issued_at", "type": "datetime", "required": false},
    {"name": "cancelled_at", "type": "datetime", "required": false},
    {"name": "cancellation_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "status IN (Issued, PendingClearance, Cleared, PendingReporting, Reported, Rejected, NotReported, Archived) implies issued_at IS NOT NULL AND uuid IS NOT NULL AND invoice_number IS NOT NULL",
    "pih IS NOT NULL implies LENGTH(pih) IN (44, 88)",
    "invoice_hash IS NOT NULL implies LENGTH(invoice_hash) = 44",
    "phase = PHASE_2 AND status IN (Issued, PendingClearance, Cleared, PendingReporting, Reported, Rejected, NotReported) implies icv IS NOT NULL AND pih IS NOT NULL AND invoice_hash IS NOT NULL AND stamp_id IS NOT NULL",
    "document_type IN (STANDARD_INVOICE, SIMPLIFIED_INVOICE) implies invoice_type_code = '388'",
    "document_type IN (STANDARD_CREDIT_NOTE, SIMPLIFIED_CREDIT_NOTE) implies invoice_type_code = '381' AND billing_references has at least one entry AND correction_reason IS NOT NULL",
    "document_type IN (STANDARD_DEBIT_NOTE, SIMPLIFIED_DEBIT_NOTE) implies invoice_type_code = '383' AND billing_references has at least one entry AND correction_reason IS NOT NULL",
    "document_type LIKE 'STANDARD%' implies transaction_code starts with '01'",
    "document_type LIKE 'SIMPLIFIED%' implies transaction_code starts with '02'",
    "transaction_flags.export = true implies buyer VAT number IS NULL",
    "issue_datetime = issue_date + issue_time in the configured time representation",
    "currency <> 'SAR' implies tax_exchange_rate IS NOT NULL AND totals.tax_amount_sar.currency = 'SAR'",
    "totals.tax_inclusive_amount.amount = totals.tax_exclusive_amount.amount + totals.tax_amount.amount",
    "totals.tax_amount.amount = SUM(tax_breakdown[*].tax_amount.amount)",
    "totals.tax_exclusive_amount.amount = SUM(lines[*].net_amount.amount)",
    "totals.allowance_total.amount = SUM(lines[*].allowance_amount.amount) AND totals.charge_total.amount = SUM(lines[*].charge_amount.amount)",
    "sharing_status = SHAREABLE implies phase = PHASE_1 OR document_type LIKE 'SIMPLIFIED%' OR status = Cleared OR compliance_mode = CLEARANCE_DISABLED_REPORTED",
    "status = Cleared implies sharing_status IN (SHAREABLE, SHARED, SHARING_BLOCKED)",
    "status IN (Rejected, NotReported) implies sharing_status IN (NOT_SHAREABLE, SHARING_BLOCKED)",
    "issued content fields are immutable after issued_at: uuid, invoice_number, icv, pih, invoice_hash, issue_datetime, parties, lines, tax_breakdown, totals"
  ],
  "lifecycle": "ZAT-SM-001"
}
```

#### 2.1.8 EInvoiceLine

```json
{
  "name": "EInvoiceLine",
  "kind": "entity",
  "description": "A supply line with quantity, price, allowances or charges, tax category, and line tax.",
  "identity": ["line_id"],
  "fields": [
    {"name": "line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "line_no", "type": "int", "required": true, "immutable": true, "min": 1},
    {"name": "item_name_ar", "type": "string(500)", "required": true},
    {"name": "item_name_en", "type": "string(500)", "required": false},
    {"name": "item_code", "type": "string(40)", "required": false},
    {"name": "quantity", "type": "decimal(18,6)", "required": true},
    {"name": "unit_code", "type": "string(3)", "required": true,
     "description": "Unit of measure code from the configured code list."},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "allowance_amount", "type": "money", "required": true,
     "description": "Zero in the document currency when no allowance applies."},
    {"name": "allowance_percent", "type": "decimal(5,2)", "required": false},
    {"name": "allowance_reason", "type": "string(200)", "required": false},
    {"name": "charge_amount", "type": "money", "required": true,
     "description": "Zero in the document currency when no charge applies."},
    {"name": "charge_percent", "type": "decimal(5,2)", "required": false},
    {"name": "charge_reason", "type": "string(200)", "required": false},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_category", "type": "enum(S|Z|E|O)", "required": true},
    {"name": "tax_rate", "type": "decimal(5,2)", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "exemption_reason_code", "type": "string(20)", "required": false},
    {"name": "total_with_tax", "type": "money", "required": true}
  ],
  "invariants": [
    "net_amount.amount = ROUND_HALF_UP(quantity * unit_price.amount - allowance_amount.amount + charge_amount.amount, 2)",
    "tax_amount.amount = ROUND_HALF_UP(net_amount.amount * tax_rate / 100, 2)",
    "tax_category IN (E, O) implies tax_rate = 0 AND exemption_reason_code IS NOT NULL",
    "tax_category IN (S, Z) implies tax_rate >= 0",
    "total_with_tax.amount = net_amount.amount + tax_amount.amount",
    "net_amount.currency = tax_amount.currency = total_with_tax.currency = EInvoice.currency"
  ],
  "lifecycle": "Inherits ZAT-SM-001 from EInvoice"
}
```

#### 2.1.9 EInvoiceParty

```json
{
  "name": "EInvoiceParty",
  "kind": "entity",
  "description": "The seller or buyer identity as printed on and validated for one document; a snapshot, not a master record.",
  "identity": ["party_id"],
  "fields": [
    {"name": "party_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "role", "type": "enum(SELLER|BUYER)", "required": true, "immutable": true},
    {"name": "party_type", "type": "enum(VAT_REGISTERED|GOVERNMENT|NON_REGISTERED|FOREIGN)", "required": true},
    {"name": "legal_name_ar", "type": "string(300)", "required": true},
    {"name": "legal_name_en", "type": "string(300)", "required": false},
    {"name": "vat_number", "type": "string(15)", "required": false},
    {"name": "additional_id", "type": "object", "required": false,
     "description": "{scheme: enum(TIN|CRN|MOM|MLS|700|SAG|NAT|GCC|IQA|PAS|OTH), value: string(30)}"},
    {"name": "address", "type": "object", "required": false,
     "description": "{street, building_number, district, city, postal_code, country_code}"},
    {"name": "country_code", "type": "string(2)", "required": true}
  ],
  "invariants": [
    "role = SELLER implies vat_number = ZatcaTaxpayer.vat_registration_number",
    "vat_number IS NOT NULL implies vat_number matches '^3[0-9]{13}3$'",
    "role = BUYER AND EInvoice.document_type LIKE 'STANDARD%' implies address.street, address.city, address.country_code are present",
    "role = BUYER AND EInvoice.transaction_flags.export = true implies vat_number IS NULL",
    "role = BUYER AND vat_number IS NULL implies additional_id IS NOT NULL OR EInvoice.document_type LIKE 'SIMPLIFIED%'"
  ],
  "lifecycle": "Immutable after EInvoice.issued_at"
}
```

#### 2.1.10 EInvoiceTaxBreakdown

```json
{
  "name": "EInvoiceTaxBreakdown",
  "kind": "entity",
  "description": "The taxable base and tax amount for one tax category and rate on a document.",
  "identity": ["breakdown_id"],
  "fields": [
    {"name": "breakdown_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "tax_category", "type": "enum(S|Z|E|O)", "required": true},
    {"name": "tax_rate", "type": "decimal(5,2)", "required": true},
    {"name": "taxable_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "tax_amount_sar", "type": "money", "required": true,
     "description": "Tax amount expressed in SAR at the document's tax exchange rate."},
    {"name": "exemption_reason_code", "type": "string(20)", "required": false}
  ],
  "invariants": [
    "taxable_amount.amount = SUM(EInvoice.lines[*].net_amount.amount WHERE tax_category and tax_rate match)",
    "tax_amount.amount = ROUND_HALF_UP(taxable_amount.amount * tax_rate / 100, 2)",
    "tax_category IN (E, O) implies tax_rate = 0 AND exemption_reason_code IS NOT NULL",
    "tax_amount.currency = EInvoice.currency",
    "tax_amount_sar.currency = 'SAR'"
  ],
  "lifecycle": "Immutable after EInvoice.issued_at"
}
```

#### 2.1.11 EInvoiceQr

```json
{
  "name": "EInvoiceQr",
  "kind": "entity",
  "description": "The QR payload printed on the human-readable document, in its 5-tag or 9-tag form.",
  "identity": ["qr_id"],
  "fields": [
    {"name": "qr_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "phase", "type": "enum(PHASE_1|PHASE_2)", "required": true, "immutable": true},
    {"name": "tag_count", "type": "int", "required": true, "immutable": true,
     "description": "5 for Phase 1, 9 for Phase 2."},
    {"name": "payload_base64", "type": "string(700)", "required": true, "immutable": true},
    {"name": "source", "type": "enum(LOCAL|CLEARANCE_RESPONSE|MANUAL_PORTAL)", "required": true},
    {"name": "generated_at", "type": "datetime", "required": true},
    {"name": "decoded_tags", "type": "array(object)", "required": true,
     "description": "Each: tag (1..9), name, byte_length, value_summary. Tags 1-5 keep their values; tags 6-9 keep a fingerprint, never the raw signature."}
  ],
  "invariants": [
    "phase = PHASE_1 implies tag_count = 5",
    "phase = PHASE_2 implies tag_count = 9",
    "LENGTH(payload_base64) <= 700",
    "every decoded tag has byte_length between 1 and 255",
    "tag 3 equals EInvoice.issue_date + 'T' + EInvoice.issue_time in the configured time representation",
    "tag 4 amount = EInvoice.totals.tax_inclusive_amount",
    "tag 5 amount = EInvoice.totals.tax_amount",
    "phase = PHASE_2 implies tag 6 equals EInvoice.invoice_hash"
  ],
  "lifecycle": "Created at issuance (simplified) or on clearance (standard); immutable once attached"
}
```

#### 2.1.12 EInvoiceStamp

```json
{
  "name": "EInvoiceStamp",
  "kind": "entity",
  "description": "Evidence of the XAdES B-B cryptographic stamp applied to a Phase 2 document.",
  "identity": ["stamp_id"],
  "fields": [
    {"name": "stamp_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "csid_id", "type": "ref(ZatcaCsid)", "required": true, "immutable": true},
    {"name": "certificate_id", "type": "ref(ZatcaCertificate)", "required": true, "immutable": true},
    {"name": "xades_level", "type": "string(10)", "required": true, "default": "B-B"},
    {"name": "signature_algorithm", "type": "string(40)", "required": true, "default": "ECDSA-SHA256"},
    {"name": "signature_id", "type": "string(80)", "required": true,
     "description": "urn:oasis:names:specification:ubl:signature:Invoice"},
    {"name": "signature_value_base64", "type": "string(400)", "required": true},
    {"name": "signed_properties_hash", "type": "string(44)", "required": true},
    {"name": "invoice_hash", "type": "string(44)", "required": true},
    {"name": "signed_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "verification_status", "type": "enum(NOT_VERIFIED|VALID|INVALID)", "required": true},
    {"name": "verified_at", "type": "datetime", "required": false},
    {"name": "verification_note", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "invoice_hash = EInvoice.invoice_hash",
    "signed_at >= EInvoice.issued_at - 5 minutes AND signed_at <= EInvoice.issued_at + 5 minutes",
    "signed_at within ZatcaCertificate.valid_from..valid_to",
    "verification_status = INVALID blocks sharing",
    "signature_id is the fixed UBL invoice signature identifier"
  ],
  "lifecycle": "Inherits ZAT-SM-001"
}
```

#### 2.1.13 InvoiceCounter

```json
{
  "name": "InvoiceCounter",
  "kind": "aggregate_root",
  "description": "The tamper-resistant per-device counter and chain head used to allocate ICV and PIH atomically.",
  "identity": ["counter_id"],
  "fields": [
    {"name": "counter_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "device_id", "type": "ref(ZatcaDevice)", "required": true, "immutable": true},
    {"name": "next_value", "type": "int", "required": true, "min": 1},
    {"name": "last_issued_value", "type": "int", "required": false},
    {"name": "last_issued_hash", "type": "string(44)", "required": false},
    {"name": "seed_pih", "type": "string(88)", "required": true,
     "description": "The ZATCA chain seed used for the first document of the device."},
    {"name": "last_allocated_at", "type": "datetime", "required": false},
    {"name": "version", "type": "int", "required": true,
     "description": "Optimistic concurrency marker; allocation fails if the caller's version is stale."},
    {"name": "updated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "next_value = COALESCE(last_issued_value, 0) + 1",
    "next_value never decreases and is never reset",
    "last_issued_hash = EInvoice.invoice_hash of the document with icv = last_issued_value",
    "seed_pih equals the configured ZATCA seed at device activation"
  ],
  "lifecycle": "One counter per device for the life of the device"
}
```

#### 2.1.14 ZatcaSubmission

```json
{
  "name": "ZatcaSubmission",
  "kind": "aggregate_root",
  "description": "One attempt to submit a document to ZATCA for clearance, reporting, or compliance checking.",
  "identity": ["submission_id"],
  "fields": [
    {"name": "submission_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "submission_type", "type": "enum(CLEARANCE|REPORTING)", "required": true, "immutable": true},
    {"name": "channel", "type": "enum(API|MANUAL_PORTAL|SIMULATION)", "required": true, "immutable": true},
    {"name": "environment", "type": "enum(SANDBOX|SIMULATION|PRODUCTION)", "required": true, "immutable": true},
    {"name": "attempt_number", "type": "int", "required": true, "min": 1},
    {"name": "idempotency_key", "type": "string(100)", "required": true, "immutable": true,
     "description": "einvoice_id + submission_type + attempt_group; prevents a duplicate submission of the same document version."},
    {"name": "request_content_hash", "type": "string(64)", "required": true},
    {"name": "queued_at", "type": "datetime", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(CREATED|QUEUED|IN_FLIGHT|ACCEPTED|ACCEPTED_WITH_WARNINGS|REJECTED|FAILED|ABANDONED|MANUAL_RECORDED)", "required": true},
    {"name": "attempt_count", "type": "int", "required": true, "default": 0},
    {"name": "next_attempt_at", "type": "datetime", "required": false},
    {"name": "response_id", "type": "ref(ZatcaResponse)", "required": false},
    {"name": "failure_class", "type": "enum(NONE|TRANSPORT|AUTHENTICATION|PLATFORM|VALIDATION|MANUAL)", "required": false},
    {"name": "manual_evidence", "type": "object", "required": false,
     "description": "{portal_name, portal_reference, submitted_by, submitted_at, outcome, attachment_hash, approved_by}"},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "idempotency_key is unique across submissions",
    "status IN (ACCEPTED, ACCEPTED_WITH_WARNINGS, REJECTED) implies response_id IS NOT NULL",
    "status = MANUAL_RECORDED implies manual_evidence IS NOT NULL",
    "attempt_number increments by one within an attempt group and never decreases",
    "an accepted submission is terminal; a reissue is a new EInvoice, not a new attempt of the old one"
  ],
  "lifecycle": "ZAT-SM-002"
}
```

#### 2.1.15 ZatcaResponse

```json
{
  "name": "ZatcaResponse",
  "kind": "entity",
  "description": "The business outcome ZATCA returned for a submission, with warnings, errors, and any cleared content.",
  "identity": ["response_id"],
  "fields": [
    {"name": "response_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "submission_id", "type": "ref(ZatcaSubmission)", "required": true, "immutable": true},
    {"name": "outcome", "type": "enum(ACCEPTED|ACCEPTED_WITH_WARNINGS|REJECTED|CLEARANCE_DISABLED|UNAVAILABLE|AUTHENTICATION_FAILED)", "required": true},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "zatca_reference", "type": "string(100)", "required": false},
    {"name": "cleared_content_reference", "type": "string(200)", "required": false,
     "description": "Logical reference to the exact cleared XML and QR returned for a standard document."},
    {"name": "cleared_content_hash", "type": "string(64)", "required": false},
    {"name": "validation_results", "type": "array(object)", "required": false,
     "description": "Each: code, severity, category, message, field."},
    {"name": "warnings", "type": "array(object)", "required": false,
     "description": "Each: code, message, field, remediation_hint."},
    {"name": "errors", "type": "array(object)", "required": false,
     "description": "Each: code, message, field, remediation_hint."},
    {"name": "response_content_hash", "type": "string(64)", "required": true},
    {"name": "recorded_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "outcome = REJECTED implies errors has at least one entry",
    "outcome IN (ACCEPTED, ACCEPTED_WITH_WARNINGS) implies errors is empty",
    "outcome = ACCEPTED_WITH_WARNINGS implies warnings has at least one entry",
    "outcome = CLEARANCE_DISABLED implies cleared_content_reference IS NULL AND cleared_content_hash IS NULL"
  ],
  "lifecycle": "Immutable once recorded"
}
```

#### 2.1.16 ZatcaStatusEvent

```json
{
  "name": "ZatcaStatusEvent",
  "kind": "entity",
  "description": "An immutable record of a document, device, or certificate status transition, used as audit evidence.",
  "identity": ["status_event_id"],
  "fields": [
    {"name": "status_event_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "object_type", "type": "enum(EINVOICE|SUBMISSION|CSID|DEVICE|OBLIGATION|EXCEPTION)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": false},
    {"name": "from_status", "type": "string(40)", "required": false},
    {"name": "to_status", "type": "string(40)", "required": true},
    {"name": "occurred_at", "type": "datetime", "required": true},
    {"name": "actor_id", "type": "uuid", "required": false,
     "description": "Null when the transition is performed by a scheduled module check."},
    {"name": "actor_role", "type": "string(60)", "required": false},
    {"name": "reason", "type": "string(500)", "required": false},
    {"name": "correlation_id", "type": "uuid", "required": true},
    {"name": "submission_id", "type": "ref(ZatcaSubmission)", "required": false}
  ],
  "invariants": [
    "each status change of EInvoice, ZatcaSubmission, ZatcaCsid, ZatcaDevice, ZatcaObligation, and ZatcaException has exactly one status event",
    "status events are append-only and never edited or deleted before the retention end date"
  ],
  "lifecycle": "Append-only"
}
```

#### 2.1.17 ZatcaException

```json
{
  "name": "ZatcaException",
  "kind": "aggregate_root",
  "description": "A compliance exception that needs investigation, remediation, waiver, or escalation.",
  "identity": ["exception_id"],
  "fields": [
    {"name": "exception_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "exception_type", "type": "enum(CHAIN_BREAK|COUNTER_GAP|CERTIFICATE_EXPIRY|CSID_INVALID|SUBMISSION_FAILURE|REJECTION|LATE_REPORTING|RECONCILIATION_BREAK|ARCHIVE_INTEGRITY|DUPLICATE_DOCUMENT|DEVICE_QUARANTINE|SHARING_VIOLATION|OTHER)", "required": true},
    {"name": "severity", "type": "enum(LOW|MEDIUM|HIGH|CRITICAL)", "required": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true},
    {"name": "opened_at", "type": "datetime", "required": true},
    {"name": "due_at", "type": "datetime", "required": true},
    {"name": "owner_role", "type": "string(60)", "required": true},
    {"name": "status", "type": "enum(OPEN|IN_PROGRESS|REMEDIATION_PENDING|ESCALATED|RESOLVED|WAIVED|CLOSED)", "required": true},
    {"name": "related_document_ids", "type": "array(uuid)", "required": false},
    {"name": "related_device_id", "type": "ref(ZatcaDevice)", "required": false},
    {"name": "related_csid_id", "type": "ref(ZatcaCsid)", "required": false},
    {"name": "description", "type": "string(1000)", "required": true},
    {"name": "remediation_action", "type": "string(1000)", "required": false},
    {"name": "resolution_evidence", "type": "object", "required": false,
     "description": "{attachment_ids, corrected_document_ids, zatca_reference, recorded_by, recorded_at}"},
    {"name": "waiver_approval", "type": "object", "required": false,
     "description": "{approved_by, approved_at, rationale, expires_at}"},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "status = RESOLVED implies resolution_evidence IS NOT NULL",
    "status = WAIVED implies waiver_approval IS NOT NULL AND waiver_approval.approved_by has Compliance Manager authority",
    "severity = CRITICAL implies owner_role is the Saudi Tax and Compliance Manager",
    "status = CLOSED implies closed_at IS NOT NULL AND prior status IN (RESOLVED, WAIVED)",
    "due_at is derived from opened_at plus the configured aging threshold for the exception type"
  ],
  "lifecycle": "ZAT-SM-004"
}
```

#### 2.1.18 ZatcaIncident

```json
{
  "name": "ZatcaIncident",
  "kind": "aggregate_root",
  "description": "A declared technical failure or outage affecting generation or integration, with the ZATCA notification and the catch-up evidence.",
  "identity": ["incident_id"],
  "fields": [
    {"name": "incident_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "taxpayer_id", "type": "ref(ZatcaTaxpayer)", "required": true},
    {"name": "incident_type", "type": "enum(SYSTEM_FAILURE|CONNECTIVITY|PLATFORM_OUTAGE|CERTIFICATE|DEVICE|OTHER)", "required": true},
    {"name": "started_at", "type": "datetime", "required": true},
    {"name": "ended_at", "type": "datetime", "required": false},
    {"name": "affected_device_ids", "type": "array(uuid)", "required": false},
    {"name": "description", "type": "string(1000)", "required": true},
    {"name": "notification_required", "type": "bool", "required": true},
    {"name": "notified_at", "type": "datetime", "required": false},
    {"name": "notification_reference", "type": "string(100)", "required": false},
    {"name": "documents_issued_during", "type": "int", "required": true, "default": 0},
    {"name": "documents_pending_submission", "type": "int", "required": true, "default": 0},
    {"name": "catch_up_started_at", "type": "datetime", "required": false},
    {"name": "catch_up_completed_at", "type": "datetime", "required": false},
    {"name": "late_documents", "type": "int", "required": true, "default": 0},
    {"name": "status", "type": "enum(OPEN|NOTIFIED|RESOLVED|CATCH_UP_COMPLETE|CLOSED)", "required": true},
    {"name": "evidence", "type": "array(object)", "required": false,
     "description": "Each: attachment_id, type (NOTIFICATION, LOG_EXTRACT, RECONCILIATION), hash, recorded_at."},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "notification_required = true implies notified_at IS NOT NULL before status NOTIFIED",
    "status = CATCH_UP_COMPLETE implies catch_up_completed_at IS NOT NULL AND documents_pending_submission = 0",
    "status = CLOSED implies catch_up_completed_at IS NOT NULL",
    "ended_at IS NOT NULL implies ended_at >= started_at",
    "late_documents <= documents_issued_during"
  ],
  "lifecycle": "ZAT-SM-008"
}
```

#### 2.1.19 EInvoiceArchive

```json
{
  "name": "EInvoiceArchive",
  "kind": "aggregate_root",
  "description": "The immutable record copy of an issued document, its cleared copy where one exists, and all evidence needed to reproduce and defend it.",
  "identity": ["archive_id"],
  "fields": [
    {"name": "archive_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "xml_content_hash", "type": "string(64)", "required": true},
    {"name": "xml_storage_reference", "type": "string(200)", "required": true,
     "description": "Logical reference to the exact signed XML; the content hash is the integrity check."},
    {"name": "pdf_reference", "type": "string(200)", "required": false},
    {"name": "cleared_xml_reference", "type": "string(200)", "required": false},
    {"name": "cleared_xml_hash", "type": "string(64)", "required": false},
    {"name": "cleared_qr_payload", "type": "string(700)", "required": false},
    {"name": "qr_payload_snapshot", "type": "string(700)", "required": true},
    {"name": "stamp_reference", "type": "ref(EInvoiceStamp)", "required": false},
    {"name": "response_ids", "type": "array(uuid)", "required": true},
    {"name": "archived_at", "type": "datetime", "required": true},
    {"name": "retention_end_date", "type": "date", "required": true},
    {"name": "legal_hold", "type": "bool", "required": true, "default": false},
    {"name": "hold_reason", "type": "string(500)", "required": false},
    {"name": "hold_placed_by", "type": "uuid", "required": false},
    {"name": "disposition_status", "type": "enum(ACTIVE|ELIGIBLE|ON_HOLD|DISPOSED)", "required": true},
    {"name": "integrity_checked_at", "type": "datetime", "required": false},
    {"name": "integrity_status", "type": "enum(NOT_CHECKED|VERIFIED|FAILED)", "required": true}
  ],
  "invariants": [
    "one archive per EInvoice",
    "xml_storage_reference and qr_payload_snapshot are immutable after archived_at",
    "legal_hold = true implies disposition_status = ON_HOLD",
    "disposition_status = ELIGIBLE implies today >= retention_end_date AND legal_hold = false",
    "integrity_status = VERIFIED implies the recomputed hash of the stored issued XML equals xml_content_hash",
    "cleared_xml_hash IS NOT NULL implies cleared_xml_reference IS NOT NULL AND cleared_qr_payload IS NOT NULL"
  ],
  "lifecycle": "ZAT-SM-009"
}
```

#### 2.1.20 ZatcaReconciliation

```json
{
  "name": "ZatcaReconciliation",
  "kind": "aggregate_root",
  "description": "A period reconciliation of the e-invoice register to ACR, ACP, and the VAT return, with differences and sign-off.",
  "identity": ["run_id"],
  "fields": [
    {"name": "run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true},
    {"name": "tax_period_start", "type": "date", "required": true},
    {"name": "tax_period_end", "type": "date", "required": true},
    {"name": "scope", "type": "enum(ALL|STANDARD|SIMPLIFIED|RECEIVED)", "required": true},
    {"name": "register_totals", "type": "object", "required": true,
     "description": "{document_count, taxable_amount, tax_amount, credit_note_amount, debit_note_amount, currency}"},
    {"name": "ar_totals", "type": "object", "required": false},
    {"name": "ap_totals", "type": "object", "required": false},
    {"name": "vat_return_totals", "type": "object", "required": false},
    {"name": "differences", "type": "array(object)", "required": true,
     "description": "Each: difference_type, source_a, source_b, amount, document_count, explanation, approved_by."},
    {"name": "tolerance", "type": "money", "required": true},
    {"name": "status", "type": "enum(DRAFT|IN_PROGRESS|RECONCILED|SIGNED_OFF|REOPENED)", "required": true},
    {"name": "prepared_by", "type": "uuid", "required": true},
    {"name": "signed_off_by", "type": "uuid", "required": false},
    {"name": "signed_off_at", "type": "datetime", "required": false},
    {"name": "evidence", "type": "object", "required": false,
     "description": "{report_ids, exception_ids, notes}"}
  ],
  "invariants": [
    "status = SIGNED_OFF implies signed_off_by IS NOT NULL AND every difference.amount <= tolerance OR approved_by IS NOT NULL",
    "tax_period_end >= tax_period_start",
    "a signed-off run is immutable; reopening creates a new run that references the prior run"
  ],
  "lifecycle": "ZAT-SM-010"
}
```

#### 2.1.21 SupplierEInvoiceRecord

```json
{
  "name": "SupplierEInvoiceRecord",
  "kind": "aggregate_root",
  "description": "The purchase-side record of a supplier e-invoice or note, its validation verdict, and its link to the ACP payable; ZAT never issues a document from it.",
  "identity": ["record_id"],
  "fields": [
    {"name": "record_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "supplier_name", "type": "string(300)", "required": true},
    {"name": "supplier_vat_number", "type": "string(15)", "required": false},
    {"name": "supplier_invoice_number", "type": "string(64)", "required": true, "immutable": true},
    {"name": "document_kind", "type": "enum(INVOICE|CREDIT_NOTE|DEBIT_NOTE)", "required": true},
    {"name": "issue_date", "type": "date", "required": true},
    {"name": "supply_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "totals", "type": "object", "required": true,
     "description": "{net: money, tax: money, gross: money}"},
    {"name": "received_xml_hash", "type": "string(64)", "required": false},
    {"name": "received_xml_reference", "type": "string(200)", "required": false},
    {"name": "qr_check", "type": "enum(PASS|FAIL|NOT_PRESENT)", "required": true},
    {"name": "hash_check", "type": "enum(PASS|FAIL|NOT_AVAILABLE)", "required": true},
    {"name": "verdict", "type": "enum(VALID|INVALID|UNVERIFIED)", "required": true},
    {"name": "errors", "type": "array(object)", "required": false,
     "description": "Each: code, field, message, remediation_hint."},
    {"name": "interface_mode", "type": "enum(NATIVE|STUB|MANUAL|LOCAL|SIMULATION)", "required": true, "default": "NATIVE"},
    {"name": "status", "type": "enum(RECORDED|VERIFIED|INVALID|CLOSED)", "required": true},
    {"name": "ap_invoice_reference", "type": "uuid", "required": false,
     "description": "Reference to the ACP invoice or note; ZAT does not own the ACP record."},
    {"name": "recorded_by", "type": "uuid", "required": true},
    {"name": "recorded_at", "type": "datetime", "required": true},
    {"name": "last_checked_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "verdict = VALID implies hash_check = PASS AND qr_check IN (PASS, NOT_PRESENT) AND errors is empty",
    "verdict = INVALID implies errors has at least one entry",
    "verdict = UNVERIFIED implies received_xml_reference IS NULL OR hash_check = NOT_AVAILABLE",
    "supplier_vat_number IS NOT NULL implies supplier_vat_number matches '^3[0-9]{13}3$'",
    "totals.gross.amount = totals.net.amount + totals.tax.amount",
    "status = CLOSED implies verdict IN (VALID, INVALID)"
  ],
  "lifecycle": "ZAT-SM-011"
}
```

#### 2.1.22 ZatcaAuditEntry

```json
{
  "name": "ZatcaAuditEntry",
  "kind": "entity",
  "description": "An append-only audit record of a material action or refusal, including actions that are not status transitions.",
  "identity": ["audit_id"],
  "fields": [
    {"name": "audit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "occurred_at", "type": "datetime", "required": true},
    {"name": "actor_id", "type": "uuid", "required": false,
     "description": "Null only for an automated action; the triggering rule is then recorded in the reason."},
    {"name": "actor_role", "type": "string(60)", "required": false},
    {"name": "action", "type": "enum(CREATE|UPDATE|APPROVE|REFUSE|ISSUE|SUBMIT|RESPONSE|SHARE|REVOKE|ACTIVATE|SIGN_OFF|RETRIEVE|HOLD|DISPOSE|CONFIG_CHANGE)", "required": true},
    {"name": "object_type", "type": "enum(TAXPAYER|OBLIGATION|DEVICE|CSID|CERTIFICATE|RULE_PACK|EINVOICE|SUPPLIER_RECORD|SUBMISSION|EXCEPTION|INCIDENT|ARCHIVE|RECONCILIATION|CONFIGURATION)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "before_summary", "type": "string(1000)", "required": false},
    {"name": "after_summary", "type": "string(1000)", "required": false},
    {"name": "reason", "type": "string(500)", "required": false},
    {"name": "correlation_id", "type": "uuid", "required": true},
    {"name": "source", "type": "enum(USER|AUTOMATED|INTERFACE)", "required": true},
    {"name": "retained_until", "type": "date", "required": true}
  ],
  "invariants": [
    "entries are append-only and are never edited or deleted before retained_until",
    "source = AUTOMATED implies actor_id IS NULL AND reason IS NOT NULL",
    "source IN (USER, INTERFACE) implies actor_id IS NOT NULL",
    "retained_until >= the retention end date of the audited object's record class",
    "a refusal records both the attempted action and the reason for refusal"
  ],
  "lifecycle": "Append-only"
}
```

### 2.2 External Entity Views

Each view below is a local, minimal definition of data owned outside ZAT. ZAT stores the snapshot it
needs as business evidence and never writes the owner's record. Freshness and fallback are stated per
view; a fallback never relaxes validation, approval, or retention.

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master data (external to this module)",
  "purpose": "Identify the legal entity that issues the document and supplies the seller identity.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(300)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "fiscal_calendar_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when the taxpayer profile is created and when a document is issued; the document keeps the seller snapshot.",
  "fallback": "A local legal-entity register supplies the same fields, marked LOCAL_MASTER, with dual-control maintenance."
}
```

```json
{
  "name": "SalesInvoiceView",
  "owner": "Accounts Receivable (external module)",
  "purpose": "Supply the sales invoice data that ZAT converts into a standard or simplified tax invoice.",
  "fields": [
    {"name": "invoice_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "invoice_number", "type": "string(32)", "required": true},
    {"name": "version", "type": "int", "required": true},
    {"name": "invoice_date", "type": "date", "required": true},
    {"name": "supply_date", "type": "date", "required": false},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "customer_snapshot", "type": "object", "required": true,
     "description": "legal names, VAT number, additional ID, address, country, buyer type"},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "exchange_rate_to_sar", "type": "rate", "required": false},
    {"name": "lines", "type": "array(object)", "required": true,
     "description": "Each: description, quantity, unit, unit price, allowance, charge, net, tax category, tax rate, tax amount."},
    {"name": "totals", "type": "object", "required": true,
     "description": "net, tax, gross, discount, prepaid"},
    {"name": "payment_means_code", "type": "string(2)", "required": false},
    {"name": "status", "type": "enum(Draft|Posted|Reversed|Cancelled)", "required": true}
  ],
  "freshness": "Read when the ACR document is posted or when the ACR Specialist requests e-invoicing; ZAT never re-reads a document after issue to change it.",
  "fallback": "A manual import extract with the same fields is accepted from an authorised ACR Specialist and marked MANUAL_IMPORT."
}
```

```json
{
  "name": "SalesCreditNoteView",
  "owner": "Accounts Receivable (external module)",
  "purpose": "Supply the credit or debit note data and the original invoice references for a sales correction.",
  "fields": [
    {"name": "credit_note_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "credit_note_number", "type": "string(32)", "required": true},
    {"name": "version", "type": "int", "required": true},
    {"name": "document_kind", "type": "enum(CREDIT_NOTE|DEBIT_NOTE)", "required": true},
    {"name": "credit_note_date", "type": "date", "required": true},
    {"name": "original_invoice_numbers", "type": "array(string(32))", "required": true},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "lines", "type": "array(object)", "required": true},
    {"name": "totals", "type": "object", "required": true},
    {"name": "status", "type": "enum(Draft|Posted|Reversed|Cancelled)", "required": true}
  ],
  "freshness": "Read when the note is posted; the original invoice must still exist in ACR.",
  "fallback": "Manual import extract as for a sales invoice; the original reference must be supplied, not inferred."
}
```

```json
{
  "name": "PurchaseInvoiceView",
  "owner": "Accounts Payable (external module)",
  "purpose": "Supply the supplier invoice data needed to validate a received e-invoice and to keep the purchase-side compliance register.",
  "fields": [
    {"name": "invoice_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "supplier_invoice_number", "type": "string(64)", "required": true},
    {"name": "supplier_vat_number", "type": "string(15)", "required": false},
    {"name": "invoice_date", "type": "date", "required": true},
    {"name": "supply_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "lines", "type": "array(object)", "required": true},
    {"name": "totals", "type": "object", "required": true},
    {"name": "received_xml_reference", "type": "string(200)", "required": false,
     "description": "Reference to the supplier's e-invoice XML or PDF/A-3, when supplied."},
    {"name": "status", "type": "enum(Draft|Approved|Posted|Reversed|Cancelled)", "required": true}
  ],
  "freshness": "Read at supplier-invoice capture and at validation of the received e-invoice.",
  "fallback": "A manual import extract with the same fields, marked MANUAL_IMPORT; the supplier XML may be absent."
}
```

```json
{
  "name": "PurchaseCreditNoteView",
  "owner": "Accounts Payable (external module)",
  "purpose": "Supply supplier credit and debit note data and the original invoice references.",
  "fields": [
    {"name": "credit_note_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "supplier_credit_note_number", "type": "string(64)", "required": true},
    {"name": "document_kind", "type": "enum(CREDIT_NOTE|DEBIT_NOTE)", "required": true},
    {"name": "credit_note_date", "type": "date", "required": true},
    {"name": "original_invoice_references", "type": "array(string(64))", "required": true},
    {"name": "reason", "type": "string(500)", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "totals", "type": "object", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Posted|Reversed|Cancelled)", "required": true}
  ],
  "freshness": "Read at capture and at validation; not re-read after the register entry is closed.",
  "fallback": "Manual import extract; a missing original reference is reported as a compliance exception."
}
```

```json
{
  "name": "TaxDeterminationView",
  "owner": "VAT (external module)",
  "purpose": "Supply the tax category, rate, exemption reason, and tax amount for each line when an external tax determination is used.",
  "fields": [
    {"name": "determination_id", "type": "uuid", "required": true},
    {"name": "line_reference", "type": "string(40)", "required": true},
    {"name": "jurisdiction", "type": "string(2)", "required": true},
    {"name": "tax_category", "type": "enum(S|Z|E|O)", "required": true},
    {"name": "tax_rate", "type": "decimal(5,2)", "required": true},
    {"name": "exemption_reason_code", "type": "string(20)", "required": false},
    {"name": "taxable_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "effective_date", "type": "date", "required": true}
  ],
  "freshness": "Read at document validation; the determination is snapshotted on the line.",
  "fallback": "A local effective-dated tax table maintained by the Tax and Compliance Manager; every locally determined line is marked LOCAL and is subject to the same validation."
}
```

```json
{
  "name": "BusinessPartnerView",
  "owner": "Business partner master data (external to this module)",
  "purpose": "Refresh buyer or supplier identity, VAT number, address, and status.",
  "fields": [
    {"name": "partner_id", "type": "uuid", "required": true},
    {"name": "legal_name_ar", "type": "string(300)", "required": false},
    {"name": "legal_name_en", "type": "string(300)", "required": true},
    {"name": "vat_number", "type": "string(15)", "required": false},
    {"name": "additional_ids", "type": "array(object)", "required": false},
    {"name": "address", "type": "object", "required": false},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read when a document is captured or validated; the document keeps the party snapshot taken at issue.",
  "fallback": "The ACR or ACP document snapshot is used as supplied; a missing or malformed identifier is a validation error, not silently defaulted."
}
```

```json
{
  "name": "FatooraPlatformView",
  "owner": "ZATCA Fatoora platform (external authority)",
  "purpose": "Represent the platform's availability and which submission modes it currently accepts.",
  "fields": [
    {"name": "environment", "type": "enum(SANDBOX|SIMULATION|PRODUCTION)", "required": true},
    {"name": "available", "type": "bool", "required": true},
    {"name": "clearance_enabled", "type": "bool", "required": true},
    {"name": "reporting_enabled", "type": "bool", "required": true},
    {"name": "last_checked_at", "type": "datetime", "required": true},
    {"name": "last_notice_reference", "type": "string(100)", "required": false}
  ],
  "freshness": "Checked at submission and at each retry; a cached value older than the configured platform-status staleness is not used to decide a submission mode.",
  "fallback": "The platform is treated as unavailable, submissions are queued, and no standard document is shared."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Business meaning |
|---|---|---|
| `ZatcaTaxpayer` → `ZatcaObligation` | 1 : 0..* | A taxpayer has one effective obligation per phase period; history is retained. |
| `ZatcaTaxpayer` → `ZatcaDevice` | 1 : 0..* | A taxpayer may operate several devices, each with its own sequence and chain. |
| `ZatcaDevice` → `ZatcaCsid` | 1 : 0..* | A device has at most one active production CSID and may have historical compliance and production CSIDs. |
| `ZatcaCsid` → `ZatcaCertificate` | 1 : 1 | The CSID is represented by one certificate; renewal replaces both. |
| `ZatcaDevice` → `InvoiceCounter` | 1 : 1 | One counter and one chain exist for the life of the device. |
| `ZatcaTaxpayer` → `EInvoice` | 1 : 0..* | Every issued document belongs to exactly one taxpayer and one legal entity. |
| `EInvoice` → `EInvoiceLine` | 1 : 1..* | A document has at least one supply line. |
| `EInvoice` → `EInvoiceTaxBreakdown` | 1 : 1..* | One breakdown exists per tax category and rate present. |
| `EInvoice` → `EInvoiceParty` | 1 : 2 | One seller snapshot and one buyer snapshot per document. |
| `EInvoice` → `EInvoiceQr` | 1 : 0..1 | A QR exists once the document is issued (Phase 1 or simplified) or cleared (standard Phase 2). |
| `EInvoice` → `EInvoiceStamp` | 1 : 0..1 | A stamp exists for Phase 2 documents from issuance. |
| `EInvoice` → `ZatcaSubmission` | 1 : 0..* | Each submission attempt is recorded; the document keeps the successful one. |
| `ZatcaSubmission` → `ZatcaResponse` | 1 : 0..1 | A completed submission has one business response. |
| `EInvoice` → `EInvoiceArchive` | 1 : 1 | The evidence archive is created at issuance and never replaced. |
| `EInvoice` → `ZatcaException` | 1 : 0..* | Rejections, late reporting, and sharing violations raise exceptions linked to the document. |
| `ZatcaDevice` → `ZatcaException` | 1 : 0..* | Certificate, counter, and device exceptions are linked to the device. |
| `ZatcaIncident` → `EInvoice` | 1 : 0..* | Documents issued or queued during an incident are linked for catch-up evidence. |
| `ZatcaReconciliation` → `EInvoice` | 1 : 0..* | A reconciliation run covers a period and lists the documents and totals in scope. |
| `ZatcaTaxpayer` → `SupplierEInvoiceRecord` | 1 : 0..* | Purchase-side records of supplier e-invoices; each links to an ACP payable but is not an issued document. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 ZAT-SM-001 — EInvoice lifecycle

| State | Meaning |
|---|---|
| `Draft` | Data captured; no identifiers allocated; editable. |
| `Validated` | Local rule-pack validation passed with no errors; editable only through re-validation. |
| `Issued` | Numbered, UUID assigned, Phase 2 identifiers and stamp applied; the document is legally issued and immutable. |
| `PendingClearance` | A standard Phase 2 document is queued or in flight for clearance; it may not be shared. |
| `Cleared` | ZATCA cleared the standard document; the cleared content and QR are stored; sharing is permitted. |
| `PendingReporting` | A simplified Phase 2 document is issued and awaiting reporting; sharing at issue is permitted. |
| `Reported` | ZATCA accepted the simplified document, with or without warnings. |
| `Rejected` | ZATCA rejected the document; it is not a valid tax invoice and must be remediated. |
| `NotReported` | Reporting failed and the simplified document is deemed invalid; a corrected document is required. |
| `Cancelled` | A draft was cancelled before issuance; no identifiers were consumed. |
| `Archived` | Retention disposition completed; the record remains retrievable until its retention end date. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Validate | Rule pack active; no errors | Validated | Validation result stored; rule pack version fixed |
| Draft | Cancel | No identifier allocated | Cancelled | Cancellation reason and actor recorded |
| Validated | Cancel | No identifier allocated | Cancelled | Cancellation reason and actor recorded |
| Validated | Issue | Device active; CSID valid; counter available; totals balance | Issued | UUID, IRN, ICV, hash, PIH, stamp, QR allocated; archive created; status event |
| Issued | Submit for clearance | Document is standard; phase 2; not already submitted | PendingClearance | Submission queued with idempotency key |
| PendingClearance | Clearance accepted | Response accepted or accepted with warnings | Cleared | Cleared XML, ZATCA stamp and QR stored; sharing allowed |
| PendingClearance | Clearance rejected | Response contains at least one error | Rejected | Exception opened; no sharing; reissue required |
| Issued | Submit for reporting | Document is simplified; phase 2; within or beyond the window | PendingReporting | Submission queued; due time recorded |
| PendingReporting | Report accepted | Response accepted or accepted with warnings | Reported | Response stored; warnings retained |
| PendingReporting | Report rejected | Response contains at least one error | NotReported | Exception opened; correction required |
| Rejected | Archive | Retention disposition reached | Archived | Archive marked disposed |
| NotReported | Archive | Retention disposition reached | Archived | Archive marked disposed |
| Cleared | Archive | Retention disposition reached | Archived | Archive marked disposed |
| Reported | Archive | Retention disposition reached | Archived | Archive marked disposed |
| Issued | Archive | Retention disposition reached; no open submission | Archived | Archive marked disposed; the compliance state is retained |

Sharing is a separate transition on `sharing_status`, not on `status`: `NOT_SHAREABLE → SHAREABLE`
when the phase and clearance state permit; `SHAREABLE → SHARED` when the buyer copy is released with
evidence; `SHAREABLE → SHARING_BLOCKED` when a hold or stamp-verification failure is raised. A
standard Phase 2 document never reaches `SHAREABLE` before `Cleared`.

#### 2.4.2 ZAT-SM-002 — Submission lifecycle

| State | Meaning |
|---|---|
| `CREATED` | Submission record exists with its payload hash and idempotency key. |
| `QUEUED` | Waiting for the next attempt, with a next-attempt time. |
| `IN_FLIGHT` | An attempt is in progress; the outcome is not yet known. |
| `ACCEPTED` / `ACCEPTED_WITH_WARNINGS` | Terminal acceptance. |
| `REJECTED` | Terminal business rejection for this document version. |
| `FAILED` | Transport, authentication, or platform failure; retryable. |
| `ABANDONED` | Cancelled by an authorised actor or expired after the configured maximum age. |
| `MANUAL_RECORDED` | The document was submitted through a permitted manual portal and evidence was recorded. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| CREATED | Enqueue | Document issued; not already queued for the same attempt group | QUEUED | Next attempt time and attempt count set |
| QUEUED | Start attempt | Platform available; attempt count below limit | IN_FLIGHT | Attempt number incremented; submitted_at recorded |
| IN_FLIGHT | Accepted | No errors in response | ACCEPTED | Response stored; document status advanced |
| IN_FLIGHT | Accepted with warnings | No errors; warnings present | ACCEPTED_WITH_WARNINGS | Response and warnings stored; no resubmission |
| IN_FLIGHT | Rejected | At least one error | REJECTED | Response stored; exception opened |
| IN_FLIGHT | Failed | Transport, authentication, or platform failure | FAILED | Failure class recorded; retry scheduled |
| FAILED | Retry | Attempt limit not reached; document still valid | QUEUED | Backoff applied |
| QUEUED | Abandon | Actor cancels or maximum age reached | ABANDONED | Reason and actor recorded; exception remains open |
| QUEUED / FAILED | Record manual submission | Manual fallback approved; portal evidence supplied | MANUAL_RECORDED | Evidence stored; document status set according to the portal outcome |

#### 2.4.3 ZAT-SM-003 — CSID and certificate lifecycle

| State | Meaning |
|---|---|
| `REQUESTED` | Onboarding or renewal requested; OTP and certificate signing request evidence recorded. |
| `ISSUED` | A CSID was received; compliance or production use has not yet been activated. |
| `ACTIVE` | The production CSID is the device's stamping and submission credential. |
| `RENEWAL_DUE` | The certificate is inside the renewal lead time; stamping is still permitted. |
| `EXPIRED` | The certificate validity has passed; stamping and submission are blocked. |
| `REVOKED` | The CSID was revoked; the device is quarantined. |
| `REPLACED` | A renewal produced a successor; the old CSID is retained as history. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| REQUESTED | Compliance CSID issued | OTP valid; CSR accepted | ISSUED | Certificate stored; compliance checks may run |
| ISSUED | Production CSID issued | Compliance checks passed | ACTIVE | Device active; counter initialised; prior CSID (if any) REPLACED |
| ACTIVE | Enter renewal window | valid_to - now <= lead time | RENEWAL_DUE | Exception raised at MEDIUM if not renewed by the due date |
| RENEWAL_DUE | Renew | New certificate issued and verified | REPLACED | New CSID ACTIVE; chain continues on the same device |
| ACTIVE / RENEWAL_DUE | Expire | now >= valid_to | EXPIRED | Submissions and stamping blocked; CRITICAL exception |
| Any non-terminal | Revoke | Authority and reason recorded | REVOKED | Device QUARANTINED; queued submissions suspended |
| ISSUED | Discard compliance CSID | Compliance checks complete or failed | REVOKED | Compliance credential never used for production |

#### 2.4.4 ZAT-SM-004 — Exception lifecycle

| State | Meaning |
|---|---|
| `OPEN` | Exception raised and unassigned or newly assigned. |
| `IN_PROGRESS` | Owner is investigating. |
| `REMEDIATION_PENDING` | A correction, reissue, renewal, or platform action is under way. |
| `ESCALATED` | Breached the aging threshold or requires Compliance Manager authority. |
| `RESOLVED` | Remediation completed with evidence. |
| `WAIVED` | Accepted without remediation under documented authority. |
| `CLOSED` | Resolved or waived and reviewed. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| OPEN | Assign | Owner role named | IN_PROGRESS | Owner and due date recorded |
| IN_PROGRESS | Start remediation | Action identified | REMEDIATION_PENDING | Remediation action recorded |
| REMEDIATION_PENDING | Resolve | Evidence supplied | RESOLVED | Resolution evidence stored |
| OPEN / IN_PROGRESS / REMEDIATION_PENDING | Escalate | Due date passed or severity raised | ESCALATED | Compliance Manager notified; escalation recorded |
| IN_PROGRESS | Waive | Waiver approved with rationale and expiry | WAIVED | Approval evidence stored |
| RESOLVED / WAIVED | Close | Review complete | CLOSED | Closure actor and date recorded |

#### 2.4.5 ZAT-SM-005 — Taxpayer registration and obligation

| State | Meaning |
|---|---|
| `ACTIVE` (taxpayer) | VAT registration is active; documents may be issued. |
| `INACTIVE` (taxpayer) | Issuance suspended by the taxpayer; records remain. |
| `DEREGISTERED` (taxpayer) | VAT registration ended; no new documents; archive retained. |
| `NOT_APPLICABLE` (obligation) | The phase does not apply to the taxpayer. |
| `UPCOMING` (obligation) | The phase or deadline is in the future. |
| `DUE` (obligation) | The integration deadline is within the configured preparation window. |
| `ACTIVE` (obligation) | The phase applies and is in force. |
| `OVERDUE` (obligation) | The deadline passed without the required readiness. |
| `SUSPENDED` (obligation) | The obligation is paused by ZATCA notice or deregistration. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Taxpayer ACTIVE | Suspend | Compliance Manager decision | INACTIVE | Issuance blocked; open submissions may continue |
| Taxpayer INACTIVE | Reactivate | VAT registration active; approval | ACTIVE | Issuance re-enabled |
| Taxpayer ACTIVE / INACTIVE | Deregister | ZATCA deregistration evidence | DEREGISTERED | Devices retired; CSIDs revoked; no new issuance |
| Obligation UPCOMING | Reach deadline window | Deadline - today <= preparation window | DUE | Readiness tasks and exceptions raised |
| Obligation DUE | Integrate | Device active, CSID active, compliance checks passed | ACTIVE | Phase 2 issuance enabled |
| Obligation DUE / ACTIVE | Miss deadline | today > deadline and not ready | OVERDUE | CRITICAL exception; escalation |
| Obligation ACTIVE | Suspend | ZATCA notice | SUSPENDED | Phase 2 submissions paused; Phase 1 generation continues |

#### 2.4.6 ZAT-SM-006 — Device lifecycle

| State | Meaning |
|---|---|
| `REGISTERED` | Device record exists; no credential. |
| `ONBOARDING` | OTP, CSR, and compliance checks in progress. |
| `ACTIVE` | Production CSID active; device may issue and submit. |
| `QUARANTINED` | Device is blocked after a certificate, counter, or chain exception. |
| `RETIRED` | Device is out of service; its chain is closed. |
| `REVOKED` | Device credential was revoked; the device must not be reused. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| REGISTERED | Begin onboarding | Taxpayer active | ONBOARDING | OTP evidence and CSR recorded |
| ONBOARDING | Activate | Production CSID active; compliance checks passed | ACTIVE | Counter initialised; chain start recorded |
| ACTIVE | Quarantine | Chain break, CSID invalidity, or sharing violation | QUARANTINED | New issuance blocked; exception opened |
| QUARANTINED | Release | Root cause fixed and evidence accepted | ACTIVE | Device resumes on the same chain |
| ACTIVE / QUARANTINED | Retire | Device replaced or site closed | RETIRED | Chain closed; last hash retained |
| Any non-terminal | Revoke | CSID revocation or compromise | REVOKED | No further use; replacement device required |

#### 2.4.7 ZAT-SM-007 — Rule pack lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| DRAFT | Activate | Effective date reached; checksum verified; approval recorded | ACTIVE | Prior pack SUPERSEDED; documents validated after this point use the new pack |
| ACTIVE | Supersede | New pack activated | SUPERSEDED | Historical validation results unchanged |
| DRAFT / ACTIVE | Withdraw | ZATCA withdrawal or error | WITHDRAWN | New activations blocked; existing documents unchanged |

#### 2.4.8 ZAT-SM-008 — Incident lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| OPEN | Notify ZATCA | Notification required; reference recorded | NOTIFIED | Notification evidence stored |
| OPEN / NOTIFIED | Resolve | Failure ended; system restored | RESOLVED | End time and cause recorded |
| RESOLVED | Catch up | All affected documents submitted | CATCH_UP_COMPLETE | Late documents counted; evidence stored |
| CATCH_UP_COMPLETE | Close | Review complete | CLOSED | Closure recorded |

#### 2.4.9 ZAT-SM-009 — Archive retention and disposition

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| ACTIVE | Mark eligible | today >= retention_end_date and no legal hold | ELIGIBLE | Disposition review opened |
| ACTIVE / ELIGIBLE | Place hold | Legal or audit instruction | ON_HOLD | Hold reason, authority, date recorded |
| ON_HOLD | Release hold | Hold authority released | ACTIVE or ELIGIBLE | Release evidence recorded |
| ELIGIBLE | Dispose | Disposition approved; no hold | DISPOSED | Content removed; disposition evidence retained |

#### 2.4.10 ZAT-SM-010 — Reconciliation lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| DRAFT | Start | Period data available | IN_PROGRESS | Totals gathered from register, ACR, ACP, VAT |
| IN_PROGRESS | Reconcile | All differences explained or within tolerance | RECONCILED | Difference schedule stored |
| RECONCILED | Sign off | Compliance Manager approval | SIGNED_OFF | Sign-off evidence stored; run immutable |
| SIGNED_OFF | Reopen | New evidence or late document | REOPENED | Prior run retained; a new run is created |

#### 2.4.11 ZAT-SM-011 — Supplier e-invoice record

| State | Meaning |
|---|---|
| `RECORDED` | The supplier document data was received; no validation verdict yet. |
| `VERIFIED` | The received XML, hash, QR, and identifiers passed validation. |
| `INVALID` | At least one check failed; ACP is informed and the record remains evidence. |
| `CLOSED` | The record is linked to the ACP payable and the period is closed; no further change. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| RECORDED | Verify | XML present; hash and QR checks complete | VERIFIED or INVALID | Verdict, errors, and checks stored |
| RECORDED | Leave unverified | No XML supplied | RECORDED | `UNVERIFIED` verdict; ACP informed |
| VERIFIED / INVALID | Close | ACP reference recorded; period closed | CLOSED | Link stored; no further edit |
| INVALID | Correct evidence | Supplier issues a corrected document | VERIFIED or INVALID | New record linked to the corrected source; the original remains |


### 2.5 Key Invariants

| ID | Invariant | Checked |
|---|---|---|
| ZAT-INV-001 | Every issued document has a unique UUID, invoice number, and (Phase 2) ICV. | At issuance |
| ZAT-INV-002 | ICV values are unique per device and increase by exactly one; no value is reused. | At issuance and continuously |
| ZAT-INV-003 | PIH of a document equals the invoice hash of the immediately preceding document of the same device, including rejected and not-reported documents. | At issuance |
| ZAT-INV-004 | The first document of a device uses the configured ZATCA seed as its PIH. | At device activation |
| ZAT-INV-005 | The invoice hash is recomputable from the archived signed XML after removing the UBL extensions, QR reference, and signature, then canonicalising and hashing. | At issuance and on archive verification |
| ZAT-INV-006 | A Phase 2 document's stamp is made with an active production CSID whose certificate was valid at the signing time. | At issuance and continuously |
| ZAT-INV-007 | A Phase 2 QR has nine tags; a Phase 1 QR has five; tags 1–5 match the document's seller, VAT number, issue timestamp, gross total, and VAT total. | At QR generation |
| ZAT-INV-008 | A standard Phase 2 document is not shared before clearance is accepted, except where ZATCA has disabled clearance and accepted it through reporting. | At sharing |
| ZAT-INV-009 | A simplified Phase 2 document is reported within 24 hours of generation, or the lateness is recorded as an exception. | Continuously |
| ZAT-INV-010 | A document with status `Rejected` or `NotReported` is never shared as a valid tax invoice. | At sharing |
| ZAT-INV-011 | Document totals satisfy line, tax-breakdown, and gross arithmetic within zero tolerance. | At validation and issuance |
| ZAT-INV-012 | VAT is also expressed in SAR for every document whose currency is not SAR. | At validation |
| ZAT-INV-013 | Credit and debit notes carry at least one billing reference and a correction reason. | At validation |
| ZAT-INV-014 | Seller and buyer VAT numbers, when present, are 15 digits beginning and ending with 3. | At validation |
| ZAT-INV-015 | Export documents carry no buyer VAT number. | At validation |
| ZAT-INV-016 | Human-readable fields are present in Arabic on every issued document. | At validation |
| ZAT-INV-017 | A device has exactly one active production CSID and exactly one counter and chain. | Continuously |
| ZAT-INV-018 | Every successful submission has one response; every rejection has at least one error and an exception. | At response recording |
| ZAT-INV-019 | The archive copy of an issued document is byte-identical to what was submitted and is immutable. | On archive write and integrity check |
| ZAT-INV-020 | A document is never deleted, renumbered, or re-dated; corrections are new credit or debit notes. | Continuously |

## 3. Functional Requirements

### 3.1 Taxpayer, Obligation, and Rule Packs

#### ZAT-FR-001 — Maintain the ZATCA taxpayer profile

- **Priority:** Must
- **Actors:** Saudi Tax and Compliance Manager, Master Data Steward
- **Statement:** The module shall record and maintain the taxpayer identity used on every document: legal
  entity, VAT registration number, registration status and date, commercial registration, the
  additional seller identifier and its scheme, Arabic and English legal names, registered address,
  VAT group membership, and default currency.
- **Preconditions:** The legal entity exists and is active.
- **Trigger:** Initial setup, a change in registration data, or receipt of a ZATCA notice.
- **Outcome:** An active `ZatcaTaxpayer` record; every new document snapshots its seller identity from
  it.
- **Rules:** ZAT-BR-001, ZAT-BR-017
- **Acceptance criteria:**
  1. Given a VAT number of 15 digits beginning and ending with 3, when the profile is saved, then it is
     active and available for issuance.
  2. Given a VAT number of 14 digits, when the profile is saved, then the module rejects it with
     ZAT-E-006 and does not create an active profile.
  3. Given a profile change after documents were issued, when the change is saved, then existing
     documents keep their original seller snapshot and only new documents use the new data.

#### ZAT-FR-002 — Record the integration phase, wave, and deadline

- **Priority:** Must
- **Actors:** Saudi Tax and Compliance Manager
- **Statement:** The module shall record the taxpayer's e-invoicing phase, the ZATCA wave label, and the
  integration deadline from the ZATCA notice, with the notice reference and evidence, and shall apply
  the phase effective from its start date without deriving either the wave or the deadline from any
  built-in rule.
- **Preconditions:** The taxpayer profile exists.
- **Trigger:** A ZATCA integration notice, a phase change, or a periodic readiness review.
- **Outcome:** A `ZatcaObligation` record with status `UPCOMING`, `DUE`, `ACTIVE`, or `OVERDUE`, and a
  readiness position for the taxpayer.
- **Rules:** ZAT-BR-002, ZAT-BR-032
- **Acceptance criteria:**
  1. Given a Phase 2 taxpayer with wave label "24" and deadline 2026-06-30 recorded from its notice
     (a historical example, not a default), when readiness is assessed on 2026-05-01, then the
     obligation is `DUE` and the missing production CSIDs and devices are listed.
  2. Given a Phase 1 taxpayer with no integration deadline, when a user attempts to submit a standard
     document for clearance, then the module blocks it with ZAT-E-002.
  3. Given a Phase 2 obligation without a recorded deadline, when the obligation is saved, then the
     module rejects it with ZAT-E-002; no deadline is assumed from a wave number.

#### ZAT-FR-003 — Manage VAT group membership

- **Priority:** Could
- **Actors:** Saudi Tax and Compliance Manager
- **Statement:** The module shall record whether the taxpayer is a VAT group lead or member, the group
  VAT registration number, and the member's own VAT number, and shall use the group VAT number on
  documents issued under the group registration.
- **Preconditions:** The taxpayer profile exists; group evidence is available.
- **Trigger:** Joining, leaving, or changing a VAT group.
- **Outcome:** Updated `ZatcaTaxpayer.vat_group`; documents issued after the change use the correct
  registration number.
- **Rules:** ZAT-BR-001
- **Acceptance criteria:**
  1. Given a group member with a group VAT number, when a document is issued, then the seller VAT
     number is the group number and the member number is retained as evidence.
  2. Given a member whose own registration is suspended on joining the group, when the module attempts
     to issue under the member number, then it blocks with ZAT-E-001.
  3. Given a group change after documents were issued, when the change is saved, then existing
     documents are not re-labelled.

#### ZAT-FR-004 — Activate and roll back ZATCA rule packs

- **Priority:** Should
- **Actors:** Saudi Tax and Compliance Manager
- **Statement:** The module shall store ZATCA rule-pack versions with their schema version, effective
  dates, validation rules, code lists, checksum, and source reference, and shall activate a version for
  a stated effective date only with recorded approval; a document is validated with the pack effective
  on its issue date and keeps that version.
- **Preconditions:** The pack content has been reviewed and its checksum verified.
- **Trigger:** Publication of a new ZATCA specification or correction of a defective pack.
- **Outcome:** One `ACTIVE` pack per schema version; prior pack `SUPERSEDED`; validation evidence shows
  the pack version used.
- **Rules:** ZAT-BR-032
- **Acceptance criteria:**
  1. Given an approved new pack effective 2027-01-01, when it is activated on 2026-12-20, then
     documents issued on or after 2027-01-01 use it and earlier documents keep their version.
  2. Given two packs with overlapping effective dates and the same schema version, when the second is
     activated, then the module rejects the activation with ZAT-E-026.
  3. Given a document validated with an earlier pack, when the pack is superseded, then re-validation
     is not performed and the original result remains evidence.

#### ZAT-FR-005 — Handle deregistration and suspension

- **Priority:** Should
- **Actors:** Saudi Tax and Compliance Manager, E-Invoicing Administrator
- **Statement:** The module shall suspend new issuance when the VAT registration is suspended, and
  shall stop new issuance, retire devices, and revoke credentials when the registration is
  deregistered, while keeping all records retrievable for the retention period.
- **Preconditions:** ZATCA registration-status evidence is recorded.
- **Trigger:** Registration-status change or a ZATCA notice.
- **Outcome:** Taxpayer `INACTIVE` or `DEREGISTERED`; devices `RETIRED`; CSIDs `REVOKED`; archive intact.
- **Rules:** ZAT-BR-001, ZAT-BR-036
- **Acceptance criteria:**
  1. Given a suspension, when a new document is requested, then it is blocked with ZAT-E-001, while
     submissions already in flight may complete.
  2. Given a deregistration, when the status is recorded, then all active devices are retired and their
     production CSIDs revoked.
  3. Given a deregistered taxpayer, when an auditor retrieves a document from the archive, then it is
     still available until its retention end date.

### 3.2 Devices, CSIDs, and Certificates

#### ZAT-FR-006 — Register an EGS device

- **Priority:** Must
- **Actors:** E-Invoicing Administrator
- **Statement:** The module shall register each EGS device with a unique code, serial number, site,
  environment, invoice-number pattern, and its own invoice sequence, counter, and chain, and shall not
  allow a device's sequence or counter to be shared with another device.
- **Preconditions:** The taxpayer is active and the site is authorised.
- **Trigger:** Deployment of a new device or a replacement device.
- **Outcome:** A `ZatcaDevice` in `REGISTERED` with `next_sequence_number` and a new `InvoiceCounter`
  initialised on activation.
- **Rules:** ZAT-BR-005
- **Acceptance criteria:**
  1. Given a new device code and serial, when the device is registered, then it is `REGISTERED` and
     cannot issue documents until activation.
  2. Given a duplicate device code for the same taxpayer, when registration is attempted, then the
     module rejects it with ZAT-E-003.
  3. Given a replacement device, when activated, then it starts a new chain at ICV 1 and the retired
     device's chain is closed without merging.

#### ZAT-FR-007 — Onboard a device and obtain its CSIDs

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Certificate Custodian
- **Statement:** The module shall record the onboarding steps for a device — one-time-password request,
  certificate signing request, compliance CSID, compliance checks, and production CSID — with the time
  and evidence of each step, and shall activate the device only after the production CSID is issued.
- **Preconditions:** The taxpayer is active; the device is registered; an authorised actor requests
  onboarding.
- **Trigger:** New device deployment or credential replacement.
- **Outcome:** Device `ACTIVE`, production CSID `ACTIVE`, certificate `VALID`.
- **Rules:** ZAT-BR-003, ZAT-BR-004
- **Acceptance criteria:**
  1. Given a valid one-time password and an accepted signing request, when the compliance checks pass
     and the production CSID is issued, then the device becomes `ACTIVE` and its counter starts at 1
     with the configured seed.
  2. Given a one-time password requested more than one hour before use, when onboarding continues, then
     the module rejects the step with ZAT-E-004 and requires a new password.
  3. Given failed compliance checks, when the result is recorded, then no production CSID is created and
     the device remains `ONBOARDING`.

#### ZAT-FR-008 — Enforce CSID environment and single active stamp

- **Priority:** Must
- **Actors:** E-Invoicing Administrator
- **Statement:** The module shall permit only a production CSID that belongs to the device and the
  production environment to stamp documents or submit them, shall never use a compliance CSID for
  production clearance or reporting, and shall keep at most one active production CSID per device.
- **Preconditions:** At least one CSID exists for the device.
- **Trigger:** Issuance or submission.
- **Outcome:** The document references the active production CSID; a superseded CSID remains as history.
- **Rules:** ZAT-BR-003, ZAT-BR-004
- **Acceptance criteria:**
  1. Given an active production CSID for the device, when a Phase 2 document is issued, then the stamp
     references it and the environment is `PRODUCTION`.
  2. Given a compliance CSID, when a production submission is attempted, then the module rejects it with
     ZAT-E-004.
  3. Given a second production CSID activated on the same device, when activation completes, then the
     prior CSID becomes `REPLACED` and no document is stamped with both.

#### ZAT-FR-009 — Renew a CSID before expiry

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Certificate Custodian
- **Statement:** The module shall calculate the renewal due date from the certificate expiry and the
  configured lead time, raise an exception when the certificate enters the renewal window, and renew
  the credential without breaking the device's invoice sequence or hash chain.
- **Preconditions:** The device has an active production CSID.
- **Trigger:** Entering the renewal window, a scheduled daily check, or an advisor request.
- **Outcome:** New CSID `ACTIVE`; old CSID `REPLACED`; the chain continues at the next ICV.
- **Rules:** ZAT-BR-003
- **Acceptance criteria:**
  1. Given a certificate expiring 2027-06-30 and a 60-day lead time, when the date reaches 2027-05-01,
     then the CSID is `RENEWAL_DUE` and a MEDIUM exception is opened.
  2. Given a completed renewal, when the next document is issued, then it uses the new CSID and the next
     ICV in the same chain.
  3. Given an expired certificate, when issuance is attempted, then the module blocks it with ZAT-E-004
     and quarantines the device.

#### ZAT-FR-010 — Revoke a CSID and control certificate custody

- **Priority:** Should
- **Actors:** E-Invoicing Administrator, Certificate Custodian, Saudi Tax and Compliance Manager
- **Statement:** The module shall record CSID revocation with a reason and the authority that approved
  it, quarantine the device, and maintain custody evidence for every credential, including the
  custodian, the custody period, handovers, and access references.
- **Preconditions:** The CSID exists; the revocation reason is known.
- **Trigger:** Compromise, loss, device discontinuation, inaccurate data, unauthorised onboarding, major
  upgrade, or renewal.
- **Outcome:** CSID `REVOKED` or `REPLACED`; device `QUARANTINED` or `RETIRED`; custody record updated.
- **Rules:** ZAT-BR-003, ZAT-BR-036
- **Acceptance criteria:**
  1. Given a suspected key compromise, when revocation is approved, then the CSID is `REVOKED`, the
     device is `QUARANTINED`, and no further document is issued from it.
  2. Given a custodian handover without a handover reference, when the custody record is saved, then the
     module rejects it with ZAT-E-023.
  3. Given a renewal, when the old CSID is replaced, then its revocation reason is `RENEWAL` and the new
     credential is linked to it.

### 3.3 Document Determination and Data Capture

#### ZAT-FR-011 — Accept ACR and ACP document data

- **Priority:** Must
- **Actors:** Accounts Receivable Specialist, Accounts Payable Specialist
- **Statement:** The module shall accept a posted sales invoice or note from ACR, or a manual import
  extract when ACR is absent, and create an `EInvoice` draft; it shall accept a purchase invoice or note
  from ACP, or a manual import extract, and create a `SupplierEInvoiceRecord` for validation and
  reconciliation, without issuing a sales document.
- **Preconditions:** The source document is posted in its owning module or the import extract is
  authorised.
- **Trigger:** ACR or ACP posts a document, or an authorised actor imports an extract.
- **Outcome:** A `Draft` e-invoice with lines, parties, tax data, and totals, or a
  `SupplierEInvoiceRecord`; no sales identifiers are consumed for a purchase record.
- **Rules:** ZAT-BR-006
- **Acceptance criteria:**
  1. Given a posted ACR invoice, when it is received, then a draft exists with the same number, date,
     currency, lines, and totals.
  2. Given a posted ACP supplier invoice, when it is received, then a `SupplierEInvoiceRecord` exists
     with verdict `UNVERIFIED`, and no e-invoice is issued.
  3. Given an import extract missing the buyer identity, when it is accepted, then the draft is created
     but cannot be validated until the identity is supplied.

#### ZAT-FR-012 — Determine the document type and subtype

- **Priority:** Must
- **Actors:** Accounts Receivable Specialist, Accounts Payable Specialist
- **Statement:** The module shall determine whether a document is a standard or simplified invoice,
  credit note, or debit note from the buyer type, the buyer VAT registration, the supply scenario, and
  the original document for a note, and shall not allow the type to be chosen arbitrarily.
- **Preconditions:** Buyer identity and the source document are available.
- **Trigger:** Draft creation or correction of the buyer data.
- **Outcome:** A `document_type` and a matching transaction subtype.
- **Rules:** ZAT-BR-019, ZAT-BR-020
- **Acceptance criteria:**
  1. Given a buyer with a valid VAT number in a business-to-business supply, when the type is
     determined, then it is `STANDARD_INVOICE`.
  2. Given a consumer buyer with no VAT number, when the type is determined, then it is
     `SIMPLIFIED_INVOICE`.
  3. Given a credit note against a standard invoice, when the type is determined, then it is
     `STANDARD_CREDIT_NOTE`; against a simplified invoice it is `SIMPLIFIED_CREDIT_NOTE`.
  4. Given a foreign buyer outside Saudi Arabia, when the type is determined, then it is a standard
     invoice with the export flag and no buyer VAT number.

#### ZAT-FR-013 — Assign the invoice type and transaction code

- **Priority:** Must
- **Actors:** Saudi Tax and Compliance Manager (configuration), module
- **Statement:** The module shall assign the UBL invoice type code (388 invoice, 381 credit note, 383
  debit note) and the seven-position transaction code `NNPNESB` — subtype, third party, nominal,
  export, summary, self-billed — and shall reject a combination that is not permitted for the document
  type or this release.
- **Preconditions:** Document type and flags are known.
- **Trigger:** Draft validation.
- **Outcome:** `invoice_type_code` and `transaction_code` stored and printed on the document.
- **Rules:** ZAT-BR-037
- **Acceptance criteria:**
  1. Given a standard invoice with no special flag, when the code is assigned, then it is `388` and
     `0100000`.
  2. Given a simplified invoice with no special flag, when the code is assigned, then it is `388` and
     `0200000`; a standard export invoice is `388` and `0100100`.
  3. Given a self-billed or third-party flag, when the code is assigned, then the module rejects the
     document with ZAT-E-009 because those arrangements are not supported in this release.

#### ZAT-FR-014 — Snapshot parties and validate identifiers

- **Priority:** Must
- **Actors:** Accounts Receivable Specialist, Accounts Payable Specialist, Master Data Steward
- **Statement:** The module shall snapshot the seller and buyer legal names, VAT numbers, additional
  identifiers, and addresses at issue, validate the 15-digit VAT format, require a buyer address for
  standard documents, and require an additional buyer identifier when the buyer is not VAT registered.
- **Preconditions:** Party data is present in the source document or master data.
- **Trigger:** Validation and issuance.
- **Outcome:** `EInvoiceParty` snapshots that later master-data changes do not alter.
- **Rules:** ZAT-BR-017, ZAT-BR-018, ZAT-BR-019, ZAT-BR-020
- **Acceptance criteria:**
  1. Given a standard invoice with buyer VAT number 310122393500003 and a complete address, when it is
     validated, then the parties pass and are snapshotted.
  2. Given a standard invoice with no buyer street or city, when it is validated, then the module
     rejects it with ZAT-E-008.
  3. Given a buyer VAT number of 14 digits, when it is validated, then the module rejects it with
     ZAT-E-007; given an export invoice with a buyer VAT number, it rejects with ZAT-E-007.

#### ZAT-FR-015 — Capture lines, allowances, charges, and tax data

- **Priority:** Must
- **Actors:** Accounts Receivable Specialist, Accounts Payable Specialist
- **Statement:** The module shall capture for each line the Arabic item description, quantity, unit of
  measure, unit price, line allowances and charges with their reasons, net amount, tax category, tax
  rate, tax amount, and exemption reason where applicable, and shall capture the supply date for a
  standard tax invoice.
- **Preconditions:** The source document has at least one line.
- **Trigger:** Draft creation.
- **Outcome:** One or more `EInvoiceLine` records and a tax breakdown derived from them.
- **Rules:** ZAT-BR-021, ZAT-BR-022
- **Acceptance criteria:**
  1. Given a line with quantity 10 and unit price 1,250.00 and a 5 per cent line allowance, when it is
     captured, then the net amount is 11,875.00 and the line tax at 15 per cent is 1,781.25.
  2. Given an exempt line, when it is captured without an exemption reason, then the module rejects it
     with ZAT-E-011.
  3. Given a standard tax invoice without a supply date, when it is validated, then the module rejects
     it with ZAT-E-008.

#### ZAT-FR-016 — Enforce Arabic and human-readable content

- **Priority:** Should
- **Actors:** Saudi Tax and Compliance Manager
- **Statement:** The module shall require Arabic for every field that appears on the human-readable
  document, permit English as an additional language, and ensure that the human-readable copy carries
  the QR code, the seller and buyer identification, the invoice title, and the statement that the
  amount includes VAT where the simplified form uses a gross total.
- **Preconditions:** The document content is complete.
- **Trigger:** Validation and human-readable generation.
- **Outcome:** An Arabic-complete document and a human-readable copy with the required statements.
- **Rules:** ZAT-BR-024, ZAT-BR-035
- **Acceptance criteria:**
  1. Given item descriptions in Arabic only, when the document is validated, then it passes.
  2. Given an item description with no Arabic text, when it is validated, then the module rejects it
     with ZAT-E-008.
  3. Given a simplified document whose human-readable copy lacks the QR code, when the copy is
     generated, then the module blocks release of the copy with ZAT-E-008.

### 3.4 Calculation, Validation, and Duplicates

#### ZAT-FR-017 — Calculate line and document tax amounts

- **Priority:** Must
- **Actors:** Saudi Tax and Compliance Manager (tax policy), module
- **Statement:** The module shall calculate each line net amount, line tax amount, tax breakdown by
  category and rate, document totals, and the SAR tax amount when the invoice currency is not SAR,
  using the rounding, currency, and rate rules stated in §4.2.
- **Preconditions:** Lines, tax categories, rates, and currency are present.
- **Trigger:** Draft validation and any change to a line or tax value.
- **Outcome:** Balanced totals and a tax breakdown that sum to the document tax.
- **Rules:** ZAT-BR-022, ZAT-BR-023
- **Interface:** EXT-ZAT-VAT-01 when an external tax determination is used.
- **Acceptance criteria:**
  1. Given lines of 11,875.00 and 1,200.00 at 15 per cent and an exempt line of 2,000.00, when totals
     are calculated, then taxable amount is 13,075.00, VAT is 1,961.25, tax-exclusive total is
     15,075.00, and gross total is 17,036.25.
  2. Given a USD invoice with net 2,400.00 and VAT 360.00 at a rate of 3.7500 SAR per USD, when the SAR
     tax amounts are calculated, then the SAR VAT is 1,350.00 and the SAR gross is 10,350.00.
  3. Given a line whose stated net differs from quantity times price less allowance plus charge, when it
     is validated, then the module rejects it with ZAT-E-010.

#### ZAT-FR-018 — Validate a document against the active rule pack

- **Priority:** Must
- **Actors:** Module, Saudi Tax and Compliance Manager
- **Statement:** The module shall validate every draft against the active rule pack before issuance,
  covering schema structure, mandatory fields by document type, code lists, identifier formats, date
  logic, Arabic content, tax arithmetic, totals, QR content, hash, PIH, ICV, and duplicate conditions,
  and shall record the rule pack version used.
- **Preconditions:** The draft is complete and a rule pack is active.
- **Trigger:** Request for issuance or re-validation.
- **Outcome:** `Validated` with a stored validation result, or `Draft` with errors and no issuance.
- **Rules:** ZAT-BR-025, ZAT-BR-032
- **Acceptance criteria:**
  1. Given a complete standard invoice and an active pack, when validation runs, then the document is
     `Validated` with no errors and at most warnings.
  2. Given a missing seller additional identifier, when validation runs, then the document remains
     `Draft` with ZAT-E-008.
  3. Given no active rule pack for the document date, when validation is attempted, then the module
     rejects it with ZAT-E-026.

#### ZAT-FR-019 — Apply error and warning severity

- **Priority:** Must
- **Actors:** Module, Saudi Tax and Compliance Manager
- **Statement:** The module shall treat every validation `ERROR` as blocking issuance, shall permit
  issuance with `WARNING` results only, and shall not allow an error to be overridden by an actor;
  the only remedy for an error is correction of the document data.
- **Preconditions:** Validation has produced results.
- **Trigger:** Validation completion.
- **Outcome:** A document is issued only with zero errors; warnings are stored and reported.
- **Rules:** ZAT-BR-025, ZAT-BR-026
- **Acceptance criteria:**
  1. Given one error and three warnings, when validation completes, then issuance is blocked.
  2. Given no errors and two warnings, when validation completes, then issuance is permitted and the
     warnings are retained.
  3. Given an actor with approval authority, when the actor attempts to override an error, then the
     module refuses with ZAT-E-023 and records the attempt.

#### ZAT-FR-020 — Detect duplicate documents and identifiers

- **Priority:** Must
- **Actors:** Module, Accounts Receivable Specialist
- **Statement:** The module shall detect a duplicate when a UUID, invoice number within its device
  scope, or invoice hash already exists, and shall reject the new draft before any identifier is
  consumed, while allowing a genuine correction only through a credit or debit note.
- **Preconditions:** At least one issued document exists.
- **Trigger:** Draft creation or validation.
- **Outcome:** Duplicate blocked with a reference to the existing document; no counter consumed.
- **Rules:** ZAT-BR-006, ZAT-BR-038
- **Acceptance criteria:**
  1. Given an existing UUID, when a new draft uses it, then the module rejects it with ZAT-E-015.
  2. Given an existing invoice number in the same device scope, when a draft requests it, then the
     module rejects it with ZAT-E-015.
  3. Given the same economic supply in a new credit note with a new number, when it is validated, then
     it is accepted as a distinct document.

### 3.5 Invoice Chain, Stamp, and QR

#### ZAT-FR-021 — Allocate the UUID, invoice number, and ICV

- **Priority:** Must
- **Actors:** Module
- **Statement:** The module shall allocate, in one atomic step at issuance, the document UUID, the next
  invoice number from the device's sequence, and the next ICV from the device's counter, and shall
  record the allocation so that a failure before issuance consumes no value.
- **Preconditions:** The document is `Validated`; the device is `ACTIVE`; the counter version is current.
- **Trigger:** Issue.
- **Outcome:** `uuid`, `invoice_number`, and (Phase 2) `icv` stored; counter advanced by one.
- **Rules:** ZAT-BR-006, ZAT-BR-007
- **Acceptance criteria:**
  1. Given a new device with no prior document, when the first document is issued, then its ICV is 1 and
     its PIH is the configured seed.
  2. Given two concurrent issuance requests for the same device, when both are processed, then exactly
     one receives the next ICV and the other fails with ZAT-E-014 without consuming a value.
  3. Given an issuance failure after allocation but before commit, when the transaction is retried, then
     the same document receives the next unused ICV; the failed allocation is not reused.

#### ZAT-FR-022 — Compute the invoice hash and previous invoice hash

- **Priority:** Must
- **Actors:** Module
- **Statement:** The module shall compute the invoice hash as the base64-encoded SHA-256 digest of the
  canonical XML after removing the UBL extensions, the QR additional-document reference, and the
  signature block, and shall set the PIH to the hash of the immediately preceding document of the same
  device, including a document that was rejected or not reported.
- **Preconditions:** The XML content is complete and the device chain head is known.
- **Trigger:** Issuance and stamping.
- **Outcome:** `invoice_hash` and `pih` stored; the chain head is advanced only after issuance.
- **Rules:** ZAT-BR-008, ZAT-BR-009
- **Acceptance criteria:**
  1. Given a document whose canonical stripped XML hashes to H1, when the next document is issued, then
     its PIH equals H1.
  2. Given a rejected document, when the next document is generated, then its PIH equals the rejected
     document's hash, not the hash of the last accepted document.
  3. Given an XML whose QR block or signature is included in the hash computation, when verification is
     performed, then the recomputed hash differs and the module reports ZAT-E-012.

#### ZAT-FR-023 — Apply the XAdES B-B cryptographic stamp

- **Priority:** Must
- **Actors:** Module, Certificate Custodian
- **Statement:** The module shall apply a XAdES B-B stamp to every Phase 2 document with the device's
  active production CSID, referencing the invoice signature identifier, and shall verify the stamp
  before the document is released for submission or sharing.
- **Preconditions:** A valid production CSID is active; the invoice hash is computed.
- **Trigger:** Issuance.
- **Outcome:** `EInvoiceStamp` with `VALID` verification and the certificate evidence.
- **Rules:** ZAT-BR-010
- **Acceptance criteria:**
  1. Given an active production CSID valid at the signing time, when the stamp is applied, then the
     stamp verifies and the document is `Issued`.
  2. Given a certificate that expired one minute before issuance, when stamping is attempted, then the
     module blocks with ZAT-E-004 and quarantines the device.
  3. Given a stamp that fails verification, when the document is about to be shared, then the module
     blocks sharing with ZAT-E-004 and raises a CRITICAL exception.

#### ZAT-FR-024 — Generate Phase 1 and Phase 2 QR codes

- **Priority:** Must
- **Actors:** Module
- **Statement:** The module shall generate a five-tag TLV QR for Phase 1 documents and a nine-tag TLV QR
  for Phase 2 documents, base64-encode the TLV bytes, verify the decoded tags against the document, and
  reject any payload that exceeds 700 characters or whose tag lengths are not single-byte values.
- **Preconditions:** Seller name, VAT number, issue timestamp, totals, and (Phase 2) hash and stamp are
  known.
- **Trigger:** Issuance (Phase 1 and simplified Phase 2) or clearance acceptance (standard Phase 2).
- **Outcome:** `EInvoiceQr` with `tag_count` 5 or 9 and a verified payload.
- **Rules:** ZAT-BR-011, ZAT-BR-035
- **Acceptance criteria:**
  1. Given the seller name `شركة النخبة`, VAT number 310122393500003, timestamp 2026-12-07T09:15:30Z,
     gross 17036.25, and VAT 1961.25, when the Phase 1 QR is generated, then tag 1 has byte length 21
     (0x15), not 11, and the payload is 108 characters of base64.
  2. Given a Phase 2 document, when the QR is generated, then it has nine tags and tag 6 equals the
     invoice hash.
  3. Given a payload of 701 characters, when generation completes, then the module rejects it with
     ZAT-E-008 and does not print or submit it.

#### ZAT-FR-025 — Protect chain continuity and stop issuance on a break

- **Priority:** Must
- **Actors:** Module, E-Invoicing Administrator, Saudi Tax and Compliance Manager
- **Statement:** The module shall verify before every issuance that the device's stored chain head
  matches the last issued document, that the counter is available and monotonic, and that the sequence
  has no gap; on a mismatch it shall block issuance, quarantine the device, and raise a CRITICAL
  exception instead of continuing the chain.
- **Preconditions:** The device is active and has issued at least one document.
- **Trigger:** Issuance, device reactivation, or the daily integrity check.
- **Outcome:** Issuance blocked and device `QUARANTINED` on a break; a documented remediation before
  reactivation.
- **Rules:** ZAT-BR-007, ZAT-BR-036
- **Acceptance criteria:**
  1. Given a chain head equal to the last issued hash, when the next document is issued, then issuance
     proceeds.
  2. Given a chain head that differs from the last issued hash, when issuance is attempted, then the
     module blocks with ZAT-E-013, quarantines the device, and opens a CRITICAL exception.
  3. Given a reactivation after remediation, when the device is released, then the next ICV continues
     from the last issued value and is not renumbered.

### 3.6 XML, PDF, and Sharing

#### ZAT-FR-026 — Produce the UBL 2.1 KSA XML

- **Priority:** Must
- **Actors:** Module
- **Statement:** The module shall produce a UBL 2.1 KSA profile XML document containing the seller and
  buyer parties, invoice identifiers, dates, lines, tax breakdown, totals, payment means, references,
  QR, stamp, and the invoice type and transaction codes in the required sequence.
- **Preconditions:** The document is validated.
- **Trigger:** Issuance.
- **Outcome:** The authoritative XML stored in the archive and used for submission.
- **Rules:** ZAT-BR-009, ZAT-BR-025
- **Acceptance criteria:**
  1. Given a validated standard invoice, when XML is produced, then it contains the invoice type code
     `388`, a transaction code beginning `01`, and the seller and buyer VAT numbers.
  2. Given a credit note, when XML is produced, then it contains at least one billing reference and the
     correction reason.
  3. Given an XML with a party address element out of the required order, when schema validation runs,
     then it is rejected with ZAT-E-008 and the document is not issued.

#### ZAT-FR-027 — Produce PDF/A-3 with embedded XML

- **Priority:** Should
- **Actors:** Module
- **Statement:** The module shall produce a PDF/A-3 human-readable copy with the XML embedded as an
  attachment for simplified documents, and may produce it for standard documents; the embedded XML is
  the issued signed XML, or the cleared XML for a cleared standard document, and is byte-identical to
  the corresponding archive copy.
- **Preconditions:** The XML exists and is final.
- **Trigger:** Issuance, clearance, or a reprint request.
- **Outcome:** A PDF/A-3 copy whose embedded XML hash matches the archive.
- **Rules:** ZAT-BR-024
- **Acceptance criteria:**
  1. Given a simplified invoice, when the human-readable copy is produced, then the PDF contains the
     same XML hash as the archive and shows the QR.
  2. Given a standard invoice cleared by ZATCA, when a PDF copy is produced, then it embeds the cleared
     XML and not the pre-clearance XML.
  3. Given a PDF whose embedded XML hash differs from the archive, when it is released, then the module
     blocks release with ZAT-E-025.

#### ZAT-FR-028 — Control sharing of issued documents

- **Priority:** Must
- **Actors:** Accounts Receivable Specialist, Module
- **Statement:** The module shall block sharing of a standard Phase 2 document until its clearance is
  accepted, except where ZATCA has disabled clearance and accepted the document through reporting;
  it shall permit sharing of a simplified document at issue and record for every shared copy the
  recipient, channel, timestamp, and content hash.
- **Preconditions:** The document is `Issued`.
- **Trigger:** A request to share, print, or transmit the buyer copy.
- **Outcome:** Sharing allowed only in a permitted state; sharing evidence stored.
- **Rules:** ZAT-BR-012, ZAT-BR-014
- **Acceptance criteria:**
  1. Given a standard document in `PendingClearance`, when sharing is requested, then the module blocks
     it with ZAT-E-018.
  2. Given a standard document in `Cleared`, when sharing is requested, then the cleared content is
     released and the sharing evidence is stored.
  3. Given a simplified document at issue, when sharing is requested, then it is released with its QR
     and the reporting due time is recorded.

### 3.7 Clearance, Reporting, and Continuity

#### ZAT-FR-029 — Submit standard documents for clearance

- **Priority:** Must
- **Actors:** Module, Accounts Receivable Specialist
- **Statement:** The module shall submit every standard Phase 2 document for clearance with its signed
  XML, record the accepted, accepted-with-warnings, or rejected outcome, store the cleared content and
  ZATCA QR, and treat a document as shareable only after acceptance.
- **Preconditions:** The document is issued and the platform is available.
- **Trigger:** Issue of a standard document.
- **Outcome:** `Cleared` with the cleared copy and ZATCA stamp, or `Rejected` with reasons.
- **Rules:** ZAT-BR-012
- **Interface:** EXT-ZAT-FATOORA-01
- **Acceptance criteria:**
  1. Given a valid standard invoice, when clearance is accepted, then the document is `Cleared`, the
     cleared XML is archived, and the QR is taken from the clearance response.
  2. Given a clearance rejection with two errors, when the response is recorded, then the document is
     `Rejected`, no sharing is allowed, and an exception is opened.
  3. Given a platform response that clearance is disabled, when the standard document is submitted,
     then the module submits it through the reporting path, records `CLEARANCE_DISABLED`, and follows
     the configured fallback rule without inventing a clearance stamp.

#### ZAT-FR-030 — Report simplified documents within 24 hours

- **Priority:** Must
- **Actors:** Module, Accounts Receivable Specialist
- **Statement:** The module shall submit every simplified Phase 2 document for reporting, record the
  issue time, the submission time, and the due time of issue plus 24 hours, and raise a late-reporting
  exception when acceptance is not received by the due time.
- **Preconditions:** The document is issued with a valid stamp and QR.
- **Trigger:** Issue of a simplified document.
- **Outcome:** `Reported` on acceptance; `NotReported` on rejection; a late exception when the window
  is missed.
- **Rules:** ZAT-BR-013
- **Interface:** EXT-ZAT-FATOORA-01
- **Acceptance criteria:**
  1. Given a simplified invoice issued at 2026-12-07T23:50:00+03:00 and reported at
     2026-12-08T08:12:00+03:00, when the window is evaluated, then the elapsed time is 8 hours 22
     minutes and the document is within the 24-hour window.
  2. Given a report accepted with warnings, when the response is recorded, then the document is
     `Reported` and the warnings are retained without resubmission.
  3. Given a report submitted at 2026-12-09T09:00:00+03:00 for that invoice, when the window is
     evaluated, then the module records 1 day 9 hours 10 minutes of lateness and raises ZAT-E-021.

#### ZAT-FR-031 — Queue and retry submissions

- **Priority:** Must
- **Actors:** Module, E-Invoicing Administrator
- **Statement:** The module shall queue each submission, attempt it with a stable idempotency key,
  apply the configured retry interval and maximum attempt count, preserve the document version across
  retries, and raise an exception when the queue age exceeds its threshold.
- **Preconditions:** A document is issued or awaiting submission.
- **Trigger:** Submission request, retry timer, or platform recovery.
- **Outcome:** One accepted submission per document version; duplicate attempts do not create a second
  document outcome.
- **Rules:** ZAT-BR-027
- **Acceptance criteria:**
  1. Given a transport failure, when the retry runs, then the same idempotency key is reused and no new
     document is created.
  2. Given a duplicate response for an already accepted submission, when it is received, then the
     module keeps the original response and does not advance the document again.
  3. Given a queue age beyond the configured threshold, when the monitor runs, then an exception is
     opened with the queue age and the affected documents.

#### ZAT-FR-032 — Process warnings without resubmission

- **Priority:** Should
- **Actors:** Saudi Tax and Compliance Manager
- **Statement:** The module shall record every ZATCA warning against the accepted document, treat the
  acceptance as final, and require a documented remediation note where the warning indicates a
  recurring content defect, without resubmitting the accepted document.
- **Preconditions:** A response contains warnings and no errors.
- **Trigger:** Response recording.
- **Outcome:** Document `Cleared` or `Reported`; warnings available for analysis and remediation.
- **Rules:** ZAT-BR-026
- **Acceptance criteria:**
  1. Given an accepted-with-warnings response, when it is recorded, then the document is final and a
     warning-remediation task is created.
  2. Given an identical warning on three consecutive documents, when the pattern is detected, then a
     HIGH exception is raised for a content or configuration fix.
  3. Given an actor who attempts to resubmit an accepted-with-warnings document, when the attempt is
     made, then the module blocks it with ZAT-E-015 and keeps the original acceptance.

#### ZAT-FR-033 — Remediate rejected and not-reported documents

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Accounts Receivable Specialist, Saudi Tax and Compliance Manager
- **Statement:** The module shall record a rejection with its error codes, classify the cause, require
  correction of the data, and reissue the document as a new document; a rejected standard document
  shall not be shared, and a rejected or not-reported simplified document shall be corrected and
  reported as a new document while the original transaction remains in the VAT population.
- **Preconditions:** A response with at least one error, or a reporting failure.
- **Trigger:** Rejection or not-reported outcome.
- **Outcome:** A new corrected document with new identifiers; the rejected document remains in the
  register as evidence.
- **Rules:** ZAT-BR-014, ZAT-BR-015, ZAT-BR-034
- **Acceptance criteria:**
  1. Given a rejected standard invoice with a buyer VAT format error, when it is corrected and reissued,
     then the new document has a new UUID, invoice number, ICV, hash, and timestamp.
  2. Given a simplified invoice rejected after it was handed to the customer, when the correction is
     prepared, then the module keeps the original issue date and transaction date, creates a new
     document with new identifiers, and reports it.
  3. Given a rejected document, when an actor attempts to edit it, then the module refuses with
     ZAT-E-016 and directs the actor to the reissue path.

#### ZAT-FR-034 — Operate offline and recover continuity

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Accounts Receivable Specialist
- **Statement:** The module shall allow simplified documents to be generated, stamped, stored, and
  shared while the platform is unavailable, queue them for reporting, prohibit sharing of standard
  documents until clearance, and submit the queued backlog in issue order when connectivity returns.
- **Preconditions:** The device and certificate are valid; the platform is unavailable or the operating
  mode is offline.
- **Trigger:** Connectivity loss, platform outage, or a declared incident.
- **Outcome:** Documents stored and queued; backlog submitted after recovery; late documents reported.
- **Rules:** ZAT-BR-028
- **Acceptance criteria:**
  1. Given a 8-hour outage, when 37 simplified invoices are issued, then all are stored and queued and
     the oldest is reported within 24 hours of its issue time.
  2. Given a standard document issued during the outage, when sharing is requested, then it is blocked
     with ZAT-E-018 until clearance is accepted.
  3. Given a backlog of mixed documents, when connectivity returns, then submissions follow issue order
     per device and no ICV is skipped.

#### ZAT-FR-035 — Record manual portal submissions and notify incidents

- **Priority:** Should
- **Actors:** E-Invoicing Administrator, Saudi Tax and Compliance Manager
- **Statement:** The module shall permit a manual portal submission only with prior dual authorisation,
  record the portal reference, submission time, outcome, and evidence, and shall record any incident
  that prevents generation or integration, notify ZATCA where required, and evidence the catch-up.
- **Preconditions:** Manual use is permitted by configuration and by a ZATCA instruction; the incident
  is declared by an authorised actor.
- **Trigger:** Platform or system failure, or a ZATCA instruction to use the portal.
- **Outcome:** `MANUAL_RECORDED` submission evidence or a `ZatcaIncident` with notification and catch-up.
- **Rules:** ZAT-BR-028, ZAT-BR-029
- **Acceptance criteria:**
  1. Given a manual portal submission authorised by two actors, when the evidence is recorded, then the
     submission is `MANUAL_RECORDED` and the document status follows the portal outcome.
  2. Given a manual submission without the second authorisation, when it is saved, then the module
     rejects it with ZAT-E-023.
  3. Given an incident lasting longer than the configured notification threshold, when it is resolved,
     then the module requires a ZATCA notification reference and a catch-up reconciliation before
     closure.

### 3.8 Corrections

#### ZAT-FR-036 — Correct issued documents with credit and debit notes

- **Priority:** Must
- **Actors:** Accounts Receivable Specialist, Accounts Payable Specialist, Saudi Tax and Compliance Manager
- **Statement:** The module shall prohibit any change to an issued document and shall record a correction
  only as a new credit note or debit note that references the original invoice, states the correction
  reason, and inherits the standard or simplified type of the original.
- **Preconditions:** The original document is issued.
- **Trigger:** Return, cancellation, price change, discount, or data correction.
- **Outcome:** A linked note with its own identifiers and chain position; the original's
  `correction_status` updated.
- **Rules:** ZAT-BR-016, ZAT-BR-033
- **Acceptance criteria:**
  1. Given a standard invoice and a price reduction, when the credit note is issued, then it references
     the original number, states the reason, and is a `STANDARD_CREDIT_NOTE`.
  2. Given a partial credit of 500.00 plus 75.00 tax against a 17,036.25 invoice, when it is issued,
     then the note totals 575.00 and the original remains unchanged.
  3. Given an attempt to change an issued line amount, when it is saved, then the module rejects it with
     ZAT-E-016.

#### ZAT-FR-037 — Reissue after rejection without reusing identifiers

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Accounts Receivable Specialist
- **Statement:** The module shall reissue a rejected or not-reported document as a new document with a
  new UUID, new invoice number, new ICV, new invoice hash, and new timestamp, and shall set its PIH to
  the hash of the immediately preceding document generated by the device, whether that document was
  accepted or rejected.
- **Preconditions:** The rejection cause has been corrected.
- **Trigger:** Reissue request after remediation.
- **Outcome:** New document in the chain; the rejected document and its hash remain unchanged.
- **Rules:** ZAT-BR-034
- **Acceptance criteria:**
  1. Given documents 1041 accepted, 1042 rejected, and 1043 accepted, when 1042 is reissued as 1044,
     then 1044 uses ICV 1044 and PIH equal to the hash of 1043.
  2. Given a reissue of the same content, when the new document is issued, then its UUID, IRN, ICV,
     and hash differ from the rejected document and its issue timestamp is the reissue time.
  3. Given an attempt to reuse ICV 1042, when issuance is attempted, then the module rejects it with
     ZAT-E-014.

### 3.9 Records, Reconciliation, and Controls

#### ZAT-FR-038 — Archive the issued document and response evidence

- **Priority:** Must
- **Actors:** Module, Internal Auditor
- **Statement:** The module shall create an immutable archive record at issuance containing the exact
  signed XML, its content hash, the QR payload, the stamp reference, and the human-readable reference,
  shall append every submission response to it without altering the issued content, and shall verify
  the archive hash on retrieval and on a scheduled check.
- **Preconditions:** The document is issued.
- **Trigger:** Issuance and each response.
- **Outcome:** One `EInvoiceArchive` per document; integrity `VERIFIED` or a CRITICAL exception.
- **Rules:** ZAT-BR-039
- **Acceptance criteria:**
  1. Given an issued document, when the archive is written, then its XML hash equals the submitted XML
     hash and the QR snapshot equals the printed QR.
  2. Given a clearance acceptance, when the response is recorded, then the cleared XML and QR are
     stored in the same archive with their own hash, and the issued XML hash is unchanged.
  3. Given an archive whose stored XML no longer matches its hash, when the integrity check runs, then
     the module reports ZAT-E-025 and blocks disposition.

#### ZAT-FR-039 — Apply retention, legal hold, and retrieval

- **Priority:** Must
- **Actors:** Saudi Tax and Compliance Manager, Internal Auditor
- **Statement:** The module shall calculate a retention end date for each record class from the
  configured period and the end of the tax period, block disposition while a legal hold applies,
  produce a retrieval package for a ZATCA or audit request, and record who retrieved what and when.
- **Preconditions:** The archive record exists; the retention policy is configured.
- **Trigger:** Scheduled disposition review, legal hold instruction, or a retrieval request.
- **Outcome:** `ELIGIBLE` or `ON_HOLD` disposition status; retrieval evidence stored.
- **Rules:** ZAT-BR-030
- **Acceptance criteria:**
  1. Given an invoice issued in December 2026 and a six-year retention period from the end of the tax
     period, when retention is calculated, then the retention end date is 2032-12-31.
  2. Given a legal hold placed on a document, when the disposition review runs, then the document is
     `ON_HOLD` and is not disposed.
  3. Given a retrieval request for five documents, when the package is produced, then it contains the
     XML, QR, stamp evidence, and responses, and the retrieval is recorded.

#### ZAT-FR-040 — Reconcile the e-invoice register to ACR, ACP, and VAT

- **Priority:** Must
- **Actors:** Saudi Tax and Compliance Manager, Internal Auditor
- **Statement:** The module shall reconcile, for each tax period, the e-invoice register's document
  counts and amounts to the ACR sales population, the ACP purchase population, and the VAT return's
  output and input tax totals, classify every difference, and require sign-off before the VAT return is
  filed.
- **Preconditions:** The period transactions exist in the register and in ACR, ACP, and VAT.
- **Trigger:** Period-end, VAT return preparation, or an on-demand request.
- **Outcome:** `ZatcaReconciliation` with differences, explanations, and sign-off.
- **Rules:** ZAT-BR-031
- **Acceptance criteria:**
  1. Given standard cleared sales of 1,380,000.00, simplified reported sales of 345,000.00, and credit
     notes of 57,500.00, when the register total is computed, then it is 1,667,500.00 and output tax is
     217,500.00, matching the ACR cleared-and-reported population and the return with a zero difference.
  2. Given a 100.00 difference between the register and ACR, when the tolerance is 0.00, then the module
     reports a break with ZAT-E-024 and blocks sign-off until it is explained.
  3. Given a rejected standard invoice of 23,000.00 plus 3,450.00 tax, when the reconciliation runs,
     then it is classified as rejected-but-taxable and disclosed, not silently excluded.

#### ZAT-FR-041 — Monitor compliance health and raise exceptions

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Saudi Tax and Compliance Manager
- **Statement:** The module shall run scheduled checks for chain continuity, counter and sequence gaps,
  certificate and CSID expiry, queue age, late reporting, rejection patterns, sharing violations, and
  archive integrity, and shall open an exception with a severity, owner role, and due date for each
  finding.
- **Preconditions:** At least one device, document, or certificate exists.
- **Trigger:** Daily scheduled check or a real-time failure.
- **Outcome:** Exceptions in `OPEN` with aging; CRITICAL findings escalated to the Compliance Manager.
- **Rules:** ZAT-BR-036, ZAT-BR-040
- **Acceptance criteria:**
  1. Given a certificate expiring within the lead time, when the daily check runs, then a MEDIUM
     exception is opened with the expiry date and renewal action.
  2. Given a CRITICAL chain break, when it is detected, then the device is quarantined and the
     Compliance Manager is the owner.
  3. Given an exception whose due date has passed, when the aging check runs, then it is `ESCALATED` and
     appears in the exception-aging report.

#### ZAT-FR-042 — Enforce segregation of duties and approvals

- **Priority:** Must
- **Actors:** Saudi Tax and Compliance Manager, Internal Auditor
- **Statement:** The module shall enforce the incompatible capability pairs and approval thresholds in
  §9.1 and §9.2, including independent approval for credit notes above the configured threshold,
  manual portal fallback, CSID revocation, rule-pack activation, exception waivers, and reconciliation
  sign-off.
- **Preconditions:** Roles and thresholds are configured.
- **Trigger:** Any controlled action.
- **Outcome:** Approval evidence stored; action blocked when authority or separation is missing.
- **Rules:** ZAT-BR-041
- **Acceptance criteria:**
  1. Given a credit note above the threshold raised by an ACR Specialist, when the same actor attempts to
     approve it, then the module rejects the approval with ZAT-E-023.
  2. Given a manual portal fallback requested by the E-Invoicing Administrator, when the Compliance
     Manager approves it, then the submission may be recorded.
  3. Given a rule-pack activation without a second approver, when it is submitted, then the module keeps
     the pack in `DRAFT` and reports ZAT-E-023.

#### ZAT-FR-043 — Maintain the e-invoicing audit trail

- **Priority:** Must
- **Actors:** Module, Internal Auditor
- **Statement:** The module shall record an append-only audit entry for every material action —
  profile change, rule-pack activation, device and CSID lifecycle, validation override attempt,
  issuance, submission, response, sharing, manual fallback, exception waiver, archive access,
  retention hold, and reconciliation sign-off — with actor, role, time, object, before and after
  summary, and reason.
- **Preconditions:** The action occurs.
- **Trigger:** Action completion or refusal.
- **Outcome:** An immutable `ZatcaStatusEvent` and audit record; no material action without evidence.
- **Rules:** ZAT-BR-042
- **Acceptance criteria:**
  1. Given a document status change, when it is committed, then exactly one status event and one audit
     entry exist with the actor and reason.
  2. Given an auditor viewing the trail, when the auditor attempts to edit an entry, then the module
     refuses and records the attempt.
  3. Given a refused override attempt, when the trail is reviewed, then the refusal, actor, time, and
     reason are present.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are enforced at the stated timing. An `ERROR` blocks the action; a `WARNING` is recorded and the
action may proceed. A rule marked *(jurisdiction rule)* is effective-dated configuration for Saudi
Arabia and is reviewed on the date stated in §10.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ZAT-BR-001 | The taxpayer identity must be complete, active, and valid before any document is issued. | Taxpayer | Issuance | ZAT-E-001 |
| ZAT-BR-002 | The phase, wave label, and integration deadline are recorded from a ZATCA notice and are never derived from a built-in number or date. | Obligation | Obligation change | ZAT-E-002 |
| ZAT-BR-003 | Only a device with an active production CSID may issue or submit a Phase 2 document. | Device, CSID | Issuance and submission | ZAT-E-003, ZAT-E-004 |
| ZAT-BR-004 | A compliance CSID is never used for production clearance or reporting. | CSID | Submission | ZAT-E-004 |
| ZAT-BR-005 | A device has one invoice sequence, one counter, and one chain for its life; they are never shared or merged with another device. | Device | Device lifecycle | ZAT-E-003 |
| ZAT-BR-006 | Every issued document has a UUID and an invoice number; every Phase 2 document also has an ICV. | Document | Issuance | ZAT-E-014 |
| ZAT-BR-007 | ICV starts at 1 for a device, increases by exactly one per generated document, and is never reset, reused, or reassigned. | Document, counter | Issuance | ZAT-E-014 |
| ZAT-BR-008 | PIH equals the invoice hash of the immediately preceding document of the same device, including a rejected or not-reported document. | Document | Issuance | ZAT-E-013 |
| ZAT-BR-009 | The invoice hash is the base64 SHA-256 of the canonical XML after removing the UBL extensions, the QR additional-document reference, and the signature block. | Document | Issuance and verification | ZAT-E-012 |
| ZAT-BR-010 | Every Phase 2 document carries a XAdES B-B stamp made with a production CSID valid at the signing time. | Document | Issuance | ZAT-E-004 |
| ZAT-BR-011 | A Phase 1 QR has exactly five tags; a Phase 2 QR has exactly nine; tags 1 to 5 equal the document's seller name, VAT number, issue timestamp, gross total, and VAT total. | Document | QR generation | ZAT-E-008 |
| ZAT-BR-012 | A standard Phase 2 document is not shared with the buyer before clearance is accepted, except where ZATCA has disabled clearance and accepted the document through reporting. | Document | Sharing | ZAT-E-018 |
| ZAT-BR-013 | A simplified Phase 2 document is reported within 24 hours of its issue time. *(jurisdiction rule)* | Document | Reporting | ZAT-E-021 |
| ZAT-BR-014 | A rejected standard document is not a valid tax invoice and is not shared; a corrected document is issued. | Document | Rejection | ZAT-E-019 |
| ZAT-BR-015 | A rejected or not-reported simplified document is deemed invalid; its transaction remains in the VAT population and a corrected document is reported. | Document | Rejection | ZAT-E-020 |
| ZAT-BR-016 | A credit or debit note references at least one original invoice and states the correction reason; it inherits the standard or simplified type of the original. | Document | Issuance | ZAT-E-017 |
| ZAT-BR-017 | The seller VAT number is 15 digits, beginning and ending with 3. *(jurisdiction rule)* | Party | Validation | ZAT-E-006 |
| ZAT-BR-018 | A buyer VAT number, when present, is 15 digits, beginning and ending with 3. *(jurisdiction rule)* | Party | Validation | ZAT-E-007 |
| ZAT-BR-019 | A standard document has the buyer's name and full address; a simplified document does not require a buyer address. *(jurisdiction rule)* | Party | Validation | ZAT-E-008 |
| ZAT-BR-020 | An export document carries the export flag and has no buyer VAT number. *(jurisdiction rule)* | Document | Validation | ZAT-E-007 |
| ZAT-BR-021 | A standard tax invoice carries a supply date. *(jurisdiction rule)* | Document | Validation | ZAT-E-008 |
| ZAT-BR-022 | Amounts have at most two decimals, and the document totals equal the sum of the lines and the tax breakdown. | Document | Validation | ZAT-E-010 |
| ZAT-BR-023 | When the invoice currency is not SAR, the tax amount is also expressed in SAR at the recorded tax exchange rate. *(jurisdiction rule)* | Document | Validation | ZAT-E-010 |
| ZAT-BR-024 | Every field visible on the human-readable document is present in Arabic; English may be added. *(jurisdiction rule)* | Document | Validation | ZAT-E-008 |
| ZAT-BR-025 | A document is issued only after validation returns no errors. | Document | Issuance | ZAT-E-010 |
| ZAT-BR-026 | A warning does not invalidate acceptance; an accepted-with-warnings document is final and is not resubmitted. | Document | Response | — |
| ZAT-BR-027 | A submission is idempotent per document version and environment; a retry never creates a second business outcome. | Submission | Submission | ZAT-E-015 |
| ZAT-BR-028 | Documents generated during an incident are submitted promptly after recovery, and an incident that prevents generation or integration is notified where required. *(jurisdiction rule)* | Incident | Incident | ZAT-E-022 |
| ZAT-BR-029 | A manual portal submission requires prior dual authorisation and complete portal evidence. | Submission | Manual submission | ZAT-E-023 |
| ZAT-BR-030 | Records are retained for at least six years from the end of the tax period by default, or longer under the applicable rule, and are not disposed of while a legal hold applies. *(jurisdiction rule)* | Archive | Retention | ZAT-E-025 |
| ZAT-BR-031 | The e-invoice register reconciles to ACR, ACP, and the VAT return within the configured tolerance before the return is filed. | Reconciliation | Period end | ZAT-E-024 |
| ZAT-BR-032 | The rules applicable to a document are those effective for the taxpayer on its issue date; later rule changes do not rewrite the document. | Document | Validation | ZAT-E-026 |
| ZAT-BR-033 | An issued document is never deleted, renumbered, or re-dated; corrections are new credit or debit notes. | Document | Continuously | ZAT-E-016 |
| ZAT-BR-034 | A reissue after rejection is a new document with a new UUID, invoice number, ICV, hash, and timestamp, and with the PIH of the immediately preceding document. | Document | Reissue | ZAT-E-013 |
| ZAT-BR-035 | The base64 QR payload does not exceed 700 characters. *(jurisdiction rule)* | Document | QR generation | ZAT-E-008 |
| ZAT-BR-036 | A device is quarantined when its chain, counter, or certificate integrity is in doubt, and no document is issued from it until remediation is evidenced. | Device | Integrity check | ZAT-E-003 |
| ZAT-BR-037 | The invoice type code and the seven-position transaction code correspond to the document type and flags; unsupported arrangements are rejected. | Document | Validation | ZAT-E-009 |
| ZAT-BR-038 | A document is a duplicate when its UUID, its invoice number in the device scope, or its invoice hash already exists. | Document | Validation | ZAT-E-015 |
| ZAT-BR-039 | The exact issued content and every response are archived immutably at issuance and on response. | Archive | Issuance and response | ZAT-E-025 |
| ZAT-BR-040 | A compliance exception has a severity, an owner role, and a due date derived from the configured aging threshold. | Exception | Exception creation | — |
| ZAT-BR-041 | Incompatible capabilities are separated and controlled actions require the approvals in §9.2. | Control | Action | ZAT-E-023 |
| ZAT-BR-042 | Every material action is recorded in an append-only audit trail with actor, time, object, before and after summary, and reason. | Audit | Action | — |

### 4.2 Calculation Rules

#### 4.2.1 ZAT-CALC-001 — Line net amount and line tax

**Inputs.** `quantity` (decimal, > 0), `unit_price` (money), `allowance_amount` (money, ≥ 0),
`charge_amount` (money, ≥ 0), `tax_rate` (decimal, 0–100), all in the document currency.

**Formula.**

```text
gross    = quantity × unit_price
net      = ROUND_HALF_UP(gross − allowance_amount + charge_amount, 2)
tax      = ROUND_HALF_UP(net × tax_rate / 100, 2)
total    = net + tax
```

**Rounding.** Half-up to two decimals at each line; the document currency scale is two for SAR, USD,
EUR, and the other currencies in scope. Intermediate multiplication uses at least six decimals.

**Sign convention.** Quantities, prices, allowances, charges, and taxes are non-negative. A credit note
carries positive amounts with the credit-note document type; a negative line amount is invalid.

**Edge cases.** An allowance greater than the gross amount is rejected (ZAT-E-010). A zero quantity is
rejected; a zero unit price is permitted only for a nominal supply and requires the nominal flag. A
zero rate is permitted for categories `Z`, `E`, and `O`; for `E` and `O` an exemption reason is
required (ZAT-E-011). A missing rate is rejected.

**Worked example.**

| Line | Quantity | Unit price | Gross | Allowance | Net | Rate | Tax | Total |
|---|---|---|---|---|---|---|---|---|
| 1 | 10 | 1,250.00 | 12,500.00 | 625.00 (5%) | 11,875.00 | 15% | 1,781.25 | 13,656.25 |
| 2 | 3 | 400.00 | 1,200.00 | 0.00 | 1,200.00 | 15% | 180.00 | 1,380.00 |
| 3 | 1 | 2,000.00 | 2,000.00 | 0.00 | 2,000.00 | 0% (E) | 0.00 | 2,000.00 |

Rounding example: 7 × 12.345 = 86.415, which rounds to 86.42; 15 per cent of 86.42 is 12.963, which
rounds to 12.96; the line total is 99.38.

#### 4.2.2 ZAT-CALC-002 — Document totals, tax breakdown, and SAR tax

**Inputs.** Line nets and line taxes from ZAT-CALC-001, the tax category and rate of each line, the
invoice currency, the tax currency (`SAR`), and `tax_exchange_rate` (1 unit of invoice currency = rate
units of SAR).

**Formula.**

```text
FOR EACH distinct (tax_category, tax_rate):
  taxable_amount := SUM(line.net WHERE line category and rate match)
  tax_amount     := SUM(line.tax WHERE line category and rate match)
  tax_amount_sar := ROUND_HALF_UP(tax_amount × tax_exchange_rate, 2)

tax_exclusive_amount := SUM(line.net)
tax_amount           := SUM(breakdown.tax_amount)
tax_inclusive_amount := tax_exclusive_amount + tax_amount
payable_amount       := tax_inclusive_amount − prepaid_amount
```

**Rounding.** Each breakdown tax is the sum of already-rounded line taxes. The SAR amounts are rounded
once per breakdown. Document totals are sums of rounded components; no re-rounding of a sum.

**Consistency check.** For each breakdown:

```text
ABS(SUM(line.tax) − ROUND_HALF_UP(taxable_amount × tax_rate / 100, 2))
  <= 0.01 × COUNT(lines in the breakdown)
```

If the check fails, the document is rejected with ZAT-E-010; the taxpayer must correct the line
rounding or the line data, not add an unexplained rounding line.

**Edge cases.** Multiple categories produce one breakdown per distinct category and rate; trailing
zeros do not create a new breakdown (`15` and `15.00` are one rate). A document with no taxable supply
has an `E` or `O` breakdown at zero tax. A prepaid amount greater than the gross total is rejected.
Foreign-currency documents must record the rate used; a missing rate blocks validation.

**Worked example.** For the three lines of ZAT-CALC-001:

- `S` at 15 per cent: taxable 13,075.00, tax 1,961.25.
- `E` at 0 per cent: taxable 2,000.00, tax 0.00.
- Totals: tax-exclusive 15,075.00; VAT 1,961.25; gross 17,036.25; payable 17,036.25.
- Consistency: `ABS(1,961.25 − ROUND(13,075.00 × 0.15, 2)) = 0.00`.
- Foreign-currency example: USD net 2,400.00, VAT 360.00, rate 3.7500; VAT in SAR is
  `ROUND(360.00 × 3.7500, 2) = 1,350.00`; net in SAR 9,000.00; gross in SAR 10,350.00.

#### 4.2.3 ZAT-CALC-003 — QR TLV byte length and payload size

**Inputs.** Ordered tag values 1–5 (Phase 1 or Phase 2) and 6–9 (Phase 2), encoded as UTF-8 bytes.

**Formula.**

```text
FOR EACH tag i with value bytes v_i:
  encoded_length_i := 2 + LENGTH_BYTES(v_i)          // one tag byte, one length byte
  REQUIRE 1 <= LENGTH_BYTES(v_i) <= 255
total_bytes      := SUM(encoded_length_i)
base64_length    := 4 × CEILING(total_bytes / 3)
REQUIRE base64_length <= 700
```

**Rounding.** None; lengths are integers. Base64 padding is included in the character count.

**Edge cases.** The length is the UTF-8 byte count, not the character count: Arabic characters in the
Basic Arabic block occupy two bytes each, and a space occupies one. A value over 255 bytes cannot be
encoded in one TLV record and is rejected (ZAT-E-008). A ninth tag that pushes the payload over 700
characters is rejected rather than truncated.

**Worked example (5 tags).**

| Tag | Value | UTF-8 bytes | TLV bytes |
|---|---|---|---|
| 1 | `شركة النخبة` | 21 | 23 |
| 2 | `310122393500003` | 15 | 17 |
| 3 | `2026-12-07T09:15:30Z` | 20 | 22 |
| 4 | `17036.25` | 8 | 10 |
| 5 | `1961.25` | 7 | 9 |

Total 81 bytes; base64 length `4 × CEILING(81 / 3) = 108`. The 11 characters of tag 1 are 21 bytes,
so its length byte is `0x15`, not `0x0B`.

**Worked example (9 tags).** The five tags above plus tag 6 (44 bytes, 46 TLV), tag 7 (96 bytes, 98
TLV), tag 8 (124 bytes, 126 TLV), and tag 9 (96 bytes, 98 TLV): total 449 bytes, base64 length
`4 × CEILING(449 / 3) = 600`, within the 700-character limit.

#### 4.2.4 ZAT-CALC-004 — Reporting deadline and lateness

**Inputs.** `issue_datetime` with offset, `accepted_at` with offset (or null while pending).

**Formula.**

```text
due_at    := issue_datetime + 24 hours
lateness  := MAX(0, accepted_at − due_at)          // computed in UTC
is_late   := accepted_at > due_at
```

**Rounding.** None; the window is exact hours. There is no business-day or holiday adjustment. Saudi
Arabia observes UTC+03:00 without daylight saving, but all comparisons are made in UTC so that a device
in another time zone cannot shift the window.

**Edge cases.** Acceptance exactly at `due_at` is on time. A document still pending after `due_at` is
late even before acceptance. An outage does not move the deadline; it is handled as an incident and
recorded as lateness (ZAT-E-021). A missing accepted time keeps the document pending, not late.

**Worked example.** Issued 2026-12-07T23:50:00+03:00; due 2026-12-08T23:50:00+03:00; accepted
2026-12-08T08:12:00+03:00; elapsed 8 h 22 min; not late. A second document issued at
2026-12-07T18:00:00+03:00 and accepted 2026-12-08T02:14:00+03:00 is 8 h 14 min; not late. A third
issued at 2026-12-07T23:50:00+03:00 and accepted 2026-12-09T09:00:00+03:00 is late by 1 day 9 h 10 min.

#### 4.2.5 ZAT-CALC-005 — Retention end date

**Inputs.** `tax_period_end` (date), `retention_years` (integer, from configuration and record class).

**Formula.**

```text
retention_end_date := ADD_YEARS(tax_period_end, retention_years)
```

`ADD_YEARS` keeps the day of month and clamps 29 February to 28 February in a non-leap target year.

**Rounding.** None.

**Edge cases.** A legal hold overrides eligibility but does not change the calculated date. A statutory
period longer than the configured default replaces it for the affected record class. A period end of
31 December plus six years gives 31 December of the sixth later year, not 1 January.

**Worked example.** Tax period December 2026 ends 2026-12-31; six years gives 2032-12-31. A quarter
ending 2027-03-31 with six years gives 2033-03-31. An invoice dated 2028-02-29 with five years gives
2033-02-28, because 2033 is not a leap year.

#### 4.2.6 ZAT-CALC-006 — Reconciliation difference

**Inputs.** Register totals from issued documents, source totals from ACR or ACP, VAT return totals,
functional currency SAR.

**Formula.**

```text
difference_amount := register_amount − source_amount
difference_tax    := register_tax − vat_return_tax
break             := ABS(difference_amount) > tolerance OR ABS(difference_tax) > tolerance
```

Differences are computed in SAR; a foreign-currency document is converted at the rate recorded on the
document, not at a later rate.

**Rounding.** Compare at two decimals. The default tolerance is 0.00; a configured tolerance must be
approved by the Compliance Manager and disclosed in the reconciliation.

**Edge cases.** Timing differences (a document issued after the ACR cut-off but in the same tax period)
are explained, not netted away. A rejected document remains in the register and in the VAT population
and is disclosed separately. A credit note issued in a later period is a timing difference in the
earlier period and a register item in the later period.

**Worked example.** Standard cleared sales 1,380,000.00, simplified reported sales 345,000.00, credit
notes 57,500.00: register 1,667,500.00. ACR total 1,667,500.00; difference 0.00. Output VAT:
180,000.00 + 45,000.00 − 7,500.00 = 217,500.00; return 217,500.00; difference 0.00. If ACR were
1,667,400.00, the difference would be 100.00 and, with a 0.00 tolerance, a break with ZAT-E-024.

#### 4.2.7 ZAT-CALC-007 — Certificate renewal date and remaining validity

**Inputs.** `valid_to` (datetime), `renewal_lead_days` (integer), `as_of` (date).

**Formula.**

```text
renewal_due_date := DATE(valid_to) − renewal_lead_days
days_remaining   := DATE(valid_to) − as_of
state            := EXPIRED   IF as_of > DATE(valid_to)
                  | RENEWAL_DUE IF days_remaining <= renewal_lead_days
                  | VALID     OTHERWISE
```

**Rounding.** None; calendar-day arithmetic.

**Edge cases.** A lead time longer than the certificate's total validity makes the CSID `RENEWAL_DUE`
immediately. An expired certificate blocks stamping and submission; renewal does not backdate
validity. A renewal that completes before expiry keeps the same device chain and the next ICV.

**Worked example.** `valid_to = 2027-06-30`, lead 60 days: renewal due 2027-05-01. On 2027-05-01,
`days_remaining = 60`, state `RENEWAL_DUE`. On 2027-07-01, state `EXPIRED`; Phase 2 issuance is
blocked until a new CSID is active.

### 4.3 Validation Rules

Validation is ordered; the first blocking stage prevents later stages from producing a false pass. All
stages run for diagnostics, but issuance is blocked if any stage returns an error.

| Stage | What is checked | Blocking | Error |
|---|---|---|---|
| 1. Structure | XML well-formedness and UBL 2.1 KSA sequence; mandatory elements for the document type | Yes | ZAT-E-008 |
| 2. Type and codes | Invoice type code, transaction code, document type, flags, supported arrangements | Yes | ZAT-E-009 |
| 3. Party identity | Seller and buyer VAT format, buyer address for standard, additional buyer identifier, export rule | Yes | ZAT-E-006, ZAT-E-007 |
| 4. Content | Arabic fields, item descriptions, supply date, payment means, references, correction reason | Yes | ZAT-E-008 |
| 5. Tax data | Category and rate effective on the issue date, exemption reason, zero-rate consistency | Yes | ZAT-E-011 |
| 6. Arithmetic | Line net, line tax, breakdown, totals, foreign-currency tax in SAR | Yes | ZAT-E-010 |
| 7. Identifiers | UUID format, ICV digits, invoice number in scope, date and time consistency | Yes | ZAT-E-014 |
| 8. Hash and chain | Invoice hash recomputation, PIH match, counter and sequence continuity | Yes | ZAT-E-012, ZAT-E-013 |
| 9. QR | Tag count by phase, tag values, byte lengths, base64 size | Yes | ZAT-E-008 |
| 10. Duplicates | UUID, invoice number, invoice hash | Yes | ZAT-E-015 |
| 11. Sharing state | Standard document not cleared; rejected or not-reported document | Yes | ZAT-E-018 |
| 12. Rule pack | An active pack exists for the issue date | Yes | ZAT-E-026 |

A validation result records the stage, rule code, severity, field, and message. Warnings do not block;
they are stored and reported.

### 4.4 Error Catalog

Error classes are `VALIDATION`, `POLICY`, `DUPLICATE`, `COMPLIANCE`, `DEPENDENCY`, `IMMUTABLE`,
`APPROVAL`, and `RECONCILIATION`. The class determines the expected recovery pattern. ZAT has no
accounting-period error class because it does not post to a ledger.

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| ZAT-E-001 | POLICY | Taxpayer profile incomplete, inactive, or deregistered | "The taxpayer is not active for e-invoicing; issuance is blocked." | Complete the profile or restore the registration status; do not issue. |
| ZAT-E-002 | VALIDATION | Phase, wave, or deadline missing or inconsistent with the notice | "The integration obligation is not correctly recorded." | Record the ZATCA notice data; do not infer a deadline. |
| ZAT-E-003 | DEPENDENCY | Device not registered, not active, quarantined, or retired | "This device cannot issue documents." | Activate or replace the device; release a quarantine only with evidence. |
| ZAT-E-004 | COMPLIANCE | CSID missing, expired, revoked, wrong environment, or stamp unverifiable | "The signing credential is not valid for production." | Obtain or renew the production CSID; reissue the affected document. |
| ZAT-E-005 | VALIDATION | Document type cannot be determined from buyer type, registration, or original | "The document type cannot be determined." | Complete the buyer identity or the original reference. |
| ZAT-E-006 | VALIDATION | Seller VAT number is not 15 digits beginning and ending with 3 | "The seller VAT registration number is invalid." | Correct the taxpayer profile; revalidate. |
| ZAT-E-007 | VALIDATION | Buyer VAT or additional identifier invalid, missing, or present on an export | "The buyer identifier is invalid for this document." | Correct the buyer data; no override. |
| ZAT-E-008 | VALIDATION | Mandatory content, Arabic field, address, supply date, QR content, or payload limit failed | "Required invoice content is missing or invalid." | Complete or correct the content; regenerate the document. |
| ZAT-E-009 | VALIDATION | Invoice type or transaction code inconsistent, or an unsupported arrangement | "The invoice type or transaction code is not permitted." | Use a supported type; self-billed and third-party arrangements are out of scope. |
| ZAT-E-010 | VALIDATION | Line, breakdown, total, or foreign-currency arithmetic does not balance | "The invoice totals do not agree with the lines and tax." | Correct the amounts; no rounding plug. |
| ZAT-E-011 | VALIDATION | Tax category or rate not effective on the issue date; exemption reason missing | "The tax treatment is not valid on the issue date." | Correct the tax data or the effective date. |
| ZAT-E-012 | COMPLIANCE | Recomputed invoice hash differs from the stored hash | "The invoice hash cannot be verified." | Recompute from the archived XML; quarantine the document and investigate. |
| ZAT-E-013 | COMPLIANCE | PIH does not match the preceding document or the chain head is inconsistent | "The invoice chain is broken." | Stop issuance, quarantine the device, reconcile the chain, and obtain approval before resuming. |
| ZAT-E-014 | COMPLIANCE | ICV gap, reuse, out-of-sequence, or counter unavailable | "The invoice counter is not continuous." | Stop issuance and resolve the counter; never reuse an ICV. |
| ZAT-E-015 | DUPLICATE | UUID, invoice number, or invoice hash already exists, or a duplicate submission | "This document already exists." | Open the existing document; issue a correction note instead of a duplicate. |
| ZAT-E-016 | IMMUTABLE | Attempt to edit, delete, renumber, or re-date an issued document | "An issued document cannot be changed." | Issue a credit or debit note. |
| ZAT-E-017 | VALIDATION | Credit or debit note lacks an original reference or a reason | "A correction note must reference the original and state the reason." | Supply the reference and reason; revalidate. |
| ZAT-E-018 | POLICY | Standard document shared before clearance, or a rejected document shared | "This document cannot be shared with the buyer yet." | Wait for clearance; if rejected, correct and reissue. |
| ZAT-E-019 | COMPLIANCE | ZATCA rejected a standard document | "The standard invoice was rejected by ZATCA." | Correct the cause and reissue as a new document. |
| ZAT-E-020 | COMPLIANCE | ZATCA rejected a simplified document or the reporting outcome is not reported | "The simplified document was not accepted." | Correct the cause and report a new document; keep the transaction in the VAT population. |
| ZAT-E-021 | COMPLIANCE | Reporting window exceeded | "The simplified invoice was reported after the 24-hour window." | Report immediately; open a late-reporting exception; review the process. |
| ZAT-E-022 | DEPENDENCY | ZATCA platform unavailable or authentication failed | "The ZATCA platform is unavailable; the document is queued." | Queue and retry; do not share a standard document. |
| ZAT-E-023 | APPROVAL | Actor lacks authority, the separation rule is violated, or manual evidence is incomplete | "The action is not authorised." | Obtain the required independent approval; record the evidence. |
| ZAT-E-024 | RECONCILIATION | Register, ACR, ACP, or VAT totals differ beyond tolerance | "The e-invoice register does not reconcile." | Investigate, explain, and correct before sign-off. |
| ZAT-E-025 | COMPLIANCE | Disposition attempted under legal hold, or archive integrity failed | "The record cannot be disposed of or verified." | Release the hold or repair and re-verify the archive with evidence. |
| ZAT-E-026 | VALIDATION | No active rule pack for the document date, or overlapping activation | "No valid ZATCA rule pack applies to this date." | Activate the correct pack with approval; do not validate without a pack. |

## 5. Algorithms

The algorithms below define business decisions and evidence. They are not implementation code. Money,
dates, and rates follow §4.2; a step that says "verify" means the module must obtain a positive
business verification result before continuing.

### 5.1 ZAT-ALG-001 — Determine the document type and transaction code

```text
ALGORITHM ZAT-ALG-001 — Determine the document type and transaction code

INPUT:
  source: SalesInvoiceView | SalesCreditNoteView
  buyer: PartySnapshot                     // party type, VAT number, country
  supply: {export: bool, nominal: bool, summary: bool, self_billed_requested: bool,
           third_party_requested: bool}
  original: EInvoice | null                // required for a credit or debit note
OUTPUT:
  document_type: enum(...)
  invoice_type_code: string(3)
  transaction_code: string(7)

PRECONDITIONS:
  - buyer identity is present
  - a note has an original document reference

POSTCONDITIONS:
  - document_type determines invoice_type_code: invoice 388, credit note 381, debit note 383
  - transaction_code = subtype || third_party || nominal || export || summary || self_billed
  - self_billed and third_party are always "0" in this release

STEPS:
  1. IF supply.self_billed_requested = true OR supply.third_party_requested = true
     THEN RAISE ZAT-E-009
  2. LET is_note := source IS SalesCreditNoteView
  3. IF is_note THEN
       LET base_type := original.document_type
       IF base_type IS NULL THEN RAISE ZAT-E-005
       LET subtype := '01' IF base_type LIKE 'STANDARD%' ELSE '02'
       LET kind := 'STANDARD' IF subtype = '01' ELSE 'SIMPLIFIED'
       LET note_kind := 'CREDIT' IF source.document_kind = 'CREDIT_NOTE' ELSE 'DEBIT'
       LET document_type := kind + '_' + note_kind + '_NOTE'
       LET export_flag := original.transaction_flags.export
       LET nominal_flag := original.transaction_flags.nominal
       LET summary_flag := false
     ELSE
       LET export_flag := supply.export OR buyer.country_code <> 'SA'
       LET nominal_flag := supply.nominal
       LET summary_flag := supply.summary
       IF export_flag THEN LET subtype := '01'
       ELSE IF buyer.party_type IN (VAT_REGISTERED, GOVERNMENT) THEN LET subtype := '01'
       ELSE LET subtype := '02'
       LET kind := 'STANDARD' IF subtype = '01' ELSE 'SIMPLIFIED'
       LET document_type := kind + '_INVOICE'
  4. IF export_flag AND buyer.vat_number IS NOT NULL THEN RAISE ZAT-E-007
  5. LET transaction_code := subtype
       || '0'                                  // third party
       || ('1' IF nominal_flag ELSE '0')
       || ('1' IF export_flag ELSE '0')
       || ('1' IF summary_flag ELSE '0')
       || '0'                                  // self-billed
  6. LET invoice_type_code := '388' IF document_type LIKE '%_INVOICE'
       ELSE ('381' IF document_type LIKE '%CREDIT_NOTE' ELSE '383')
  7. RETURN document_type, invoice_type_code, transaction_code

ERRORS:
  - ZAT-E-005 if a note has no original or the type cannot be determined
  - ZAT-E-007 if an export carries a buyer VAT number
  - ZAT-E-009 if self-billed or third-party is requested

EXAMPLE:
  B2B buyer with VAT number 310122393500003, no flags
    → STANDARD_INVOICE, 388, 0100000
  Consumer with no VAT number, no flags
    → SIMPLIFIED_INVOICE, 388, 0200000
  Foreign buyer, export flag, no buyer VAT number
    → STANDARD_INVOICE, 388, 0100100
  Credit note against a simplified invoice, reason given
    → SIMPLIFIED_CREDIT_NOTE, 381, 0200000
  Simplified summary invoice
    → SIMPLIFIED_INVOICE, 388, 0200010
```

### 5.2 ZAT-ALG-002 — Validate a document before signing

```text
ALGORITHM ZAT-ALG-002 — Validate a document before signing

INPUT:
  draft: EInvoiceDraft
  rule_pack: ZatcaRulePack
  device: ZatcaDevice
  phase: PHASE_1 | PHASE_2
OUTPUT:
  result: {errors[], warnings[], validated_at, rule_pack_version}
  next_status: Validated | Draft

PRECONDITIONS:
  - rule_pack.status = ACTIVE and rule_pack.effective_from <= draft.issue_date
  - draft has at least one line and a seller and buyer snapshot

POSTCONDITIONS:
  - next_status = Validated only if result.errors is empty
  - every error and warning has a rule code, stage, field, and message

STEPS:
  1. LET result.errors := [], result.warnings := []
  2. RUN stage 1 structure against rule_pack.schema_version
  3. RUN stage 2 type and transaction code (ZAT-ALG-001 outputs)
  4. RUN stage 3 party identity
       - seller VAT format
       - buyer VAT format, or additional ID when the buyer is not VAT registered
       - buyer name and address for a standard document
       - export has no buyer VAT number
  5. RUN stage 4 content
       - Arabic item descriptions and Arabic visible fields
       - supply date on a standard tax invoice
       - correction reference and reason on a note
       - payment means and the "amount includes VAT" statement where required
  6. RUN stage 5 tax data
       - category in (S, Z, E, O)
       - rate effective on draft.issue_date
       - exemption reason for E and O
  7. RUN stage 6 arithmetic using ZAT-CALC-001 and ZAT-CALC-002
  8. RUN stage 7 identifiers and dates
       - UUID format, invoice number pattern, ICV digits (Phase 2)
       - issue date not in the future; supply date not after issue date for a standard invoice
  9. IF phase = PHASE_2 THEN
       RUN stage 8 hash and chain on a provisional XML
       RUN stage 9 QR structure on a provisional QR
     ELSE
       RUN stage 9 QR with five tags
 10. RUN stage 10 duplicate detection (UUID, invoice number, hash)
 11. IF result.errors IS NOT EMPTY THEN RETURN result, Draft
 12. RETURN result, Validated

ERRORS:
  - ZAT-E-006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 026 as raised by the stages

EXAMPLE:
  A complete standard invoice with an Arabic description and a warning about a missing
  optional payment term
    → errors [], warnings [1], status Validated
  The same invoice with a 14-digit buyer VAT number
    → errors [ZAT-E-007], status Draft
```

### 5.3 ZAT-ALG-003 — Compute the invoice hash

```text
ALGORITHM ZAT-ALG-003 — Compute the invoice hash

INPUT:
  xml: string                              // UBL document before final signing
OUTPUT:
  invoice_hash: string(44)                 // base64 of the SHA-256 digest

PRECONDITIONS:
  - xml contains the UBLExtensions block, the QR additional-document reference, and
    the signature block (or their placeholders)

POSTCONDITIONS:
  - the hash is over the canonical XML with those three parts removed
  - a change to the QR, the stamp, or the signature does not change the hash

STEPS:
  1. LET content := COPY(xml)
  2. REMOVE the ext:UBLExtensions element and its descendants from content
  3. REMOVE the cac:AdditionalDocumentReference element whose cbc:ID = 'QR' from content
  4. REMOVE the cac:Signature element and its descendants from content
  5. LET canonical := C14N11(content)
  6. LET digest := SHA256(UTF8(canonical))
  7. LET invoice_hash := BASE64(digest)
  8. RETURN invoice_hash

ERRORS:
  - ZAT-E-012 if the XML cannot be canonicalised or the digest cannot be reproduced

EXAMPLE:
  Full XML:
    <Invoice><ext:UBLExtensions>x</ext:UBLExtensions><ID>INV-1001</ID><ICV>1</ICV><QR>abc</QR></Invoice>
    SHA-256 base64: 1MWMbY5VWlnnk5mlCXGbdLFm371Y5gthTePhKNGb+1s=
  Stripped and canonicalised:
    <Invoice><ID>INV-1001</ID><ICV>1</ICV></Invoice>
    SHA-256 base64: H8IZ94ntE2erwfZNTctx8DwpRvhbOeZSRxuy8Azf7aI=
  The correct invoice hash is H8IZ94ntE2erwfZNTctx8DwpRvhbOeZSRxuy8Azf7aI=; the full-XML
  hash differs, which proves that QR and signature content must be excluded.

  The example strings are deliberately minimal; the real document is the UBL 2.1 KSA XML.
```

### 5.4 ZAT-ALG-004 — Allocate the ICV and PIH at issuance

```text
ALGORITHM ZAT-ALG-004 — Allocate the ICV and PIH at issuance

INPUT:
  draft: EInvoiceDraft
  device: ZatcaDevice
  counter: InvoiceCounter                  // with version
  phase: PHASE_1 | PHASE_2
OUTPUT:
  issued: {invoice_number, icv, pih, invoice_hash}

PRECONDITIONS:
  - device.status = ACTIVE and device.environment = PRODUCTION
  - phase = PHASE_2 (Phase 1 has no ICV, PIH, or hash)
  - counter.device_id = device.device_id
  - counter.version = the version read by the caller

POSTCONDITIONS:
  - counter.next_value = issued.icv + 1
  - counter.last_issued_value = issued.icv
  - counter.last_issued_hash = issued.invoice_hash
  - pih = the previous chain head, or the seed for the first document
  - the invoice number and ICV are never reused, even if the document is later rejected
  - a Phase 1 or simplified Phase 2 document is SHAREABLE at issue; a standard Phase 2
    document remains NOT_SHAREABLE until clearance

STEPS:
  1. IF phase <> PHASE_2 THEN
       LET invoice_number := NEXT_SEQUENCE(device)
       SET sharing_status := SHAREABLE          // Phase 1 documents may be shared at issue
       RETURN {invoice_number, icv: null, pih: null, invoice_hash: null}
  2. IF counter.next_value < 1 THEN RAISE ZAT-E-014
  3. LET pih := counter.last_issued_hash
  4. IF pih IS NULL THEN LET pih := counter.seed_pih
  5. LET icv := counter.next_value
  6. LET invoice_number := FORMAT(device.invoice_sequence_pattern, device.next_sequence_number)
  7. IF EXISTS(EInvoice WHERE device_id = device.device_id AND
        (invoice_number = invoice_number OR icv = icv)) THEN RAISE ZAT-E-015
  8. LET invoice_hash := ZAT-ALG-003(xml_with(pih, icv, invoice_number))
  9. PERSIST issued document with invoice_number, icv, pih, invoice_hash
 10. ATOMICALLY UPDATE counter
       SET last_issued_value := icv,
           last_issued_hash := invoice_hash,
           next_value := icv + 1,
           version := version + 1
     WHERE version = counter.version
 11. IF the update affected no row THEN RAISE ZAT-E-014   // concurrent allocation
 12. INCREMENT device.next_sequence_number
 13. IF document_type LIKE 'SIMPLIFIED%' THEN
         SET sharing_status := SHAREABLE
       ELSE
         SET sharing_status := NOT_SHAREABLE
 14. SET document.status := Issued
 15. COMMIT
 16. RETURN issued

NOTES:
  - Steps 9 to 14 execute in one transaction. A failure after the counter update rolls back the
    counter, the sequence, and the document; no partial allocation is visible.
  - The document becomes Issued only after the transaction commits.

ERRORS:
  - ZAT-E-013 if the stored chain head is missing or does not match the last document
  - ZAT-E-014 if the counter is unavailable, out of sequence, or concurrently allocated
  - ZAT-E-015 if the invoice number or ICV already exists

EXAMPLE:
  Device BR1 has last issued ICV 1041 and hash H1041.
  The next document receives ICV 1042, PIH = H1041, number BR1-INV-0001042.
  Document 1042 is rejected by ZATCA. Its hash H1042 and ICV 1042 remain recorded.
  The next document receives ICV 1043 and PIH = H1042, not H1041.
  The first document ever issued by a device receives ICV 1 and the configured seed PIH
  (88 characters, the base64 of the hexadecimal SHA-256 of the character 0).
```

### 5.5 ZAT-ALG-005 — Apply and verify the XAdES B-B stamp

```text
ALGORITHM ZAT-ALG-005 — Apply and verify the XAdES B-B stamp

INPUT:
  content: canonical invoice content
  invoice_hash: string(44)
  csid: ZatcaCsid
  certificate: ZatcaCertificate
  signed_at: datetime
OUTPUT:
  stamp: EInvoiceStamp
  qr_tags: {7: signature, 8: public_key, 9: certificate_signature}

PRECONDITIONS:
  - csid.csid_type = PRODUCTION and csid.status = ACTIVE
  - csid.device_id = the issuing device
  - certificate.valid_from <= signed_at < certificate.valid_to
  - invoice_hash = the hash of content

POSTCONDITIONS:
  - the signature references the UBL invoice signature identifier
  - the signature verifies against the certificate and content
  - the stamp stores the signature, signed-properties hash, certificate reference, and time

STEPS:
  1. IF csid.status <> ACTIVE OR csid.csid_type <> PRODUCTION THEN RAISE ZAT-E-004
  2. IF signed_at NOT WITHIN certificate.valid_from..certificate.valid_to THEN RAISE ZAT-E-004
  3. BUILD signed_properties containing
       - signing time = signed_at
       - digest of the signing certificate
       - issuer name and serial number
       - signature identifier urn:oasis:names:specification:ubl:signature:Invoice
  4. LET signed_properties_hash := BASE64(SHA256(C14N11(signed_properties)))
  5. BUILD the enveloped signature over content with the configured ECDSA-SHA256 algorithm
     and the certificate's private key, under XAdES B-B
  6. INSERT the signature into the UBL extensions and the signature reference into the document
  7. VERIFY the signature with the certificate public key
  8. IF verification fails THEN RAISE ZAT-E-004
  9. LET signature := signature value bytes
 10. LET public_key := SubjectPublicKeyInfo bytes from the certificate
 11. LET certificate_signature := the issuing authority's signature over the certificate
 12. PERSIST EInvoiceStamp with verification_status = VALID
 13. RETURN stamp, {7: BASE64(signature), 8: BASE64(public_key),
                     9: BASE64(certificate_signature)}

NOTES:
  - The cryptographic library performs the mathematics; this specification owns the business
    rules: which credential, which document, which time, which identifier, and which evidence.
  - The private key never leaves the custodian's controlled environment in business terms, and
    no signature is created for a document whose invoice hash has not been verified.

ERRORS:
  - ZAT-E-004 if the CSID is not a valid production credential, the time is outside validity,
    or verification fails

EXAMPLE:
  An active production CSID valid from 2026-01-01 to 2027-06-30 signs a document at
  2026-12-07T09:15:30+03:00. The ECDSA signature is 70 bytes, the public key 91 bytes, and the
  certificate signature 71 bytes; base64 lengths are 96, 124, and 96 characters, and the nine-tag
  QR payload totals 600 characters.
```

### 5.6 ZAT-ALG-006 — Encode and verify the QR payload

```text
ALGORITHM ZAT-ALG-006 — Encode and verify the QR payload

INPUT:
  phase: PHASE_1 | PHASE_2
  document: {seller_name, seller_vat, issue_date, issue_time, gross_total, vat_total,
             invoice_hash, signature, public_key, certificate_signature}
OUTPUT:
  qr: EInvoiceQr {tag_count, payload_base64, decoded_tags}

PRECONDITIONS:
  - seller name and VAT number are present
  - issue date and time are the same values printed in the XML
  - for Phase 2, the hash and the three stamp values are present

POSTCONDITIONS:
  - tag_count = 5 for Phase 1 and 9 for Phase 2
  - tags are ordered 1..tag_count with no gaps
  - every tag length equals the UTF-8 byte count of its value
  - payload_base64 length <= 700 and decodes to the same TLV bytes

STEPS:
  1. LET values := ordered map
  2. values[1] := document.seller_name
     values[2] := document.seller_vat
     values[3] := document.issue_date || 'T' || document.issue_time || offset_designator()
     values[4] := FORMAT_AMOUNT(document.gross_total)       // two decimals, no separator
     values[5] := FORMAT_AMOUNT(document.vat_total)
  3. IF phase = PHASE_2 THEN
       values[6] := document.invoice_hash
       values[7] := document.signature
       values[8] := document.public_key
       values[9] := document.certificate_signature
  4. LET tlv := EMPTY_BYTES
  5. FOR EACH tag IN 1..LENGTH(values):
       LET bytes := UTF8(values[tag])
       IF LENGTH(bytes) = 0 OR LENGTH(bytes) > 255 THEN RAISE ZAT-E-008
       ADD BYTE(tag), BYTE(LENGTH(bytes)), bytes TO tlv
  6. LET payload := BASE64(tlv)
  7. IF LENGTH(payload) > 700 THEN RAISE ZAT-E-008
  8. LET parsed := PARSE_TLV(BASE64_DECODE(payload))
  9. IF parsed.tags <> 1..LENGTH(values) OR parsed.value[1..5] <> values[1..5]
     THEN RAISE ZAT-E-008
 10. PERSIST EInvoiceQr with tag_count, payload, and a summary of each decoded tag
 11. RETURN qr

NOTES:
  - The byte length is not the character length. `شركة النخبة` is 11 characters and 21 UTF-8 bytes,
    so its length byte is 0x15.
  - Tags 6–9 carry base64 text of binary values; the TLV length is the length of that base64 text.
  - The offset designator follows the configured time representation; it must match the XML issue
    time exactly.

ERRORS:
  - ZAT-E-008 if a value is empty, over 255 bytes, the payload exceeds 700 characters, or the
    decoded payload does not match the document

EXAMPLE:
  Five-tag case:
  values:
    1 = شركة النخبة (21 bytes)
    2 = 310122393500003 (15 bytes)
    3 = 2026-12-07T09:15:30Z (20 bytes)
    4 = 17036.25 (8 bytes)
    5 = 1961.25 (7 bytes)
  TLV bytes: 81
  base64: ARXYtNix2YPYqSDYp9mE2YbYrtio2KkCDzMxMDEyMjM5MzUwMDAwMwMUMjAyNi0xMi0wN1QwOToxNTozMFoE
          CDE3MDM2LjI1BQcxOTYxLjI1
  length: 108 characters; the payload is one continuous string, shown on two lines only for display

  Nine-tag case:
  tags 1–5 as above; tag 6 44 bytes, tag 7 96 bytes, tag 8 124 bytes, tag 9 96 bytes
  TLV bytes: 81 + 46 + 98 + 126 + 98 = 449
  base64 length: 4 × CEILING(449 / 3) = 600 characters, within the 700 limit
```

### 5.7 ZAT-ALG-007 — Clear a standard document

```text
ALGORITHM ZAT-ALG-007 — Clear a standard document

INPUT:
  document: EInvoice                       // standard, issued, stamped
  platform: FatooraPlatformView
  submission: ZatcaSubmission
OUTPUT:
  outcome: Cleared | Rejected | Queued | ReportedViaFallback
  response: ZatcaResponse | null

PRECONDITIONS:
  - document.phase = PHASE_2
  - document.document_type LIKE 'STANDARD%'
  - document.status IN (Issued, PendingClearance)
  - document.sharing_status = NOT_SHAREABLE

POSTCONDITIONS:
  - document is never shareable before an accepted clearance, except in the documented
    clearance-disabled fallback
  - the cleared XML and ZATCA QR are archived when clearance is accepted
  - a rejection leaves the document in the register with its hash and ICV unchanged

STEPS:
  1. IF document.status NOT IN (Issued, PendingClearance) THEN RAISE ZAT-E-019
  2. IF platform.available = false THEN
       SET submission.status := QUEUED
       SET document.status := PendingClearance
       RETURN Queued, null
  3. SET document.status := PendingClearance
     SET submission.idempotency_key := document.uuid || ':CLEARANCE'
     SET submission.status := IN_FLIGHT
     SET submission.attempt_number := submission.attempt_number + 1
  4. TRANSMIT the signed XML to the platform
  5. ON transport failure:
       SET submission.status := FAILED
       SET submission.failure_class := TRANSPORT
       SCHEDULE retry at now() + backoff(attempt_number)
       RETURN Queued, null
  6. ON response:
       a. ACCEPTED or ACCEPTED_WITH_WARNINGS:
            STORE cleared XML, ZATCA stamp, and QR in the archive
            VERIFY QR tags 1–5 equal the document and tag 6 equals document.invoice_hash
            SET document.status := Cleared
            SET document.sharing_status := SHAREABLE
            RETURN Cleared, response
       b. REJECTED:
            STORE response with its errors
            SET document.status := Rejected
            SET document.sharing_status := NOT_SHAREABLE
            OPEN exception REJECTION with the error codes
            RETURN Rejected, response
       c. CLEARANCE_DISABLED:
            RECORD the platform outcome
            SET document.compliance_mode := CLEARANCE_DISABLED_REPORTED
            ROUTE the document to ZAT-ALG-008 as a reported standard document
            DO NOT create a clearance stamp or a ZATCA QR
            RETURN ReportedViaFallback, response
  7. IF submission.attempt_count >= configured maximum AND document still pending THEN
       OPEN exception SUBMISSION_FAILURE at HIGH and keep the document queued
  8. RETURN current outcome

ERRORS:
  - ZAT-E-019 if the document is not in a submittable state
  - ZAT-E-022 if the platform is unavailable or authentication fails

EXAMPLE:
  A standard invoice with gross 17,036.25 is issued at 09:15 and submitted with
  idempotency key `<uuid>:CLEARANCE`. The platform accepts it and returns the cleared XML with
  ZATCA's stamp and QR. The module verifies tag 4 = 17036.25 and tag 6 = the invoice hash, stores
  the cleared copy, and marks the document Cleared. A second submission with the same key
  receives the same result and does not create a second document outcome.

  A different invoice is rejected with a buyer VAT error. Its status becomes Rejected, its hash
  and ICV stay recorded, and no buyer copy is released.
```

### 5.8 ZAT-ALG-008 — Report a simplified document and manage the 24-hour window

```text
ALGORITHM ZAT-ALG-008 — Report a simplified document and manage the 24-hour window

INPUT:
  document: EInvoice                       // simplified, or standard after clearance was disabled
  platform: FatooraPlatformView
  submission: ZatcaSubmission
OUTPUT:
  outcome: Reported | NotReported | Pending
  lateness: duration
  response: ZatcaResponse | null

PRECONDITIONS:
  - document.phase = PHASE_2
  - document.document_type LIKE 'SIMPLIFIED%'
    OR document.compliance_mode = CLEARANCE_DISABLED_REPORTED
  - document.status IN (Issued, PendingClearance, PendingReporting)

POSTCONDITIONS:
  - document.report_due_at = issue_datetime + 24 hours
  - acceptance after the due time is recorded as late and raises an exception
  - a rejected document remains in the register and in the VAT population

STEPS:
  1. LET due_at := document.issue_datetime + 24 hours
  2. IF document.status IN (Issued, PendingClearance) THEN
       SET document.status := PendingReporting
  3. IF platform.available = false THEN
       SET submission.status := QUEUED
       RETURN Pending, 0, null
  4. SET submission.idempotency_key := document.uuid || ':REPORTING'
     SET submission.status := IN_FLIGHT
     TRANSMIT the signed XML
  5. ON transport failure:
       SET submission.status := FAILED
       SCHEDULE retry at now() + backoff(attempt_number)
       IF now() > due_at THEN OPEN exception LATE_REPORTING at HIGH
       RETURN Pending, MAX(0, now() − due_at), null
  6. ON response:
       a. ACCEPTED or ACCEPTED_WITH_WARNINGS:
            SET document.status := Reported
            IF document.compliance_mode = CLEARANCE_DISABLED_REPORTED THEN
                SET document.sharing_status := SHAREABLE
            SET lateness := MAX(0, response.received_at − due_at)
            IF lateness > 0 THEN
                OPEN exception LATE_REPORTING with the lateness and the incident reference
            RETURN Reported, lateness, response
       b. REJECTED:
            SET document.status := NotReported
            SET document.sharing_status := NOT_SHAREABLE
            OPEN exception REJECTION at HIGH
            RETURN NotReported, MAX(0, response.received_at − due_at), response
  7. IF now() > due_at AND submission.status IN (QUEUED, IN_FLIGHT, FAILED) THEN
       OPEN or update the LATE_REPORTING exception
  8. RETURN Pending, MAX(0, now() − due_at), null

ERRORS:
  - ZAT-E-020 if the platform rejects the document
  - ZAT-E-021 if the window is exceeded
  - ZAT-E-022 if the platform is unavailable

EXAMPLE:
  Issued 2026-12-07T23:50:00+03:00; due 2026-12-08T23:50:00+03:00.
  Accepted 2026-12-08T08:12:00+03:00 → Reported, lateness 0.
  A second document issued 2026-12-07T18:00:00+03:00 and accepted 2026-12-08T02:14:00+03:00
  → Reported, lateness 0, 8 h 14 min elapsed.
  A third document accepted 2026-12-09T09:00:00+03:00 → Reported, lateness 1 day 9 h 10 min,
  exception opened.

  Outage example: 37 invoices issued between 18:00 and 02:00 while the platform is down.
  All are queued, reported in issue order after recovery, and the oldest is accepted at
  02:14 with 8 h 14 min elapsed; no late exception is raised.

  The 24-hour target is statutory for simplified documents. When a standard document is routed
  through reporting because ZATCA has disabled clearance, the same target is applied as an
  internal control until ZATCA states otherwise (ZAT-OQ-006).
```

### 5.9 ZAT-ALG-009 — Remediate a rejection and reissue

```text
ALGORITHM ZAT-ALG-009 — Remediate a rejection and reissue

INPUT:
  rejected: EInvoice
  response: ZatcaResponse                  // at least one error
  chain_head: string(44)                   // latest hash of the same device
OUTPUT:
  reissued: EInvoice
  remediation: ZatcaException

PRECONDITIONS:
  - rejected.status IN (Rejected, NotReported)
  - the rejection cause can be corrected without changing the original record

POSTCONDITIONS:
  - the rejected document and its hash, ICV, UUID, and number are unchanged
  - the reissued document has new UUID, number, ICV, hash, and timestamp
  - the reissued PIH = chain_head, not the rejected document's PIH

STEPS:
  1. CLASSIFY every error:
       DATA          → a field or amount can be corrected
       IDENTIFIER    → buyer, seller, or reference data must be corrected upstream
       CREDENTIAL    → CSID, certificate, or environment problem
       PLATFORM      → temporary platform condition, no data change
       RULE_PACK     → the document was built under the wrong pack
  2. IF all errors are PLATFORM AND the submission was not business-rejected THEN
       RETRY the same document through ZAT-ALG-007 or ZAT-ALG-008
       RETURN no reissue
  3. IF any error is CREDENTIAL THEN
       RESOLVE the CSID issue through ZAT-FR-009 or ZAT-FR-010 before any reissue
  4. CREATE a new draft by copying the rejected document's business content
  5. APPLY the corrections
  6. IF the original was a simplified document already shared with the customer THEN
       KEEP the original supply date as the transaction date
       SET the new issue date and time to the current generation time
       RECORD the original issue date as remediation evidence
     ELSE
       SET the new issue date and time to the current generation time
  7. ISSUE the new document through ZAT-ALG-004, which assigns a new UUID, number, ICV,
     hash, and the current chain head as PIH
  8. SUBMIT the new document through ZAT-ALG-007 or ZAT-ALG-008
  9. LINK the new document to the rejected one as remediation evidence
 10. RESOLVE the exception when the new document is accepted
 11. RETURN reissued, remediation

ERRORS:
  - ZAT-E-013 if the chain head is not the latest document hash
  - ZAT-E-014 if a reissue attempts to reuse an ICV or number
  - ZAT-E-016 if an edit to the rejected document is attempted

EXAMPLE:
  Documents 1041 (accepted), 1042 (rejected, buyer VAT format), 1043 (accepted) exist.
  The correction is issued as 1044: new UUID, number BR1-INV-0001044, ICV 1044,
  PIH = hash(1043), new timestamp. ICV 1042 is never reused; 1042 remains in the register
  with its original hash. The exception closes when 1044 is accepted.
```

### 5.10 ZAT-ALG-010 — Monitor certificate and CSID health

```text
ALGORITHM ZAT-ALG-010 — Monitor certificate and CSID health

INPUT:
  csids: list<ZatcaCsid>                   // ACTIVE or RENEWAL_DUE
  as_of: date
  lead_days: int
OUTPUT:
  actions: list<{csid_id, state, severity}>

PRECONDITIONS:
  - every CSID has a certificate with valid_to

POSTCONDITIONS:
  - an expired CSID blocks stamping and submission
  - a renewal keeps the same device and chain
  - each state change is audited and notified

STEPS:
  1. FOR EACH csid IN csids:
       LET cert := csid.certificate
       LET days := DATE(cert.valid_to) − as_of
       IF as_of > DATE(cert.valid_to) THEN
            SET csid.status := EXPIRED
            SET csid.device.status := QUARANTINED
            OPEN exception CERTIFICATE_EXPIRY at CRITICAL
            ADD {csid, EXPIRED, CRITICAL} TO actions
       ELSE IF days <= lead_days THEN
            SET csid.status := RENEWAL_DUE
            OPEN exception CERTIFICATE_EXPIRY at MEDIUM if none open
            ADD {csid, RENEWAL_DUE, MEDIUM} TO actions
       ELSE
            ADD {csid, VALID, NONE} TO actions
  2. IF a renewal completed THEN
       SET old.status := REPLACED
       SET new.status := ACTIVE
       KEEP the device, counter, and chain
       CLOSE the certificate exception with renewal evidence
  3. NOTIFY the E-Invoicing Administrator and Compliance Manager of CRITICAL states
  4. RETURN actions

ERRORS:
  - ZAT-E-004 if a document is stamped or submitted with an expired credential

EXAMPLE:
  valid_to = 2027-06-30, lead = 60 days.
  On 2027-04-30: days = 61 → VALID.
  On 2027-05-01: days = 60 → RENEWAL_DUE, MEDIUM exception.
  On 2027-07-01: EXPIRED, device QUARANTINED, CRITICAL exception; Phase 2 issuance blocked.
```

### 5.11 ZAT-ALG-011 — Reconcile the register to ACR, ACP, and VAT

```text
ALGORITHM ZAT-ALG-011 — Reconcile the register to ACR, ACP, and VAT

INPUT:
  period: {start_date, end_date}
  legal_entity_id: uuid
  documents: list<EInvoice>                // all statuses in the period
  ar_totals, ap_totals, vat_return_totals
OUTPUT:
  reconciliation: ZatcaReconciliation
  breaks: list<Difference>

PRECONDITIONS:
  - the period is closed for ACR and ACP data collection
  - every document has a recorded currency and, where needed, tax exchange rate

POSTCONDITIONS:
  - register classes are shown separately and never netted into an unexplained total
  - every difference has a classification, an amount, and an owner
  - sign-off is blocked while a difference exceeds tolerance without approval

STEPS:
  1. LET classes := {
       CLEARED_STANDARD, REPORTED_SIMPLIFIED, CREDIT_NOTES, DEBIT_NOTES,
       REJECTED_TAXABLE, NOT_REPORTED_TAXABLE, DRAFTS_EXCLUDED
     }
  2. FOR EACH document IN documents:
       CLASSIFY into one class by status and document type
       CONVERT gross, net, and tax to SAR at the document's recorded rate
       ACCUMULATE count, net, tax, gross
  3. LET register_valid := CLEARED_STANDARD + REPORTED_SIMPLIFIED
                        + CREDIT_NOTES + DEBIT_NOTES
  4. LET ar_amount := ACR posted invoices and notes for the period, in SAR
     LET vat_output := VAT return output tax, in SAR
  5. LET difference_amount := register_valid.gross − ar_amount
     LET difference_tax := (register_valid.tax + REJECTED_TAXABLE.tax
                            + NOT_REPORTED_TAXABLE.tax) − vat_output
  6. FOR EACH difference:
       IF ABS(difference_amount) > tolerance OR ABS(difference_tax) > tolerance THEN
            CLASSIFY as TIMING, REJECTED_BUT_TAXABLE, MISSING_FROM_REGISTER,
            DUPLICATE_IN_REGISTER, DATA_ERROR, or UNSUPPORTED
            SET owner_role and due_at
       ELSE
            CLASSIFY as NONE
  7. IF any difference has class NONE or an approved explanation THEN
       SET status := RECONCILED
     ELSE
       OPEN exception RECONCILIATION_BREAK at HIGH
  8. REQUIRE Compliance Manager sign-off before the VAT return is filed
  9. RETURN reconciliation, breaks

ERRORS:
  - ZAT-E-024 if a difference exceeds tolerance and is unexplained

EXAMPLE:
  Cleared standard: net 1,200,000.00, VAT 180,000.00, gross 1,380,000.00
  Reported simplified: net 300,000.00, VAT 45,000.00, gross 345,000.00
  Credit notes: net −50,000.00, VAT −7,500.00, gross −57,500.00
  Register valid total: net 1,450,000.00, VAT 217,500.00, gross 1,667,500.00
  Rejected standard: net 23,000.00, VAT 3,450.00, gross 26,450.00 (taxable, disclosed)
  ACR posted total: 1,693,950.00 → difference 26,450.00, class REJECTED_BUT_TAXABLE
  VAT return output tax: 220,950.00 → difference 0.00
  The run reconciles with one explained difference; sign-off is permitted.

  If ACR holds an 11,500.00 invoice that is absent from the register, the difference is
  −11,500.00, class MISSING_FROM_REGISTER; the run is not reconciled and the return is held.
```

## 6. End-to-End Processes

Each process names the business trigger, the actors, the evidence produced, and the exceptions that
leave the happy path. Processes are written so that a team can rehearse them with the stubs in §7.8.

### 6.1 ZAT-PROC-001 — Phase 1 setup and first compliant document

**Purpose.** Put a VAT-registered taxpayer that is not yet in an integration wave into compliant
Phase 1 operation.

**Actors.** Saudi Tax and Compliance Manager, Master Data Steward, E-Invoicing Administrator, ACR
Specialist.

**Trigger.** VAT registration, or a decision to issue electronically before integration.

**Steps.**
1. Create the taxpayer profile with the VAT number, commercial registration, seller identifier,
   Arabic and English names, and registered address; validate the identifier formats (ZAT-FR-001).
2. Record the Phase 1 obligation effective from the applicable date; no integration deadline is
   recorded and no clearance is enabled (ZAT-FR-002).
3. Register the device with its numbering pattern and its own sequence (ZAT-FR-006). A CSID is not
   required for Phase 1.
4. Configure five-tag QR generation, Arabic content, XML and PDF/A-3 output, and retention
   (ZAT-FR-016, ZAT-FR-026, ZAT-FR-027, ZAT-FR-039).
5. ACR posts a sales invoice; ZAT creates a draft, determines the standard or simplified type, and
   validates it (ZAT-FR-011 to ZAT-FR-018).
6. Issue the document: UUID, invoice number, five-tag QR, XML, human-readable copy, and archive
   (ZAT-FR-021, ZAT-FR-024, ZAT-FR-038). No ICV, PIH, stamp, or submission is produced.
7. Share or print the document according to its type. Confirm that no submission was attempted.

**Evidence.** Taxpayer profile, Phase 1 obligation, device record, issued XML, QR, human-readable copy,
archive record, audit trail.

**Exceptions.** Invalid VAT data (ZAT-E-006); device not active (ZAT-E-003); Arabic content missing
(ZAT-E-008); duplicate invoice number (ZAT-E-015).

### 6.2 ZAT-PROC-002 — Standard invoice clearance before sharing

**Purpose.** Issue a business-to-business or business-to-government invoice and release it only after
ZATCA clearance.

**Actors.** ACR Specialist, E-Invoicing Administrator, Saudi Tax and Compliance Manager.

**Trigger.** A posted ACR invoice to a VAT-registered or government buyer.

**Steps.**
1. ACR posts the invoice and ZAT receives the data (ZAT-FR-011).
2. Determine `STANDARD_INVOICE`, the `01` subtype, the `388` type code, and any export or nominal
   flag (ZAT-FR-012, ZAT-FR-013).
3. Snapshot the seller and buyer, validate the VAT numbers and the buyer address, and capture the
   supply date and lines (ZAT-FR-014, ZAT-FR-015).
4. Calculate and validate totals (ZAT-FR-017, ZAT-FR-018); resolve every error before proceeding.
5. Issue: allocate invoice number, UUID, ICV, PIH; compute the hash; apply the stamp; produce the
   nine-tag QR once the stamp exists (ZAT-FR-021 to ZAT-FR-024).
6. Archive the signed XML and QR; the document is `Issued` but not shareable (ZAT-FR-038).
7. Submit for clearance (ZAT-FR-029). On acceptance, store the cleared XML, ZATCA stamp, and QR and
   set the document `Cleared` (ZAT-ALG-007).
8. Release the cleared copy to the buyer and record the sharing evidence (ZAT-FR-028).
9. On rejection, keep the document `Rejected`, do not share, open an exception, and follow
   ZAT-PROC-005.

**Evidence.** Signed XML, invoice hash, PIH and ICV, stamp evidence, cleared XML and QR, sharing
record, response, audit trail.

**Exceptions.** Validation error (ZAT-E-006 to ZAT-E-011); duplicate (ZAT-E-015); platform unavailable
(ZAT-E-022); clearance rejection (ZAT-E-019).

### 6.3 ZAT-PROC-003 — Simplified invoice issue and 24-hour reporting

**Purpose.** Issue a consumer invoice immediately and report it within the statutory window.

**Actors.** ACR Specialist or point-of-sale operator, E-Invoicing Administrator.

**Trigger.** A consumer sale, usually at the point of supply.

**Steps.**
1. ACR or the point of sale creates the invoice; ZAT receives the data (ZAT-FR-011).
2. Determine `SIMPLIFIED_INVOICE` and the `02` subtype; the buyer address is not required and the
   buyer name is captured where the transaction requires it (ZAT-FR-012, ZAT-FR-014).
3. Validate the lines, Arabic descriptions, tax, and totals (ZAT-FR-015 to ZAT-FR-018).
4. Issue with UUID, invoice number, ICV, PIH, hash, stamp, and nine-tag QR (ZAT-FR-021 to ZAT-FR-024).
5. Produce the PDF/A-3 human-readable copy with the embedded XML and the QR (ZAT-FR-027).
6. Release or print the document immediately; record the sharing (ZAT-FR-028, ZAT-FR-030).
7. Queue and submit for reporting; record `report_due_at = issue + 24h` (ZAT-FR-030, ZAT-ALG-008).
8. On acceptance, mark `Reported` and keep warnings. On rejection, mark `NotReported`, open an
   exception, and correct through a new document (ZAT-PROC-005).

**Evidence.** Issued XML, QR, PDF copy, issue timestamp, submission time, due time, response, late
exception if any.

**Exceptions.** Reporting rejection (ZAT-E-020); late reporting (ZAT-E-021); platform unavailable
(ZAT-E-022); duplicate (ZAT-E-015).

### 6.4 ZAT-PROC-004 — Credit note correction with original linkage

**Purpose.** Correct an issued invoice without changing it, preserving the audit chain and the VAT
population.

**Actors.** ACR Specialist, Saudi Tax and Compliance Manager (approval above threshold).

**Trigger.** Return, cancellation, price change, discount, or data correction.

**Steps.**
1. ACR posts a credit or debit note against the original invoice (ZAT-FR-011).
2. ZAT determines the note type from the original — `STANDARD_CREDIT_NOTE` or
   `SIMPLIFIED_CREDIT_NOTE` — and requires the original reference and the reason (ZAT-FR-036,
   ZAT-ALG-001).
3. Validate the note, including the reference, reason, tax, and totals; obtain approval above the
   configured threshold (ZAT-FR-018, ZAT-FR-042).
4. Issue the note as a new document with its own UUID, number, ICV, hash, stamp, and QR
   (ZAT-FR-021 to ZAT-FR-024). The original is unchanged except for its `correction_status`.
5. Route the note by its type: standard notes are cleared before sharing; simplified notes are shared
   at issue and reported (ZAT-FR-028 to ZAT-FR-030).
6. Archive the note and its response; link it to the original (ZAT-FR-038).
7. Reflect the note in the period reconciliation; a note issued after the original tax period is a
   timing difference (ZAT-FR-040).

**Evidence.** Original reference, correction reason, approval, new document and chain position,
response, linkage, reconciliation treatment.

**Exceptions.** Missing reference or reason (ZAT-E-017); edit attempt on the original (ZAT-E-016);
approval missing (ZAT-E-023); credit note rejected by ZATCA (ZAT-E-019 or ZAT-E-020).

### 6.5 ZAT-PROC-005 — Rejection remediation and reissue

**Purpose.** Turn a ZATCA rejection into a corrected, accepted document without corrupting the chain.

**Actors.** E-Invoicing Administrator, ACR Specialist, Saudi Tax and Compliance Manager.

**Trigger.** A clearance or reporting response with at least one error, or a not-reported outcome.

**Steps.**
1. Record the response and open a `REJECTION` exception with the error codes (ZAT-FR-033).
2. Classify the causes and route them: data, identifier, credential, platform, or rule pack
   (ZAT-ALG-009).
3. Correct the upstream data or configuration. Do not edit the rejected document.
4. Create a new draft from the corrected business content; keep the original transaction date for a
   simplified document already given to the customer (ZAT-FR-037).
5. Issue the new document with new identifiers and the current chain head as PIH (ZAT-ALG-004).
6. Submit the new document by its type and verify acceptance (ZAT-FR-029, ZAT-FR-030).
7. Link the new document to the rejected one, record the remediation, and resolve the exception
   (ZAT-FR-041, ZAT-FR-043).
8. Review whether the same cause affects other queued or issued documents and correct the source
   configuration before more documents are issued.

**Evidence.** Rejection response, cause classification, corrected data reference, new document,
acceptance, linkage, exception resolution.

**Exceptions.** Credential failure (ZAT-E-004); repeated rejection (escalation); chain head mismatch
(ZAT-E-013); ICV reuse attempt (ZAT-E-014).

### 6.6 ZAT-PROC-006 — Offline continuity and incident recovery

**Purpose.** Keep issuing lawfully during a connectivity, device, or platform failure and clear the
backlog without losing documents.

**Actors.** E-Invoicing Administrator, ACR Specialist, Saudi Tax and Compliance Manager.

**Trigger.** Loss of connectivity, platform outage, device failure, or a declared incident.

**Steps.**
1. Declare the incident, record the start time and affected devices, and set the operating mode
   (ZAT-FR-034, ZAT-FR-035).
2. Continue issuing simplified documents: stamp, QR, store, print, and queue them (ZAT-FR-023,
   ZAT-FR-024, ZAT-FR-030).
3. Continue generating standard documents only as far as `Issued`; do not share them until clearance
   (ZAT-FR-028).
4. If the incident exceeds the configured notification threshold, notify ZATCA and record the
   reference (ZAT-FR-035, ZAT-BR-028).
5. Monitor the 24-hour window; record documents at risk of lateness (ZAT-FR-030).
6. On recovery, submit the backlog in issue order per device; do not skip an ICV (ZAT-ALG-008,
   ZAT-FR-031).
7. Reconcile the documents issued during the incident against the submissions and responses; count
   late documents; close the incident only when the backlog is zero (ZAT-FR-038, ZAT-FR-040).

**Evidence.** Incident record, notification reference, queued submissions, catch-up report, late
documents, closure approval.

**Exceptions.** Platform unavailable (ZAT-E-022); late reporting (ZAT-E-021); sharing a standard
document (ZAT-E-018); manual fallback unauthorised (ZAT-E-023).

### 6.7 ZAT-PROC-007 — Period-end compliance reconciliation

**Purpose.** Prove that the e-invoice register agrees with ACR, ACP, and the VAT return before the return
is filed.

**Actors.** Saudi Tax and Compliance Manager, Internal Auditor, ACR and ACP Specialists.

**Trigger.** Tax period end or VAT return preparation.

**Steps.**
1. Freeze the register extract for the period and record the extract time (ZAT-FR-040).
2. Classify documents: cleared standard, reported simplified, credit and debit notes, rejected but
   taxable, not reported but taxable, drafts excluded (ZAT-ALG-011).
3. Obtain ACR and ACP posted totals and the VAT return output and input tax totals.
4. Calculate differences in SAR at each document's recorded rate and compare to tolerance
   (ZAT-CALC-006).
5. Investigate every break; record the classification, owner, and due date; open exceptions
   (ZAT-FR-041).
6. Sign off the reconciliation with the Compliance Manager; file the VAT return only after sign-off
   (ZAT-FR-042).
7. Retain the reconciliation, difference schedule, and evidence; reopen with a new run if a late
   document appears (ZAT-FR-039, ZAT-SM-010).

**Evidence.** Signed-off reconciliation, difference schedule, exception references, VAT return
reference, sign-off audit entry.

**Exceptions.** Unexplained difference (ZAT-E-024); late document after sign-off (new run); archive
integrity failure (ZAT-E-025).

### 6.8 ZAT-PROC-008 — Phase 2 onboarding and go-live

**Purpose.** Move a taxpayer from Phase 1, or from a new registration, into controlled Phase 2
operation with valid credentials, tested clearance and reporting, and evidence of readiness.

**Actors.** Saudi Tax and Compliance Manager, E-Invoicing Administrator, Certificate Custodian,
Internal Auditor (readiness review).

**Trigger.** A ZATCA integration notice, a wave deadline, or a decision to integrate early.

**Steps.**
1. Record the Phase 2 obligation, wave label, deadline, and notice evidence; do not derive the deadline
   from the wave (ZAT-FR-002).
2. Register each production device with its own numbering pattern, sequence, and counter (ZAT-FR-006).
3. Onboard each device: request the one-time password, submit the certificate signing request, obtain
   the compliance CSID, complete the compliance checks, and obtain the production CSID (ZAT-FR-007,
   ZAT-FR-008).
4. Configure the cryptographic profile, nine-tag QR, clearance and reporting routes, retry policy,
   offline mode, and retention (ZAT-FR-018, ZAT-FR-023, ZAT-FR-024, ZAT-FR-029, ZAT-FR-030, ZAT-CFG-008).
5. Run an end-to-end rehearsal in sandbox or simulation: a standard invoice cleared, a simplified
   invoice reported, a rejection remediated, and a duplicate replay; verify the hash, PIH, ICV, QR, and
   response evidence (ZAT-ALG-003 to ZAT-ALG-009).
6. Record the go-live date on the obligation and confirm that the simulator is disabled in production.
7. Issue the first live document by its type: clear the standard document before sharing; report the
   simplified document within 24 hours (ZAT-PROC-002, ZAT-PROC-003).
8. Review readiness and the first live outcomes with the Internal Auditor; retain the onboarding,
   rehearsal, activation, and first-response evidence (ZAT-FR-041, ZAT-FR-043).

**Evidence.** Notice, obligation, device onboarding steps, CSID and certificate records, rehearsal
results, production configuration evidence, activation record, first live responses.

**Exceptions.** Compliance check failure (device remains `ONBOARDING`); wrong environment credential
(ZAT-E-004); simulator still enabled in production (blocked); deadline missed (ZAT-E-002, CRITICAL
exception); unreadiness discovered after activation (readiness review reopened).


## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: ACR and ACP; their contracts are defined in §7.2. Optional peers: VAT and
master data (MDM); degraded modes are defined in §7.7. The ZATCA Fatoora platform is a required
external service for production Phase 2 clearance and reporting; its contract is defined in §7.3 and
its simulator in §7.8. No normative statement in this document depends on another specification, a
shared dictionary, or a file outside this document.

| Data | Owner | ZAT may | ZAT must not |
|---|---|---|---|
| Taxpayer registration and seller identity | ZAT (with legal-entity master input) | Create, version, snapshot | Change the legal-entity master record |
| Devices, CSIDs, certificates, onboarding evidence | ZAT | Create, version, revoke, retain | Export private key material or share credentials |
| Rule packs and validation results | ZAT | Store, activate, supersede | Edit a historical validation result |
| Issued documents, hash, PII, QR, stamp, archive | ZAT | Create, retain, retrieve | Edit, delete, renumber, or re-date an issued document |
| Submissions and responses | ZAT | Create, retry, record | Alter a platform response |
| Exceptions, incidents, reconciliation | ZAT | Create, resolve, sign off | Rewrite a closed exception or signed-off run |
| Sales and purchase invoice content | ACR and ACP | Read and snapshot | Post, approve, settle, or change the source document |
| VAT treatment and VAT return | VAT | Read the determination; provide totals | Decide the tax treatment or file the return |
| Buyer and supplier master data | Business partner master | Read and snapshot | Change the master record |
| Legal entities and functional currency | Organization master | Read and snapshot | Change the master record |
| Platform acceptance and stamps | ZATCA | Record and archive | Forge, alter, or reuse a ZATCA stamp |

ZAT writes only its own records. Every cross-boundary change flows through the interfaces in §7.2 and
§7.3 or the events in §7.4 and §7.5. A document received from ACR or ACP is a snapshot; a later change
to the source document does not alter the issued e-invoice.

### 7.2 Required Inbound Interfaces

#### EXT-ZAT-ACR-01 — Receive sales invoice and credit-note data (v1.0.0)

- **Direction:** Inbound request/response (ACR → ZAT request; ZAT → ACR response).
- **Dependency:** Required.
- **Owner:** ACR owns the sales document; ZAT owns the e-invoice record created from it.
- **Purpose:** Supply the content ZAT needs to determine, validate, issue, clear, or report a sales
  e-invoice.
- **Trigger:** ACR posts a sales invoice, credit note, or debit note, or an authorised actor requests
  reissue of a corrected document.
- **Request:**
  ```json
  {
    "operation": "REGISTER_SALES_DOCUMENT",
    "source_document_id": "uuid",
    "source_document_number": "string(32)",
    "source_document_version": "int",
    "document_kind": "INVOICE|CREDIT_NOTE|DEBIT_NOTE",
    "legal_entity_id": "uuid",
    "issue_date": "date",
    "supply_date": "date",
    "supply_end_date": "date",
    "customer": {
      "partner_id": "uuid",
      "party_type": "VAT_REGISTERED|GOVERNMENT|NON_REGISTERED|FOREIGN",
      "legal_name_ar": "string(300)",
      "legal_name_en": "string(300)",
      "vat_number": "string(15)",
      "additional_id": {"scheme": "string(3)", "value": "string(30)"},
      "address": {"street": "string(200)", "building_number": "string(4)",
                  "district": "string(100)", "city": "string(100)",
                  "postal_code": "string(5)", "country_code": "string(2)"}
    },
    "currency": "string(3)",
    "exchange_rate_to_sar": "rate",
    "lines": [{"line_no": 1, "description_ar": "string(500)", "description_en": "string(500)",
               "quantity": "decimal(18,6)", "unit_code": "string(3)", "unit_price": "money",
               "allowance_amount": "money", "charge_amount": "money",
               "tax_category": "S|Z|E|O", "tax_rate": "decimal(5,2)",
               "exemption_reason_code": "string(20)"}],
    "totals": {"net": "money", "tax": "money", "gross": "money", "prepaid": "money"},
    "payment_means_code": "string(2)",
    "original_invoice_numbers": ["string(32)"],
    "correction_reason": "string(500)"
  }
  ```
- **Required fields:** `source_document_id`, `source_document_number`, `source_document_version`,
  `document_kind`, `legal_entity_id`, `issue_date`, `customer`, `currency`, and at least one line;
  `supply_date`, `exchange_rate_to_sar`, `payment_means_code`, and the correction fields are
  conditional.
- **Response:** `{"einvoice_id": "uuid", "status": "Draft|Validated|Issued|PendingClearance|Cleared|PendingReporting|Reported|Rejected", "validation": {"errors": [], "warnings": []}, "shareable": "bool", "shareable_copy_reference": "string"}`.
- **Business errors:** ZAT-E-005 document type undetermined; ZAT-E-006 seller VAT invalid; ZAT-E-007
  buyer identifier invalid; ZAT-E-008 mandatory content missing; ZAT-E-015 duplicate; ZAT-E-017
  correction reference or reason missing.
- **Idempotency:** The key is `source_document_id + document_kind + source_document_version`. A replay
  returns the existing `einvoice_id` and status and does not create a second document. A corrected
  source document is a new version and a new e-invoice only after the original is rejected or
  corrected by a note.
- **Timing:** ZAT receives the data before ACR presents the document as electronically issued. ACR may
  post its accounting entry independently; posting is not a precondition for e-invoice issuance and
  issuance is not a precondition for posting.
- **Standalone stub:** A local ACR stub creates, posts, reverses, and cancels sales invoices and notes
  with the same fields, and supports a deliberate unavailable mode and malformed-data mode.
- **Data ownership:** ZAT stores the request and its snapshot; it does not change the ACR document.
  ACR retains ownership of the receivable and of the accounting posting.
- **Conformance scenarios:**
  1. Posted B2B invoice with a valid buyer VAT number → draft created, type `STANDARD_INVOICE`,
     response `Draft` with no errors.
  2. Posted B2C invoice with no buyer VAT number and no address → type `SIMPLIFIED_INVOICE`, accepted
     without a buyer address.
  3. Replay of the same source document version → same `einvoice_id`, no duplicate, no new ICV.
  4. Credit note without an original reference → rejected with ZAT-E-017.

#### EXT-ZAT-ACP-01 — Receive purchase invoice and credit-note data (v1.0.0)

- **Direction:** Inbound request/response (ACP → ZAT request; ZAT → ACP response).
- **Dependency:** Required.
- **Owner:** ACP owns the supplier document; ZAT owns the purchase-side compliance record.
- **Purpose:** Keep the purchase-side register, validate a received supplier e-invoice, and support the
  input-tax reconciliation.
- **Trigger:** ACP captures or posts a supplier invoice, credit note, or debit note, or receives a
  supplier XML.
- **Request:**
  ```json
  {
    "operation": "REGISTER_PURCHASE_DOCUMENT",
    "source_document_id": "uuid",
    "source_document_number": "string(64)",
    "document_kind": "INVOICE|CREDIT_NOTE|DEBIT_NOTE",
    "legal_entity_id": "uuid",
    "supplier": {"partner_id": "uuid", "legal_name": "string(300)",
                 "vat_number": "string(15)", "country_code": "string(2)"},
    "supplier_invoice_number": "string(64)",
    "issue_date": "date",
    "supply_date": "date",
    "currency": "string(3)",
    "totals": {"net": "money", "tax": "money", "gross": "money"},
    "lines": [{"line_no": 1, "description": "string(500)", "quantity": "decimal(18,6)",
               "unit_price": "money", "tax_category": "S|Z|E|O", "tax_rate": "decimal(5,2)"}],
    "received_xml": "string",
    "original_invoice_references": ["string(64)"]
  }
  ```
- **Required fields:** `source_document_id`, `source_document_number`, `document_kind`,
  `legal_entity_id`, `supplier`, `supplier_invoice_number`, `issue_date`, `currency`, `totals`, and at
  least one line; `received_xml` and the original references are conditional.
- **Response:** `{"compliance_record_id": "uuid", "verdict": "VALID|INVALID|UNVERIFIED", "errors": [], "warnings": [], "qr_check": "PASS|FAIL|NOT_PRESENT", "hash_check": "PASS|FAIL|NOT_AVAILABLE"}`.
- **Business errors:** ZAT-E-008 content missing; ZAT-E-012 hash mismatch; ZAT-E-017 original reference
  missing; ZAT-E-025 archive integrity.
- **Idempotency:** `source_document_id + document_kind` is unique; a replay returns the existing verdict.
- **Timing:** At capture or approval of the supplier invoice; the verdict informs ACP but does not
  change ACP's accounting decision.
- **Standalone stub:** A local ACP stub with supplier invoices, notes, a received-XML field, reversal,
  and an unavailable mode.
- **Data ownership:** ZAT stores the purchase compliance record and the verdict; ACP owns the payable
  and the input-tax posting.
- **Conformance scenarios:**
  1. Supplier XML with a valid hash and QR → verdict `VALID`; ACP may proceed under its own policy.
  2. Supplier XML whose recomputed hash differs → verdict `INVALID` with ZAT-E-012; ACP is informed.
  3. Supplier invoice with no XML → verdict `UNVERIFIED`; the record is kept and reported.
  4. Replay of the same supplier document → same verdict, no duplicate record.

#### 7.2.1 Optional Inbound Interfaces

#### EXT-ZAT-VAT-01 — Read tax determination (v1.0.0)

- **Direction:** Inbound request/response (ZAT → VAT; response to ZAT).
- **Dependency:** Optional.
- **Owner:** VAT.
- **Purpose:** Obtain the tax category, rate, exemption reason, and tax amount for each line.
- **Trigger:** Validation of a draft when external tax determination is enabled.
- **Request:** `{"operation": "GET_TAX_DETERMINATION", "legal_entity_id": "uuid", "issue_date": "date", "lines": [{"line_reference": "string", "item_code": "string", "amount": "money", "customer_type": "string", "country_code": "string"}]}`.
- **Response:** `TaxDeterminationView[]` per §2.2, with the determination identifier and effective date.
- **Business errors:** `DETERMINATION_NOT_FOUND`, `DETERMINATION_EXPIRED`, `JURISDICTION_UNSUPPORTED`.
- **Idempotency:** Read-only for the same line and date; the determination is snapshotted.
- **Timing:** Before validation completes; a late change in VAT does not rewrite an issued document.
- **Standalone stub:** A local effective-dated tax table with the same fields; the Tax and Compliance
  Manager maintains it.
- **Data ownership:** ZAT stores the determination snapshot; VAT owns the rule and the return.
- **Conformance scenarios:**
  1. A 15 per cent standard determination → line category `S`, rate 15.00, tax computed.
  2. An expired determination → ZAT-E-011, no silent fallback to a guessed rate.
  3. VAT unavailable → local tax table used, every line marked `LOCAL`, and the same validation runs.

#### EXT-ZAT-MDM-01 — Read taxpayer and buyer master data (v1.0.0)

- **Direction:** Inbound request/response (ZAT → MDM; response to ZAT).
- **Dependency:** Optional.
- **Owner:** Business partner and organization master data.
- **Purpose:** Refresh the seller legal entity and buyer identity used on a new document.
- **Trigger:** Taxpayer setup, draft validation, or a master-data change notification.
- **Request:** `{"operation": "GET_PARTNER"|"GET_LEGAL_ENTITY", "id": "uuid", "as_of_date": "date"}`.
- **Response:** `BusinessPartnerView` or `LegalEntityView` per §2.2 plus `version`.
- **Business errors:** `PARTNER_NOT_FOUND`, `PARTNER_INACTIVE`, `LEGAL_ENTITY_NOT_FOUND`.
- **Idempotency:** Read-only; the same date returns the same version.
- **Timing:** At draft creation; the issued document keeps its snapshot.
- **Standalone stub:** Local partner and legal-entity registers with version history and a
  deliberate-unavailable mode.
- **Data ownership:** ZAT stores the snapshot; MDM owns the master.
- **Conformance scenarios:**
  1. Active partner returned → the draft uses the refreshed identity.
  2. Inactive partner returned → ZAT-E-007 and the draft is held.
  3. MDM unavailable → the ACR or ACP snapshot is used and the document is marked `MASTER_UNAVAILABLE`
     in its validation result, without relaxing the identifier checks.

### 7.3 Provided Outbound Interfaces

#### EXT-ZAT-FATOORA-01 — Submit to the ZATCA Fatoora platform (v1.0.0)

- **Direction:** Outbound request/response (ZAT → ZATCA platform).
- **Dependency:** Required external service for production Phase 2. Phase 1 does not use it.
- **Owner:** ZATCA.
- **Purpose:** Onboard devices, run compliance checks, clear standard documents, and report simplified
  documents.
- **Trigger:** Onboarding, issuance of a Phase 2 document, retry timer, or a status check.
- **Request:** One of four business operations:
  ```json
  {
    "operation": "ONBOARD_DEVICE|COMPLIANCE_CHECK|CLEARANCE|REPORTING",
    "environment": "SANDBOX|SIMULATION|PRODUCTION",
    "taxpayer_vat": "string(15)",
    "device_serial": "string(64)",
    "csr_reference": "string(100)",
    "otp_request_reference": "string(100)",
    "document_uuid": "uuid",
    "document_type": "STANDARD|SIMPLIFIED",
    "invoice_hash": "string(44)",
    "icv": "int",
    "pih": "string(88)",
    "signed_xml": "string"
  }
  ```
  Secrets and private keys are never sent in this payload; the one-time password is presented only in
  the onboarding operation and is never stored by ZAT.
- **Required fields:** `operation` and `environment`; `taxpayer_vat` and `device_serial` for onboarding;
  `csr_reference` and `otp_request_reference` for onboarding and compliance checks; `document_uuid`,
  `document_type`, `invoice_hash`, `icv`, `pih`, and `signed_xml` for clearance and reporting.
- **Response:** `{"outcome": "ACCEPTED|ACCEPTED_WITH_WARNINGS|REJECTED|CLEARANCE_DISABLED|UNAVAILABLE|AUTHENTICATION_FAILED", "zatca_reference": "string", "cleared_xml": "string", "qr": "string", "warnings": [], "errors": [], "received_at": "datetime"}`.
- **Business errors:** `VALIDATION_ERRORS` with ZATCA rule codes; `AUTHENTICATION_FAILED`;
  `PLATFORM_UNAVAILABLE`; `CLEARANCE_DISABLED`; `DUPLICATE_DOCUMENT`.
- **Idempotency:** The key is `document_uuid + operation + environment`. A repeated submission returns
  the original outcome; it does not create a second response or a second stamp.
- **Timing:** Clearance before sharing; reporting within 24 hours of issue; onboarding before the first
  Phase 2 document. The module does not wait for one document's clearance before generating the next
  document, because clearance does not change the invoice hash.
- **Standalone stub:** A deterministic simulator that accepts or rejects on the document content,
  returns cleared XML with a synthetic stamp and QR, returns warnings, returns `CLEARANCE_DISABLED`,
  simulates transport failure and authentication failure, and enforces idempotency. The simulator is
  for development and acceptance only and cannot be enabled in a production environment.
- **Data ownership:** ZATCA owns the acceptance decision and the clearance stamp. ZAT stores the
  response and the cleared content and never modifies the platform's stamp.
- **Conformance scenarios:**
  1. Valid standard document → `ACCEPTED` with cleared XML; the document becomes `Cleared`.
  2. Document with a buyer VAT error → `REJECTED` with at least one error; the document becomes
     `Rejected` and is not shareable.
  3. Replay with the same `document_uuid` and operation → same outcome, no second document outcome.
  4. Platform returns `CLEARANCE_DISABLED` → the module routes the standard document to reporting and
     records the fallback without inventing a stamp.
  5. Simulator authentication failure → submission `FAILED`, retry scheduled, no data change.

#### EXT-ZAT-ACR-02 — Provide document status and the shareable copy to ACR (v1.0.0)

- **Direction:** Outbound request/response (ACR → ZAT query; ZAT → ACR response).
- **Dependency:** Required for sharing under ACR control.
- **Owner:** ZAT owns the compliance status; ACR owns the customer document.
- **Purpose:** Tell ACR whether a document may be shared and provide the cleared or issued copy.
- **Trigger:** ACR requests release of a document after printing, sending, or handing it to the buyer.
- **Request:** `{"operation": "GET_SHAREABLE_DOCUMENT", "einvoice_id": "uuid", "recipient_reference": "string", "channel": "PRINT|EMAIL|PORTAL|API|OTHER"}`.
- **Response:** `{"shareable": "bool", "reason_code": "string", "content_reference": "string", "content_hash": "string", "qr": "string", "status": "string"}`.
- **Business errors:** ZAT-E-018 not cleared; ZAT-E-019 rejected; ZAT-E-016 immutable; ZAT-E-025
  archive integrity.
- **Idempotency:** A repeated request for the same document and channel returns the same content hash
  and records a separate sharing event only when the recipient or channel differs.
- **Timing:** Before the buyer copy is released. A standard document is never released from a
  pre-clearance copy.
- **Standalone stub:** An ACR stub that requests and receives the copy and can be forced to request too
  early, demonstrating the block.
- **Data ownership:** ACR decides the commercial channel; ZAT decides shareability and supplies the
  authoritative content.
- **Conformance scenarios:**
  1. Cleared standard document → `shareable = true` with the cleared content hash.
  2. Pending standard document → `shareable = false`, ZAT-E-018, no content reference.
  3. Rejected document → `shareable = false`, ZAT-E-019, and the rejection is visible.
  4. Simplified document at issue → `shareable = true` and the QR is returned.

#### EXT-ZAT-ACP-02 — Provide the received-invoice compliance verdict to ACP (v1.0.0)

- **Direction:** Outbound notification (ZAT → ACP).
- **Dependency:** Optional (provided notification; advisory to ACP, whose intake does not block on it).
- **Owner:** ZAT.
- **Purpose:** Tell ACP whether a supplier e-invoice passed structural, hash, QR, and identifier checks.
- **Trigger:** Completion of the purchase-document registration or validation.
- **Request:** `{"compliance_record_id": "uuid", "source_document_id": "uuid", "verdict": "VALID|INVALID|UNVERIFIED", "errors": [], "warnings": [], "checked_at": "datetime"}`.
- **Business errors:** None on the notification itself; the verdict carries the errors.
- **Idempotency:** `compliance_record_id` is unique; a duplicate notification is ignored.
- **Timing:** After ACP registration and before ACP's period-end input-tax reconciliation; it does not
  block ACP posting.
- **Standalone stub:** A local ACP inbox that records the verdict and a deliberate duplicate-delivery
  mode.
- **Data ownership:** ACP owns the payable and the input-tax decision; ZAT's verdict is advisory
  compliance evidence.
- **Conformance scenarios:**
  1. Valid supplier XML → `VALID` recorded in ACP.
  2. Hash mismatch → `INVALID` with ZAT-E-012; ACP is informed and the invoice remains payable under
     ACP's own policy.
  3. Duplicate notification → ignored; the original verdict remains.

#### EXT-ZAT-VAT-02 — Provide period e-invoice tax totals to VAT (v1.0.0)

- **Direction:** Outbound aggregate (ZAT → VAT).
- **Dependency:** Optional for ZAT; useful to VAT for return reconciliation.
- **Owner:** ZAT owns the aggregate; VAT owns the return.
- **Purpose:** Give VAT the e-invoice population and tax totals by class for a tax period.
- **Trigger:** Period-end reconciliation or a VAT request.
- **Request:** `{"legal_entity_id": "uuid", "period_start": "date", "period_end": "date"}`.
- **Response:** `{"period": "string", "classes": [{"class": "CLEARED_STANDARD|REPORTED_SIMPLIFIED|CREDIT_NOTE|DEBIT_NOTE|REJECTED_TAXABLE|NOT_REPORTED_TAXABLE", "document_count": "int", "net_sar": "money", "tax_sar": "money", "gross_sar": "money"}], "generated_at": "datetime"}`.
- **Business errors:** ZAT-E-024 if the register is not reconciled.
- **Idempotency:** The aggregate is reproducible for the same period and extract time; a later extract
  has a later `generated_at` and does not rewrite the earlier one.
- **Timing:** Before the VAT return is filed; it is not a substitute for the return.
- **Standalone stub:** A local VAT stub that consumes the aggregate and compares it to a return total.
- **Data ownership:** VAT owns the return and the tax decision; ZAT supplies population evidence.
- **Conformance scenarios:**
  1. Reconciled period → totals by class returned and accepted by VAT.
  2. Unreconciled period → ZAT-E-024 and no silent total.
  3. Repeated extraction → same figures, a new extract timestamp, and the earlier extract retained.

### 7.4 Published Events

Events are business facts in the past tense. The envelope carries `event_id`, `event`, `version`,
`occurred_at`, `producer`, `ordering_key`, and `payload`. Consumers must tolerate unknown optional
fields and must be idempotent by `event_id`. A duplicate event is ignored; an out-of-order event is
applied only if it is newer than the consumer's stored state for the same business key, otherwise it is
recorded and ignored for state. Events never carry private keys, full document images, or unmasked
identifiers beyond what the named consumer already holds.

#### evt.zat.document.validated (v1.0.0)

- **Trigger:** A document passes validation with no errors.
- **Ordering key:** `legal_entity_id`.
- **Consumers:** ACR, ACP (informational).
- **Payload:**
  ```json
  {"einvoice_id": "uuid", "legal_entity_id": "uuid", "document_type": "string",
   "invoice_number": "string", "validation_result": "PASS|PASS_WITH_WARNINGS",
   "warning_count": "int", "rule_pack_version": "string", "validated_at": "datetime"}
  ```

#### evt.zat.document.issued (v1.0.0)

- **Trigger:** A document reaches `Issued`.
- **Ordering key:** `device_id`.
- **Consumers:** ACR, ACP, VAT.
- **Payload:**
  ```json
  {"einvoice_id": "uuid", "legal_entity_id": "uuid", "device_id": "uuid",
   "document_type": "string", "invoice_number": "string", "uuid": "uuid",
   "icv": "int", "pih": "string", "invoice_hash": "string", "issue_datetime": "datetime",
   "phase": "PHASE_1|PHASE_2", "gross_amount": "money", "tax_amount": "money"}
  ```

#### evt.zat.document.cleared (v1.0.0)

- **Trigger:** ZATCA accepts a standard document for clearance.
- **Ordering key:** `legal_entity_id`.
- **Consumers:** ACR, VAT.
- **Payload:**
  ```json
  {"einvoice_id": "uuid", "legal_entity_id": "uuid", "document_type": "string",
   "cleared_at": "datetime", "zatca_reference": "string", "cleared_content_hash": "string",
   "qr": "string", "warnings": []}
  ```

#### evt.zat.document.reported (v1.0.0)

- **Trigger:** ZATCA accepts a simplified document for reporting.
- **Ordering key:** `legal_entity_id`.
- **Consumers:** ACR, VAT.
- **Payload:**
  ```json
  {"einvoice_id": "uuid", "legal_entity_id": "uuid", "reported_at": "datetime",
   "report_due_at": "datetime", "lateness_seconds": "int", "warnings": []}
  ```

#### evt.zat.document.rejected (v1.0.0)

- **Trigger:** ZATCA rejects a document or reporting returns `NotReported`.
- **Ordering key:** `legal_entity_id`.
- **Consumers:** ACR, ACP, VAT.
- **Payload:**
  ```json
  {"einvoice_id": "uuid", "legal_entity_id": "uuid", "document_type": "string",
   "outcome": "REJECTED|NOT_REPORTED", "errors": [{"code": "string", "field": "string"}],
   "rejected_at": "datetime", "exception_id": "uuid"}
  ```

#### evt.zat.document.corrected (v1.0.0)

- **Trigger:** A credit or debit note is issued against an earlier document.
- **Ordering key:** `legal_entity_id`.
- **Consumers:** ACR, ACP, VAT.
- **Payload:**
  ```json
  {"original_einvoice_id": "uuid", "correction_einvoice_id": "uuid",
   "correction_type": "CREDIT_NOTE|DEBIT_NOTE", "billing_references": ["string"],
   "gross_amount": "money", "tax_amount": "money", "corrected_at": "datetime"}
  ```

#### evt.zat.submission.failed (v1.0.0)

- **Trigger:** A submission fails for a transport, authentication, or platform reason.
- **Ordering key:** `device_id`.
- **Consumers:** E-Invoicing operations, Internal Auditor.
- **Payload:**
  ```json
  {"submission_id": "uuid", "einvoice_id": "uuid", "submission_type": "CLEARANCE|REPORTING",
   "failure_class": "TRANSPORT|AUTHENTICATION|PLATFORM", "attempt_count": "int",
   "next_attempt_at": "datetime", "failed_at": "datetime"}
  ```

#### evt.zat.chain.broken (v1.0.0)

- **Trigger:** A PIH, counter, or sequence discontinuity is detected.
- **Ordering key:** `device_id`.
- **Consumers:** Compliance, Internal Auditor.
- **Payload:**
  ```json
  {"device_id": "uuid", "expected_value": "string", "found_value": "string",
   "break_type": "PIH|ICV|SEQUENCE", "detected_at": "datetime", "exception_id": "uuid"}
  ```

#### evt.zat.certificate.expiring (v1.0.0)

- **Trigger:** A CSID enters its renewal window or expires.
- **Ordering key:** `device_id`.
- **Consumers:** E-Invoicing operations, Compliance.
- **Payload:**
  ```json
  {"csid_id": "uuid", "device_id": "uuid", "state": "RENEWAL_DUE|EXPIRED",
   "valid_to": "datetime", "days_remaining": "int", "detected_at": "datetime"}
  ```

#### evt.zat.incident.declared (v1.0.0)

- **Trigger:** An incident that prevents generation or integration is declared.
- **Ordering key:** `legal_entity_id`.
- **Consumers:** Compliance, ACR, ACP.
- **Payload:**
  ```json
  {"incident_id": "uuid", "legal_entity_id": "uuid", "incident_type": "string",
   "started_at": "datetime", "affected_device_ids": ["uuid"],
   "notification_required": "bool", "documents_pending_submission": "int"}
  ```

### 7.5 Consumed Events

ZAT consumes the events below to learn that a document was posted or reversed. The event is a trigger,
not the data contract: ZAT then calls `EXT-ZAT-ACR-01` or `EXT-ZAT-ACP-01` to obtain the authoritative
content. This keeps the source module as the owner of its data. Each consumed event is ordered by
`legal_entity_id` and is idempotent by `source document identifier + event name`; the common duplicate,
out-of-order, and unknown-event behaviour follows the table.

| Event | Producer | Trigger | Payload fields used | ZAT action |
|---|---|---|---|---|
| `evt.acr.invoice.posted` | ACR | Sales invoice posted | `invoice_id`, `legal_entity_id`, `customer_id`, `gross_amount`, `posted_at` | Request the sales document and create a draft |
| `evt.acr.credit_note.posted` | ACR | Sales credit note posted | `credit_note_id`, `legal_entity_id`, `customer_id`, `amount`, `posted_at` | Request the note and create a correction draft |
| `evt.acr.invoice.reversed` | ACR | Sales invoice reversed | `invoice_id`, `reversal_journal_id`, `reason` | Flag the e-invoice for correction review; do not edit it |
| `evt.acp.invoice.posted` | ACP | Supplier invoice posted | `invoice_id`, `legal_entity_id`, `supplier_id`, `gross_amount`, `posted_at` | Request the purchase document and create the compliance record |
| `evt.acp.credit_note.posted` | ACP | Supplier credit note posted | `credit_note_id`, `legal_entity_id`, `supplier_id`, `amount`, `posted_at` | Request the note and update the purchase record |
| `evt.acp.invoice.reversed` | ACP | Supplier invoice reversed | `invoice_id`, `reversal_journal_id`, `reason` | Flag the purchase record for review |

**Behaviour.**

- **Duplicate:** If the source document already has an e-invoice or compliance record, the event is
  acknowledged and ignored. A replayed `posted` event never creates a second draft or a second ICV.
- **Out of order:** A `posted` event that arrives after the document was already issued is ignored for
  creation and recorded for audit. A `reversed` event that arrives before `posted` is stored; when
  `posted` arrives, the draft is created and immediately flagged for review rather than issued.
- **Unknown:** An unknown event name or version is ignored, recorded, and reported to the
  E-Invoicing Administrator; it never blocks a known event.
- **Missing follow-up data:** If the source interface is unavailable when the event arrives, the
  request is queued with the source document identifier; when the interface returns, ZAT completes the
  draft. The event itself is not discarded.
- **No implicit posting:** Consuming an ACR or ACP event does not create a journal, change a period, or
  alter a receivable or payable.

### 7.6 General Ledger Posting Contract

**ZAT posts no journals.** The module never emits a `JournalEntry`, never selects an account, never
opens or closes a period, and never posts a reversal. It has no account-purpose mapping, no rounding
line, and no journal idempotency key, because it produces no accounting entry. ACR and ACP remain the
only modules that post the receivable, payable, revenue, expense, output tax, and input tax of the
underlying transactions.

| Business event | Posting owner | Debit account purpose | Credit account purpose | Amount basis | Timing | ZAT's role |
|---|---|---|---|---|---|---|
| Sales invoice issued | ACR | `AR_TRADE` | `AR_REVENUE` and `AR_OUTPUT_TAX` | Gross, split net and tax | ACR posting date, independent of clearance | Supplies the e-invoice and its compliance status |
| Sales credit note issued | ACR | `AR_REVENUE` and `AR_OUTPUT_TAX` | `AR_TRADE` | Gross, split net and tax | ACR posting date | Supplies the corrected e-invoice and the original reference |
| Purchase invoice received | ACP | `AP_EXPENSE` or `AP_INVENTORY`, and `AP_INPUT_TAX` | `AP_TRADE` | Net and tax | ACP posting date | Supplies the purchase compliance verdict |
| Purchase credit note received | ACP | `AP_TRADE` | `AP_EXPENSE` or `AP_INVENTORY`, and `AP_INPUT_TAX` | Net and tax | ACP posting date | Supplies the purchase record and linkage |
| E-invoice issued, cleared, reported, or rejected | None | — | — | — | — | Compliance evidence only; no journal |

**Posting rules.**

1. Issuance, clearance, reporting, acceptance with warnings, rejection, and late reporting have no
   accounting consequence in ZAT. They change the compliance status and the evidence, not the ledger.
2. A ZAT validation failure or rejection does **not** reverse, hold, or adjust an ACR or ACP journal. If
   the supply is cancelled or reduced, ACR issues a credit note; ACR posts it and ZAT issues the
   corresponding e-note. If the supply stands, the tax remains due and the document is corrected and
   reissued (ZAT-BR-014, ZAT-BR-015).
3. ACR and ACP may post before or after e-invoice issuance and clearance. A standard document that is
   awaiting clearance is still a posted receivable or payable; only its release to the buyer is
   blocked.
4. ZAT does not calculate a rounding residual for the ledger. Its document totals are the e-invoice
   totals; ACR and ACP apply their own account determination and rounding rules to their postings.
5. ZAT does not own or validate accounting periods. It reads the period context only for the
   reconciliation extract and never blocks a period close.
6. What ZAT exports instead of a journal: the `EInvoice` with its totals and tax breakdown, the
   compliance status, the clearing and reporting evidence, and the period aggregate in
   `EXT-ZAT-VAT-02`. These are reconciliation inputs, not postings.
7. If a future release is asked to post, it must define its own journal schema, account purposes,
   posting templates, and idempotency; this release explicitly does not.
8. A ZATCA clearance stamp or QR is never an accounting document and must not be used as the source
   event of a journal.

**Rejection example.** A standard invoice of 17,036.25 is posted by ACR and then rejected by ZATCA.
ACR does not reverse the entry. ZAT records the rejection, the tax remains in the VAT population, and
the ACR Specialist corrects the data and ZAT issues a new document. If the sale is cancelled, ACR posts
a credit note of 17,036.25 and ZAT issues and clears the corresponding standard credit note.

### 7.7 Standalone and Degraded Modes

ZAT must be usable in Phase 1 with no ACR, ACP, VAT, master data, or platform connectivity, and must
degrade predictably when a required peer or the platform is missing. Degradation changes where data
comes from and what can be completed; it never relaxes validation, approval, segregation of duties,
immutability, or retention.

#### 7.7.1 Minimum standalone configuration

| Setting | Value in minimum standalone mode |
|---|---|
| Phase | Phase 1 (Generation) |
| Taxpayer profile | Local register maintained by the Compliance Manager |
| Seller legal entity | Local legal-entity register, marked `LOCAL_MASTER` |
| ACR and ACP | Manual import extracts in the `EXT-ZAT-ACR-01` and `EXT-ZAT-ACP-01` formats |
| VAT | Local effective-dated tax table maintained by the Compliance Manager |
| Master data | Local buyer and supplier register |
| CSID | None; Phase 1 does not require a credential |
| Platform | Not used; the simulator is available only for development and acceptance |
| QR | Five tags |
| Devices | One or more local device records with their own sequences |
| Archive | Local immutable archive with retention and legal hold |
| Approval and SoD | Fully enabled; not degraded |

#### 7.7.2 Degraded mode matrix

| Peer or capability absent | Capability lost | Still works | Actor message (business terms) | Retained for later completion | Production allowed |
|---|---|---|---|---|---|
| ACR | Automatic sales-document trigger, ACR-side continuity of status | Manual import, type determination, validation, issuance, clearance or reporting, archive, reconciliation with an imported ACR total | "Sales documents are imported manually; the ACR Specialist must confirm the extract and the total." | Import file, extract hash, importing actor, source document identifiers | Yes, with manual import and dual review |
| ACP | Automatic purchase register and supplier XML intake | Manual import of purchase data and supplier XML, purchase compliance verdict, reconciliation with an imported ACP total | "Purchase documents are imported manually; supplier XML is validated when provided." | Import file, XML copy, verdict | Yes, with manual import and dual review |
| VAT | External tax determination and return data | Local tax table, line-level tax, calculation, validation, reporting, reconciliation with a manually supplied return total | "Tax is determined locally; the Compliance Manager must review the tax table effective on the issue date." | Determination source `LOCAL`, tax table version, reviewer | Yes, with Compliance Manager review |
| Master data (MDM) | Automatic refresh of seller and buyer identity | Snapshot from the ACR or ACP document, local register, validation of identifiers | "Master data is not connected; the document uses the snapshot supplied by the source and is checked before issue." | Snapshot, validation result, `MASTER_UNAVAILABLE` marker | Yes, where the local register is designated as the master for this scope |
| ZATCA platform | Clearance of standard documents and reporting of simplified documents | Phase 1 generation and storage; Phase 2 generation, stamping, local QR, queueing; no standard sharing | "The ZATCA platform is unavailable. Standard invoices are held and cannot be shared; simplified invoices are issued and queued for reporting." | Signed XML, submissions, queue age, incident record | Phase 1: yes. Phase 2 standard sharing: no until clearance. Phase 2 reporting: only as a temporary outage with catch-up |
| CSID or production credential | Phase 2 stamping and submission | Phase 1 generation; drafting and validation; queueing; certificate remediation | "Phase 2 cannot continue without a valid production credential; Phase 1 documents can still be issued." | Drafts, validation results, onboarding evidence | Phase 1: yes. Phase 2: no |
| Simulated ZATCA | Real clearance and reporting | Full local generation, validation, QR, archive, simulator responses | "This is a simulated environment; responses are not ZATCA decisions." | Simulator responses marked `SIMULATION` | No; development and acceptance only |
| Manual portal access | API clearance and reporting | Everything up to submission; manual recording of portal evidence | "A manual portal submission is a controlled fallback and requires two approvals." | Portal reference, outcome, evidence hash, approvers | Only where ZATCA permits it and dual approval is recorded |

#### 7.7.3 Rules common to all degraded modes

1. A document or purchase record produced in a degraded mode carries an `interface_mode` of `STUB`,
   `MANUAL`, `LOCAL`, or `SIMULATION` (and `NATIVE` otherwise) and the reason; reports and audit show it.
2. The same rule pack, identifier checks, Arabic requirements, arithmetic, duplicate detection,
   approval, and segregation of duties apply in every mode.
3. A standard document is never shared before clearance, even when ACR is absent, the platform is
   unavailable, or a manual portal is used.
4. A simplified document issued offline is reported when connectivity returns, with its original
   issue time and its lateness recorded.
5. When a missing peer becomes available, ZAT completes the queued work through the same idempotent
   interface; it does not recreate documents or consume new identifiers.
6. A production deployment records which degraded modes are active and who approved them; the
   approval is reviewed at least each tax period.
7. A manual portal submission is never treated as a clearance stamp. If the portal does not return a
   ZATCA stamp or QR, the document remains `MANUAL_RECORDED` with the portal outcome, its compliance
   mode is `MANUAL_PORTAL`, and the compliance status is described as recorded rather than cleared.
8. The simulator cannot be enabled in a production environment; an attempt is a configuration
   integrity incident and is blocked.

### 7.8 Contract Test Scenarios

The stub kit is the set of local doubles described in §7.2 and §7.3. It must produce every state used
below. Scenario identifiers are stable and are referenced in acceptance evidence.

#### 7.8.1 Stub kit requirements

| Stub | Minimum behaviour |
|---|---|
| ACR stub | Create, post, reverse, and cancel sales invoices and credit or debit notes; buyer registered or consumer; duplicate delivery; unavailable mode; malformed payload mode |
| ACP stub | Create, post, and reverse supplier invoices and notes; optional supplier XML; hash-mismatch XML; unavailable mode |
| VAT stub | Effective-dated determinations; expired determination; unavailable mode; a deliberately wrong rate to prove validation catches it |
| MDM stub | Active, inactive, and missing partners; version changes; unavailable mode |
| ZATCA simulator | Accept, accept with warnings, reject with errors, `CLEARANCE_DISABLED`, authentication failure, transport timeout, duplicate response, cleared XML with synthetic stamp and QR, deterministic by document content |
| Clock control | Set issue, submission, acceptance, expiry, and period-end times; advance across midnight and across a leap day |
| Archive inspector | Recompute the XML hash, compare the QR payload, and detect a tampered archive |

#### 7.8.2 Scenarios

| ID | Area | Given / when / then | Expected |
|---|---|---|---|
| CT-01 | EXT-ZAT-ACR-01 | A posted B2B invoice with a valid buyer VAT number is received | Draft created; type `STANDARD_INVOICE`; no identifiers consumed |
| CT-02 | EXT-ZAT-ACR-01 | A consumer invoice with no buyer address is received | Type `SIMPLIFIED_INVOICE`; accepted; buyer address not required |
| CT-03 | EXT-ZAT-ACR-01 | The same source document version is delivered twice | Same `einvoice_id`; no second draft or ICV |
| CT-04 | EXT-ZAT-ACR-01 | A credit note without an original reference is received | Rejected with ZAT-E-017; original unchanged |
| CT-05 | EXT-ZAT-ACP-01 | A supplier XML with a valid hash and QR is received | Verdict `VALID`; purchase record stored |
| CT-06 | EXT-ZAT-ACP-01 | A supplier XML with a modified amount is received | Verdict `INVALID` with ZAT-E-012; ACP informed |
| CT-07 | EXT-ZAT-VAT-01 | A 15 per cent determination is returned for a standard line | Category `S`, rate 15.00, tax 1,781.25 on 11,875.00 |
| CT-08 | EXT-ZAT-VAT-01 | VAT is unavailable and the local table has the rate | Line marked `LOCAL`; same arithmetic and validation |
| CT-09 | EXT-ZAT-MDM-01 | An inactive buyer is returned | ZAT-E-007; draft held; no issuance |
| CT-10 | EXT-ZAT-FATOORA-01 | A valid standard invoice is cleared | `Cleared`; cleared XML archived; sharing permitted |
| CT-11 | EXT-ZAT-FATOORA-01 | A standard invoice is rejected | `Rejected`; no sharing; exception opened |
| CT-12 | EXT-ZAT-FATOORA-01 | A simplified invoice is accepted with warnings | `Reported`; warnings retained; no resubmission |
| CT-13 | EXT-ZAT-FATOORA-01 | The platform returns `CLEARANCE_DISABLED` | Standard document routed to reporting; no invented stamp; fallback recorded |
| CT-14 | EXT-ZAT-FATOORA-01 | The first attempt times out and the retry succeeds | Same idempotency key; one business outcome; no duplicate |
| CT-15 | ZAT-FR-023 | An expired CSID is used for stamping | ZAT-E-004; device quarantined; no document issued |
| CT-16 | ZAT-FR-025 | The chain head is altered | ZAT-E-013; issuance blocked; CRITICAL exception |
| CT-17 | ZAT-FR-024 | A Phase 1 document is issued with an Arabic seller name | Five tags; tag 1 length 21 bytes; payload 108 characters |
| CT-18 | ZAT-FR-024 | A Phase 2 document is issued | Nine tags; payload within 700 characters; tag 6 equals the hash |
| CT-19 | ZAT-FR-034 | An 8-hour outage occurs and 37 simplified invoices are issued | All queued; reported after recovery; no invoice older than 24 hours is late |
| CT-20 | ZAT-FR-040 | The register agrees with ACR and VAT | Reconciliation `RECONCILED`; sign-off permitted |
| CT-21 | ZAT-FR-040 | ACR contains an invoice absent from the register | Difference −11,500.00; ZAT-E-024; sign-off blocked |
| CT-22 | ZAT-FR-042 | The issuer of a credit note attempts to approve it above threshold | ZAT-E-023; approval refused; attempt audited |

## 8. Reports and Inquiries

Reports answer a business question, state their grain, parameters, columns, totals, drill-down, and
recipients. No layout or chart type is specified. Amounts are shown in the document currency and in
SAR where the report is used for reconciliation.

### ZAT-RPT-001 — E-invoice register

- **Business question:** Which documents were issued in a period, for which taxpayer, device, and
  document type, and what is their compliance status?
- **Grain:** One row per issued document version.
- **Parameters:** Legal entity, taxpayer, device, date range (issue, supply, or submission), document
  type, status, phase, currency, buyer, source module.
- **Columns:** Invoice number, UUID, issue date and time, document type, invoice type code,
  transaction code, seller VAT number, buyer name and VAT number, currency, net, tax, gross, ICV, PIH,
  hash, status, correction status, archive reference.
- **Totals:** Count and net, tax, gross by document type, status, and currency.
- **Drill-down:** `EInvoice`, lines, parties, QR, stamp, submissions, archive.
- **Recipients:** Compliance Manager, ACR and ACP Supervisors, Internal Auditor.
- **Reconciliation purpose:** Completeness of the document population and the base for the VAT
  reconciliation.

### ZAT-RPT-002 — Clearance status

- **Business question:** Which standard documents are awaiting, cleared, or rejected, and how old are
  the pending ones?
- **Grain:** One row per standard document and its latest submission attempt.
- **Parameters:** Legal entity, date range, status, device, buyer, age bucket, clearance-disabled flag.
- **Columns:** Invoice number, buyer, gross, issue time, submission time, attempt count, outcome,
  ZATCA reference, error count, warning count, age, sharing status.
- **Totals:** Count and gross by status and age bucket.
- **Drill-down:** `ZatcaSubmission`, `ZatcaResponse`, exception.
- **Recipients:** E-Invoicing Administrator, ACR Supervisor, Compliance Manager.
- **Reconciliation purpose:** Proof that no standard document was shared before clearance and that the
  clearance backlog is under control.

### ZAT-RPT-003 — Reporting status and 24-hour compliance

- **Business question:** Were simplified documents reported within 24 hours, and which are late or not
  reported?
- **Grain:** One row per simplified document.
- **Parameters:** Legal entity, date range, device, status, lateness band, incident reference.
- **Columns:** Invoice number, issue time, due time, submission time, accepted time, elapsed hours,
  lateness, status, warning count, incident reference, exception.
- **Totals:** Count and percentage within the window; count and value late; count not reported.
- **Drill-down:** `ZatcaSubmission`, `ZatcaResponse`, `ZatcaIncident`.
- **Recipients:** Compliance Manager, E-Invoicing Administrator, Internal Auditor.
- **Reconciliation purpose:** Evidence of the statutory reporting window and of corrective action.

### ZAT-RPT-004 — Rejection and warning analysis

- **Business question:** What is being rejected or warned, by rule code and field, and is the cause
  recurring?
- **Grain:** One row per response code per document.
- **Parameters:** Legal entity, date range, document type, severity, rule code, device, buyer.
- **Columns:** Document, document type, code, severity, category, field, message, first seen, count,
  corrected by, resolution status.
- **Totals:** Count by code and severity; trend by week.
- **Drill-down:** `ZatcaResponse`, corrected document, exception.
- **Recipients:** E-Invoicing Administrator, Compliance Manager, ACR and ACP Supervisors.
- **Reconciliation purpose:** Root-cause control and prevention of repeat rejections.

### ZAT-RPT-005 — PIH, ICV, and sequence health

- **Business question:** Is every device's chain continuous, and where are the gaps?
- **Grain:** One row per device per day, plus one row per break.
- **Parameters:** Legal entity, device, date range, break type.
- **Columns:** Device, environment, first and last ICV, document count, expected count, gap count,
  first and last hash, PIH match result, last check time, quarantine status.
- **Totals:** Documents, expected documents, gaps by device.
- **Drill-down:** `InvoiceCounter`, `EInvoice`, `ZatcaException`, `evt.zat.chain.broken`.
- **Recipients:** E-Invoicing Administrator, Internal Auditor, Compliance Manager.
- **Reconciliation purpose:** Integrity of the invoice chain and detection of deleted or replaced
  documents.

### ZAT-RPT-006 — Certificate and CSID expiry

- **Business question:** Which credentials expire soon or have expired, and which devices are blocked?
- **Grain:** One row per CSID.
- **Parameters:** Legal entity, environment, state, days-remaining band, device.
- **Columns:** Device, CSID type, environment, certificate serial, issuer, valid from, valid to, days
  remaining, renewal due date, state, custody holder, last check.
- **Totals:** Count by state and days-remaining band.
- **Drill-down:** `ZatcaCsid`, `ZatcaCertificate`, device, exception.
- **Recipients:** E-Invoicing Administrator, Certificate Custodian, Compliance Manager.
- **Reconciliation purpose:** Prevention of issuance failure through credential expiry.

### ZAT-RPT-007 — Submission queue and exception aging

- **Business question:** What is queued, failing, or aging beyond its service level?
- **Grain:** One row per open submission or exception.
- **Parameters:** Legal entity, device, submission type, failure class, severity, age, owner.
- **Columns:** Submission or exception identifier, document, type, attempts, next attempt, failure
  class, severity, owner role, opened at, due at, age, escalation level, remediation action.
- **Totals:** Count by type, severity, and age bucket.
- **Drill-down:** `ZatcaSubmission`, `ZatcaException`, `ZatcaIncident`.
- **Recipients:** E-Invoicing Administrator, Compliance Manager.
- **Reconciliation purpose:** Operational control of the submission backlog and exception service
  levels.

### ZAT-RPT-008 — Offline and incident reconciliation

- **Business question:** Which documents were issued during an incident, which were submitted late,
  and is the backlog closed?
- **Grain:** One row per incident and one row per document issued or queued during it.
- **Parameters:** Legal entity, incident, date range, device, late flag.
- **Columns:** Incident, start and end, affected devices, documents issued, documents pending,
  documents submitted after recovery, late documents, notification reference, catch-up completed,
  closure status.
- **Totals:** Documents issued, submitted, late, outstanding.
- **Drill-down:** `ZatcaIncident`, `EInvoice`, `ZatcaSubmission`.
- **Recipients:** Compliance Manager, Internal Auditor, E-Invoicing Administrator.
- **Reconciliation purpose:** Continuity evidence and proof that no document was lost during an
  outage.

### ZAT-RPT-009 — VAT reconciliation

- **Business question:** Does the e-invoice register agree with the VAT return output and input tax?
- **Grain:** One row per reconciliation class per tax period.
- **Parameters:** Legal entity, tax period, class, tolerance.
- **Columns:** Class, document count, net SAR, tax SAR, gross SAR, VAT return amount, difference,
  classification, explanation, approved by.
- **Totals:** Register and return totals with the total difference.
- **Drill-down:** `ZatcaReconciliation`, documents in the class, exception.
- **Recipients:** Compliance Manager, Tax Accountant, Internal Auditor.
- **Reconciliation purpose:** Sign-off before the VAT return is filed.

### ZAT-RPT-010 — ACR and ACP to e-invoice reconciliation

- **Business question:** Which posted accounting documents have no e-invoice, and which e-invoices have
  no posted document?
- **Grain:** One row per source document or e-invoice exception.
- **Parameters:** Legal entity, source module, date range, status, difference type.
- **Columns:** Source document, source number, source amount, e-invoice number, e-invoice amount,
  status, difference, classification, owner, age.
- **Totals:** Count and amount by difference type.
- **Drill-down:** ACR or ACP source view, `EInvoice`, exception.
- **Recipients:** ACR and ACP Supervisors, Compliance Manager.
- **Reconciliation purpose:** Completeness between the accounting and compliance populations.

### ZAT-RPT-011 — Document type and QR version compliance

- **Business question:** Is each document using the correct standard or simplified type, the correct
  five- or nine-tag QR, and the correct phase rules?
- **Grain:** One row per document.
- **Parameters:** Legal entity, phase, document type, buyer type, date range, mismatch type.
- **Columns:** Document, buyer type, buyer VAT presence, document type, transaction code, phase,
  QR tag count, QR length, stamp presence, mismatch, correction action.
- **Totals:** Count by phase and document type; count of mismatches.
- **Drill-down:** `EInvoice`, `EInvoiceQr`, `EInvoiceParty`.
- **Recipients:** Compliance Manager, E-Invoicing Administrator.
- **Reconciliation purpose:** Prevention of the most common structural error: the wrong invoice type
  or the wrong QR version.

### ZAT-RPT-012 — Manual portal submission evidence

- **Business question:** Which documents were submitted manually, under whose authority, and with what
  outcome?
- **Grain:** One row per manual submission.
- **Parameters:** Legal entity, date range, portal, actor, approval status.
- **Columns:** Document, submission type, portal, portal reference, submitted at, submitted by, first
  approver, second approver, outcome, evidence hash, verification status.
- **Totals:** Count by outcome and approver.
- **Drill-down:** `ZatcaSubmission` with `channel = MANUAL_PORTAL`, approval evidence, document.
- **Recipients:** Compliance Manager, Internal Auditor.
- **Reconciliation purpose:** Control evidence for a fallback that is otherwise unobservable.

### ZAT-RPT-013 — Credit and debit note linkage

- **Business question:** Is every correction linked to a valid original, and is any original corrected
  more than once without explanation?
- **Grain:** One row per credit or debit note.
- **Parameters:** Legal entity, date range, note type, original status, reason, amount band.
- **Columns:** Note number, note type, original number, original date, original status, reason, net,
  tax, gross, approval, original correction status, clearance or reporting status.
- **Totals:** Count and amount by note type and reason.
- **Drill-down:** Original `EInvoice`, note, approval, response.
- **Recipients:** ACR and ACP Supervisors, Compliance Manager.
- **Reconciliation purpose:** Correction integrity and prevention of invoice cancellation by deletion.

### ZAT-RPT-014 — Retention and legal hold

- **Business question:** Which records are eligible for disposition, which are on hold, and which are
  approaching their retention end date?
- **Grain:** One row per archive record.
- **Parameters:** Legal entity, record class, retention end date range, hold status, disposition
  status.
- **Columns:** Document, record class, archived at, retention end, legal hold, hold reason, hold
  authority, disposition status, integrity status, last checked.
- **Totals:** Count by class and disposition status.
- **Drill-down:** `EInvoiceArchive`, hold evidence, audit trail.
- **Recipients:** Compliance Manager, Internal Auditor, Records Custodian.
- **Reconciliation purpose:** Lawful retention and defensible disposition.

### ZAT-RPT-015 — Audit trail

- **Business question:** Who did what, when, to which document or credential, and why?
- **Grain:** One row per audit or status event.
- **Parameters:** Date range, actor, role, object type, object identifier, action, outcome.
- **Columns:** Occurred at, actor, role, action, object type, object, before summary, after summary,
  reason, correlation identifier, source.
- **Totals:** Count by actor and action.
- **Drill-down:** The object and its related evidence.
- **Recipients:** Internal Auditor, Compliance Manager.
- **Reconciliation purpose:** Investigation and control testing.

### ZAT-RPT-016 — Taxpayer obligation and readiness

- **Business question:** What is the taxpayer's phase and deadline, and is the taxpayer ready to
  integrate?
- **Grain:** One row per taxpayer and obligation.
- **Parameters:** Legal entity, phase, status, deadline range.
- **Columns:** Taxpayer, VAT number, phase, wave label, deadline, notice date, devices, active
  production CSIDs, compliance-check status, open critical exceptions, readiness verdict.
- **Totals:** Count by phase and readiness.
- **Drill-down:** `ZatcaObligation`, devices, CSIDs, exceptions.
- **Recipients:** Compliance Manager, CFO or finance leadership, Internal Auditor.
- **Reconciliation purpose:** Governance of the integration obligation without hard-coded deadlines.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The following capability pairs must not be held by the same actor for the same legal entity. The module
enforces the pair at the action, not merely at the menu.

| Capability A | Capability B | Why they conflict | Control |
|---|---|---|---|
| Request or administer a CSID, OTP, or certificate | Approve a manual portal submission or an override | The credential holder could bypass the platform and conceal it | Different actors; both recorded on the submission |
| Onboard or renew a device credential | Sign off the certificate or reconciliation evidence | Self-certification of a control failure | Compliance Manager signs off; Custodian only holds |
| Issue a credit or debit note above threshold | Approve that note | Concealment of a revenue or tax reduction | Independent approver; threshold in §9.2 |
| Activate a rule pack | Sign off the period reconciliation | A pack change could mask a validation failure | Different actors; activation and sign-off both audited |
| Perform the reconciliation | Waive a reconciliation break | Self-approval of an unexplained difference | Waiver by Compliance Manager, not the preparer |
| Maintain the taxpayer VAT number | Approve the change | A wrong VAT number invalidates every document | Dual control; old and new values evidenced |
| Submit manually through the portal | Give the second authorisation | Unsupervised manual override | Two distinct approvers, one of whom is the Compliance Manager |
| Access and retrieve the archive | Approve disposition | Premature destruction of evidence | Internal Auditor approval; disposition log |

An actor who holds a conflicting pair may still view data; the module blocks the conflicting action and
records the attempt with ZAT-E-023.

### 9.2 Approval Matrix

Thresholds are configuration (`ZAT-CFG-025` and related parameters); the table states the default
policy. Approval evidence includes the approver, role, time, decision, and reason.

| Action | Default threshold | Required approval | Evidence |
|---|---|---|---|
| Credit or debit note against an issued document | Gross > SAR 50,000.00 | Saudi Tax and Compliance Manager | Note, original reference, reason, approval |
| Manual portal submission | Any | E-Invoicing Administrator requests; Compliance Manager approves | Portal evidence, two approvals |
| CSID revocation for compromise or loss | Any | E-Invoicing Administrator requests; Compliance Manager approves | Reason, revocation reference, device quarantine |
| Rule-pack activation or rollback | Any | Compliance Manager and a second tax reviewer | Pack version, checksum, effective date |
| Exception waiver | Any | Compliance Manager; CRITICAL also notified to Internal Auditor | Rationale, expiry, affected documents |
| Reconciliation sign-off | Any | Compliance Manager | Run, difference schedule, return reference |
| Taxpayer VAT number or legal name change | Any | Compliance Manager and Master Data Steward | Old and new values, ZATCA evidence |
| Device retirement | Any | E-Invoicing Administrator and Compliance Manager | Chain closure, replacement device |
| Archive disposition | Any | Compliance Manager and Internal Auditor | Retention calculation, hold check, disposition log |

### 9.3 Audit Trail

- **Record:** every material action and refusal is written to `ZatcaAuditEntry`; status changes also
  write a `ZatcaStatusEvent`. The recorded actions are taxpayer profile changes, obligation
  changes, device registration and status, CSID onboarding, renewal, revocation, rule-pack activation,
  validation results, issuance, submission, response, sharing, manual fallback, exception waiver,
  archive retrieval, legal hold, reconciliation sign-off, and configuration change.
- **Content:** actor, role, time with offset, object type and identifier, action, before and after
  summary, reason, correlation identifier, and source.
- **Immutability:** entries are append-only. A correction is a new entry that references the prior one.
  No actor, including an administrator, may edit or delete an entry before its retention end date.
- **Read access:** Internal Auditor and Compliance Manager read all entries; other actors read the
  entries for documents they are entitled to see. Reading an archive record is itself audited.
- **Retention:** the audit trail is retained with the document archive for the same period and is
  subject to the same legal hold.
- **Evidence use:** the trail is the primary evidence for a ZATCA request, an internal audit, or a
  dispute about whether a document was cleared or reported before it was shared.

### 9.4 Reconciliation and Period Controls

- **Frequency:** each tax period before the VAT return is filed, and on demand after a material
  incident, a rule-pack change, or a device replacement.
- **Scope:** the register population by status class, ACR and ACP posted totals, and the VAT return
  output and input tax.
- **Tolerance:** zero by default. A non-zero tolerance requires Compliance Manager approval and is
  disclosed in the run; a tolerance never converts an unexplained difference into a reconciled one.
- **Break handling:** classify, assign an owner role and due date, open an exception, and block
  sign-off until the difference is explained or corrected. A rejected-but-taxable document is
  disclosed separately; it is not netted against a valid document.
- **Sign-off:** the Compliance Manager signs off the run; the VAT return is not filed from ZAT, but
  ZAT records the return reference supplied by the tax owner.
- **Reopen:** a late document or new evidence reopens the reconciliation as a new run that references
  the signed-off run; the earlier run is not edited.
- **Period control:** ZAT does not open, close, or reopen an accounting period. It reads the period
  context and never blocks an accounting close. A compliance period is the tax period used for
  reconciliation and retention.

### 9.5 Compliance and Retention

- **Jurisdiction:** the rules in this specification apply to the Kingdom of Saudi Arabia. Every rate,
  deadline, identifier format, QR version, and document requirement is effective-dated configuration
  with a review date; the default values reflect the sources in §13 and are not universal truths.
- **Records:** issued XML, the human-readable copy reference, QR payloads, hash and stamp evidence,
  submissions, responses, cleared content, incidents, exceptions, approvals, audit trail, and
  reconciliations.
- **Retention:** six years from the end of the tax period by default, or the longer period required by
  the applicable rule for the record class; legal hold suspends disposition. The retention calculation
  is ZAT-CALC-005.
- **Retrieval:** a ZATCA or audit request is served from the archive with a retrieval package and a
  recorded chain of custody. The package includes the exact signed XML, its hash, the QR, the stamp
  evidence, and the responses.
- **Immutability:** an issued document and its archive are never deleted, renumbered, re-dated, or
  replaced. A correction is a new note; the original remains.
- **Privacy:** taxpayer contact data, certificate subject data, and buyer identifiers are restricted to
  the actors who need them. Reports mask identifiers where the recipient does not need the full value;
  the archive retains the unmasked value as statutory evidence.
- **Legal review:** the retention period, the issuance window, the notification threshold, and the
  manual fallback permission are flagged for legal and tax review in §12.

## 10. Configuration Parameters

Configuration is business policy. Parameters are effective-dated, scoped as stated, and changed only
with the authority in §9.2. A change never rewrites an issued document, a validation result, or a
signed-off reconciliation. Defaults are starting points for a Saudi taxpayer and are reviewed on the
stated date.

| ID | Parameter | Type | Default | Allowed values / range | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| ZAT-CFG-001 | Default phase for a new taxpayer | enum | `PHASE_1` | `PHASE_1`, `PHASE_2` | Taxpayer | Sets the phase used before an obligation is recorded; the active obligation overrides it and enables signing, clearance, and reporting only in Phase 2 | From the obligation start date; a retroactive change is not permitted |
| ZAT-CFG-002 | Wave label and integration deadline | string(32) and date | Empty; must be entered from the ZATCA notice | Any label; a date not earlier than the notice | Taxpayer | Drives readiness, deadline monitoring, and `DUE`/`OVERDUE` status | From the notice date; no derived default |
| ZAT-CFG-003 | Submission environment | enum | `PRODUCTION` | `SANDBOX`, `SIMULATION`, `PRODUCTION` | Deployment | Selects the platform and the acceptable credential; the simulator is never production | Immediate; changing it requires re-onboarding evidence |
| ZAT-CFG-004 | Document-type rules | object | B2B requires buyer VAT; simplified B2B threshold disabled | Buyer VAT required yes/no; threshold 0.00–1,000,000.00 SAR or disabled | Taxpayer | Determines standard versus simplified and the export treatment | From the effective date; existing documents keep their type |
| ZAT-CFG-005 | Seller identifier scheme priority | list | `CRN, MOM, MLS, 700, SAG, OTH` | Any ordered subset of the listed schemes | Taxpayer | Chooses the additional seller identifier printed on documents | Immediate for new documents |
| ZAT-CFG-006 | Invoice number pattern and reset | string and enum | `{device}-INV-{seq:7}`, `NEVER` | Pattern containing `{seq}`; reset `NEVER` only | Device | Invoice reference number format; sequence never resets | At device activation; an existing device keeps its pattern |
| ZAT-CFG-007 | PIH seed | string(88) | `NWZlY2ViNjZmZmM4NmYzOGQ5NTI3ODZjNmQ2OTZjNzljMmRiYzIzOWRkNGU5MWI0NjcyOWQ3M2EyN2ZiNTdlOQ==` | The ZATCA seed or an approved replacement | Device chain | PIH of the first document of a device | At device activation; never changed mid-chain |
| ZAT-CFG-008 | Hash and signature profile | object | SHA-256, C14N11, ECDSA-SHA256, XAdES B-B | Values published in the active rule pack | Taxpayer, rule pack | Determines hash, stamp, and QR tags 6–9 | With rule-pack activation |
| ZAT-CFG-009 | QR tag set and size limit | object | 5 tags Phase 1, 9 tags Phase 2; 700 characters | 5 or 9 by phase; limit 700 | Phase | QR structure and printability | With the phase; not adjustable within a phase |
| ZAT-CFG-010 | Issue time representation | enum | `+03:00` | `+03:00` or `Z` | Taxpayer | Format of the issue timestamp and QR tag 3; must match the XML exactly | Immediate for new documents |
| ZAT-CFG-011 | Tax currency and exchange-rate source | object | `SAR`; rate from the document | `SAR`; `DOCUMENT` or `DAILY_APPROVED` | Legal entity | SAR tax amount and reconciliation conversion | From the effective date; a document keeps its rate |
| ZAT-CFG-012 | VAT rate table | table | 15% standard effective 2020-07-01; 0% for Z, E, O | Effective-dated rates and categories; 0–100% | Jurisdiction, legal entity | Tax determination when no external determination is used | From each effective date; review 2027-01-01 |
| ZAT-CFG-013 | Amount rounding | enum and integer | `HALF_UP`, 2 decimals | `HALF_UP`, `HALF_EVEN`, `DOWN`; 0–3 decimals by currency | Jurisdiction | Line and document rounding | Immediate for new calculations |
| ZAT-CFG-014 | Issuance window | object | `MONTH_15`, effective 2026-08-11 | `SAME_DAY`, `DAYS_AFTER_SUPPLY` (1–60), `MONTH_15`, `NONE` | Jurisdiction | Flags a document issued later than the permitted window | From the effective date; legal review ZAT-OQ-003 |
| ZAT-CFG-015 | Reporting window | integer hours | 24 | 24 for production; shorter only in test | Jurisdiction | `report_due_at` for simplified documents | With the phase; a statutory change requires a rule-pack update |
| ZAT-CFG-016 | Offline mode | object | Simplified generation enabled; standard sharing disabled | Booleans; standard sharing is always disabled offline | Deployment | What may be issued and shared without connectivity | Immediate; reviewed per incident |
| ZAT-CFG-017 | Incident notification threshold | integer hours | 24 | 1–72 | Legal entity | When a ZATCA incident notification is required | Immediate |
| ZAT-CFG-018 | Submission retry policy | object | 10 attempts; 1, 5, 15, 60 minutes; maximum age 72 hours | 1–20 attempts; backoff 1–120 minutes; age 1–168 hours | Deployment | Queue behaviour and when an exception is raised | Immediate for new submissions |
| ZAT-CFG-019 | Warning handling | object | Accept warnings; never resubmit an accepted document | Accept yes/no; resubmit always no | Taxpayer | Whether a warning blocks; it never permits resubmission | Immediate |
| ZAT-CFG-020 | Certificate renewal lead time | integer days | 60 | 7–180 | Taxpayer | When a CSID becomes `RENEWAL_DUE` | Immediate for the next check |
| ZAT-CFG-021 | Manual portal fallback | object | Disabled | Enabled only with a ZATCA instruction and dual approval | Taxpayer | Whether a manual submission may be recorded | From approval; expires with the instruction |
| ZAT-CFG-022 | Duplicate lookback | integer days | 365 | 30–1,095 | Legal entity | Window for duplicate detection by number and hash | Immediate for new drafts |
| ZAT-CFG-023 | Retention period | integer years by record class | 6 | 1–25, or the longer statutory period | Jurisdiction, record class | Retention end date and disposition eligibility | From the record's tax period end |
| ZAT-CFG-024 | Reconciliation tolerance | money | 0.00 SAR | 0.00–1,000.00 SAR | Legal entity | When a difference becomes a break | From the effective period; a signed-off run keeps its tolerance |
| ZAT-CFG-025 | Approval thresholds | table | Credit note 50,000.00 SAR; other approvals as §9.2 | Ascending amounts by role | Legal entity | Which actions need independent approval | From the effective date; existing documents keep their approval path |
| ZAT-CFG-026 | Exception aging | table | CRITICAL 4 h, HIGH 24 h, MEDIUM 3 days, LOW 7 days | 1 hour–30 days by severity | Legal entity | Due date and escalation of exceptions | Immediate for new exceptions |
| ZAT-CFG-027 | Obligation preparation window | integer days | 90 | 30–180 | Taxpayer | How early an integration obligation becomes `DUE` before its deadline, driving readiness tasks | Immediate for the next readiness check |

## 11. Edge Cases and Error Handling

| Case | Detection | Handling |
|---|---|---|
| Document issued at 23:59:59 local time | Issue timestamp and UTC comparison | The QR tag 3 and XML time keep the local representation; the 24-hour window is computed in UTC from the same instant. |
| Leap day issue or retention date | Calendar arithmetic | Issue is allowed; retention clamps 29 February to 28 February in a non-leap target year (ZAT-CALC-005). |
| Arabic seller name over 255 bytes | TLV byte length | The QR cannot encode the value in one tag; the document is rejected with ZAT-E-008, and the seller name is shortened only through the taxpayer profile, never truncated silently. |
| QR payload over 700 characters | Base64 length check | Rejected with ZAT-E-008; the cause is usually an over-long seller name or an unexpected binary value, not a reason to drop tag 9. |
| Nominal supply with zero consideration | Zero unit price with the nominal flag | Allowed with the nominal flag, zero net, and zero tax; without the flag, a zero price is rejected. |
| Credit note with a negative line amount | Sign check | Rejected with ZAT-E-010; a credit note carries positive amounts and the credit-note type. |
| Line allowance greater than the gross amount | Arithmetic check | Rejected with ZAT-E-010; the line cannot have a negative net. |
| Exempt supply without an exemption reason | Category `E` or `O` check | Rejected with ZAT-E-011. |
| Mixed standard, zero-rated, and exempt lines | Tax breakdown grouping | One breakdown per category and rate; the document total is the sum of the breakdowns. |
| Foreign-currency invoice with rounding difference | SAR tax comparison | The SAR amount is rounded once per breakdown; a difference beyond the line tolerance is rejected, not absorbed. |
| Buyer claims VAT registration but the number is invalid | Identifier check | Rejected with ZAT-E-007; the buyer must be corrected or treated as a non-registered buyer with an additional identifier. |
| Export invoice with a buyer VAT number | Flag and party check | Rejected with ZAT-E-007; the export flag requires no buyer VAT number. |
| Standard invoice without a supply date | Content check | Rejected with ZAT-E-008. |
| Duplicate submission of an accepted document | Idempotency key | The original outcome is returned; no second response is created; the attempt is audited. |
| Standard invoice rejected after ACR posted it | Response handling | The ACR journal is not reversed; the document is reissued after correction, and a credit note is used if the sale is cancelled. |
| Simplified invoice rejected after the customer left | Response handling | A new document is issued with the original transaction date and a new timestamp, UUID, ICV, and hash; the original remains `NotReported`. |
| Platform reports `CLEARANCE_DISABLED` | Platform outcome | The standard document is routed to reporting; no clearance stamp or ZATCA QR is invented; the fallback is marked. |
| Certificate expires while a submission is queued | Certificate monitor | New submissions are blocked and the device is quarantined; documents already issued remain valid evidence; renewal is completed before resumption. |
| Device is lost, stolen, or replaced | Device lifecycle | The CSID is revoked, the device is quarantined, and a replacement device starts a new chain at ICV 1; the old chain is closed and never merged. |
| Manual portal submission creates a gap in the API chain | Chain reconciliation | The manual document's ICV and hash are recorded; if it was issued outside ZAT, the gap is investigated and reported as a chain exception, not hidden. |
| Platform outage longer than 24 hours | Incident and lateness checks | Simplified documents are queued and reported late; the incident is notified; the lateness is disclosed; the VAT population is unchanged. |
| Device clock is ahead of or behind the platform | Issue time check | A future-dated document is rejected; a past-dated document outside the issuance window is flagged; the device clock is corrected before further issue. |
| Rule pack changes mid-period | Effective-date check | New documents use the new pack; earlier documents keep their validation result; the reconciliation discloses the change. |
| Wave or deadline is re-issued by ZATCA | Obligation change | The new obligation is recorded with the new notice; the prior obligation is closed, not overwritten; readiness is reassessed. |
| Deregistration with documents still queued | Status change | Issuance stops; queued documents are submitted if the credential remains valid, otherwise they are recorded as unresolved; the archive is retained. |
| Legal hold during disposition | Hold check | Disposition is blocked with ZAT-E-025; the hold authority and date are recorded; the retention date is unchanged. |
| Archive content no longer matches its hash | Integrity check | The archive is marked `FAILED`, a CRITICAL exception is opened, and the record is preserved for investigation; no re-creation replaces it. |
| VAT group joins or leaves | Group change | New documents use the group or member VAT number effective on the issue date; existing documents are not re-labelled; devices may need re-onboarding under the new registration. |
| Supplier XML is missing or unreadable | ACP intake | The purchase record is `UNVERIFIED`; ACP is informed; the invoice remains payable under ACP's own policy and the input-tax reconciliation discloses the gap. |
| Simplified education or healthcare supply to a citizen | Buyer name rule | The buyer name and the national identifier are required where the exemption reason requires them; otherwise the document is rejected with ZAT-E-008. |
| Credit note covering several original invoices | Billing reference check | Multiple references are allowed; at least one is required; the credit note's tax is allocated by line, not by an average rate. |
| Summary invoice for a period crossing a tax period | Date check | The summary document is issued in the period in which it is generated; the underlying supplies are disclosed in the reconciliation, not back-dated. |
| Retention period is lengthened | Policy change | The new period applies to records whose retention end date has not passed; signed-off runs keep their evidence; disposition is re-evaluated. |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

- **ZAT-AS-001:** ACR and ACP can supply the document content and buyer or supplier snapshots described
  in §2.2, or an authorised manual extract can.
- **ZAT-AS-002:** The taxpayer is a Saudi VAT-registered person; the default standard rate is 15 per
  cent, effective-dated and configurable, not a universal constant.
- **ZAT-AS-003:** The ZATCA Fatoora platform provides the onboarding, compliance-check, clearance, and
  reporting operations described in §7.3; a change in those operations requires a rule-pack and
  interface review, not a silent adaptation.
- **ZAT-AS-004:** Saudi Arabia observes UTC+03:00 without daylight saving; timestamps still carry an
  offset and are compared in UTC.
- **ZAT-AS-005:** Documents are produced in Arabic with optional English; the taxpayer has the Arabic
  content available for every field visible on the human-readable document.
- **ZAT-AS-006:** One production environment exists per taxpayer; sandbox and simulation are separate
  and cannot issue production documents.
- **ZAT-AS-007:** The taxpayer's legal and tax advisers confirm the jurisdiction-specific defaults in
  §10 before go-live; the defaults are not legal advice.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| ZAT-OQ-001 | Must a standard invoice carry the taxpayer's XAdES stamp in addition to ZATCA's clearance stamp, or is ZATCA's stamp the only one required on the cleared document? | If the taxpayer stamp is required, every standard document needs a production CSID at issuance; if not, the stamp can be limited to simplified documents. | Obtain written confirmation from ZATCA or tax counsel; keep the current behaviour (taxpayer stamp on all Phase 2 documents) as the conservative default. |
| ZAT-OQ-002 | Is tag 9 (the certificate signature) required on standard documents, or only on simplified documents, and is it the certificate's signature or a signature over the stamp? | Changes the QR tag count and the standard-document QR source. | Confirm against the current Security Features Implementation Standard; keep nine tags for both until confirmed, and record any document-type exception in the rule pack. |
| ZAT-OQ-003 | Does the amended issuance window (full invoice no later than the fifteenth day of the month following the supply, effective 11 August 2026) apply to all supplies, and how should the module treat a late-issued but otherwise valid document? | Affects `ZAT-CFG-014` and the late-issuance exception. | Legal review of the VAT Implementing Regulations; configure the window per legal advice and disclose the effective date. |
| ZAT-OQ-004 | Will self-billed or third-party invoicing be required for this taxpayer in a later release? | Currently rejected with ZAT-E-009; a future release would need buyer-side issuance, a different transaction code, and different evidence. | Confirm the business model; if required, raise a change request with a new interface and document-type analysis. |
| ZAT-OQ-005 | May the taxpayer issue simplified invoices to VAT-registered buyers below a value threshold, and at what threshold? | Changes document-type determination and the buyer's input-tax evidence. | Obtain a tax determination; keep the simplified B2B threshold disabled by default. |
| ZAT-OQ-006 | Which operations, if any, may be performed through a manual ZATCA portal when the API is unavailable: onboarding, clearance, reporting, or only viewing? | Defines the permitted manual fallback and its evidence. | Confirm with ZATCA; keep manual fallback disabled until an instruction is recorded. |
| ZAT-OQ-007 | Is the retention period six years for every record class, or are there longer periods (for example, real-estate records)? | Changes `ZAT-CFG-023` and the disposition schedule. | Legal review of the VAT record-keeping rules; configure by record class. |
| ZAT-OQ-008 | When a taxpayer moves from Phase 1 to Phase 2, or replaces a device, should the first Phase 2 document continue a chain or start a new one? | Affects the first PIH and ICV and any ZATCA investigation of a sequence gap. | Confirm the expected cutover with ZATCA; record the device chain start and the cutover evidence; never merge chains. |
| ZAT-OQ-009 | For a VAT group, should the seller VAT number on documents be the group number, the member number, or both in different fields? | Changes the seller party snapshot and the certificate organization identifier. | Confirm with the group lead and ZATCA; the current default uses the group number for group-registered supplies. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources are official ZATCA publications or pages, accessed on 2026-12-07. PDF documents were read
through a text rendering of the published file; where the Arabic and English versions differ, the
Arabic version of the resolution prevails. No source code, repository, database schema, or vendor
internal document was used.

| ID | Source | Publisher | URL | What it informed |
|---|---|---|---|---|
| S1 | E-Invoice specifications (developer page) | ZATCA | https://zatca.gov.sa/en/E-Invoicing/SystemsDevelopers/Pages/E-Invoice-specifications.aspx | The official document set: XML implementation standard, data dictionary, security features, SDK, and API documentation. |
| S2 | Electronic Invoice XML Implementation Standard, version 1.2, 19 May 2023 | ZATCA | https://zatca.gov.sa/ar/E-Invoicing/SystemsDevelopers/Documents/20230519_ZATCA_Electronic_Invoice_XML_Implementation_Standard_%20vF.pdf | Invoice types 388/381/383; the `NNPNESB` transaction code; seller and buyer VAT format; address and supply-date rules; credit-note reference and reason; the hash-stripping method and the first PIH seed; QR requirement; decimal limits. |
| S3 | E-invoicing Detailed Technical Guidelines, version 2, November 2022 | ZATCA | https://zatca.gov.sa/en/E-Invoicing/Introduction/Guidelines/Documents/E-invoicing-Detailed-Technical-Guideline.pdf | Phase dates; onboarding, OTP validity, compliance and production CSIDs; clearance and reporting; 24-hour reporting; warning and rejection behaviour; resubmission and PIH expectations; TLV QR construction and examples; Arabic requirement; the 303 clearance-disabled behaviour. |
| S4 | Controls, Requirements, Technical Specifications and Procedural Rules for Implementing the Provisions of the E-Invoicing Regulation, 19 May 2023 | ZATCA | https://zatca.gov.sa/en/E-Invoicing/Introduction/LawsAndRegulations/Documents/20230519_E-Invoicing%20Implementation%20Resolution%20English.pdf | Phase 1 from 4 December 2021 and Phase 2 from 1 January 2023; clearance before sharing; reporting within 24 hours; XML or PDF/A-3; cryptographic stamp; tamper-resistant counter and hash chain; record keeping; incident notification and catch-up; CSID custody. |
| S5 | Roll-out phases | ZATCA | https://zatca.gov.sa/en/E-Invoicing/Introduction/Pages/Roll-out-phases.aspx | Wave-based integration and the phase model. |
| S6 | Criteria set for taxpayers in Wave 24 of E-invoicing, 26 September 2025 | ZATCA | https://zatca.gov.sa/en/Pages/news-1426.aspx | The Wave 24 deadline of 30 June 2026 used only as historical context; the six-month notice practice and the wave criterion. |

**Verification note.** S1, S5, and S6 are dynamic pages that returned their published navigation
shell; their existence, titles, and role were confirmed, and S6's wave criterion and deadline are
taken from its published summary. The technical content in this specification is drawn from S2, S3,
and S4. The Wave 24 date in S6 is treated as an example of configured data, not as a rule:
this specification never derives a deadline from a wave number. The Arabic version of S4 prevails over
the English translation.

### 13.2 Derivation Notes

Statements marked **S** are sourced from the publications above. Statements marked **D** are the
project's own business analysis and carry no third-party claim.

| Statement | Type | Basis |
|---|---|---|
| Phase 1 (Generation) applies from 4 December 2021 and Phase 2 (Integration) from 1 January 2023, in waves. | S | S3, S4, S5 |
| Target groups are notified at least six months before integration. | S | S4 |
| Standard documents are cleared before sharing; simplified documents are reported within 24 hours. | S | S4 |
| Electronic invoices are generated in XML or PDF/A-3 with embedded XML; integration submissions are XML. | S | S4 |
| The invoice solution must have a tamper-resistant counter that cannot be reset and a hash chain embedded in the next document. | S | S4 |
| The invoice type code is 388, 381, or 383; the transaction code is `NNPNESB`. | S | S2 |
| Seller and buyer VAT numbers are 15 digits beginning and ending with 3. | S | S2 |
| Standard documents require the buyer address and a supply date; simplified documents do not require the buyer address. | S | S2 |
| Export documents have no buyer VAT number. | S | S2 |
| Credit and debit notes reference the original and state the reason. | S | S2, S4 |
| The invoice hash removes the UBL extensions, the QR reference, and the signature, then canonicalises and hashes with SHA-256. | S | S2 |
| The first PIH is the 88-character base64 seed representing the hexadecimal SHA-256 of the character 0. | S | S2 |
| The QR is TLV with a one-byte tag, a one-byte UTF-8 byte length, and the value, base64-encoded. | S | S3 |
| Phase 2 QR carries nine tags: seller, VAT number, timestamp, total, VAT total, hash, signature, public key, certificate signature. | S | S2, S3 |
| Arabic is mandatory for the human-readable fields; English may be added. | S | S3 |
| An accepted-with-warnings document is not resubmitted. | S | S3 |
| A rejected document keeps its hash and ICV; a resubmission is a new document with the PIH of the immediately preceding document. | S | S3 |
| When clearance is disabled, standard documents are submitted through reporting and no ZATCA stamp or QR is returned. | S | S3 |
| Records are kept for the VAT retention period referenced by Article 66 of the VAT Implementing Regulations; the six-year default is a local configuration. | S/D | S4 (Article 66 reference); six-year default is policy in ZAT-CFG-023 |
| The 15 per cent standard VAT rate and its 2020-07-01 effective date are configured defaults from the published Saudi VAT rate, to be confirmed by the tax owner. | D | Configuration default; not derived from the e-invoicing sources |
| The phase, wave, deadline, and readiness model is a local obligation object, not a derived rule. | D | Business analysis of the integration process |
| Device, CSID, certificate, submission, exception, incident, archive, and reconciliation lifecycles are local designs. | D | Business analysis |
| The 700-character QR cap, the 255-byte tag cap, and the duplicate and tolerance checks are local controls derived from the encoding and validation rules. | D | Encoding arithmetic and control design |
| Segregation of duties, approval thresholds, exception aging, and reconciliation sign-off are local governance design. | D | Control design; not prescribed by ZATCA |
| The manual portal fallback is controlled by dual approval and is disabled by default. | D | Risk analysis; permission must come from ZATCA |
| The retention default of six years, the issuance window, and the notification threshold are configurable and flagged for legal review. | D | Policy parameterisation; see ZAT-OQ-003 and ZAT-OQ-007 |
| The taxpayer stamp is applied to every Phase 2 document, and ZATCA's stamp is added to cleared standard documents. | D | Conservative interpretation; see ZAT-OQ-001 |
| Tag 9 is treated as the certificate signature and required on both document types until confirmed otherwise. | D | Conservative interpretation; see ZAT-OQ-002 |

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| ZAT-FR-001 | Maintain the ZATCA taxpayer profile | Must | 3.1 |
| ZAT-FR-002 | Record the integration phase, wave, and deadline | Must | 3.1 |
| ZAT-FR-003 | Manage VAT group membership | Could | 3.1 |
| ZAT-FR-004 | Activate and roll back ZATCA rule packs | Should | 3.1 |
| ZAT-FR-005 | Handle deregistration and suspension | Should | 3.1 |
| ZAT-FR-006 | Register an EGS device | Must | 3.2 |
| ZAT-FR-007 | Onboard a device and obtain its CSIDs | Must | 3.2 |
| ZAT-FR-008 | Enforce CSID environment and single active stamp | Must | 3.2 |
| ZAT-FR-009 | Renew a CSID before expiry | Must | 3.2 |
| ZAT-FR-010 | Revoke a CSID and control certificate custody | Should | 3.2 |
| ZAT-FR-011 | Accept ACR and ACP document data | Must | 3.3 |
| ZAT-FR-012 | Determine the document type and subtype | Must | 3.3 |
| ZAT-FR-013 | Assign the invoice type and transaction code | Must | 3.3 |
| ZAT-FR-014 | Snapshot parties and validate identifiers | Must | 3.3 |
| ZAT-FR-015 | Capture lines, allowances, charges, and tax data | Must | 3.3 |
| ZAT-FR-016 | Enforce Arabic and human-readable content | Should | 3.3 |
| ZAT-FR-017 | Calculate line and document tax amounts | Must | 3.4 |
| ZAT-FR-018 | Validate a document against the active rule pack | Must | 3.4 |
| ZAT-FR-019 | Apply error and warning severity | Must | 3.4 |
| ZAT-FR-020 | Detect duplicate documents and identifiers | Must | 3.4 |
| ZAT-FR-021 | Allocate the UUID, invoice number, and ICV | Must | 3.5 |
| ZAT-FR-022 | Compute the invoice hash and previous invoice hash | Must | 3.5 |
| ZAT-FR-023 | Apply the XAdES B-B cryptographic stamp | Must | 3.5 |
| ZAT-FR-024 | Generate Phase 1 and Phase 2 QR codes | Must | 3.5 |
| ZAT-FR-025 | Protect chain continuity and stop issuance on a break | Must | 3.5 |
| ZAT-FR-026 | Produce the UBL 2.1 KSA XML | Must | 3.6 |
| ZAT-FR-027 | Produce PDF/A-3 with embedded XML | Should | 3.6 |
| ZAT-FR-028 | Control sharing of issued documents | Must | 3.6 |
| ZAT-FR-029 | Submit standard documents for clearance | Must | 3.7 |
| ZAT-FR-030 | Report simplified documents within 24 hours | Must | 3.7 |
| ZAT-FR-031 | Queue and retry submissions | Must | 3.7 |
| ZAT-FR-032 | Process warnings without resubmission | Should | 3.7 |
| ZAT-FR-033 | Remediate rejected and not-reported documents | Must | 3.7 |
| ZAT-FR-034 | Operate offline and recover continuity | Must | 3.7 |
| ZAT-FR-035 | Record manual portal submissions and notify incidents | Should | 3.7 |
| ZAT-FR-036 | Correct issued documents with credit and debit notes | Must | 3.8 |
| ZAT-FR-037 | Reissue after rejection without reusing identifiers | Must | 3.8 |
| ZAT-FR-038 | Archive the issued document and response evidence | Must | 3.9 |
| ZAT-FR-039 | Apply retention, legal hold, and retrieval | Must | 3.9 |
| ZAT-FR-040 | Reconcile the e-invoice register to ACR, ACP, and VAT | Must | 3.9 |
| ZAT-FR-041 | Monitor compliance health and raise exceptions | Must | 3.9 |
| ZAT-FR-042 | Enforce segregation of duties and approvals | Must | 3.9 |
| ZAT-FR-043 | Maintain the e-invoicing audit trail | Must | 3.9 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Accounts Payable Specialist (ACP Specialist) | The ACP role that records supplier invoices and requests validation of received e-invoices. |
| Accounts Receivable Specialist (ACR Specialist) | The ACR role that issues sales invoices and credit notes and requests their electronic issuance. |
| Archive record | The immutable copy of an issued document and its evidence, with a content hash and a retention end date. |
| B2B / B2G | Business-to-business and business-to-government supplies, normally cleared standard documents. |
| B2C | Business-to-consumer supplies, normally reported simplified documents. |
| Chain head | The invoice hash of the most recently generated document of a device; the PIH of the next document. |
| Clearance | ZATCA's verification of a standard document before sharing, followed by its stamp on the accepted document. |
| Compliance CSID | The credential used only for compliance checks; never for production clearance or reporting. |
| Compliance Manager | Shorthand for the Saudi Tax and Compliance Manager, the role that owns the taxpayer profile and approves controlled actions. |
| Compliance period | The tax period used for reconciliation, retention, and sign-off in ZAT. |
| Correction note | A credit note or debit note that changes the effect of an issued invoice without editing it. |
| Cryptographic stamp | The XAdES B-B signature that proves the origin and integrity of a Phase 2 document. |
| CSID | Cryptographic Stamp Identifier; the certificate that identifies an EGS device to ZATCA. |
| EGS device | A unit of the e-invoicing solution with one sequence, one counter, one chain, and one active production CSID. |
| E-invoice | A structured electronic tax invoice, simplified tax invoice, credit note, or debit note. |
| Export invoice | A standard invoice for a supply to a buyer outside the Kingdom, carrying the export flag and no buyer VAT number; the zero-rating decision remains with the tax owner. |
| Fatoora | ZATCA's central e-invoicing platform. |
| ICV | Invoice counter value; the per-device, tamper-resistant, never-reused sequence number recorded on the document. |
| Integration deadline | The date by which an integrated taxpayer must be able to clear and report; recorded from a ZATCA notice. |
| Invoice hash | The base64 SHA-256 of the canonical XML after removing the UBL extensions, QR reference, and signature. |
| Invoice reference number | The human-readable sequential number from the device's numbering pattern. |
| Legal hold | A directive that suspends disposition of records relevant to an investigation or dispute. |
| Manual portal fallback | A dual-approved, evidenced submission through a ZATCA portal where the API is unavailable and ZATCA permits it. |
| Nominal supply | A supply without consideration that is still treated as taxable and flagged accordingly. |
| PDF/A-3 | The archival PDF format in which the XML is embedded for the human-readable copy. |
| Phase 1 | Generation: structured documents, QR, and record keeping, effective from 4 December 2021. |
| Phase 2 | Integration: signing, clearance, reporting, and the hash and counter chain, effective from 1 January 2023 in waves. |
| PIH | Previous invoice hash; the hash of the immediately preceding document in the same chain. |
| Production CSID | The credential used to stamp and submit production documents. |
| QR payload | The base64 TLV string printed on the human-readable document. |
| Quarantine | The device state that blocks issuance after a chain, counter, or credential failure. |
| Rule pack | An effective-dated set of schema, rules, and code lists used to validate documents. |
| Standard document | A standard tax invoice, credit note, or debit note for a VAT-registered or government buyer. |
| Simplified document | A simplified tax invoice, credit note, or debit note for a consumer buyer. |
| Simplified tax invoice | The reduced-content invoice permitted for consumer supplies, carrying a QR and, in Phase 2, reported within 24 hours. |
| Summary invoice | An invoice issued for supplies made over a period under an approved summary arrangement, carrying the summary flag in the transaction code. |
| Tax invoice | The full-format invoice required for standard business-to-business and business-to-government supplies. |
| Supply date | The date the supply took place, where it differs from the issue date. |
| Tax currency | The currency of the tax amount for ZATCA purposes; SAR in this specification. |
| TLV | Tag-Length-Value encoding with a one-byte tag and a one-byte UTF-8 byte length. |
| Transaction code | The seven-position `NNPNESB` attribute that carries the invoice subtype and special flags. |
| UBL 2.1 KSA profile | The Saudi profile of the OASIS Universal Business Language invoice and note schemas. |
| UUID | The 128-bit universally unique identifier of a document. |
| VAT group | A group of VAT-registered persons treated as one taxable person for VAT purposes. |
| XAdES B-B | The baseline XML advanced electronic signature profile used for the stamp. |

---

## Appendix C. Standalone Build Checklist

A team building ZAT from this specification alone must be able to complete the following without
another module specification, an external dictionary, or any file outside this document.

**Local definitions and data**

- [ ] Own the 22 entities in §2.1 with their fields, types, invariants, and lifecycles.
- [ ] Implement the 8 external entity views in §2.2 with the stated owners, freshness, and fallbacks.
- [ ] Implement the 11 state machines in §2.4, including terminal states, quarantine, reversal, and
      retention paths.
- [ ] Implement the 20 invariants in §2.5 and verify them at the stated points.
- [ ] Implement the 42 business rules in §4.1 and the 26 errors in §4.4 with the stated classes.

**Local interfaces and stubs**

- [ ] Implement the required inbound `EXT-ZAT-ACR-01` and `EXT-ZAT-ACP-01` with the local ACR and ACP
      stubs, including replay, malformed data, and unavailable modes.
- [ ] Implement the optional `EXT-ZAT-VAT-01` and `EXT-ZAT-MDM-01` with local tables and a degraded
      mode.
- [ ] Implement the required external `EXT-ZAT-FATOORA-01` contract with the deterministic ZATCA
      simulator: accepted, accepted with warnings, rejected, clearance disabled, authentication
      failure, transport timeout, and duplicate response.
- [ ] Implement the provided `EXT-ZAT-ACR-02`, `EXT-ZAT-ACP-02`, and `EXT-ZAT-VAT-02`.
- [ ] Implement the 10 published events in §7.4 and the 6 consumed events in §7.5 with idempotency,
      duplicate, out-of-order, and unknown-event behaviour.
- [ ] Confirm that no journal is emitted and that the posting table in §7.6 names ACR and ACP as the
      posting owners.

**Rules, calculations, and algorithms**

- [ ] Implement ZAT-CALC-001 to ZAT-CALC-007 with the stated rounding, sign, and edge-case rules.
- [ ] Reproduce the worked examples: 11,875.00 + 1,200.00 taxable, 1,961.25 VAT, 17,036.25 gross;
      1,350.00 SAR VAT on a USD invoice at 3.7500.
- [ ] Implement ZAT-ALG-001 to ZAT-ALG-011, including the `NNPNESB` code table, the hash stripping
      method, the seed PIH, the atomic counter, the TLV byte lengths, the 24-hour window, the rejection
      reissue, and the reconciliation classes.
- [ ] Reproduce the five-tag QR example: 81 TLV bytes, 108 base64 characters, tag 1 length `0x15`.
- [ ] Reproduce the nine-tag example: 449 TLV bytes, 600 base64 characters, within the 700 limit.

**Reports, controls, and configuration**

- [ ] Implement the 16 reports in §8 with grain, parameters, columns, totals, and drill-down.
- [ ] Implement the segregation pairs in §9.1 and the approval matrix in §9.2 within the module.
- [ ] Implement the audit trail in §9.3, the reconciliation and period controls in §9.4, and the
      retention rules in §9.5.
- [ ] Implement the 27 configuration parameters in §10 with effective dates and no hard-coded wave,
      deadline, rate, or retention period.

**Acceptance**

- [ ] Run CT-01 to CT-22 in §7.8 and retain the evidence.
- [ ] Demonstrate a Phase 1 document with a five-tag QR and no submission.
- [ ] Demonstrate a standard Phase 2 document blocked from sharing until clearance.
- [ ] Demonstrate a simplified Phase 2 document reported within 24 hours and a late report with an
      exception.
- [ ] Demonstrate a rejection, a reissue with a new ICV and the correct PIH, and an unchanged rejected
      record.
- [ ] Demonstrate an offline backlog, recovery in issue order, and no ICV gap.
- [ ] Demonstrate a reconciliation with one explained rejected-but-taxable difference and one
      unexplained break that blocks sign-off.
- [ ] Confirm that the document contains no normative reference to another specification or to
      any external guidance file.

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

**Global data in this module:** ZATCA schema, QR, and validation specifications are global; taxpayers, CSIDs, devices, e-invoices, and submissions are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| EInvoice | `(tenant_id, legal_entity_id, device_id, icv); also (tenant_id, uuid)` |
| ZatcaCsid | `(tenant_id, taxpayer_id, environment, csid_id)` |
| ClearanceRequest | `(tenant_id, e_invoice_id, request_id)` |
| InvoiceCounter | `(tenant_id, device_id)` |
| ZatcaTaxpayer | `(tenant_id, legal_entity_id, vat_number)` |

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

