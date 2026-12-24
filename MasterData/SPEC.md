---
module_id: MDM
module_name: Master Data Management
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL]
  optional: [MCR, VAT, CSB, ACP, ACR, HRS, INV, SAL, PUR]
provides_to: [ACP, ACR, CSB, GNL, HRS, INV, SAL, PUR, VAT, FAS, PDC, PYR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Master Data Management — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial specification of the Master Data Management module (MDM) at the project baseline: party identity and roles, contacts, addresses, tax registrations, counterparty bank references, groups, payment terms, items and services, units of measure, item categories, price-list headers, shared reference data, duplicate detection and merge, approval and effective dating, multi-company sharing, data-quality scoring, import/export validation, distribution, audit, and retention. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Master Data Management module (MDM) is the **golden-record owner** for the business entities that
every other ERP module refers to: customers and suppliers, their contacts, addresses, tax
registrations and bank-account references; items and services; units of measure and their conversions;
item categories; customer and supplier groups; payment terms; price-list headers; shared reference
codes; and the cross-module identifiers that connect these records to legacy systems, external
registries, and consumer modules.

MDM is a **record stewardship, identity resolution, and controlled-distribution** module. It decides
which record is the golden record, which duplicate is retired, which field value survives a merge,
when a change becomes effective, which companies may use a record, how good the record is, and which
consumers have acknowledged the published version. It supplies a stable canonical identifier and an
effective-dated snapshot to Accounts Payable (ACP), Accounts Receivable (ACR), Human Resources (HRS),
Inventory (INV), Sales (SAL), Procurement (PUR), Cash and Bank (CSB), Fixed Assets (FAS), Post-Dated
Cheques (PDC), Payroll (PYR), General Ledger (GNL), and GCC VAT (VAT).

MDM does **not** post journal entries, value stock, calculate prices or discounts, determine tax,
calculate payroll, grant credit, or execute payments. It owns the master record; the consuming module
owns the transaction and the operational policy that extends the master for its own domain. A
price-list **header** is master data; its price lines, price rules, and price calculation belong to the
consuming sales or procurement domain. A party **bank-account reference** is master data; the company's
own bank accounts and bank master belong to Cash and Bank.

The module is designed for a **small or medium enterprise** that may operate one legal entity or
several, may share one tenant across companies, and may start with spreadsheets before it has any
consumer module. It therefore supports manual entry, validated bulk import, staged approval, and a
standalone mode in which exported snapshots replace online distribution.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| One golden record per real-world party | Every customer, supplier, contact, and remittance account resolves to one canonical identifier and one effective version. |
| Duplicates are detected and resolved | Every duplicate candidate has a score, a reason, an owner, and a decision; every merge has a survivorship record. |
| Master changes are controlled | Every change to a controlled field has a requester, an approver, an effective date, and evidence. |
| History is explainable | Any record can be reproduced as it stood on a past date, with its source reference and evidence hash. |
| Every module uses the same identifier | Consumers store the MDM canonical identifier; cross-references reconcile legacy and external identifiers to it. |
| Data quality is measurable | Every active record has a quality score and grade; below-threshold records have a remediation owner. |
| Bulk data is safe | Every import is validated before commit; every export has a row count and a control total. |
| Multi-company use is deliberate | A record is either tenant-wide, shared with named companies, or restricted; sharing changes are audited. |
| The module works before its peers exist | A manual legal-entity register and file-based distribution allow acceptance without GNL or any consumer. |

### 1.3 In Scope

1. **Party identity.** Business partners as organizations, individuals, partnerships, or government
   entities; customer and supplier roles; legal name, display name, registration country, default
   currency, language, and status.
2. **Party relationship data.** Contacts, addresses, tax registrations, and counterparty bank-account
   references, each effective-dated and independently verifiable.
3. **Classification.** Customer and supplier groups with inherited defaults, and item categories with a
   controlled hierarchy.
4. **Commercial master definitions.** Payment-term definitions and price-list headers. MDM stores the
   definition, not the calculation of a due date, discount, or price.
5. **Items and services.** Item identity, type, base unit, category, purchasable/sellable flags, stock
   tracking attribute, tax-classification reference, and status.
6. **Units of measure.** Units, reference units per category, rounding precision, whole-number rules,
   and effective-dated conversion factors between units.
7. **Shared reference data.** Controlled code sets used across modules, such as countries, subdivisions,
   industries, Incoterms, address types, contact roles, and payment-term bases.
8. **Identity resolution.** Duplicate detection, candidate review, merge, survivorship, restoration, and
   cross-reference maintenance.
9. **Change governance.** Change requests, approval workflow, segregation of duties, effective dating,
   future activation, deactivation, and reactivation.
10. **Distribution and stewardship.** Multi-company sharing, published snapshots and events, consumer
    acknowledgement and reconciliation, data-quality scoring, import/export validation, audit, legal
    hold, retention, and purge.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Journal entries, ledger accounts, posting periods, and accounting balances | Owned by GNL. MDM has no accounting consequence and posts nothing. |
| Stock quantities, stock valuation, warehouses, and inventory movements | Owned by Inventory. MDM defines the item and its base unit; it never values or moves stock. |
| Price lines, price rules, discounts, surcharges, and price calculation | Owned by the sales and procurement domains. MDM owns the price-list header only. |
| Tax rates, tax determination, tax returns, and e-invoice content | Owned by the tax and e-invoicing modules. MDM stores a tax-registration reference and a tax-classification reference. |
| Credit limits, credit holds, dunning, and collections | Owned by Accounts Receivable as a customer extension of the golden record. |
| Supplier payment holds, withholding profiles, payment methods, and cheque policy | Owned by Accounts Payable as a supplier extension of the golden record. |
| Employee, position, job, and payroll master data | Owned by Human Resources and Payroll. HRS consumes MDM reference data but does not source employee identity from MDM. |
| Company bank accounts, bank master, and bank reconciliation | Owned by Cash and Bank. MDM stores only the counterparty's remittance reference. |
| Fixed-asset register, depreciation, and capitalization | Owned by Fixed Assets. An asset item in MDM is a classification, not an asset record. |
| User-interface layout, screen design, database schema, API protocol, and infrastructure | Project-wide exclusion. MDM states business rules, data, events, and evidence. |
| Legal advice on registration validity or data protection | External. MDM records the validation result and the evidence reference. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Master Data Steward** | Creates and maintains party, item, unit, category, group, payment-term, price-list-header, and reference records; investigates duplicates; prepares merges. |
| **Master Data Approver** | Approves new controlled records, sensitive field changes, merges, restorations, and deactivations within delegated authority. |
| **Data Owner** | Sets the approval policy for an entity type and accepts accountability for its quality and sharing. |
| **Data Quality Analyst** | Monitors scores, duplicate candidates, missing fields, stale verifications, and remediation queues. |
| **Finance Master Data Administrator** | Maintains finance-relevant party data, tax registrations, payment terms, and company sharing for financial modules. |
| **Procurement Master Data Administrator** | Maintains supplier roles, purchasing defaults, supplier groups, and supplier-item references. |
| **Sales Master Data Administrator** | Maintains customer roles, sales groups, price-list headers, and customer-item references. |
| **Inventory Master Data Administrator** | Maintains items, categories, units, and conversions used by stock and warehouse processes. |
| **HRS Master Data Administrator** | Consumes shared reference data and confirms that organization and location references are usable by HRS. |
| **Legal Entity Administrator** | Maintains the legal-entity and company structure in GNL and confirms which companies may use a record. |
| **Internal Auditor** | Samples changes, approvals, merges, sharing decisions, imports, exports, and purges. |
| **Integration Steward** | Maintains cross-references, source-system codes, and identifier reconciliation with legacy and external systems. |
| **Data Protection Officer** | Approves retention, legal hold, purge, and the treatment of personal data in contacts and sole-trader parties. |
| **Consumer Module** | Requests a master record, receives snapshots and events, and acknowledges the version it has accepted. |
| **Bank Verification Service** | Confirms that a counterparty bank-account reference is valid for the named holder and currency. |
| **Tax Registration Validator** | Confirms that a tax registration number is valid for the stated jurisdiction and registration type. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **Master data** | Business data that is shared across transactions and modules and is not itself a transaction: parties, items, units, categories, groups, terms, price-list headers, and reference codes. |
| **Golden record** | The single current master record that MDM declares authoritative for a real-world entity, identified by a canonical identifier. |
| **Canonical identifier** | The immutable MDM identifier that consumers store and use to refer to a master record across versions and merges. |
| **Party** | A customer, supplier, prospect, carrier, or other organization or individual with which the enterprise has a business relationship. |
| **Party role** | The business capacity in which a party is used: customer, supplier, prospect, carrier, or other. One party may hold several roles. |
| **Customer group / supplier group** | A classification node that supplies inherited defaults and reporting structure for parties of one role type. |
| **Contact** | A person associated with a party for a business purpose, with role, communication details, and consent status. |
| **Address** | A location associated with a party for billing, shipping, registered office, remittance, or another purpose. |
| **Tax registration** | A reference to a party's registration with a tax authority, identified by jurisdiction, registration type, and registration number. |
| **Bank-account reference** | A counterparty's remittance account, stored in masked form with verification status and evidence. It is not a company bank account and not a ledger account. |
| **Item** | A good, service, asset, or consumable that the enterprise buys, sells, stocks, or references. |
| **Service item** | An item that is not stocked and is delivered as work or advice. |
| **Unit of measure (UoM)** | A unit in which an item quantity is expressed, such as each, kilogram, litre, box, or hour. |
| **Base unit** | The unit in which an item's quantities are recorded by default. |
| **Conversion factor** | The number of target units in one source unit, effective-dated and exact. |
| **Item category** | A node in the item-classification hierarchy that supplies inherited defaults and reporting structure. |
| **Price-list header** | The master definition of a price list: name, type, currency, country scope, channel, priority, and validity. It contains no prices. |
| **Payment term** | A definition of when an invoice becomes due and what early-settlement discount applies. The definition is master data; the due-date calculation belongs to the transaction module. |
| **Reference code** | A controlled code value in a shared set, effective-dated and owned by MDM. |
| **Cross-reference** | A mapping between an MDM canonical identifier and an identifier used by a legacy system, external registry, or consumer module. |
| **Duplicate candidate** | A pair of records of the same entity type that may represent the same real-world entity, with a score and match reasons. |
| **Merge** | The controlled consolidation of two records into one survivor, with field-level survivorship, identifier redirection, and audit evidence. |
| **Survivorship** | The rule that decides which value survives a merge for each field. |
| **Effective dating** | The practice of recording the date range in which a version of a record is valid, so that consumers can request the version effective on a business date. |
| **Deactivation** | The controlled withdrawal of a record from new use while preserving its history and existing references. |
| **Data-quality score** | A 0–100 composite measure of completeness, validity, uniqueness, consistency, and timeliness, with a letter grade. |
| **Control total** | A separately computed total used to prove that an import or export preserved every row and every numeric value. |
| **Evidence hash** | A digest of the source document or validation response retained as proof of what was verified. |
| **Legal hold** | A directive that prevents purge of named records for a legal, regulatory, or dispute reason. |
| **Tenant** | The isolation boundary for all master data. Every tenant-scoped record carries `tenant_id` as the leading key component. |
| **Company sharing** | The rule that determines whether a record is usable tenant-wide, by named legal entities, or by its owner only. |

---

## 2. Domain Model

### 2.1 Owned Entities

MDM owns the golden records for business partners, party roles, contacts, addresses, tax
registrations, counterparty bank references, customer and supplier groups, payment terms, items,
units of measure, conversions, item categories, price-list headers, shared reference codes, company
sharing, cross-references, duplicate candidates, merge cases, change requests, quality scores, and
import jobs. It does not own legal entities, currencies, tax rates, company bank accounts, stock,
prices, credit limits, supplier payment holds, employees, assets, or journals.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key, every tenant-scoped natural unique key, every composite foreign key, and every
tenant-scoped index. A cross-tenant reference is prohibited. Every score, percentage, conversion
factor, quantity, and control total is an exact decimal equivalent to Java `BigDecimal`, stored as
PostgreSQL `NUMERIC`; binary floating point is never used. JSON payloads carry decimals as strings.
*(Shared definition, locally restated.)*

**Lifecycle pattern.** The state machines in §2.4 cover the aggregates whose transitions branch. Child
and reference entities follow the same create, activate, deactivate, and retain pattern through their
status field. Verification statuses follow `UNVERIFIED → PENDING → VERIFIED` or `FAILED`, then `EXPIRED`;
a reversal is a new version, not a status edit. Every status change is audited. Point-in-time records
such as `DataQualityScore` have no status lifecycle and are never updated after they are written.

#### 2.1.1 BusinessPartner

```json
{
  "name": "BusinessPartner",
  "kind": "aggregate_root",
  "description": "The golden record of a customer, supplier, or other party, with commercial defaults and controlled status.",
  "identity": ["tenant_id", "partner_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "partner_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "partner_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "display_name", "type": "string(200)", "required": true},
    {"name": "party_type", "type": "enum(ORGANIZATION|INDIVIDUAL|PARTNERSHIP|GOVERNMENT)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "default_currency", "type": "string(3)", "required": true},
    {"name": "default_language", "type": "string(10)", "required": false},
    {"name": "group_id", "type": "ref(PartyGroup)", "required": false},
    {"name": "payment_term_id", "type": "ref(PaymentTerm)", "required": false},
    {"name": "parent_partner_id", "type": "ref(BusinessPartner)", "required": false},
    {"name": "status", "type": "enum(DRAFT|PENDING_APPROVAL|ACTIVE|SUSPENDED|INACTIVE|MERGED|ARCHIVED)", "required": true},
    {"name": "version", "type": "integer", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "supersedes_id", "type": "ref(BusinessPartner)", "required": false},
    {"name": "merged_into_id", "type": "ref(BusinessPartner)", "required": false},
    {"name": "golden_record_source", "type": "string(40)", "required": true},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "quality_score", "type": "decimal(5,1)", "required": true},
    {"name": "quality_grade", "type": "enum(A|B|C|D)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false},
    {"name": "record_hash", "type": "string(64)", "required": true},
    {"name": "activated_at", "type": "datetime", "required": false},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true}
  ],
  "invariants": [
    "partner_number is unique within the tenant",
    "legal_name and display_name are not blank",
    "registration_country is an ISO 3166-1 alpha-2 code",
    "default_currency is an ISO 4217 code",
    "a MERGED partner has merged_into_id and no ACTIVE role",
    "version increases by one for every applied change",
    "effective_to is later than effective_from when present",
    "quality_score is between 0.0 and 100.0",
    "record_hash covers every business field of the version"
  ],
  "lifecycle": "MDM-SM-001"
}
```

#### 2.1.2 PartyRole

```json
{
  "name": "PartyRole",
  "description": "The business capacity in which a party is used, with its role-specific group and validity.",
  "identity": ["tenant_id", "role_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "role_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "partner_id", "type": "ref(BusinessPartner)", "required": true},
    {"name": "role_type", "type": "enum(CUSTOMER|SUPPLIER|PROSPECT|CARRIER|OTHER)", "required": true},
    {"name": "group_id", "type": "ref(PartyGroup)", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "one ACTIVE role exists per partner and role_type",
    "an ACTIVE role has an ACTIVE partner",
    "the group_type of group_id matches role_type when the role is CUSTOMER or SUPPLIER",
    "an INACTIVE role is not accepted by a consumer for a new transaction",
    "a role with current consumer references is not deleted"
  ]
}
```

#### 2.1.3 Contact

```json
{
  "name": "Contact",
  "description": "A person associated with a party for a business purpose, with role, communication details, and consent.",
  "identity": ["tenant_id", "contact_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "contact_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "partner_id", "type": "ref(BusinessPartner)", "required": true},
    {"name": "full_name", "type": "string(160)", "required": true},
    {"name": "job_title", "type": "string(120)", "required": false},
    {"name": "contact_role", "type": "enum(BILLING|SHIPPING|PURCHASING|ACCOUNTS_PAYABLE|ACCOUNTS_RECEIVABLE|GENERAL|COMPLIANCE)", "required": true},
    {"name": "email", "type": "string(254)", "required": false},
    {"name": "phone", "type": "string(40)", "required": false},
    {"name": "is_primary", "type": "bool", "required": true},
    {"name": "consent_to_contact", "type": "bool", "required": true},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE|MERGED)", "required": true},
    {"name": "merged_into_id", "type": "ref(Contact)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "at most one primary contact exists per partner and contact_role",
    "at least one of email or phone is present for an ACTIVE contact",
    "an ACTIVE contact of an INACTIVE partner is not offered to consumers",
    "consent_to_contact is false when the party has withdrawn consent",
    "a MERGED contact has merged_into_id and is not offered to consumers",
    "no contact is deleted while it is referenced by an open change request"
  ]
}
```

#### 2.1.4 Address

```json
{
  "name": "Address",
  "description": "A party location used for billing, shipping, registered office, remittance, or another business purpose.",
  "identity": ["tenant_id", "address_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "address_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "partner_id", "type": "ref(BusinessPartner)", "required": true},
    {"name": "address_type", "type": "enum(BILLING|SHIPPING|REGISTERED|REMIT_TO|OTHER)", "required": true},
    {"name": "line_1", "type": "string(200)", "required": true},
    {"name": "line_2", "type": "string(200)", "required": false},
    {"name": "line_3", "type": "string(200)", "required": false},
    {"name": "city", "type": "string(120)", "required": true},
    {"name": "subdivision", "type": "string(120)", "required": false},
    {"name": "postal_code", "type": "string(20)", "required": false},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "is_primary", "type": "bool", "required": true},
    {"name": "validation_status", "type": "enum(UNVERIFIED|VERIFIED|FAILED|EXPIRED)", "required": true},
    {"name": "validated_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE|MERGED)", "required": true},
    {"name": "merged_into_id", "type": "ref(Address)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "at most one primary address exists per partner and address_type",
    "country_code is an ISO 3166-1 alpha-2 code",
    "a VERIFIED address has a validation timestamp and an evidence hash",
    "a MERGED address has merged_into_id and is not offered to consumers",
    "an address used on a tax registration is not removed without a replacement",
    "an INACTIVE address is retained for historical documents"
  ]
}
```

#### 2.1.5 TaxRegistration

```json
{
  "name": "TaxRegistration",
  "description": "A party's registration with a tax authority, identified by jurisdiction, type, and number, with validation evidence.",
  "identity": ["tenant_id", "tax_registration_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_registration_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "partner_id", "type": "ref(BusinessPartner)", "required": true},
    {"name": "jurisdiction_country", "type": "string(2)", "required": true},
    {"name": "registration_type", "type": "enum(VAT|CIT|WHT|GST|EXCISE|OTHER)", "required": true},
    {"name": "registration_number", "type": "string(40)", "required": true},
    {"name": "is_primary", "type": "bool", "required": true},
    {"name": "validation_status", "type": "enum(UNVERIFIED|PENDING|VALID|INVALID|EXPIRED)", "required": true},
    {"name": "validated_at", "type": "datetime", "required": false},
    {"name": "valid_until", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "jurisdiction_country plus registration_type plus registration_number is unique within the tenant",
    "at most one primary registration exists per partner, jurisdiction, and registration type",
    "a VALID registration has a validation timestamp and an evidence hash",
    "registration_number is stored without spaces or punctuation",
    "an EXPIRED registration is not offered as valid on a new transaction"
  ]
}
```

#### 2.1.6 PartyBankAccount

```json
{
  "name": "PartyBankAccount",
  "description": "A counterparty remittance account in masked form, with holder, currency, verification status, and evidence.",
  "identity": ["tenant_id", "bank_account_ref_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "bank_account_ref_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "partner_id", "type": "ref(BusinessPartner)", "required": true},
    {"name": "account_holder_name", "type": "string(200)", "required": true},
    {"name": "bank_name", "type": "string(200)", "required": true},
    {"name": "bank_country", "type": "string(2)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "masked_account_number", "type": "string(40)", "required": true},
    {"name": "masked_iban", "type": "string(34)", "required": false},
    {"name": "account_fingerprint", "type": "string(64)", "required": false},
    {"name": "swift_bic", "type": "string(11)", "required": false},
    {"name": "is_default_for_currency", "type": "bool", "required": true},
    {"name": "verification_status", "type": "enum(UNVERIFIED|PENDING|VERIFIED|FAILED|EXPIRED)", "required": true},
    {"name": "verified_at", "type": "datetime", "required": false},
    {"name": "valid_until", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "masked_account_number never contains the full account number",
    "neither the full account number nor the full IBAN is stored; only the masked values and a one-way fingerprint are retained",
    "account_fingerprint is a one-way digest used for duplicate detection, never a reversible encoding",
    "at most one default account exists per partner and currency",
    "a VERIFIED account has a verification timestamp and an evidence hash",
    "the account currency is an ISO 4217 code",
    "a bank-account reference is not a company bank account and is not a ledger account",
    "an INACTIVE account is retained for payment history"
  ]
}
```

#### 2.1.7 PartyGroup

```json
{
  "name": "PartyGroup",
  "description": "A customer or supplier group node that supplies inherited defaults and reporting structure.",
  "identity": ["tenant_id", "group_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "group_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "group_code", "type": "string(40)", "required": true},
    {"name": "group_name", "type": "string(120)", "required": true},
    {"name": "group_type", "type": "enum(CUSTOMER|SUPPLIER)", "required": true},
    {"name": "parent_group_id", "type": "ref(PartyGroup)", "required": false},
    {"name": "path", "type": "string(500)", "required": true},
    {"name": "default_payment_term_id", "type": "ref(PaymentTerm)", "required": false},
    {"name": "default_currency", "type": "string(3)", "required": false},
    {"name": "default_price_list_id", "type": "ref(PriceListHeader)", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true}
  ],
  "invariants": [
    "group_code is unique within the tenant",
    "a group has no ancestor with the same group_id",
    "a child group has the same group_type as its parent",
    "an INACTIVE group is not assigned to a new party role",
    "a group with active parties is not deleted"
  ]
}
```

#### 2.1.8 PaymentTerm

```json
{
  "name": "PaymentTerm",
  "description": "A payment-term definition with due-date basis, net days, early-settlement discount, cutoff day, and installments.",
  "identity": ["tenant_id", "payment_term_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payment_term_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "term_code", "type": "string(40)", "required": true},
    {"name": "term_name", "type": "string(120)", "required": true},
    {"name": "due_date_basis", "type": "enum(INVOICE_DATE|DELIVERY_DATE|END_OF_MONTH|FIXED_DAY)", "required": true},
    {"name": "net_days", "type": "integer", "required": true},
    {"name": "discount_days", "type": "integer", "required": false},
    {"name": "discount_percent", "type": "decimal(7,4)", "required": false},
    {"name": "cutoff_day", "type": "integer", "required": false},
    {"name": "installments", "type": "array(object(sequence, percentage, days))", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|INACTIVE)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true}
  ],
  "invariants": [
    "term_code is unique within the tenant",
    "net_days is not negative",
    "discount_days is not greater than net_days",
    "discount_percent is between 0 and 100 when present",
    "installment percentages sum to exactly 100.00 when installments are present",
    "cutoff_day is between 1 and 31 when the basis is FIXED_DAY",
    "the definition contains no calculated due date, discount amount, or price"
  ]
}
```

#### 2.1.9 Item

```json
{
  "name": "Item",
  "description": "A good, service, asset, or consumable master record with category, base unit, commercial flags, and status.",
  "identity": ["tenant_id", "item_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "item_code", "type": "string(60)", "required": true, "immutable": true},
    {"name": "item_name", "type": "string(200)", "required": true},
    {"name": "item_type", "type": "enum(GOODS|SERVICE|ASSET|CONSUMABLE)", "required": true},
    {"name": "category_id", "type": "ref(ItemCategory)", "required": true},
    {"name": "base_uom_id", "type": "ref(UnitOfMeasure)", "required": true},
    {"name": "default_sales_uom_id", "type": "ref(UnitOfMeasure)", "required": false},
    {"name": "default_purchase_uom_id", "type": "ref(UnitOfMeasure)", "required": false},
    {"name": "is_stock_item", "type": "bool", "required": true},
    {"name": "stock_tracking", "type": "enum(NONE|LOT|SERIAL)", "required": true},
    {"name": "is_sellable", "type": "bool", "required": true},
    {"name": "is_purchasable", "type": "bool", "required": true},
    {"name": "tax_classification_ref", "type": "string(60)", "required": false},
    {"name": "status", "type": "enum(DRAFT|PENDING_APPROVAL|ACTIVE|BLOCKED|INACTIVE|ARCHIVED|MERGED)", "required": true},
    {"name": "version", "type": "integer", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "supersedes_id", "type": "ref(Item)", "required": false},
    {"name": "merged_into_id", "type": "ref(Item)", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false},
    {"name": "record_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "item_code is unique within the tenant",
    "base_uom_id refers to an ACTIVE unit",
    "a SERVICE item has is_stock_item false and stock_tracking NONE",
    "an ACTIVE item has an ACTIVE category",
    "an item carries no price, cost, or valuation field",
    "a BLOCKED or INACTIVE item is not selectable for a new transaction",
    "a MERGED item has merged_into_id and is not selectable for a new transaction",
    "version increases by one for every applied change"
  ],
  "lifecycle": "MDM-SM-002"
}
```

#### 2.1.10 UnitOfMeasure

```json
{
  "name": "UnitOfMeasure",
  "description": "A unit of measure with its category, reference-unit relationship, rounding precision, and whole-number rule.",
  "identity": ["tenant_id", "uom_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "uom_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "uom_code", "type": "string(20)", "required": true},
    {"name": "uom_name", "type": "string(80)", "required": true},
    {"name": "uom_category", "type": "enum(MASS|LENGTH|VOLUME|AREA|TIME|QUANTITY|PACKAGING|OTHER)", "required": true},
    {"name": "is_reference", "type": "bool", "required": true},
    {"name": "ratio_to_reference", "type": "decimal(18,8)", "required": true},
    {"name": "rounding_precision", "type": "decimal(10,4)", "required": true},
    {"name": "whole_number_only", "type": "bool", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|INACTIVE)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true}
  ],
  "invariants": [
    "uom_code is unique within the tenant",
    "exactly one reference unit exists per uom_category",
    "a reference unit has ratio_to_reference 1.00000000",
    "ratio_to_reference is greater than zero",
    "rounding_precision is greater than zero",
    "an INACTIVE unit is not assigned as an item base unit"
  ]
}
```

#### 2.1.11 UomConversion

```json
{
  "name": "UomConversion",
  "description": "An effective-dated conversion factor between two units of measure.",
  "identity": ["tenant_id", "conversion_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "conversion_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "from_uom_id", "type": "ref(UnitOfMeasure)", "required": true},
    {"name": "to_uom_id", "type": "ref(UnitOfMeasure)", "required": true},
    {"name": "factor", "type": "decimal(18,8)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "from_uom_id differs from to_uom_id",
    "factor is greater than zero",
    "one ACTIVE factor exists per unit pair and effective period",
    "a conversion chain contains no cycle",
    "the implied inverse factor is the reciprocal rounded to 12 decimal places"
  ]
}
```

#### 2.1.12 ItemCategory

```json
{
  "name": "ItemCategory",
  "description": "A node in the item-classification hierarchy with inherited defaults for units and tax classification.",
  "identity": ["tenant_id", "category_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "category_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "category_code", "type": "string(40)", "required": true},
    {"name": "category_name", "type": "string(120)", "required": true},
    {"name": "parent_category_id", "type": "ref(ItemCategory)", "required": false},
    {"name": "level_number", "type": "integer", "required": true},
    {"name": "path", "type": "string(500)", "required": true},
    {"name": "default_uom_id", "type": "ref(UnitOfMeasure)", "required": false},
    {"name": "default_tax_classification_ref", "type": "string(60)", "required": false},
    {"name": "default_price_list_id", "type": "ref(PriceListHeader)", "required": false},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true}
  ],
  "invariants": [
    "category_code is unique within the tenant",
    "a category has no ancestor with the same category_id",
    "level_number equals the number of ancestors",
    "an INACTIVE category is not assigned to a new item",
    "a category with active items or child categories is not deleted"
  ]
}
```

#### 2.1.13 PriceListHeader

```json
{
  "name": "PriceListHeader",
  "description": "The master definition of a price list: type, currency, country scope, channel, priority, and validity. It contains no prices.",
  "identity": ["tenant_id", "price_list_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "price_list_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "price_list_code", "type": "string(40)", "required": true},
    {"name": "price_list_name", "type": "string(120)", "required": true},
    {"name": "price_list_type", "type": "enum(SALES|PURCHASE|BOTH)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "country_scope", "type": "array(string(2))", "required": true},
    {"name": "channel", "type": "enum(ALL|RETAIL|WHOLESALE|ONLINE|GOVERNMENT)", "required": true},
    {"name": "priority", "type": "integer", "required": true},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "line_owner", "type": "enum(SALES|PROCUREMENT|EXTERNAL)", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|INACTIVE|EXPIRED)", "required": true},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "price_list_code is unique within the tenant",
    "currency is an ISO 4217 code",
    "valid_to is later than valid_from when present",
    "an ACTIVE header names the module domain that owns its price lines",
    "the header carries no price, discount, or calculated amount",
    "country_scope contains only ISO 3166-1 alpha-2 codes"
  ]
}
```

#### 2.1.14 ReferenceCode

```json
{
  "name": "ReferenceCode",
  "description": "An effective-dated controlled code value in a shared reference set.",
  "identity": ["tenant_id", "reference_code_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "reference_code_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "set_code", "type": "enum(COUNTRY|SUBDIVISION|INDUSTRY|INCOTERM|ADDRESS_TYPE|CONTACT_ROLE|CURRENCY_REFERENCE|OTHER)", "required": true},
    {"name": "code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "parent_code", "type": "string(40)", "required": false},
    {"name": "sort_order", "type": "integer", "required": true},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true}
  ],
  "invariants": [
    "set_code plus code is unique within an effective period",
    "effective periods for the same set_code and code do not overlap",
    "a hierarchical set contains no parent cycle",
    "a CURRENCY_REFERENCE code is an ISO 4217 code",
    "a COUNTRY code is an ISO 3166-1 alpha-2 code",
    "an INACTIVE code is not offered for a new record"
  ]
}
```

#### 2.1.15 CompanyShare

```json
{
  "name": "CompanyShare",
  "description": "The company-sharing rule that makes a master record usable tenant-wide, by named legal entities, or by its owner only.",
  "identity": ["tenant_id", "share_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "share_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entity_type", "type": "enum(PARTNER|ITEM|PRICE_LIST|REFERENCE_CODE)", "required": true},
    {"name": "entity_id", "type": "uuid", "required": true},
    {"name": "share_mode", "type": "enum(TENANT|SELECTED_COMPANIES|OWNER_ONLY)", "required": true},
    {"name": "owner_legal_entity_id", "type": "uuid", "required": false},
    {"name": "legal_entity_ids", "type": "array(uuid)", "required": true},
    {"name": "access_level", "type": "enum(READ|USE|ADMIN)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|REVOKED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "granted_by", "type": "string(80)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "one ACTIVE share rule exists per entity",
    "TENANT sharing has no named legal entities",
    "SELECTED_COMPANIES has at least one legal entity",
    "OWNER_ONLY has an owner_legal_entity_id and no selected companies",
    "every named legal entity exists in the tenant",
    "revoking a share does not delete consumer snapshots",
    "a record never becomes usable by a company that is not in its share rule"
  ]
}
```

#### 2.1.16 CrossReference

```json
{
  "name": "CrossReference",
  "description": "A mapping between an MDM canonical identifier and an identifier used by a legacy system, external registry, or consumer.",
  "identity": ["tenant_id", "cross_reference_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cross_reference_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entity_type", "type": "enum(PARTNER|CONTACT|ADDRESS|TAX_REGISTRATION|BANK_ACCOUNT|ITEM|CATEGORY|UOM|PRICE_LIST|REFERENCE_CODE)", "required": true},
    {"name": "canonical_id", "type": "uuid", "required": true},
    {"name": "source_system", "type": "string(40)", "required": true},
    {"name": "source_entity_type", "type": "string(60)", "required": true},
    {"name": "source_identifier", "type": "string(120)", "required": true},
    {"name": "status", "type": "enum(PROPOSED|ACTIVE|RETIRED|CONFLICT)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "source_system plus source_identifier is unique within the tenant",
    "canonical_id resolves to an entity of entity_type in the same tenant",
    "a RETIRED cross-reference is not used for a new consumer mapping",
    "a merge repoints ACTIVE cross-references to the survivor",
    "a CONFLICT cross-reference blocks automatic distribution until resolved"
  ]
}
```

#### 2.1.17 DuplicateCandidate

```json
{
  "name": "DuplicateCandidate",
  "description": "A scored pair of records of the same entity type that may represent the same real-world entity.",
  "identity": ["tenant_id", "candidate_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "candidate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entity_type", "type": "enum(PARTNER|ITEM|CONTACT|ADDRESS)", "required": true},
    {"name": "left_id", "type": "uuid", "required": true},
    {"name": "right_id", "type": "uuid", "required": true},
    {"name": "score", "type": "decimal(5,2)", "required": true},
    {"name": "match_reasons", "type": "array(string(60))", "required": true},
    {"name": "recommended_action", "type": "enum(AUTO_MERGE|REVIEW|IGNORE)", "required": true},
    {"name": "status", "type": "enum(OPEN|CONFIRMED|REJECTED|MERGED|SUPERSEDED)", "required": true},
    {"name": "reviewed_by", "type": "string(80)", "required": false},
    {"name": "reviewed_at", "type": "datetime", "required": false},
    {"name": "detected_at", "type": "datetime", "required": true},
    {"name": "detection_rule_version", "type": "string(20)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "left_id differs from right_id",
    "both records exist, are in the same tenant, and have the same entity_type",
    "score is between 0.00 and 100.00",
    "a CONFIRMED candidate has a reviewer",
    "a MERGED candidate references the executed merge case",
    "the pair is not duplicated by a reversed left and right"
  ]
}
```

#### 2.1.18 MergeCase

```json
{
  "name": "MergeCase",
  "description": "A controlled consolidation of two master records into one survivor, with field decisions, approval, and hashes.",
  "identity": ["tenant_id", "merge_case_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "merge_case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entity_type", "type": "enum(PARTNER|ITEM|CONTACT|ADDRESS)", "required": true},
    {"name": "survivor_id", "type": "uuid", "required": true},
    {"name": "merged_id", "type": "uuid", "required": true},
    {"name": "candidate_id", "type": "ref(DuplicateCandidate)", "required": false},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "field_decisions", "type": "array(object(field, chosen_value, source_record, reason))", "required": true},
    {"name": "status", "type": "enum(PROPOSED|APPROVED|EXECUTED|CANCELLED|RESTORED)", "required": true},
    {"name": "requested_by", "type": "string(80)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "executed_at", "type": "datetime", "required": false},
    {"name": "before_hash", "type": "string(64)", "required": false},
    {"name": "after_hash", "type": "string(64)", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "survivor_id differs from merged_id",
    "an EXECUTED merge has an approver other than the requester",
    "an EXECUTED merge has before_hash, after_hash, and executed_at",
    "the merged record is not the survivor of another executed merge",
    "every field of the survivor has a recorded decision or an explicit retain rule",
    "restoring a merge creates a new record version and never deletes audit evidence"
  ],
  "lifecycle": "MDM-SM-004"
}
```

#### 2.1.19 ChangeRequest

```json
{
  "name": "ChangeRequest",
  "description": "A proposed master-data change with its effective date, approval decision, base version, and evidence.",
  "identity": ["tenant_id", "change_request_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "change_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entity_type", "type": "enum(PARTNER|CONTACT|ADDRESS|TAX_REGISTRATION|BANK_ACCOUNT|ITEM|UOM|CATEGORY|GROUP|PAYMENT_TERM|PRICE_LIST|REFERENCE)", "required": true},
    {"name": "entity_id", "type": "uuid", "required": false},
    {"name": "change_type", "type": "enum(CREATE|UPDATE|DEACTIVATE|REACTIVATE|BANK_CHANGE|TAX_CHANGE|SHARE_CHANGE)", "required": true},
    {"name": "base_version", "type": "integer", "required": true},
    {"name": "proposed_values", "type": "object", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|UNDER_REVIEW|APPROVED|REJECTED|APPLIED|WITHDRAWN)", "required": true},
    {"name": "requested_by", "type": "string(80)", "required": true},
    {"name": "approver_role", "type": "string(80)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "applied_at", "type": "datetime", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "an APPLIED request has an approver other than the requester",
    "a CREATE request has base_version 0 and no entity_id, and an UPDATE request has both",
    "applying a request requires the entity to still be at base_version",
    "effective_from respects the configured backdating limit",
    "a sensitive change cannot be applied through an UPDATE request",
    "a rejected or withdrawn request is never applied",
    "proposed_values contains only fields owned by the entity"
  ],
  "lifecycle": "MDM-SM-003"
}
```

#### 2.1.20 DataQualityScore

```json
{
  "name": "DataQualityScore",
  "description": "A point-in-time quality assessment of a master record across five dimensions, with a grade and rule version.",
  "identity": ["tenant_id", "quality_score_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "quality_score_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entity_type", "type": "enum(PARTNER|ITEM|CONTACT|ADDRESS|TAX_REGISTRATION|BANK_ACCOUNT|CATEGORY|UOM)", "required": true},
    {"name": "entity_id", "type": "uuid", "required": true},
    {"name": "completeness_score", "type": "decimal(5,2)", "required": true},
    {"name": "validity_score", "type": "decimal(5,2)", "required": true},
    {"name": "uniqueness_score", "type": "decimal(5,2)", "required": true},
    {"name": "consistency_score", "type": "decimal(5,2)", "required": true},
    {"name": "timeliness_score", "type": "decimal(5,2)", "required": true},
    {"name": "total_score", "type": "decimal(5,1)", "required": true},
    {"name": "grade", "type": "enum(A|B|C|D)", "required": true},
    {"name": "scored_at", "type": "datetime", "required": true},
    {"name": "rule_version", "type": "string(20)", "required": true},
    {"name": "remediation_owner", "type": "string(80)", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "each dimension score is between 0.00 and 100.00",
    "total_score is the configured weighted sum rounded to one decimal place",
    "grade agrees with the configured grade thresholds",
    "the entity exists in the same tenant and of the same entity_type",
    "a score below the remediation threshold has a remediation owner",
    "the latest score for an entity is the one shown to consumers"
  ]
}
```

#### 2.1.21 ImportJob

```json
{
  "name": "ImportJob",
  "description": "A validated bulk import of master data with row counts, control total, validation summary, and commit result.",
  "identity": ["tenant_id", "import_job_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "import_job_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entity_type", "type": "enum(PARTNER|ITEM|UOM|CATEGORY|GROUP|PAYMENT_TERM|PRICE_LIST|REFERENCE|CROSS_REFERENCE)", "required": true},
    {"name": "import_mode", "type": "enum(INSERT|UPDATE|UPSERT|VALIDATE_ONLY)", "required": true},
    {"name": "file_hash", "type": "string(64)", "required": true},
    {"name": "row_count", "type": "integer", "required": true},
    {"name": "accepted_count", "type": "integer", "required": true},
    {"name": "rejected_count", "type": "integer", "required": true},
    {"name": "warning_count", "type": "integer", "required": true},
    {"name": "control_total", "type": "decimal(18,4)", "required": false},
    {"name": "computed_total", "type": "decimal(18,4)", "required": false},
    {"name": "validation_summary", "type": "object", "required": true},
    {"name": "status", "type": "enum(CREATED|VALIDATED|COMMITTED|PARTIALLY_COMMITTED|REJECTED)", "required": true},
    {"name": "committed_at", "type": "datetime", "required": false},
    {"name": "requested_by", "type": "string(80)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "accepted_count plus rejected_count equals row_count",
    "a COMMITTED job has a commit timestamp and an evidence hash",
    "a PARTIALLY_COMMITTED job lists every accepted and rejected row",
    "a job never commits when validation has an error-severity finding",
    "control_total equals computed_total when both are present",
    "a file hash is unique per tenant for a committed job unless an explicit replay is recorded"
  ],
  "lifecycle": "MDM-SM-005"
}
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by MDM | Freshness | Fallback |
|---|---|---|---|---|
| LegalEntityView | GNL | `legal_entity_id`, `legal_name`, `registration_country`, `functional_currency`, `parent_id`, `status`, `valid_from`, `valid_to` | On change and daily | Manual legal-entity register |
| CurrencyView | MCR | `code`, `minor_units`, `rounding_mode`, `active` | On change | ISO 4217 static list maintained by MDM |
| TaxJurisdictionView | VAT | `country_code`, `subdivision_code`, `registration_type`, `format_pattern`, `validation_available` | On change | Manual validation by the Finance Master Data Administrator |
| CompanyBankAccountView | CSB | `bank_account_id`, `legal_entity_id`, `currency`, `masked_number`, `status` | On change | Manual company-account register |
| MasterUsageView | ACP, ACR, SAL, PUR, INV, PDC, FAS, PYR | `entity_type`, `canonical_id`, `module_id`, `reference_count`, `last_used_at` | Daily | Unknown usage treated as in use |
| OrgUnitView | HRS | `org_unit_id`, `legal_entity_id`, `country_code`, `status` | On change | Manual organization list |

The **MasterUsageView** is deliberately conservative. When MDM cannot obtain a usage count, it treats
the record as referenced and blocks destructive merge or purge until a manual usage confirmation is
recorded. This prevents a merge from orphaning transaction references that MDM cannot see.

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `BusinessPartner` → `PartyRole` | one to many | A party holds one role per capacity; roles are effective-dated. |
| `BusinessPartner` → `Contact` | one to many | A party may have several contacts, with at most one primary per role. |
| `BusinessPartner` → `Address` | one to many | A party may have several addresses, with at most one primary per type. |
| `BusinessPartner` → `TaxRegistration` | one to many | A party may be registered in several jurisdictions and registration types. |
| `BusinessPartner` → `PartyBankAccount` | one to many | A party may have several remittance accounts, with one default per currency. |
| `PartyGroup` → `PartyRole` | one to many | A group classifies roles of the same role type. |
| `BusinessPartner` → `PaymentTerm` | many to one | The term supplies the default due-date policy to the transaction module. |
| `ItemCategory` → `Item` | one to many | Every item is classified in exactly one active category. |
| `UnitOfMeasure` → `Item` | one to many | Every item has one base unit and optional sales and purchase units. |
| `UomConversion` → `UnitOfMeasure` | many to many | A conversion links two units and is effective-dated. |
| `PriceListHeader` → `PartyGroup` | one to many | A group may name a default price-list header; the header contains no prices. |
| `BusinessPartner`, `Item`, `PriceListHeader`, or `ReferenceCode` → `CompanyShare` | one to one current | Every governed record has one active sharing rule. |
| Any master record → `CrossReference` | one to many | A canonical record may have several legacy or external identifiers. |
| `DuplicateCandidate` → `MergeCase` | one to one | A confirmed candidate may produce one merge case. |
| `ChangeRequest` → any master record | many to one | A change request targets one entity and one base version. |
| Any master record → `DataQualityScore` | one to many | Scores are point-in-time; the latest score is current. |
| `ImportJob` → any master entity | one to many | A job creates, updates, or validates records of one entity type. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 Business Partner (MDM-SM-001)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create draft | Legal name and party type present | `DRAFT` | Record and audit entry |
| `DRAFT` | Submit | Mandatory identity, role, address, and quality checks pass | `PENDING_APPROVAL` | Change request raised |
| `PENDING_APPROVAL` | Approve | Approver authorized and not the requester | `ACTIVE` | Effective version published |
| `PENDING_APPROVAL` | Reject | Approver decision | `DRAFT` | Reason recorded |
| `ACTIVE` | Suspend | Compliance or quality finding | `SUSPENDED` | Consumers notified; no new use |
| `SUSPENDED` | Reinstate | Finding resolved and approved | `ACTIVE` | Consumers notified |
| `ACTIVE` or `SUSPENDED` | Deactivate | No open transaction requires new use | `INACTIVE` | Historical use preserved |
| `INACTIVE` | Reactivate | Approved and quality threshold met | `ACTIVE` | New version effective |
| `ACTIVE`, `INACTIVE`, or `SUSPENDED` | Merge | Merge case approved and executed | `MERGED` | Cross-references repointed; survivor published |
| `MERGED` | Restore | Merge case restored and approved | `ACTIVE` | Restored version; merge pointer cleared; cross-references reviewed |
| `MERGED` or `INACTIVE` | Archive | Retention policy allows | `ARCHIVED` | Record read-only |

#### 2.4.2 Item (MDM-SM-002)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create draft | Item code, type, category, and base unit present | `DRAFT` | Record and audit entry |
| `DRAFT` | Submit | Validation and quality checks pass | `PENDING_APPROVAL` | Change request raised |
| `PENDING_APPROVAL` | Approve | Approver authorized | `ACTIVE` | Version published |
| `PENDING_APPROVAL` | Reject | Approver decision | `DRAFT` | Reason recorded |
| `ACTIVE` | Block | Compliance, quality, or sourcing decision | `BLOCKED` | No new transaction use |
| `BLOCKED` | Unblock | Finding resolved and approved | `ACTIVE` | New use permitted |
| `ACTIVE` or `BLOCKED` | Deactivate | No open demand requires the item | `INACTIVE` | Historical use preserved |
| `INACTIVE` | Reactivate | Approved | `ACTIVE` | New version effective |
| `ACTIVE`, `BLOCKED`, or `INACTIVE` | Merge | Merge case approved and executed | `MERGED` | Cross-references repointed; survivor published |
| `MERGED` | Restore | Merge case restored and approved | `ACTIVE` | Restored version; merge pointer cleared; cross-references reviewed |
| `INACTIVE` | Archive | Retention policy allows | `ARCHIVED` | Record read-only |

#### 2.4.3 Change Request (MDM-SM-003)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Target entity and proposed values present | `DRAFT` | Request and audit entry |
| `DRAFT` | Submit | Evidence and reason present | `SUBMITTED` | Approver task raised |
| `SUBMITTED` | Begin review | Approver assigned | `UNDER_REVIEW` | Review evidence recorded |
| `UNDER_REVIEW` | Approve | Approver authorized; SoD satisfied | `APPROVED` | Decision and timestamp stored |
| `UNDER_REVIEW` | Reject | Approver decision | `REJECTED` | Reason recorded |
| `APPROVED` | Apply | Effective date reached; base version current | `APPLIED` | New version, event, distribution |
| `DRAFT` or `SUBMITTED` | Withdraw | Requester decision | `WITHDRAWN` | Reason recorded |

#### 2.4.4 Merge Case (MDM-SM-004)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Propose | Candidate confirmed and usage checked | `PROPOSED` | Survivorship proposal |
| `PROPOSED` | Approve | Approver authorized and not the proposer | `APPROVED` | Merge decision recorded |
| `APPROVED` | Execute | Survivor valid; no blocking conflict | `EXECUTED` | Field decisions applied; references repointed; event published |
| `PROPOSED` or `APPROVED` | Cancel | Decision reversed | `CANCELLED` | Reason recorded |
| `EXECUTED` | Restore | Approved restoration | `RESTORED` | Merged record restored as a new version |

#### 2.4.5 Import Job (MDM-SM-005)

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | File hash and entity type present | `CREATED` | Job record |
| `CREATED` | Validate | File parsed and rows checked | `VALIDATED` | Row results and control total |
| `VALIDATED` | Commit | No error-severity finding | `COMMITTED` | Records created or updated |
| `VALIDATED` | Commit accepted rows | Partial mode configured | `PARTIALLY_COMMITTED` | Accepted rows committed; rejects retained |
| `VALIDATED` | Reject | Error-severity finding or control mismatch | `REJECTED` | No record changed |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| MDM-INV-001 | Every tenant-scoped record begins its primary key with `tenant_id`; no cross-tenant reference exists. |
| MDM-INV-002 | Every active top-level master record has one canonical identifier, one current version, and one active company-sharing rule; a contact or address inherits its party's sharing rule. |
| MDM-INV-003 | Effective periods of two versions of the same record never overlap. |
| MDM-INV-004 | A party marked `MERGED` has a survivor and no active role; a merged record resolves its canonical identifier to the survivor for new use until an approved restoration. |
| MDM-INV-005 | A merge never deletes the merged record or its audit evidence. |
| MDM-INV-006 | Every controlled change has an approver who is not the requester. |
| MDM-INV-007 | A price-list header contains no price and no calculated amount. |
| MDM-INV-008 | An item carries no price, cost, or valuation. |
| MDM-INV-009 | A party bank-account reference stores masked account values and a one-way fingerprint, never the full account number or full IBAN. |
| MDM-INV-010 | A tax registration is unique per tenant, jurisdiction, type, and number. |
| MDM-INV-011 | A unit conversion chain contains no cycle and every factor is greater than zero. |
| MDM-INV-012 | Every active record has a quality score, a grade, and a scoring rule version. |
| MDM-INV-013 | Every import and export has a row count, a control total where numeric, and an evidence hash. |
| MDM-INV-014 | MDM posts no journal, values no stock, calculates no price, and processes no payroll. |
| MDM-INV-015 | All scores, percentages, factors, quantities, and control totals are exact decimals stored as `NUMERIC`. |

---

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement is independently acceptable against the
contract test doubles in §7.8. The word "record" means the MDM business object, not a database row.

### 3.1 Party Identity

#### MDM-FR-001 — Create a business partner golden record

- **Priority:** Must
- **Actors:** Master Data Steward, Master Data Approver
- **Statement:** The module shall create a business partner golden record with a unique partner number,
  legal name, display name, party type, registration country, default currency, source reference, and
  status, and shall assign an immutable canonical identifier before any role, contact, address, tax
  registration, or bank reference is recorded.
- **Preconditions:** The tenant is active; the partner-number sequence is configured; the country and
  currency reference codes are active.
- **Trigger:** Onboarding a new customer, supplier, or other party, or receiving an approved migration
  record.
- **Outcome:** A `BusinessPartner` in `DRAFT` with a canonical `partner_id`, a unique `partner_number`,
  a computed quality score, and any duplicate candidates opened by detection.
- **Rules:** MDM-BR-001, MDM-BR-002, MDM-BR-022
- **Acceptance criteria:**
  1. Given valid identity data and an active country code, when the partner is created, then a `DRAFT`
     partner exists with a unique partner number and no active role.
  2. Given a partner number that already exists in the tenant, when creation is attempted, then the
     module rejects it with MDM-E-001 and the existing record is unchanged.
  3. Given a blank legal name or a country code outside the active reference set, when creation is
     attempted, then the module rejects it with MDM-E-003 or MDM-E-004.

#### MDM-FR-002 — Assign customer and supplier roles

- **Priority:** Must
- **Actors:** Master Data Steward, Sales Master Data Administrator, Procurement Master Data Administrator
- **Statement:** The module shall assign one or more business roles to a party, each effective-dated and,
  for customer and supplier roles, classified by a group of the matching type.
- **Preconditions:** The party exists in `ACTIVE` or `PENDING_APPROVAL`; the group exists and is active.
- **Trigger:** A new commercial relationship, a role change, or a group reclassification.
- **Outcome:** A `PartyRole` in `ACTIVE` or `INACTIVE`, with group, effective dates, and audit evidence.
- **Rules:** MDM-BR-003, MDM-BR-004
- **Acceptance criteria:**
  1. Given an active organization party, when a customer role with a customer group is added, then the
     role is `ACTIVE` and a sales consumer can resolve the party as a customer.
  2. Given a second active customer role for the same party, when the role is added, then the module
     rejects it with MDM-E-013.
  3. Given a supplier group on a customer role, when saved, then the module rejects it with MDM-E-014.

#### MDM-FR-003 — Record a contact

- **Priority:** Must
- **Actors:** Master Data Steward, Finance Master Data Administrator
- **Statement:** The module shall record a party contact with full name, contact role, at least one
  communication detail, primary flag, consent status, effective dates, and source reference.
- **Preconditions:** The party exists and is not `MERGED` or `ARCHIVED`.
- **Trigger:** A new contact person, a role change, or a consent update.
- **Outcome:** A `Contact` in `ACTIVE` or `INACTIVE`, with at most one primary contact per contact role.
- **Rules:** MDM-BR-006, MDM-BR-007
- **Acceptance criteria:**
  1. Given an active party, when a billing contact with an email address and recorded consent is added,
     then the contact is `ACTIVE` and is available to the billing consumer.
  2. Given a contact with neither email nor phone, when saved, then the module rejects it with
     MDM-E-012.
  3. Given an existing primary billing contact, when a second primary billing contact is saved, then
     the module rejects it with MDM-E-012 and preserves the first.

#### MDM-FR-004 — Record an address

- **Priority:** Must
- **Actors:** Master Data Steward, Finance Master Data Administrator
- **Statement:** The module shall record a party address with type, street lines, city, subdivision,
  postal code, country, primary flag, validation status, effective dates, and evidence.
- **Preconditions:** The party exists; the country and subdivision reference codes are active.
- **Trigger:** A new location, a relocation, or an address correction.
- **Outcome:** An `Address` in `ACTIVE` or `INACTIVE`, with a validation status and at most one primary
  address per address type.
- **Rules:** MDM-BR-006, MDM-BR-008
- **Acceptance criteria:**
  1. Given a valid billing address in an active country, when recorded, then the address is `ACTIVE`
     and marked as the primary billing address when it is the first one.
  2. Given a country code that is not in the active country set, when saved, then the module rejects it
     with MDM-E-004.
  3. Given a failed validation response, when the address is saved, then it is stored as `FAILED` with
     the evidence reference and cannot be used as a verified billing address, with MDM-E-011 raised.

#### MDM-FR-005 — Record a tax registration

- **Priority:** Must
- **Actors:** Finance Master Data Administrator, Master Data Approver
- **Statement:** The module shall record a party tax registration with jurisdiction, registration type,
  normalized registration number, primary flag, validity period, validation status, source reference,
  and evidence hash.
- **Preconditions:** The party exists; the jurisdiction reference is active; the registration type is
  permitted for the jurisdiction.
- **Trigger:** A new registration, a renewal, a jurisdiction change, or a validation response.
- **Outcome:** A `TaxRegistration` with a unique jurisdiction, type, and number, and a validation status.
- **Rules:** MDM-BR-009, MDM-BR-010
- **Acceptance criteria:**
  1. Given a UAE VAT registration with a valid format, when recorded, then the number is stored in
     normalized form and the registration is available to the tax consumer.
  2. Given the same jurisdiction, type, and number on another party, when saved, then the module rejects
     it with MDM-E-007.
  3. Given a registration whose jurisdiction does not match the registration format, when validated,
     then the module records `INVALID` and raises MDM-E-008.

#### MDM-FR-006 — Record a party bank-account reference

- **Priority:** Must
- **Actors:** Finance Master Data Administrator, Master Data Approver
- **Statement:** The module shall record a counterparty bank-account reference with account holder, bank
  name, bank country, currency, masked account number, optional masked IBAN and SWIFT/BIC,
  default-for-currency flag, verification status, and evidence, and shall never store the full account
  number or full IBAN.
- **Preconditions:** The party exists and has an active supplier or customer role.
- **Trigger:** A supplier remittance instruction, a customer refund account, or a bank-detail change.
- **Outcome:** A `PartyBankAccount` with a masked number, a verification status, and at most one default
  account per currency.
- **Rules:** MDM-BR-011, MDM-BR-012
- **Acceptance criteria:**
  1. Given a verified USD account for an active supplier, when recorded, then the reference is `ACTIVE`,
     the number is masked, and the account is available to the payment consumer.
  2. Given two default accounts for the same party and currency, when the second is saved, then the
     module rejects it with MDM-E-010.
  3. Given a verification response that does not match the holder name, when recorded, then the status
     is `FAILED` and the module raises MDM-E-009; no payment consumer receives the account as verified.

### 3.2 Groups and Commercial Defaults

#### MDM-FR-007 — Assign a customer or supplier group

- **Priority:** Must
- **Actors:** Sales Master Data Administrator, Procurement Master Data Administrator
- **Statement:** The module shall maintain a hierarchy of customer and supplier groups, with inherited
  default payment term, default currency, and default price-list header, and shall prevent a group
  hierarchy cycle or a role-type mismatch.
- **Preconditions:** The group type is known; the parent group, when present, is active.
- **Trigger:** A new classification node or a group reorganisation.
- **Outcome:** A `PartyGroup` with a path, level, inherited defaults, and effective dates.
- **Rules:** MDM-BR-013
- **Acceptance criteria:**
  1. Given a supplier group under an active parent, when created, then the group inherits the parent's
     default payment term unless it overrides it.
  2. Given a parent group that is a descendant of the group being edited, when saved, then the module
     rejects it with MDM-E-015.
  3. Given a customer group assigned to a supplier role, when saved, then the module rejects it with
     MDM-E-014.

#### MDM-FR-008 — Define payment terms

- **Priority:** Must
- **Actors:** Finance Master Data Administrator, Master Data Approver
- **Statement:** The module shall define payment terms with a due-date basis, net days, optional early
  discount days and percentage, optional cutoff day, and optional installments whose percentages sum to
  100.00, without calculating a due date or a discount amount.
- **Preconditions:** The term code is unique in the tenant.
- **Trigger:** A new commercial term or a term revision.
- **Outcome:** A `PaymentTerm` in `DRAFT`, `ACTIVE`, or `INACTIVE`, with effective dates.
- **Rules:** MDM-BR-014
- **Acceptance criteria:**
  1. Given net 30 days from invoice date with no discount, when activated, then the term is available to
     the party master and to consumers.
  2. Given installments of 40.00% and 60.00%, when saved, then the term is accepted and the total is
     exactly 100.00.
  3. Given installments of 40.00% and 50.00%, when saved, then the module rejects it with MDM-E-020.

#### MDM-FR-009 — Set party commercial defaults

- **Priority:** Should
- **Actors:** Finance Master Data Administrator, Sales Master Data Administrator
- **Statement:** The module shall set a party's default currency, payment term, language, and group, and
  shall require the defaults to be active and consistent with the party's roles and the active reference
  data.
- **Preconditions:** The party is active or pending approval; the referenced defaults are active.
- **Trigger:** Onboarding, a commercial renegotiation, or a group change.
- **Outcome:** An updated party version with effective-dated commercial defaults.
- **Rules:** MDM-BR-001, MDM-BR-004
- **Acceptance criteria:**
  1. Given an active customer with a customer group, when a default payment term and currency are set,
     then a new version is effective and consumers receive the defaults on their next request.
  2. Given a currency that is not active in the currency reference, when saved, then the module rejects
     it with MDM-E-005.
  3. Given a supplier group on a customer party, when set, then the module rejects it with MDM-E-014.

#### MDM-FR-010 — Share a party across companies

- **Priority:** Must
- **Actors:** Finance Master Data Administrator, Data Owner
- **Statement:** The module shall set a party's company-sharing rule to tenant-wide, selected companies,
  or owner-only, with effective dates, access level, approver, and evidence, and shall prevent use by a
  company outside the rule.
- **Preconditions:** The party is active; every named legal entity exists in the current legal-entity
  view.
- **Trigger:** A new company, a group reorganisation, or a commercial relationship change.
- **Outcome:** A `CompanyShare` in `ACTIVE` or `REVOKED`, with an evidenced decision.
- **Rules:** MDM-BR-036, MDM-BR-037, MDM-BR-049
- **Interface:** EXT-MDM-GNL-01
- **Acceptance criteria:**
  1. Given a party shared with companies A and B, when company C requests the party, then the request is
     refused with MDM-E-037 and the refusal is recorded.
  2. Given tenant-wide sharing requested without Data Owner approval, when saved, then the module rejects
     it with MDM-E-037.
  3. Given a named legal entity that is absent from a stale legal-entity view, when saved, then the
     module rejects it with MDM-E-038 and keeps the prior share rule.

### 3.3 Items, Units, and Reference Data

#### MDM-FR-011 — Create an item or service

- **Priority:** Must
- **Actors:** Inventory Master Data Administrator, Procurement Master Data Administrator, Master Data Approver
- **Statement:** The module shall create an item or service with a unique item code, name, type, category,
  base unit, stock-tracking attribute, sellable and purchasable flags, tax-classification reference, and
  status, without storing a price, cost, or valuation.
- **Preconditions:** The category and base unit are active; the item code is unique in the tenant.
- **Trigger:** A new product, service, consumable, or asset classification.
- **Outcome:** An `Item` in `DRAFT` or `PENDING_APPROVAL` with a canonical `item_id` and quality score.
- **Rules:** MDM-BR-015, MDM-BR-016
- **Acceptance criteria:**
  1. Given an active category and an active base unit, when a goods item is created, then the item is
     `DRAFT`, is stock-tracked as configured, and carries no price or valuation field.
  2. Given an item code that already exists, when creation is attempted, then the module rejects it with
     MDM-E-002.
  3. Given a service item with stock tracking enabled, when saved, then the module rejects it with
     MDM-E-019.

#### MDM-FR-012 — Classify an item in a category hierarchy

- **Priority:** Must
- **Actors:** Inventory Master Data Administrator
- **Statement:** The module shall maintain an item-category hierarchy with inherited default unit, default
  tax-classification reference, and default price-list header, and shall prevent cycles and deletion of a
  category that has active items or children.
- **Preconditions:** The parent category, when present, is active.
- **Trigger:** A new category, a category move, or a classification review.
- **Outcome:** An `ItemCategory` with a path, level, inherited defaults, and effective dates.
- **Rules:** MDM-BR-017
- **Acceptance criteria:**
  1. Given a child category under an active parent, when created, then it inherits the parent default unit
     unless it sets its own.
  2. Given a parent that would create a cycle, when the move is saved, then the module rejects it with
     MDM-E-016.
  3. Given a category with active items, when deletion is attempted, then the module rejects it with
     MDM-E-035 and requires deactivation instead.

#### MDM-FR-013 — Define a unit of measure

- **Priority:** Must
- **Actors:** Inventory Master Data Administrator
- **Statement:** The module shall define a unit of measure with a unique code, category, reference-unit
  flag, ratio to the category reference unit, rounding precision, and whole-number rule.
- **Preconditions:** The unit category is known; exactly one reference unit exists or is being created.
- **Trigger:** A new unit, a packaging change, or a statutory unit requirement.
- **Outcome:** A `UnitOfMeasure` in `DRAFT`, `ACTIVE`, or `INACTIVE`.
- **Rules:** MDM-BR-018
- **Acceptance criteria:**
  1. Given a quantity category with an existing reference unit "EA", when "BOX" with ratio 12 is created,
     then the unit records ratio 12 and is available to items once active.
  2. Given a second reference unit in the same category, when saved, then the module rejects it with
     MDM-E-018.
  3. Given a rounding precision of zero, when saved, then the module rejects it with MDM-E-018.

#### MDM-FR-014 — Define a unit conversion

- **Priority:** Must
- **Actors:** Inventory Master Data Administrator
- **Statement:** The module shall define an effective-dated conversion factor between two units, prevent
  a conversion cycle, and make the factor available to consumers as an exact decimal without performing
  a price or valuation calculation.
- **Preconditions:** Both units are active and belong to the same unit category.
- **Trigger:** A purchasing, selling, or packaging conversion requirement.
- **Outcome:** A `UomConversion` in `ACTIVE` or `INACTIVE` with an effective period and evidence.
- **Rules:** MDM-BR-019
- **Calculations:** MDM-CALC-006
- **Acceptance criteria:**
  1. Given "BOX" and "EA" in the same quantity category, when a factor of 12 is defined, then a consumer
     can convert 7 boxes to 84 each.
  2. Given a factor that closes a cycle with an inconsistent product, when saved, then the module rejects
     it with MDM-E-017.
  3. Given a zero or negative factor, when saved, then the module rejects it with MDM-E-018.

#### MDM-FR-015 — Define a price-list header

- **Priority:** Must
- **Actors:** Sales Master Data Administrator, Procurement Master Data Administrator
- **Statement:** The module shall define a price-list header with a unique code, type, currency, country
  scope, channel, priority, validity period, and explicit line owner, and shall not store a price line or
  calculate a price.
- **Preconditions:** The currency is active; the country scope contains active country codes.
- **Trigger:** A new selling or purchasing price list.
- **Outcome:** A `PriceListHeader` in `DRAFT`, `ACTIVE`, `INACTIVE`, or `EXPIRED`.
- **Rules:** MDM-BR-020
- **Acceptance criteria:**
  1. Given an active USD sales price list with the UAE country scope, when activated, then the header is
     available to the sales domain and contains no amount.
  2. Given a currency outside the active currency reference, when saved, then the module rejects it with
     MDM-E-005.
  3. Given a price line submitted to MDM, when the consumer attempts to store it on the header, then MDM
     refuses with MDM-E-021 and directs the line to the owning sales or procurement domain.

#### MDM-FR-016 — Maintain shared reference data

- **Priority:** Must
- **Actors:** Master Data Steward, Data Owner
- **Statement:** The module shall maintain effective-dated shared reference codes for countries,
  subdivisions, industries, Incoterms, address types, contact roles, currency references, and other
  approved sets, and shall reject overlapping or duplicate code periods.
- **Preconditions:** The set is enabled; the code and name are present.
- **Trigger:** A new code, a code retirement, or an annual reference review.
- **Outcome:** A `ReferenceCode` in `ACTIVE` or `INACTIVE` with a source reference.
- **Rules:** MDM-BR-021
- **Acceptance criteria:**
  1. Given an active country set, when a new country code is added, then it is available to address entry
     from its effective date.
  2. Given an existing code with an overlapping effective period, when a second version is saved, then
     the module rejects it with MDM-E-022.
  3. Given a currency reference code that is not an ISO 4217 code, when saved, then the module rejects
     it with MDM-E-005.

### 3.4 Duplicate Detection and Merge

#### MDM-FR-017 — Detect duplicate candidates

- **Priority:** Must
- **Actors:** Master Data Steward, Data Quality Analyst
- **Statement:** The module shall detect possible duplicates on creation, update, and import for parties,
  items, contacts, and addresses, and shall record each candidate pair with a score, match reasons,
  recommended action, detection rule version, and evidence hash.
- **Preconditions:** The record is valid enough to compare; the detection rule version is active.
- **Trigger:** Record creation, a controlled update, an import validation, or a scheduled re-scan.
- **Outcome:** Zero or more `DuplicateCandidate` records in `OPEN`, with no automatic change to either
  record.
- **Rules:** MDM-BR-022
- **Algorithms:** MDM-ALG-001, MDM-ALG-002
- **Acceptance criteria:**
  1. Given two parties with the same tax registration, when the second is created, then a candidate is
     opened with score 100.00 and reason `SAME_TAX_REGISTRATION`.
  2. Given two parties with similar names but different countries, when detection runs, then the country
     difference prevents a name-only candidate; a candidate is opened only when another identifier links
     them, and the reasons record the country difference.
  3. Given the same pair detected twice, when the second scan runs, then one candidate exists and its
     detection timestamp is refreshed, with no duplicate pair.

#### MDM-FR-018 — Review a duplicate candidate

- **Priority:** Must
- **Actors:** Master Data Steward, Data Quality Analyst
- **Statement:** The module shall allow a candidate to be confirmed, rejected, merged, or superseded, with
  a reviewer, timestamp, reason, and evidence, and shall prevent a decided candidate from being reworked
  without a new detection cycle.
- **Preconditions:** The candidate is `OPEN`; both records still exist and are not archived.
- **Trigger:** A data-quality review or a merge investigation.
- **Outcome:** A decided `DuplicateCandidate` and, when confirmed, a proposed merge path.
- **Rules:** MDM-BR-022, MDM-BR-024
- **Acceptance criteria:**
  1. Given an open candidate scored 82.00, when the steward confirms it, then the candidate is
     `CONFIRMED` with the reviewer and a merge may be proposed.
  2. Given a candidate already rejected, when a reviewer tries to confirm it, then the module rejects the
     action with MDM-E-030 and preserves the rejection.
  3. Given a candidate whose right record has since been merged elsewhere, when reviewed, then it is
     marked `SUPERSEDED` and no merge is allowed.

#### MDM-FR-019 — Execute a merge with survivorship

- **Priority:** Must
- **Actors:** Master Data Steward, Master Data Approver, Data Owner
- **Statement:** The module shall merge two records into an approved survivor, apply a field-level
  survivorship decision for every field, redirect cross-references, mark the non-survivor `MERGED`,
  publish the change, and retain before-and-after evidence hashes.
- **Preconditions:** The candidate is confirmed; the merge is approved by an actor other than the
  proposer; the usage check shows no blocking consumer conflict.
- **Trigger:** An approved merge case.
- **Outcome:** An `EXECUTED` merge case, a survivor with a new version, a `MERGED` non-survivor, and
  repointed cross-references.
- **Rules:** MDM-BR-024, MDM-BR-025, MDM-BR-026
- **Algorithms:** MDM-ALG-003
- **Acceptance criteria:**
  1. Given two customer records for the same organization, where the survivor has a verified tax
     registration and the merged record has a newer billing address, when the merge is executed, then the
     survivor keeps its registration, the newer address is repointed to it, and the other record is
     `MERGED`.
  2. Given a merge whose non-survivor has active consumer references above the configured limit, when
     execution is attempted, then the module rejects it with MDM-E-029 and leaves both records usable.
  3. Given a successful merge, when a consumer resolves the merged record's canonical identifier, then it
     receives the survivor identifier and the merge case reference.

#### MDM-FR-020 — Restore a merged record

- **Priority:** Should
- **Actors:** Data Owner, Master Data Approver
- **Statement:** The module shall restore a merged record within the configured restoration window when no
  consumer has recorded new usage against the survivor for the merged identity, by creating a new active
  version, clearing the merge pointer, repointing unused cross-references, and preserving the original
  merge evidence.
- **Preconditions:** The merge case is `EXECUTED`; the restoration window has not expired; the original
  record retains its canonical identifier and history.
- **Trigger:** A proven erroneous merge or a legal or commercial requirement.
- **Outcome:** A `RESTORED` merge case, a new active version of the restored record, and cross-references
  that are either repointed or marked for conflict review.
- **Rules:** MDM-BR-027
- **Acceptance criteria:**
  1. Given an executed merge within the window and no post-merge consumer usage, when restoration is
     approved, then the restored record is `ACTIVE` with a new version and its unused cross-references
     resolve to it again.
  2. Given consumer usage recorded after the merge, when restoration is requested, then the module
     rejects it with MDM-E-029 and opens a conflict review.
  3. Given a completed restoration, then the original merge case remains `RESTORED` and both records'
     audit histories remain complete.

#### MDM-FR-021 — Maintain cross-references

- **Priority:** Must
- **Actors:** Master Data Steward, Integration Steward
- **Statement:** The module shall maintain cross-references between canonical identifiers and source-system
  or external-registry identifiers, enforce uniqueness of the source identifier, and repoint active
  references when a merge occurs.
- **Preconditions:** The canonical record exists; the source system code is configured.
- **Trigger:** A migration, an external registration, a merge, or a source-system retirement.
- **Outcome:** A `CrossReference` in `PROPOSED`, `ACTIVE`, `RETIRED`, or `CONFLICT`.
- **Rules:** MDM-BR-026, MDM-BR-048, MDM-BR-051
- **Acceptance criteria:**
  1. Given a legacy supplier identifier, when mapped to a canonical party, then a consumer resolving the
     legacy identifier receives the canonical identifier.
  2. Given a source identifier already mapped to another canonical record, when a new mapping is
     attempted, then the module rejects it with MDM-E-031.
  3. Given a merge, when it completes, then every active cross-reference of the merged record points to
     the survivor and remains searchable by the legacy identifier.

### 3.5 Change Control and Effective Dating

#### MDM-FR-022 — Submit a master-data change

- **Priority:** Must
- **Actors:** Master Data Steward, Finance Master Data Administrator
- **Statement:** The module shall require a change request for every controlled create, update,
  deactivation, reactivation, bank-detail, tax-detail, or sharing change, and shall record the entity,
  base version, proposed values, effective date, reason, requester, and evidence before review.
- **Preconditions:** The target entity exists or the create payload is complete; the effective date is
  within the configured horizon.
- **Trigger:** A controlled master-data change.
- **Outcome:** A `ChangeRequest` in `SUBMITTED` with no change yet applied to the master record.
- **Rules:** MDM-BR-028
- **Acceptance criteria:**
  1. Given an active partner at version 3, when a legal-name change is submitted, then a `SUBMITTED`
     change request exists with base version 3 and the partner remains at version 3.
  2. Given a controlled field change attempted without a change request, when saved, then the module
     rejects it with MDM-E-024.
  3. Given a change request without a reason or evidence reference, when submitted, then the module
     rejects it with MDM-E-024.

#### MDM-FR-023 — Approve or reject a change

- **Priority:** Must
- **Actors:** Master Data Approver, Data Owner
- **Statement:** The module shall approve or reject a submitted change with an authorized approver,
  segregation-of-duties enforcement, decision timestamp, and reason, and shall not apply an approved
  change before its effective date.
- **Preconditions:** The change request is `SUBMITTED` or `UNDER_REVIEW`; the approver holds the required
  role for the entity and sensitivity.
- **Trigger:** An approval task or a delegated review.
- **Outcome:** A `ChangeRequest` in `APPROVED` or `REJECTED`, with decision evidence.
- **Rules:** MDM-BR-029, MDM-BR-030
- **Acceptance criteria:**
  1. Given a submitted bank-detail change, when a second authorized approver approves it, then the request
     is `APPROVED` and the record is unchanged until its effective date.
  2. Given the requester attempts to approve their own change, when the decision is submitted, then the
     module rejects it with MDM-E-025.
  3. Given an approver without authority for a tenant-wide sharing change, when approval is attempted,
     then the module rejects it with MDM-E-024.

#### MDM-FR-024 — Apply an effective-dated change

- **Priority:** Must
- **Actors:** Master Data Steward, System
- **Statement:** The module shall apply an approved change when its effective date is reached and its base
  version is still current, create a new record version, close the prior version on the preceding day,
  and publish the resulting snapshot.
- **Preconditions:** The change request is `APPROVED`; the effective date is not in the future; the base
  version equals the current version.
- **Trigger:** The effective date is reached, or an authorized early-application decision is recorded.
- **Outcome:** A new effective version, a closed prior version, an `APPLIED` change request, and a
  published event.
- **Rules:** MDM-BR-031, MDM-BR-032, MDM-BR-033
- **Algorithms:** MDM-ALG-004, MDM-ALG-007
- **Acceptance criteria:**
  1. Given an approved change effective 2026-12-09 and a current version, when applied, then a new version
     starts on 2026-12-09, the prior version ends on 2026-12-08, and consumers receive the new version.
  2. Given the record changed after the request was submitted, when application is attempted, then the
     module rejects it with MDM-E-026 and keeps the request for re-review.
  3. Given an effective date earlier than the configured backdating limit without Data Owner approval,
     when applied, then the module rejects it with MDM-E-027.

#### MDM-FR-025 — Deactivate and reactivate a record

- **Priority:** Must
- **Actors:** Master Data Steward, Master Data Approver, Data Owner
- **Statement:** The module shall deactivate a master record so that it is unavailable for new use while
  preserving history, and shall reactivate it only through an approved change that meets the configured
  quality threshold.
- **Preconditions:** The record is `ACTIVE`, `SUSPENDED`, or `BLOCKED` for deactivation; the record is
  `INACTIVE` for reactivation.
- **Trigger:** A supplier or customer exit, an item obsolescence, a compliance decision, or a renewed
  relationship.
- **Outcome:** A new record version in `INACTIVE` or `ACTIVE`, with an effective date, reason, and evidence.
- **Rules:** MDM-BR-034, MDM-BR-035
- **Acceptance criteria:**
  1. Given an active item with no open demand, when deactivation is approved, then the item is `INACTIVE`
     from the effective date and consumers refuse it for a new transaction.
  2. Given an active supplier with consumer references above the configured limit, when deactivation is
     attempted, then the module rejects it with MDM-E-035.
  3. Given an inactive party with a quality score of 55.0, when reactivation is requested, then the module
     rejects it with MDM-E-040 until remediation is complete.

#### MDM-FR-026 — Resolve a record as of a business date

- **Priority:** Must
- **Actors:** Consumer Module, Master Data Steward
- **Statement:** The module shall return the record version effective on a requested business date, with
  its canonical identifier, version, effective period, status, and record hash, and shall reject a date
  before the first recorded version.
- **Preconditions:** The canonical identifier exists and the requester is entitled to the company scope.
- **Trigger:** A consumer request for a historical, current, or future-effective view.
- **Outcome:** Exactly one effective version, or a business error when none exists.
- **Rules:** MDM-BR-031, MDM-BR-032
- **Algorithms:** MDM-ALG-004
- **Calculations:** MDM-CALC-005
- **Acceptance criteria:**
  1. Given versions effective 2025-01-01 to 2025-12-31, 2026-01-01 to 2026-06-30, and from 2026-07-01,
     when the consumer requests 2026-03-15, then version 2 is returned.
  2. Given a requested date before the first version, when resolved, then the module rejects it with
     MDM-E-028.
  3. Given a requested date at a version boundary, when resolved, then the version starting on that date
     is returned.

### 3.6 Data Quality and Import/Export

#### MDM-FR-027 — Score master-data quality

- **Priority:** Must
- **Actors:** Data Quality Analyst, Master Data Steward
- **Statement:** The module shall score each active master record on completeness, validity, uniqueness,
  consistency, and timeliness, compute a weighted total and grade, and assign a remediation owner when the
  score is below the configured threshold.
- **Preconditions:** The record exists; the quality rule version is active.
- **Trigger:** Record creation, a controlled update, a scheduled assessment, or a manual re-score.
- **Outcome:** A `DataQualityScore` with five dimension scores, a total, a grade, and a rule version.
- **Rules:** MDM-BR-041
- **Calculations:** MDM-CALC-003, MDM-CALC-004
- **Algorithms:** MDM-ALG-006
- **Acceptance criteria:**
  1. Given a partner missing two of ten required fields, when scored, then completeness is 80.00 and the
     total is computed from the configured weights.
  2. Given a partner with a duplicate candidate at or above the review threshold, when scored, then
     uniqueness is reduced according to the rule and the grade reflects the reduction.
  3. Given a total score below the remediation threshold, when scored, then a remediation owner is
     recorded and the record appears in the remediation report.

#### MDM-FR-028 — Validate an import batch

- **Priority:** Must
- **Actors:** Master Data Steward, Data Quality Analyst
- **Statement:** The module shall validate every row of an import batch for required fields, reference
  existence, uniqueness, effective dates, control totals, and row-level business rules before any record
  is committed.
- **Preconditions:** The import job exists; the file hash is recorded; the entity type is supported.
- **Trigger:** An import upload or a validation-only request.
- **Outcome:** A `VALIDATED` or `REJECTED` `ImportJob` with accepted and rejected counts, row errors, and
  a computed control total.
- **Rules:** MDM-BR-042, MDM-BR-043
- **Calculations:** MDM-CALC-007
- **Algorithms:** MDM-ALG-005
- **Acceptance criteria:**
  1. Given a 5,000-row party file, when validated, then accepted plus rejected equals 5,000 and no party
     record has changed.
  2. Given a row with an inactive currency, when validated, then the row is rejected with MDM-E-032 and
     the remaining rows are still assessed.
  3. Given a control total that differs from the recomputed total, when validated, then the job is
     `REJECTED` with MDM-E-033.

#### MDM-FR-029 — Commit an import batch

- **Priority:** Must
- **Actors:** Master Data Steward, Master Data Approver
- **Statement:** The module shall commit only a validated import batch with no error-severity finding,
  apply every accepted row once, record the commit result, and reject a replay of an already committed
  file unless an authorized replay is recorded.
- **Preconditions:** The import job is `VALIDATED`; the approver is authorized for the entity type.
- **Trigger:** A commit decision on a validated batch.
- **Outcome:** A `COMMITTED` or `PARTIALLY_COMMITTED` import job with changed-record counts and evidence.
- **Rules:** MDM-BR-042, MDM-BR-043, MDM-BR-050
- **Acceptance criteria:**
  1. Given a validated batch with no errors, when committed, then every accepted row produces or updates
     one record and the job is `COMMITTED`.
  2. Given a `REJECTED` batch with one error-severity finding, when commit is attempted, then the module
     rejects it with MDM-E-032 and no record changes.
  3. Given a file hash already committed for the same entity type, when committed again, then the module
     rejects it with MDM-E-041 and preserves the first result.

#### MDM-FR-030 — Export master data with control totals

- **Priority:** Must
- **Actors:** Master Data Steward, Internal Auditor, Consumer Module
- **Statement:** The module shall export a requested master-data set with the entity type, as-of date,
  company scope, row count, control total, record hashes, and an export hash, and shall not release an
  export whose control total does not reconcile.
- **Preconditions:** The export scope is authorized; the as-of date is not before the first version.
- **Trigger:** A consumer request, an audit request, or a standalone-mode handoff.
- **Outcome:** An export set with a manifest, row count, control total, and hash.
- **Rules:** MDM-BR-044
- **Acceptance criteria:**
  1. Given 1,200 active parties in scope, when exported, then the manifest reports 1,200 rows and a
     control total that equals the recomputed total.
  2. Given a recomputed total that differs by 0.01, when the export is requested, then the module raises
     MDM-E-034 and does not release the export.
  3. Given a company-scoped export, then only records shared with that company are included.

### 3.7 Distribution and Multi-Company

#### MDM-FR-031 — Publish a master-data snapshot

- **Priority:** Must
- **Actors:** System, Master Data Steward
- **Statement:** The module shall publish an immutable master-data snapshot for each applied change, with a
  snapshot identifier, entity type, version, as-of date, company scope, record count, record hashes, and a
  snapshot hash, and shall make replay of the same snapshot idempotent.
- **Preconditions:** The change is `APPLIED`; the record is effective and not archived.
- **Trigger:** An applied change, a scheduled distribution, or a consumer resynchronisation request.
- **Outcome:** A published snapshot and a corresponding published master-data event, with acknowledgements tracked.
- **Rules:** MDM-BR-038, MDM-BR-048
- **Algorithms:** MDM-ALG-007
- **Acceptance criteria:**
  1. Given an applied party change, when published, then the snapshot carries the new version, record
     count, record hash, and a snapshot hash, and the matching event is emitted once.
  2. Given the same snapshot identifier published twice, when the replay is processed, then the original
     result is returned and no duplicate event or acknowledgement requirement is created.
  3. Given a snapshot with no acknowledgement within the configured interval, when the interval expires,
     then the snapshot is marked pending and MDM-E-039 is raised.

#### MDM-FR-032 — Resolve a consumer master-data request

- **Priority:** Must
- **Actors:** Consumer Module, Master Data Steward
- **Statement:** The module shall resolve a consumer request by canonical identifier, cross-reference, or
  business key; enforce the requesting company's sharing entitlement and the requested role; and return
  the effective version with its status and hash.
- **Preconditions:** The consumer is registered; the requesting company exists; the request carries the
  tenant, entity type, and as-of date.
- **Trigger:** A transaction entry, a batch synchronisation, or a reconciliation request.
- **Outcome:** One resolved record version, or a business refusal with a reason.
- **Rules:** MDM-BR-036, MDM-BR-039, MDM-BR-048
- **Interfaces:** EXT-MDM-ACP-01, EXT-MDM-ACR-01, EXT-MDM-SAL-01, EXT-MDM-PUR-01, EXT-MDM-INV-01
- **Acceptance criteria:**
  1. Given a consumer request by a legacy supplier identifier, when resolved, then the canonical party and
     its effective supplier role are returned.
  2. Given a company outside the record's sharing rule, when the request is made, then the module refuses
     it with MDM-E-037 and records the refusal.
  3. Given an identifier that matches no canonical record or cross-reference, when resolved, then the
     module returns MDM-E-042.

#### MDM-FR-033 — Reconcile consumer acknowledgements

- **Priority:** Must
- **Actors:** Master Data Steward, Internal Auditor
- **Statement:** The module shall record each consumer's acknowledgement of a snapshot, compare the
  acknowledged hash and row count with the published snapshot, and open a reconciliation case when a
  consumer rejects rows or acknowledges a different hash.
- **Preconditions:** The snapshot is published; the consumer is registered for the entity type.
- **Trigger:** A consumer acknowledgement, a rejection, or a scheduled reconciliation.
- **Outcome:** An acknowledged snapshot, or a reconciliation case with the variance and owner.
- **Rules:** MDM-BR-040
- **Acceptance criteria:**
  1. Given three registered consumers and three matching acknowledgements, when reconciliation runs, then
     the snapshot is fully acknowledged.
  2. Given one consumer rejects two rows, when reconciliation runs, then a case is opened with the rejected
     identifiers and the snapshot is not marked complete.
  3. Given an acknowledgement whose hash differs from the snapshot hash, when recorded, then MDM-E-039 is
     raised and the snapshot remains pending.

#### MDM-FR-034 — Apply company sharing to items and reference data

- **Priority:** Must
- **Actors:** Data Owner, Inventory Master Data Administrator
- **Statement:** The module shall apply the same company-sharing model to items, price-list headers, and
  shared reference codes, so that a company can use only records that are tenant-wide, selected for it, or
  owned by it.
- **Preconditions:** The record is active; the sharing rule is approved.
- **Trigger:** A new company, a shared-services change, or a data-owner decision.
- **Outcome:** A `CompanyShare` for the item, price-list header, or reference code, with access level and
  effective dates.
- **Rules:** MDM-BR-036, MDM-BR-037, MDM-BR-049
- **Acceptance criteria:**
  1. Given an item shared only with company A, when company B requests it, then the request is refused
     with MDM-E-037.
  2. Given a reference code shared tenant-wide, when any active company requests it, then the code is
     returned without a company-specific copy.
  3. Given a proposed restriction that would remove the last company able to use an active item, when
     saved, then the module rejects it with MDM-E-037.

### 3.8 Governance and Operations

#### MDM-FR-035 — Audit master-data changes

- **Priority:** Must
- **Actors:** Internal Auditor, Data Owner, System
- **Statement:** The module shall record an append-only audit entry for every create, update, approval,
  rejection, merge, restoration, sharing change, import, export, deactivation, reactivation, and purge,
  with actor, role, timestamp, object, before and after summary, reason, source, and evidence hash.
- **Preconditions:** The action affects a master record or a governed artifact.
- **Trigger:** Any governed action.
- **Outcome:** An immutable audit entry that can reconstruct the record as of a past date together with its
  version history.
- **Rules:** MDM-BR-045
- **Acceptance criteria:**
  1. Given a bank-detail change, when applied, then the audit entry records the actor, approver, prior
     masked account, new masked account, reason, and evidence hash.
  2. Given an auditor requests the record as of a past date, when reconstructed, then the version and its
     audit entries agree with the historical snapshot.
  3. Given an attempt to modify or delete an audit entry, when attempted, then the module refuses and
     records the attempt as a new audit entry.

#### MDM-FR-036 — Retain and purge master data

- **Priority:** Must
- **Actors:** Data Protection Officer, Data Owner, Internal Auditor
- **Statement:** The module shall retain master records and their evidence for the configured period,
  respect legal hold, and purge or anonymize eligible personal data only with approval while retaining the
  audit trail, hashes, and cross-reference history.
- **Preconditions:** The record is `INACTIVE` or `ARCHIVED`; the retention period has expired; no legal
  hold applies.
- **Trigger:** A retention review, a data-subject request, or a scheduled purge.
- **Outcome:** A purge or anonymization record with the scope, approval, retained evidence, and hash.
- **Rules:** MDM-BR-046
- **Acceptance criteria:**
  1. Given an inactive contact whose retention period has expired and with no hold, when purge is
     approved, then personal fields are removed, the record identifier and audit hash remain, and the
     purge is evidenced.
  2. Given an active legal hold, when purge is requested, then the module rejects it with MDM-E-036.
  3. Given an inactive party still referenced by a consumer, when purge is requested, then the module
     rejects it with MDM-E-035 until the reference is retired.

#### MDM-FR-037 — Operate without a legal-entity feed or consumers

- **Priority:** Must
- **Actors:** Master Data Steward, Legal Entity Administrator
- **Statement:** The module shall operate with a manually maintained legal-entity register and a file-based
  distribution mode when the legal-entity feed or consumer interfaces are absent, and shall mark every
  affected record, snapshot, and report as degraded.
- **Preconditions:** The tenant is active; the manual register or export mode is enabled by configuration.
- **Trigger:** Initial implementation, a peer outage, or a standalone acceptance run.
- **Outcome:** Usable master data with a visible degraded marker, retained export evidence, and a
  reconciliation task for later completion.
- **Rules:** MDM-BR-047, MDM-BR-048
- **Acceptance criteria:**
  1. Given no legal-entity feed, when a manual company register is loaded, then parties can be shared and
     every affected record shows the degraded source.
  2. Given no consumer interfaces, when a snapshot is produced, then a file export with a manifest and
     hash is retained and the snapshot is marked unacknowledged.
  3. Given a legal-entity feed whose hash matches the prior feed but whose as-of date has advanced, when
     consumed, then the module raises MDM-E-038 and keeps the prior register.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are enforced at the stated timing. "Save" means before the record version is committed; "Apply"
means when an approved change becomes effective; "Distribution" means before a snapshot is released.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| MDM-BR-001 | A party requires a legal name, display name, party type, registration country, default currency, and source reference before approval. | Party | Save / approval | MDM-E-003, MDM-E-005 |
| MDM-BR-002 | A partner number is unique within the tenant and immutable after creation. | Party | Save | MDM-E-001 |
| MDM-BR-003 | A party holds at most one active role of each role type. | Party role | Save | MDM-E-013 |
| MDM-BR-004 | A customer role uses a customer group and a supplier role uses a supplier group. | Party role | Save | MDM-E-014 |
| MDM-BR-005 | A party referenced by an open consumer record is deactivated, never deleted. | Party | Deletion | MDM-E-035 |
| MDM-BR-006 | At most one primary contact exists per contact role and one primary address per address type. | Contact, address | Save | MDM-E-011, MDM-E-012 |
| MDM-BR-007 | An active contact has at least one communication detail and a recorded consent status. | Contact | Save | MDM-E-012 |
| MDM-BR-008 | An address country and subdivision must exist in the active reference set, and a failed validation is recorded with evidence. | Address | Save | MDM-E-004, MDM-E-011 |
| MDM-BR-009 | A tax registration is unique per tenant, jurisdiction, registration type, and normalized number. | Tax registration | Save | MDM-E-006, MDM-E-007 |
| MDM-BR-010 | A tax registration is not presented as valid without a validation result and evidence, unless the jurisdiction has no validator and manual approval is recorded. | Tax registration | Approval / distribution | MDM-E-008 |
| MDM-BR-011 | A bank-account reference stores only a masked account number, and at most one account is default per party and currency. | Bank reference | Save | MDM-E-010 |
| MDM-BR-012 | A bank-account reference is not offered for payment use until its verification status is `VERIFIED` or a manual verification exception is approved. | Bank reference | Distribution | MDM-E-009 |
| MDM-BR-013 | A party-group hierarchy contains no cycle, and a child group has the same group type as its parent. | Party group | Save | MDM-E-014, MDM-E-015 |
| MDM-BR-014 | Payment-term installments sum to exactly 100.00, discount days do not exceed net days, and a fixed cutoff day is between 1 and 31. | Payment term | Save | MDM-E-020 |
| MDM-BR-015 | An item requires a unique code, a type, an active category, and an active base unit; a service item is not stock-tracked. | Item | Save | MDM-E-019 |
| MDM-BR-016 | An item code is unique within the tenant and immutable after creation. | Item | Save | MDM-E-002 |
| MDM-BR-017 | An item-category hierarchy contains no cycle, and a category with active items or children is deactivated rather than deleted. | Item category | Save / deletion | MDM-E-016, MDM-E-035 |
| MDM-BR-018 | Exactly one reference unit exists per unit category, with ratio 1.00000000 and a positive rounding precision. | Unit of measure | Save | MDM-E-018 |
| MDM-BR-019 | One active conversion exists per unit pair and effective period; a conversion chain contains no cycle. | Unit conversion | Save | MDM-E-017, MDM-E-018 |
| MDM-BR-020 | A price-list header contains no price line and names the domain that owns its price lines. | Price-list header | Save / distribution | MDM-E-021 |
| MDM-BR-021 | A reference code is unique within its set and effective period, and its periods do not overlap. | Reference data | Save | MDM-E-022, MDM-E-023 |
| MDM-BR-022 | Duplicate detection runs on create, update, and import, and records a scored candidate without changing either record; a decided candidate is not reopened without a new detection cycle. | Identity resolution | Save / import | MDM-E-030 |
| MDM-BR-023 | Automatic merging is permitted only above the configured auto-merge threshold and only when the verified bank-account fingerprint matches exactly; a tax-registration match is never sufficient. | Identity resolution | Merge | MDM-E-029 |
| MDM-BR-024 | A merge requires an approver other than the proposer and a usage check against consumer references. | Merge | Approval | MDM-E-029 |
| MDM-BR-025 | Every survivor field has a recorded survivorship decision or an explicit retain rule. | Merge | Execution | MDM-E-029 |
| MDM-BR-026 | A merge never deletes the merged record, and active cross-references are repointed to the survivor. | Merge | Execution | MDM-E-031 |
| MDM-BR-027 | A restoration is allowed only inside the restoration window and only when no post-merge consumer usage exists for the merged identity. | Merge | Restoration | MDM-E-029 |
| MDM-BR-028 | Every controlled create, update, deactivation, reactivation, bank, tax, or sharing change is submitted through a change request. | Change control | Save | MDM-E-024 |
| MDM-BR-029 | Legal-name, tax-registration, bank-account, and tenant-wide sharing changes require a second authorized approver. | Change control | Approval | MDM-E-024 |
| MDM-BR-030 | A requester never approves their own change. | Change control | Approval | MDM-E-025 |
| MDM-BR-031 | A change is applied only when its effective date is reached and its base version is current. | Change control | Apply | MDM-E-026 |
| MDM-BR-032 | Two versions of the same record never have overlapping effective periods. | Change control | Apply | MDM-E-023 |
| MDM-BR-033 | An effective date earlier than the configured backdating limit requires Data Owner approval. | Change control | Apply | MDM-E-027 |
| MDM-BR-034 | Deactivation removes a record from new use but preserves every historical version and reference. | Lifecycle | Deactivation | MDM-E-035 |
| MDM-BR-035 | Reactivation requires an approved change and a quality score at or above the reactivation threshold. | Lifecycle | Reactivation | MDM-E-040 |
| MDM-BR-036 | A record is usable only by a company inside its active sharing rule. | Sharing | Distribution | MDM-E-037 |
| MDM-BR-037 | Tenant-wide sharing requires Data Owner approval, and a restriction may not remove the last company able to use an active record. | Sharing | Approval / save | MDM-E-037 |
| MDM-BR-038 | Every snapshot has a version, as-of date, row count, record hashes, and a snapshot hash; a replay is idempotent. | Distribution | Publish | MDM-E-039 |
| MDM-BR-039 | A consumer request resolves exactly one version effective on the requested date. | Distribution | Request | MDM-E-028 |
| MDM-BR-040 | A consumer acknowledgement is compared with the published hash and row count; a variance opens a reconciliation case. | Distribution | Reconciliation | MDM-E-039 |
| MDM-BR-041 | Every active record is scored on five dimensions and graded; a below-threshold record has a remediation owner. | Data quality | Assessment | MDM-E-040 |
| MDM-BR-042 | An import is validated before commit; no record changes during validation. | Import | Validation | MDM-E-032 |
| MDM-BR-043 | An import control total must equal the recomputed total exactly. | Import | Validation / commit | MDM-E-033 |
| MDM-BR-044 | Every export has a row count, a control total where numeric, record hashes, and an export hash. | Export | Release | MDM-E-034 |
| MDM-BR-045 | Every governed action produces an append-only audit entry; every hash is verified on read, and an alteration attempt or hash mismatch is recorded. | Audit | All | MDM-E-043 |
| MDM-BR-046 | Retention, legal hold, and reference checks govern purge; the audit trail and hashes survive purge. | Retention | Purge | MDM-E-035, MDM-E-036 |
| MDM-BR-047 | A degraded source is marked on every affected record, snapshot, and report. | Degraded mode | All | MDM-E-038 |
| MDM-BR-048 | Master data is distributed only through the interfaces and events defined in this specification; an unknown identifier, journal request, or unsupported channel is refused. | Distribution | All | MDM-E-042 |
| MDM-BR-049 | A sharing rule names only legal entities present in the current, non-stale legal-entity view. | Sharing | Save | MDM-E-038 |
| MDM-BR-050 | A committed import file is not replayed without an authorized replay record. | Import | Commit | MDM-E-041 |
| MDM-BR-051 | A source identifier maps to one canonical record; a cross-reference conflict blocks distribution until resolved. | Cross-reference | Save / distribution | MDM-E-031 |

### 4.2 Calculation Rules

All scores, factors, percentages, quantities, and totals are exact decimals equivalent to Java
`BigDecimal` and PostgreSQL `NUMERIC`; binary floating point is never used. JSON representations are
decimal strings. Rounding is half-up (ties away from zero) unless a rule states otherwise. *(Shared
definition, locally restated.)* No calculation in this section produces a price, a cost, a valuation, a
tax amount, a payroll amount, or a journal amount.

#### MDM-CALC-001 — Name similarity

**Formula:**

```text
normalize(name):
  uppercase; transliterate to Latin; replace punctuation with a space;
  collapse whitespace; remove configured legal suffixes; collapse whitespace

tokens(name) = unique tokens of normalize(name)
join(tokens) = tokens sorted alphabetically, then concatenated without spaces
token_jaccard = |tokens(A) ∩ tokens(B)| / |tokens(A) ∪ tokens(B)|
edit_similarity = 1 − LEVENSHTEIN(join(tokens(A)), join(tokens(B)))
                     / MAX(length(join(tokens(A))), length(join(tokens(B))))
name_similarity = ROUND_HALF_UP(0.60 × token_jaccard + 0.40 × edit_similarity, 4)
```

**Inputs:** Two legal or display names; the active legal-suffix list; the transliteration table.

**Rounding:** Four decimal places, half-up. The result is a ratio between 0.0000 and 1.0000.

**Example:** A = "Al Noor Trading", B = "Al Noor Traders".

```text
tokens(A) = {AL, NOOR, TRADING}; tokens(B) = {AL, NOOR, TRADERS}
token_jaccard = 2 / 4 = 0.5000
join(A) = ALNOORTRADING (13); join(B) = ALNOORTRADERS (13); LEVENSHTEIN = 3
edit_similarity = 1 − 3 / 13 = 0.769230769... → 0.7692
name_similarity = 0.60 × 0.5000 + 0.40 × 0.7692 = 0.3000 + 0.30768 = 0.60768 → 0.6077
```

**Edge cases:** An empty normalized name returns 0.0000 and the record is held for identity remediation.
Two names that differ only by a configured legal suffix normalize to the same tokens and score 1.0000.
Arabic and Latin transliterations of the same name share the transliteration table; an unmapped
character is retained as a token character and lowers the score rather than being silently dropped.

#### MDM-CALC-002 — Duplicate score

**Formula:**

```text
component_score = 0.45 × name_similarity
                + 0.20 × address_similarity
                + 0.15 × tax_similarity
                + 0.10 × contact_similarity
                + 0.10 × bank_similarity

duplicate_score = ROUND_HALF_UP(100 × component_score, 0)
```

Component rules:

- `address_similarity` is 1.0000 for the same normalized country, city, and postal code, 0.6000 for the
  same country and city with a different postal code, and 0.0000 otherwise.
- `tax_similarity` is 1.0000 for the same jurisdiction and normalized registration number, 0.2000 for the
  same jurisdiction and registration type only, and 0.0000 otherwise.
- `contact_similarity` is 1.0000 for the same normalized email or the same normalized phone, and 0.0000
  otherwise.
- `bank_similarity` is 1.0000 for the same verified account fingerprint, and 0.0000 otherwise.

Overrides applied after the weighted score:

| Condition | Score | Recommended action |
|---|---|---|
| Same jurisdiction and normalized tax registration number | 100 | Review; automatic merge is not permitted because group entities can share a registration number |
| Same verified account fingerprint | 95 | Auto-merge when enabled and the fingerprint matches exactly |
| Same normalized email | 85 | Review |
| `name_similarity` at least 0.9500 and same country and city | 85 | Review |

The weighted result is used when no override applies. Scores at or above 70 are `REVIEW`; below 70 is
`IGNORE`. A pair is eligible for automatic merge only under MDM-BR-023, which requires an exact verified
bank-account fingerprint and the configured auto-merge flag; every other pair requires a human decision.

**Example:** name 0.9000, address 0.8000, tax 1.0000, contact 1.0000, bank 0.0000.

```text
component_score = 0.45 × 0.9000 + 0.20 × 0.8000 + 0.15 × 1.0000
                + 0.10 × 1.0000 + 0.10 × 0.0000
                = 0.4050 + 0.1600 + 0.1500 + 0.1000 + 0.0000 = 0.8150
duplicate_score = 81.50 → 82
Recommended action: REVIEW
```

**Edge cases:** A missing component scores 0.0000 and is named in the match reasons. A score of exactly 70
meets the review threshold; a score of exactly 95 meets the auto-merge score threshold, but auto-merge
still requires the exact verified fingerprint. An override never lowers a weighted score. The detection
rule version is stored so that a later policy change does not rewrite historical candidate scores.

#### MDM-CALC-003 — Data-quality score

**Formula:**

```text
total_score = ROUND_HALF_UP(
    0.30 × completeness_score
  + 0.25 × validity_score
  + 0.20 × uniqueness_score
  + 0.15 × consistency_score
  + 0.10 × timeliness_score, 1)
```

Grades: A from 90.0, B from 80.0, C from 70.0, D below 70.0. Dimension scores are 0.00 to 100.00.

**Example:** completeness 90.00, validity 80.00, uniqueness 60.00, consistency 90.00, timeliness 50.00.

```text
0.30 × 90.00 = 27.0000
0.25 × 80.00 = 20.0000
0.20 × 60.00 = 12.0000
0.15 × 90.00 = 13.5000
0.10 × 50.00 = 5.0000
total = 77.5000 → 77.5 → grade C
```

**Edge cases:** A missing dimension scores 0.00 and is named on the score. The total is capped at 100.0
and floored at 0.0. A record with no duplicate candidate scores uniqueness 100.00; a candidate at or above
the review threshold scores 60.00; a confirmed duplicate scores 0.00. A verification older than twice the
configured validity period scores timeliness 0.00.

#### MDM-CALC-004 — Completeness

**Formula:**

```text
completeness_score = ROUND_HALF_UP(100 × filled_checks / applicable_checks, 2)
```

For an active party the applicable checks are: legal name, display name, party type, registration country,
default currency, active group, payment term, primary billing address, primary contact, and a valid tax
registration when the party is tax-registered. Conditional checks are excluded from the denominator when
they do not apply.

**Example:** 10 checks apply and 8 are filled.

```text
completeness_score = 100 × 8 / 10 = 80.00
```

**Edge cases:** Zero applicable checks returns 100.00. A merged or archived record is not scored for
completeness. A blank string is not filled; a whitespace-only string is trimmed and is not filled.

#### MDM-CALC-005 — Effective version selection

**Formula:**

```text
selected = the version v where
    v.effective_from ≤ requested_date
    AND (v.effective_to IS NULL OR requested_date ≤ v.effective_to)
```

Exactly one version must satisfy the predicate. Both boundary dates are inclusive.

**Example:**

| Version | Effective from | Effective to |
|---|---|---|
| v1 | 2025-01-01 | 2025-12-31 |
| v2 | 2026-01-01 | 2026-06-30 |
| v3 | 2026-07-01 | open |

```text
requested_date = 2026-03-15 → v2
requested_date = 2026-01-01 → v2
requested_date = 2025-12-31 → v1
requested_date = 2026-07-01 → v3
```

**Edge cases:** A date before the first version raises MDM-E-028. A future date beyond the last closed
version returns the current active version with a `FUTURE` flag when no version covers the date; the caller
is told that the version is provisional. Two matching versions are a data-integrity error and raise
MDM-E-023.

#### MDM-CALC-006 — Unit-of-measure conversion

**Formula:**

```text
factor(from → to) = ratio_to_reference(from) / ratio_to_reference(to)
converted_quantity = ROUND_HALF_UP(quantity × factor, target_rounding_precision)
```

The factor is a quantity ratio, never a price ratio. The factor is computed to 12 decimal places, half-up,
before use. The target unit's `rounding_precision` determines the result scale; an intermediate result is
not rounded when a direct pair factor exists.

**Example:** BOX has ratio 12.00000000 to the quantity reference unit EA, which has ratio 1.00000000.
EA has rounding precision 0.0001 and is not whole-number-only.

```text
factor(BOX → EA) = 12.00000000 / 1.00000000 = 12.00000000
7 BOX × 12.00000000 = 84.0000 EA
reverse: 84.0000 / 12.00000000 = 7.00000000 → 7.0000 BOX
```

**Edge cases:** A conversion to the same unit returns the quantity unchanged. A chain is resolved through
the reference unit, and an inconsistent direct factor is rejected. A whole-number-only target that
produces a fractional result raises MDM-E-018. A cycle raises MDM-E-017.

#### MDM-CALC-007 — Import control total

**Formula:**

```text
computed_total = SUM over accepted rows of the declared numeric field
difference = control_total − computed_total
accepted only when difference = 0.0000
```

The declared numeric field is named by the import job. Amounts are exact decimals with four decimal
places; no rounding tolerance is allowed for master data.

**Example:** 5,000 rows are uploaded; 4,950 are accepted and 50 are rejected. The accepted rows' numeric
field sums to 1,234,567.8900 and the file declares 1,234,567.8900.

```text
difference = 1,234,567.8900 − 1,234,567.8900 = 0.0000 → control passes
```

If the file declares 1,234,567.9000, the difference is 0.0100 and the job is rejected with MDM-E-033.

**Edge cases:** A blank control total is allowed only when the entity has no declared numeric field. A
negative total is allowed only for a declared signed field. A row rejected for a business error is excluded
from both the computed total and the accepted count, and the exclusion is reported.

### 4.3 Validation Rules

| ID | Validation | Applies to | Failure |
|---|---|---|---|
| MDM-VR-001 | Legal name, display name, party type, registration country, default currency, and source reference are present. | Party | MDM-E-003 |
| MDM-VR-002 | Partner number matches the configured pattern and is unique in the tenant. | Party | MDM-E-001 |
| MDM-VR-003 | Country code is active in the country reference set. | Party, address, tax registration, bank reference | MDM-E-004 |
| MDM-VR-004 | Currency code is active in the currency reference and is an ISO 4217 code. | Party, price-list header, bank reference | MDM-E-005 |
| MDM-VR-005 | Tax registration number matches the jurisdiction and registration-type format after normalization. | Tax registration | MDM-E-006 |
| MDM-VR-006 | Jurisdiction, registration type, and normalized number are unique in the tenant. | Tax registration | MDM-E-007 |
| MDM-VR-007 | Masked account number contains no more than the last four digits; a supplied IBAN is check-digit tested during verification and is never stored in full. | Bank reference | MDM-E-010 |
| MDM-VR-008 | Item code matches the configured pattern, is unique, and is not changed after creation. | Item | MDM-E-002 |
| MDM-VR-009 | Unit ratio and rounding precision are positive, and a category has exactly one reference unit. | Unit of measure | MDM-E-018 |
| MDM-VR-010 | A conversion closes no cycle and its factor is positive. | Unit conversion | MDM-E-017 |
| MDM-VR-011 | Effective periods of the same record or reference code do not overlap. | All effective-dated records | MDM-E-023 |
| MDM-VR-012 | Installment percentages sum to 100.00, and discount days do not exceed net days. | Payment term | MDM-E-020 |
| MDM-VR-013 | Every legal entity named in a sharing rule exists in the current legal-entity view. | Company share | MDM-E-038 |
| MDM-VR-014 | Every referenced code, group, category, unit, and party in an import row exists and is active. | Import | MDM-E-032 |
| MDM-VR-015 | The declared control total equals the recomputed total exactly. | Import, export | MDM-E-033, MDM-E-034 |
| MDM-VR-016 | Evidence hashes are 64 hexadecimal characters, and the referenced evidence exists. | All governed actions | MDM-E-024 |

### 4.4 Error Catalog

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| MDM-E-001 | Partner number already exists or does not match the pattern. | "Partner number is already in use or has an invalid format." | Use the existing party or obtain the next valid number. |
| MDM-E-002 | Item code already exists, is immutable, or has an invalid format. | "Item code is already in use or cannot be changed." | Use the existing item or obtain a new code. |
| MDM-E-003 | Required identity field is missing, or the party is not in a status that permits the action. | "The party identity is incomplete or its status does not permit this action." | Complete the identity fields or use a party in the required status. |
| MDM-E-004 | Country or subdivision is not in the active reference set. | "The country or subdivision is not active for this tenant." | Select an active country and subdivision, or activate the reference code. |
| MDM-E-005 | Currency is not active or is not a valid ISO 4217 code. | "The currency is not active or is not a valid ISO 4217 code." | Select an active currency. |
| MDM-E-006 | Tax registration number does not match the jurisdiction and type format. | "The tax registration number does not match the required format for this jurisdiction and registration type." | Correct the number or select the correct jurisdiction and type. |
| MDM-E-007 | The same tax registration is already recorded. | "This tax registration is already recorded for another party in this tenant." | Link the existing party or resolve the duplicate. |
| MDM-E-008 | Tax registration jurisdiction, type, or validation result is inconsistent. | "The tax registration cannot be validated for the stated jurisdiction and type." | Correct the jurisdiction or type, or record a manual validation decision. |
| MDM-E-009 | Bank verification failed or did not match the account holder. | "The bank account could not be verified for the named holder and currency." | Correct the details or obtain a manual verification exception. |
| MDM-E-010 | Bank reference is duplicated, malformed, unmasked, or conflicts with the default account. | "The bank-account reference is duplicated, masked incorrectly, or conflicts with the default account for this currency." | Correct the reference or remove the competing default. |
| MDM-E-011 | Address validation failed or a primary-address conflict exists. | "The address could not be validated or conflicts with the primary address for this type." | Correct the address or remove the competing primary flag. |
| MDM-E-012 | Contact lacks a communication detail, consent, or a unique primary flag. | "The contact needs an email or phone, a consent status, and a unique primary flag per role." | Complete the contact details or clear the competing primary flag. |
| MDM-E-013 | The party already holds an active role of this type. | "This party already has an active role of this type." | Update the existing role instead of creating another. |
| MDM-E-014 | Party group type does not match the role type. | "The selected group does not match the role type." | Select a group of the matching type. |
| MDM-E-015 | Party group hierarchy would contain a cycle or a parent-type mismatch. | "The party-group hierarchy would contain a cycle or a mismatched parent." | Choose another parent or detach the group. |
| MDM-E-016 | Item-category hierarchy would contain a cycle. | "The item-category hierarchy would contain a cycle." | Choose another parent category. |
| MDM-E-017 | Unit conversion would close a cycle. | "The conversion would create a cycle in the unit-conversion chain." | Remove the conflicting conversion or correct the factor. |
| MDM-E-018 | Unit ratio, rounding precision, or conversion factor is invalid, or a whole-number unit receives a fraction. | "The unit definition or conversion factor is invalid, or the target unit does not allow fractions." | Correct the factor or precision, or use a fractional unit. |
| MDM-E-019 | Item lacks an active category or base unit, or a service item is stock-tracked. | "The item needs an active category and base unit; a service item cannot be stock-tracked." | Complete the item or change its type. |
| MDM-E-020 | Payment-term installments, discount days, or cutoff day are invalid. | "The payment terms are internally inconsistent." | Correct the percentages, days, or cutoff day. |
| MDM-E-021 | Price-list header conflicts with its currency, country scope, or line ownership. | "The price-list header has an invalid currency, country scope, or line owner." | Correct the header; send price lines to the owning domain. |
| MDM-E-022 | Reference code is duplicated or its effective period overlaps. | "This reference code already exists or its effective period overlaps an existing version." | Correct the code or effective period. |
| MDM-E-023 | Effective periods overlap, or two versions match the same date. | "The effective periods overlap or two versions are effective on the same date." | Close the prior period or correct the dates. |
| MDM-E-024 | Change request is missing, unauthorized, incomplete, or lacks evidence. | "The change cannot proceed without an authorized, evidenced change request." | Submit or correct the change request and evidence. |
| MDM-E-025 | The requester attempts to approve their own change. | "A requester cannot approve their own change." | Assign another authorized approver. |
| MDM-E-026 | The record changed after the change request was submitted. | "The record has changed since this request was submitted." | Rebase the request on the current version and re-review. |
| MDM-E-027 | Effective date is earlier than the allowed backdating limit. | "The effective date is earlier than the permitted backdating limit." | Use a permitted date or obtain Data Owner approval. |
| MDM-E-028 | No version is effective on the requested business date. | "No effective record exists for the requested business date." | Correct the date or create the missing version. |
| MDM-E-029 | Merge or restoration is blocked by usage, conflict, approval, window, or survivorship completeness. | "The merge or restoration cannot proceed: usage, conflict, approval, or timing blocks it." | Resolve the conflict, obtain approval, or defer to manual review. |
| MDM-E-030 | Duplicate candidate is already decided or superseded. | "This duplicate candidate has already been decided." | Open a new detection cycle if the facts have changed. |
| MDM-E-031 | Cross-reference is duplicated or conflicts with another canonical record. | "The cross-reference is already mapped or conflicts with another record." | Retire the old mapping or resolve the conflict. |
| MDM-E-032 | Import row or batch fails a required validation. | "The import contains invalid rows and cannot be committed." | Correct the rejected rows and validate again. |
| MDM-E-033 | Import control total does not equal the recomputed total. | "The import control total does not reconcile to the row values." | Correct the file or the control total and revalidate. |
| MDM-E-034 | Export control total does not equal the recomputed total. | "The export control total does not reconcile; the export is withheld." | Rebuild the export and investigate the difference. |
| MDM-E-035 | Deactivation or purge is blocked by an open consumer reference or active child record. | "The record is still referenced or has active children and cannot be withdrawn or purged." | Retire the references or deactivate the children first. |
| MDM-E-036 | Purge is blocked by the retention period or a legal hold. | "Retention or a legal hold prevents purging this record." | Respect the hold and retry after the retention date. |
| MDM-E-037 | Company sharing refuses the request or would remove the last permitted company. | "The record is not shared with this company, or the change would leave no company able to use it." | Adjust the sharing rule with Data Owner approval. |
| MDM-E-038 | Legal-entity view is stale, incomplete, or unchanged despite a later as-of date. | "The legal-entity view is stale or incomplete; the prior register is retained." | Refresh the legal-entity feed or use the manual register. |
| MDM-E-039 | Snapshot is unacknowledged, or a consumer hash or row count differs. | "The snapshot has not been acknowledged or does not reconcile with the consumer." | Reconcile the consumer, resend, or investigate the variance. |
| MDM-E-040 | Quality score is below the activation or reactivation threshold. | "The record quality is below the threshold required for this action." | Complete remediation and re-score. |
| MDM-E-041 | The same import file was already committed. | "This import file has already been committed." | Use the prior result or record an authorized replay. |
| MDM-E-042 | Request names an unknown record or identifier, asks for a journal, or uses an unsupported distribution channel. | "The record, identifier, or request is not supported by master data." | Correct the request, use a defined interface or event, or route the journal request to the ledger owner. |
| MDM-E-043 | A record, snapshot, or audit hash does not verify, or an attempt is made to alter audit evidence. | "The evidence or record hash cannot be verified, or the audit trail cannot be altered." | Restore a verified copy, record a correction as a new audited action, and investigate the incident. |

## 5. Algorithms

Algorithms use neutral pseudocode. `LET x := expression` assigns; `=` compares; `<>` means not equal.
Lists are ordered unless stated. Exact decimals are used throughout; `ROUND_HALF_UP(x, c)` rounds to `c`
decimal places, ties away from zero. A hash is the configured 64-character digest.

### 5.1 MDM-ALG-001 — Normalize and compare party names

**Inputs:** `left_name`, `right_name`, `legal_suffix_list`, `transliteration_table`.

**Outputs:** `name_similarity` between 0.0000 and 1.0000, the two normalized token sets, and a reason code.

**Preconditions:** The suffix list and transliteration table are active.

**Postconditions:** The comparison is deterministic for the same inputs and rule version; no record is
changed.

```text
STEPS:
  1. LET left := NORMALIZE(left_name, legal_suffix_list, transliteration_table)
  2. LET right := NORMALIZE(right_name, legal_suffix_list, transliteration_table)
  3. IF left = "" OR right = "" THEN RETURN 0.0000, [], EMPTY_NAME
  4. LET left_tokens := UNIQUE(TOKENS(left))
  5. LET right_tokens := UNIQUE(TOKENS(right))
  6. LET intersection := COUNT(left_tokens ∩ right_tokens)
  7. LET union := COUNT(left_tokens ∪ right_tokens)
  8. LET jaccard := intersection / union
  9. LET left_joined := JOIN(left_tokens)
 10. LET right_joined := JOIN(right_tokens)
 11. LET distance := LEVENSHTEIN(left_joined, right_joined)
 12. LET edit := 1 − distance / MAX(LENGTH(left_joined), LENGTH(right_joined))
 13. LET score := ROUND_HALF_UP(0.60 × jaccard + 0.40 × edit, 4)
 14. RETURN score, left_tokens, right_tokens, OK
```

**Errors:** No business error is raised; an empty name returns 0.0000 and the record is held for identity
remediation.

**Example:** "Al Noor Trading" versus "Al Noor Traders" returns 0.6077, as computed in MDM-CALC-001.

### 5.2 MDM-ALG-002 — Detect duplicate candidates

**Inputs:** The new or changed record, its entity type, the active records of that type, and the detection
configuration.

**Outputs:** Zero or more `DuplicateCandidate` records, each with score, reasons, recommendation, and rule
version.

**Preconditions:** The record has passed identity validation; detection is enabled for the entity type.

**Postconditions:** Neither record is changed; a decided candidate is not reopened; one candidate exists per
ordered pair.

```text
STEPS:
  1. LET blocks := BUILD_BLOCKS(record)
       // normalized tax number, verified account fingerprint, normalized email,
       // normalized name prefix + registration country, normalized phone
  2. LET pool := ACTIVE records of entity_type AS other
                   WHERE record.id <> other.id
                     AND SHARE_OVERLAP(record, other)
       // SHARE_OVERLAP is true when both records are usable by at least one common company
  3. LET results := []
  4. FOR EACH other IN pool:
       LET name := MDM-CALC-001(record.legal_name, other.legal_name)
       LET address := ADDRESS_SIMILARITY(record, other)
       LET tax := TAX_SIMILARITY(record, other)
       LET contact := CONTACT_SIMILARITY(record, other)
       LET bank := BANK_SIMILARITY(record, other)
       LET score := MDM-CALC-002(name, address, tax, contact, bank)
       IF score >= review_threshold THEN
         LET action := AUTO_MERGE IF score >= auto_merge_threshold
                        AND account_fingerprint_matches
                        AND auto_merge_enabled ELSE REVIEW
         APPEND Candidate{record.id, other.id, score, reasons, action} TO results
  5. LET unique_pairs := DEDUPLICATE(results BY ORDERED(record.id, other.id))
  6. FOR EACH candidate IN unique_pairs:
       IF an OPEN candidate exists for the pair THEN
         REFRESH its score, reasons, and detected_at
       ELSE IF a decided candidate exists for the pair THEN
         KEEP the decision and refresh detected_at and detection_rule_version
       ELSE
         CREATE DuplicateCandidate with status OPEN
  7. RETURN created_or_refreshed candidates
```

**Errors:** No error is raised for a decided pair; its decision is retained and a new detection cycle is
referenced. MDM-E-031 when a cross-reference conflict makes the pair ambiguous.

**Example:** A new party shares a tax number with an existing party (score 100), has a name similarity of
0.90 with a second party (score 82), and a name similarity of 0.40 with a third (score below 70). The
result is two candidates: one at 100 for review and one at 82 for review; the third is ignored.

### 5.3 MDM-ALG-003 — Execute a merge with field-level survivorship

**Inputs:** Approved merge case, survivor record, merged record, field priority policy, child-record
decisions, and the consumer usage view.

**Outputs:** A new survivor version, a `MERGED` non-survivor, repointed child records and
cross-references, before-and-after hashes, and a published change.

**Preconditions:** The merge case is `APPROVED`; the approver is not the proposer; the usage check shows no
blocking conflict; the survivor is active.

**Postconditions:** Every survivor field and every repointed or retired child record has a recorded
decision; the merged record is retained; no transaction reference is orphaned silently.

```text
STEPS:
  1. IF merge_case.status <> APPROVED THEN RAISE MDM-E-029
  2. IF survivor.id = merged.id THEN RAISE MDM-E-029
  3. IF usage_count(merged.id) > configured_limit THEN RAISE MDM-E-029
  4. LET before_hash := RECORD_HASH(survivor) + RECORD_HASH(merged)
  5. LET decisions := []
  6. FOR EACH field IN survivor_schema:
       IF merge_case.field_decisions HAS field THEN
         LET chosen := decision.chosen_value
       ELSE IF field IS verified ON merged AND NOT verified ON survivor THEN
         LET chosen := merged.field
       ELSE IF field.effective_date(merged) > field.effective_date(survivor) THEN
         LET chosen := merged.field
       ELSE IF field IS blank ON survivor THEN
         LET chosen := merged.field
       ELSE
         LET chosen := survivor.field
       APPEND {field, chosen, source_record, reason} TO decisions
  7. LET new_version := COPY survivor WITH decisions
       SET version := survivor.version + 1
       SET effective_from := merge.effective_date
       SET supersedes_id := survivor.current_version_id
  8. CLOSE survivor prior version ON DAY BEFORE merge.effective_date
  9. SET merged.status := MERGED; merged.merged_into_id := survivor.id
 10. FOR EACH role of merged: SET status := INACTIVE
 11. FOR EACH contact of merged:
       SET partner_id := survivor.id; SET is_primary := false
 12. FOR EACH address of merged:
       SET partner_id := survivor.id; SET is_primary := false
 13. FOR EACH tax registration of merged:
       IF survivor has the same jurisdiction, type, and number THEN
         SET status := INACTIVE
       ELSE
         SET partner_id := survivor.id
 14. FOR EACH bank account of merged:
       IF survivor has the same verified account fingerprint THEN
         SET status := INACTIVE
       ELSE
         SET partner_id := survivor.id; SET is_default_for_currency := false
 15. FOR EACH ACTIVE cross-reference of merged:
       SET canonical_id := survivor.id; APPEND merge evidence
 16. SET merge_case.status := EXECUTED; executed_at := NOW
 17. SET after_hash := RECORD_HASH(new_version) + RECORD_HASH(merged)
 18. PERSIST decisions, before_hash, and after_hash
 19. PUBLISH snapshot and MDM-ALG-007 event
 20. RETURN new_version, merge_case
```

**Errors:** MDM-E-029 when approval, usage, or survivorship checks fail; MDM-E-031 when a cross-reference
cannot be repointed because it conflicts with another record.

**Example:** The survivor has the verified VAT registration and a current billing address; the merged
record has a newer billing address. The merge keeps the survivor's registration, repoints the newer address
to the survivor as a non-primary address, retires the merged record, and repoints two legacy supplier
identifiers to the survivor.

### 5.4 MDM-ALG-004 — Resolve a record version as of a business date

**Inputs:** Canonical identifier, cross-reference, or business key; entity type; requested date; and
company scope.

**Outputs:** One effective version with status, effective period, and record hash.

**Preconditions:** The identifier is resolvable and the requesting company is inside the sharing rule.

**Postconditions:** No version is modified; the returned hash matches the stored version.

```text
STEPS:
  1. LET canonical_id := RESOLVE_IDENTIFIER(identifier_type, identifier_value)
  2. IF canonical_id = null THEN RAISE MDM-E-042
  3. LET record := FIND entity BY canonical_id AND tenant_id
  4. IF record = null THEN RAISE MDM-E-042
  5. IF NOT SHARE_ALLOWS(record, requesting_company) THEN RAISE MDM-E-037
  6. LET matches := versions OF record
                    WHERE effective_from <= requested_date
                      AND (effective_to = null OR requested_date <= effective_to)
  7. IF COUNT(matches) = 0 THEN RAISE MDM-E-028
  8. IF COUNT(matches) > 1 THEN RAISE MDM-E-023
  9. LET version := matches[0]
 10. IF version.record_hash <> RECORD_HASH(version) THEN RAISE MDM-E-043
 11. RETURN version
```

**Errors:** MDM-E-042 unknown identifier; MDM-E-028 no effective version; MDM-E-023 overlapping versions;
MDM-E-037 sharing refusal; MDM-E-043 hash mismatch.

**Example:** For the versions in MDM-CALC-005, a request dated 2026-03-15 returns v2 with its effective
period and hash.

### 5.5 MDM-ALG-005 — Validate an import batch

**Inputs:** Import job, parsed rows, entity rules, reference data, and the declared control total.

**Outputs:** A `VALIDATED` or `REJECTED` job with row results and counts.

**Preconditions:** The file hash is recorded; the entity type is supported; the job is `CREATED`.

**Postconditions:** No master record has changed; every row has a result; the control total is compared
exactly.

```text
STEPS:
  1. IF a COMMITTED job exists with the same file_hash and entity_type THEN
       RAISE MDM-E-041
  2. LET accepted := 0; rejected := 0; warnings := 0; computed := 0.0000
  3. FOR EACH row IN rows ORDER BY row_number:
       LET findings := []
       CHECK required fields, active references, uniqueness,
             effective dates, business rules, and duplicate candidates
       IF findings HAS error THEN
         rejected := rejected + 1
         RECORD row error with field, code, and message
       ELSE
         accepted := accepted + 1
         IF declared_numeric_field IS present THEN
           computed := computed + row.value AS EXACT_DECIMAL
         IF findings HAS warning THEN warnings := warnings + 1
  4. IF control_total IS present AND computed <> control_total THEN
       RAISE MDM-E-033
  5. SET job.accepted_count := accepted
     SET job.rejected_count := rejected
     SET job.warning_count := warnings
     SET job.computed_total := computed
  6. IF rejected > 0 AND allow_partial = false THEN
       SET job.status := REJECTED
     ELSE
       SET job.status := VALIDATED
  7. PERSIST row results and evidence hash
  8. RETURN job
```

**Errors:** MDM-E-032 invalid row or batch; MDM-E-033 control-total mismatch; MDM-E-041 duplicate committed
file.

**Example:** 5,000 rows, 4,950 accepted, 50 rejected for inactive currency, control total
1,234,567.8900 matching the accepted rows. With partial commit disabled, the job is `REJECTED` until the 50
rows are corrected.

### 5.6 MDM-ALG-006 — Compute a data-quality score

**Inputs:** Master record, quality rule version, duplicate candidates, verification dates, and the
configured weights and thresholds.

**Outputs:** Five dimension scores, a total, a grade, and a remediation owner when required.

**Preconditions:** The record exists and the rule version is active.

**Postconditions:** The score is stored with the rule version; the latest score is the one shown to
consumers.

```text
STEPS:
  1. LET completeness := MDM-CALC-004(record)
  2. LET validity := ROUND_HALF_UP(100 × passed_checks / applicable_checks, 2)
  3. LET uniqueness :=
       IF confirmed_duplicate THEN 0.00
       ELSE IF candidate_score >= review_threshold THEN 60.00
       ELSE 100.00
  4. LET contradictions := COUNT of inconsistent facts
       // examples: tax country <> registration country; default currency not in group currency set;
       // address country outside the party's country scope; duplicate default bank account
  5. LET consistency := MAX(0.00, 100.00 − 10.00 × contradictions)
  6. LET age_months := MONTHS_BETWEEN(LAST_VERIFIED(record), assessment_date)
  7. LET timeliness :=
       IF age_months <= validity_months THEN 100.00
       ELSE IF age_months <= 2 × validity_months THEN 50.00
       ELSE 0.00
  8. LET total := MDM-CALC-003(completeness, validity, uniqueness, consistency, timeliness)
  9. LET grade := GRADE(total, grade_thresholds)
 10. IF grade = D OR total < remediation_threshold THEN
       SET remediation_owner := configured owner role
 11. PERSIST DataQualityScore with rule_version and evidence hash
 12. RETURN score
```

**Errors:** MDM-E-040 when the score blocks activation or reactivation; no error is raised for a low score
that is only advisory.

**Example:** completeness 90.00, validity 80.00, uniqueness 60.00, consistency 90.00, timeliness 50.00
returns 77.5 and grade C, as computed in MDM-CALC-003.

### 5.7 MDM-ALG-007 — Publish a master-data snapshot idempotently

**Inputs:** Entity type, version set, as-of date, company scope, and registered consumers.

**Outputs:** An immutable snapshot, one event per snapshot, and acknowledgement expectations.

**Preconditions:** The change is applied; the record is effective; the consumer registry is current.

**Postconditions:** A replay of the same snapshot identifier returns the original result and emits no second
event.

```text
STEPS:
  1. LET records := EFFECTIVE records FOR entity_type, as_of, company_scope
  2. LET record_hashes := []
  3. FOR EACH record IN records ORDER BY canonical_id:
       APPEND RECORD_HASH(record) TO record_hashes
  4. LET snapshot_hash := HASH(entity_type, as_of, company_scope,
                               COUNT(records), JOIN(record_hashes))
  5. LET snapshot_id := DETERMINISTIC_ID(tenant_id, entity_type, as_of,
                                          company_scope, snapshot_hash)
  6. IF snapshot EXISTS WITH snapshot_id THEN
       RETURN existing snapshot, existing acknowledgement state
  7. PERSIST snapshot WITH status PUBLISHED and immutable content
  8. EMIT evt.mdm.snapshot.published
       WITH event_id := snapshot_id, key := tenant_id + entity_type
  9. FOR EACH registered consumer OF entity_type:
       CREATE acknowledgement expectation WITH status PENDING
 10. RETURN snapshot
```

**Errors:** MDM-E-039 when a consumer acknowledgement does not reconcile; MDM-E-042 when the entity type or
distribution channel is unsupported.

**Example:** The same party snapshot is requested twice on 2026-12-09. The second call returns the original
snapshot hash and the existing acknowledgement state; no second event is emitted.

---

## 6. End-to-End Processes

### 6.1 MDM-PROC-001 — Party onboarding

**Purpose:** Create, validate, approve, and publish a new customer or supplier golden record.

**Actors:** Master Data Steward, Finance Master Data Administrator, Master Data Approver, Data Quality
Analyst.

**Trigger:** A new commercial relationship or an approved migration record.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Master Data Steward | Capture identity, country, currency, and source reference. | MDM-FR-001 | `DRAFT` party |
| 2 | Master Data Steward | Add role, group, contacts, addresses, tax registration, and bank reference. | MDM-FR-002 to MDM-FR-006 | Complete party |
| 3 | System | Detect duplicates and score quality. | MDM-ALG-002, MDM-ALG-006 | Candidates and score |
| 4 | Data Quality Analyst | Resolve blocking candidates and missing mandatory evidence. | MDM-FR-018 | Clean party |
| 5 | Master Data Steward | Submit the change request with effective date and reason. | MDM-FR-022 | `SUBMITTED` request |
| 6 | Master Data Approver | Approve or reject; confirm second approval for sensitive fields. | MDM-FR-023 | `APPROVED` request |
| 7 | System | Apply on the effective date and publish the snapshot. | MDM-FR-024, MDM-FR-031 | `ACTIVE` party, event |

**Outputs:** An active party with canonical identifier, roles, contacts, addresses, tax and bank
references, quality score, approval evidence, and a published snapshot.

**Exceptions:** A blocking duplicate returns the process to step 2 or creates a merge case. A failed tax
or bank validation holds the sensitive field but does not block the identity record; the field remains
unverified and is not offered for use.

### 6.2 MDM-PROC-002 — Duplicate review and merge

**Purpose:** Resolve a suspected duplicate and consolidate the records without orphaning consumer
references.

**Actors:** Data Quality Analyst, Master Data Steward, Master Data Approver, Data Owner.

**Trigger:** A duplicate candidate at or above the review threshold, or an auditor finding.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | System | Score the pair and record match reasons. | MDM-ALG-002 | `OPEN` candidate |
| 2 | Data Quality Analyst | Compare tax, bank, address, contact, and usage evidence. | MDM-FR-018 | Review note |
| 3 | Master Data Steward | Propose survivor and field-level decisions. | MDM-FR-019 | `PROPOSED` merge case |
| 4 | System | Check consumer usage and blocking conflicts. | MDM-ALG-003 | Usage result |
| 5 | Master Data Approver | Approve the merge when not the proposer. | MDM-FR-019 | `APPROVED` merge case |
| 6 | System | Execute survivorship, repoint cross-references, publish, and audit. | MDM-FR-019, MDM-FR-021 | `EXECUTED` merge case |
| 7 | Data Quality Analyst | Reconcile consumer acknowledgements. | MDM-FR-033 | Reconciled snapshot |

**Outputs:** One survivor, one retired record, repointed cross-references, before and after hashes, and a
merge audit report.

**Exceptions:** A usage conflict blocks execution and opens a manual resolution. An incorrect merge is
restored only within the restoration window and only when no post-merge usage exists.

### 6.3 MDM-PROC-003 — Item, unit, and price-list header setup

**Purpose:** Create the item, category, unit, conversion, and price-list header needed by sales, procurement,
and inventory, without calculating a price.

**Actors:** Inventory Master Data Administrator, Sales Master Data Administrator, Procurement Master Data
Administrator, Master Data Approver.

**Trigger:** A new product or service launch, a packaging change, or a new price-list policy.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Inventory Master Data Administrator | Confirm or create the category and base unit. | MDM-FR-012, MDM-FR-013 | Category and unit |
| 2 | Inventory Master Data Administrator | Define required conversions. | MDM-FR-014 | Conversion factors |
| 3 | Inventory Master Data Administrator | Create the item with type, flags, and tax classification reference. | MDM-FR-011 | `DRAFT` item |
| 4 | Sales or Procurement Master Data Administrator | Create the price-list header and name the line owner. | MDM-FR-015 | `DRAFT` header |
| 5 | Master Data Approver | Approve the item and header. | MDM-FR-023 | `ACTIVE` records |
| 6 | System | Publish the item and header snapshot. | MDM-FR-031 | Event and snapshot |
| 7 | Sales or Procurement domain | Create price lines against the header. | Consumer-owned | Prices owned outside MDM |

**Outputs:** Active item, category, unit, conversions, and price-list header with explicit line ownership.

**Exceptions:** A price line submitted to MDM is refused and routed to the owning domain. A unit conversion
cycle blocks activation. A header with an inactive currency is rejected.

### 6.4 MDM-PROC-004 — Bulk import and validation

**Purpose:** Load or update master data from a file with row-level validation and a reconciled control
total.

**Actors:** Master Data Steward, Data Quality Analyst, Master Data Approver.

**Trigger:** Initial data migration, a periodic supplier or customer load, or a mass correction.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Master Data Steward | Upload the file and select the entity type and mode. | MDM-FR-028 | `CREATED` import job |
| 2 | System | Validate rows, references, uniqueness, dates, and duplicates. | MDM-ALG-005 | `VALIDATED` or `REJECTED` job |
| 3 | Data Quality Analyst | Review rejected rows and warnings. | MDM-FR-028 | Corrected file |
| 4 | Master Data Approver | Approve the commit. | MDM-FR-029 | Commit decision |
| 5 | System | Commit accepted rows once, score quality, and publish. | MDM-FR-029, MDM-FR-031 | `COMMITTED` job |
| 6 | Master Data Steward | Reconcile accepted and rejected counts to the source. | MDM-FR-030 | Import evidence |

**Outputs:** Committed records, a row-level result set, accepted and rejected counts, and a control-total
reconciliation.

**Exceptions:** A duplicate file hash is refused unless an authorized replay is recorded. A control-total
difference rejects the job. Partial commit is allowed only when configuration permits it and every rejected
row is retained.

### 6.5 MDM-PROC-005 — Deactivation and retention

**Purpose:** Withdraw a record from new use, retain it for history, and purge or anonymize it only when
policy allows.

**Actors:** Master Data Steward, Data Owner, Data Protection Officer, Internal Auditor.

**Trigger:** A supplier or customer exit, item obsolescence, retention expiry, or a data-subject request.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Master Data Steward | Request deactivation with reason and effective date. | MDM-FR-025 | Change request |
| 2 | System | Check open consumer references and active children. | MDM-FR-025 | Reference result |
| 3 | Master Data Approver | Approve the deactivation. | MDM-FR-023 | `INACTIVE` version |
| 4 | System | Publish the deactivation and notify consumers. | MDM-FR-031 | Event |
| 5 | Data Protection Officer | Confirm retention expiry and absence of legal hold. | MDM-FR-036 | Purge approval |
| 6 | System | Purge or anonymize eligible fields and retain audit hashes. | MDM-FR-036 | Purge record |
| 7 | Internal Auditor | Verify the purge and the retained evidence. | MDM-FR-035 | Audit sign-off |

**Outputs:** An inactive record with preserved history and, when eligible, an evidenced purge or
anonymization.

**Exceptions:** An open reference blocks deactivation. A legal hold blocks purge. A reactivation below the
quality threshold is refused until remediation is complete.

### 6.6 MDM-PROC-006 — Multi-company publication and reconciliation

**Purpose:** Distribute the effective master data to every entitled company and reconcile consumer
acknowledgements.

**Actors:** Master Data Steward, Legal Entity Administrator, Data Owner, Consumer Module, Internal Auditor.

**Trigger:** A new company, an applied change, a scheduled distribution, or a consumer resynchronisation.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Legal Entity Administrator | Confirm the legal-entity view and company list. | EXT-MDM-GNL-01 | Current company list |
| 2 | Data Owner | Approve the sharing rule for the affected records. | MDM-FR-034 | `ACTIVE` share rule |
| 3 | System | Build and publish the snapshot per company scope. | MDM-ALG-007 | Snapshot and event |
| 4 | Consumer Module | Resolve records and acknowledge the snapshot hash and row count. | MDM-FR-032, MDM-FR-033 | Acknowledgement |
| 5 | Master Data Steward | Reconcile rejects and hash differences. | MDM-FR-033 | Reconciliation case |
| 6 | Internal Auditor | Sample the sharing, snapshots, and acknowledgements. | MDM-FR-035 | Audit evidence |

**Outputs:** Company-scoped snapshots, consumer acknowledgements, and a reconciliation record for every
variance.

**Exceptions:** A company outside the sharing rule is refused. An unacknowledged snapshot is escalated. A
stale legal-entity view blocks a new sharing rule and keeps the prior one.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: GNL, represented by the local `LegalEntityView` in §2.2 and the contract in
§7.2. Optional peers and consumer modules: BANK, VAT, MCR, CSB, HRS, ACP, ACR, SAL, PUR, INV, FAS, PDC,
and PYR. Their inbound and outbound contracts are in §7.2 and §7.3; event-only consumers use the published
events in §7.4. Degraded modes are in §7.7. Every external entity used normatively has a local view in
§2.2. Every event, status, error, identifier, and convention used normatively is defined in this file.

MDM owns the golden record and the cross-module canonical identifier. A consumer owns its transaction and
its domain extension of the master record. No module writes another module's data directly; a change
reaches MDM only through a change request or a defined inbound interface, and reaches a consumer only
through a published snapshot or event.

| Data | Owner | MDM access | MDM write behavior |
|---|---|---|---|
| Party identity, roles, contacts, addresses, tax registrations, counterparty bank references | MDM | Read and write | MDM is the sole writer. |
| Items, services, units, conversions, categories, groups, payment terms, price-list headers, reference codes | MDM | Read and write | MDM is the sole writer. |
| Cross-references, duplicate candidates, merge cases, change requests, quality scores, import jobs | MDM | Read and write | MDM is the sole writer. |
| Legal entities, ledgers, chart of accounts, periods, journals | GNL | Read-only view | Never written by MDM. |
| Currencies, rates, rate types | MCR | Read-only view | Never written by MDM. |
| Tax codes, tax rates, tax determination, tax returns | VAT | Reference only | Never written by MDM; MDM stores a tax-classification reference string. |
| Company bank accounts, bank master, reconciliations | CSB | Reference only | Never written by MDM. |
| Supplier invoices, payments, supplier holds, withholding profiles | ACP | None | ACP consumes the party; MDM does not write ACP data. |
| Customer invoices, receipts, credit limits, dunning | ACR | None | ACR consumes the party; MDM does not own credit policy. |
| Stock, warehouses, valuation, inventory movements | INV | None | INV consumes item and unit data; MDM does not value stock. |
| Prices, price lines, discounts, quotations, sales orders | SAL | None | SAL consumes item and header data; MDM does not calculate prices. |
| Purchase orders, supplier price lines, sourcing | PUR | None | PUR consumes supplier and item data; MDM does not price purchases. |
| Employees, positions, jobs, org units | HRS | Read-only org view | Never written by MDM. |
| Payroll, payslips, pay elements | PYR | None | MDM does not process payroll. |
| Assets, depreciation, capitalization | FAS | None | FAS consumes item data; MDM does not own the asset register. |
| Cheque register and clearing | PDC | None | PDC consumes party data; MDM does not own cheques. |

### 7.2 Required Inbound Interfaces

The first block is the required inbound contract. The two optional inbound contracts follow it; when
either provider is absent, the corresponding degraded mode in §7.7 applies.

#### EXT-MDM-GNL-01 — Consume the legal-entity and company structure (v1.0.0)

- **Direction:** Inbound request/response (GNL → MDM).
- **Dependency:** Required.
- **Owner:** General Ledger.
- **Consumer:** MDM.
- **Purpose:** Supply the legal-entity and company structure used for company sharing, company-scoped
  snapshots, and tenant-level reporting.
- **Trigger:** Daily refresh, a new legal entity, an entity closure, or a sharing-rule change.
- **Request:** `{"tenant_id": "uuid", "as_of": "2026-12-09", "legal_entity_ids": ["uuid"]}`
- **Response:**

```json
{
  "tenant_id": "uuid",
  "as_of": "2026-12-09",
  "entities": [
    {
      "legal_entity_id": "uuid",
      "legal_name": "Example Trading LLC",
      "registration_country": "AE",
      "functional_currency": "AED",
      "parent_id": null,
      "status": "ACTIVE",
      "valid_from": "2024-01-01",
      "valid_to": null
    }
  ],
  "view_hash": "hex64"
}
```

- **Success result:** The legal-entity view is current, hashed, and usable for sharing decisions.
- **Business errors:** MDM-E-038 stale or incomplete legal-entity view.
- **Idempotency:** The key is `tenant_id` plus `as_of` plus `view_hash`; a replay returns the same view and
  does not create a second view record.
- **Timing:** Before a sharing-rule change and daily before company-scoped distribution.
- **Standalone stub:** A manual legal-entity register with the same fields and a computed view hash.
- **Data ownership:** GNL owns the entity data; MDM stores the local view and hash and never writes it back.
- **Conformance scenarios:**
  1. Three active legal entities and one closed entity are returned with a hash; the closed entity is not
     offered for a new sharing rule.
  2. A view whose hash is unchanged but whose `as_of` advanced is rejected with MDM-E-038 and the prior
     register is retained.
  3. A replay of the same `as_of` and hash returns the same view and creates no duplicate.

#### EXT-MDM-BANK-01 — Receive a counterparty bank-account verification (v1.0.0)

- **Direction:** Inbound request/response (external bank verification service → MDM).
- **Dependency:** Optional; manual verification is the fallback.
- **Owner:** Bank Verification Service.
- **Consumer:** MDM.
- **Purpose:** Confirm that a counterparty account exists for the named holder and currency and return an
  evidence reference.
- **Trigger:** A new bank-account reference or a scheduled re-verification.
- **Request:**

```json
{
  "tenant_id": "uuid",
  "request_id": "uuid",
  "account_holder_name": "Example Trading LLC",
  "bank_country": "AE",
  "currency": "AED",
  "iban": "AE070331234567890123456",
  "swift_bic": "EBILAEAD"
}
```

- **Response:** `{"request_id": "uuid", "status": "VERIFIED", "reason_code": "NAME_MATCH", "evidence_ref": "string", "evidence_hash": "hex64", "verified_at": "2026-12-09T10:00:00+04:00"}`
- **Success result:** The reference becomes `VERIFIED` and is eligible for payment use.
- **Business errors:** MDM-E-009 verification failure; MDM-E-010 malformed or conflicting reference.
- **Idempotency:** The key is `request_id`; a replay returns the original verification result and does not
  create a second evidence record.
- **Timing:** Before first payment use and at the configured re-verification interval.
- **Standalone stub:** A manual verification form recording verifier, method, evidence reference, and hash.
- **Data ownership:** The service owns the verification result; MDM stores the status, evidence reference,
  masked values, and hash. The full IBAN is used only for the verification request and is never persisted.
- **Conformance scenarios:**
  1. A verified AED IBAN with a matching holder is accepted and the reference becomes `VERIFIED`.
  2. A holder-name mismatch returns `FAILED`, raises MDM-E-009, and leaves the reference unusable.
  3. A timeout leaves the reference `PENDING`; no consumer receives it as verified, and a later replay with
     the same `request_id` returns the eventual result.

#### EXT-MDM-VAT-01 — Validate a tax registration (v1.0.0)

- **Direction:** Inbound request/response (VAT → MDM).
- **Dependency:** Optional; manual validation is the fallback.
- **Owner:** GCC VAT.
- **Consumer:** MDM.
- **Purpose:** Confirm that a registration number is valid for the stated jurisdiction and registration type
  and return the normalized number and evidence.
- **Trigger:** A new or changed tax registration, a renewal, or a periodic re-validation.
- **Request:** `{"tenant_id": "uuid", "jurisdiction_country": "AE", "registration_type": "VAT", "registration_number": "100123456700003", "as_of": "2026-12-09"}`
- **Response:** `{"status": "VALID", "normalized_number": "100123456700003", "registered_name": "Example Trading LLC", "valid_until": "2026-12-31", "evidence_hash": "hex64"}`
- **Success result:** The registration is `VALID` with normalized number and evidence.
- **Business errors:** MDM-E-006 invalid format; MDM-E-008 jurisdiction or validation mismatch.
- **Idempotency:** The key is jurisdiction, type, normalized number, and `as_of`; a replay returns the same
  result.
- **Timing:** Before the registration is offered to a tax consumer and at the configured validity interval.
- **Standalone stub:** A manual format check and a Finance Master Data Administrator approval record.
- **Data ownership:** VAT owns the validation result; MDM stores the status, normalized number, validity,
  and evidence hash.
- **Conformance scenarios:**
  1. A valid UAE VAT number returns `VALID`, the normalized number, and an evidence hash.
  2. A malformed number raises MDM-E-006 and the registration is stored as `INVALID`.
  3. An unavailable validator leaves the registration `PENDING`; manual approval records the exception and
     the registration is marked as manually verified.

### 7.3 Provided Outbound Interfaces

#### EXT-MDM-ACP-01 — Provide the supplier master snapshot (v1.0.0)

- **Direction:** Outbound request/response (MDM → ACP).
- **Dependency:** Required for ACP production use; optional for MDM, which operates without a live consumer.
- **Owner:** MDM.
- **Consumer:** Accounts Payable.
- **Purpose:** Supply the effective supplier identity, group, payment term, contacts, addresses, tax
  registrations, and verified bank references needed to capture and pay supplier invoices.
- **Trigger:** A new or changed supplier, a daily refresh, or a consumer resynchronisation.
- **Request:** `{"tenant_id": "uuid", "company_id": "uuid", "as_of": "2026-12-09", "supplier_ids": ["uuid"], "include_bank": true}`
- **Response:**

```json
{
  "snapshot_id": "uuid",
  "entity_type": "SUPPLIER",
  "as_of": "2026-12-09",
  "company_id": "uuid",
  "record_count": 1,
  "records": [
    {
      "partner_id": "uuid",
      "partner_number": "SUP-000421",
      "legal_name": "Example Trading LLC",
      "status": "ACTIVE",
      "group_id": "uuid",
      "payment_term_id": "uuid",
      "default_currency": "AED",
      "tax_registrations": [
        {"jurisdiction_country": "AE", "registration_type": "VAT", "registration_number": "100123456700003", "validation_status": "VALID"}
      ],
      "bank_accounts": [
        {"bank_account_ref_id": "uuid", "currency": "AED", "masked_account_number": "****4567", "verification_status": "VERIFIED"}
      ],
      "record_hash": "hex64"
    }
  ],
  "snapshot_hash": "hex64"
}
```

- **Success result:** ACP accepts the snapshot, stores the canonical identifiers, and acknowledges the hash
  and row count.
- **Business errors:** MDM-E-037 company not shared; MDM-E-028 no effective supplier record; MDM-E-039
  acknowledgement mismatch.
- **Idempotency:** The key is `snapshot_id`; a replay returns the original snapshot and acknowledgement
  state and creates no second event.
- **Timing:** On change and before the supplier is used in a new invoice or payment.
- **Standalone stub:** A consumer-side stub in the MDM acceptance kit verifies the hash and returns an
  acknowledgement; a file snapshot with the same fields is the offline equivalent.
- **Data ownership:** MDM owns the party; ACP owns supplier invoices, payments, holds, and withholding
  profiles and must not write the party through this interface.
- **Conformance scenarios:**
  1. An active supplier with a valid tax registration and a verified masked bank account is accepted.
  2. A supplier shared only with company A is refused for company B with MDM-E-037; no partial snapshot is
     stored.
  3. A replay of the same snapshot returns the same acknowledgement and no duplicate supplier record.

#### EXT-MDM-ACR-01 — Provide the customer master snapshot (v1.0.0)

- **Direction:** Outbound request/response (MDM → ACR).
- **Dependency:** Required for ACR production use; optional for MDM.
- **Owner:** MDM.
- **Consumer:** Accounts Receivable.
- **Purpose:** Supply customer identity, group, payment term, billing and shipping addresses, contacts, tax
  registrations, and default currency. Credit limits and dunning policy are explicitly not supplied.
- **Trigger:** A new or changed customer, a daily refresh, or a consumer resynchronisation.
- **Request:** `{"tenant_id": "uuid", "company_id": "uuid", "as_of": "2026-12-09", "customer_ids": ["uuid"]}`
- **Response:**

```json
{
  "snapshot_id": "uuid",
  "entity_type": "CUSTOMER",
  "as_of": "2026-12-09",
  "company_id": "uuid",
  "record_count": 1,
  "records": [
    {
      "partner_id": "uuid",
      "partner_number": "CUS-000118",
      "legal_name": "Example Retail LLC",
      "status": "ACTIVE",
      "group_id": "uuid",
      "payment_term_id": "uuid",
      "default_currency": "AED",
      "addresses": [
        {"address_type": "BILLING", "city": "Dubai", "country_code": "AE", "validation_status": "VERIFIED"}
      ],
      "contacts": [
        {"contact_role": "ACCOUNTS_RECEIVABLE", "email": "ar@example.com", "is_primary": true}
      ],
      "tax_registrations": [
        {"jurisdiction_country": "AE", "registration_type": "VAT", "registration_number": "100123456700003", "validation_status": "VALID"}
      ],
      "record_hash": "hex64"
    }
  ],
  "snapshot_hash": "hex64"
}
```

- **Success result:** ACR accepts the snapshot and acknowledges the hash and row count.
- **Business errors:** MDM-E-037 company not shared; MDM-E-028 no effective customer; MDM-E-039
  acknowledgement mismatch.
- **Idempotency:** The key is `snapshot_id`; a replay returns the original snapshot and acknowledgement.
- **Timing:** On change and before the customer is used in a new invoice or receipt.
- **Standalone stub:** A consumer-side stub verifies the snapshot hash and returns an acknowledgement; a
  file snapshot with the same fields is the offline equivalent.
- **Data ownership:** MDM owns the customer identity and contact data; ACR owns credit limits, credit holds,
  dunning, collections, and statements and must not write them into MDM.
- **Conformance scenarios:**
  1. An active customer with a billing address and a payment term is accepted.
  2. The payload contains no credit limit and no dunning profile, and ACR stores those in its own extension.
  3. A company outside the sharing rule is refused with MDM-E-037.

#### EXT-MDM-SAL-01 — Provide item, unit, category, and price-list header data (v1.0.0)

- **Direction:** Outbound request/response (MDM → SAL).
- **Dependency:** Required for SAL production use; optional for MDM.
- **Owner:** MDM.
- **Consumer:** Sales.
- **Purpose:** Supply sellable items, their base and sales units, conversions, categories, and active
  price-list headers so that the sales domain can attach its own price lines and calculate prices.
- **Trigger:** A new or changed item, unit, category, or header; a daily refresh.
- **Request:** `{"tenant_id": "uuid", "company_id": "uuid", "as_of": "2026-12-09", "item_ids": ["uuid"]}`
- **Response:**

```json
{
  "snapshot_id": "uuid",
  "entity_type": "ITEM_SALES",
  "as_of": "2026-12-09",
  "records": [
    {
      "item_id": "uuid",
      "item_code": "SKU-1042",
      "item_name": "USB-C adapter",
      "item_type": "GOODS",
      "category_id": "uuid",
      "base_uom_id": "uuid",
      "default_sales_uom_id": "uuid",
      "is_sellable": true,
      "tax_classification_ref": "VAT-STD",
      "record_hash": "hex64"
    }
  ],
  "price_list_headers": [
    {"price_list_id": "uuid", "price_list_code": "RETAIL-AE", "currency": "AED", "line_owner": "SALES", "status": "ACTIVE"}
  ],
  "snapshot_hash": "hex64"
}
```

- **Success result:** SAL accepts the master data and attaches price lines in its own domain.
- **Business errors:** MDM-E-021 header conflict; MDM-E-028 no effective item; MDM-E-037 company not shared.
- **Idempotency:** The key is `snapshot_id`; a replay returns the original snapshot and acknowledgement.
- **Timing:** On change and before a new quotation or order line.
- **Standalone stub:** A consumer-side stub verifies the snapshot and returns an acknowledgement; a file
  export with the same fields is the offline equivalent.
- **Data ownership:** MDM owns item identity and the price-list header; SAL owns price lines, price rules,
  discounts, quotations, and orders.
- **Conformance scenarios:**
  1. A sellable item and an active AED retail header are accepted; the header contains no amount.
  2. A price line submitted to MDM is refused with MDM-E-021 and directed to SAL.
  3. An item shared only with company A is refused for company B with MDM-E-037.

#### EXT-MDM-PUR-01 — Provide the supplier-item purchasing reference (v1.0.0)

- **Direction:** Outbound request/response (MDM → PUR).
- **Dependency:** Optional; a file reference is the fallback.
- **Owner:** MDM.
- **Consumer:** Procurement.
- **Purpose:** Supply purchasable items, purchase units, conversions, and supplier-item cross-references so
  that procurement can create requests, orders, and supplier price lines.
- **Trigger:** A new supplier-item relationship, a packaging change, or a daily refresh.
- **Request:** `{"tenant_id": "uuid", "company_id": "uuid", "as_of": "2026-12-09", "supplier_ids": ["uuid"]}`
- **Response:**

```json
{
  "snapshot_id": "uuid",
  "entity_type": "SUPPLIER_ITEM",
  "as_of": "2026-12-09",
  "records": [
    {
      "partner_id": "uuid",
      "item_id": "uuid",
      "item_code": "SKU-1042",
      "purchase_uom_id": "uuid",
      "conversion_factor": "12.00000000",
      "supplier_part_number": "ACME-USB-C-01",
      "status": "ACTIVE",
      "record_hash": "hex64"
    }
  ],
  "snapshot_hash": "hex64"
}
```

- **Success result:** PUR accepts the snapshot and acknowledges the hash and row count.
- **Business errors:** MDM-E-028 no effective record; MDM-E-031 cross-reference conflict; MDM-E-037 company
  not shared.
- **Idempotency:** The key is `snapshot_id`; a replay returns the original snapshot and acknowledgement.
- **Timing:** Before a new request for quotation or purchase order.
- **Standalone stub:** A consumer-side stub and a file snapshot with the same fields.
- **Data ownership:** MDM owns supplier identity, item identity, units, and the cross-reference; PUR owns
  purchase orders, supplier price lines, and sourcing decisions.
- **Conformance scenarios:**
  1. A supplier-item link with a supplier part number is accepted and resolvable by the part number.
  2. A conflicting supplier part number raises MDM-E-031 and no mapping is overwritten.
  3. A replay of the snapshot returns the same acknowledgement and no duplicate relationship.

#### EXT-MDM-INV-01 — Provide item and unit data for inventory (v1.0.0)

- **Direction:** Outbound request/response (MDM → INV).
- **Dependency:** Required for INV production use; optional for MDM.
- **Owner:** MDM.
- **Consumer:** Inventory.
- **Purpose:** Supply stock and service items, categories, base units, conversions, stock-tracking attributes,
  and status so that inventory can manage warehouses and movements without owning the item master.
- **Trigger:** A new or changed item or unit, a daily refresh, or a resynchronisation.
- **Request:** `{"tenant_id": "uuid", "company_id": "uuid", "as_of": "2026-12-09", "item_ids": ["uuid"]}`
- **Response:**

```json
{
  "snapshot_id": "uuid",
  "entity_type": "ITEM_INVENTORY",
  "as_of": "2026-12-09",
  "records": [
    {
      "item_id": "uuid",
      "item_code": "SKU-1042",
      "item_type": "GOODS",
      "base_uom_id": "uuid",
      "category_id": "uuid",
      "is_stock_item": true,
      "stock_tracking": "NONE",
      "status": "ACTIVE",
      "conversions": [{"from_uom_id": "uuid", "to_uom_id": "uuid", "factor": "12.00000000"}],
      "record_hash": "hex64"
    }
  ],
  "snapshot_hash": "hex64"
}
```

- **Success result:** INV accepts the item and unit data and acknowledges the hash and row count.
- **Business errors:** MDM-E-019 invalid item foundation; MDM-E-028 no effective item; MDM-E-037 company not
  shared.
- **Idempotency:** The key is `snapshot_id`; a replay returns the original snapshot and acknowledgement.
- **Timing:** Before a new stock movement or warehouse configuration.
- **Standalone stub:** A consumer-side stub and a file snapshot with the same fields.
- **Data ownership:** MDM owns item identity, units, and categories; INV owns stock quantities, valuation,
  warehouses, and movements.
- **Conformance scenarios:**
  1. Five hundred active stock items with conversions are accepted once.
  2. A service item is delivered with `is_stock_item` false and is not accepted into a stock movement.
  3. A conversion cycle in the payload is rejected at MDM before distribution with MDM-E-017.

### 7.4 Published Events

Every event is a business fact in the past tense. The envelope carries `tenant_id`; the ordering key is
`tenant_id` plus the entity identifier; the idempotency key is `event_id`. A replay of the same `event_id`
returns the original result and changes nothing.

| Event | Trigger | Key payload | Ordering key | Consumers |
|---|---|---|---|---|
| `evt.mdm.party.activated` | A party version becomes active. | `partner_id`, `partner_number`, `party_type`, `legal_name`, `status`, `effective_from`, `record_hash` | `tenant_id + partner_id` | ACP, ACR, CSB, SAL, PUR, PDC, FAS, PYR |
| `evt.mdm.party.changed` | An active party version changes. | `partner_id`, `changed_fields[]`, `effective_from`, `version`, `record_hash` | `tenant_id + partner_id` | ACP, ACR, CSB, SAL, PUR, PDC, FAS, PYR |
| `evt.mdm.party.deactivated` | A party becomes inactive. | `partner_id`, `effective_from`, `reason`, `record_hash` | `tenant_id + partner_id` | ACP, ACR, CSB, SAL, PUR, PDC, FAS, PYR |
| `evt.mdm.party.merged` | A party merge executes. | `survivor_id`, `merged_id`, `merge_case_id`, `effective_from`, `after_hash` | `tenant_id + survivor_id` | ACP, ACR, CSB, SAL, PUR, PDC, FAS, PYR, GNL |
| `evt.mdm.party.restored` | A merged party is restored. | `restored_id`, `survivor_id`, `merge_case_id`, `effective_from`, `record_hash` | `tenant_id + restored_id` | ACP, ACR, CSB, SAL, PUR |
| `evt.mdm.item.activated` | An item version becomes active. | `item_id`, `item_code`, `item_type`, `base_uom_id`, `category_id`, `effective_from`, `record_hash` | `tenant_id + item_id` | INV, SAL, PUR, FAS, ACP |
| `evt.mdm.item.changed` | An active item version changes. | `item_id`, `changed_fields[]`, `effective_from`, `version`, `record_hash` | `tenant_id + item_id` | INV, SAL, PUR, FAS, ACP |
| `evt.mdm.item.deactivated` | An item becomes inactive or blocked. | `item_id`, `status`, `effective_from`, `reason`, `record_hash` | `tenant_id + item_id` | INV, SAL, PUR, FAS, ACP |
| `evt.mdm.pricelist.published` | A price-list header becomes active. | `price_list_id`, `price_list_type`, `currency`, `line_owner`, `valid_from`, `record_hash` | `tenant_id + price_list_id` | SAL, PUR |
| `evt.mdm.reference.changed` | A shared reference code changes. | `set_code`, `code`, `effective_from`, `status`, `record_hash` | `tenant_id + set_code + code` | All consumers |
| `evt.mdm.duplicate.detected` | A duplicate candidate is opened. | `candidate_id`, `entity_type`, `score`, `recommended_action`, `detected_at` | `tenant_id + left_id + right_id` | Data quality, audit |
| `evt.mdm.snapshot.published` | A distribution snapshot is published. | `snapshot_id`, `entity_type`, `as_of`, `company_scope`, `record_count`, `snapshot_hash` | `tenant_id + entity_type + snapshot_id` | Registered consumers |

Event envelope:

```json
{
  "event": "evt.mdm.party.changed",
  "version": "1.0.0",
  "event_id": "0f5d1f4e-8a4f-4d6e-9b1a-2f7c3d9e6a10",
  "tenant_id": "6f1c2d3e-4a5b-6c7d-8e9f-0a1b2c3d4e5f",
  "occurred_at": "2026-12-09T09:15:00+04:00",
  "key": "6f1c2d3e-4a5b-6c7d-8e9f-0a1b2c3d4e5f:7a8b9c0d-1e2f-3a4b-5c6d-7e8f9a0b1c2d",
  "payload": {
    "partner_id": "7a8b9c0d-1e2f-3a4b-5c6d-7e8f9a0b1c2d",
    "changed_fields": ["payment_term_id", "default_currency"],
    "effective_from": "2026-12-09",
    "version": 4,
    "record_hash": "9c1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e"
  }
}
```

Merge payload:

```json
{
  "event": "evt.mdm.party.merged",
  "version": "1.0.0",
  "event_id": "1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6d",
  "tenant_id": "6f1c2d3e-4a5b-6c7d-8e9f-0a1b2c3d4e5f",
  "occurred_at": "2026-12-09T11:40:00+04:00",
  "key": "6f1c2d3e-4a5b-6c7d-8e9f-0a1b2c3d4e5f:7a8b9c0d-1e2f-3a4b-5c6d-7e8f9a0b1c2d",
  "payload": {
    "survivor_id": "7a8b9c0d-1e2f-3a4b-5c6d-7e8f9a0b1c2d",
    "merged_id": "8b9c0d1e-2f3a-4b5c-6d7e-8f9a0b1c2d3e",
    "merge_case_id": "9c0d1e2f-3a4b-4c5d-6e7f-8a9b0c1d2e3f",
    "effective_from": "2026-12-01",
    "after_hash": "2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d"
  }
}
```

Duplicate and out-of-order behavior for published events:

1. A consumer that receives an event with a known `event_id` ignores it and returns the prior
   acknowledgement.
2. An event whose effective date is earlier than the consumer's last applied effective date is stored as
   history but does not overwrite the newer state; the consumer requests a fresh snapshot if it needs the
   full history.
3. An event with an unknown optional field is accepted; the consumer ignores the field.
4. An event whose `tenant_id` does not match the consumer's tenant is rejected and reported, never applied.

### 7.5 Consumed Events

| Event | Source | Reaction | Duplicate behavior | Out-of-order behavior |
|---|---|---|---|---|
| `evt.gnl.legal_entity.changed` | GNL | Refresh the legal-entity view; revalidate active sharing rules. | Ignore by `event_id`; keep the current view. | Ignore an older `valid_from` when a newer view is already applied. |
| `evt.mcr.currency.published` | MCR | Refresh the currency reference; revalidate party and header currencies. | Ignore by `event_id`. | Apply only if the currency effective date is later than the current reference. |
| `evt.vat.tax_registration.validated` | VAT | Update the registration validation status and evidence; re-score the party. | Ignore by `event_id`. | Apply only if the validation timestamp is later than the stored result. |
| `evt.csb.bank_account.changed` | CSB | Refresh the company-bank-account view used for company-scoped payment references. | Ignore by `event_id`. | Ignore an older account status when a newer status is already applied. |
| `evt.hrs.org_unit.changed` | HRS | Refresh the organization view used for HRS reference data and reporting. | Ignore by `event_id`. | Apply only if the effective date is later than the current organization view. |

An unknown event type is logged as an unhandled event, is not applied, and does not block later events. A
malformed event is parked in an exception queue, reported to the data steward, and retried only after
correction. No consumed event writes a master record directly; it changes a local view or triggers a
change request.

### 7.6 General Ledger Posting Contract

**MDM posts no journal entries.** It owns no ledger account, account purpose, posting template, journal
entry, accounting period, debit, credit, or accounting balance. No MDM business event has an accounting
consequence in this module. If a consumer asks MDM for a journal, the answer is always "not owned"; the
request is recorded as MDM-E-042 and no journal is produced.

MDM also performs **no stock valuation, no price calculation, and no payroll processing**. It hands the
consumer a master-data snapshot, and the consumer applies its own transaction, valuation, pricing, or
payroll logic.

The handoff contract is a versioned master-data snapshot:

```json
{
  "snapshot_id": "3f4a5b6c-7d8e-9f0a-1b2c-3d4e5f6a7b8c",
  "tenant_id": "6f1c2d3e-4a5b-6c7d-8e9f-0a1b2c3d4e5f",
  "entity_type": "PARTNER",
  "as_of": "2026-12-09",
  "company_id": "1b2c3d4e-5f6a-7b8c-9d0e-1f2a3b4c5d6e",
  "record_count": 1200,
  "records": [
    {
      "partner_id": "7a8b9c0d-1e2f-3a4b-5c6d-7e8f9a0b1c2d",
      "partner_number": "SUP-000421",
      "status": "ACTIVE",
      "effective_from": "2026-12-01",
      "version": 4,
      "record_hash": "9c1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e"
    }
  ],
  "control_total": "1200",
  "snapshot_hash": "4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b"
}
```

Rules of the handoff:

1. The snapshot is immutable. A later master-data change produces a new `snapshot_id`, never an edit to a
   published snapshot.
2. The consumer acknowledges `snapshot_id`, `record_count`, and `snapshot_hash`. A mismatch is
   MDM-E-039; the consumer keeps its prior accepted version until reconciliation.
3. A consumer rejection does not create a journal, a valuation, or a price. MDM records the rejection,
   opens a reconciliation case, and republishes only after correction.
4. The snapshot carries exact decimals as strings where a numeric field exists; it carries no debit or
   credit value, no account code, and no posting date.
5. The legal entity or company scope is explicit. A company outside the sharing rule never appears in the
   snapshot.
6. A standalone consumer uses the exported file and manifest; the same hash and control-total rules apply.

### 7.7 Standalone and Degraded Modes

| Missing peer | Capability lost | What still works | Actor is informed by | Retained data | Production permission |
|---|---|---|---|---|---|
| GNL | Automatic legal-entity and company structure | Manual register, sharing rules, company-scoped snapshots | Record and snapshot marked `DEGRADED_LEGAL_ENTITY` | Manual register, last view, hash | Allowed for a single-company tenant; visibly flagged |
| BANK | Automated counterparty bank verification | Manual verification and manual exception approval | Bank reference marked `PENDING` or `MANUALLY_VERIFIED` | Verifier, method, evidence, hash | Allowed; unverified accounts are not offered for payment |
| VAT | Automated tax-registration validation | Manual format check and Finance approval | Registration marked `PENDING` or `MANUALLY_VERIFIED` | Validator evidence, approval, hash | Allowed; the consumer is told the validation is manual |
| MCR | Currency master and minor-unit view | ISO 4217 static reference maintained by MDM | Reference marked `STATIC_ISO_4217` | Currency code list and version | Allowed; no rate conversion is performed by MDM |
| ACP, ACR, SAL, PUR, INV | Online consumer distribution and acknowledgement | File snapshots with manifest, hash, and control total | Snapshot marked `UNACKNOWLEDGED` | Snapshot file, manifest, hash | Allowed; acknowledgement is completed later |
| CSB | Company bank-account reference view | Counterparty bank references without company-account cross-check | Record marked `NO_COMPANY_BANK_VIEW` | Counterparty reference and evidence | Allowed; company-account matching is manual |
| HRS | Organization reference view | Shared reference data without HRS organization mapping | Report marked `NO_ORG_VIEW` | Reference codes | Allowed; HRS mapping is completed later |

A degraded mode is visible on every affected record, snapshot, and report. MDM never presents a manual
verification or a static reference as an automated result.

### 7.8 Contract Test Scenarios

1. **Party creation:** Valid identity creates a `DRAFT` party with a unique number; a duplicate number is
   rejected with MDM-E-001.
2. **Duplicate detection:** Two parties with the same tax registration produce a candidate at 100.00; no
   record is merged automatically.
3. **Merge:** An approved merge keeps the verified tax registration and the newer address, retires the
   duplicate, and repoints two legacy identifiers.
4. **Merge block:** A merge with consumer usage above the configured limit is rejected with MDM-E-029 and
   both records remain usable.
5. **Effective dating:** Versions v1 (2025), v2 (2026-01-01 to 2026-06-30), and v3 (from 2026-07-01)
   resolve 2026-03-15 to v2 and 2025-12-31 to v1.
6. **Approval:** A bank-detail change requires a second approver; self-approval is rejected with MDM-E-025.
7. **Stale base:** A change request based on version 3 cannot apply after the record reaches version 4;
   MDM-E-026 is returned.
8. **Currency:** A party with a currency outside the active ISO set is rejected with MDM-E-005.
9. **Unit conversion:** 7 boxes at 12 each convert to 84 each; a cyclic conversion is rejected with
   MDM-E-017.
10. **Price-list boundary:** A header is accepted without a price; a price line is refused with MDM-E-021.
11. **Import:** A 5,000-row file validates to 4,950 accepted and 50 rejected; a control-total difference
    rejects the job with MDM-E-033.
12. **Snapshot replay:** Publishing the same snapshot twice returns the original hash and emits no second
    event; a hash mismatch raises MDM-E-039.
13. **Company sharing:** A party shared with company A is refused for company B with MDM-E-037.
14. **Retention:** A purge under legal hold is rejected with MDM-E-036; an eligible purge removes personal
    fields and retains the audit hash.
15. **Degraded mode:** With no legal-entity feed, the manual register is used and every affected record is
    marked degraded.

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| MDM-RPT-001 | Master-data register | One record per current version | Entity type, status, group, category, company, as-of date | Canonical ID, business key, name, status, effective period, version, quality grade | Proves the population of active master records. |
| MDM-RPT-002 | Duplicate candidate register | One candidate per record pair | Entity type, score band, status, detection date | Left and right identifiers, names, score, reasons, recommendation, owner, age | Drives duplicate resolution before the next data-quality review. |
| MDM-RPT-003 | Merge and restoration audit | One merge case | Entity type, date range, approver, status | Survivor, merged record, field decisions, before and after hashes, approver, effective date | Proves every merge was approved and evidenced. |
| MDM-RPT-004 | Data-quality scorecard | One record per latest score, or one group per grade | Entity type, group, category, grade, scoring date | Record, five dimension scores, total, grade, remediation owner, open issues | Reconciles quality scores to the underlying records and issues. |
| MDM-RPT-005 | Change-request and approval aging | One change request | Entity type, status, approver role, requested date | Requester, approver, effective date, age, sensitivity, decision | Proves no change is applied without a timely decision. |
| MDM-RPT-006 | Effective-dated change calendar | One record version per effective date | Entity type, date range, company | Record, version, effective from, effective to, change type, status | Proves versions do not overlap and future changes are scheduled. |
| MDM-RPT-007 | Cross-reference reconciliation | One cross-reference | Source system, entity type, status | Source identifier, canonical ID, source entity, status, last evidence, conflict reason | Proves every source identifier resolves to one canonical record. |
| MDM-RPT-008 | Import validation and rejection | One import row | Job, entity type, severity, error code | Row number, business key, finding, field, message, accepted or rejected | Reconciles the file to accepted and rejected counts. |
| MDM-RPT-009 | Export manifest and control total | One export | Entity type, as-of date, company, export date | Record count, control total, computed total, export hash, consumer, release status | Proves the export is complete and unchanged. |
| MDM-RPT-010 | Deactivated, blocked, and archived records | One record | Entity type, status, date range | Business key, prior status, effective date, reason, open references, purge eligibility | Supports withdrawal and retention decisions. |
| MDM-RPT-011 | Company-sharing matrix | One record and company pair | Entity type, company, share mode, date | Record, share mode, legal entities, access level, status, approver, effective period | Proves no company uses a record outside its share rule. |
| MDM-RPT-012 | Reference-data change log | One reference-code version | Set, date range, status | Set code, code, name, effective period, change type, source, evidence | Proves shared codes are effective-dated and non-overlapping. |
| MDM-RPT-013 | Consumer acknowledgement and usage | One consumer and snapshot pair | Entity type, consumer, date range, status | Snapshot, row count, hash, acknowledged count, rejected count, variance, acknowledgement date | Proves every distributed version was accepted or reconciled. |
| MDM-RPT-014 | Retention, legal hold, and purge evidence | One retention action | Entity type, date range, hold status | Record, retention basis, hold, purge or anonymize date, retained evidence hash, approver | Proves purge is lawful and evidenced. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and by the requesting company's sharing entitlement.
2. A report that includes numeric totals shows the control total and the recomputed total; a difference is
   a report error, not a rounding difference.
3. A historical report uses the version effective on the report date, not the current version.
4. A report never displays a full bank account number, a full tax number beyond the permitted display
   scope, or personal contact data beyond the requester's role.
5. A report identifies the quality rule version and the detection rule version when those versions affect
   the result.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Create a party | Master Data Steward | Master Data Approver | Master Data Steward | Internal Auditor |
| Change legal name or registration country | Master Data Steward | Data Owner and Master Data Approver | Master Data Steward | Internal Auditor |
| Change tax registration | Finance Master Data Administrator | Master Data Approver | Finance Master Data Administrator | Internal Auditor |
| Change bank-account reference | Finance Master Data Administrator | Second authorized approver | Finance Master Data Administrator | Internal Auditor |
| Merge or restore | Master Data Steward | Master Data Approver (not the proposer) | Master Data Steward | Internal Auditor |
| Tenant-wide sharing | Master Data Steward | Data Owner and Second Data Owner | Master Data Steward | Internal Auditor |
| Import commit | Master Data Steward | Master Data Approver | Master Data Steward | Internal Auditor |
| Purge or anonymize | Data Protection Officer | Data Owner | Data Protection Officer | Internal Auditor |
| Quality score override | Data Quality Analyst | Data Owner | Data Quality Analyst | Internal Auditor |

No actor may approve a change they requested, approve a merge they proposed, verify a bank account they
entered without a second approver, or purge a record they created without independent approval.

### 9.2 Approval Matrix

| Change | Master Data Steward | Master Data Approver | Data Owner | Data Protection Officer |
|---|---|---|---|---|
| New party or item | Prepare | Approve | Inform | Not required |
| Contact or address change | Prepare | Approve | Not required | Not required |
| Tax registration change | Prepare with Finance | Approve | Inform | Not required |
| Bank-account reference change | Prepare with Finance | Second approver required | Inform | Not required |
| Customer or supplier group change | Prepare | Approve | Not required | Not required |
| Merge or restoration | Prepare | Approve | Approve when usage is high | Not required |
| Tenant-wide sharing | Prepare | Approve | Approve | Not required |
| Company restriction | Prepare | Approve | Approve | Not required |
| Purge or anonymize | Prepare | Not required | Approve | Approve |
| Quality threshold exception | Prepare | Not required | Approve | Not required |

### 9.3 Audit Trail

Every governed action records the tenant, actor, role, timestamp, object type and identifier, prior and
new state summary, reason, source reference, approval reference, and evidence hash. The trail is
append-only. A correction is a new audited action, never an edit. The audit trail remains available after
a record is merged, deactivated, archived, or purged, so that the record's identity, sharing, and merge
history can still be reconstructed. An audit entry that cannot be verified against its hash is treated as
a control incident and reported to the Data Owner and Internal Auditor.

### 9.4 Reconciliation and Period Controls

MDM has **no accounting period and no posting close**. Its period controls are effective-date controls:

1. **Version reconciliation:** exactly one version is effective for a record on any business date.
2. **Share reconciliation:** every active top-level record has one active share rule; no company uses a
   record outside that rule; contacts and addresses inherit the party's rule.
3. **Cross-reference reconciliation:** every active source identifier resolves to one canonical record.
4. **Consumer reconciliation:** every published snapshot is acknowledged or has an open reconciliation case.
5. **Import and export reconciliation:** accepted plus rejected equals the row count; the control total
   equals the recomputed total.
6. **Quality reconciliation:** every active record has a latest score, and every below-threshold record has a
   remediation owner.
7. **Retention reconciliation:** every purge has an expired retention basis, no legal hold, and retained
   audit evidence.
8. **Effective-date control:** a future-dated change is scheduled and cannot be applied early without an
   authorized early-application decision.

### 9.5 Compliance and Retention

| Record | Retention basis | Legal hold | Notes |
|---|---|---|---|
| Party identity and roles | Configured retention period; not less than the longest consumer record period | Yes | Identity and audit history survive contact anonymization. |
| Contacts and addresses | Configured retention period | Yes | Personal data is minimized; consent is retained as evidence. |
| Tax registrations and bank references | Configured retention period | Yes | Masked numbers and validation evidence are retained; full numbers are never stored. |
| Items, units, categories, groups, and terms | Configured retention period | Yes | Historical versions remain readable by consumers. |
| Price-list headers | Configured retention period | Yes | Headers contain no prices; consumer price lines retain their own history. |
| Cross-references and merge cases | Configured retention period | Yes | Kept after merge to preserve identity resolution. |
| Import and export evidence | Configured retention period | Yes | File hash, row counts, control totals, and manifest are retained. |
| Audit trail | Configured retention period or longer | Yes | Append-only; survives purge. |
| Purge and anonymization evidence | Configured retention period or longer | Yes | Proves the legal basis and the retained hashes. |

Retention periods are jurisdiction-specific configuration. The Data Protection Officer and local counsel
confirm the applicable period, the lawful basis for processing contact data, and any cross-border transfer
constraint. MDM records the decision; it does not provide legal advice.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect |
|---|---|---|---|---|---|---|
| MDM-CFG-001 | Auto-merge score threshold | decimal(5,2) | 95.00 | 70.00–100.00 | Tenant | Minimum score for an automatic merge when the other guards also pass. |
| MDM-CFG-002 | Duplicate review threshold | decimal(5,2) | 70.00 | 0.00–95.00 | Tenant | Minimum score for opening a candidate for review. |
| MDM-CFG-003 | Auto-merge enabled | bool | false | true, false | Tenant | Allows or forbids automatic merging. |
| MDM-CFG-004 | Name-similarity weights | object | 0.60 token, 0.40 edit | Sum 1.00 | Tenant | Relative weight of token and edit similarity. |
| MDM-CFG-005 | Duplicate component weights | object | 0.45 name, 0.20 address, 0.15 tax, 0.10 contact, 0.10 bank | Sum 1.00 | Tenant | Relative weight of duplicate components. |
| MDM-CFG-006 | Legal-suffix list | string | LLC, LTD, LIMITED, CO, COMPANY, INC, GMBH, WLL, PJSC | Configured list | Tenant | Suffixes removed before name comparison. |
| MDM-CFG-007 | Activation approval required | bool | true | true, false | Entity type | Requires an approver for a new active version. |
| MDM-CFG-008 | Sensitive-change second approver | bool | true | true, false | Entity type | Requires a second approver for legal name, tax, bank, and tenant-wide sharing. |
| MDM-CFG-009 | Backdating limit | integer (days) | 0 | 0–90 | Tenant | Earliest effective date allowed without Data Owner approval. |
| MDM-CFG-010 | Effective-date horizon | integer (days) | 365 | 1–1,095 | Tenant | Furthest future effective date that may be scheduled. |
| MDM-CFG-011 | Default currency | string(3) | USD | Active ISO 4217 code | Tenant | Currency proposed for a new party or header. |
| MDM-CFG-012 | Default country | string(2) | AE | Active ISO 3166-1 code | Tenant | Country proposed for a new party or address. |
| MDM-CFG-013 | Tax validation required | bool | true | true, false | Jurisdiction | Blocks `VALID` status without a validation result or approved manual exception. |
| MDM-CFG-014 | Bank verification required | bool | true | true, false | Tenant | Blocks payment use without a verified or manually verified account. |
| MDM-CFG-015 | Quality dimension weights | object | 0.30 completeness, 0.25 validity, 0.20 uniqueness, 0.15 consistency, 0.10 timeliness | Sum 1.00 | Tenant | Relative weight of the five quality dimensions. |
| MDM-CFG-016 | Grade thresholds | object | A 90.0, B 80.0, C 70.0 | Descending 0–100 | Tenant | Grade boundaries for the quality score. |
| MDM-CFG-017 | Remediation threshold | decimal(5,1) | 70.0 | 0.0–100.0 | Tenant | Score below which a remediation owner is required. |
| MDM-CFG-018 | Reactivation threshold | decimal(5,1) | 70.0 | 0.0–100.0 | Entity type | Minimum score for reactivating a record. |
| MDM-CFG-019 | Import maximum rows | integer | 5000 | 1–100,000 | Tenant | Largest batch accepted in one import job. |
| MDM-CFG-020 | Import duplicate policy | enum(REJECT\|WARN\|UPDATE) | REJECT | REJECT, WARN, UPDATE | Entity type | How an import treats a record that already exists. |
| MDM-CFG-021 | Partial import commit | bool | false | true, false | Tenant | Allows accepted rows to commit when other rows are rejected. |
| MDM-CFG-022 | Restoration window | integer (days) | 30 | 0–365 | Tenant | Period in which an executed merge may be restored. |
| MDM-CFG-023 | Merge usage limit | integer | 0 | 0–1,000,000 | Tenant | Consumer reference count above which a merge requires manual resolution. |
| MDM-CFG-024 | Consumer acknowledgement interval | integer (days) | 5 | 1–90 | Consumer | Days before an unacknowledged snapshot is escalated. |
| MDM-CFG-025 | Retention period | integer (years) | 10 | 1–30 | Jurisdiction | Minimum retention before purge eligibility. |
| MDM-CFG-026 | Legal hold default | bool | false | true, false | Tenant | Whether new records start under a hold pending confirmation. |
| MDM-CFG-027 | Default share mode | enum(TENANT\|SELECTED_COMPANIES\|OWNER_ONLY) | SELECTED_COMPANIES | TENANT, SELECTED_COMPANIES, OWNER_ONLY | Tenant | Sharing rule proposed for a new record. |
| MDM-CFG-028 | Price-list validity maximum | integer (months) | 60 | 1–120 | Tenant | Longest validity period allowed for a price-list header. |

Configuration changes are effective-dated, approved, versioned, and cited in every affected score,
candidate, import, and snapshot. A change to a matching weight or threshold is not applied retroactively to
a stored score or candidate; the rule version is retained with the result.

## 11. Edge Cases and Error Handling

1. **Two group companies share one tax registration number.** Duplicate detection scores the pair 100.00
   but does not auto-merge. The steward confirms that they are separate legal entities; the candidate is
   rejected with a reason, and both records keep the same registration.
2. **A supplier's legal name changes after invoices are posted.** MDM creates a new version effective on
   the change date. Existing invoices keep their snapshot; new invoices use the new name. No historical
   invoice is rewritten.
3. **A bank-account change arrives immediately before a payment run.** The change requires a second
   approver and bank verification. Until both complete, the prior verified account remains the payment
   default and the pending change is visible to the payment consumer.
4. **A party is merged while three consumer modules hold references.** The usage check reports the counts.
   If any count exceeds the configured limit, the merge is blocked until the consumer confirms or retires
   the references; the survivor is still proposed with evidence.
5. **A duplicate is detected during an import.** The row is accepted or rejected according to the import
   duplicate policy; a candidate is opened regardless. With `REJECT`, the row does not create a record.
6. **An item type must change from goods to service.** The type is immutable after the first stock
   movement. MDM refuses the change and requires a new item with a new code.
7. **A unit conversion changes mid-year.** The new factor is effective-dated. Historical conversions keep
   the factor effective on their business date; the old factor is retained.
8. **A country reference code is retired.** Existing addresses keep the retired code for history. New
   addresses cannot use it; a replacement code is mapped through a cross-reference.
9. **A company closes.** Its sharing rules are revoked and its snapshots are retained under legal hold.
   Records shared only with the closed company become owner-only until the Data Owner reassigns them.
10. **A contact exercises a data-subject request.** The contact is anonymized after approval, while the
    party, the audit trail, and the fact that a contact existed remain. Consent evidence is retained.
11. **A price-list header expires while an order is in progress.** The order keeps the header it started
    with; a new order cannot select the expired header. Price lines remain in the sales domain.
12. **An import file contains a record from another tenant.** The row is rejected with a tenant isolation
    finding; no partial record is created, and the file is reported.
13. **Two change requests overlap in effective dates.** The first applied change wins; the second is
    rejected with MDM-E-023 and must be rebased on the new version.
14. **A quality score falls below the threshold after a verification expires.** The record remains in use
    for existing transactions but is blocked from reactivation and flagged for remediation.
15. **A restoration is requested after a consumer posted a new transaction against the survivor.** The
    restoration is refused with MDM-E-029; the conflict is resolved manually and the merge remains.
16. **A legal hold is placed during a scheduled purge.** The purge stops, the hold is recorded, and the
    already-purged records are listed in the purge evidence with the hold effective time.
17. **The legal-entity feed returns the same hash with a later as-of date.** MDM treats the view as stale,
    raises MDM-E-038, retains the prior register, and asks the Legal Entity Administrator to refresh it.
18. **A bank-verification service is unavailable during onboarding.** The reference stays `PENDING` and is
    not offered to payment. A manual verification can be approved with evidence; the mode is marked manual.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. GNL is the owner of legal entities, ledgers, calendars, and accounting periods; MDM consumes a local
   legal-entity view and never creates an accounting period.
2. A tenant may contain one or several legal entities. Company sharing is a business decision, not a
   technical partition; the tenant boundary is absolute.
3. The consuming modules own their transaction records and their domain extensions, including credit
   limits, supplier holds, prices, stock, tax determination, payroll, and asset registers.
4. A party bank-account reference is a remittance reference. It is not a company bank account, a ledger
   account, or a payment instrument.
5. Tax registration validation and bank verification are external services with manual fallbacks. MDM
   records the result and evidence; it does not provide legal or financial verification itself.
6. A price-list header is sufficient master data for the sales and procurement domains to attach their
   own price lines. MDM never calculates a price, discount, or surcharge.
7. Personal data in contacts, sole-trader parties, and signatories is processed under the applicable data
   protection law, with retention and legal hold configured per jurisdiction.
8. Items, units, and categories are tenant-scoped. Cross-tenant shared catalogs are not part of this
   release and are recorded as an open question.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| MDM-OQ-001 | Should a multi-tenant group share one golden party or item across tenants? | Identity, isolation, and commercial confidentiality. | Keep tenants isolated in this release; design an approved master-data exchange as a separate capability. |
| MDM-OQ-002 | Which duplicate score and identifier combination justifies automatic merging? | Data-loss risk and steward workload. | Start with auto-merge disabled; enable only for an exact verified bank-account fingerprint after a pilot. |
| MDM-OQ-003 | Which party identifiers are mandatory in each jurisdiction? | Onboarding completeness and tax compliance. | Make the mandatory set a jurisdiction configuration reviewed by local counsel. |
| MDM-OQ-004 | Should MDM store a read-only reference to consumer price lines? | Reporting convenience versus ownership clarity. | Do not store prices; report price-line counts from the consumer through `MasterUsageView`. |
| MDM-OQ-005 | Are item variants, matrix items, and configurable products in scope? | Item model complexity and consumer contracts. | Treat variants as a future item capability; keep the base item model in this release. |
| MDM-OQ-006 | What retention period applies to contacts and sole-trader parties? | Privacy compliance and purge design. | Confirm per jurisdiction with the Data Protection Officer; keep the period configurable. |
| MDM-OQ-007 | Which countries have reliable automated bank-account verification? | Bank-reference quality and payment risk. | Enable per country; require manual approval where the service is unavailable. |
| MDM-OQ-008 | Which jurisdictions provide a machine-readable tax-registration validator? | Tax-registration validity and onboarding time. | Integrate where available; require manual approval with evidence elsewhere. |
| MDM-OQ-009 | Should employees, candidates, or dependants be represented as parties? | Party model and HRS integration. | Keep employees in HRS; allow a party role only for an external person with a commercial relationship. |
| MDM-OQ-010 | Are unit conversions tenant-global or company-specific? | Packaging and statutory-unit differences. | Use tenant-global conversions with effective dates; add company overrides only if a real conflict appears. |
| MDM-OQ-011 | Should legal entities remain owned by GNL or move into MDM? | Ownership boundary and sharing model. | Keep legal entities in GNL; MDM consumes the view and owns party and item master data. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Contacts | Odoo | https://www.odoo.com/documentation/18.0/applications/essentials/contacts.html | Contact record as a repository of party information; addresses, contacts, and tax identification as separate business concepts | 2026-12-09 |
| S2 | Merge contacts | Odoo | https://www.odoo.com/documentation/18.0/applications/essentials/contacts/merge.html | Duplicate search criteria (email, name, company flag, tax number, parent company) and automatic or approved merging | 2026-12-09 |
| S3 | Units of measure | Odoo | https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/product_management/configure/uom.html | Unit categories, reference unit per category, conversion ratios, and rounding precision | 2026-12-09 |
| S4 | Customer | ERPNext Documentation | https://docs.frappe.io/erpnext/customer | Customer as an independently billed party; linked contacts and addresses; group classification; disable rather than delete; duplicate search by name, email, phone, and tax ID | 2026-12-09 |
| S5 | Supplier | ERPNext Documentation | https://docs.frappe.io/erpnext/supplier | Supplier group inheritance, payment-term defaults, bank and tax details, blocked versus disabled supplier | 2026-12-09 |
| S6 | Item | ERPNext Documentation | https://docs.frappe.io/erpnext/item | Item types, default unit, stock versus service items, item group, and separation of item master from pricing | 2026-12-09 |
| S7 | Unit of Measure (UoM) | ERPNext Documentation | https://docs.frappe.io/erpnext/uom | Unit categories, conversion-factor document, and whole-number unit rule | 2026-12-09 |
| S8 | Item Group | ERPNext Documentation | https://docs.frappe.io/erpnext/item-group | Category hierarchy, inherited per-company defaults, and restriction on deleting a group with items | 2026-12-09 |
| S9 | Price Lists | ERPNext Documentation | https://docs.frappe.io/erpnext/price-lists | Price-list header attributes: currency, buying or selling use, enabled flag, country scope, and unit dependence | 2026-12-09 |
| S10 | Data Import | ERPNext Documentation | https://docs.frappe.io/erpnext/data-import | Row validation and warnings, duplicate-name errors, insert versus update, and identifier-column preservation | 2026-12-09 |
| S11 | Import Accounting Masters | ERPNext Documentation | https://docs.frappe.io/erpnext/import-accounting-masters | Import dependency order (groups before parties, units before items), correcting master imports, and duplicate checks | 2026-12-09 |

### 13.2 Derivation Notes

1. **(S)** Contacts, addresses, tax registrations, groups, units, categories, and price-list headers are
   commonly maintained as shared master data with their own lifecycle, separate from transactions. The
   public documentation in S1 to S9 confirms this separation and the use of classification hierarchies.
2. **(S)** Duplicate resolution is a business decision, not only a string comparison. S2 and S4 describe
   searching by name, email, phone, tax number, and parent company, and S2 describes both automatic and
   approved merging. MDM therefore combines scored evidence with an approval gate.
3. **(S)** A unit category has a reference unit and conversion ratios, and a unit may forbid fractional
   quantities (S3, S7). MDM adopts a reference unit per category and a whole-number flag.
4. **(S)** Import tools validate rows before commit, report row and column findings, distinguish insert
   from update, and warn about duplicates (S10). S11 describes an import order that respects master-data
   dependencies. MDM adopts dependency-ordered validation and a control total.
5. **(D)** The five-dimension quality score, the duplicate score weights, the merge survivorship order, and
   the effective-version resolution are this project's own business analysis. The public sources describe
   practices, not these formulas.
6. **(D)** The company-sharing model, the canonical-identifier and cross-reference model, the restoration
   window, and the consumer acknowledgement contract are derived from the need for independent modules and
   auditable multi-company use.
7. **(D)** The rule that MDM posts no journal, values no stock, calculates no price, and processes no
   payroll follows from the module boundary. The public sources were not used to derive an accounting or
   pricing method.
8. **(D)** No vendor source code, repository, database schema, private API, or internal design document was
   used. Only public user documentation and first-principles business analysis informed this specification.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| MDM-FR-001 | Create a business partner golden record | Must | 3.1 |
| MDM-FR-002 | Assign customer and supplier roles | Must | 3.1 |
| MDM-FR-003 | Record a contact | Must | 3.1 |
| MDM-FR-004 | Record an address | Must | 3.1 |
| MDM-FR-005 | Record a tax registration | Must | 3.1 |
| MDM-FR-006 | Record a party bank-account reference | Must | 3.1 |
| MDM-FR-007 | Assign a customer or supplier group | Must | 3.2 |
| MDM-FR-008 | Define payment terms | Must | 3.2 |
| MDM-FR-009 | Set party commercial defaults | Should | 3.2 |
| MDM-FR-010 | Share a party across companies | Must | 3.2 |
| MDM-FR-011 | Create an item or service | Must | 3.3 |
| MDM-FR-012 | Classify an item in a category hierarchy | Must | 3.3 |
| MDM-FR-013 | Define a unit of measure | Must | 3.3 |
| MDM-FR-014 | Define a unit conversion | Must | 3.3 |
| MDM-FR-015 | Define a price-list header | Must | 3.3 |
| MDM-FR-016 | Maintain shared reference data | Must | 3.3 |
| MDM-FR-017 | Detect duplicate candidates | Must | 3.4 |
| MDM-FR-018 | Review a duplicate candidate | Must | 3.4 |
| MDM-FR-019 | Execute a merge with survivorship | Must | 3.4 |
| MDM-FR-020 | Restore a merged record | Should | 3.4 |
| MDM-FR-021 | Maintain cross-references | Must | 3.4 |
| MDM-FR-022 | Submit a master-data change | Must | 3.5 |
| MDM-FR-023 | Approve or reject a change | Must | 3.5 |
| MDM-FR-024 | Apply an effective-dated change | Must | 3.5 |
| MDM-FR-025 | Deactivate and reactivate a record | Must | 3.5 |
| MDM-FR-026 | Resolve a record as of a business date | Must | 3.5 |
| MDM-FR-027 | Score master-data quality | Must | 3.6 |
| MDM-FR-028 | Validate an import batch | Must | 3.6 |
| MDM-FR-029 | Commit an import batch | Must | 3.6 |
| MDM-FR-030 | Export master data with control totals | Must | 3.6 |
| MDM-FR-031 | Publish a master-data snapshot | Must | 3.7 |
| MDM-FR-032 | Resolve a consumer master-data request | Must | 3.7 |
| MDM-FR-033 | Reconcile consumer acknowledgements | Must | 3.7 |
| MDM-FR-034 | Apply company sharing to items and reference data | Must | 3.7 |
| MDM-FR-035 | Audit master-data changes | Must | 3.8 |
| MDM-FR-036 | Retain and purge master data | Must | 3.8 |
| MDM-FR-037 | Operate without a legal-entity feed or consumers | Must | 3.8 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Active version** | The record version whose effective period covers the current business date and whose status permits use. |
| **Account fingerprint** | A one-way digest of a verified bank account, used for duplicate detection without storing the full number. |
| **Auto-merge** | A merge executed without manual field selection because the score and an exact verified bank-account fingerprint match, and the feature is enabled. |
| **Canonical identifier** | The immutable MDM identifier stored by consumers; it survives versioning and resolves to the survivor after a merge. |
| **Change request** | A governed proposal to create, update, deactivate, reactivate, merge, or share a master record. |
| **Company sharing** | The rule that makes a record tenant-wide, available to selected companies, or owner-only. |
| **Completeness** | The proportion of applicable required checks that are filled. |
| **Control total** | A separately declared total used to prove that an import or export preserved every numeric value. |
| **Conversion factor** | The number of target units in one source unit, effective-dated and exact. |
| **Cross-reference** | A mapping from a legacy, external, or consumer identifier to a canonical MDM record. |
| **Customer group** | A classification node for customer roles that supplies inherited defaults and reporting structure. |
| **Data-quality score** | A 0–100 composite of completeness, validity, uniqueness, consistency, and timeliness, with a letter grade. |
| **Degraded mode** | A visible manual or file-based mode used when a required or optional peer is absent. |
| **Deactivation** | Withdrawal of a record from new use while retaining its history and existing references. |
| **Duplicate candidate** | A scored pair of records that may represent the same real-world entity. |
| **Effective dating** | Recording the date range in which a version is valid so that consumers can request the version effective on a date. |
| **Evidence hash** | A 64-character digest of the source or validation evidence retained as proof. |
| **Golden record** | The single authoritative record for a real-world entity, with a canonical identifier. |
| **Item category** | A node in the item-classification hierarchy that supplies inherited defaults. |
| **Legal hold** | A directive that prevents purge of named records for a legal, regulatory, or dispute reason. |
| **Master data** | Shared, non-transactional business data such as parties, items, units, categories, groups, terms, headers, and reference codes. |
| **Merge** | The controlled consolidation of two records into one survivor with field-level survivorship. |
| **Merge case** | A controlled record of a proposed, approved, executed, or restored merge, with field decisions and before-and-after hashes. |
| **Party role** | The capacity in which a party is used: customer, supplier, prospect, carrier, or other. |
| **Payment term** | A definition of due-date basis, net days, discount, cutoff, and installments; it does not calculate a due date. |
| **Price-list header** | The master definition of a price list; it contains no price line and no amount. |
| **Reference code** | An effective-dated value in a shared code set owned by MDM. |
| **Record hash** | A digest of a version's business content, used to prove integrity and to build a snapshot hash. |
| **Restoration** | The controlled reversal of a merge by creating a new active version of the merged record. |
| **Retention period** | The minimum period a record and its evidence must be kept before purge eligibility. |
| **Snapshot** | An immutable, versioned distribution of effective master records for an as-of date and company scope. |
| **Source reference** | The identifier of the originating document, system, or validation response that supports a record or field. |
| **Survivorship** | The rule that decides which field value survives a merge. |
| **Tenant** | The absolute isolation boundary; `tenant_id` leads every tenant-scoped key. |
| **Unit of measure** | A unit in which quantity is expressed, with category, reference ratio, and rounding precision. |
| **Validity** | The proportion of applicable format, reference, and verification checks that pass. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create and version business partners, roles, contacts, addresses, tax registrations, and counterparty bank references with `tenant_id`-leading keys.
- [ ] Implement customer and supplier groups, payment terms, items, units, conversions, item categories, price-list headers, and shared reference codes.
- [ ] Implement effective dating, version resolution, deactivation, reactivation, and change requests.
- [ ] Implement duplicate detection, candidate review, merge with survivorship, restoration, and cross-references.
- [ ] Implement approval workflow, segregation of duties, sensitive-change second approval, and audit evidence.
- [ ] Implement company sharing, tenant-wide and selected-company scope, and company-scoped snapshots.
- [ ] Implement data-quality scoring, remediation ownership, and the quality reports.
- [ ] Implement import validation, commit, control totals, export manifests, and file-based distribution.
- [ ] Implement published events, consumed-event handling, idempotency, and consumer acknowledgement reconciliation.
- [ ] Implement the no-journal handoff, the degraded modes, and the standalone legal-entity register.
- [ ] Implement the reports in §8, the controls in §9, and the configuration in §10.
- [ ] Recompute every worked example in §4 and §5 and confirm the arithmetic.
- [ ] Pass the contract test scenarios in §7.8 and the structural checks for headings, identifiers, and placeholders.
- [ ] Confirm Appendix D conformance: PostgreSQL 16+, exact decimals, and `tenant_id` leading every tenant-scoped key.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All MDM business numerics use `NUMERIC` with an explicit precision and
   scale. No `money`, `real`, `double precision`, `float4`, or `float8` is used for a score, percentage,
   conversion factor, quantity, control total, or any other business numeric. Physical DDL, indexing,
   partitioning, and migration design remain out of scope.
2. **Exact decimals equivalent to Java `BigDecimal`.** Quality scores, duplicate scores, conversion
   factors, ratios, percentages, quantities, and control totals use exact base-10 arithmetic. Binary
   floating point is prohibited. JSON payloads carry decimals as strings; a decimal is never serialized as
   a JSON number when precision matters.
3. **`tenant_id` leading keys.** Every tenant-scoped entity has an immutable `tenant_id` (UUID) as the
   leading component of its primary key `(tenant_id, id)`, every natural unique key, every composite
   foreign key, and every tenant-scoped index. A cross-tenant foreign key is prohibited.
4. **Representative natural keys.** `(tenant_id, partner_number)`, `(tenant_id, item_code)`,
   `(tenant_id, uom_code)`, `(tenant_id, group_code)`, `(tenant_id, category_code)`,
   `(tenant_id, price_list_code)`, `(tenant_id, term_code)`, `(tenant_id, jurisdiction_country,
   registration_type, registration_number)`, `(tenant_id, set_code, code, effective_from)`, and
   `(tenant_id, source_system, source_identifier)`.
5. **Global reference data exception.** ISO country, subdivision, and currency codes may be held as global
   reference values, but every tenant-specific activation, override, mapping, and effective period carries
   `tenant_id`. No global value is a tenant-scoped record without `tenant_id`.
6. **Effective dating and temporal integrity.** Versions and reference codes carry `effective_from` and
   optional `effective_to`. The database-level constraint that rejects overlapping periods is a physical
   implementation detail; the business invariant is MDM-INV-003, and the logical check is mandatory.
7. **Immutability.** Published snapshots, audit entries, merge evidence, and applied change decisions are
   immutable. A correction creates a new version or a new audited action.
8. **Hashes and evidence.** Record, snapshot, file, and evidence hashes use the configured 64-character
   digest. A hash is verified on read; a mismatch raises MDM-E-043 and is treated as a control incident.
9. **No accounting consequence.** MDM has no journal table, no debit or credit column, no ledger account,
   no posting period, and no valuation field. This is a conformance requirement, not only a scope choice.
10. **Conformance checks.** A build is accepted when it passes the structural check, the contract test
    scenarios in §7.8, the report reconciliation rules in §8.1, and the `NUMERIC`/`BigDecimal`/`tenant_id`
    checks in this appendix.

---

*End of the Master Data Management specification.*

