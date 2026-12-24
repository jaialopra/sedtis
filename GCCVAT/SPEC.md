---
module_id: VAT
module_name: GCC VAT
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [ACR, ACP]
  optional: [GNL, UEI, ZAT]
provides_to: [ACR, ACP, GNL, UEI, ZAT]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# GCC VAT — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial draft of the GCC VAT module specification. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The GCC VAT (VAT) module is the organization's country-parameterized VAT determination,
compliance-record, and reconciliation capability for the Gulf Cooperation Council. It maintains
effective-dated VAT rule packs per jurisdiction, records taxable persons and registrations, decides
the VAT treatment of a transaction, calculates tax, records the determination as audit evidence,
supports tax invoices and credit notes, prepares and files periodic VAT returns, and reconciles VAT
to the general ledger and to e-invoicing records.

**GCC VAT is not uniform, and this specification does not assume that it is.** The GCC Unified VAT
Agreement is a framework: it sets common concepts and a minimum standard rate, while each member
state enacts its own VAT law, rate, registration thresholds, return periods, invoice content,
recovery restrictions, and e-invoicing obligations. As of the 2026 baseline, the United Arab
Emirates applies 5%, Saudi Arabia 15%, Bahrain 10%, and Oman 5%, with different thresholds and
filing rules; Qatar and Kuwait have not implemented VAT. A single rate, a single threshold, or a
single return layout would therefore be a defect. Every rate, threshold, deadline, invoice-content
rule, and filing rule in this specification is effective-dated configuration owned by a country
rule pack, carries a jurisdiction, and is marked for verification against the current official
source.

The module determines tax and owns the compliance record. It does **not** post journals. The ACR and
ACP modules post the tax lines that this module determines, and the GNL module holds the resulting
control-account balances. The VAT module provides the determination, the posting instruction, the
return, and the reconciliation; it never writes another module's ledger or documents.

### 1.2 Business Outcomes

1. Every VAT-relevant transaction is classified with a tax category, a place of supply, and a rule
   pack version that were effective on its tax point date, and the classification is reproducible.
2. Tax is calculated once, consistently, and with a stated rounding point, whether the document is
   tax-exclusive or tax-inclusive and whatever the transaction currency.
3. The organization knows, per jurisdiction and registration, whether it is liable to register, is
   registered, is a member of a tax group, or is deregistered, and acts on the statutory dates.
4. Input tax is recovered only where the law allows it; blocked tax is identified, residual tax is
   apportioned on a documented method, and capital-asset and bad-debt adjustments are supported by
   evidence.
5. Each periodic return is prepared from traceable transactions, reviewed and approved under
   segregation of duties, filed with evidence, paid, and reconciled to the ledger.
6. Intra-GCC supplies are treated according to the supplier and customer registrations, the
   movement evidence, and the 2026 framework amendment, not by a single regional rule.
7. Tax invoices and credit notes contain the content each country requires, and e-invoicing handoff
   status is visible and reconciled.
8. Differences between the VAT control accounts, the return, and the e-invoice register are detected
   within the period, aged, explained, and resolved.
9. A rate change, a threshold change, or a new country is introduced by activating a new rule pack,
   with no code change and no retrospective restatement of closed returns.

### 1.3 In Scope

1. **Jurisdictions and rule packs.** Country-level VAT status, standard/zero/exempt categories,
   effective-dated rule packs, and deterministic rule resolution by date.
2. **Country coverage.** UAE, Saudi Arabia, Bahrain, and Oman as implemented country packs; Qatar and
   Kuwait as explicit `NOT_IMPLEMENTED` jurisdictions as of the 2026 baseline.
3. **Taxable persons and registrations.** Resident and non-resident persons, mandatory and voluntary
   registration, registration status and effective dates, deregistration, and tax groups.
4. **Taxability.** Standard-rated, zero-rated, exempt, out-of-scope, reverse-charge, import, export,
   and intra-GCC supplies, including country-specific exemptions and exclusions.
5. **Place of supply.** Goods, services, real estate, transport, digital services, B2B and B2C,
   supplier and customer location tests, and the evidence required for each test.
6. **Calculation.** Tax-exclusive and tax-inclusive calculation, discounts and allowances, line and
   document rounding, foreign currency, reverse charge, import VAT, tax groups, and credit notes.
7. **Tax determination for ACR and ACP.** The determination service, its snapshot, supersession, and
   the posting instruction returned to the calling module.
8. **Tax invoices and credit notes.** Mandatory content validation per country pack, references to
   original documents, and Arabic/English content where required.
9. **E-invoicing handoff.** Tax data handed to the UAE and Saudi e-invoicing capabilities, including
   status tracking, but not the transmission itself.
10. **Input tax recovery.** Recoverability, blocked input tax, apportionment of residual input tax,
    capital-asset adjustments, bad-debt relief, and prior-period corrections.
11. **Returns.** Tax period generation, return boxes, carry-forward, payable/refundable position,
    review and approval, filing evidence, amendments, refunds, payments, and penalties.
12. **Intra-GCC supplies.** Supplier and customer registration checks, goods movement evidence,
    the SAR 10,000 non-registered-customer threshold, and the 2026 framework amendment options.
13. **Reconciliation.** VAT control accounts to the ledger, return boxes to source determinations,
    and determinations to e-invoices.
14. **Configuration and controls.** Effective-dated parameters, approval thresholds, segregation of
    duties, audit evidence, retention, and standalone operation from imported transaction extracts.

#### 1.3.1 GCC country baseline (2026)

The matrix below is the module's baseline. Each row is a configuration default, not a legal
conclusion; the **Verify** column names what must be confirmed with the authority before go-live.
Source tags `[S1]`–`[S5]` are defined in §13.1.

| Jurisdiction | VAT status at 2026 baseline | Standard rate | Mandatory / voluntary registration threshold | Currency (minor units) | Return frequency (default) | Filing due (default) | Tax groups | E-invoicing handoff | Source | Verify |
|---|---|---|---|---|---|---|---|---|---|---|
| United Arab Emirates | Implemented 2018-01-01 | 5% | AED 375,000 / AED 187,500 | AED (2) | Quarterly below AED 150,000,000 annual turnover; monthly at or above | 28 days after period end | Supported (configuration) | UEI (PINT AE) | [S2], [S3] | Designated-zone treatment; current e-invoicing phase; FTA tax-period assignment |
| Saudi Arabia | Implemented 2018-01-01; 15% from 2020-07-01 | 15% | SAR 375,000 / SAR 187,500 | SAR (2) | Quarterly unless annual supplies exceed SAR 40,000,000, then monthly | Last day of the month after period end | Supported (configuration) | ZAT (Fatoora) | [S1]; thresholds from project research baseline | Thresholds, period rules, and e-invoicing wave with ZATCA |
| Bahrain | Implemented 2019-01-01; 10% from 2022-01-01 | 10% | BHD 37,500 mandatory; voluntary threshold not stated on the source used | BHD (3) | Assigned by NBR; monthly default | Confirm with NBR | Confirm with NBR | None configured | [S4] | Voluntary threshold, frequency, due date, group rules |
| Oman | Implemented 2021-04-16 | 5% | OMR 38,500 / OMR 19,250 | OMR (3) | Monthly default | Confirm with Oman Tax Authority | Confirm with Oman Tax Authority | None configured | [S5] | Frequency, due date, group rules, e-invoicing readiness |
| Qatar | `NOT_IMPLEMENTED` in this release | Not applicable | Not applicable | QAR (2) | Not applicable | Not applicable | Not applicable | Not applicable | Project baseline; no public confirmation opened | Any future VAT law and its effective date |
| Kuwait | `NOT_IMPLEMENTED` in this release | Not applicable | Not applicable | KWD (3) | Not applicable | Not applicable | Not applicable | Not applicable | Project baseline; no public confirmation opened | Any future VAT law and its effective date |

For a `NOT_IMPLEMENTED` jurisdiction the module must not invent a rate or a registration threshold.
It records the jurisdiction, rejects VAT determination with `VAT-E-002`, and can still record a
non-VAT transaction reference for reporting. Enabling a new jurisdiction requires an approved rule
pack per VAT-FR-003; it is never a code change.

### 1.4 Out of Scope

1. General ledger posting, journal creation, reversal, and period close. ACR and ACP post the tax; the
   GNL holds the balances.
2. Transmission of e-invoices to the UAE or Saudi platforms, clearance/reporting protocols, and
   invoice hash/QR generation. Those belong to the e-invoicing capabilities; this module supplies
   tax data and records the outcome.
3. Customs duty calculation, customs declarations, and customs valuation. Import VAT uses the
   customs value supplied by the import evidence.
4. Corporate income tax, zakat, withholding tax, excise tax, and payroll taxes.
5. Legal or tax advice, tax planning, and the interpretation of ambiguous law. Ambiguities are open
   questions for tax review.
6. Tax authority audit defense, penalty negotiation, and litigation support.
7. Supplier/customer master data ownership, invoice ownership, payment execution, and bank
   reconciliation.
8. Transfer pricing, permanent-establishment analysis, and treaty interpretation, except where a
   place-of-supply rule depends on a fixed establishment flag supplied by master data.
9. Storing full invoice images for e-invoicing; only references and hashes are retained.
10. Qatar and Kuwait VAT calculation, registration, and filing while they are `NOT_IMPLEMENTED`.
11. Multi-level approval workflow design; the module states approval policy and evidence, not the
    mechanism.
12. Employee, payroll, and HRS data.

### 1.5 Actors and Roles

| Actor | Business responsibilities | Key decisions |
|---|---|---|
| VAT Accountant | Prepares determinations, maintains tax codes and rule packs in `Draft`, prepares returns and reconciliations. | Correct tax category, place of supply, recoverability, and box mapping. |
| VAT Manager | Reviews and approves rule packs, returns, amendments, and overrides within authority; owns the VAT calendar. | Approve a rule pack; approve a return; approve an amendment; approve an override above threshold. |
| Finance Controller | Approves high-value amendments, refund claims, and write-offs of VAT differences; signs off reconciliations. | Refund claim; amendment above threshold; reconciliation sign-off. |
| Filing Officer | Submits approved returns through the tax authority channel and records the acknowledgement. | Submission channel and filing evidence. |
| ACR Specialist | Requests sales tax determination, applies the returned tax lines, and posts the customer invoice in ACR. | Whether a sales document is invoice, credit note, or advance. |
| ACP Specialist | Requests purchase tax determination, applies the returned tax lines, and posts the supplier invoice in ACP. | Whether a purchase document is invoice, credit note, import, or reverse charge. |
| Tax Accountant (Reviewer) | Reviews manual overrides, blocked input tax, and apportionment results; validates uncertain treatments. | Accept or reject an override; validate a treatment flagged `REVIEW_REQUIRED`. |
| Master Data Steward | Maintains taxable persons, registrations, tax groups, and party registration data used by determination. | Registration status, group membership, non-resident representative. |
| Internal Auditor | Reads determinations, approvals, filings, and reconciliations; tests segregation and evidence. | Whether evidence is sufficient; raises findings. |
| Tax Authority (external) | Receives returns and payments through its portal; issues acknowledgements and assessments. | Accept, reject, or assess a filing. |
| E-Invoicing Service (external) | Receives invoice tax data from UEI or ZAT, transmits it, and returns clearance/reporting status. | Accept, reject, or clear an e-invoice. |

Actors are business roles. One person may hold more than one role only where §9.1 permits it.

### 1.6 Definitions Used in This Specification

| Term | Meaning in this specification |
|---|---|
| Taxable person | A person who is, or is required to be, registered for VAT in a jurisdiction. |
| Taxable supply | A supply of goods or services that falls within the scope of VAT and is not exempt. |
| Standard-rated | Taxable at the jurisdiction's standard rate. |
| Zero-rated | Taxable at 0% with input tax recovery allowed. |
| Exempt | Outside the charge to VAT, with input tax recovery denied. |
| Out of scope | Not a supply within the jurisdiction's VAT law, for example an intra-GCC B2B service taxed in the customer's state. |
| Reverse charge | The customer self-assesses output tax and, where entitled, recovers it as input tax instead of the supplier charging VAT. |
| Import VAT | VAT on goods entering the jurisdiction, assessed on the customs value plus duties and configured costs. |
| Place of supply | The jurisdiction whose VAT law governs a supply, determined by the applicable place-of-supply rule. |
| Tax point | The date that fixes the tax rate, rule pack, period, and reporting treatment; normally the invoice date or the earlier of payment and supply. |
| Tax determination | The complete, dated result of applying a rule pack to a transaction: category, place of supply, rate, base, tax, recovery, and evidence. |
| Tax line | One line of a determination with its own base, category, rate, and tax. |
| Tax code | A configured treatment code that points to a category, rate, recoverability, and place-of-supply rule. |
| Rule pack | A versioned, effective-dated set of rates, thresholds, return rules, invoice-content rules, and recovery rules for one jurisdiction. |
| Country pack | The configuration bundle for one jurisdiction; implemented as one or more rule packs over time. |
| Tax group | Two or more taxable persons registered as one group with a representative member that files a single return. |
| Representative member | The tax-group member responsible for the group's VAT obligations and return. |
| Non-resident taxable person | A taxable person without a place of residence or establishment in the jurisdiction, often required to register regardless of threshold. |
| Tax period | The period for which a return is filed, monthly or quarterly per the registration's assignment. |
| Return box | A configured reporting cell on the national return, fed by a defined set of determinations and adjustments. |
| Output tax | VAT charged or self-assessed on supplies and imports. |
| Input tax | VAT incurred on purchases, imports, and reverse-charge supplies. |
| Recoverable input tax | Input tax the taxable person may deduct, in whole or in part. |
| Blocked input tax | Input tax that the law prohibits from being recovered. |
| Apportionment | The allocation of residual input tax between taxable and non-taxable use using a documented method. |
| Capital asset adjustment | A periodic correction of input tax recovered on a capital asset when its taxable use changes. |
| Bad-debt relief | A claim to recover output tax previously paid on a debt that remains unpaid after the statutory period. |
| Carry-forward credit | Excess input tax carried into a later period instead of being refunded. |
| VAT control account | The ledger account, or set of accounts, that holds output tax, input tax, and the net liability to the authority. |
| E-invoicing handoff | The transfer of invoice and tax data to the UAE or Saudi e-invoicing capability, and the return of its status. |
| Intra-GCC supply | A supply of goods or services between taxable persons in two GCC member states. |
| Framework amendment 2026 | The amendments to the GCC Unified VAT Agreement approved by Saudi Council of Ministers Resolution No. 887 dated 19 May 2026. |
| Effective dating | The practice of binding every rate, threshold, and rule to a from-date and a to-date, and selecting by tax point. |
| Tax evidence | Documents and records that support a treatment: customs declarations, movement documents, TRN evidence, approval records, and filing acknowledgements. |

### 1.7 Shared Conventions Used in This Specification

The conventions below are *(shared definition, locally restated)*. They apply throughout this
specification and do not depend on any other document.

**Money.** An amount is `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. Amounts are
exact decimal strings; binary floating point is never used. The currency scale is the ISO 4217
minor-unit scale unless the jurisdiction's rule pack states otherwise: AED, SAR, and QAR have 2
decimals; BHD, OMR, and KWD have 3. Internal calculation keeps at least 6 decimal places and rounds
the final monetary result to the target currency's minor units. The default rounding mode is
half-up, ties away from zero. Comparisons are made in the legal entity's functional currency.

**Dates and periods.** A date is `YYYY-MM-DD`; a timestamp is ISO 8601 with offset. `document_date`
is the business date of the document, `tax_point_date` fixes the applicable rate and period, and
`posting_date` is the accounting date. A VAT period has a start date, an end date, and a due date, and
periods for one registration never overlap.

**Rates.** A VAT rate is stated as a decimal fraction (`0.05`) and displayed as a percentage (`5%`).
The direction is always *tax = taxable base × rate*. Reverse-charge and import rates use the same
direction. Rates are never hard-coded; they are read from the effective `VatRate` record.

**Sign convention.** Sales invoices and purchase invoices carry positive net, tax, and gross amounts.
Credit notes carry negative net, tax, and gross amounts. A return box that aggregates credit notes
therefore nets them automatically. Reversals of a determination are represented by a superseding
determination, never by editing the original.

**Statuses.** Documents use `Draft`, `Submitted`, `Approved`, `Posted`, `Reversed`, `Cancelled`,
`Closed`. Reconciliations use `NotStarted`, `InProgress`, `Reconciled`, `SignedOff`, `Reopened`.
Periods in the ledger use `Future`, `Open`, `SoftClosed`, `Closed`, `PermanentlyClosed`. This module
adds the specialized statuses defined in §2.4 and uses the canonical names where they apply.

**Effective dating.** A rule is effective from its `effective_from` date up to but excluding its
`effective_to` date. Where no `effective_to` is recorded, the rule remains effective until a
successor is activated. Selection is by `tax_point_date`, never by the date the record was created.

**Rounding points.** The rule pack states whether tax is rounded per line or per document. The
default is per line, half-up, followed by a document-level check that the tax equals the sum of the
rounded lines; any difference against a document-level calculation is posted to the `VAT_ROUNDING`
purpose by ACR or ACP.

**Identifiers.** Every owned object has an immutable internal `id` and, where the business needs it, a
human-readable document number that is unique within legal entity, document type, and fiscal year.
Events and interfaces use internal identifiers.

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


The module owns the nineteen entities below. Field lists are the minimum business content;
implementations may add fields but may not drop the invariants. Money fields use the `money` type of
§1.7, rates use `decimal(9,6)`, and percentages use `decimal(5,2)` where 100.00 means 100%.

#### 2.1.1 TaxJurisdiction

```json
{
  "name": "TaxJurisdiction",
  "kind": "reference",
  "description": "A country whose VAT law this module can apply, and its implementation status.",
  "identity": ["jurisdiction_id"],
  "fields": [
    {"name": "jurisdiction_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "country_code", "type": "string(2)", "required": true, "immutable": true,
     "description": "ISO 3166-1 alpha-2 code: AE, SA, BH, OM, QA, KW."},
    {"name": "jurisdiction_name", "type": "string(120)", "required": true},
    {"name": "vat_status", "type": "enum(IMPLEMENTED|NOT_IMPLEMENTED|PILOT)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "minor_units", "type": "int", "required": true, "description": "ISO 4217 scale, 0..3."},
    {"name": "minimum_standard_rate", "type": "decimal(5,4)", "required": false,
     "description": "Framework minimum; 0.0500 where the 2026 amendment applies."},
    {"name": "tax_authority_name", "type": "string(160)", "required": true},
    {"name": "filing_channel", "type": "enum(PORTAL|EXPORT|MANUAL)", "required": true},
    {"name": "baseline_as_of", "type": "date", "required": true},
    {"name": "active_rule_pack_id", "type": "ref(VatRulePack)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true},
    {"name": "notes", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "country_code is unique across jurisdictions.",
    "vat_status = NOT_IMPLEMENTED implies active_rule_pack_id is null.",
    "vat_status = IMPLEMENTED implies minimum_standard_rate >= 0.0500 or an approved framework exception exists."
  ],
  "lifecycle": "reference data; status Active or Inactive, no separate state machine"
}
```

#### 2.1.2 VatRulePack

```json
{
  "name": "VatRulePack",
  "kind": "aggregate_root",
  "description": "An effective-dated, approved set of VAT rules for one jurisdiction.",
  "identity": ["rule_pack_id"],
  "fields": [
    {"name": "rule_pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true, "immutable": true},
    {"name": "version", "type": "int", "required": true, "description": "Monotonic per jurisdiction."},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Effective|Superseded|Withdrawn)", "required": true},
    {"name": "rates", "type": "array(VatRate)", "required": true, "min_items": 1},
    {"name": "registration_thresholds", "type": "object", "required": true,
     "description": "Mandatory and voluntary thresholds with currency and measurement basis."},
    {"name": "return_period_rules", "type": "object", "required": true,
     "description": "Frequency assignment basis, due-date offset, and period start convention."},
    {"name": "invoice_content_rules", "type": "array(string(120))", "required": true,
     "description": "Mandatory invoice fields, including language requirements."},
    {"name": "recovery_rules", "type": "object", "required": true,
     "description": "Blocked categories, apportionment method, capital-asset periods, bad-debt period."},
    {"name": "rounding_rules", "type": "object", "required": true,
     "description": "Line or document rounding, mode, and residual purpose."},
    {"name": "e_invoicing_link", "type": "enum(NONE|UEI|ZAT)", "required": true},
    {"name": "source_reference", "type": "string(300)", "required": true,
     "description": "The public legal or authority reference this pack implements."},
    {"name": "review_date", "type": "date", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "supersedes_rule_pack_id", "type": "ref(VatRulePack)", "required": false},
    {"name": "change_summary", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "For one jurisdiction, at most one rule pack is Effective on any calendar date.",
    "effective_to is null or greater than effective_from.",
    "status = Approved or Effective implies approved_by and approved_at are present.",
    "A rule pack in Effective or Superseded status is immutable; changes require a new version.",
    "Every VatRate in rates has the same jurisdiction_id as the pack."
  ],
  "lifecycle": "VAT-SM-001"
}
```

#### 2.1.3 VatRate

```json
{
  "name": "VatRate",
  "kind": "entity",
  "description": "A rate line inside a rule pack, bound to a tax category and period.",
  "identity": ["rate_id"],
  "fields": [
    {"name": "rate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_pack_id", "type": "ref(VatRulePack)", "required": true, "immutable": true},
    {"name": "tax_category", "type": "enum(STANDARD|ZERO|EXEMPT|OUT_OF_SCOPE|REVERSE_CHARGE|IMPORT)", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "is_default", "type": "bool", "required": true},
    {"name": "invoice_label", "type": "string(60)", "required": true,
     "description": "Text printed or transmitted for the category, for example Standard rate 5%."},
    {"name": "legal_reference", "type": "string(200)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "0 <= rate <= 1.",
    "tax_category in (ZERO, EXEMPT, OUT_OF_SCOPE) implies rate = 0.",
    "tax_category = STANDARD implies rate > 0.",
    "At most one rate with is_default = true per tax_category per date."
  ],
  "lifecycle": "controlled by the parent rule pack, VAT-SM-001"
}
```

#### 2.1.4 TaxCode

```json
{
  "name": "TaxCode",
  "kind": "reference",
  "description": "A configured treatment that determination and invoice lines point to.",
  "identity": ["tax_code_id"],
  "fields": [
    {"name": "tax_code_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(20)", "required": true, "description": "Business code, unique per jurisdiction."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true},
    {"name": "tax_category", "type": "enum(STANDARD|ZERO|EXEMPT|OUT_OF_SCOPE|REVERSE_CHARGE|IMPORT)", "required": true},
    {"name": "rate_id", "type": "ref(VatRate)", "required": true},
    {"name": "direction", "type": "enum(SALES|PURCHASE|BOTH)", "required": true},
    {"name": "recoverable_percent", "type": "decimal(5,2)", "required": true},
    {"name": "reverse_charge", "type": "bool", "required": true},
    {"name": "place_of_supply_rule_id", "type": "ref(PlaceOfSupplyRule)", "required": true},
    {"name": "requires_customer_trn", "type": "bool", "required": true},
    {"name": "requires_evidence", "type": "array(string(80))", "required": false},
    {"name": "invoice_note", "type": "string(200)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Retired)", "required": true}
  ],
  "invariants": [
    "code is unique within jurisdiction for all time; a retired code is never reused.",
    "tax_category = REVERSE_CHARGE implies reverse_charge = true.",
    "0 <= recoverable_percent <= 100.",
    "tax_category in (EXEMPT, OUT_OF_SCOPE) implies rate_id points to a zero rate.",
    "direction must be compatible with the document direction that uses the code."
  ],
  "lifecycle": "effective-dated reference data; status Active or Retired"
}
```

#### 2.1.5 PlaceOfSupplyRule

```json
{
  "name": "PlaceOfSupplyRule",
  "kind": "reference",
  "description": "A rule that selects the jurisdiction whose VAT law governs a supply.",
  "identity": ["place_of_supply_rule_id"],
  "fields": [
    {"name": "place_of_supply_rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true},
    {"name": "supply_type", "type": "enum(GOODS|SERVICES|REAL_ESTATE|TRANSPORT|DIGITAL|FINANCIAL|EDUCATION|HEALTH)", "required": true},
    {"name": "customer_type", "type": "enum(B2B|B2C|BOTH)", "required": true},
    {"name": "location_test", "type": "enum(SUPPLIER_LOCATION|CUSTOMER_LOCATION|WHERE_MADE_AVAILABLE|PROPERTY_LOCATION|DESTINATION|FIRST_ENTRY|ORIGIN)", "required": true},
    {"name": "requires_evidence", "type": "array(string(80))", "required": false},
    {"name": "priority", "type": "int", "required": true},
    {"name": "condition_expression", "type": "string(300)", "required": false,
     "description": "Declarative condition over supplied facts, for example customer_registered = false."},
    {"name": "legal_reference", "type": "string(200)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Retired)", "required": true}
  ],
  "invariants": [
    "priority is unique per jurisdiction, supply_type, customer_type, and date.",
    "The highest-priority matching rule is the only applicable rule; a tie is an error, not a choice.",
    "A rule that selects a foreign jurisdiction must state the evidence required to support it."
  ],
  "lifecycle": "effective-dated reference data; status Active or Retired"
}
```

#### 2.1.6 TaxablePerson

```json
{
  "name": "TaxablePerson",
  "kind": "aggregate_root",
  "description": "A person registered, or required to register, for VAT in one or more jurisdictions.",
  "identity": ["taxable_person_id"],
  "fields": [
    {"name": "taxable_person_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "description": "Owning legal entity."},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "person_type", "type": "enum(RESIDENT|NON_RESIDENT|TAX_GROUP_MEMBER)", "required": true},
    {"name": "country_of_establishment", "type": "string(2)", "required": true},
    {"name": "has_fixed_establishment", "type": "bool", "required": true},
    {"name": "tax_group_id", "type": "ref(TaxGroup)", "required": false},
    {"name": "registration_ids", "type": "array(ref(VatRegistration))", "required": false},
    {"name": "tax_representative_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "person_type = TAX_GROUP_MEMBER implies tax_group_id is present.",
    "person_type = NON_RESIDENT and has_fixed_establishment = false implies a registration or tax representative is recorded.",
    "A person is a member of at most one tax group at a time.",
    "effective_to is null or greater than effective_from."
  ],
  "lifecycle": "reference data; status Active or Inactive, registration lifecycle in VAT-SM-002"
}
```

#### 2.1.7 VatRegistration

```json
{
  "name": "VatRegistration",
  "kind": "aggregate_root",
  "description": "A VAT registration of a taxable person in one jurisdiction.",
  "identity": ["registration_id"],
  "fields": [
    {"name": "registration_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "taxable_person_id", "type": "ref(TaxablePerson)", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true, "immutable": true},
    {"name": "trn", "type": "string(20)", "required": true, "description": "Tax registration number issued by the authority."},
    {"name": "registration_type", "type": "enum(MANDATORY|VOLUNTARY|NON_RESIDENT|TAX_GROUP)", "required": true},
    {"name": "status", "type": "enum(Draft|Applied|Registered|Suspended|Deregistered|Rejected|Withdrawn)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "application_date", "type": "date", "required": false},
    {"name": "certificate_reference", "type": "string(120)", "required": false},
    {"name": "tax_representative_id", "type": "uuid", "required": false},
    {"name": "deregistration_reason", "type": "enum(BELOW_THRESHOLD|CESSATION|GROUP_CHANGE|VOLUNTARY|OTHER)", "required": false},
    {"name": "evidence_ids", "type": "array(uuid)", "required": false},
    {"name": "status_changed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "trn format is validated against the jurisdiction rule pack pattern.",
    "At most one registration with status Registered per taxable person and jurisdiction on any date.",
    "status = Deregistered implies effective_to is present and deregistration_reason is present.",
    "effective_to is null or greater than effective_from.",
    "status = Registered implies certificate_reference is present."
  ],
  "lifecycle": "VAT-SM-002"
}
```

#### 2.1.8 TaxGroup

```json
{
  "name": "TaxGroup",
  "kind": "aggregate_root",
  "description": "A group registration with one representative member and one group return.",
  "identity": ["tax_group_id"],
  "fields": [
    {"name": "tax_group_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true, "immutable": true},
    {"name": "group_trn", "type": "string(20)", "required": true},
    {"name": "representative_member_id", "type": "ref(TaxablePerson)", "required": true},
    {"name": "member_ids", "type": "array(ref(TaxablePerson))", "required": true, "min_items": 2},
    {"name": "intra_group_supply_treatment", "type": "enum(OUT_OF_SCOPE|TAXABLE)", "required": true},
    {"name": "status", "type": "enum(Draft|Applied|Registered|Suspended|Deregistered|Rejected|Withdrawn)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "approval_reference", "type": "string(120)", "required": false},
    {"name": "member_changes", "type": "array(object)", "required": false,
     "description": "Join and leave events with effective dates and authority references."}
  ],
  "invariants": [
    "representative_member_id is included in member_ids.",
    "All members share the group's jurisdiction and are Active for the group's effective period.",
    "A taxable person is not a member of two tax groups at the same time.",
    "status = Registered implies approval_reference and group_trn are present.",
    "Member changes take effect from the first day of a tax period unless the rule pack states otherwise."
  ],
  "lifecycle": "VAT-SM-002"
}
```

#### 2.1.9 VatPeriod

```json
{
  "name": "VatPeriod",
  "kind": "entity",
  "description": "A tax period assigned to a registration, with its filing due date.",
  "identity": ["period_id"],
  "fields": [
    {"name": "period_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "registration_id", "type": "ref(VatRegistration)", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true},
    {"name": "frequency", "type": "enum(MONTHLY|QUARTERLY|ANNUAL)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "assignment_basis", "type": "string(200)", "required": false,
     "description": "Why the frequency and period were assigned, for example turnover above threshold."},
    {"name": "status", "type": "enum(Future|Open|ReturnPrepared|Filed|Closed)", "required": true},
    {"name": "return_id", "type": "ref(VatReturn)", "required": false}
  ],
  "invariants": [
    "period_start <= period_end.",
    "Periods of one registration never overlap and leave no gap in the registration's effective life.",
    "due_date > period_end.",
    "status = Filed implies return_id is present.",
    "frequency is consistent with the rule pack in force on period_end."
  ],
  "lifecycle": "period lifecycle Future, Open, ReturnPrepared, Filed, Closed; return transitions in VAT-SM-004"
}
```

#### 2.1.10 TaxDetermination

```json
{
  "name": "TaxDetermination",
  "kind": "aggregate_root",
  "description": "The dated, reproducible VAT treatment of one transaction.",
  "identity": ["determination_id"],
  "fields": [
    {"name": "determination_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true},
    {"name": "rule_pack_id", "type": "ref(VatRulePack)", "required": true},
    {"name": "taxable_person_id", "type": "ref(TaxablePerson)", "required": true},
    {"name": "registration_id", "type": "ref(VatRegistration)", "required": true},
    {"name": "source_module", "type": "enum(ACR|ACP|IMPORT|MANUAL)", "required": true, "immutable": true},
    {"name": "source_document_type", "type": "string(40)", "required": true},
    {"name": "source_document_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "source_document_number", "type": "string(40)", "required": false},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "tax_point_date", "type": "date", "required": true, "immutable": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "party_id", "type": "uuid", "required": true},
    {"name": "party_country", "type": "string(2)", "required": true},
    {"name": "party_trn", "type": "string(20)", "required": false},
    {"name": "party_is_registered", "type": "bool", "required": true},
    {"name": "place_of_supply_country", "type": "string(2)", "required": true},
    {"name": "supply_type", "type": "enum(GOODS|SERVICES|REAL_ESTATE|TRANSPORT|DIGITAL|FINANCIAL|EDUCATION|HEALTH)", "required": true},
    {"name": "customer_type", "type": "enum(B2B|B2C)", "required": true},
    {"name": "tax_inclusive", "type": "bool", "required": true},
    {"name": "net_total", "type": "money", "required": true},
    {"name": "tax_total", "type": "money", "required": true},
    {"name": "gross_total", "type": "money", "required": true},
    {"name": "recoverable_total", "type": "money", "required": true},
    {"name": "blocked_total", "type": "money", "required": true},
    {"name": "lines", "type": "array(TaxLine)", "required": true, "min_items": 1},
    {"name": "status", "type": "enum(Calculated|Confirmed|Posted|Superseded|Rejected)", "required": true},
    {"name": "supersedes_determination_id", "type": "ref(TaxDetermination)", "required": false},
    {"name": "superseded_by_determination_id", "type": "ref(TaxDetermination)", "required": false},
    {"name": "calculated_at", "type": "datetime", "required": true},
    {"name": "calculated_by", "type": "uuid", "required": false},
    {"name": "confirmed_by", "type": "uuid", "required": false},
    {"name": "posted_at", "type": "datetime", "required": false},
    {"name": "evidence_ids", "type": "array(uuid)", "required": false}
  ],
  "invariants": [
    "net_total.currency = tax_total.currency = gross_total.currency = currency.",
    "net_total.amount + tax_total.amount = gross_total.amount.",
    "tax_total.amount = SUM(lines.tax_amount.amount).",
    "recoverable_total.amount + blocked_total.amount = tax_total.amount.",
    "For one source document, at most one determination has a status in (Calculated, Confirmed, Posted).",
    "status = Posted implies posted_at is present and source_document_id refers to a posted document.",
    "A determination in Posted status is immutable; a correction creates a superseding determination."
  ],
  "lifecycle": "VAT-SM-003"
}
```

#### 2.1.11 TaxLine

```json
{
  "name": "TaxLine",
  "kind": "entity",
  "description": "One taxable line of a determination with its own base, category, rate, and recovery.",
  "identity": ["tax_line_id"],
  "fields": [
    {"name": "tax_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "determination_id", "type": "ref(TaxDetermination)", "required": true, "immutable": true},
    {"name": "line_number", "type": "int", "required": true},
    {"name": "description", "type": "string(300)", "required": false},
    {"name": "quantity", "type": "decimal(18,6)", "required": false},
    {"name": "unit_price", "type": "money", "required": false},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "discount_amount", "type": "money", "required": false},
    {"name": "tax_code_id", "type": "ref(TaxCode)", "required": true},
    {"name": "tax_category", "type": "enum(STANDARD|ZERO|EXEMPT|OUT_OF_SCOPE|REVERSE_CHARGE|IMPORT)", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "recoverable_amount", "type": "money", "required": true},
    {"name": "blocked_amount", "type": "money", "required": true},
    {"name": "reverse_charge", "type": "bool", "required": true},
    {"name": "tax_inclusive", "type": "bool", "required": true},
    {"name": "place_of_supply_country", "type": "string(2)", "required": true},
    {"name": "invoice_note", "type": "string(200)", "required": false},
    {"name": "dimensions", "type": "object", "required": false}
  ],
  "invariants": [
    "tax_line currency equals the determination currency.",
    "tax_amount = ROUND_HALF_UP(net_amount × rate, MINOR_UNITS(currency)) when tax_inclusive = false.",
    "recoverable_amount + blocked_amount = tax_amount.",
    "tax_amount = 0 when tax_category in (ZERO, EXEMPT, OUT_OF_SCOPE).",
    "A credit-note line carries negative net_amount and negative tax_amount.",
    "reverse_charge = true implies the line has both a self-assessed output component and an input component recorded on the determination."
  ],
  "lifecycle": "child of TaxDetermination; lifecycle follows VAT-SM-003"
}
```

#### 2.1.12 InputTaxAdjustment

```json
{
  "name": "InputTaxAdjustment",
  "kind": "aggregate_root",
  "description": "A proposed or applied correction to previously recovered input tax.",
  "identity": ["adjustment_id"],
  "fields": [
    {"name": "adjustment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true},
    {"name": "registration_id", "type": "ref(VatRegistration)", "required": true},
    {"name": "adjustment_type", "type": "enum(APPORTIONMENT_ANNUAL|CAPITAL_ASSET|BAD_DEBT|BLOCKED_CORRECTION|PRIOR_PERIOD_ERROR)", "required": true},
    {"name": "period_id", "type": "ref(VatPeriod)", "required": true},
    {"name": "source_determination_id", "type": "ref(TaxDetermination)", "required": false},
    {"name": "asset_reference", "type": "string(120)", "required": false},
    {"name": "basis_amount", "type": "money", "required": true,
     "description": "Input tax or consideration on which the adjustment is computed."},
    {"name": "previous_recovery_percent", "type": "decimal(5,2)", "required": false},
    {"name": "final_recovery_percent", "type": "decimal(5,2)", "required": false},
    {"name": "adjustment_amount", "type": "money", "required": true,
     "description": "Signed: positive increases recovery, negative repays input tax."},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "evidence_ids", "type": "array(uuid)", "required": false},
    {"name": "status", "type": "enum(Proposed|Approved|Applied|Reversed|Rejected)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "applied_return_id", "type": "ref(VatReturn)", "required": false}
  ],
  "invariants": [
    "adjustment_amount.currency = basis_amount.currency.",
    "status = Applied implies applied_return_id is present.",
    "status = Approved or Applied implies approved_by differs from the preparer.",
    "One adjustment of a given type applies once to a given period and source.",
    "abs(adjustment_amount) <= basis_amount."
  ],
  "lifecycle": "VAT-SM-006"
}
```

#### 2.1.13 GccSupply

```json
{
  "name": "GccSupply",
  "kind": "aggregate_root",
  "description": "An intra-GCC supply with its registration, movement, and framework-amendment evidence.",
  "identity": ["gcc_supply_id"],
  "fields": [
    {"name": "gcc_supply_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "determination_id", "type": "ref(TaxDetermination)", "required": true},
    {"name": "direction", "type": "enum(OUTBOUND|INBOUND)", "required": true},
    {"name": "supplier_registration_id", "type": "ref(VatRegistration)", "required": true},
    {"name": "customer_registration_id", "type": "ref(VatRegistration)", "required": false},
    {"name": "customer_country", "type": "string(2)", "required": true},
    {"name": "goods_or_services", "type": "enum(GOODS|SERVICES)", "required": true},
    {"name": "origin_country", "type": "string(2)", "required": true},
    {"name": "destination_country", "type": "string(2)", "required": true},
    {"name": "customs_document_reference", "type": "string(80)", "required": false},
    {"name": "movement_evidence", "type": "array(object)", "required": false},
    {"name": "supply_without_initial_transport", "type": "bool", "required": true},
    {"name": "later_movement_evidence", "type": "bool", "required": true},
    {"name": "customer_is_registered", "type": "bool", "required": true},
    {"name": "value", "type": "money", "required": true},
    {"name": "treatment", "type": "enum(ZERO_RATED_EXPORT|REVERSE_CHARGE|DESTINATION_VAT|OUT_OF_SCOPE|PENDING)", "required": true},
    {"name": "framework_amendment_applied", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|EvidencePending|Complete|Reported|Adjusted)", "required": true}
  ],
  "invariants": [
    "origin_country <> destination_country; both are GCC member states.",
    "goods_or_services = GOODS and destination_country <> origin_country implies at least one movement evidence item before status = Complete.",
    "customer_is_registered = false and value.amount > 10000.00 (in the rule pack's reporting currency) implies the non-registered-customer treatment is flagged for review.",
    "supply_without_initial_transport = true implies later_movement_evidence is recorded or status = EvidencePending.",
    "status = Reported implies the supply is included in a filed return version."
  ],
  "lifecycle": "evidence lifecycle Draft, EvidencePending, Complete, Reported, Adjusted"
}
```

#### 2.1.14 VatReturn

```json
{
  "name": "VatReturn",
  "kind": "aggregate_root",
  "description": "A periodic VAT return for one registration, with its boxes and net position.",
  "identity": ["return_id"],
  "fields": [
    {"name": "return_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "registration_id", "type": "ref(VatRegistration)", "required": true, "immutable": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true},
    {"name": "period_id", "type": "ref(VatPeriod)", "required": true, "immutable": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "version", "type": "int", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|UnderReview|Approved|Filed|Amended|Closed)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "box_totals", "type": "array(object)", "required": true,
     "description": "Box code, value amount, tax amount, and source count for each configured box."},
    {"name": "output_tax_total", "type": "money", "required": true},
    {"name": "input_tax_total", "type": "money", "required": true},
    {"name": "credit_brought_forward", "type": "money", "required": true},
    {"name": "net_position", "type": "money", "required": true,
     "description": "Positive = payable; negative = credit."},
    {"name": "refund_claimed", "type": "money", "required": true},
    {"name": "carry_forward", "type": "money", "required": true},
    {"name": "prepared_by", "type": "uuid", "required": false},
    {"name": "reviewed_by", "type": "uuid", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "filed_at", "type": "datetime", "required": false},
    {"name": "filing_reference", "type": "string(80)", "required": false},
    {"name": "amendment_reason", "type": "string(500)", "required": false},
    {"name": "supersedes_return_id", "type": "ref(VatReturn)", "required": false},
    {"name": "locked", "type": "bool", "required": true}
  ],
  "invariants": [
    "output_tax_total.amount - input_tax_total.amount - credit_brought_forward.amount = net_position.amount.",
    "net_position.amount >= 0 implies refund_claimed.amount = 0 and carry_forward.amount = 0.",
    "net_position.amount < 0 implies refund_claimed.amount + carry_forward.amount = abs(net_position.amount).",
    "SUM(box_totals.tax_amount) equals output_tax_total + input_tax_total for boxes of type TAX.",
    "status in (Filed, Amended, Closed) implies locked = true and filing_reference is present.",
    "At most one return per period has a status not in (Amended, Closed).",
    "version increases by one for each amendment of the same period."
  ],
  "lifecycle": "VAT-SM-004"
}
```

#### 2.1.15 VatReturnLine

```json
{
  "name": "VatReturnLine",
  "kind": "entity",
  "description": "One box line of a return with its aggregated value and drill-down source.",
  "identity": ["return_line_id"],
  "fields": [
    {"name": "return_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "return_id", "type": "ref(VatReturn)", "required": true, "immutable": true},
    {"name": "box_code", "type": "string(20)", "required": true},
    {"name": "box_label", "type": "string(160)", "required": true},
    {"name": "amount_type", "type": "enum(VALUE|TAX|COUNT)", "required": true},
    {"name": "amount", "type": "decimal(18,2)", "required": true,
     "description": "Signed aggregate in return currency; negative for credit notes."},
    {"name": "source_count", "type": "int", "required": true},
    {"name": "drill_down_ref", "type": "string(200)", "required": false,
     "description": "Business reference used to reproduce the box from determinations."},
    {"name": "adjustment_flag", "type": "bool", "required": true},
    {"name": "notes", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "One line per box_code per return version.",
    "amount_type is fixed by the box definition in the rule pack.",
    "SUM(amount) for TAX boxes equals the return's output and input totals according to box sign.",
    "source_count = 0 implies amount = 0."
  ],
  "lifecycle": "child of VatReturn; lifecycle follows VAT-SM-004"
}
```

#### 2.1.16 VatReconciliation

```json
{
  "name": "VatReconciliation",
  "kind": "aggregate_root",
  "description": "A period reconciliation between VAT records, the ledger, and e-invoicing.",
  "identity": ["reconciliation_id"],
  "fields": [
    {"name": "reconciliation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "jurisdiction_id", "type": "ref(TaxJurisdiction)", "required": true},
    {"name": "registration_id", "type": "ref(VatRegistration)", "required": true},
    {"name": "period_id", "type": "ref(VatPeriod)", "required": true},
    {"name": "reconciliation_type", "type": "enum(GL_CONTROL|RETURN_TO_SOURCE|EINVOICE|REGISTER_TO_RETURN)", "required": true},
    {"name": "gl_amount", "type": "money", "required": false},
    {"name": "vat_amount", "type": "money", "required": false},
    {"name": "source_amount", "type": "money", "required": false},
    {"name": "difference", "type": "money", "required": true},
    {"name": "tolerance", "type": "money", "required": true},
    {"name": "break_count", "type": "int", "required": true},
    {"name": "exceptions", "type": "array(object)", "required": false,
     "description": "Each break with amount, age, owner, explanation, and resolution."},
    {"name": "status", "type": "enum(NotStarted|InProgress|Reconciled|SignedOff|Reopened)", "required": true},
    {"name": "prepared_by", "type": "uuid", "required": false},
    {"name": "signed_off_by", "type": "uuid", "required": false},
    {"name": "signed_off_at", "type": "datetime", "required": false},
    {"name": "evidence_ids", "type": "array(uuid)", "required": false}
  ],
  "invariants": [
    "difference.amount = compared amount on the left minus compared amount on the right, per reconciliation_type.",
    "status = SignedOff implies break_count = 0 or every exception has an approved explanation.",
    "SignedOff by the same actor who prepared is prohibited where separation is configured.",
    "Reopening a signed-off reconciliation records a reason and preserves the previous sign-off."
  ],
  "lifecycle": "VAT-SM-005"
}
```

#### 2.1.17 TaxAuthorityFiling

```json
{
  "name": "TaxAuthorityFiling",
  "kind": "aggregate_root",
  "description": "The submission of one return version to a tax authority and its evidence.",
  "identity": ["filing_id"],
  "fields": [
    {"name": "filing_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "return_id", "type": "ref(VatReturn)", "required": true, "immutable": true},
    {"name": "registration_id", "type": "ref(VatRegistration)", "required": true},
    {"name": "channel", "type": "enum(PORTAL|EXPORT|MANUAL)", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "submitted_by", "type": "uuid", "required": false},
    {"name": "acknowledgement_reference", "type": "string(80)", "required": false},
    {"name": "acknowledgement_evidence_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Prepared|Submitted|Accepted|Rejected|AcceptedWithErrors)", "required": true},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "payment_reference", "type": "string(80)", "required": false},
    {"name": "payment_date", "type": "date", "required": false},
    {"name": "amount_paid", "type": "money", "required": false},
    {"name": "penalty_amount", "type": "money", "required": false},
    {"name": "penalty_reason", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "At most one Accepted filing per return version.",
    "status in (Accepted, AcceptedWithErrors) implies acknowledgement_reference and submitted_at are present.",
    "amount_paid.currency = return currency and amount_paid.amount >= 0.",
    "A rejected filing does not change the return's status; the return remains Approved for correction or resubmission."
  ],
  "lifecycle": "filing lifecycle Prepared, Submitted, Accepted, Rejected, AcceptedWithErrors"
}
```

#### 2.1.18 EInvoicingHandoff

```json
{
  "name": "EInvoicingHandoff",
  "kind": "entity",
  "description": "The handoff of a determination's invoice data to a UAE or Saudi e-invoicing capability.",
  "identity": ["handoff_id"],
  "fields": [
    {"name": "handoff_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "determination_id", "type": "ref(TaxDetermination)", "required": true},
    {"name": "source_document_id", "type": "uuid", "required": true},
    {"name": "target", "type": "enum(UEI|ZAT|NONE)", "required": true},
    {"name": "payload_hash", "type": "string(128)", "required": true},
    {"name": "handed_off_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(Pending|Sent|Accepted|Rejected|Cleared|Reported|NotRequired)", "required": true},
    {"name": "external_reference", "type": "string(120)", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "retry_count", "type": "int", "required": true},
    {"name": "last_attempt_at", "type": "datetime", "required": false},
    {"name": "evidence_ids", "type": "array(uuid)", "required": false}
  ],
  "invariants": [
    "target = NONE implies status = NotRequired.",
    "status in (Accepted, Cleared, Reported) implies external_reference is present.",
    "payload_hash matches the determination content at handoff time; a changed determination requires a new handoff.",
    "At most one active handoff per source document and target."
  ],
  "lifecycle": "handoff lifecycle Pending, Sent, Accepted, Rejected, Cleared, Reported, NotRequired"
}
```

#### 2.1.19 TaxOverride

```json
{
  "name": "TaxOverride",
  "kind": "aggregate_root",
  "description": "A controlled, approved departure from the calculated VAT treatment.",
  "identity": ["override_id"],
  "fields": [
    {"name": "override_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "determination_id", "type": "ref(TaxDetermination)", "required": false},
    {"name": "source_document_id", "type": "uuid", "required": true},
    {"name": "override_type", "type": "enum(CATEGORY|RATE|PLACE_OF_SUPPLY|RECOVERABILITY|INCLUSIVE_FLAG)", "required": true},
    {"name": "original_value", "type": "string(120)", "required": true},
    {"name": "override_value", "type": "string(120)", "required": true},
    {"name": "reason_code", "type": "enum(LEGAL_INTERPRETATION|CUSTOMER_EVIDENCE|AUTHORITY_RULING|SYSTEM_CORRECTION|OTHER)", "required": true},
    {"name": "justification", "type": "string(500)", "required": true},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(Requested|Approved|Rejected|Applied|Expired)", "required": true},
    {"name": "expiry_date", "type": "date", "required": true}
  ],
  "invariants": [
    "approved_by <> requested_by.",
    "status = Applied implies approved_by and approved_at are present and the determination carries the override.",
    "expiry_date is not later than the end of the tax period following the period of the override.",
    "An override never changes a Posted determination; it creates a superseding determination."
  ],
  "lifecycle": "override lifecycle Requested, Approved, Rejected, Applied, Expired"
}
```

### 2.2 External Entity Views

Each view is a local, minimal definition of data owned by another capability. This module reads the
view and stores only what it needs; it never writes the owner's data. Freshness and fallback are
stated for acceptance without the owner present.

#### 2.2.1 LegalEntityView

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master data (external to this module)",
  "purpose": "Identify the reporting entity and its functional currency.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "fiscal_calendar_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read at determination and return preparation; the determination stores the entity identifiers.",
  "fallback": "If unavailable, determination is blocked for the entity; existing determinations and returns remain readable."
}
```

#### 2.2.2 LedgerView

```json
{
  "name": "LedgerView",
  "owner": "General ledger capability (external to this module)",
  "purpose": "Identify the ledger that holds the VAT control accounts and its functional currency.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "chart_of_accounts_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read at reconciliation and when a determination names a ledger.",
  "fallback": "Without a ledger view, reconciliation is prepared from a supplied balance extract and marked `UNVERIFIED`."
}
```

#### 2.2.3 AccountingPeriodView

```json
{
  "name": "AccountingPeriodView",
  "owner": "General ledger capability",
  "purpose": "Know whether the period for a determination or return adjustment is open.",
  "fields": [
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "fiscal_year", "type": "int", "required": true},
    {"name": "period_number", "type": "int", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Future|Open|SoftClosed|Closed|PermanentlyClosed)", "required": true}
  ],
  "freshness": "Read before a return amendment is approved and before a prior-period adjustment is applied.",
  "fallback": "If unavailable, amendments are blocked; preparation and filing of current periods continue."
}
```

#### 2.2.4 AccountPurposeView

```json
{
  "name": "AccountPurposeView",
  "owner": "General ledger chart configuration",
  "purpose": "Map VAT posting purposes to accounts for the posting instruction returned to ACR and ACP.",
  "fields": [
    {"name": "purpose", "type": "string(40)", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "account_type", "type": "enum(ASSET|LIABILITY|EQUITY|REVENUE|EXPENSE)", "required": true},
    {"name": "active", "type": "bool", "required": true}
  ],
  "freshness": "Read when a determination is confirmed and when a return reconciles to the ledger.",
  "fallback": "Without a mapping, the determination still calculates but is returned with `posting_ready = false`."
}
```

#### 2.2.5 BusinessPartnerView

```json
{
  "name": "BusinessPartnerView",
  "owner": "Business partner master data",
  "purpose": "Determine the customer or supplier country, registration status, and TRN.",
  "fields": [
    {"name": "partner_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "tax_registrations", "type": "array(object)", "required": false,
     "description": "Jurisdiction, TRN, registration type, and effective dates."},
    {"name": "vat_registered", "type": "bool", "required": true},
    {"name": "tax_group_id", "type": "uuid", "required": false},
    {"name": "default_currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read at determination; the determination snapshots country, TRN, and registration status.",
  "fallback": "If unavailable, the determination may proceed only with manually evidenced registration data and is flagged `REVIEW_REQUIRED`."
}
```

#### 2.2.6 ArInvoiceView

```json
{
  "name": "ArInvoiceView",
  "owner": "Accounts receivable capability",
  "purpose": "Receive the sales document facts needed for tax determination and return aggregation.",
  "fields": [
    {"name": "invoice_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "document_type", "type": "enum(INVOICE|CREDIT_NOTE|DEBIT_NOTE|ADVANCE)", "required": true},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "lines", "type": "array(object)", "required": true,
     "description": "Line id, description, quantity, unit price, net amount, discount, tax code."},
    {"name": "tax_inclusive", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Reversed|Cancelled)", "required": true}
  ],
  "freshness": "Read at determination; posted status is confirmed by the ACR invoice-posted event.",
  "fallback": "Without ACR, the same facts arrive through the imported transaction extract (EXT-VAT-EXT-01)."
}
```

#### 2.2.7 ApInvoiceView

```json
{
  "name": "ApInvoiceView",
  "owner": "Accounts payable capability",
  "purpose": "Receive the purchase document facts needed for tax determination and input recovery.",
  "fields": [
    {"name": "invoice_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "document_type", "type": "enum(INVOICE|CREDIT_NOTE|DEBIT_NOTE|IMPORT|ADVANCE)", "required": true},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "lines", "type": "array(object)", "required": true},
    {"name": "customs_value", "type": "money", "required": false},
    {"name": "customs_duty", "type": "money", "required": false},
    {"name": "import_evidence", "type": "array(object)", "required": false},
    {"name": "tax_inclusive", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Reversed|Cancelled)", "required": true}
  ],
  "freshness": "Read at determination; posted status is confirmed by the ACP invoice-posted event.",
  "fallback": "Without ACP, purchase facts arrive through the imported transaction extract (EXT-VAT-EXT-01)."
}
```

#### 2.2.8 ExchangeRateView

```json
{
  "name": "ExchangeRateView",
  "owner": "Currency capability",
  "purpose": "Convert a foreign-currency taxable amount into the return or functional currency.",
  "fields": [
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "decimal(20,12)", "required": true},
    {"name": "status", "type": "enum(Published|Provisional|Withdrawn)", "required": true}
  ],
  "freshness": "Read at determination and at return preparation; the applied rate is snapshotted.",
  "fallback": "Without a rate view, the actor may enter an evidenced rate flagged `MANUAL_RATE` for review."
}
```

#### 2.2.9 EInvoiceStatusView

```json
{
  "name": "EInvoiceStatusView",
  "owner": "UAE or Saudi e-invoicing capability",
  "purpose": "Track whether an invoice reached the e-invoicing platform and its clearance status.",
  "fields": [
    {"name": "source_document_id", "type": "uuid", "required": true},
    {"name": "target", "type": "enum(UEI|ZAT)", "required": true},
    {"name": "status", "type": "enum(Pending|Accepted|Rejected|Cleared|Reported)", "required": true},
    {"name": "external_reference", "type": "string(120)", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "status_at", "type": "datetime", "required": true}
  ],
  "freshness": "Read at reconciliation and on demand; status changes also arrive as events.",
  "fallback": "Without e-invoicing, handoff records remain `NotRequired` and local invoice-content validation still runs."
}
```

#### 2.2.10 ApprovalPolicyView

```json
{
  "name": "ApprovalPolicyView",
  "owner": "Governance configuration",
  "purpose": "Determine the approval steps and thresholds for rule packs, returns, amendments, and overrides.",
  "fields": [
    {"name": "policy_id", "type": "uuid", "required": true},
    {"name": "object_type", "type": "enum(RULE_PACK|RETURN|AMENDMENT|OVERRIDE|REFUND)", "required": true},
    {"name": "threshold_min", "type": "money", "required": false},
    {"name": "threshold_max", "type": "money", "required": false},
    {"name": "steps", "type": "array(object)", "required": true,
     "description": "Ordered roles, required decision, and dual-control flag."},
    {"name": "delegation_allowed", "type": "bool", "required": true}
  ],
  "freshness": "Read when an approval is requested; the applied policy is snapshotted.",
  "fallback": "Without the policy view, the module applies its configured default policy and flags the approval `DEFAULT_POLICY`."
}
```

#### 2.2.11 TaxAuthorityPortalView

```json
{
  "name": "TaxAuthorityPortalView",
  "owner": "Tax authority (external)",
  "purpose": "Record the authority's acknowledgement, rejection, assessment, and payment reference.",
  "fields": [
    {"name": "channel", "type": "enum(PORTAL|EXPORT|MANUAL)", "required": true},
    {"name": "acknowledgement_reference", "type": "string(80)", "required": false},
    {"name": "status", "type": "enum(Submitted|Accepted|Rejected|AcceptedWithErrors)", "required": true},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "payment_reference", "type": "string(80)", "required": false},
    {"name": "received_at", "type": "datetime", "required": false}
  ],
  "freshness": "Read immediately after submission and retained as filing evidence.",
  "fallback": "Without portal connectivity, the actor exports the return, files manually, and records the acknowledgement reference."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Business rule |
|---|---|---|
| TaxJurisdiction → VatRulePack | one to many | A jurisdiction has a sequence of rule packs; at most one is Effective on a date. |
| VatRulePack → VatRate | one to many | Every pack carries its own rate schedule; a rate is never shared across packs. |
| TaxJurisdiction → TaxCode | one to many | A tax code belongs to exactly one jurisdiction and points to a rate in that jurisdiction's pack. |
| PlaceOfSupplyRule → TaxCode | one to many | A tax code names the rule that selects its place of supply. |
| TaxablePerson → VatRegistration | one to many | A person may be registered in more than one jurisdiction, but only once per jurisdiction at a time. |
| TaxablePerson → TaxGroup | many to one | A person is a member of at most one group; the group has one representative member. |
| TaxGroup → VatRegistration | one to one | The group holds one group registration used by all members for group supplies. |
| VatRegistration → VatPeriod | one to many | Periods are generated from the registration's frequency and effective dates. |
| VatPeriod → VatReturn | one to one | One current return version per period; amendments create new versions. |
| TaxDetermination → TaxLine | one to many | A determination has at least one line; totals are the sum of lines. |
| TaxDetermination → TaxCode | many to one | Each line snapshots the tax code, category, and rate applied. |
| TaxDetermination → GccSupply | one to one | An intra-GCC determination has one supply record carrying movement evidence. |
| VatReturn → VatReturnLine | one to many | Each configured box has one line per return version. |
| VatReturn → InputTaxAdjustment | one to many | Approved adjustments are applied to exactly one return version. |
| VatReturn → TaxAuthorityFiling | one to many | A return version may be submitted more than once; at most one filing is Accepted. |
| VatReturn → VatReconciliation | one to many | A return is reconciled to the ledger, to its source determinations, and to e-invoices. |
| TaxDetermination → EInvoicingHandoff | one to many | A determination may be handed off to one e-invoicing target; a changed determination needs a new handoff. |
| TaxDetermination → TaxOverride | one to many | An override applies to one determination and never edits a posted one. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 VAT-SM-001 — VatRulePack lifecycle

| State | Meaning |
|---|---|
| Draft | Being authored; has no effect on determination. |
| Submitted | Complete and awaiting approval; still has no effect. |
| Approved | Authorized but not yet effective; may be scheduled. |
| Effective | Applies to transactions whose tax point falls in its effective range. |
| Superseded | Replaced by a later pack; retained as evidence. |
| Withdrawn | Cancelled before use; never applied. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit for approval | Rates, thresholds, return rules, invoice rules, and recovery rules complete | Submitted | Validation evidence stored; author recorded |
| Submitted | Return for correction | Reason recorded | Draft | None |
| Submitted | Approve | Approver differs from author; source reference and review date present | Approved | Approval evidence stored |
| Approved | Activate | Effective-from date reached; no overlapping Effective pack | Effective | Predecessor becomes Superseded; `evt.vat.rule_pack.activated` published |
| Draft, Submitted, Approved | Withdraw | No determination references the pack | Withdrawn | Reason stored; pack excluded from selection |
| Effective | Successor activated | Successor approved and effective | Superseded | `effective_to` set to the day before the successor's start |

Terminal states are `Withdrawn` and `Superseded`.

#### 2.4.2 VAT-SM-002 — Registration and tax-group lifecycle

| State | Meaning |
|---|---|
| Draft | Registration data captured but not applied. |
| Applied | Application submitted to the authority. |
| Registered | Active registration; determinations may use it. |
| Suspended | Authority suspension; new determinations are blocked. |
| Deregistered | Registration ended; final return and records retained. |
| Rejected | Application refused; no registration exists. |
| Withdrawn | Draft abandoned before application; no registration exists. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit application | TRN or application reference present; evidence attached | Applied | Application date recorded |
| Applied | Register | Certificate reference recorded | Registered | `evt.vat.registration.status_changed` published |
| Applied | Reject | Authority reason recorded | Rejected | Reason stored |
| Registered | Suspend | Authority notice recorded | Suspended | New determinations blocked; period obligations continue |
| Suspended | Reinstate | Authority notice recorded | Registered | Determinations resume |
| Registered, Suspended | Deregister | Final period identified; final return obligation recorded | Deregistered | `effective_to` set; final return required |
| Draft | Withdraw | No application submitted | Withdrawn | Reason stored |

Terminal states are `Rejected`, `Withdrawn`, and `Deregistered`. For a tax group the same states
apply at group level; member join and leave are effective-dated changes recorded on the group and do
not create a new group registration.

#### 2.4.3 VAT-SM-003 — TaxDetermination lifecycle

| State | Meaning |
|---|---|
| Calculated | Tax computed from the rule pack but not yet confirmed for posting. |
| Confirmed | Reviewed or automatically accepted; the posting instruction may be used by ACR or ACP. |
| Posted | The source document is posted; the determination is locked for return aggregation. |
| Superseded | Replaced by a corrected determination; excluded from future aggregation. |
| Rejected | The determination failed validation or was refused; no posting instruction is issued. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Calculate | Registration active; rule pack effective; place of supply resolved | Calculated | Snapshot stored; calculation evidence stored |
| Calculated | Confirm | No unresolved exception, or override approved | Confirmed | Posting instruction returned; `evt.vat.determination.completed` published |
| Calculated, Confirmed | Reject | Validation error or reviewer refusal | Rejected | Reason stored; caller notified |
| Confirmed | Mark posted | Source document posted event received and tax matches | Posted | Aggregation eligibility set; `posted_at` stored |
| Calculated, Confirmed, Posted | Supersede | Correction approved | Superseded | Superseding determination linked; `superseded_by_determination_id` set |
| Posted | Correct after filing | Amendment or credit note approved | Superseded | Return impact routed to §3.9 amendment |

A Posted determination is never edited. A correction is a new determination that supersedes it.

#### 2.4.4 VAT-SM-004 — VatReturn lifecycle

| State | Meaning |
|---|---|
| Draft | Period opened; boxes may be recalculated. |
| Calculated | Boxes aggregated from Posted determinations and approved adjustments. |
| UnderReview | Submitted to a reviewer; recalculation is restricted. |
| Approved | Authorized for filing; no further calculation changes. |
| Filed | Submitted to the authority with evidence. |
| Amended | A later version replaces a filed version. |
| Closed | The period is closed after filing, payment, and reconciliation. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Calculate | Period end reached; all source determinations processed | Calculated | Box lines stored; exceptions listed |
| Calculated | Submit for review | No unresolved blocking exception | UnderReview | Reviewer assigned |
| UnderReview | Return for correction | Reason recorded | Draft | Recalculation permitted |
| UnderReview | Approve | Approver differs from preparer; dual control satisfied | Approved | Approval evidence stored |
| Approved | File | Filing evidence recorded; period open in the ledger | Filed | `evt.vat.return.filed` published; return locked |
| Filed | Amend | Amendment reason and authority for correction present | Amended | New version created; previous version retained |
| Filed, Amended | Close | Payment or credit position recorded; reconciliation signed off | Closed | Period status set to Closed |

Terminal state is `Closed`. An amendment creates a new return version and never edits the filed one.

#### 2.4.5 VAT-SM-005 — VatReconciliation lifecycle

| State | Meaning |
|---|---|
| NotStarted | Period reconciliation not begun. |
| InProgress | Balances loaded; breaks being investigated. |
| Reconciled | All breaks explained within tolerance. |
| SignedOff | Controller-approved reconciliation evidence. |
| Reopened | Signed-off reconciliation reopened for a new break. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| NotStarted | Start | Period has a calculated return | InProgress | Balances snapshot stored |
| InProgress | Complete | Every break has an explanation and owner | Reconciled | Break count recorded |
| Reconciled | Sign off | Signer differs from preparer and break count is zero or approved | SignedOff | Evidence locked |
| SignedOff | Reopen | Reason recorded | Reopened | Prior sign-off retained in history |
| Reopened | Start | Reason accepted | InProgress | New snapshot created |

#### 2.4.6 VAT-SM-006 — InputTaxAdjustment lifecycle

| State | Meaning |
|---|---|
| Proposed | Adjustment computed but not approved. |
| Approved | Authorized for application to a return. |
| Applied | Included in a filed return version. |
| Reversed | Reversed by a later approved adjustment. |
| Rejected | Refused; no effect. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Propose | Basis, period, and evidence present | Proposed | Computation stored |
| Proposed | Approve | Approver differs from preparer | Approved | Approval evidence stored |
| Proposed | Reject | Reason recorded | Rejected | No effect |
| Approved | Apply | Return version approved for filing | Applied | Return line updated |
| Applied | Reverse | Later adjustment approved | Reversed | Reversal linked; net effect reported |

### 2.5 Key Invariants

These invariants hold after every committed business transaction. They are checked at entry, at
confirmation, or continuously as stated.

1. **One effective rule pack.** For a jurisdiction and date, exactly one rule pack is Effective.
   Checked continuously.
2. **Determination arithmetic.** `net_total + tax_total = gross_total` and
   `tax_total = SUM(lines.tax_amount)`. Checked at calculation.
3. **Recovery split.** `recoverable_total + blocked_total = tax_total` for every determination and
   every line. Checked at calculation.
4. **Registration validity.** A determination uses a registration that is Registered on the tax point
   date. Checked at calculation.
5. **Single active determination.** One source document has at most one determination not in
   `Superseded` or `Rejected`. Checked at confirmation.
6. **Posted immutability.** A Posted determination, a Filed return, and a SignedOff reconciliation are
   never edited. Checked continuously.
7. **Return equation.** `output_tax_total - input_tax_total - credit_brought_forward = net_position`.
   Checked at calculation and approval.
8. **Box completeness.** `SUM(return lines of type TAX) = output_tax_total + input_tax_total` with the
   configured sign convention; every box with a non-zero amount has a drill-down reference. Checked
   at calculation.
9. **Group single filing.** Group supplies are reported once, by the representative member; member
   returns do not also report group supplies. Checked at return calculation.
10. **Credit-note ceiling.** The cumulative credit notes against an invoice never exceed the original
    invoice's net, tax, and gross amounts. Checked at determination.
11. **Adjustment once.** One adjustment of a given type applies once to a given period and source.
    Checked at application.
12. **Reconciliation evidence.** A reconciliation is SignedOff only when every break is resolved or
    has an approved explanation. Checked at sign-off.
13. **Approval separation.** The author of a rule pack, the preparer of a return, and the requester of
    an override cannot be the approver of the same object. Checked at approval.
14. **No invented jurisdiction.** A `NOT_IMPLEMENTED` jurisdiction never produces a determination,
    a return, or a tax amount. Checked at calculation.
15. **Currency consistency.** All amounts in one determination, one return, and one reconciliation
    share a currency; cross-currency comparison uses a stated conversion. Checked continuously.
16. **Cross-border evidence.** A zero-rated intra-GCC goods supply is Complete only with movement
    evidence; otherwise the treatment is downgraded or held. Checked at confirmation.
17. **Effective dating.** No rate, threshold, or rule is applied outside its effective range; a gap is
    an error, not a fallback. Checked at calculation.
18. **Event idempotency.** Replaying a determination request or an event never creates a second
    business effect. Checked continuously.

---

## 3. Functional Requirements

Requirements are grouped by capability. Every requirement has one business decision, a priority, its
actors, a testable statement, and acceptance criteria with at least one positive and one failure path.
Calculations cite the rules and calculations defined in §4 and the algorithms in §5.

### 3.1 Jurisdictions and Effective-Dated Rule Packs

#### VAT-FR-001 — Maintain jurisdictions and implementation status

- **Priority:** Must
- **Actors:** VAT Manager, Master Data Steward
- **Statement:** The module shall maintain one record per GCC jurisdiction with its country code,
  currency, minor units, tax authority, filing channel, VAT implementation status, and baseline date,
  and shall treat the United Arab Emirates, Saudi Arabia, Bahrain, and Oman as implemented and Qatar
  and Kuwait as `NOT_IMPLEMENTED` in the 2026 baseline.
- **Preconditions:** The actor holds the jurisdiction maintenance capability.
- **Trigger:** New jurisdiction, change of implementation status, or annual baseline review.
- **Inputs:** Country code, currency, minor units, authority name, filing channel, status, baseline
  date, source reference.
- **Outcome:** A `TaxJurisdiction` record exists with a unique country code and an auditable status.
- **Rules:** VAT-BR-001, VAT-BR-002
- **Acceptance criteria:**
  1. Given the 2026 baseline, when jurisdictions are loaded, then AE, SA, BH, and OM are
     `IMPLEMENTED` and QA and KW are `NOT_IMPLEMENTED`, each with its currency and minor units.
  2. Given a request to add a second record for country AE, when the record is saved, then the module
     rejects it with `VAT-E-001` as a duplicate and preserves the existing record.
  3. Given a `NOT_IMPLEMENTED` jurisdiction, when an actor attempts to attach an active rule pack,
     then the module rejects the change with `VAT-E-002`.

#### VAT-FR-002 — Author an effective-dated rule pack

- **Priority:** Must
- **Actors:** VAT Accountant, VAT Manager
- **Statement:** The module shall record a rule pack for one jurisdiction with its version, effective
  from-date, optional to-date, rate schedule, registration thresholds, return-period rules, invoice
  content rules, recovery rules, rounding rules, e-invoicing link, source reference, and review date,
  and shall keep it in `Draft` until approved.
- **Preconditions:** The jurisdiction exists and is `IMPLEMENTED`.
- **Trigger:** A rate change, threshold change, new country activation, or annual review.
- **Inputs:** Rule pack header, rate lines, threshold amounts and basis, return calendar rules,
  invoice content list, recovery parameters, rounding parameters, legal source.
- **Outcome:** A `VatRulePack` in `Draft` with at least one `VatRate`, complete threshold and return
  rules, and no effect on determination.
- **Rules:** VAT-BR-003, VAT-BR-004, VAT-CALC-013
- **Acceptance criteria:**
  1. Given a UAE pack effective 2027-01-01 with a 5% standard rate and AED thresholds, when it is
     saved, then it exists in `Draft`, is selectable for preview, and is not used by determination.
  2. Given a pack whose effective-to date is before its effective-from date, when it is saved, then
     the module rejects it with `VAT-E-003`.
  3. Given a pack with no rate line for the standard category, when submission is attempted, then the
     module rejects it with `VAT-E-018` and the pack remains `Draft`.

#### VAT-FR-003 — Approve, activate, and supersede a rule pack

- **Priority:** Must
- **Actors:** VAT Manager, Finance Controller
- **Statement:** The module shall require an approver different from the author before a rule pack
  becomes `Approved`, shall activate it only from its effective-from date, and shall supersede the
  previous pack on the day before the new pack starts, without changing any prior determination or
  filed return.
- **Preconditions:** The pack is `Submitted` and complete.
- **Trigger:** Approval decision or scheduled activation date.
- **Inputs:** Approval decision, approver, effective date, change summary.
- **Outcome:** The pack becomes `Approved` then `Effective`; the predecessor is `Superseded`; an
  activation event is published.
- **Rules:** VAT-BR-005, VAT-BR-006
- **Interfaces:** `evt.vat.rule_pack.activated` is published on activation.
- **Acceptance criteria:**
  1. Given a submitted pack and a different authorized approver, when approved and the effective date
     arrives, then the pack is `Effective`, the predecessor is `Superseded`, and prior determinations
     are unchanged.
  2. Given the author attempts to approve their own pack, when approval is submitted, then the module
     rejects it with `VAT-E-005`.
  3. Given two packs for one jurisdiction with overlapping effective dates, when the second is
     activated, then the module rejects it with `VAT-E-004` and keeps the first effective.

#### VAT-FR-004 — Resolve the applicable rule for a transaction

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall select the rule pack, rate, tax code, and place-of-supply rule that
  are effective on the transaction's tax point date, using a deterministic precedence, and shall
  reject the determination when no single rule applies.
- **Preconditions:** Jurisdiction and tax point date are known.
- **Trigger:** Tax determination request.
- **Inputs:** Jurisdiction, tax point date, supply type, customer type, tax code, party facts.
- **Outcome:** A resolved rule set recorded on the determination, with the pack version and rule
  identifiers.
- **Rules:** VAT-BR-001, VAT-BR-007, VAT-BR-008
- **Interfaces:** `EXT-VAT-ACR-01`, `EXT-VAT-ACP-01`
- **Acceptance criteria:**
  1. Given a tax point of 2026-11-15 and a UAE pack effective 2026-01-01, when determination runs,
     then the 2026 pack and its 5% rate are applied and recorded.
  2. Given a tax point on a date where two place-of-supply rules have equal priority, when
     determination runs, then the module rejects it with `VAT-E-014` rather than choosing one.
  3. Given a tax point before the first effective pack for an implemented jurisdiction, when
     determination runs, then the module rejects it with `VAT-E-003`.

### 3.2 Taxable Persons, Registrations, and Tax Groups

#### VAT-FR-005 — Maintain taxable persons and registrations

- **Priority:** Must
- **Actors:** Master Data Steward, VAT Manager
- **Statement:** The module shall record each taxable person and each VAT registration with its
  jurisdiction, TRN, registration type, status, effective dates, certificate reference, and evidence,
  and shall prevent a determination from using a registration that is not `Registered` on the tax
  point date.
- **Preconditions:** The legal entity exists and the jurisdiction is `IMPLEMENTED`.
- **Trigger:** Registration application, certificate receipt, status change, or deregistration.
- **Inputs:** Legal entity, person type, jurisdiction, TRN, type, application date, certificate,
  effective dates, representative.
- **Outcome:** A `TaxablePerson` and `VatRegistration` in the correct lifecycle state.
- **Rules:** VAT-BR-009, VAT-BR-010, VAT-BR-011
- **Acceptance criteria:**
  1. Given a UAE legal entity with a valid TRN and certificate, when the registration is recorded,
     then it is `Registered` from the effective date and can be used by determination.
  2. Given a registration with a TRN that fails the UAE pattern, when saved, then the module rejects
     it with `VAT-E-009`.
  3. Given a `Suspended` registration, when a determination requests it, then the module rejects the
     request with `VAT-E-008`.

#### VAT-FR-006 — Monitor registration thresholds

- **Priority:** Must
- **Actors:** VAT Accountant, VAT Manager, Master Data Steward
- **Statement:** The module shall calculate rolling-period taxable supplies and imports per legal
  entity and jurisdiction on the measurement basis configured in the rule pack, compare them with the
  mandatory and voluntary thresholds, and raise a dated registration obligation when a threshold is
  crossed or expected to be crossed within the configured look-forward window.
- **Preconditions:** Jurisdiction thresholds are configured; transaction data is available for the
  measurement period.
- **Trigger:** Period close, threshold query, or a transaction that changes the rolling total.
- **Inputs:** Posted/imported transaction values, measurement window, threshold values and currency,
  look-forward days, application window.
- **Outcome:** A threshold assessment with the measured value, the threshold, the crossing date, the
  required action, and the due date for application.
- **Rules:** VAT-BR-012, VAT-BR-013, VAT-CALC-013
- **Acceptance criteria:**
  1. Given UAE taxable supplies of AED 380,000.00 in the rolling 12 months against a mandatory
     threshold of AED 375,000.00, when the assessment runs, then it reports a mandatory registration
     obligation with AED 5,000.00 excess and an application due date 30 days after the crossing date.
  2. Given AED 200,000.00 against the mandatory threshold and AED 187,500.00 voluntary threshold,
     when the assessment runs, then it reports voluntary eligibility and no mandatory obligation.
  3. Given a non-resident making a taxable supply with no other person liable, when the assessment
     runs, then it reports a mandatory registration obligation even when the value is below the
     threshold, with reason `NON_RESIDENT`.

#### VAT-FR-007 — Manage tax groups

- **Priority:** Should
- **Actors:** VAT Manager, Master Data Steward
- **Statement:** The module shall record a tax group with one representative member, its members, its
  group TRN, effective dates, and authority approval, shall report group supplies only through the
  representative member's group return, and shall exclude qualifying intra-group supplies from group
  output tax where the rule pack treats them as out of scope.
- **Preconditions:** The jurisdiction's rule pack enables tax groups.
- **Trigger:** Group registration, member join, member leave, or group deregistration.
- **Inputs:** Group TRN, representative, members, effective dates, approval reference, intra-group
  treatment.
- **Outcome:** A `TaxGroup` in `Registered` status with effective-dated membership, and group
  determinations that carry the group registration.
- **Rules:** VAT-BR-014, VAT-BR-015
- **Acceptance criteria:**
  1. Given a registered two-member group, when member A invoices member B AED 10,000.00, then the
     supply is out of scope for group output tax and is reported as an intra-group supply with zero
     tax.
  2. Given a person already in a group, when another group adds the same person, then the module
     rejects the change with `VAT-E-011`.
  3. Given a group with no representative member in its member list, when registered, then the module
     rejects it with `VAT-E-011`.

#### VAT-FR-008 — Register and report non-resident taxable persons

- **Priority:** Must
- **Actors:** VAT Manager, Master Data Steward
- **Statement:** The module shall identify a taxable person as non-resident when it has no place of
  residence or fixed establishment in the jurisdiction, shall apply the jurisdiction's non-resident
  registration rule, and shall record the tax representative or fiscal representative where the rule
  pack requires one.
- **Preconditions:** Party establishment facts are available.
- **Trigger:** Determination for a non-resident supplier or customer, registration review.
- **Inputs:** Country of establishment, fixed-establishment flag, registration status, representative
  details, transaction values.
- **Outcome:** A non-resident `TaxablePerson` with the correct registration obligation and, where
  required, a representative; otherwise a blocked determination.
- **Rules:** VAT-BR-016, VAT-BR-017
- **Acceptance criteria:**
  1. Given a non-resident supplier making a taxable supply in the UAE with no other person liable,
     when assessed, then the module requires registration regardless of the threshold and records
     `NON_RESIDENT` as the reason.
  2. Given a jurisdiction whose rule pack requires a representative for non-residents and none is
     recorded, when a determination is requested, then the module rejects it with `VAT-E-012`.
  3. Given a non-resident customer that is registered in its own jurisdiction and supplies are B2B
     services, when the place of supply is determined, then the treatment uses the customer-location
     rule and records the customer TRN as evidence.

#### VAT-FR-009 — Deregister a taxable person

- **Priority:** Must
- **Actors:** VAT Manager, Finance Controller
- **Statement:** The module shall deregister a taxable person or tax group with an effective date, a
  reason, final-period identification, a final return obligation, and retained records, and shall
  prevent new determinations from using the deregistered registration after that date.
- **Preconditions:** No open determination requires the registration after the effective date.
- **Trigger:** Cessation, below-threshold deregistration, or group change.
- **Inputs:** Effective date, reason, final period, outstanding returns, evidence.
- **Outcome:** `VatRegistration` in `Deregistered` status with `effective_to` and a final return task.
- **Rules:** VAT-BR-018, VAT-BR-019
- **Acceptance criteria:**
  1. Given a registration deregistered effective 2026-12-31, when a determination dated 2027-01-05
     requests it, then the module rejects the request with `VAT-E-008`.
  2. Given an application with a final period that still has an unfiled return, when deregistration
     is approved, then the module records the final return obligation and does not close the
     registration until the return is filed.
  3. Given deregistration without a reason, when submitted, then the module rejects it with
     `VAT-E-007`.

### 3.3 Taxability and Place of Supply

#### VAT-FR-010 — Maintain tax codes and treatment categories

- **Priority:** Must
- **Actors:** VAT Accountant, VAT Manager
- **Statement:** The module shall maintain tax codes that bind a jurisdiction, a treatment category
  (standard, zero, exempt, out of scope, reverse charge, import), a rate, a direction, a
  recoverability percentage, a place-of-supply rule, and effective dates, and shall reject a code
  whose category and rate contradict each other.
- **Preconditions:** The jurisdiction's rule pack is `Effective` or `Approved`.
- **Trigger:** New treatment, rate change, or code retirement.
- **Inputs:** Code, name, category, rate reference, direction, recoverability, reverse-charge flag,
  place-of-supply rule, effective dates.
- **Outcome:** An `Active` tax code usable by determination, with a unique code per jurisdiction.
- **Rules:** VAT-BR-020, VAT-BR-021
- **Acceptance criteria:**
  1. Given a UAE standard sales code at 5% with 100% recoverability, when used on a sales
     determination, then the line is standard-rated at 5% and fully recoverable where the customer is
     registered.
  2. Given an exempt code pointing to a 5% rate, when saved, then the module rejects it with
     `VAT-E-016`.
  3. Given a duplicate code `UAE-S-5` in the same jurisdiction, when saved, then the module rejects
     it with `VAT-E-013`.

#### VAT-FR-011 — Determine taxability and apply country exemptions

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall determine the tax category of each supply from the tax code and the
  country pack, applying the jurisdiction's exemptions, exclusions, and evidence requirements, and
  shall not treat a GCC-wide category as uniform where the country pack differs.
- **Preconditions:** Tax code and country pack are effective on the tax point date.
- **Trigger:** Tax determination request or recalculation.
- **Inputs:** Tax code, supply description, customer type, country pack exemption rules, evidence.
- **Outcome:** A category per line, with the legal reference and evidence status recorded.
- **Rules:** VAT-BR-022, VAT-BR-023, VAT-BR-024
- **Acceptance criteria:**
  1. Given a UAE export of goods with a customs declaration, when determined, then the line is
     zero-rated at 0% and the evidence is recorded.
  2. Given the same export without movement evidence, when determined, then the module applies the
     standard rate, records `EVIDENCE_MISSING`, and raises `VAT-E-015` for review.
  3. Given a Saudi residential rent line coded exempt, when determined, then the line is exempt, no
     tax is calculated, and input tax on the related cost is blocked.

#### VAT-FR-012 — Determine place of supply

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall select exactly one place-of-supply rule per line from the country
  pack using supply type, customer type, supplier and customer location, property location, and the
  configured location test, and shall record the selected rule and the evidence relied on.
- **Preconditions:** Party location facts and supply type are known.
- **Trigger:** Tax determination request.
- **Inputs:** Supply type, customer type, supplier country, customer country, property or movement
  country, registration status, evidence.
- **Outcome:** A place-of-supply country and rule identifier on each line; the determination may
  result in a domestic charge, a zero-rated export, a reverse charge, or an out-of-scope treatment.
- **Rules:** VAT-BR-025, VAT-BR-026, VAT-BR-027
- **Acceptance criteria:**
  1. Given a UAE supplier of consulting services to a registered Saudi customer, when determined,
     then the place of supply is Saudi Arabia under the customer-location rule and the UAE line is
     out of scope, subject to evidence.
  2. Given a UAE supplier of goods delivered to a UAE customer, when determined, then the place of
     supply is the UAE and the standard rate applies.
  3. Given a real-estate service and a property in Bahrain, when determined, then the place of supply
     is Bahrain under the property-location rule, regardless of the supplier's country.

#### VAT-FR-013 — Determine import VAT

- **Priority:** Must
- **Actors:** ACP Specialist, VAT Accountant
- **Statement:** The module shall calculate import VAT on the customs value plus customs duty plus
  the configured includible costs, at the rate effective on the import tax point, and shall record the
  customs evidence and the recoverability of the import VAT.
- **Preconditions:** Import evidence with customs value and duty is available.
- **Trigger:** Import declaration or supplier import invoice.
- **Inputs:** Customs value, duty, freight and insurance where configured, rate, recovery status,
  customs document reference.
- **Outcome:** An import determination with import VAT, recoverable and blocked split, and evidence.
- **Rules:** VAT-BR-028, VAT-CALC-008
- **Acceptance criteria:**
  1. Given a customs value of AED 50,000.00 and duty of AED 2,500.00 at 5%, when import VAT is
     determined, then the taxable base is AED 52,500.00 and the import VAT is AED 2,625.00.
  2. Given an import with no customs document reference, when determined, then the module rejects the
     line with `VAT-E-015` and does not allow the input tax.
  3. Given import VAT that is fully recoverable, when confirmed, then recoverable is AED 2,625.00 and
     blocked is AED 0.00.

#### VAT-FR-014 — Determine reverse-charge treatment

- **Priority:** Must
- **Actors:** ACP Specialist, VAT Accountant
- **Statement:** The module shall self-assess output tax on a reverse-charge supply at the rate
  effective in the customer's jurisdiction, calculate the corresponding input tax according to the
  customer's recovery entitlement, and report both components separately.
- **Preconditions:** The supplier is not registered or not required to charge VAT in the customer's
  jurisdiction; the supply is within the reverse-charge rule.
- **Trigger:** Purchase invoice from a non-resident or unregistered supplier, or a configured domestic
  reverse-charge category.
- **Inputs:** Supplier registration status, customer registration, taxable base, rate, recovery
  percentage.
- **Outcome:** A determination with self-assessed output tax and input tax, net cash cost equal to
  the blocked portion, and a posting instruction carrying both components.
- **Rules:** VAT-BR-029, VAT-CALC-007
- **Acceptance criteria:**
  1. Given a UAE customer buys services of AED 10,000.00 from a non-resident supplier at 5%, when
     determined, then output tax is AED 500.00, input tax is AED 500.00, and net payable is AED 0.00.
  2. Given the same purchase with 60% recovery, when determined, then recoverable input tax is
     AED 300.00, blocked input tax is AED 200.00, and the net cost is AED 200.00.
  3. Given a supplier that is registered in the customer's jurisdiction and charges VAT, when a
     reverse-charge code is requested, then the module rejects it with `VAT-E-016`.

### 3.4 VAT Calculation

#### VAT-FR-015 — Calculate tax-exclusive VAT

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall calculate VAT on a tax-exclusive document as the taxable base
  multiplied by the applicable rate, rounded once at the configured rounding point to the document
  currency's minor units, and shall set gross equal to base plus tax.
- **Preconditions:** The base, rate, currency, and rounding rule are known.
- **Trigger:** Determination of a document whose amounts exclude VAT.
- **Inputs:** Net amount per line, rate, currency, rounding rule.
- **Outcome:** Tax and gross amounts per line and per document.
- **Rules:** VAT-BR-030, VAT-CALC-001, VAT-CALC-004
- **Acceptance criteria:**
  1. Given a UAE net amount of AED 10,000.00 at 5%, when calculated, then tax is AED 500.00 and gross
     is AED 10,500.00.
  2. Given a Saudi net amount of SAR 200,000.00 at 15%, when calculated, then tax is SAR 30,000.00 and
     gross is SAR 230,000.00.
  3. Given a Bahrain net amount of BHD 1,250.500 at 10%, when calculated, then tax is BHD 125.050 and
     gross is BHD 1,375.550.
  4. Given an Oman net amount of OMR 3,450.000 at 5%, when calculated, then tax is OMR 172.500 and
     gross is OMR 3,622.500.

#### VAT-FR-016 — Calculate tax-inclusive VAT

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall extract VAT from a tax-inclusive amount using the tax fraction
  `rate / (1 + rate)`, round tax to the configured rounding point, and derive the net amount as gross
  less tax so that net plus tax equals gross exactly.
- **Preconditions:** The gross amount, rate, currency, and rounding rule are known.
- **Trigger:** Determination of a document whose amounts include VAT.
- **Inputs:** Gross amount per line, rate, currency, rounding rule.
- **Outcome:** Tax and net amounts per line and per document.
- **Rules:** VAT-BR-031, VAT-CALC-002
- **Acceptance criteria:**
  1. Given a Saudi gross amount of SAR 11,500.00 at 15%, when calculated, then tax is SAR 1,500.00 and
     net is SAR 10,000.00.
  2. Given a UAE gross amount of AED 10,500.00 at 5%, when calculated, then tax is AED 500.00 and net
     is AED 10,000.00.
  3. Given a UAE gross amount of AED 100.00 at 5%, when calculated, then tax is AED 4.76 and net is
     AED 95.24, and net plus tax equals AED 100.00.

#### VAT-FR-017 — Apply discounts, allowances, and deposits

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall reduce the taxable base by a commercial discount or allowance that
  is agreed before or at the time of supply and documented on the invoice, shall tax advances and
  deposits when the rule pack makes them taxable at receipt, and shall not reduce the base for a
  discount granted after the supply without a credit note.
- **Preconditions:** The discount or deposit is documented and linked to the supply.
- **Trigger:** Invoice with a discount, allowance, advance, or deposit.
- **Inputs:** Gross or net before discount, discount type, discount amount or percentage, tax code,
  deposit terms.
- **Outcome:** A discounted taxable base, recalculated tax, and, where applicable, an advance
  determination with its own tax point.
- **Rules:** VAT-BR-032, VAT-BR-033, VAT-CALC-003
- **Acceptance criteria:**
  1. Given a UAE net amount of AED 10,000.00 with a 5% trade discount, when calculated, then the
     taxable base is AED 9,500.00, tax is AED 475.00, and gross is AED 9,975.00.
  2. Given a UAE gross amount of AED 2,100.00 credit note at 5% against an original invoice, when
     calculated, then tax is AED 100.00 and net is AED 2,000.00.
  3. Given a post-supply discount with no credit note, when a base reduction is requested, then the
     module rejects it with `VAT-E-022`.

#### VAT-FR-018 — Round tax and resolve line and document differences

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall apply the rule pack's rounding scope (per line or per document),
  round half-up to the currency's minor units, and when the sum of rounded lines differs from a
  document-level calculation, assign the difference to the configured `VAT_ROUNDING` purpose and
  disclose it on the determination.
- **Preconditions:** The rounding scope and mode are configured.
- **Trigger:** Determination with more than one line or with a document-level tax check.
- **Inputs:** Line amounts, rates, rounding scope, currency.
- **Outcome:** Rounded tax per line, a document tax total, and a residual that is either zero or
  explicitly allocated.
- **Rules:** VAT-BR-034, VAT-CALC-004, VAT-CALC-005
- **Acceptance criteria:**
  1. Given three UAE lines of AED 33.33 each at 5%, when rounded per line, then each line's tax is
     AED 1.67, the tax total is AED 5.01, and the document-level tax is AED 5.00; the AED 0.01
     difference is disclosed as a rounding residual.
  2. Given the same three lines with document-level rounding, when calculated, then the tax total is
     AED 5.00 and is allocated AED 1.67, AED 1.67, and AED 1.66 by largest remainder.
  3. Given a residual that cannot be allocated because the rounding purpose is not configured, when
     the determination is confirmed, then the module rejects it with `VAT-E-020`.

#### VAT-FR-019 — Calculate in a foreign currency

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall calculate tax in the transaction currency, convert the taxable and
  tax amounts to the return currency using the rate type and rate date stated in the rule pack, and
  retain the rate and converted amounts as a snapshot.
- **Preconditions:** A published or approved rate exists for the currency pair and date.
- **Trigger:** Determination of a document in a currency other than the return currency.
- **Inputs:** Transaction currency amounts, return currency, rate type, rate date, rate.
- **Outcome:** Tax in transaction currency, converted amounts in return currency, and the rate
  snapshot.
- **Rules:** VAT-BR-035, VAT-CALC-006
- **Acceptance criteria:**
  1. Given USD 10,000.00 at a rate of 3.6725 AED per USD, when converted, then the taxable amount is
     AED 36,725.00, VAT at 5% is AED 1,836.25, and gross is AED 38,561.25.
  2. Given no published rate for the date and no approved fallback, when determination runs, then the
     module rejects it with `VAT-E-019`.
  3. Given a rate republished after the determination, when the determination is read, then the
     original rate and amounts are unchanged.

### 3.5 Tax Determination Service for ACR and ACP

#### VAT-FR-020 — Provide sales tax determination to ACR

- **Priority:** Must
- **Actors:** ACR Specialist, VAT Accountant
- **Statement:** The module shall accept a sales document from ACR through `EXT-VAT-ACR-01`, determine
  the treatment of each line, and return the tax lines, totals, place of supply, evidence status, and
  posting instruction in one response that ACR can apply without recalculating tax.
- **Preconditions:** The ACR document identifies the legal entity, customer, currency, document date,
  and lines.
- **Trigger:** ACR invoice, credit note, debit note, or advance submission.
- **Inputs:** `ArInvoiceView` fields and the requested tax codes.
- **Outcome:** A `TaxDetermination` in `Calculated` or `Confirmed` status and a response with
  determination identifier, per-line tax, totals, and posting instruction.
- **Rules:** VAT-BR-036, VAT-BR-037
- **Interfaces:** `EXT-VAT-ACR-01`
- **Acceptance criteria:**
  1. Given a UAE sales invoice of AED 10,000.00 at 5% to a registered customer, when ACR requests
     determination, then the response returns tax AED 500.00, gross AED 10,500.00, and a balanced
     posting instruction.
  2. Given the same request replayed with the same idempotency key, when it is received, then the
     module returns the original determination and does not create a second one.
  3. Given a determination request for a supplier registered in a `NOT_IMPLEMENTED` jurisdiction,
     when determination runs, then the module rejects it with `VAT-E-002`.

#### VAT-FR-021 — Provide purchase tax determination to ACP

- **Priority:** Must
- **Actors:** ACP Specialist, VAT Accountant
- **Statement:** The module shall accept a purchase document from ACP through `EXT-VAT-ACP-01`,
  determine input tax including reverse-charge and import components, and return the recoverable and
  blocked split with a posting instruction that ACP can apply without recalculating tax.
- **Preconditions:** The ACP document identifies the legal entity, supplier, currency, document date,
  lines, and import or reverse-charge facts where applicable.
- **Trigger:** Supplier invoice, credit note, import declaration, or reverse-charge purchase.
- **Inputs:** `ApInvoiceView` fields, customs evidence, supplier registration status.
- **Outcome:** A `TaxDetermination` with input tax, recoverable and blocked amounts, and a posting
  instruction naming both the self-assessed output and input components for reverse charge.
- **Rules:** VAT-BR-038, VAT-BR-039
- **Interfaces:** `EXT-VAT-ACP-01`
- **Acceptance criteria:**
  1. Given a UAE supplier invoice of AED 10,000.00 at 5% with a valid tax invoice, when ACP requests
     determination, then input tax is AED 500.00, recoverable AED 500.00, blocked AED 0.00.
  2. Given a non-resident service invoice of AED 10,000.00 at 5% with 60% recovery, when ACP requests
     determination, then output tax is AED 500.00, recoverable input tax is AED 300.00, blocked input
     tax is AED 200.00, and the posting instruction contains both sides.
  3. Given a purchase with no valid tax invoice, when determination runs, then the module returns
     zero recoverable input tax and raises `VAT-E-024`.

#### VAT-FR-022 — Snapshot and supersede a determination

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall store each determination as an immutable snapshot of the rule pack,
  rate, tax code, place-of-supply rule, party registration facts, currency rate, and calculated
  amounts, and shall replace it only by a superseding determination that links to the original and
  states the reason.
- **Preconditions:** A determination exists.
- **Trigger:** Correction, credit note, re-determination, or posted-document change.
- **Inputs:** Original determination, corrected facts, reason, approver where required.
- **Outcome:** A new determination in `Calculated` status with `supersedes_determination_id` set; the
  original becomes `Superseded` only when the new one is confirmed.
- **Rules:** VAT-BR-040, VAT-BR-041
- **Acceptance criteria:**
  1. Given a Posted determination for AED 10,500.00 that must be corrected to AED 5,250.00, when the
     correction is confirmed, then a new determination exists, the original is `Superseded`, and both
     are retained.
  2. Given an attempt to edit a Posted determination's tax amount directly, when saved, then the
     module rejects it with `VAT-E-006`.
  3. Given a superseding determination that is rejected, when the original is read, then the original
     remains `Posted` and unchanged.

#### VAT-FR-023 — Determine tax for imported transaction extracts

- **Priority:** Must
- **Actors:** VAT Accountant
- **Statement:** The module shall accept a transaction extract with the same business facts required
  from ACR and ACP, validate it, create determinations for the extract rows, and report rejected rows
  with a reason, so that returns can be prepared when the ACR or ACP peer is absent.
- **Preconditions:** The actor holds the extract-import capability; the extract layout is configured.
- **Trigger:** Standalone operation or period-end data load.
- **Inputs:** Extract file with header and line fields, source reference, control totals.
- **Outcome:** Accepted determinations, a rejection report, and a control-total reconciliation between
  the extract and the determinations.
- **Rules:** VAT-BR-042, VAT-BR-043
- **Interfaces:** `EXT-VAT-EXT-01`
- **Acceptance criteria:**
  1. Given an extract of 100 sales rows that all pass validation, when imported, then 100
     determinations exist and the extract total equals the determination net total.
  2. Given an extract row with a currency that differs from its line amounts, when imported, then the
     row is rejected with `VAT-E-017` and the other rows are accepted.
  3. Given an extract whose control total differs from the sum of accepted rows, when imported, then
     the batch is held for review with `VAT-E-028` and no determinations are posted.

### 3.6 Tax Invoices, Credit Notes, and E-Invoicing

#### VAT-FR-024 — Validate tax invoice content

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist, VAT Accountant
- **Statement:** The module shall validate a tax invoice against the country pack's mandatory content
  list, including supplier and customer names, addresses, TRNs, invoice number and date, line
  description, quantity, unit price, net, rate, tax, gross, currency, tax category, and any required
  language, and shall reject or flag an invoice that does not meet the list.
- **Preconditions:** The country pack's invoice-content rules are effective.
- **Trigger:** Invoice issue or receipt, before posting.
- **Inputs:** Invoice content fields, country pack rules, party registration data.
- **Outcome:** A validation result with missing or invalid fields, and either a pass or a held
  document.
- **Rules:** VAT-BR-044, VAT-BR-045
- **Acceptance criteria:**
  1. Given a UAE B2B invoice with both TRNs, the 5% rate, and the tax amount, when validated, then it
     passes and records the content version used.
  2. Given a UAE B2B invoice missing the customer TRN, when validated, then the module rejects it with
     `VAT-E-021` and identifies the missing field.
  3. Given a Saudi invoice that must be in Arabic and lacks an Arabic description, when validated,
     then the module rejects it with `VAT-E-021` and states the language requirement.

#### VAT-FR-025 — Record credit and debit notes

- **Priority:** Must
- **Actors:** ACR Specialist, ACP Specialist, VAT Accountant
- **Statement:** The module shall record a credit or debit note with a reference to the original
  invoice, a reason, the corrected net, tax, and gross amounts, and the same tax treatment as the
  original unless the country pack permits a different treatment, and shall prevent the cumulative
  credits from exceeding the original amounts.
- **Preconditions:** The original invoice determination exists.
- **Trigger:** Return, discount, correction, or price adjustment after invoicing.
- **Inputs:** Original invoice reference, reason, credit or debit amounts, tax code, date.
- **Outcome:** A negative or positive determination linked to the original, reported in the period of
  the note.
- **Rules:** VAT-BR-046, VAT-BR-047
- **Acceptance criteria:**
  1. Given an original UAE invoice of AED 10,500.00 gross and a credit note of AED 2,100.00 gross at
     5%, when recorded, then the credit note tax is AED 100.00, net is AED 2,000.00, and the original
     remains unchanged.
  2. Given credit notes that together exceed the original gross amount, when the latest is recorded,
     then the module rejects it with `VAT-E-022`.
  3. Given a credit note without the original invoice reference, when recorded, then the module
     rejects it with `VAT-E-022`.

#### VAT-FR-026 — Hand off invoice data to e-invoicing

- **Priority:** Should
- **Actors:** VAT Accountant, ACR Specialist
- **Statement:** The module shall hand off the confirmed determination's invoice tax data to the
  configured e-invoicing target (UEI for the UAE, ZAT for Saudi Arabia) through a local contract, and
  shall record the payload hash, target, timestamp, and status without transmitting the invoice
  itself.
- **Preconditions:** The country pack's e-invoicing link is not `NONE`; the determination is
  `Confirmed`.
- **Trigger:** ACR or ACP confirms an invoice that requires e-invoicing.
- **Inputs:** Determination, invoice identity, seller and buyer TRNs, tax lines, totals, currency,
  document type.
- **Outcome:** An `EInvoicingHandoff` in `Sent` status with a payload hash; the e-invoicing capability
  owns the transmission.
- **Rules:** VAT-BR-048, VAT-BR-049
- **Interfaces:** `EXT-VAT-UEI-01`, `EXT-VAT-ZAT-01`
- **Acceptance criteria:**
  1. Given a confirmed UAE B2B invoice with an e-invoicing link of `UEI`, when handed off, then a
     handoff record exists in `Sent` status with the same tax total as the determination.
  2. Given a Saudi invoice and a `ZAT` link, when handed off, then the handoff carries the seller and
     buyer VAT numbers and the 15% tax lines.
  3. Given a country pack with an e-invoicing link of `NONE`, when an invoice is confirmed, then the
     handoff is recorded as `NotRequired` and no external call is made.

#### VAT-FR-027 — Track e-invoicing outcomes

- **Priority:** Should
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall record the e-invoicing result (accepted, rejected, cleared, or
  reported), the external reference, and the rejection reason, and shall keep a rejected invoice
  visible for correction until a new handoff is accepted.
- **Preconditions:** A handoff exists.
- **Trigger:** E-invoicing status event or status inquiry.
- **Inputs:** Status, external reference, rejection reason, status timestamp.
- **Outcome:** An updated `EInvoicingHandoff` and an exception for any rejected or stale handoff.
- **Rules:** VAT-BR-050, VAT-BR-051
- **Interfaces:** `EXT-VAT-UEI-01`, `EXT-VAT-ZAT-01`
- **Acceptance criteria:**
  1. Given 500 confirmed determinations, 495 accepted, 3 rejected, and 2 pending, when the
     reconciliation runs, then the reported tax of AED 250,000.00 is reconciled to AED 247,500.00
     accepted, with AED 1,500.00 rejected and AED 1,000.00 pending explained.
  2. Given a rejected handoff, when the invoice is corrected and re-handed off, then a new handoff
     exists and the rejected one is retained as evidence.
  3. Given a status event delivered twice, when processed, then the handoff is updated once and the
     duplicate is ignored.

### 3.7 Input Tax Recovery and Adjustments

#### VAT-FR-028 — Determine input tax recoverability

- **Priority:** Must
- **Actors:** ACP Specialist, VAT Accountant
- **Statement:** The module shall determine input tax recoverability from the tax code's recoverable
  percentage, the business use of the cost, the validity of the tax invoice or customs evidence, and
  the jurisdiction's blocked categories, and shall record recoverable and blocked amounts separately.
- **Preconditions:** A valid purchase determination exists with evidence.
- **Trigger:** Purchase determination confirmation or period review.
- **Inputs:** Tax amount, recoverable percentage, business-use allocation, evidence status, blocked
  category.
- **Outcome:** Recoverable and blocked amounts per line, with the reason for any block.
- **Rules:** VAT-BR-052, VAT-BR-053, VAT-CALC-009
- **Acceptance criteria:**
  1. Given a valid UAE tax invoice for AED 10,000.00 at 5% used wholly for taxable business, when
     determined, then recoverable is AED 500.00 and blocked is AED 0.00.
  2. Given the same invoice used 40% for exempt activity under a direct-attribution rule, when
     determined, then recoverable is AED 300.00 and blocked is AED 200.00.
  3. Given a purchase with no valid tax invoice, when determined, then recoverable is AED 0.00 and the
     module raises `VAT-E-024`.

#### VAT-FR-029 — Block non-recoverable input tax

- **Priority:** Must
- **Actors:** VAT Accountant, ACP Specialist
- **Statement:** The module shall block input tax in the categories the country pack prohibits, such
  as entertainment, certain motor vehicles, and personal use, and shall not allow a manual override
  of a blocked category without an approved override and evidence.
- **Preconditions:** The country pack defines blocked categories.
- **Trigger:** Purchase determination, expense review, or override request.
- **Inputs:** Expense category, tax amount, country pack blocked list, override reference.
- **Outcome:** Blocked input tax posted to the blocked purpose; no recovery in the return.
- **Rules:** VAT-BR-054, VAT-BR-055
- **Interfaces:** `EXT-VAT-ACP-01`
- **Acceptance criteria:**
  1. Given a UAE entertainment expense of AED 1,000.00 with AED 50.00 VAT in a blocked category, when
     determined, then recoverable is AED 0.00 and blocked is AED 50.00.
  2. Given an approved override with legal evidence for the same expense, when confirmed, then the
     override is recorded and the tax is recoverable only to the approved extent.
  3. Given a blocked category and no override, when an ACP specialist requests full recovery, then the
     module rejects it with `VAT-E-024`.

#### VAT-FR-030 — Apportion residual input tax

- **Priority:** Must
- **Actors:** VAT Accountant, VAT Manager
- **Statement:** The module shall apportion residual input tax that cannot be directly attributed
  using the method in the rule pack (default turnover ratio of taxable supplies to total supplies),
  shall apply the resulting percentage to the residual tax, and shall support an annual adjustment
  against the provisional percentage used during the year.
- **Preconditions:** Residual input tax is identified; the method and rounding are configured.
- **Trigger:** Period calculation or annual adjustment.
- **Inputs:** Residual input tax, taxable supplies, exempt supplies, method, rounding.
- **Outcome:** A recoverable residual amount, a blocked residual amount, and the ratio used with its
  source values.
- **Rules:** VAT-BR-056, VAT-BR-057, VAT-CALC-010
- **Acceptance criteria:**
  1. Given residual input tax of AED 12,000.00, taxable supplies of AED 900,000.00, and exempt supplies
     of AED 300,000.00, when apportioned, then the ratio is 75.00%, recoverable is AED 9,000.00, and
     blocked is AED 3,000.00.
  2. Given a special method approved by the authority, when configured, then the method's formula is
     applied and its approval reference is recorded.
  3. Given a provisional ratio of 70% used during the year and a final ratio of 75%, when the annual
     adjustment runs, then the difference is computed on the year's residual tax and applied to the
     final period.

#### VAT-FR-031 — Adjust input tax for capital assets

- **Priority:** Should
- **Actors:** VAT Accountant, VAT Manager
- **Statement:** The module shall record capital assets on which input tax was recovered, track their
  initial recovery percentage and adjustment period (five years movable, ten years immovable unless
  the country pack states otherwise), and calculate an annual adjustment when the taxable use
  percentage changes.
- **Preconditions:** The asset's input tax and initial recovery percentage are recorded.
- **Trigger:** Annual adjustment run or change in taxable use.
- **Inputs:** Asset cost, input tax, initial percentage, final percentage, adjustment period, first
  year.
- **Outcome:** A signed `InputTaxAdjustment` of type `CAPITAL_ASSET` for the year.
- **Rules:** VAT-BR-058, VAT-BR-059, VAT-CALC-011
- **Acceptance criteria:**
  1. Given input tax of AED 5,000.00, initial recovery of 60%, final recovery of 80%, and a five-year
     period, when adjusted, then the annual adjustment is AED 200.00 additional recovery.
  2. Given the same asset in the year of acquisition, when the first-year rule applies, then the
     adjustment is prorated by the configured first-year convention.
  3. Given an adjustment period of zero, when the asset is recorded, then the module rejects it with
     `VAT-E-026`.

#### VAT-FR-032 — Claim bad-debt relief

- **Priority:** Could
- **Actors:** VAT Accountant, Finance Controller
- **Statement:** The module shall identify output tax on invoices that remain unpaid after the
  country pack's bad-debt period, require write-off evidence, and claim relief only where the
  jurisdiction permits it, reversing the relief if the debt is later recovered.
- **Preconditions:** The country pack enables bad-debt relief; the invoice is posted and unpaid.
- **Trigger:** Bad-debt review or write-off.
- **Inputs:** Invoice, outstanding amount, days overdue, write-off evidence, country rules.
- **Outcome:** A `BAD_DEBT` adjustment reducing output tax, or a rejection with the reason.
- **Rules:** VAT-BR-060, VAT-BR-061
- **Acceptance criteria:**
  1. Given a UAE invoice of AED 10,500.00 gross with AED 500.00 output tax unpaid for the configured
     six months and written off, when the claim is approved, then the relief is AED 500.00.
  2. Given an invoice unpaid for less than the configured period, when a claim is attempted, then the
     module rejects it with `VAT-E-027`.
  3. Given a debt recovered after relief, when the receipt is recorded, then the module reverses the
     relief and reports the output tax in the recovery period.

### 3.8 Intra-GCC Supplies and the 2026 Framework Amendment

#### VAT-FR-033 — Classify an intra-GCC supply

- **Priority:** Must
- **Actors:** VAT Accountant, ACR Specialist, ACP Specialist
- **Statement:** The module shall classify a supply as intra-GCC when the supplier and customer are
  established or registered in different GCC member states, and shall determine whether it is a goods
  supply with movement, a B2B service, a B2C service, a supply to a non-registered person, or a
  supply without initial transport, before selecting the treatment.
- **Preconditions:** Supplier and customer countries and registration status are known.
- **Trigger:** Determination of a cross-border GCC transaction.
- **Inputs:** Origin, destination, goods or services, customer registration, movement facts, values.
- **Outcome:** A `GccSupply` record linked to the determination with the classification and the
  provisional treatment.
- **Rules:** VAT-BR-062, VAT-BR-063
- **Acceptance criteria:**
  1. Given a UAE supplier selling goods to a registered Saudi customer with movement to Saudi Arabia,
     when classified, then it is an outbound intra-GCC goods supply with destination Saudi Arabia.
  2. Given a UAE consultant invoicing a registered Saudi customer for services, when classified, then
     it is an intra-GCC B2B service and the UAE treatment is out of scope subject to evidence.
  3. Given a supply to a non-registered customer in another GCC state, when classified, then it is
     flagged as a non-registered-customer supply and the SAR 10,000 threshold rule is applied.

#### VAT-FR-034 — Record movement evidence and apply the 2026 framework amendment

- **Priority:** Must
- **Actors:** VAT Accountant, ACP Specialist
- **Statement:** The module shall require customs or movement evidence for an intra-GCC goods supply,
  shall record a supply made without initial transport that is later moved to another member state,
  and shall apply the 2026 amendment options for adjustment or recovery between member states,
  destination-state collection, and the non-registered-customer threshold as configured per country
  pack.
- **Preconditions:** An intra-GCC supply record exists.
- **Trigger:** Movement document receipt, later-movement discovery, or framework configuration change.
- **Inputs:** Customs declaration, transport document, dates, later-movement evidence, destination
  treatment, threshold amount.
- **Outcome:** A complete evidence set and a treatment consistent with the destination state's
  configured approach; unresolved cases remain `EvidencePending`.
- **Rules:** VAT-BR-064, VAT-BR-065, VAT-BR-066
- **Acceptance criteria:**
  1. Given a UAE export to Saudi Arabia with a customs declaration, when evidence is recorded, then
     the supply becomes `Complete` and the UAE treatment remains zero-rated.
  2. Given goods supplied without initial transport and later moved to Bahrain, when the later
     movement is evidenced, then the record is completed under the 2026 amendment and the configured
     adjustment or recovery route is recorded.
  3. Given a goods supply with no movement evidence, when confirmation is attempted, then the module
     holds it in `EvidencePending` with `VAT-E-034` and does not allow zero-rating.

#### VAT-FR-035 — Report intra-GCC supplies

- **Priority:** Must
- **Actors:** VAT Accountant, VAT Manager
- **Statement:** The module shall report intra-GCC goods and services in the configured return boxes
  and in a GCC supply register, separately identifying supplies to registered and non-registered
  customers and supplies affected by the 2026 amendment.
- **Preconditions:** Intra-GCC supplies are `Complete` or `Reported`.
- **Trigger:** Return calculation or GCC supply inquiry.
- **Inputs:** GCC supply records, destination country, customer registration, treatment, values.
- **Outcome:** Return box amounts and a register that reconciles to the return.
- **Rules:** VAT-BR-067, VAT-BR-068
- **Acceptance criteria:**
  1. Given three intra-GCC goods supplies of AED 100,000.00, AED 50,000.00, and AED 25,000.00, when
     the return is calculated, then the intra-GCC goods box reports AED 175,000.00 and the register
     lists the same three supplies.
  2. Given one supply is to a non-registered customer, when the return is calculated, then it is
     reported in the non-registered-customer line and excluded from the registered-customer line.
  3. Given a supply under the 2026 amendment, when reported, then the amendment flag is visible and
     the register reconciles to the return box with zero difference.

### 3.9 Returns, Filing, Refunds, and Payment

#### VAT-FR-036 — Generate VAT periods and the filing calendar

- **Priority:** Must
- **Actors:** VAT Manager, VAT Accountant
- **Statement:** The module shall generate consecutive VAT periods for each registration from its
  effective date and the country pack's frequency rule, assign a due date using the pack's offset, and
  publish a filing calendar with period status and owner.
- **Preconditions:** The registration is `Registered` and the rule pack defines the period rules.
- **Trigger:** Registration, frequency change, or new fiscal year.
- **Inputs:** Registration, effective dates, annual turnover, frequency thresholds, due-date offset,
  period start convention.
- **Outcome:** `VatPeriod` records with no overlap and no gap, each with a due date and status.
- **Rules:** VAT-BR-069, VAT-BR-070
- **Acceptance criteria:**
  1. Given a UAE registration with annual turnover below AED 150,000,000 and a quarterly rule, when
     periods are generated for 2027, then four periods exist, each due 28 days after its end date.
  2. Given a UAE registration whose turnover crosses AED 150,000,000, when the frequency is
     reassigned, then the effective period and all later periods become monthly and the change is
     recorded with its basis.
  3. Given a generated period that overlaps an existing period, when saving, then the module rejects
     it with `VAT-E-003` and keeps the existing calendar.

#### VAT-FR-037 — Calculate VAT return boxes

- **Priority:** Must
- **Actors:** VAT Accountant
- **Statement:** The module shall aggregate each configured return box from Posted determinations and
  approved adjustments for the period, applying the box's sign convention and drill-down definition,
  and shall show the source count and amount for every box.
- **Preconditions:** The period is open and its source determinations are processed.
- **Trigger:** Return calculation.
- **Inputs:** Posted determinations, approved input tax adjustments, box definitions, period dates,
  currency.
- **Outcome:** A `VatReturn` with box lines, output and input totals, and a drill-down reference per
  box.
- **Rules:** VAT-BR-071, VAT-BR-072
- **Acceptance criteria:**
  1. Given standard-rated supplies of AED 1,200,000.00, reverse-charge supplies of AED 80,000.00, and
     imports of AED 200,000.00 at 5%, when the return is calculated, then output tax is AED 74,000.00
     (AED 60,000.00 plus AED 4,000.00 plus AED 10,000.00).
  2. Given recoverable input tax of AED 68,000.00 and a credit brought forward of AED 2,500.00, when
     the return is calculated, then the net position is AED 3,500.00 payable.
  3. Given a Posted determination that falls outside the period, when the return is calculated, then
     it is excluded and the exclusion is visible in the box drill-down.

#### VAT-FR-038 — Determine carry-forward, payable, or refundable position

- **Priority:** Must
- **Actors:** VAT Accountant, VAT Manager
- **Statement:** The module shall apply the credit brought forward before any refund, compute the net
  position as output tax less input tax less credit brought forward, carry a credit forward where the
  rule pack does not permit a refund, and identify a refundable amount only where the jurisdiction
  and approval policy allow it.
- **Preconditions:** Output and input totals are calculated.
- **Trigger:** Return calculation or amendment.
- **Inputs:** Output tax, input tax, credit brought forward, refund policy, approval policy.
- **Outcome:** `net_position`, `refund_claimed`, and `carry_forward` amounts that satisfy the return
  equation.
- **Rules:** VAT-BR-073, VAT-BR-074, VAT-CALC-012
- **Acceptance criteria:**
  1. Given output tax of AED 12,000.00 and input tax of AED 18,000.00 with carry-forward only, when the
     return is calculated, then the net position is a credit of AED 6,000.00 and carry-forward is
     AED 6,000.00.
  2. Given the same position with refund permitted, when the return is approved, then the refund
     claimed is AED 6,000.00 and carry-forward is AED 0.00.
  3. Given a refund request when the policy permits carry-forward only, when submitted, then the
     module rejects it with `VAT-E-031`.

#### VAT-FR-039 — Review, approve, and file a return

- **Priority:** Must
- **Actors:** VAT Accountant, VAT Manager, Finance Controller, Filing Officer
- **Statement:** The module shall require a preparer, a reviewer different from the preparer, and the
  configured approval steps before filing, shall record the filing channel, acknowledgement
  reference, submission time, and evidence, and shall not mark a return `Filed` without an authority
  acknowledgement or a recorded manual filing reference.
- **Preconditions:** The return is `Calculated` and has no unresolved blocking exception.
- **Trigger:** Review completion or filing decision.
- **Inputs:** Return version, reviewer and approver decisions, filing channel, acknowledgement.
- **Outcome:** A `Filed` return, a `TaxAuthorityFiling` record, and a filing event.
- **Rules:** VAT-BR-075, VAT-BR-076
- **Interfaces:** `EXT-VAT-TAP-01`; `evt.vat.return.filed` is published.
- **Acceptance criteria:**
  1. Given a calculated return and a different authorized approver, when approved and filed with an
     acknowledgement reference, then the return is `Filed`, the filing is `Accepted`, and the event is
     published once.
  2. Given the preparer attempts to approve their own return, when approval is submitted, then the
     module rejects it with `VAT-E-029`.
  3. Given a filing rejected by the authority, when the rejection is recorded, then the return remains
     `Approved`, the filing is `Rejected`, and the reason is retained.

#### VAT-FR-040 — Amend a filed return

- **Priority:** Must
- **Actors:** VAT Accountant, VAT Manager, Finance Controller
- **Statement:** The module shall amend a filed return by creating a new version with a reason, the
  corrected boxes, the authority and period of correction, and the approval required by policy, while
  preserving the filed version and its filing evidence unchanged.
- **Preconditions:** The original return is `Filed`; the relevant accounting period is not
  permanently closed, or an adjustment period is configured.
- **Trigger:** Discovered error, late credit note, authority assessment, or voluntary correction.
- **Inputs:** Original return, correction reason, corrected amounts, approval, supporting evidence.
- **Outcome:** A new return version in `Filed` status, with `supersedes_return_id` set and the original
  retained.
- **Rules:** VAT-BR-077, VAT-BR-078
- **Acceptance criteria:**
  1. Given a filed return with output tax understated by AED 1,000.00, when an amendment is approved,
     then version 2 reports the corrected amount and version 1 remains unchanged and readable.
  2. Given an amendment that requires Finance Controller approval above the threshold, when the VAT
     Manager alone approves, then the module rejects it with `VAT-E-029`.
  3. Given an amendment for a permanently closed period with no adjustment period available, when
     submitted, then the module rejects it with `VAT-E-030`.

#### VAT-FR-041 — Claim a refund and apply an offset

- **Priority:** Should
- **Actors:** VAT Manager, Finance Controller
- **Statement:** The module shall prepare a refund claim from the refundable position with the
  supporting determinations, e-invoice evidence, and reconciliation, shall record the authority's
  decision, and shall apply an approved offset against a future liability before paying a cash refund.
- **Preconditions:** The return shows a refundable amount and the jurisdiction permits a refund.
- **Trigger:** Refund decision or offset instruction.
- **Inputs:** Refundable amount, claim period, evidence pack, authority decision, offset instruction.
- **Outcome:** A refund claim record, an approved offset, and a reduced carry-forward or a cash refund
  reference.
- **Rules:** VAT-BR-079, VAT-BR-080
- **Interfaces:** `EXT-VAT-TAP-01`
- **Acceptance criteria:**
  1. Given a refundable position of AED 6,000.00 and an approved offset of AED 4,000.00, when applied,
     then the cash refund is AED 2,000.00 and the carry-forward is AED 0.00.
  2. Given a refund claim with a reconciliation break above tolerance, when submitted, then the module
     holds it with `VAT-E-032`.
  3. Given a refund claim that exceeds the refundable position, when saved, then the module rejects it
     with `VAT-E-031`.

#### VAT-FR-042 — Record payment, penalties, and filing evidence

- **Priority:** Must
- **Actors:** VAT Accountant, Finance Controller
- **Statement:** The module shall record the amount paid, payment date, payment reference, penalty
  amount and reason, and receipt evidence against the filed return, and shall show any unpaid balance
  and its aging without posting a journal.
- **Preconditions:** A filed return exists with a payable position or an assessed penalty.
- **Trigger:** Payment confirmation, penalty notice, or period close.
- **Inputs:** Amount paid, currency, payment date, reference, penalty, evidence.
- **Outcome:** Updated `TaxAuthorityFiling` payment fields, a paid or partly paid status, and an
  outstanding balance calculation.
- **Rules:** VAT-BR-081, VAT-BR-082
- **Acceptance criteria:**
  1. Given a filed return with AED 3,500.00 payable and a payment of AED 3,500.00, when recorded, then
     the outstanding balance is AED 0.00 and the payment reference is retained.
  2. Given a penalty of AED 200.00 and a payment of AED 3,700.00, when recorded, then AED 3,500.00 is
     applied to tax, AED 200.00 to penalty, and both are evidenced.
  3. Given a payment currency different from the return currency, when recorded, then the module
     rejects it with `VAT-E-017` unless an approved conversion is supplied.

#### 3.9.1 Return box model

National VAT returns use different layouts, so the module reports through a country-neutral box model
that the country pack maps to the national form. The model below is the minimum; a pack may add boxes.
No national box number is asserted here, because the mapping is configuration and must be verified
against the current form.

| Box code | Business meaning | Amount type | Sign | Fed by |
|---|---|---|---|---|
| `OUT-STD` | Value of standard-rated supplies | VALUE | Positive; credit notes negative | Standard-category sales lines |
| `OUT-ZERO` | Value of zero-rated supplies | VALUE | Positive; credit notes negative | Zero-category sales lines with evidence |
| `OUT-EXEMPT` | Value of exempt supplies | VALUE | Positive | Exempt-category sales lines |
| `OUT-RC` | Value of reverse-charge purchases and the self-assessed output tax | VALUE and TAX | Positive | Reverse-charge purchase lines |
| `OUT-IMP` | Customs value of imports and import VAT | VALUE and TAX | Positive | Import lines and customs evidence |
| `OUT-TAX` | Total output tax | TAX | Positive | Sum of output TAX boxes |
| `IN-DOM` | Recoverable input tax on domestic purchases | TAX | Positive | Domestic purchase lines |
| `IN-RC` | Recoverable input tax on reverse-charge purchases | TAX | Positive | Reverse-charge input lines |
| `IN-IMP` | Recoverable import VAT | TAX | Positive | Import lines |
| `IN-BLOCKED` | Blocked input tax, disclosed but not deducted | TAX | Positive memo | Blocked lines and adjustments |
| `ADJ` | Approved input tax adjustments | TAX | Signed | `InputTaxAdjustment` records |
| `CREDIT-BF` | Credit brought forward from the prior period | TAX | Positive | Prior return carry-forward |
| `NET` | Net payable or refundable | TAX | Positive payable; negative credit | Computed by VAT-CALC-012 |

A pack maps each box to the national form's field and to the ledger account purposes used in
reconciliation. The national form may combine or split boxes; the mapping records the relationship so
that a drill-down remains possible. A box whose mapping is missing blocks return calculation with
`VAT-E-028`.

### 3.10 Reconciliation and Control

#### VAT-FR-043 — Reconcile VAT control accounts to the ledger

- **Priority:** Must
- **Actors:** VAT Accountant, Finance Controller
- **Statement:** The module shall reconcile, per registration and period, the output tax, input tax,
  blocked tax, and net liability held in the ledger's VAT control accounts to the amounts in the
  return, record every break with its amount and age, and require sign-off when breaks are resolved
  or approved.
- **Preconditions:** The ledger balances and the calculated return are available.
- **Trigger:** Period-end, return preparation, or on-demand reconciliation.
- **Inputs:** Ledger balances by VAT account purpose, return box totals, tolerance, break explanations.
- **Outcome:** A `VatReconciliation` of type `GL_CONTROL` with a difference, breaks, and status.
- **Rules:** VAT-BR-083, VAT-BR-084
- **Interfaces:** `EXT-VAT-GNL-01`
- **Acceptance criteria:**
  1. Given a ledger output tax balance of AED 74,000.00 and a return output total of AED 74,000.00,
     when reconciled, then the difference is AED 0.00 and the reconciliation can be signed off.
  2. Given a difference of AED 250.00 above the AED 0.01 tolerance, when reconciled, then the
     reconciliation has one open break, cannot be signed off, and is aged.
  3. Given a signed-off reconciliation, when a new break is found, then it is reopened with a reason
     and the prior sign-off is retained.

#### VAT-FR-044 — Reconcile returns to source determinations and e-invoices

- **Priority:** Must
- **Actors:** VAT Accountant, Internal Auditor
- **Statement:** The module shall reconcile each return box to the underlying determinations and each
  e-invoicing handoff to its determination, report unmatched, duplicated, or out-of-period items, and
  age unresolved exceptions.
- **Preconditions:** The return is calculated; determinations and handoffs exist for the period.
- **Trigger:** Return calculation, period-end, or audit request.
- **Inputs:** Return box totals, determination totals, handoff statuses, matching keys.
- **Outcome:** `RETURN_TO_SOURCE`, `EINVOICE`, and `REGISTER_TO_RETURN` reconciliations with exception
  lists.
- **Rules:** VAT-BR-085, VAT-BR-086
- **Acceptance criteria:**
  1. Given a return output box of AED 74,000.00 and source determinations totalling AED 74,000.00,
     when reconciled, then the difference is AED 0.00 and the source count agrees.
  2. Given 500 handoffs with a tax value of AED 250,000.00 and accepted handoffs of AED 247,500.00,
     when reconciled, then the AED 2,500.00 difference is explained by rejected and pending items.
  3. Given a determination excluded from the return because it is out of period, when reconciled,
     then it is reported as an out-of-period exception and not as an unexplained difference.

#### VAT-FR-045 — Control manual overrides and preserve audit evidence

- **Priority:** Must
- **Actors:** Tax Accountant, VAT Manager, Internal Auditor
- **Statement:** The module shall require a reason code, justification, expiry date, and an approver
  different from the requester for every manual override of a calculated treatment, shall apply the
  override only to a superseding determination, and shall retain the override, approval, and original
  value as audit evidence.
- **Preconditions:** A calculated determination exists and the actor holds the override capability.
- **Trigger:** Override request or expiry review.
- **Inputs:** Determination, override type, original and new values, reason, justification, approver,
  expiry date.
- **Outcome:** An approved `TaxOverride` applied through a superseding determination, or a rejection;
  expired overrides no longer apply.
- **Rules:** VAT-BR-087, VAT-BR-088
- **Acceptance criteria:**
  1. Given a place-of-supply override from UAE to Saudi Arabia with legal evidence, when approved by a
     different actor, then the superseding determination records the override and the original is
     retained.
  2. Given an override requested and approved by the same actor, when saved, then the module rejects
     it with `VAT-E-033`.
  3. Given an override whose expiry date has passed, when the determination is read, then the override
     is `Expired` and the recalculated treatment applies.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are normative. Scope states where the rule applies, timing states when it is enforced, and the
error column names the business error raised on violation. A dash means the rule is enforced by a
control rather than a blocking error.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| VAT-BR-001 | A jurisdiction is one of the six GCC member states and carries an ISO 3166-1 country code; no other country is configured as a VAT jurisdiction. | Jurisdictions | Creation | VAT-E-001 |
| VAT-BR-002 | A jurisdiction with status `NOT_IMPLEMENTED` has no active rule pack, no rate, and no return obligation. | Jurisdictions | Save and activation | VAT-E-002 |
| VAT-BR-003 | A rule pack's effective-to date is empty or later than its effective-from date. | Rule packs | Save | VAT-E-003 |
| VAT-BR-004 | Two rule packs for one jurisdiction may not have overlapping effective ranges. | Rule packs | Activation | VAT-E-004 |
| VAT-BR-005 | A rule pack is approved by an actor other than its author, and the approval records role, time, and policy. | Rule packs | Approval | VAT-E-005 |
| VAT-BR-006 | Activation is prospective from the effective-from date; prior determinations and filed returns are never recalculated. | Rule packs | Activation | VAT-E-006 |
| VAT-BR-007 | Rate, tax code, and place-of-supply rule are selected by tax point date, not by creation or posting date. | Determination | Calculation | VAT-E-003 |
| VAT-BR-008 | Where a general rule and a specific rule both match, the specific rule with the higher priority applies; equal priority is an error. | Determination | Calculation | VAT-E-014 |
| VAT-BR-009 | A taxable person has at most one `Registered` registration per jurisdiction on any date. | Registrations | Save | VAT-E-007 |
| VAT-BR-010 | A TRN is validated against the jurisdiction's pattern and normalised before storage. | Registrations | Save | VAT-E-009 |
| VAT-BR-011 | A determination uses a registration that is `Registered` on the tax point date. | Determination | Calculation | VAT-E-008 |
| VAT-BR-012 | Registration thresholds are measured over the rolling window stated in the rule pack, on the configured basis of taxable supplies and imports. | Thresholds | Assessment | VAT-E-010 |
| VAT-BR-013 | A mandatory threshold crossing creates an application obligation due within the configured application window. | Thresholds | Assessment | VAT-E-010 |
| VAT-BR-014 | Group supplies are reported only by the representative member in the group return; members do not report them again. | Tax groups | Return calculation | VAT-E-011 |
| VAT-BR-015 | Intra-group supplies are out of scope where the rule pack treats them as such, and are disclosed as intra-group supplies. | Tax groups | Determination | VAT-E-011 |
| VAT-BR-016 | A non-resident taxable person registers regardless of threshold where it makes taxable supplies and no other person is liable. | Registrations | Assessment | VAT-E-012 |
| VAT-BR-017 | Where the rule pack requires a tax representative for a non-resident, no determination proceeds without one. | Registrations | Determination | VAT-E-012 |
| VAT-BR-018 | Deregistration takes effect on a stated date and blocks new determinations from that date. | Registrations | Deregistration | VAT-E-008 |
| VAT-BR-019 | Deregistration requires the final period and final return obligation to be identified before it is approved. | Registrations | Deregistration | VAT-E-007 |
| VAT-BR-020 | A tax code is unique within its jurisdiction for all time, including retired codes. | Tax codes | Save | VAT-E-013 |
| VAT-BR-021 | A tax code's category, rate, direction, and recoverability must be mutually consistent. | Tax codes | Save | VAT-E-016 |
| VAT-BR-022 | Taxability is determined from the tax code and the country pack in force on the tax point date. | Determination | Calculation | VAT-E-013 |
| VAT-BR-023 | Zero-rated and exempt treatments require the evidence named in the country pack; missing evidence downgrades or blocks the treatment. | Determination | Confirmation | VAT-E-015 |
| VAT-BR-024 | A country-specific exemption or exclusion is applied only where its jurisdiction and effective dates match; it is never assumed GCC-wide. | Determination | Calculation | VAT-E-016 |
| VAT-BR-025 | Exactly one place-of-supply rule applies to a line; no rule or an unresolved tie blocks the determination. | Determination | Calculation | VAT-E-014 |
| VAT-BR-026 | B2B services default to the customer-location rule unless a specific rule overrides it. | Place of supply | Calculation | VAT-E-014 |
| VAT-BR-027 | Real-estate supplies use the property-location rule regardless of the parties' countries. | Place of supply | Calculation | VAT-E-014 |
| VAT-BR-028 | Import VAT is assessed on customs value plus customs duty plus configured includible costs. | Import | Calculation | VAT-E-015 |
| VAT-BR-029 | Reverse charge applies when the supplier is not registered in the customer's jurisdiction and the supply is within a reverse-charge category. | Reverse charge | Calculation | VAT-E-016 |
| VAT-BR-030 | Tax-exclusive tax equals the rounded product of taxable base and rate. | Calculation | Calculation | VAT-E-018 |
| VAT-BR-031 | Tax-inclusive tax equals the rounded product of gross and the tax fraction. | Calculation | Calculation | VAT-E-018 |
| VAT-BR-032 | A documented commercial discount agreed at or before supply reduces the taxable base. | Calculation | Calculation | VAT-E-022 |
| VAT-BR-033 | A discount granted after supply reduces the base only through a credit note. | Calculation | Calculation | VAT-E-022 |
| VAT-BR-034 | Rounding scope and mode come from the rule pack; the residual is assigned to the `VAT_ROUNDING` purpose. | Calculation | Calculation | VAT-E-020 |
| VAT-BR-035 | Foreign-currency tax uses the rate type and rate date stated in the rule pack, and the rate is snapshotted. | Calculation | Calculation | VAT-E-019 |
| VAT-BR-036 | ACR and ACP request a determination before posting tax; they may not compute tax independently for a transaction covered by this module. | Determination | Posting | VAT-E-008 |
| VAT-BR-037 | The returned posting instruction is applied without recalculation of tax. | Determination | Posting | VAT-E-017 |
| VAT-BR-038 | ACP applies the recoverable and blocked split exactly as returned. | Determination | Posting | VAT-E-024 |
| VAT-BR-039 | A reverse-charge posting instruction contains both the self-assessed output and the input components. | Reverse charge | Posting | VAT-E-016 |
| VAT-BR-040 | A determination is an immutable snapshot; changes create a superseding determination with a reason. | Determination | Any change | VAT-E-006 |
| VAT-BR-041 | The superseding determination links to the original, and the original remains readable. | Determination | Supersession | VAT-E-006 |
| VAT-BR-042 | An imported extract carries the same business facts required from ACR and ACP, in the configured layout. | Standalone | Import | VAT-E-028 |
| VAT-BR-043 | Extract control totals must equal the sum of accepted rows before determinations are confirmed. | Standalone | Import | VAT-E-028 |
| VAT-BR-044 | Tax invoice content is validated against the country pack's mandatory field list. | Invoicing | Issue or receipt | VAT-E-021 |
| VAT-BR-045 | The country pack's language requirements, including Arabic where required, are enforced on invoice content. | Invoicing | Issue or receipt | VAT-E-021 |
| VAT-BR-046 | A credit or debit note references the original invoice and states a reason. | Invoicing | Recording | VAT-E-022 |
| VAT-BR-047 | Cumulative credit notes may not exceed the original invoice's net, tax, or gross amounts. | Invoicing | Recording | VAT-E-022 |
| VAT-BR-048 | E-invoicing handoff occurs only for a `Confirmed` determination and only to the configured target. | E-invoicing | Handoff | VAT-E-023 |
| VAT-BR-049 | The handoff payload carries the determination's tax lines and totals unchanged. | E-invoicing | Handoff | VAT-E-023 |
| VAT-BR-050 | E-invoicing status updates are idempotent by external reference. | E-invoicing | Status update | — |
| VAT-BR-051 | A rejected handoff remains open until a new handoff is accepted; it is never deleted. | E-invoicing | Status update | VAT-E-023 |
| VAT-BR-052 | Input tax is recoverable only with valid tax invoice or customs evidence and a business use. | Input tax | Calculation | VAT-E-024 |
| VAT-BR-053 | Business-use allocation is documented and applied consistently for directly attributed tax. | Input tax | Calculation | VAT-E-024 |
| VAT-BR-054 | Input tax in a blocked category is not recoverable. | Input tax | Calculation | VAT-E-024 |
| VAT-BR-055 | A blocked category may be overridden only by an approved override with legal evidence. | Input tax | Override | VAT-E-033 |
| VAT-BR-056 | Residual input tax is apportioned by the method in the rule pack; the default is the turnover ratio. | Input tax | Calculation | VAT-E-025 |
| VAT-BR-057 | A provisional apportionment ratio is adjusted annually against the final ratio. | Input tax | Annual adjustment | VAT-E-025 |
| VAT-BR-058 | A capital asset is adjusted over five years if movable and ten years if immovable, unless the rule pack states otherwise. | Input tax | Annual adjustment | VAT-E-026 |
| VAT-BR-059 | The first-year adjustment is prorated by the configured convention. | Input tax | Annual adjustment | VAT-E-026 |
| VAT-BR-060 | Bad-debt relief requires the configured overdue period and write-off evidence, and only where the jurisdiction permits it. | Input tax | Claim | VAT-E-027 |
| VAT-BR-061 | Relief is reversed when the debt is later recovered. | Input tax | Recovery | VAT-E-027 |
| VAT-BR-062 | An intra-GCC supply is one where supplier and customer are in different GCC member states. | Intra-GCC | Classification | VAT-E-034 |
| VAT-BR-063 | A supply to a non-registered person in another member state is subject to the SAR 10,000 value threshold in the rule pack. | Intra-GCC | Classification | VAT-E-034 |
| VAT-BR-064 | Zero-rated intra-GCC goods require movement evidence before the supply is complete. | Intra-GCC | Confirmation | VAT-E-034 |
| VAT-BR-065 | A supply made without initial transport and later moved is completed under the 2026 framework amendment and records the adjustment route. | Intra-GCC | Confirmation | VAT-E-034 |
| VAT-BR-066 | Destination-state collection and refund alternatives are applied only where the destination pack configures them. | Intra-GCC | Calculation | VAT-E-034 |
| VAT-BR-067 | Intra-GCC goods, services, and non-registered-customer supplies are reported in their configured boxes. | Intra-GCC | Return calculation | VAT-E-034 |
| VAT-BR-068 | The GCC supply register reconciles to the return boxes for the period with zero unexplained difference. | Intra-GCC | Return calculation | VAT-E-034 |
| VAT-BR-069 | Periods for a registration are consecutive, non-overlapping, and cover the registration's effective life. | Returns | Generation | VAT-E-003 |
| VAT-BR-070 | Frequency is assigned from the country pack's turnover rule and is effective from the stated period. | Returns | Assignment | VAT-E-003 |
| VAT-BR-071 | Return boxes aggregate only Posted determinations and approved adjustments within the period. | Returns | Calculation | VAT-E-028 |
| VAT-BR-072 | Every box has a sign convention, a source definition, and a drill-down reference; a non-zero box with no source is an error. | Returns | Calculation | VAT-E-028 |
| VAT-BR-073 | Credit brought forward is applied before any refund is considered. | Returns | Calculation | VAT-E-031 |
| VAT-BR-074 | A refund is recognised only where the jurisdiction and approval policy permit it. | Returns | Calculation | VAT-E-031 |
| VAT-BR-075 | A return is approved by an actor other than its preparer, following the configured steps. | Returns | Approval | VAT-E-029 |
| VAT-BR-076 | A return is `Filed` only with an authority acknowledgement or a recorded manual filing reference. | Returns | Filing | VAT-E-035 |
| VAT-BR-077 | An amendment creates a new return version, preserves the filed version, and states the correction period. | Returns | Amendment | VAT-E-030 |
| VAT-BR-078 | An amendment above the configured value threshold requires Finance Controller approval. | Returns | Amendment | VAT-E-029 |
| VAT-BR-079 | A refund claim is supported by determinations, e-invoice evidence, and a signed-off reconciliation. | Returns | Refund | VAT-E-031 |
| VAT-BR-080 | An approved offset is applied before a cash refund. | Returns | Refund | VAT-E-031 |
| VAT-BR-081 | A payment is applied first to tax and then to penalty, and the allocation is recorded. | Returns | Payment | VAT-E-017 |
| VAT-BR-082 | Payment currency equals the return currency unless an approved conversion is recorded. | Returns | Payment | VAT-E-017 |
| VAT-BR-083 | VAT control accounts are reconciled to the return for every period before close. | Reconciliation | Period end | VAT-E-032 |
| VAT-BR-084 | A reconciliation difference above tolerance is an open break that blocks sign-off. | Reconciliation | Sign-off | VAT-E-032 |
| VAT-BR-085 | Return boxes are reconciled to the source determinations and the source count. | Reconciliation | Period end | VAT-E-032 |
| VAT-BR-086 | E-invoicing handoffs are reconciled to determinations for every period. | Reconciliation | Period end | VAT-E-032 |
| VAT-BR-087 | An override is requested and approved by different actors, with a reason code, justification, and expiry. | Overrides | Approval | VAT-E-033 |
| VAT-BR-088 | An override never edits a Posted determination and expires at the stated date. | Overrides | Application | VAT-E-033 |

### 4.2 Calculation Rules

Every calculation states its inputs, formula, rounding point and mode, sign convention, edge cases,
and a verified worked example. `ROUND_HALF_UP(x, c)` rounds to `c` decimal places, ties away from
zero. `MINOR_UNITS(currency)` is 2 for AED, SAR, and QAR and 3 for BHD, OMR, and KWD.

#### VAT-CALC-001 — Tax-exclusive VAT

- **Formula:** `tax = ROUND_HALF_UP(base × rate, MINOR_UNITS(currency))`; `gross = base + tax`.
- **Inputs:** `base` (money, tax-exclusive), `rate` (decimal fraction), `currency`.
- **Rounding:** Once per line at the configured rounding point; the document total is the sum of
  rounded line tax.
- **Sign convention:** Positive for invoices, negative for credit notes.
- **Edge cases:** Zero base gives zero tax; a zero rate gives zero tax; a negative base is rejected;
  a missing rate is `VAT-E-018`.
- **Worked example:** AED 10,000.00 × 0.05 = AED 500.00 tax; gross AED 10,500.00. BHD 1,250.500 ×
  0.10 = BHD 125.050; gross BHD 1,375.550. SAR 200,000.00 × 0.15 = SAR 30,000.00; gross
  SAR 230,000.00. OMR 3,450.000 × 0.05 = OMR 172.500; gross OMR 3,622.500.

#### VAT-CALC-002 — Tax-inclusive VAT

- **Formula:** `tax = ROUND_HALF_UP(gross × rate / (1 + rate), MINOR_UNITS(currency))`;
  `net = gross - tax`.
- **Inputs:** `gross` (money, tax-inclusive), `rate`, `currency`.
- **Rounding:** Tax is rounded once; net is derived by subtraction so that net plus tax equals gross
  exactly.
- **Sign convention:** Positive for invoices, negative for credit notes.
- **Edge cases:** A zero rate gives zero tax and net equal to gross; a rate of 100% gives tax equal to
  half the gross; a negative gross is rejected.
- **Worked example:** SAR 11,500.00 × 0.15 / 1.15 = SAR 1,500.00 tax; net SAR 10,000.00.
  AED 100.00 × 0.05 / 1.05 = AED 4.76 tax; net AED 95.24.

#### VAT-CALC-003 — Discounts, allowances, and deposits

- **Formula:** `taxable_base = gross_before_discount - commercial_discount`; the discount is allocated
  across lines in proportion to line net amounts, and tax is recalculated per line with CALC-001 or
  CALC-002.
- **Inputs:** Line net or gross, discount amount or percentage, discount type, tax code.
- **Rounding:** The discount is allocated to the minor unit; the last line absorbs the allocation
  residual. Tax is rounded after allocation.
- **Sign convention:** Discounts reduce the base; a post-supply discount is a negative credit note.
- **Edge cases:** A discount equal to the base gives zero tax; a discount greater than the base is
  rejected; an early-payment discount granted after supply is handled by credit note.
- **Worked example:** AED 10,000.00 net with a 5% trade discount gives a base of AED 9,500.00, tax of
  AED 475.00, and gross of AED 9,975.00. Across lines of AED 6,000.00 and AED 4,000.00, the discount
  allocates AED 300.00 and AED 200.00, giving bases of AED 5,700.00 and AED 3,800.00.

#### VAT-CALC-004 — Line-level rounding

- **Formula:** For each line `i`: `tax_i = ROUND_HALF_UP(base_i × rate_i, MINOR_UNITS(currency))`;
  `tax_total = SUM(tax_i)`.
- **Inputs:** Line bases and rates, currency, rounding scope `LINE`.
- **Rounding:** Half-up per line; no rounding at the document level beyond the sum.
- **Sign convention:** Line signs follow the document type.
- **Edge cases:** Many small lines can produce a total above or below the unrounded total by up to
  half a minor unit per line; the difference is disclosed as a rounding residual.
- **Worked example:** Three lines of AED 33.33 at 5% give AED 1.67 each and a tax total of AED 5.01;
  the unrounded total is AED 4.9995, which would round to AED 5.00 at document level.

#### VAT-CALC-005 — Document-level rounding and residual

- **Formula:** `tax_doc = ROUND_HALF_UP(SUM(base_i) × rate, MINOR_UNITS(currency))`;
  `residual = tax_doc - SUM(tax_i)`; the residual is allocated by largest remainder to the lines, or
  posted to `VAT_ROUNDING` when the scope is `DOCUMENT` and allocation is not configured.
- **Inputs:** Line bases, line tax, document tax, allocation policy.
- **Rounding:** Half-up at document level; residual at the minor unit.
- **Sign convention:** A positive residual increases the largest line; a negative residual reduces it.
- **Edge cases:** A residual of zero needs no allocation; a residual larger than one minor unit is an
  error indicating inconsistent rates; an unconfigured rounding purpose is `VAT-E-020`.
- **Worked example:** Document tax AED 5.00 against line tax AED 5.01 gives a residual of
  −AED 0.01. Allocating the AED 5.00 by largest remainder across the three lines gives AED 1.67,
  AED 1.67, and AED 1.66.

#### VAT-CALC-006 — Foreign-currency conversion

- **Formula:** `converted = ROUND_HALF_UP(amount × rate, MINOR_UNITS(target))`, where the rate is
  quoted as 1 unit of the source currency equals `rate` units of the target currency.
- **Inputs:** Amount, source and target currencies, rate, rate type, rate date.
- **Rounding:** Once, at the target currency's minor units; triangulation through the functional
  currency rounds only at the final step unless the rule pack requires intermediate rounding.
- **Sign convention:** The converted amount carries the sign of the source amount.
- **Edge cases:** An inverse rate is inverted and rounded to 12 decimals before use; a missing or
  withdrawn rate is `VAT-E-019`; a rate of zero is rejected.
- **Worked example:** USD 10,000.00 at 3.6725 AED per USD gives AED 36,725.00; 5% VAT is
  AED 1,836.25; gross is AED 38,561.25.

#### VAT-CALC-007 — Reverse charge

- **Formula:** `output_tax = ROUND_HALF_UP(base × rate, scale)`;
  `input_tax = ROUND_HALF_UP(output_tax × recoverable_percent / 100, scale)`;
  `blocked = output_tax - input_tax`; `net_cost = blocked`.
- **Inputs:** Base, customer-jurisdiction rate, recoverable percentage, currency.
- **Rounding:** Output and input each rounded once at the currency scale; blocked is the difference.
- **Sign convention:** Output and input are positive tax amounts; the posting instruction presents
  them on opposite sides.
- **Edge cases:** 0% recovery gives the full amount as cost; 100% recovery gives zero net cost; the
  supplier must not also charge VAT.
- **Worked example:** AED 10,000.00 at 5% gives output tax AED 500.00. At 60% recovery, input tax is
  AED 300.00 and blocked is AED 200.00; the net cost is AED 200.00.

#### VAT-CALC-008 — Import VAT

- **Formula:** `customs_value_total = customs_value + customs_duty + includible_freight +
  includible_insurance`; `import_vat = ROUND_HALF_UP(customs_value_total × rate, scale)`.
- **Inputs:** Customs value, duty, includible costs, rate, currency, customs evidence.
- **Rounding:** Once, at the currency scale, after the base is assembled.
- **Sign convention:** Import VAT is a positive tax amount; recovery is shown separately.
- **Edge cases:** A nil duty still gives a base equal to the customs value plus includible costs; a
  missing customs document blocks recovery; a currency conversion is done before the base is
  assembled when the customs value is in another currency.
- **Worked example:** Customs value AED 50,000.00 plus duty AED 2,500.00 gives AED 52,500.00 at 5%,
  so import VAT is AED 2,625.00.

#### VAT-CALC-009 — Recoverable and blocked input tax

- **Formula:** `recoverable = ROUND_HALF_UP(tax × recoverable_percent / 100 × business_use_percent /
  100, scale)`; `blocked = tax - recoverable`.
- **Inputs:** Input tax, recoverable percentage, business-use percentage, blocked flag, currency.
- **Rounding:** Recoverable is rounded once; blocked is the difference so the split is exact.
- **Sign convention:** Both amounts are positive; blocked is a cost, not a negative tax.
- **Edge cases:** A blocked category forces recoverable to zero; a missing tax invoice forces zero;
  business use of 0% gives zero recovery.
- **Worked example:** Input tax AED 500.00 with 60% recoverable and 100% business use gives
  recoverable AED 300.00 and blocked AED 200.00. With 50% recoverable and 80% business use,
  recoverable is AED 200.00 and blocked is AED 300.00.

#### VAT-CALC-010 — Apportionment of residual input tax

- **Formula:** `ratio = taxable_supplies / (taxable_supplies + exempt_supplies)`, rounded to six
  decimals; `recoverable = ROUND_HALF_UP(residual_input_tax × ratio, scale)`;
  `annual_adjustment = ROUND_HALF_UP(residual_input_tax_year × (final_ratio - provisional_ratio),
  scale)`.
- **Inputs:** Residual input tax, taxable and exempt supply values for the measurement period,
  method, rounding.
- **Rounding:** Ratio to six decimals; amounts to the currency scale.
- **Sign convention:** A positive adjustment increases recovery; a negative adjustment repays input
  tax.
- **Edge cases:** Zero total supplies give a zero ratio and no recovery; a special approved method
  replaces the formula; the annual adjustment uses the full-year residual tax.
- **Worked example:** Residual input tax AED 12,000.00, taxable supplies AED 900,000.00, exempt
  supplies AED 300,000.00. Ratio = 900,000 / 1,200,000 = 0.750000; recoverable = AED 9,000.00;
  blocked = AED 3,000.00.

#### VAT-CALC-011 — Capital-asset input tax adjustment

- **Formula:** `adjustment = ROUND_HALF_UP(total_input_tax × (final_percent - initial_percent) / 100
  / adjustment_period, scale)`; the first year is prorated by the configured convention.
- **Inputs:** Total input tax on the asset, initial recovery percentage, final recovery percentage,
  adjustment period in years, year index, currency.
- **Rounding:** Once per year at the currency scale.
- **Sign convention:** Positive means additional recovery; negative means repayment.
- **Edge cases:** A change below the configured de-minimis is ignored; a period of zero is
  `VAT-E-026`; the final year cannot adjust beyond the original input tax.
- **Worked example:** Input tax AED 5,000.00, initial recovery 60%, final recovery 80%, five-year
  period. Adjustment = 5,000 × 20% / 5 = AED 200.00 additional recovery per year.

#### VAT-CALC-012 — Return net position and carry-forward

- **Formula:** `net = output_tax_total - input_tax_total - credit_brought_forward`. If `net >= 0`,
  `payable = net`, `refund = 0`, `carry_forward = 0`. If `net < 0`, `credit = -net`,
  `refund = MIN(credit, refund_eligible)`, `carry_forward = credit - refund`.
- **Inputs:** Output tax, input tax, credit brought forward, refund eligibility, approval.
- **Rounding:** All components are already at the currency scale; no further rounding.
- **Sign convention:** Positive net is payable; negative net is a credit.
- **Edge cases:** A credit exactly equal to zero gives neither refund nor carry-forward; a refund
  larger than the credit is `VAT-E-031`; a carry-forward is applied to the next period before new
  input tax.
- **Worked example:** Output AED 74,000.00, input AED 68,000.00, credit brought forward AED 2,500.00:
  net = 74,000 − 68,000 − 2,500 = AED 3,500.00 payable. Output AED 12,000.00, input AED 18,000.00:
  net = −AED 6,000.00; with carry-forward only, carry-forward is AED 6,000.00.

#### VAT-CALC-013 — Rolling registration threshold

- **Formula:** `measured_value = SUM(taxable_supplies + imports)` over the trailing window ending on
  the assessment date; `excess = measured_value - threshold`; crossing date is the date the rolling
  sum first exceeds the threshold.
- **Inputs:** Transaction values by date, window length, threshold, measurement basis, currency.
- **Rounding:** Values at the currency scale; comparison in the threshold currency using a stated
  conversion.
- **Sign convention:** Taxable supplies and imports are positive; credit notes reduce the sum.
- **Edge cases:** A window with no transactions gives zero; a threshold change applies from its
  effective date; a non-resident rule overrides the threshold test.
- **Worked example:** UAE rolling 12-month taxable supplies of AED 380,000.00 against a mandatory
  threshold of AED 375,000.00 give an excess of AED 5,000.00 and a mandatory registration obligation.
  AED 200,000.00 against AED 187,500.00 voluntary and AED 375,000.00 mandatory gives voluntary
  eligibility only.

#### VAT-CALC-014 — Bad-debt relief

- **Formula:** `relief = ROUND_HALF_UP(unpaid_tax × unpaid_ratio, scale)`, where `unpaid_ratio =
  outstanding_gross / original_gross`; `reversal = -relief` when the debt is recovered.
- **Inputs:** Original gross and tax, outstanding gross, overdue period, write-off evidence, currency.
- **Rounding:** Once at the currency scale.
- **Sign convention:** Positive relief reduces output tax; a reversal increases it.
- **Edge cases:** A partially paid invoice gives relief only on the unpaid proportion; relief cannot
  exceed the original output tax; recovery after relief reverses the same amount.
- **Worked example:** Original gross AED 10,500.00 with AED 500.00 output tax, unpaid in full after
  six months: relief is AED 500.00. If AED 5,250.00 is later recovered, the reversal is AED 250.00.

### 4.3 Validation Rules

Validation rules protect the integrity of determinations and returns. They are enforced before the
business rule that depends on them.

| Validation | Rule | Applied to | Error |
|---|---|---|---|
| Money format | An amount is an exact decimal string with no exponent and no thousands separator; the scale does not exceed the currency's minor units plus four. | All money inputs | VAT-E-017 |
| Currency code | The currency is a three-letter ISO 4217 code and matches the document currency. | All amounts | VAT-E-017 |
| Date order | Document date, tax point date, and posting date are valid dates; effective-to is after effective-from. | Rule packs, determinations | VAT-E-003 |
| Rate range | A rate is between 0 and 1 inclusive, with no more than six decimals. | Rates, tax codes | VAT-E-018 |
| Category consistency | Zero, exempt, and out-of-scope categories carry a zero rate; standard and reverse-charge categories carry a positive rate. | Tax codes, lines | VAT-E-016 |
| Registration status | The registration is `Registered` and effective on the tax point date. | Determination | VAT-E-008 |
| TRN pattern | The TRN matches the jurisdiction pattern and is normalised to digits and permitted letters. | Registrations, parties | VAT-E-009 |
| Place-of-supply completeness | Supply type, customer type, and the location facts needed by the selected rule are present. | Determination | VAT-E-014 |
| Evidence completeness | The evidence named by the tax code and country pack is present before confirmation. | Determination | VAT-E-015 |
| Invoice content | Mandatory invoice fields and language requirements are present. | Invoice validation | VAT-E-021 |
| Period integrity | Periods do not overlap, have no gaps, and the due date is after the period end. | Period generation | VAT-E-003 |
| Box mapping | Every active return box has a source definition, a sign, and an amount type. | Return calculation | VAT-E-028 |
| Approval presence | The required approver, role, time, and policy are recorded before a status change that needs approval. | Approvals | VAT-E-029 |
| Exchange rate | The rate is positive, published or approved, and effective on the rate date. | Conversion | VAT-E-019 |

### 4.4 Error Catalog

Errors are business errors. The message is shown to the actor; the recovery states what the actor can
do without technical support.

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| VAT-E-001 | Country code is not a configured GCC jurisdiction or already exists. | "This country is not a valid or unique GCC VAT jurisdiction." | Select a configured jurisdiction or correct the duplicate. |
| VAT-E-002 | VAT is requested for a `NOT_IMPLEMENTED` jurisdiction. | "VAT is not implemented for this jurisdiction in the current baseline." | Record the transaction without VAT or enable the jurisdiction through an approved rule pack. |
| VAT-E-003 | No effective rule pack, invalid date range, overlapping period, or period gap. | "No single VAT rule is effective for this date." | Correct the date or ask the VAT Manager to activate the correct rule pack or period. |
| VAT-E-004 | Two rule packs overlap for one jurisdiction. | "A rule pack is already effective for part of this period." | Adjust the effective dates or withdraw the later pack. |
| VAT-E-005 | Rule pack approval is missing, self-approved, or lacks evidence. | "This rule pack must be approved by a different authorized actor." | Obtain approval from the authorized VAT Manager or Finance Controller. |
| VAT-E-006 | An effective, filed, or posted record is edited directly. | "This record is final and cannot be changed; create a correction." | Reverse or supersede through the documented correction path. |
| VAT-E-007 | Registration is missing, incomplete, or deregistration lacks a reason or final period. | "A complete VAT registration is required for this transaction." | Complete the registration data or select the correct registration. |
| VAT-E-008 | Registration is not `Registered` on the tax point date. | "The VAT registration is not active on this date." | Use the correct registration or change the tax point date. |
| VAT-E-009 | TRN is missing or does not match the jurisdiction pattern. | "The tax registration number is not valid for this jurisdiction." | Correct the TRN or obtain the certificate. |
| VAT-E-010 | Threshold is crossed without a registration obligation being raised. | "Taxable supplies exceed the registration threshold; a registration obligation is due." | Raise the obligation and apply within the configured window. |
| VAT-E-011 | Tax group is invalid: no representative, duplicate member, or member in two groups. | "The tax group membership is inconsistent." | Correct the representative or membership and obtain approval. |
| VAT-E-012 | Non-resident requires registration or a representative and none is recorded. | "A non-resident taxable person must register or appoint a representative." | Record the registration or representative evidence. |
| VAT-E-013 | Tax code is missing, duplicated, retired, or not effective. | "The tax code is not available for this date." | Select an effective code or ask for a new code. |
| VAT-E-014 | Place of supply cannot be resolved or two rules tie. | "The place of supply cannot be determined uniquely." | Supply the missing facts or correct the rule priority. |
| VAT-E-015 | Required evidence is missing, such as customs or movement evidence. | "The evidence required for this VAT treatment is missing." | Attach the evidence or accept the default treatment. |
| VAT-E-016 | Category is not allowed for the supply, direction, or recovery percentage. | "This VAT category is not valid for this transaction." | Select a permitted category or obtain an approved override. |
| VAT-E-017 | Amount, currency, or payment allocation is invalid. | "The amount or currency is not valid for this transaction." | Correct the amount, currency, or allocation. |
| VAT-E-018 | No rate is available for the category and date. | "No VAT rate is configured for this treatment." | Configure the rate in the effective rule pack. |
| VAT-E-019 | No published or approved exchange rate is available. | "No exchange rate is available for this currency and date." | Publish the rate or enter an approved manual rate. |
| VAT-E-020 | Rounding residual cannot be allocated or the rounding purpose is missing. | "The rounding difference cannot be assigned." | Configure the rounding purpose or change the rounding scope. |
| VAT-E-021 | Invoice content or language requirement is incomplete. | "The tax invoice is missing required content." | Complete the missing fields and revalidate. |
| VAT-E-022 | Credit note lacks a reference, exceeds the original, or is used to reduce a base improperly. | "The credit note is not valid against the original invoice." | Correct the reference or amount, or issue a new note. |
| VAT-E-023 | E-invoicing handoff is rejected or attempted before confirmation. | "The e-invoice was not accepted; the invoice remains open." | Correct the invoice data and hand off again. |
| VAT-E-024 | Input tax is claimed without evidence, in a blocked category, or beyond entitlement. | "This input tax is not recoverable." | Attach valid evidence, correct the category, or obtain an approved override. |
| VAT-E-025 | Residual input tax cannot be apportioned because the method or ratio is missing. | "The input tax apportionment cannot be calculated." | Configure the method and the measurement values. |
| VAT-E-026 | Capital-asset adjustment period or percentage is invalid. | "The capital-asset adjustment cannot be calculated." | Correct the asset period and recovery percentages. |
| VAT-E-027 | Bad-debt relief is claimed before the period, without write-off, or where not permitted. | "The bad-debt relief conditions are not met." | Wait for the period or attach the write-off evidence. |
| VAT-E-028 | Return box has no source, a control total differs, or a source is not posted. | "The return cannot be calculated from the available sources." | Correct the source data or the upload and recalculate. |
| VAT-E-029 | Return or amendment approval is missing, self-approved, or below the required level. | "This return needs a different approver or a higher approval level." | Obtain the required approval. |
| VAT-E-030 | A filed return or permanently closed period is amended directly. | "The filed return cannot be edited; create an amendment version." | Create an amendment version or use the adjustment period. |
| VAT-E-031 | Refund is claimed where not permitted, exceeds the credit, or lacks evidence. | "The refund claim is not eligible." | Carry the credit forward or correct the claim. |
| VAT-E-032 | Reconciliation difference is above tolerance or a break is unexplained. | "The VAT records do not reconcile." | Investigate the break, correct the source, or obtain an approved explanation. |
| VAT-E-033 | Override is self-approved, missing justification, or expired. | "The override is not approved or has expired." | Obtain a valid approval or remove the override. |
| VAT-E-034 | Intra-GCC supply lacks movement, registration, or threshold evidence. | "The intra-GCC supply evidence is incomplete." | Attach the movement or registration evidence. |
| VAT-E-035 | Filing is rejected by the authority or lacks acknowledgement. | "The filing was not accepted by the tax authority." | Correct the return and resubmit or record the manual filing evidence. |

---

## 5. Algorithms

Algorithms are written in neutral pseudocode. Money keeps its currency; adding different currencies is
an error. `ROUND_HALF_UP(x, c)` rounds to `c` decimals, ties away from zero. Every algorithm states
its rounding points and raises the business errors defined in §4.4.

### 5.1 VAT-ALG-001 — Resolve the applicable rule pack

```text
ALGORITHM VAT-ALG-001 — Resolve the applicable rule pack

INPUT:
  jurisdiction_id: uuid
  tax_point_date: date
  tax_category: enum(STANDARD|ZERO|EXEMPT|OUT_OF_SCOPE|REVERSE_CHARGE|IMPORT)
OUTPUT:
  rule_pack: VatRulePack
  rate: VatRate

PRECONDITIONS:
  - jurisdiction_id refers to a TaxJurisdiction record.
  - tax_point_date is a valid calendar date.

POSTCONDITIONS:
  - rule_pack.status = Effective.
  - rule_pack.effective_from <= tax_point_date < rule_pack.effective_to (or effective_to is null).
  - rate belongs to rule_pack and its category equals tax_category.

STEPS:
  1. LET jurisdiction := READ TaxJurisdiction WHERE jurisdiction_id = jurisdiction_id
  2. IF jurisdiction is null THEN RAISE VAT-E-001
  3. IF jurisdiction.vat_status = NOT_IMPLEMENTED THEN RAISE VAT-E-002
  4. LET candidates := ALL VatRulePack WHERE
       jurisdiction_id = jurisdiction_id
       AND status = Effective
       AND effective_from <= tax_point_date
       AND (effective_to is null OR tax_point_date < effective_to)
  5. IF COUNT(candidates) = 0 THEN RAISE VAT-E-003
  6. IF COUNT(candidates) > 1 THEN RAISE VAT-E-004
  7. LET rule_pack := the single candidate
  8. LET rates := ALL VatRate WHERE rule_pack_id = rule_pack.rule_pack_id
                  AND tax_category = tax_category
                  AND effective_from <= tax_point_date
                  AND (effective_to is null OR tax_point_date < effective_to)
  9. IF COUNT(rates) = 0 THEN RAISE VAT-E-018
 10. IF COUNT(rates) > 1 THEN
       LET rate := the rate WHERE is_default = true
       IF no such rate THEN RAISE VAT-E-004
     ELSE LET rate := rates[1]
 11. RETURN rule_pack, rate

ERRORS:
  - VAT-E-001 jurisdiction unknown
  - VAT-E-002 jurisdiction not implemented
  - VAT-E-003 no effective pack
  - VAT-E-004 overlapping packs or ambiguous default rate
  - VAT-E-018 no rate for the category
```

**Worked example.** A UAE sales invoice has a tax point of 2026-11-15 and a standard category. Three
UAE packs exist: v1 effective 2018-01-01 to 2022-12-31, v2 effective 2023-01-01 to 2025-12-31, and v3
effective 2026-01-01 with no end date. Step 4 returns only v3; step 8 returns its 5% standard rate;
the determination records pack v3 and rate 5%. A tax point of 2022-06-30 returns v1, not v3, even
though v3 was authored later.

### 5.2 VAT-ALG-002 — Determine taxability and place of supply

```text
ALGORITHM VAT-ALG-002 — Determine taxability and place of supply

INPUT:
  determination_facts: object        // legal entity, party, countries, supply type, customer type
  tax_point_date: date
  lines: list<LineFacts>             // description, net or gross, tax code, evidence
  rule_pack: VatRulePack
OUTPUT:
  treated_lines: list<TreatedLine>   // category, place_of_supply_country, rule, evidence_status
  determination_outcome: enum(DOMESTIC_CHARGE|ZERO_RATED|EXEMPT|OUT_OF_SCOPE|REVERSE_CHARGE|IMPORT)

PRECONDITIONS:
  - rule_pack is Effective on the tax point date.
  - Every line names a tax code that belongs to the rule pack's jurisdiction.

POSTCONDITIONS:
  - Every line has exactly one place-of-supply rule and one category.
  - A line whose evidence is missing is not confirmed as zero-rated or exempt.

STEPS:
  1. FOR EACH line IN lines:
       2. LET code := READ TaxCode WHERE tax_code_id = line.tax_code_id
       3. IF code is null OR code.status <> Active OR NOT EFFECTIVE(code, tax_point_date)
            THEN RAISE VAT-E-013
       4. LET candidates := ALL PlaceOfSupplyRule WHERE
              jurisdiction_id = rule_pack.jurisdiction_id
              AND supply_type = determination_facts.supply_type
              AND customer_type IN (determination_facts.customer_type, BOTH)
              AND EFFECTIVE(rule, tax_point_date)
              AND CONDITION_TRUE(rule.condition_expression, determination_facts)
       5. IF COUNT(candidates) = 0 THEN RAISE VAT-E-014
       6. LET max_priority := MAX(candidates.priority)
       7. LET top := candidates WHERE priority = max_priority
       8. IF COUNT(top) > 1 THEN RAISE VAT-E-014
       9. LET pos_country := APPLY(top[1].location_test, determination_facts)
      10. IF pos_country is null THEN RAISE VAT-E-014
      11. LET category := code.tax_category
      12. IF pos_country <> rule_pack.jurisdiction_id THEN
            IF category = STANDARD THEN
              IF line.evidence_complete AND EXPORT_RULE_APPLIES(top[1])
                THEN LET category := ZERO
                ELSE LET category := STANDARD; FLAG line REVIEW_REQUIRED
      13. IF category IN (ZERO, EXEMPT) AND NOT line.evidence_complete THEN
            RAISE VAT-E-015
      14. IF category = REVERSE_CHARGE AND supplier_registered_in(pos_country)
            THEN RAISE VAT-E-016
      15. LET treated_line := line WITH category, pos_country, top[1].rule_id, evidence_status
      16. APPEND treated_line TO treated_lines
  17. LET determination_outcome := DERIVE_OUTCOME(treated_lines, rule_pack.jurisdiction_id)
  18. RETURN treated_lines, determination_outcome

ERRORS:
  - VAT-E-013 tax code invalid or not effective
  - VAT-E-014 place of supply unresolved or tied
  - VAT-E-015 evidence missing
  - VAT-E-016 category not allowed
```

**Worked example.** A UAE supplier invoices a registered Saudi customer for consulting services of
AED 50,000.00. The tax code is an out-of-scope services code with the customer-location rule. Step 9
returns `SA`; the UAE line is out of scope for UAE output tax, the Saudi customer applies the
reverse-charge rule at 15% under its own registration, and the determination records the customer TRN
as evidence. A second line of UAE-domestic goods returns `AE` and remains standard-rated at 5%.

### 5.3 VAT-ALG-003 — Calculate VAT on a document

```text
ALGORITHM VAT-ALG-003 — Calculate VAT on a document

INPUT:
  lines: list<CalcLine>              // net or gross, discount, tax code, rate
  tax_inclusive: bool
  rounding_scope: enum(LINE|DOCUMENT)
  currency: string(3)
OUTPUT:
  calculated_lines: list<CalcResult> // base, tax, gross, residual share
  totals: object                     // base_total, tax_total, gross_total, residual

PRECONDITIONS:
  - Every line has a non-negative amount in the document currency.
  - Every rate is effective and between 0 and 1.

POSTCONDITIONS:
  - For every line: base + tax = gross (inclusive) or net + tax = gross (exclusive).
  - totals.tax_total = SUM(calculated_lines.tax) + residual.
  - totals.gross_total = totals.base_total + totals.tax_total.

STEPS:
  1. LET scale := MINOR_UNITS(currency)
  2. FOR EACH line IN lines:
       3. LET discount := ALLOCATE_DISCOUNT(line, lines)   // proportional, minor-unit exact
       4. IF tax_inclusive THEN
              LET gross := line.amount - discount
              LET tax := ROUND_HALF_UP(gross × line.rate / (1 + line.rate), scale)
              LET base := gross - tax
          ELSE
              LET base := line.amount - discount
              LET tax := ROUND_HALF_UP(base × line.rate, scale)
              LET gross := base + tax
       5. APPEND CalcResult{base, tax, gross, residual_share: 0} TO calculated_lines
  6. LET base_total := SUM(calculated_lines.base)
  7. LET tax_total := SUM(calculated_lines.tax)
  8. LET residual := 0
  9. IF rounding_scope = DOCUMENT THEN
       10. LET document_rate := UNIQUE_RATE(lines)
       11. IF document_rate is null THEN RAISE VAT-E-018
       12. LET document_tax := IF tax_inclusive
              THEN ROUND_HALF_UP((base_total + tax_total) × document_rate / (1 + document_rate), scale)
              ELSE ROUND_HALF_UP(base_total × document_rate, scale)
       13. LET residual := document_tax - tax_total
       14. IF residual <> 0 THEN
              ALLOCATE_LARGEST_REMAINDER(calculated_lines, residual)
              LET tax_total := document_tax
  15. LET gross_total := base_total + tax_total
  16. RETURN calculated_lines, {base_total, tax_total, gross_total, residual}

ERRORS:
  - VAT-E-017 invalid amount or currency
  - VAT-E-018 missing or ambiguous rate
  - VAT-E-020 residual cannot be allocated
```

**Worked example (exclusive, per line).** Three lines of AED 33.33 at 5%: each tax is
`ROUND_HALF_UP(33.33 × 0.05, 2) = 1.67`; base total is AED 99.99, tax total AED 5.01, gross
AED 105.00, residual AED 0.00 under line rounding. Under document rounding, `ROUND_HALF_UP(99.99 ×
0.05, 2) = 5.00`; the residual is −0.01, allocated as 1.67, 1.67, 1.66.

**Worked example (inclusive).** A UAE invoice grosses AED 10,500.00 at 5%. The tax is
`ROUND_HALF_UP(10,500.00 × 0.05 / 1.05, 2) = 500.00` and the base is AED 10,000.00. Three gross lines
of AED 35.00 each produce tax of AED 1.67 each (AED 5.01 in total); document rounding gives
`ROUND_HALF_UP(105.00 × 0.05 / 1.05, 2) = 5.00` and a residual of −0.01.

### 5.4 VAT-ALG-004 — Reverse charge and import VAT

```text
ALGORITHM VAT-ALG-004 — Reverse charge and import VAT

INPUT:
  purchase_type: enum(DOMESTIC|REVERSE_CHARGE|IMPORT)
  base: money
  rate: decimal(9,6)
  recoverable_percent: decimal(5,2)
  customs_value: money                 // IMPORT only
  customs_duty: money                  // IMPORT only
  includible_costs: list<money>        // IMPORT only
OUTPUT:
  output_tax: money
  input_tax: money
  blocked_tax: money
  net_cost: money

PRECONDITIONS:
  - base.currency = output currency and all import components share it.
  - For REVERSE_CHARGE, the supplier is not registered in the customer's jurisdiction.
  - For IMPORT, customs evidence exists.

POSTCONDITIONS:
  - output_tax >= 0; input_tax + blocked_tax = output_tax.
  - net_cost = blocked_tax.

STEPS:
  1. LET scale := MINOR_UNITS(base.currency)
  2. IF purchase_type = DOMESTIC THEN
       3. LET output_tax := 0
       4. LET input_tax := ROUND_HALF_UP(base.amount × rate × recoverable_percent / 100, scale)
       5. LET blocked_tax := ROUND_HALF_UP(base.amount × rate, scale) - input_tax
  6. ELSE IF purchase_type = REVERSE_CHARGE THEN
       7. LET output_tax := ROUND_HALF_UP(base.amount × rate, scale)
       8. LET input_tax := ROUND_HALF_UP(output_tax × recoverable_percent / 100, scale)
       9. LET blocked_tax := output_tax - input_tax
 10. ELSE IF purchase_type = IMPORT THEN
      11. LET import_base := customs_value + customs_duty + SUM(includible_costs)
      12. IF customs_value is null OR customs_duty is null THEN RAISE VAT-E-015
      13. LET output_tax := ROUND_HALF_UP(import_base × rate, scale)
      14. LET input_tax := ROUND_HALF_UP(output_tax × recoverable_percent / 100, scale)
      15. LET blocked_tax := output_tax - input_tax
 16. ELSE RAISE VAT-E-016
 17. LET net_cost := blocked_tax
 18. RETURN output_tax, input_tax, blocked_tax, net_cost

ERRORS:
  - VAT-E-015 missing customs evidence
  - VAT-E-016 invalid purchase type or supplier registration
```

**Worked example (reverse charge).** A UAE customer buys services of AED 10,000.00 from a non-resident
supplier at 5% with 60% recovery. Output tax is AED 500.00; input tax is
`ROUND_HALF_UP(500.00 × 0.60, 2) = 300.00`; blocked tax is AED 200.00; net cost is AED 200.00.

**Worked example (import).** Customs value AED 50,000.00 plus duty AED 2,500.00 gives an import base
of AED 52,500.00. At 5%, import VAT is AED 2,625.00; with 100% recovery, input tax is AED 2,625.00 and
blocked tax is AED 0.00.

### 5.5 VAT-ALG-005 — Input tax recovery and apportionment

```text
ALGORITHM VAT-ALG-005 — Input tax recovery and apportionment

INPUT:
  input_lines: list<InputLine>       // tax, recoverable_percent, use enum(DIRECT_TAXABLE|DIRECT_EXEMPT|RESIDUAL), blocked
  currency: string(3)
  period: VatPeriod
  method: enum(TURNOVER_RATIO|SPECIAL_METHOD|DIRECT_ONLY)
  taxable_supplies: money
  exempt_supplies: money
OUTPUT:
  recoverable_total: money
  blocked_total: money
  ratio: decimal(9,6)

PRECONDITIONS:
  - All input lines share the period currency.
  - The method is approved and configured for the registration.

POSTCONDITIONS:
  - recoverable_total + blocked_total = SUM(input_lines.tax).
  - 0 <= ratio <= 1.

STEPS:
  1. LET scale := MINOR_UNITS(currency)
  2. LET recoverable_total := 0
  3. LET blocked_total := 0
  4. LET residual_tax := 0
  5. FOR EACH line IN input_lines:
       6. IF line.blocked = true THEN
              LET blocked_total := blocked_total + line.tax
       7. ELSE IF line.use = DIRECT_TAXABLE THEN
              LET recoverable_total := recoverable_total + line.tax
       8. ELSE IF line.use = DIRECT_EXEMPT THEN
              LET blocked_total := blocked_total + line.tax
       9. ELSE IF line.use = RESIDUAL THEN
              LET residual_tax := residual_tax + line.tax
 10. IF method = TURNOVER_RATIO THEN
       11. IF taxable_supplies + exempt_supplies = 0 THEN LET ratio := 0
           ELSE LET ratio := ROUND_HALF_UP(taxable_supplies / (taxable_supplies + exempt_supplies), 6)
 12. ELSE IF method = SPECIAL_METHOD THEN
       13. LET ratio := APPLY_APPROVED_FORMULA(period, method)   // approval reference recorded
 14. ELSE LET ratio := 0
 15. LET residual_recoverable := ROUND_HALF_UP(residual_tax × ratio, scale)
 16. LET recoverable_total := recoverable_total + residual_recoverable
 17. LET blocked_total := blocked_total + (residual_tax - residual_recoverable)
 18. RETURN recoverable_total, blocked_total, ratio

ERRORS:
  - VAT-E-024 input tax not recoverable
  - VAT-E-025 method or measurement values missing
```

**Worked example.** Directly attributable input tax on taxable activity is AED 4,000.00; directly
attributable input tax on exempt activity is AED 1,500.00; residual input tax is AED 12,000.00.
Taxable supplies are AED 900,000.00 and exempt supplies AED 300,000.00, so the ratio is 0.750000.
Residual recovery is AED 9,000.00; recoverable total is AED 13,000.00; blocked total is
AED 4,500.00 (1,500.00 direct plus 3,000.00 residual). The total input tax of AED 17,500.00 is fully
accounted for.

### 5.6 VAT-ALG-006 — Capital-asset input tax adjustment

```text
ALGORITHM VAT-ALG-006 — Capital-asset input tax adjustment

INPUT:
  asset: object                      // input_tax, initial_percent, final_percent, asset_type, first_year
  year_index: int                    // 1..adjustment_period
  adjustment_period: int             // 5 movable, 10 immovable unless the pack states otherwise
  de_minimis_percent: decimal(5,2)
OUTPUT:
  adjustment: InputTaxAdjustment

PRECONDITIONS:
  - asset.input_tax is positive and at the same currency scale.
  - 1 <= year_index <= adjustment_period.

POSTCONDITIONS:
  - adjustment.adjustment_type = CAPITAL_ASSET.
  - ABS(adjustment.amount) <= asset.input_tax.

STEPS:
  1. IF adjustment_period <= 0 THEN RAISE VAT-E-026
  2. LET delta_percent := asset.final_percent - asset.initial_percent
  3. IF ABS(delta_percent) < de_minimis_percent THEN
       4. RETURN adjustment WITH amount = 0 and reason = "below de minimis"
  5. LET scale := MINOR_UNITS(asset.input_tax.currency)
  6. LET yearly := asset.input_tax.amount × delta_percent / 100 / adjustment_period
  7. IF asset.first_year AND year_index = 1 THEN
       8. LET yearly := yearly × FIRST_YEAR_FRACTION(asset)   // configured convention
  9. LET amount := ROUND_HALF_UP(yearly, scale)
 10. RETURN InputTaxAdjustment{type: CAPITAL_ASSET, amount, basis: asset.input_tax,
        previous_percent: asset.initial_percent, final_percent: asset.final_percent,
        reason: "annual capital-asset adjustment"}

ERRORS:
  - VAT-E-026 invalid period, percentage, or asset data
```

**Worked example.** Input tax of AED 5,000.00 was recovered at 60% in the acquisition year. The
asset's taxable use rises to 80% and the adjustment period is five years. The delta is 20 percentage
points, so the yearly adjustment is `5,000.00 × 20 / 100 / 5 = 200.00` additional recovery. In the
acquisition year only, if the configured convention is half-year, the first-year adjustment is
AED 100.00.

### 5.7 VAT-ALG-007 — Aggregate a VAT return

```text
ALGORITHM VAT-ALG-007 — Aggregate a VAT return

INPUT:
  period: VatPeriod
  registration: VatRegistration
  determinations: list<TaxDetermination>   // status = Posted
  adjustments: list<InputTaxAdjustment>    // status = Approved
  credit_brought_forward: money
  refund_policy: enum(CARRY_FORWARD_ONLY|REFUND_ON_APPLICATION|OFFSET_AND_REFUND)
OUTPUT:
  vat_return: VatReturn
  box_lines: list<VatReturnLine>

PRECONDITIONS:
  - period.status IN (Open, ReturnPrepared).
  - Every determination belongs to the registration and its tax point is within the period.
  - Where the registration is a tax group, only representative-member and member group supplies are
    included, and intra-group supplies are excluded.

POSTCONDITIONS:
  - SUM(box tax) reconciles to output and input totals.
  - output_total - input_total - credit_brought_forward = net_position.

STEPS:
  1. LET boxes := ALL ReturnBoxDefinition WHERE rule_pack_id = period.rule_pack_id
  2. FOR EACH determination IN determinations:
       3. IF determination.tax_point_date < period.period_start
             OR determination.tax_point_date > period.period_end THEN CONTINUE
       4. FOR EACH line IN determination.lines:
             5. LET box := MAP_TO_BOX(line, determination.source_module, determination.customer_type)
             6. ACCUMULATE box.value_amount += line.net_amount
             7. ACCUMULATE box.tax_amount += line.tax_amount
             8. ACCUMULATE box.source_count += 1
  9. FOR EACH adjustment IN adjustments:
      10. LET box := MAP_ADJUSTMENT_TO_BOX(adjustment.adjustment_type)
      11. ACCUMULATE box.tax_amount += adjustment.adjustment_amount
      12. ACCUMULATE box.source_count += 1
 13. LET output_total := SUM(box.tax_amount WHERE box.direction = OUTPUT)
 14. LET input_total := SUM(box.tax_amount WHERE box.direction = INPUT)
 15. LET net := output_total - input_total - credit_brought_forward.amount
 16. IF net >= 0 THEN
         LET payable := net; LET refund := 0; LET carry := 0
     ELSE
         LET credit := -net
         LET refund := IF refund_policy = CARRY_FORWARD_ONLY THEN 0 ELSE REFUND_ELIGIBLE(credit)
         LET carry := credit - refund
 17. LET box_lines := BUILD_LINES(boxes)
 18. RETURN VatReturn{box_totals: box_lines, output_tax_total, input_tax_total,
        credit_brought_forward, net_position: net, refund_claimed: refund, carry_forward: carry},
        box_lines

ERRORS:
  - VAT-E-028 unposted source, missing box, or control-total mismatch
  - VAT-E-031 refund not eligible
```

**Worked example.** A UAE quarterly return has standard-rated supplies of AED 1,200,000.00 (output
AED 60,000.00), zero-rated supplies of AED 300,000.00 (no tax), exempt supplies of AED 100,000.00 (no
tax), reverse-charge purchases of AED 80,000.00 (self-assessed output AED 4,000.00 and input
AED 4,000.00), imports of AED 200,000.00 (import VAT AED 10,000.00), domestic recoverable input tax of
AED 45,000.00, apportioned residual input tax of AED 9,000.00, and a credit brought forward of
AED 2,500.00. Output total is AED 74,000.00; input total is AED 68,000.00; net position is
AED 3,500.00 payable; refund and carry-forward are both zero.

### 5.8 VAT-ALG-008 — Reconcile VAT control accounts

```text
ALGORITHM VAT-ALG-008 — Reconcile VAT control accounts

INPUT:
  period: VatPeriod
  registration: VatRegistration
  gl_balances: list<object>          // account_purpose, amount
  return_totals: object              // output_tax, input_tax, blocked_tax, net
  tolerance: money
OUTPUT:
  reconciliation: VatReconciliation
  breaks: list<object>

PRECONDITIONS:
  - The return is Calculated or Approved.
  - Ledger balances are as of the period end.

POSTCONDITIONS:
  - difference = gl_amount - vat_amount per purpose.
  - A break exists for every purpose whose ABS(difference) > tolerance.

STEPS:
  1. LET breaks := []
  2. LET purposes := {OUTPUT_TAX, INPUT_TAX, BLOCKED_TAX, NET_LIABILITY}
  3. FOR EACH purpose IN purposes:
       4. LET gl := SUM(gl_balances.amount WHERE account_purpose = purpose)
       5. LET vat := VALUE_FROM_RETURN(return_totals, purpose)
       6. LET difference := gl - vat
       7. IF ABS(difference) > tolerance.amount THEN
              APPEND Break{purpose, gl, vat, difference, age_days: 0} TO breaks
  8. LET status := IF COUNT(breaks) = 0 THEN Reconciled ELSE InProgress
  9. RETURN VatReconciliation{type: GL_CONTROL, difference: SUM(breaks.difference),
        tolerance, break_count: COUNT(breaks), status, exceptions: breaks}, breaks

ERRORS:
  - VAT-E-032 reconciliation break above tolerance
```

**Worked example.** The ledger output tax purpose shows AED 74,000.00 and the return reports
AED 74,000.00: difference AED 0.00, no break. The ledger input tax purpose shows AED 68,250.00 against
a return input total of AED 68,000.00: difference AED 250.00, which is above the AED 0.01 tolerance;
one break is created and the reconciliation remains `InProgress` until the AED 250.00 is explained or
corrected.

### 5.9 VAT-ALG-009 — Treat an intra-GCC supply

```text
ALGORITHM VAT-ALG-009 — Treat an intra-GCC supply

INPUT:
  origin_country: string(2)
  destination_country: string(2)
  goods_or_services: enum(GOODS|SERVICES)
  customer_registered: bool
  customer_country: string(2)
  value: money
  movement_evidence: list<object>
  supply_without_initial_transport: bool
  pack: VatRulePack
OUTPUT:
  treatment: enum(ZERO_RATED_EXPORT|REVERSE_CHARGE|DESTINATION_VAT|OUT_OF_SCOPE|PENDING)
  gcc_supply_status: enum(EvidencePending|Complete)
  framework_amendment_applied: bool

PRECONDITIONS:
  - origin_country and destination_country are GCC member states and differ.
  - The supplier is registered in the origin country.
  - value is expressed in the pack's threshold currency, or is converted before the threshold test.

POSTCONDITIONS:
  - A goods supply with no movement evidence is never Complete and never zero-rated.
  - A supply to a non-registered customer applies the configured threshold rule.

STEPS:
  1. IF origin_country = destination_country THEN RAISE VAT-E-034
  2. LET framework_amendment_applied := false
  3. IF goods_or_services = GOODS THEN
       4. IF COUNT(movement_evidence) > 0 THEN
              LET treatment := ZERO_RATED_EXPORT
              LET status := Complete
          ELSE IF supply_without_initial_transport THEN
              LET treatment := PENDING
              LET status := EvidencePending
          ELSE
              LET treatment := PENDING
              LET status := EvidencePending
  5. ELSE IF customer_registered = true THEN
       6. LET treatment := pack.intra_gcc_b2b_service_treatment   // REVERSE_CHARGE or OUT_OF_SCOPE
       7. LET status := Complete
  8. ELSE
       9. IF value.amount > pack.non_registered_customer_threshold.amount THEN
             LET treatment := DESTINATION_VAT
          ELSE
             LET treatment := OUT_OF_SCOPE
      10. LET status := Complete
 11. IF supply_without_initial_transport AND COUNT(movement_evidence) > 0 THEN
      12. LET framework_amendment_applied := true
      13. LET treatment := pack.later_movement_treatment   // zero-rated export or adjustment route
 14. IF treatment = ZERO_RATED_EXPORT AND COUNT(movement_evidence) = 0 THEN
      15. LET treatment := PENDING; LET status := EvidencePending
 16. RETURN treatment, status, framework_amendment_applied

ERRORS:
  - VAT-E-034 missing movement, registration, or threshold evidence
```

**Worked example.** A UAE supplier sells goods of AED 100,000.00 to a registered Saudi customer and
the goods move to Saudi Arabia with a customs declaration. The UAE treatment is zero-rated export;
the Saudi customer accounts for import VAT at 15% on the customs value (SAR 100,000.00 gives
SAR 15,000.00). A consulting supply of AED 50,000.00 to the same customer is an intra-GCC B2B service;
the UAE pack treats it as out of scope and the Saudi customer applies reverse charge at 15%
(SAR 7,500.00). A supply of SAR 8,000.00 to a non-registered Saudi customer is below the SAR 10,000
threshold and is treated as out of scope; SAR 12,000.00 is above it and is treated as destination VAT
under the pack.

---

## 6. End-to-End Processes

Processes show how the capabilities combine. Each process names its actors, trigger, steps, business
outcomes, exceptions, and evidence. No process posts a journal from this module; where a posting is
described, it is performed by ACR or ACP.

### 6.1 VAT-PROC-001 — Determine and post VAT on a customer invoice

- **Purpose:** Produce a correct, evidenced sales tax determination and let ACR post the invoice once.
- **Actors:** ACR Specialist, VAT Accountant, VAT Manager.
- **Trigger:** A sales invoice or credit note is ready for tax.
- **Steps:**
  1. ACR submits the document facts through `EXT-VAT-ACR-01`.
  2. VAT resolves the rule pack for the tax point date (VAT-ALG-001).
  3. VAT determines taxability and place of supply per line (VAT-ALG-002).
  4. VAT calculates tax and rounding (VAT-ALG-003), including discounts and currency.
  5. VAT validates invoice content against the country pack (VAT-FR-024).
  6. VAT returns the determination, tax lines, totals, and posting instruction.
  7. ACR applies the returned amounts without recalculation and posts the invoice.
  8. ACR publishes the invoice-posted event; VAT marks the determination `Posted`.
  9. VAT hands the invoice data to e-invoicing where configured (VAT-FR-026).
- **Outcome:** One `Posted` determination, one ACR invoice, and one e-invoicing handoff where required.
- **Exceptions:** Missing customer TRN holds the determination; a place-of-supply tie blocks it; a
  rejected e-invoice leaves the handoff open.
- **Evidence:** Determination snapshot, invoice content validation, customer TRN evidence, approval
  where an override was used.
- **Worked path:** A UAE invoice of AED 10,000.00 at 5% returns tax AED 500.00 and gross
  AED 10,500.00. ACR posts a receivable of AED 10,500.00, revenue of AED 10,000.00, and output tax of
  AED 500.00.

### 6.2 VAT-PROC-002 — Determine and post VAT on a supplier invoice with reverse charge

- **Purpose:** Recover only entitled input tax and self-assess reverse-charge output tax correctly.
- **Actors:** ACP Specialist, VAT Accountant, Tax Accountant (Reviewer).
- **Trigger:** A supplier invoice, import declaration, or reverse-charge purchase is ready for tax.
- **Steps:**
  1. ACP submits the purchase facts through `EXT-VAT-ACP-01`.
  2. VAT resolves the rule pack and classifies the purchase as domestic, reverse charge, or import.
  3. VAT calculates tax and the recoverable/blocked split (VAT-ALG-004).
  4. VAT checks the blocked categories and any override (VAT-FR-029).
  5. VAT returns the determination and the posting instruction, including both reverse-charge
     components where applicable.
  6. ACP posts the invoice with the returned split.
  7. ACP publishes the invoice-posted event; VAT marks the determination `Posted`.
  8. A reviewer validates any `REVIEW_REQUIRED` line before the period return is calculated.
- **Outcome:** A `Posted` purchase determination with correct input tax and, where applicable,
  self-assessed output tax.
- **Exceptions:** No valid tax invoice gives zero recovery; a blocked category gives zero recovery; a
  missing customs document blocks import recovery.
- **Evidence:** Supplier tax invoice, customs declaration, override approval, blocked-category
  analysis.
- **Worked path:** A domestic invoice of AED 10,000.00 at 5% gives recoverable AED 500.00. A
  non-resident service invoice of AED 10,000.00 at 5% with 60% recovery gives output AED 500.00,
  recoverable input AED 300.00, and blocked input AED 200.00.

### 6.3 VAT-PROC-003 — Prepare, approve, and file a VAT return

- **Purpose:** File an accurate, reconciled, properly approved return by the statutory due date.
- **Actors:** VAT Accountant, VAT Manager, Finance Controller, Filing Officer.
- **Trigger:** Period end or the filing calendar due date.
- **Steps:**
  1. VAT generates or confirms the period and due date (VAT-FR-036).
  2. VAT aggregates the boxes from Posted determinations and approved adjustments (VAT-ALG-007).
  3. VAT computes the net position, refund, and carry-forward (VAT-FR-038).
  4. VAT reconciles the return to the ledger and to source determinations (VAT-FR-043, VAT-FR-044).
  5. The VAT Accountant resolves or explains breaks; the VAT Manager reviews.
  6. The VAT Manager approves; a second approver is required above the configured threshold.
  7. The Filing Officer files through the portal or exports for manual filing and records the
     acknowledgement.
  8. VAT records payment, penalties, and filing evidence; the period is closed after reconciliation.
- **Outcome:** A `Filed` return version, a `TaxAuthorityFiling` record, and signed-off reconciliations.
- **Exceptions:** An unresolved break blocks approval; a rejected filing returns the return to
  `Approved`; a late filing records the penalty and reason.
- **Evidence:** Return version, box drill-downs, reconciliation sign-offs, acknowledgement, payment
  receipt.
- **Worked path:** Output AED 74,000.00, input AED 68,000.00, credit brought forward AED 2,500.00,
  net AED 3,500.00 payable. The return is approved by a second actor, filed, paid, and reconciled with
  zero difference.

### 6.4 VAT-PROC-004 — Annual input tax apportionment and capital-asset adjustment

- **Purpose:** Correct provisional input tax recovery at year end and adjust capital assets.
- **Actors:** VAT Accountant, VAT Manager, Finance Controller.
- **Trigger:** End of the tax year or a change in taxable use.
- **Steps:**
  1. VAT collects the year's residual input tax and the final taxable and exempt supply values.
  2. VAT computes the final ratio and compares it with the provisional ratio used in the periods
     (VAT-ALG-005).
  3. VAT computes the annual adjustment and routes it to the final period (VAT-FR-030).
  4. VAT identifies capital assets with a use change and computes each annual adjustment
     (VAT-ALG-006).
  5. The VAT Manager approves and the return includes the adjustments.
  6. The evidence pack records the ratio, the values, the approvals, and the asset schedule.
- **Outcome:** Approved `InputTaxAdjustment` records applied to the return and reflected in the
  recoverable and blocked totals.
- **Exceptions:** A ratio with zero total supplies gives no recovery; a missing method blocks the
  adjustment; an adjustment above the threshold needs Finance Controller approval.
- **Evidence:** Apportionment working paper, asset register extract, approval, return line.
- **Worked path:** Residual input tax AED 12,000.00 at a 75% final ratio gives AED 9,000.00
  recoverable and AED 3,000.00 blocked. A capital asset with AED 5,000.00 input tax moving from 60% to
  80% recovery over five years gives AED 200.00 additional recovery.

### 6.5 VAT-PROC-005 — Intra-GCC goods supply with movement evidence

- **Purpose:** Zero-rate an intra-GCC goods supply only with evidence and report it correctly.
- **Actors:** ACR Specialist, VAT Accountant, ACP Specialist (for inbound).
- **Trigger:** A sale of goods to a customer in another GCC member state.
- **Steps:**
  1. ACR submits the invoice with the destination country and customer registration.
  2. VAT classifies the supply as intra-GCC goods (VAT-ALG-009).
  3. VAT checks the customer registration and the SAR 10,000 threshold where the customer is not
     registered.
  4. The shipping evidence and customs declaration are attached.
  5. VAT completes the `GccSupply` record and returns the zero-rated treatment.
  6. If the goods were supplied without initial transport and moved later, VAT records the 2026
     amendment route.
  7. The return reports the supply in the intra-GCC boxes, and the register reconciles.
- **Outcome:** A `Complete` intra-GCC supply, zero-rated in the origin state, and an inbound import
  obligation for the customer.
- **Exceptions:** Missing movement evidence leaves the supply `EvidencePending` and blocks
  zero-rating; a non-registered customer above the threshold is treated as destination VAT; a later
  movement with no evidence remains open.
- **Evidence:** Customs declaration, transport document, customer TRN, threshold calculation.
- **Worked path:** UAE goods of AED 100,000.00 to a registered Saudi customer with customs evidence:
  UAE output is zero-rated; the Saudi customer accounts for SAR 15,000.00 import VAT at 15% on a
  SAR 100,000.00 customs value.

### 6.6 VAT-PROC-006 — Amend a filed return and claim a refund

- **Purpose:** Correct a filed return without editing it and recover an eligible credit.
- **Actors:** VAT Accountant, VAT Manager, Finance Controller.
- **Trigger:** A discovered error, a late credit note, an authority assessment, or a refund decision.
- **Steps:**
  1. VAT identifies the affected period, boxes, and determinations.
  2. VAT creates a new return version with the correction reason and corrected boxes (VAT-FR-040).
  3. The approval policy determines the approvers; an amendment above the threshold needs the Finance
     Controller.
  4. The amendment is filed and the original version remains readable.
  5. If the corrected position is a credit, VAT applies the refund policy and any offset before a cash
     refund (VAT-FR-041).
  6. VAT records the authority decision, payment, and evidence, and reconciles the amendment.
- **Outcome:** A filed amendment, an approved refund or carry-forward, and a complete audit trail.
- **Exceptions:** A permanently closed period with no adjustment period is rejected; a refund above
  the credit is rejected; an unresolved reconciliation break holds the claim.
- **Evidence:** Original and amended returns, correction reason, approvals, authority decision,
  refund or offset reference.
- **Worked path:** A credit of AED 6,000.00 with an approved offset of AED 4,000.00 leaves
  AED 2,000.00 refunded in cash and nothing carried forward.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: ACR and ACP, whose contracts are defined in §7.2. Optional peers: GNL, UEI,
and ZAT, whose contracts are defined in §7.3 and whose degraded modes are defined in §7.7. Every
external entity is defined as a local view in §2.2, every interface has a local stub and conformance
scenarios in §7.8, and every shared convention is restated in §1.7.

#### 7.1.1 What this module owns

VAT owns jurisdiction and rule-pack definitions, rates, tax codes, place-of-supply rules, taxable
persons, registrations, tax groups, determinations and tax lines, input tax adjustments, intra-GCC
supply records, VAT periods, returns and return lines, reconciliations, filing records, e-invoicing
handoff records, and overrides. It is the system of record for the VAT treatment and the compliance
evidence, not for the accounting entries.

#### 7.1.2 What this module reads or snapshots

VAT reads legal entities, ledgers, periods, and account purposes from the GNL boundary; customers and
suppliers from business partner master data; exchange rates from the currency capability; invoices
from ACR and ACP; e-invoice status from UEI and ZAT; approvals from governance; and acknowledgements from
the tax authority. It snapshots the values that later decisions depend on: the rule pack, rate, tax
code, place-of-supply rule, party TRN and registration status, exchange rate, and calculated amounts.

#### 7.1.3 Boundary with ACR

ACR owns the customer invoice, credit note, receivable, and the posting of output tax. VAT owns the
determination and the content validation. ACR requests a determination and applies the returned tax
lines; VAT never writes an ACR invoice, never changes a receivable, and never posts output tax. When ACR
is absent, the same facts arrive through the imported transaction extract.

#### 7.1.4 Boundary with ACP

ACP owns the supplier invoice, credit note, payable, import evidence, and the posting of input tax and
self-assessed output tax. VAT owns the determination, the recoverable/blocked split, and the blocked
category analysis. ACP applies the returned split; VAT never writes an ACP invoice and never posts input
tax. When ACP is absent, the same facts arrive through the imported transaction extract.

#### 7.1.5 Boundary with GNL, e-invoicing, and the tax authority

GNL owns journals, periods, and accounts. VAT reads balances and period status through
`EXT-VAT-GNL-01` and posts nothing. UEI and ZAT own e-invoice transmission, clearance, QR codes, and
hashing; VAT supplies tax data and records the outcome. The tax authority owns acceptance and
assessment; VAT records the filing evidence and never asserts that a filing is accepted without an
acknowledgement.

### 7.2 Required Inbound Interfaces

Required inbound interfaces supply facts VAT cannot create itself. The first two contracts are
Required in production; the third is optional in production and required for standalone operation.
Each has a local stub in §7.8 so VAT can be developed and accepted before ACR or ACP exists.

#### EXT-VAT-ACR-01 — Provide sales tax determination to ACR (v1.0.0)

- **Direction:** Inbound request from ACR to VAT, with a synchronous response back to ACR.
- **Dependency:** Required. ACR is the production source of sales documents; the imported transaction
  extract substitutes in standalone mode.
- **Owner:** VAT owns the determination; ACR owns the invoice and its posting.
- **Purpose:** Obtain the VAT treatment, tax lines, totals, and posting instruction for a sales
  document before ACR posts it.
- **Trigger:** ACR invoice, credit note, debit note, or advance is submitted for tax.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "legal_entity_id": "uuid",
    "registration_id": "uuid",
    "document_type": "INVOICE|CREDIT_NOTE|DEBIT_NOTE|ADVANCE",
    "document_id": "uuid",
    "document_number": "string(40)",
    "document_date": "date",
    "tax_point_date": "date",
    "currency": "string(3)",
    "customer_id": "uuid",
    "customer_country": "string(2)",
    "customer_trn": "string(20)",
    "customer_is_registered": "bool",
    "supply_type": "GOODS|SERVICES|REAL_ESTATE|TRANSPORT|DIGITAL|FINANCIAL|EDUCATION|HEALTH",
    "customer_type": "B2B|B2C",
    "tax_inclusive": "bool",
    "lines": [
      {"line_number": "int", "description": "string", "quantity": "decimal",
       "unit_price": "money", "net_amount": "money", "discount_amount": "money",
       "tax_code_code": "string(20)", "evidence": ["string"]}
    ]
  }
  ```
- **Response:**
  ```json
  {
    "determination_id": "uuid",
    "status": "Calculated|Confirmed|Rejected",
    "rule_pack_id": "uuid",
    "place_of_supply_country": "string(2)",
    "currency": "string(3)",
    "net_total": "money",
    "tax_total": "money",
    "gross_total": "money",
    "lines": [
      {"line_number": "int", "tax_category": "string", "rate": "decimal",
       "net_amount": "money", "tax_amount": "money", "gross_amount": "money",
       "recoverable_amount": "money", "blocked_amount": "money",
       "invoice_note": "string"}
    ],
    "posting_instruction": {
      "posting_ready": "bool",
      "lines": [
        {"account_purpose": "string", "debit": "money", "credit": "money",
         "tax_code": "string", "dimensions": "object"}
      ]
    },
    "evidence_status": "COMPLETE|MISSING|REVIEW_REQUIRED",
    "errors": [{"code": "string", "message": "string", "field": "string"}]
  }
  ```
- **Business errors:** `VAT-E-002`, `VAT-E-003`, `VAT-E-008`, `VAT-E-013`, `VAT-E-014`, `VAT-E-015`,
  `VAT-E-021`, `VAT-E-022`.
- **Idempotency:** The key is `registration_id + document_id + document_type + document_version`. A
  replay with the same key and the same content returns the original determination; a replay with
  different content requires a superseding determination and is rejected otherwise with
  `VAT-E-006`.
- **Timing:** Before ACR posts the document. ACR may not post a document whose determination is
  `Rejected` or `Superseded`.
- **Standalone stub:** A local ACR stub accepts a document, calls the determination logic, stores the
  response, and simulates posting by returning a deterministic posting reference. It supports
  replay, rejection, and a superseded document.
- **Data ownership:** VAT stores the determination and snapshot; ACR stores the invoice, the applied
  tax lines, and the journal. VAT may read the ACR document identifier but may not change the invoice.
- **Conformance scenarios:**
  1. UAE invoice of AED 10,000.00 at 5% to a registered customer → determination `Confirmed`, tax
     AED 500.00, gross AED 10,500.00, balanced posting instruction.
  2. Replay with the same key and content → same determination identifier, no second determination.
  3. Customer TRN missing on a B2B invoice → `VAT-E-021`, determination `Rejected`, no posting
     instruction.

#### EXT-VAT-ACP-01 — Provide purchase tax determination to ACP (v1.0.0)

- **Direction:** Inbound request from ACP to VAT, with a synchronous response back to ACP.
- **Dependency:** Required. ACP is the production source of purchase documents; the imported
  transaction extract substitutes in standalone mode.
- **Owner:** VAT owns the determination; ACP owns the invoice and its posting.
- **Purpose:** Obtain the input tax, recoverable and blocked split, reverse-charge or import
  treatment, and posting instruction for a purchase document before ACP posts it.
- **Trigger:** ACP supplier invoice, credit note, import declaration, or reverse-charge purchase is
  submitted for tax.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "legal_entity_id": "uuid",
    "registration_id": "uuid",
    "document_type": "INVOICE|CREDIT_NOTE|DEBIT_NOTE|IMPORT|ADVANCE",
    "document_id": "uuid",
    "document_number": "string(40)",
    "document_date": "date",
    "tax_point_date": "date",
    "currency": "string(3)",
    "supplier_id": "uuid",
    "supplier_country": "string(2)",
    "supplier_trn": "string(20)",
    "supplier_is_registered_in_customer_jurisdiction": "bool",
    "supply_type": "GOODS|SERVICES|REAL_ESTATE|TRANSPORT|DIGITAL|FINANCIAL|EDUCATION|HEALTH",
    "tax_inclusive": "bool",
    "customs_value": "money",
    "customs_duty": "money",
    "customs_document_reference": "string(80)",
    "lines": [
      {"line_number": "int", "description": "string", "net_amount": "money",
       "tax_code_code": "string(20)", "expense_category": "string",
       "business_use_percent": "decimal(5,2)", "evidence": ["string"]}
    ]
  }
  ```
- **Response:** The same response shape as `EXT-VAT-ACR-01`, plus `output_tax_total`,
  `input_tax_total`, and a posting instruction that separates self-assessed output tax from input tax
  for reverse charge.
- **Business errors:** `VAT-E-002`, `VAT-E-003`, `VAT-E-008`, `VAT-E-013`, `VAT-E-015`, `VAT-E-019`,
  `VAT-E-023`, `VAT-E-024`, `VAT-E-025`.
- **Idempotency:** The key is `registration_id + document_id + document_type + document_version`;
  replay returns the original determination. A changed document requires a superseding determination.
- **Timing:** Before ACP posts the document. Import VAT must be determined before the import cost is
  capitalized or expensed.
- **Standalone stub:** A local ACP stub accepts a purchase, calls the determination logic, stores the
  response, and simulates posting with a deterministic reference; it supports domestic, reverse
  charge, import, blocked, and replay cases.
- **Data ownership:** VAT stores the determination and snapshot; ACP stores the invoice, the applied
  split, and the journal. VAT may not change the supplier invoice or the customs evidence.
- **Conformance scenarios:**
  1. Domestic UAE purchase of AED 10,000.00 at 5% with a valid tax invoice → input tax AED 500.00,
     recoverable AED 500.00, blocked AED 0.00.
  2. Non-resident service of AED 10,000.00 at 5% with 60% recovery → output AED 500.00, recoverable
     AED 300.00, blocked AED 200.00.
  3. Import with customs value AED 50,000.00 and duty AED 2,500.00 → import VAT AED 2,625.00 and
     recoverable AED 2,625.00; missing customs reference → `VAT-E-015`.

#### EXT-VAT-EXT-01 — Import transaction extracts (v1.0.0)

- **Direction:** Inbound file-based request from an external or interim source to VAT.
- **Dependency:** Optional in production; required for standalone operation when ACR or ACP is absent.
- **Owner:** The source system that produces the extract; VAT owns validation and determinations.
- **Purpose:** Supply sales and purchase facts, customs evidence, and opening balances when the ACR or
  ACP interface is not available.
- **Trigger:** Standalone operation, period-end load, or migration.
- **Request:** A batch with header fields (`batch_id`, `legal_entity_id`, `registration_id`,
  `source_system`, `extract_date`, `control_net_total`, `control_tax_total`, `row_count`) and rows
  with the same fields as the ACR or ACP request.
- **Response:** `{"batch_id": "uuid", "accepted_rows": "int", "rejected_rows": "int",
  "control_difference": "money", "errors": [{"row": "int", "code": "string", "message": "string"}]}`.
- **Business errors:** `VAT-E-017`, `VAT-E-028`, `VAT-E-008`, `VAT-E-013`.
- **Idempotency:** `batch_id + row_number` is unique; re-importing the same batch returns the original
  result and creates no new determinations.
- **Timing:** Before return calculation; accepted rows are available immediately to the period.
- **Standalone stub:** A local file reader with a documented template, seeded with sample rows and a
  control-total check; it supports rejection of malformed rows and replay.
- **Data ownership:** VAT stores the batch, accepted determinations, and rejection report; the source
  system owns the extract.
- **Conformance scenarios:**
  1. 100 valid rows with matching control totals → 100 determinations and zero rejected rows.
  2. One row with a currency mismatch → that row rejected with `VAT-E-017`, 99 accepted.
  3. Control total differs from accepted rows → batch held with `VAT-E-028` and no posting.

### 7.3 Provided Outbound Interfaces

These interfaces are optional for production but each has a local contract and stub so the module can
be accepted without the peer.

#### EXT-VAT-GNL-01 — Read VAT control balances and period status (v1.0.0)

- **Direction:** Outbound request from VAT to GNL, with a response to VAT.
- **Dependency:** Optional. Without it, reconciliation uses a supplied balance extract.
- **Owner:** GNL owns ledgers, accounts, periods, and balances.
- **Purpose:** Obtain the ledger balances for the VAT account purposes and the status of the
  accounting period, so that a return can be reconciled and an amendment can be checked.
- **Trigger:** Return calculation, reconciliation, amendment approval, period close.
- **Request:** `{"ledger_id": "uuid", "period_start": "date", "period_end": "date",
  "account_purposes": ["OUTPUT_TAX", "INPUT_TAX", "INPUT_TAX_BLOCKED", "NET_LIABILITY"],
  "include_period_status": "bool"}`.
- **Response:** `{"balances": [{"account_purpose": "string", "account_code": "string",
  "amount": "money"}], "period_status": "Future|Open|SoftClosed|Closed|PermanentlyClosed",
  "as_of": "datetime"}`.
- **Business errors:** `VAT-E-032`, `VAT-E-030`.
- **Idempotency:** Read-only; the same request for the same period returns the same as-of balance or
  a later as-of timestamp, never a partial result.
- **Timing:** Before return approval and before an amendment is applied.
- **Standalone stub:** A local balance table seeded with configured amounts per purpose and period
  status; it supports zero differences, a deliberate break, and a closed period.
- **Data ownership:** VAT stores the reconciliation snapshot; GNL owns the balances. VAT never posts
  and never changes an account or a period.
- **Conformance scenarios:**
  1. Output balance AED 74,000.00 and return output AED 74,000.00 → difference AED 0.00.
  2. Input balance AED 68,250.00 against return AED 68,000.00 → break AED 250.00.
  3. Period `PermanentlyClosed` → amendment blocked with `VAT-E-030`.

#### EXT-VAT-UEI-01 — Hand off UAE e-invoice tax data (v1.0.0)

- **Direction:** Outbound request from VAT to the UAE e-invoicing capability, with a status response.
- **Dependency:** Optional. Without it, invoices are validated locally and handoff is `NotRequired`.
- **Owner:** The UAE e-invoicing capability owns PINT AE validation, ASP exchange, and FTA reporting.
- **Purpose:** Supply the confirmed determination's invoice tax data for e-invoice generation and
  receive the status.
- **Trigger:** Confirmation of a UAE invoice whose country pack e-invoicing link is `UEI`.
- **Request:** `{"handoff_id": "uuid", "determination_id": "uuid", "document_id": "uuid",
  "document_type": "INVOICE|CREDIT_NOTE", "seller_trn": "string(20)", "buyer_trn": "string(20)",
  "issue_date": "date", "currency": "string(3)", "lines": [{"description": "string",
  "quantity": "decimal", "unit_price": "money", "net_amount": "money", "tax_category": "string",
  "rate": "decimal", "tax_amount": "money"}], "net_total": "money", "tax_total": "money",
  "gross_total": "money", "payload_hash": "string(128)"}`.
- **Response:** `{"handoff_id": "uuid", "status": "Sent|Accepted|Rejected",
  "external_reference": "string", "rejection_reason": "string"}`.
- **Business errors:** `VAT-E-023`.
- **Idempotency:** `handoff_id` and `payload_hash` are unique; a replay returns the original status
  and does not create a second e-invoice.
- **Timing:** After determination confirmation and before the invoice is reported as compliant.
- **Standalone stub:** A local e-invoicing stub validates the payload shape, accepts a configured
  subset, rejects one test case with a reason, and returns a deterministic reference.
- **Data ownership:** The e-invoicing capability stores the e-invoice and its transmission evidence;
  VAT stores the handoff record and payload hash, not the invoice image.
- **Conformance scenarios:**
  1. Valid UAE B2B invoice → `Sent` then `Accepted` with a reference.
  2. Payload with a missing buyer TRN → `Rejected` with `VAT-E-023` and a reason.
  3. Replay of the same handoff → same status and reference, no duplicate e-invoice.

#### EXT-VAT-ZAT-01 — Hand off Saudi e-invoice tax data (v1.0.0)

- **Direction:** Outbound request from VAT to the Saudi e-invoicing capability, with a status
  response.
- **Dependency:** Optional. Without it, invoices are validated locally and handoff is `NotRequired`.
- **Owner:** The Saudi e-invoicing capability owns UBL generation, QR, hash, clearance, and reporting.
- **Purpose:** Supply the confirmed determination's invoice tax data and receive clearance or
  reporting status.
- **Trigger:** Confirmation of a Saudi invoice whose country pack e-invoicing link is `ZAT`.
- **Request:** The same fields as `EXT-VAT-UEI-01`, with `seller_vat_number`, `buyer_vat_number`,
  and the 15% tax lines; the payload hash is mandatory.
- **Response:** `{"handoff_id": "uuid", "status": "Sent|Cleared|Reported|Rejected",
  "external_reference": "string", "rejection_reason": "string"}`.
- **Business errors:** `VAT-E-023`.
- **Idempotency:** `handoff_id` and `payload_hash`; a replay returns the original status.
- **Timing:** After confirmation and before the invoice is treated as cleared or reported.
- **Standalone stub:** A local stub accepts the payload, returns `Cleared` for a configured case and
  `Rejected` for a missing VAT number, and records the reference.
- **Data ownership:** The Saudi capability owns the e-invoice, QR, hash chain, and clearance
  evidence; VAT stores the handoff record and status.
- **Conformance scenarios:**
  1. Saudi B2B invoice with both VAT numbers → `Cleared` with a reference.
  2. Missing buyer VAT number → `Rejected` with `VAT-E-023`.
  3. Replay after clearance → `Cleared` returned once, no duplicate submission.

#### EXT-VAT-TAP-01 — Submit a return and receive authority acknowledgement (v1.0.0)

- **Direction:** Outbound submission from VAT to the tax authority portal; acknowledgement back to
  VAT.
- **Dependency:** Optional. Without it, returns are exported and filed manually.
- **Owner:** The tax authority owns acceptance, assessment, and payment references.
- **Purpose:** Submit an approved return and record the acknowledgement, rejection, or assessment.
- **Trigger:** Approved return ready for filing.
- **Request:** `{"filing_id": "uuid", "registration_trn": "string(20)",
  "period_start": "date", "period_end": "date", "currency": "string(3)",
  "boxes": [{"box_code": "string", "value_amount": "decimal", "tax_amount": "decimal"}],
  "net_position": "money", "filing_version": "int"}`.
- **Response:** `{"filing_id": "uuid", "status": "Accepted|Rejected|AcceptedWithErrors",
  "acknowledgement_reference": "string", "rejection_reason": "string",
  "payment_reference": "string"}`.
- **Business errors:** `VAT-E-035`.
- **Idempotency:** `filing_id` and `filing_version`; resubmitting an accepted version is rejected as a
  duplicate and returns the original acknowledgement.
- **Timing:** After approval and before the due date; the acknowledgement is stored before the return
  is marked `Filed`.
- **Standalone stub:** A local portal stub accepts a valid filing, returns a deterministic
  acknowledgement, rejects a configured invalid box, and supports a manual reference.
- **Data ownership:** The authority owns the filed return and assessment; VAT stores the submission
  payload, acknowledgement, and payment evidence.
- **Conformance scenarios:**
  1. Approved return with a payable of AED 3,500.00 → accepted with an acknowledgement reference.
  2. Return with an invalid box amount → rejected with `VAT-E-035` and a reason.
  3. Replay of the same filing version → original acknowledgement returned, no duplicate filing.

### 7.4 Published Events

Events follow `evt.<module>.<object>.<action>` *(shared definition, locally restated)*. Every event
uses the envelope below; `event_id` is the idempotency key, `key` is the ordering key, and consumers
must tolerate unknown optional fields. All events are version `1.0.0`.

```json
{
  "event_id": "uuid",
  "event": "evt.vat.determination.completed",
  "version": "1.0.0",
  "occurred_at": "2026-12-07T10:15:00+04:00",
  "producer": "VAT",
  "key": "legal_entity_id + determination_id",
  "payload": {}
}
```

#### 7.4.1 evt.vat.determination.completed

- **Trigger:** A determination moves to `Confirmed` or `Posted`.
- **Ordering key:** `legal_entity_id + registration_id`.
- **Consumers:** ACR, ACP, reporting, internal audit.
- **Duplicate behavior:** Ignored by `event_id`; a repeated event for the same determination version
  has no effect.

```json
{"determination_id": "uuid", "legal_entity_id": "uuid", "registration_id": "uuid",
 "source_module": "string", "source_document_id": "uuid", "tax_point_date": "date",
 "currency": "string(3)", "net_total": "money", "tax_total": "money", "gross_total": "money",
 "status": "Confirmed|Posted", "rule_pack_id": "uuid"}
```

#### 7.4.2 evt.vat.rule_pack.activated

- **Trigger:** A rule pack becomes `Effective` and its predecessor is `Superseded`.
- **Ordering key:** `jurisdiction_id`.
- **Consumers:** ACR, ACP, reporting, tax operations.
- **Duplicate behavior:** Ignored by `event_id`; the rule pack's effective date is the authority for
  selection, not the event.

```json
{"rule_pack_id": "uuid", "jurisdiction_id": "uuid", "version": "int",
 "effective_from": "date", "effective_to": "date", "superseded_rule_pack_id": "uuid",
 "standard_rate": "decimal", "change_summary": "string"}
```

#### 7.4.3 evt.vat.return.prepared

- **Trigger:** A return moves to `Calculated` or `UnderReview`.
- **Ordering key:** `registration_id + period_id`.
- **Consumers:** VAT Manager, Finance Controller, reconciliation.
- **Duplicate behavior:** Ignored by `event_id`; a recalculation creates a new event with the same
  ordering key and a later `occurred_at`.

```json
{"return_id": "uuid", "registration_id": "uuid", "period_id": "uuid", "version": "int",
 "period_start": "date", "period_end": "date", "currency": "string(3)",
 "output_tax_total": "money", "input_tax_total": "money", "net_position": "money",
 "status": "Calculated|UnderReview"}
```

#### 7.4.4 evt.vat.return.filed

- **Trigger:** A return becomes `Filed` with an acknowledgement or a manual filing reference.
- **Ordering key:** `registration_id + period_id`.
- **Consumers:** GNL (view), reporting, internal audit, Finance Controller.
- **Duplicate behavior:** Ignored by `event_id`; one event per filed version.

```json
{"return_id": "uuid", "registration_id": "uuid", "period_id": "uuid", "version": "int",
 "filing_id": "uuid", "filing_reference": "string", "filed_at": "datetime",
 "net_position": "money", "currency": "string(3)"}
```

#### 7.4.5 evt.vat.registration.status_changed

- **Trigger:** A registration or tax group changes to `Registered`, `Suspended`, or `Deregistered`.
- **Ordering key:** `legal_entity_id + jurisdiction_id`.
- **Consumers:** ACR, ACP, master data, reporting.
- **Duplicate behavior:** Ignored by `event_id`; the current registration status is authoritative.

```json
{"registration_id": "uuid", "taxable_person_id": "uuid", "jurisdiction_id": "uuid",
 "from_status": "string", "to_status": "string", "effective_from": "date",
 "effective_to": "date", "trn": "string(20)"}
```

#### 7.4.6 evt.vat.reconciliation.completed

- **Trigger:** A reconciliation is `Reconciled` or `SignedOff`.
- **Ordering key:** `registration_id + period_id`.
- **Consumers:** Finance Controller, reporting, internal audit.
- **Duplicate behavior:** Ignored by `event_id`; reopening produces a new event.

```json
{"reconciliation_id": "uuid", "reconciliation_type": "string", "registration_id": "uuid",
 "period_id": "uuid", "difference": "money", "break_count": "int",
 "status": "Reconciled|SignedOff", "signed_off_by": "uuid"}
```

### 7.5 Consumed Events

Consumed events update determination status and reconciliation. Behavior on duplicate, out-of-order,
and unknown events is stated once and applies to every handler below.

- **Duplicate:** Ignored by `event_id`; a second delivery of the same business fact has no effect.
- **Out-of-order:** If a posted event arrives before the corresponding determination is `Confirmed`,
  the event is held for up to 24 hours and then raised as an exception; the determination is never
  marked `Posted` without a matching source event.
- **Unknown event or version:** Ignored and recorded in the exception log; it never changes a
  determination or a return.

#### 7.5.1 evt.acr.invoice.posted

- **Producer:** ACR.
- **Payload:** `{"invoice_id": "uuid", "legal_entity_id": "uuid", "customer_id": "uuid",
  "gross_amount": "money", "tax_amount": "money", "posted_at": "datetime", "journal_id": "uuid"}`.
- **Behavior:** Mark the matching ACR determination `Posted` when the tax amount equals the
  determination; otherwise raise `VAT-E-028` and keep it `Confirmed`.

#### 7.5.2 evt.acp.invoice.posted

- **Producer:** ACP.
- **Payload:** `{"invoice_id": "uuid", "legal_entity_id": "uuid", "supplier_id": "uuid",
  "gross_amount": "money", "tax_amount": "money", "posted_at": "datetime", "journal_id": "uuid"}`.
- **Behavior:** Mark the matching ACP determination `Posted` when the tax amount equals the
  determination; otherwise raise `VAT-E-028`.

#### 7.5.3 evt.acr.credit_note.posted

- **Producer:** ACR.
- **Payload:** `{"credit_note_id": "uuid", "invoice_id": "uuid", "legal_entity_id": "uuid",
  "tax_amount": "money", "posted_at": "datetime", "journal_id": "uuid"}`.
- **Behavior:** Mark the credit-note determination `Posted` and update the credit-note ceiling for the
  original invoice.

#### 7.5.4 evt.acp.credit_note.posted

- **Producer:** ACP.
- **Payload:** `{"credit_note_id": "uuid", "invoice_id": "uuid", "legal_entity_id": "uuid",
  "tax_amount": "money", "posted_at": "datetime", "journal_id": "uuid"}`.
- **Behavior:** Mark the purchase credit-note determination `Posted` and reduce input tax in the
  period of the note.

#### 7.5.5 evt.gnl.period.status_changed

- **Producer:** GNL.
- **Payload:** `{"ledger_id": "uuid", "period_id": "uuid", "from_status": "string",
  "to_status": "string", "effective_at": "datetime"}`.
- **Behavior:** Update the cached period status; block return approval or amendment when the period is
  `PermanentlyClosed`.

#### 7.5.6 evt.uei.einvoice.status_changed

- **Producer:** UAE e-invoicing capability.
- **Payload:** `{"document_id": "uuid", "status": "Accepted|Rejected|Reported",
  "external_reference": "string", "rejection_reason": "string", "status_at": "datetime"}`.
- **Behavior:** Update the UAE handoff record; a rejection opens `VAT-E-023`.

#### 7.5.7 evt.zat.einvoice.status_changed

- **Producer:** Saudi e-invoicing capability.
- **Payload:** `{"document_id": "uuid", "status": "Cleared|Reported|Rejected",
  "external_reference": "string", "rejection_reason": "string", "status_at": "datetime"}`.
- **Behavior:** Update the Saudi handoff record; a rejection opens `VAT-E-023`.

### 7.6 General Ledger Posting Contract

#### 7.6.1 Statement: this module posts no journals

**VAT posts no journals.** It does not create a `JournalEntry`, does not debit or credit an account,
does not reverse another module's journal, and does not close a ledger period. There is therefore no
VAT journal schema to emit, no VAT posting date, and no VAT-owned reversal; the journal schema that
ACR and ACP use is their own. The accounting entries for VAT are
posted by ACR for sales documents and by ACP for purchase documents, using the tax amounts and the
posting instruction that this module returns. GNL holds the resulting control-account balances and owns
the periods.

What VAT exports instead is a **tax posting instruction** attached to each confirmed determination.
The instruction is the complete accounting content of the determination: the account purpose, debit
or credit side, amount, currency, tax code, and dimensions for each tax component. ACR and ACP apply it;
they do not recalculate it.

#### 7.6.2 Tax posting instruction schema

```json
{
  "instruction_id": "uuid",
  "determination_id": "uuid",
  "legal_entity_id": "uuid",
  "ledger_id": "uuid",
  "source_module": "ACR|ACP",
  "source_document_id": "uuid",
  "source_document_type": "INVOICE|CREDIT_NOTE|DEBIT_NOTE|IMPORT|ADVANCE",
  "tax_point_date": "date",
  "currency": "string(3)",
  "posting_ready": true,
  "rounding_amount": "0.00",
  "lines": [
    {
      "line_no": 1,
      "account_purpose": "AR_OUTPUT_TAX",
      "debit": "0.00",
      "credit": "500.00",
      "currency": "AED",
      "tax_code": "UAE-S-5",
      "tax_category": "STANDARD",
      "rate": "0.050000",
      "dimensions": {"cost_center": "CC-100"},
      "memo": "Output tax on SI-2026-00421"
    }
  ],
  "reversal_of_instruction_id": null,
  "generated_at": "2026-12-07T10:15:00+04:00"
}
```

The instruction is balanced in the document currency: `SUM(debit) = SUM(credit)`. It never contains an
amount that ACR or ACP must derive. When `posting_ready` is false, the reason is returned in the
determination errors and the caller must not post.

#### 7.6.3 Account purposes *(shared definition, locally restated)*

| Purpose | Meaning | Normal side | Used by |
|---|---|---|---|
| `AR_OUTPUT_TAX` | Output tax charged on a sales document. | Credit | ACR |
| `AP_INPUT_TAX` | Recoverable input tax on a purchase document. | Debit | ACP |
| `AP_INPUT_TAX_BLOCKED` | Non-recoverable input tax treated as cost. | Debit | ACP |
| `AP_REVERSE_CHARGE_OUTPUT` | Self-assessed output tax on a reverse-charge purchase. | Credit | ACP |
| `AP_REVERSE_CHARGE_INPUT` | Recoverable input tax on a reverse-charge purchase. | Debit | ACP |
| `VAT_ROUNDING` | Residual between line-level and document-level tax. | Either | ACR, ACP |
| `AR_BAD_DEBT_EXPENSE` | Bad-debt relief adjustment on a sales document. | Either | ACR |
| `VAT_CONTROL` | Net VAT liability or receivable used for reconciliation. | Either | GNL (read by VAT) |

The first two are the canonical purposes already used by ACR and ACP; the reverse-charge, blocked, and
rounding purposes are local extensions defined here. Each purpose maps to an account by configuration
in the ledger; VAT never chooses the account code itself.

#### 7.6.4 Posting templates applied by ACR and ACP

| Business event | Debit purpose | Credit purpose | Amount basis | Timing |
|---|---|---|---|---|
| Sales invoice posted | AR_TRADE (gross) | AR_REVENUE (net), `AR_OUTPUT_TAX` (tax) | Net, tax, gross | ACR posting date |
| Sales credit note posted | AR_REVENUE (net), `AR_OUTPUT_TAX` (tax) | AR_TRADE (gross) | Net, tax, gross, negative | ACR posting date |
| Purchase invoice posted | AP_EXPENSE (net), `AP_INPUT_TAX` (recoverable) | AP_TRADE (gross) | Net, recoverable tax, gross | ACP posting date |
| Purchase invoice with blocked tax | AP_EXPENSE (net + blocked), `AP_INPUT_TAX` (recoverable) | AP_TRADE (gross) | Net, blocked, recoverable | ACP posting date |
| Purchase credit note posted | AP_TRADE (gross) | AP_EXPENSE (net), `AP_INPUT_TAX` (recoverable) | Negative net and tax | ACP posting date |
| Reverse-charge purchase | AP_EXPENSE (net + blocked), `AP_REVERSE_CHARGE_INPUT` | AP_TRADE (net), `AP_REVERSE_CHARGE_OUTPUT` | Net, self-assessed tax, recovery | ACP posting date |
| Import VAT | AP_INVENTORY or AP_EXPENSE (customs value + duty), `AP_INPUT_TAX` | AP_TRADE (customs value + duty), `VAT_CONTROL` or bank/cash (import VAT) | Customs value, duty, import VAT | Import posting date |
| Rounding residual | `VAT_ROUNDING` (if positive) | `AR_OUTPUT_TAX` or `AP_INPUT_TAX` | Residual minor units | With the document |
| Bad-debt relief | `AR_OUTPUT_TAX` | `AR_BAD_DEBT_EXPENSE` | Unpaid output tax | Relief period |
| Capital-asset adjustment | `AP_INPUT_TAX` (additional recovery) | AP_EXPENSE | Signed adjustment | Adjustment period |

The templates are complete only when the amounts in the instruction are used. For a UAE sales invoice
of AED 10,000.00 at 5%, the instruction gives ACR: debit AR_TRADE AED 10,500.00; credit AR_REVENUE
AED 10,000.00 and `AR_OUTPUT_TAX` AED 500.00. For a UAE purchase of AED 10,000.00 at 5% with 60%
recovery on a reverse-charge service, the instruction gives ACP: debit AP_EXPENSE AED 10,200.00 (net
AED 10,000.00 plus blocked AED 200.00), debit `AP_REVERSE_CHARGE_INPUT` AED 300.00; credit AP_TRADE
AED 10,000.00 and `AP_REVERSE_CHARGE_OUTPUT` AED 500.00. Debits AED 10,500.00 equal credits
AED 10,500.00.

#### 7.6.5 Rounding and residual

The instruction carries `rounding_amount`, which is zero when the rule pack rounds per line and the
document total is the sum of lines. When the rule pack rounds per document and the lines cannot absorb
the residual, the residual is included as a separate instruction line to `VAT_ROUNDING`. The caller
posts it so that the journal balances exactly. VAT never allows an implicit rounding line: the amount
and purpose are explicit or the instruction is not `posting_ready`.

#### 7.6.6 Correction and reversal

A determination is never edited. A correction creates a superseding determination and a new
instruction whose `reversal_of_instruction_id` points to the original where a full reversal is
intended. ACR and ACP post the reversal or the delta in the open period according to their own reversal
policy; VAT does not post a reversal. A credit note produces a negative instruction, not a reversal of
the original invoice instruction.

#### 7.6.7 Period rules

The instruction is dated with the tax point date. ACR and ACP post it in their open period and remain
responsible for the period rule. VAT reads the ledger period status through `EXT-VAT-GNL-01`; when the
period is `Closed` or `PermanentlyClosed`, VAT sets `posting_ready` to false and returns
`VAT-E-030`. A `SoftClosed` period accepts the instruction only with adjustment authority recorded by
ACR or ACP.

#### 7.6.8 Idempotency and rejection

`instruction_id` is unique per determination version. Replaying the same determination returns the
same instruction identifier and the same amounts; ACR and ACP must not post a second time. If ACR or ACP
rejects the instruction, the determination remains `Confirmed`; VAT records the rejection reason, does
not mark the determination `Posted`, and allows a correction or retry. VAT does not post a compensating
entry when a peer rejects a journal, because VAT has no journal to compensate.

#### 7.6.9 Payment to the tax authority

The payment of the net VAT liability is not a VAT-module posting. The VAT module records the filing,
the amount due, the payment reference, the payment date, and the penalty. The cash and bank or GNL
capability posts the payment to the authority using that evidence. VAT never debits `VAT_CONTROL`,
never credits a bank account, and never reconciles the bank statement.

#### 7.6.10 What this module must never do

VAT must never create, approve, or reverse a journal; must never write a balance, period, or account;
must never change an ACR or ACP invoice or its tax lines after posting; must never assert that a journal
exists because a determination is `Posted`; and must never present a return as filed without an
acknowledgement or recorded manual filing reference.

### 7.7 Standalone and Degraded Modes

| Missing peer | Capability lost | What still works | Actor message | Retained for later | Production allowed |
|---|---|---|---|---|---|
| ACR | Automatic sales determination at invoice capture | Determination from imported extracts, return preparation, reconciliation, rule-pack maintenance | "Sales documents are loaded from an extract; tax is determined on import." | Extract batches, determinations, rejection report | Contingency only, with daily control totals and controller sign-off; full production requires ACR |
| ACP | Automatic purchase determination, import and reverse-charge split | Determination from imported extracts, blocked-category analysis, returns, reconciliation | "Purchase documents are loaded from an extract; input tax is determined on import." | Extract batches, determinations, customs evidence references | Contingency only, with daily control totals and controller sign-off; full production requires ACP |
| GNL | Automated control-account balances and period status | Return preparation from supplied balances, reconciliation marked `UNVERIFIED`, all determination and filing functions | "Ledger balances are supplied manually; reconciliation requires controller sign-off." | Supplied balance extract, reconciliation evidence, sign-off | Yes, with controller sign-off; no automated reconciliation claim |
| UEI | UAE e-invoice handoff and clearance tracking | Local invoice-content validation, determinations, returns, reconciliation of the local register | "UAE e-invoicing is not connected; invoices are validated locally and must be submitted outside the module." | Handoff records marked `NotRequired`, invoice content evidence | Only where e-invoicing is not yet mandatory; otherwise manual upload outside VAT |
| ZAT | Saudi e-invoice clearance and reporting | Local content validation, determinations, returns, reconciliation | "Saudi e-invoicing is not connected; clearance must be completed outside the module." | Handoff records marked `NotRequired`, content evidence | Only where clearance is performed outside VAT; otherwise manual process |
| Tax authority portal | Electronic filing and automatic acknowledgement | Return calculation, approval, export file, manual filing reference, payment evidence | "The authority portal is not connected; export the return and record the filing reference." | Export file, manual acknowledgement reference, payment evidence | Yes, with manual filing and recorded evidence |
| Approval policy | Configured multi-step approvals | Default single-step approval with separation of duties, flagged `DEFAULT_POLICY` | "The approval policy is unavailable; the default policy applies and is flagged." | Approval record with the default policy marker | Yes, with controller review of flagged approvals |

Qatar and Kuwait are not a degraded mode: they are `NOT_IMPLEMENTED` jurisdictions and produce no VAT
at all. Their presence in the jurisdiction list is deliberate, so that a transaction cannot silently
acquire a rate or a return obligation.

### 7.8 Contract Test Scenarios

The scenarios below are the acceptance kit for the interfaces. Each can be run against the local stub
defined in §7.2 or §7.3 without the peer existing.

| ID | Interface | Scenario | Expected result |
|---|---|---|---|
| CTS-01 | `EXT-VAT-ACR-01` | UAE invoice AED 10,000.00 at 5% to a registered customer | Tax AED 500.00; gross AED 10,500.00; balanced instruction |
| CTS-02 | `EXT-VAT-ACR-01` | Replay with the same key and content | Same determination identifier; no duplicate |
| CTS-03 | `EXT-VAT-ACR-01` | B2B invoice missing customer TRN | `VAT-E-021`; determination rejected; no instruction |
| CTS-04 | `EXT-VAT-ACR-01` | Sales credit note AED 2,100.00 gross at 5% | Tax AED 100.00; net AED 2,000.00; negative instruction |
| CTS-05 | `EXT-VAT-ACP-01` | Domestic purchase AED 10,000.00 at 5% | Input tax AED 500.00; recoverable AED 500.00 |
| CTS-06 | `EXT-VAT-ACP-01` | Reverse-charge service with 60% recovery | Output AED 500.00; recoverable AED 300.00; blocked AED 200.00 |
| CTS-07 | `EXT-VAT-ACP-01` | Import with customs value AED 50,000.00 and duty AED 2,500.00 | Import VAT AED 2,625.00; recoverable AED 2,625.00 |
| CTS-08 | `EXT-VAT-ACP-01` | Purchase with no valid tax invoice | Recoverable AED 0.00; `VAT-E-024` |
| CTS-09 | `EXT-VAT-EXT-01` | 100 valid extract rows with matching controls | 100 determinations; zero rejected |
| CTS-10 | `EXT-VAT-EXT-01` | One row with a currency mismatch | That row rejected with `VAT-E-017`; 99 accepted |
| CTS-11 | `EXT-VAT-EXT-01` | Control total differs from accepted rows | Batch held with `VAT-E-028`; no posting |
| CTS-12 | `EXT-VAT-GNL-01` | Output balance equals return output | Difference AED 0.00; reconcilable |
| CTS-13 | `EXT-VAT-GNL-01` | Input balance exceeds return by AED 250.00 | Break AED 250.00; sign-off blocked |
| CTS-14 | `EXT-VAT-GNL-01` | Period `PermanentlyClosed` | Amendment blocked with `VAT-E-030` |
| CTS-15 | `EXT-VAT-UEI-01` | Valid UAE B2B invoice | `Sent` then `Accepted` with a reference |
| CTS-16 | `EXT-VAT-UEI-01` | Missing buyer TRN in the payload | `Rejected` with `VAT-E-023` |
| CTS-17 | `EXT-VAT-UEI-01` | Replay of the same handoff | Same status and reference; no duplicate |
| CTS-18 | `EXT-VAT-ZAT-01` | Valid Saudi B2B invoice with both VAT numbers | `Cleared` with a reference |
| CTS-19 | `EXT-VAT-ZAT-01` | Missing buyer VAT number | `Rejected` with `VAT-E-023` |
| CTS-20 | `EXT-VAT-ZAT-01` | Replay after clearance | `Cleared` returned once; no duplicate |
| CTS-21 | `EXT-VAT-TAP-01` | Approved return with AED 3,500.00 payable | `Accepted` with an acknowledgement |
| CTS-22 | `EXT-VAT-TAP-01` | Invalid box amount | `Rejected` with `VAT-E-035` |
| CTS-23 | `EXT-VAT-TAP-01` | Replay of the same filing version | Original acknowledgement; no duplicate filing |
| CTS-24 | `EXT-VAT-ACR-01` | Sales invoice after the rule pack is superseded | New determination uses the new pack; the old one is unchanged |

---

## 8. Reports and Inquiries

Reports answer a business question at a stated grain. No layout, chart type, or screen design is
specified. Each report states its parameters, columns, totals, drill-down, recipients, and
reconciliation purpose.

#### VAT-RPT-001 — VAT determination register

- **Business question:** What VAT treatment was determined for each transaction, under which rule pack,
  and with what evidence?
- **Grain:** One row per tax line of a determination.
- **Parameters:** Date range, legal entity, jurisdiction, registration, source module, tax category,
  status, customer or supplier, document number.
- **Columns:** Determination date, tax point date, source document, party, country, place of supply,
  tax category, rate, net, tax, recoverable, blocked, rule pack version, status, evidence status.
- **Totals:** Net, tax, recoverable, and blocked by category and jurisdiction.
- **Drill-down:** `TaxDetermination` and `TaxLine`.
- **Recipients:** VAT Accountant, internal auditor, ACR and ACP specialists.
- **Reconciliation purpose:** Source for the return boxes and for the e-invoice reconciliation.

#### VAT-RPT-002 — Registration and threshold monitor

- **Business question:** Which legal entities are registered, approaching a threshold, or overdue to
  register or deregister in each jurisdiction?
- **Grain:** One row per legal entity and jurisdiction.
- **Parameters:** As-of date, jurisdiction, measurement window, threshold basis.
- **Columns:** Legal entity, jurisdiction, registration status, TRN, effective dates, rolling taxable
  supplies, mandatory threshold, voluntary threshold, excess or shortfall, obligation, application due
  date, next action.
- **Totals:** Count of registered, voluntary-eligible, mandatory-due, and overdue entities.
- **Drill-down:** `TaxablePerson`, `VatRegistration`, threshold assessment.
- **Recipients:** VAT Manager, Master Data Steward, Finance Controller.
- **Reconciliation purpose:** Supports the registration obligation and the annual status review.

#### VAT-RPT-003 — Tax code and rate schedule

- **Business question:** Which rates and treatments are effective on a given date, and where did they
  come from?
- **Grain:** One row per tax code and effective period.
- **Parameters:** Jurisdiction, as-of date, direction, category, status.
- **Columns:** Code, name, category, rate, direction, recoverability, reverse-charge flag,
  place-of-supply rule, effective from and to, legal reference, status.
- **Totals:** Count by category and jurisdiction.
- **Drill-down:** `TaxCode`, `VatRate`, `VatRulePack`.
- **Recipients:** VAT Accountant, ACR and ACP specialists, internal auditor.
- **Reconciliation purpose:** Confirms the rate used on a determination against the approved schedule.

#### VAT-RPT-004 — VAT return working paper

- **Business question:** How was each return box built, and which transactions support it?
- **Grain:** One row per return line and source transaction group.
- **Parameters:** Registration, period, box, source module, category.
- **Columns:** Box code, box label, source document, tax point, party, country, net, tax, sign,
  adjustment flag, source count.
- **Totals:** Box total, output total, input total, net position.
- **Drill-down:** `VatReturnLine` to determinations and adjustments.
- **Recipients:** VAT Accountant, VAT Manager, internal auditor.
- **Reconciliation purpose:** Primary evidence that the return agrees to the determinations.

#### VAT-RPT-005 — VAT return box summary

- **Business question:** What are the reported values and tax for every box in the period, compared
  with the prior period?
- **Grain:** One row per box per return version.
- **Parameters:** Registration, period, version, comparison period.
- **Columns:** Box code, label, value amount, tax amount, prior value, prior tax, change, source count.
- **Totals:** Output tax, input tax, credit brought forward, net position, refund, carry-forward.
- **Drill-down:** `VatReturn` and `VatReturnLine`.
- **Recipients:** VAT Manager, Finance Controller, Filing Officer.
- **Reconciliation purpose:** Filing check and period-on-period variance review.

#### VAT-RPT-006 — VAT control account reconciliation

- **Business question:** Do the VAT control accounts agree with the return and the source records, and
  what breaks remain?
- **Grain:** One row per reconciliation type and account purpose.
- **Parameters:** Legal entity, registration, period, reconciliation type, status.
- **Columns:** Purpose, ledger amount, return amount, source amount, difference, tolerance, break
  count, oldest break age, owner, status, sign-off.
- **Totals:** Difference by purpose and total unexplained difference.
- **Drill-down:** `VatReconciliation` exceptions.
- **Recipients:** VAT Accountant, Finance Controller, internal auditor.
- **Reconciliation purpose:** The formal close control for the VAT balance.

#### VAT-RPT-007 — Input tax recovery and blocked tax analysis

- **Business question:** How much input tax was recovered, blocked, or apportioned, and why?
- **Grain:** One row per determination line with input tax.
- **Parameters:** Period, registration, jurisdiction, expense category, blocked reason, recovery type.
- **Columns:** Document, supplier, expense category, tax, recoverable percent, business use, recoverable,
  blocked, block reason, evidence status.
- **Totals:** Tax, recoverable, blocked by reason and category.
- **Drill-down:** `TaxLine`, `InputTaxAdjustment`.
- **Recipients:** VAT Accountant, Tax Accountant (Reviewer), internal auditor.
- **Reconciliation purpose:** Supports the input tax box and the blocked-tax control.

#### VAT-RPT-008 — Apportionment working paper

- **Business question:** What ratio was used for residual input tax, from which values, and what annual
  adjustment results?
- **Grain:** One row per registration and measurement period.
- **Parameters:** Registration, year, method, provisional or final.
- **Columns:** Taxable supplies, exempt supplies, total supplies, ratio, residual input tax,
  recoverable, blocked, provisional ratio, final ratio, adjustment, approval.
- **Totals:** Residual tax, recoverable, blocked, adjustment.
- **Drill-down:** `InputTaxAdjustment` of type `APPORTIONMENT_ANNUAL`.
- **Recipients:** VAT Manager, Finance Controller, internal auditor.
- **Reconciliation purpose:** Evidence for the annual adjustment and the special method approval.

#### VAT-RPT-009 — Capital-asset adjustment schedule

- **Business question:** Which capital assets have an input tax adjustment this year, and how was each
  computed?
- **Grain:** One row per capital asset per adjustment year.
- **Parameters:** Legal entity, registration, year, asset class, status.
- **Columns:** Asset reference, description, acquisition date, input tax, adjustment period, initial
  percent, final percent, year index, adjustment, de-minimis flag, approval.
- **Totals:** Adjustment by asset class and in total.
- **Drill-down:** `InputTaxAdjustment` of type `CAPITAL_ASSET`.
- **Recipients:** VAT Accountant, Finance Controller, internal auditor.
- **Reconciliation purpose:** Supports the annual adjustment and the asset-level evidence.

#### VAT-RPT-010 — Intra-GCC supply register

- **Business question:** Which supplies crossed GCC borders, with what evidence, and how were they
  treated?
- **Grain:** One row per `GccSupply`.
- **Parameters:** Period, direction, origin, destination, goods or services, customer registration
  status, treatment, evidence status.
- **Columns:** Supply reference, determination, origin, destination, customer, registration status,
  value, currency, treatment, customs reference, movement evidence, 2026 amendment flag, status.
- **Totals:** Value and tax by destination and treatment.
- **Drill-down:** `GccSupply`, `TaxDetermination`.
- **Recipients:** VAT Accountant, VAT Manager, internal auditor.
- **Reconciliation purpose:** Reconciles the intra-GCC return boxes to the supply records.

#### VAT-RPT-011 — E-invoice reconciliation and exception aging

- **Business question:** Which determinations were handed off, accepted, rejected, or are pending, and
  how old are the exceptions?
- **Grain:** One row per `EInvoicingHandoff`.
- **Parameters:** Period, target, status, age bucket, legal entity.
- **Columns:** Document, determination, target, handed-off time, status, external reference, rejection
  reason, retry count, age days.
- **Totals:** Count and tax value by status and age bucket.
- **Drill-down:** `EInvoicingHandoff`.
- **Recipients:** VAT Accountant, ACR and ACP specialists, internal auditor.
- **Reconciliation purpose:** Reconciles the e-invoice register to the return and the determinations.

#### VAT-RPT-012 — Filing and payment calendar

- **Business question:** Which returns are due, filed, paid, or overdue, and what is the next action?
- **Grain:** One row per registration and period.
- **Parameters:** Date range, jurisdiction, status, owner.
- **Columns:** Registration, period, due date, status, preparer, approver, filed date, net position,
  paid amount, outstanding, penalty, days overdue, next action.
- **Totals:** Payable, paid, outstanding, penalties by jurisdiction.
- **Drill-down:** `VatReturn`, `TaxAuthorityFiling`.
- **Recipients:** VAT Manager, Finance Controller, Filing Officer.
- **Reconciliation purpose:** Ensures every period has a filed return and a settled liability.

#### VAT-RPT-013 — Refund and carry-forward position

- **Business question:** What credit exists, how much is carried forward, claimed, offset, or refunded?
- **Grain:** One row per registration and period.
- **Parameters:** Registration, period range, status.
- **Columns:** Opening credit, credit generated, credit applied, refund claimed, offset applied, cash
  refunded, closing credit, authority decision, aging.
- **Totals:** Opening, generated, applied, claimed, refunded, closing.
- **Drill-down:** `VatReturn`, refund claim record.
- **Recipients:** VAT Manager, Finance Controller.
- **Reconciliation purpose:** Ties the carry-forward to the next return and the refund to the cash
  evidence.

#### VAT-RPT-014 — Override and exception report

- **Business question:** Which treatments departed from the calculated result, who approved them, and
  are any expired?
- **Grain:** One row per `TaxOverride` and unresolved exception.
- **Parameters:** Period, jurisdiction, override type, status, requester, approver.
- **Columns:** Determination, document, override type, original value, override value, reason,
  requester, approver, approved at, expiry, status, return impact.
- **Totals:** Count and tax impact by override type and status.
- **Drill-down:** `TaxOverride`, `TaxDetermination`.
- **Recipients:** VAT Manager, internal auditor, Tax Accountant (Reviewer).
- **Reconciliation purpose:** Evidence of controlled departure and audit follow-up.

#### VAT-RPT-015 — VAT evidence pack

- **Business question:** What evidence supports a filed return if the authority asks?
- **Grain:** One row per evidence item for a registration and period.
- **Parameters:** Registration, period, return version, evidence type.
- **Columns:** Evidence type, reference, date, source, related determination, related return line,
  storage reference, retention end, legal hold.
- **Totals:** Count and completeness percentage by evidence type.
- **Drill-down:** The related business object.
- **Recipients:** VAT Manager, Finance Controller, internal auditor.
- **Reconciliation purpose:** Assembles the audit-ready filing file.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The module enforces the following capability pairs. A single actor may not hold both capabilities for
the same object or period, even if the actor holds both roles.

| Capability A | Capability B | Reason |
|---|---|---|
| Author a rule pack | Approve the same rule pack | Prevents unilateral rate changes |
| Prepare a VAT return | Approve the same return | Prevents unreviewed filing |
| Prepare an amendment | Approve the same amendment | Prevents concealment of errors |
| Request an override | Approve the same override | Prevents uncontrolled treatment changes |
| Maintain a registration | Approve its deregistration | Prevents loss of registration evidence |
| Prepare a reconciliation | Sign off the same reconciliation | Preserves independent check |
| Prepare a refund claim | Approve the same refund claim | Prevents improper cash recovery |
| Approve a return | File the same return | Keeps filing evidence independent where staffing allows |

Where an organization cannot separate a pair, the exception is recorded in §12 and the approval is
flagged for controller review; the module never silently allows the pair.

### 9.2 Approval Matrix

| Object | Threshold | Required approval | Dual control |
|---|---|---|---|
| Rule pack (rate or threshold change) | All | VAT Manager; Finance Controller for a new jurisdiction or a rate decrease | Yes for new jurisdiction |
| Rule pack (editorial or source update) | All | VAT Manager | No |
| VAT return | Net payable or credit below the configured return threshold | VAT Accountant prepares, VAT Manager approves | No |
| VAT return | At or above the configured return threshold | VAT Manager and Finance Controller | Yes |
| Return amendment | Below the configured amendment threshold | VAT Manager | No |
| Return amendment | At or above the configured amendment threshold | VAT Manager and Finance Controller | Yes |
| Manual override | All | Tax Accountant review and VAT Manager approval | Yes |
| Refund claim | All | VAT Manager recommends, Finance Controller approves | Yes |
| Deregistration | All | VAT Manager and Finance Controller | Yes |

Approval evidence is the actor, role, timestamp, policy identifier, decision, and comment. Delegation,
where the policy allows it, is recorded with the delegator and the delegate and does not remove the
separation-of-duties requirement.

### 9.3 Audit Trail

The module retains immutable evidence of the following business facts:

| Fact | Evidence | Retention |
|---|---|---|
| Rule pack change | Previous and new pack, approval, source reference, effective date, change summary | Life of the pack plus the retention period |
| Determination | Rule pack, rate, tax code, place-of-supply rule, party TRN and status, exchange rate, amounts, evidence, override | Retention period of the period's return |
| Registration | TRN certificate, application, authority approval, effective dates, representative | Life of the registration plus the retention period |
| Tax group | Group approval, member list changes, representative, effective dates | Life of the group plus the retention period |
| Return | Each version, box lines, drill-down, approvals, filing acknowledgement, payment evidence | Retention period |
| Amendment | Original, correction reason, authority, approval, corrected return | Retention period |
| Reconciliation | Balances, breaks, explanations, sign-off, reopening history | Retention period |
| Override | Original and new value, reason, requester, approver, expiry | Retention period |
| Intra-GCC supply | Customs declaration, transport document, customer registration, threshold calculation | Retention period |

Audit records are read-only to all roles, including the VAT Manager. Correction is by a new record
that references the old one. Internal Audit can read every record but cannot change any.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| VAT control accounts to return | Every period before close | 0.01 in the return currency | Investigate, correct, or approve an explanation; no sign-off with an open break |
| Return boxes to source determinations | Every period | Zero, with an out-of-period exception list | Correct the source or explain the timing |
| Determinations to e-invoices | Every period | Zero, with rejected and pending items explained | Correct and re-hand off; age the exception |
| GCC supply register to return boxes | Every period | Zero | Correct the register or the box |
| Registration status to master data | Monthly | Zero | Update the registration or the master data |
| Carry-forward to next return opening | Every period | Zero | Correct the opening balance with approval |

**Period controls.** Each `VatPeriod` has a due date and an owner. The return cannot be approved while
an unresolved blocking exception exists. A filed return is locked. A period is closed only after the
return is filed, the liability is paid or a credit is accepted, and the reconciliations are signed off.
Reopening a closed period requires the Finance Controller and records the reason. The VAT period is
independent of the accounting period; a ledger period that is closed does not reopen a VAT period, and
a VAT period does not close a ledger.

**Statutory timing.** The UAE due date is 28 days after the period end for the periods in the baseline;
other jurisdictions use the configured offset. The module raises a reminder at the configured number of
days before the due date and an overdue alert after it, in business terms, without prescribing a
notification mechanism.

### 9.5 Compliance and Retention

| Record | Jurisdiction | Retention | Legal hold |
|---|---|---|---|
| Tax invoices, credit notes, and the determinations behind them | Each implemented jurisdiction | Configured retention years, default 7, subject to the authority's rule | Yes; hold blocks deletion |
| VAT returns, amendments, acknowledgements, and payment evidence | Each implemented jurisdiction | Configured retention years, default 7, running from the filing date | Yes |
| Customs and intra-GCC movement evidence | Origin and destination jurisdictions | Configured retention years, default 7 | Yes |
| Rule packs and the legal source behind each rate or threshold | All | Life of the pack plus the retention period | Yes |
| Approvals and overrides | All | Retention period of the affected return | Yes |
| Registration certificates and authority correspondence | Each implemented jurisdiction | Life of the registration plus the retention period | Yes |

The module must not state a retention period as a legal conclusion. Retention is configuration with a
jurisdiction and a review date, and the compliance owner confirms it against the current authority
requirement. Personal data in invoices is limited to what the tax law requires; full invoice images are
not retained by this module.

---

## 10. Configuration Parameters

Configuration is business policy, not a settings screen. Every parameter has a scope, a default, an
allowed range, a business effect, and an effective-timing rule. Jurisdiction-scoped parameters are
held inside the country rule pack; changing one requires a new rule pack version. Defaults are the
2026 baseline and are marked for verification where §1.3.1 says so.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| VAT-CFG-001 | Default jurisdiction per legal entity | string(2) | Set at implementation | AE, SA, BH, OM, QA, KW | Legal entity | Selects the jurisdiction when a document does not name one; never overrides a stated jurisdiction | Immediately on save |
| VAT-CFG-002 | Rule pack activation mode | enum(AUTO_ON_DATE\|MANUAL) | AUTO_ON_DATE | The two values | Jurisdiction | Automatic activation on the effective date or manual activation by the VAT Manager | From the next activation |
| VAT-CFG-003 | UAE registration thresholds | object(money, money) | AED 375,000.00 / AED 187,500.00 | 0.00 to AED 100,000,000.00 | UAE | Mandatory and voluntary registration obligations | From the rule pack effective date |
| VAT-CFG-004 | Saudi registration thresholds | object(money, money) | SAR 375,000.00 / SAR 187,500.00 | 0.00 to SAR 100,000,000.00 | Saudi Arabia | Mandatory and voluntary registration obligations; verify with ZATCA | From the rule pack effective date |
| VAT-CFG-005 | Bahrain mandatory threshold | money | BHD 37,500.000 | 0.000 to BHD 10,000,000.000 | Bahrain | Mandatory registration obligation; voluntary threshold is disabled until confirmed | From the rule pack effective date |
| VAT-CFG-006 | Oman registration thresholds | object(money, money) | OMR 38,500.000 / OMR 19,250.000 | 0.000 to OMR 10,000,000.000 | Oman | Mandatory and voluntary registration obligations | From the rule pack effective date |
| VAT-CFG-007 | Threshold measurement window | int(months) | 12 | 1 to 24 | Jurisdiction | Length of the rolling window used for the threshold test | From the rule pack effective date |
| VAT-CFG-008 | Threshold application window | int(days) | 30 | 0 to 90 | Jurisdiction | Days allowed to apply after a mandatory crossing | From the rule pack effective date |
| VAT-CFG-009 | Return frequency rule | object | Quarterly below the turnover threshold, monthly at or above | Any documented turnover rule | Jurisdiction | Assigns monthly, quarterly, or annual periods | From the rule pack effective date |
| VAT-CFG-010 | Filing due-date rule | object | UAE 28 days; others last day of the following month | Any documented offset | Jurisdiction | Computes the period due date and the filing calendar | From the rule pack effective date |
| VAT-CFG-011 | Rounding scope | enum(LINE\|DOCUMENT) | LINE | The two values | Jurisdiction | Whether tax is rounded per line or per document | From the rule pack effective date |
| VAT-CFG-012 | Rounding mode | enum(HALF_UP\|HALF_EVEN\|DOWN) | HALF_UP | The three values | Jurisdiction | Rounding behaviour at the stated scope | From the rule pack effective date |
| VAT-CFG-013 | Default tax-inclusive flag | bool | false | true or false | Document type | Whether a new document is treated as tax-inclusive by default | Immediately on save |
| VAT-CFG-014 | Apportionment method | enum(TURNOVER_RATIO\|SPECIAL_METHOD\|DIRECT_ONLY) | TURNOVER_RATIO | The three values | Registration | Method used for residual input tax | From the period after approval |
| VAT-CFG-015 | Apportionment ratio precision | int(decimals) | 6 | 4 to 8 | Registration | Precision of the recovery ratio before amounts are rounded | From the rule pack effective date |
| VAT-CFG-016 | Blocked input tax categories | array(string) | Entertainment, personal use, certain motor vehicles | Configured category list | Jurisdiction | Categories whose input tax is not recoverable | From the rule pack effective date |
| VAT-CFG-017 | Capital-asset adjustment periods and de minimis | object(int, int, decimal) | 5 years movable, 10 years immovable, 0.00% de minimis | 1 to 20 years; 0.00 to 10.00% | Jurisdiction | Annual adjustment period and the threshold below which no adjustment is made | From the rule pack effective date |
| VAT-CFG-018 | Bad-debt relief enabled and period | object(bool, int) | Enabled, 6 months | Enabled or disabled; 0 to 24 months | Jurisdiction | Whether and when output tax relief may be claimed | From the rule pack effective date |
| VAT-CFG-019 | Refund policy | enum(CARRY_FORWARD_ONLY\|REFUND_ON_APPLICATION\|OFFSET_AND_REFUND) | CARRY_FORWARD_ONLY | The three values | Jurisdiction | Whether a credit is carried forward, refunded on application, or offset first | From the rule pack effective date |
| VAT-CFG-020 | Return approval threshold | money | 100,000.00 in functional currency | 0.00 to 100,000,000.00 | Legal entity | Net position at or above which Finance Controller approval is required | Immediately on save |
| VAT-CFG-021 | Amendment approval threshold | money | 50,000.00 in functional currency | 0.00 to 100,000,000.00 | Legal entity | Amendment value at or above which Finance Controller approval is required | Immediately on save |
| VAT-CFG-022 | Override approval level | enum(SINGLE\|DUAL) | DUAL | The two values | Legal entity | Whether an override needs one or two approvers | Immediately on save |
| VAT-CFG-023 | E-invoicing handoff mode | enum(NONE\|UEI\|ZAT) | Per jurisdiction: UAE UEI, Saudi ZAT, others NONE | The three values | Jurisdiction | Whether invoice tax data is handed off and to which target | From the rule pack effective date |
| VAT-CFG-024 | Tax group enabled | bool | false; true where confirmed | true or false | Jurisdiction | Whether group registration and group returns are available | From the rule pack effective date |
| VAT-CFG-025 | Non-resident registration rule | enum(ALWAYS\|THRESHOLD\|REPRESENTATIVE_REQUIRED) | ALWAYS for UAE; verify others | The three values | Jurisdiction | Whether a non-resident must register, and whether a representative is required | From the rule pack effective date |
| VAT-CFG-026 | Reconciliation tolerance | money | 0.01 in the return currency | 0.00 to 1,000.00 | Legal entity | Difference above which a reconciliation break is raised | Immediately on save |
| VAT-CFG-027 | Retention years | int(years) | 7 | 5 to 20 | Jurisdiction | How long VAT records and evidence are retained | From the rule pack effective date |
| VAT-CFG-028 | Filing channel | enum(PORTAL\|EXPORT\|MANUAL) | PORTAL where available, otherwise EXPORT | The three values | Jurisdiction | Whether the return is submitted electronically, exported, or recorded manually | Immediately on save |

---

## 11. Edge Cases and Error Handling

| Case | Handling | Outcome or error |
|---|---|---|
| A rate changes in the middle of a period | Each transaction uses the rate effective on its tax point date; the same return may contain both rates | Return boxes carry both rates with their rule-pack versions |
| A zero-rated export is missing customs evidence | The treatment is not confirmed as zero-rated; the line is held or standard-rated per the pack | `VAT-E-015`; evidence task raised |
| A credit note is issued after the original return is filed | The credit note is reported in the period of the note; if the original period must change, an amendment is created | Amendment version; original retained |
| A foreign-currency invoice has no published rate | Determination is blocked rather than using an arbitrary rate | `VAT-E-019`; the actor may enter an approved manual rate |
| An invoice is tax-inclusive and contains a zero-rated line | The zero-rated line contributes no tax; the inclusive extraction applies only to taxable lines | Base and tax reconcile; no negative tax |
| Rounding produces a one-minor-unit residual | The residual is allocated to the largest line or posted to `VAT_ROUNDING` | No unexplained difference in the journal |
| A tax group member leaves mid-period | Group membership is effective-dated; supplies before and after the change are attributed accordingly | Group return split by membership period |
| A non-resident customer has no TRN | B2B treatment may fall back to B2C or be held depending on the country pack | `VAT-E-014` or `REVIEW_REQUIRED` |
| An import has no customs value | Import VAT cannot be calculated; the line is blocked | `VAT-E-015`; no input tax |
| A posted event arrives twice | The duplicate is ignored by `event_id` | Determination remains `Posted` once |
| A return has no transactions in the period | A nil return is prepared and filed where the jurisdiction requires it | Nil return with zero boxes |
| A refund claim exceeds the credit | The claim is rejected rather than reducing a future liability | `VAT-E-031` |
| A backdated registration precedes the first generated period | Periods are generated from the registration effective date; earlier transactions use the correct period | No gap and no overlap |
| A transaction belongs to Qatar or Kuwait | No VAT is calculated; the transaction is recorded without a determination | `VAT-E-002` |
| A capital asset is disposed of before the adjustment period ends | The final adjustment is made in the disposal year; no further adjustments follow | Final `CAPITAL_ASSET` adjustment |
| A bad debt is recovered after relief | The relief is reversed in the recovery period | Negative `BAD_DEBT` adjustment |
| An e-invoice is rejected after the invoice is posted | The handoff remains open; the invoice is corrected through a credit note and a new invoice where the law requires | `VAT-E-023`; exception aged |
| A return is calculated while a determination is still `Confirmed` | The unposted determination is excluded and listed as an exception | Box drill-down shows the exclusion |
| A rule pack is withdrawn after use | Withdrawal is blocked once a determination references it; a superseding pack is required | `VAT-E-006` |
| A period due date falls on a weekend or holiday | The due date is not silently moved; the calendar shows the statutory date and the reminder is advanced | Displayed due date unchanged |
| An approval policy is missing | The default policy applies and the approval is flagged | `DEFAULT_POLICY` marker |
| A ledger period is closed but the VAT period is open | The return may be prepared and filed; the posting instruction is `posting_ready = false` for that ledger | `VAT-E-030` for the posting, not for filing |
| A tax code is retired while an open document references it | The document keeps its snapshot; new documents cannot use the retired code | `VAT-E-013` for new use |

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. The baseline date is 2026-12-07. Rates, thresholds, and filing rules are those in §1.3.1 and are
   configuration, not statements of law.
2. The UAE, Saudi Arabia, Bahrain, and Oman are implemented in this release. Qatar and Kuwait are
   `NOT_IMPLEMENTED` and produce no VAT.
3. Each legal entity has one functional currency; each registration reports in the jurisdiction's
   currency. A foreign-currency document is converted for the return, not for the invoice.
4. ACR and ACP are the production sources of sales and purchase documents. Acceptance uses the stubs
   and the extract interface `EXT-VAT-EXT-01` defined in §7.2.
5. The tax point is the invoice date unless the country pack states an earlier or later event. The
   module records the tax point explicitly on every determination.
6. A legal entity has at most one active VAT registration per jurisdiction, excluding group
   membership. A tax group has one group registration.
7. English is the working language of the module; Arabic invoice content is required only where the
   country pack says so.
8. The module provides business rules and evidence, not legal or tax advice. Ambiguities are resolved
   by tax review and recorded here.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| VAT-OQ-001 | When will Qatar and Kuwait enact VAT, and what transition rules will apply? | Determines when a rule pack can be authored and whether transitional supplies need special treatment | Tax review tracks the official gazette; enable only through an approved rule pack |
| VAT-OQ-002 | What are the current Saudi return frequency, due date, and late-filing penalty parameters? | Affects the filing calendar and penalty recording for Saudi registrations | Confirm with ZATCA; update VAT-CFG-009 and VAT-CFG-010 and record penalties as evidenced amounts |
| VAT-OQ-003 | What is Bahrain's voluntary registration threshold and its return frequency rule? | Affects voluntary registration advice and period generation | Confirm with NBR; keep voluntary disabled until confirmed |
| VAT-OQ-004 | What are Oman's return frequency, due date, group rules, and e-invoicing timetable? | Affects the Oman pack and filing calendar | Confirm with the Oman Tax Authority |
| VAT-OQ-005 | Is an intra-GCC B2B service out of scope or zero-rated in each member state? | Changes the sales treatment and the return box | Confirm per state; keep the treatment as a rule-pack parameter |
| VAT-OQ-006 | How and when will each state implement the 2026 amendment alternatives for later movement, destination collection, and refunds? | Determines the intra-GCC adjustment route and evidence | Confirm the domestic implementing rules; configure per pack |
| VAT-OQ-007 | Which domestic supplies are subject to reverse charge in each state, beyond imports and non-resident services? | Expands the reverse-charge category list and the posting template | Tax review per jurisdiction; add tax codes and pack rules |
| VAT-OQ-008 | Which states permit bad-debt relief, and on what conditions? | Determines whether VAT-FR-032 is enabled | Confirm per state; keep the feature disabled where not permitted |
| VAT-OQ-009 | Where does the VAT handoff end and the e-invoicing capability begin for credit notes and corrections? | Affects the handoff payload and rejection handling | Agree the boundary with the e-invoicing owners; keep the tax data in VAT |
| VAT-OQ-010 | What penalty amounts, interest, and waiver rules apply in each state? | Affects payment evidence and cost reporting | Confirm with each authority; keep penalties as recorded amounts, not calculated law |
| VAT-OQ-011 | How should UAE designated-zone supplies be treated for place of supply and zero-rating? | Affects UAE goods and services classification | Confirm the FTA guidance; add a designated-zone condition to the UAE pack |
| VAT-OQ-012 | What retention period applies to each record type in each state? | Affects deletion, legal hold, and storage cost | Confirm with each authority; set per jurisdiction in VAT-CFG-027 |
| VAT-OQ-013 | Should VAT ever post the net liability or the payment to the authority? | Would change the ownership boundary and the no-posting contract | Keep the current boundary: ACR/ACP post tax, GNL or CSB posts the payment, VAT records evidence |
| VAT-OQ-014 | What approval is required for a special apportionment method, and how is it evidenced? | Determines whether `SPECIAL_METHOD` can be used | Require the authority approval reference on the method configuration |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources were accessed on 2026-12-07. They are public guidance, not legal advice. Where a figure is
marked "verify" in §1.3.1, it must be confirmed against the current authority publication before
go-live.

| Tag | Source | Publisher | URL | What it informed |
|---|---|---|---|---|
| S1 | Middle East: GCC VAT Framework Update (17 June 2026) | Baker McKenzie | https://www.bakermckenzie.com/en/insight/publications/2026/06/middle-east-gcc-vat-framework-update | 2026 amendment under Saudi Council of Ministers Resolution No. 887 dated 19 May 2026; minimum standard rate of 5%; Saudi 15% and Bahrain 10%; intra-GCC supplies, supplies to non-registered persons, the SAR 10,000 threshold, import VAT at first entry, and information sharing |
| S2 | Register for VAT | UAE Government (u.ae) | https://u.ae/en/information-and-services/finance-and-investment/taxation/vat/valueaddedtaxvat | UAE 5% rate; AED 375,000 mandatory and AED 187,500 voluntary thresholds; non-resident registration; designated zones; GCC VAT Agreement context |
| S3 | File VAT returns | UAE Government (u.ae) | https://u.ae/en/information-and-services/finance-and-investment/taxation/vat/filing-a-tax-return-for-vat | 28-day filing period; quarterly below AED 150 million annual turnover and monthly at or above; carry-forward of excess input tax |
| S4 | Value Added Tax (VAT) in the Kingdom of Bahrain | Bahrain Government (bahrain.bh) | https://www.bahrain.bh/wps/portal/en/BNP/HomeNationalPortal/ContentDetailsPage/!ut/p/z0/lY9BT8JAEIX_ynpoogezQ6uAR5GEaoKgJgh7IdN2LCPtbOluG36-LfFA5ORxJu99-Z42eq2NYMs5eraCRXdvzHA7eL6HePwEsJzehfC2engfTuYDmM8i_UGiX7Q5D8WvyykMF_F4FI4m0WIV9RT-PhzMozapFU9Hr9eJVFuSADCxjVd-R2rPkme2DCDBXY0sKoQIAqipQE-Z8rbi1AWQN5x1SVXVLClXBTllv04A6uC25FS17Dr9U_-v3OWC_8o1joWcUyiZYmnJ-ZLEX3q2WDSkMMv6Hx7VdYv-pmuc43rz37W62s8-b83m6gcBLJvw/ | Bahrain 10% rate from 1 January 2022; BHD 37,500 mandatory threshold; NBR as administrator; zero-rated and exempt supplies; VAT introduced in 2019 |
| S5 | Registration | Oman Tax Authority | https://tms.taxoman.gov.om/portal/ar/web/taxportal/registration | Oman 5% rate; OMR 38,500 mandatory and OMR 19,250 voluntary thresholds; portal registration; return filing and record-keeping obligations |

**Verification note on Saudi thresholds and on Qatar and Kuwait.** The Saudi rate of 15% is confirmed
by S1. The SAR 375,000 and SAR 187,500 thresholds and the Saudi filing frequency are presented as the
project's research baseline and are marked for verification with ZATCA; the ZATCA guidance consulted
during research was available only as PDF content that could not be read in full, so it is not listed
as a fully read source. The statement that Qatar and Kuwait have not implemented VAT is a
project-baseline statement derived from the regulatory research pack and must be confirmed against the
authorities before any rule pack is enabled. No source is asserted for a fact that was not read.

**What the sources did not provide.** None of the sources is a complete legal text, a return form, or a
country-by-country rate table. Invoice content, most return-box definitions, apportionment methods,
capital-asset periods, bad-debt conditions, approval thresholds, and the entity model are the project's
own business analysis and are marked D in §13.2.

### 13.2 Derivation Notes

| Statement | Type | Basis |
|---|---|---|
| GCC VAT is a framework, not a uniform regime; member states set their own rates, thresholds, and administration | S | S1, S2, S4, S5 |
| The 2026 amendment was approved by Saudi Council of Ministers Resolution No. 887 dated 19 May 2026 and covers intra-GCC supplies, non-registered persons, imports, rate flexibility, and information sharing | S | S1 |
| The minimum standard rate is 5% and each state applies its domestic rate at or above it | S | S1 |
| UAE standard rate is 5% | S | S2 |
| Saudi standard rate is 15% | S | S1 |
| Bahrain standard rate is 10% from 1 January 2022 | S | S4 |
| Oman standard rate is 5% | S | S5 |
| UAE mandatory and voluntary thresholds are AED 375,000 and AED 187,500 | S | S2 |
| Oman mandatory and voluntary thresholds are OMR 38,500 and OMR 19,250 | S | S5 |
| Bahrain mandatory threshold is BHD 37,500 | S | S4 |
| UAE return periods are quarterly below AED 150 million turnover and monthly at or above, due within 28 days | S | S3 |
| Excess UAE input tax may be carried forward against later liabilities | S | S3 |
| Saudi registration thresholds, Saudi return frequency, Bahrain voluntary threshold and frequency, and Oman frequency and due date | D | Project research baseline; verify with the authority |
| Qatar and Kuwait have not implemented VAT as of the 2026 baseline | D | Project baseline; verify before enabling |
| The 19 owned entities, their fields, and the state machines | D | Business analysis of a country-parameterized VAT capability |
| Return boxes are configured, not hard-coded to one national form | D | Design decision required by non-uniformity |
| Tax-inclusive extraction, line and document rounding, and residual allocation | D | Arithmetic design derived from the calculation rules |
| Apportionment by turnover ratio, with an annual adjustment | D | Common VAT practice; the method is configuration, not a legal claim |
| Capital-asset adjustment over five years movable and ten years immovable | D | Common GCC practice; configured per pack and subject to confirmation |
| Bad-debt relief after six months | D | Configurable default, not a legal period |
| No VAT journal posting; ACR and ACP post the tax | D | Ownership boundary required by the module map |
| Approval thresholds and segregation-of-duties pairs | D | Governance design, configurable |
| Error codes, messages, and recovery paths | D | Business analysis |

---

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| VAT-FR-001 | Maintain jurisdictions and implementation status | Must | 3.1 |
| VAT-FR-002 | Author an effective-dated rule pack | Must | 3.1 |
| VAT-FR-003 | Approve, activate, and supersede a rule pack | Must | 3.1 |
| VAT-FR-004 | Resolve the applicable rule for a transaction | Must | 3.1 |
| VAT-FR-005 | Maintain taxable persons and registrations | Must | 3.2 |
| VAT-FR-006 | Monitor registration thresholds | Must | 3.2 |
| VAT-FR-007 | Manage tax groups | Should | 3.2 |
| VAT-FR-008 | Register and report non-resident taxable persons | Must | 3.2 |
| VAT-FR-009 | Deregister a taxable person | Must | 3.2 |
| VAT-FR-010 | Maintain tax codes and treatment categories | Must | 3.3 |
| VAT-FR-011 | Determine taxability and apply country exemptions | Must | 3.3 |
| VAT-FR-012 | Determine place of supply | Must | 3.3 |
| VAT-FR-013 | Determine import VAT | Must | 3.3 |
| VAT-FR-014 | Determine reverse-charge treatment | Must | 3.3 |
| VAT-FR-015 | Calculate tax-exclusive VAT | Must | 3.4 |
| VAT-FR-016 | Calculate tax-inclusive VAT | Must | 3.4 |
| VAT-FR-017 | Apply discounts, allowances, and deposits | Must | 3.4 |
| VAT-FR-018 | Round tax and resolve line and document differences | Must | 3.4 |
| VAT-FR-019 | Calculate in a foreign currency | Must | 3.4 |
| VAT-FR-020 | Provide sales tax determination to ACR | Must | 3.5 |
| VAT-FR-021 | Provide purchase tax determination to ACP | Must | 3.5 |
| VAT-FR-022 | Snapshot and supersede a determination | Must | 3.5 |
| VAT-FR-023 | Determine tax for imported transaction extracts | Must | 3.5 |
| VAT-FR-024 | Validate tax invoice content | Must | 3.6 |
| VAT-FR-025 | Record credit and debit notes | Must | 3.6 |
| VAT-FR-026 | Hand off invoice data to e-invoicing | Should | 3.6 |
| VAT-FR-027 | Track e-invoicing outcomes | Should | 3.6 |
| VAT-FR-028 | Determine input tax recoverability | Must | 3.7 |
| VAT-FR-029 | Block non-recoverable input tax | Must | 3.7 |
| VAT-FR-030 | Apportion residual input tax | Must | 3.7 |
| VAT-FR-031 | Adjust input tax for capital assets | Should | 3.7 |
| VAT-FR-032 | Claim bad-debt relief | Could | 3.7 |
| VAT-FR-033 | Classify an intra-GCC supply | Must | 3.8 |
| VAT-FR-034 | Record movement evidence and apply the 2026 framework amendment | Must | 3.8 |
| VAT-FR-035 | Report intra-GCC supplies | Must | 3.8 |
| VAT-FR-036 | Generate VAT periods and the filing calendar | Must | 3.9 |
| VAT-FR-037 | Calculate VAT return boxes | Must | 3.9 |
| VAT-FR-038 | Determine carry-forward, payable, or refundable position | Must | 3.9 |
| VAT-FR-039 | Review, approve, and file a return | Must | 3.9 |
| VAT-FR-040 | Amend a filed return | Must | 3.9 |
| VAT-FR-041 | Claim a refund and apply an offset | Should | 3.9 |
| VAT-FR-042 | Record payment, penalties, and filing evidence | Must | 3.9 |
| VAT-FR-043 | Reconcile VAT control accounts to the ledger | Must | 3.10 |
| VAT-FR-044 | Reconcile returns to source determinations and e-invoices | Must | 3.10 |
| VAT-FR-045 | Control manual overrides and preserve audit evidence | Must | 3.10 |

**Priority summary:** 39 Must, 5 Should (VAT-FR-007, 026, 027, 031, 041), 1 Could (VAT-FR-032).
The count of Must requirements is the go-live set.

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Account purpose | A business label for a class of ledger account, mapped to an actual account by configuration; this module names purposes and never account codes. |
| Apportionment | Allocation of residual input tax between taxable and non-taxable use. |
| Bad-debt relief | Recovery of output tax on a debt that remains unpaid after the configured period. |
| Blocked input tax | Input tax that the law or policy prohibits from being recovered; it becomes cost. |
| Carry-forward credit | Excess input tax carried into a later period instead of being refunded. |
| Country pack | The configuration bundle for one jurisdiction, implemented as versioned rule packs. |
| Credit note | A document that reduces the net, tax, and gross of an earlier invoice. |
| Determination | The complete, dated VAT treatment of a transaction, including category, place of supply, rate, amounts, recovery, and evidence. |
| Debit note | A document that increases the amount due under an earlier invoice. |
| Designated zone | A UAE zone with special VAT treatment for goods and supplies; treatment is configured, not assumed. |
| Effective dating | Binding a rate, threshold, or rule to from- and to-dates and selecting by tax point. |
| E-invoicing handoff | Transfer of invoice tax data to the UAE or Saudi e-invoicing capability, with status tracking. |
| Exempt supply | A supply outside the charge to VAT for which input tax is not recoverable. |
| Fiscal representative | A person appointed to act for a non-resident taxable person before the authority, where required. |
| Framework amendment 2026 | The amendments to the GCC Unified VAT Agreement approved on 19 May 2026. |
| Import VAT | VAT on goods entering a jurisdiction, assessed on the customs value plus duty and configured costs. |
| Input tax | VAT incurred on purchases, imports, and reverse-charge supplies. |
| Intra-GCC supply | A supply between persons in two GCC member states. |
| Mandatory registration | Registration required once taxable supplies and imports exceed the mandatory threshold. |
| Non-resident taxable person | A person without residence or establishment in the jurisdiction who may still be required to register. |
| Out-of-scope supply | A supply not within the jurisdiction's VAT charge, often because the place of supply is elsewhere. |
| Output tax | VAT charged or self-assessed on supplies and imports. |
| Place of supply | The jurisdiction whose VAT law governs a supply. |
| Recovery percentage | The proportion of input tax that may be recovered, before apportionment. |
| Representative member | The tax-group member that files the group return and holds the group registration. |
| Residual input tax | Input tax that cannot be directly attributed to taxable or exempt activity. |
| Return box | A configured reporting cell on the national return, fed by defined determinations and adjustments. |
| Reverse charge | The customer self-assesses output tax and recovers input tax instead of the supplier charging VAT. |
| Rule pack | A versioned, effective-dated set of VAT rules for one jurisdiction. |
| Tax code | A configured treatment that points to a category, rate, recoverability, and place-of-supply rule. |
| Tax group | Two or more taxable persons registered as one group with a representative member. |
| Tax point | The date that fixes the rate, rule pack, period, and reporting treatment. |
| Taxable person | A person registered, or required to register, for VAT. |
| Taxable supply | A supply within the scope of VAT that is not exempt. |
| Threshold | The value of taxable supplies and imports at which registration becomes mandatory or voluntary. |
| VAT control account | The ledger account or set of accounts holding output tax, input tax, and the net liability. |
| Zero-rated supply | A taxable supply at 0% for which input tax is recoverable. |

## Appendix C. Standalone Build Checklist

A team with only this specification and the stubs in §7.2 and §7.3 can build and accept the module by
completing the following.

**Data and configuration**

- [ ] Create the six `TaxJurisdiction` records with the status and currency of §1.3.1.
- [ ] Create at least one `VatRulePack` per implemented jurisdiction with rates, thresholds, return
      rules, invoice content, recovery rules, and rounding rules.
- [ ] Create `TaxCode` and `PlaceOfSupplyRule` records for standard, zero, exempt, out-of-scope,
      reverse-charge, and import treatments.
- [ ] Create `TaxablePerson`, `VatRegistration`, and at least one `TaxGroup` scenario.
- [ ] Configure the 28 parameters of §10 with the stated defaults and at least one deviation.

**Rules and calculations**

- [ ] Implement the 88 business rules and the 14 calculations of §4.
- [ ] Implement the 9 algorithms of §5 with the stated rounding and error behaviour.
- [ ] Reproduce every worked example to the minor unit, including the AED 0.01 residual and the
      BHD and OMR three-decimal cases.
- [ ] Implement the 14 validation rules and the 35 business errors.

**Interfaces and events**

- [ ] Implement `EXT-VAT-ACR-01` and `EXT-VAT-ACP-01` with the request and response contracts, replay,
      rejection, and supersession.
- [ ] Implement the local stubs for ACR and ACP and pass the 8 ACR and ACP conformance scenarios.
- [ ] Implement `EXT-VAT-EXT-01` with control totals and rejected-row reporting.
- [ ] Implement the optional `EXT-VAT-GNL-01`, `EXT-VAT-UEI-01`, `EXT-VAT-ZAT-01`, and
      `EXT-VAT-TAP-01` contracts and their stubs.
- [ ] Implement the 6 published and 7 consumed events with idempotency, ordering, duplicate, and
      out-of-order behaviour.
- [ ] Implement the no-posting boundary of §7.6: no journal is created, and the posting instruction is
      balanced for every template.

**Returns, reports, and controls**

- [ ] Generate periods, calculate boxes, compute the net position, and reproduce the AED 74,000.00 /
      AED 68,000.00 / AED 2,500.00 / AED 3,500.00 example.
- [ ] Implement the 15 reports with grain, parameters, totals, and drill-down.
- [ ] Implement the 8 segregation-of-duties pairs and the approval matrix of §9.2.
- [ ] Implement the 6 reconciliations with tolerance, break aging, and sign-off.
- [ ] Implement the 23 edge cases of §11 and the retention and legal-hold rules of §9.5.

**Acceptance**

- [ ] Run the 24 contract test scenarios of §7.8 against the stubs.
- [ ] Run a full period with the UAE pack, including one domestic invoice, one zero-rated export, one
      reverse-charge purchase, one import, and one credit note.
- [ ] Run a full period with the Saudi pack at 15% and with the Bahrain and Oman packs at 10% and 5%.
- [ ] Prove that a Qatar or Kuwait transaction produces no VAT and the correct error.
- [ ] Prove that a filed return is immutable and an amendment creates a new version.
- [ ] Prove that every approval is evidenced and that the preparer cannot approve their own work.
- [ ] Evidence that the module can operate from extracts only, with no ACR, ACP, GNL, or portal present,
      and that the degraded mode messages are shown in business terms.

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

**Global data in this module:** tax jurisdiction and standard rate schedules may be global library data; registrations, determinations, returns, and reconciliations are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| VatReturn | `(tenant_id, legal_entity_id, jurisdiction_code, period_start, period_end, version)` |
| TaxDetermination | `(tenant_id, source_document_type, source_document_id, line_id)` |
| TaxCode | `(tenant_id, jurisdiction_code, tax_code)` |
| VatRegistration | `(tenant_id, legal_entity_id, jurisdiction_code)` |
| VatReconciliation | `(tenant_id, legal_entity_id, jurisdiction_code, period_end)` |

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

