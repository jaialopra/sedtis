---
module_id: GEC
module_name: GCC Excise and Customs
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [ACP, ACR]
  optional: [GNL, FAS, VAT, JUR, MCR, GDT]
provides_to: [ACP, ACR, GNL, FAS, VAT]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# GCC Excise and Customs — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-08 | ERP Functional Specs project | Initial specification of the GCC excise and customs module (GEC): excise registration, goods and rates, import and domestic excise, digital stamps, excise returns; customs declarations, tariff classification, origin, valuation, duty, preferences, import-VAT handoff, payments, drawback, and landed cost for the UAE, Qatar, and Saudi Arabia. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The GCC Excise and Customs module (GEC) turns an import, a domestic production, or a dutiable supply
into the excise and customs calculations, declarations, returns, payments, and evidence that a GCC
business must produce. Its initial country scope is the **United Arab Emirates, Qatar, and the Kingdom
of Saudi Arabia**; the other GCC states are `NOT_IMPLEMENTED` in this release and are added as country
packs.

GEC covers **excise tax** on excise goods (tobacco, energy drinks, carbonated and sweetened drinks,
and other configured goods), **customs duty** under the GCC common customs tariff, **customs value**,
**tariff classification**, **origin and preferential treatment**, **import VAT handoff**, **digital
stamps**, **duty payment**, **duty drawback**, and **landed cost**.

GEC is a **calculation, declaration-preparation, and evidence** module. It does not own the purchase
order, supplier invoice, sales invoice, inventory, ledger, or fixed-asset register. ACP and ACR own the
transactions; GNL posts the duty and excise; FAS capitalises eligible duty; VAT owns the import-VAT
determination and return. GEC supplies the customs value, the duty, the excise, the evidence, and the
handoff.

The module is deliberately **country-parameterized**: the GCC customs union has a common external
tariff with exceptions, while excise goods, rates, bases, stamps, and returns differ by state. No rate,
threshold, or classification is hard-coded.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Excise is calculated correctly on import and domestic supply | Every excise transaction has a good, a rate, a basis, a quantity or value, a computed excise, and evidence. |
| Excise returns and payments are controlled | Every period has a return, a filing reference, a payment, a reconciliation, and evidence. |
| Customs duty is correct and reconciled | Every declaration has a tariff code, origin, customs value, duty rate, duty, payment, and evidence. |
| Import VAT is handed off correctly | Every import has a customs value and duty supplied to the VAT determination, with evidence. |
| Landed cost is visible | Every imported item has a landed cost including freight, insurance, duty, and non-recoverable tax. |
| Digital stamps are controlled | Every stamped good has a stamp status, a stamp reference, and a reconciliation. |
| Duty drawback is evidenced | Every drawback claim has export evidence, a calculation, a status, and a payment. |
| The module works before its peers exist | A manual declaration register, a manual rate table, and a manual payment log allow calculation and acceptance without ACP, ACR, GNL, FAS, or VAT. |

### 1.3 In Scope

1. **Excise registration and goods.** Taxpayer registration, excise goods catalogue, category, unit,
   rate, basis, digital-stamp requirement, and effective dates.
2. **Excise calculation.** Import excise, domestic production excise, deemed-supply excise, quantity
   or retail-selling-price basis, tiered rates, rounding, and evidence.
3. **Digital stamps.** Stamp requirement, issue, apply, verify, reconcile, and report.
4. **Excise returns and payments.** Period, return, filing, payment, reconciliation, penalty, and
   evidence.
5. **Customs declarations.** Import, export, transit, free-zone, and re-export declarations; header
   and line data; declaration status; broker/agent; evidence.
6. **Tariff classification and origin.** Tariff code catalogue, classification, country of origin,
   preferential origin, and the supporting evidence.
7. **Customs valuation.** Transaction value, freight, insurance, assists, royalties, adjustments,
   currency conversion, and the duty base.
8. **Customs duty.** Rate, specific or ad valorem duty, exemptions, preferences, anti-dumping or
   safeguard where configured, and duty calculation.
9. **Import VAT handoff.** Customs value plus duty plus configured costs supplied to the VAT module.
10. **Payments, drawback, and landed cost.** Duty payment, refund, drawback, landed-cost build-up,
    and reconciliation.
11. **Reports, controls, configuration, and evidence.** Excise, customs, stamp, payment, drawback,
    landed-cost, rule-pack audit, and reconstruction reports.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| VAT determination, VAT returns, and e-invoicing | Owned by GCCVAT, UEI, and ZAT. GEC supplies the customs value and duty. |
| Corporate income tax, Zakat, WHT, TP, DMTT | Owned by GCCDirectTax. |
| Purchase order, supplier invoice, sales invoice, inventory, and payment execution | Owned by ACP, ACR, and CSB. GEC supplies duty/excise and evidence. |
| General ledger, chart of accounts, journals, periods | Owned by GNL. GEC posts nothing; the transaction module posts. |
| Fixed-asset register and depreciation | Owned by FAS. GEC supplies capitalisable duty and non-recoverable tax. |
| Customs broker or freight forwarder operations | External. GEC records the broker, declaration, and evidence. |
| Legal advice, tariff rulings, valuation disputes, and litigation | External. GEC records the position and the evidence. |
| Technical declaration protocol, portal API, database schema, UI | Project-wide exclusion. GEC defines business fields, computations, statuses, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Excise and Customs Manager** | Owns the excise/customs rule packs, declarations, returns, and evidence. |
| **Customs Specialist** | Prepares declarations, classifies goods, determines origin and value, and records duty. |
| **Excise Specialist** | Maintains the goods catalogue and rates, calculates excise, and manages stamps and returns. |
| **Import/Export Coordinator** | Supplies shipment, invoice, freight, insurance, and declaration facts. |
| **Tax Counsel** | Confirms classification, origin, valuation, exemption, and dispute positions. |
| **Financial Controller** | Confirms the duty/excise cost, payment, and reconciliation. |
| **ACP Specialist** | Records the import invoice, duty, and non-recoverable tax. |
| **ACR Specialist** | Records the domestic excise sale and the excise component. |
| **Fixed Asset Accountant** | Capitalises eligible duty and non-recoverable tax. |
| **Internal Auditor** | Samples declarations, rates, payments, drawback, and evidence. |
| **External Customs/Excise Authority** | Receives declarations, returns, payments, stamps, and drawback claims. |
| **Customs Broker or Agent** | Submits declarations and returns acknowledgements and assessments. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **GEC** | The GCC Excise and Customs module. |
| **Excise** | A tax on specified goods, charged on import or domestic production. |
| **Excise good** | A good in the configured excise catalogue. |
| **Excise basis** | The basis on which excise is calculated: retail selling price, quantity, tier, or another configured basis. |
| **Digital stamp** | An authority-issued stamp applied to an excise good to evidence tax paid. |
| **Customs declaration** | The declaration of goods to customs for import, export, transit, or re-export. |
| **Tariff code** | The customs classification code that determines the duty rate and controls. |
| **Country of origin** | The country where the good was wholly obtained or substantially transformed. |
| **Customs value** | The value on which ad valorem duty is assessed, generally the transaction value adjusted to the border. |
| **Duty** | The customs duty payable on the declared goods. |
| **Preference** | A reduced or zero duty under a trade agreement or origin rule. |
| **Import VAT** | The VAT charged on import, assessed on the customs value plus duty plus configured costs. |
| **Landed cost** | The total cost of an imported item, including purchase price, freight, insurance, duty, and non-recoverable tax. |
| **Drawback** | A refund of duty on goods that are re-exported or used in a qualifying way. |
| **Rule pack** | An effective-dated set of excise/customs parameters and evidence for one jurisdiction. |

---

## 2. Domain Model

### 2.1 Owned Entities

GEC owns excise registrations, the excise goods catalogue and rates, excise transactions and returns,
digital stamps, customs declarations and lines, the tariff catalogue, customs valuation, duty
payments, drawback claims, landed-cost records, rule packs, and excise/customs evidence. It does not
own invoices, inventory, fixed assets, VAT returns, or journals.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key and every tenant-scoped unique key, foreign key, and index. Global reference
entities are listed in Appendix D. Every money, rate, percentage, quantity, and duration is an exact
decimal equivalent to Java `BigDecimal`, stored as PostgreSQL `NUMERIC`; binary floating point is not
used.

#### 2.1.1 ExciseRegistration

```json
{
  "name": "ExciseRegistration",
  "description": "The excise taxpayer registration for a legal entity in a jurisdiction.",
  "identity": ["tenant_id", "excise_registration_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "excise_registration_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "registration_number", "type": "string(40)", "required": true},
    {"name": "registered_goods", "type": "array(string(40))", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUSPENDED|CLOSED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "registration_number is unique within the jurisdiction",
    "one active registration per legal entity and jurisdiction",
    "an ACTIVE registration has at least one registered good"
  ]
}
```

#### 2.1.2 ExciseGood

```json
{
  "name": "ExciseGood",
  "description": "A good in the excise catalogue, with category, unit, basis, stamp requirement, and status.",
  "identity": ["excise_good_id"],
  "fields": [
    {"name": "excise_good_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "good_code", "type": "string(40)", "required": true},
    {"name": "description", "type": "string(200)", "required": true},
    {"name": "category", "type": "enum(TOBACCO|ENERGY_DRINK|CARBONATED|SWEETENED|ALCOHOL|PORK|SPECIAL|OTHER)",
     "required": true},
    {"name": "unit_of_measure", "type": "string(20)", "required": true},
    {"name": "excise_basis", "type": "enum(RETAIL_SELLING_PRICE|QUANTITY|TIER|VALUE|OTHER)", "required": true},
    {"name": "digital_stamp_required", "type": "bool", "required": true},
    {"name": "status", "type": "enum(ACTIVE|DEPRECATED|RETIRED)", "required": true}
  ],
  "invariants": [
    "good_code is unique within the jurisdiction",
    "an ACTIVE good has at least one active rate",
    "a RETIRED good is not used on a new transaction"
  ]
}
```

#### 2.1.3 ExciseRate

```json
{
  "name": "ExciseRate",
  "description": "An effective-dated excise rate or amount for a good and basis.",
  "identity": ["excise_rate_id"],
  "fields": [
    {"name": "excise_rate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "excise_good_id", "type": "ref(ExciseGood)", "required": true},
    {"name": "rate_type", "type": "enum(PERCENTAGE|AMOUNT_PER_UNIT|TIER)", "required": true},
    {"name": "rate_value", "type": "decimal(18,6)", "required": true},
    {"name": "currency", "type": "string(3)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "rule_pack_id", "type": "ref(GecRulePack)", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "no two ACTIVE rates for the same good overlap in date",
    "a PERCENTAGE rate is between 0 and 1000",
    "an AMOUNT_PER_UNIT rate is non-negative",
    "an ACTIVE rate cites an ACTIVE rule pack"
  ]
}
```

#### 2.1.4 ExciseTransaction

```json
{
  "name": "ExciseTransaction",
  "description": "An import, production, or deemed supply of an excise good, with the excise calculation and evidence.",
  "identity": ["tenant_id", "excise_transaction_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "excise_transaction_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "excise_registration_id", "type": "ref(ExciseRegistration)", "required": true},
    {"name": "excise_good_id", "type": "ref(ExciseGood)", "required": true},
    {"name": "transaction_type", "type": "enum(IMPORT|PRODUCTION|DEEMED_SUPPLY|OTHER)", "required": true},
    {"name": "transaction_date", "type": "date", "required": true},
    {"name": "quantity", "type": "decimal(18,6)", "required": true},
    {"name": "unit_price", "type": "money", "required": false},
    {"name": "retail_selling_price", "type": "money", "required": false},
    {"name": "excise_base", "type": "money", "required": true},
    {"name": "excise_rate", "type": "decimal(18,6)", "required": true},
    {"name": "excise_amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(DRAFT|CALCULATED|DECLARED|PAID|REVERSED)", "required": true}
  ],
  "invariants": [
    "excise_amount = round(excise_base * excise_rate, currency_scale)",
    "an IMPORT transaction cites a customs declaration",
    "a PRODUCTION transaction cites the production evidence",
    "a PAID transaction is immutable; a correction creates a reversal"
  ]
}
```

#### 2.1.5 DigitalStamp

```json
{
  "name": "DigitalStamp",
  "description": "An authority-issued digital stamp applied to an excise good.",
  "identity": ["tenant_id", "stamp_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "stamp_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "excise_good_id", "type": "ref(ExciseGood)", "required": true},
    {"name": "stamp_reference", "type": "string(80)", "required": true},
    {"name": "quantity", "type": "decimal(18,6)", "required": true},
    {"name": "issued_on", "type": "date", "required": true},
    {"name": "applied_on", "type": "date", "required": false},
    {"name": "status", "type": "enum(ISSUED|APPLIED|VOID|RECONCILED)", "required": true},
    {"name": "evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "stamp_reference is unique within the tenant and year",
    "applied quantity does not exceed issued quantity",
    "a VOID stamp is not applied",
    "issued and applied quantities reconcile"
  ]
}
```

#### 2.1.6 CustomsDeclaration

```json
{
  "name": "CustomsDeclaration",
  "description": "A customs declaration for import, export, transit, free zone, or re-export, with header and lines.",
  "identity": ["tenant_id", "declaration_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "declaration_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "declaration_number", "type": "string(40)", "required": true},
    {"name": "declaration_type", "type": "enum(IMPORT|EXPORT|TRANSIT|FREE_ZONE|RE_EXPORT|OTHER)", "required": true},
    {"name": "declaration_date", "type": "date", "required": true},
    {"name": "port_code", "type": "string(20)", "required": false},
    {"name": "broker_id", "type": "uuid", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "total_customs_value", "type": "money", "required": true},
    {"name": "total_duty", "type": "money", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|ACCEPTED|REJECTED|ASSESSED|PAID|CLOSED|AMENDED)",
     "required": true}
  ],
  "invariants": [
    "declaration_number is unique within the jurisdiction",
    "total_customs_value equals the sum of line customs values",
    "total_duty equals the sum of line duties",
    "an ACCEPTED or PAID declaration is immutable; an amendment creates a new version"
  ]
}
```

#### 2.1.7 CustomsLine

```json
{
  "name": "CustomsLine",
  "description": "A line in a customs declaration with goods, tariff code, origin, quantity, value, and duty.",
  "identity": ["tenant_id", "customs_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customs_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "declaration_id", "type": "ref(CustomsDeclaration)", "required": true},
    {"name": "line_number", "type": "integer", "required": true},
    {"name": "goods_description", "type": "string(200)", "required": true},
    {"name": "tariff_code", "type": "string(20)", "required": true},
    {"name": "country_of_origin", "type": "string(2)", "required": true},
    {"name": "quantity", "type": "decimal(18,6)", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "customs_value", "type": "money", "required": true},
    {"name": "duty_rate", "type": "decimal(9,6)", "required": true},
    {"name": "duty_amount", "type": "money", "required": true},
    {"name": "preference_code", "type": "string(40)", "required": false}
  ],
  "invariants": [
    "line_number is unique within the declaration",
    "customs_value is non-negative",
    "duty_amount = round(customs_value * duty_rate, currency_scale) for an ad valorem line",
    "a preference code requires the supporting origin evidence"
  ]
}
```

#### 2.1.8 TariffCode

```json
{
  "name": "TariffCode",
  "description": "A tariff code with description, duty rate, unit, and effective dates.",
  "identity": ["tariff_code_id"],
  "fields": [
    {"name": "tariff_code_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "tariff_code", "type": "string(20)", "required": true},
    {"name": "description", "type": "string(300)", "required": true},
    {"name": "duty_rate", "type": "decimal(9,6)", "required": true},
    {"name": "unit_of_measure", "type": "string(20)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|DEPRECATED|RETIRED)", "required": true}
  ],
  "invariants": [
    "tariff_code is unique within the jurisdiction and effective window",
    "duty_rate is between 0 and 1000",
    "a RETIRED code is not used on a new declaration"
  ]
}
```

#### 2.1.9 CustomsValuation

```json
{
  "name": "CustomsValuation",
  "description": "The customs value build-up for a declaration line: transaction value, adjustments, freight, insurance, and duty base.",
  "identity": ["tenant_id", "valuation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "valuation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customs_line_id", "type": "ref(CustomsLine)", "required": true},
    {"name": "transaction_value", "type": "money", "required": true},
    {"name": "freight", "type": "money", "required": true},
    {"name": "insurance", "type": "money", "required": true},
    {"name": "assists", "type": "money", "required": false},
    {"name": "royalties", "type": "money", "required": false},
    {"name": "other_adjustments", "type": "money", "required": false},
    {"name": "customs_value", "type": "money", "required": true},
    {"name": "valuation_method", "type": "enum(TRANSACTION_VALUE|IDENTICAL|SIMILAR|DEDUCTIVE|COMPUTED|FALLBACK)",
     "required": true}
  ],
  "invariants": [
    "customs_value = transaction_value + freight + insurance + assists + royalties + other_adjustments",
    "customs_value is non-negative",
    "a non-transaction valuation method records the reason"
  ]
}
```

#### 2.1.10 DutyPayment

```json
{
  "name": "DutyPayment",
  "description": "A customs duty or excise payment, refund, or drawback, with reference and evidence.",
  "identity": ["tenant_id", "duty_payment_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "duty_payment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "declaration_id", "type": "ref(CustomsDeclaration)", "required": false},
    {"name": "excise_return_id", "type": "uuid", "required": false},
    {"name": "payment_type", "type": "enum(DUTY|EXCISE|PENALTY|REFUND|DRAWBACK)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "paid_on", "type": "date", "required": true},
    {"name": "reference", "type": "string(80)", "required": true},
    {"name": "status", "type": "enum(SCHEDULED|PAID|RECONCILED|FAILED|REFUNDED)", "required": true}
  ],
  "invariants": [
    "a DUTY or EXCISE payment is positive; a REFUND or DRAWBACK is negative",
    "a RECONCILED payment has an authority or bank reference",
    "a payment is linked to a declaration or an excise return"
  ]
}
```

#### 2.1.11 DutyDrawback

```json
{
  "name": "DutyDrawback",
  "description": "A claim for a refund of duty on re-exported or qualifying goods.",
  "identity": ["tenant_id", "drawback_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "drawback_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "import_declaration_id", "type": "ref(CustomsDeclaration)", "required": true},
    {"name": "export_declaration_id", "type": "ref(CustomsDeclaration)", "required": true},
    {"name": "eligible_duty", "type": "money", "required": true},
    {"name": "claim_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|APPROVED|PAID|REJECTED|CLOSED)", "required": true},
    {"name": "evidence_ref", "type": "string(120)", "required": true}
  ],
  "invariants": [
    "claim_amount is not greater than eligible_duty",
    "the import and export declarations reference the same goods",
    "a PAID drawback has a payment reference"
  ]
}
```

#### 2.1.12 LandedCost

```json
{
  "name": "LandedCost",
  "description": "The landed-cost build-up for an imported item, including purchase price, freight, insurance, duty, and non-recoverable tax.",
  "identity": ["tenant_id", "landed_cost_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "landed_cost_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customs_line_id", "type": "ref(CustomsLine)", "required": true},
    {"name": "purchase_price", "type": "money", "required": true},
    {"name": "freight", "type": "money", "required": true},
    {"name": "insurance", "type": "money", "required": true},
    {"name": "duty", "type": "money", "required": true},
    {"name": "non_recoverable_tax", "type": "money", "required": true},
    {"name": "other_costs", "type": "money", "required": false},
    {"name": "landed_cost", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true}
  ],
  "invariants": [
    "landed_cost = purchase_price + freight + insurance + duty + non_recoverable_tax + other_costs",
    "landed_cost is non-negative",
    "the duty amount equals the customs line duty"
  ]
}
```

#### 2.1.13 GecRulePack

```json
{
  "name": "GecRulePack",
  "description": "An effective-dated set of excise/customs parameters for a jurisdiction, with source, legal review, and activation.",
  "identity": ["tenant_id", "rule_pack_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "domain_code", "type": "enum(EXCISE|CUSTOMS|STAMP|DRAWBACK)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "parameters", "type": "object", "required": true},
    {"name": "source_references", "type": "array(string(120))", "required": true},
    {"name": "legal_review_status", "type": "enum(PENDING|APPROVED|REJECTED|EXPIRED)", "required": true},
    {"name": "status", "type": "enum(DRAFT|IN_REVIEW|APPROVED|ACTIVE|SUPERSEDED|RETIRED)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "jurisdiction_code, domain_code, and version are unique within the tenant",
    "one ACTIVE pack per domain and date",
    "an ACTIVE pack has an APPROVED legal review",
    "a SUPERSEDED pack remains readable for reconstruction"
  ]
}
```

#### 2.1.14 GecEvidence

```json
{
  "name": "GecEvidence",
  "description": "The immutable evidence of a declaration, return, payment, stamp, drawback, or authority interaction.",
  "identity": ["tenant_id", "evidence_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "evidence_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "evidence_type", "type": "enum(DECLARATION|EXCISE_RETURN|DUTY_PAYMENT|STAMP|DRAWBACK|ASSESSMENT|OTHER)",
     "required": true},
    {"name": "related_object_type", "type": "string(40)", "required": true},
    {"name": "related_object_id", "type": "uuid", "required": true},
    {"name": "authority_reference", "type": "string(120)", "required": false},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|SUPERSEDED|VOID)", "required": true}
  ],
  "invariants": [
    "evidence is append-only",
    "content_hash changes whenever the content changes",
    "a VOID record retains its original content and the void reason"
  ]
}
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by GEC | Freshness | Fallback |
|---|---|---|---|---|
| Supplier invoice / import invoice | ACP | supplier, goods, quantity, price, freight, insurance, currency | At posting | Manual invoice register |
| Sales invoice | ACR | customer, goods, quantity, price, excise | At posting | Manual sales register |
| Customs declaration portal | Customs authority | declaration, status, assessment, payment | On submission | Manual declaration file |
| VAT determination | VAT | customs value, duty, import VAT | At determination | Manual VAT input |
| Jurisdiction and rule pack | JUR | jurisdiction, pack, effective dates | At calculation | Manual rule pack |
| Exchange rate | MCR | currency pair, rate, date | At valuation | Manual rate table |
| Fixed asset cost | FAS | capitalisable duty, non-recoverable tax | At capitalisation | Manual cost sheet |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `ExciseRegistration` → `ExciseTransaction` | one to many | A registered taxpayer has many excise transactions. |
| `ExciseGood` → `ExciseRate` | one to many | A good has effective-dated rates. |
| `ExciseGood` → `ExciseTransaction` | one to many | A transaction uses one good. |
| `ExciseGood` → `DigitalStamp` | one to many | A stamped good has many stamps. |
| `CustomsDeclaration` → `CustomsLine` | one to many | A declaration has lines. |
| `CustomsLine` → `CustomsValuation` | one to one | A line has one current valuation. |
| `CustomsLine` → `LandedCost` | one to one | A line has one current landed cost. |
| `CustomsDeclaration` → `DutyPayment` | one to many | A declaration has duty payments. |
| `DutyDrawback` → `CustomsDeclaration` | many to one | A drawback references an import and an export declaration. |
| `GecRulePack` → `ExciseRate`, `TariffCode`, `GecRulePack`-driven calculations | one to many | Every rate or duty cites the pack. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 Excise Transaction

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Good, quantity, and basis available | `DRAFT` | Transaction created |
| `DRAFT` | Calculate | Active rate and rule pack | `CALCULATED` | Excise computed |
| `CALCULATED` | Declare | Return or declaration prepared | `DECLARED` | Filing evidence |
| `DECLARED` | Pay | Payment reconciled | `PAID` | Payment evidence |
| `PAID` | Reverse | Correction approved | `REVERSED` | Reversal and replacement |

#### 2.4.2 Customs Declaration

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Header and lines available | `DRAFT` | Declaration created |
| `DRAFT` | Submit | Classification, origin, valuation, and duty complete | `SUBMITTED` | Submission evidence |
| `SUBMITTED` | Accept | Authority accepts | `ACCEPTED` | Reference |
| `SUBMITTED` | Reject | Authority rejects | `REJECTED` | Reason and correction |
| `ACCEPTED` | Assess | Assessment received | `ASSESSED` | Assessment linked |
| `ASSESSED` | Pay | Duty paid and reconciled | `PAID` | Payment evidence |
| `PAID` | Close | Evidence complete | `CLOSED` | Immutable |
| `ACCEPTED` or `PAID` | Amend | Correction approved | `AMENDED` | New version |

#### 2.4.3 Digital Stamp

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Issue | Registration and good active | `ISSUED` | Stamp reference |
| `ISSUED` | Apply | Goods produced or imported | `APPLIED` | Quantity applied |
| `APPLIED` | Reconcile | Issued equals applied | `RECONCILED` | Reconciliation evidence |
| `ISSUED` or `APPLIED` | Void | Damage, loss, or correction | `VOID` | Reason recorded |

#### 2.4.4 Drawback Claim

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Import and export evidence available | `DRAFT` | Claim created |
| `DRAFT` | Submit | Claim amount within eligible duty | `SUBMITTED` | Claim evidence |
| `SUBMITTED` | Approve | Authority approves | `APPROVED` | Approval reference |
| `APPROVED` | Pay | Refund paid | `PAID` | Payment evidence |
| `SUBMITTED` or `APPROVED` | Reject | Authority rejects | `REJECTED` | Reason and correction |
| `PAID` | Close | Evidence complete | `CLOSED` | Immutable |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| GEC-INV-001 | Every excise transaction uses an active good and an active rate for its date. |
| GEC-INV-002 | Excise is calculated on the configured basis with the configured rounding. |
| GEC-INV-003 | A stamped good's issued quantity reconciles to the applied quantity. |
| GEC-INV-004 | Every customs line has a tariff code, origin, customs value, duty rate, and duty. |
| GEC-INV-005 | Customs value equals transaction value plus the configured adjustments. |
| GEC-INV-006 | Duty equals the ad valorem or specific duty under the active rule pack. |
| GEC-INV-007 | A preference requires the supporting origin evidence. |
| GEC-INV-008 | Import VAT is handed off with the customs value and duty. |
| GEC-INV-009 | Landed cost equals purchase price plus freight, insurance, duty, and non-recoverable tax. |
| GEC-INV-010 | A drawback claim never exceeds the eligible duty. |
| GEC-INV-011 | Accepted, paid, and closed records are immutable; corrections create new versions. |
| GEC-INV-012 | GEC posts no journal entries; ACP/ACR/GNL/FAS post the duty, excise, and cost. |
| GEC-INV-013 | Money, rates, percentages, and quantities are exact decimals stored as `NUMERIC`. |
| GEC-INV-014 | Every tenant-scoped record begins its primary key with `tenant_id`. |

---

## 3. Functional Requirements

### 3.1 Registration and Catalogues

#### GEC-FR-001 — Register an excise taxpayer

- **Priority:** Must
- **Actors:** Excise Specialist, Tax Counsel
- **Statement:** The module shall register a legal entity as an excise taxpayer in a jurisdiction with
  the registration number, registered goods, status, and effective window.
- **Preconditions:** The legal entity and jurisdiction exist.
- **Trigger:** Market entry, registration, or a change of registered goods.
- **Outcome:** An `ExciseRegistration` in `DRAFT` or `ACTIVE`.
- **Rules:** GEC-BR-001
- **Acceptance criteria:**
  1. Given a UAE entity importing tobacco, when registered, then the registration records the good
     and the registration number.
  2. Given a second active registration for the same entity and jurisdiction, when saved, then the
     module rejects it with GEC-E-001.
  3. Given a registration with no registered goods, when activated, then the module rejects it with
     GEC-E-002.

#### GEC-FR-002 — Maintain an excise goods catalogue

- **Priority:** Must
- **Actors:** Excise Specialist
- **Statement:** The module shall maintain an excise goods catalogue with the good code, description,
  category, unit, excise basis, digital-stamp requirement, and status.
- **Preconditions:** The jurisdiction exists.
- **Trigger:** A new excise good or a classification change.
- **Outcome:** An `ExciseGood` in `ACTIVE` or `DEPRECATED`.
- **Rules:** GEC-BR-002
- **Acceptance criteria:**
  1. Given a new energy-drink good, when saved, then the good is `ACTIVE` and the stamp requirement is
     recorded.
  2. Given a duplicate good code in the same jurisdiction, when saved, then the module rejects it with
     GEC-E-003.
  3. Given a retired good, when a new transaction is created, then the module blocks it with GEC-E-004.

#### GEC-FR-003 — Maintain excise rates and bases

- **Priority:** Must
- **Actors:** Excise Specialist, Tax Counsel
- **Statement:** The module shall maintain effective-dated excise rates by good and basis, including
  percentage, amount per unit, or tier, and shall record the rule pack and source.
- **Preconditions:** The good is active.
- **Trigger:** A rate change or a new basis.
- **Outcome:** An `ExciseRate` in `ACTIVE` or `SUPERSEDED`.
- **Rules:** GEC-BR-003
- **Acceptance criteria:**
  1. Given a tobacco rate of 100%, when activated, then the rate is `ACTIVE` and the source is
     recorded.
  2. Given two active rates for the same good and date, when the second is activated, then the module
     rejects it with GEC-E-005.
  3. Given a rate outside the configured range, when saved, then the module rejects it with GEC-E-006.

#### GEC-FR-004 — Maintain a tariff code catalogue

- **Priority:** Must
- **Actors:** Customs Specialist
- **Statement:** The module shall maintain the tariff code catalogue with the code, description, duty
  rate, unit, and effective dates.
- **Preconditions:** The jurisdiction exists.
- **Trigger:** A tariff change or a new code.
- **Outcome:** A `TariffCode` in `ACTIVE` or `DEPRECATED`.
- **Rules:** GEC-BR-004
- **Acceptance criteria:**
  1. Given a new tariff code, when saved, then the code, description, and duty rate are recorded.
  2. Given a duplicate code and effective window, when saved, then the module rejects it with
     GEC-E-007.
  3. Given a retired code, when a new declaration uses it, then the module blocks it with GEC-E-008.

#### GEC-FR-005 — Maintain an effective-dated excise/customs rule pack

- **Priority:** Must
- **Actors:** Excise and Customs Manager, Tax Counsel
- **Statement:** The module shall maintain versioned rule packs per jurisdiction and domain with
  rates, thresholds, valuation parameters, stamp rules, drawback rules, and evidence requirements,
  together with source, legal review, approval, activation, and content hash.
- **Preconditions:** The jurisdiction and domain exist.
- **Trigger:** A rate, threshold, or procedural change.
- **Outcome:** A `GecRulePack` in `ACTIVE` or `SUPERSEDED`.
- **Rules:** GEC-BR-005
- **Acceptance criteria:**
  1. Given a customs rule change effective 2027-01-01, when the successor is approved, then the prior
     pack ends 2026-12-31.
  2. Given a pack without an approved legal review, when activated, then the module rejects it with
     GEC-E-010.
  3. Given two active packs for the same jurisdiction, domain, and date, when the second is activated,
     then the module rejects it with GEC-E-009.

### 3.2 Excise

#### GEC-FR-006 — Determine excise applicability

- **Priority:** Must
- **Actors:** Excise Specialist
- **Statement:** The module shall determine whether a transaction is subject to excise from the good,
  the transaction type, the jurisdiction, the registration, and the active rule pack, and shall record
  the basis.
- **Preconditions:** The good and registration exist.
- **Trigger:** Import, production, or deemed supply.
- **Outcome:** An applicability result with the good and rule references.
- **Rules:** GEC-BR-006
- **Acceptance criteria:**
  1. Given a tobacco import, when determined, then excise applies and the good is recorded.
  2. Given a non-excise good, when determined, then excise does not apply and the reason is recorded.
  3. Given an unregistered taxpayer, when determined, then the module blocks with GEC-E-011.

#### GEC-FR-007 — Calculate excise on import

- **Priority:** Must
- **Actors:** Excise Specialist, Customs Specialist
- **Statement:** The module shall calculate excise on an import using the customs value or the
  configured retail-selling-price basis, the quantity, the rate or tier, and the configured rounding.
- **Preconditions:** The import declaration and excise rate exist.
- **Trigger:** Import declaration.
- **Outcome:** An `ExciseTransaction` in `CALCULATED` with the excise amount.
- **Rules:** GEC-BR-007
- **Acceptance criteria:**
  1. Given an import of 1,000 units at a QAR 10.00 specific rate, when calculated, then excise is
     QAR 10,000.00.
  2. Given a retail-selling-price basis, when calculated, then excise is the rate times the RSP.
  3. Given a missing rate, when calculated, then the module blocks with GEC-E-012.

#### GEC-FR-008 — Calculate excise on production or domestic supply

- **Priority:** Must
- **Actors:** Excise Specialist
- **Statement:** The module shall calculate excise on domestic production or deemed supply using the
  good, quantity, basis, rate, and the production or sale evidence.
- **Preconditions:** The production or sale is recorded.
- **Trigger:** Production or domestic supply.
- **Outcome:** An `ExciseTransaction` in `CALCULATED` with the excise amount.
- **Rules:** GEC-BR-008
- **Acceptance criteria:**
  1. Given 10,000 litres of sweetened drink at a per-litre rate, when calculated, then excise is the
     quantity times the rate.
  2. Given a deemed supply, when calculated, then the basis and evidence are recorded.
  3. Given a production without evidence, when calculated, then the module rejects it with GEC-E-013.

#### GEC-FR-009 — Manage digital stamps

- **Priority:** Must
- **Actors:** Excise Specialist
- **Statement:** The module shall record the digital-stamp requirement, issue, application, quantity,
  and reconciliation for a stamped good, and shall report a quantity mismatch.
- **Preconditions:** The good requires a stamp.
- **Trigger:** Import, production, or stamp reconciliation.
- **Outcome:** A `DigitalStamp` in `ISSUED`, `APPLIED`, or `RECONCILED`.
- **Rules:** GEC-BR-009
- **Acceptance criteria:**
  1. Given 10,000 stamps issued and 9,500 applied, when reconciled, then 500 are outstanding and
     reported.
  2. Given an applied quantity above the issued quantity, when recorded, then the module rejects it
     with GEC-E-014.
  3. Given a void stamp, when applied, then the module blocks it with GEC-E-014.

#### GEC-FR-010 — Prepare an excise return

- **Priority:** Must
- **Actors:** Excise Specialist
- **Statement:** The module shall prepare an excise return for a period with the goods, quantities,
  bases, rates, excise, credits, and evidence, in a versioned and approvable form.
- **Preconditions:** The period's excise transactions are calculated.
- **Trigger:** Return cycle.
- **Outcome:** An `ExciseReturn` in `DRAFT` or `IN_REVIEW`.
- **Rules:** GEC-BR-010
- **Acceptance criteria:**
  1. Given a month of transactions, when prepared, then the return total equals the sum of the
     transactions.
  2. Given a missing good category, when prepared, then the module rejects it with GEC-E-015.
  3. Given an approved return, when a correction is needed, then a new version is created.

#### GEC-FR-011 — File and pay excise

- **Priority:** Must
- **Actors:** Excise Specialist, Financial Controller
- **Statement:** The module shall record the excise filing, the authority reference, the payment or
  refund, the due date, and the reconciliation of the filed amount to the paid amount.
- **Preconditions:** The return is approved.
- **Trigger:** Filing and payment.
- **Outcome:** A filed return and a reconciled payment.
- **Rules:** GEC-BR-011
- **Acceptance criteria:**
  1. Given an accepted return, when the reference is recorded, then the return is `FILED`.
  2. Given a payment different from the filed amount, when recorded, then a reconciliation case
     remains open.
  3. Given a rejected return, when recorded, then the reason is stored and a correction is required.

#### GEC-FR-012 — Reconcile excise

- **Priority:** Must
- **Actors:** Excise Specialist, Internal Auditor
- **Statement:** The module shall reconcile the excise transactions, return, payment, stamp
  consumption, and authority statement, and shall correct a difference by reversal and replacement.
- **Preconditions:** A return and payment exist.
- **Trigger:** Reconciliation cycle or authority statement.
- **Outcome:** A reconciliation result and correction proposals.
- **Rules:** GEC-BR-012
- **Acceptance criteria:**
  1. Given a statement that matches the return, when reconciled, then the period is `RECONCILED`.
  2. Given a stamp consumption that differs from the return, when reconciled, then a correction is
     proposed.
  3. Given a difference, when corrected, then the original transaction is reversed and replaced.

### 3.3 Customs

#### GEC-FR-013 — Capture a customs declaration

- **Priority:** Must
- **Actors:** Customs Specialist, Import/Export Coordinator
- **Statement:** The module shall capture a customs declaration with the type, date, port, broker,
  currency, lines, values, duty, and status, and shall validate the header and line totals.
- **Preconditions:** The legal entity and jurisdiction exist.
- **Trigger:** Import, export, transit, free-zone, or re-export.
- **Outcome:** A `CustomsDeclaration` in `DRAFT`.
- **Rules:** GEC-BR-013
- **Acceptance criteria:**
  1. Given a two-line import, when captured, then the total customs value and duty equal the line
     sums.
  2. Given a missing tariff code on a line, when validated, then the module rejects it with GEC-E-016.
  3. Given a declaration amendment, when submitted, then a new version is created and the prior
     remains.

#### GEC-FR-014 — Classify goods under the tariff

- **Priority:** Must
- **Actors:** Customs Specialist, Tax Counsel
- **Statement:** The module shall classify goods under the tariff code catalogue, record the
  classification basis, and validate that the code is active on the declaration date.
- **Preconditions:** The goods description is available.
- **Trigger:** Declaration preparation or a classification ruling.
- **Outcome:** A tariff code and basis on each line.
- **Rules:** GEC-BR-014
- **Acceptance criteria:**
  1. Given a good description, when classified, then the tariff code and duty rate are recorded.
  2. Given an inactive code, when used, then the module rejects it with GEC-E-008.
  3. Given a classification ruling, when recorded, then the basis and evidence are linked.

#### GEC-FR-015 — Determine origin and preference

- **Priority:** Must
- **Actors:** Customs Specialist, Tax Counsel
- **Statement:** The module shall record the country of origin, the preferential origin basis, the
  preference code, and the supporting evidence, and shall apply the preference only when the evidence
  is approved.
- **Preconditions:** The goods and origin facts are available.
- **Trigger:** Declaration preparation or a preference claim.
- **Outcome:** An origin and preference result per line.
- **Rules:** GEC-BR-015
- **Acceptance criteria:**
  1. Given a GCC-origin good with a valid certificate, when claimed, then the preference applies.
  2. Given a preference claim without evidence, when submitted, then the module rejects it with
     GEC-E-017.
  3. Given a non-preferential origin, when declared, then the standard duty rate applies.

#### GEC-FR-016 — Determine customs value

- **Priority:** Must
- **Actors:** Customs Specialist
- **Statement:** The module shall determine the customs value from the transaction value plus freight,
  insurance, assists, royalties, and configured adjustments, or from an approved alternative valuation
  method, and shall record the basis.
- **Preconditions:** The invoice and shipment costs are available.
- **Trigger:** Declaration preparation.
- **Outcome:** A `CustomsValuation` with the customs value and method.
- **Rules:** GEC-BR-016
- **Acceptance criteria:**
  1. Given a transaction value of USD 100,000, freight USD 5,000, and insurance USD 1,000, when
     valued, then the customs value is USD 106,000.
  2. Given an assist of USD 10,000, when valued, then it is included and recorded.
  3. Given a non-transaction method, when used, then the reason is recorded.

#### GEC-FR-017 — Calculate customs duty

- **Priority:** Must
- **Actors:** Customs Specialist
- **Statement:** The module shall calculate customs duty from the customs value, the tariff duty rate
  or specific duty, the preference, and the configured rounding, and shall record the duty per line
  and in total.
- **Preconditions:** The customs value and tariff code are determined.
- **Trigger:** Declaration preparation.
- **Outcome:** A duty amount per line and a declaration total.
- **Rules:** GEC-BR-017
- **Acceptance criteria:**
  1. Given a customs value of AED 100,000 and a 5% duty rate, when calculated, then duty is AED
     5,000.
  2. Given a specific duty, when calculated, then duty is quantity times the amount per unit.
  3. Given a preference, when calculated, then the reduced or zero rate applies.

#### GEC-FR-018 — Apply exemptions and preferences

- **Priority:** Must
- **Actors:** Customs Specialist, Tax Counsel
- **Statement:** The module shall apply an exemption, preference, or suspension only with the
  effective rule, the qualifying evidence, and the approval, and shall record the basis.
- **Preconditions:** A claim is made.
- **Trigger:** Declaration or post-clearance adjustment.
- **Outcome:** An exemption or preference amount with evidence.
- **Rules:** GEC-BR-018
- **Acceptance criteria:**
  1. Given a valid exemption certificate, when applied, then the duty is reduced and the evidence is
     linked.
  2. Given an expired exemption, when applied, then the module rejects it with GEC-E-018.
  3. Given a preference above the standard rate, when applied, then the standard rate is used.


#### GEC-FR-019 — Hand off import VAT

- **Priority:** Must
- **Actors:** Customs Specialist, Tax Accountant
- **Statement:** The module shall hand off the customs value, customs duty, and configured includible
  costs to the VAT determination for import VAT, and shall record the handoff and the returned VAT
  evidence.
- **Preconditions:** The declaration's customs value and duty are calculated.
- **Trigger:** Import declaration or VAT determination.
- **Outcome:** An import-VAT handoff with the base, duty, and evidence.
- **Rules:** GEC-BR-019
- **Acceptance criteria:**
  1. Given a customs value of AED 50,000 and duty of AED 2,500, when handed off, then the base is AED
     52,500 and the handoff is recorded.
  2. Given a missing duty, when handed off, then the module blocks with GEC-E-019.
  3. Given a VAT correction, when returned, then the import evidence is updated without changing the
     customs declaration.

#### GEC-FR-020 — Record duty payment

- **Priority:** Must
- **Actors:** Customs Specialist, Financial Controller
- **Statement:** The module shall record a duty payment, refund, or offset with the amount, date,
  reference, declaration, and evidence, and shall reconcile it to the assessed duty.
- **Preconditions:** The declaration is assessed or accepted.
- **Trigger:** Payment or refund.
- **Outcome:** A `DutyPayment` in `PAID` or `RECONCILED`.
- **Rules:** GEC-BR-020
- **Acceptance criteria:**
  1. Given an assessed duty of AED 5,000, when paid, then the payment reference is recorded and the
     declaration is reconciled.
  2. Given a partial payment, when recorded, then a balance remains and is reported.
  3. Given a refund, when recorded, then the amount is negative and the evidence is linked.

#### GEC-FR-021 — Manage duty drawback

- **Priority:** Should
- **Actors:** Customs Specialist, Financial Controller
- **Statement:** The module shall manage a duty drawback claim with the import and export evidence,
  the eligible duty, the claim amount, the authority status, and the payment.
- **Preconditions:** The goods are re-exported or qualify.
- **Trigger:** Re-export or a drawback claim.
- **Outcome:** A `DutyDrawback` in `SUBMITTED`, `APPROVED`, `PAID`, or `REJECTED`.
- **Rules:** GEC-BR-021
- **Acceptance criteria:**
  1. Given eligible duty of AED 10,000, when claimed, then the claim is not greater than AED 10,000.
  2. Given a rejected claim, when recorded, then the reason is stored and the evidence is retained.
  3. Given an approved claim, when paid, then the payment reference is recorded.

### 3.4 Landed Cost and Evidence

#### GEC-FR-022 — Calculate landed cost

- **Priority:** Must
- **Actors:** Customs Specialist, ACP Specialist
- **Statement:** The module shall calculate the landed cost of an imported item from the purchase
  price, freight, insurance, duty, non-recoverable tax, and other configured costs, and shall provide
  the cost to ACP/FAS.
- **Preconditions:** The customs line and duty are calculated.
- **Trigger:** Import declaration or cost capitalization.
- **Outcome:** A `LandedCost` with the build-up and evidence.
- **Rules:** GEC-BR-022
- **Acceptance criteria:**
  1. Given purchase AED 100,000, freight AED 5,000, insurance AED 1,000, duty AED 5,300, and
     non-recoverable tax AED 0, when calculated, then landed cost is AED 111,300.
  2. Given recoverable VAT, when calculated, then it is excluded from the landed cost.
  3. Given a missing duty, when calculated, then the module blocks with GEC-E-020.

#### GEC-FR-023 — Record a customs dispute

- **Priority:** Should
- **Actors:** Customs Specialist, Tax Counsel
- **Statement:** The module shall record a customs assessment, valuation dispute, classification
  dispute, or penalty with the grounds, amount, stage, deadlines, evidence, and outcome.
- **Preconditions:** An assessment or dispute exists.
- **Trigger:** Authority notice or objection.
- **Outcome:** A dispute record linked to the declaration.
- **Rules:** GEC-BR-023
- **Acceptance criteria:**
  1. Given a valuation dispute, when recorded, then the grounds and deadline are stored.
  2. Given a hearing date, when recorded, then the calendar is updated.
  3. Given an outcome, when recorded, then the declaration and payment are updated.

#### GEC-FR-024 — Retain and reconstruct evidence

- **Priority:** Must
- **Actors:** Internal Auditor, Tax Counsel
- **Statement:** The module shall retain every declaration, return, payment, stamp, drawback, and
  dispute record for the configured period and shall reconstruct the excise/customs position as of a
  historical date.
- **Preconditions:** The records exist.
- **Trigger:** Audit, dispute, or authority inquiry.
- **Outcome:** A reconstruction with the original rule pack, inputs, and evidence.
- **Rules:** GEC-BR-024
- **Acceptance criteria:**
  1. Given a historical declaration, when reconstructed, then the rule-pack version and inputs are
     returned.
  2. Given a later amendment, when reconstructing the original, then the original is preserved.
  3. Given missing evidence, when reconstructed, then the gap is reported, not substituted.

#### GEC-FR-025 — Produce excise/customs reports

- **Priority:** Must
- **Actors:** Excise and Customs Manager, Internal Auditor
- **Statement:** The module shall produce the reports in §8 with the stated grain, parameters, and
  reconciliation purpose, filtered by tenant and period.
- **Preconditions:** The underlying records exist.
- **Trigger:** Filing, close, management review, or audit.
- **Outcome:** A report with a version reference and reconciliation.
- **Rules:** GEC-BR-025
- **Acceptance criteria:**
  1. Given an excise report, when generated, then the total reconciles to the return.
  2. Given a customs report, when generated, then the total duty reconciles to the declarations.
  3. Given a landed-cost report, when generated, then the cost reconciles to the ACP/FAS postings.

### 3.5 Interfaces and Degraded Modes

#### GEC-FR-026 — Consume an ACP import invoice

- **Priority:** Must
- **Actors:** ACP Specialist, Customs Specialist
- **Statement:** The module shall consume an import invoice or shipment with the supplier, goods,
  quantity, price, freight, insurance, currency, and declaration reference, and shall validate the
  data needed for excise and customs.
- **Preconditions:** The import invoice exists.
- **Trigger:** Import posting or declaration preparation.
- **Outcome:** An import data record linked to the declaration.
- **Rules:** GEC-BR-026
- **Acceptance criteria:**
  1. Given an import invoice with goods and freight, when consumed, then the customs value inputs are
     complete.
  2. Given a missing quantity, when validated, then the module rejects it with GEC-E-021.
  3. Given a corrected invoice, when received, then the prior import data is superseded.

#### GEC-FR-027 — Hand off duty and excise

- **Priority:** Must
- **Actors:** Customs Specialist, Excise Specialist
- **Statement:** The module shall hand off the calculated duty and excise to ACP, ACR, GNL, and FAS with
  the amount, account purpose, cost object, and evidence, and shall record the posting references.
- **Preconditions:** The duty or excise is calculated.
- **Trigger:** Declaration, return, or cost capitalization.
- **Outcome:** A handoff record with the posting references.
- **Rules:** GEC-BR-027
- **Acceptance criteria:**
  1. Given a duty of AED 5,000 on an import, when handed off to ACP, then the amount and evidence are
     recorded.
  2. Given a domestic excise sale, when handed off to ACR, then the excise component is recorded.
  3. Given a capitalisable duty, when handed off to FAS, then the cost and evidence are recorded.

#### GEC-FR-028 — Operate without ACP, ACR, or JUR

- **Priority:** Must
- **Actors:** Excise and Customs Manager
- **Statement:** The module shall operate in a standalone mode using a manual import register, a
  manual sales register, a manual rate table, and manual filing evidence, with every manual step
  visible and audited.
- **Preconditions:** The optional peers are absent.
- **Trigger:** Standalone deployment or peer outage.
- **Outcome:** Calculations, declarations, and evidence with a degraded-mode marker.
- **Rules:** GEC-BR-028
- **Acceptance criteria:**
  1. Given no ACP, when an import register is imported, then the calculation runs and the degraded mode
     is shown.
  2. Given no JUR, when a manual rule pack is loaded, then the calculation runs and the pack is
     recorded.
  3. Given no ACR, when a domestic excise sale is imported, then the excise is calculated and the
     handoff is manual.

#### GEC-FR-029 — Publish excise/customs events

- **Priority:** Should
- **Actors:** Customs Specialist
- **Statement:** The module shall publish the business events in §7.4 and consume the events in §7.5,
  with the business key and idempotency.
- **Preconditions:** The relevant state change occurs.
- **Trigger:** Declaration, return, payment, stamp, drawback, or rule-pack activation.
- **Outcome:** An event with the business payload.
- **Rules:** GEC-BR-029
- **Acceptance criteria:**
  1. Given an accepted declaration, when published, then it carries the declaration, duty, and
     reference.
  2. Given a paid excise return, when published, then it carries the period, total, and reference.
  3. Given a duplicate event, when consumed, then the consumer can deduplicate by the business key.

#### GEC-FR-030 — Determine customs procedure

- **Priority:** Must
- **Actors:** Customs Specialist
- **Statement:** The module shall determine the customs procedure (import, export, transit, free zone,
  re-export, or other) from the shipment facts and the configured rules, and shall apply the
  procedure-specific declaration, duty, and evidence requirements.
- **Preconditions:** The shipment facts are available.
- **Trigger:** Declaration preparation.
- **Outcome:** A procedure code and the applicable requirements.
- **Rules:** GEC-BR-030
- **Acceptance criteria:**
  1. Given goods entering a free zone, when determined, then the free-zone procedure applies.
  2. Given goods re-exported, when determined, then the re-export procedure applies and drawback is
     assessed.
  3. Given an unknown procedure, when determined, then the module blocks with GEC-E-022.

#### GEC-FR-031 — Manage a customs broker

- **Priority:** Should
- **Actors:** Customs Specialist
- **Statement:** The module shall record the customs broker or agent, the authorization, the
  declaration submission, the acknowledgement, and the fee, and shall link the broker to the
  declaration.
- **Preconditions:** A broker is engaged.
- **Trigger:** Declaration preparation or broker change.
- **Outcome:** A broker record linked to the declaration.
- **Rules:** GEC-BR-031
- **Acceptance criteria:**
  1. Given a broker submission, when recorded, then the broker, authorization, and reference are
     linked.
  2. Given an expired authorization, when used, then the module rejects it with GEC-E-023.
  3. Given a broker fee, when recorded, then the cost is linked to the declaration.

#### GEC-FR-032 — Simulate a rate change

- **Priority:** Should
- **Actors:** Excise and Customs Manager, Tax Counsel
- **Statement:** The module shall simulate a proposed excise or customs rate change against a selected
  population and period and report the effect on duty, excise, landed cost, and cash before release.
- **Preconditions:** The proposed change is in a draft rule pack.
- **Trigger:** Planning or pre-release review.
- **Outcome:** A simulation result with the affected transactions and amounts.
- **Rules:** GEC-BR-032
- **Acceptance criteria:**
  1. Given a rate change, when simulated, then the change in duty and excise is reported.
  2. Given a classification change, when simulated, then the affected declarations are listed.
  3. Given an unsupported population, when simulated, then the module rejects it with GEC-E-024.

#### GEC-FR-033 — Record a voluntary disclosure

- **Priority:** Should
- **Actors:** Tax Counsel, Excise and Customs Manager
- **Statement:** The module shall record a voluntary disclosure of an excise or customs error with the
  period, amount, cause, correction, authority reference, and penalty treatment.
- **Preconditions:** An error is identified.
- **Trigger:** Self-review or authority direction.
- **Outcome:** A disclosure record with a correction and evidence.
- **Rules:** GEC-BR-033
- **Acceptance criteria:**
  1. Given an underpaid duty, when disclosed, then the amount, cause, and correction are recorded.
  2. Given a disclosure accepted by the authority, when recorded, then the reference is linked.
  3. Given a disclosure with no correction, when saved, then the module rejects it with GEC-E-025.


---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| GEC-BR-001 | One excise registration is active per legal entity and jurisdiction; it names the registered goods. | Registration | Save | GEC-E-001, GEC-E-002 |
| GEC-BR-002 | An excise good is unique within its jurisdiction and has a category, unit, basis, and stamp flag. | Goods | Save | GEC-E-003 |
| GEC-BR-003 | One excise rate is active per good and date; the rate is within the configured range. | Rates | Activation | GEC-E-005, GEC-E-006 |
| GEC-BR-004 | A tariff code is unique within its jurisdiction and effective window. | Tariff | Save | GEC-E-007 |
| GEC-BR-005 | One rule pack is active per jurisdiction and domain; an active pack has a legal review. | Rule pack | Activation | GEC-E-009, GEC-E-010 |
| GEC-BR-006 | Excise applies only to a registered taxpayer and an excise good, on the configured transaction types. | Excise | Determination | GEC-E-011 |
| GEC-BR-007 | Import excise uses the customs value or the configured RSP basis, the quantity, and the active rate. | Excise | Calculation | GEC-E-012 |
| GEC-BR-008 | Domestic excise uses the production or sale evidence, the quantity, and the active rate. | Excise | Calculation | GEC-E-013 |
| GEC-BR-009 | A digital stamp is issued and applied within the registered quantity; issued and applied quantities reconcile. | Stamps | Reconciliation | GEC-E-014 |
| GEC-BR-010 | An excise return is complete, reconciled, reviewed, and approved before filing. | Excise return | Filing | GEC-E-015 |
| GEC-BR-011 | An excise filing and payment are evidenced and reconciled. | Excise return | Filing | GEC-E-015 |
| GEC-BR-012 | Excise is reconciled across transactions, return, payment, stamps, and the authority statement. | Excise | Reconciliation | GEC-E-014 |
| GEC-BR-013 | A customs declaration has a type, date, currency, lines, total value, and total duty. | Customs | Declaration | GEC-E-016 |
| GEC-BR-014 | Every customs line uses an active tariff code on the declaration date. | Customs | Classification | GEC-E-008 |
| GEC-BR-015 | A preference is applied only with approved origin evidence and never above the standard rate. | Customs | Preference | GEC-E-017 |
| GEC-BR-016 | Customs value equals the transaction value plus freight, insurance, assists, royalties, and configured adjustments. | Customs | Valuation | GEC-E-027 |
| GEC-BR-017 | Duty equals the ad valorem or specific duty under the active tariff and rule pack. | Customs | Calculation | GEC-E-028 |
| GEC-BR-018 | An exemption is applied only with an effective certificate and approval. | Customs | Exemption | GEC-E-018 |
| GEC-BR-019 | Import VAT is handed off with the customs value, duty, and configured includible costs. | VAT handoff | Handoff | GEC-E-019 |
| GEC-BR-020 | A duty payment, refund, or offset is linked to a declaration and reconciled to the assessed duty. | Payments | Payment | GEC-E-028 |
| GEC-BR-021 | A drawback claim never exceeds the eligible duty and cites the import and export evidence. | Drawback | Claim | GEC-E-029 |
| GEC-BR-022 | Landed cost equals purchase price plus freight, insurance, duty, and non-recoverable tax. | Landed cost | Calculation | GEC-E-020 |
| GEC-BR-023 | A customs dispute records the grounds, amount, stage, deadlines, evidence, and outcome. | Disputes | Record | GEC-E-030 |
| GEC-BR-024 | Declarations, returns, payments, stamps, drawback, and disputes are retained and reconstructable. | Evidence | Retention | GEC-E-030 |
| GEC-BR-025 | Every report reconciles to its source and shows the period and rule pack. | Reporting | Report | GEC-E-030 |
| GEC-BR-026 | An ACP import invoice is complete enough for valuation, classification, and excise. | Interface | Intake | GEC-E-021 |
| GEC-BR-027 | Duty and excise are handed off with the amount, purpose, cost object, and evidence. | Interface | Handoff | GEC-E-028 |
| GEC-BR-028 | A degraded mode is visible on every result and evidence record. | Degraded mode | All | GEC-E-030 |
| GEC-BR-029 | Events are idempotent and carry the business key. | Events | Publish | GEC-E-030 |
| GEC-BR-030 | The customs procedure determines the declaration, duty, and evidence requirements. | Customs | Declaration | GEC-E-022 |
| GEC-BR-031 | A broker is authorized and linked to the declaration. | Broker | Declaration | GEC-E-023 |
| GEC-BR-032 | A simulation does not change a live declaration or return. | Simulation | Simulation | GEC-E-024 |
| GEC-BR-033 | A voluntary disclosure records the period, amount, cause, correction, and authority reference. | Disclosure | Record | GEC-E-025 |

### 4.2 Calculation Rules

#### GEC-CALC-001 — Excise at a percentage rate

**Formula:**

```text
excise_base = retail_selling_price * quantity (when the basis is RSP)
excise_amount = round(excise_base * rate, currency_scale)
```

**Rounding:** Currency scale.

**Example:** RSP AED 20.00 per unit; 1,000 units; 50% → base AED 20,000; excise AED 10,000.

**Edge cases:** A tiered rate uses the tier that applies to the quantity or price. A zero-rated good
yields zero.

#### GEC-CALC-002 — Excise at a specific rate

**Formula:**

```text
excise_amount = round(quantity * amount_per_unit, currency_scale)
```

**Rounding:** Currency scale.

**Example:** 10,000 litres at QAR 2.00 per litre → QAR 20,000.

**Edge cases:** A unit conversion is applied before the calculation and recorded. A mixed unit uses the
configured conversion.

#### GEC-CALC-003 — Customs value

**Formula:**

```text
customs_value = transaction_value + freight + insurance + assists + royalties + other_adjustments
```

**Rounding:** Currency scale; the value is expressed in the declaration currency.

**Example:** USD 100,000 + 5,000 + 1,000 + 10,000 + 0 + 0 = USD 116,000.

**Edge cases:** A non-transaction valuation method uses the approved alternative and records the
reason. A foreign-currency invoice is translated at the configured rate.

#### GEC-CALC-004 — Customs duty at an ad valorem rate

**Formula:**

```text
duty = round(customs_value * effective_rate, currency_scale)
effective_rate = preference_rate when a valid preference applies, else tariff_rate
```

**Rounding:** Currency scale.

**Example:** Customs value AED 100,000; tariff 5%; no preference → AED 5,000.

**Edge cases:** A specific duty uses quantity times the amount per unit. A preferential rate above the
standard rate is capped at the standard rate.

#### GEC-CALC-005 — Import VAT base

**Formula:**

```text
import_vat_base = customs_value + customs_duty + configured_includible_costs
```

**Rounding:** Currency scale.

**Example:** Customs value AED 50,000; duty AED 2,500 → base AED 52,500.

**Edge cases:** A recoverable duty or a special zone treatment is configured; the handoff records the
basis.

#### GEC-CALC-006 — Landed cost

**Formula:**

```text
landed_cost = purchase_price + freight + insurance + duty + non_recoverable_tax + other_costs
```

**Rounding:** Currency scale.

**Example:** AED 100,000 + 5,000 + 1,000 + 5,300 + 0 + 0 = AED 111,300.

**Edge cases:** Recoverable VAT is excluded. A recoverable duty is excluded from cost and recorded as a
receivable. A foreign-currency cost is translated at the configured rate.

#### GEC-CALC-007 — Drawback

**Formula:**

```text
eligible_duty = duty_paid_on_imported_goods * eligible_quantity / imported_quantity
claim_amount = min(eligible_duty, configured_max)
```

**Rounding:** Currency scale.

**Example:** Duty paid AED 10,000; 60% of the quantity re-exported → eligible AED 6,000; claim AED
6,000.

**Edge cases:** A claim above the eligible duty is rejected. A claim with missing export evidence is
rejected.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| GEC-VR-001 | Registration number is present and unique. | GEC-E-001 |
| GEC-VR-002 | A registered good exists before a transaction. | GEC-E-002 |
| GEC-VR-003 | Good code is unique within the jurisdiction. | GEC-E-003 |
| GEC-VR-004 | Rate is within the configured range and has no overlap. | GEC-E-005, GEC-E-006 |
| GEC-VR-005 | Tariff code is active on the declaration date. | GEC-E-008 |
| GEC-VR-006 | Declaration total equals the sum of line values and duties. | GEC-E-016 |
| GEC-VR-007 | Customs value equals the configured build-up. | GEC-E-027 |
| GEC-VR-008 | Preference has approved origin evidence. | GEC-E-017 |
| GEC-VR-009 | Stamp applied quantity does not exceed issued quantity. | GEC-E-014 |
| GEC-VR-010 | Drawback claim does not exceed eligible duty. | GEC-E-029 |
| GEC-VR-011 | Evidence hash is 64 hexadecimal characters. | GEC-E-030 |
| GEC-VR-012 | Import VAT handoff has a customs value and duty. | GEC-E-019 |

### 4.4 Error Catalog

| ID | Meaning | Trigger | Recovery |
|---|---|---|---|
| GEC-E-001 | Duplicate or invalid excise registration. | A second active registration or missing number. | Correct the registration. |
| GEC-E-002 | No registered goods. | Activation without a good. | Register at least one good. |
| GEC-E-003 | Duplicate excise good. | The good code exists in the jurisdiction. | Use a unique code. |
| GEC-E-004 | Retired good used. | A new transaction uses a retired good. | Use an active good. |
| GEC-E-005 | Duplicate active rate. | Two active rates for the same good and date. | End the prior rate. |
| GEC-E-006 | Rate out of range. | A rate is negative or above the configured maximum. | Correct the rate. |
| GEC-E-007 | Duplicate tariff code. | The code exists in the jurisdiction and window. | Use a unique code. |
| GEC-E-008 | Retired or invalid tariff code. | The code is inactive on the declaration date. | Use an active code. |
| GEC-E-009 | Duplicate active rule pack. | Two active packs for the same jurisdiction and domain. | End the prior pack. |
| GEC-E-010 | Rule pack not legally approved. | Activation without an approved legal review. | Obtain the review. |
| GEC-E-011 | Unregistered taxpayer. | Excise transaction on a taxpayer without a registration. | Register the taxpayer. |
| GEC-E-012 | Missing excise rate. | No active rate for the good and date. | Activate a rate. |
| GEC-E-013 | Production evidence missing. | A domestic excise transaction lacks production/sale evidence. | Provide the evidence. |
| GEC-E-014 | Stamp quantity mismatch. | Applied above issued or a void stamp applied. | Correct the stamp record. |
| GEC-E-015 | Excise return incomplete. | Missing good category, total, or approval. | Complete the return. |
| GEC-E-016 | Declaration incomplete. | Missing tariff code, value, or line total mismatch. | Complete the declaration. |
| GEC-E-017 | Preference evidence missing. | A preference is claimed without approved origin evidence. | Provide the evidence or apply the standard rate. |
| GEC-E-018 | Exemption expired or invalid. | An exemption is used outside its window. | Apply the standard duty. |
| GEC-E-019 | Import VAT handoff incomplete. | Missing customs value or duty. | Complete the declaration. |
| GEC-E-020 | Landed cost incomplete. | Missing duty or cost component. | Complete the cost build-up. |
| GEC-E-021 | Import invoice incomplete. | Missing goods, quantity, or value. | Complete the invoice data. |
| GEC-E-022 | Unknown customs procedure. | No procedure matches the shipment. | Select a valid procedure. |
| GEC-E-023 | Broker authorization invalid. | Expired or missing authorization. | Obtain a valid authorization. |
| GEC-E-024 | Simulation unsupported. | The selected population or period is invalid. | Select a supported population. |
| GEC-E-025 | Voluntary disclosure incomplete. | Missing correction or amount. | Complete the disclosure. |
| GEC-E-026 | Declaration duplicate. | The declaration number already exists. | Use the unique number. |
| GEC-E-027 | Invalid customs valuation. | The build-up or method is invalid. | Correct the valuation. |
| GEC-E-028 | Duty payment mismatch. | Paid differs from assessed or the handoff is incomplete. | Reconcile and correct. |
| GEC-E-029 | Drawback exceeds eligible duty. | Claim above the eligible amount. | Reduce the claim. |
| GEC-E-030 | Evidence missing or corrupt. | A declaration, return, payment, or dispute lacks evidence. | Restore the evidence; do not substitute. |


---

## 5. Algorithms

### 5.1 GEC-ALG-001 — Calculate excise

**Inputs:** Good, transaction type, quantity, value or RSP, active rate, rule pack.

**Outputs:** Excise base, rate, amount, evidence.

**Preconditions:** The taxpayer is registered; the good and rate are active.

**Postconditions:** The transaction cites the good, rate, and pack.

```text
STEPS:
  1. LET pack := ACTIVE pack FOR EXCISE ON transaction_date
  2. LET good := ACTIVE good FOR transaction.good
  3. LET rate := ACTIVE rate FOR good ON transaction_date
  4. IF rate = null THEN RAISE GEC-E-012
  5. LET base := IF rate.basis = RETAIL_SELLING_PRICE THEN RSP * quantity
                 ELSE IF rate.basis = QUANTITY THEN quantity
                 ELSE IF rate.basis = VALUE THEN transaction_value
                 ELSE tier_base(transaction, rate)
  6. LET amount := ROUND(base * rate.value, 2)
  7. RETURN {base, rate, amount, pack}
```

**Errors:** GEC-E-011, GEC-E-012.

**Example:** 1,000 units at AED 20.00 RSP with a 50% rate → base 20,000; excise 10,000.

### 5.2 GEC-ALG-002 — Determine customs value

**Inputs:** Invoice, freight, insurance, assists, royalties, adjustments, exchange rate.

**Outputs:** Customs value and valuation method.

**Preconditions:** The invoice and shipment costs are available.

**Postconditions:** The value is expressed in the declaration currency and cites the method.

```text
STEPS:
  1. LET transaction := invoice_value(declaration)
  2. LET freight := shipment_freight(declaration)
  3. LET insurance := shipment_insurance(declaration)
  4. LET adjustments := assists + royalties + other_adjustments
  5. LET value := transaction + freight + insurance + adjustments
  6. IF currency <> declaration.currency THEN
       SET value := ROUND(value * exchange_rate, 2)
  7. RETURN {value, method: TRANSACTION_VALUE, components}
```

**Errors:** GEC-E-027.

**Example:** USD 100,000 + 5,000 + 1,000 + 10,000 = USD 116,000.

### 5.3 GEC-ALG-003 — Calculate customs duty

**Inputs:** Customs value, tariff code, origin, preference, rule pack.

**Outputs:** Effective rate, duty per line, declaration total.

**Preconditions:** The value and tariff code are determined.

**Postconditions:** The duty cites the tariff, preference, and pack.

```text
STEPS:
  1. LET pack := ACTIVE pack FOR CUSTOMS ON declaration_date
  2. LET tariff := ACTIVE tariff FOR line.tariff_code
  3. LET rate := tariff.duty_rate
  4. IF line.preference IS NOT NULL AND approved_origin(line) THEN
       SET rate := MIN(rate, preference_rate(line.preference))
  5. LET duty := IF tariff.specific THEN quantity * tariff.amount_per_unit
                 ELSE ROUND(customs_value * rate, 2)
  6. RETURN {rate, duty, pack}
```

**Errors:** GEC-E-008, GEC-E-017, GEC-E-018, GEC-E-027.

**Example:** Customs value AED 100,000; tariff 5%; no preference → AED 5,000.

### 5.4 GEC-ALG-004 — Prepare a customs declaration

**Inputs:** Shipment, invoice, lines, classification, origin, valuation, duty, broker.

**Outputs:** Declaration and evidence.

**Preconditions:** The shipment and invoice are complete.

**Postconditions:** Header totals equal line sums; the declaration is ready to submit.

```text
STEPS:
  1. FOR EACH line IN shipment.lines:
       LET tariff := classify(line)
       LET origin := determine_origin(line)
       LET value := determine_value(line)
       LET duty := calculate_duty(value, tariff, origin)
       ADD line(tariff, origin, value, duty)
  2. LET total_value := SUM(line.value)
  3. LET total_duty := SUM(line.duty)
  4. IF total_value <> header.total_value OR total_duty <> header.total_duty THEN
       RAISE GEC-E-016
  5. RETURN declaration(header, lines, evidence)
```

**Errors:** GEC-E-016, GEC-E-022, GEC-E-023, GEC-E-027.

**Example:** Two lines AED 50,000 each, duty 5% each → total value 100,000; total duty 5,000.

### 5.5 GEC-ALG-005 — Reconcile excise

**Inputs:** Excise transactions, return, payment, stamps, authority statement.

**Outputs:** Reconciliation result and correction proposals.

**Preconditions:** A return and payment exist.

**Postconditions:** The period is reconciled or a case is open.

```text
STEPS:
  1. LET transactions := SUM(excise transactions FOR period)
  2. LET return := SUM(excise return lines)
  3. LET paid := SUM(payments)
  4. LET stamps := stamp_consumption(period)
  5. LET statement := authority_statement(period)
  6. IF transactions = return AND return = paid AND paid = statement THEN
       RETURN RECONCILED
  7. RETURN {status: OPEN, differences: {transactions, return, paid, stamps, statement}}
```

**Errors:** GEC-E-014, GEC-E-015, GEC-E-028.

**Example:** Transactions 100,000; return 100,000; paid 90,000; statement 90,000 → balance due 10,000.

### 5.6 GEC-ALG-006 — Calculate landed cost

**Inputs:** Purchase price, freight, insurance, duty, non-recoverable tax, other costs.

**Outputs:** Landed cost and component breakdown.

**Preconditions:** The declaration and duty are complete.

**Postconditions:** Recoverable tax is excluded; the cost is linked to ACP/FAS.

```text
STEPS:
  1. LET cost := purchase_price + freight + insurance + duty + non_recoverable_tax + other_costs
  2. IF cost < 0 THEN RAISE GEC-E-020
  3. RETURN {cost, components}
```

**Errors:** GEC-E-020.

**Example:** 100,000 + 5,000 + 1,000 + 5,300 + 0 + 0 = 111,300.

### 5.7 GEC-ALG-007 — Assess drawback

**Inputs:** Import declaration, export declaration, duty paid, quantities, configured maximum.

**Outputs:** Eligible duty, claim amount, evidence.

**Preconditions:** The goods are re-exported or qualify.

**Postconditions:** The claim does not exceed the eligible duty.

```text
STEPS:
  1. LET imported := import_declaration.line
  2. LET exported := export_declaration.line
  3. IF exported.goods <> imported.goods THEN RAISE GEC-E-029
  4. LET ratio := exported.quantity / imported.quantity
  5. LET eligible := ROUND(imported.duty * ratio, 2)
  6. LET claim := MIN(eligible, configured_max)
  7. RETURN {eligible, claim, ratio}
```

**Errors:** GEC-E-029.

**Example:** Duty 10,000; 60% re-exported → eligible 6,000; claim 6,000.

---

## 6. End-to-End Processes

### 6.1 GEC-PROC-001 — Import declaration

**Purpose:** Declare an import, calculate duty and excise, pay, and hand off import VAT and cost.

**Actors:** Import/Export Coordinator, Customs Specialist, Excise Specialist, Financial Controller.

**Trigger:** Import shipment.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Import/Export Coordinator | Supply the shipment, invoice, freight, and insurance. | GEC-FR-026 | Import data |
| 2 | Customs Specialist | Classify the goods and determine origin. | GEC-FR-014, GEC-FR-015 | Classification |
| 3 | Customs Specialist | Determine the customs value and duty. | GEC-FR-016, GEC-FR-017 | Duty |
| 4 | Excise Specialist | Calculate import excise and stamps. | GEC-FR-007, GEC-FR-009 | Excise |
| 5 | Customs Specialist | Submit the declaration and record acceptance. | GEC-FR-013 | Declaration |
| 6 | Financial Controller | Pay duty and reconcile. | GEC-FR-020 | Payment |
| 7 | Tax Accountant | Receive the import-VAT handoff. | GEC-FR-019 | VAT base |
| 8 | ACP Specialist | Record the landed cost. | GEC-FR-022 | Landed cost |

**Outputs:** Declaration, duty, excise, payment, import-VAT handoff, landed cost.

**Exceptions:** A rejected declaration is corrected and resubmitted; a valuation dispute is recorded.

### 6.2 GEC-PROC-002 — Domestic excise cycle

**Purpose:** Calculate, declare, and pay excise on domestic production or supply.

**Actors:** Excise Specialist, Financial Controller.

**Trigger:** Production or domestic sale.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Excise Specialist | Record the production or sale and the good. | GEC-FR-008 | Excise transaction |
| 2 | Excise Specialist | Calculate excise and apply stamps. | GEC-FR-008, GEC-FR-009 | Excise |
| 3 | Excise Specialist | Prepare the return. | GEC-FR-010 | Return |
| 4 | Financial Controller | Approve, file, and pay. | GEC-FR-011 | Filed and paid |
| 5 | Internal Auditor | Reconcile transactions, stamps, and return. | GEC-FR-012 | Reconciliation |

**Outputs:** Excise transaction, stamps, return, payment, reconciliation.

**Exceptions:** A stamp shortage blocks the release of the goods until the stamps are issued.

### 6.3 GEC-PROC-003 — Excise return

**Purpose:** Prepare, review, file, and reconcile the periodic excise return.

**Actors:** Excise Specialist, Tax Counsel, Financial Controller.

**Trigger:** Return period.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Excise Specialist | Aggregate the period's excise transactions. | GEC-FR-010 | Return draft |
| 2 | Tax Counsel | Review the classification and exemptions. | GEC-BR-010 | Review |
| 3 | Financial Controller | Approve and file. | GEC-FR-011 | Filed return |
| 4 | Excise Specialist | Pay and reconcile. | GEC-FR-011, GEC-FR-012 | Reconciliation |

**Outputs:** Return, filing, payment, reconciliation.

**Exceptions:** A late return records the penalty exposure and a remediation plan.

### 6.4 GEC-PROC-004 — Stamp reconciliation

**Purpose:** Reconcile issued, applied, void, and consumed digital stamps.

**Actors:** Excise Specialist, Internal Auditor.

**Trigger:** Monthly or import/production cycle.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Excise Specialist | Record issued stamps. | GEC-FR-009 | Issued |
| 2 | Excise Specialist | Record applied stamps. | GEC-FR-009 | Applied |
| 3 | Excise Specialist | Reconcile issued and applied. | GEC-BR-009 | Reconciliation |
| 4 | Internal Auditor | Sample the reconciliation. | GEC-FR-025 | Audit evidence |

**Outputs:** Stamp reconciliation and evidence.

**Exceptions:** A mismatch is reported and investigated; a void stamp is documented.

### 6.5 GEC-PROC-005 — Drawback claim

**Purpose:** Claim a refund of duty on re-exported goods.

**Actors:** Customs Specialist, Financial Controller.

**Trigger:** Re-export.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Customs Specialist | Link the import and export declarations. | GEC-FR-021 | Link |
| 2 | Customs Specialist | Calculate the eligible duty and claim. | GEC-FR-021 | Claim |
| 3 | Tax Counsel | Review the eligibility. | GEC-BR-021 | Review |
| 4 | Financial Controller | Submit and record the outcome. | GEC-FR-021 | Submitted |
| 5 | Financial Controller | Receive the refund. | GEC-FR-020 | Paid |

**Outputs:** Drawback claim, approval, payment.

**Exceptions:** A rejected claim is retained with the reason; a partial claim is recalculated.

### 6.6 GEC-PROC-006 — Voluntary disclosure

**Purpose:** Correct an excise or customs error transparently.

**Actors:** Excise and Customs Manager, Tax Counsel, Financial Controller.

**Trigger:** Self-review or authority direction.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Excise and Customs Manager | Identify the error and period. | GEC-FR-033 | Error record |
| 2 | Tax Counsel | Confirm the disclosure and penalty treatment. | GEC-BR-033 | Legal review |
| 3 | Financial Controller | Approve the correction and payment. | GEC-FR-033 | Approval |
| 4 | Excise and Customs Manager | Submit and record the reference. | GEC-FR-033 | Disclosure |
| 5 | Internal Auditor | Verify the correction and evidence. | GEC-FR-024 | Audit evidence |

**Outputs:** Disclosure, correction, payment, evidence.

**Exceptions:** A disclosure that reveals a criminal matter is escalated to legal counsel.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: ACP and ACR, represented by the local views in §2.2 and the contracts in
§7.2. Optional peers: GNL, FAS, VAT, JUR, MCR, and GDT. Their contracts are in §7.2 and §7.3; their
degraded modes are in §7.7. Every external entity used normatively has a local view in §2.2. Every
event, status, error, and convention used normatively is defined in this file.

GEC owns excise registrations, the goods and tariff catalogues, excise transactions and returns,
stamps, customs declarations and lines, valuations, duty payments, drawback, landed cost, rule packs,
and evidence. It does not own invoices, inventory, fixed assets, VAT returns, or journals.

| Data | Owner | GEC access | GEC write behavior |
|---|---|---|---|
| Registration, goods, rates, tariff, excise, declarations, valuations, duty, stamps, drawback, landed cost, rule pack, evidence | GEC | Read and write | GEC is the sole writer. |
| Supplier invoice, import shipment, payment facts | ACP | Read-only view | GEC supplies duty/excise; ACP posts. |
| Sales invoice, domestic supply | ACR | Read-only view | GEC supplies excise; ACR posts. |
| Customs value and duty for import VAT | VAT | Read-only handoff | GEC supplies; VAT determines. |
| Capitalisable duty and non-recoverable tax | FAS | Read-only handoff | GEC supplies; FAS capitalises. |
| Exchange rates | MCR | Read-only view | Never written by GEC. |
| Jurisdiction, rule pack, effective dates | JUR | Read-only view | Never written by GEC. |
| Journals, duty expense, excise liability | GNL | None | GEC posts nothing; the transaction module posts. |

### 7.2 Required Inbound Interfaces

#### EXT-GEC-ACP-01 — Consume an import invoice (v1.0.0)

- **Direction:** Inbound request/response (ACP → GEC).
- **Dependency:** Required.
- **Owner:** Accounts Payable.
- **Consumer:** GEC.
- **Purpose:** Supply the import invoice, goods, quantity, price, freight, insurance, currency, and
  shipment reference needed for valuation, classification, duty, and excise.
- **Trigger:** Import invoice or declaration.
- **Request:**

```json
{
  "request_id": "string(64)",
  "legal_entity_id": "uuid",
  "supplier_id": "uuid",
  "shipment_ref": "string(60)",
  "currency": "AED",
  "goods": [{"description": "string", "quantity": "1000", "unit_price": "20.00",
             "tariff_hint": "string", "origin": "AE"}],
  "freight": "5000.00",
  "insurance": "1000.00"
}
```

- **Response:** `{"status": "Accepted", "import_data_id": "uuid"}`
- **Success result:** The import data is accepted and available for the declaration.
- **Business errors:** GEC-E-021 incomplete invoice; GEC-E-003 duplicate line.
- **Idempotency:** The key is `shipment_ref`; a replay returns the same import data. A correction
  creates a new version.
- **Timing:** Before declaration preparation.
- **Standalone stub:** A manual import register with the same fields.
- **Data ownership:** ACP owns the invoice; GEC stores the import data and evidence.
- **Conformance scenario:** A complete import invoice is accepted; a missing quantity is rejected with
  GEC-E-021.

#### EXT-GEC-JUR-01 — Resolve an excise/customs rule pack (v1.0.0)

- **Direction:** Inbound response (JUR → GEC).
- **Dependency:** Optional; a manual rule pack is the fallback.
- **Owner:** Jurisdiction registry.
- **Consumer:** GEC.
- **Purpose:** Supply the effective-dated excise, customs, stamp, and drawback parameters.
- **Trigger:** Calculation, declaration, or return.
- **Request:** `{"jurisdiction_code": "AE", "domain_code": "CUSTOMS", "as_of_date": "2026-12-31"}`
- **Response:** `{"pack_code": "AE-CUSTOMS", "version": "1.0.0", "parameters": {}, "hash": "hex64"}`
- **Success result:** The pack is resolved with a content hash.
- **Business errors:** GEC-E-009 no pack; GEC-E-010 legal review missing.
- **Idempotency:** The key is jurisdiction, domain, and date; a replay returns the same pack.
- **Timing:** Before calculation.
- **Standalone stub:** A manual rule pack with the same fields.
- **Data ownership:** JUR owns the pack; GEC cites it.
- **Conformance scenario:** A missing pack returns GEC-E-009.

### 7.3 Provided Outbound Interfaces

#### EXT-GEC-VAT-01 — Hand off the import-VAT base (v1.0.0)

- **Direction:** Outbound request/response (GEC → VAT).
- **Dependency:** Optional; a manual VAT input is the fallback.
- **Owner:** GEC.
- **Consumer:** VAT.
- **Purpose:** Supply the customs value, duty, and includible costs for the import-VAT determination.
- **Trigger:** Accepted import declaration.
- **Request:** `{"declaration_id": "uuid", "customs_value": "50000.00", "duty": "2500.00", "currency": "AED"}`
- **Response:** `{"status": "Accepted", "vat_determination_id": "uuid", "base": "52500.00"}`
- **Success result:** VAT determines the import VAT and returns the reference.
- **Business errors:** GEC-E-019 missing value or duty.
- **Idempotency:** The key is `declaration_id`; a replay returns the same determination.
- **Timing:** After declaration acceptance.
- **Standalone stub:** A manual VAT input with the same fields.
- **Data ownership:** VAT owns the determination; GEC stores the handoff and evidence.
- **Conformance scenario:** A 50,000 value and 2,500 duty produce a 52,500 base.

#### EXT-GEC-AUTHORITY-01 — Submit a declaration or return (v1.0.0)

- **Direction:** Outbound request/response (GEC ↔ customs/excise authority).
- **Dependency:** Required external.
- **Owner:** Customs/excise authority.
- **Consumer:** GEC.
- **Purpose:** Submit a customs declaration or excise return and exchange the reference, assessment,
  and payment evidence.
- **Trigger:** Declaration or return.
- **Request:** `{"declaration_id": "uuid", "type": "IMPORT", "total_duty": "5000.00", "payload_ref": "string"}`
- **Response:** `{"status": "Accepted", "reference": "string"}`
- **Success result:** The submission is accepted and the reference is stored.
- **Business errors:** GEC-E-016, GEC-E-028.
- **Idempotency:** The key is declaration or return ID and version; a replay returns the same reference.
- **Timing:** Before the submission deadline.
- **Standalone stub:** A manual submission export and reference log.
- **Data ownership:** The authority owns the acceptance; GEC stores the evidence.
- **Conformance scenario:** An accepted declaration stores the reference; a rejected one stores the
  reason.

### 7.4 Published Events

| Event | Trigger | Payload | Consumers |
|---|---|---|---|
| `evt.gec.declaration.accepted` | A declaration is accepted. | tenant, declaration, duty, reference | ACP, GNL, VAT, audit |
| `evt.gec.excise.filed` | An excise return is filed. | tenant, period, total, reference | GNL, audit |
| `evt.gec.duty.paid` | A duty payment is reconciled. | tenant, declaration, amount, reference | ACP, GNL, audit |
| `evt.gec.stamp.applied` | Stamps are applied. | tenant, good, quantity, reference | Excise, audit |
| `evt.gec.drawback.paid` | A drawback is paid. | tenant, claim, amount, reference | GNL, audit |

### 7.5 Consumed Events

| Event | Source | Reaction |
|---|---|---|
| `evt.acp.invoice.posted` | ACP | Start import valuation and duty. |
| `evt.acr.invoice.posted` | ACR | Start domestic excise calculation. |
| `evt.vat.determination.completed` | VAT | Link the import-VAT result to the declaration. |
| `evt.jur.pack.published` | JUR | Check whether a new excise/customs pack is available. |
| `evt.fas.asset.capitalized` | FAS | Confirm the capitalisable duty and cost. |

### 7.6 General Ledger Posting Contract

**GEC posts no journal entries.** It owns no ledger account, posting template, or accounting period.
ACP posts the import invoice, duty, and non-recoverable tax; ACR posts the domestic excise sale and
excise liability; GNL posts the duty and excise expense or liability from the transaction module's
instruction; FAS capitalises eligible duty. GEC supplies the amounts, the account purposes, the cost
objects, and the evidence. If a consumer asks GEC for a journal, the answer is always "not owned."

### 7.7 Standalone and Degraded Modes

| Missing peer | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| ACP | Manual import register and manual invoice data. | Import data and evidence. | Allowed for a single importer; visibly flagged. |
| ACR | Manual domestic sales register. | Sale and excise evidence. | Allowed; ACR posting is manual. |
| JUR | Manual rule pack. | Pack, source, and hash. | Allowed; pack is approved manually. |
| VAT | Manual import-VAT input. | Customs value and duty. | Allowed; VAT is calculated outside GEC. |
| GNL | Manual posting instruction. | Duty/excise amounts and evidence. | Allowed; posting is outside GEC. |
| FAS | Manual capitalisation schedule. | Capitalisable duty and cost. | Allowed; FAS is updated manually. |

A degraded mode is visible on every result and evidence record.

### 7.8 Contract Test Scenarios

1. **Import duty:** Customs value AED 100,000, 5% duty → AED 5,000; import VAT base AED 105,000.
2. **Excise:** 1,000 units at AED 20.00 RSP, 50% → AED 10,000.
3. **Specific excise:** 10,000 litres at QAR 2.00 → QAR 20,000.
4. **Preference:** A valid GCC-origin certificate reduces the duty; a missing certificate applies the
   standard rate.
5. **Landed cost:** 100,000 + 5,000 + 1,000 + 5,300 → AED 111,300.
6. **Stamps:** 10,000 issued, 9,500 applied → 500 outstanding and reported.
7. **Drawback:** Duty AED 10,000, 60% re-exported → eligible AED 6,000.
8. **Reconciliation:** Return 100,000, paid 90,000 → balance AED 10,000.


---

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| GEC-RPT-001 | Excise transaction register | Transaction | Period, entity, good | Good, quantity, base, rate, excise, status | Reconciles the excise return. |
| GEC-RPT-002 | Excise return | Period × entity | Period, jurisdiction | Good, quantity, base, excise, credits, total | Reconciles the filed return. |
| GEC-RPT-003 | Excise reconciliation | Period × entity | Period | Transactions, return, paid, statement, difference | Proves the period is reconciled. |
| GEC-RPT-004 | Stamp reconciliation | Good × period | Period, good | Issued, applied, void, outstanding | Proves stamp control. |
| GEC-RPT-005 | Customs declaration register | Declaration | Period, entity, port | Declaration, type, value, duty, status | Reconciles declarations and duty. |
| GEC-RPT-006 | Duty computation | Declaration × line | Period, entity | Tariff, origin, value, rate, duty | Reconciles the declaration duty. |
| GEC-RPT-007 | Duty payment and reconciliation | Payment | Period, entity | Assessed, paid, difference, reference | Proves duty payment. |
| GEC-RPT-008 | Import VAT handoff | Declaration | Period, entity | Customs value, duty, base, VAT reference | Reconciles the import-VAT handoff. |
| GEC-RPT-009 | Landed cost | Item × declaration | Period, entity | Purchase, freight, insurance, duty, tax, cost | Reconciles the landed cost to ACP/FAS. |
| GEC-RPT-010 | Drawback register | Claim | Period, entity | Import, export, eligible, claim, status | Reconciles drawback claims. |
| GEC-RPT-011 | Tariff and rate change register | Change | Date range, jurisdiction | Code, prior rate, new rate, effective date | Shows rate changes and their use. |
| GEC-RPT-012 | Excise/customs evidence index | Evidence | Period, entity | Type, object, reference, hash, retention | Supports audit and reconstruction. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and shows the period, jurisdiction, and rule pack.
2. A report total reconciles to the declaration, return, or payment; a mismatch is an error.
3. A historical report uses the rate and rule pack effective on the declaration date.
4. A report with taxpayer or declaration identifiers applies the configured masking.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Excise registration | Excise Specialist | Excise and Customs Manager | Excise Specialist | Internal Auditor |
| Excise calculation | Excise Specialist | Financial Controller | Excise Specialist | Internal Auditor |
| Customs declaration | Customs Specialist | Excise and Customs Manager | Customs Specialist / broker | Internal Auditor |
| Duty payment | Customs Specialist | Financial Controller | Financial Controller | Internal Auditor |
| Drawback claim | Customs Specialist | Tax Counsel | Customs Specialist | Internal Auditor |
| Voluntary disclosure | Excise and Customs Manager | Tax Counsel | Excise and Customs Manager | Internal Auditor |

No actor may prepare and approve the same declaration, return, or drawback claim, or approve a payment
they executed.

### 9.2 Approval Matrix

| Item | Specialist | Manager | Tax counsel | Financial controller |
|---|---|---|---|---|
| Excise registration | Required | Required | Advisory | Not required |
| Excise return | Required | Required | Advisory | If payment |
| Customs declaration | Required | Required | If classification/origin issue | If duty payment |
| Duty payment | Required | Advisory | Not required | Required |
| Drawback | Required | Advisory | Required | Required |
| Voluntary disclosure | Required | Required | Required | Required |

### 9.3 Audit Trail

Every registration, good, rate, tariff, declaration, line, valuation, duty, excise, stamp, payment,
drawback, dispute, disclosure, rule-pack activation, and reconstruction records the actor, role,
timestamp, tenant, object, prior and new state, reason, source, and evidence hash. The trail is
append-only. Accepted, paid, and closed records are immutable; corrections create amendments or
reversals.

### 9.4 Reconciliation and Period Controls

1. **Excise:** transactions = return = payment = authority statement, or an open case.
2. **Stamps:** issued = applied + void + outstanding.
3. **Customs:** declaration total = line values and duties; assessed = paid.
4. **Import VAT:** customs value + duty = handoff base; the VAT reference is linked.
5. **Landed cost:** cost = purchase + freight + insurance + duty + non-recoverable tax.
6. **Drawback:** claim <= eligible duty; the refund reconciles to the claim.
7. **Period control:** a correction in a closed period is routed to the ledger owner; GEC records the
   exception and posts nothing.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Excise registration and goods | Life of the registration plus the configured period | Yes | Supports historical rates. |
| Excise transaction, return, payment | Configured period, not less than the statutory period | Yes | Includes stamps and evidence. |
| Customs declaration and valuation | Configured period | Yes | Includes tariff, origin, and duty evidence. |
| Duty payment and drawback | Configured period | Yes | Includes authority references. |
| Landed cost | Configured period | Yes | Includes the cost build-up. |
| Rule pack and legal review | Life of the pack plus the configured period | Yes | Retained for reconstruction. |

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| GEC-CFG-001 | Excise rate range maximum | percentage | 1000.00 | Platform | Validation bound for a rate. |
| GEC-CFG-002 | Excise return frequency | enum(MONTHLY/QUARTERLY/ANNUAL) | MONTHLY | Country | Return calendar. |
| GEC-CFG-003 | Digital stamp scope | list(category) | TOBACCO, ENERGY_DRINK | Country | Goods requiring stamps. |
| GEC-CFG-004 | Customs value inclusions | list(enum) | FREIGHT, INSURANCE | Country | Components of the customs value. |
| GEC-CFG-005 | Default duty rate | percentage | 5.00 | Country | GCC common tariff fallback. |
| GEC-CFG-006 | Preference rate cap | bool | true | Country | Never apply a preference above the standard rate. |
| GEC-CFG-007 | Import VAT base inclusions | list(enum) | DUTY | Country | Costs added to the import-VAT base. |
| GEC-CFG-008 | Duty payment tolerance | money | 0.00 | Tenant | Allowed payment difference. |
| GEC-CFG-009 | Drawback maximum | money | null | Country | Maximum drawback claim. |
| GEC-CFG-010 | Drawback eligibility window | duration (days) | 365 | Country | Time to claim. |
| GEC-CFG-011 | Broker authorization validity | duration (months) | 12 | Country | Broker authorization life. |
| GEC-CFG-012 | Declaration amendment window | duration (days) | 30 | Country | Time to amend. |
| GEC-CFG-013 | Excise rounding mode | enum(HALF_UP/HALF_EVEN) | HALF_UP | Platform | Statutory rounding. |
| GEC-CFG-014 | Customs rounding mode | enum(HALF_UP/HALF_EVEN) | HALF_UP | Platform | Duty rounding. |
| GEC-CFG-015 | Unit conversion precision | integer | 6 | Platform | Quantity conversion decimals. |
| GEC-CFG-016 | Declaration currency policy | enum(LOCAL/FOREIGN) | LOCAL | Country | Declaration currency. |
| GEC-CFG-017 | Free-zone treatment | enum(DUTY_FREE/DEFERRED/STANDARD) | DEFERRED | Country | Free-zone declaration treatment. |
| GEC-CFG-018 | Evidence retention period | duration (years) | 10 | Tenant | Minimum retention. |
| GEC-CFG-019 | Voluntary disclosure penalty model | string(80) | CONFIGURED | Country | Penalty treatment. |
| GEC-CFG-020 | Canary activation percentage | integer (0–100) | 10 | Tenant | Rate-change rollout. |

Configuration changes are effective-dated, approved, and cited in every affected calculation.

---

## 11. Edge Cases and Error Handling

1. **A rate changes on the day of import.** The declaration date's rule pack applies; a shipment
   split across the date uses the rate effective on each declaration date.
2. **A good is classified under two possible tariff codes.** The classification ruling or the
   configured hierarchy decides; the basis is recorded.
3. **A preference certificate arrives after the declaration.** A post-clearance refund or amendment
   is recorded with the evidence.
4. **A customs value includes a royalty paid after import.** The adjustment is assessed and, where
   required, declared.
5. **A stamp is lost or damaged.** It is voided with evidence and the outstanding quantity is
   reconciled.
6. **A duty payment is made in a different currency.** The payment is translated at the configured
   rate and the difference is recorded.
7. **A drawback claim is partially eligible.** The eligible quantity and amount are recalculated and
   the reason is recorded.
8. **A free-zone good leaves the zone into the domestic market.** The duty and excise are assessed at
   the point of entry.
9. **A voluntary disclosure reveals a systemic error.** A remediation plan and a control fix are
   recorded.
10. **A broker submits a declaration with an error.** The declaration is amended and the broker
    evidence is retained.
11. **A customs assessment is disputed.** The dispute record, provision, and evidence are updated.
12. **A rate change is retroactive.** A restatement plan is required; original declarations are
    preserved.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. UAE, Qatar, and Saudi excise and customs rules are effective-dated configuration, not legal advice.
2. The GCC common customs tariff is generally 5% with configured exceptions; each state applies its
   own procedures.
3. ACP and ACR supply the invoice and shipment facts; GEC does not own procurement or sales.
4. Customs brokers and authorities are external; GEC prepares and evidences the declaration.
5. Digital stamps apply only to the configured goods and jurisdictions.
6. The other GCC states are `NOT_IMPLEMENTED` in this release and are added as country packs.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| GEC-OQ-001 | Which excise rate changes are in force in each state in 2026–2027? | Excise amount. | Confirm with each authority; keep rates effective-dated. |
| GEC-OQ-002 | What is the exact customs value treatment for assists, royalties, and post-importation payments? | Duty base. | Confirm with customs counsel; configure the inclusions. |
| GEC-OQ-003 | Which goods require digital stamps in each state? | Stamp control. | Confirm with each authority; configure the scope. |
| GEC-OQ-004 | What are the GCC common tariff exceptions and their rates? | Duty amount. | Confirm with the customs authority; configure the tariff catalogue. |
| GEC-OQ-005 | What are the free-zone and transit procedures in each state? | Declaration and duty. | Confirm with the zone/customs authority; configure the procedure. |
| GEC-OQ-006 | What are the drawback eligibility and time limits? | Refund. | Confirm with customs; configure the window and maximum. |
| GEC-OQ-007 | How are voluntary disclosures penalised? | Penalty exposure. | Confirm with counsel; configure the penalty model. |
| GEC-OQ-008 | What broker authorization and reporting rules apply? | Submission. | Confirm with customs; configure the validity. |
| GEC-OQ-009 | How should excise on deemed supplies be determined? | Excise scope. | Confirm with the excise authority; configure the transaction types. |
| GEC-OQ-010 | Which import-VAT costs are includible in each state? | VAT base. | Confirm with the VAT authority; configure the inclusions. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Excise tax | UAE Government | https://u.ae/en/information-and-services/finance-and-investment/taxation/excise-tax | UAE excise goods and rates | 2026-12-08 |
| S2 | Federal Customs Authority | UAE FCA | https://www.fca.gov.ae/ | UAE customs declarations and procedures | 2026-12-08 |
| S3 | Customs | ZATCA | https://zatca.gov.sa/en/Customs/Pages/default.aspx | Saudi customs and declarations | 2026-12-08 |
| S4 | General Authority of Customs | Qatar GAC | https://www.gac.gov.qa/ | Qatar customs and declarations | 2026-12-08 |
| S5 | Qatar — Corporate — Other taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/qatar/corporate/other-taxes | Qatar excise rates | 2026-12-08 |
| S6 | Saudi excise amendments (December 2025) | Legal500 | https://www.legal500.com/intelligence/saudi-arabia/tax/saudi-arabia-tax-alert-amendments-to-the-excise-tax-implementing-regulations-december-2025 | Saudi excise rates and tiers | 2026-12-08 |
| S7 | GCC customs union report | JETRO | https://www.jetro.go.jp/ext_images/_Reports/01/8bd47d90009d383e/20250052.pdf | GCC common external tariff | 2026-12-08 |
| S8 | Customs valuation | World Trade Organization | https://www.wto.org/english/tratop_e/cusval_e/cusval_e.htm | Customs valuation concepts | 2026-12-08 |

### 13.2 Derivation Notes

1. **Excise and customs are separate but connected.** Excise is a good-specific tax; customs duty is a
   declaration-specific duty. Import excise uses the customs value or the RSP basis; import VAT uses
   the customs value plus duty.
2. **The GCC customs union is common but not uniform.** The external tariff is generally 5% with
   exceptions; each state has its own procedures, portals, and stamps.
3. **The module prepares and evidences; ACP/ACR/GNL/FAS post.** GEC does not own procurement, sales,
   inventory, or the ledger.
4. **Digital stamps are a control, not a tax calculation.** The stamp quantity must reconcile to the
   goods released.
5. **No vendor source code, repository, database schema, or internal design was used.** The model is
   derived from public authority guidance, public standards, and first-principles trade-compliance
   analysis.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| GEC-FR-001 | Register an excise taxpayer | Must | 3.1 |
| GEC-FR-002 | Maintain an excise goods catalogue | Must | 3.1 |
| GEC-FR-003 | Maintain excise rates and bases | Must | 3.1 |
| GEC-FR-004 | Maintain a tariff code catalogue | Must | 3.1 |
| GEC-FR-005 | Maintain an effective-dated excise/customs rule pack | Must | 3.1 |
| GEC-FR-006 | Determine excise applicability | Must | 3.2 |
| GEC-FR-007 | Calculate excise on import | Must | 3.2 |
| GEC-FR-008 | Calculate excise on production or domestic supply | Must | 3.2 |
| GEC-FR-009 | Manage digital stamps | Must | 3.2 |
| GEC-FR-010 | Prepare an excise return | Must | 3.2 |
| GEC-FR-011 | File and pay excise | Must | 3.2 |
| GEC-FR-012 | Reconcile excise | Must | 3.2 |
| GEC-FR-013 | Capture a customs declaration | Must | 3.3 |
| GEC-FR-014 | Classify goods under the tariff | Must | 3.3 |
| GEC-FR-015 | Determine origin and preference | Must | 3.3 |
| GEC-FR-016 | Determine customs value | Must | 3.3 |
| GEC-FR-017 | Calculate customs duty | Must | 3.3 |
| GEC-FR-018 | Apply exemptions and preferences | Must | 3.3 |
| GEC-FR-019 | Hand off import VAT | Must | 3.3 |
| GEC-FR-020 | Record duty payment | Must | 3.3 |
| GEC-FR-021 | Manage duty drawback | Should | 3.3 |
| GEC-FR-022 | Calculate landed cost | Must | 3.4 |
| GEC-FR-023 | Record a customs dispute | Should | 3.4 |
| GEC-FR-024 | Retain and reconstruct evidence | Must | 3.4 |
| GEC-FR-025 | Produce excise/customs reports | Must | 3.4 |
| GEC-FR-026 | Consume an ACP import invoice | Must | 3.5 |
| GEC-FR-027 | Hand off duty and excise | Must | 3.5 |
| GEC-FR-028 | Operate without ACP, ACR, or JUR | Must | 3.5 |
| GEC-FR-029 | Publish excise/customs events | Should | 3.5 |
| GEC-FR-030 | Determine customs procedure | Must | 3.5 |
| GEC-FR-031 | Manage a customs broker | Should | 3.5 |
| GEC-FR-032 | Simulate a rate change | Should | 3.5 |
| GEC-FR-033 | Record a voluntary disclosure | Should | 3.5 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Excise** | A tax on specified goods, charged on import or domestic production. |
| **Excise good** | A good in the configured excise catalogue. |
| **Excise basis** | The basis for excise: RSP, quantity, tier, value, or another configured basis. |
| **Digital stamp** | An authority-issued stamp applied to an excise good. |
| **Customs declaration** | The declaration of goods for import, export, transit, or re-export. |
| **Tariff code** | The classification code that determines duty. |
| **Country of origin** | Where the good was wholly obtained or substantially transformed. |
| **Customs value** | The value on which ad valorem duty is assessed. |
| **Duty** | The customs duty on the declared goods. |
| **Preference** | A reduced or zero duty under an origin agreement. |
| **Import VAT** | VAT on import, assessed on the customs value plus duty. |
| **Landed cost** | The total cost of an imported item. |
| **Drawback** | A refund of duty on re-exported or qualifying goods. |
| **Rule pack** | An effective-dated set of excise/customs parameters. |
| **Degraded mode** | A visible manual mode used when a peer is absent. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create excise registrations, goods, rates, tariff codes, and rule packs.
- [ ] Implement excise applicability, import excise, domestic excise, and stamps.
- [ ] Implement excise returns, filing, payment, and reconciliation.
- [ ] Implement customs declarations, classification, origin, valuation, and duty.
- [ ] Implement preferences, exemptions, import-VAT handoff, and landed cost.
- [ ] Implement duty payments, drawback, disputes, and voluntary disclosures.
- [ ] Implement the reports in §8 and the controls in §9.
- [ ] Implement the configuration parameters in §10 and the degraded modes in §7.7.
- [ ] Recompute the worked examples in §4 and §5.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All GEC tables use `NUMERIC` for money, rates, percentages, and
   quantities. No `money`, `real`, `double precision`, `float4`, or `float8` is used for a business
   numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Duty, excise, valuation, and landed cost use
   exact decimal arithmetic; binary floating point is not used. JSON payloads carry decimals as
   strings.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
4. **Immutability.** Accepted, paid, and closed records are immutable; corrections create amendments
   or reversals.
5. **Dates.** Business dates are ISO 8601 Gregorian; effective windows are closed-open.
6. **Currency.** The declaration currency and the functional currency are recorded; translation uses
   the configured rate.
7. **Hashes.** Evidence and rule-pack content hashes use the configured digest method.
8. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, and the report reconciliation in §9.4.

---

