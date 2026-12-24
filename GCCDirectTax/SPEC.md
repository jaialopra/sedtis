---
module_id: GDT
module_name: GCC Direct Tax
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL, JUR]
  optional: [ACP, ACR, FAS, MCR, DEP, PYR, QPR, SRC]
provides_to: [GNL, ACP, ACR, FAS, QPR, SRC]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# GCC Direct Tax — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-08 | ERP Functional Specs project | Initial specification of the GCC direct tax module (GDT): tax registration and periods, corporate income tax, Zakat, withholding tax, transfer pricing, DMTT, tax provision, returns, assessments, payments, and evidence for the UAE, Qatar, and Saudi Arabia. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The GCC Direct Tax module (GDT) turns the accounting result, the tax adjustments, the ownership
structure, and the related-party facts into the direct-tax computations, returns, assessments,
payments, and evidence that a GCC group must produce. Its initial country scope is the **United Arab
Emirates, Qatar, and the Kingdom of Saudi Arabia**; the other GCC states are `NOT_IMPLEMENTED` in this
release and are added as country packs.

GDT covers **corporate income tax (CIT)**, **Zakat** (Saudi Arabia), **withholding tax (WHT)**,
**transfer pricing (TP)** documentation, the **domestic minimum top-up tax (DMTT)** for in-scope MNE
groups, and the **current and deferred tax provision** under IAS 12. It does not calculate VAT,
excise, customs, payroll taxes, or social insurance; those belong to the VAT, excise/customs, and
payroll modules.

GDT is a **calculation, filing-preparation, and evidence** module. It does not own the ledger, the
fixed-asset register, supplier or customer invoices, or the statutory accounts. General Ledger (GNL)
remains the system of record for the trial balance and for the tax expense and liability postings. ACP
and ACR apply withholding on their transactions; FAS and DEP supply tax depreciation and book-versus-tax
differences. GDT consumes those views, computes the tax, prepares the return, records the assessment
and payment, and retains the evidence.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| CIT is correct and reconciled | Every tax period has a taxable-income computation, adjustments, losses, exemptions, tax due, credits, and a return reference. |
| Zakat is correct for Saudi entities | Every in-scope Saudi entity has a Zakat base, a 2.5% computation, a return, and payment evidence. |
| WHT is withheld, certified, and remitted | Every in-scope payment has a WHT determination, rate, certificate, remittance, and reconciliation. |
| TP risk is visible | Every in-scope group has a related-party register, a documentation status, and a TP file or a documented exemption. |
| DMTT is computed for in-scope groups | Every in-scope MNE group has a scope determination, an ETR computation, a top-up tax, and a filing. |
| The tax provision is defensible | Current tax, deferred tax, and the effective-tax-rate reconciliation are computed and evidenced at each close. |
| Returns, assessments, and payments are controlled | Every return, assessment, dispute, payment, and refund has an owner, a status, a due date, and evidence. |
| The module works before its peers exist | A trial-balance stub, a manual adjustment register, a manual WHT register, and a manual filing mode allow calculation and acceptance without GNL, ACP, ACR, or FAS. |

### 1.3 In Scope

1. **Tax registration and applicability.** Legal entity, jurisdiction, tax type, registration number,
   tax period, filing calendar, and the applicability of CIT, Zakat, WHT, TP, and DMTT.
2. **Effective-dated direct-tax rule packs.** Rates, thresholds, exemptions, incentives, loss rules,
   WHT rates and treaty relief, Zakat rules, TP thresholds, DMTT rules, and provision parameters, with
   source, legal review, approval, activation, and content hash.
3. **Corporate income tax.** Accounting profit from GNL, tax adjustments, exempt income, incentives,
   loss carry-forward and utilisation, taxable income, tax at the country rate and thresholds, credits,
   advance payments, and tax due.
4. **Zakat.** Ownership-based applicability, the Zakat base under the configured method, the 2.5%
   rate, the return, payment, and evidence for Saudi entities.
5. **Withholding tax.** Payment classification, resident/non-resident status, treaty relief, rate,
   gross-up, withholding, certificate, remittance, return, and reconciliation.
6. **Transfer pricing.** Related-party register, threshold assessment, documentation status, master
   file/local file evidence, and disclosure.
7. **DMTT.** Group scope, jurisdictional effective tax rate, top-up tax, filing, and evidence for
   in-scope MNE groups.
8. **Tax provision.** Current tax, deferred tax on temporary differences, effective-tax-rate
   reconciliation, uncertain tax positions, and disclosure evidence.
9. **Returns, assessments, and payments.** Return preparation, filing, assessment, dispute, penalty,
   payment, refund, and reconciliation.
10. **Reports, controls, configuration, and evidence.** Tax computation, return, WHT, TP, DMTT,
    provision, calendar, assessment, payment, rule-pack audit, and reconstruction reports.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| VAT determination, returns, and e-invoicing | Owned by GCCVAT, UEI, and ZAT. |
| Excise and customs duty | Owned by the excise/customs module. |
| Payroll gross-to-net, social insurance, EOSB, WPS | Owned by PYR, UPR, SRC, and QPR. |
| Bookkeeping, chart of accounts, journals, period close | Owned by GNL. GDT posts nothing; GNL posts the tax expense and liability. |
| Fixed-asset register, depreciation run, tax books | Owned by FAS and DEP. GDT consumes tax depreciation and book-versus-tax differences. |
| Supplier and customer invoice lifecycle, payment execution | Owned by ACP, ACR, and CSB. GDT supplies WHT rates and certificates; ACP/ACR apply them. |
| Legal advice, tax planning, treaty interpretation, dispute litigation | External. GDT records the interpretation, the evidence, and the assessment; counsel owns the advice. |
| Tax authority audit defence and penalty negotiation | External; GDT supplies the evidence pack. |
| Technical protocol, portal API, database schema, UI | Project-wide exclusion. GDT defines business fields, computations, statuses, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Group Tax Director** | Owns the direct-tax strategy, the country packs, and the group provision; approves returns and material positions. |
| **Tax Accountant** | Prepares the computations, adjustments, returns, WHT, Zakat, TP, and provision; maintains the evidence. |
| **Tax Counsel** | Confirms the legal interpretation, treaty relief, Zakat method, TP position, and uncertain tax positions. |
| **Financial Controller** | Confirms the accounting profit, the trial balance, the tax provision, and the disclosure. |
| **ACP Specialist** | Applies WHT to supplier invoices and supplies the payment facts. |
| **ACR Specialist** | Records customer withholding and certificates. |
| **Fixed Asset Accountant** | Supplies tax depreciation and book-versus-tax differences. |
| **Internal Auditor** | Samples the computations, approvals, filings, payments, and evidence. |
| **External Tax Authority** | Receives returns, WHT reports, Zakat returns, DMTT filings, assessments, and payments. |
| **External Tax Advisor** | Provides the legal opinion, the TP study, or the authority correspondence. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **GDT** | The GCC Direct Tax module. |
| **CIT** | Corporate income tax on the taxable income of a legal entity. |
| **Zakat** | The Saudi religious levy on the Zakat base, generally 2.5%. |
| **WHT** | Withholding tax deducted from a payment to a non-resident or another in-scope payee. |
| **TP** | Transfer pricing: the pricing of related-party transactions and its documentation. |
| **DMTT** | Domestic minimum top-up tax under the OECD Pillar Two framework. |
| **Taxable income** | Accounting profit adjusted for tax adjustments, exemptions, incentives, and losses. |
| **Tax adjustment** | A permanent or temporary difference between accounting and tax treatment. |
| **Loss carry-forward** | A tax loss available to offset future taxable income, subject to expiry and utilisation limits. |
| **Tax provision** | The current tax expense plus the deferred tax expense or income for a period. |
| **Deferred tax** | Tax attributable to temporary differences between accounting carrying amounts and tax bases. |
| **ETR** | Effective tax rate: tax expense divided by accounting profit. |
| **Zakat base** | The base on which Zakat is calculated under the configured method. |
| **Treaty relief** | A reduced WHT rate under a double-tax treaty, supported by evidence. |
| **Tax period** | The fiscal period for which a direct-tax return is prepared. |
| **Tax rule pack** | An effective-dated set of direct-tax parameters and evidence for one jurisdiction and tax type. |
| **Uncertain tax position** | A position whose tax treatment is not certain to be accepted by the authority. |

---

## 2. Domain Model

### 2.1 Owned Entities

GDT owns tax registrations, tax periods, taxable-income computations, tax adjustments, loss
carry-forwards, Zakat bases, WHT transactions and certificates, TP files, DMTT computations, tax
provisions, returns, assessments, payments, rule packs, and tax evidence. It does not own the trial
balance, fixed assets, invoices, payroll, or journals.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key and every tenant-scoped unique key, foreign key, and index. Global reference
entities are listed in Appendix D. Every money, rate, percentage, quantity, and duration is an exact
decimal equivalent to Java `BigDecimal`, stored as PostgreSQL `NUMERIC`; binary floating point is not
used.

#### 2.1.1 TaxProfile

```json
{
  "name": "TaxProfile",
  "description": "The direct-tax registration and applicability profile of a legal entity in a jurisdiction.",
  "identity": ["tenant_id", "tax_profile_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "tax_types", "type": "array(enum(CIT|ZAKAT|WHT|TP|DMTT))", "required": true},
    {"name": "tax_registration_number", "type": "string(40)", "required": false},
    {"name": "zakat_registration_number", "type": "string(40)", "required": false},
    {"name": "ownership_profile", "type": "object", "required": true,
     "description": "Saudi/GCC and foreign ownership shares used for CIT/Zakat allocation."},
    {"name": "fiscal_year_end", "type": "string(5)", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUSPENDED|CLOSED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "one active profile per legal entity, jurisdiction, and date",
    "the ownership shares sum to 100.00% at the configured precision",
    "Zakat applies only when the Saudi/GCC ownership share is greater than zero",
    "a CIT or WHT registration number is present when the corresponding tax type is active"
  ]
}
```

#### 2.1.2 TaxPeriod

```json
{
  "name": "TaxPeriod",
  "description": "The fiscal period and filing calendar for a tax profile and tax type.",
  "identity": ["tenant_id", "tax_period_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_period_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_profile_id", "type": "ref(TaxProfile)", "required": true},
    {"name": "tax_type", "type": "enum(CIT|ZAKAT|WHT|TP|DMTT)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "filing_due_date", "type": "date", "required": true},
    {"name": "payment_due_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(OPEN|IN_PREPARATION|FILED|ASSESSED|PAID|CLOSED|REOPENED)", "required": true},
    {"name": "rule_pack_id", "type": "ref(TaxRulePack)", "required": true}
  ],
  "invariants": [
    "period_end is later than period_start",
    "one period per tax profile, tax type, and period start",
    "filing_due_date is on or after period_end",
    "a CLOSED period is reopened only with an approved correction"
  ]
}
```

#### 2.1.3 TaxableIncomeComputation

```json
{
  "name": "TaxableIncomeComputation",
  "description": "The CIT computation for one tax period: accounting profit, adjustments, losses, exemptions, taxable income, tax, credits, and due.",
  "identity": ["tenant_id", "computation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "computation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_period_id", "type": "ref(TaxPeriod)", "required": true},
    {"name": "accounting_profit", "type": "money", "required": true},
    {"name": "total_adjustments", "type": "money", "required": true},
    {"name": "exempt_income", "type": "money", "required": true},
    {"name": "incentives", "type": "money", "required": true},
    {"name": "losses_used", "type": "money", "required": true},
    {"name": "taxable_income", "type": "money", "required": true},
    {"name": "cit_rate", "type": "decimal(9,6)", "required": true},
    {"name": "cit_before_credits", "type": "money", "required": true},
    {"name": "credits", "type": "money", "required": true},
    {"name": "advance_payments", "type": "money", "required": true},
    {"name": "cit_due", "type": "money", "required": true},
    {"name": "status", "type": "enum(DRAFT|CALCULATED|REVIEWED|FILED|ASSESSED|CLOSED|REOPENED)", "required": true}
  ],
  "invariants": [
    "taxable_income = accounting_profit + total_adjustments − exempt_income − incentives − losses_used",
    "cit_due = cit_before_credits − credits − advance_payments",
    "every adjustment and loss use cites its source",
    "a FILED or CLOSED computation is immutable; a correction creates a new version"
  ]
}
```

#### 2.1.4 TaxAdjustment

```json
{
  "name": "TaxAdjustment",
  "description": "A permanent or temporary difference between accounting and tax treatment, with its source and evidence.",
  "identity": ["tenant_id", "adjustment_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "adjustment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "computation_id", "type": "ref(TaxableIncomeComputation)", "required": true},
    {"name": "adjustment_type", "type": "enum(PERMANENT|TEMPORARY|EXEMPTION|INCENTIVE|OTHER)", "required": true},
    {"name": "category_code", "type": "string(40)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "evidence_ref", "type": "string(120)", "required": false},
    {"name": "status", "type": "enum(DRAFT|APPROVED|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "amount may be positive or negative but not zero",
    "a TEMPORARY adjustment creates a deferred-tax input",
    "an APPROVED adjustment is not edited; a correction creates a new version"
  ]
}
```

#### 2.1.5 LossCarryForward

```json
{
  "name": "LossCarryForward",
  "description": "A tax loss available to offset future taxable income, with origin, utilisation, expiry, and evidence.",
  "identity": ["tenant_id", "loss_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "loss_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_period_id", "type": "ref(TaxPeriod)", "required": true},
    {"name": "origin_amount", "type": "money", "required": true},
    {"name": "used_amount", "type": "money", "required": true},
    {"name": "remaining_amount", "type": "money", "required": true},
    {"name": "expiry_date", "type": "date", "required": false},
    {"name": "utilisation_cap", "type": "percentage", "required": false},
    {"name": "status", "type": "enum(AVAILABLE|PARTIALLY_USED|FULLY_USED|EXPIRED|DISALLOWED)", "required": true}
  ],
  "invariants": [
    "used_amount + remaining_amount = origin_amount",
    "remaining_amount is not negative",
    "an EXPIRED loss is not used in a later period",
    "utilisation never exceeds the configured cap of taxable income"
  ]
}
```

#### 2.1.6 ZakatBase

```json
{
  "name": "ZakatBase",
  "description": "The Zakat base and computation for a Saudi tax period.",
  "identity": ["tenant_id", "zakat_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "zakat_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_period_id", "type": "ref(TaxPeriod)", "required": true},
    {"name": "method", "type": "enum(EQUITY_AND_LIABILITIES|ADJUSTED_NET_INCOME|CONFIGURED)", "required": true},
    {"name": "base_amount", "type": "money", "required": true},
    {"name": "zakat_rate", "type": "decimal(9,6)", "required": true},
    {"name": "zakat_due", "type": "money", "required": true},
    {"name": "ownership_share", "type": "percentage", "required": true},
    {"name": "status", "type": "enum(DRAFT|CALCULATED|REVIEWED|FILED|PAID|CLOSED|REOPENED)", "required": true}
  ],
  "invariants": [
    "zakat_due = round(base_amount * zakat_rate, currency_scale)",
    "ownership_share is the Saudi/GCC share and is greater than zero",
    "a mixed-ownership entity uses the configured CIT/Zakat allocation",
    "a FILED or CLOSED Zakat computation is immutable"
  ]
}
```

#### 2.1.7 WhtTransaction

```json
{
  "name": "WhtTransaction",
  "description": "A payment subject to withholding tax, with payee, classification, rate, treaty relief, tax, and evidence.",
  "identity": ["tenant_id", "wht_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "wht_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "payee_id", "type": "uuid", "required": true},
    {"name": "payee_residency", "type": "enum(RESIDENT|NON_RESIDENT|GCC|UNKNOWN)", "required": true},
    {"name": "payment_type", "type": "enum(DIVIDEND|INTEREST|ROYALTY|RENT|TECHNICAL_SERVICES|CONTRACT|OTHER)", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "treaty_country", "type": "string(2)", "required": false},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "certificate_id", "type": "ref(WhtCertificate)", "required": false},
    {"name": "status", "type": "enum(DRAFT|CALCULATED|WITHHELD|CERTIFIED|REMITTED|RECONCILED|REVERSED)", "required": true}
  ],
  "invariants": [
    "tax_amount = round(gross_amount * rate, currency_scale)",
    "a treaty rate requires an approved treaty-relief reference",
    "a CERTIFIED transaction has a certificate",
    "a REMITTED transaction has a remittance reference"
  ]
}
```

#### 2.1.8 WhtCertificate

```json
{
  "name": "WhtCertificate",
  "description": "The certificate issued to a payee for tax withheld.",
  "identity": ["tenant_id", "certificate_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "certificate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "wht_id", "type": "ref(WhtTransaction)", "required": true},
    {"name": "certificate_number", "type": "string(40)", "required": true},
    {"name": "issued_on", "type": "date", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(ISSUED|VOID|REPLACED)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "certificate_number is unique within the tenant and year",
    "an ISSUED certificate is immutable; a correction voids and replaces it",
    "the certificate amounts equal the WHT transaction amounts"
  ]
}
```

#### 2.1.9 TransferPricingFile

```json
{
  "name": "TransferPricingFile",
  "description": "The related-party register and TP documentation status for a group and period.",
  "identity": ["tenant_id", "tp_file_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tp_file_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "group_id", "type": "uuid", "required": true},
    {"name": "tax_period_id", "type": "ref(TaxPeriod)", "required": true},
    {"name": "related_party_count", "type": "integer", "required": true},
    {"name": "related_party_revenue", "type": "money", "required": true},
    {"name": "total_revenue", "type": "money", "required": true},
    {"name": "documentation_required", "type": "bool", "required": true},
    {"name": "master_file_status", "type": "enum(NOT_REQUIRED|PENDING|PREPARED|REVIEWED|FILED)", "required": true},
    {"name": "local_file_status", "type": "enum(NOT_REQUIRED|PENDING|PREPARED|REVIEWED|FILED)", "required": true},
    {"name": "status", "type": "enum(DRAFT|IN_REVIEW|APPROVED|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "related_party_revenue is not greater than total_revenue",
    "documentation_required is derived from the configured threshold",
    "a REVIEWED file has a legal/tax review reference",
    "an APPROVED file is immutable"
  ]
}
```

#### 2.1.10 DmttComputation

```json
{
  "name": "DmttComputation",
  "description": "The DMTT scope and top-up tax computation for an in-scope MNE group and jurisdiction.",
  "identity": ["tenant_id", "dmtt_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "dmtt_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "group_id", "type": "uuid", "required": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": true},
    {"name": "tax_period_id", "type": "ref(TaxPeriod)", "required": true},
    {"name": "in_scope", "type": "bool", "required": true},
    {"name": "consolidated_revenue", "type": "money", "required": false},
    {"name": "etr", "type": "percentage", "required": false},
    {"name": "top_up_rate", "type": "percentage", "required": false},
    {"name": "excess_profit", "type": "money", "required": false},
    {"name": "top_up_tax", "type": "money", "required": false},
    {"name": "status", "type": "enum(DRAFT|CALCULATED|REVIEWED|FILED|CLOSED)", "required": true}
  ],
  "invariants": [
    "in_scope = true requires a consolidated revenue at or above the configured threshold",
    "top_up_rate = max(0, minimum_rate − etr)",
    "top_up_tax = round(excess_profit * top_up_rate, currency_scale)",
    "an out-of-scope group records the reason and no top-up tax"
  ]
}
```

#### 2.1.11 TaxProvision

```json
{
  "name": "TaxProvision",
  "description": "The current and deferred tax provision for a period, with the ETR reconciliation and disclosure evidence.",
  "identity": ["tenant_id", "provision_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "provision_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_period_id", "type": "ref(TaxPeriod)", "required": true},
    {"name": "accounting_profit", "type": "money", "required": true},
    {"name": "current_tax", "type": "money", "required": true},
    {"name": "deferred_tax", "type": "money", "required": true},
    {"name": "tax_expense", "type": "money", "required": true},
    {"name": "etr", "type": "percentage", "required": true},
    {"name": "uncertain_positions", "type": "array(object(code, amount, status))", "required": false},
    {"name": "status", "type": "enum(DRAFT|CALCULATED|REVIEWED|POSTED|CLOSED)", "required": true}
  ],
  "invariants": [
    "tax_expense = current_tax + deferred_tax",
    "etr = round(tax_expense / accounting_profit * 100, 2) when accounting_profit is not zero",
    "every uncertain position has a status and an owner",
    "a POSTED provision is immutable; a correction creates a new version"
  ]
}
```

#### 2.1.12 TaxReturn

```json
{
  "name": "TaxReturn",
  "description": "A direct-tax return or report for a period, with version, filing status, and authority reference.",
  "identity": ["tenant_id", "return_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "return_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_period_id", "type": "ref(TaxPeriod)", "required": true},
    {"name": "return_type", "type": "enum(CIT|ZAKAT|WHT|DMTT|TP_DISCLOSURE)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "status", "type": "enum(DRAFT|IN_REVIEW|APPROVED|FILED|ACCEPTED|REJECTED|AMENDED)", "required": true},
    {"name": "filed_on", "type": "date", "required": false},
    {"name": "authority_reference", "type": "string(80)", "required": false},
    {"name": "total_tax", "type": "money", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "one current version per tax period and return type",
    "a FILED or ACCEPTED return is immutable; an amendment creates a new version",
    "total_tax reconciles to the computation it cites"
  ]
}
```

#### 2.1.13 TaxAssessment

```json
{
  "name": "TaxAssessment",
  "description": "An authority assessment, adjustment, penalty, or refund decision for a tax period.",
  "identity": ["tenant_id", "assessment_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "assessment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_period_id", "type": "ref(TaxPeriod)", "required": true},
    {"name": "assessment_type", "type": "enum(ASSESSMENT|PENALTY|REFUND|ADJUSTMENT)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "received_on", "type": "date", "required": true},
    {"name": "due_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(OPEN|ACCEPTED|DISPUTED|PAID|CLOSED)", "required": true},
    {"name": "evidence_ref", "type": "string(120)", "required": true}
  ],
  "invariants": [
    "amount may be positive or negative but not zero",
    "a DISPUTED assessment has a dispute reference",
    "a PAID assessment has a payment reference",
    "an assessment is never deleted"
  ]
}
```

#### 2.1.14 TaxPayment

```json
{
  "name": "TaxPayment",
  "description": "A payment, refund, or offset against a direct-tax liability.",
  "identity": ["tenant_id", "payment_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tax_period_id", "type": "ref(TaxPeriod)", "required": true},
    {"name": "payment_type", "type": "enum(ADVANCE|BALANCE|WHT_REMITTANCE|ZAKAT|DMTT|PENALTY|REFUND)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "paid_on", "type": "date", "required": true},
    {"name": "reference", "type": "string(80)", "required": true},
    {"name": "status", "type": "enum(SCHEDULED|PAID|RECONCILED|FAILED|REFUNDED)", "required": true}
  ],
  "invariants": [
    "amount is positive for a payment and negative only for a refund",
    "a RECONCILED payment has an authority or bank reference",
    "payments are allocated to a period and return"
  ]
}
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by GDT | Freshness | Fallback |
|---|---|---|---|---|
| Trial balance | GNL | account, balance, period, currency, legal entity | At close | Manual trial-balance import |
| Tax depreciation and book-tax difference | FAS/DEP | asset, tax basis, tax depreciation, temporary difference | At close | Manual schedule |
| Supplier invoice and payment | ACP | supplier, residency, payment type, gross, WHT code | At posting/payment | Manual WHT register |
| Customer invoice and withholding | ACR | customer, withholding amount, certificate | At posting | Manual certificate register |
| Exchange rate | MCR | currency pair, rate, date | At translation | Manual rate table |
| Jurisdiction and rule pack | JUR | jurisdiction, tax type, pack, effective dates | At computation | Manual rule pack |
| Payroll tax data | PYR/QPR/SRC | payroll tax base, statutory deductions | At payroll close | Manual extract |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `TaxProfile` → `TaxPeriod` | one to many | One period per tax type and fiscal period. |
| `TaxPeriod` → `TaxableIncomeComputation` | one to one | One current CIT computation per period. |
| `TaxableIncomeComputation` → `TaxAdjustment` | one to many | Adjustments sum into the computation. |
| `TaxPeriod` → `LossCarryForward` | one to many | Losses originate in a period and are used in later periods. |
| `TaxPeriod` → `ZakatBase` | one to one | One current Zakat computation per period. |
| `TaxPeriod` → `WhtTransaction` | one to many | WHT transactions belong to a period. |
| `WhtTransaction` → `WhtCertificate` | one to one | A certified transaction has one current certificate. |
| `TaxPeriod` → `TransferPricingFile` | one to one | One current TP file per group and period. |
| `TaxPeriod` → `DmttComputation` | one to one | One current DMTT computation per group, jurisdiction, and period. |
| `TaxPeriod` → `TaxProvision` | one to one | One current provision per period. |
| `TaxPeriod` → `TaxReturn` | one to many | One return per tax type, with versions. |
| `TaxPeriod` → `TaxAssessment`, `TaxPayment` | one to many | Assessments and payments attach to a period. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 Tax Period

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open | Fiscal year and tax type configured | `OPEN` | Period available |
| `OPEN` | Prepare | Trial balance available | `IN_PREPARATION` | Computations start |
| `IN_PREPARATION` | File | Return approved and filed | `FILED` | Filing evidence |
| `FILED` | Assess | Authority assessment received | `ASSESSED` | Assessment record |
| `ASSESSED` | Pay | Payment reconciled | `PAID` | Payment evidence |
| `PAID` | Close | All evidence complete | `CLOSED` | Period locked |
| `CLOSED` | Reopen | Approved correction | `REOPENED` | Correction path |

#### 2.4.2 CIT Computation

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Period open | `DRAFT` | Computation created |
| `DRAFT` | Calculate | Trial balance and adjustments available | `CALCULATED` | Tax due computed |
| `CALCULATED` | Review | Tax counsel and controller review | `REVIEWED` | Approved position |
| `REVIEWED` | File | Return filed | `FILED` | Return reference |
| `FILED` | Assess | Assessment received | `ASSESSED` | Assessment linked |
| `ASSESSED` | Close | Payment and evidence complete | `CLOSED` | Immutable |

#### 2.4.3 WHT Transaction

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Payment facts available | `DRAFT` | Transaction created |
| `DRAFT` | Calculate | Rate and residency determined | `CALCULATED` | Tax computed |
| `CALCULATED` | Withhold | ACP/ACR applies the withholding | `WITHHELD` | Payable recorded |
| `WITHHELD` | Certify | Certificate issued | `CERTIFIED` | Certificate linked |
| `CERTIFIED` | Remit | Payment remitted | `REMITTED` | Remittance evidence |
| `REMITTED` | Reconcile | Authority statement matches | `RECONCILED` | Closed |

#### 2.4.4 Tax Provision

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Period and trial balance available | `DRAFT` | Provision created |
| `DRAFT` | Calculate | Current and deferred inputs available | `CALCULATED` | Provision computed |
| `CALCULATED` | Review | Controller and tax review | `REVIEWED` | Approved |
| `REVIEWED` | Post | GNL posting instruction issued | `POSTED` | Posted provision |
| `POSTED` | Close | Disclosure evidence complete | `CLOSED` | Locked |

#### 2.4.5 Tax Return

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Computation reviewed | `DRAFT` | Return created |
| `DRAFT` | Review | Tax counsel and director approve | `IN_REVIEW` | Review |
| `IN_REVIEW` | Approve | Approval recorded | `APPROVED` | Ready to file |
| `APPROVED` | File | Authority accepts | `FILED` or `ACCEPTED` | Reference |
| `ACCEPTED` | Amend | Correction approved | `AMENDED` | New version |
| `FILED` or `ACCEPTED` | Reject | Authority rejects | `REJECTED` | Correction required |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| GDT-INV-001 | One active tax profile per legal entity, jurisdiction, and date. |
| GDT-INV-002 | Every computation cites the tax period and rule pack used. |
| GDT-INV-003 | CIT taxable income reconciles to accounting profit plus adjustments minus exemptions, incentives, and losses. |
| GDT-INV-004 | Zakat applies only to the Saudi/GCC ownership share and uses the configured base method. |
| GDT-INV-005 | WHT uses the correct residency, payment classification, treaty relief, and rate. |
| GDT-INV-006 | A WHT certificate reconciles to the transaction it certifies. |
| GDT-INV-007 | TP documentation is required when the configured threshold is met. |
| GDT-INV-008 | DMTT is computed only for in-scope groups and reconciles to the ETR. |
| GDT-INV-009 | Tax expense equals current tax plus deferred tax. |
| GDT-INV-010 | Filed, accepted, posted, and paid records are immutable; corrections create new versions. |
| GDT-INV-011 | GDT posts no journal entries; GNL posts the tax expense and liability. |
| GDT-INV-012 | Money, rates, percentages, and quantities are exact decimals stored as `NUMERIC`. |
| GDT-INV-013 | Every tenant-scoped record begins its primary key with `tenant_id`. |
| GDT-INV-014 | Every material tax position has a legal or tax review reference. |

---

## 3. Functional Requirements

### 3.1 Tax Profile and Periods

#### GDT-FR-001 — Register a tax profile

- **Priority:** Must
- **Actors:** Tax Accountant, Group Tax Director
- **Statement:** The module shall register a legal entity's direct-tax profile for a jurisdiction with
  the applicable tax types, registration numbers, ownership profile, fiscal year end, status, and
  effective window.
- **Preconditions:** The legal entity exists.
- **Trigger:** Market entry, a new legal entity, or a registration change.
- **Outcome:** A `TaxProfile` in `DRAFT` or `ACTIVE`.
- **Rules:** GDT-BR-001, GDT-BR-002
- **Acceptance criteria:**
  1. Given a UAE legal entity, when registered, then the profile records CIT and the ownership
     profile, and no Zakat.
  2. Given a Saudi legal entity with mixed ownership, when registered, then both CIT and Zakat are
     available and the ownership shares sum to 100.00%.
  3. Given a second active profile for the same entity, jurisdiction, and date, when saved, then the
     module rejects it with GDT-E-001.

#### GDT-FR-002 — Determine tax applicability

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall determine which direct taxes apply to a legal entity and period from
  the jurisdiction, ownership profile, residency, activity, group status, and configured thresholds,
  and shall record the basis for each determination.
- **Preconditions:** The tax profile is active.
- **Trigger:** Period opening, a change of ownership, or a group-structure change.
- **Outcome:** An applicability result per tax type with the rule references.
- **Rules:** GDT-BR-002
- **Acceptance criteria:**
  1. Given a Saudi entity wholly owned by Saudi shareholders, when determined, then Zakat applies and
     CIT does not.
  2. Given a UAE entity in a free zone, when determined, then the qualifying-income analysis is
     required before CIT is computed.
  3. Given a group below the DMTT revenue threshold, when determined, then DMTT is out of scope with
     the reason recorded.

#### GDT-FR-003 — Maintain tax periods and calendar

- **Priority:** Must
- **Actors:** Tax Accountant
- **Statement:** The module shall maintain tax periods per profile and tax type with the period start
  and end, filing and payment due dates, status, and the active rule pack.
- **Preconditions:** The tax profile is active.
- **Trigger:** Fiscal year opening or a filing-calendar change.
- **Outcome:** A `TaxPeriod` in `OPEN` or later.
- **Rules:** GDT-BR-003
- **Acceptance criteria:**
  1. Given a calendar-year entity, when the period is opened, then the period is 2026-01-01 to
     2026-12-31 and the filing due date follows the configured rule.
  2. Given a filing-date change, when the period is reopened, then the new due date is recorded and
     the prior date is retained.
  3. Given two periods with the same profile, tax type, and start, when saved, then the module rejects
     the second with GDT-E-003.

#### GDT-FR-004 — Maintain an effective-dated direct-tax rule pack

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall maintain versioned rule packs per jurisdiction and tax type with
  rates, thresholds, exemptions, incentives, loss rules, WHT rates and treaties, Zakat rules, TP
  thresholds, DMTT rules, and provision parameters, together with source, legal review, approval,
  activation, supersession, and content hash.
- **Preconditions:** The jurisdiction and tax type exist.
- **Trigger:** A rate, threshold, treaty, or rule change.
- **Outcome:** A `TaxRulePack` in `ACTIVE` or `SUPERSEDED`.
- **Rules:** GDT-BR-004
- **Acceptance criteria:**
  1. Given a CIT rate change effective 2027-01-01, when the successor pack is approved, then the prior
     pack ends 2026-12-31.
  2. Given a pack without an approved legal review, when activated, then the module rejects it with
     GDT-E-005.
  3. Given two active packs for the same jurisdiction, tax type, and date, when the second is
     activated, then the module rejects it with GDT-E-004.

### 3.2 Corporate Income Tax

#### GDT-FR-005 — Determine accounting profit

- **Priority:** Must
- **Actors:** Tax Accountant, Financial Controller
- **Statement:** The module shall determine the accounting profit for a tax period from the GNL trial
  balance, including the profit before tax, the tax expense, and the configured adjustments for
  consolidated or standalone accounts.
- **Preconditions:** The tax period is in preparation; the trial balance is available.
- **Trigger:** Period close or a trial-balance correction.
- **Outcome:** An `TaxableIncomeComputation` in `DRAFT` with the accounting profit and its source.
- **Rules:** GDT-BR-005
- **Acceptance criteria:**
  1. Given a trial balance with profit before tax of AED 10,000,000, when the computation starts, then
     the accounting profit is AED 10,000,000 and the source is recorded.
  2. Given a missing trial balance, when the computation starts, then the module blocks with
     GDT-E-006.
  3. Given a trial-balance correction, when a new version is created, then the prior computation is
     superseded and retained.

#### GDT-FR-006 — Record tax adjustments

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall record permanent and temporary tax adjustments with the category,
  amount, source, evidence, and approval, and shall include them in the taxable-income computation.
- **Preconditions:** The computation exists.
- **Trigger:** A book-versus-tax difference, an exemption, an incentive, or a tax review finding.
- **Outcome:** Approved `TaxAdjustment` records linked to the computation.
- **Rules:** GDT-BR-006
- **Acceptance criteria:**
  1. Given a non-deductible expense of AED 50,000, when recorded as a permanent adjustment, then
     taxable income increases by AED 50,000.
  2. Given a temporary difference of AED 100,000, when recorded, then a deferred-tax input is created.
  3. Given an adjustment without a source, when submitted, then the module rejects it with GDT-E-007.

#### GDT-FR-007 — Apply exemptions and incentives

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall apply the effective-dated exemptions and incentives that the legal
  entity qualifies for, including free-zone qualifying income, special-zone incentives, and
  country-specific reliefs, and shall record the qualifying evidence.
- **Preconditions:** The entity's profile and activity are known.
- **Trigger:** CIT computation or an incentive change.
- **Outcome:** An exemption or incentive amount with the basis and evidence.
- **Rules:** GDT-BR-007
- **Acceptance criteria:**
  1. Given a UAE free-zone entity with qualifying income, when applied, then the qualifying income is
     excluded from the taxable base and the evidence is recorded.
  2. Given a Saudi regional-headquarters incentive, when applied, then the qualifying period and
     conditions are recorded.
  3. Given an incentive without evidence, when applied, then the module rejects it with GDT-E-008.

#### GDT-FR-008 — Use tax losses

- **Priority:** Must
- **Actors:** Tax Accountant
- **Statement:** The module shall carry forward tax losses, apply the effective-dated utilisation cap
  and expiry, and record the origin, use, and remaining balance of each loss.
- **Preconditions:** A loss exists; the period is open.
- **Trigger:** CIT computation.
- **Outcome:** A loss utilisation amount and an updated `LossCarryForward`.
- **Rules:** GDT-BR-008
- **Acceptance criteria:**
  1. Given a loss of AED 1,000,000 and a 50% cap, when taxable income is AED 1,200,000, then at most
     AED 600,000 is used and AED 400,000 remains.
  2. Given an expired loss, when the computation runs, then the loss is not used and the expiry is
     recorded.
  3. Given a loss used above the cap, when submitted, then the module rejects it with GDT-E-009.

#### GDT-FR-009 — Calculate CIT

- **Priority:** Must
- **Actors:** Tax Accountant
- **Statement:** The module shall calculate CIT on taxable income using the jurisdiction's rate,
  threshold, and rounding, and shall record the taxable income, rate, tax before credits, and tax due.
- **Preconditions:** Taxable income is computed; the rule pack is active.
- **Trigger:** CIT computation.
- **Outcome:** A `TaxableIncomeComputation` with CIT before credits.
- **Rules:** GDT-BR-009
- **Acceptance criteria:**
  1. Given UAE taxable income of AED 1,000,000 and a 9% rate above AED 375,000, when calculated, then
     the CIT is 9% of AED 625,000.
  2. Given Saudi taxable income attributable to the foreign share, when calculated, then the 20% CIT
     applies to that share.
  3. Given Qatar taxable income, when calculated, then the 10% CIT applies.

#### GDT-FR-010 — Calculate advance payments and credits

- **Priority:** Must
- **Actors:** Tax Accountant
- **Statement:** The module shall apply advance payments, tax credits, foreign tax credits, and
  payments on account to the CIT liability, with evidence and the resulting balance due or refundable.
- **Preconditions:** The CIT before credits is calculated.
- **Trigger:** CIT computation or a payment.
- **Outcome:** A net CIT due or refundable amount.
- **Rules:** GDT-BR-010
- **Acceptance criteria:**
  1. Given CIT before credits of SAR 1,000,000 and advance payments of SAR 400,000, when applied, then
     the balance due is SAR 600,000.
  2. Given a foreign tax credit above the configured limit, when applied, then the excess is
     disallowed and recorded.
  3. Given a credit without evidence, when applied, then the module rejects it with GDT-E-010.

#### GDT-FR-011 — Prepare a CIT return

- **Priority:** Must
- **Actors:** Tax Accountant, Group Tax Director
- **Statement:** The module shall prepare a CIT return package with the computation, adjustments,
  exemptions, losses, credits, payments, disclosures, and supporting evidence, in a versioned and
  approvable form.
- **Preconditions:** The computation is reviewed.
- **Trigger:** Filing cycle.
- **Outcome:** A `TaxReturn` in `DRAFT` or `IN_REVIEW`.
- **Rules:** GDT-BR-011
- **Acceptance criteria:**
  1. Given a reviewed computation, when the return is prepared, then the total tax reconciles to the
     computation.
  2. Given a missing disclosure, when submitted, then the module rejects it with GDT-E-011.
  3. Given an approved return, when a correction is needed, then a new version is created and the
     prior version is retained.

#### GDT-FR-012 — File and pay CIT

- **Priority:** Must
- **Actors:** Tax Accountant, Financial Controller
- **Statement:** The module shall record the CIT filing, the authority reference, the payment or
  refund, the due date, and the reconciliation of the filed amount to the paid amount.
- **Preconditions:** The return is approved.
- **Trigger:** Filing and payment.
- **Outcome:** A `FILED` or `ACCEPTED` return and a reconciled payment.
- **Rules:** GDT-BR-012
- **Acceptance criteria:**
  1. Given an accepted return, when the reference is recorded, then the return is `ACCEPTED`.
  2. Given a payment different from the filed amount, when recorded, then a reconciliation case
     remains open.
  3. Given a rejected return, when recorded, then the reason is stored and a correction is required.

### 3.3 Zakat

#### GDT-FR-013 — Determine Zakat applicability

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall determine Zakat applicability from the Saudi/GCC ownership share,
  the entity's Saudi registration, and the configured rules, and shall record the basis.
- **Preconditions:** The tax profile and ownership profile exist.
- **Trigger:** Period opening or an ownership change.
- **Outcome:** A Zakat applicability result with the ownership share.
- **Rules:** GDT-BR-013
- **Acceptance criteria:**
  1. Given 100% Saudi ownership, when determined, then Zakat applies and CIT does not.
  2. Given 100% foreign ownership, when determined, then CIT applies and Zakat does not.
  3. Given mixed ownership, when determined, then both apply to their respective shares.

#### GDT-FR-014 — Calculate the Zakat base

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall calculate the Zakat base under the configured method, including the
  equity-and-liability or adjusted-net-income approach, with the sources and adjustments.
- **Preconditions:** Zakat applies; the financial data is available.
- **Trigger:** Zakat computation.
- **Outcome:** A `ZakatBase` in `CALCULATED`.
- **Rules:** GDT-BR-014
- **Acceptance criteria:**
  1. Given the configured equity-and-liability method, when calculated, then the base includes the
     configured equity and liability components.
  2. Given a negative or zero base, when calculated, then the Zakat due is zero and the reason is
     recorded.
  3. Given a missing ownership share, when calculated, then the module blocks with GDT-E-013.

#### GDT-FR-015 — Calculate Zakat

- **Priority:** Must
- **Actors:** Tax Accountant
- **Statement:** The module shall calculate Zakat at the effective rate on the Zakat base, record the
  rate and the amount, and allocate it to the Saudi/GCC ownership share.
- **Preconditions:** The Zakat base is calculated.
- **Trigger:** Zakat computation.
- **Outcome:** A Zakat due amount with the rate and allocation.
- **Rules:** GDT-BR-015
- **Acceptance criteria:**
  1. Given a base of SAR 1,000,000 and a 2.5% rate, when calculated, then Zakat is SAR 25,000.
  2. Given mixed ownership, when calculated, then the Zakat is allocated to the Saudi/GCC share.
  3. Given a rate change, when the period is recalculated, then the period's rule pack applies.

#### GDT-FR-016 — File and pay Zakat

- **Priority:** Must
- **Actors:** Tax Accountant, Financial Controller
- **Statement:** The module shall prepare the Zakat return, record the filing reference, record the
  payment or refund, and reconcile the filed amount to the paid amount.
- **Preconditions:** The Zakat computation is reviewed.
- **Trigger:** Zakat filing cycle.
- **Outcome:** A filed Zakat return and a reconciled payment.
- **Rules:** GDT-BR-016
- **Acceptance criteria:**
  1. Given a reviewed computation, when filed, then the authority reference and date are recorded.
  2. Given a payment different from the filed amount, when recorded, then a reconciliation case
     remains open.
  3. Given a rejected return, when recorded, then the reason is stored and a correction is required.

### 3.4 Withholding Tax

#### GDT-FR-017 — Classify a WHT payment

- **Priority:** Must
- **Actors:** Tax Accountant, ACP Specialist
- **Statement:** The module shall classify a payment by payee residency, payment type, and source, and
  shall determine whether WHT applies and which rate category is relevant.
- **Preconditions:** The payment facts are available.
- **Trigger:** Supplier invoice, payment, or a contract.
- **Outcome:** A `WhtTransaction` in `DRAFT` with the classification.
- **Rules:** GDT-BR-017
- **Acceptance criteria:**
  1. Given a royalty payment to a non-resident, when classified, then the royalty category applies.
  2. Given a payment to a resident, when classified, then no WHT applies unless the configured rule
     says otherwise.
  3. Given an unknown residency, when classified, then the module blocks with GDT-E-016.

#### GDT-FR-018 — Determine the WHT rate and treaty relief

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall determine the WHT rate from the domestic rate, the treaty rate, and
  the approved treaty-relief evidence, and shall record the basis.
- **Preconditions:** The payment is classified.
- **Trigger:** WHT calculation.
- **Outcome:** An applicable rate with the domestic and treaty references.
- **Rules:** GDT-BR-018
- **Acceptance criteria:**
  1. Given a Saudi dividend to a treaty-country resident with valid relief, when determined, then the
     treaty rate applies.
  2. Given no valid treaty evidence, when determined, then the domestic rate applies.
  3. Given a treaty rate above the domestic rate, when determined, then the lower rate applies and the
     reason is recorded.

#### GDT-FR-019 — Calculate and withhold WHT

- **Priority:** Must
- **Actors:** Tax Accountant, ACP Specialist
- **Statement:** The module shall calculate WHT on the gross payment at the applicable rate, apply any
  configured gross-up, record the withholding, and hand off the net payable and the tax liability.
- **Preconditions:** The rate is determined.
- **Trigger:** Invoice posting or payment.
- **Outcome:** A `WITHHELD` transaction with the tax amount and net payable.
- **Rules:** GDT-BR-019
- **Acceptance criteria:**
  1. Given a gross payment of SAR 100,000 and a 5% rate, when withheld, then tax is SAR 5,000 and net
     is SAR 95,000.
  2. Given a gross-up configuration, when calculated, then the gross and tax are adjusted and the
     evidence is recorded.
  3. Given a payment below the configured threshold, when calculated, then no WHT applies and the
     reason is recorded.

#### GDT-FR-020 — Issue a WHT certificate

- **Priority:** Must
- **Actors:** Tax Accountant
- **Statement:** The module shall issue a WHT certificate to the payee with the certificate number,
  period, gross, rate, tax, and evidence, and shall preserve the certificate version.
- **Preconditions:** The transaction is withheld.
- **Trigger:** Certificate generation.
- **Outcome:** A `WhtCertificate` in `ISSUED`.
- **Rules:** GDT-BR-020
- **Acceptance criteria:**
  1. Given a withheld transaction, when certified, then the certificate amounts equal the transaction.
  2. Given a correction, when the certificate is voided, then a replacement is issued and both are
     retained.
  3. Given a duplicate certificate number, when issued, then the module rejects it with GDT-E-019.

#### GDT-FR-021 — Remit and report WHT

- **Priority:** Must
- **Actors:** Tax Accountant, Financial Controller
- **Statement:** The module shall prepare the WHT report or return, record the remittance, and reconcile
  the withheld, certified, remitted, and reported amounts.
- **Preconditions:** Certificates are issued.
- **Trigger:** Monthly or periodic WHT cycle.
- **Outcome:** A remitted and reported WHT position with evidence.
- **Rules:** GDT-BR-021
- **Acceptance criteria:**
  1. Given withheld tax of SAR 50,000, when remitted, then the remittance reference is recorded.
  2. Given a report total that differs from the remittance, when reconciled, then a difference case is
     opened.
  3. Given a late remittance, when recorded, then the penalty exposure is reported.

#### GDT-FR-022 — Reconcile WHT

- **Priority:** Must
- **Actors:** Tax Accountant, Internal Auditor
- **Statement:** The module shall reconcile the WHT ledger, certificates, returns, and authority
  statement, and shall correct a difference by reversal and replacement.
- **Preconditions:** A remittance or statement exists.
- **Trigger:** Reconciliation cycle or authority statement.
- **Outcome:** A reconciliation result and correction proposals.
- **Rules:** GDT-BR-022
- **Acceptance criteria:**
  1. Given a statement that matches the return, when reconciled, then the period is `RECONCILED`.
  2. Given a certificate that does not match the transaction, when reconciled, then a correction is
     proposed.
  3. Given a difference, when corrected, then the original transaction is reversed and replaced.


### 3.5 Transfer Pricing and DMTT

#### GDT-FR-023 — Maintain a related-party register

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall maintain a register of related parties and related-party transactions
  by legal entity, counterparty, country, transaction type, amount, and pricing method.
- **Preconditions:** The legal entity and group structure exist.
- **Trigger:** A related-party transaction or an annual refresh.
- **Outcome:** A related-party register linked to the TP file.
- **Rules:** GDT-BR-023
- **Acceptance criteria:**
  1. Given a management-fee transaction with a related party, when registered, then the counterparty,
     country, amount, and method are recorded.
  2. Given a missing counterparty country, when saved, then the module rejects it with GDT-E-022.
  3. Given a transaction change, when updated, then the prior version is retained.

#### GDT-FR-024 — Assess TP documentation

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall determine whether a master file, local file, or disclosure is
  required from the related-party revenue, total revenue, group size, and configured thresholds, and
  shall record the basis.
- **Preconditions:** The related-party register exists.
- **Trigger:** Annual TP assessment.
- **Outcome:** A documentation requirement with the threshold evidence.
- **Rules:** GDT-BR-024
- **Acceptance criteria:**
  1. Given related-party revenue above the configured threshold, when assessed, then the local file is
     required.
  2. Given related-party revenue below the threshold, when assessed, then the exemption is recorded
     with the basis.
  3. Given a missing total revenue, when assessed, then the module blocks with GDT-E-023.

#### GDT-FR-025 — Prepare a TP file

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall prepare a TP file with the group profile, related-party register,
  functional analysis, method selection, comparables evidence, and disclosure, and shall record the
  review and approval.
- **Preconditions:** Documentation is required.
- **Trigger:** TP filing cycle.
- **Outcome:** A `TransferPricingFile` in `REVIEWED` or `APPROVED`.
- **Rules:** GDT-BR-025
- **Acceptance criteria:**
  1. Given a required local file, when prepared, then the method and comparables are recorded.
  2. Given an unsigned file, when submitted, then the module rejects it with GDT-E-023.
  3. Given an approved file, when a correction is needed, then a new version is created.

#### GDT-FR-026 — Determine DMTT scope

- **Priority:** Must
- **Actors:** Group Tax Director, Tax Counsel
- **Statement:** The module shall determine whether a group is in scope for DMTT from the consolidated
  revenue, the group structure, the jurisdiction, and the effective-dated rules, and shall record the
  basis.
- **Preconditions:** The group and financial data exist.
- **Trigger:** Annual DMTT assessment.
- **Outcome:** A `DmttComputation` with an `in_scope` result and the basis.
- **Rules:** GDT-BR-026
- **Acceptance criteria:**
  1. Given a group with consolidated revenue above the threshold, when assessed, then it is in scope.
  2. Given a group below the threshold, when assessed, then it is out of scope with the basis.
  3. Given an unknown group revenue, when assessed, then the module blocks with GDT-E-024.

#### GDT-FR-027 — Calculate DMTT

- **Priority:** Must
- **Actors:** Tax Accountant, Group Tax Director
- **Statement:** The module shall calculate the jurisdictional effective tax rate, the top-up rate,
  the excess profit, and the top-up tax for an in-scope group, and shall prepare the filing evidence.
- **Preconditions:** The group is in scope; the financial data is available.
- **Trigger:** DMTT computation.
- **Outcome:** A `DmttComputation` with the top-up tax.
- **Rules:** GDT-BR-027
- **Acceptance criteria:**
  1. Given an ETR of 5% and a 15% minimum rate, when calculated, then the top-up rate is 10%.
  2. Given an ETR at or above 15%, when calculated, then the top-up tax is zero.
  3. Given a top-up tax above zero, when filed, then the filing reference and evidence are recorded.

### 3.6 Tax Provision

#### GDT-FR-028 — Calculate current tax provision

- **Priority:** Must
- **Actors:** Tax Accountant, Financial Controller
- **Statement:** The module shall calculate the current tax expense for the period from the CIT,
  Zakat, WHT, and DMTT liabilities, and shall reconcile it to the tax returns.
- **Preconditions:** The computations are reviewed.
- **Trigger:** Period close.
- **Outcome:** A `TaxProvision` with the current tax amount.
- **Rules:** GDT-BR-028
- **Acceptance criteria:**
  1. Given CIT due of AED 1,000,000, when the provision is calculated, then current tax is AED
     1,000,000.
  2. Given Zakat and CIT both apply, when calculated, then both are included and allocated.
  3. Given a computation that is not reviewed, when posted, then the module rejects it with GDT-E-026.

#### GDT-FR-029 — Calculate deferred tax

- **Priority:** Must
- **Actors:** Tax Accountant, Financial Controller
- **Statement:** The module shall calculate deferred tax from temporary differences, tax losses, and
  the applicable tax rate, and shall record the movement and the evidence.
- **Preconditions:** Temporary differences and tax bases are available.
- **Trigger:** Period close.
- **Outcome:** A deferred-tax amount and movement.
- **Rules:** GDT-BR-029
- **Acceptance criteria:**
  1. Given a temporary difference of AED 100,000 and a 9% rate, when calculated, then deferred tax is
     AED 9,000.
  2. Given a change in the tax rate, when recalculated, then the deferred tax is remeasured at the new
     rate.
  3. Given an unrecognised deferred-tax asset, when assessed, then the rationale is recorded.

#### GDT-FR-030 — Reconcile the effective tax rate

- **Priority:** Must
- **Actors:** Tax Accountant, Financial Controller
- **Statement:** The module shall reconcile the effective tax rate to the statutory rate, explain each
  reconciling item, and record the disclosure evidence.
- **Preconditions:** Current and deferred tax are calculated.
- **Trigger:** Period close or disclosure.
- **Outcome:** An ETR reconciliation with explained differences.
- **Rules:** GDT-BR-030
- **Acceptance criteria:**
  1. Given a statutory rate of 9% and an ETR of 11%, when reconciled, then the difference is explained
     by the configured items.
  2. Given an unexplained difference, when submitted, then the module rejects it with GDT-E-028.
  3. Given a group with multiple jurisdictions, when reconciled, then each jurisdiction's contribution
     is shown.

### 3.7 Returns, Assessments, and Payments

#### GDT-FR-031 — Prepare a tax return package

- **Priority:** Must
- **Actors:** Tax Accountant, Group Tax Director
- **Statement:** The module shall assemble a return package with the computation, return form,
  disclosures, supporting schedules, approvals, and filing evidence, and shall version it.
- **Preconditions:** The computation is reviewed.
- **Trigger:** Filing cycle.
- **Outcome:** A `TaxReturn` in `DRAFT` or `IN_REVIEW`.
- **Rules:** GDT-BR-031
- **Acceptance criteria:**
  1. Given a reviewed CIT computation, when packaged, then the return total reconciles to the
     computation.
  2. Given a missing schedule, when submitted, then the module rejects it with GDT-E-011.
  3. Given an approved package, when filed, then the version and reference are recorded.

#### GDT-FR-032 — Record an assessment

- **Priority:** Must
- **Actors:** Tax Accountant, Tax Counsel
- **Statement:** The module shall record an authority assessment, penalty, refund, or adjustment with
  the amount, date, due date, evidence, and status, and shall link it to the period and return.
- **Preconditions:** The period is filed or assessed.
- **Trigger:** Authority notice.
- **Outcome:** A `TaxAssessment` in `OPEN` or later.
- **Rules:** GDT-BR-032
- **Acceptance criteria:**
  1. Given an assessment of SAR 100,000, when recorded, then it is linked to the period and return.
  2. Given a penalty, when recorded, then the penalty basis and evidence are recorded.
  3. Given a duplicate assessment, when saved, then the module rejects it with GDT-E-029.

#### GDT-FR-033 — Manage a tax dispute

- **Priority:** Should
- **Actors:** Tax Counsel, Group Tax Director
- **Statement:** The module shall record a dispute or objection with the grounds, the amount, the
  authority stage, the deadlines, the evidence, and the outcome, and shall link it to the assessment.
- **Preconditions:** An assessment is disputed.
- **Trigger:** Objection or appeal.
- **Outcome:** A dispute record with a status and evidence.
- **Rules:** GDT-BR-033
- **Acceptance criteria:**
  1. Given a disputed assessment, when the objection is recorded, then the grounds and deadline are
     stored.
  2. Given a hearing date, when recorded, then the calendar is updated.
  3. Given an outcome, when recorded, then the assessment and provision are updated.

#### GDT-FR-034 — Record a tax payment or refund

- **Priority:** Must
- **Actors:** Tax Accountant, Financial Controller
- **Statement:** The module shall record a tax payment, refund, or offset with the amount, date,
  reference, period, and evidence, and shall reconcile it to the return or assessment.
- **Preconditions:** A return or assessment exists.
- **Trigger:** Payment or refund.
- **Outcome:** A `TaxPayment` in `PAID` or `RECONCILED`.
- **Rules:** GDT-BR-034
- **Acceptance criteria:**
  1. Given a payment of the balance due, when recorded, then the period is reconciled.
  2. Given a refund, when recorded, then the amount is negative and the evidence is linked.
  3. Given a payment mismatch, when recorded, then a reconciliation case remains open.

### 3.8 Evidence and Reporting

#### GDT-FR-035 — Produce tax reports

- **Priority:** Must
- **Actors:** Tax Accountant, Internal Auditor
- **Statement:** The module shall produce the reports in §8 with the stated grain, parameters, and
  reconciliation purpose, filtered by tenant and period.
- **Preconditions:** The underlying records exist.
- **Trigger:** Filing, close, management review, or audit.
- **Outcome:** A report with a version reference and reconciliation.
- **Rules:** GDT-BR-035
- **Acceptance criteria:**
  1. Given a CIT report, when generated, then the total reconciles to the return.
  2. Given a WHT report, when generated, then the certificates and remittances reconcile.
  3. Given a provision report, when generated, then current plus deferred equals the tax expense.

#### GDT-FR-036 — Retain and reconstruct tax evidence

- **Priority:** Must
- **Actors:** Internal Auditor, Tax Counsel
- **Statement:** The module shall retain every computation, return, assessment, payment, certificate,
  TP file, DMTT computation, and provision for the configured period and shall reconstruct the tax
  position as of a historical date.
- **Preconditions:** The records exist.
- **Trigger:** Audit, dispute, or authority inquiry.
- **Outcome:** A reconstruction with the original rule pack, inputs, and evidence.
- **Rules:** GDT-BR-036
- **Acceptance criteria:**
  1. Given a historical CIT computation, when reconstructed, then the rule-pack version and inputs are
     returned.
  2. Given a later assessment, when reconstructing the original filing, then the original is preserved
     and the assessment is separate.
  3. Given missing evidence, when reconstructed, then the gap is reported, not substituted.

#### GDT-FR-037 — Simulate a tax change

- **Priority:** Should
- **Actors:** Group Tax Director, Tax Accountant
- **Statement:** The module shall simulate a proposed rate, threshold, treaty, or rule change against a
  selected population and period and report the effect on tax due, provision, and ETR before release.
- **Preconditions:** The proposed change is in a draft rule pack.
- **Trigger:** Planning or pre-release review.
- **Outcome:** A simulation result with the affected entities and amounts.
- **Rules:** GDT-BR-037
- **Acceptance criteria:**
  1. Given a rate change, when simulated, then the change in tax due and ETR is reported.
  2. Given a treaty change, when simulated, then the affected WHT transactions are listed.
  3. Given an unsupported population, when simulated, then the module rejects it with GDT-E-030.

#### GDT-FR-038 — Publish tax events

- **Priority:** Should
- **Actors:** Tax Accountant
- **Statement:** The module shall publish the business events in §7.4 and consume the events in §7.5,
  with the business key and idempotency.
- **Preconditions:** The relevant state change occurs.
- **Trigger:** Filing, assessment, payment, WHT certificate, provision, or rule-pack activation.
- **Outcome:** An event with the business payload.
- **Rules:** GDT-BR-038
- **Acceptance criteria:**
  1. Given a filed return, when the event is published, then it carries the period, type, total, and
     reference.
  2. Given a WHT certificate, when published, then it carries the certificate and tax amount.
  3. Given a duplicate event, when consumed, then the consumer can deduplicate by the business key.


---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| GDT-BR-001 | One tax profile is active per legal entity, jurisdiction, and date. | Tax profile | Save | GDT-E-001 |
| GDT-BR-002 | Tax applicability is determined from jurisdiction, ownership, residency, activity, and group status, and the basis is recorded. | Tax profile | Determination | GDT-E-002 |
| GDT-BR-003 | Every tax type has an effective-dated period with a filing and payment calendar. | Tax period | Open | GDT-E-003 |
| GDT-BR-004 | One rule pack is active per jurisdiction and tax type and date; an active pack has a legal review. | Rule pack | Activation | GDT-E-004, GDT-E-005 |
| GDT-BR-005 | Accounting profit is taken from the GNL trial balance and cites the source. | CIT | Computation | GDT-E-006 |
| GDT-BR-006 | Every tax adjustment has a category, source, evidence, and approval. | CIT | Adjustment | GDT-E-007 |
| GDT-BR-007 | An exemption or incentive is applied only with the qualifying evidence. | CIT | Computation | GDT-E-008 |
| GDT-BR-008 | Tax losses are used within the effective utilisation cap and expiry. | CIT | Computation | GDT-E-009 |
| GDT-BR-009 | CIT is calculated on taxable income at the jurisdiction rate and threshold with the configured rounding. | CIT | Calculation | GDT-E-009 |
| GDT-BR-010 | Credits and advance payments are applied only with evidence and within the configured limits. | CIT | Calculation | GDT-E-010 |
| GDT-BR-011 | A return is complete, reconciled, reviewed, and approved before filing. | Returns | Filing | GDT-E-011 |
| GDT-BR-012 | A filed or paid return is immutable; a correction creates a new version. | Returns | Correction | GDT-E-012 |
| GDT-BR-013 | Zakat applies only to the Saudi/GCC ownership share and records the basis. | Zakat | Determination | GDT-E-013 |
| GDT-BR-014 | The Zakat base uses the configured method and cites its components. | Zakat | Calculation | GDT-E-014 |
| GDT-BR-015 | Zakat is calculated at the effective rate on the Zakat base and allocated to the ownership share. | Zakat | Calculation | GDT-E-015 |
| GDT-BR-016 | A Zakat return and payment are evidenced and reconciled. | Zakat | Filing | GDT-E-016 |
| GDT-BR-017 | A WHT payment is classified by residency, payment type, and source before a rate is applied. | WHT | Classification | GDT-E-016 |
| GDT-BR-018 | A treaty rate is applied only with approved treaty-relief evidence and never above the domestic rate. | WHT | Rate | GDT-E-017 |
| GDT-BR-019 | WHT is calculated on the gross payment at the applicable rate, with the configured rounding and gross-up. | WHT | Calculation | GDT-E-018 |
| GDT-BR-020 | A WHT certificate reconciles to its transaction and is unique within the tenant and year. | WHT | Certificate | GDT-E-019 |
| GDT-BR-021 | WHT is remitted and reported within the configured cycle and evidenced. | WHT | Remittance | GDT-E-020 |
| GDT-BR-022 | WHT is reconciled across the ledger, certificates, return, and authority statement. | WHT | Reconciliation | GDT-E-021 |
| GDT-BR-023 | Every related-party transaction is registered with counterparty, country, amount, and method. | TP | Register | GDT-E-022 |
| GDT-BR-024 | TP documentation is required when the configured threshold is met; the basis is recorded. | TP | Assessment | GDT-E-023 |
| GDT-BR-025 | A TP file is reviewed and approved before it is relied on. | TP | File | GDT-E-023 |
| GDT-BR-026 | DMTT applies only to an in-scope group and the scope basis is recorded. | DMTT | Scope | GDT-E-024 |
| GDT-BR-027 | DMTT top-up tax equals the excess profit times the positive difference between the minimum rate and the ETR. | DMTT | Calculation | GDT-E-025 |
| GDT-BR-028 | Current tax is calculated from the reviewed CIT, Zakat, WHT, and DMTT liabilities. | Provision | Calculation | GDT-E-026 |
| GDT-BR-029 | Deferred tax is calculated from temporary differences and tax losses at the applicable rate. | Provision | Calculation | GDT-E-027 |
| GDT-BR-030 | The ETR reconciliation explains every material difference from the statutory rate. | Provision | Reconciliation | GDT-E-028 |
| GDT-BR-031 | A return package contains the computation, form, disclosures, schedules, approvals, and evidence. | Returns | Package | GDT-E-011 |
| GDT-BR-032 | An assessment is linked to its period and return and is never deleted. | Assessments | Record | GDT-E-029 |
| GDT-BR-033 | A dispute records the grounds, amount, stage, deadlines, evidence, and outcome. | Disputes | Record | GDT-E-029 |
| GDT-BR-034 | A payment or refund is allocated to a period and return and reconciled to the liability. | Payments | Record | GDT-E-030 |
| GDT-BR-035 | Every report reconciles to its source and shows the period and rule pack. | Reporting | Report | GDT-E-028 |
| GDT-BR-036 | Computations, returns, assessments, payments, certificates, and provision evidence are retained and reconstructable. | Evidence | Retention | GDT-E-029 |
| GDT-BR-037 | A simulation does not change the live computation or filed return. | Simulation | Simulation | GDT-E-030 |
| GDT-BR-038 | Tax events are idempotent and carry the business key. | Events | Publish | GDT-E-030 |

### 4.2 Calculation Rules

#### GDT-CALC-001 — CIT taxable income

**Formula:**

```text
taxable_income = accounting_profit
               + permanent_adjustments
               + temporary_adjustments
               − exempt_income
               − incentives
               − losses_used
```

**Rounding:** Currency scale at each component; taxable income to the currency scale.

**Example:** Accounting profit AED 10,000,000; permanent adjustment AED 50,000; exempt income AED
500,000; losses AED 0 → taxable income AED 9,550,000.

**Edge cases:** A negative taxable income creates or increases a loss carry-forward. A temporary
adjustment reverses in a later period. An adjustment without evidence is rejected.

#### GDT-CALC-002 — CIT at rate and threshold

**Formula:**

```text
taxable_above_threshold = max(0, taxable_income − threshold)
cit_before_credits = taxable_above_threshold * rate
cit_due = max(0, cit_before_credits − credits − advance_payments)
```

**Rounding:** Half-up to the currency scale.

**Example:** UAE taxable income AED 1,000,000; threshold AED 375,000; rate 9% → AED 625,000 × 9% =
AED 56,250.

**Edge cases:** A taxable income below the threshold produces zero CIT. A jurisdiction with no
threshold uses zero. A changed rate applies to the period's rule pack.

#### GDT-CALC-003 — Loss utilisation

**Formula:**

```text
available = sum(remaining losses not expired)
cap = taxable_income_before_losses * utilisation_cap
losses_used = min(available, cap)
remaining_after = available − losses_used
```

**Rounding:** Currency scale.

**Example:** Available AED 1,000,000; taxable income before losses AED 1,200,000; cap 50% → cap AED
600,000; used AED 600,000; remaining AED 400,000.

**Edge cases:** Losses with different expiry dates are used in the order that minimises expiry waste,
unless the rule pack specifies a different order. An expired loss is excluded.

#### GDT-CALC-004 — Zakat

**Formula:**

```text
zakat_due = round(zakat_base * zakat_rate, currency_scale)
allocated = zakat_due * saudi_gcc_share
```

**Rounding:** Currency scale.

**Example:** Base SAR 1,000,000; rate 2.5% → SAR 25,000; Saudi/GCC share 60% → allocated SAR
15,000.

**Edge cases:** A zero or negative base yields zero. A mixed entity uses the configured allocation
between CIT and Zakat.

#### GDT-CALC-005 — WHT

**Formula:**

```text
wht = round(gross_amount * rate, currency_scale)
net_payable = gross_amount − wht
grossed_up = gross_amount / (1 − rate) when gross-up applies
```

**Rounding:** Currency scale.

**Example:** Gross SAR 100,000; rate 5% → WHT SAR 5,000; net SAR 95,000.

**Edge cases:** A treaty rate above the domestic rate is capped at the domestic rate. A payment below
the threshold yields zero WHT. A gross-up changes the gross and the tax consistently.

#### GDT-CALC-006 — DMTT top-up tax

**Formula:**

```text
top_up_rate = max(0, minimum_rate − etr)
top_up_tax = round(excess_profit * top_up_rate, currency_scale)
```

**Rounding:** ETR and top-up rate to four decimals; tax to currency scale.

**Example:** ETR 5.0000%; minimum rate 15.0000%; excess profit USD 1,000,000 → top-up rate 10.0000%;
top-up tax USD 100,000.

**Edge cases:** An ETR at or above the minimum rate yields zero. A group outside the scope yields no
computation. A jurisdiction with a safe harbour yields zero with the evidence recorded.

#### GDT-CALC-007 — Tax provision

**Formula:**

```text
tax_expense = current_tax + deferred_tax
deferred_tax = sum(temporary_difference * applicable_rate)
```

**Rounding:** Currency scale.

**Example:** Current tax AED 1,000,000; deferred tax AED 9,000 → tax expense AED 1,009,000.

**Edge cases:** A deferred-tax asset is recognised only to the extent supported by evidence. A rate
change remeasures the deferred balance. A correction creates a new provision version.

#### GDT-CALC-008 — Effective tax rate

**Formula:**

```text
etr = round(tax_expense / accounting_profit * 100, 2)
difference = round(etr − statutory_rate, 2)
```

**Rounding:** Two decimals.

**Example:** Tax expense AED 1,009,000; accounting profit AED 10,000,000 → ETR 10.09%; statutory 9% →
difference 1.09 points.

**Edge cases:** A zero or negative accounting profit yields no ETR and a disclosure reason. A
multi-jurisdiction group shows the blended and jurisdictional rates.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| GDT-VR-001 | Tax profile ownership shares sum to 100.00%. | GDT-E-001 |
| GDT-VR-002 | Tax period start and end are valid and do not overlap. | GDT-E-003 |
| GDT-VR-003 | Rule pack has a source and an approved legal review. | GDT-E-005 |
| GDT-VR-004 | Accounting profit is present and reconciles to the trial balance. | GDT-E-006 |
| GDT-VR-005 | Adjustment has a source and a non-zero amount. | GDT-E-007 |
| GDT-VR-006 | Loss use does not exceed the cap or expiry. | GDT-E-009 |
| GDT-VR-007 | Zakat base method is configured and the ownership share is present. | GDT-E-014 |
| GDT-VR-008 | WHT residency and payment type are known. | GDT-E-016 |
| GDT-VR-009 | Treaty relief has an approved reference. | GDT-E-017 |
| GDT-VR-010 | Certificate amounts equal the transaction amounts. | GDT-E-019 |
| GDT-VR-011 | Provision reconciles to the reviewed computations. | GDT-E-026 |
| GDT-VR-012 | Evidence hash is 64 hexadecimal characters. | GDT-E-029 |

### 4.4 Error Catalog

| ID | Meaning | Trigger | Recovery |
|---|---|---|---|
| GDT-E-001 | Duplicate or invalid tax profile. | A second active profile or ownership shares not 100%. | Correct the profile and use one active record. |
| GDT-E-002 | Missing tax applicability basis. | No rule reference for a tax type. | Record the basis and the source. |
| GDT-E-003 | Invalid tax period. | Overlap, missing dates, or duplicate period. | Correct the period. |
| GDT-E-004 | Duplicate active rule pack. | Two active packs for the same scope and date. | End the prior pack. |
| GDT-E-005 | Rule pack not legally approved. | Activation without an approved legal review. | Obtain the review. |
| GDT-E-006 | Accounting profit missing. | No trial balance or profit figure. | Provide the trial balance. |
| GDT-E-007 | Adjustment without source. | Missing source or zero amount. | Add the source and amount. |
| GDT-E-008 | Exemption or incentive without evidence. | No qualifying evidence. | Provide the evidence or remove the claim. |
| GDT-E-009 | Loss cap exceeded or invalid rate. | Loss use above the cap, expired loss, or invalid rate. | Correct the loss use or the rule pack. |
| GDT-E-010 | Credit without evidence. | A credit or advance payment lacks evidence. | Provide the evidence. |
| GDT-E-011 | Return incomplete. | Missing computation, schedule, disclosure, or approval. | Complete the package. |
| GDT-E-012 | Filing rejected or immutable edit. | Authority rejection or edit of a filed return. | Correct and create a new version. |
| GDT-E-013 | Zakat ownership missing. | No Saudi/GCC share. | Complete the ownership profile. |
| GDT-E-014 | Invalid Zakat base. | Method or components invalid. | Correct the base. |
| GDT-E-015 | Invalid Zakat rate. | Missing or out-of-range rate. | Correct the rule pack. |
| GDT-E-016 | WHT residency or type unknown. | Unclassified payment. | Complete the classification. |
| GDT-E-017 | Treaty relief missing or invalid. | No approved relief reference. | Provide the evidence or apply the domestic rate. |
| GDT-E-018 | Invalid WHT rate. | Missing, negative, or above 100%. | Correct the rate. |
| GDT-E-019 | Duplicate or mismatched certificate. | Certificate number reused or amounts differ. | Void and replace. |
| GDT-E-020 | WHT remittance mismatch. | Remittance differs from the report. | Reconcile and correct. |
| GDT-E-021 | WHT reconciliation failure. | Ledger, certificates, return, or statement disagree. | Investigate and correct. |
| GDT-E-022 | Related-party register incomplete. | Missing counterparty, country, amount, or method. | Complete the register. |
| GDT-E-023 | TP documentation missing or unsigned. | Threshold met without a file or review. | Prepare and approve the file. |
| GDT-E-024 | DMTT scope invalid. | Revenue or group data missing. | Complete the data and reassess. |
| GDT-E-025 | DMTT ETR invalid. | ETR missing or outside 0–100%. | Correct the computation. |
| GDT-E-026 | Provision not reviewed or out of balance. | Posting before review or current plus deferred mismatch. | Complete the review and reconcile. |
| GDT-E-027 | Deferred tax rate invalid. | Missing or out-of-range rate. | Correct the rate. |
| GDT-E-028 | ETR reconciliation unexplained. | A material difference has no explanation. | Add the explanation or correct the tax. |
| GDT-E-029 | Assessment, dispute, or evidence invalid. | Duplicate assessment, missing evidence, or missing dispute reference. | Correct and link the evidence. |
| GDT-E-030 | Payment, refund, or simulation mismatch. | Payment not reconciled or simulation changes a live record. | Correct the payment or run the simulation separately. |


---

## 5. Algorithms

### 5.1 GDT-ALG-001 — Compute CIT

**Inputs:** Tax period, trial balance, adjustments, exemptions, incentives, losses, credits, rule pack.

**Outputs:** Taxable income, CIT before credits, CIT due, evidence.

**Preconditions:** The period is in preparation; the rule pack is active.

**Postconditions:** The computation cites every adjustment and the rule pack.

```text
STEPS:
  1. LET pack := ACTIVE pack FOR CIT ON period_end
  2. LET profit := accounting_profit(trial_balance)
  3. LET adjustments := APPROVED adjustments FOR period
  4. LET exempt := approved_exemptions(period)
  5. LET incentives := approved_incentives(period)
  6. LET losses := use_losses(profit + adjustments − exempt − incentives, period)
  7. LET taxable := profit + SUM(adjustments) − exempt − incentives − losses.used
  8. LET above := MAX(0, taxable − pack.threshold)
  9. LET cit := ROUND(above * pack.rate, 2)
 10. LET credits := approved_credits(period) + advance_payments(period)
 11. LET due := MAX(0, cit − credits)
 12. RETURN {taxable, cit, credits, due, pack}
```

**Errors:** GDT-E-006, GDT-E-007, GDT-E-008, GDT-E-009, GDT-E-010.

**Example:** Profit AED 10,000,000; adjustments +50,000; exempt 500,000; losses 0; threshold
375,000; rate 9% → taxable 9,550,000; above 9,175,000; CIT 825,750.

### 5.2 GDT-ALG-002 — Compute Zakat

**Inputs:** Tax period, ownership profile, financial data, Zakat rule pack.

**Outputs:** Zakat base, Zakat due, allocation, evidence.

**Preconditions:** Zakat applies; the ownership share is known.

**Postconditions:** The computation cites the method and the ownership share.

```text
STEPS:
  1. LET pack := ACTIVE pack FOR ZAKAT ON period_end
  2. LET share := saudi_gcc_share(ownership_profile)
  3. IF share <= 0 THEN RETURN NOT_APPLICABLE
  4. LET base := zakat_base(period, pack.method)
  5. LET due := ROUND(MAX(0, base) * pack.rate, 2)
  6. LET allocated := ROUND(due * share, 2)
  7. RETURN {base, due, allocated, share, pack}
```

**Errors:** GDT-E-013, GDT-E-014, GDT-E-015.

**Example:** Base SAR 1,000,000; rate 2.5%; share 60% → due 25,000; allocated 15,000.

### 5.3 GDT-ALG-003 — Compute WHT

**Inputs:** Payment, payee residency, payment type, treaty evidence, rule pack.

**Outputs:** Rate, WHT, net payable, certificate input.

**Preconditions:** The payment is classified.

**Postconditions:** The rate basis and evidence are recorded.

```text
STEPS:
  1. LET pack := ACTIVE pack FOR WHT ON payment_date
  2. IF payee.residency = UNKNOWN THEN RAISE GDT-E-016
  3. LET domestic := pack.rate_for(payment_type, payee.residency)
  4. LET treaty := treaty_rate(payee.country, payment_type)
  5. LET rate := domestic
     IF treaty IS NOT NULL AND approved_relief(payee) THEN SET rate := MIN(domestic, treaty)
  6. LET wht := ROUND(gross_amount * rate, 2)
  7. LET net := gross_amount − wht
  8. RETURN {rate, wht, net, basis: treaty ? TREATY : DOMESTIC}
```

**Errors:** GDT-E-016, GDT-E-017, GDT-E-018.

**Example:** Gross SAR 100,000; domestic 5%; no treaty → WHT 5,000; net 95,000.

### 5.4 GDT-ALG-004 — Assess transfer pricing

**Inputs:** Related-party register, total revenue, group size, thresholds.

**Outputs:** Documentation requirement, file status, evidence.

**Preconditions:** The register is complete.

**Postconditions:** The requirement and its basis are recorded.

```text
STEPS:
  1. LET related := SUM(register.amount)
  2. LET total := total_revenue(period)
  3. IF total = 0 THEN RAISE GDT-E-023
  4. LET ratio := related / total
  5. LET required := related >= threshold OR ratio >= ratio_threshold
  6. IF required AND file.status NOT IN (REVIEWED, APPROVED) THEN RAISE GDT-E-023
  7. RETURN {required, ratio, file_status}
```

**Errors:** GDT-E-022, GDT-E-023.

**Example:** Related-party revenue SAR 50,000,000; total SAR 200,000,000; ratio 25%; threshold
SAR 30,000,000 → required.

### 5.5 GDT-ALG-005 — Compute DMTT

**Inputs:** Group, jurisdiction, financial data, DMTT rule pack.

**Outputs:** In-scope result, ETR, top-up rate, top-up tax.

**Preconditions:** The group data is complete.

**Postconditions:** The computation cites the rule pack and the ETR.

```text
STEPS:
  1. LET pack := ACTIVE pack FOR DMTT ON period_end
  2. LET in_scope := consolidated_revenue >= pack.revenue_threshold
  3. IF NOT in_scope THEN RETURN {in_scope: false, reason}
  4. LET etr := covered_tax / excess_profit
  5. LET top_up_rate := MAX(0, pack.minimum_rate − etr)
  6. LET top_up := ROUND(excess_profit * top_up_rate, 2)
  7. RETURN {in_scope: true, etr, top_up_rate, top_up}
```

**Errors:** GDT-E-024, GDT-E-025.

**Example:** ETR 5%; minimum 15%; excess profit USD 1,000,000 → top-up 100,000.

### 5.6 GDT-ALG-006 — Compute tax provision

**Inputs:** Reviewed computations, temporary differences, tax losses, applicable rates.

**Outputs:** Current tax, deferred tax, tax expense, ETR.

**Preconditions:** The period is at close; computations are reviewed.

**Postconditions:** Current plus deferred equals tax expense.

```text
STEPS:
  1. LET current := SUM(reviewed CIT, Zakat, WHT, DMTT liabilities)
  2. LET deferred := SUM(temporary_difference * rate) + loss_deferred
  3. LET expense := current + deferred
  4. LET etr := IF profit <> 0 THEN ROUND(expense / profit * 100, 2) ELSE null
  5. RETURN {current, deferred, expense, etr}
```

**Errors:** GDT-E-026, GDT-E-027, GDT-E-028.

**Example:** Current AED 1,000,000; deferred AED 9,000 → expense 1,009,000; ETR 10.09% on
10,000,000.

### 5.7 GDT-ALG-007 — Reconcile a tax account

**Inputs:** Return, assessment, payments, ledger, authority statement.

**Outputs:** Reconciliation result and correction proposals.

**Preconditions:** A filed return and a payment exist.

**Postconditions:** The account is reconciled or a case is open.

```text
STEPS:
  1. LET filed := return.total_tax
  2. LET assessed := SUM(assessments)
  3. LET paid := SUM(payments)
  4. LET statement := authority_statement(period)
  5. IF filed = assessed AND assessed = paid AND paid = statement THEN RETURN RECONCILED
  6. RETURN {status: OPEN, differences: {filed, assessed, paid, statement}}
```

**Errors:** GDT-E-020, GDT-E-021, GDT-E-029, GDT-E-030.

**Example:** Filed 1,000,000; assessed 1,000,000; paid 900,000; statement 900,000 → balance due
100,000.

### 5.8 GDT-ALG-008 — Prepare a return package

**Inputs:** Reviewed computation, disclosures, schedules, approvals.

**Outputs:** Versioned return package.

**Preconditions:** The computation is reviewed.

**Postconditions:** The package total reconciles to the computation.

```text
STEPS:
  1. LET computation := REVIEWED computation FOR period
  2. LET form := render_return_form(computation, jurisdiction)
  3. LET schedules := required_schedules(computation)
  4. LET disclosures := required_disclosures(computation)
  5. IF any required item missing THEN RAISE GDT-E-011
  6. LET total := form.total_tax
  7. IF total <> computation.tax_due THEN RAISE GDT-E-011
  8. RETURN package(computation, form, schedules, disclosures)
```

**Errors:** GDT-E-011, GDT-E-012.

**Example:** CIT computation AED 825,750; form total 825,750; schedules complete → package ready.

---

## 6. End-to-End Processes

### 6.1 GDT-PROC-001 — Annual CIT cycle

**Purpose:** Compute, review, file, and pay CIT for a period.

**Actors:** Tax Accountant, Tax Counsel, Financial Controller, Group Tax Director.

**Trigger:** Fiscal year end.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Financial Controller | Close the ledger and provide the trial balance. | GDT-FR-005 | Trial balance |
| 2 | Tax Accountant | Record adjustments, exemptions, incentives, and losses. | GDT-FR-006 to GDT-FR-008 | Taxable income |
| 3 | Tax Accountant | Calculate CIT and credits. | GDT-FR-009, GDT-FR-010 | CIT due |
| 4 | Tax Counsel | Review the position and uncertain items. | GDT-BR-006 | Review |
| 5 | Group Tax Director | Approve the return. | GDT-FR-011 | Approved return |
| 6 | Tax Accountant | File and record the reference. | GDT-FR-012 | Filed return |
| 7 | Financial Controller | Pay and reconcile. | GDT-FR-012 | Paid and reconciled |

**Outputs:** Reviewed computation, filed return, payment, evidence.

**Exceptions:** A rejected return is corrected and re-filed; a late filing records the penalty exposure.

### 6.2 GDT-PROC-002 — Saudi Zakat cycle

**Purpose:** Compute, review, file, and pay Zakat for a Saudi entity.

**Actors:** Tax Accountant, Tax Counsel, Financial Controller.

**Trigger:** Zakat year end.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Tax Accountant | Confirm ownership and Zakat applicability. | GDT-FR-013 | Applicability |
| 2 | Tax Accountant | Calculate the Zakat base. | GDT-FR-014 | Base |
| 3 | Tax Accountant | Calculate Zakat and allocation. | GDT-FR-015 | Zakat due |
| 4 | Tax Counsel | Review the base method and positions. | GDT-BR-014 | Review |
| 5 | Tax Accountant | File and pay. | GDT-FR-016 | Filed and paid |
| 6 | Internal Auditor | Sample the computation and evidence. | GDT-FR-036 | Audit evidence |

**Outputs:** Zakat computation, return, payment, evidence.

**Exceptions:** A mixed-ownership entity reconciles the CIT and Zakat allocations before filing.

### 6.3 GDT-PROC-003 — WHT cycle

**Purpose:** Classify, withhold, certify, remit, and reconcile WHT.

**Actors:** ACP Specialist, Tax Accountant, Financial Controller.

**Trigger:** Supplier invoice or payment.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | ACP Specialist | Classify the payment and payee. | GDT-FR-017 | Classification |
| 2 | Tax Accountant | Determine the rate and treaty relief. | GDT-FR-018 | Rate |
| 3 | ACP Specialist | Apply the withholding and net payment. | GDT-FR-019 | WHT transaction |
| 4 | Tax Accountant | Issue the certificate. | GDT-FR-020 | Certificate |
| 5 | Financial Controller | Remit and report. | GDT-FR-021 | Remittance |
| 6 | Tax Accountant | Reconcile the ledger, certificates, return, and statement. | GDT-FR-022 | Reconciliation |

**Outputs:** WHT transaction, certificate, remittance, reconciliation.

**Exceptions:** A missing treaty certificate applies the domestic rate; a late remittance records the
penalty exposure.

### 6.4 GDT-PROC-004 — TP documentation

**Purpose:** Determine, prepare, review, and retain the TP file.

**Actors:** Tax Accountant, Tax Counsel, Group Tax Director.

**Trigger:** Annual TP cycle.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Tax Accountant | Refresh the related-party register. | GDT-FR-023 | Register |
| 2 | Tax Accountant | Assess the documentation requirement. | GDT-FR-024 | Requirement |
| 3 | Tax Counsel | Select the method and comparables. | GDT-FR-025 | TP analysis |
| 4 | Group Tax Director | Approve the file. | GDT-BR-025 | Approved file |
| 5 | Tax Accountant | Retain and disclose. | GDT-FR-036 | Evidence |

**Outputs:** Register, TP file, approval, disclosure evidence.

**Exceptions:** A file that cannot be supported is escalated; the position is disclosed as uncertain.

### 6.5 GDT-PROC-005 — Year-end provision

**Purpose:** Compute and post the current and deferred tax provision.

**Actors:** Tax Accountant, Financial Controller, Group Tax Director.

**Trigger:** Year-end close.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Tax Accountant | Compute current tax. | GDT-FR-028 | Current tax |
| 2 | Tax Accountant | Compute deferred tax. | GDT-FR-029 | Deferred tax |
| 3 | Tax Accountant | Reconcile the ETR. | GDT-FR-030 | ETR reconciliation |
| 4 | Financial Controller | Review and approve the provision. | GDT-BR-028 | Approved provision |
| 5 | GNL | Post the tax expense and liability. | §7.6 | Posted provision |

**Outputs:** Provision, ETR reconciliation, posting instruction, disclosure evidence.

**Exceptions:** An unresolved uncertain position is disclosed and, where required, provided for.

### 6.6 GDT-PROC-006 — Assessment and dispute

**Purpose:** Record an authority assessment and manage a dispute to closure.

**Actors:** Tax Accountant, Tax Counsel, Group Tax Director.

**Trigger:** Assessment or objection.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Tax Accountant | Record the assessment and evidence. | GDT-FR-032 | Assessment |
| 2 | Tax Counsel | Assess the grounds and deadline. | GDT-FR-033 | Dispute strategy |
| 3 | Group Tax Director | Approve the objection or payment. | GDT-BR-033 | Decision |
| 4 | Tax Accountant | File the objection or pay. | GDT-FR-033, GDT-FR-034 | Filing or payment |
| 5 | Tax Accountant | Update the provision and disclosure. | GDT-FR-028 | Updated provision |

**Outputs:** Assessment, dispute record, payment or objection, updated provision.

**Exceptions:** A missed deadline is escalated; the assessment becomes final and is provided for.


---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: General Ledger (GNL) and the jurisdiction registry (JUR), represented by
the local views in §2.2 and the contracts in §7.2. Optional peers: ACP, ACR, FAS, MCR, DEP, PYR, QPR, and
SRC. Their contracts are in §7.2 and §7.3; their degraded modes are in §7.7. Every external entity
used normatively has a local view in §2.2. Every event, status, error, and convention used
normatively is defined in this file.

GDT owns tax profiles, periods, computations, adjustments, losses, Zakat bases, WHT transactions and
certificates, TP files, DMTT computations, provisions, returns, assessments, payments, rule packs, and
tax evidence. It does not own the ledger, fixed assets, invoices, payroll, or journals.

| Data | Owner | GDT access | GDT write behavior |
|---|---|---|---|
| Tax profile, period, computation, adjustment, loss, Zakat, WHT, TP, DMTT, provision, return, assessment, payment, rule pack, evidence | GDT | Read and write | GDT is the sole writer. |
| Trial balance, account balances, periods | GNL | Read-only view | Never written by GDT. |
| Tax depreciation, tax basis, book-versus-tax differences | FAS/DEP | Read-only view | Never written by GDT. |
| Supplier invoice, payment, WHT code | ACP | Read-only view | GDT supplies the rate; ACP applies it. |
| Customer invoice, withholding, certificate | ACR | Read-only view | GDT records the certificate; ACR applies it. |
| Exchange rates | MCR | Read-only view | Never written by GDT. |
| Jurisdiction, rule pack, effective dates | JUR | Read-only view | Never written by GDT. |
| Journals, tax expense, tax liability | GNL | None | GDT posts nothing; GNL posts from a GDT instruction. |

### 7.2 Required Inbound Interfaces

#### EXT-GDT-GNL-01 — Read the trial balance (v1.0.0)

- **Direction:** Inbound response (GNL → GDT).
- **Dependency:** Required.
- **Owner:** General Ledger.
- **Consumer:** GDT.
- **Purpose:** Supply the period trial balance, account balances, profit before tax, and period status
  used to compute taxable income.
- **Trigger:** Period close or computation.
- **Request:** `{"legal_entity_id": "uuid", "period_start": "date", "period_end": "date", "currency": "AED"}`
- **Response:** `{"status": "Closed", "profit_before_tax": "10000000.00", "accounts": [], "hash": "hex64"}`
- **Success result:** The trial balance is closed and reconciles to the ledger.
- **Business errors:** GDT-E-006 missing trial balance; GDT-E-003 period mismatch.
- **Idempotency:** The key is legal entity and period; a replay returns the same balances and hash.
- **Timing:** After period close, before computation.
- **Standalone stub:** A trial-balance file with the same fields and a control hash.
- **Data ownership:** GNL owns the balances; GDT stores the snapshot and its hash.
- **Conformance scenario:** A closed period with profit before tax AED 10,000,000 returns the
  balances; an open period returns GDT-E-006.

#### EXT-GDT-JUR-01 — Resolve a direct-tax rule pack (v1.0.0)

- **Direction:** Inbound response (JUR → GDT).
- **Dependency:** Required.
- **Owner:** Jurisdiction registry.
- **Consumer:** GDT.
- **Purpose:** Supply the effective-dated CIT, Zakat, WHT, TP, DMTT, and provision parameters for a
  jurisdiction and period.
- **Trigger:** Computation, return, or provision.
- **Request:** `{"jurisdiction_code": "AE", "tax_type": "CIT", "as_of_date": "2026-12-31"}`
- **Response:** `{"pack_code": "AE-CIT", "version": "1.0.0", "parameters": {}, "source_ids": [], "hash": "hex64"}`
- **Success result:** The pack is resolved with a content hash.
- **Business errors:** GDT-E-004 no pack; GDT-E-005 legal review missing.
- **Idempotency:** The key is jurisdiction, tax type, and date; a replay returns the same pack.
- **Timing:** Before computation.
- **Standalone stub:** A manual rule pack with the same fields.
- **Data ownership:** JUR owns the pack; GDT cites it and stores the hash.
- **Conformance scenario:** A missing CIT pack returns GDT-E-004; an unapproved pack returns
  GDT-E-005.

### 7.3 Provided Outbound Interfaces

#### EXT-GDT-GNL-02 — Post the tax provision (v1.0.0)

- **Direction:** Outbound instruction (GDT → GNL).
- **Dependency:** Required for the accounting close.
- **Owner:** GDT.
- **Consumer:** GNL.
- **Purpose:** Instruct GNL to post the current tax expense, deferred tax expense, and tax liability or
  asset for a period.
- **Trigger:** Reviewed provision.
- **Request:**

```json
{
  "legal_entity_id": "uuid",
  "period_id": "uuid",
  "currency": "AED",
  "current_tax": "1000000.00",
  "deferred_tax": "9000.00",
  "tax_expense": "1009000.00",
  "liability_account_purpose": "TAX_PAYABLE",
  "expense_account_purpose": "TAX_EXPENSE"
}
```

- **Response:** `{"status": "Posted", "journal_id": "uuid"}`
- **Success result:** GNL posts a balanced journal and returns the journal ID.
- **Business errors:** GDT-E-026 provision not reviewed; GNL period closed.
- **Idempotency:** The key is provision ID and version; a replay returns the same journal.
- **Timing:** At period close.
- **Standalone stub:** A posting instruction file with the same fields.
- **Data ownership:** GNL owns the journal; GDT stores the instruction and journal reference.
- **Conformance scenario:** A reviewed provision posts and returns a journal; an unreviewed provision
  is rejected.

#### EXT-GDT-FAS-01 — Read tax depreciation and book-tax differences (v1.0.0)

- **Direction:** Inbound response (FAS/DEP → GDT).
- **Dependency:** Optional; a manual schedule is the fallback.
- **Owner:** Fixed Assets / Depreciation.
- **Consumer:** GDT.
- **Purpose:** Supply tax depreciation, tax basis, and temporary differences for the provision and
  CIT adjustments.
- **Trigger:** Period close.
- **Request:** `{"legal_entity_id": "uuid", "period_id": "uuid", "book_type": "TAX"}`
- **Response:** `{"tax_depreciation": "500000.00", "temporary_differences": [], "hash": "hex64"}`
- **Success result:** The tax schedule reconciles to the fixed-asset tax book.
- **Business errors:** GDT-E-007 adjustment source missing.
- **Idempotency:** The key is legal entity and period; a replay returns the same schedule.
- **Timing:** Before the provision.
- **Standalone stub:** A manual tax-depreciation schedule.
- **Data ownership:** FAS/DEP owns the schedule; GDT cites it.
- **Conformance scenario:** A tax schedule with a 100,000 temporary difference creates a deferred-tax
  input.

#### EXT-GDT-ACP-01 — Apply WHT on a supplier payment (v1.0.0)

- **Direction:** Outbound response (GDT → ACP).
- **Dependency:** Optional; ACP can apply a manual WHT code.
- **Owner:** GDT.
- **Consumer:** ACP.
- **Purpose:** Return the WHT rate and amount for a supplier invoice or payment.
- **Trigger:** Invoice or payment.
- **Request:** `{"supplier_id": "uuid", "payment_type": "ROYALTY", "gross_amount": "100000.00", "currency": "SAR"}`
- **Response:** `{"rate": "0.05", "wht": "5000.00", "net": "95000.00", "basis": "DOMESTIC"}`
- **Success result:** ACP applies the withholding and records the certificate.
- **Business errors:** GDT-E-016, GDT-E-017, GDT-E-018.
- **Idempotency:** The key is invoice and payment type; a replay returns the same rate.
- **Timing:** At invoice or payment.
- **Standalone stub:** A WHT rate table with the same fields.
- **Data ownership:** GDT owns the rate; ACP owns the payment and the withholding line.
- **Conformance scenario:** A 100,000 royalty returns 5% and 5,000; a treaty rate of 8% is capped at
  5%.

#### EXT-GDT-AUTHORITY-01 — File and pay a direct tax (v1.0.0)

- **Direction:** Outbound request/response (GDT ↔ tax authority).
- **Dependency:** Required external.
- **Owner:** Tax authority.
- **Consumer:** GDT.
- **Purpose:** Submit a return, WHT report, Zakat return, or DMTT filing, and exchange the reference,
  assessment, and payment evidence.
- **Trigger:** Filing cycle.
- **Request:** `{"return_id": "uuid", "return_type": "CIT", "period": "2026", "total": "825750.00", "payload_ref": "string"}`
- **Response:** `{"status": "Accepted", "reference": "string", "assessed_total": "825750.00"}`
- **Success result:** The filing is accepted and the reference is stored.
- **Business errors:** GDT-E-012, GDT-E-020, GDT-E-029.
- **Idempotency:** The key is return ID and version; a replay returns the same reference.
- **Timing:** Before the filing due date.
- **Standalone stub:** A manual filing export and reference log.
- **Data ownership:** The authority owns the acceptance; GDT stores the evidence.
- **Conformance scenario:** An accepted CIT return stores the reference; a rejected return stores the
  reason and requires a new version.

### 7.4 Published Events

| Event | Trigger | Payload | Consumers |
|---|---|---|---|
| `evt.gdt.return.filed` | A return is accepted. | tenant, period, type, total, reference | GNL, audit |
| `evt.gdt.assessment.received` | An assessment is recorded. | tenant, period, type, amount, due date | GNL, provision |
| `evt.gdt.wht.certificate.issued` | A WHT certificate is issued. | tenant, payee, gross, rate, tax, certificate | ACP, ACR, audit |
| `evt.gdt.provision.calculated` | A provision is reviewed. | tenant, period, current, deferred, expense, ETR | GNL, reporting |
| `evt.gdt.rulepack.activated` | A direct-tax rule pack is activated. | jurisdiction, tax type, version, effective date | GNL, audit |

### 7.5 Consumed Events

| Event | Source | Reaction |
|---|---|---|
| `evt.gnl.period.closed` | GNL | Start the tax computation. |
| `evt.fas.depreciation.posted` | FAS | Refresh the tax-depreciation and temporary-difference inputs. |
| `evt.acp.invoice.posted` | ACP | Classify and apply WHT. |
| `evt.acr.invoice.posted` | ACR | Record customer withholding and certificates. |
| `evt.jur.pack.published` | JUR | Check whether a new direct-tax pack is available. |

### 7.6 General Ledger Posting Contract

**GDT posts no journal entries.** It owns no ledger account, posting template, or accounting period.
It computes the tax and instructs GNL through `EXT-GDT-GNL-02`; GNL posts the current tax expense,
deferred tax expense, and tax liability or asset. WHT is applied by ACP/ACR on their own transactions.
Assessments and payments are recorded by GDT and posted by GNL or the payment-owning module. If a
consumer asks GDT for a journal, the answer is always "not owned."

### 7.7 Standalone and Degraded Modes

| Missing peer | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| GNL | Manual trial-balance import and manual posting instruction. | Trial balance snapshot and tax computation. | Allowed for a single entity; posting is manual. |
| JUR | Manual rule pack. | Pack, source, and hash. | Allowed; pack is approved manually. |
| FAS/DEP | Manual tax-depreciation schedule. | Schedule and differences. | Allowed; provision is based on the manual schedule. |
| ACP/ACR | Manual WHT register and certificates. | WHT transactions and evidence. | Allowed; WHT is applied outside the transaction module. |
| MCR | Manual rate table. | Rate and translation evidence. | Allowed; foreign-currency amounts are converted manually. |

A degraded mode is visible on every result and evidence record.

### 7.8 Contract Test Scenarios

1. **UAE CIT:** profit AED 10,000,000, adjustments AED 50,000, exempt AED 500,000, threshold AED
   375,000, rate 9% → CIT AED 825,750.
2. **Saudi CIT/Zakat:** 60% Saudi / 40% foreign ownership allocates CIT and Zakat correctly.
3. **Qatar CIT:** taxable income QAR 10,000,000 at 10% → CIT QAR 1,000,000.
4. **Loss cap:** AED 1,000,000 loss, AED 1,200,000 taxable income, 50% cap → AED 600,000 used.
5. **WHT:** SAR 100,000 royalty at 5% → SAR 5,000; a treaty at 8% is capped at 5%.
6. **DMTT:** ETR 5%, minimum 15%, excess profit USD 1,000,000 → USD 100,000.
7. **Provision:** current AED 1,000,000 + deferred AED 9,000 → expense AED 1,009,000; ETR 10.09%.
8. **Assessment:** a filed return and a 900,000 payment against a 1,000,000 liability leaves a
   100,000 balance.


---

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| GDT-RPT-001 | CIT computation | Entity × period | Period, jurisdiction | Accounting profit, adjustments, exemptions, losses, taxable income, rate, tax | Reconciles the return to the ledger. |
| GDT-RPT-002 | Zakat computation | Entity × period | Period, ownership | Base method, base, rate, due, allocation | Reconciles the Zakat return. |
| GDT-RPT-003 | WHT register | Transaction | Period, entity, payee, type | Gross, residency, rate, tax, status | Reconciles withholding to ACP/ACR. |
| GDT-RPT-004 | WHT certificates | Certificate | Period, entity, payee | Certificate, gross, tax, status | Proves certificates issued. |
| GDT-RPT-005 | WHT remittance and reconciliation | Period × authority | Period, entity | Withheld, certified, remitted, reported, difference | Proves remittance and reconciliation. |
| GDT-RPT-006 | TP register and documentation | Group × period | Period, entity | Related parties, transactions, threshold, file status | Proves TP documentation readiness. |
| GDT-RPT-007 | DMTT computation | Group × jurisdiction × period | Period, group | Revenue, ETR, top-up rate, excess profit, top-up tax | Reconciles the DMTT filing. |
| GDT-RPT-008 | Tax provision | Entity × period | Period | Current, deferred, expense, ETR | Reconciles the financial statement tax expense. |
| GDT-RPT-009 | ETR reconciliation | Entity × period | Period | Statutory rate, reconciling items, ETR | Explains the effective tax rate. |
| GDT-RPT-010 | Tax calendar | Entity × tax type | Date range | Period, filing date, payment date, status, owner | Prevents missed filings and payments. |
| GDT-RPT-011 | Assessment and dispute register | Assessment | Period, entity, status | Type, amount, due date, stage, outcome | Tracks authority exposure. |
| GDT-RPT-012 | Tax payment and refund register | Payment | Period, entity, type | Amount, date, reference, status | Reconciles payments to returns. |
| GDT-RPT-013 | Loss carry-forward register | Loss | Entity, year | Origin, used, remaining, expiry, status | Supports the loss utilisation. |
| GDT-RPT-014 | Direct-tax evidence index | Evidence | Period, entity | Type, object, hash, retention | Supports audit and reconstruction. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and shows the period, jurisdiction, and rule pack.
2. A report total reconciles to the underlying computation or return; a mismatch is an error.
3. A historical report uses the rule pack and ownership effective on the period end.
4. A report with taxpayer identifiers applies the configured masking.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| CIT computation | Tax Accountant | Tax Counsel and Group Tax Director | Tax Accountant | Internal Auditor |
| Zakat computation | Tax Accountant | Tax Counsel | Tax Accountant | Internal Auditor |
| WHT determination | Tax Accountant | ACP Specialist / Tax Counsel | ACP Specialist | Internal Auditor |
| TP file | Tax Accountant | Tax Counsel and Group Tax Director | Tax Accountant | Internal Auditor |
| DMTT computation | Tax Accountant | Group Tax Director | Tax Accountant | Internal Auditor |
| Tax provision | Tax Accountant | Financial Controller | GNL posting | Internal Auditor |
| Return filing | Tax Accountant | Group Tax Director | Tax Accountant | Internal Auditor |
| Assessment/dispute | Tax Accountant | Tax Counsel | Tax Accountant | Internal Auditor |

No actor may prepare and approve the same return, provision, or TP file, or file a return they
approved alone.

### 9.2 Approval Matrix

| Item | Tax accountant | Tax counsel | Group tax director | Financial controller |
|---|---|---|---|---|
| CIT computation | Required | Required | Required | Advisory |
| Zakat computation | Required | Required | Required | Advisory |
| WHT rate/treaty | Required | Required | Advisory | Not required |
| TP file | Required | Required | Required | Not required |
| DMTT computation | Required | Required | Required | Advisory |
| Provision | Required | Advisory | Advisory | Required |
| Return filing | Required | Advisory | Required | Advisory |
| Assessment/dispute | Required | Required | Required | If payment |

### 9.3 Audit Trail

Every profile, period, computation, adjustment, loss, Zakat base, WHT transaction, certificate, TP
file, DMTT computation, provision, return, assessment, payment, rule-pack activation, simulation, and
reconstruction records the actor, role, timestamp, tenant, object, prior and new state, reason,
source, and evidence hash. The trail is append-only. Filed, accepted, posted, and paid records are
immutable; corrections create reversals or new versions.

### 9.4 Reconciliation and Period Controls

1. **CIT:** taxable income reconciles to the trial balance and adjustments; tax due reconciles to the
   return.
2. **Zakat:** base and allocation reconcile to the ownership profile and return.
3. **WHT:** ledger = certificates = return = remittance = authority statement, or an open case.
4. **Provision:** current tax reconciles to the reviewed computations; current plus deferred equals tax
   expense; ETR reconciles.
5. **Payments:** payments and refunds reconcile to the return or assessment.
6. **Period control:** a correction in a closed period is routed to the ledger owner; GDT records the
   exception and posts nothing.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Tax profile and ownership | Life of the entity plus the configured period | Yes | Supports CIT/Zakat allocation. |
| Computation, adjustments, losses | Configured period, not less than the statutory period | Yes | Includes the rule pack and evidence. |
| Zakat computation and return | Configured period | Yes | Includes the base method. |
| WHT transaction and certificate | Configured period | Yes | Includes treaty evidence. |
| TP file | Configured period | Yes | Includes the related-party register. |
| DMTT computation | Configured period | Yes | Includes the ETR and group data. |
| Provision and ETR reconciliation | Configured period | Yes | Includes the disclosure evidence. |
| Return, assessment, payment | Configured period | Yes | Includes authority references. |
| Rule pack and legal review | Life of the pack plus the configured period | Yes | Retained for reconstruction. |

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| GDT-CFG-001 | CIT rate | percentage | 9.00 | Country | Standard CIT rate. |
| GDT-CFG-002 | CIT threshold | money | AED 375,000.00 | Country | Taxable-income threshold. |
| GDT-CFG-003 | Zakat rate | percentage | 2.50 | Country | Zakat rate. |
| GDT-CFG-004 | Zakat base method | enum(EQUITY_AND_LIABILITIES/ADJUSTED_NET_INCOME/CONFIGURED) | EQUITY_AND_LIABILITIES | Country | Zakat base method. |
| GDT-CFG-005 | Loss utilisation cap | percentage | 50.00 | Country | Maximum taxable income offset. |
| GDT-CFG-006 | Loss expiry | duration (years) | null | Country | Loss carry-forward period. |
| GDT-CFG-007 | WHT dividend rate | percentage | 5.00 | Country | Domestic WHT rate. |
| GDT-CFG-008 | WHT interest rate | percentage | 5.00 | Country | Domestic WHT rate. |
| GDT-CFG-009 | WHT royalty rate | percentage | 15.00 | Country | Domestic WHT rate. |
| GDT-CFG-010 | WHT technical-services rate | percentage | 5.00 | Country | Domestic WHT rate. |
| GDT-CFG-011 | WHT related-party services rate | percentage | 20.00 | Country | Domestic WHT rate. |
| GDT-CFG-012 | TP documentation threshold | money | 0.00 | Country | Related-party revenue threshold. |
| GDT-CFG-013 | TP ratio threshold | percentage | 0.00 | Country | Related-party revenue ratio. |
| GDT-CFG-014 | DMTT minimum rate | percentage | 15.00 | Country | Pillar Two minimum rate. |
| GDT-CFG-015 | DMTT revenue threshold | money | EUR 750,000,000.00 | Country | Group scope threshold. |
| GDT-CFG-016 | Deferred-tax rate | percentage | 9.00 | Country | Rate for temporary differences. |
| GDT-CFG-017 | Advance-payment frequency | enum(MONTHLY/QUARTERLY/ANNUAL) | QUARTERLY | Country | Payment calendar. |
| GDT-CFG-018 | CIT filing due months | integer | 9 | Country | Months after period end. |
| GDT-CFG-019 | Zakat filing due days | integer | 120 | Country | Days after period end. |
| GDT-CFG-020 | WHT filing frequency | enum(MONTHLY/QUARTERLY/ANNUAL) | MONTHLY | Country | WHT cycle. |
| GDT-CFG-021 | Rounding mode | enum(HALF_UP/HALF_EVEN) | HALF_UP | Platform | Statutory rounding. |
| GDT-CFG-022 | Evidence retention period | duration (years) | 10 | Tenant | Minimum retention. |

Configuration changes are effective-dated, approved, and cited in every affected computation.

---

## 11. Edge Cases and Error Handling

1. **A UAE free-zone entity has qualifying and non-qualifying income.** The computation separates the
   income, applies the qualifying treatment, and records the evidence.
2. **A Saudi entity changes ownership mid-year.** The ownership effective on the period end (or the
   configured allocation date) determines the CIT/Zakat split; the change is evidenced.
3. **A loss expires while a return is being prepared.** The loss is excluded from the computation and
   the expiry is disclosed.
4. **A treaty rate is higher than the domestic rate.** The lower domestic rate applies.
5. **A WHT certificate is lost.** A replacement is issued, the prior certificate is voided, and both
   are retained.
6. **An assessment is received after the provision is posted.** The provision is updated in the next
   period and the assessment is linked to the original return.
7. **A DMTT safe harbour applies.** The computation records zero top-up tax and the safe-harbour
   evidence.
8. **A tax rate changes after the period end but before filing.** The period's rule pack applies unless
   the law is retroactive; a retroactive change requires a restatement.
9. **A credit exceeds the tax due.** The excess is carried forward or refunded per the rule pack.
10. **A related-party transaction is discovered late.** The register and TP file are updated and the
    disclosure is assessed.
11. **A return is filed with a known uncertain position.** The position is disclosed, provided for, or
    both, with the evidence.
12. **A payment is made in a different currency.** The payment is translated at the configured rate
    and the exchange difference is recorded.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. The UAE, Qatar, and Saudi tax rules are effective-dated configuration, not legal advice.
2. The group's ownership, residency, and related-party data are available and reliable.
3. The trial balance is closed and reconciled before the tax computation.
4. Tax counsel confirms the interpretation of rates, thresholds, treaties, Zakat, TP, and DMTT.
5. The authority portals and filing channels are external; GDT prepares and evidences the filing.
6. The other GCC states are `NOT_IMPLEMENTED` in this release and are added as country packs.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| GDT-OQ-001 | How is UAE free-zone qualifying income determined for each zone? | CIT base and incentives. | Confirm with the FTA and zone authority; configure per zone. |
| GDT-OQ-002 | What is the current Saudi loss utilisation cap and expiry? | Taxable income. | Confirm with ZATCA; keep the cap effective-dated. |
| GDT-OQ-003 | Which Zakat base method applies to each Saudi activity? | Zakat due. | Confirm with ZATCA; configure by activity. |
| GDT-OQ-004 | Does Qatar have a DMTT in force, and for which groups? | DMTT scope. | Confirm with the GTA; default to out of scope until confirmed. |
| GDT-OQ-005 | What are the TP documentation thresholds in each country? | Documentation cost. | Confirm with each authority; configure by jurisdiction. |
| GDT-OQ-006 | How should treaty relief be evidenced and retained? | WHT rate. | Require a certificate of residence and an approved relief reference. |
| GDT-OQ-007 | Do the UAE or Qatar operate a tax-group regime? | Group filing. | Confirm with the authorities; model as an optional group pack. |
| GDT-OQ-008 | What are the advance-payment rules and due dates? | Cash flow and penalties. | Confirm with each authority; configure the calendar. |
| GDT-OQ-009 | How should uncertain tax positions be measured and disclosed? | Provision and disclosure. | Apply the configured IFRIC 23 method; confirm with auditors. |
| GDT-OQ-010 | Which Pillar Two safe harbours apply in each jurisdiction? | DMTT top-up. | Confirm with the group tax advisor; configure by jurisdiction. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Corporate tax | UAE Ministry of Finance | https://mof.gov.ae/en/about-us/initiatives/corporate-tax/ | UAE CIT framework and rate | 2026-12-08 |
| S2 | Federal Tax Authority | UAE FTA | https://tax.gov.ae/en/ | UAE tax registration and filing | 2026-12-08 |
| S3 | Zakat, Tax and Customs Authority | ZATCA | https://zatca.gov.sa/en/ | Saudi CIT, Zakat, WHT, and filing | 2026-12-08 |
| S4 | General Tax Authority | Qatar GTA | https://gta.gov.qa/en/ | Qatar CIT and WHT | 2026-12-08 |
| S5 | UAE — Corporate — Taxes on corporate income | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/united-arab-emirates/corporate/taxes-on-corporate-income | UAE 9% rate, threshold, free zones | 2026-12-08 |
| S6 | Saudi Arabia — Corporate — Taxes on corporate income | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/saudi-arabia/corporate/taxes-on-corporate-income | Saudi 20% CIT and Zakat interaction | 2026-12-08 |
| S7 | Qatar — Corporate — Taxes on corporate income | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/qatar/corporate/taxes-on-corporate-income | Qatar 10% CIT | 2026-12-08 |
| S8 | Saudi Arabia — Corporate — Withholding taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/saudi-arabia/corporate/withholding-taxes | Saudi WHT rates | 2026-12-08 |
| S9 | Qatar — Corporate — Withholding taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/qatar/corporate/withholding-taxes | Qatar 5% WHT | 2026-12-08 |
| S10 | International Standards on Tax | OECD | https://www.oecd.org/tax/beps/ | Pillar Two and DMTT concepts | 2026-12-08 |
| S11 | IAS 12 Income Taxes | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-12-income-taxes/ | Current and deferred tax | 2026-12-08 |

### 13.2 Derivation Notes

1. **Country packs, not a single GCC tax.** UAE, Qatar, and Saudi rates, bases, thresholds, and
   returns differ; the module is a country-parameterized framework.
2. **CIT and Zakat are separate computations.** A Saudi entity may have both, allocated by ownership;
   they are not variants of one calculation.
3. **WHT is applied at the transaction.** ACP/ACR apply the rate; GDT supplies the determination,
   certificate, and return.
4. **TP and DMTT are evidence-heavy and calculation-light.** The module focuses on the register,
   scope, documentation, and computation, not on tax planning.
5. **The provision is an accounting output.** GNL posts it; GDT computes and evidences it.
6. **No vendor source code, repository, database schema, or internal design was used.** The model is
   derived from public authority guidance, public standards, and first-principles tax analysis.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| GDT-FR-001 | Register a tax profile | Must | 3.1 |
| GDT-FR-002 | Determine tax applicability | Must | 3.1 |
| GDT-FR-003 | Maintain tax periods and calendar | Must | 3.1 |
| GDT-FR-004 | Maintain an effective-dated direct-tax rule pack | Must | 3.1 |
| GDT-FR-005 | Determine accounting profit | Must | 3.2 |
| GDT-FR-006 | Record tax adjustments | Must | 3.2 |
| GDT-FR-007 | Apply exemptions and incentives | Must | 3.2 |
| GDT-FR-008 | Use tax losses | Must | 3.2 |
| GDT-FR-009 | Calculate CIT | Must | 3.2 |
| GDT-FR-010 | Calculate advance payments and credits | Must | 3.2 |
| GDT-FR-011 | Prepare a CIT return | Must | 3.2 |
| GDT-FR-012 | File and pay CIT | Must | 3.2 |
| GDT-FR-013 | Determine Zakat applicability | Must | 3.3 |
| GDT-FR-014 | Calculate the Zakat base | Must | 3.3 |
| GDT-FR-015 | Calculate Zakat | Must | 3.3 |
| GDT-FR-016 | File and pay Zakat | Must | 3.3 |
| GDT-FR-017 | Classify a WHT payment | Must | 3.4 |
| GDT-FR-018 | Determine the WHT rate and treaty relief | Must | 3.4 |
| GDT-FR-019 | Calculate and withhold WHT | Must | 3.4 |
| GDT-FR-020 | Issue a WHT certificate | Must | 3.4 |
| GDT-FR-021 | Remit and report WHT | Must | 3.4 |
| GDT-FR-022 | Reconcile WHT | Must | 3.4 |
| GDT-FR-023 | Maintain a related-party register | Must | 3.5 |
| GDT-FR-024 | Assess TP documentation | Must | 3.5 |
| GDT-FR-025 | Prepare a TP file | Must | 3.5 |
| GDT-FR-026 | Determine DMTT scope | Must | 3.5 |
| GDT-FR-027 | Calculate DMTT | Must | 3.5 |
| GDT-FR-028 | Calculate current tax provision | Must | 3.6 |
| GDT-FR-029 | Calculate deferred tax | Must | 3.6 |
| GDT-FR-030 | Reconcile the effective tax rate | Must | 3.6 |
| GDT-FR-031 | Prepare a tax return package | Must | 3.7 |
| GDT-FR-032 | Record an assessment | Must | 3.7 |
| GDT-FR-033 | Manage a tax dispute | Should | 3.7 |
| GDT-FR-034 | Record a tax payment or refund | Must | 3.7 |
| GDT-FR-035 | Produce tax reports | Must | 3.8 |
| GDT-FR-036 | Retain and reconstruct tax evidence | Must | 3.8 |
| GDT-FR-037 | Simulate a tax change | Should | 3.8 |
| GDT-FR-038 | Publish tax events | Should | 3.8 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **CIT** | Corporate income tax. |
| **Zakat** | The Saudi levy on the Zakat base, generally 2.5%. |
| **WHT** | Withholding tax. |
| **TP** | Transfer pricing. |
| **DMTT** | Domestic minimum top-up tax. |
| **ETR** | Effective tax rate. |
| **Taxable income** | Accounting profit adjusted for tax differences. |
| **Tax adjustment** | A permanent or temporary difference. |
| **Loss carry-forward** | A tax loss available for future periods. |
| **Tax provision** | Current plus deferred tax expense. |
| **Deferred tax** | Tax on temporary differences. |
| **Zakat base** | The base on which Zakat is calculated. |
| **Treaty relief** | A reduced WHT rate under a tax treaty. |
| **Tax period** | The fiscal period for a return. |
| **Uncertain tax position** | A position whose acceptance is uncertain. |
| **Degraded mode** | A visible manual mode used when a peer is absent. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create tax profiles, ownership profiles, periods, and calendars.
- [ ] Create the direct-tax rule-pack registry with rates, thresholds, treaties, Zakat, TP, DMTT, and
      provision parameters.
- [ ] Implement trial-balance ingestion, adjustments, exemptions, incentives, and losses.
- [ ] Implement CIT, Zakat, WHT, TP, DMTT, and provision calculations.
- [ ] Implement WHT certificates, remittance, and reconciliation.
- [ ] Implement returns, assessments, disputes, payments, and refunds.
- [ ] Implement the reports in §8 and the controls in §9.
- [ ] Implement the configuration parameters in §10 and the degraded modes in §7.7.
- [ ] Recompute the worked examples in §4 and §5.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All GDT tables use `NUMERIC` for money, rates, percentages, and
   quantities. No `money`, `real`, `double precision`, `float4`, or `float8` is used for a business
   numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Tax, Zakat, WHT, DMTT, and provision values use
   exact decimal arithmetic; binary floating point is not used. JSON payloads carry decimals as
   strings.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
4. **Immutability.** Filed, accepted, posted, and paid records are immutable; corrections create
   reversals or new versions.
5. **Dates.** Business dates are ISO 8601 Gregorian; tax periods use the fiscal calendar.
6. **Currency.** Each entity's functional currency is recorded; group reporting translates at the
   configured rate.
7. **Hashes.** Evidence and rule-pack content hashes use the configured digest method.
8. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, and the report reconciliation in §9.4.

---

