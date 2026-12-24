---
module_id: UEI
module_name: UAE E-Invoicing Compliance
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [ACR, ACP, "external ASP"]
  optional: [VAT, "master data"]
provides_to: [ACR, ACP, VAT]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# UAE E-Invoicing Compliance — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial specification: scope and exclusion determination, taxpayer and ASP onboarding, PINT AE data and validation, five-corner exchange and FTA reporting, corrections, retention, reconciliation, controls, and reporting. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the UAE E-Invoicing Compliance (UEI)
module. UEI is a compliance capability, not an invoicing engine. It receives issued sales invoices
and credit notes from Accounts Receivable (ACR), and received purchase invoices and credit notes
from Accounts Payable (ACP), decides whether each document is within the UAE Electronic Invoicing
System, validates and represents it in the Peppol PINT AE format, submits it to the taxpayer's
Accredited Service Provider (ASP), records delivery, acceptance and Federal Tax Authority (FTA)
reporting outcomes, manages corrections and exceptions, retains evidence, and reconciles the
e-invoice population to ACR, ACP and the VAT return.

The module is the system of record for the **e-invoice compliance record**: the structured PINT AE
document as issued, its validation results, its exchange and reporting status, its correction
references, its retention schedule, and the evidence that the taxpayer met its e-invoicing
obligations. It does not own the commercial invoice, the tax determination, the receivable, the
payable, or the ledger. It never posts a journal entry.

The UAE framework is a decentralised five-corner model. The supplier (Corner 1) sends structured
invoice data to its ASP (Corner 2); the supplier's ASP validates and transmits the PINT AE XML to
the buyer's ASP (Corner 3) and reports tax data to the FTA (Corner 5); the buyer's ASP delivers the
document to the buyer (Corner 4) and also reports tax data to the FTA. Each taxpayer appoints one
ASP for both sending and receiving. UEI is the taxpayer-side control point over that chain: it
prepares and validates the data, invokes the ASP, interprets confirmations, and proves what
happened.

The module is jurisdiction-specific. All dates, thresholds, document rules, retention periods and
exclusion windows in this specification are UAE rules with an explicit effective date, expressed as
configuration. They are not universal truths and must be reviewed when the Ministry of Finance
(MoF) amends the framework.

### 1.2 Business Outcomes

| ID | Outcome | Measure of success |
|---|---|---|
| BO-01 | Every in-scope B2B, B2G, G2B and G2G transaction is issued and transmitted as a PINT AE electronic invoice or credit note through the appointed ASP inside the statutory deadline. | No in-scope document remains untransmitted beyond its deadline without an approved exception. |
| BO-02 | No electronic invoice is transmitted with a missing mandatory field, an invalid taxpayer or participant identifier, or tax arithmetic that does not balance. | Zero rejected submissions attributable to a field, identifier or arithmetic defect that UEI could have detected before transmission. |
| BO-03 | Every transmitted document has an auditable exchange status and an FTA reporting status, and every rejection is remediated. | Every rejected document is linked to an open exception and a remediation action until closed. |
| BO-04 | Corrections are made by referenced credit notes; an issued electronic invoice is never edited or deleted. | No issued document has a changed payload; every reduction is supported by a credit note referencing its original. |
| BO-05 | The e-invoice register reconciles to ACR, ACP and the VAT return for every tax period. | Unexplained differences are zero at register sign-off; explained differences carry an approved reason. |
| BO-06 | E-invoice data and associated evidence are retained for the statutory period, remain readable, and can be produced to the FTA on request. | Every retention record has a calculable end date; no record is disposed of before its end date or while under legal hold. |

### 1.3 In Scope

1. **Scope and exclusion determination** for each candidate document: B2B, B2G, G2B and G2G
   business transactions in scope; B2C, C2B, C2G and C2C out of scope; sovereign, airline,
   financial-services and other ministerial exclusions; the temporary 24-month exclusion for
   transactions between members of the same tax group from 1 January 2027; voluntary and phased
   mandatory implementation.
2. **Taxpayer and ASP onboarding**: the taxpayer profile (legal entity, TIN, TRN, VAT and Corporate
   Tax registration status, revenue band, accounting period, phase and go-live date), the one-ASP
   rule for sending and receiving, test and production onboarding, ASP accreditation evidence,
   appointment evidence, and the participant identifier based on scheme `0235` and the 10-digit TIN.
3. **Document categories and type codes**: electronic tax invoice (`380`), electronic tax credit
   note (`381`), self-billed tax invoice (`389`), self-billed tax credit note (`261`), commercial
   electronic invoice (`480`) and commercial electronic credit note (`81`); the absence of a PINT
   AE debit-note document type; the rule that provisional invoices are not a category.
4. **PINT AE data**: the 51 mandatory fields of an electronic tax invoice and the 49 mandatory
   fields of a commercial electronic invoice, grouped as invoice details, seller details, buyer
   details, document totals, tax breakdown and invoice line; party snapshots; line amounts; tax
   categories and rates; allowances and charges; payment terms; preceding-invoice references;
   scenario flags; UUID; and the specification identifier.
5. **Validation before transmission**: mandatory fields, field formats, TRN/TIN and participant
   identifiers, arithmetic and rounding, duplicate invoice numbers and UUIDs, dates and statutory
   deadlines, document relationships, self-billing conditions, and buyer readiness.
6. **Five-corner exchange**: submission to the supplier's ASP, ASP validation and conversion,
   transmission to the buyer's ASP, delivery to the buyer, electronic confirmations, correlation of
   requests and responses, status determination, and handling of timeouts.
7. **FTA reporting**: recording that tax data was reported by the supplier's ASP and by the buyer's
   ASP, the FTA confirmation reference, reporting failures, and the reconciliation of reported
   status to the register.
8. **Inbound e-invoices**: receipt of purchase invoices and credit notes through the ASP for
   documents where the taxpayer is the buyer, validation of the received document, delivery to ACP,
   and recording of the buyer-side confirmation.
9. **Corrections and remediation**: credit notes against an original document, full and partial
   corrections, reason codes, rejected-invoice remediation, buyer disputes, cancellation before
   transmission, and the prohibition on editing an issued document.
10. **Master data used for e-invoicing**: the taxpayer profile, ASP profile, participant
    identities, buyer e-invoicing readiness, self-billing agreements, tax-group membership, and
    effective-dated party snapshots.
11. **Reconciliation**: the e-invoice register against ACR sales documents, ACP purchase documents,
    the VAT return, and ASP/FTA status.
12. **Retention and evidence**: retention-period calculation, the additional four-year extension
    for audits and disputes, the one-year extension for a voluntary disclosure in the fifth year,
    legal hold, disposal approval, and production of records to the FTA.
13. **Controls, audit and reporting**: segregation of duties, approval of credit notes and manual
    overrides, immutable status events, the register close, and the operational reports listed in
    §8.
14. **Configuration** of the rule pack, document type codes, tax category mapping, rounding basis,
    deadlines, retry policy, retention years, tolerances and degraded-mode permissions.

### 1.4 Out of Scope

1. **VAT determination and VAT return filing.** UEI consumes tax amounts and tax categories; it
   does not decide the VAT treatment of a supply, calculate a VAT return, or file a return. Those
   are the responsibility of the tax capability and the taxpayer's filing process.
2. **General ledger posting.** UEI posts no journal entry, selects no account, and uses no account
   purpose. ACR posts the receivable, revenue and output tax; ACP posts the expense or inventory,
   input tax and payable.
3. **Invoice pricing, discount policy, revenue recognition, delivery and order management.** UEI
   receives the commercial facts from ACR or ACP.
4. **Creation of a separate human-readable or non-electronic tax invoice for VAT purposes.** The
   electronic invoice is the VAT tax invoice where the law requires it, but UEI does not produce a
   PDF or paper substitute. Where a separate human-readable tax invoice is required, ACR or ACP
   issues it.
5. **QR codes, barcodes, PDF or paper as the electronic invoice.** PINT AE XML is the only
   electronic invoice format in this specification; a PDF, Word file, image, scanned copy, email
   body or other unstructured representation is not an electronic invoice.
6. **ASP accreditation, ASP operations and the Peppol network itself.** The ASP is an external
   accredited party; UEI consumes its services through a contract.
7. **FTA portal operation and direct FTA connectivity.** Tax data reporting is performed by the
   ASPs in the five-corner model; UEI records the confirmations.
8. **Tax group registration and VAT group elections.** UEI consumes tax-group membership.
9. **B2C e-invoicing.** Consumer transactions are outside the system; UEI records the exclusion and
   does not transmit them.
10. **Technical protocol, message transport, encryption, access-point software, certificates and
    infrastructure.** These are implementation matters; only business data, timing, statuses and
    evidence are specified.
11. **Legal or tax advice.** Ambiguous regulatory treatments are recorded as open questions in §12
    for review by a qualified adviser.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| ACR Specialist | Prepares and issues sales invoices and credit notes in ACR; requests validation and transmission; resolves validation failures. |
| ACP Specialist | Records purchase invoices and credit notes; receives inbound electronic invoices; resolves inbound validation failures and mismatches. |
| E-Invoicing Administrator | Maintains the taxpayer profile, ASP profile, participant identities, buyer readiness data, document type mapping, and rule-pack activation; monitors transmission status. |
| Tax and Compliance Manager | Approves credit notes above threshold, manual status overrides, exception closures, register sign-off, and retention disposal; owns the relationship with the ASP on compliance matters. |
| Master Data Steward | Maintains legal names, TRNs, TINs, legal registration identifiers, addresses, contacts and Peppol participant identifiers; maintains effective dates. |
| Internal Auditor | Reads the register, status history, validation evidence, retention schedule and audit trail; tests compliance; does not change documents. |
| ASP (external) | Accredited service provider that validates, converts, transmits, receives, confirms and reports tax data; returns statuses and error codes. |
| FTA (external) | Federal Tax Authority, Corner 5 of the model; receives tax data from the ASPs and returns reporting confirmations; may request records. |
| MoF (external) | Ministry of Finance; owns the Electronic Invoicing System rules, the ASP accreditation framework and the mandatory field requirements. |
| Buyer (external) | Recipient of the electronic invoice or credit note; may accept or reject a document through its ASP. |
| Supplier (external) | Issuer of an inbound electronic invoice or credit note received by the taxpayer as buyer. |

### 1.6 Definitions Used in This Specification

| Term | Meaning in this specification |
|---|---|
| **Electronic invoice** | An invoice issued, transmitted and received in a structured electronic format that enables automatic processing, under the UAE Electronic Invoicing System. In this specification it is a PINT AE XML document. |
| **Electronic credit note** | A credit note issued, transmitted and received in structured electronic form under the same system. |
| **Commercial invoice** | An invoice that is not a VAT tax invoice, used for supplies that do not require a tax invoice (for example exempt or out-of-scope supplies, or supplies by a person not registered for VAT). |
| **PINT AE** | The Peppol International Invoice specification for the United Arab Emirates: the billing and self-billing specifications that define the PINT AE XML content, cardinalities and business rules. |
| **Five-corner model** | The exchange model with Corner 1 supplier, Corner 2 supplier ASP, Corner 3 buyer ASP, Corner 4 buyer, and Corner 5 FTA. |
| **ASP** | Accredited Service Provider: a service provider accredited by the MoF to provide electronic invoicing services in the UAE. |
| **Tax data reporting** | The submission of invoice and credit-note tax data by an ASP to the FTA (Corner 5) in parallel with exchange. |
| **Participant identifier** | The Peppol address of a party, formed as scheme `0235` followed by the party's 10-digit TIN (or a permitted predefined endpoint value). |
| **TIN** | Tax Identification Number: the 10-digit identifier assigned by the FTA to a person for tax and e-invoicing purposes. Where the person has a TRN, the TIN is the first 10 digits of that TRN as registered. |
| **TRN** | Tax Registration Number: the 15-digit number issued by the FTA for a tax registration, including VAT and Corporate Tax. |
| **UUID** | Universally unique identifier assigned to each electronic invoice or credit note so that the document can be identified uniquely and duplication can be prevented. |
| **Document type code** | The PINT AE code that identifies the document category: `380`, `381`, `389`, `261`, `480` or `81`. |
| **Invoice transaction type code** | An eight-position flag string (for example `00000000`) marking the applicable scenarios: free zone, deemed supply, margin scheme, summary invoice, continuous supply, disclosed agent billing, e-commerce, and exports. |
| **Tax category** | The VAT treatment of a line: standard rate `S`, zero rate `Z`, exempt `E`, out of scope `O`, or domestic reverse charge `AE`. |
| **Date of business transaction** | The earlier of the date on which the business transaction occurred and the date on which payment for it was received. |
| **Tax point date** | The date on which VAT becomes due for the supply, as determined under the VAT rules; it may differ from the invoice issue date. |
| **Business day** | Any day except a weekend or an official federal holiday in the UAE. |
| **Tax period** | The VAT return period to which a document's tax data relates, normally a month or a quarter as configured for the taxpayer. |
| **Excluded transaction** | A business transaction for which the Electronic Invoicing System imposes no exchange or reporting requirement, including B2C and the specific exclusions in §4. |
| **Tax group** | Two or more persons registered with the FTA as a single taxable person under the VAT law. |
| **Self-billing** | An arrangement in which the buyer issues the electronic invoice or credit note on behalf of the supplier, permitted only where both parties are VAT registrants and the VAT conditions are met. |
| **Deemed supply** | A supply treated as a taxable supply for VAT purposes although no consideration is received, for example a gift above the threshold or private use of business assets. |
| **Margin scheme** | A VAT method under which tax is calculated on the supplier's margin rather than the full consideration, for example qualifying second-hand goods. |
| **Reverse charge** | A mechanism under which the buyer, rather than the supplier, accounts for VAT on specified domestic goods; the electronic invoice shows no VAT and carries a narrative and goods reference. |
| **Predefined endpoint** | A permitted participant identifier used where the buyer is not on the network or the scenario requires it: `0235:9900000097` for deemed supply, `0235:9900000098` where the buyer is not subject to the framework, and `0235:9900000099` for exports where the receiver is not registered in Peppol. |
| **E-invoice register** | The controlled record of electronic invoices and credit notes for a legal entity and tax period, with counts, totals, statuses and reconciliation results. |
| **Transmission** | The act of submitting a document to the ASP for exchange. |
| **Delivery** | Confirmation that the buyer's ASP has received and validated the document for the buyer. |
| **Acceptance** | Confirmation that the buyer or the buyer's ASP has accepted the document without rejection. |
| **Reporting confirmation** | Confirmation from the FTA that tax data for a document has been successfully reported. |
| **Rejection** | A refusal of the document by the ASP, the buyer's ASP, the buyer or the FTA, which prevents or voids the intended exchange or reporting outcome. |
| **Correction** | A credit note, replacement invoice or other permitted remediation that adjusts an issued document without editing it. |
| **Retention** | The statutory obligation to keep electronic invoices, credit notes and associated data readable and producible to the FTA for the applicable period. |
| **Legal hold** | A directive that prevents disposal of specified records because of litigation, investigation, audit or dispute. |
| **Rule pack** | The effective-dated local configuration of PINT AE version, mandatory-field version, document type codes, tax categories, validation rules and specification identifier. |

---

## 2. Domain Model

**Conventions (shared definition, locally restated).** Amounts are exact decimal strings with the
ISO 4217 minor unit of their currency; binary floating point is never used. Dates are ISO 8601
calendar dates (`YYYY-MM-DD`); timestamps carry a UTC offset. A rate is quoted as 1 unit of `from`
currency = rate units of `to` currency, with the rate type and effective date; inversion is rounded
to 12 decimal places before use. Rounding is half-up at the point stated by the calculation rule.
Debits and credits are non-negative and a journal line carries exactly one of them; UEI itself emits
no journal line. Statuses are the local sets defined in this specification. UEI uses no account
purpose because it posts no journal; the account-purpose convention is therefore not applied.

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


The module owns the following logical entities. They are specified as business data, not as a
database design. Field names are the canonical names used throughout this document and in the
interfaces of §7. Amounts are decimal strings; dates are ISO 8601 calendar dates; timestamps are
ISO 8601 with offset.

#### 2.1.1 TaxpayerProfile

```json
{
  "name": "TaxpayerProfile",
  "kind": "aggregate_root",
  "description": "The legal entity's UAE electronic invoicing identity, phase and readiness status.",
  "identity": ["taxpayer_profile_id"],
  "fields": [
    {"name": "taxpayer_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "tin", "type": "string(10)", "required": true, "description": "10-digit Tax Identification Number; digits only."},
    {"name": "trn", "type": "string(15)", "required": false, "description": "15-digit VAT TRN where the entity is VAT registered."},
    {"name": "corporate_tax_trn", "type": "string(15)", "required": false, "description": "15-digit Corporate Tax TRN where the entity is registered for Corporate Tax."},
    {"name": "vat_registered", "type": "bool", "required": true},
    {"name": "corporate_tax_registered", "type": "bool", "required": true},
    {"name": "taxpayer_type", "type": "enum(TAXABLE_PERSON|NON_TAXABLE_PERSON|GOVERNMENT_ENTITY)", "required": true},
    {"name": "revenue_amount", "type": "money", "required": false, "description": "Revenue for the most recent accounting period, used for phase determination."},
    {"name": "revenue_threshold", "type": "money", "required": true, "description": "Configured phase threshold, AED 50,000,000 at the 2026 baseline."},
    {"name": "accounting_period_start", "type": "date", "required": true},
    {"name": "accounting_period_end", "type": "date", "required": true},
    {"name": "implementation_mode", "type": "enum(PILOT|VOLUNTARY|MANDATORY)", "required": true},
    {"name": "phase", "type": "enum(PHASE_1|PHASE_2|PHASE_3)", "required": true},
    {"name": "asp_appointment_deadline", "type": "date", "required": true},
    {"name": "go_live_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Offboarded)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "tin has exactly 10 digits",
    "trn is absent OR (trn has exactly 15 digits AND tin = first 10 characters of trn)",
    "vat_registered = true IMPLIES trn IS NOT NULL",
    "corporate_tax_trn IS NOT NULL IMPLIES tin = first 10 characters of corporate_tax_trn",
    "vat_registered = false AND corporate_tax_registered = true IMPLIES corporate_tax_trn IS NOT NULL",
    "taxpayer_type = GOVERNMENT_ENTITY IMPLIES phase = PHASE_3",
    "at most one TaxpayerProfile per legal_entity_id is Active at any date",
    "go_live_date >= effective_from",
    "implementation_mode = MANDATORY IMPLIES asp_appointment_deadline <= go_live_date"
  ],
  "lifecycle": "UEI-SM-005"
}
```

#### 2.1.2 AspProfile

```json
{
  "name": "AspProfile",
  "kind": "aggregate_root",
  "description": "The single Accredited Service Provider appointed by a legal entity for sending and receiving.",
  "identity": ["asp_profile_id"],
  "fields": [
    {"name": "asp_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asp_name", "type": "string(200)", "required": true},
    {"name": "asp_accreditation_id", "type": "string(40)", "required": true},
    {"name": "accreditation_valid_from", "type": "date", "required": true},
    {"name": "accreditation_valid_to", "type": "date", "required": false},
    {"name": "appointment_date", "type": "date", "required": true},
    {"name": "contract_reference", "type": "string(64)", "required": true},
    {"name": "sending_enabled", "type": "bool", "required": true},
    {"name": "receiving_enabled", "type": "bool", "required": true},
    {"name": "test_onboarded", "type": "bool", "required": true},
    {"name": "production_onboarded", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Selected|Contracted|TestReady|Production|Suspended|Offboarded)", "required": true},
    {"name": "offboarded_at", "type": "datetime", "required": false},
    {"name": "evidence_ref", "type": "string(128)", "required": false}
  ],
  "invariants": [
    "at most one AspProfile per legal_entity_id has status IN (Contracted, TestReady, Production)",
    "status = Production IMPLIES test_onboarded = true AND production_onboarded = true",
    "sending_enabled = true OR receiving_enabled = true",
    "accreditation_valid_to IS NULL OR appointment_date <= accreditation_valid_to"
  ],
  "lifecycle": "UEI-SM-005"
}
```

#### 2.1.3 PeppolIdentity

```json
{
  "name": "PeppolIdentity",
  "kind": "entity",
  "description": "An effective-dated participant identifier for the taxpayer, a buyer, a supplier, a beneficiary or the delivery party.",
  "identity": ["peppol_identity_id"],
  "fields": [
    {"name": "peppol_identity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "description": "Owning legal entity of the record."},
    {"name": "party_role", "type": "enum(SELLER|BUYER|SUPPLIER|BENEFICIARY|DELIVERY)", "required": true},
    {"name": "party_id", "type": "uuid", "required": true, "description": "Business partner or legal entity identifier."},
    {"name": "scheme", "type": "string(4)", "required": true, "description": "Participant identifier scheme; 0235 for the UAE."},
    {"name": "endpoint_value", "type": "string(20)", "required": true, "description": "10-digit TIN or a permitted predefined endpoint value."},
    {"name": "endpoint_class", "type": "enum(REGISTERED|PREDEFINED_BUYER_NOT_SUBJECT|PREDEFINED_DEEMED_SUPPLY|PREDEFINED_EXPORT|UNREGISTERED)", "required": true},
    {"name": "verified_at", "type": "datetime", "required": false},
    {"name": "verification_source", "type": "enum(ASP|BUYER_CONFIRMATION|FTA_REGISTER|MANUAL)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Invalid)", "required": true}
  ],
  "invariants": [
    "scheme = '0235'",
    "endpoint_class = REGISTERED IMPLIES endpoint_value matches exactly 10 digits",
    "endpoint_class = PREDEFINED_DEEMED_SUPPLY IMPLIES endpoint_value = '9900000097'",
    "endpoint_class = PREDEFINED_BUYER_NOT_SUBJECT IMPLIES endpoint_value = '9900000098'",
    "endpoint_class = PREDEFINED_EXPORT IMPLIES endpoint_value = '9900000099'",
    "no two Active PeppolIdentity records for the same party_role and party_id overlap in effective dates"
  ]
}
```

#### 2.1.4 BuyerInvoicingProfile

```json
{
  "name": "BuyerInvoicingProfile",
  "kind": "entity",
  "description": "The buyer's e-invoicing readiness and identification status, used to choose the endpoint and the fallback tax-invoice treatment.",
  "identity": ["buyer_invoicing_profile_id"],
  "fields": [
    {"name": "buyer_invoicing_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "buyer_party_id", "type": "uuid", "required": true},
    {"name": "buyer_legal_name", "type": "string(200)", "required": true},
    {"name": "buyer_trn", "type": "string(15)", "required": false},
    {"name": "buyer_tin", "type": "string(10)", "required": false},
    {"name": "onboarding_status", "type": "enum(ONBOARDED|NOT_ONBOARDED|UNKNOWN|NOT_SUBJECT)", "required": true},
    {"name": "participant_identifier", "type": "string(20)", "required": false},
    {"name": "readiness_verified_at", "type": "datetime", "required": false},
    {"name": "fallback_tax_invoice_required", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "onboarding_status = ONBOARDED IMPLIES participant_identifier IS NOT NULL",
    "onboarding_status = NOT_ONBOARDED IMPLIES fallback_tax_invoice_required = true OR the transaction is excluded",
    "buyer_trn IS NULL OR length(buyer_trn) = 15"
  ]
}
```

#### 2.1.5 SelfBillingAgreement

```json
{
  "name": "SelfBillingAgreement",
  "kind": "entity",
  "description": "A customer's authority to issue electronic invoices and credit notes on the supplier's behalf.",
  "identity": ["self_billing_agreement_id"],
  "fields": [
    {"name": "self_billing_agreement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "supplier_legal_entity_id", "type": "uuid", "required": true},
    {"name": "buyer_legal_entity_id", "type": "uuid", "required": true},
    {"name": "direction", "type": "enum(SELF_BILLED_SALES|SELF_BILLED_PURCHASES)", "required": true},
    {"name": "supplier_vat_registered", "type": "bool", "required": true},
    {"name": "buyer_vat_registered", "type": "bool", "required": true},
    {"name": "scope_description", "type": "string(500)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Terminated)", "required": true},
    {"name": "evidence_ref", "type": "string(128)", "required": true}
  ],
  "invariants": [
    "Active IMPLIES supplier_vat_registered = true AND buyer_vat_registered = true",
    "effective_to IS NULL OR effective_to >= effective_from",
    "no two Active agreements overlap for the same supplier and buyer"
  ]
}
```

#### 2.1.6 TaxGroupExclusion

```json
{
  "name": "TaxGroupExclusion",
  "kind": "entity",
  "description": "The temporary exclusion for business transactions between members of the same VAT tax group.",
  "identity": ["tax_group_exclusion_id"],
  "fields": [
    {"name": "tax_group_exclusion_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "description": "The issuing or receiving group member."},
    {"name": "tax_group_id", "type": "string(40)", "required": true},
    {"name": "counterparty_legal_entity_id", "type": "uuid", "required": true},
    {"name": "counterparty_trn", "type": "string(15)", "required": true},
    {"name": "effective_from", "type": "date", "required": true, "description": "2027-01-01 at the 2026 baseline."},
    {"name": "effective_to", "type": "date", "required": true, "description": "2028-12-31 at the 2026 baseline: 24 months."},
    {"name": "basis", "type": "enum(MD_197_2026_ART_4_1_F)", "required": true},
    {"name": "status", "type": "enum(Active|Expired|Revoked)", "required": true},
    {"name": "evidence_ref", "type": "string(128)", "required": true}
  ],
  "invariants": [
    "effective_from = '2027-01-01' AND effective_to = '2028-12-31' for basis MD_197_2026_ART_4_1_F",
    "legal_entity_id <> counterparty_legal_entity_id",
    "status = Active implies the transaction date is within the effective period"
  ]
}
```

#### 2.1.7 EInvoice

```json
{
  "name": "EInvoice",
  "kind": "aggregate_root",
  "description": "An electronic invoice or credit note prepared for, or received from, the UAE Electronic Invoicing System.",
  "identity": ["einvoice_id"],
  "fields": [
    {"name": "einvoice_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "direction", "type": "enum(OUTBOUND|INBOUND)", "required": true, "immutable": true},
    {"name": "document_category", "type": "enum(TAX_INVOICE|TAX_CREDIT_NOTE|COMMERCIAL_INVOICE|COMMERCIAL_CREDIT_NOTE|SELF_BILLED_TAX_INVOICE|SELF_BILLED_TAX_CREDIT_NOTE)", "required": true},
    {"name": "document_type_code", "type": "enum(380|381|389|261|480|81)", "required": true},
    {"name": "document_number", "type": "string(64)", "required": true, "immutable": true},
    {"name": "uuid", "type": "string(36)", "required": true, "immutable": true},
    {"name": "issue_date", "type": "date", "required": true},
    {"name": "supply_date", "type": "date", "required": false},
    {"name": "tax_point_date", "type": "date", "required": true},
    {"name": "due_date", "type": "date", "required": false},
    {"name": "business_transaction_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "vat_accounting_currency", "type": "string(3)", "required": false},
    {"name": "exchange_rate", "type": "rate", "required": false},
    {"name": "seller_party_id", "type": "ref(EInvoiceParty)", "required": true},
    {"name": "buyer_party_id", "type": "ref(EInvoiceParty)", "required": true},
    {"name": "beneficiary_party_id", "type": "ref(EInvoiceParty)", "required": false},
    {"name": "delivery_party_id", "type": "ref(EInvoiceParty)", "required": false},
    {"name": "transaction_type_code", "type": "string(8)", "required": true, "description": "Eight scenario flags; 00000000 for a standard transaction."},
    {"name": "scope_status", "type": "enum(InScope|Excluded|OutOfScope)", "required": true},
    {"name": "exclusion_reason", "type": "enum(NONE|B2C|C2B|C2G|C2C|SOVEREIGN|AIRLINE_PASSENGER|AIRLINE_GOODS_TEMPORARY|FINANCIAL_SERVICES|TAX_GROUP_TEMPORARY|OTHER_MINISTERIAL|PASSIVE_HOLDING_ONLY)", "required": true},
    {"name": "tax_group_exclusion_id", "type": "ref(TaxGroupExclusion)", "required": false},
    {"name": "self_billing_agreement_id", "type": "ref(SelfBillingAgreement)", "required": false},
    {"name": "original_einvoice_id", "type": "ref(EInvoice)", "required": false, "description": "Primary original for a credit note."},
    {"name": "preceding_invoice_references", "type": "array(object)", "required": false, "description": "Original invoice references, one per corrected original; the first is the primary original."},
    {"name": "credit_note_reason_code", "type": "string(16)", "required": false},
    {"name": "source_module", "type": "enum(ACR|ACP|IMPORT|ASP)", "required": true},
    {"name": "source_document_id", "type": "uuid", "required": false},
    {"name": "source_document_number", "type": "string(64)", "required": false},
    {"name": "rule_pack_id", "type": "ref(UaeEInvoicingRulePack)", "required": true},
    {"name": "tax_exclusive_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "tax_inclusive_amount", "type": "money", "required": true},
    {"name": "paid_amount", "type": "money", "required": true},
    {"name": "rounding_amount", "type": "money", "required": true},
    {"name": "payable_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Validated|Queued|Transmitted|Delivered|Accepted|Rejected|Reported|Corrected|Cancelled)", "required": true},
    {"name": "transmission_status", "type": "enum(NotSubmitted|Submitted|InFlight|Succeeded|Failed|TimedOut)", "required": true},
    {"name": "reporting_status", "type": "enum(NotReady|Pending|Reported|ReportFailed)", "required": true},
    {"name": "issued_at", "type": "datetime", "required": false},
    {"name": "lines", "type": "array(EInvoiceLine)", "required": true, "min_items": 1},
    {"name": "taxes", "type": "array(EInvoiceTax)", "required": true, "min_items": 1},
    {"name": "allowance_charges", "type": "array(EInvoiceAllowanceCharge)", "required": false}
  ],
  "invariants": [
    "document_type_code IN (380,389) IMPLIES document_category IN (TAX_INVOICE,SELF_BILLED_TAX_INVOICE)",
    "document_type_code IN (381,261) IMPLIES document_category IN (TAX_CREDIT_NOTE,SELF_BILLED_TAX_CREDIT_NOTE)",
    "document_type_code = 480 IMPLIES document_category = COMMERCIAL_INVOICE",
    "document_type_code = 81 IMPLIES document_category = COMMERCIAL_CREDIT_NOTE",
    "document_category IN (TAX_CREDIT_NOTE,SELF_BILLED_TAX_CREDIT_NOTE,COMMERCIAL_CREDIT_NOTE) IMPLIES credit_note_reason_code IS NOT NULL",
    "direction = OUTBOUND AND document_category IN (TAX_CREDIT_NOTE,SELF_BILLED_TAX_CREDIT_NOTE,COMMERCIAL_CREDIT_NOTE) IMPLIES original_einvoice_id IS NOT NULL AND preceding_invoice_references has at least one element",
    "direction = INBOUND AND document_category IN (TAX_CREDIT_NOTE,SELF_BILLED_TAX_CREDIT_NOTE,COMMERCIAL_CREDIT_NOTE) IMPLIES original_einvoice_id IS NOT NULL OR preceding_invoice_references has at least one element",
    "document_category IN (SELF_BILLED_TAX_INVOICE,SELF_BILLED_TAX_CREDIT_NOTE) IMPLIES self_billing_agreement_id IS NOT NULL",
    "tax_exclusive_amount.amount = SUM(lines.line_net_amount.amount) - SUM(document allowances) + SUM(document charges)",
    "tax_amount.amount = SUM(taxes.tax_amount.amount)",
    "tax_inclusive_amount.amount = tax_exclusive_amount.amount + tax_amount.amount",
    "payable_amount.amount = tax_inclusive_amount.amount - paid_amount.amount + rounding_amount.amount",
    "all money fields share the same currency",
    "uuid is unique across all EInvoice records of the taxpayer",
    "document_number is unique per seller TIN, document_type_code and fiscal year",
    "status IN (Transmitted,Delivered,Accepted,Reported,Corrected) IMPLIES the payload hash is unchanged since first transmission"
  ],
  "lifecycle": "UEI-SM-001"
}
```

#### 2.1.8 EInvoiceLine

```json
{
  "name": "EInvoiceLine",
  "kind": "entity",
  "description": "One invoiced line of goods or services.",
  "identity": ["einvoice_line_id"],
  "fields": [
    {"name": "einvoice_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "line_number", "type": "int", "required": true, "description": "Unique within the invoice, starts at 1."},
    {"name": "item_name", "type": "string(200)", "required": true},
    {"name": "item_description", "type": "string(500)", "required": true},
    {"name": "item_type", "type": "enum(G|S|B)", "required": false, "description": "Goods, services, or both."},
    {"name": "quantity", "type": "decimal(18,6)", "required": true},
    {"name": "unit_of_measure", "type": "string(10)", "required": true},
    {"name": "unit_price", "type": "money", "required": true, "description": "Net price after item price discount."},
    {"name": "item_gross_price", "type": "money", "required": true, "description": "Price before item price discount."},
    {"name": "price_base_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "line_net_amount", "type": "money", "required": true},
    {"name": "line_allowance_amount", "type": "money", "required": true},
    {"name": "line_charge_amount", "type": "money", "required": true},
    {"name": "tax_category_code", "type": "enum(S|Z|E|O|AE)", "required": true},
    {"name": "tax_rate", "type": "decimal(7,4)", "required": true},
    {"name": "line_tax_amount", "type": "money", "required": true},
    {"name": "line_total_amount", "type": "money", "required": true},
    {"name": "gtin", "type": "string(14)", "required": false, "description": "Mandatory for reverse-charge lines where the item is identified by a GTIN."},
    {"name": "commodity_code", "type": "string(20)", "required": false},
    {"name": "country_of_origin", "type": "string(2)", "required": false}
  ],
  "invariants": [
    "quantity > 0",
    "price_base_quantity > 0",
    "line_net_amount.amount = ROUND_HALF_UP((quantity / price_base_quantity) * unit_price.amount - line_allowance_amount.amount + line_charge_amount.amount, 2)",
    "line_tax_amount.amount = ROUND_HALF_UP(line_net_amount.amount * tax_rate / 100, 2)",
    "tax_category_code IN (Z,E,O,AE) IMPLIES tax_rate = 0 AND line_tax_amount.amount = 0",
    "tax_category_code = AE IMPLIES gtin IS NOT NULL where the supplied item is identified by a GTIN",
    "line_total_amount.amount = line_net_amount.amount + line_tax_amount.amount"
  ]
}
```

#### 2.1.9 EInvoiceParty

```json
{
  "name": "EInvoiceParty",
  "kind": "entity",
  "description": "Immutable snapshot of a seller, buyer, beneficiary or delivery party as it appears on the electronic invoice.",
  "identity": ["einvoice_party_id"],
  "fields": [
    {"name": "einvoice_party_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "party_role", "type": "enum(SELLER|BUYER|BENEFICIARY|DELIVERY)", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "trn", "type": "string(15)", "required": false},
    {"name": "tin", "type": "string(10)", "required": false},
    {"name": "tax_scheme", "type": "string(10)", "required": false, "description": "VAT for a TRN; TIN for a non-VAT identifier."},
    {"name": "legal_registration_id", "type": "string(40)", "required": true},
    {"name": "legal_registration_type", "type": "enum(TL|EID|PAS|CD)", "required": false},
    {"name": "authority_name", "type": "string(200)", "required": false},
    {"name": "address_line_1", "type": "string(200)", "required": true},
    {"name": "address_line_2", "type": "string(200)", "required": false},
    {"name": "address_line_3", "type": "string(200)", "required": false},
    {"name": "city", "type": "string(100)", "required": true},
    {"name": "country_subdivision", "type": "string(100)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "contact_name", "type": "string(100)", "required": false},
    {"name": "contact_phone", "type": "string(30)", "required": false},
    {"name": "contact_email", "type": "string(254)", "required": false},
    {"name": "participant_scheme", "type": "string(4)", "required": true},
    {"name": "participant_value", "type": "string(20)", "required": true}
  ],
  "invariants": [
    "party_role = SELLER IMPLIES (trn IS NOT NULL OR tin IS NOT NULL)",
    "party_role = SELLER AND trn IS NOT NULL IMPLIES tax_scheme = 'VAT' AND length(trn) = 15",
    "party_role = SELLER AND trn IS NULL IMPLIES tax_scheme = 'TIN' AND length(tin) = 10",
    "party_role = BUYER IMPLIES participant_scheme = '0235' AND participant_value IS NOT NULL",
    "participant_scheme = '0235' AND participant_value NOT IN ('9900000097','9900000098','9900000099') IMPLIES length(participant_value) = 10",
    "the snapshot is not updated after the EInvoice leaves Draft"
  ]
}
```

#### 2.1.10 EInvoiceTax

```json
{
  "name": "EInvoiceTax",
  "kind": "entity",
  "description": "Tax breakdown for one tax category and rate on an electronic invoice.",
  "identity": ["einvoice_tax_id"],
  "fields": [
    {"name": "einvoice_tax_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "tax_category_code", "type": "enum(S|Z|E|O|AE)", "required": true},
    {"name": "tax_rate", "type": "decimal(7,4)", "required": true},
    {"name": "taxable_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "exemption_reason_code", "type": "string(16)", "required": false},
    {"name": "exemption_reason_text", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "tax_category_code IN (Z,E,O,AE) IMPLIES tax_amount.amount = 0",
    "tax_category_code = S IMPLIES tax_rate = the standard rate in the applicable rule pack AND tax_amount.amount = ROUND_HALF_UP(taxable_amount.amount * tax_rate / 100, 2)",
    "tax_category_code IN (E,O) IMPLIES exemption_reason_code IS NOT NULL OR exemption_reason_text IS NOT NULL",
    "for one EInvoice, the combination of tax_category_code and tax_rate is unique"
  ]
}
```

#### 2.1.11 EInvoiceAllowanceCharge

```json
{
  "name": "EInvoiceAllowanceCharge",
  "kind": "entity",
  "description": "A document-level or line-level allowance or charge that changes the taxable amount.",
  "identity": ["allowance_charge_id"],
  "fields": [
    {"name": "allowance_charge_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "einvoice_line_id", "type": "ref(EInvoiceLine)", "required": false, "description": "Null for a document-level allowance or charge."},
    {"name": "charge_indicator", "type": "bool", "required": true, "description": "True for a charge, false for an allowance."},
    {"name": "amount", "type": "money", "required": true},
    {"name": "basis_amount", "type": "money", "required": false},
    {"name": "percentage", "type": "decimal(7,4)", "required": false},
    {"name": "reason", "type": "string(200)", "required": true},
    {"name": "reason_code", "type": "string(16)", "required": false},
    {"name": "vat_treatment", "type": "enum(TAXABLE|EXEMPT|OUT_OF_SCOPE)", "required": true}
  ],
  "invariants": [
    "amount.amount > 0",
    "exactly one of amount and percentage is populated when basis_amount is present",
    "einvoice_line_id IS NULL IMPLIES the allowance or charge is included in the document totals, not in a line"
  ]
}
```

#### 2.1.12 EInvoiceStatusEvent

```json
{
  "name": "EInvoiceStatusEvent",
  "kind": "entity",
  "description": "An immutable business fact recording a change in the exchange, reporting or document status.",
  "identity": ["status_event_id"],
  "fields": [
    {"name": "status_event_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "event_type", "type": "enum(VALIDATED|SUBMITTED|SENT|DELIVERED|ACCEPTED|REJECTED|REPORTED|REPORT_FAILED|CANCELLED|CORRECTED|STATUS_CORRECTED)", "required": true},
    {"name": "occurred_at", "type": "datetime", "required": true},
    {"name": "source", "type": "enum(UEI|ASP|FTA|BUYER|MANUAL_OVERRIDE)", "required": true},
    {"name": "status_before", "type": "string(40)", "required": false},
    {"name": "status_after", "type": "string(40)", "required": false},
    {"name": "correlation_id", "type": "string(64)", "required": false},
    {"name": "asp_message_code", "type": "string(40)", "required": false},
    {"name": "business_message", "type": "string(500)", "required": false},
    {"name": "evidence_ref", "type": "string(128)", "required": false},
    {"name": "actor_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "the event is immutable after creation",
    "occurred_at is not earlier than the previous status event of the same EInvoice by more than the configured clock tolerance",
    "event_type = REPORTED IMPLIES reporting_status = Reported after the transition",
    "event_type = REJECTED IMPLIES an EInvoiceException is opened or already open"
  ]
}
```

#### 2.1.13 EInvoiceRequest

```json
{
  "name": "EInvoiceRequest",
  "kind": "entity",
  "description": "One business request sent to the ASP, with its idempotency key and immutable payload evidence.",
  "identity": ["request_id"],
  "fields": [
    {"name": "request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "asp_profile_id", "type": "ref(AspProfile)", "required": true},
    {"name": "operation", "type": "enum(SEND|QUERY_STATUS|REPORT|CANCEL|RECEIVE_ACK)", "required": true},
    {"name": "correlation_id", "type": "string(64)", "required": true},
    {"name": "idempotency_key", "type": "string(128)", "required": true, "immutable": true},
    {"name": "attempt_number", "type": "int", "required": true},
    {"name": "payload_hash", "type": "string(64)", "required": true, "immutable": true},
    {"name": "payload_ref", "type": "string(128)", "required": true, "description": "Reference to the retained PINT AE XML evidence."},
    {"name": "rule_pack_version", "type": "string(20)", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": true},
    {"name": "timeout_at", "type": "datetime", "required": true},
    {"name": "status", "type": "enum(Created|InFlight|Succeeded|Failed|TimedOut)", "required": true}
  ],
  "invariants": [
    "idempotency_key = legal_entity_id + ':' + einvoice.uuid + ':' + operation",
    "attempt_number >= 1 and increases by exactly 1 for each retry of the same operation",
    "payload_hash is identical for every retry of a SEND operation for the same EInvoice",
    "a request with status Succeeded is not retried"
  ],
  "lifecycle": "UEI-SM-002"
}
```

#### 2.1.14 EInvoiceResponse

```json
{
  "name": "EInvoiceResponse",
  "kind": "entity",
  "description": "The ASP or FTA response to a request, retained as compliance evidence and mapped to a business status.",
  "identity": ["response_id"],
  "fields": [
    {"name": "response_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_id", "type": "ref(EInvoiceRequest)", "required": true, "immutable": true},
    {"name": "document_uuid", "type": "string(36)", "required": true, "description": "UUID of the EInvoice the response refers to."},
    {"name": "response_type", "type": "enum(ACK|NACK|STATUS|REPORT_CONFIRMATION|REPORT_FAILURE|RECEIPT)", "required": true},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "asp_message_id", "type": "string(64)", "required": false},
    {"name": "fta_reference", "type": "string(64)", "required": false},
    {"name": "status_code", "type": "string(40)", "required": true},
    {"name": "status_text", "type": "string(500)", "required": false},
    {"name": "error_codes", "type": "array(string(40))", "required": false},
    {"name": "mapped_status", "type": "string(40)", "required": true},
    {"name": "raw_evidence_ref", "type": "string(128)", "required": true},
    {"name": "is_terminal", "type": "bool", "required": true}
  ],
  "invariants": [
    "at most one terminal response exists per request",
    "document_uuid equals the UUID of the EInvoice referenced by the request",
    "response_type = REPORT_CONFIRMATION IMPLIES fta_reference IS NOT NULL",
    "response_type = NACK IMPLIES error_codes has at least one element",
    "mapped_status is one of the states defined for EInvoice or EInvoiceRequest"
  ]
}
```

#### 2.1.15 EInvoiceException

```json
{
  "name": "EInvoiceException",
  "kind": "aggregate_root",
  "description": "An open compliance issue requiring a business resolution, such as a rejection, a validation failure or a missing inbound document.",
  "identity": ["exception_id"],
  "fields": [
    {"name": "exception_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "einvoice_id", "type": "ref(EInvoice)", "required": false},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "exception_type", "type": "enum(VALIDATION_FAILURE|ASP_REJECTION|BUYER_REJECTION|REPORTING_FAILURE|TIMEOUT|DUPLICATE|MISSING_MASTER_DATA|UNMATCHED_INBOUND|RETENTION_RISK|SCOPE_AMBIGUITY)", "required": true},
    {"name": "severity", "type": "enum(Low|Medium|High|Critical)", "required": true},
    {"name": "opened_at", "type": "datetime", "required": true},
    {"name": "owner_role", "type": "string(40)", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Open|InProgress|Resolved|Closed)", "required": true},
    {"name": "resolution", "type": "enum(REISSUE|CREDIT_NOTE|RESUBMIT|MASTER_DATA_FIX|ACCEPT_RISK|NO_ACTION|CANCEL)", "required": false},
    {"name": "resolution_notes", "type": "string(1000)", "required": false},
    {"name": "resolved_at", "type": "datetime", "required": false},
    {"name": "resolved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "status IN (Resolved,Closed) IMPLIES resolution IS NOT NULL AND resolved_at IS NOT NULL AND resolved_by IS NOT NULL",
    "exception_type IN (ASP_REJECTION,BUYER_REJECTION) IMPLIES a replacement or credit note is linked before closure",
    "status = Closed IMPLIES status was Resolved and the resolution evidence is retained"
  ],
  "lifecycle": "UEI-SM-006"
}
```

#### 2.1.16 CreditNoteReference

```json
{
  "name": "CreditNoteReference",
  "kind": "entity",
  "description": "The controlled link between a credit note and the original invoice it corrects, including the reason and the corrected amounts.",
  "identity": ["credit_note_reference_id"],
  "fields": [
    {"name": "credit_note_reference_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "credit_note_einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "original_einvoice_id", "type": "ref(EInvoice)", "required": true, "immutable": true},
    {"name": "original_document_number", "type": "string(64)", "required": true},
    {"name": "original_issue_date", "type": "date", "required": true},
    {"name": "correction_type", "type": "enum(FULL|PARTIAL|PRICE|TAX|RETURN|CANCELLATION|ADMIN_ERROR)", "required": true},
    {"name": "reason_code", "type": "string(16)", "required": true},
    {"name": "reason_text", "type": "string(300)", "required": true},
    {"name": "corrected_net_amount", "type": "money", "required": true},
    {"name": "corrected_tax_amount", "type": "money", "required": true},
    {"name": "corrected_gross_amount", "type": "money", "required": true},
    {"name": "remaining_creditable_amount", "type": "money", "required": true}
  ],
  "invariants": [
    "credit_note_einvoice_id <> original_einvoice_id",
    "corrected_net_amount.amount > 0 and corrected_tax_amount.amount >= 0",
    "corrected_gross_amount.amount = corrected_net_amount.amount + corrected_tax_amount.amount",
    "SUM(corrected_gross_amount) over all credit notes against one original <= original.tax_inclusive_amount.amount",
    "remaining_creditable_amount.amount = original.tax_inclusive_amount.amount - SUM(previous corrected_gross_amount) - corrected_gross_amount",
    "correction_type = FULL IMPLIES remaining_creditable_amount.amount = 0"
  ]
}
```

#### 2.1.17 RetentionRecord

```json
{
  "name": "RetentionRecord",
  "kind": "entity",
  "description": "The retention schedule and disposal control for an e-invoice, a response, the register or audit evidence.",
  "identity": ["retention_record_id"],
  "fields": [
    {"name": "retention_record_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "object_type", "type": "enum(EINVOICE|EINVOICE_RESPONSE|REGISTER|AUDIT_EVIDENCE)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "retention_basis", "type": "enum(TAXABLE_PERSON|NON_TAXABLE_PERSON|REAL_ESTATE)", "required": true},
    {"name": "retention_start_date", "type": "date", "required": true},
    {"name": "base_retention_end_date", "type": "date", "required": true},
    {"name": "extension_reason", "type": "enum(NONE|AUDIT|DISPUTE|VOLUNTARY_DISCLOSURE|LEGAL_HOLD)", "required": true},
    {"name": "extension_end_date", "type": "date", "required": false},
    {"name": "legal_hold", "type": "bool", "required": true},
    {"name": "retention_end_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Active|Expiring|Disposed|OnHold)", "required": true},
    {"name": "disposal_approved_by", "type": "uuid", "required": false},
    {"name": "disposed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "retention_end_date = MAX(base_retention_end_date, extension_end_date)",
    "legal_hold = true IMPLIES status = OnHold and disposed_at IS NULL",
    "status = Disposed IMPLIES disposal_approved_by IS NOT NULL and today > retention_end_date and legal_hold = false",
    "base_retention_end_date >= retention_start_date"
  ],
  "lifecycle": "UEI-SM-004"
}
```

#### 2.1.18 UaeEInvoicingRulePack

```json
{
  "name": "UaeEInvoicingRulePack",
  "kind": "aggregate_root",
  "description": "An effective-dated version of the UAE e-invoicing rules used to validate and generate documents.",
  "identity": ["rule_pack_id"],
  "fields": [
    {"name": "rule_pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "pint_ae_version", "type": "string(20)", "required": true},
    {"name": "mandatory_fields_version", "type": "string(20)", "required": true},
    {"name": "specification_identifier", "type": "string(80)", "required": true, "description": "urn:peppol:pint:billing-1@ae-1 at the 2026 baseline for standard billing."},
    {"name": "business_process_type", "type": "string(80)", "required": true, "description": "urn:peppol:bis:billing at the 2026 baseline."},
    {"name": "allowed_document_type_codes", "type": "array(string(3))", "required": true},
    {"name": "tax_categories", "type": "array(string(2))", "required": true},
    {"name": "standard_rate", "type": "decimal(7,4)", "required": true, "description": "5.00 at the 2026 UAE baseline."},
    {"name": "mandatory_field_rules", "type": "array(object)", "required": true, "description": "Field identifier, group, applicability and condition."},
    {"name": "validation_rules", "type": "array(object)", "required": true, "description": "Rule identifier, severity, condition and error code."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Retired)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "source_reference", "type": "string(300)", "required": true}
  ],
  "invariants": [
    "at most one Active rule pack applies to a given date",
    "status = Active IMPLIES approved_by IS NOT NULL AND approved_at IS NOT NULL",
    "allowed_document_type_codes is a subset of (380,381,389,261,480,81)",
    "an Active rule pack is immutable; a change creates a new version",
    "effective_to IS NULL OR effective_to >= effective_from"
  ],
  "lifecycle": "UEI-SM-007"
}
```

#### 2.1.19 EInvoiceRegister

```json
{
  "name": "EInvoiceRegister",
  "kind": "aggregate_root",
  "description": "The controlled population of electronic invoices and credit notes for a legal entity and tax period, used for reconciliation and sign-off.",
  "identity": ["register_id"],
  "fields": [
    {"name": "register_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_period_start", "type": "date", "required": true},
    {"name": "tax_period_end", "type": "date", "required": true},
    {"name": "vat_return_period", "type": "string(20)", "required": true},
    {"name": "outbound_count", "type": "int", "required": true},
    {"name": "inbound_count", "type": "int", "required": true},
    {"name": "outbound_net_total", "type": "money", "required": true},
    {"name": "outbound_tax_total", "type": "money", "required": true},
    {"name": "outbound_gross_total", "type": "money", "required": true},
    {"name": "inbound_net_total", "type": "money", "required": true},
    {"name": "inbound_tax_total", "type": "money", "required": true},
    {"name": "inbound_gross_total", "type": "money", "required": true},
    {"name": "reported_count", "type": "int", "required": true},
    {"name": "rejected_count", "type": "int", "required": true},
    {"name": "open_exception_count", "type": "int", "required": true},
    {"name": "open_critical_exception_count", "type": "int", "required": true},
    {"name": "status", "type": "enum(Open|Reconciled|SignedOff|Reopened)", "required": true},
    {"name": "reconciled_at", "type": "datetime", "required": false},
    {"name": "signed_off_by", "type": "uuid", "required": false},
    {"name": "signed_off_at", "type": "datetime", "required": false},
    {"name": "reconciliation_ref", "type": "string(128)", "required": false}
  ],
  "invariants": [
    "tax_period_end >= tax_period_start",
    "outbound_net_total.amount = SUM(outbound EInvoice.tax_exclusive_amount.amount)",
    "outbound_tax_total.amount = SUM(outbound EInvoice.tax_amount.amount)",
    "outbound_gross_total.amount = SUM(outbound EInvoice.tax_inclusive_amount.amount)",
    "inbound_net_total.amount = SUM(inbound EInvoice.tax_exclusive_amount.amount)",
    "inbound_tax_total.amount = SUM(inbound EInvoice.tax_amount.amount)",
    "inbound_gross_total.amount = SUM(inbound EInvoice.tax_inclusive_amount.amount)",
    "status = SignedOff IMPLIES signed_off_by IS NOT NULL AND open_critical_exception_count = 0",
    "a SignedOff register is immutable; reopening requires authority and creates a new sign-off"
  ],
  "lifecycle": "UEI-SM-008"
}
```

### 2.2 External Entity Views

Each view is a local, minimal definition of data owned by another capability. UEI reads the view; it
does not write the owner's data. Freshness is stated because e-invoicing timing is statutory.

#### 2.2.1 SalesInvoiceView

```json
{
  "name": "SalesInvoiceView",
  "owner": "Accounts Receivable (module ACR)",
  "purpose": "The issued sales invoice facts that UEI converts into a PINT AE electronic invoice.",
  "fields": [
    {"name": "invoice_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "invoice_number", "type": "string(64)", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "invoice_date", "type": "date", "required": true},
    {"name": "supply_date", "type": "date", "required": false},
    {"name": "tax_point_date", "type": "date", "required": false},
    {"name": "due_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "lines", "type": "array(object)", "required": true, "min_items": 1},
    {"name": "tax_lines", "type": "array(object)", "required": true, "min_items": 1},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "paid_amount", "type": "money", "required": false},
    {"name": "document_status", "type": "enum(Posted|Reversed)", "required": true}
  ],
  "freshness": "Read at the moment the ACR document is posted; UEI snapshots the values it uses.",
  "fallback": "If ACR is unavailable, UEI accepts an imported invoice extract in the same field structure; the extract is marked as an import and is not production invoicing."
}
```

#### 2.2.2 SalesCreditNoteView

```json
{
  "name": "SalesCreditNoteView",
  "owner": "Accounts Receivable (module ACR)",
  "purpose": "The issued sales credit-note facts and the original invoice reference needed for a PINT AE credit note.",
  "fields": [
    {"name": "credit_note_id", "type": "uuid", "required": true},
    {"name": "credit_note_number", "type": "string(64)", "required": true},
    {"name": "original_invoice_id", "type": "uuid", "required": true},
    {"name": "original_invoice_number", "type": "string(64)", "required": true},
    {"name": "original_invoice_date", "type": "date", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "credit_note_date", "type": "date", "required": true},
    {"name": "reason_code", "type": "string(16)", "required": true},
    {"name": "reason_text", "type": "string(300)", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true}
  ],
  "freshness": "Read at credit-note posting.",
  "fallback": "If ACR is unavailable, a credit-note extract may be imported; the original e-invoice must already exist in UEI."
}
```

#### 2.2.3 PurchaseInvoiceView

```json
{
  "name": "PurchaseInvoiceView",
  "owner": "Accounts Payable (module ACP)",
  "purpose": "The recorded purchase invoice or credit note used for the buyer-side e-invoice record and ACP reconciliation.",
  "fields": [
    {"name": "invoice_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "invoice_number", "type": "string(64)", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "invoice_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "document_status", "type": "enum(Posted|Reversed)", "required": true},
    {"name": "supplier_einvoice_uuid", "type": "string(36)", "required": false}
  ],
  "freshness": "Read at invoice posting and at period reconciliation.",
  "fallback": "If ACP is unavailable, UEI still receives inbound documents from the ASP and stores them as unmatched inbound records."
}
```

#### 2.2.4 TaxDeterminationView

```json
{
  "name": "TaxDeterminationView",
  "owner": "Tax capability (module VAT, optional)",
  "purpose": "The VAT treatment, tax category, rate and tax amount determined for each invoice line.",
  "fields": [
    {"name": "determination_id", "type": "uuid", "required": true},
    {"name": "source_document_id", "type": "uuid", "required": true},
    {"name": "line_reference", "type": "string(20)", "required": true},
    {"name": "tax_category_code", "type": "enum(S|Z|E|O|AE)", "required": true},
    {"name": "tax_rate", "type": "decimal(7,4)", "required": true},
    {"name": "taxable_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "exemption_reason_code", "type": "string(16)", "required": false},
    {"name": "reverse_charge_reference", "type": "string(100)", "required": false}
  ],
  "freshness": "Read when the source invoice is posted; the result is snapshotted on the e-invoice.",
  "fallback": "If VAT is unavailable, UEI accepts the tax category and amounts supplied by ACR or ACP and validates them against the active rule pack."
}
```

#### 2.2.5 TaxpayerMasterView

```json
{
  "name": "TaxpayerMasterView",
  "owner": "Organization and tax master data (external)",
  "purpose": "The legal entity's registered identity for the taxpayer profile and the seller party snapshot.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "tin", "type": "string(10)", "required": false},
    {"name": "trn", "type": "string(15)", "required": false},
    {"name": "corporate_tax_trn", "type": "string(15)", "required": false},
    {"name": "vat_registered", "type": "bool", "required": true},
    {"name": "legal_registration_id", "type": "string(40)", "required": true},
    {"name": "legal_registration_type", "type": "enum(TL|EID|PAS|CD)", "required": true},
    {"name": "authority_name", "type": "string(200)", "required": false},
    {"name": "address", "type": "object", "required": true},
    {"name": "contact", "type": "object", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when a taxpayer profile is created or amended; changes are effective-dated.",
  "fallback": "If master data is unavailable, the E-Invoicing Administrator enters the values manually and records the source as MANUAL; validation still applies."
}
```

#### 2.2.6 BusinessPartnerTaxView

```json
{
  "name": "BusinessPartnerTaxView",
  "owner": "Business partner master data (external)",
  "purpose": "The buyer's or supplier's legal identity, tax registrations and address for party snapshots.",
  "fields": [
    {"name": "partner_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "partner_type", "type": "enum(CUSTOMER|SUPPLIER|BOTH)", "required": true},
    {"name": "trn", "type": "string(15)", "required": false},
    {"name": "tin", "type": "string(10)", "required": false},
    {"name": "legal_registration_id", "type": "string(40)", "required": false},
    {"name": "legal_registration_type", "type": "enum(TL|EID|PAS|CD)", "required": false},
    {"name": "address", "type": "object", "required": true},
    {"name": "contact", "type": "object", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read at validation; the e-invoice keeps an immutable snapshot.",
  "fallback": "If unavailable, validation is blocked with UEI-E-031 unless the values were supplied in the invoice payload and approved manually."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Business meaning |
|---|---|---|
| TaxpayerProfile → AspProfile | 1 : 0..1 active | A legal entity appoints exactly one ASP for sending and receiving at any time. |
| TaxpayerProfile → PeppolIdentity | 1 : 1..* | The taxpayer has a seller participant identity, plus buyer identities where it receives. |
| BuyerInvoicingProfile → PeppolIdentity | 1 : 0..1 active | A buyer's readiness determines which endpoint is used. |
| EInvoice → EInvoiceParty | 1 : 2..4 | Seller and buyer always; beneficiary and delivery party when the scenario requires. |
| EInvoice → EInvoiceLine | 1 : 1..* | At least one line; no maximum imposed by this specification. |
| EInvoice → EInvoiceTax | 1 : 1..* | One breakdown row per tax category and rate. |
| EInvoice → EInvoiceAllowanceCharge | 1 : 0..* | Document-level and line-level allowances and charges. |
| EInvoice → EInvoiceRequest | 1 : 0..* | One request per operation and attempt. |
| EInvoiceRequest → EInvoiceResponse | 1 : 0..* | Responses, including interim status responses and one terminal response. |
| EInvoice → EInvoiceStatusEvent | 1 : 0..* | Immutable history of every status change. |
| EInvoice → EInvoiceException | 1 : 0..* | Open and closed compliance issues. |
| EInvoice (credit note) → CreditNoteReference | 1 : 1 | Every credit note has exactly one reference to its original. |
| CreditNoteReference → EInvoice (original) | * : 1 | Multiple credit notes may correct one original, up to its gross amount. |
| EInvoice → RetentionRecord | 1 : 1 | Every retained object has one active retention schedule. |
| TaxGroupExclusion → EInvoice | 1 : 0..* | The exclusion supports zero or more intra-group documents during the window. |
| SelfBillingAgreement → EInvoice | 1 : 0..* | Self-billed documents require an active agreement. |
| UaeEInvoicingRulePack → EInvoice | 1 : 0..* | Every validated document records the rule-pack version used. |
| EInvoiceRegister → EInvoice | 1 : 0..* | The register includes the documents of the legal entity and tax period. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 UEI-SM-001 — EInvoice document lifecycle

| ID | State | Meaning |
|---|---|---|
| UEI-SM-001 | EInvoice | From preparation to a terminal compliance outcome. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create from ACR/ACP or inbound ASP | Source document is posted or received | Draft | Header, lines, parties and tax rows created; no transmission. |
| Draft | Validate | All mandatory fields, identifiers, arithmetic, dates and relationships pass | Validated | Payload hash frozen; `evt.uei.invoice.validated` published. |
| Draft | Validate | Any check fails | Draft | Exception opened; document cannot be queued. |
| Validated | Submit | ASP production profile active; buyer endpoint resolved | Queued | `EInvoiceRequest` created; `evt.uei.invoice.queued` published. |
| Queued | ASP accepts for transmission | ASP acknowledgement received | Transmitted | Correlation identifier stored; `evt.uei.invoice.transmitted` published. |
| Queued | ASP rejects before transmission | ASP returns a business rejection | Rejected | Exception opened; `evt.uei.invoice.rejected` published. |
| Transmitted | Buyer ASP confirms receipt | Delivery confirmation received | Delivered | Delivery evidence stored; `evt.uei.invoice.delivered` published. |
| Delivered | Buyer or buyer ASP accepts | Acceptance confirmation received | Accepted | Acceptance evidence stored; `evt.uei.invoice.accepted` published. |
| Transmitted, Delivered | Buyer or buyer ASP rejects | Rejection reason received | Rejected | Exception opened; `evt.uei.invoice.rejected` published. |
| Accepted, Delivered, Transmitted | FTA reporting confirmed | Reporting confirmation received | Reported | FTA reference stored; `evt.uei.invoice.reported` published. |
| Rejected | Remediate | A replacement document is validated or a credit note is linked | Corrected | Original remains rejected and immutable; the replacement or credit note is linked; `evt.uei.invoice.corrected` published. |
| Validated, Queued | Cancel before transmission | No successful transmission exists; authority held | Cancelled | Request cancelled; `evt.uei.invoice.cancelled` published. |

Terminal states are `Cancelled` and `Corrected` for the original document. A document in `Reported`
stays `Reported` when a credit note is later issued; the credit note is a new document that carries
the correction and references the original through `CreditNoteReference`. A rejected document is
never edited; it is remediated by a new document or a credit note.

#### 2.4.2 UEI-SM-002 — Transmission attempt lifecycle

| ID | State | Meaning |
|---|---|---|
| UEI-SM-002 | EInvoiceRequest | One submission attempt to the ASP. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create request | Operation authorised and idempotency key unused | Created | Payload hash and correlation identifier recorded. |
| Created | Send to ASP | ASP available | InFlight | Timeout recorded. |
| InFlight | Acknowledgement received | Response is a business acknowledgement | Succeeded | Terminal response stored. |
| InFlight | Rejection received | Response is a business rejection | Failed | Error codes stored; exception opened. |
| InFlight | Timeout reached | No response within the configured timeout | TimedOut | Status query scheduled; no automatic resend with a new UUID. |
| TimedOut | Query status | Status query returns a terminal result | Succeeded or Failed | Result mapped to the document status. |
| Failed | Retry | Retry policy permits and the failure is retryable | Created | New request with the same idempotency key and payload hash, attempt number + 1. |

#### 2.4.3 UEI-SM-003 — Reporting status lifecycle

| ID | State | Meaning |
|---|---|---|
| UEI-SM-003 | Reporting status | Whether tax data has been reported to the FTA. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| NotReady | Document validated and submitted | Exchange request accepted | Pending | Reporting expectation recorded. |
| Pending | Reporting confirmation | FTA confirmation references the document | Reported | FTA reference stored; register count updated. |
| Pending | Reporting failure | ASP reports a rejection or a missing confirmation past the deadline | ReportFailed | Exception opened; remediation required. |
| ReportFailed | Resubmit or correct | Corrected data or a new document is transmitted | Pending | Prior failure retained; new attempt linked. |
| Reported | Credit note reported | Credit note correction reported | Reported | Original remains Reported; credit note carries its own status. |

#### 2.4.4 UEI-SM-004 — Retention lifecycle

| ID | State | Meaning |
|---|---|---|
| UEI-SM-004 | RetentionRecord | From active retention to approved disposal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create schedule | Document or evidence retained | Active | Base end date calculated from the retention basis. |
| Active | Enter extension | Audit, dispute, voluntary disclosure or legal hold recorded | Active or OnHold | Extension end date recalculated; disposal blocked. |
| Active | Reach review window | Within the configured months before the end date | Expiring | Disposal review task raised. |
| Expiring | Dispose | Approval by the Tax and Compliance Manager; no hold; end date passed | Disposed | Disposal certificate retained; content removed or anonymised under policy. |
| Expiring | Extend | New audit, dispute or hold | Active or OnHold | End date extended; disposal cancelled. |
| OnHold | Release hold | Hold released by the authorised actor | Active | End date recalculated from the remaining obligations. |

#### 2.4.5 UEI-SM-005 — Taxpayer and ASP onboarding lifecycle

| ID | State | Meaning |
|---|---|---|
| UEI-SM-005 | Taxpayer and ASP onboarding | Readiness to send and receive in production. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create taxpayer profile | Legal entity and TIN known | Draft | Phase and deadline calculated. |
| Draft | Select ASP | ASP accreditation verified | Selected | One-ASP check performed. |
| Selected | Contract | Appointment evidence recorded | Contracted | Appointment date and contract reference stored. |
| Contracted | Test onboarding | Test exchange succeeds | TestReady | Test evidence stored. |
| TestReady | Production onboarding | Production credentials and participant identity confirmed | Production | Go-live gate passed. |
| Production | Suspend | Accreditation lapse, breach or compliance instruction | Suspended | New submissions blocked; existing documents remain visible. |
| Suspended | Reinstate or offboard | Remediation or replacement ASP | Production or Offboarded | ASP change evidence retained. |

The table is the combined onboarding readiness. Each entity records the state it owns:
`TaxpayerProfile.status` uses `Draft`, `Active`, `Suspended` and `Offboarded`, and becomes `Active`
when the ASP reaches `Production` and the go-live gate passes. `AspProfile.status` uses `Selected`,
`Contracted`, `TestReady`, `Production`, `Suspended` and `Offboarded`.

#### 2.4.6 UEI-SM-006 — Exception lifecycle

| ID | State | Meaning |
|---|---|---|
| UEI-SM-006 | EInvoiceException | A compliance issue from opening to closure. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open | A validation, rejection, timeout or reconciliation failure occurs | Open | Owner and due date assigned. |
| Open | Assign and investigate | Owner accepts | InProgress | Investigation notes retained. |
| InProgress | Resolve | Remediation completed and evidence attached | Resolved | Resolution type recorded. |
| Resolved | Close | Tax and Compliance Manager approves | Closed | Closure evidence retained; exception removed from open count. |
| Open, InProgress | Escalate | Due date passed or severity raised | InProgress | Escalation recorded; severity increased. |

#### 2.4.7 UEI-SM-007 — Rule pack lifecycle

| ID | State | Meaning |
|---|---|---|
| UEI-SM-007 | UaeEInvoicingRulePack | Controlled version of the e-invoicing rules. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | A new MoF/PINT AE version must be adopted | Draft | Content loaded and reviewed. |
| Draft | Approve | Tax and Compliance Manager approves; effective date set | Active | Prior pack becomes Retired at the effective date. |
| Active | Retire | A later pack becomes effective | Retired | No new validation uses the retired pack; historical documents keep their reference. |

#### 2.4.8 UEI-SM-008 — Register lifecycle

| ID | State | Meaning |
|---|---|---|
| UEI-SM-008 | EInvoiceRegister | The controlled period population. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open register | Tax period starts | Open | Documents included as they reach Validated or are received. |
| Open | Reconcile | ACR, ACP and VAT comparisons complete | Reconciled | Differences and explanations recorded. |
| Reconciled | Sign off | Tax and Compliance Manager approves; no open high-severity exception | SignedOff | Register frozen; `evt.uei.register.closed` published. |
| SignedOff | Reopen | Authority granted because of a later correction | Reopened | Reason recorded; new sign-off required. |

### 2.5 Key Invariants

1. **One ASP.** A legal entity has at most one ASP profile in `Contracted`, `TestReady` or
   `Production` status at any time, and that profile covers both sending and receiving.
2. **Participant identity.** Every outbound in-scope document has a seller participant identifier
   with scheme `0235` and a 10-digit TIN; every buyer endpoint is either a registered 10-digit TIN or
   one of the three permitted predefined values for the applicable scenario.
3. **Scope gate.** An `EInvoice` with `scope_status` `Excluded` or `OutOfScope` has no
   `EInvoiceRequest` with operation `SEND` and is not counted as transmitted.
4. **No edit after issue.** Once an `EInvoice` leaves `Draft`, its `document_number`, `uuid`, party
   snapshots, lines, tax rows and totals are immutable. A change requires a credit note or a new
   document.
5. **Payload identity.** The hash of the PINT AE payload transmitted for a document is identical on
   every retry; a different payload requires a new UUID.
6. **Arithmetic.** For every `EInvoice`, the line, tax-category and document totals satisfy
   `UEI-CALC-001` to `UEI-CALC-004` exactly, to the currency minor unit.
7. **Tax category consistency.** A line's tax category equals the category of the tax breakdown row
   that contains its taxable amount; a tax category with a zero rate has zero tax.
8. **Credit-note cap.** The sum of credit notes against an original never exceeds the original's
   gross amount; every credit note references an original that was transmitted, delivered or
   reported.
9. **Duplicate prevention.** The tuple (seller TIN, document number, document type code, fiscal year)
   is unique; the UUID is unique across the taxpayer and is never reused.
10. **Status integrity.** Every status change is supported by an immutable `EInvoiceStatusEvent`;
    the current status equals the status after the latest event in business sequence.
11. **Reporting traceability.** A document is `Reported` only with an FTA confirmation reference or
    an ASP confirmation that explicitly states FTA reporting success.
12. **Exception coverage.** A rejected, failed or timed-out document has an open exception until a
    remediation outcome is recorded.
13. **Retention.** Every e-invoice, response and register has a retention schedule; a record is not
    disposed of before `retention_end_date` or while `legal_hold` is true.
14. **Register completeness.** A signed-off register includes every in-scope document whose tax
    point falls in the period, regardless of its current exchange status; rejected documents remain
    in the register with their status.
15. **No posting.** UEI creates no journal entry and changes no ledger balance; ACR and ACP own all
    receivable, payable and tax postings.
16. **Cross-period correction.** A credit note issued in a later tax period adjusts the later
    period's register and reporting population; it does not rewrite the signed-off original period.

These invariants are checked at entry (1, 2, 4, 9), at validation (3, 6, 7, 8), at each status
transition (5, 10, 11, 12, 14), and continuously by the register and retention controls (13, 16).
Invariant 15 is a design constraint verified at acceptance.

---

## 3. Functional Requirements

Priorities use MoSCoW. Every requirement states a business decision, not an interaction. Acceptance
criteria are business-observable and include at least one positive and one failure path.

### 3.1 Scope and Applicability

#### UEI-FR-001 — Determine whether a transaction is in scope

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist, E-Invoicing Administrator
- **Statement:** The module shall determine, for every candidate invoice or credit note, whether the
  underlying business transaction is within the UAE Electronic Invoicing System, using the supplier
  and buyer type matrix: business-to-business, business-to-government, government-to-business and
  government-to-government are in scope; business-to-consumer, consumer-to-business,
  consumer-to-government and consumer-to-consumer are out of scope.
- **Preconditions:** The seller and buyer party types are known or can be derived from master data.
- **Trigger:** An ACR or ACP document is posted, or an inbound document is received.
- **Inputs:** Seller type, buyer type, buyer VAT registration status, buyer TIN, transaction nature.
- **Outcome:** The `EInvoice` has `scope_status` `InScope` with `exclusion_reason` `NONE`, or
  `OutOfScope` with the applicable reason.
- **Rules:** UEI-BR-001, UEI-BR-002
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01, EXT-UEI-MDM-01
- **Acceptance criteria:**
  1. Given a VAT-registered supplier and a VAT-registered business buyer, when a taxable consulting
     invoice of AED 10,000.00 is posted, then the document is `InScope` and proceeds to validation.
  2. Given a supplier and a buyer that is a government entity, when an invoice of AED 25,000.00 is
     posted, then the document is `InScope` as a B2G transaction.
  3. Given a supplier that is a government entity and a business buyer, when an invoice is posted,
     then the document is `InScope` as a G2B transaction.
  4. Given a buyer that is a natural person not carrying on business, when a sale of AED 1,050.00 is
     posted, then the document is `OutOfScope` with reason `B2C`, no transmission request exists, and
     the VAT tax-invoice obligation remains with ACR.
  5. Given that the buyer's business status cannot be established and the buyer has no TRN or TIN,
     when the document is evaluated, then the module records a `SCOPE_AMBIGUITY` exception and does
     not transmit the document.

#### UEI-FR-002 — Record an out-of-scope document without transmission

- **Priority:** Must
- **Actors:** ACR Specialist, Tax and Compliance Manager
- **Statement:** The module shall retain out-of-scope documents in a separate non-transmitted
  population with their exclusion reason and evidence, and shall not create a send request for them.
- **Preconditions:** The document has been classified `OutOfScope` or `Excluded`.
- **Trigger:** Scope determination completes with an exclusion.
- **Inputs:** Document identifiers, exclusion reason, supporting evidence reference.
- **Outcome:** The document is visible in the exclusion report; the transmission counter does not
  include it.
- **Rules:** UEI-BR-002, UEI-BR-031
- **Interfaces:** EXT-UEI-ACR-01
- **Acceptance criteria:**
  1. Given a B2C sale of AED 1,050.00, when the document is recorded, then it appears in UEI-RPT-013
     with reason `B2C` and no `EInvoiceRequest` exists.
  2. Given an excluded document, when an actor attempts to force transmission, then the module
     rejects the attempt with UEI-E-002 and retains the excluded status.
  3. Given a reclassification of an excluded document to in scope with approval, when the
     reclassification is recorded, then a new compliance record is created and the original
     exclusion evidence is retained.

#### UEI-FR-003 — Apply the tax-group temporary exclusion

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Tax and Compliance Manager
- **Statement:** The module shall treat a business transaction between members of the same VAT tax
  group as an excluded transaction for the 24-month period starting 1 January 2027 and ending
  31 December 2028, and shall treat the same transaction as in scope from 1 January 2029.
- **Preconditions:** Both parties' tax-group membership and TRNs are recorded and effective-dated.
- **Trigger:** Scope determination for a document where seller and buyer are legal entities.
- **Inputs:** Tax group identifier, member legal entities, counterparty TRN, document date.
- **Outcome:** `scope_status` is `Excluded` with reason `TAX_GROUP_TEMPORARY` and a reference to the
  applicable `TaxGroupExclusion`, or `InScope` outside the window.
- **Rules:** UEI-BR-003
- **Interfaces:** EXT-UEI-MDM-01
- **Acceptance criteria:**
  1. Given two members of the same tax group, when an invoice dated 2027-02-10 for AED 50,000.00 is
     posted, then it is `Excluded` with reason `TAX_GROUP_TEMPORARY` and is not transmitted.
  2. Given the same two members, when an invoice dated 2029-01-15 for AED 50,000.00 is posted, then
     it is `InScope` and must be transmitted.
  3. Given a group member selling to an external customer on 2027-02-10, when the invoice is posted,
     then it is `InScope`; the exclusion does not extend to transactions outside the group.
  4. Given a claimed group relationship that cannot be evidenced, when the document is evaluated,
     then the module raises a `SCOPE_AMBIGUITY` exception instead of applying the exclusion.
  5. Given a tax-group invoice dated 2028-12-31, when it is evaluated, then it is `Excluded`; the
     same parties' invoice dated 2029-01-01 is `InScope`.

#### UEI-FR-004 — Apply the implementation phase, voluntary mode and other exclusions

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Tax and Compliance Manager
- **Statement:** The module shall determine the mandatory go-live date from the legal entity's
  revenue and entity type, permit voluntary operation before that date, and apply the non-tax-group
  exclusions for sovereign government activity, eligible airline passenger and goods transport, and
  exempt or zero-rated financial services.
- **Preconditions:** The taxpayer profile contains revenue, accounting period and entity type.
- **Trigger:** Taxpayer profile creation or amendment, annual revenue update, or scope evaluation.
- **Inputs:** Revenue amount, entity type, transaction nature, aviation documents, financial-service
  classification.
- **Outcome:** The profile carries the correct phase and go-live date; excluded transactions carry
  the applicable reason.
- **Rules:** UEI-BR-004, UEI-BR-005, UEI-BR-006
- **Interfaces:** EXT-UEI-MDM-01
- **Acceptance criteria:**
  1. Given revenue of AED 75,000,000.00 for the most recent accounting period, when the profile is
     activated, then the phase is `PHASE_1`, the ASP appointment deadline is 2026-10-30 and the
     go-live date is 2027-01-01.
  2. Given revenue of AED 20,000,000.00, when the profile is activated, then the phase is `PHASE_2`,
     the ASP appointment deadline is 2027-03-31 and the go-live date is 2027-07-01.
  3. Given a government entity, when the profile is activated, then the phase is `PHASE_3` with an
     ASP appointment deadline of 2027-03-31 and a go-live date of 2027-10-01.
  4. Given a phase-2 taxpayer operating voluntarily from 2026-08-01, when a document is validated,
     then it is transmitted under voluntary mode and no penalty exposure is recorded before the
     mandatory date.
  5. Given a government entity acting in a sovereign capacity and not in competition with the
     private sector, when the transaction is evaluated, then it is `Excluded` with reason
     `SOVEREIGN`.
  6. Given an exempt financial service, when the transaction is evaluated, then it is `Excluded` with
     reason `FINANCIAL_SERVICES`; a standard-rated financial service to a resident customer remains
     in scope even where it also qualifies as a zero-rated export.

### 3.2 Taxpayer and ASP Onboarding

#### UEI-FR-005 — Maintain the taxpayer e-invoicing profile

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Master Data Steward
- **Statement:** The module shall maintain one effective-dated taxpayer profile per legal entity with
  legal name, TIN, TRN where registered, VAT and Corporate Tax registration status, taxpayer type,
  revenue, accounting period, implementation mode, phase, ASP appointment deadline and go-live date.
- **Preconditions:** The legal entity exists and its tax registrations are evidenced.
- **Trigger:** Onboarding of a legal entity, annual revenue update, or registration change.
- **Inputs:** Legal entity data, TIN, TRN, revenue, accounting period, entity type.
- **Outcome:** An Active `TaxpayerProfile` with a calculated phase and deadline.
- **Rules:** UEI-BR-004, UEI-BR-008
- **Interfaces:** EXT-UEI-MDM-01
- **Acceptance criteria:**
  1. Given a TIN of `1234567890` and a VAT TRN of `123456789012003`, when the profile is saved, then
     the TIN is accepted and matches the first ten digits of the TRN.
  2. Given a TIN that does not match the first ten digits of the supplied TRN, when the profile is
     saved, then the module rejects it with UEI-E-006.
  3. Given a VAT-registered entity with no TRN, when the profile is saved, then the module rejects it
     with UEI-E-006.
  4. Given a revenue change from AED 45,000,000.00 to AED 55,000,000.00 effective 2027-01-01, when
     the new accounting period is recorded, then the phase changes to `PHASE_1` from the effective
     date and the prior profile remains as history.

#### UEI-FR-006 — Enforce the one-ASP rule

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Tax and Compliance Manager
- **Statement:** The module shall permit at most one ASP to be appointed by a legal entity for both
  sending and receiving, and shall reject a second ASP appointment or an appointment that covers
  only one direction while an active ASP exists.
- **Preconditions:** The ASP's accreditation is recorded and valid.
- **Trigger:** ASP selection, replacement or offboarding.
- **Inputs:** ASP name, accreditation identifier, appointment date, contract reference, sending and
  receiving scope.
- **Outcome:** One `AspProfile` in an active state; the prior ASP is `Offboarded`.
- **Rules:** UEI-BR-007
- **Interfaces:** EXT-UEI-ASP-01, EXT-UEI-ASP-02
- **Acceptance criteria:**
  1. Given no active ASP, when an accredited ASP is appointed with sending and receiving enabled,
     then the profile reaches `Contracted`.
  2. Given an active ASP, when a second ASP is appointed, then the module rejects it with UEI-E-010
     and the original appointment is unchanged.
  3. Given an ASP appointment with sending enabled and receiving disabled, when it is saved, then
     the module rejects it with UEI-E-010 because the one-ASP rule covers both directions.
  4. Given a replacement ASP, when the existing ASP is offboarded with evidence and the new ASP is
     contracted, then the new ASP becomes the only active profile from the replacement date.

#### UEI-FR-007 — Onboard the ASP through test and production

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Tax and Compliance Manager
- **Statement:** The module shall record the ASP's accreditation validity, test onboarding, production
  onboarding and go-live gate, and shall block production submission until the ASP profile is in
  `Production`.
- **Preconditions:** An ASP profile exists with appointment evidence.
- **Trigger:** Test completion, production credential confirmation, or accreditation change.
- **Inputs:** Test evidence reference, production onboarding confirmation, accreditation dates.
- **Outcome:** The ASP profile moves through `Contracted`, `TestReady` and `Production`; a blocked
  profile prevents queuing.
- **Rules:** UEI-BR-007, UEI-BR-032
- **Interfaces:** EXT-UEI-ASP-01
- **Acceptance criteria:**
  1. Given a contracted ASP with successful end-to-end test exchange, when production onboarding is
     confirmed, then the profile reaches `Production` and the go-live gate passes.
  2. Given an ASP profile in `TestReady`, when a production submission is attempted, then the module
     rejects it with UEI-E-011 and the document stays `Validated`.
  3. Given an accreditation that expired on 2027-06-30, when a submission is attempted on 2027-07-01,
     then the module blocks submission with UEI-E-009 and raises a `VALIDATION_FAILURE` exception.

#### UEI-FR-008 — Maintain the participant identifier and notify the ASP of changes

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Master Data Steward
- **Statement:** The module shall maintain the taxpayer's seller participant identifier as scheme
  `0235` followed by the 10-digit TIN, validate buyer participant identifiers, and record the
  written notification to the ASP of any change to registered data within five business days of
  confirmation by the FTA.
- **Preconditions:** The taxpayer profile and the party master data are active.
- **Trigger:** Onboarding, TIN change, address or legal-name change, or buyer readiness update.
- **Inputs:** TIN, endpoint value, change confirmation date, notification evidence.
- **Outcome:** Active `PeppolIdentity` records and a notification record with a due date.
- **Rules:** UEI-BR-008, UEI-BR-009
- **Interfaces:** EXT-UEI-MDM-01, EXT-UEI-ASP-02
- **Acceptance criteria:**
  1. Given a seller TIN of `1234567890`, when the seller identity is created, then the participant
     identifier is `0235:1234567890`.
  2. Given a 15-digit TRN entered as the participant identifier, when validation runs, then the
     module rejects it with UEI-E-012 and states that only the 10-digit TIN is permitted.
  3. Given a registered address change confirmed by the FTA on 2027-03-01, when the change is
     recorded, then the ASP notification due date is 2027-03-08 and the notification is tracked to
     completion.
  4. Given a notification not completed by the due date, when the daily control runs, then a
     `MISSING_MASTER_DATA` exception is opened and the compliance monitoring report shows the overdue
     notification.

### 3.3 Document Categories and Identity

#### UEI-FR-009 — Determine the document category and type code

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist, E-Invoicing Administrator
- **Statement:** The module shall assign exactly one PINT AE document category and type code from
  the transaction's VAT treatment and billing arrangement: tax invoice `380`, tax credit note `381`,
  self-billed tax invoice `389`, self-billed tax credit note `261`, commercial invoice `480`, or
  commercial credit note `81`.
- **Preconditions:** The transaction's VAT treatment and the billing arrangement are known.
- **Trigger:** Document creation from ACR or ACP, or receipt of an inbound document.
- **Inputs:** VAT treatment, seller VAT registration, self-billing agreement, document direction.
- **Outcome:** `document_category` and `document_type_code` are set consistently.
- **Rules:** UEI-BR-010, UEI-BR-031
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01
- **Acceptance criteria:**
  1. Given a taxable supply by a VAT-registered seller, when the invoice is created, then the
     category is `TAX_INVOICE` and the type code is `380`.
  2. Given a supply consisting entirely of exempt items by a VAT-registered seller, when the invoice
     is created, then the category is `COMMERCIAL_INVOICE` and the type code is `480`.
  3. Given an active self-billing agreement between two VAT registrants, when the buyer issues the
     document, then the type code is `389` for an invoice and `261` for a credit note.
  4. Given a request to record a debit note as a PINT AE document, when the category is determined,
     then the module rejects it with UEI-E-013 and explains that PINT AE has no debit-note type;
     a price increase requires a new invoice or a credit note and reissue.

#### UEI-FR-010 — Assign and protect the invoice number and UUID

- **Priority:** Must
- **Actors:** ACR Specialist, E-Invoicing Administrator
- **Statement:** The module shall preserve the source invoice or credit-note number, validate its
  uniqueness for the seller TIN, document type and fiscal year, and assign or preserve a UUID that
  is unique across the taxpayer and is never reused.
- **Preconditions:** The source document number and issue date are known.
- **Trigger:** Document creation or validation.
- **Inputs:** Document number, document type code, fiscal year, UUID.
- **Outcome:** A unique document number and UUID recorded immutably on the `EInvoice`.
- **Rules:** UEI-BR-012, UEI-BR-013
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01
- **Acceptance criteria:**
  1. Given an ACR invoice number `INV-2027-00142`, when the e-invoice is created, then the same number
     is preserved and the UUID is recorded once.
  2. Given an existing `INV-2027-00142` for the same seller and type in the same fiscal year, when a
     second document with that number and a different UUID is validated, then the module rejects it
     with UEI-E-019 and identifies the existing document.
  3. Given a replay of the same UUID with the same payload, when validation runs, then the module
     returns the original result and creates no second document.
  4. Given a UUID already used by a different document number, when validation runs, then the module
     rejects it with UEI-E-019.

#### UEI-FR-011 — Support self-billing and reject unsupported document forms

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist, Tax and Compliance Manager
- **Statement:** The module shall permit self-billed electronic invoices and credit notes only where
  the supplier and buyer are both VAT registrants and an active self-billing agreement covers the
  transaction, and shall reject debit notes, proforma invoices, statements of account, receipts and
  other documents that are not PINT AE invoice or credit-note categories.
- **Preconditions:** A self-billing agreement is recorded or the document's category is known.
- **Trigger:** Document creation, inbound receipt, or category validation.
- **Inputs:** Self-billing agreement, both parties' VAT status, document category.
- **Outcome:** A self-billed document is validated with the agreement reference; an unsupported form
  is rejected.
- **Rules:** UEI-BR-011, UEI-BR-014
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01
- **Acceptance criteria:**
  1. Given an active agreement and both parties VAT-registered, when a self-billed tax invoice is
     created, then it validates with type code `389` and the agreement reference.
  2. Given a supplier that is not VAT-registered, when self-billing is attempted, then the module
     rejects it with UEI-E-014.
  3. Given an expired self-billing agreement, when the document date is outside the agreement, then
     the module rejects it with UEI-E-014.
  4. Given a debit note or a proforma invoice, when it is submitted as an e-invoice, then the module
     rejects it with UEI-E-013.

### 3.4 PINT AE Data

#### UEI-FR-012 — Capture the mandatory seller, buyer and beneficiary party data

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist, Master Data Steward
- **Statement:** The module shall capture the mandatory party fields for the seller, the buyer, and
  where applicable the beneficiary and delivery party: legal name, TRN or TIN, tax scheme, legal
  registration identifier and type, authority name, address, city, country subdivision, country
  code, contact data and participant identifier.
- **Preconditions:** Party master data is available or manual entry is authorised.
- **Trigger:** Document creation or party snapshot validation.
- **Inputs:** Seller, buyer, beneficiary and delivery party data from master data or the source
  document.
- **Outcome:** Immutable `EInvoiceParty` snapshots for each role; the 11 seller fields and 9 buyer
  fields required by the mandatory-field list are populated.
- **Rules:** UEI-BR-015, UEI-BR-016, UEI-BR-029
- **Interfaces:** EXT-UEI-MDM-01, EXT-UEI-ACR-01, EXT-UEI-ACP-01
- **Acceptance criteria:**
  1. Given a VAT-registered seller and a UAE business buyer, when the invoice is created, then the
     seller carries its 15-digit TRN and the buyer carries its TRN, address and `0235` participant
     identifier.
  2. Given a seller that is not VAT-registered, when the invoice is created, then the seller carries
     its 10-digit TIN in the tax-registration-identifier field and no VAT TRN.
  3. Given a buyer that has not implemented e-invoicing, when the invoice is created for a standard
     B2B sale, then the buyer endpoint is `0235:9900000098` and a fallback tax invoice is flagged.
  4. Given a Free Zone transaction, when the beneficiary differs from the buyer, then the beneficiary
     legal name, identifier and address are captured in addition to the buyer's.
  5. Given a buyer electronic address that is missing and no permitted predefined scenario applies,
     when validation runs, then the module rejects the document with UEI-E-015.

#### UEI-FR-013 — Capture invoice lines, tax breakdown and document totals

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist
- **Statement:** The module shall capture for every line the line identifier, item name and
  description, quantity, unit of measure, unit price, gross price, price base quantity, line net
  amount, line allowance and charge amounts, tax category and rate, line tax amount and line total,
  and shall derive the document totals and tax breakdown from them.
- **Preconditions:** At least one line and one tax treatment exist.
- **Trigger:** Document creation or validation.
- **Inputs:** Line data, tax categories and rates, allowances and charges, paid amount.
- **Outcome:** Lines and tax rows that satisfy the arithmetic invariants; the five document-total
  fields and four tax-breakdown fields are populated.
- **Rules:** UEI-BR-017, UEI-BR-018, UEI-CALC-001, UEI-CALC-002, UEI-CALC-003
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01, EXT-UEI-VAT-01
- **Acceptance criteria:**
  1. Given a line of 100 units at AED 12.50 with no discount, when the line is captured, then the
     line net amount is AED 1,250.00 and the standard-rate tax is AED 62.50.
  2. Given lines in categories `S`, `Z` and `E`, when the tax breakdown is built, then there are
     three rows, the `Z` and `E` rows have zero tax, and the sum of the taxable amounts equals the
     tax-exclusive total.
  3. Given a document-level charge of AED 100.00, when totals are derived, then the charge is added
     to the tax-exclusive amount and is included in the taxable base of the applicable category.
  4. Given a line quantity of zero, when the line is captured, then the module rejects it with
     UEI-E-016.

#### UEI-FR-014 — Capture payment terms, references and scenario flags

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist
- **Statement:** The module shall capture the payment due date, payment means, payment terms, the
  eight-position invoice transaction type flags, preceding-invoice references, delivery information
  where applicable, and the credit-note reason code where the document is a credit note.
- **Preconditions:** The commercial terms and the scenario are known.
- **Trigger:** Document creation or validation.
- **Inputs:** Due date, payment means, transaction flags, references, delivery and customs data,
  credit-note reason.
- **Outcome:** The scenario and reference fields required by the applicable PINT AE rules are
  populated and consistent with the document category.
- **Rules:** UEI-BR-010, UEI-BR-021
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01
- **Acceptance criteria:**
  1. Given a standard domestic sale, when the document is created, then the transaction type code is
     `00000000`.
  2. Given an export where the receiver is not registered in Peppol, when the document is created,
     then the transaction type code has the export flag set and the buyer endpoint is
     `0235:9900000099`.
  3. Given a credit note for a price reduction, when the document is created, then a reason code and
     a preceding-invoice reference are mandatory.
  4. Given a deemed supply with no buyer, when the document is created, then the buyer endpoint is
     `0235:9900000097` and the transaction type code has the deemed-supply flag set.

#### UEI-FR-015 — Generate the PINT AE XML

- **Priority:** Must
- **Actors:** E-Invoicing Administrator
- **Statement:** The module shall generate a PINT AE XML document from the validated e-invoice data,
  with the applicable specification identifier, business process type, document type code, UUID,
  mandatory fields, tax breakdown and totals, and shall retain the generated payload and its hash as
  evidence.
- **Preconditions:** The document is `Validated`.
- **Trigger:** Submission to the ASP or a request to produce the payload.
- **Inputs:** Validated `EInvoice` and the active rule pack.
- **Outcome:** A complete PINT AE XML payload with a stable hash, retained against the request.
- **Rules:** UEI-BR-018, UEI-BR-030, UEI-BR-032
- **Interfaces:** EXT-UEI-ASP-01
- **Acceptance criteria:**
  1. Given a validated standard tax invoice, when the payload is generated, then it carries the
     specification identifier `urn:peppol:pint:billing-1@ae-1`, the business process type
     `urn:peppol:bis:billing`, type code `380` and the document UUID.
  2. Given the same validated document, when the payload is generated twice, then the two payloads
     have the same hash and no field differs.
  3. Given a rule pack that does not contain the document type code, when generation is attempted,
     then the module rejects it with UEI-E-030.
  4. Given a generated payload, when it is retained, then the XML, its hash, the rule-pack version
     and the generation timestamp are available to the auditor.

### 3.5 Validation Before Transmission

#### UEI-FR-016 — Validate mandatory fields

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist, E-Invoicing Administrator
- **Statement:** The module shall validate the applicable mandatory-field set before transmission:
  51 fields for an electronic tax invoice and 49 for a commercial electronic invoice, grouped as
  invoice details, seller details, buyer details, document totals, tax breakdown and invoice line.
- **Preconditions:** The document is in `Draft`.
- **Trigger:** Validation request or submission attempt.
- **Inputs:** `EInvoice`, `EInvoiceLine`, `EInvoiceParty`, `EInvoiceTax` and the rule pack.
- **Outcome:** A pass, or a rejection listing every missing or invalid field with its group and
  field identifier.
- **Rules:** UEI-BR-015, UEI-BR-016, UEI-BR-030
- **Interfaces:** EXT-UEI-ASP-01
- **Acceptance criteria:**
  1. Given a complete electronic tax invoice, when validation runs, then all 51 fields are present
     and the document becomes `Validated`.
  2. Given a commercial electronic invoice with the 49 required fields, when validation runs, then
     it passes and the two additional AED line-amount fields of the tax-invoice list are not
     required.
  3. Given a tax invoice missing the buyer electronic address, when validation runs, then the module
     rejects it with UEI-E-015 and lists the field as `Buyer electronic address` in the buyer group.
  4. Given a VAT-registered seller missing its TRN, when validation runs, then the module rejects it
     with UEI-E-015 and the message states that the seller tax identifier is required.
  5. Given five missing fields across three groups, when validation runs, then all five are reported
     in one result and no request is created.

#### UEI-FR-017 — Validate tax and participant identifiers

- **Priority:** Must
- **Actors:** Master Data Steward, E-Invoicing Administrator
- **Statement:** The module shall validate that a TRN is 15 numeric digits, a TIN is 10 numeric
  digits, a TIN matches the first ten digits of the seller's TRN where both exist, a participant
  identifier uses scheme `0235` with a 10-digit value or a permitted predefined value, and a
  predefined endpoint is used only in its prescribed scenario.
- **Preconditions:** Identifier values are present on the document or in master data.
- **Trigger:** Validation.
- **Inputs:** TRN, TIN, participant scheme and value, transaction type flags, buyer readiness.
- **Outcome:** Valid identifiers, or a rejection naming the invalid identifier and the rule.
- **Rules:** UEI-BR-008, UEI-BR-015, UEI-BR-016
- **Interfaces:** EXT-UEI-MDM-01
- **Acceptance criteria:**
  1. Given TRN `123456789012003` and TIN `1234567890`, when validation runs, then both are accepted
     and the participant identifier is `0235:1234567890`.
  2. Given a TRN containing 14 digits or a letter, when validation runs, then the module rejects it
     with UEI-E-006.
  3. Given endpoint `0235:9900000098` on an export where the receiver is not in Peppol, when
     validation runs, then the module rejects it with UEI-E-012 and requires `0235:9900000099`.
  4. Given endpoint `0235:9900000097` on a standard sale with a buyer, when validation runs, then
     the module rejects it with UEI-E-012 because the deemed-supply endpoint does not apply.
  5. Given a buyer with no participant identifier and no applicable predefined scenario, when
     validation runs, then the module rejects it with UEI-E-015.

#### UEI-FR-018 — Validate arithmetic and totals

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist
- **Statement:** The module shall recalculate every line net amount, line tax amount, tax-category
  subtotal, document tax-exclusive amount, document tax amount, tax-inclusive amount, rounding
  amount and payable amount, and shall reject a document whose recorded values differ from the
  recalculated values by more than zero in the document currency minor unit.
- **Preconditions:** Lines, tax rows and totals are present.
- **Trigger:** Validation.
- **Inputs:** Quantities, prices, allowances, charges, tax rates, totals.
- **Outcome:** A pass, or a rejection naming the failing equation and both values.
- **Rules:** UEI-BR-017, UEI-BR-018, UEI-CALC-001 to UEI-CALC-004
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01
- **Acceptance criteria:**
  1. Given lines of AED 1,234.56, AED 2,345.67 and AED 3,456.78 at 5%, when validation runs, then
     the tax-exclusive total is AED 7,037.01, the tax is AED 351.85, the tax-inclusive total is
     AED 7,388.86 and the document passes.
  2. Given a recorded tax of AED 351.84 for that document, when validation runs, then the module
     rejects it with UEI-E-018 and reports the expected AED 351.85.
  3. Given a line net amount of AED 1,250.00 and a recorded line tax of AED 62.49 at 5%, when
     validation runs, then the module rejects it with UEI-E-018.
  4. Given a payable amount that includes a rounding adjustment of AED 0.02, when validation runs,
     then the document passes only if the rounding amount is disclosed and the payable amount equals
     the tax-inclusive amount less paid amount plus the rounding amount.

#### UEI-FR-019 — Detect duplicates

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, ACR Specialist
- **Statement:** The module shall detect a duplicate before transmission by checking the UUID and the
  combination of seller TIN, document number, document type code and fiscal year across the
  configured lookback period, and shall treat an identical replay as idempotent rather than as a new
  document.
- **Preconditions:** The document has a number, type and UUID.
- **Trigger:** Validation and submission.
- **Inputs:** UUID, seller TIN, document number, type code, fiscal year, payload hash.
- **Outcome:** A duplicate rejection, an idempotent replay result, or a unique document.
- **Rules:** UEI-BR-012, UEI-BR-013, UEI-BR-034
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01
- **Acceptance criteria:**
  1. Given seller TIN `1234567890`, number `INV-2027-00142`, type `380` and fiscal year 2027 already
     existing, when a second document uses the same tuple with a new UUID, then the module rejects it
     with UEI-E-019.
  2. Given the same tuple and the same UUID and payload, when the document is replayed, then the
     module returns the original result and creates no second document or request.
  3. Given the same invoice number in a different fiscal year, when validation runs, then the
     document is accepted because the uniqueness scope is the fiscal year.
  4. Given a duplicate detected after the original was rejected, when the duplicate check runs, then
     the module permits a replacement only with a new number and UUID and links it to the rejected
     original.

#### UEI-FR-020 — Validate dates, deadlines and document relationships

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist, Tax and Compliance Manager
- **Statement:** The module shall validate that the issue date is not in the future beyond the
  configured tolerance, that the tax point date is consistent with the issue date, that transmission
  occurs within the statutory deadline, that a credit note references an eligible original, and that
  a self-billed document is covered by an active agreement on the document date.
- **Preconditions:** Dates and references are present.
- **Trigger:** Validation and submission.
- **Inputs:** Issue date, supply date, tax point date, business transaction date, original reference,
  agreement period, deadline basis.
- **Outcome:** A pass, or a rejection naming the date or relationship failure and the deadline.
- **Rules:** UEI-BR-019, UEI-BR-021, UEI-BR-014, UEI-CALC-005
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01
- **Acceptance criteria:**
  1. Given a business transaction date of 2027-01-04 and a VAT-registrant issuer, when the document
     is validated on 2027-01-15, then the transmission deadline is 2027-01-18 and the document is
     inside the deadline.
  2. Given the same transaction validated on 2027-02-01, when the deadline check runs, then the
     module raises a `TIMEOUT` exception with UEI-E-021 and requires an approved late-transmission
     remediation.
  3. Given a credit note that references a cancelled original, when validation runs, then the module
     rejects it with UEI-E-022 because the original is not eligible for correction.
  4. Given a credit note dated earlier than its original invoice, when validation runs, then the
     module rejects it with UEI-E-022.
  5. Given a self-billed invoice dated outside the agreement's effective period, when validation
     runs, then the module rejects it with UEI-E-014.

### 3.6 Exchange and FTA Reporting

#### UEI-FR-021 — Submit a validated document to the ASP

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, ACR Specialist
- **Statement:** The module shall submit every validated, in-scope document to the appointed ASP with
  a unique correlation identifier and an idempotency key, and shall record the submission as a
  request with its payload hash.
- **Preconditions:** The document is `Validated`; the ASP profile is `Production`; the buyer endpoint
  is resolved.
- **Trigger:** Submission request or automatic submission on validation.
- **Inputs:** Validated `EInvoice`, PINT AE payload, ASP profile, correlation identifier.
- **Outcome:** An `EInvoiceRequest` in `Created` or `InFlight`; the document moves to `Queued`.
- **Rules:** UEI-BR-007, UEI-BR-028
- **Interfaces:** EXT-UEI-ASP-01
- **Acceptance criteria:**
  1. Given a validated in-scope invoice, when submission runs, then a request exists with operation
     `SEND`, a unique correlation identifier and the document payload hash, and the document is
     `Queued`.
  2. Given an excluded document, when submission runs, then no request is created and UEI-E-002 is
     reported.
  3. Given an ASP profile that is not in `Production`, when submission runs, then the module rejects
     it with UEI-E-011 and the document remains `Validated`.
  4. Given the same request replayed with the same idempotency key, when submission runs, then the
     module returns the existing request and creates no second submission.

#### UEI-FR-022 — Record delivery and acceptance

- **Priority:** Must
- **Actors:** E-Invoicing Administrator
- **Statement:** The module shall record ASP acknowledgements, transmission, delivery to the buyer's
  ASP, and buyer acceptance or rejection, and shall update the document status only from a
  confirmation that references the document's UUID or correlation identifier.
- **Preconditions:** A request is in flight or a status confirmation is received.
- **Trigger:** ASP or buyer confirmation.
- **Inputs:** Response type, status code, correlation identifier, UUID, message text.
- **Outcome:** Status `Transmitted`, `Delivered`, `Accepted` or `Rejected`, with a status event and
  retained evidence.
- **Rules:** UEI-BR-028
- **Interfaces:** EXT-UEI-ASP-02
- **Acceptance criteria:**
  1. Given an ASP acknowledgement for a queued invoice, when the response is recorded, then the
     document becomes `Transmitted` and the ASP message identifier is stored.
  2. Given a delivery confirmation from the buyer's ASP, when it is recorded, then the document
     becomes `Delivered`.
  3. Given an acceptance confirmation, when it is recorded, then the document becomes `Accepted`.
  4. Given a rejection after acceptance, when it is recorded, then the document remains `Accepted`,
     a `BUYER_REJECTION` exception is opened as a dispute, and a status override requires Tax and
     Compliance Manager approval.
  5. Given a confirmation whose UUID does not match the document, when it is recorded, then the
     module rejects it with UEI-E-023 and changes no status.

#### UEI-FR-023 — Record the FTA reporting outcome

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Tax and Compliance Manager
- **Statement:** The module shall record the FTA reporting confirmation or failure for each document,
  store the FTA reference, and set the reporting status to `Reported` or `ReportFailed` without
  changing the exchange status.
- **Preconditions:** The document has been transmitted or delivered.
- **Trigger:** ASP reporting confirmation or failure notice.
- **Inputs:** Reporting response, FTA reference, failure reason, confirmation timestamp.
- **Outcome:** `reporting_status` updated; the register reported count updated.
- **Rules:** UEI-BR-028
- **Interfaces:** EXT-UEI-ASP-02
- **Acceptance criteria:**
  1. Given a reporting confirmation with FTA reference `FTA-2027-00001234`, when it is recorded, then
     `reporting_status` is `Reported` and the reference is retained.
  2. Given a reporting failure, when it is recorded, then `reporting_status` is `ReportFailed`, a
     `REPORTING_FAILURE` exception is opened with UEI-E-020, and the exchange status is unchanged.
  3. Given no reporting confirmation within the configured reporting deadline after transmission,
     when the control runs, then the document is flagged as overdue and appears in UEI-RPT-016.
  4. Given a duplicate reporting confirmation, when it is recorded, then the module treats it as
     idempotent and does not increment the reported count twice.

#### UEI-FR-024 — Retry failed transmissions without changing identity

- **Priority:** Must
- **Actors:** E-Invoicing Administrator
- **Statement:** The module shall retry only retryable transmission failures, using the same UUID,
  document number and payload hash, up to the configured number of attempts, and shall raise an
  exception when the attempts are exhausted or the failure is not retryable.
- **Preconditions:** A request is `Failed` or `TimedOut`.
- **Trigger:** Retry policy or a status query result.
- **Inputs:** Failure classification, attempt count, next attempt time, timeout.
- **Outcome:** A new attempt with the same identity, or an open exception with the failure evidence.
- **Rules:** UEI-BR-028, UEI-CALC-005
- **Interfaces:** EXT-UEI-ASP-01, EXT-UEI-ASP-02
- **Acceptance criteria:**
  1. Given a transient ASP failure on attempt 1, when the retry policy runs, then attempt 2 uses the
     same UUID and payload hash and the request history shows both attempts.
  2. Given three failed attempts against a maximum of three, when the policy runs, then no fourth
     attempt is made and a `TIMEOUT` exception is opened with UEI-E-021.
  3. Given a rejection caused by an invalid mandatory field, when the failure is classified, then it
     is not retryable and the document returns to remediation without a resend.
  4. Given a timeout, when the status query returns success, then the request becomes `Succeeded` and
     no duplicate transmission is recorded.

#### UEI-FR-025 — Receive inbound electronic invoices

- **Priority:** Must
- **Actors:** ACP Specialist, E-Invoicing Administrator
- **Statement:** The module shall receive purchase invoices and credit notes delivered through the
  ASP, validate the received PINT AE document, store it as an inbound `EInvoice`, deliver it to ACP
  with a receipt confirmation, and record an unmatched inbound exception where ACP does not record
  the document within the configured period.
- **Preconditions:** The ASP receiving capability is active and the taxpayer's buyer participant
  identity is registered.
- **Trigger:** Inbound document delivery from the ASP.
- **Inputs:** PINT AE payload, supplier identity, buyer identity, ASP delivery metadata.
- **Outcome:** An inbound `EInvoice` linked to the ACP document, or an unmatched inbound record.
- **Rules:** UEI-BR-016, UEI-BR-028
- **Interfaces:** EXT-UEI-ASP-01, EXT-UEI-ACP-01, EXT-UEI-ACP-02
- **Acceptance criteria:**
  1. Given a valid inbound tax invoice from a supplier, when it is received, then it is stored,
     validated, delivered to ACP, and a receipt confirmation is returned to the ASP.
  2. Given an inbound document that fails mandatory-field validation, when it is received, then the
     module returns a rejection with the field errors and does not deliver it to ACP as a valid
     invoice.
  3. Given an inbound document with no matching ACP invoice after the configured matching window,
     when the control runs, then an `UNMATCHED_INBOUND` exception is opened.
  4. Given the same inbound UUID delivered twice, when the second delivery is received, then the
     module returns the original receipt confirmation and creates no duplicate.

### 3.7 Corrections and Remediation

#### UEI-FR-026 — Issue a credit note against an original

- **Priority:** Must
- **Actors:** ACR Specialist, Tax and Compliance Manager
- **Statement:** The module shall create a credit note only with a reference to an eligible original
  document, a permitted reason code, and corrected amounts that do not exceed the original's
  remaining creditable amount, and shall require approval above the configured threshold.
- **Preconditions:** The original is `Transmitted`, `Delivered`, `Accepted` or `Reported`; the
  credit-note reason is known.
- **Trigger:** ACR credit-note posting or a correction request.
- **Inputs:** Original document, correction type, reason code, corrected net, tax and gross amounts.
- **Outcome:** A validated credit note with a `CreditNoteReference`; the original remains unchanged.
- **Rules:** UEI-BR-021, UEI-CALC-007
- **Interfaces:** EXT-UEI-ACR-01
- **Acceptance criteria:**
  1. Given an original invoice of AED 10,500.00, when a partial credit note of AED 2,100.00 is
     validated, then the remaining creditable amount is AED 8,400.00 and the credit note is queued.
  2. Given the same original, when a second credit note of AED 9,000.00 is validated, then the module
     rejects it with UEI-E-024 because it exceeds the remaining AED 8,400.00.
  3. Given a full credit note for AED 10,500.00, when it is validated, then the remaining creditable
     amount is AED 0.00 and the correction type is `FULL`.
  4. Given a credit note without a reason code, when validation runs, then the module rejects it with
     UEI-E-022.
  5. Given a credit note of AED 12,000.00 against an original of AED 20,000.00 and a configured
     approval threshold of AED 10,000.00, when it is submitted by the ACR Specialist, then it cannot
     be transmitted until the Tax and Compliance Manager approves it.

#### UEI-FR-027 — Remediate a rejected invoice

- **Priority:** Must
- **Actors:** ACR Specialist, E-Invoicing Administrator, Tax and Compliance Manager
- **Statement:** The module shall remediate a rejected document by correction and reissue with a new
  document number and UUID, or by a credit note where the original was delivered, and shall close
  the exception only when the replacement has been accepted or reported.
- **Preconditions:** The document is `Rejected` and an exception is open.
- **Trigger:** Rejection resolution.
- **Inputs:** Rejection reason, corrected data, replacement document, evidence.
- **Outcome:** A linked replacement or credit note; the original remains rejected and immutable.
- **Rules:** UEI-BR-020, UEI-BR-022
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ASP-01
- **Acceptance criteria:**
  1. Given a rejected invoice because the buyer TRN was wrong, when a replacement is created with a
     corrected TRN, a new number and a new UUID, then the replacement is transmitted and the
     original remains `Rejected`.
  2. Given a rejected invoice that was already delivered to the buyer, when remediation is chosen,
     then a credit note is issued against the original and a new invoice is issued.
  3. Given a replacement that is still queued, when an actor attempts to close the exception, then
     the module blocks closure with UEI-E-026.
  4. Given a replacement accepted and reported, when the exception is closed, then the closure
     records the replacement reference and the approving actor.

#### UEI-FR-028 — Prohibit editing an issued document and manage disputes

- **Priority:** Must
- **Actors:** ACR Specialist, E-Invoicing Administrator, Tax and Compliance Manager
- **Statement:** The module shall prevent any change to the number, UUID, parties, lines, tax, totals
  or payload of a document after it leaves `Draft`, and shall record a buyer dispute or a manual
  status correction as an exception with approval and audit evidence.
- **Preconditions:** The document has reached `Validated` or later.
- **Trigger:** Edit attempt, buyer rejection, or manual status correction.
- **Inputs:** Requested change, reason, approving actor, evidence.
- **Outcome:** The change is refused, or an approved status event and exception are recorded without
  altering the payload.
- **Rules:** UEI-BR-020, UEI-BR-033
- **Interfaces:** EXT-UEI-ASP-02
- **Acceptance criteria:**
  1. Given a `Validated` invoice, when an actor attempts to change a line amount, then the module
     rejects the change with UEI-E-025 and the payload is unchanged.
  2. Given a `Reported` invoice, when an actor attempts to delete it, then the module refuses and
     retains the document and its evidence.
  3. Given a buyer rejection after delivery, when the dispute is recorded, then an exception is
     opened and the document status is not silently changed to `Cancelled`.
  4. Given a manual status correction approved by the Tax and Compliance Manager, when it is
     recorded, then a `STATUS_CORRECTED` event stores the before and after status, the reason and the
     approver.

### 3.8 Master Data for E-Invoicing

#### UEI-FR-029 — Maintain buyer e-invoicing readiness

- **Priority:** Should
- **Actors:** Master Data Steward, E-Invoicing Administrator
- **Statement:** The module shall maintain each buyer's onboarding status, participant identifier and
  fallback tax-invoice requirement, shall refresh readiness from the ASP or buyer confirmation at
  the configured interval, and shall apply the fallback treatment where the buyer is not onboarded.
- **Preconditions:** The buyer is an active business partner.
- **Trigger:** Invoice validation, buyer master-data change, or readiness refresh.
- **Inputs:** Buyer onboarding status, participant identifier, verification date and source.
- **Outcome:** An active `BuyerInvoicingProfile` that determines the endpoint and the fallback
  treatment.
- **Rules:** UEI-BR-016, UEI-BR-029
- **Interfaces:** EXT-UEI-MDM-01, EXT-UEI-ASP-02
- **Acceptance criteria:**
  1. Given a buyer confirmed as onboarded with TIN `9876543210`, when the invoice is validated, then
     the endpoint is `0235:9876543210`.
  2. Given a buyer confirmed as not onboarded, when a standard B2B invoice is validated, then the
     endpoint is `0235:9900000098` and the fallback tax-invoice flag is set.
  3. Given a buyer whose readiness is unknown and whose endpoint cannot be resolved, when validation
     runs, then the module blocks transmission with UEI-E-015.
  4. Given a readiness verification older than the configured validity period, when validation runs,
     then the module raises a data-quality warning and requires refresh before the next period close.

#### UEI-FR-030 — Snapshot party and tax data on the document

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist
- **Statement:** The module shall snapshot the seller, buyer, beneficiary, delivery party, tax
  categories, rates, legal names, registrations, addresses and participant identifiers used on the
  document at validation, and shall not rewrite the snapshot when master data later changes.
- **Preconditions:** The document is being validated.
- **Trigger:** Validation.
- **Inputs:** Current master data and the source document values.
- **Outcome:** Immutable `EInvoiceParty` and `EInvoiceTax` records with a snapshot timestamp and
  source.
- **Rules:** UEI-BR-015, UEI-BR-032
- **Interfaces:** EXT-UEI-MDM-01
- **Acceptance criteria:**
  1. Given a buyer address change on 2027-03-01 after an invoice was validated on 2027-02-20, when
     the original invoice is viewed, then it still shows the February address.
  2. Given a new invoice validated after the change, when it is viewed, then it shows the March
     address.
  3. Given a tax-rate change in the rule pack, when a historical invoice is viewed, then its
     snapshotted rate and tax amount are unchanged.
  4. Given manual entry of a party because master data was unavailable, when the snapshot is saved,
     then the source is recorded as `MANUAL` with the approving actor.

### 3.9 Reconciliation

#### UEI-FR-031 — Reconcile the register to ACR

- **Priority:** Must
- **Actors:** Tax and Compliance Manager, ACR Specialist
- **Statement:** The module shall reconcile, for each legal entity and tax period, the outbound
  e-invoice register to the posted ACR sales invoices and credit notes by count, net amount, tax
  amount and gross amount, and shall report every difference with its document-level cause.
- **Preconditions:** The tax period is closed in ACR or the reconciliation is run on demand.
- **Trigger:** Period-end reconciliation.
- **Inputs:** Register totals, ACR posted-document totals, document-level exception reasons.
- **Outcome:** A reconciled register or an explained difference list; unexplained differences block
  sign-off.
- **Rules:** UEI-BR-026, UEI-BR-027, UEI-CALC-008
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACR-02
- **Acceptance criteria:**
  1. Given 100 ACR invoices with net AED 250,000.00 and tax AED 12,500.00, when the register contains
     the same 100 documents, then counts and totals agree and the register can be reconciled.
  2. Given 101 ACR invoices and 100 register documents, when reconciliation runs, then the missing
     invoice is listed with its ACR document number and a `VALIDATION_FAILURE` exception is opened.
  3. Given a tax difference of AED 0.01, when reconciliation runs, then the difference is reported
     and cannot be signed off unless an approved rounding explanation is recorded.
  4. Given a credit note posted in the following period against a prior-period invoice, when both
     periods are reconciled, then the credit note is counted in the later period and the original
     period is not rewritten.

#### UEI-FR-032 — Reconcile inbound e-invoices to ACP

- **Priority:** Must
- **Actors:** ACP Specialist, Tax and Compliance Manager
- **Statement:** The module shall reconcile inbound e-invoices to ACP purchase invoices and credit
  notes by supplier TIN, document number, UUID, tax amount and gross amount, and shall report
  inbound documents without an ACP record, ACP records without an inbound e-invoice, and value
  differences.
- **Preconditions:** Inbound documents exist for the period and ACP is available or an ACP extract is
  imported.
- **Trigger:** Period-end reconciliation or an inbound matching request.
- **Inputs:** Inbound register, ACP documents, supplier identifiers, amounts.
- **Outcome:** Matched pairs, unmatched inbound, unmatched ACP and value differences.
- **Rules:** UEI-BR-026, UEI-BR-027
- **Interfaces:** EXT-UEI-ACP-01, EXT-UEI-ACP-02
- **Acceptance criteria:**
  1. Given an inbound e-invoice for AED 5,250.00 matched to an ACP invoice for AED 5,250.00, when
     reconciliation runs, then the pair is matched and no exception is raised.
  2. Given an inbound e-invoice with no ACP record, when reconciliation runs, then an
     `UNMATCHED_INBOUND` exception is opened with the supplier and document number.
  3. Given an ACP invoice whose supplier says an e-invoice was issued but no inbound document exists,
     when reconciliation runs, then a missing-inbound exception is opened.
  4. Given an inbound document of AED 5,250.00 and an ACP invoice of AED 5,200.00, when reconciliation
     runs, then the AED 50.00 difference is reported and cannot be signed off without an approved
     explanation.

#### UEI-FR-033 — Reconcile e-invoice tax to the VAT return

- **Priority:** Must
- **Actors:** Tax and Compliance Manager
- **Statement:** The module shall compare the output tax of outbound e-invoices and the input tax of
  inbound e-invoices for the tax period to the corresponding VAT return amounts, and shall report
  differences by cause: excluded B2C supplies, exempt or out-of-scope supplies, documents outside
  the e-invoicing system, timing differences, and unresolved items.
- **Preconditions:** The VAT return for the period is available or its box amounts are entered.
- **Trigger:** VAT return preparation or period-end reconciliation.
- **Inputs:** Register tax totals, VAT return output and input tax amounts, cause classifications.
- **Outcome:** A reconciled tax position or a difference report with causes and owners.
- **Rules:** UEI-BR-026, UEI-BR-027, UEI-BR-031
- **Interfaces:** EXT-UEI-VAT-01, EXT-UEI-VAT-02
- **Acceptance criteria:**
  1. Given outbound tax of AED 12,500.00 and a VAT return output tax of AED 12,500.00, when
     reconciliation runs, then the difference is zero and the result is recorded.
  2. Given outbound tax of AED 12,500.00 and a return amount of AED 12,000.00, when reconciliation
     runs, then the AED 500.00 difference is reported and blocked from sign-off until explained.
  3. Given B2C sales of AED 21,000.00 that are outside the e-invoicing system but inside the VAT
     return, when reconciliation runs, then the difference is explained by the B2C cause and does not
     block sign-off.
  4. Given an in-scope invoice transmitted after the period end but with a tax point inside the
     period, when reconciliation runs, then the timing difference is disclosed and the return
     treatment is flagged for the Tax and Compliance Manager.

### 3.10 Retention and Disposal

#### UEI-FR-034 — Calculate the retention period

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Internal Auditor
- **Statement:** The module shall calculate a retention end date for every e-invoice, response,
  register and audit evidence: five years following the tax period for a taxable person, five years
  from the end of the calendar year of creation for a non-taxable person, and seven years from the
  end of the calendar year of creation for real estate records.
- **Preconditions:** The document or evidence exists and the taxpayer's retention basis is known.
- **Trigger:** Document validation, inbound receipt, register sign-off, or evidence creation.
- **Inputs:** Tax period, creation date, taxpayer type, real-estate indicator.
- **Outcome:** A `RetentionRecord` with the basis, start date and base end date.
- **Rules:** UEI-BR-023, UEI-CALC-006
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a taxable person's invoice issued 2026-11-15 in the November 2026 monthly tax period,
     when retention is calculated, then the base end date is 2031-11-30.
  2. Given a non-taxable person's invoice created 2026-11-15, when retention is calculated, then the
     base end date is 2031-12-31.
  3. Given a real-estate record created 2026-11-15, when retention is calculated, then the base end
     date is 2033-12-31.
  4. Given a document with no identifiable tax period, when retention is calculated, then the module
     blocks the calculation with UEI-E-027 and requires the tax period to be supplied.

#### UEI-FR-035 — Apply audit, dispute and legal-hold extensions

- **Priority:** Must
- **Actors:** Tax and Compliance Manager, Internal Auditor
- **Statement:** The module shall extend retention by four years where an FTA dispute, an ongoing tax
  audit, or an FTA notification of an intended audit applies, by one year from the submission of a
  voluntary disclosure made in the fifth year, and indefinitely while a legal hold is in force.
- **Preconditions:** A `RetentionRecord` exists and an extension event is recorded.
- **Trigger:** Audit notification, dispute opening, voluntary disclosure, legal hold, or their
  closure.
- **Inputs:** Event type, event date, closure date, hold reference, authority.
- **Outcome:** A recalculated `retention_end_date` and a retention status of `Active` or `OnHold`.
- **Rules:** UEI-BR-024, UEI-BR-025, UEI-CALC-006
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a base end date of 2031-11-30 and an FTA audit notification recorded on 2029-03-10, when
     the extension is applied, then the retention end date becomes 2035-11-30.
  2. Given the same base and a voluntary disclosure submitted on 2031-05-01, when the extension is
     applied, then the retention end date becomes 2032-05-01.
  3. Given a legal hold recorded on 2030-01-15, when the daily control runs, then the record status is
     `OnHold`, no disposal is possible, and the hold reference is visible.
  4. Given an audit still open at 2035-11-30, when the daily control runs, then the hold continues
     until twelve months after closure and the extension is recorded, not silently ignored.

#### UEI-FR-036 — Dispose of records only with authority

- **Priority:** Must
- **Actors:** Tax and Compliance Manager, Internal Auditor
- **Statement:** The module shall permit disposal of a retained record only after its retention end
  date, with no legal hold, with the approval of the Tax and Compliance Manager, and shall retain a
  disposal certificate and the register evidence required for audit.
- **Preconditions:** The retention end date has passed and the record is in `Expiring`.
- **Trigger:** Disposal request or scheduled disposal review.
- **Inputs:** Retention record, hold status, approval, disposal method.
- **Outcome:** Status `Disposed`, a disposal certificate, and an audit event; content is removed or
  anonymised under the retention policy.
- **Rules:** UEI-BR-025
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a retention end date of 2031-11-30, when disposal is requested on 2031-12-01, then it is
     permitted only with the Tax and Compliance Manager's approval and a disposal certificate.
  2. Given disposal requested on 2031-11-30, when the control runs, then the module blocks it with
     UEI-E-027 because the retention end date has not passed.
  3. Given a legal hold on the document, when disposal is requested, then the module blocks it with
     UEI-E-027 and retains the record.
  4. Given a disposed document, when an auditor requests it, then the module shows the disposal
     certificate and the retained metadata without reconstructing the deleted content.

### 3.11 Controls and Rule Management

#### UEI-FR-037 — Enforce segregation of duties

- **Priority:** Must
- **Actors:** Tax and Compliance Manager, Internal Auditor
- **Statement:** The module shall prevent the same actor from creating or validating a document and
  approving its credit note above threshold, approving a manual status override, disposing of
  records, activating a rule pack, or changing the ASP appointment.
- **Preconditions:** Actors are assigned roles.
- **Trigger:** Any approval, override, disposal, rule-pack activation or ASP change.
- **Inputs:** Actor, role, requested action, object.
- **Outcome:** The action is permitted or rejected on segregation grounds.
- **Rules:** UEI-BR-033
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an ACR Specialist who created a credit note above threshold, when the same actor attempts
     to approve it, then the module rejects the approval with UEI-E-028.
  2. Given a different Tax and Compliance Manager, when the approval is recorded, then it succeeds
     and the approver is stored.
  3. Given the E-Invoicing Administrator who proposed an ASP change, when the same actor attempts to
     approve it, then the module rejects it with UEI-E-028.
  4. Given a retention disposal approved by the Tax and Compliance Manager, when the Internal
     Auditor records a review objection, then the disposal is suspended pending resolution.

#### UEI-FR-038 — Retain an immutable audit trail

- **Priority:** Must
- **Actors:** Internal Auditor, Tax and Compliance Manager
- **Statement:** The module shall record an immutable audit event for creation, validation,
  submission, every response, every status change, correction, manual override, rule-pack
  activation, ASP change, retention extension and disposal, with actor, timestamp, before and after
  values, reason and evidence reference.
- **Preconditions:** A controlled action occurs.
- **Trigger:** The action is committed.
- **Inputs:** Actor, action, object, before and after summaries, reason, evidence.
- **Outcome:** An immutable `EInvoiceStatusEvent` or audit event available to the auditor.
- **Rules:** UEI-BR-033
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a status change from `Transmitted` to `Rejected`, when the change is committed, then an
     event records the before and after status, the ASP message code, the timestamp and the evidence.
  2. Given an attempt to modify a retained event, when the change is submitted, then the module
     rejects it and retains the original.
  3. Given a manual override, when it is recorded, then the reason, approver and before/after values
     are visible in UEI-RPT-017.
  4. Given an auditor's evidence request for one invoice, when the request is run, then the module
     produces the payload, all requests and responses, the status history, the exception history and
     the retention record in one evidence package.

#### UEI-FR-039 — Control rule-pack versions

- **Priority:** Must
- **Actors:** E-Invoicing Administrator, Tax and Compliance Manager
- **Statement:** The module shall keep the PINT AE version, mandatory-field version, allowed document
  type codes, tax categories, standard rate and validation rules in an effective-dated rule pack,
  shall require approval before activation, and shall not retroactively revalidate historical
  documents when a new pack is activated.
- **Preconditions:** A new MoF, PINT AE or mandatory-field version must be adopted.
- **Trigger:** Rule-pack creation, approval, effective date, or retirement.
- **Inputs:** Version, content, effective period, source, approver.
- **Outcome:** One Active rule pack per effective date; historical documents keep their original
  pack reference.
- **Rules:** UEI-BR-032
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a new rule pack effective 2027-07-01, when it is approved, then documents validated from
     that date use it and earlier documents keep the prior pack.
  2. Given overlapping active packs for the same date, when activation is attempted, then the module
     rejects it with UEI-E-029.
  3. Given a rule pack without Tax and Compliance Manager approval, when activation is attempted,
     then the module rejects it with UEI-E-029.
  4. Given an active rule pack, when an actor attempts to change its validation rules, then the
     module rejects the change and requires a new version.

### 3.12 Reporting

#### UEI-FR-040 — Provide e-invoice compliance reporting and evidence

- **Priority:** Must
- **Actors:** Tax and Compliance Manager, Internal Auditor, E-Invoicing Administrator
- **Statement:** The module shall provide the reports and inquiries in §8 for the register, status,
  exceptions, validation failures, reconciliation, retention and audit evidence, filterable by legal
  entity, tax period, document type, status, ASP and buyer or supplier.
- **Preconditions:** Documents, statuses and evidence exist for the selected scope.
- **Trigger:** Report request, period-end, or auditor inquiry.
- **Inputs:** Scope filters, period, status, counterparty.
- **Outcome:** A report or evidence package that reconciles to the register and its documents.
- **Rules:** UEI-BR-026
- **Interfaces:** EXT-UEI-ACR-02, EXT-UEI-ACP-02, EXT-UEI-VAT-02
- **Acceptance criteria:**
  1. Given January 2027 outbound documents, when UEI-RPT-001 is run, then it lists each document with
     number, UUID, type, date, counterparty, net, tax, gross, exchange status and reporting status,
     and its totals equal the register totals.
  2. Given open exceptions, when UEI-RPT-003 is run, then each exception shows its type, severity,
     owner, due date and linked document.
  3. Given an auditor request for a period, when the evidence package is produced, then it contains
     the register, the PINT AE payloads, the request and response evidence, the status history and
     the retention records.
  4. Given a filter for a legal entity with no documents, when the report is run, then it returns an
     empty result with the filter stated, not an error.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| UEI-BR-001 | A business transaction is in scope only where the supplier and buyer are a business or a government entity; B2B, B2G, G2B and G2G are in scope and B2C, C2B, C2G and C2C are out of scope. | All documents | Scope determination | UEI-E-001 |
| UEI-BR-002 | An excluded or out-of-scope document shall not be transmitted and shall be retained in the non-transmitted population with its reason. | Excluded documents | Scope determination and submission | UEI-E-002 |
| UEI-BR-003 | A transaction between members of the same VAT tax group is excluded for the 24 months from 2027-01-01 through 2028-12-31 and is in scope from 2029-01-01. | Intra-group documents | Scope determination | UEI-E-003 |
| UEI-BR-004 | The mandatory implementation date is 2027-01-01 for a person with revenue at or above AED 50,000,000, 2027-07-01 for a person below that threshold, and 2027-10-01 for a government entity; the ASP appointment deadlines are 2026-10-30, 2027-03-31 and 2027-03-31 respectively. | Taxpayer profiles | Onboarding and go-live | UEI-E-004 |
| UEI-BR-005 | Sovereign government activity, eligible airline passenger and goods transport, and exempt or zero-rated financial services are excluded only where the stated conditions and documents are evidenced. | Excluded transactions | Scope determination | UEI-E-001 |
| UEI-BR-006 | A person may operate voluntarily from 2026-07-01 before its mandatory date and shall then meet the same technical requirements, without e-invoicing penalties before the mandatory date. | Voluntary taxpayers | Onboarding and submission | UEI-E-004 |
| UEI-BR-007 | A legal entity shall appoint exactly one ASP for both sending and receiving; a second ASP or a one-direction appointment is prohibited while an active ASP exists. | ASP appointments | Onboarding and ASP change | UEI-E-010 |
| UEI-BR-008 | The seller participant identifier is scheme `0235` followed by the 10-digit TIN; the 15-digit TRN is never used as the participant identifier. | All outbound documents | Onboarding and validation | UEI-E-012 |
| UEI-BR-009 | A change to registered data shall be notified in writing to the ASP within five business days of the FTA's confirmation of the change. | Taxpayer profile | On registration change | UEI-E-008 |
| UEI-BR-010 | The document category and type code are: tax invoice `380`, tax credit note `381`, self-billed tax invoice `389`, self-billed tax credit note `261`, commercial invoice `480`, commercial credit note `81`. | All documents | Document creation | UEI-E-013 |
| UEI-BR-011 | Debit notes, proforma invoices, statements of account, receipts and other non-PINT AE forms are not electronic invoices and shall be rejected; a price increase is made by a new invoice or by a credit note and reissue. | All documents | Document creation and validation | UEI-E-013 |
| UEI-BR-012 | The document number is unique for the seller TIN, document type code and fiscal year, and is never reused. | Outbound documents | Validation | UEI-E-019 |
| UEI-BR-013 | The UUID is unique across the taxpayer, is assigned once, and is never reused; a replay of the same UUID and payload is idempotent. | All documents | Validation and submission | UEI-E-019 |
| UEI-BR-014 | Self-billing is permitted only where the supplier and buyer are both VAT registrants and an active written agreement covers the transaction date. | Self-billed documents | Validation | UEI-E-014 |
| UEI-BR-015 | A VAT-registered seller shall carry its 15-digit TRN; a seller not registered for VAT shall carry its 10-digit TIN; either identifier satisfies the mandatory seller tax-identifier rule, and both may be present only when consistent. | All outbound documents | Validation | UEI-E-015 |
| UEI-BR-016 | A buyer endpoint shall be the buyer's registered `0235` plus 10-digit TIN; `0235:9900000098` is used only where the buyer is not subject to the framework, `0235:9900000097` only for a deemed supply, and `0235:9900000099` only for an export where the receiver is not registered in Peppol. | All outbound documents | Validation | UEI-E-015 |
| UEI-BR-017 | A line's tax category is determined by its VAT treatment: `S` standard rate, `Z` zero rate, `E` exempt, `O` out of scope, `AE` domestic reverse charge; the margin scheme is an invoice transaction flag, not a tax category. | All documents | Validation | UEI-E-018 |
| UEI-BR-018 | Tax is calculated per tax category on the tax-exclusive taxable base and stated to two decimal places; the invoice-level rounding amount is the only rounding adjustment, and no separate rounding adjustment is applied at category or line level. Where the configured line basis is used, any residual is allocated to the largest line so that the category total is unchanged. | All documents | Validation | UEI-E-018 |
| UEI-BR-019 | A VAT-registrant issuer shall issue and transmit within 14 calendar days of the date of business transaction under the VAT tax-invoice rule; a non-registrant shall transmit within 14 business days. | Outbound documents | Submission | UEI-E-021 |
| UEI-BR-020 | An issued electronic invoice or credit note is immutable; no field, line, amount or payload may be edited after it leaves `Draft`. | All documents | Any time after validation | UEI-E-025 |
| UEI-BR-021 | A credit note shall reference an eligible original, carry a permitted reason code, and not exceed the original's remaining creditable amount. | Credit notes | Validation | UEI-E-022 |
| UEI-BR-022 | A rejected document is remediated by a replacement with a new number and UUID, or by a credit note where delivery occurred; the original remains rejected. | Rejected documents | Remediation | UEI-E-025 |
| UEI-BR-023 | Retention is five years following the tax period for a taxable person, five years from the end of the creation calendar year for a non-taxable person, and seven years from the end of the creation calendar year for real estate records. | All retained objects | Retention calculation | UEI-E-027 |
| UEI-BR-024 | Retention is extended by four years for an FTA dispute, an ongoing audit or an audit notification, by one year from a voluntary disclosure submitted in the fifth year, and remains on hold until twelve months after closure where the matter is still open at the extended end date. | All retained objects | Retention calculation | UEI-E-027 |
| UEI-BR-025 | No retained record may be disposed of before its retention end date, while a legal hold applies, or without the Tax and Compliance Manager's approval and a disposal certificate. | All retained objects | Disposal | UEI-E-027 |
| UEI-BR-026 | The register shall include every in-scope document whose tax point falls in the period and shall be reconciled to ACR, ACP and the VAT return before sign-off. | Register | Period end | UEI-E-026 |
| UEI-BR-027 | Reconciliation differences are measured in the functional currency to the minor unit; the default tolerance is zero, and any explained difference requires an approved cause code. | Register reconciliation | Period end | UEI-E-026 |
| UEI-BR-028 | A status change requires a confirmation that references the document's UUID or correlation identifier; confirmations are processed idempotently and a terminal status is not downgraded without an approved override. | All documents | Response processing | UEI-E-023 |
| UEI-BR-029 | Where the buyer is not onboarded, the supplier uses the predefined buyer-not-subject endpoint and issues the regular tax invoice required for the buyer's input-tax recovery in addition to the electronic invoice. | Outbound documents | Validation | UEI-E-015 |
| UEI-BR-030 | The electronic invoice is PINT AE XML; no QR code, barcode, PDF, image or unstructured document is an electronic invoice. | All documents | Generation and validation | UEI-E-013 |
| UEI-BR-031 | E-invoicing does not replace the VAT tax-invoice or tax-credit-note obligation; an in-scope taxable person issues the VAT document in electronic form, and the VAT return obligation is unaffected. | All documents | Validation and reporting | UEI-E-013 |
| UEI-BR-032 | Validation and generation use the rule pack effective on the document date; an active rule pack is immutable and historical documents retain their original version. | All documents | Validation and generation | UEI-E-029 |
| UEI-BR-033 | The actor who creates or validates a document shall not approve its credit note above threshold, its manual status override, its disposal, a rule-pack activation or an ASP change; every override requires an independent approver and an audit event. | All controlled actions | Approval | UEI-E-028 |
| UEI-BR-034 | Duplicate detection covers the configured lookback period, which is at least the current and prior fiscal year and defaults to 24 months. | All documents | Validation | UEI-E-019 |

### 4.2 Calculation Rules

#### UEI-CALC-001 — Line net amount

- **Inputs:** `quantity` (decimal, > 0), `price_base_quantity` (decimal, > 0), `unit_price` (money,
  net of item price discount), `line_allowance_amount` (money, >= 0), `line_charge_amount` (money,
  >= 0).
- **Formula:**
  `line_net = ROUND_HALF_UP((quantity / price_base_quantity) * unit_price - line_allowance + line_charge, 2)`
- **Rounding point:** once, at the line net amount, to the invoice currency minor unit (2 for AED).
- **Sign convention:** all amounts on an invoice are non-negative. A reduction is a credit note, not
  a negative invoice line, except where the PINT AE scenario explicitly requires a negative
  allowance.
- **Edge cases:** quantity zero or negative is rejected (UEI-E-016); price base quantity zero is
  rejected; a line net below zero is rejected; a zero-price line is permitted only for a zero-value
  supply with a reason.
- **Worked example:** 100 units at AED 12.50 with a line allowance of AED 50.00 and no charge:
  `100 × 12.50 = 1,250.00`; `1,250.00 − 50.00 = 1,200.00`; line net is AED 1,200.00.

#### UEI-CALC-002 — Tax amount by category and line

- **Inputs:** line net amounts, line tax categories, category rates, document-level allowances and
  charges, configured `tax_rounding_basis` (`DOCUMENT_PER_CATEGORY` default, or `LINE`).
- **Formula:** for each tax category `c` (default):
  `taxable_base(c) = SUM(line_net where category = c) − allocated document allowances + allocated document charges`
  `tax(c) = ROUND_HALF_UP(taxable_base(c) * rate(c) / 100, 2)`
  `document_tax = SUM(tax(c))`
- **Formula (line basis, permitted only where the ASP and rule pack accept it):** for each line,
  `line_tax = ROUND_HALF_UP(line_net * rate / 100, 2)`; `tax(c) = SUM(line_tax)`; if `tax(c)` differs
  from the document-per-category result, the residual is added to the line with the largest
  `line_net` (ties: lowest line number) so that the category total is unchanged.
- **Rounding point:** two decimal places, half-up, per tax category. Line-level rounding is a
  permitted configuration, not the default.
- **Sign convention:** tax amounts are non-negative. A credit note carries positive amounts and
  reduces the original through its own document; it does not use a negative rate or a negative
  category amount.
- **Edge cases:** categories `Z`, `E`, `O` and `AE` always produce zero tax; a missing rate for `S`
  is an error; a document-level allowance is allocated across categories in proportion to their
  line net amounts, with the residual to the largest category.
- **Worked example A (default):** lines AED 1,234.56, AED 2,345.67 and AED 3,456.78, all `S` at 5%.
  Taxable base `= 1,234.56 + 2,345.67 + 3,456.78 = 7,037.01`. Tax `= 7,037.01 × 5% = 351.8505`,
  rounded to AED 351.85. Gross `= 7,037.01 + 351.85 = 7,388.86`.
- **Worked example B (line basis):** three lines of AED 1,000.05 each, `S` at 5%. Document base
  `= 3,000.15`; document tax `= 150.0075`, rounded to AED 150.01. Per-line tax `= 50.0025`, rounded
  to AED 50.00 each, total AED 150.00. Residual AED 0.01 is added to line 1, giving line taxes
  AED 50.01, AED 50.00 and AED 50.00, total AED 150.01.
- **Worked example C (mixed categories):** `S` base AED 7,037.01 at 5% = AED 351.85; `Z` base
  AED 2,000.00 = AED 0.00; `E` base AED 500.00 = AED 0.00. Document tax AED 351.85; tax-exclusive
  total AED 9,537.01; tax-inclusive total AED 9,888.86.

#### UEI-CALC-003 — Document totals

- **Inputs:** line net amounts, document-level allowances, document-level charges, category tax
  amounts.
- **Formula:**
  `tax_exclusive = SUM(line_net) − SUM(document_allowances) + SUM(document_charges)`
  `tax_amount = SUM(tax(c))`
  `tax_inclusive = tax_exclusive + tax_amount`
- **Rounding point:** each component is already at two decimals; the sums are exact and are not
  re-rounded.
- **Sign convention:** document allowances and charges are positive amounts with a direction flag;
  they increase or decrease the taxable base, never the tax rate.
- **Edge cases:** a document allowance greater than the line total is rejected; a charge with no
  taxable category is rejected; the sum of category taxable bases must equal `tax_exclusive` within
  zero.
- **Worked example:** lines total AED 10,000.00; document allowance AED 500.00; document charge
  AED 100.00; tax-exclusive `= 10,000.00 − 500.00 + 100.00 = 9,600.00`; 5% tax `= 480.00`;
  tax-inclusive `= 10,080.00`.

#### UEI-CALC-004 — Rounding and payable amount

- **Inputs:** `tax_inclusive` (money), `paid_amount` (money, >= 0), `rounding_amount` (money,
  normally 0.00).
- **Formula:** `payable = tax_inclusive − paid_amount + rounding_amount`
- **Rounding point:** the payable amount is stated at two decimals; the rounding amount is the
  explicit invoice-level adjustment that reconciles the calculated total to the rounded total.
- **Sign convention:** `rounding_amount` is positive when the payable is rounded up and negative
  when rounded down; its absolute value is at most 0.99 in AED.
- **Edge cases:** a negative payable is rejected; a paid amount greater than the tax-inclusive
  amount is rejected (a refund is a separate credit note); a rounding amount with no disclosed
  reason is rejected.
- **Worked example A:** tax-inclusive AED 10,500.00, paid AED 1,000.00, rounding AED 0.00 → payable
  AED 9,500.00.
- **Worked example B:** tax-inclusive AED 7,388.86, paid AED 0.00, rounding AED 0.14 → payable
  AED 7,389.00. The AED 0.14 is disclosed on the invoice.

#### UEI-CALC-005 — Transmission deadline

- **Inputs:** `business_transaction_date` (date), issuer VAT registration status, configured holiday
  calendar, deadline basis.
- **Formula:**
  - VAT-registered issuer: `deadline = business_transaction_date + 14 calendar days`.
  - Issuer not registered for VAT: `deadline = add_business_days(business_transaction_date, 14)`,
    skipping Saturdays, Sundays and configured federal holidays.
- **Rounding point:** not applicable; the result is a calendar date.
- **Sign convention:** the deadline is inclusive; a submission on the deadline date is on time.
- **Edge cases:** a business-transaction date in the future is rejected; a deadline that falls on a
  weekend or holiday is rolled to the next business day only under the business-day basis; the VAT
  tax-invoice deadline and the e-invoicing deadline are both recorded when they differ.
- **Worked example A:** business transaction on 2027-01-04 (Monday), VAT-registered issuer:
  `2027-01-04 + 14 calendar days = 2027-01-18`.
- **Worked example B:** business transaction on 2027-01-04, non-registrant: 14 business days after
  Monday 2027-01-04 is Monday 2027-01-22 (four days in the first week, five in each of the next two
  weeks).

#### UEI-CALC-006 — Retention end date

- **Inputs:** `tax_period_end` (date), `creation_date` (date), retention basis, extension events,
  legal-hold flag.
- **Formula:**
  - `TAXABLE_PERSON`: `base_end = add_years(tax_period_end, 5)`.
  - `NON_TAXABLE_PERSON`: `base_end = add_years(end_of_calendar_year(creation_date), 5)`.
  - `REAL_ESTATE`: `base_end = add_years(end_of_calendar_year(creation_date), 7)`.
  - `AUDIT` or `DISPUTE`: `extension_end = add_years(base_end, 4)`.
  - `VOLUNTARY_DISCLOSURE`: `extension_end = add_years(disclosure_submission_date, 1)`.
  - `LEGAL_HOLD`: retention continues until the hold is released, then the remaining obligation is
    recalculated.
  - `retention_end = MAX(base_end, extension_end)`.
- **Rounding point:** not applicable; date arithmetic adds whole years. If the anniversary day does
  not exist (29 February), the last day of the month is used.
- **Sign convention:** the end date is the last date on which disposal is still prohibited; disposal
  is permitted from the following day if all other conditions are met.
- **Edge cases:** a missing tax period blocks the calculation (UEI-E-027); an audit still open at the
  extended end date continues under legal hold until twelve months after closure; a voluntary
  disclosure outside the fifth year does not extend the base period.
- **Worked example A:** taxable person, invoice issued 2026-11-15, monthly tax period ending
  2026-11-30 → `2026-11-30 + 5 years = 2031-11-30`.
- **Worked example B:** non-taxable person, document created 2026-11-15 → end of calendar year
  2026-12-31 + 5 years = 2031-12-31.
- **Worked example C:** real-estate record created 2026-11-15 → 2026-12-31 + 7 years = 2033-12-31.
- **Worked example D:** base end 2031-11-30 with an audit notification recorded 2029-03-10 →
  `2031-11-30 + 4 years = 2035-11-30`.
- **Worked example E:** base end 2031-11-30 with a voluntary disclosure submitted 2031-05-01 →
  `2031-05-01 + 1 year = 2032-05-01`, which is later than the base end.

#### UEI-CALC-007 — Credit-note remaining creditable amount

- **Inputs:** original gross amount, prior credit notes against the original, current credit-note
  net and tax amounts.
- **Formula:**
  `current_gross = current_net + current_tax`
  `remaining = original_gross − SUM(prior_credit_note_gross) − current_gross`
- **Rounding point:** each credit-note component is at two decimals; the sum is exact.
- **Sign convention:** all credit-note amounts are positive; the remaining amount is never negative
  for a valid credit note.
- **Edge cases:** a credit note that would make `remaining` negative is rejected (UEI-E-024); a full
  credit note must equal the original gross exactly; tax on a partial credit note is recalculated at
  the original line's rate, not at the current rate.
- **Worked example:** original gross AED 10,500.00; first credit note net AED 2,000.00 and tax
  AED 100.00 → gross AED 2,100.00; remaining `= 10,500.00 − 2,100.00 = 8,400.00`. A second credit
  note of gross AED 9,000.00 would give `8,400.00 − 9,000.00 = −600.00` and is rejected.

#### UEI-CALC-008 — Register reconciliation variance

- **Inputs:** register count and amounts, source count and amounts, approved cause codes.
- **Formula:**
  `amount_variance = register_amount − source_amount`
  `count_variance = register_count − source_count`
  `unexplained_amount = amount_variance − SUM(approved explained amounts)`
- **Rounding point:** compare in the functional currency at two decimals.
- **Sign convention:** positive variance means the register is higher than the source; negative
  means the register is lower.
- **Edge cases:** a zero variance with a non-zero count variance is still a break; a variance within
  the configured tolerance is reported but does not block sign-off only where the tolerance is
  explicitly approved; a cause code without evidence is not an explanation.
- **Worked example:** register net AED 250,000.00 and 100 documents; ACR net AED 249,999.99 and 100
  documents → amount variance AED +0.01, count variance 0. With a zero tolerance the difference is
  unexplained and blocks sign-off.

### 4.3 Validation Rules

The validation sequence is fixed: scope, document identity, party data, line and tax data, totals,
dates and relationships, duplicate check, then transmission readiness. All failures are returned in
one result so that the actor can correct the document in one pass.

| # | Check | Applies to | Rule | Error | Timing |
|---|---|---|---|---|---|
| 1 | Supplier and buyer are business or government entities | All documents | UEI-BR-001 | UEI-E-001 | Scope |
| 2 | Exclusion evidence is present and effective | Excluded documents | UEI-BR-003, UEI-BR-005 | UEI-E-003 | Scope |
| 3 | Tax-group membership and counterparty TRN match | Intra-group documents | UEI-BR-003 | UEI-E-003 | Scope |
| 4 | Taxpayer profile is active and the phase is configured | Outbound documents | UEI-BR-004 | UEI-E-004 | Pre-validation |
| 5 | The document date is on or after the go-live date, or voluntary mode is active | Outbound documents | UEI-BR-006 | UEI-E-004 | Pre-validation |
| 6 | Exactly one active ASP covers sending and receiving | Outbound documents | UEI-BR-007 | UEI-E-010 | Pre-validation |
| 7 | ASP accreditation is valid and production onboarding is complete | Outbound documents | UEI-BR-007 | UEI-E-009, UEI-E-011 | Pre-validation |
| 8 | Registered-data notifications are complete within five business days | Taxpayer profile | UEI-BR-009 | UEI-E-008 | Pre-validation |
| 9 | Document category and type code are a supported pair | All documents | UEI-BR-010, UEI-BR-011 | UEI-E-013 | Entry |
| 10 | Self-billing has an active agreement and both parties are VAT registrants | Self-billed documents | UEI-BR-014 | UEI-E-014 | Entry |
| 11 | Seller tax identifier is present and valid for its registration status | Outbound documents | UEI-BR-015 | UEI-E-015 | Field validation |
| 12 | Buyer endpoint is valid and permitted for the scenario | Outbound documents | UEI-BR-016 | UEI-E-015 | Field validation |
| 13 | All applicable mandatory fields are present | All documents | UEI-BR-015, UEI-BR-016 | UEI-E-015 | Field validation |
| 14 | Document number is unique for seller, type and fiscal year | All documents | UEI-BR-012 | UEI-E-019 | Duplicate check |
| 15 | UUID is unique and not reused | All documents | UEI-BR-013 | UEI-E-019 | Duplicate check |
| 16 | Quantity, price base quantity and unit price are valid | Lines | UEI-CALC-001 | UEI-E-016 | Line validation |
| 17 | Tax category is valid and consistent with the rate | Lines and tax rows | UEI-BR-017 | UEI-E-018 | Tax validation |
| 18 | Line net, line tax, category tax and document totals recalculate exactly | All documents | UEI-BR-018 | UEI-E-018 | Arithmetic |
| 19 | Credit note references an eligible original and a permitted reason | Credit notes | UEI-BR-021 | UEI-E-022 | Relationship |
| 20 | Credit note does not exceed the remaining creditable amount | Credit notes | UEI-CALC-007 | UEI-E-024 | Relationship |
| 21 | Issue date, tax point date and business transaction date are coherent | All documents | UEI-BR-019, UEI-CALC-005 | UEI-E-021 | Date validation |
| 22 | Submission is inside the transmission deadline | Outbound documents | UEI-BR-019 | UEI-E-021 | Submission |
| 23 | Rule pack exists and supports the document type | All documents | UEI-BR-032 | UEI-E-030 | Pre-validation |
| 24 | No unpaid, rejected or cancelled status blocks the correction | Credit notes | UEI-BR-021 | UEI-E-022 | Relationship |

### 4.4 Error Catalog

Errors are grouped by capability. Each error has a business meaning; the message is the business
explanation, not a technical trace.

#### Scope and onboarding

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| UEI-E-001 | Supplier or buyer type cannot be established, or exclusion evidence is missing | "The e-invoicing scope of this transaction cannot be determined from the recorded party data." | Complete the party data or record the exclusion evidence; escalate a genuinely ambiguous case. |
| UEI-E-002 | An excluded or out-of-scope document is submitted for transmission | "This document is outside the UAE e-invoicing system and cannot be transmitted." | Keep it in the non-transmitted population; reclassify only with approval and evidence. |
| UEI-E-003 | Tax-group exclusion claimed without matching membership or counterparty TRN | "Tax-group membership for this transaction is not evidenced; the exclusion cannot be applied." | Correct the group membership or counterparty data, or treat the document as in scope. |
| UEI-E-004 | The legal entity is before its go-live date and not in voluntary mode, or the phase is missing | "Electronic invoicing is not yet enabled for this legal entity on this date." | Correct the profile or enable voluntary mode with approval. |
| UEI-E-006 | TIN or TRN is invalid, inconsistent, or a VAT-registered entity has no TRN | "The taxpayer or party tax identifier is invalid or inconsistent." | Correct the TIN or TRN and revalidate the taxpayer profile. |
| UEI-E-008 | Registered-data change not notified to the ASP within five business days | "The ASP has not been notified of the registered-data change within the required five business days." | Notify the ASP immediately and record the late notification. |
| UEI-E-009 | ASP accreditation is expired or invalid | "The appointed ASP is not accredited for this submission." | Suspend submission, resolve the accreditation, then resubmit. |
| UEI-E-010 | A second ASP or a one-direction ASP appointment is attempted | "Only one Accredited Service Provider may be appointed for both sending and receiving." | Offboard the existing ASP or correct the appointment scope. |
| UEI-E-011 | The ASP is not in production status, or production onboarding is incomplete | "The appointed ASP is not yet ready for production submission." | Complete production onboarding or suspend submission. |

#### Document identity and data

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| UEI-E-012 | Participant identifier is not `0235` plus 10 digits, or a predefined endpoint is used outside its scenario | "The participant identifier is not valid for this transaction." | Correct the TIN or the endpoint and the scenario flag. |
| UEI-E-013 | Document category or type code is unsupported, or a debit note or proforma is submitted | "This document type is not an electronic invoice or credit note under PINT AE." | Use a supported type; issue a new invoice or a credit note and reissue. |
| UEI-E-014 | Self-billing attempted without two VAT registrants or an active agreement | "Self-billing is not permitted for this supplier or for this date." | Use standard billing or correct the agreement. |
| UEI-E-015 | Mandatory field missing, seller tax identifier invalid, or buyer endpoint invalid | "A mandatory field for the electronic invoice is missing or invalid." | Correct the listed field and revalidate. |
| UEI-E-016 | Quantity, price base quantity, unit price or line net is invalid | "The invoice line data is invalid." | Correct the quantity, price or base quantity. |
| UEI-E-018 | Tax category, rate or arithmetic does not reconcile | "The tax category, rate or calculated total does not reconcile." | Correct the category, rate or amount shown in the error. |
| UEI-E-019 | Duplicate document number or UUID | "A document with this number or identifier already exists." | Open the existing document or use a new number and UUID. |
| UEI-E-030 | The active rule pack does not support the document category or type code | "The active e-invoicing rule pack does not support this document type." | Correct the document type or activate a rule pack that supports it. |

#### Exchange and reporting

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| UEI-E-020 | FTA reporting confirmation is missing past the deadline, or reporting failed | "Tax data reporting for this document is not confirmed." | Query the ASP, remediate the reporting failure, and retain the evidence. |
| UEI-E-021 | Transmission deadline exceeded, retries exhausted or a timeout unresolved | "The document was not transmitted or confirmed within the required time." | Investigate the ASP status, remediate late transmission with approval, and record the cause. |
| UEI-E-023 | Response does not reference the document's UUID or correlation identifier, or is out of sequence | "The confirmation does not match this document and was not applied." | Query the ASP for the correct confirmation; retain the mismatched response as evidence. |
| UEI-E-024 | Credit note exceeds the remaining creditable amount | "The credit note exceeds the amount still creditable against the original invoice." | Reduce the credit note or split it across valid originals. |
| UEI-E-025 | Attempt to edit, delete or reissue an issued document with the same identity | "An issued electronic invoice cannot be changed; issue a credit note or a new document." | Use the correction process in UEI-FR-026 or UEI-FR-027. |
| UEI-E-026 | Reconciliation difference is unexplained or an exception is closed without remediation | "The reconciliation or exception is not supported by an approved explanation." | Provide the cause and evidence or complete the remediation. |

#### Corrections, controls and retention

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| UEI-E-022 | Credit note has no eligible original, no reason code, or an invalid correction type | "The credit note does not reference an eligible original or a permitted reason." | Correct the original reference and reason code. |
| UEI-E-027 | Retention or disposal rule blocks the action | "The record cannot be disposed of before its retention end date or while a hold applies." | Wait for the end date, release the hold, or obtain the required approval. |
| UEI-E-028 | Segregation-of-duties conflict | "The same actor cannot perform both steps of this controlled action." | Assign an independent approver. |
| UEI-E-029 | Rule pack activation is unapproved, overlapping or unsupported | "The rule pack cannot be activated in its current form." | Obtain approval, remove the overlap or correct the rule pack content. |
| UEI-E-031 | Required master data is unavailable or was entered manually without approval | "The required party or taxpayer data is unavailable or unapproved." | Restore the master data or approve the manual entry with evidence. |

## 5. Algorithms

Each algorithm states its inputs, outputs, preconditions, postconditions, steps, errors and a worked
example. Money arithmetic uses decimal strings and the currency minor unit. `ROUND_HALF_UP(x, c)`
rounds to `c` decimal places, ties away from zero. `ADD_BUSINESS_DAYS(d, n)` skips Saturdays, Sundays
and configured federal holidays. `ADD_YEARS(d, n)` adds calendar years and uses the last day of the
month when the anniversary does not exist.

### 5.1 UEI-ALG-001 — Determine scope and exclusion

```text
ALGORITHM UEI-ALG-001 — Determine scope and exclusion

INPUT:
  seller: PartyView                  // type BUSINESS or GOVERNMENT
  buyer: PartyView                   // type BUSINESS, GOVERNMENT or CONSUMER
  transaction_date: date
  taxpayer: TaxpayerProfile
  tax_group_membership: list<TaxGroupExclusion>
  exclusion_evidence: list<Evidence>
OUTPUT:
  scope_status: enum(InScope | Excluded | OutOfScope)
  exclusion_reason: enum(NONE | B2C | C2B | C2G | C2C | SOVEREIGN | AIRLINE_PASSENGER |
                         AIRLINE_GOODS_TEMPORARY | FINANCIAL_SERVICES | TAX_GROUP_TEMPORARY |
                         OTHER_MINISTERIAL | PASSIVE_HOLDING_ONLY)
  evidence_required: bool

PRECONDITIONS:
  - seller and buyer types are known
  - transaction_date is a valid calendar date

POSTCONDITIONS:
  - scope_status = InScope  -> exclusion_reason = NONE
  - scope_status = Excluded -> an effective exclusion is evidenced, or an exception is raised
  - scope_status = OutOfScope -> exclusion_reason is B2C, C2B, C2G or C2C

STEPS:
  1. IF seller.type = CONSUMER OR buyer.type = CONSUMER THEN
       RETURN OutOfScope with B2C, C2B, C2G or C2C according to the two party types
  2. IF taxpayer has no business transaction in the period AND revenue is passive-only THEN
       RETURN OutOfScope with PASSIVE_HOLDING_ONLY
  3. IF seller.type = GOVERNMENT AND buyer.type = GOVERNMENT
        AND seller acts in a sovereign capacity
        AND seller is not in competition with the private sector THEN
       RETURN Excluded with SOVEREIGN
  4. IF seller is an airline AND the supply is international passenger transport with an
        electronic ticket, or an ancillary service with an electronic miscellaneous document THEN
       RETURN Excluded with AIRLINE_PASSENGER
  5. IF seller is an airline AND the supply is international goods transport with an airway bill
        AND transaction_date is within 24 months of the system effective date THEN
       RETURN Excluded with AIRLINE_GOODS_TEMPORARY
  6. IF the supply is an exempt or zero-rated financial service within Article 42 of the VAT
        Executive Regulation THEN
       RETURN Excluded with FINANCIAL_SERVICES
  7. IF seller and buyer are members of the same tax group
        AND transaction_date >= 2027-01-01 AND transaction_date <= 2028-12-31
        AND membership is evidenced for both parties THEN
       RETURN Excluded with TAX_GROUP_TEMPORARY
  8. IF any claimed exclusion in steps 3 to 7 lacks effective evidence THEN
       RAISE UEI-E-003 and retain the document as unvalidated
  9. RETURN InScope with NONE

ERRORS:
  - UEI-E-001 if a party type cannot be established
  - UEI-E-003 if the tax-group or other exclusion evidence is missing

EXAMPLE:
  Seller: UAE business, TIN 1234567890. Buyer: natural person, not in business.
  Transaction date: 2027-02-10. Amount: AED 1,050.00.
  -> OutOfScope, reason B2C. No transmission. The VAT tax-invoice obligation remains with ACR.

  Seller: Group member A, TRN 123456789012003. Buyer: Group member B, TRN 987654321098765.
  Transaction date: 2027-02-10. Amount: AED 50,000.00.
  -> Excluded, reason TAX_GROUP_TEMPORARY, until 2028-12-31.
  The same parties on 2029-01-15 -> InScope.
```

### 5.2 UEI-ALG-002 — Validate mandatory fields and map to PINT AE

```text
ALGORITHM UEI-ALG-002 — Validate mandatory fields and map to PINT AE

INPUT:
  invoice: EInvoice with lines, parties and tax rows
  rule_pack: UaeEInvoicingRulePack
OUTPUT:
  result: enum(PASS | FAIL)
  missing_fields: list<FieldRef>      // group, field identifier, business name
  mapped_document: PINT AE document model

PRECONDITIONS:
  - invoice.document_category is one of the six supported categories
  - rule_pack is Active on invoice.issue_date

POSTCONDITIONS:
  - result = PASS  -> every applicable mandatory field has a non-empty mapped value
  - result = FAIL  -> no transmission request is created and every defect is reported

STEPS:
  1. LET required := rule_pack.mandatory_field_rules
       WHERE category = invoice.document_category
  2. LET required_count := 51 IF invoice is an electronic Tax Invoice
       ELSE 49 IF invoice is a commercial electronic invoice
       ELSE the count in the applicable self-billed rule set
  3. FOR EACH field IN required:
       IF field.condition is not satisfied THEN CONTINUE
       LET value := MAP_FIELD(invoice, field)
       IF value IS NULL OR value = '' THEN
         APPEND FieldRef{field.group, field.id, field.name} TO missing_fields
  4. IF invoice.document_category IN (TAX_INVOICE,TAX_CREDIT_NOTE,
        SELF_BILLED_TAX_INVOICE,SELF_BILLED_TAX_CREDIT_NOTE) THEN
       IF invoice.seller.trn IS NULL AND invoice.seller.tin IS NULL THEN
         APPEND FieldRef{"Seller Details","IBT-031/032","Seller tax identifier"}
  5. IF invoice.buyer.participant_value IS NULL THEN
       APPEND FieldRef{"Buyer Details","IBT-049","Buyer electronic address"}
  6. IF missing_fields is not empty THEN
       RETURN FAIL with missing_fields
  7. LET mapped_document := MAP_TO_PINT_AE(invoice, rule_pack)
  8. RETURN PASS with mapped_document

ERRORS:
  - UEI-E-015 if any mandatory field is missing or invalid
  - UEI-E-030 if the rule pack has no field rules for the document category

EXAMPLE:
  Invoice type 380. Seller has a 15-digit TRN. Buyer legal name and address are present,
  but the buyer electronic address is absent and the buyer is not in a predefined-endpoint
  scenario.
  -> FAIL. missing_fields = [{Buyer Details, IBT-049, Buyer electronic address}].
  No request is created. After the endpoint 0235:9876543210 is added, the same invoice
  passes with 51 required fields for the tax-invoice category.
```

### 5.3 UEI-ALG-003 — Calculate and reconcile tax totals

```text
ALGORITHM UEI-ALG-003 — Calculate and reconcile tax totals

INPUT:
  lines: list<EInvoiceLine>
  document_allowances: list<EInvoiceAllowanceCharge> where line is null and charge = false
  document_charges: list<EInvoiceAllowanceCharge> where line is null and charge = true
  tax_basis: enum(DOCUMENT_PER_CATEGORY | LINE)
OUTPUT:
  tax_rows: list<EInvoiceTax>
  tax_exclusive: money
  tax_amount: money
  tax_inclusive: money
  differences: list<Difference>

PRECONDITIONS:
  - every line has a valid tax category and rate
  - every amount is in the same currency

POSTCONDITIONS:
  - SUM(tax_rows.taxable_amount) = tax_exclusive
  - SUM(tax_rows.tax_amount) = tax_amount
  - tax_inclusive = tax_exclusive + tax_amount
  - the recalculated values equal the recorded values exactly

STEPS:
  1. LET tax_exclusive := SUM(lines.line_net_amount)
       - SUM(document_allowances.amount) + SUM(document_charges.amount)
  2. FOR EACH category c IN DISTINCT(lines.tax_category_code):
       LET base(c) := SUM(lines.line_net_amount WHERE category = c)
       LET base(c) := base(c) - ALLOCATE(document_allowances, c) + ALLOCATE(document_charges, c)
       IF tax_basis = DOCUMENT_PER_CATEGORY THEN
         LET tax(c) := ROUND_HALF_UP(base(c) * rate(c) / 100, 2)
       ELSE
         LET tax(c) := SUM(ROUND_HALF_UP(line.line_net_amount * rate(c) / 100, 2)
                           FOR line WHERE category = c)
         LET residual := ROUND_HALF_UP(base(c) * rate(c) / 100, 2) - tax(c)
         IF residual <> 0 THEN ADD residual TO the tax of the line with the largest line_net
  3. LET tax_amount := SUM(tax(c))
  4. LET tax_inclusive := tax_exclusive + tax_amount
  5. FOR EACH recorded value IN (tax_exclusive, tax_amount, tax_inclusive, each tax row):
       IF recorded value <> recalculated value THEN
         APPEND Difference{field, recorded, recalculated} TO differences
  6. RETURN tax_rows, tax_exclusive, tax_amount, tax_inclusive, differences

ERRORS:
  - UEI-E-018 if any difference is non-zero
  - UEI-E-016 if a line quantity or price is invalid

EXAMPLE:
  Lines: 1,234.56 + 2,345.67 + 3,456.78, all S at 5%.
  tax_exclusive = 7,037.01
  tax_amount = ROUND_HALF_UP(7,037.01 * 0.05, 2) = ROUND_HALF_UP(351.8505, 2) = 351.85
  tax_inclusive = 7,388.86
  Recorded tax 351.84 -> difference 0.01 -> UEI-E-018.
```

### 5.4 UEI-ALG-004 — Detect a duplicate document

```text
ALGORITHM UEI-ALG-004 — Detect a duplicate document

INPUT:
  candidate: EInvoice
  existing_documents: list<EInvoice> within the lookback window
  lookback_months: int                     // default 24
OUTPUT:
  outcome: enum(NEW | DUPLICATE | IDEMPOTENT_REPLAY)
  existing: EInvoice or null

PRECONDITIONS:
  - candidate has a document number, type code, seller TIN and UUID
  - lookback_months >= 12

POSTCONDITIONS:
  - outcome = NEW -> no existing document shares the UUID or the number tuple
  - outcome = DUPLICATE -> an existing document shares the number tuple but not the UUID
  - outcome = IDEMPOTENT_REPLAY -> an existing document shares the UUID and payload hash

STEPS:
  1. LET window_start := candidate.issue_date - lookback_months
  2. LET by_uuid := existing_documents WHERE uuid = candidate.uuid
  3. IF by_uuid is not empty THEN
       IF by_uuid.payload_hash = candidate.payload_hash THEN
         RETURN IDEMPOTENT_REPLAY with by_uuid
       ELSE
         RAISE UEI-E-019
  4. LET by_number := existing_documents
       WHERE seller.tin = candidate.seller.tin
         AND document_number = candidate.document_number
         AND document_type_code = candidate.document_type_code
         AND fiscal_year = candidate.fiscal_year
         AND issue_date >= window_start
  5. IF by_number is not empty THEN
       RETURN DUPLICATE with by_number
  6. RETURN NEW with null

ERRORS:
  - UEI-E-019 if the UUID exists with different content, or the number tuple is duplicated

EXAMPLE:
  Existing: seller TIN 1234567890, INV-2027-00142, type 380, fiscal year 2027, UUID ...a1.
  Candidate: same number and type, UUID ...b2.
  -> DUPLICATE. The candidate is rejected with UEI-E-019 and the existing document is named.
  Candidate: same UUID ...a1 and identical payload hash.
  -> IDEMPOTENT_REPLAY. No second document is created.
```

### 5.5 UEI-ALG-005 — Submit with retry and idempotency

```text
ALGORITHM UEI-ALG-005 — Submit with retry and idempotency

INPUT:
  invoice: EInvoice
  asp: AspProfile
  policy: {max_attempts, retry_interval_minutes, timeout_hours}
  attempt: int
OUTPUT:
  request: EInvoiceRequest
  outcome: enum(SUCCEEDED | FAILED | TIMED_OUT | NOT_RETRYABLE)

PRECONDITIONS:
  - invoice.status = Validated
  - asp.status = Production
  - invoice.payload_hash is stable

POSTCONDITIONS:
  - every attempt uses the same UUID, document number, payload and idempotency key
  - attempt_number increases by exactly 1
  - a non-retryable failure creates no further attempt

STEPS:
  1. LET key := invoice.legal_entity_id + ':' + invoice.uuid + ':SEND'
  2. IF a request with key exists AND status = Succeeded THEN
       RETURN the existing request with SUCCEEDED
  3. LET request := CREATE EInvoiceRequest{key, attempt, payload_hash, timeout_at}
  4. SEND request TO asp
  5. IF response is a business acknowledgement THEN
       SET request.status := Succeeded; RETURN SUCCEEDED
  6. IF response is a business rejection THEN
       SET request.status := Failed
       IF rejection is retryable AND attempt < policy.max_attempts THEN
         WAIT policy.retry_interval_minutes
         RETURN UEI-ALG-005(invoice, asp, policy, attempt + 1)
       ELSE
         RAISE UEI-E-021; RETURN NOT_RETRYABLE
  7. IF no response within policy.timeout_hours THEN
       SET request.status := TimedOut
       QUERY_STATUS(request)
       IF query returns a terminal result THEN map the result and RETURN it
       IF attempt < policy.max_attempts THEN
         RETURN UEI-ALG-005(invoice, asp, policy, attempt + 1)
       ELSE
         RAISE UEI-E-021; RETURN TIMED_OUT

ERRORS:
  - UEI-E-011 if the ASP is not production-ready
  - UEI-E-021 if retries are exhausted or the deadline is exceeded

EXAMPLE:
  Attempt 1 times out after 24 hours. A status query returns no result.
  Attempt 2 uses the same UUID and payload hash and succeeds.
  The request history shows attempts 1 and 2; only one transmission is recorded.
```

### 5.6 UEI-ALG-006 — Map ASP and FTA responses to status

```text
ALGORITHM UEI-ALG-006 — Map ASP and FTA responses to status

INPUT:
  invoice: EInvoice
  request: EInvoiceRequest
  response: EInvoiceResponse
OUTPUT:
  new_document_status: string
  new_reporting_status: string
  event: EInvoiceStatusEvent
  exception: EInvoiceException or null

PRECONDITIONS:
  - response.document_uuid = invoice.uuid AND request.einvoice_id = invoice.einvoice_id
  - response is not older than the current terminal state

POSTCONDITIONS:
  - no terminal status is downgraded without an approved override
  - every applied response creates exactly one status event

STEPS:
  1. IF response.document_uuid <> invoice.uuid OR request.einvoice_id <> invoice.einvoice_id THEN
       RAISE UEI-E-023; RETURN current statuses
  2. IF response.is_terminal AND the request already has a terminal response
        AND response is older THEN
       RETURN current statuses without change
  3. SWITCH response.response_type:
       ACK               -> Transmitted
       RECEIPT           -> Delivered
       STATUS accepted   -> Accepted
       STATUS rejected   -> Rejected; OPEN exception BUYER_REJECTION
       REPORT_CONFIRMATION -> reporting_status := Reported
       REPORT_FAILURE    -> reporting_status := ReportFailed; OPEN exception REPORTING_FAILURE
       NACK              -> Rejected; OPEN exception ASP_REJECTION
  4. IF the new document status is earlier than the current status in the lifecycle order
        AND no approved override exists THEN
       KEEP the current status
  5. CREATE EInvoiceStatusEvent{source, before, after, code, evidence}
  6. RETURN new statuses, event and exception

ERRORS:
  - UEI-E-023 if the response does not match the document, or a later rejection conflicts with
    an accepted status and no override exists

EXAMPLE:
  Invoice is Delivered. Response REPORT_CONFIRMATION with FTA reference FTA-2027-00001234.
  -> document status stays Delivered; reporting_status becomes Reported; one event is created.
  A later delivery confirmation for the same document is ignored as out of order.
```

### 5.7 UEI-ALG-007 — Reference and allocate a credit note

```text
ALGORITHM UEI-ALG-007 — Reference and allocate a credit note

INPUT:
  credit_note: EInvoice
  original: EInvoice
  prior_credit_notes: list<CreditNoteReference>
  reason_code: string
OUTPUT:
  reference: CreditNoteReference
  remaining: money
  outcome: enum(ACCEPTED | REJECTED)

PRECONDITIONS:
  - original.status IN (Transmitted, Delivered, Accepted, Reported)
  - credit_note.issue_date >= original.issue_date
  - reason_code is in the permitted list

POSTCONDITIONS:
  - reference.corrected_gross = credit_note.net + credit_note.tax
  - remaining = original.gross - SUM(prior and current gross) >= 0
  - original is not modified

STEPS:
  1. IF original.status NOT IN (Transmitted, Delivered, Accepted, Reported) THEN
       RAISE UEI-E-022
  2. IF reason_code is empty or not permitted THEN
       RAISE UEI-E-022
  3. LET current_gross := credit_note.tax_exclusive_amount + credit_note.tax_amount
  4. LET remaining := original.tax_inclusive_amount.amount
       - SUM(prior_credit_notes.corrected_gross_amount) - current_gross
  5. IF remaining < 0 THEN
       RAISE UEI-E-024; RETURN REJECTED
  6. LET reference := CREATE CreditNoteReference{
       original, credit_note, reason_code, current_gross, remaining}
  7. RETURN reference, remaining, ACCEPTED

ERRORS:
  - UEI-E-022 if the original is ineligible or the reason is missing
  - UEI-E-024 if the credit note exceeds the remaining amount

EXAMPLE:
  Original gross 10,500.00. Prior credit notes 0.00. Current credit note net 2,000.00,
  tax 100.00 -> gross 2,100.00. Remaining = 10,500.00 - 2,100.00 = 8,400.00.
  A second credit note of gross 9,000.00 -> remaining = -600.00 -> rejected with UEI-E-024.
```

### 5.8 UEI-ALG-008 — Calculate retention and disposal eligibility

```text
ALGORITHM UEI-ALG-008 — Calculate retention and disposal eligibility

INPUT:
  object: {type, creation_date, tax_period_end}
  basis: enum(TAXABLE_PERSON | NON_TAXABLE_PERSON | REAL_ESTATE)
  extensions: list<Extension>
  legal_hold: bool
  review_date: date
OUTPUT:
  retention_end: date
  status: enum(Active | Expiring | OnHold | Disposable)
  reason: string

PRECONDITIONS:
  - object.creation_date is valid
  - tax_period_end is present for a taxable person

POSTCONDITIONS:
  - retention_end is the latest applicable end date
  - status = Disposable only if review_date >= retention_end and legal_hold = false

STEPS:
  1. SWITCH basis:
       TAXABLE_PERSON     -> base := ADD_YEARS(object.tax_period_end, 5)
       NON_TAXABLE_PERSON -> base := ADD_YEARS(END_OF_YEAR(object.creation_date), 5)
       REAL_ESTATE        -> base := ADD_YEARS(END_OF_YEAR(object.creation_date), 7)
  2. LET end := base
  3. FOR EACH extension IN extensions:
       IF extension.type IN (AUDIT, DISPUTE) THEN
         LET candidate := ADD_YEARS(base, 4)
       ELSE IF extension.type = VOLUNTARY_DISCLOSURE THEN
         LET candidate := ADD_YEARS(extension.submitted_date, 1)
       LET end := MAX(end, candidate)
  4. IF legal_hold THEN
       RETURN end, OnHold, "legal hold in force"
  5. IF review_date >= end THEN
       RETURN end, Disposable, "retention end reached"
  6. IF review_date >= end - 90 days THEN
       RETURN end, Expiring, "within disposal review window"
  7. RETURN end, Active, "retention running"

ERRORS:
  - UEI-E-027 if the tax period is missing or the basis is unknown

EXAMPLE:
  Taxable person, tax period end 2026-11-30 -> base 2031-11-30.
  Audit notification -> +4 years -> 2035-11-30.
  Review on 2035-11-30 with no hold -> Disposable, subject to approval.
```

### 5.9 UEI-ALG-009 — Reconcile the register to a source population

```text
ALGORITHM UEI-ALG-009 — Reconcile the register to a source population

INPUT:
  register_documents: list<EInvoice>
  source_documents: list<SourceDocument>
  tolerance: money                         // default 0.00
OUTPUT:
  matched: list<pair>
  missing_in_register: list<SourceDocument>
  missing_in_source: list<EInvoice>
  value_differences: list<Difference>
  signoff_blocked: bool

PRECONDITIONS:
  - both populations cover the same legal entity and tax period
  - both are expressed in the functional currency

POSTCONDITIONS:
  - every in-scope register document is either matched or reported as missing in source
  - signoff_blocked = true if any unexplained difference exceeds tolerance

STEPS:
  1. FOR EACH source IN source_documents:
       LET candidates := register_documents
         WHERE seller_or_supplier_tin = source.tin
           AND document_number = source.number
           AND document_type = source.type
  2. IF candidates is empty THEN APPEND source TO missing_in_register; CONTINUE
  3. LET match := the candidate with the same UUID, or the single candidate
  4. IF tax_amount <> source.tax_amount OR gross_amount <> source.gross_amount THEN
       APPEND Difference{source, match} TO value_differences
     ELSE APPEND {source, match} TO matched
  5. FOR EACH register document not matched:
       APPEND TO missing_in_source
  6. LET unexplained := value_differences WHERE cause is null
  7. LET signoff_blocked := (missing_in_register not empty)
       OR (missing_in_source not empty)
       OR (ABS(SUM(unexplained.amount)) > tolerance)
  8. RETURN matched, missing_in_register, missing_in_source, value_differences, signoff_blocked

ERRORS:
  - UEI-E-026 if the reconciliation is incomplete or a difference is unexplained

EXAMPLE:
  Register: 100 documents, net 250,000.00, tax 12,500.00.
  ACR: 101 documents, net 252,000.00, tax 12,600.00.
  -> one missing_in_register document (ACR 252,000.00 - 250,000.00 = 2,000.00 net;
     100.00 tax); signoff_blocked = true.
```

## 6. End-to-End Processes

### 6.1 UEI-PROC-001 — Onboard the taxpayer and the ASP

- **Trigger:** A legal entity becomes subject to, or elects, UAE electronic invoicing.
- **Actors:** E-Invoicing Administrator, Tax and Compliance Manager, Master Data Steward.
- **Preconditions:** The legal entity, its TIN and its tax registrations are known.
- **Steps:**
  1. Create or refresh the taxpayer profile: legal name, TIN, TRN, VAT and Corporate Tax status,
     revenue, accounting period, entity type, phase, ASP appointment deadline and go-live date.
  2. Verify the ASP's accreditation and select the single ASP for sending and receiving; record the
     appointment date, contract reference and accreditation evidence.
  3. Complete test onboarding: exchange and report a test invoice end to end.
  4. Complete production onboarding and confirm the seller participant identifier `0235` + TIN.
  5. Verify or record buyer readiness data for the active customer population.
  6. Run the go-live gate: active profile, production ASP, rule pack active, participant identity
     confirmed, no open critical exception.
  7. Record the go-live decision and the responsible approver.
- **Outcome:** The legal entity can validate and transmit in production, with one ASP and a complete
  profile.
- **Exceptions:** Accreditation invalid (UEI-E-009); second ASP (UEI-E-010); participant identifier
  invalid (UEI-E-012); TIN/TRN mismatch (UEI-E-006).
- **Interfaces:** EXT-UEI-MDM-01, EXT-UEI-ASP-01, EXT-UEI-ASP-02.

### 6.2 UEI-PROC-002 — Issue and transmit a sales invoice

- **Trigger:** ACR posts a sales invoice or credit note.
- **Actors:** ACR Specialist, E-Invoicing Administrator, ASP, buyer's ASP, FTA.
- **Preconditions:** The taxpayer is live or in voluntary mode; the ASP is in production; the buyer
  and seller data are available.
- **Steps:**
  1. ACR posts the invoice and sends the sales invoice view to UEI.
  2. UEI determines scope and the document category and type code.
  3. UEI captures the party snapshots, lines, tax breakdown, totals, payment terms and scenario
     flags.
  4. UEI validates mandatory fields, identifiers, arithmetic, duplicates, dates and relationships.
  5. UEI generates the PINT AE XML and freezes the payload hash.
  6. UEI submits the document to the ASP and records the request.
  7. The ASP validates and transmits to the buyer's ASP; both ASPs report tax data to the FTA.
  8. UEI records transmission, delivery, acceptance or rejection, and the FTA reporting outcome.
  9. UEI includes the document in the open register for the tax period.
- **Outcome:** The invoice has a complete exchange and reporting status and is in the register.
- **Exceptions:** Validation failure (UEI-E-015, UEI-E-018, UEI-E-019); ASP rejection
  (UEI-E-021); buyer rejection (UEI-E-023); timeout (UEI-E-021); reporting failure (UEI-E-020).
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ASP-01, EXT-UEI-ASP-02, EXT-UEI-ACR-02.

### 6.3 UEI-PROC-003 — Receive and process a purchase invoice

- **Trigger:** The buyer's ASP delivers an inbound electronic invoice or credit note.
- **Actors:** ACP Specialist, E-Invoicing Administrator, supplier's ASP.
- **Preconditions:** The ASP receiving capability is active; the buyer participant identity is
  registered.
- **Steps:**
  1. The ASP delivers the PINT AE document to UEI.
  2. UEI validates the document and checks the buyer identity and the supplier's identifiers.
  3. UEI stores the inbound document, its payload and its hash.
  4. UEI delivers the document to ACP with the supplier, number, date, tax and gross amounts.
  5. ACP records or matches the purchase invoice and returns the ACP document reference.
  6. UEI sends a receipt confirmation to the ASP and links the inbound document to the ACP document.
  7. If no ACP record exists within the matching window, UEI opens an `UNMATCHED_INBOUND`
     exception.
- **Outcome:** The inbound document is matched to ACP and confirmed to the ASP, or is an open
  exception.
- **Exceptions:** Invalid inbound document (UEI-E-015, UEI-E-018); duplicate inbound (UEI-E-019);
  unmatched inbound (UEI-E-026).
- **Interfaces:** EXT-UEI-ASP-01, EXT-UEI-ACP-01, EXT-UEI-ACP-02.

### 6.4 UEI-PROC-004 — Remediate a rejected invoice

- **Trigger:** The ASP, the buyer's ASP, the buyer or the FTA rejects a document.
- **Actors:** ACR Specialist, E-Invoicing Administrator, Tax and Compliance Manager.
- **Preconditions:** The document is `Rejected` and an exception is open.
- **Steps:**
  1. Classify the rejection: data defect, buyer dispute, duplicate, identifier problem, or
     transmission problem.
  2. If the original was never delivered, correct the data and issue a replacement with a new number
     and UUID; link the replacement to the rejected original.
  3. If the original was delivered, issue a credit note against it and a new corrected invoice.
  4. Transmit the replacement or credit note and monitor it to acceptance and reporting.
  5. Close the exception only when the remediation is accepted or reported and the evidence is
     attached.
- **Outcome:** A compliant replacement or credit note, with the rejected original retained and
  immutably linked.
- **Exceptions:** Replacement still queued (UEI-E-026); new document also rejected (reopen);
  correction exceeds the original (UEI-E-024).
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ASP-01, EXT-UEI-ASP-02.

### 6.5 UEI-PROC-005 — Issue a credit note and correct the original

- **Trigger:** A price reduction, return, cancellation, tax correction or administrative error.
- **Actors:** ACR Specialist, Tax and Compliance Manager.
- **Preconditions:** The original is transmitted, delivered, accepted or reported; the reason is
  documented.
- **Steps:**
  1. ACR determines the correction type and amount and posts the credit note.
  2. UEI validates the original reference, the reason code and the remaining creditable amount.
  3. If the amount is above the credit-note approval threshold, the Tax and Compliance Manager
     approves before transmission.
  4. UEI generates and transmits the credit note with the preceding-invoice reference.
  5. UEI records delivery, acceptance and FTA reporting for the credit note.
  6. UEI updates the correction register and the remaining creditable amount; the original is not
     changed.
- **Outcome:** A reported credit note linked to the original, with a correct remaining amount.
- **Exceptions:** Original ineligible (UEI-E-022); amount exceeds remaining (UEI-E-024); approval
  missing (UEI-E-026); SoD conflict (UEI-E-028).
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ASP-01, EXT-UEI-ASP-02.

### 6.6 UEI-PROC-006 — Period-end reconciliation and register sign-off

- **Trigger:** The tax period ends and the VAT return is prepared.
- **Actors:** Tax and Compliance Manager, ACR Specialist, ACP Specialist, Internal Auditor.
- **Preconditions:** ACR and ACP are closed for the period or a documented extract is available.
- **Steps:**
  1. Open or refresh the register for the legal entity and tax period.
  2. Confirm that every in-scope document with a tax point in the period is included, including
     rejected and timed-out documents.
  3. Reconcile outbound documents to ACR by count, net, tax and gross.
  4. Reconcile inbound documents to ACP by supplier, number, UUID, tax and gross.
  5. Reconcile outbound and inbound tax to the VAT return, explaining B2C, exempt, out-of-scope and
     timing differences.
  6. Review open exceptions and ensure each has an owner and a remediation.
  7. Record the reconciliation result and obtain sign-off; no unexplained difference and no open
     critical exception is permitted.
- **Outcome:** A signed-off register that supports the VAT return and the e-invoicing compliance
  position.
- **Exceptions:** Missing register document (UEI-E-026); unexplained difference (UEI-E-026); open
  critical exception (UEI-E-026); VAT difference (UEI-E-026).
- **Interfaces:** EXT-UEI-ACR-01, EXT-UEI-ACP-01, EXT-UEI-VAT-01, EXT-UEI-VAT-02.

### 6.7 UEI-PROC-007 — Retain, audit and dispose

- **Trigger:** Document creation, an FTA audit or dispute, a voluntary disclosure, a legal hold, or
  the retention review date.
- **Actors:** E-Invoicing Administrator, Tax and Compliance Manager, Internal Auditor.
- **Preconditions:** A retention record exists for the object.
- **Steps:**
  1. Calculate the base retention end date from the basis and the tax period or creation date.
  2. Apply any audit, dispute, voluntary-disclosure or legal-hold extension.
  3. At the review window, confirm the record is still required and no hold applies.
  4. Obtain Tax and Compliance Manager approval for disposal.
  5. Dispose of the content under policy and retain the disposal certificate and metadata.
  6. For an FTA request, produce the register, payloads, responses, status history and retention
     records in a readable evidence package.
- **Outcome:** Compliant retention and defensible disposal, with evidence available to the FTA and
  the auditor.
- **Exceptions:** Missing tax period (UEI-E-027); disposal before the end date (UEI-E-027); hold in
  force (UEI-E-027); approval missing (UEI-E-026).
- **Interfaces:** None.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: Accounts Receivable (ACR), Accounts Payable (ACP) and the external
Accredited Service Provider (ASP); their contracts are defined in §7.2. Optional peers: the tax
capability (VAT) and master data (MDM); degraded modes are defined in §7.7.

UEI owns the e-invoice compliance record. It does not own the commercial invoice, the tax
determination, the receivable, the payable, the ledger, the ASP network or the FTA relationship.

| Data | Owner | UEI access | UEI behaviour |
|---|---|---|---|
| Sales invoice and credit note | ACR | Read through EXT-UEI-ACR-01; snapshot the e-invoice fields | Never writes the ACR document. |
| Purchase invoice and credit note | ACP | Read through EXT-UEI-ACP-01; match inbound documents | Never writes the ACP document. |
| Tax determination | VAT (optional) | Read through EXT-UEI-VAT-01, or accept the amounts supplied by ACR/ACP | Snapshots category, rate and amount; does not determine VAT. |
| Legal entity, taxpayer registrations | Master data (external) | Read through EXT-UEI-MDM-01, or manual entry with approval | Snapshots the values used on the document. |
| Buyer and supplier identity | Master data (external) | Read through EXT-UEI-MDM-01 | Snapshots legal name, registrations, address and endpoint. |
| E-invoice, status, requests and responses | UEI | Owns | Immutable evidence, register and retention. |
| ASP appointment and accreditation evidence | UEI | Owns the profile; the ASP owns its accreditation | One-ASP rule and go-live gate. |
| Journal entries and account balances | GNL | No access | UEI posts nothing; ACR and ACP post. |

| Peer | Classification | Why | Contract |
|---|---|---|---|
| ACR | Required | Sales invoices and credit notes are the primary in-scope population. | EXT-UEI-ACR-01, EXT-UEI-ACR-02 |
| ACP | Required | Purchase invoices and credit notes are the receiving-side population and the ACP reconciliation source. | EXT-UEI-ACP-01, EXT-UEI-ACP-02 |
| ASP | Required (external) | Exchange and FTA reporting are performed through the ASP; production compliance is impossible without it. | EXT-UEI-ASP-01, EXT-UEI-ASP-02 |
| VAT | Optional | Tax category and amount can be supplied by ACR/ACP and validated locally. | EXT-UEI-VAT-01, EXT-UEI-VAT-02 |
| MDM | Optional | Taxpayer and business-partner data can be entered manually with approval. | EXT-UEI-MDM-01 |

UEI writes only its own entities. It sends status and evidence to ACR, ACP and VAT through the
interfaces in §7.3 and the events in §7.4; it never updates their documents or balances.

### 7.2 Required Inbound Interfaces

Sections 7.2.1 to 7.2.4 define the Required inbound contracts. Sections 7.2.5 and 7.2.6 define the
optional inbound contracts; they are placed here so that every external interaction has one local
contract location.

#### 7.2.1 EXT-UEI-ACR-01 — Receive sales invoice and credit-note data (v1.0.0)

- **Direction:** Inbound request (ACR → UEI), synchronous acceptance with a stored result.
- **Dependency:** Required.
- **Owner:** UEI accepts and validates; ACR owns the commercial document.
- **Purpose:** Supply the issued sales invoice or credit note facts that UEI converts into a PINT AE
  electronic document.
- **Trigger:** ACR posts a sales invoice or sales credit note.
- **Request:**

```json
{
  "request_id": "uuid",
  "legal_entity_id": "uuid",
  "source_document_type": "SALES_INVOICE",
  "source_document_id": "uuid",
  "source_document_number": "INV-2027-00142",
  "document_date": "2027-01-04",
  "supply_date": "2027-01-04",
  "tax_point_date": "2027-01-04",
  "due_date": "2027-02-03",
  "currency": "AED",
  "seller": {
    "legal_entity_id": "uuid",
    "legal_name": "Seller LLC",
    "trn": "123456789012003",
    "tin": "1234567890",
    "legal_registration_id": "1122334455",
    "legal_registration_type": "TL",
    "authority_name": "Dubai Economy and Tourism",
    "address": {"line_1": "Sheikh Zayed Road", "city": "Dubai",
                "country_subdivision": "Dubai", "country_code": "AE"},
    "contact": {"name": "Finance", "phone": "+97141234500", "email": "finance@seller.ae"},
    "participant_id": "0235:1234567890"
  },
  "buyer": {
    "partner_id": "uuid",
    "legal_name": "Buyer LLC",
    "trn": "987654321098765",
    "tin": "9876543210",
    "legal_registration_id": "2233557788",
    "legal_registration_type": "TL",
    "address": {"line_1": "Business Bay", "city": "Dubai",
                "country_subdivision": "Dubai", "country_code": "AE"},
    "participant_id": "0235:9876543210"
  },
  "lines": [
    {"line_number": 1, "item_name": "Consulting", "item_description": "Advisory services",
     "quantity": "10", "unit_of_measure": "HUR", "unit_price": {"amount": "1000.00", "currency": "AED"},
     "item_gross_price": {"amount": "1000.00", "currency": "AED"}, "price_base_quantity": "1",
     "tax_category_code": "S", "tax_rate": "5.00"}
  ],
  "tax_lines": [
    {"tax_category_code": "S", "tax_rate": "5.00",
     "taxable_amount": {"amount": "10000.00", "currency": "AED"},
     "tax_amount": {"amount": "500.00", "currency": "AED"}}
  ],
  "totals": {
    "tax_exclusive": {"amount": "10000.00", "currency": "AED"},
    "tax": {"amount": "500.00", "currency": "AED"},
    "tax_inclusive": {"amount": "10500.00", "currency": "AED"},
    "paid": {"amount": "0.00", "currency": "AED"},
    "rounding": {"amount": "0.00", "currency": "AED"},
    "payable": {"amount": "10500.00", "currency": "AED"}
  },
  "payment_terms": "Net 30 days",
  "payment_means_code": "30",
  "transaction_type_code": "00000000",
  "original_invoice": null,
  "credit_note_reason_code": null
}
```

- **Response:**

```json
{
  "compliance_record_id": "uuid",
  "einvoice_id": "uuid",
  "uuid": "b1f0c2d4-7a11-4a9e-9f2c-3d5e6a7b8c90",
  "scope_status": "InScope",
  "document_category": "TAX_INVOICE",
  "document_type_code": "380",
  "request_status": "Accepted",
  "validation_errors": []
}
```

- **Success result:** The e-invoice is created in `Draft` and validated; the response returns the
  compliance record, the UUID and `request_status = Accepted`. A validation failure returns
  `request_status = Rejected` with a list of `{code, field, message}` and creates no transmission.
- **Business errors:** UEI-E-001 scope uncertain; UEI-E-004 phase not enabled; UEI-E-013 unsupported
  document type; UEI-E-014 self-billing not permitted; UEI-E-015 mandatory field; UEI-E-016 invalid
  line; UEI-E-018 arithmetic; UEI-E-019 duplicate; UEI-E-021 deadline; UEI-E-022 credit-note
  reference invalid; UEI-E-024 credit note exceeds the remaining amount.
- **Idempotency:** `source_document_type + source_document_id` is the idempotency key. A replay
  returns the original compliance record and does not create a second e-invoice; a replay with a
  different payload is rejected with UEI-E-019.
- **Timing:** Synchronous for creation and validation; transmission may complete later through the
  ASP. UEI never holds the ACR posting open for the ASP response.
- **Standalone stub:** Accept the request, create a deterministic `einvoice_id` from the source
  document, apply the local scope and validation rules, store the record, and return `Accepted` or
  `Rejected`. The stub does not contact an ASP.
- **Data ownership:** UEI may store the full request as evidence. ACR must not assume that an
  accepted request means delivered or reported; it must read the status through EXT-UEI-ACR-02.
- **Conformance scenarios:**
  1. Valid sales invoice of AED 10,000.00 net and AED 500.00 tax → request accepted, `TAX_INVOICE`,
     type `380`, no duplicate.
  2. Sales invoice missing the buyer electronic address and not in a predefined-endpoint scenario →
     rejected with UEI-E-015; no e-invoice request.
  3. Replay of the same `source_document_id` with the same payload → same compliance record and
     UUID; no second e-invoice.
  4. Sales credit note without an eligible original → rejected with UEI-E-022.
  5. B2C sale of AED 1,050.00 → accepted as `OutOfScope`, reason `B2C`, no transmission.

#### 7.2.2 EXT-UEI-ACP-01 — Receive purchase invoice and credit-note data (v1.0.0)

- **Direction:** Inbound request (ACP → UEI), synchronous acceptance with a stored result.
- **Dependency:** Required.
- **Owner:** UEI accepts and validates; ACP owns the commercial document.
- **Purpose:** Supply the recorded purchase invoice or credit note facts for the buyer-side
  e-invoice record, the matching of inbound documents and the ACP reconciliation.
- **Trigger:** ACP posts a purchase invoice or purchase credit note; or ACP records an inbound
  electronic invoice manually.
- **Request:**

```json
{
  "request_id": "uuid",
  "legal_entity_id": "uuid",
  "source_document_type": "PURCHASE_INVOICE",
  "source_document_id": "uuid",
  "source_document_number": "PI-2027-00077",
  "document_date": "2027-01-09",
  "currency": "AED",
  "seller": {
    "partner_id": "uuid",
    "legal_name": "Supplier LLC",
    "trn": "111222333444555",
    "tin": "1112223334",
    "participant_id": "0235:1112223334"
  },
  "buyer": {
    "legal_entity_id": "uuid",
    "legal_name": "Buyer LLC",
    "trn": "987654321098765",
    "tin": "9876543210",
    "participant_id": "0235:9876543210"
  },
  "totals": {
    "tax_exclusive": {"amount": "5000.00", "currency": "AED"},
    "tax": {"amount": "250.00", "currency": "AED"},
    "tax_inclusive": {"amount": "5250.00", "currency": "AED"}
  },
  "supplier_einvoice_uuid": "b1f0c2d4-7a11-4a9e-9f2c-3d5e6a7b8c90",
  "inbound_received": true
}
```

- **Response:**

```json
{
  "match_id": "uuid",
  "einvoice_id": "uuid",
  "match_status": "Matched",
  "inbound_uuid": "b1f0c2d4-7a11-4a9e-9f2c-3d5e6a7b8c90",
  "validation_errors": []
}
```

- **Success result:** The inbound document is matched to the ACP document or the ACP document is
  registered as awaiting an inbound e-invoice; the response returns the match identifier.
- **Business errors:** UEI-E-015 mandatory field; UEI-E-018 arithmetic; UEI-E-019 duplicate;
  UEI-E-023 response mismatch; UEI-E-026 unmatched inbound; UEI-E-031 master data unavailable.
- **Idempotency:** `source_document_type + source_document_id` is the idempotency key. A replay
  returns the existing match.
- **Timing:** At ACP posting and at inbound receipt; reconciliation runs at period end.
- **Standalone stub:** Accept the request, create or update the inbound match record, and return a
  deterministic `match_id`. If no inbound document exists, return `match_status = AwaitingInbound`.
- **Data ownership:** UEI may store the supplier identity and amounts as a snapshot. ACP must not
  assume that the inbound document is valid merely because ACP recorded an invoice.
- **Conformance scenarios:**
  1. ACP records a purchase invoice of AED 5,000.00 net and AED 250.00 tax, and the matching inbound
     e-invoice exists → `match_status = Matched`.
  2. ACP records an invoice but no inbound e-invoice exists → `match_status = AwaitingInbound`; an
     exception is opened after the matching window.
  3. Replay of the same ACP document → same `match_id`; no second match.
  4. ACP records a credit note whose original is not in UEI → the link is recorded as incomplete and
     UEI-E-022 is returned for the credit note.

#### 7.2.3 EXT-UEI-ASP-01 — Submit and receive electronic documents through the ASP (v1.0.0)

- **Direction:** Bidirectional (UEI ↔ ASP). Outbound `SEND`; inbound `RECEIVE`; outbound
  `QUERY_STATUS`.
- **Dependency:** Required (external).
- **Owner:** The ASP owns validation, conversion, transmission, delivery and FTA reporting; UEI owns
  the document content and the compliance decision.
- **Purpose:** Exchange PINT AE documents and receive inbound documents.
- **Trigger:** A validated outbound document is queued, or the ASP has an inbound document.
- **Request (outbound SEND):**

```json
{
  "request_id": "uuid",
  "operation": "SEND",
  "asp_profile_id": "uuid",
  "correlation_id": "corr-2027-000142-1",
  "idempotency_key": "uuid:uuid:SEND",
  "document": {
    "uuid": "b1f0c2d4-7a11-4a9e-9f2c-3d5e6a7b8c90",
    "document_type_code": "380",
    "document_number": "INV-2027-00142",
    "specification_identifier": "urn:peppol:pint:billing-1@ae-1",
    "business_process_type": "urn:peppol:bis:billing",
    "payload_format": "PINT_AE_XML",
    "payload": "<PINT AE XML document>",
    "payload_hash": "sha256:..."
  },
  "sender": {"participant_id": "0235:1234567890"},
  "receiver": {"participant_id": "0235:9876543210"}
}
```

- **Response:**

```json
{
  "asp_message_id": "ASP-MSG-000987",
  "correlation_id": "corr-2027-000142-1",
  "status": "QUEUED",
  "status_code": "ASP-000",
  "status_text": "Document accepted for transmission",
  "received_at": "2027-01-04T10:15:00+04:00",
  "errors": []
}
```

- **Inbound request from the ASP:** the same envelope with `operation = RECEIVE`, the supplier as
  sender, the taxpayer as receiver, and the PINT AE payload. UEI responds with a receipt
  acknowledgement or a rejection with field errors.
- **Success result:** The ASP accepts the document for exchange and returns its message identifier;
  an inbound document is acknowledged as received and validated.
- **Business errors:** UEI-E-011 ASP not production-ready; UEI-E-015 mandatory field; UEI-E-018
  arithmetic; UEI-E-019 duplicate; UEI-E-021 timeout; UEI-E-023 response mismatch.
- **Idempotency:** `idempotency_key` is unique per document UUID and operation. A replay returns the
  original ASP message and does not transmit twice. An inbound duplicate UUID returns the original
  receipt acknowledgement.
- **Timing:** Outbound submission immediately after validation; inbound acknowledgement within the
  configured acknowledgement window; timeouts are queried, never blindly resent.
- **Standalone stub:** A simulated ASP that validates the mandatory-field subset and arithmetic,
  stores the document, and returns deterministic statuses: `QUEUED` on submission, `SENT` after one
  status query, `DELIVERED` after two, and `ACCEPTED` after three. It can be configured to return a
  rejection or a timeout for negative testing. It performs no FTA reporting.
- **Data ownership:** The ASP may store and process the payload. UEI must not assume that a `QUEUED`
  response means delivery; it must obtain delivery and acceptance confirmations. The ASP must not
  alter the payload content; a rejection returns the document to UEI for remediation.
- **Conformance scenarios:**
  1. Valid PINT AE invoice → `QUEUED`; status queries return `SENT`, `DELIVERED`, `ACCEPTED`; UEI
     records each status once.
  2. PINT AE payload missing a mandatory buyer field → ASP rejects with an error code and field; no
     transmission is recorded.
  3. Replay of the same UUID and idempotency key → same ASP message; no duplicate delivery.
  4. ASP timeout → UEI marks the request `TimedOut` and queries status; no second UUID is created.
  5. Valid inbound purchase invoice → UEI validates, stores, acknowledges and delivers it to ACP.
  6. Inbound duplicate UUID → same receipt acknowledgement; no duplicate inbound record.

#### 7.2.4 EXT-UEI-ASP-02 — Obtain status, confirmations and FTA reporting evidence (v1.0.0)

- **Direction:** Outbound query (UEI → ASP) with inbound response; asynchronous notifications are
  also accepted.
- **Dependency:** Required (external).
- **Owner:** The ASP owns the status and reporting data.
- **Purpose:** Confirm transmission, delivery, acceptance, rejection and FTA reporting for a
  document.
- **Trigger:** Submission, timeout, scheduled status poll, or an ASP notification.
- **Request:**

```json
{
  "request_id": "uuid",
  "operation": "QUERY_STATUS",
  "asp_profile_id": "uuid",
  "correlation_id": "corr-2027-000142-1",
  "document_uuid": "b1f0c2d4-7a11-4a9e-9f2c-3d5e6a7b8c90",
  "include_reporting": true
}
```

- **Response:**

```json
{
  "asp_message_id": "ASP-MSG-000987",
  "correlation_id": "corr-2027-000142-1",
  "document_uuid": "b1f0c2d4-7a11-4a9e-9f2c-3d5e6a7b8c90",
  "exchange_status": "DELIVERED",
  "reporting_status": "REPORTED",
  "fta_reference": "FTA-2027-00001234",
  "status_code": "ASP-200",
  "status_text": "Delivered and reported",
  "occurred_at": "2027-01-04T10:18:00+04:00",
  "errors": []
}
```

- **Success result:** UEI updates the exchange and reporting statuses and stores the evidence.
- **Business errors:** UEI-E-020 reporting failure or missing confirmation; UEI-E-023 response does
  not match the document; UEI-E-024 status conflict without approval.
- **Idempotency:** A status response is applied once per `(document_uuid, status, occurred_at)`;
  duplicates are ignored; an older status never overwrites a newer terminal status.
- **Timing:** Status polled at the configured interval after submission and at period end; reporting
  is checked before register sign-off.
- **Standalone stub:** Return a deterministic status sequence from the simulated ASP, including a
  configurable `REPORT_FAILED` case and a configurable out-of-order case.
- **Data ownership:** The ASP owns the status history; UEI stores a copy as evidence and uses it for
  the register. UEI does not infer reporting success from delivery.
- **Conformance scenarios:**
  1. Status query returns `DELIVERED` and `REPORTED` with an FTA reference → both statuses recorded.
  2. Status query returns a reporting failure → `ReportFailed`, exception opened, exchange status
     unchanged.
  3. Status response for a different UUID → rejected with UEI-E-023; no status change.
  4. Out-of-order `SENT` after `ACCEPTED` → ignored; the accepted status remains.
  5. Duplicate `REPORTED` response → idempotent; the reported count does not double.

#### 7.2.5 EXT-UEI-VAT-01 — Obtain tax determination (optional, v1.0.0)

- **Direction:** Inbound request/response (VAT → UEI), optional.
- **Dependency:** Optional.
- **Owner:** VAT.
- **Purpose:** Supply the tax category, rate, taxable amount and tax amount for each line.
- **Trigger:** Validation of an outbound document when VAT is present.
- **Request:** `{determination_request_id, legal_entity_id, source_document_id, lines[]}`.
- **Response:** `{determination_id, lines[{line_reference, tax_category_code, tax_rate, taxable_amount, tax_amount, exemption_reason_code}], status}`.
- **Success result:** UEI uses the determination and validates it against the rule pack.
- **Business errors:** VAT-E-001 treatment not found; VAT-E-002 rate not effective; UEI-E-018 if the
  supplied amounts do not reconcile.
- **Idempotency:** `source_document_id + determination_request_id`.
- **Timing:** At validation; the result is snapshotted.
- **Standalone stub:** Return the tax category and rate supplied in the invoice payload, with the
  standard rate from the rule pack.
- **Data ownership:** VAT owns the determination; UEI stores a snapshot and does not recalculate the
  treatment.
- **Conformance scenarios:**
  1. Standard-rate service → `S`, 5.00%, tax AED 500.00 on AED 10,000.00.
  2. Zero-rated export → `Z`, 0.00%, tax AED 0.00.
  3. VAT unavailable → UEI uses the local tax view and marks the source `LOCAL_VIEW`.

#### 7.2.6 EXT-UEI-MDM-01 — Obtain taxpayer and business-partner master data (optional, v1.0.0)

- **Direction:** Inbound query/response (master data → UEI), optional.
- **Dependency:** Optional.
- **Owner:** Master data (external).
- **Purpose:** Supply the legal entity, tax registrations, addresses, legal registration identifiers
  and participant identifiers used by the taxpayer profile and the party snapshots.
- **Trigger:** Taxpayer-profile creation or amendment, invoice validation, or a master-data change.
- **Request:**

```json
{
  "request_id": "uuid",
  "legal_entity_id": "uuid",
  "party_ids": ["uuid"],
  "include_taxpayer": true,
  "as_of_date": "2027-01-04"
}
```

- **Response:**

```json
{
  "request_id": "uuid",
  "taxpayer": {
    "legal_entity_id": "uuid",
    "legal_name": "Seller LLC",
    "tin": "1234567890",
    "trn": "123456789012003",
    "vat_registered": true,
    "legal_registration_id": "1122334455",
    "legal_registration_type": "TL",
    "authority_name": "Dubai Economy and Tourism",
    "address": {"line_1": "Sheikh Zayed Road", "city": "Dubai",
                "country_subdivision": "Dubai", "country_code": "AE"},
    "status": "Active"
  },
  "parties": [
    {"partner_id": "uuid", "legal_name": "Buyer LLC", "trn": "987654321098765",
     "tin": "9876543210", "legal_registration_id": "2233557788",
     "legal_registration_type": "TL", "participant_id": "0235:9876543210",
     "status": "Active", "effective_from": "2026-01-01", "effective_to": null}
  ]
}
```

- **Success result:** UEI uses the values for the profile or the party snapshot and records the
  source and effective date.
- **Business errors:** UEI-E-006 TIN/TRN invalid or inconsistent; UEI-E-031 master data unavailable
  or unapproved manual entry.
- **Idempotency:** Read-only query; no data is written in the master-data owner.
- **Timing:** At onboarding and validation; a cached value is not used beyond its effective date.
- **Standalone stub:** Return a fixture taxpayer and buyer with a valid 15-digit TRN and a `0235`
  participant identifier; return `status = Unavailable` on a configured failure.
- **Data ownership:** Master data owns the values. UEI snapshots them on the e-invoice and must not
  write back a corrected TRN or address.
- **Conformance scenarios:**
  1. Valid taxpayer and buyer returned → profile and snapshot populated with the effective values.
  2. Returned TRN has 14 digits → rejected with UEI-E-006; the document is not validated.
  3. Master data unavailable → UEI uses the manual-entry path with approval, or blocks with
     UEI-E-031 if no approved value exists.

### 7.3 Provided Outbound Interfaces

#### 7.3.1 EXT-UEI-ACR-02 — Publish e-invoice compliance status to ACR (v1.0.0)

- **Direction:** Outbound notification (UEI → ACR), event-driven with a query option.
- **Dependency:** Required for ACR's compliance visibility.
- **Owner:** UEI owns the status; ACR consumes it.
- **Purpose:** Let ACR see the e-invoice UUID, scope, exchange status, reporting status and exception
  reference for its invoice.
- **Trigger:** Validation, submission, status change, rejection, reporting or correction.
- **Request (query):** `{legal_entity_id, source_document_id, source_document_type}`.
- **Response:**

```json
{
  "compliance_record_id": "uuid",
  "source_document_id": "uuid",
  "einvoice_id": "uuid",
  "uuid": "b1f0c2d4-7a11-4a9e-9f2c-3d5e6a7b8c90",
  "scope_status": "InScope",
  "status": "Reported",
  "transmission_status": "Succeeded",
  "reporting_status": "Reported",
  "fta_reference": "FTA-2027-00001234",
  "open_exception_id": null
}
```

- **Success result:** ACR displays or stores the compliance reference; it does not change its
  posting.
- **Business errors:** UEI-E-031 if the compliance record is unavailable; UEI-E-023 if the source
  document is ambiguous.
- **Idempotency:** Read-only query; notifications use the event idempotency key.
- **Timing:** On every status change and at period end.
- **Standalone stub:** Return a deterministic compliance record from the local store.
- **Data ownership:** ACR may store the reference and status; it must not change the e-invoice.
- **Conformance scenarios:**
  1. Query for a reported invoice → `Reported` with the FTA reference.
  2. Query for a rejected invoice → `Rejected` with the open exception identifier.
  3. Query for an out-of-scope B2C invoice → `OutOfScope`, reason `B2C`, no FTA reference.

#### 7.3.2 EXT-UEI-ACP-02 — Deliver inbound e-invoices to ACP (v1.0.0)

- **Direction:** Outbound notification (UEI → ACP).
- **Dependency:** Required for the receiving side.
- **Owner:** UEI owns the inbound e-invoice record; ACP owns the purchase document.
- **Purpose:** Deliver the validated inbound e-invoice or credit note and its evidence to ACP for
  recording and matching.
- **Trigger:** Inbound document received and validated.
- **Request:**

```json
{
  "inbound_einvoice_id": "uuid",
  "supplier": {"legal_name": "Supplier LLC", "trn": "111222333444555",
               "participant_id": "0235:1112223334"},
  "buyer": {"legal_name": "Buyer LLC", "trn": "987654321098765",
            "participant_id": "0235:9876543210"},
  "document_type_code": "380",
  "document_number": "SUP-INV-0099",
  "document_date": "2027-01-09",
  "currency": "AED",
  "totals": {"tax_exclusive": "5000.00", "tax": "250.00", "tax_inclusive": "5250.00"},
  "payload_hash": "sha256:...",
  "received_at": "2027-01-09T11:00:00+04:00"
}
```

- **Response:** `{ap_document_id, match_status, received_by, received_at}`.
- **Success result:** ACP records or matches the purchase invoice; UEI sends the receipt confirmation
  to the ASP.
- **Business errors:** UEI-E-015 mandatory field; UEI-E-018 arithmetic; UEI-E-026 unmatched inbound.
- **Idempotency:** `inbound_einvoice_id` is unique; a replay returns the existing ACP match.
- **Timing:** Immediately after inbound validation; ACP should record within the matching window.
- **Standalone stub:** Accept the delivery and return a deterministic `ap_document_id` with
  `match_status = Matched`.
- **Data ownership:** ACP owns the purchase document; UEI keeps the inbound payload and status.
- **Conformance scenarios:**
  1. Valid inbound invoice → ACP records and returns `Matched`.
  2. Inbound invoice whose totals do not reconcile → UEI does not deliver it as valid; the ASP
     receives a rejection.
  3. Duplicate inbound delivery → same `ap_document_id`, no duplicate ACP document.

#### 7.3.3 EXT-UEI-VAT-02 — Provide the e-invoice tax extract to VAT (optional, v1.0.0)

- **Direction:** Outbound extract (UEI → VAT), optional.
- **Dependency:** Optional.
- **Owner:** UEI owns the extract; VAT consumes it for return preparation and reconciliation.
- **Purpose:** Provide outbound and inbound e-invoice tax totals by tax period and tax category.
- **Trigger:** Period-end, VAT return preparation, or an ad hoc inquiry.
- **Request:** `{legal_entity_id, tax_period_start, tax_period_end, direction}`.
- **Response:**

```json
{
  "extract_id": "uuid",
  "legal_entity_id": "uuid",
  "tax_period_start": "2027-01-01",
  "tax_period_end": "2027-01-31",
  "outbound": [{"tax_category_code": "S", "taxable_amount": "250000.00", "tax_amount": "12500.00"}],
  "inbound": [{"tax_category_code": "S", "taxable_amount": "40000.00", "tax_amount": "2000.00"}],
  "document_count": 120,
  "generated_at": "2027-02-05T09:00:00+04:00"
}
```

- **Success result:** VAT uses the extract for the return and the reconciliation.
- **Business errors:** UEI-E-026 if the register is not reconciled; UEI-E-031 if the legal entity is
  not configured.
- **Idempotency:** `extract_id` is unique per scope and generation time; a repeat request creates a
  new extract with a new identifier.
- **Timing:** After register sign-off.
- **Standalone stub:** Return the register totals from the local store.
- **Data ownership:** VAT may store the extract; it must not treat the extract as a filed return.
- **Conformance scenarios:**
  1. January 2027 extract with 120 documents → totals equal the register.
  2. Extract requested before reconciliation → returned with `status = Preliminary` and a warning.
  3. Repeat extract request → new extract identifier; both are retained.

### 7.4 Published Events

Events are business facts in the past tense. The ordering key is the legal entity for all UEI
events. The idempotency key is `event_id`; consumers must ignore a duplicate `event_id` and must
tolerate unknown optional fields. A consumer that receives an event out of order uses the
`occurred_at` and `sequence` fields to decide whether to apply it.

#### 7.4.1 evt.uei.invoice.validated (v1.0.0)

```json
{
  "event": "evt.uei.invoice.validated",
  "version": "1.0.0",
  "trigger": "An e-invoice passes scope, mandatory-field, identifier, arithmetic and duplicate validation",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "einvoice_id": "uuid",
    "uuid": "string(36)",
    "document_type_code": "string(3)",
    "document_number": "string(64)",
    "scope_status": "enum(InScope|Excluded|OutOfScope)",
    "tax_exclusive_amount": "money",
    "tax_amount": "money",
    "tax_inclusive_amount": "money"
  }
}
```

#### 7.4.2 evt.uei.invoice.queued (v1.0.0)

```json
{
  "event": "evt.uei.invoice.queued",
  "version": "1.0.0",
  "trigger": "A validated document is submitted to the ASP",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "einvoice_id": "uuid",
    "uuid": "string(36)",
    "request_id": "uuid",
    "correlation_id": "string(64)",
    "asp_profile_id": "uuid"
  }
}
```

#### 7.4.3 evt.uei.invoice.transmitted (v1.0.0)

```json
{
  "event": "evt.uei.invoice.transmitted",
  "version": "1.0.0",
  "trigger": "The ASP accepts the document for transmission",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "einvoice_id": "uuid",
    "uuid": "string(36)",
    "asp_message_id": "string(64)",
    "transmitted_at": "datetime"
  }
}
```

#### 7.4.4 evt.uei.invoice.delivered (v1.0.0)

```json
{
  "event": "evt.uei.invoice.delivered",
  "version": "1.0.0",
  "trigger": "The buyer's ASP confirms delivery to the buyer",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "einvoice_id": "uuid",
    "uuid": "string(36)",
    "delivered_at": "datetime",
    "buyer_participant_id": "string(20)"
  }
}
```

#### 7.4.5 evt.uei.invoice.accepted (v1.0.0)

```json
{
  "event": "evt.uei.invoice.accepted",
  "version": "1.0.0",
  "trigger": "The buyer or the buyer's ASP accepts the document",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "einvoice_id": "uuid",
    "uuid": "string(36)",
    "accepted_at": "datetime",
    "accepted_by": "enum(BUYER|BUYER_ASP)"
  }
}
```

#### 7.4.6 evt.uei.invoice.rejected (v1.0.0)

```json
{
  "event": "evt.uei.invoice.rejected",
  "version": "1.0.0",
  "trigger": "The ASP, the buyer's ASP, the buyer or the FTA rejects the document",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "einvoice_id": "uuid",
    "uuid": "string(36)",
    "rejected_by": "enum(ASP|BUYER_ASP|BUYER|FTA)",
    "error_codes": "array(string(40))",
    "business_message": "string(500)",
    "exception_id": "uuid"
  }
}
```

#### 7.4.7 evt.uei.invoice.reported (v1.0.0)

```json
{
  "event": "evt.uei.invoice.reported",
  "version": "1.0.0",
  "trigger": "The FTA reporting confirmation is recorded",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "VAT", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "einvoice_id": "uuid",
    "uuid": "string(36)",
    "fta_reference": "string(64)",
    "reported_at": "datetime",
    "tax_period_end": "date"
  }
}
```

#### 7.4.8 evt.uei.invoice.cancelled (v1.0.0)

```json
{
  "event": "evt.uei.invoice.cancelled",
  "version": "1.0.0",
  "trigger": "A document is cancelled before any successful transmission",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "einvoice_id": "uuid",
    "uuid": "string(36)",
    "reason": "string(300)",
    "cancelled_by": "uuid"
  }
}
```

#### 7.4.9 evt.uei.invoice.corrected (v1.0.0)

```json
{
  "event": "evt.uei.invoice.corrected",
  "version": "1.0.0",
  "trigger": "A credit note or replacement is linked to an issued document",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "VAT", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "original_einvoice_id": "uuid",
    "correction_einvoice_id": "uuid",
    "correction_type": "enum(CREDIT_NOTE|REPLACEMENT)",
    "corrected_gross_amount": "money",
    "remaining_creditable_amount": "money"
  }
}
```

#### 7.4.10 evt.uei.exception.opened (v1.0.0)

```json
{
  "event": "evt.uei.exception.opened",
  "version": "1.0.0",
  "trigger": "A validation, rejection, timeout, unmatched inbound or retention issue is opened",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "exception_id": "uuid",
    "einvoice_id": "uuid",
    "exception_type": "string(40)",
    "severity": "enum(Low|Medium|High|Critical)",
    "owner_role": "string(40)",
    "due_date": "date"
  }
}
```

#### 7.4.11 evt.uei.exception.resolved (v1.0.0)

```json
{
  "event": "evt.uei.exception.resolved",
  "version": "1.0.0",
  "trigger": "An exception is resolved and approved for closure",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["ACR", "ACP", "audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "exception_id": "uuid",
    "resolution": "string(20)",
    "resolved_by": "uuid",
    "replacement_einvoice_id": "uuid"
  }
}
```

#### 7.4.12 evt.uei.register.closed (v1.0.0)

```json
{
  "event": "evt.uei.register.closed",
  "version": "1.0.0",
  "trigger": "The e-invoice register is signed off for a tax period",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["VAT", "audit", "ACR", "ACP"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "register_id": "uuid",
    "tax_period_start": "date",
    "tax_period_end": "date",
    "outbound_net_total": "money",
    "outbound_tax_total": "money",
    "outbound_gross_total": "money",
    "inbound_net_total": "money",
    "inbound_tax_total": "money",
    "inbound_gross_total": "money",
    "rejected_count": "int"
  }
}
```

#### 7.4.13 evt.uei.retention.disposed (v1.0.0)

```json
{
  "event": "evt.uei.retention.disposed",
  "version": "1.0.0",
  "trigger": "A retained record is disposed of with approval",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "retention_record_id": "uuid",
    "object_type": "string(40)",
    "object_id": "uuid",
    "disposed_at": "datetime",
    "disposal_certificate_ref": "string(128)"
  }
}
```

#### 7.4.14 evt.uei.asp.onboarded (v1.0.0)

```json
{
  "event": "evt.uei.asp.onboarded",
  "version": "1.0.0",
  "trigger": "An ASP reaches test or production onboarding",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["audit"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "asp_profile_id": "uuid",
    "asp_name": "string(200)",
    "onboarding_status": "enum(TestReady|Production|Suspended|Offboarded)",
    "effective_date": "date"
  }
}
```

#### 7.4.15 evt.uei.rulepack.activated (v1.0.0)

```json
{
  "event": "evt.uei.rulepack.activated",
  "version": "1.0.0",
  "trigger": "A new e-invoicing rule pack becomes effective",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "consumers": ["audit", "ACR", "ACP"],
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "sequence": "int",
    "legal_entity_id": "uuid",
    "rule_pack_id": "uuid",
    "version": "string(20)",
    "pint_ae_version": "string(20)",
    "effective_from": "date",
    "approved_by": "uuid"
  }
}
```

### 7.5 Consumed Events

UEI consumes these events as triggers only. The document data always arrives through the interface
in §7.2; an event without data is held, not guessed.

| Event | Producer | UEI behaviour | Duplicate | Out of order | Unknown |
|---|---|---|---|---|---|
| `evt.acr.invoice.posted` | ACR | Requests the sales invoice view for the posted document. | Ignored by `event_id`. | If the document data is not yet available, hold for the configured retry window, then open a `VALIDATION_FAILURE` exception. | Ignored and logged. |
| `evt.acr.credit_note.posted` | ACR | Requests the credit note and its original reference. | Ignored by `event_id`. | If the original e-invoice is not yet known, hold; a credit note is never validated against a missing original. | Ignored and logged. |
| `evt.acp.invoice.posted` | ACP | Requests the purchase invoice view and starts inbound matching. | Ignored by `event_id`. | If the inbound e-invoice has not arrived, mark `AwaitingInbound` and reconcile later. | Ignored and logged. |
| `evt.acp.credit_note.posted` | ACP | Requests the purchase credit note and links it to the inbound original. | Ignored by `event_id`. | Held until the original inbound document exists. | Ignored and logged. |
| `evt.acr.invoice.reversed` | ACR | Marks the linked e-invoice as requiring a credit note or correction review. | Ignored by `event_id`. | Applied after the original document is known. | Ignored and logged. |
| `evt.acp.invoice.reversed` | ACP | Marks the linked inbound e-invoice as requiring a supplier credit note. | Ignored by `event_id`. | Applied after the inbound document is known. | Ignored and logged. |

A consumed event that references an unknown document does not create a speculative e-invoice. It is
logged with the event identifier and retried for the configured window; after the window it becomes
a `MISSING_MASTER_DATA` or `UNMATCHED_INBOUND` exception.

### 7.6 General Ledger Posting Contract

**UEI posts no journals.** The module creates no `JournalEntry`, no `JournalLine`, no debit or
credit, no account purpose, no posting date or period, no reversal and no rounding journal. It has
no chart-of-accounts mapping and no ledger interface. This is a deliberate ownership boundary, not
a degraded mode.

The accounting consequence of an invoice or credit note is owned by ACR or ACP. The following table is
the complete posting responsibility matrix for the business events that UEI handles.

| Business event | Who posts | Debit | Credit | Amount basis | UEI role |
|---|---|---|---|---|---|
| Sales tax invoice issued | ACR | `AR_TRADE` | `AR_REVENUE`, `AR_OUTPUT_TAX` | Gross; revenue net; tax output | Validates and transmits the e-invoice; no posting. |
| Sales credit note issued | ACR | `AR_REVENUE`, `AR_OUTPUT_TAX` | `AR_TRADE` | Gross; revenue net; tax reduction | References the original and transmits; no posting. |
| Purchase tax invoice recorded | ACP | `AP_EXPENSE` or `AP_INVENTORY`, `AP_INPUT_TAX` | `AP_TRADE` | Net, input tax, gross | Receives or records the inbound e-invoice; no posting. |
| Purchase credit note recorded | ACP | `AP_TRADE` | `AP_EXPENSE` or `AP_INVENTORY`, `AP_INPUT_TAX` | Gross; net; tax reduction | Matches the supplier credit note; no posting. |
| E-invoice rejected after the source document posted | ACR or ACP | No UEI journal; the owning module reverses or corrects under its own rules | — | — | Records the rejection, exception and remediation evidence. |
| Credit note transmitted | ACR or ACP | Posted by the owning module as above | — | — | Records the correction and the remaining creditable amount. |
| Register signed off | Nobody | — | — | — | Produces evidence for the VAT return; no journal. |
| Retention disposal | Nobody | — | — | — | Disposes of evidence; no journal. |

**What UEI exports instead of a journal.** For each document, UEI provides an
`EInvoiceComplianceRecord` to ACR, ACP and the auditor. It is evidence, not a posting request.

```json
{
  "compliance_record_id": "uuid",
  "legal_entity_id": "uuid",
  "einvoice_id": "uuid",
  "uuid": "b1f0c2d4-7a11-4a9e-9f2c-3d5e6a7b8c90",
  "document_type_code": "380",
  "document_number": "INV-2027-00142",
  "document_date": "2027-01-04",
  "tax_point_date": "2027-01-04",
  "tax_period_end": "2027-01-31",
  "currency": "AED",
  "tax_exclusive_amount": {"amount": "10000.00", "currency": "AED"},
  "tax_amount": {"amount": "500.00", "currency": "AED"},
  "tax_inclusive_amount": {"amount": "10500.00", "currency": "AED"},
  "scope_status": "InScope",
  "exchange_status": "Delivered",
  "reporting_status": "Reported",
  "fta_reference": "FTA-2027-00001234",
  "rule_pack_version": "2026.1",
  "payload_hash": "sha256:...",
  "evidence_ref": "EVID-2027-000142"
}
```

**Period and reversal rules.** UEI has no accounting period and does not close one. Its tax period
is the VAT return period used for the register and the retention calculation. Closing the register
does not close the ledger, and a GNL period close does not sign off the e-invoice register. A
correction after sign-off is recorded in the later period through a credit note; the original
register is not rewritten.

**Rounding and residual rules.** UEI's tax rounding must agree with the tax amount posted by ACR or
ACP. UEI does not post a rounding difference. If the e-invoice tax and the posted tax differ by one
minor unit, the difference is a reconciliation break under UEI-RPT-006 and UEI-RPT-007, not a
rounding journal. The owning module decides whether to adjust its own posting.

**Idempotency and rejection.** The `compliance_record_id` is unique per source document. A replay
returns the same record and creates no new evidence. If UEI rejects an invoice after ACR or ACP
posted it, the posting remains; ACR or ACP decides whether to reverse or correct it under its own
rules. UEI never reverses, adjusts or deletes a journal.

### 7.7 Standalone and Degraded Modes

UEI is usable without any peer except its local store and the stubs in §7.2. Optional peers have
degraded modes that state what is lost, what still works, how the actor is informed, what is
retained and whether the mode is production-allowed.

| Missing or unavailable peer | Capability lost | What still works | Actor message (business terms) | Retained for later | Production allowed |
|---|---|---|---|---|---|
| VAT (optional) | Cross-border tax determination and jurisdictional content. | Local tax view from ACR/ACP amounts and the active rule pack; PINT AE tax categories and arithmetic validated. | "Tax was taken from the local view; review it for cross-border or exempt treatment." | Tax category, rate, amount and source `LOCAL_VIEW`. | Yes, if the local view is approved and reviewed at period end. |
| MDM (optional) | Automatic taxpayer and business-partner data. | Manual entry with approval; validation against TRN/TIN format and effective dates. | "Party data was entered manually and must be reviewed before the next period close." | Manual values with source, actor and approval. | Yes, with a documented data-quality review. |
| ACR (Required, outage) | Automatic sales invoice and credit-note capture and ACR reconciliation. | Imported invoice extract validation and PINT AE generation; register and retention. | "Sales invoices are being validated from an import, not from ACR; production invoicing is paused." | Imported extract with source, hash and batch reference. | No for new invoicing; yes for backlog validation with Tax and Compliance Manager approval. |
| ACP (Required, outage) | Automatic purchase invoice capture and ACP matching. | Outbound sales compliance; inbound documents stored and queued for matching. | "Purchase invoices are not being matched to ACP; inbound e-invoices are held for matching." | Inbound payload and unmatched inbound record. | Yes for outbound-only operations; no for a full ACP control environment. |
| ASP (Required, unavailable) | Live exchange and FTA reporting. | PINT AE XML generation and validation; register and evidence; manual upload to the ASP portal. | "Live transmission is unavailable; invoices are queued for manual upload and status must be reconciled from the ASP portal." | XML, hash, manual upload evidence and manual status entry awaiting approval. | Only under a documented manual ASP-upload procedure approved by the Tax and Compliance Manager; no live reporting. |
| ASP reporting confirmations (unavailable) | Automatic FTA reporting status. | Exchange status from the ASP; manual reporting reconciliation. | "FTA reporting confirmation is not available; reporting status is reconciled manually." | ASP report extract and manual reconciliation evidence. | Yes, if manual reconciliation is completed before register sign-off. |

**Simulated ASP mode.** The simulated ASP is a development and acceptance stub. It validates the
mandatory-field subset and arithmetic, returns deterministic statuses, and can be configured to
reject or time out. It performs no FTA reporting and is not permitted in production.

**Manual ASP-upload procedure (ASP unavailable).** The E-Invoicing Administrator generates the
PINT AE XML, uploads it through the ASP's portal, records the upload timestamp and portal reference,
and enters the resulting status as a manual override with evidence. The Tax and Compliance Manager
reviews the manual upload log daily. This mode is permitted only for a documented outage, not as a
permanent operating model.

**Imported-extract procedure (ACR or ACP unavailable).** The E-Invoicing Administrator imports a
signed extract in the `SalesInvoiceView` or `PurchaseInvoiceView` structure, records the batch hash
and source, validates the documents, and marks the batch as an import. Production invoicing remains
blocked until ACR or ACP is restored, because the source document and its posting cannot be verified
from the extract alone.

**No-ASP mode is not compliant production.** UEI can generate and validate PINT AE XML without an
ASP, but it cannot exchange or report. The compliance position is "generated, not transmitted" and
must be disclosed in UEI-RPT-002 and UEI-RPT-016.

### 7.8 Contract Test Scenarios

These scenarios are the acceptance suite. Each runs against the stubs in §7.2 and §7.3, without any
peer implementation.

| ID | Interface or event | Scenario | Expected result |
|---|---|---|---|
| CTS-01 | EXT-UEI-ACR-01 | Valid sales invoice, AED 10,000.00 net, 5% tax | Accepted; `TAX_INVOICE`; type `380`; UUID returned. |
| CTS-02 | EXT-UEI-ACR-01 | Replay of CTS-01 with the same source document | Same compliance record and UUID; one e-invoice. |
| CTS-03 | EXT-UEI-ACR-01 | Buyer address missing, no predefined scenario | Rejected with UEI-E-015; no request. |
| CTS-04 | EXT-UEI-ACR-01 | Credit note without an eligible original | Rejected with UEI-E-022. |
| CTS-05 | EXT-UEI-ACR-01 | B2C sale of AED 1,050.00 | Accepted as `OutOfScope`, reason `B2C`, no transmission. |
| CTS-06 | EXT-UEI-ACR-01 | Tax-group invoice dated 2027-06-30 | Accepted as `Excluded`, reason `TAX_GROUP_TEMPORARY`. |
| CTS-07 | EXT-UEI-ACR-01 | Tax-group invoice dated 2029-01-15 | `InScope`; transmission required. |
| CTS-08 | EXT-UEI-ACP-01 | Purchase invoice matched to an inbound e-invoice | `match_status = Matched`. |
| CTS-09 | EXT-UEI-ACP-01 | Purchase invoice with no inbound e-invoice | `AwaitingInbound`; exception after the window. |
| CTS-10 | EXT-UEI-ACP-01 | Replay of the same ACP document | Same `match_id`; no second match. |
| CTS-11 | EXT-UEI-ASP-01 | Valid PINT AE submission | `QUEUED`; subsequent queries return `SENT`, `DELIVERED`, `ACCEPTED`. |
| CTS-12 | EXT-UEI-ASP-01 | PINT AE with a missing mandatory field | ASP rejection with a field error; no transmission recorded. |
| CTS-13 | EXT-UEI-ASP-01 | Duplicate UUID and idempotency key | Same ASP message; no duplicate delivery. |
| CTS-14 | EXT-UEI-ASP-01 | ASP timeout | Request `TimedOut`; status query; no new UUID. |
| CTS-15 | EXT-UEI-ASP-01 | Valid inbound purchase invoice | Validated, stored, acknowledged, delivered to ACP. |
| CTS-16 | EXT-UEI-ASP-01 | Duplicate inbound UUID | Same receipt acknowledgement; no duplicate. |
| CTS-17 | EXT-UEI-ASP-02 | Status query returns delivered and reported | Both statuses recorded; FTA reference stored. |
| CTS-18 | EXT-UEI-ASP-02 | Reporting failure | `ReportFailed`; exception opened; exchange status unchanged. |
| CTS-19 | EXT-UEI-ASP-02 | Status response for a different UUID | Rejected with UEI-E-023; no status change. |
| CTS-20 | EXT-UEI-ASP-02 | Out-of-order `SENT` after `ACCEPTED` | Ignored; accepted status remains. |
| CTS-21 | EXT-UEI-ASP-02 | Duplicate reporting confirmation | Idempotent; reported count unchanged. |
| CTS-22 | EXT-UEI-ACR-02 | Query for a reported invoice | `Reported` with FTA reference and no open exception. |
| CTS-23 | EXT-UEI-ACR-02 | Query for a rejected invoice | `Rejected` with the exception identifier. |
| CTS-24 | EXT-UEI-ACP-02 | Valid inbound delivery to ACP | `Matched`; ACP document returned. |
| CTS-25 | EXT-UEI-ACP-02 | Duplicate inbound delivery | Same ACP document; no duplicate. |
| CTS-26 | EXT-UEI-VAT-01 | Standard-rate determination | `S`, 5.00%, tax AED 500.00 on AED 10,000.00. |
| CTS-27 | EXT-UEI-VAT-01 | VAT unavailable | Local view used; source `LOCAL_VIEW`. |
| CTS-28 | EXT-UEI-VAT-02 | January 2027 tax extract | Totals equal the signed-off register. |
| CTS-29 | EXT-UEI-VAT-02 | Extract before reconciliation | `Preliminary` with a warning. |
| CTS-30 | Event | `evt.acr.invoice.posted` arrives before the invoice data | Held; processed when data arrives; no speculative e-invoice. |
| CTS-31 | Event | `evt.uei.invoice.reported` delivered twice | Consumer ignores the duplicate; reported count unchanged. |
| CTS-32 | Event | `evt.acr.invoice.reversed` after `evt.uei.invoice.reported` | Correction review opened; original remains reported. |
| CTS-33 | EXT-UEI-MDM-01 | Valid taxpayer and buyer data | Profile and snapshot populated with effective values. |
| CTS-34 | EXT-UEI-MDM-01 | Returned TRN has 14 digits | Rejected with UEI-E-006; no validation. |
| CTS-35 | EXT-UEI-MDM-01 | Master data unavailable | Manual entry with approval, or UEI-E-031. |

## 8. Reports and Inquiries

Each report states the business question, the grain, the parameters, the business columns, the
totals, the drill-down target, the typical recipients and its reconciliation purpose. Layout is not
specified.

#### UEI-RPT-001 — E-invoice register

- **Question:** What electronic invoices and credit notes belong to this legal entity and tax
  period, and what is their compliance status?
- **Grain:** One row per electronic invoice or credit note.
- **Parameters:** Legal entity, tax period, direction, document type, status, buyer or supplier.
- **Columns:** Document number, UUID, type code, issue date, tax point date, counterparty name and
  TIN, currency, net, tax, gross, scope status, exchange status, reporting status, FTA reference,
  open exception.
- **Totals:** Count, net, tax and gross by direction and document type; reported count; rejected
  count.
- **Drill-down:** `EInvoice` with lines, parties, status history and payload evidence.
- **Recipients:** Tax and Compliance Manager, Internal Auditor, ACR and ACP.
- **Reconciliation purpose:** The control population for ACR, ACP and VAT reconciliation and register
  sign-off.

#### UEI-RPT-002 — Transmission status and aging

- **Question:** Which documents are queued, transmitted, delivered, accepted, rejected or timed out,
  and how long have they been in that state?
- **Grain:** One row per document with an open transmission state.
- **Parameters:** Legal entity, ASP, status, age band, document type, date range.
- **Columns:** Document number, UUID, ASP message identifier, current status, last status time, age
  in hours or days, attempt count, next retry, deadline, exception.
- **Totals:** Count and value by status and age band; overdue count.
- **Drill-down:** `EInvoiceRequest`, `EInvoiceResponse`, status history.
- **Recipients:** E-Invoicing Administrator, Tax and Compliance Manager.
- **Reconciliation purpose:** Detect stalled exchange and breach of the transmission deadline.

#### UEI-RPT-003 — Rejection and exception register

- **Question:** What is rejected or otherwise non-compliant, who owns it, and when must it be
  resolved?
- **Grain:** One row per open or recently closed `EInvoiceException`.
- **Parameters:** Legal entity, exception type, severity, owner, due date, status, period.
- **Columns:** Exception identifier, document number and UUID, type, severity, opened date, due date,
  age, owner, status, resolution, replacement reference, days to close.
- **Totals:** Count by type and severity; overdue count; average resolution days.
- **Drill-down:** `EInvoiceException` and the linked document and remediation.
- **Recipients:** Tax and Compliance Manager, E-Invoicing Administrator, Internal Auditor.
- **Reconciliation purpose:** Prove that every rejection has an owner and a remediation.

#### UEI-RPT-004 — PINT AE validation failure analysis

- **Question:** Which mandatory fields, identifiers or arithmetic checks fail most often, and where
  is the root cause?
- **Grain:** One row per failed validation check per document.
- **Parameters:** Legal entity, period, field group, error code, document type, counterparty.
- **Columns:** Error code, field group, field name, document number, document type, counterparty,
  failure count, first and last occurrence, source system.
- **Totals:** Failure count by field and error; documents affected; repeat-failure rate.
- **Drill-down:** The document and the validation result.
- **Recipients:** E-Invoicing Administrator, ACR and ACP leads, master-data steward.
- **Reconciliation purpose:** Reduce avoidable rejections and target master-data fixes.

#### UEI-RPT-005 — Mandatory-field completeness

- **Question:** Which in-scope documents are missing fields required by the 51-field tax-invoice or
  49-field commercial-invoice set, before transmission?
- **Grain:** One row per document and missing field.
- **Parameters:** Legal entity, period, document category, field group, source system.
- **Columns:** Document number, category, field group, field name, source, whether the field is
  conditionally required, remediation owner.
- **Totals:** Missing-field count; documents with at least one gap; completeness percentage by group.
- **Drill-down:** Document and party or line record.
- **Recipients:** E-Invoicing Administrator, master-data steward.
- **Reconciliation purpose:** Readiness check before the mandatory go-live date and during
  onboarding.

#### UEI-RPT-006 — ACR to e-invoice register reconciliation

- **Question:** Does every posted ACR invoice and credit note have a matching e-invoice record with
  the same values?
- **Grain:** One row per ACR document and its register match, plus unmatched rows on either side.
- **Parameters:** Legal entity, tax period, document type, tolerance.
- **Columns:** ACR document number, ACR date, ACR net, ACR tax, ACR gross, register number, register UUID,
  register net, register tax, register gross, match status, difference, cause code, exception.
- **Totals:** ACR count and amounts, register count and amounts, variance by amount and count.
- **Drill-down:** ACR document and `EInvoice`.
- **Recipients:** Tax and Compliance Manager, ACR Specialist.
- **Reconciliation purpose:** Prove completeness of the outbound population; block sign-off on an
  unexplained difference.

#### UEI-RPT-007 — ACP to inbound e-invoice reconciliation

- **Question:** Does every recorded purchase invoice have a matching inbound e-invoice, and does
  every inbound e-invoice have an ACP record?
- **Grain:** One row per ACP document and inbound match, plus unmatched rows.
- **Parameters:** Legal entity, tax period, supplier, match status.
- **Columns:** Supplier name and TIN, ACP document number, ACP tax, ACP gross, inbound UUID, inbound
  number, inbound tax, inbound gross, match status, difference, exception.
- **Totals:** ACP count and amounts, inbound count and amounts, unmatched count and value.
- **Drill-down:** ACP document and inbound `EInvoice`.
- **Recipients:** Tax and Compliance Manager, ACP Specialist.
- **Reconciliation purpose:** Detect missing or duplicate inbound electronic invoices and value
  differences.

#### UEI-RPT-008 — E-invoice tax to VAT return reconciliation

- **Question:** Does the output and input tax from e-invoices agree with the VAT return, and what
  explains the difference?
- **Grain:** One row per tax category and direction, with a document-level drill-down.
- **Parameters:** Legal entity, VAT return period, direction, cause code.
- **Columns:** Tax category, rate, taxable amount, e-invoice tax, VAT return amount, difference,
  explained amount, unexplained amount, cause, owner.
- **Totals:** Total output tax, input tax, net tax, explained and unexplained differences.
- **Drill-down:** The documents contributing to a difference.
- **Recipients:** Tax and Compliance Manager, VAT preparer, Internal Auditor.
- **Reconciliation purpose:** Support the VAT return and evidence the e-invoicing tax position.

#### UEI-RPT-009 — Credit notes and corrections

- **Question:** Which credit notes correct which originals, for what reason, and how much remains
  creditable?
- **Grain:** One row per credit note and original reference.
- **Parameters:** Legal entity, period, correction type, reason code, approval status.
- **Columns:** Credit-note number and UUID, original number and UUID, original date, correction type,
  reason code, net, tax, gross, remaining creditable, approval, transmission status.
- **Totals:** Credit-note count and value by reason and correction type; originals fully credited.
- **Drill-down:** `CreditNoteReference`, original and credit note.
- **Recipients:** Tax and Compliance Manager, ACR Specialist, Internal Auditor.
- **Reconciliation purpose:** Prove that every reduction is referenced, approved and within the
  original amount.

#### UEI-RPT-010 — Duplicate and numbering exceptions

- **Question:** Are there duplicate invoice numbers, reused UUIDs, gaps in sequences or numbering
  outside the approved scope?
- **Grain:** One row per candidate duplicate or numbering exception.
- **Parameters:** Legal entity, period, seller TIN, document type.
- **Columns:** Seller TIN, document number, type, fiscal year, UUID, issue date, duplicate type,
  existing document, status, action.
- **Totals:** Candidate count by duplicate type; resolved and open.
- **Drill-down:** The existing and candidate documents.
- **Recipients:** E-Invoicing Administrator, Internal Auditor.
- **Reconciliation purpose:** Prevent double reporting and preserve numbering integrity.

#### UEI-RPT-011 — Buyer readiness and endpoint exceptions

- **Question:** Which buyers are not onboarded, have an unverified endpoint, or require a fallback
  tax invoice?
- **Grain:** One row per buyer profile.
- **Parameters:** Legal entity, onboarding status, last verification date, buyer group.
- **Columns:** Buyer name, TRN, TIN, onboarding status, participant identifier, endpoint class,
  verification source and date, fallback tax-invoice flag, documents in period.
- **Totals:** Buyer count and document value by onboarding status; buyers overdue for refresh.
- **Drill-down:** `BuyerInvoicingProfile` and the related documents.
- **Recipients:** Master Data Steward, E-Invoicing Administrator, ACR.
- **Reconciliation purpose:** Reduce routing failures and confirm the fallback tax-invoice process.

#### UEI-RPT-012 — Scope and exclusion population

- **Question:** Which transactions were excluded from e-invoicing, for which reason, and is the
  evidence sufficient?
- **Grain:** One row per excluded or out-of-scope document or exclusion arrangement.
- **Parameters:** Legal entity, period, exclusion reason, evidence status, counterparty.
- **Columns:** Document or arrangement reference, counterparty, amount, reason, legal basis,
  effective date, evidence reference, status.
- **Totals:** Count and value by exclusion reason; documents without evidence.
- **Drill-down:** The document, `TaxGroupExclusion`, or exclusion evidence.
- **Recipients:** Tax and Compliance Manager, Internal Auditor.
- **Reconciliation purpose:** Evidence that exclusions are applied deliberately and only where
  permitted.

#### UEI-RPT-013 — Retention and disposal schedule

- **Question:** When does each retained record reach the end of its retention period, and what is
  eligible for disposal?
- **Grain:** One row per `RetentionRecord`.
- **Parameters:** Legal entity, object type, basis, end-date range, status, hold flag.
- **Columns:** Object type and identifier, creation date, tax period, basis, base end date,
  extension reason and end date, legal hold, retention end date, status, disposal approval.
- **Totals:** Record count by status and basis; records expiring in the next 90 days; records on
  hold.
- **Drill-down:** The retained object and its disposal certificate.
- **Recipients:** E-Invoicing Administrator, Internal Auditor, Tax and Compliance Manager.
- **Reconciliation purpose:** Prevent early disposal and demonstrate retention compliance.

#### UEI-RPT-014 — Legal hold and audit evidence

- **Question:** Which records are subject to a legal hold, audit, dispute or voluntary disclosure,
  and what evidence is available?
- **Grain:** One row per hold or extension event.
- **Parameters:** Legal entity, event type, authority, date range, status.
- **Columns:** Event reference, type, authority, start date, closure date, affected record count,
  retention end date, evidence package reference, owner.
- **Totals:** Count by event type and status; records affected.
- **Drill-down:** Retention records and the evidence package.
- **Recipients:** Tax and Compliance Manager, Internal Auditor, legal counsel.
- **Reconciliation purpose:** Prove that retention was extended and evidence preserved for the
  relevant matter.

#### UEI-RPT-015 — ASP onboarding and performance

- **Question:** Is the ASP accredited and production-ready, and how reliably is it exchanging and
  reporting documents?
- **Grain:** One row per ASP and period, with status and volume metrics.
- **Parameters:** Legal entity, ASP, date range.
- **Columns:** ASP name, accreditation validity, onboarding status, documents submitted, accepted,
  rejected, timed out, average time to delivery, average time to reporting, open exceptions.
- **Totals:** Volume and success rate; average and maximum elapsed time.
- **Drill-down:** The requests and responses for a period.
- **Recipients:** E-Invoicing Administrator, Tax and Compliance Manager.
- **Reconciliation purpose:** Detect ASP service issues and support the annual accreditation review.

#### UEI-RPT-016 — FTA reporting status

- **Question:** Which documents have been reported to the FTA, which have failed, and which are
  overdue?
- **Grain:** One row per document with a reporting status.
- **Parameters:** Legal entity, tax period, reporting status, ASP, document type.
- **Columns:** Document number, UUID, issue date, tax point date, transmitted date, reporting status,
  FTA reference, confirmed date, days to confirmation, exception.
- **Totals:** Reported, pending, failed and overdue counts; reported tax amount.
- **Drill-down:** The reporting response and evidence.
- **Recipients:** Tax and Compliance Manager, E-Invoicing Administrator.
- **Reconciliation purpose:** Evidence that every transmitted document was reported, and that
  failures are remediated.

#### UEI-RPT-017 — E-invoice audit trail

- **Question:** Who did what to this document, when, and on what evidence?
- **Grain:** One row per status event or controlled action.
- **Parameters:** Legal entity, document, actor, action type, date range.
- **Columns:** Timestamp, actor, role, action, object, before summary, after summary, reason,
  evidence reference, source.
- **Totals:** Event count by action and actor.
- **Drill-down:** The event and the affected object.
- **Recipients:** Internal Auditor, Tax and Compliance Manager.
- **Reconciliation purpose:** Provide the audit trail for controls testing and FTA requests.

#### UEI-RPT-018 — Rule pack and configuration change history

- **Question:** Which rule pack, validation rule, threshold or configuration changed, when, by whom
  and with what effect?
- **Grain:** One row per configuration or rule-pack change.
- **Parameters:** Legal entity, parameter or rule pack, date range, approver.
- **Columns:** Change identifier, object, old value, new value, effective date, approver, approval
  date, documents affected, reason.
- **Totals:** Change count by object type; active rule packs.
- **Drill-down:** The rule pack or configuration record.
- **Recipients:** Internal Auditor, E-Invoicing Administrator, Tax and Compliance Manager.
- **Reconciliation purpose:** Demonstrate controlled change and effective dating.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The module enforces the following capability pairs. A conflict is a hard rejection, not a warning.

| Capability A | Capability B | Reason |
|---|---|---|
| Create or validate an e-invoice | Approve a credit note above threshold for the same document | Prevents self-approved corrections. |
| Create or validate an e-invoice | Approve a manual status override for the same document | Prevents concealment of a rejection or failure. |
| Maintain the ASP profile or participant identity | Approve the ASP appointment or change | Prevents unilateral control of the transmission channel. |
| Maintain a rule pack | Activate the rule pack | Prevents unreviewed validation weakening. |
| Propose a retention disposal | Approve the retention disposal | Prevents destruction of evidence without independent review. |
| Record a legal hold | Release the same legal hold | Preserves the independence of the hold. |
| Record a reconciliation adjustment or cause | Sign off the register | Prevents self-certification of the reconciliation. |
| Administer access roles | Approve a manual override | Prevents privilege self-grant. |

The Internal Auditor may read all evidence and may raise an objection that suspends a disposal, but
may not create, validate, approve, override or dispose.

### 9.2 Approval Matrix

| Action | Threshold or condition | Approver | Evidence retained | Delegation |
|---|---|---|---|---|
| Credit note against a transmitted invoice | Gross amount at or above AED 10,000.00, or any credit note after a buyer rejection | Tax and Compliance Manager | Approval, reason, original reference, corrected amount | Delegation permitted to a named deputy with the same role; recorded. |
| Manual status override | Any override of an ASP or FTA status | Tax and Compliance Manager plus E-Invoicing Administrator review | Before and after status, reason, source evidence | No delegation below manager level. |
| Manual ASP upload | ASP unavailable and the manual procedure invoked | Tax and Compliance Manager | Upload log, portal reference, daily review | Daily review may be delegated to a named senior administrator. |
| Rule-pack activation | Any new PINT AE, mandatory-field or validation version | Tax and Compliance Manager | Version content, source, effective date, approval | No delegation. |
| ASP change or offboarding | Any replacement or termination | Tax and Compliance Manager plus procurement evidence | Appointment, accreditation, offboarding and handover | No delegation. |
| Retention disposal | Any record after its retention end date | Tax and Compliance Manager plus Internal Auditor review | Disposal certificate, list of records, hold check | No delegation. |
| Legal hold | Any hold or release | Tax and Compliance Manager or legal counsel | Hold reference, scope, authority | Release only by the same authority that set the hold. |
| Imported invoice extract | ACR or ACP unavailable | Tax and Compliance Manager | Batch source, hash, approval, reconciliation | No delegation. |

### 9.3 Audit Trail

The module retains the following immutable evidence: the PINT AE payload and its hash, every
request and response, every status event, the validation result and the rule-pack version, the party
and tax snapshots, every manual override with its approver, every credit-note approval, every
retention extension, every disposal certificate, and every ASP or participant-identity change. The
audit trail records the actor, role, timestamp, object, before and after summary, reason and
evidence reference. The Internal Auditor and the Tax and Compliance Manager may read it; no actor
may edit or delete an audit event. A correction is a new event, never a replacement.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Register versus ACR outbound population | Each tax period and on demand | Zero by default; approved rounding only | List the document, identify the cause, correct the source or the register, sign off only when unexplained differences are zero. |
| Register versus ACP inbound population | Each tax period and on demand | Zero by default | Match by supplier TIN, number and UUID; open an unmatched inbound or missing inbound exception. |
| Register tax versus VAT return | Each VAT return period | Zero by default; explained differences allowed with a cause code | Classify as B2C, exempt or out of scope, outside the system, timing, or unresolved; unresolved blocks sign-off. |
| Reported count versus transmitted count | Each period and weekly | Zero | Report every transmitted document without an FTA confirmation; escalate overdue reporting. |
| ASP status versus register status | Daily | Zero | Reconcile from the ASP report; a manual correction requires approval and evidence. |
| Retention end date versus disposal log | Monthly | Zero | A record disposed of before its end date is a critical exception and an incident. |

**Period control.** The register opens at the start of the tax period, accumulates documents as they
are validated or received, and is reconciled before sign-off. Sign-off requires no unexplained
reconciliation difference and no open critical exception. A signed-off register is frozen. A
correction after sign-off is recorded in the later period through a credit note; the original
register is not rewritten. Reopening a signed-off register requires the Tax and Compliance Manager
and a recorded reason, and creates a new sign-off.

**Cut-off.** A document belongs to the register of the tax period containing its tax point date, not
its transmission date. A document transmitted after the period end but with a tax point inside the
period is included in the earlier register and flagged as a timing difference.

### 9.5 Compliance and Retention

- **Jurisdiction:** United Arab Emirates. The framework is the Electronic Invoicing System under
  Ministerial Decision No. 243 of 2025 as amended, the phased implementation under Ministerial
  Decision No. 244 of 2025 as amended, and the PINT AE specifications referenced by the MoF.
- **Retention:** five years following the tax period for a taxable person; five years from the end
  of the calendar year of creation for a non-taxable person; seven years from the end of the
  calendar year of creation for real estate records; plus four years for an FTA dispute, an ongoing
  audit or an audit notification; plus one year from a voluntary disclosure submitted in the fifth
  year.
- **Access and location:** records must remain complete, readable, retrievable and producible to the
  FTA on request. The location of storage is not prescribed by the e-invoicing rules; the module
  therefore records accessibility and reproducibility evidence rather than a location.
- **Legal hold:** a hold overrides the retention end date and blocks disposal until it is released by
  the authority that set it.
- **Relationship to VAT:** e-invoicing does not replace the VAT tax-invoice, tax-credit-note, record-
  keeping or VAT-return obligations. UEI provides the e-invoice evidence; ACR, ACP and the VAT
  process remain responsible for the VAT documents and the return.
- **ASP appointment:** the appointment evidence, accreditation validity and production onboarding
  are retained for the audit period and produced on request.
- **Incident evidence:** a transmission outage, timeout, rejection or manual upload is recorded with
  its timeline, affected documents, remediation and approval, even where the FTA no longer requires a
  separate system-failure notification.
- **No legal advice:** the specification states business rules and evidence requirements; it does
  not provide legal or tax advice.

---

## 10. Configuration Parameters

Parameters are business policy, not settings screens. Each has a scope (legal entity, module or
rule pack), an effective date and a business effect. A change that alters validation or reporting
behaviour requires approval under §9.2.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect |
|---|---|---|---|---|---|---|
| UEI-CFG-001 | E-invoicing enabled | bool | false | true, false | Legal entity | Enables validation and transmission for the entity. |
| UEI-CFG-002 | In-scope transaction types | set | B2B, B2G, G2B, G2G | any subset | Legal entity | Determines which party combinations are in scope. |
| UEI-CFG-003 | Phase revenue threshold | money | AED 50,000,000.00 | 0..999,999,999.99 | Module | Separates phase 1 from phase 2. |
| UEI-CFG-004 | Phase dates | object | go-live 2027-01-01, 2027-07-01, 2027-10-01; ASP appointment deadlines 2026-10-30, 2027-03-31, 2027-03-31 | valid dates | Module | Sets the mandatory implementation and ASP appointment dates by phase. |
| UEI-CFG-005 | Retention basis by entity | enum | TAXABLE_PERSON | TAXABLE_PERSON, NON_TAXABLE_PERSON | Legal entity | Selects the five-year base rule. |
| UEI-CFG-006 | One-ASP enforcement mode | enum | HARD | HARD, APPROVED_MIGRATION | Module | In HARD mode a second ASP is always blocked; in APPROVED_MIGRATION a replacement may be prepared but only one ASP may transmit and receive. |
| UEI-CFG-007 | Participant identifier scheme | string | 0235 | fixed at the 2026 baseline | Module | Sets the scheme used for all participant identifiers. |
| UEI-CFG-008 | Predefined endpoints | object | 9900000097, 9900000098, 9900000099 | fixed values | Module | Permits the three scenario-specific endpoints. |
| UEI-CFG-009 | Document type mapping | object | 380/381/389/261/480/81 | six codes | Rule pack | Maps category to type code. |
| UEI-CFG-010 | Tax categories and standard rate | object | S 5.00, Z 0.00, E 0.00, O 0.00, AE 0.00 | valid categories and rates | Rule pack | Determines the permitted tax treatments. |
| UEI-CFG-011 | Tax rounding basis | enum | DOCUMENT_PER_CATEGORY | DOCUMENT_PER_CATEGORY, LINE | Rule pack | Selects document-level or line-level tax rounding. |
| UEI-CFG-012 | Invoice number uniqueness scope | enum | SELLER_TYPE_YEAR | SELLER_TYPE_YEAR, SELLER_GLOBAL | Legal entity | Sets the duplicate-number scope. |
| UEI-CFG-013 | Duplicate lookback | int months | 24 | 12..120 | Legal entity | Sets how far back duplicate detection searches. |
| UEI-CFG-014 | Transmission deadline | object | 14 calendar days for a VAT registrant; 14 business days otherwise | 1..30 | Module | Sets the statutory transmission deadline. |
| UEI-CFG-015 | Retry policy | object | 3 attempts, 15-minute interval | 1..10 attempts, 1..1440 minutes | Module | Controls automatic retransmission of retryable failures. |
| UEI-CFG-016 | Status timeout | int hours | 24 | 1..168 | Module | Sets when a request becomes `TimedOut`. |
| UEI-CFG-017 | Reporting confirmation deadline | int days | 5 | 1..30 | Module | Sets when a missing FTA confirmation becomes overdue. |
| UEI-CFG-018 | Retention years | object | taxable 5, non-taxable 5, real estate 7 | 1..20 | Module | Sets the base retention periods. |
| UEI-CFG-019 | Extension periods | object | audit/dispute 4 years, voluntary disclosure 1 year, open matter 12 months | 0..10 years; 0..36 months | Module | Sets the retention extensions and the open-matter continuation. |
| UEI-CFG-020 | Credit-note approval threshold | money | AED 10,000.00 | 0..10,000,000.00 | Legal entity | Sets when independent approval is required. |
| UEI-CFG-021 | Reconciliation tolerance | money | AED 0.00 | 0.00..1.00 | Legal entity | Sets the amount tolerance for reconciliation. |
| UEI-CFG-022 | Buyer readiness validity | int months | 12 | 1..36 | Legal entity | Sets when a buyer readiness verification must be refreshed. |
| UEI-CFG-023 | Manual ASP upload allowed | bool | false | true, false | Legal entity | Permits the documented manual upload procedure during an ASP outage. |
| UEI-CFG-024 | Imported invoice extract allowed | bool | false | true, false | Legal entity | Permits validation from a signed ACR or ACP extract during an outage. |
| UEI-CFG-025 | Tax-group exclusion end date | date | 2028-12-31 | 2027-01-01..2029-12-31 | Module | Ends the temporary intra-group exclusion; the next day is in scope. |

---

## 11. Edge Cases and Error Handling

| # | Edge case | Business handling |
|---|---|---|
| 1 | Buyer has not implemented e-invoicing and has no participant identifier | Use `0235:9900000098`, set the fallback tax-invoice flag, and issue the regular tax invoice the buyer needs for input-tax recovery. |
| 2 | Deemed supply with no buyer | Use `0235:9900000097` and set the deemed-supply flag; where the business issues no invoice to a recipient, record the document for FTA reporting only and do not require a delivery confirmation. |
| 3 | Export where the receiver is not registered in Peppol | Use `0235:9900000099`, set the export flag, and record the customs reference and Incoterms where available. |
| 4 | Free Zone transaction where the beneficiary differs from the buyer | Capture the beneficiary name, identifier and address in addition to the buyer; both may be the same entity. |
| 5 | Margin-scheme supply | Record the margin-scheme transaction flag; the VAT amount displayed is `0.00` and the tax category is not used as a substitute for the flag. |
| 6 | Summary invoice with a negative total | Do not transmit a negative summary invoice; document the credit position with a credit note. |
| 7 | Continuous supply with retention | Invoice the amount payable after retention; issue the electronic tax invoice for the retained amount when it becomes due; do not put the retention calculation on the electronic invoice. |
| 8 | Advance payment already invoiced | Show the advance in the paid amount and reference the advance invoice in the preceding-invoice reference; do not use a negative line for the advance where the line amounts can reflect it. |
| 9 | Domestic reverse charge | Show the `AE` category, zero VAT, a narrative explaining the reverse charge, and the goods reference; a GTIN is required where the item is identified by a GTIN. |
| 10 | Credit note for multiple original invoices | Provide one reference per original and cap each correction against its own original; the credit note's primary original is the first reference. |
| 11 | Rejection received after acceptance | Treat it as a buyer dispute: keep the accepted status, open an exception, and require an approved override before any status change. |
| 12 | ASP timeout but the document was actually delivered | Query the status; if delivery is confirmed, record it and mark the timeout as resolved without retransmitting. |
| 13 | Reporting confirmation arrives after the deadline | Record it as reported, retain the late-confirmation evidence, and close the reporting exception with the delay reason. |
| 14 | Credit note issued in a later tax period | Include it in the later register and reporting population; do not rewrite the signed-off original period. |
| 15 | Tax-group boundary dates | 2027-01-01 through 2028-12-31 are excluded; 2029-01-01 is in scope. The document date determines the treatment. |
| 16 | Leap-day retention anniversary | If the anniversary does not exist, use the last day of the month (29 February plus five years becomes 28 February). |
| 17 | Master-data change after validation | The snapshot is unchanged; a new document uses the new data. Do not retroactively revalidate. |
| 18 | Rule-pack change during a period | Documents validated before the effective date use the old pack; later documents use the new pack. The register records both versions. |
| 19 | Buyer readiness expired | Warn at validation; block only where the endpoint cannot be resolved or the fallback treatment is not approved. |
| 20 | ASP accreditation expires mid-period | Block new submissions, keep existing documents visible, and require an approved ASP replacement or reinstatement. |
| 21 | Manual status override | Record the before and after status, reason, approver and evidence; the payload is never changed. |
| 22 | No tax period for a document | Block retention calculation with UEI-E-027 until the tax period is supplied. |
| 23 | Duplicate detected after the first document was rejected | Permit a replacement only with a new number and UUID and link it to the rejected original. |
| 24 | Currency other than AED | The invoice currency may be foreign; the VAT accounting currency and exchange rate are recorded where required; tax is reported in the applicable currency. |

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

These assumptions underpin the requirements. A change to any assumption triggers a review of the
affected functional requirements and interfaces.

| ID | Assumption | Impact if wrong |
|---|---|---|
| UEI-A-01 | ACR and ACP supply the complete commercial and tax data through the interfaces in §7.2. | UEI would need a manual capture process and the validation would be less reliable. |
| UEI-A-02 | One taxpayer profile represents one legal entity and one TIN. | Multiple TINs per entity would require a profile split and a participant-identity review. |
| UEI-A-03 | The tax period is a month or a quarter and is known before the register opens. | Retention and reconciliation dates would be unreliable. |
| UEI-A-04 | The ASP returns statuses and FTA references through the contract in §7.2.4. | Reporting status would have to be reconciled manually from ASP reports. |
| UEI-A-05 | PINT AE validation rules are maintained in a versioned rule pack, not hard-coded. | A MoF change could require a software change and delay compliance. |
| UEI-A-06 | The buyer's participant identifier is available from master data or the ASP at validation. | The document would use a predefined endpoint or be blocked. |
| UEI-A-07 | B2C transactions are recorded for VAT purposes but never transmitted through UEI. | A future extension of the system to B2C would need a new scope decision. |
| UEI-A-08 | The taxpayer has one active ASP at a time and notifies it of registered-data changes. | Multi-ASP or late notification would breach the one-ASP and notification rules. |

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| UEI-OQ-001 | How should the module treat an entity that has different TINs across its VAT and Corporate Tax profiles? | The seller participant identifier and the seller tax identifier could diverge. | Obtain an FTA written clarification; until then, use the TIN recorded on the taxpayer profile and flag the mismatch as an exception. |
| UEI-OQ-002 | Should the tax-group grace period be modelled as an exclusion or as a deferred obligation in the register? | The register and the exclusion report could understate future obligations. | Model it as an exclusion with an expiry date and a re-inclusion task; confirm with the tax adviser. |
| UEI-OQ-003 | Should a single credit note be allowed to reference multiple original invoices in one document? | The data model currently supports one primary original plus additional references. | Confirm with the ASP and PINT AE rule pack; extend `CreditNoteReference` if required. |
| UEI-OQ-004 | What is the regulator's expected confirmation deadline for FTA reporting through the ASP? | The reporting-overdue control uses a configured five days. | Confirm with the ASP and the MoF guidance; keep the value configurable. |
| UEI-OQ-005 | Can a buyer rejection after acceptance reverse a reporting confirmation? | The status model keeps acceptance and opens a dispute. | Confirm the FTA/ASP correction process; use a credit note if the original must be reversed. |
| UEI-OQ-006 | What records fall within "real estate records" for the seven-year retention? | Over- or under-retention of real-estate documents. | Obtain tax advice and define the document classes in the retention policy. |
| UEI-OQ-007 | Does a voluntary disclosure outside the fifth year affect retention? | The one-year extension may be misapplied. | Apply the extension only to a disclosure submitted in the fifth year; record the advice. |
| UEI-OQ-008 | Is a manual ASP-portal upload acceptable evidence of transmission during an outage? | The manual mode could be treated as non-compliant. | Confirm with the ASP and the Tax and Compliance Manager; retain portal evidence and a daily review. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources are public official publications. They were opened on 2026-12-07. No source code,
database schema, private API documentation or leaked material was used.

| ID | Title | Publisher | URL | Access date | What it informed |
|---|---|---|---|---|---|
| SRC-01 | UAE eInvoicing portal | UAE Ministry of Finance | https://mof.gov.ae/en/about-us/initiatives/einvoicing/ | 2026-12-07 | Official document set, current versions and the list of implementing decisions. |
| SRC-02 | UAE Electronic Invoicing Guidelines, Version 2.1 (25 November 2026) | UAE Ministry of Finance | https://mof.gov.ae/wp-content/uploads/2026/10/UAE-Electronic-Invoicing-Guidelines_En.pdf | 2026-12-07 | Five-corner model, scope, exclusions, phases, document categories, scenarios, tax categories, retention and taxpayer identification. Version 2.0 (26 October 2026) is superseded; the current v2.1 was retrieved from the same official location. |
| SRC-03 | UAE Electronic Invoice Mandatory Fields, Version 1.1 (28 October 2026) | UAE Ministry of Finance | https://mof.gov.ae/wp-content/uploads/2026/10/UAE-Electronic-Invoice-Mandatory-Field-Requirements.pdf | 2026-12-07 | 51 mandatory fields for an electronic tax invoice, 49 for a commercial electronic invoice, field groups, transaction type flags and identification fields. |
| SRC-04 | Ministerial Decision No. 243 of 2025 on the Electronic Invoicing System | UAE Ministry of Finance | https://mof.gov.ae/wp-content/uploads/2025/10/Ministerial-Decision-no.-243-of-2025-on-the-Electronic-Invoicing-System.pdf | 2026-12-07 | Scope, exclusions, one-ASP obligation, issuance and correction obligations, self-billing, agent billing, records and access. |
| SRC-05 | Ministerial Decision No. 244 of 2025 on the Implementation of the Electronic Invoicing System, as amended by Ministerial Decision No. 66 of 2026 | UAE Ministry of Finance | https://mof.gov.ae/wp-content/uploads/2025/10/Ministerial-Decision-No.-244-of-2025-on-the-Implementation-of-the-Electronic-Invoicing-System.pdf and https://mof.gov.ae/wp-content/uploads/2026/05/Ministerial-Resolution-No.-66-of-2026-Amending-Certain-Provisions-of-Ministerial-Resolution-No.-244-of-2025-Regarding-the-Implementation-of-the-Electronic-Invoicing-System-En-20260514.pdf | 2026-12-07 | Pilot, voluntary and mandatory phases; revenue thresholds; ASP appointment deadlines; B2C exclusion. |
| SRC-06 | Ministerial Decision No. 197 of 2026 amending certain provisions of Ministerial Decision No. 243 of 2025 | UAE Ministry of Finance | https://mof.gov.ae/wp-content/uploads/2026/10/Ministerial-Decision-No.-197-of-2026-%E2%80%93-Amending-Certain-Provisions-of-Ministerial-Decision-No.-243-of-2025-on-the-Electronic-Invoicing-System_En.pdf | 2026-12-07 | 24-month tax-group exclusion from 1 January 2027, 14-business-day transmission rule, removal of the storage-location rule and repeal of the system-failure notice. |
| SRC-07 | Tax invoices — VAT knowledge centre guide | UAE Federal Tax Authority | https://tax.gov.ae/Datafolder/Files/Pdf/2023/Knowledge%20Center%20Page/VAT11%20-%20Tax%20invoices%20En.pdf | 2026-12-07 | VAT tax-invoice content, 14-calendar-day delivery rule, simplified invoice conditions, and the separate nature of the VAT tax-invoice obligation. |

### 13.2 Derivation Notes

**S** means the statement is supported by a source in §13.1. **D** means it is the project's own
business analysis and carries no third-party claim. The specification does not reproduce source
text; it paraphrases the business rules and adds the local operating model.

| # | Statement in this specification | S/D | Basis |
|---|---|---|---|
| 1 | The UAE model has five corners: supplier, supplier ASP, buyer ASP, buyer, FTA. | S | SRC-02, SRC-04. |
| 2 | Electronic invoices are PINT AE XML and have no QR code or barcode. | S | SRC-02 §5.3. |
| 3 | B2B, B2G, G2B and G2G are in scope; B2C, C2B, C2G and C2C are out of scope. | S | SRC-02 §6.2, SRC-05. |
| 4 | The supplier appoints one ASP for both sending and receiving. | S | SRC-02 §6.1, SRC-04 Article 5. |
| 5 | The participant identifier is scheme `0235` plus the 10-digit TIN, not the 15-digit TRN. | S | SRC-02 §2 and §6, SRC-03 §2. |
| 6 | The mandatory-field set is 51 fields for an electronic tax invoice and 49 for a commercial electronic invoice, in six groups. | S | SRC-03 §4.1 and §4.2. |
| 7 | The six document type codes are 380, 381, 389, 261, 480 and 81. | S | SRC-02 §10.1 and the PINT AE billing specification it references; SRC-03 field 3. The code-to-category mapping is applied locally. |
| 8 | There is no PINT AE debit-note document type; a price increase is a new invoice or a credit note and reissue. | D | Derived from the six supported codes and the absence of a debit-note code in the source set. |
| 9 | The tax-group exclusion runs for 24 months from 1 January 2027 to 31 December 2028. | S | SRC-06 Article 2, SRC-02 §6.3.3. |
| 10 | The phase dates are 1 January 2027 for revenue at or above AED 50 million, 1 July 2027 below it, and 1 October 2027 for government entities. | S | SRC-05 Article 5, SRC-02 §8.3. |
| 11 | Retention is five years after the tax period, five years from the end of the calendar year, or seven years for real estate, with four-year and one-year extensions. | S | SRC-02 §5.4. |
| 12 | The transmission deadline is 14 business days from the date of business transaction, subject to the VAT tax-invoice timeline. | S | SRC-06 Article 2; SRC-07 for the 14-calendar-day VAT timeline. |
| 13 | A registered-data change must be notified to the ASP within five business days. | S | SRC-04 Article 5(3). |
| 14 | Predefined endpoints `0235:9900000097`, `0235:9900000098` and `0235:9900000099` are used for deemed supply, buyer not subject, and export. | S | SRC-02 §10.2.2, §10.4 and §18.3.3. |
| 15 | The margin scheme is a transaction flag, not a sixth tax category; the tax amount displayed is zero. | S | SRC-02 §10.4 and §10.5; SRC-03 field 5. |
| 16 | E-invoicing does not replace the VAT tax-invoice or tax-credit-note obligation. | S | SRC-02 §6.2, SRC-07. |
| 17 | The e-invoice data-location rule was removed; records must still be retained and producible to the FTA. | S | SRC-06 Article 2 (Article 11), SRC-02 §5.4. |
| 18 | The system-failure notification was repealed. | S | SRC-06 Article 3. |
| 19 | A buyer that is not onboarded receives the electronic invoice at `0235:9900000098` and may still need a regular tax invoice. | S | SRC-02 §10.2.2, SRC-04. |
| 20 | The module posts no journal entry; ACR and ACP post the receivable, payable and tax. | D | Project ownership boundary in §7.6 and the shared posting conventions. |
| 21 | The exchange status model (Draft, Validated, Queued, Transmitted, Delivered, Accepted, Rejected, Reported, Corrected, Cancelled) is a local operating model. | D | Derived from the five-corner confirmation flow in SRC-02 §5.1; the sources do not prescribe UI states. |
| 22 | The request, response, idempotency and retry model is a local control design. | D | Derived from the need to prevent duplicate transmission and preserve evidence. |
| 23 | The e-invoice register, reconciliation, exception and retention-record entities are local control designs. | D | Derived from the compliance obligations in SRC-02, SRC-04 and SRC-07. |
| 24 | The credit-note cap and remaining-creditable calculation are local controls. | D | Derived from the correction obligation in SRC-04 Article 6(2) and the VAT credit-note rules referenced by SRC-07. |
| 25 | The retention date arithmetic, leap-day rule and the treatment of open audits at the extended end date are local interpretations. | D | Derived from the periods in SRC-02 §5.4; confirmation is recorded in UEI-OQ-006 and UEI-OQ-007. |
| 26 | The 51/49 field applicability to self-billed categories follows the applicable PINT AE self-billing rule set. | D | Derived from SRC-02 §10.3 and the PINT AE self-billing specification it references; the exact self-billed field count is rule-pack configuration. |
| 27 | The prohibited forms list (debit note, proforma, statement, receipt, PDF, image) is a local control statement. | D | Derived from SRC-02 §10.1 and SRC-03; PDF and image are explicitly not electronic invoices. |
| 28 | The tax category letters `S`, `Z`, `E`, `O` and `AE` are the PINT AE code values used by the rule pack. | D | The Guidelines describe the six treatments in words; the letter values come from the PINT AE specification referenced by the MoF. Confirm against the current PINT AE release when loading a rule pack. |

---

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| UEI-FR-001 | Determine whether a transaction is in scope | Must | 3.1 |
| UEI-FR-002 | Record an out-of-scope document without transmission | Must | 3.1 |
| UEI-FR-003 | Apply the tax-group temporary exclusion | Must | 3.1 |
| UEI-FR-004 | Apply the implementation phase, voluntary mode and other exclusions | Must | 3.1 |
| UEI-FR-005 | Maintain the taxpayer e-invoicing profile | Must | 3.2 |
| UEI-FR-006 | Enforce the one-ASP rule | Must | 3.2 |
| UEI-FR-007 | Onboard the ASP through test and production | Must | 3.2 |
| UEI-FR-008 | Maintain the participant identifier and notify the ASP of changes | Must | 3.2 |
| UEI-FR-009 | Determine the document category and type code | Must | 3.3 |
| UEI-FR-010 | Assign and protect the invoice number and UUID | Must | 3.3 |
| UEI-FR-011 | Support self-billing and reject unsupported document forms | Must | 3.3 |
| UEI-FR-012 | Capture the mandatory seller, buyer and beneficiary party data | Must | 3.4 |
| UEI-FR-013 | Capture invoice lines, tax breakdown and document totals | Must | 3.4 |
| UEI-FR-014 | Capture payment terms, references and scenario flags | Must | 3.4 |
| UEI-FR-015 | Generate the PINT AE XML | Must | 3.4 |
| UEI-FR-016 | Validate mandatory fields | Must | 3.5 |
| UEI-FR-017 | Validate tax and participant identifiers | Must | 3.5 |
| UEI-FR-018 | Validate arithmetic and totals | Must | 3.5 |
| UEI-FR-019 | Detect duplicates | Must | 3.5 |
| UEI-FR-020 | Validate dates, deadlines and document relationships | Must | 3.5 |
| UEI-FR-021 | Submit a validated document to the ASP | Must | 3.6 |
| UEI-FR-022 | Record delivery and acceptance | Must | 3.6 |
| UEI-FR-023 | Record the FTA reporting outcome | Must | 3.6 |
| UEI-FR-024 | Retry failed transmissions without changing identity | Must | 3.6 |
| UEI-FR-025 | Receive inbound electronic invoices | Must | 3.6 |
| UEI-FR-026 | Issue a credit note against an original | Must | 3.7 |
| UEI-FR-027 | Remediate a rejected invoice | Must | 3.7 |
| UEI-FR-028 | Prohibit editing an issued document and manage disputes | Must | 3.7 |
| UEI-FR-029 | Maintain buyer e-invoicing readiness | Should | 3.8 |
| UEI-FR-030 | Snapshot party and tax data on the document | Must | 3.8 |
| UEI-FR-031 | Reconcile the register to ACR | Must | 3.9 |
| UEI-FR-032 | Reconcile inbound e-invoices to ACP | Must | 3.9 |
| UEI-FR-033 | Reconcile e-invoice tax to the VAT return | Must | 3.9 |
| UEI-FR-034 | Calculate the retention period | Must | 3.10 |
| UEI-FR-035 | Apply audit, dispute and legal-hold extensions | Must | 3.10 |
| UEI-FR-036 | Dispose of records only with authority | Must | 3.10 |
| UEI-FR-037 | Enforce segregation of duties | Must | 3.11 |
| UEI-FR-038 | Retain an immutable audit trail | Must | 3.11 |
| UEI-FR-039 | Control rule-pack versions | Must | 3.11 |
| UEI-FR-040 | Provide e-invoice compliance reporting and evidence | Must | 3.12 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **ACK** | A business acknowledgement from the ASP that a document was accepted for processing; it is not a delivery or acceptance confirmation. |
| **ASP message identifier** | The ASP's own reference for a submission or response, retained as evidence and used to correlate later status queries. |
| **Business transaction date** | The earlier of the date the business transaction occurred and the date payment was received; the starting point for the transmission deadline. |
| **Certificate of disposal** | The retained evidence that a record was disposed of after its retention end date, with the approving actor and the list of disposed objects. |
| **Correlation identifier** | A UEI-generated identifier that links a request, its responses and its status events. |
| **Credit-note reason code** | A code from the permitted list that states why the original invoice is being reduced, for example a return, a price change, a cancellation or an administrative error. |
| **Deemed supply** | A supply treated as taxable for VAT although no consideration is received, such as a gift above the threshold or private use of business assets. |
| **Document category** | The business class of the document: tax invoice, tax credit note, commercial invoice or commercial credit note, with a self-billed variant where permitted. |
| **Document type code** | The PINT AE code `380`, `381`, `389`, `261`, `480` or `81`. |
| **E-invoice register** | The controlled population of documents for a legal entity and tax period, with totals, statuses and reconciliation results. |
| **Endpoint** | The Peppol address formed by the `0235` scheme and the 10-digit TIN, or a permitted predefined value. |
| **Excluded transaction** | A business transaction for which the Electronic Invoicing System imposes no exchange or reporting requirement. |
| **Fallback tax invoice** | The regular tax invoice that a buyer may still need for input-tax recovery when it has not implemented e-invoicing. |
| **Five-corner model** | The exchange chain supplier, supplier ASP, buyer ASP, buyer and FTA. |
| **FTA reference** | The identifier returned by the FTA when tax data has been successfully reported. |
| **Idempotency key** | The key that makes a replay return the original result instead of creating a second document, request or status event. |
| **Invoice transaction type code** | An eight-position flag string for free zone, deemed supply, margin scheme, summary invoice, continuous supply, disclosed agent billing, e-commerce and exports. |
| **Legal hold** | A directive that prevents disposal of records for litigation, investigation, audit or dispute. |
| **Mandatory field** | A field that must be present for the applicable document category, as defined by the current MoF mandatory-field set and the PINT AE rule pack. |
| **Margin scheme** | A VAT method that calculates tax on the supplier's margin rather than the full consideration. |
| **NACK** | A business rejection from the ASP, with error codes and the affected fields. |
| **Participant identifier** | The Peppol address of a party, `0235` plus the 10-digit TIN. |
| **PINT AE** | The Peppol International Invoice specification for the UAE. |
| **Predefined endpoint** | One of the three scenario-specific participant identifiers `9900000097`, `9900000098` or `9900000099`. |
| **Rejection** | A refusal by the ASP, the buyer's ASP, the buyer or the FTA that prevents or voids the intended exchange or reporting outcome. |
| **Retention end date** | The last date on which disposal is prohibited; disposal is permitted from the following day if no hold applies. |
| **Reverse charge** | A mechanism under which the buyer accounts for VAT on specified domestic goods; the invoice shows no VAT and carries a narrative. |
| **Rule pack** | The effective-dated configuration of PINT AE version, mandatory fields, document types, tax categories and validation rules. |
| **Self-billing** | The buyer issues the electronic invoice or credit note on the supplier's behalf, only where both parties are VAT registrants. |
| **Tax category** | The line's VAT treatment: `S`, `Z`, `E`, `O` or `AE`. |
| **Tax group** | Two or more persons registered with the FTA as a single taxable person. |
| **Tax point date** | The date on which VAT becomes due; it may differ from the issue date. |
| **TIN** | The 10-digit Tax Identification Number assigned by the FTA. |
| **TRN** | The 15-digit Tax Registration Number issued by the FTA for a tax registration. |
| **UUID** | The unique identifier of an electronic invoice or credit note, used to prevent duplication. |

---

## Appendix C. Standalone Build Checklist

A team that has only this specification and the stubs in §7.2 can build and accept UEI by completing
the following checklist.

1. **Data model.** Implement the 19 owned entities in §2.1 with their fields, invariants and
   lifecycles; implement the six external entity views in §2.2.
2. **Scope engine.** Implement UEI-ALG-001 with the B2B/B2G/G2B/G2G matrix, the B2C exclusion, the
   tax-group window, the sovereign, airline and financial-services exclusions, and the passive
   holding case.
3. **Taxpayer and ASP onboarding.** Implement the taxpayer profile, the one-ASP rule, test and
   production onboarding, the participant identity, the five-business-day notification, and the
   go-live gate.
4. **Document identity.** Implement the six document type codes, the number uniqueness scope, the
   UUID and the self-billing conditions.
5. **PINT AE data.** Implement the 51/49 field groups, party snapshots, line data, tax breakdown,
   totals, payment terms, scenario flags and preceding-invoice references.
6. **Validation.** Implement mandatory fields, TRN/TIN/participant identifiers, arithmetic,
   duplicates, dates and relationships, with one consolidated error result.
7. **Algorithms.** Implement UEI-ALG-001 to UEI-ALG-009, including the worked examples as acceptance
   tests.
8. **Exchange stub.** Implement the simulated ASP with deterministic `QUEUED`, `SENT`, `DELIVERED`,
   `ACCEPTED`, rejection and timeout paths.
9. **Status model.** Implement the eight state machines in §2.4, the request and response evidence,
   the idempotency keys and the out-of-order rules.
10. **Corrections.** Implement credit-note references, reason codes, the remaining-creditable cap,
    the approval threshold and rejected-invoice remediation.
11. **Inbound processing.** Implement inbound validation, storage, ACP delivery and the unmatched
    inbound exception.
12. **Reconciliation.** Implement the ACR, ACP and VAT reconciliations, the register close and the
    sign-off gate.
13. **Retention.** Implement the 5/5/7 base periods, the four-year and one-year extensions, legal
    hold, disposal approval and the disposal certificate.
14. **Controls.** Implement the segregation-of-duties pairs, the approval matrix, the immutable
    audit trail and the rule-pack lifecycle.
15. **Reports.** Implement UEI-RPT-001 to UEI-RPT-018 with their grain, parameters and totals.
16. **Configuration.** Implement UEI-CFG-001 to UEI-CFG-025 with scope and effective dating.
17. **Degraded modes.** Implement the optional-peer modes, the imported-extract mode and the manual
    ASP-upload mode, each with the stated production permission.
18. **Contract tests.** Pass CTS-01 to CTS-35 in §7.8 without any peer implementation.
19. **Arithmetic.** Recompute the worked examples in §4.2 and §5; all amounts must match to the
    currency minor unit.
20. **Acceptance.** Demonstrate that no journal is posted by UEI and that every compliance event is
    traceable to ACR or ACP for its accounting consequence.

---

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

**Global data in this module:** PINT AE schema and mandatory-field definitions are global; e-invoices, ASP profiles, requests, and retention records are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| EInvoice | `(tenant_id, legal_entity_id, seller_trn, invoice_number); also (tenant_id, uuid)` |
| EInvoiceRequest | `(tenant_id, e_invoice_id, request_id)` |
| AspProfile | `(tenant_id, legal_entity_id, asp_id)` |
| EInvoiceRegister | `(tenant_id, legal_entity_id, period)` |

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


*End of specification.*
