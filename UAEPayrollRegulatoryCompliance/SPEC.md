---
module_id: UPR
module_name: UAE Payroll Regulatory Compliance
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [PYR]
  optional: [HRS, CSB, GNL]
provides_to: [PYR, HRS, CSB, GNL]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# UAE Payroll Regulatory Compliance — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial specification: UAE employee classification, WPS obligations and files, EOSB, GPSSA, ILOE, Emiratisation, final settlement, effective-dated rule packs, controls and evidence. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the UAE Payroll Regulatory Compliance module
(module ID `UPR`). The module turns a committed UAE payroll into the statutory calculations, files,
filings, payments evidence, and audit records that a UAE private-sector employer must produce for the
Wage Protection System (WPS), end-of-service benefits (EOSB), the General Pension and Social Security
Authority (GPSSA), the Involuntary Loss of Employment scheme (ILOE), Emiratisation, and final
settlement.

UPR is a **calculation, evidence, and filing-preparation** module. It owns the UAE compliance rule
packs and the statutory artifacts derived from payroll: WPS obligations and payment files, EOSB
entitlements and accruals, GPSSA contribution schedules, ILOE premium schedules, Emiratisation
snapshots, and final settlement statements. It does **not** compute gross-to-net pay, does not execute
bank payments, and does **not** post journal entries. Payroll (module `PYR`) remains the system of
record for pay calculation and for every payroll liability posting; UPR supplies the amounts, files,
and evidence that PYR and the business use.

The specification is written for business stakeholders who confirm the rules, and for an independent
implementation team that must build, test, and accept the module using this document alone.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Wages are paid through WPS on time and in the required proportion | Every wage month has a WPS obligation, a due date, a paid-on-time ratio, and an evidence record; the 85% test is evaluated with no missing month. |
| WPS files are complete and reconcile to payroll and bank | File control totals equal the sum of file lines, the payroll net payable, and the accepted/submitted amount within the configured tolerance. |
| Statutory deadlines and escalations are visible before they become penalties | Day 2, 5, 11, 16, and 21 stages are dated from the due date, assigned, and evidenced. |
| EOSB is accrued during service and settled correctly at exit | Accrual roll-forward equals entitlement movement; settlement uses the last basic wage, the correct bands, pro-rata service, and the cap. |
| GPSSA, ILOE, and Emiratisation obligations are calculated from effective-dated rules | Every rate, threshold, cap, and deadline comes from an approved rule pack with a source reference and a review date. |
| Every authority interaction leaves reproducible evidence | Submission references, acknowledgements, payment references, rejections, and reconciliations are immutable and retrievable for the retention period. |
| The module works before its peers exist | A payroll extract stub, a manual classification register, a manual filing mode, and a file-export mode allow calculation and acceptance without PYR, HRS, CSB, or GNL. |

### 1.3 In Scope

1. **Employee and establishment classification.** Effective-dated UAE status: UAE national, GCC
   national, expatriate, domestic worker, stateless/other; mainland, free-zone, offshore, or financial
   free zone; full-time, part-time, temporary, flexible, mission, or domestic contract; skilled or
   unskilled job; establishment identifiers used by MoHRE, GPSSA, and ILOE.
2. **Statutory applicability.** Which of WPS, EOSB, GPSSA, ILOE, and Emiratisation apply to an employee
   or establishment on a given date, including exclusions and exemptions with evidence.
3. **Effective-dated UAE rule packs.** Versioned WPS, EOSB, GPSSA, ILOE, and Emiratisation parameters,
   with jurisdiction, effective dates, source references, legal-review status, approval, activation,
   supersession, and impact analysis.
4. **WPS obligations.** Wage month, due date, eligible population, payable wages, lawful deductions,
   exclusions, on-time and late amounts, the 85% test, obligation status, and history.
5. **WPS payment files.** File assembly, line content, validation, control totals, approval, release,
   versioning, supersession, rejection, and regeneration.
6. **WPS submission and reconciliation.** Submission evidence, accepted and rejected lines, bank
   settlement, partial payment, shortfall, remediation, and closure.
7. **WPS compliance lifecycle.** Day 2, 5, 11, 16, and 21 escalation stages, case management, authority
   correspondence, remediation evidence, and closure.
8. **EOSB.** Eligibility, scheme election, service length, basic-wage basis, 21/30-day bands, pro-rata,
   two-year cap, monthly accrual, remeasurement, termination settlement, permitted offsets, and the
   savings-scheme alternative.
9. **GPSSA and ADPF.** UAE/GCC national eligibility; federal GPSSA and Abu Dhabi Pension Fund (ADPF)
   authorities; legacy 20% and new-entrant 26% tracks; private and public sector splits; the
   government 2.5% private-sector subsidy below the configured salary threshold; pensionable salary
   caps; proration, retroactive adjustments, monthly filing, payment, reconciliation, and certificate
   evidence.
10. **ILOE.** Eligibility and exemptions, category A/B premium (AED 5 or AED 10 plus VAT), payer policy,
    enrollment, renewal, lapse, monthly premium, termination handling, and claim evidence.
11. **Emiratisation.** 50+ employee obligation, 2% annual and 1% semi-annual growth, 10% by 2026,
    skilled-job counting, 20–49 employee sector variant, contribution and fine calculation, Nafis
    evidence, and establishment category.
12. **Final settlement.** EOSB, leave payout, notice pay, other entitlements, permitted deductions,
    loans, statutory adjustments, net settlement, statement, and payment handoff.
13. **Reports, controls, configuration, and evidence.** WPS, EOSB, GPSSA, ILOE, Emiratisation, final
    settlement, rule-pack audit, exceptions, segregation of duties, approvals, audit trail,
    reconciliation, retention, and manual filing/export modes.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Gross-to-net payroll calculation, pay elements, tax withholding, payslips, payroll run lifecycle | Owned by the Payroll domain (module PYR). UPR consumes a committed payroll extract and returns statutory assessments. |
| Employee master data, contracts, job classification, leave entitlement, termination decision | Owned by HRS or PYR. UPR consumes a defined view and keeps an effective-dated local classification. |
| Bank payment execution, bank connectivity, statement import, bank reconciliation | Owned by Cash and Bank (module CSB). UPR prepares the WPS file and records submission and settlement evidence. |
| General ledger, chart of accounts, journals, periods, financial statements | Owned by General Ledger (module GNL). UPR posts nothing; PYR posts all payroll liabilities. |
| Legal advice, adjudication of entitlements, authority dispute decisions, court orders | External. UPR records rules, evidence, and authority correspondence; legal review is an approval step. |
| Technical file encoding, transmission protocols, portal APIs, database design, UI | Project-wide exclusion. The specification defines business fields, control totals, channels, and evidence, not the encoding. |
| GPSSA pension benefit computation, ILOE benefit payment, Nafis incentive payment | Owned by the respective authority. UPR calculates contributions/premiums and prepares claim or evidence packs. |
| Domestic-worker visa and residence administration | Owned by the employee-documents domain or HRS. UPR records the category and statutory applicability. |
| Free-zone-specific employment regulation content | UPR supports a `FREE_ZONE_SPECIFIC` applicability flag and a rule pack; the specific free-zone rule set is configured and legally reviewed, not asserted here. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| UAE Payroll Compliance Officer | Owns the UAE compliance calendar and rule packs; reviews classifications, WPS obligations, EOSB, GPSSA, ILOE, and Emiratisation results; prepares filings and evidence packs; does not release payments alone. |
| Payroll Manager | Accountable for payroll accuracy and statutory compliance; approves WPS files, final settlements above threshold, and rule-pack activation jointly with the legal reviewer. |
| WPS Officer | Prepares WPS files, resolves line validation, records submission evidence, and follows up bank or authority rejections. Cannot approve the same file. |
| Pension Administrator | Maintains GPSSA enrollment, contribution schedules, filings, payments, and reconciliation with GPSSA. |
| ILOE Administrator | Maintains ILOE enrollment, category, premium, payer policy, renewals, lapses, and claim evidence. |
| Emiratisation Officer | Maintains the Emiratisation snapshot, skilled-job counts, target gap, contribution projection, and Nafis evidence. |
| Finance and Treasury Controller | Confirms funding, approves high-value WPS releases, approves settlement payments, and signs off statutory reconciliation. |
| HRS Data Steward | Supplies and confirms nationality, contract, work permit, service, job-skill, and termination data; corrects classification exceptions. |
| Legal and Regulatory Reviewer | Confirms that a rule pack reflects the applicable law and effective dates; records legal-review evidence; may reject activation. |
| Internal Auditor | Inspects calculations, approvals, filings, reconciliations, evidence, and rule-pack history; performs independent recalculation samples. |
| External Authority (MoHRE, GPSSA, ILOE) | Receives filings, files, contributions, premiums, and correspondence; returns references, acceptances, rejections, assessments, and directions. |
| External Bank or Exchange House | Receives WPS payment instructions, executes transfers, returns acknowledgements, rejections, and settlement confirmations. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **WPS** | Wage Protection System: the UAE system through which private-sector wages are paid through approved banks, exchange houses, or financial institutions, and through which MoHRE monitors payment. |
| **Wage month** | The Gregorian calendar month for which wages are due. Under the 2026 WPS rule set, the wage month ends on its last day and payment is due on the first day of the following Gregorian month. |
| **Due date** | The date by which the WPS payable wage must reach employees' accounts. Under the 2026 baseline (Ministerial Resolution No. 340 of 2026, in force from 1 June 2026) it is the first day of the Gregorian month following the wage month; there is no grace period. |
| **WPS payable wage** | The amount due to an eligible employee for the wage month after lawful deductions and unpaid-absence adjustments, expressed in the payment currency and in AED equivalent for the compliance test. |
| **Paid on time** | Amount credited to an eligible employee's account on or before the due date. Partial credits count to the extent credited. |
| **85% test** | The WPS compliance test: at least 85% of total WPS payable wages for the wage month must be paid on time. Passing the test does not waive the unpaid balance. |
| **WPS exclusion** | An employee or employer category that the applicable rule pack removes from WPS compliance, subject to evidence; for example a wage complaint referred to the judiciary, an absconding report, unpaid leave with evidence, seafarers, or workers paid outside the UAE. |
| **Establishment** | The MoHRE-registered employing unit with its own establishment identifier, sector, and compliance profile. One legal entity may have several establishments. |
| **EOSB** | End-of-service benefit: the statutory gratuity for eligible expatriate private-sector employees under Article 51 of Federal Decree-Law No. 33 of 2021 (in force from February 2022), calculated on the last basic wage, with 21 days per year for the first five years, 30 days per year thereafter, pro-rata service, and a two-year cap. |
| **Basic wage** | The fixed monthly basic component stated in the employment contract, excluding housing, transport, other allowances, overtime, bonuses, commissions, and benefits in kind. |
| **Total wage** | Basic wage plus fixed contractual allowances and other contractual cash entitlements for the month, before deductions. |
| **Service** | Continuous employment from the service start date to the termination date, excluding unpaid absence and other periods the rule pack excludes. |
| **Savings Scheme** | The voluntary alternative EOSB system under which employer contributions for enrolled employees are invested in approved funds; prior statutory entitlement is preserved. |
| **GPSSA** | General Pension and Social Security Authority: the federal UAE pension and social security authority for UAE nationals and eligible GCC nationals in the emirates it covers, applying Federal Law No. 7 of 1999 and, for new entrants from 31 October 2023, Federal Decree-Law No. 57 of 2023. |
| **ADPF** | Abu Dhabi Pension Fund: the Abu Dhabi pension authority for UAE nationals employed in Abu Dhabi; it has its own contribution and pensionable-salary rules. |
| **Pension track** | The contribution regime that applies to an insured employee: `LEGACY_20` for employees registered before 31 October 2023 (20% of pensionable salary); `NEW_26` for new entrants on or after 31 October 2023 (26% of pensionable salary, 11% employee and 15% employer, with a government 2.5% private-sector subsidy below the configured salary threshold); or `GCC_CONFIGURED` for GCC extension cases with their own configured rates. |
| **Pensionable salary** | The wage base on which pension contributions are calculated, subject to the authority's inclusions, exclusions and monthly cap (federal private-sector baseline AED 70,000; ADPF baseline AED 100,000; both configurable and effective-dated). |
| **Contribution wage** | The pensionable salary actually used for a contribution month. In the GPSSA private sector it is fixed at the January salary for the year unless a retroactive change applies; in the public sector it is the actual monthly contribution salary. ADPF and GCC extension rules are configured separately. |
| **Contribution month** | The Gregorian month for which a GPSSA contribution is due. |
| **ILOE** | Involuntary Loss of Employment scheme under Federal Decree-Law No. 13 of 2022: unemployment insurance for eligible private-sector and federal employees, with the premiums and benefits defined by the scheme. |
| **ILOE category** | Category A for a basic wage at or below the configured threshold (AED 16,000 baseline) and Category B above it; the category selects the premium and benefit cap. |
| **Emiratisation** | The UAE policy and obligation to increase the employment of UAE nationals in the private sector during the 2022–2026 target cycle, measured in skilled jobs for establishments at or above the configured headcount threshold. |
| **Skilled job** | A job classified as skilled under the establishment's configured job-skill mapping, used for Emiratisation counting. The mapping is business data, not a UPR assumption. |
| **Nafis** | The Emirati Talent Competitiveness Council programme that supports Emirati employment; UPR produces evidence for Nafis-related reporting but does not administer Nafis benefits. |
| **Final settlement** | The statement and payment handoff of all amounts due at termination: EOSB, unpaid salary, leave payout, notice pay, other entitlements, permitted deductions, and net. |
| **Rule pack** | A versioned, effective-dated, approved set of UAE statutory parameters and applicability rules for a jurisdiction and period. |
| **Statutory assessment** | A UPR calculation result for an employee or establishment for a period: WPS payable, EOSB accrual, GPSSA contribution, ILOE premium, Emiratisation contribution, or final settlement component. |
| **Control total** | A business total used to prove completeness and agreement: record count, total basic, total allowances, total deductions, total net, total gross, and the file checksum. |
| **Evidence pack** | The immutable set of files, references, approvals, acknowledgements, and reconciliations that proves a statutory obligation was assessed, filed, paid, and closed. |
| **Lawful deduction** | A deduction permitted by the employment contract or applicable law, recorded with a type and evidence; it reduces the WPS payable wage. |
| **Manual filing mode** | A business mode in which UPR produces an export or printed pack that an authorized actor files or pays outside an integrated channel, then records the external reference and evidence. |

---
## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


UPR owns the following entities. The entity catalogue is the business record of what UPR may create,
change, approve, and retain. It does not imply a storage design.

| # | Entity | Kind | Business purpose |
|---|---|---|---|
| 1 | `UaeEmployeeProfile` | aggregate root | Effective-dated UAE classification and statutory applicability for one employee. |
| 2 | `UaeEstablishmentProfile` | aggregate root | MoHRE/GPSSA/ILOE establishment identity, sector, zone, and compliance category. |
| 3 | `UaeRulePack` | aggregate root | Approved, effective-dated UAE statutory parameters. |
| 4 | `WpsObligation` | aggregate root | One establishment's WPS obligation for one wage month. |
| 5 | `WpsPaymentFile` | aggregate root | A versioned WPS payment file with control totals and approvals. |
| 6 | `WpsFileLine` | entity | One employee payment line inside a WPS file. |
| 7 | `WpsSubmission` | entity | Evidence of a WPS file submission and its outcome. |
| 8 | `WpsComplianceEvent` | entity | A dated WPS escalation stage or compliance action. |
| 9 | `EosbEntitlement` | aggregate root | One employee's EOSB entitlement position at a calculation date. |
| 10 | `EosbAccrual` | entity | One period's EOSB accrual movement and handoff to PYR. |
| 11 | `EosbSettlement` | aggregate root | The EOSB component of a termination settlement. |
| 12 | `GpssaContribution` | entity | One employee's GPSSA contribution for one month. |
| 13 | `GpssaFiling` | aggregate root | One establishment's monthly GPSSA filing and payment evidence. |
| 14 | `IloeEnrollment` | aggregate root | One employee's ILOE policy, category, premium, and status. |
| 15 | `IloePremium` | entity | One month's ILOE premium and VAT for one enrollment. |
| 16 | `EmiratisationSnapshot` | aggregate root | A semi-annual establishment Emiratisation position. |
| 17 | `EmiratisationContribution` | entity | A monthly Emiratisation contribution or fine assessment. |
| 18 | `FinalSettlement` | aggregate root | The complete termination settlement statement and handoff. |
| 19 | `UaeBankCalendar` | reference entity | UAE weekend and holiday dates used for funding timing and evidence. |
| 20 | `WpsComplianceCase` | aggregate root | Owner, actions, correspondence, and closure evidence for a WPS shortfall or late payment. |

#### 2.1.1 UaeEmployeeProfile

```json
{
  "name": "UaeEmployeeProfile",
  "kind": "aggregate_root",
  "description": "The effective-dated UAE classification of one employee and the statutory schemes that apply on a date.",
  "identity": ["employee_profile_id", "effective_from"],
  "fields": [
    {"name": "employee_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true,
     "description": "Employee identifier owned by PYR."},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true},
    {"name": "nationality_category", "type": "enum(UAE_NATIONAL|GCC_NATIONAL|EXPATRIATE|DOMESTIC_WORKER|STATELESS|OTHER)", "required": true},
    {"name": "contract_type", "type": "enum(FULL_TIME|PART_TIME|TEMPORARY|FLEXIBLE|MISSION|DOMESTIC)", "required": true},
    {"name": "work_permit_type", "type": "string(40)", "required": false},
    {"name": "work_permit_expiry", "type": "date", "required": false},
    {"name": "service_start_date", "type": "date", "required": true},
    {"name": "service_end_date", "type": "date", "required": false},
    {"name": "job_skill_level", "type": "enum(SKILLED|UNSKILLED|NOT_CLASSIFIED)", "required": true},
    {"name": "pension_authority", "type": "enum(GPSSA|ADPF|GCC_EXTENSION|NONE)", "required": true},
    {"name": "pension_track", "type": "enum(LEGACY_20|NEW_26|GCC_CONFIGURED|NOT_APPLICABLE)", "required": true},
    {"name": "pension_sector", "type": "enum(PRIVATE|PUBLIC|NOT_APPLICABLE)", "required": true},
    {"name": "pension_registration_date", "type": "date", "required": false},
    {"name": "eosb_scheme", "type": "enum(STATUTORY|SAVINGS_SCHEME|PENSION|NOT_APPLICABLE)", "required": true},
    {"name": "wps_status", "type": "enum(ELIGIBLE|EXCLUDED|NOT_APPLICABLE)", "required": true},
    {"name": "wps_exclusion_reason", "type": "enum(WAGE_COMPLAINT_JUDICIARY|ABSCONDING_REPORT|RESTRICTED_FREEDOM|UNPAID_LEAVE|SEAFARER|PAID_OUTSIDE_UAE|MISSION_PERMIT_UP_TO_3_MONTHS|EMPLOYER_EXCLUDED|NONE)", "required": true},
    {"name": "iloe_status", "type": "enum(ELIGIBLE|EXEMPT|NOT_APPLICABLE)", "required": true},
    {"name": "iloe_exemption_reason", "type": "enum(INVESTOR_OWNER|DOMESTIC_WORKER|TEMPORARY_CONTRACT|JUVENILE_UNDER_18|PENSIONER_REHIRED|NONE)", "required": true},
    {"name": "basic_wage", "type": "money", "required": true},
    {"name": "total_fixed_wage", "type": "money", "required": true},
    {"name": "effective_from", "type": "date", "required": true, "immutable": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Ended|Cancelled)", "required": true},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "an employee has at most one Active profile on any date",
    "nationality_category in (UAE_NATIONAL, GCC_NATIONAL) implies eosb_scheme <> STATUTORY",
    "nationality_category = EXPATRIATE implies pension_authority = NONE and pension_track = NOT_APPLICABLE",
    "pension_authority = NONE implies pension_track = NOT_APPLICABLE and pension_sector = NOT_APPLICABLE",
    "pension_track = NEW_26 implies pension_registration_date is present",
    "pension_track = GCC_CONFIGURED implies pension_authority = GCC_EXTENSION",
    "pension_track = LEGACY_20 implies pension_registration_date is present",
    "wps_status = EXCLUDED implies wps_exclusion_reason <> NONE and evidence_refs is not empty",
    "iloe_status = EXEMPT implies iloe_exemption_reason <> NONE",
    "basic_wage.amount <= total_fixed_wage.amount and both use the legal entity's functional currency"
  ],
  "lifecycle": "UPR-SM-001"
}
```

#### 2.1.2 UaeEstablishmentProfile

```json
{
  "name": "UaeEstablishmentProfile",
  "kind": "aggregate_root",
  "description": "The employing establishment's regulatory identity and applicability profile.",
  "identity": ["establishment_profile_id", "effective_from"],
  "fields": [
    {"name": "establishment_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "mohre_establishment_id", "type": "string(20)", "required": true, "immutable": true},
    {"name": "establishment_name", "type": "string(200)", "required": true},
    {"name": "sector_code", "type": "string(10)", "required": true,
     "description": "Business sector code used for WPS escalation tiers and Emiratisation sector coverage."},
    {"name": "emirate_code", "type": "enum(ABU_DHABI|DUBAI|SHARJAH|AJMAN|UMM_AL_QUWAIN|RAS_AL_KHAIMAH|FUJAIRAH)", "required": true},
    {"name": "employer_sector", "type": "enum(PRIVATE|PUBLIC|MIXED|NOT_APPLICABLE)", "required": true},
    {"name": "pension_authority_default", "type": "enum(GPSSA|ADPF|NOT_APPLICABLE)", "required": true,
     "description": "Default pension authority for UAE national employees of this establishment."},
    {"name": "zone_type", "type": "enum(MAINLAND|FREE_ZONE|OFFSHORE|FINANCIAL_FREE_ZONE)", "required": true},
    {"name": "labour_law_applicability", "type": "enum(UAE_FEDERAL|FREE_ZONE_SPECIFIC|EXEMPT)", "required": true},
    {"name": "wps_applicability", "type": "enum(APPLICABLE|EXCLUDED|NOT_REGISTERED)", "required": true},
    {"name": "wps_exclusion_reason", "type": "enum(UAE_NATIONAL_FISHING_BOAT_OWNER|UAE_NATIONAL_PUBLIC_TAXI_OWNER|BANK_OR_FINANCIAL_INSTITUTION|HOUSE_OF_WORSHIP|NONE)", "required": true},
    {"name": "emiratisation_category", "type": "enum(GROWTH_50_PLUS|SELECTED_SECTORS_20_49|NOT_COVERED)", "required": true},
    {"name": "employee_count_band", "type": "enum(UNDER_20|20_TO_49|50_TO_99|100_TO_499|500_PLUS)", "required": true},
    {"name": "payer_bank_account_id", "type": "uuid", "required": false,
     "description": "Bank account owned by CSB and used as the WPS payer account."},
    {"name": "default_pay_currency", "type": "string(3)", "required": true},
    {"name": "effective_from", "type": "date", "required": true, "immutable": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Closed|Cancelled)", "required": true},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true}
  ],
  "invariants": [
    "mohre_establishment_id is unique among active profiles",
    "wps_applicability = EXCLUDED implies wps_exclusion_reason <> NONE",
    "emiratisation_category = GROWTH_50_PLUS implies employee_count_band in (50_TO_99, 100_TO_499, 500_PLUS)",
    "emiratisation_category = SELECTED_SECTORS_20_49 implies employee_count_band = 20_TO_49",
    "pension_authority_default = ADPF implies emirate_code = ABU_DHABI",
    "zone_type <> MAINLAND implies labour_law_applicability <> UAE_FEDERAL unless a legal-review reference is recorded"
  ],
  "lifecycle": "UPR-SM-001"
}
```

#### 2.1.3 UaeRulePack

```json
{
  "name": "UaeRulePack",
  "kind": "aggregate_root",
  "description": "A versioned, effective-dated, legally reviewed set of UAE statutory parameters and applicability rules. Each version has its own rule_pack_id.",
  "identity": ["rule_pack_id"],
  "fields": [
    {"name": "rule_pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version", "type": "string(16)", "required": true, "immutable": true},
    {"name": "jurisdiction", "type": "string(2)", "required": true, "immutable": true,
     "description": "ISO 3166-1 alpha-2; this specification uses AE."},
    {"name": "effective_from", "type": "date", "required": true, "immutable": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|InReview|Approved|Active|Superseded|Retired)", "required": true},
    {"name": "wps_parameters", "type": "object", "required": true,
     "description": "Due-date rule, 85% threshold, exclusions, escalation offsets, control-total tolerance, approval threshold."},
    {"name": "eosb_parameters", "type": "object", "required": true,
     "description": "Qualifying service, band days, cap months and basis, daily-wage denominator, permitted offsets, savings-scheme enablement."},
    {"name": "gpssa_parameters", "type": "object", "required": true,
     "description": "GPSSA/ADPF authority, legacy 20% and new-entrant 26% tracks, private/public splits, government subsidy threshold, pensionable-salary caps, contribution-wage basis, proration method, filing deadline."},
    {"name": "iloe_parameters", "type": "object", "required": true,
     "description": "Salary threshold, category premiums, VAT rate, benefit limits, payer policy, exemptions."},
    {"name": "emiratisation_parameters", "type": "object", "required": true,
     "description": "Headcount threshold, annual and semi-annual growth, target table, contribution rates, sector list."},
    {"name": "source_refs", "type": "array(string(200))", "required": true,
     "description": "Official source identifiers and URLs supporting each parameter group."},
    {"name": "legal_review_ref", "type": "string(80)", "required": true},
    {"name": "review_date", "type": "date", "required": true},
    {"name": "checksum", "type": "string(64)", "required": true,
     "description": "Business integrity value over the parameter content; any change requires a new version."},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "activated_at", "type": "datetime", "required": false},
    {"name": "supersedes_rule_pack_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "effective_from < effective_to when effective_to is present",
    "two Active packs for the same jurisdiction never overlap in effective dates",
    "status = Active implies legal_review_ref is not empty and approved_at is present",
    "every parameter group has at least one source_ref",
    "checksum changes whenever a parameter value changes",
    "status = Superseded implies EXISTS a pack whose supersedes_rule_pack_id = this rule_pack_id"
  ],
  "lifecycle": "UPR-SM-009"
}
```

#### 2.1.4 WpsObligation

```json
{
  "name": "WpsObligation",
  "kind": "aggregate_root",
  "description": "One establishment's WPS obligation for one wage month, including the 85% test and compliance status.",
  "identity": ["obligation_id"],
  "fields": [
    {"name": "obligation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true, "immutable": true},
    {"name": "wage_month", "type": "string(7)", "required": true, "immutable": true,
     "description": "Gregorian month in YYYY-MM form."},
    {"name": "period_start", "type": "date", "required": true, "immutable": true},
    {"name": "period_end", "type": "date", "required": true, "immutable": true},
    {"name": "due_date", "type": "date", "required": true, "immutable": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "eligible_employee_count", "type": "int", "required": true},
    {"name": "excluded_employee_count", "type": "int", "required": true},
    {"name": "total_wages_due", "type": "money", "required": true},
    {"name": "paid_on_time", "type": "money", "required": true},
    {"name": "paid_late", "type": "money", "required": true},
    {"name": "compliance_ratio", "type": "decimal(9,6)", "required": false},
    {"name": "threshold", "type": "decimal(5,4)", "required": true},
    {"name": "status", "type": "enum(Pending|OnTimeFull|OnTimePartial|Shortfall|Late|Remedied|Excused|Closed)", "required": true},
    {"name": "rule_pack_id", "type": "ref(UaeRulePack)", "required": true},
    {"name": "payroll_run_id", "type": "uuid", "required": true},
    {"name": "assessed_at", "type": "datetime", "required": true},
    {"name": "closed_at", "type": "datetime", "required": false},
    {"name": "notes", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "period_start is the first day and period_end the last day of wage_month",
    "due_date = first day of the Gregorian month following wage_month",
    "paid_on_time.amount <= total_wages_due.amount",
    "compliance_ratio = paid_on_time.amount / total_wages_due.amount when total_wages_due.amount > 0",
    "status = OnTimeFull implies compliance_ratio = 1",
    "status = OnTimePartial implies 0.85 <= compliance_ratio < 1",
    "status = Shortfall implies compliance_ratio < 0.85 and paid_on_time < total_wages_due",
    "one obligation exists per establishment and wage_month"
  ],
  "lifecycle": "UPR-SM-002"
}
```

#### 2.1.5 WpsPaymentFile

```json
{
  "name": "WpsPaymentFile",
  "kind": "aggregate_root",
  "description": "A versioned WPS payment file for one obligation, with control totals, approvals, and submission status.",
  "identity": ["wps_file_id"],
  "fields": [
    {"name": "wps_file_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "obligation_id", "type": "ref(WpsObligation)", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true, "immutable": true},
    {"name": "file_version", "type": "int", "required": true, "immutable": true},
    {"name": "file_reference", "type": "string(40)", "required": true, "immutable": true},
    {"name": "payer_bank_account_id", "type": "uuid", "required": true},
    {"name": "wage_month", "type": "string(7)", "required": true, "immutable": true},
    {"name": "due_date", "type": "date", "required": true, "immutable": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "line_count", "type": "int", "required": true},
    {"name": "total_basic", "type": "money", "required": true},
    {"name": "total_allowances", "type": "money", "required": true},
    {"name": "total_deductions", "type": "money", "required": true},
    {"name": "total_net", "type": "money", "required": true},
    {"name": "total_gross", "type": "money", "required": true},
    {"name": "control_checksum", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(Draft|Validated|Approved|Released|Submitted|Accepted|Rejected|Superseded|Reconciled|Closed)", "required": true},
    {"name": "prepared_by", "type": "uuid", "required": true},
    {"name": "prepared_at", "type": "datetime", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "released_by", "type": "uuid", "required": false},
    {"name": "released_at", "type": "datetime", "required": false},
    {"name": "supersedes_file_id", "type": "uuid", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "line_count = COUNT(WpsFileLine where wps_file_id = this file)",
    "total_net.amount = SUM(lines.net_wage.amount)",
    "total_basic.amount + total_allowances.amount - total_deductions.amount = total_net.amount",
    "total_gross.amount = total_basic.amount + total_allowances.amount",
    "prepared_by, approved_by and released_by are three different actors",
    "status in (Released, Submitted, Accepted, Rejected, Reconciled, Closed) implies approved_at is present",
    "status in (Submitted, Accepted, Rejected, Reconciled, Closed) implies the file content is immutable",
    "at most one non-superseded file exists for an obligation"
  ],
  "lifecycle": "UPR-SM-003"
}
```

#### 2.1.6 WpsFileLine

```json
{
  "name": "WpsFileLine",
  "kind": "entity",
  "description": "One employee's payment line within a WPS file.",
  "identity": ["wps_file_line_id"],
  "fields": [
    {"name": "wps_file_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "wps_file_id", "type": "ref(WpsPaymentFile)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_name", "type": "string(200)", "required": true},
    {"name": "identity_type", "type": "enum(EMIRATES_ID|PASSPORT|RESIDENCE)", "required": true},
    {"name": "identity_number_masked", "type": "string(40)", "required": true},
    {"name": "bank_name", "type": "string(120)", "required": true},
    {"name": "iban_masked", "type": "string(34)", "required": true},
    {"name": "basic_wage", "type": "money", "required": true},
    {"name": "allowances", "type": "money", "required": true},
    {"name": "deductions", "type": "money", "required": true, "description": "Lawful deductions plus the unpaid-absence adjustment; itemised in the payroll extract."},
    {"name": "net_wage", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "payment_date", "type": "date", "required": true},
    {"name": "transfer_reference", "type": "string(40)", "required": false},
    {"name": "exclusion_code", "type": "enum(NONE|WAGE_COMPLAINT_JUDICIARY|ABSCONDING_REPORT|RESTRICTED_FREEDOM|UNPAID_LEAVE|SEAFARER|PAID_OUTSIDE_UAE|MISSION_PERMIT_UP_TO_3_MONTHS)", "required": true},
    {"name": "validation_status", "type": "enum(Valid|Warning|Invalid)", "required": true},
    {"name": "validation_messages", "type": "array(string(300))", "required": true}
  ],
  "invariants": [
    "net_wage.amount = basic_wage.amount + allowances.amount - deductions.amount",
    "validation_status = Invalid implies the line cannot be released",
    "exclusion_code = NONE implies iban_masked is not empty and net_wage.amount > 0",
    "all money fields on a line share the same currency"
  ],
  "lifecycle": "Part of UPR-SM-003"
}
```

#### 2.1.7 WpsSubmission

```json
{
  "name": "WpsSubmission",
  "kind": "entity",
  "description": "Immutable evidence that a WPS file was submitted through a channel and what the channel returned.",
  "identity": ["submission_id"],
  "fields": [
    {"name": "submission_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "wps_file_id", "type": "ref(WpsPaymentFile)", "required": true, "immutable": true},
    {"name": "channel", "type": "enum(BANK|EXCHANGE_HOUSE|MOHRE_PORTAL|CB_PLATFORM|MANUAL_UPLOAD)", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "submitted_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "authority_reference", "type": "string(60)", "required": false},
    {"name": "accepted_line_count", "type": "int", "required": true},
    {"name": "rejected_line_count", "type": "int", "required": true},
    {"name": "accepted_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Recorded|Accepted|PartiallyAccepted|Rejected|Reconciled)", "required": true},
    {"name": "rejection_details", "type": "array(object)", "required": true},
    {"name": "evidence_attachment_ids", "type": "array(uuid)", "required": true}
  ],
  "invariants": [
    "accepted_line_count + rejected_line_count = the file's line_count",
    "accepted_amount.amount <= the file's total_net.amount",
    "status = Accepted implies rejected_line_count = 0",
    "status = Rejected implies accepted_line_count = 0",
    "a submission is never edited after it is recorded"
  ],
  "lifecycle": "Recorded at creation; Accepted, PartiallyAccepted, Rejected and Reconciled are evidence states"
}
```

#### 2.1.8 WpsComplianceEvent

```json
{
  "name": "WpsComplianceEvent",
  "kind": "entity",
  "description": "A dated WPS escalation stage or compliance action for an obligation.",
  "identity": ["compliance_event_id"],
  "fields": [
    {"name": "compliance_event_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "obligation_id", "type": "ref(WpsObligation)", "required": true, "immutable": true},
    {"name": "stage", "type": "enum(DAY_2_ALERT|DAY_5_PERMIT_SUSPENSION|DAY_11_FINE_RECLASSIFICATION|DAY_16_DISPUTE_AND_SUSPENSION|DAY_21_EXECUTIVE_INSTRUMENT|MANUAL_ACTION)", "required": true},
    {"name": "stage_date", "type": "date", "required": true, "immutable": true},
    {"name": "trigger_condition", "type": "string(300)", "required": true},
    {"name": "action_required", "type": "string(300)", "required": true},
    {"name": "status", "type": "enum(Open|Acknowledged|Remediated|Escalated|Closed)", "required": true},
    {"name": "case_id", "type": "ref(WpsComplianceCase)", "required": false},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "stage_date = obligation.due_date + configured offset for the stage",
    "at most one event exists per obligation and stage",
    "stage events are created in ascending date order",
    "status = Closed implies closed_at is present and evidence_refs is not empty"
  ],
  "lifecycle": "Open -> Acknowledged -> Remediated or Escalated -> Closed"
}
```

---
#### 2.1.9 EosbEntitlement

```json
{
  "name": "EosbEntitlement",
  "kind": "aggregate_root",
  "description": "One employee's EOSB scheme and entitlement position at a calculation date.",
  "identity": ["entitlement_id"],
  "fields": [
    {"name": "entitlement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true},
    {"name": "scheme", "type": "enum(STATUTORY|SAVINGS_SCHEME|PENSION|NOT_APPLICABLE)", "required": true},
    {"name": "reason_code", "type": "enum(QUALIFYING_SERVICE_MET|LESS_THAN_ONE_YEAR|PENSION_SCHEME|SAVINGS_SCHEME_ELECTED|NOT_PRIVATE_SECTOR|OTHER)", "required": true},
    {"name": "service_start_date", "type": "date", "required": true},
    {"name": "service_end_date", "type": "date", "required": false},
    {"name": "qualifying_service_months", "type": "int", "required": true},
    {"name": "last_basic_wage", "type": "money", "required": true},
    {"name": "last_total_wage", "type": "money", "required": true},
    {"name": "accrued_days", "type": "decimal(12,6)", "required": true},
    {"name": "accrued_amount", "type": "money", "required": true},
    {"name": "cap_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Provisional|Confirmed|Settled|TransferredToSavings|Forfeited|Cancelled)", "required": true},
    {"name": "rule_pack_id", "type": "ref(UaeRulePack)", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": true},
    {"name": "savings_scheme_election_date", "type": "date", "required": false},
    {"name": "pre_election_entitlement_amount", "type": "money", "required": false},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true}
  ],
  "invariants": [
    "scheme = STATUTORY implies the employee is an expatriate with at least the configured qualifying service",
    "scheme = PENSION implies the employee is a UAE or GCC national covered by GPSSA",
    "accrued_days = 21 x min(service_years, 5) + 30 x max(service_years - 5, 0) plus pro-rata for the partial year",
    "accrued_amount.amount = accrued_days x (last_basic_wage.amount x 12 / configured denominator)",
    "accrued_amount.amount <= cap_amount.amount",
    "scheme = SAVINGS_SCHEME implies savings_scheme_election_date is present and pre_election_entitlement_amount is present",
    "status = Settled implies a linked EosbSettlement exists and no other Settled entitlement exists for the same service period"
  ],
  "lifecycle": "UPR-SM-004"
}
```

#### 2.1.10 EosbAccrual

```json
{
  "name": "EosbAccrual",
  "kind": "entity",
  "description": "One period's EOSB accrual movement for one employee and its handoff to PYR.",
  "identity": ["accrual_id"],
  "fields": [
    {"name": "accrual_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entitlement_id", "type": "ref(EosbEntitlement)", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "opening_balance", "type": "money", "required": true},
    {"name": "accrual_amount", "type": "money", "required": true},
    {"name": "settlements_amount", "type": "money", "required": true},
    {"name": "closing_balance", "type": "money", "required": true},
    {"name": "payroll_run_id", "type": "uuid", "required": true},
    {"name": "handoff_status", "type": "enum(Calculated|HandedOff|Accepted|Rejected|Reversed)", "required": true},
    {"name": "rule_pack_id", "type": "ref(UaeRulePack)", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": true},
    {"name": "handoff_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "opening_balance.amount + accrual_amount.amount - settlements_amount.amount = closing_balance.amount",
    "one accrual exists per employee and payroll period",
    "closing_balance.amount >= 0",
    "handoff_status = Accepted implies handoff_at is present",
    "period_start and period_end match the payroll run period"
  ],
  "lifecycle": "Calculated -> HandedOff -> Accepted or Rejected; Accepted -> Reversed"
}
```

#### 2.1.11 EosbSettlement

```json
{
  "name": "EosbSettlement",
  "kind": "aggregate_root",
  "description": "The EOSB component of a termination settlement, including service, wage basis, cap, and permitted offsets.",
  "identity": ["eosb_settlement_id"],
  "fields": [
    {"name": "eosb_settlement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entitlement_id", "type": "ref(EosbEntitlement)", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true},
    {"name": "termination_date", "type": "date", "required": true},
    {"name": "termination_reason", "type": "enum(RESIGNATION|EMPLOYER_TERMINATION|MUTUAL_AGREEMENT|CONTRACT_END|DISMISSAL_FOR_CAUSE|DEATH|OTHER)", "required": true},
    {"name": "service_years", "type": "decimal(9,4)", "required": true},
    {"name": "eosb_days", "type": "decimal(12,6)", "required": true},
    {"name": "basic_wage_used", "type": "money", "required": true},
    {"name": "gross_eosb", "type": "money", "required": true},
    {"name": "cap_amount", "type": "money", "required": true},
    {"name": "eosb_payable", "type": "money", "required": true},
    {"name": "permitted_offsets", "type": "money", "required": true},
    {"name": "net_eosb", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Reviewed|Approved|Paid|Closed|Reversed)", "required": true},
    {"name": "rule_pack_id", "type": "ref(UaeRulePack)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true}
  ],
  "invariants": [
    "gross_eosb.amount = eosb_days x (basic_wage_used.amount x 12 / configured denominator)",
    "eosb_payable.amount = MIN(gross_eosb.amount, cap_amount.amount)",
    "net_eosb.amount = eosb_payable.amount - permitted_offsets.amount",
    "net_eosb.amount >= 0",
    "every offset has a legal basis and evidence reference",
    "status = Approved implies approved_by is present and is not the calculator",
    "a settled entitlement is never settled again"
  ],
  "lifecycle": "Draft -> Calculated -> Reviewed -> Approved -> Paid -> Closed; any pre-Paid state -> Reversed"
}
```

#### 2.1.12 GpssaContribution

```json
{
  "name": "GpssaContribution",
  "kind": "entity",
  "description": "One employee's pension contribution for one contribution month under the applicable authority and track, with the employee, employer and government split.",
  "identity": ["gpssa_contribution_id"],
  "fields": [
    {"name": "gpssa_contribution_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true, "immutable": true},
    {"name": "contribution_month", "type": "string(7)", "required": true, "immutable": true},
    {"name": "authority", "type": "enum(GPSSA|ADPF|GCC_EXTENSION)", "required": true},
    {"name": "track", "type": "enum(LEGACY_20|NEW_26|GCC_CONFIGURED)", "required": true},
    {"name": "sector", "type": "enum(PRIVATE|PUBLIC)", "required": true},
    {"name": "pensionable_wage", "type": "money", "required": true},
    {"name": "cap_applied", "type": "money", "required": true},
    {"name": "wage_basis", "type": "enum(JANUARY_SALARY|JOINING_SALARY|ACTUAL_MONTHLY|RETROACTIVE_ADJUSTMENT)", "required": true},
    {"name": "days_contributed", "type": "int", "required": true},
    {"name": "proration_factor", "type": "decimal(9,6)", "required": true},
    {"name": "employee_rate", "type": "rate", "required": true, "description": "Applied to pensionable wage; 0.05 legacy or 0.11 new track."},
    {"name": "employer_rate", "type": "rate", "required": true, "description": "Employer cash share; 0.125 new private below the subsidy threshold after the government 2.5% share."},
    {"name": "government_rate", "type": "rate", "required": true, "description": "Government share or subsidy; 0.025 new private below the subsidy threshold, otherwise 0."},
    {"name": "employee_amount", "type": "money", "required": true},
    {"name": "employer_amount", "type": "money", "required": true},
    {"name": "government_amount", "type": "money", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Assessed|IncludedInFiling|Filed|Paid|Reconciled|Adjusted|Cancelled)", "required": true},
    {"name": "gpssa_filing_id", "type": "ref(GpssaFiling)", "required": false},
    {"name": "rule_pack_id", "type": "ref(UaeRulePack)", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "total_amount.amount = employee_amount.amount + employer_amount.amount + government_amount.amount",
    "employee_amount.amount = ROUND(pensionable_wage.amount x employee_rate x proration_factor, 2)",
    "employer_amount.amount = ROUND(pensionable_wage.amount x employer_rate x proration_factor, 2)",
    "government_amount.amount = ROUND(pensionable_wage.amount x government_rate x proration_factor, 2)",
    "pensionable_wage.amount <= cap_applied.amount",
    "track = LEGACY_20 implies employee_rate + employer_rate + government_rate = 0.20",
    "track = LEGACY_20 and sector = PRIVATE implies employee_rate = 0.05 and employer_rate + government_rate = 0.15",
    "track = LEGACY_20 and sector = PUBLIC implies employee_rate = 0.05 and employer_rate = 0.15 and government_rate = 0",
    "track = NEW_26 implies employee_rate + employer_rate + government_rate = 0.26",
    "track = GCC_CONFIGURED implies employee_rate + employer_rate + government_rate = rule_pack.gpssa_parameters.gcc_extension.total_rate",
    "track = NEW_26 and sector = PRIVATE and pensionable_wage.amount < government subsidy threshold implies employee_rate = 0.11 and employer_rate + government_rate = 0.15 and government_rate > 0",
    "track = NEW_26 and (sector = PUBLIC or pensionable_wage.amount >= government subsidy threshold) implies employee_rate = 0.11 and government_rate = 0 and employer_rate = 0.15",
    "track = NEW_26 and sector = PUBLIC implies employer_rate = 0.15 and government_rate = 0",
    "0 < proration_factor <= 1",
    "status IN (IncludedInFiling, Filed, Paid, Reconciled) implies gpssa_filing_id is present",
    "one contribution exists per employee, month and authority"
  ],
  "lifecycle": "Assessed -> IncludedInFiling -> Filed -> Paid -> Reconciled; any state before Paid -> Adjusted or Cancelled"
}
```

#### 2.1.13 GpssaFiling

```json
{
  "name": "GpssaFiling",
  "kind": "aggregate_root",
  "description": "One establishment's monthly GPSSA contribution filing and payment evidence.",
  "identity": ["gpssa_filing_id"],
  "fields": [
    {"name": "gpssa_filing_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true, "immutable": true},
    {"name": "authority", "type": "enum(GPSSA|ADPF|GCC_EXTENSION)", "required": true, "immutable": true},
    {"name": "contribution_month", "type": "string(7)", "required": true, "immutable": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "contribution_count", "type": "int", "required": true},
    {"name": "total_wage", "type": "money", "required": true},
    {"name": "total_employee", "type": "money", "required": true},
    {"name": "total_employer", "type": "money", "required": true},
    {"name": "total_government", "type": "money", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Validated|Approved|Filed|Accepted|Rejected|Paid|Reconciled|Closed)", "required": true},
    {"name": "authority_reference", "type": "string(60)", "required": false},
    {"name": "payment_reference", "type": "string(60)", "required": false},
    {"name": "filed_at", "type": "datetime", "required": false},
    {"name": "paid_at", "type": "datetime", "required": false},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true}
  ],
  "invariants": [
    "contribution_count = COUNT(GpssaContribution where filing_id = this filing)",
    "total_amount.amount = total_employee.amount + total_employer.amount + total_government.amount",
    "totals equal the sum of the linked contributions",
    "status = Filed implies authority_reference is present",
    "status = Paid implies payment_reference is present",
    "one filing exists per establishment, authority and contribution month"
  ],
  "lifecycle": "UPR-SM-005"
}
```

#### 2.1.14 IloeEnrollment

```json
{
  "name": "IloeEnrollment",
  "kind": "aggregate_root",
  "description": "One employee's ILOE policy, category, premium basis, payer, and status.",
  "identity": ["iloe_enrollment_id"],
  "fields": [
    {"name": "iloe_enrollment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true},
    {"name": "policy_number", "type": "string(40)", "required": false},
    {"name": "category", "type": "enum(A|B)", "required": true},
    {"name": "basic_wage_at_enrollment", "type": "money", "required": true},
    {"name": "base_premium", "type": "money", "required": true, "description": "Base premium for the policy period, before VAT."},
    {"name": "vat_amount", "type": "money", "required": true, "description": "VAT for the policy period."},
    {"name": "total_premium", "type": "money", "required": true, "description": "Total premium for the policy period, including VAT."},
    {"name": "payer", "type": "enum(EMPLOYEE|EMPLOYER|SHARED)", "required": true},
    {"name": "policy_start_date", "type": "date", "required": true},
    {"name": "policy_end_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Pending|Active|Lapsed|Cancelled|Exempt)", "required": true},
    {"name": "exemption_reason", "type": "enum(INVESTOR_OWNER|DOMESTIC_WORKER|TEMPORARY_CONTRACT|JUVENILE_UNDER_18|PENSIONER_REHIRED|NONE)", "required": true},
    {"name": "rule_pack_id", "type": "ref(UaeRulePack)", "required": true},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true}
  ],
  "invariants": [
    "category = A implies basic_wage_at_enrollment.amount <= configured salary threshold",
    "category = B implies basic_wage_at_enrollment.amount > configured salary threshold",
    "total_premium.amount = base_premium.amount + vat_amount.amount",
    "status = Active implies policy_number is present and policy_end_date > policy_start_date",
    "status = Exempt implies exemption_reason <> NONE and base_premium.amount = 0",
    "one Active enrollment exists per employee"
  ],
  "lifecycle": "UPR-SM-006"
}
```

#### 2.1.15 IloePremium

```json
{
  "name": "IloePremium",
  "kind": "entity",
  "description": "One month's ILOE premium and VAT for one enrollment.",
  "identity": ["iloe_premium_id"],
  "fields": [
    {"name": "iloe_premium_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "iloe_enrollment_id", "type": "ref(IloeEnrollment)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "premium_month", "type": "string(7)", "required": true, "immutable": true},
    {"name": "category", "type": "enum(A|B)", "required": true},
    {"name": "base_premium", "type": "money", "required": true},
    {"name": "vat_amount", "type": "money", "required": true},
    {"name": "total_premium", "type": "money", "required": true},
    {"name": "payer", "type": "enum(EMPLOYEE|EMPLOYER|SHARED)", "required": true},
    {"name": "status", "type": "enum(Assessed|Paid|Reconciled|Waived|Reversed)", "required": true},
    {"name": "payment_reference", "type": "string(60)", "required": false},
    {"name": "rule_pack_id", "type": "ref(UaeRulePack)", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "total_premium.amount = base_premium.amount + vat_amount.amount",
    "vat_amount.amount = ROUND(base_premium.amount x configured VAT rate, 2)",
    "one premium exists per enrollment and premium month",
    "status = Paid implies payment_reference is present",
    "a premium is never assessed for an Exempt enrollment"
  ],
  "lifecycle": "Assessed -> Paid -> Reconciled; Assessed -> Waived or Reversed"
}
```

#### 2.1.16 EmiratisationSnapshot

```json
{
  "name": "EmiratisationSnapshot",
  "kind": "aggregate_root",
  "description": "A semi-annual establishment position for Emiratisation: headcount, skilled jobs, Emirati count, target, and gap.",
  "identity": ["emiratisation_snapshot_id"],
  "fields": [
    {"name": "emiratisation_snapshot_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true, "immutable": true},
    {"name": "snapshot_period", "type": "enum(H1|H2)", "required": true},
    {"name": "period_end_date", "type": "date", "required": true, "immutable": true},
    {"name": "total_headcount", "type": "int", "required": true},
    {"name": "skilled_job_count", "type": "int", "required": true},
    {"name": "emirati_skilled_count", "type": "int", "required": true},
    {"name": "emirati_percentage", "type": "decimal(9,6)", "required": true},
    {"name": "target_percentage", "type": "decimal(9,6)", "required": true},
    {"name": "target_count", "type": "int", "required": true},
    {"name": "gap_count", "type": "int", "required": true},
    {"name": "category", "type": "enum(GROWTH_50_PLUS|SELECTED_SECTORS_20_49|NOT_COVERED)", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Approved|Filed|Superseded)", "required": true},
    {"name": "rule_pack_id", "type": "ref(UaeRulePack)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true}
  ],
  "invariants": [
    "0 <= emirati_skilled_count <= skilled_job_count <= total_headcount",
    "emirati_percentage = emirati_skilled_count / skilled_job_count when skilled_job_count > 0",
    "target_count = ROUND(target_percentage x skilled_job_count, 0)",
    "gap_count = MAX(target_count - emirati_skilled_count, 0)",
    "one snapshot exists per establishment, snapshot period and period end date",
    "status = Filed implies approved_by is present"
  ],
  "lifecycle": "UPR-SM-007"
}
```

#### 2.1.17 EmiratisationContribution

```json
{
  "name": "EmiratisationContribution",
  "kind": "entity",
  "description": "A monthly Emiratisation contribution or fine assessment derived from an approved snapshot.",
  "identity": ["emiratisation_contribution_id"],
  "fields": [
    {"name": "emiratisation_contribution_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "emiratisation_snapshot_id", "type": "ref(EmiratisationSnapshot)", "required": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true},
    {"name": "calculation_month", "type": "string(7)", "required": true},
    {"name": "missing_positions", "type": "int", "required": true, "description": "Missing positions for a 50+ establishment or missed nationals for the 20-49 variant."},
    {"name": "rate_per_position", "type": "money", "required": true, "description": "Monthly rate for 50+ establishments or annual rate for the 20-49 variant."},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Projected|Assessed|Filed|Paid|Reconciled|Adjusted)", "required": true},
    {"name": "authority_reference", "type": "string(60)", "required": false},
    {"name": "payment_reference", "type": "string(60)", "required": false},
    {"name": "rule_pack_id", "type": "ref(UaeRulePack)", "required": true}
  ],
  "invariants": [
    "amount.amount = missing_positions x rate_per_position.amount",
    "missing_positions <= snapshot.gap_count when the snapshot is the basis",
    "one contribution exists per establishment and calculation month",
    "status = Paid implies payment_reference is present"
  ],
  "lifecycle": "Projected -> Assessed -> Filed -> Paid -> Reconciled; any state before Paid -> Adjusted"
}
```

#### 2.1.18 FinalSettlement

```json
{
  "name": "FinalSettlement",
  "kind": "aggregate_root",
  "description": "The complete termination settlement: EOSB, leave, notice, other entitlements, permitted deductions, net, and payment handoff.",
  "identity": ["final_settlement_id"],
  "fields": [
    {"name": "final_settlement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true},
    {"name": "termination_date", "type": "date", "required": true},
    {"name": "last_working_date", "type": "date", "required": true},
    {"name": "eosb_settlement_id", "type": "ref(EosbSettlement)", "required": false},
    {"name": "eosb_component", "type": "money", "required": true},
    {"name": "unpaid_salary", "type": "money", "required": true},
    {"name": "leave_payout", "type": "money", "required": true},
    {"name": "notice_pay", "type": "money", "required": true},
    {"name": "other_entitlements", "type": "money", "required": true},
    {"name": "deductions", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "payment_method", "type": "enum(WPS|BANK_TRANSFER|CHEQUE|CASH)", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Reviewed|Approved|Paid|Closed|Reversed)", "required": true},
    {"name": "statement_reference", "type": "string(40)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "paid_at", "type": "datetime", "required": false},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true}
  ],
  "invariants": [
    "net_amount.amount = eosb_component.amount + unpaid_salary.amount + leave_payout.amount + notice_pay.amount + other_entitlements.amount - deductions.amount",
    "net_amount.amount >= 0 unless a recovery approval and evidence reference are present",
    "deductions are limited to the permitted deduction types in the rule pack and exclude an offset already applied in eosb_settlement.net_eosb",
    "status = Approved implies approved_by is present and is not the preparer",
    "status = Paid implies paid_at is present and statement_reference is present",
    "a final settlement is never paid twice for the same termination"
  ],
  "lifecycle": "UPR-SM-008"
}
```

#### 2.1.19 UaeBankCalendar

```json
{
  "name": "UaeBankCalendar",
  "kind": "reference_entity",
  "description": "The UAE weekend and public-holiday calendar used to plan funding and evidence dates; it does not move the WPS due date.",
  "identity": ["bank_calendar_id"],
  "fields": [
    {"name": "bank_calendar_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction", "type": "enum(UAE_FEDERAL|EMIRATE_SPECIFIC|FREE_ZONE)", "required": true},
    {"name": "weekend_days", "type": "array(string(3))", "required": true},
    {"name": "holiday_dates", "type": "array(date)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Superseded)", "required": true}
  ],
  "invariants": [
    "one Active calendar exists per jurisdiction on any date",
    "holiday_dates are ordered and contain no duplicates",
    "the calendar never changes a statutory due date; it only identifies non-banking days for funding planning"
  ],
  "lifecycle": "Active -> Superseded"
}
```

#### 2.1.20 WpsComplianceCase

```json
{
  "name": "WpsComplianceCase",
  "kind": "aggregate_root",
  "description": "The owner, actions, authority correspondence, and closure evidence for a WPS shortfall or late payment.",
  "identity": ["case_id"],
  "fields": [
    {"name": "case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "obligation_id", "type": "ref(WpsObligation)", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(UaeEstablishmentProfile)", "required": true, "immutable": true},
    {"name": "wage_month", "type": "string(7)", "required": true, "immutable": true},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Open|Investigating|Remediation|Escalated|Closed)", "required": true},
    {"name": "opened_at", "type": "datetime", "required": true},
    {"name": "remediation_due_date", "type": "date", "required": true},
    {"name": "outstanding_amount", "type": "money", "required": true},
    {"name": "actions", "type": "array(object)", "required": true,
     "description": "Each action has a description, owner, due date, status, and evidence reference."},
    {"name": "correspondence", "type": "array(object)", "required": true,
     "description": "Authority or bank notice, direction, date, reference, and evidence."},
    {"name": "closure_reason", "type": "string(500)", "required": false},
    {"name": "closed_at", "type": "datetime", "required": false},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true}
  ],
  "invariants": [
    "one open case exists per obligation",
    "outstanding_amount.amount <= obligation.total_wages_due.amount",
    "status = Closed implies every action is closed or cancelled, the outstanding amount is zero or remediated, and evidence_refs is not empty",
    "closed_at is present only when status = Closed",
    "correspondence is immutable once recorded"
  ],
  "lifecycle": "Open -> Investigating -> Remediation -> Escalated -> Closed"
}
```

### 2.2 External Entity Views

Each view is a local, minimal definition of data owned outside UPR. UPR never writes the owner's data.
UPR stores a snapshot where the view is used as evidence.

#### 2.2.1 PayrollRunView

```json
{
  "name": "PayrollRunView",
  "owner": "Payroll module (PYR)",
  "purpose": "Minimum run data required to identify the wage month, pay date, status and totals that UPR assesses.",
  "fields": [
    {"name": "payroll_run_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "pay_group_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "pay_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Approved|Committed|Paid|Reversed|Closed)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "gross_total", "type": "money", "required": true},
    {"name": "net_total", "type": "money", "required": true},
    {"name": "employee_count", "type": "int", "required": true},
    {"name": "rule_pack_reference", "type": "string(40)", "required": false}
  ],
  "freshness": "Read when UPR starts an assessment and again immediately before WPS file release.",
  "fallback": "If PYR is unavailable, UPR uses the last accepted payroll extract held in its local import store and marks the assessment as based on a manual extract."
}
```

#### 2.2.2 PayrollEmployeeView

```json
{
  "name": "PayrollEmployeeView",
  "owner": "Payroll module (PYR)",
  "purpose": "Minimum per-employee pay, identity, bank and service data required for WPS, EOSB, GPSSA, ILOE and final settlement.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "establishment_id", "type": "uuid", "required": true},
    {"name": "full_name", "type": "string(200)", "required": true},
    {"name": "identity_type", "type": "enum(EMIRATES_ID|PASSPORT|RESIDENCE)", "required": true},
    {"name": "identity_number_masked", "type": "string(40)", "required": true},
    {"name": "join_date", "type": "date", "required": true},
    {"name": "termination_date", "type": "date", "required": false},
    {"name": "basic_wage", "type": "money", "required": true},
    {"name": "allowances", "type": "array(object)", "required": true},
    {"name": "deductions", "type": "array(object)", "required": true},
    {"name": "gross_wage", "type": "money", "required": true},
    {"name": "net_wage", "type": "money", "required": true},
    {"name": "aed_equivalent_net", "type": "money", "required": true},
    {"name": "aed_rate_used", "type": "rate", "required": true},
    {"name": "bank_account", "type": "object", "required": false},
    {"name": "payment_method", "type": "enum(WPS|BANK_TRANSFER|CHEQUE|CASH)", "required": true},
    {"name": "transfer_reference", "type": "string(40)", "required": false},
    {"name": "unpaid_absence_days", "type": "decimal(6,2)", "required": true},
    {"name": "unpaid_absence_daily_rate", "type": "money", "required": true,
     "description": "Daily rate supplied by PYR for the unpaid-absence adjustment; zero when there is no absence."},
    {"name": "leave_days_payable", "type": "decimal(6,2)", "required": true}
  ],
  "freshness": "Read per payroll run; UPR snapshots the values used for each statutory assessment.",
  "fallback": "If a field is missing, UPR blocks the affected assessment and reports the employee and field; it never invents a wage or bank value."
}
```

#### 2.2.3 EmployeeRegulatoryView

```json
{
  "name": "EmployeeRegulatoryView",
  "owner": "Human Resources module (HRS) or the local classification register when HRS is absent",
  "purpose": "Nationality, contract, work permit, job-skill and termination data that PYR does not own.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "nationality_code", "type": "string(2)", "required": true},
    {"name": "nationality_category", "type": "enum(UAE_NATIONAL|GCC_NATIONAL|EXPATRIATE|DOMESTIC_WORKER|STATELESS|OTHER)", "required": true},
    {"name": "contract_type", "type": "enum(FULL_TIME|PART_TIME|TEMPORARY|FLEXIBLE|MISSION|DOMESTIC)", "required": true},
    {"name": "work_permit_type", "type": "string(40)", "required": false},
    {"name": "work_permit_expiry", "type": "date", "required": false},
    {"name": "service_start_date", "type": "date", "required": true},
    {"name": "termination_date", "type": "date", "required": false},
    {"name": "termination_reason", "type": "enum(RESIGNATION|EMPLOYER_TERMINATION|MUTUAL_AGREEMENT|CONTRACT_END|DISMISSAL_FOR_CAUSE|DEATH|OTHER)", "required": false},
    {"name": "job_skill_level", "type": "enum(SKILLED|UNSKILLED|NOT_CLASSIFIED)", "required": true},
    {"name": "job_title", "type": "string(120)", "required": false},
    {"name": "pension_registration_date", "type": "date", "required": false},
    {"name": "savings_scheme_election_date", "type": "date", "required": false},
    {"name": "wps_exclusion_reason", "type": "enum(NONE|WAGE_COMPLAINT_JUDICIARY|ABSCONDING_REPORT|RESTRICTED_FREEDOM|UNPAID_LEAVE|SEAFARER|PAID_OUTSIDE_UAE|MISSION_PERMIT_UP_TO_3_MONTHS)", "required": true},
    {"name": "iloe_exemption_reason", "type": "enum(NONE|INVESTOR_OWNER|DOMESTIC_WORKER|TEMPORARY_CONTRACT|JUVENILE_UNDER_18|PENSIONER_REHIRED)", "required": true},
    {"name": "wps_evidence_refs", "type": "array(string(120))", "required": true},
    {"name": "iloe_evidence_refs", "type": "array(string(120))", "required": true},
    {"name": "unpaid_leave_periods", "type": "array(object)", "required": true},
    {"name": "change_effective_date", "type": "date", "required": true}
  ],
  "freshness": "Read on hire, classification change, termination and at each semi-annual Emiratisation snapshot.",
  "fallback": "Without HRS, UPR accepts a manual classification import with evidence and flags the profile as manually sourced."
}
```

#### 2.2.4 BankAccountView

```json
{
  "name": "BankAccountView",
  "owner": "Cash and Bank module (CSB)",
  "purpose": "Minimum payer and payee bank data required to prepare and evidence WPS payments.",
  "fields": [
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "bank_name", "type": "string(120)", "required": true},
    {"name": "iban_masked", "type": "string(34)", "required": true},
    {"name": "account_holder_name", "type": "string(200)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Active|Blocked|Closed)", "required": true},
    {"name": "wps_enabled", "type": "bool", "required": true}
  ],
  "freshness": "Read before file release and again on settlement reconciliation.",
  "fallback": "Without CSB, UPR accepts a manually maintained payer and payee account register with masked evidence; release is flagged manual."
}
```

#### 2.2.5 LedgerBalanceView

```json
{
  "name": "LedgerBalanceView",
  "owner": "General Ledger module (GNL)",
  "purpose": "Optional read-only payroll liability balances used to reconcile UPR's statutory liability evidence with PYR's postings.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "account_purpose", "type": "enum(PAYROLL_PAYABLE|PAYROLL_ACCRUAL|SOCIAL_INSURANCE_PAYABLE|BENEFIT_PAYABLE|PAYROLL_CLEARING)", "required": true},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "closing_balance", "type": "money", "required": true},
    {"name": "last_posting_date", "type": "date", "required": true}
  ],
  "freshness": "Read at statutory reconciliation and period close.",
  "fallback": "Without GNL, UPR reconciles against PYR-reported liability totals and flags the reconciliation as based on a PYR extract."
}
```

#### 2.2.6 LegalEntityView

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master data (external to this module)",
  "purpose": "Minimum legal-entity identity and reporting currency used on statutory filings and reports.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "tax_registration_number", "type": "string(20)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Closed)", "required": true}
  ],
  "freshness": "Read when an establishment profile is created and at each statutory filing.",
  "fallback": "Without the organization master, UPR uses the legal entity name and currency recorded on the establishment profile and flags the filing as locally sourced."
}
```

### 2.3 Entity Relationships

```text
LegalEntity (external)
  └── UaeEstablishmentProfile (1..n per legal entity)
        ├── WpsObligation (1 per establishment per wage month)
        │     ├── WpsPaymentFile (1..n versions)
        │     │     ├── WpsFileLine (1..n)
        │     │     └── WpsSubmission (1..n)
        │     ├── WpsComplianceEvent (0..n stages)
        │     └── WpsComplianceCase (0..1 open per obligation)
        ├── GpssaFiling (1 per contribution month)
        │     └── GpssaContribution (1..n)
        ├── EmiratisationSnapshot (1 per half-year)
        │     └── EmiratisationContribution (0..n months)
        └── UaeEmployeeProfile (1..n per employee over time)
              ├── EosbEntitlement (1 per employee per scheme period)
              │     ├── EosbAccrual (1 per payroll period)
              │     └── EosbSettlement (0..1 per termination)
              ├── IloeEnrollment (1 active per employee)
              │     └── IloePremium (1 per month)
              └── FinalSettlement (0..1 per termination)
                    └── EosbSettlement (0..1)

UaeRulePack (1..n versions) is referenced by every assessment.
UaeBankCalendar (1 active per jurisdiction) informs funding dates and evidence dates.
```

Cardinality notes:

- An employee may move between establishments; the profile effective period records the establishment
  in force on each date.
- A WPS obligation may have several file versions, but only one is current. Superseded versions remain
  retrievable.
- A GPSSA contribution belongs to exactly one filing; a filing may be rejected and re-filed as a new
  version while the original remains as evidence.
- An EOSB entitlement is per service period. A rehire creates a new entitlement after the configured
  continuity rule is applied.
- A final settlement links at most one EOSB settlement; the EOSB settlement cannot be used by a second
  final settlement.

### 2.4 State Machines and Lifecycles

#### UPR-SM-001 — Employee and establishment profile lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit classification | Nationality, contract, service, scheme and wage fields complete; evidence attached | Active | Profile available to assessments; audit event recorded |
| Active | Change classification | New effective date later than current start; no overlap | Active (new version) | Prior version closes the day before; affected assessments flagged for review |
| Active | Suspend | Suspension reason and authority recorded | Suspended | Assessments for the period blocked; existing evidence retained |
| Suspended | Reinstate | Reason resolved and approved | Active | Assessments resume from the effective date |
| Active | End | Service end date and termination reason recorded | Ended | Final settlement may start; profile immutable after end |
| Draft | Cancel | No assessment has used the profile | Cancelled | Record retained with reason |

| ID | State | Meaning |
|---|---|---|
| UPR-SM-001 | Profile lifecycle | The effective-dated classification of an employee or establishment. |

#### UPR-SM-002 — WPS obligation lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Create obligation | Establishment WPS-applicable; payroll run committed; rule pack resolved | Pending | Obligation dated; due date calculated; monitoring starts |
| Pending | Full on-time payment proven | Paid on time = total wages due, on or before due date | OnTimeFull | Compliance event closed; evidence retained |
| Pending | Partial on-time payment proven | 85% <= paid on time / total due < 100% | OnTimePartial | Unpaid balance recorded; remediation case opened |
| Pending | Shortfall proven | Paid on time / total due < 85% | Shortfall | Escalation stages calculated; case opened |
| Pending | Late payment proven | Any payment after due date | Late | Escalation stages calculated; late amount recorded |
| Pending | No eligible wages | All employees excluded with evidence, or no WPS-applicable employee | Excused | Exclusion evidence retained; no file required |
| OnTimePartial | Balance paid | Remaining balance credited and evidenced | Remedied | Case updated; ratio recalculated for history |
| Shortfall | Balance paid | Remaining balance credited and evidenced | Remedied | Case updated; escalation stopped |
| Late | Balance paid | Remaining balance credited and evidenced | Remedied | Case updated |
| OnTimeFull, Remedied, Excused | Close obligation | Evidence pack complete; reconciliation signed off | Closed | Period locked for WPS purposes |

Terminal states: `Closed`. A closed obligation is not reopened; a correction creates a new obligation
version with a reason and approval.

#### UPR-SM-003 — WPS payment file lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Validate | Every line valid or warning accepted; control totals agree | Validated | Validation evidence stored; approval request raised |
| Validated | Approve | Two independent approvals per policy | Approved | Approval evidence stored; release enabled |
| Approved | Release | Payer account active; file not superseded | Released | File frozen; CSB submission or export prepared |
| Released | Record submission | Submission evidence captured | Submitted | Submission reference stored |
| Submitted | Channel accepts | Accepted line count = line count | Accepted | Accepted amount stored |
| Submitted | Channel partially accepts | Accepted line count > 0 and rejected line count > 0 | Rejected | Rejection details stored; remediation required |
| Submitted | Channel rejects | No lines accepted | Rejected | File cannot be used; new version required |
| Rejected | Supersede | New version created | Superseded | Old version retained; new Draft created |
| Accepted | Reconcile | Bank debits equal accepted amount within tolerance | Reconciled | Reconciliation evidence stored |
| Reconciled | Close | Obligation closed and evidence complete | Closed | File immutable |

Terminal states: `Closed`, `Superseded`. A released file is immutable; corrections create a new version
that references `supersedes_file_id`.

#### UPR-SM-004 — EOSB entitlement lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Create entitlement | Employee classified; service start and basic wage known | Provisional | Monthly accrual may start |
| Provisional | Confirm | Service and wage evidence verified; rule pack resolved | Confirmed | Accrual uses confirmed basis |
| Confirmed | Elect savings scheme | Election evidence and fund reference recorded; pre-election amount calculated | TransferredToSavings | Statutory accrual stops; pre-election amount preserved |
| Confirmed | Terminate and settle | Qualifying service met; settlement approved | Settled | Accrual stops; settlement linked |
| Confirmed | Forfeit | Legal basis and approval recorded | Forfeited | Settlement cannot be created without reversal of forfeiture |
| Provisional or Confirmed | Cancel | No accrual or settlement exists | Cancelled | Record retained with reason |

Terminal states: `Settled`, `Forfeited`, `Cancelled`, `TransferredToSavings`.

#### UPR-SM-005 — GPSSA filing lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Validate | Contributions complete; totals agree; scheme and wage basis present | Validated | Validation evidence stored |
| Validated | Approve | Pension administrator and finance controller approve | Approved | Filing frozen for submission |
| Approved | File | Authority reference captured | Filed | Filing evidence stored |
| Filed | Authority accepts | Acceptance evidence captured | Accepted | Payment may be recorded |
| Filed | Authority rejects | Rejection reason captured | Rejected | Correction and re-file required |
| Accepted | Record payment | Payment reference captured | Paid | Payment evidence stored |
| Paid | Reconcile | Filing total equals payment and contribution register | Reconciled | Reconciliation evidence stored |
| Reconciled | Close | Period evidence complete | Closed | Filing immutable |

Terminal states: `Closed`, `Rejected` (a rejected filing is superseded by a new filing version).

#### UPR-SM-006 — ILOE enrollment lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Pending | Activate | Eligibility confirmed; premium paid or scheduled; policy reference captured | Active | Monthly premium assessment starts |
| Pending | Mark exempt | Exemption reason and evidence recorded | Exempt | No premium assessed |
| Active | Lapse | Premium unpaid beyond grace; authority notice recorded | Lapsed | Premium assessment stops; alert raised |
| Lapsed | Renew | Arrears settled; new policy period recorded | Active | Premium assessment resumes |
| Active or Lapsed | Cancel | Termination or scheme exit evidenced | Cancelled | No further premiums; claim evidence retained |
| Pending | Cancel | No policy ever activated | Cancelled | Record retained with reason |

Terminal states: `Cancelled`, `Exempt`.

#### UPR-SM-007 — Emiratisation snapshot lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Calculate | Headcount and skilled-job data complete; rule pack resolved | Calculated | Target and gap calculated |
| Calculated | Approve | Emiratisation officer and payroll manager approve | Approved | Contribution projection enabled |
| Approved | File | Filing reference captured | Filed | Snapshot frozen for the period |
| Filed | Supersede | Correction approved with reason | Superseded | New snapshot version created |
| Calculated | Recalculate | Data corrected before approval | Calculated | Prior calculation retained as history |

Terminal states: `Filed`, `Superseded`.

#### UPR-SM-008 — Final settlement lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Calculate | EOSB, leave, notice, other entitlements and deductions complete | Calculated | Statement preview created |
| Calculated | Review | Independent reviewer confirms components and evidence | Reviewed | Approval request raised |
| Reviewed | Approve | Approver authorized; SoD satisfied | Approved | Payment handoff enabled |
| Approved | Pay | Payment instruction accepted by PYR or CSB; reference captured | Paid | Payment evidence stored |
| Paid | Close | Statement issued; employee acknowledgement or delivery evidence recorded | Closed | Settlement immutable |
| Calculated, Reviewed or Approved | Reverse | Error proven; reason and approval recorded | Reversed | Payment stopped or recovered; new settlement required |

Terminal states: `Closed`, `Reversed`.

#### UPR-SM-009 — Rule pack lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit for review | Parameters complete; sources and review date recorded | InReview | Legal reviewer assigned |
| InReview | Approve | Legal reviewer and payroll manager approve | Approved | Pack locked; checksum stored |
| Approved | Activate | Effective date reached or retrospective activation approved | Active | Assessments from the effective date use the pack |
| Active | Supersede | Successor pack activated | Superseded | Prior pack retained for history |
| Draft or InReview | Reject | Reviewer rejects with reason | Draft | Changes required before resubmission |
| Active or Superseded | Retire | No open assessment depends on the pack | Retired | Pack read-only |

Terminal states: `Retired`. An Active pack that is superseded remains readable for every assessment
that used it.

#### 2.4.1 Supporting record lifecycles

| Record | States | Notes |
|---|---|---|
| `WpsSubmission` | `Recorded`, `Accepted`, `PartiallyAccepted`, `Rejected`, `Reconciled` | Created once; evidence states only. |
| `WpsComplianceEvent` | `Open`, `Acknowledged`, `Remediated`, `Escalated`, `Closed` | One event per stage per obligation. |
| `WpsComplianceCase` | `Open`, `Investigating`, `Remediation`, `Escalated`, `Closed` | One open case per obligation; closure requires no open action and full evidence. |
| `EosbAccrual` | `Calculated`, `HandedOff`, `Accepted`, `Rejected`, `Reversed` | Handoff to PYR; rejection does not delete the accrual. |
| `GpssaContribution` | `Assessed`, `IncludedInFiling`, `Filed`, `Paid`, `Reconciled`, `Adjusted`, `Cancelled` | Adjustment creates a new version linked to the original. |
| `IloePremium` | `Assessed`, `Paid`, `Reconciled`, `Waived`, `Reversed` | Waiver requires evidence. |
| `EmiratisationContribution` | `Projected`, `Assessed`, `Filed`, `Paid`, `Reconciled`, `Adjusted` | Projection is not a filing. |
| `UaeBankCalendar` | `Active`, `Superseded` | One active per jurisdiction. |

#### 2.4.2 UPR-SM-010 — Supporting statutory record transitions

| Record | From | Business event | Guard | To | Side effects |
|---|---|---|---|---|---|
| `WpsSubmission` | Recorded | Channel accepts all lines | Accepted lines = file lines | Accepted | Accepted amount stored |
| `WpsSubmission` | Recorded | Channel partially accepts | At least one accepted and one rejected | PartiallyAccepted | Rejection details stored |
| `WpsSubmission` | Recorded | Channel rejects all lines | Accepted lines = 0 | Rejected | New file version required |
| `WpsSubmission` | Accepted or PartiallyAccepted | Bank settlement reconciled | Settled amount equals accepted amount | Reconciled | Reconciliation evidence stored |
| `EosbAccrual` | Calculated | Handoff to PYR | Payroll run exists; amount reconciles | HandedOff | Handoff reference stored |
| `EosbAccrual` | HandedOff | PYR accepts | PYR confirms the amount | Accepted | Closing balance confirmed |
| `EosbAccrual` | HandedOff | PYR rejects | Rejection reason recorded | Rejected | Accrual remains for correction |
| `GpssaContribution` | Assessed | Included in filing | Filing validated | IncludedInFiling | Filing link stored |
| `GpssaContribution` | IncludedInFiling | Filing filed and paid | Authority and payment references present | Paid | Payment evidence stored |
| `GpssaContribution` | Paid | Filing reconciled | Filing total equals payment | Reconciled | Reconciliation evidence stored |
| `IloePremium` | Assessed | Premium paid | Payment reference present | Paid | Payment evidence stored |
| `IloePremium` | Paid | Premium reconciled | Register equals payment | Reconciled | Reconciliation evidence stored |
| `EmiratisationContribution` | Projected | Assessment approved | Snapshot filed; rate effective | Assessed | Amount frozen |
| `EmiratisationContribution` | Assessed | Filing or payment recorded | Authority or payment reference present | Filed or Paid | Evidence stored |
| `WpsComplianceCase` | Open | Investigation starts | Owner assigned | Investigating | Action log starts |
| `WpsComplianceCase` | Investigating | Remediation plan agreed | Plan, owner and due date present | Remediation | Actions tracked |
| `WpsComplianceCase` | Remediation | Escalation required | Stage condition met | Escalated | Authority correspondence recorded |
| `WpsComplianceCase` | Remediation or Escalated | Balance remedied and evidence complete | No open action; outstanding zero | Closed | Closure evidence stored |

Terminal states for supporting records: `WpsSubmission.Reconciled`, `EosbAccrual.Accepted` or
`Reversed`, `GpssaContribution.Reconciled` or `Cancelled`, `IloePremium.Reconciled` or `Waived`,
`EmiratisationContribution.Reconciled`, and `WpsComplianceCase.Closed`.

### 2.5 Key Invariants

1. **One obligation per establishment and wage month.** A second obligation for the same key is a
   duplicate, not a correction; corrections create a new version with a reason.
2. **One current WPS file per obligation.** At most one file in a non-superseded state exists for an
   obligation. Superseded files remain retrievable.
3. **Control totals agree.** For every WPS file: `line_count = COUNT(lines)`,
   `total_net = SUM(line.net_wage)`, and
   `total_basic + total_allowances - total_deductions = total_net`.
4. **The 85% test is complete.** Every obligation with eligible employees has a non-null
   `compliance_ratio`, `threshold`, and status; no obligation is closed without a final ratio.
5. **No release without dual approval.** `prepared_by`, `approved_by`, and `released_by` are three
   different actors for every WPS file.
6. **EOSB conservation.** For every employee and period:
   `opening_balance + accrual_amount - settlements_amount = closing_balance`, and the closing balance
   equals the entitlement at the period end, within the rounding tolerance of AED 0.01.
7. **EOSB cap.** No EOSB settlement exceeds the configured cap, and no settlement uses total wage as
   the basic-wage basis.
8. **Pension conservation.** For every filing:
   `total_amount = total_employee + total_employer + total_government`, and each total equals the sum
   of the linked contributions. For every contribution, the legacy track's rates sum to 20%, the
   new-entrant track's rates sum to 26%, the GCC extension track uses its configured total, the
   pensionable wage never exceeds the authority's cap, and a new-entrant private-sector contribution
   below the subsidy threshold records the government 2.5% share in place of the employer share.
9. **ILOE conservation.** For every premium: `total_premium = base_premium + vat_amount`, and no
   premium exists for an exempt enrollment.
10. **Emiratisation consistency.** `0 <= emirati_skilled_count <= skilled_job_count <= total_headcount`,
    and `gap_count = MAX(target_count - emirati_skilled_count, 0)`.
11. **Final settlement conservation.** `net_amount = entitlements + EOSB - deductions`; a negative net
    requires a recovery approval and evidence.
12. **Rule pack uniqueness.** No two Active rule packs for the same jurisdiction overlap in effective
    dates. Every assessment records the rule pack it used.
13. **Evidence immutability.** Submitted files, submissions, filings, approvals, and rule packs are
    never edited; corrections create new versions that reference the original.
14. **No posting.** UPR never creates, sends, or reverses a journal entry. Every accounting consequence
    of a UPR calculation is posted by PYR.

---
## 3. Functional Requirements

### 3.1 Employee and Establishment Classification

#### UPR-FR-001 — Maintain an effective-dated UAE employee classification

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, HRS Data Steward
- **Statement:** The module shall maintain, for each employee, an effective-dated UAE classification
  covering nationality category, contract type, work permit, service start and end, job-skill level,
  pension authority, track and sector, EOSB scheme, WPS status and exclusion, ILOE status and
  exemption, basic wage, and total fixed wage, and shall make exactly one classification active on any
  date.
- **Preconditions:** The employee exists in the payroll extract and belongs to an active establishment
  profile.
- **Trigger:** Hire, classification change, work-permit change, wage change, suspension, or termination.
- **Inputs:** Employee regulatory view or manual classification record; establishment profile; evidence.
- **Outcome:** A `UaeEmployeeProfile` version exists in `Draft`, `Active`, `Suspended`, `Ended`, or
  `Cancelled` status with non-overlapping effective dates.
- **Rules:** UPR-BR-001, UPR-BR-002, UPR-BR-003, UPR-BR-026
- **Interfaces:** EXT-UPR-PYR-01, EXT-UPR-HRS-01
- **Acceptance criteria:**
  1. Given an expatriate full-time employee with a basic wage of AED 5,000 and total fixed wage of
     AED 7,000, when the classification is saved effective 2026-07-01, then the profile is active,
     `eosb_scheme = STATUTORY`, `pension_authority = NONE`, `wps_status = ELIGIBLE`, and
     `iloe_status = ELIGIBLE`.
  2. Given an existing active profile effective 2026-01-01 and a new classification effective
     2026-07-01, when the new version is saved, then the prior version's `effective_to` becomes
     2026-06-30 and no date has two active profiles.
  3. Given a UAE national, when the classification is saved with `eosb_scheme = STATUTORY`, then the
     module rejects it with UPR-E-001 and does not change the active profile.

#### UPR-FR-002 — Maintain the establishment compliance profile

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, Legal and Regulatory Reviewer
- **Statement:** The module shall maintain each establishment's MoHRE establishment identifier, sector,
  emirate, employer sector, zone type, labour-law applicability, WPS applicability and exclusion,
  default pension authority, Emiratisation category, employee-count band, payer bank account, and default currency,
  effective-dated and evidenced.
- **Preconditions:** The legal entity exists and the establishment identifier is supported by a MoHRE
  registration document or equivalent evidence.
- **Trigger:** Establishment registration, sector change, zone change, headcount-band change, WPS
  exclusion, or closure.
- **Inputs:** Registration evidence, sector code, headcount, bank account view.
- **Outcome:** A `UaeEstablishmentProfile` version in `Draft`, `Active`, `Suspended`, `Closed`, or
  `Cancelled` status.
- **Rules:** UPR-BR-003, UPR-BR-025
- **Acceptance criteria:**
  1. Given a mainland establishment with 120 employees and a MoHRE identifier, when the profile is
     saved, then `emiratisation_category = GROWTH_50_PLUS` and `wps_applicability = APPLICABLE`.
  2. Given a bank or financial institution, when `wps_applicability = EXCLUDED` is selected, then a
     reason and evidence are required; without them the module rejects with UPR-E-002.
  3. Given two active profiles with the same MoHRE identifier, when the second is saved, then the
     module rejects it with UPR-E-001 and preserves the first.

#### UPR-FR-003 — Determine statutory applicability on a date

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer
- **Statement:** The module shall determine, for an employee and a date, whether WPS, EOSB, pension,
  and ILOE apply, and for the establishment whether Emiratisation applies, using the active
  classification, establishment profile, and effective rule pack, and shall record the reason for every
  exclusion or exemption.
- **Preconditions:** An active employee profile and establishment profile exist; a rule pack resolves
  for the date.
- **Trigger:** Any statutory assessment, classification change, or rule-pack activation.
- **Inputs:** Employee profile, establishment profile, rule pack, evidence references.
- **Outcome:** A dated applicability result with one value per statutory scheme and a reason code.
- **Rules:** UPR-BR-001, UPR-BR-002, UPR-BR-003, UPR-BR-016, UPR-BR-020
- **Acceptance criteria:**
  1. Given an expatriate domestic worker in a mainland household, when applicability is determined,
     then WPS, EOSB, and ILOE results follow the configured domestic-worker rule pack and GPSSA is
     `NOT_APPLICABLE`.
  2. Given a UAE national in the private sector with a basic wage of AED 30,000 who first registered
     with GPSSA in 2024, when applicability is determined, then `pension_authority = GPSSA`,
     `pension_track = NEW_26`, `pension_sector = PRIVATE`, and `eosb_scheme = PENSION`.
  3. Given an employee on unpaid leave with approved evidence for the whole wage month, when
     applicability is determined, then `wps_status = EXCLUDED` with reason `UNPAID_LEAVE` and the
     exclusion is visible in the WPS obligation.

#### UPR-FR-004 — Maintain classification when HRS is absent

- **Priority:** Should
- **Actors:** HRS Data Steward, UAE Payroll Compliance Officer
- **Statement:** The module shall accept a manual or file-based import of employee classification data,
  validate it against the establishment profile and rule pack, require evidence for exclusions and
  exemptions, and mark every imported profile as manually sourced.
- **Preconditions:** The import file follows the locally defined classification record layout.
- **Trigger:** HRS is not integrated, an HRS record is disputed, or a correction is required.
- **Inputs:** Import batch with employee identity, nationality, contract, service, job-skill, scheme,
  wage, and evidence references.
- **Outcome:** Accepted records create or update profiles; rejected records are reported individually
  and nothing is partially applied to a rejected record.
- **Rules:** UPR-BR-001, UPR-BR-003
- **Interfaces:** EXT-UPR-HRS-01 (manual fallback)
- **Acceptance criteria:**
  1. Given a batch of 10 valid records, when imported, then 10 profiles are created or updated and the
     batch is marked manually sourced.
  2. Given a record with `nationality_category = EXPATRIATE` and `pension_authority = GPSSA`, when
     imported, then the record is rejected with UPR-E-001 and the other 9 records are still imported.
  3. Given a record with a WPS exclusion but no evidence reference, when imported, then the record is
     rejected with UPR-E-002.

### 3.2 Effective-Dated UAE Rule Packs

#### UPR-FR-005 — Maintain an effective-dated UAE rule pack

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, Legal and Regulatory Reviewer
- **Statement:** The module shall maintain versioned rule packs containing the WPS, EOSB, GPSSA, ILOE,
  and Emiratisation parameters, each with jurisdiction, effective-from and effective-to dates, source
  references, review date, legal-review reference, and a content checksum.
- **Preconditions:** The parameter values are supported by at least one official source or a recorded
  legal-review decision.
- **Trigger:** New law, resolution, ministerial decision, authority circular, or a scheduled periodic
  review.
- **Inputs:** Parameter values, source references, review date, legal-review reference.
- **Outcome:** A `UaeRulePack` in `Draft` or `InReview` with a complete parameter set and checksum.
- **Rules:** UPR-BR-025, UPR-BR-026
- **Acceptance criteria:**
  1. Given a 2026 pack with WPS threshold 85%, EOSB band days 21 and 30, GPSSA legacy 20% and
     new-entrant 26% tracks with their splits, pensionable-salary caps of AED 70,000 and AED 100,000,
     ILOE premiums AED 5 and AED 10, and Emiratisation target 10% by 2026, when saved, then every
     parameter group has a source reference and a checksum is produced.
  2. Given a pack with no source reference for the EOSB cap, when submitted for review, then the
     module rejects it with UPR-E-011.
  3. Given a pack whose effective-from date is after its effective-to date, when saved, then the
     module rejects it with UPR-E-012.

#### UPR-FR-006 — Approve, activate, and supersede a rule pack

- **Priority:** Must
- **Actors:** Legal and Regulatory Reviewer, Payroll Manager
- **Statement:** The module shall require independent legal review and payroll approval before a rule
  pack becomes active, shall prevent overlapping active packs for the same jurisdiction, and shall
  supersede the prior pack without altering any assessment that already used it.
- **Preconditions:** The pack is complete and in `InReview`.
- **Trigger:** Legal review completion or scheduled activation date.
- **Inputs:** Approval decisions, legal-review reference, activation date.
- **Outcome:** The pack becomes `Active`; the prior active pack becomes `Superseded`; assessments record
  the pack identifier and version they used.
- **Rules:** UPR-BR-025
- **Acceptance criteria:**
  1. Given a reviewed pack effective 2026-07-01 and a prior active pack ending 2026-06-30, when
     activated on 2026-06-25, then the new pack is `Active` from 2026-07-01 and the prior pack is
     `Superseded`.
  2. Given a proposed pack effective 2026-06-01 while an active pack covers 2026-01-01 to 2026-12-31,
     when activation is attempted, then the module rejects it with UPR-E-012 and no pack changes.
  3. Given an assessment calculated under the prior pack, when the new pack is activated, then the
     assessment still displays the prior pack identifier and version.

#### UPR-FR-007 — Assess the impact of a rule-pack change

- **Priority:** Should
- **Actors:** UAE Payroll Compliance Officer, Finance and Treasury Controller
- **Statement:** The module shall calculate and present the impact of a proposed rule pack on open WPS
  obligations, unsettled EOSB entitlements, unfiled GPSSA contributions, open ILOE premiums, and the
  current Emiratisation snapshot before activation.
- **Preconditions:** A proposed pack exists and at least one open assessment exists.
- **Trigger:** Submission of a pack for review, or a retrospective effective date.
- **Inputs:** Proposed pack, open assessments, current balances.
- **Outcome:** An impact summary by statutory scheme with counts, current amount, proposed amount, and
  difference; no assessment is changed by the impact run.
- **Rules:** UPR-BR-025
- **Acceptance criteria:**
  1. Given 100 open EOSB entitlements and a proposed change to the daily-wage denominator, when the
     impact is run, then the report shows 100 affected entitlements and the total difference.
  2. Given a proposed WPS threshold change from 85% to 90%, when the impact is run, then obligations
     that pass at 85% but fail at 90% are listed by establishment and wage month.
  3. Given no open assessments, when the impact is run, then the report states that no open assessment
     is affected and activation is not blocked.
  4. Given a proposed pack whose effective period overlaps an active pack, when the impact is run, then
     the module rejects the pack with UPR-E-012 and produces no impact summary.

### 3.3 WPS Obligation

#### UPR-FR-008 — Determine the WPS wage month and due date

- **Priority:** Must
- **Actors:** WPS Officer, UAE Payroll Compliance Officer
- **Statement:** The module shall determine the WPS wage month from the committed payroll period and
  set the due date to the first day of the following Gregorian month, without a grace period and
  without shifting for weekends or holidays.
- **Preconditions:** The payroll run is `Committed` and its period is a full Gregorian month.
- **Trigger:** Payroll run commitment or the start of the monthly WPS cycle.
- **Inputs:** Payroll run view, establishment profile, rule pack.
- **Outcome:** A `WpsObligation` in `Pending` with `period_start`, `period_end`, `wage_month`, and
  `due_date`.
- **Rules:** UPR-BR-004
- **Acceptance criteria:**
  1. Given a payroll run for 2026-06-01 to 2026-06-30, when the obligation is created, then
     `wage_month = 2026-06` and `due_date = 2026-07-01`.
  2. Given a due date of 2026-07-01 that falls on a non-banking day, when the obligation is created,
     then the due date remains 2026-07-01 and the bank calendar is shown for funding planning only.
  3. Given a payroll run that is not `Committed`, when obligation creation is attempted, then the
     module rejects it with UPR-E-003.

#### UPR-FR-009 — Determine WPS payable wages and exclusions

- **Priority:** Must
- **Actors:** WPS Officer, UAE Payroll Compliance Officer
- **Statement:** The module shall calculate each eligible employee's WPS payable wage for the wage
  month after lawful deductions and unpaid-absence adjustments, remove employees with an evidenced
  exclusion from both the numerator and the denominator, and record every exclusion with reason,
  evidence, effective period, and approver.
- **Preconditions:** The obligation exists; employee classifications and payroll lines are available.
- **Trigger:** Obligation creation or recalculation after a payroll correction.
- **Inputs:** Payroll employee view, employee profile, exclusion evidence, rule pack.
- **Outcome:** Eligible and excluded populations, total wages due, and a per-employee payable amount.
- **Rules:** UPR-BR-005, UPR-BR-006, UPR-BR-027
- **Acceptance criteria:**
  1. Given 120 employees with total net wages of AED 1,000,000 and 3 evidenced exclusions with
     AED 30,000 of wages, when payable wages are calculated, then 117 employees are eligible and
     total wages due are AED 970,000.
  2. Given an employee with a basic wage of AED 5,000, allowances of AED 2,000, and a lawful loan
     deduction of AED 500, when the payable wage is calculated, then it is AED 6,500.
  3. Given an employee marked `UNPAID_LEAVE` for the full month without evidence, when the obligation
     is calculated, then the employee remains eligible and the module raises UPR-E-002.

#### UPR-FR-010 — Assess the 85% on-time payment test

- **Priority:** Must
- **Actors:** WPS Officer, UAE Payroll Compliance Officer
- **Statement:** The module shall compare the amount paid on time with total WPS payable wages, calculate
  the compliance ratio, apply the configured threshold, and set the obligation status, while keeping
  the unpaid balance visible as an individual arrears obligation.
- **Preconditions:** Total wages due is greater than zero; paid amounts and value dates are recorded.
- **Trigger:** Payment evidence, bank settlement, or daily monitoring.
- **Inputs:** Total wages due, paid amounts, value dates, threshold.
- **Outcome:** A compliance ratio, status, and unpaid balance; passing the 85% test does not clear the
  unpaid amount.
- **Rules:** UPR-BR-005, UPR-BR-006, UPR-CALC-001
- **Acceptance criteria:**
  1. Given total wages due of AED 1,000,000 and AED 830,000 paid on time, when the test is evaluated,
     then the ratio is 0.830000, the threshold amount is AED 850,000, the shortfall to threshold is
     AED 20,000, and the status is `Shortfall`.
  2. Given total wages due of AED 1,000,000 and AED 900,000 paid on time, when the test is evaluated,
     then the ratio is 0.900000, the status is `OnTimePartial`, and AED 100,000 remains payable.
  3. Given total wages due of AED 1,000,000 and AED 1,000,000 paid on 2026-07-02 against a due date of
     2026-07-01, when the test is evaluated, then the status is `Late` and the paid amount is recorded
     as late.

### 3.4 WPS Payment File

#### UPR-FR-011 — Assemble the WPS payment file

- **Priority:** Must
- **Actors:** WPS Officer
- **Statement:** The module shall assemble a WPS payment file for an obligation containing the
  establishment identifier, payer account, wage month, due date, currency, and one line per eligible
  employee with identity, bank, basic wage, allowances, deductions, net wage, payment date, and transfer
  reference.
- **Preconditions:** The obligation is `Pending`, `OnTimePartial`, `Shortfall`, or `Late`; the payer
  account is active; every included employee has a valid bank account or an approved alternative
  channel.
- **Trigger:** Obligation calculation or a remediation file after a rejection.
- **Inputs:** Obligation, eligible population, payroll lines, bank accounts, rule pack.
- **Outcome:** A `WpsPaymentFile` in `Draft` with one `WpsFileLine` per included employee.
- **Rules:** UPR-BR-007, UPR-BR-008
- **Interfaces:** EXT-UPR-PYR-01, EXT-UPR-CSB-01
- **Acceptance criteria:**
  1. Given 3 eligible employees with net wages of AED 6,500, AED 5,000, and AED 5,000, when the file
     is assembled, then it has 3 lines and `total_net = AED 16,500.00`.
  2. Given an eligible employee with no IBAN and no approved alternative channel, when assembly is
     attempted, then the module rejects the file with UPR-E-003 and names the employee.
  3. Given an obligation with a current non-superseded file, when a new file is assembled without a
     supersede reason, then the module rejects it with UPR-E-005.

#### UPR-FR-012 — Validate WPS file content

- **Priority:** Must
- **Actors:** WPS Officer
- **Statement:** The module shall validate every WPS line for required identity, bank, amount, currency,
  payment-date, and exclusion consistency, classify each line as `Valid`, `Warning`, or `Invalid`, and
  prevent release while any line is `Invalid`.
- **Preconditions:** A `Draft` file exists.
- **Trigger:** File assembly completion or a line correction.
- **Inputs:** File lines, employee profiles, bank account views, rule pack.
- **Outcome:** Validation results per line and a file-level validation summary.
- **Rules:** UPR-BR-007, UPR-BR-008, UPR-BR-026
- **Acceptance criteria:**
  1. Given a line with net wage AED 6,500, a valid IBAN, and a valid identity, when validated, then the
     line is `Valid` and the file can move to `Validated`.
  2. Given a line with a negative net wage, when validated, then the line is `Invalid` and the file
     cannot be released.
  3. Given a line with a missing transfer reference, when validated, then the line is `Warning` and the
     file can be validated only if the warning is accepted by the WPS Officer.

#### UPR-FR-013 — Compute and verify WPS control totals

- **Priority:** Must
- **Actors:** WPS Officer, Internal Auditor
- **Statement:** The module shall compute the file record count, total basic wage, total allowances,
  total deductions, total net wage, total gross wage, and control checksum, and shall compare them with
  the payroll net payable and the obligation total within the configured tolerance.
- **Preconditions:** The file has at least one line and all lines have a validation status.
- **Trigger:** Validation completion, any line change, or reconciliation.
- **Inputs:** File lines, payroll totals, obligation totals, tolerance.
- **Outcome:** Control totals, differences, and a pass or fail result; a failure blocks approval.
- **Rules:** UPR-BR-007, UPR-CALC-001
- **Acceptance criteria:**
  1. Given 3 lines with basic wages AED 5,000, AED 4,000, and AED 6,000, allowances AED 2,000,
     AED 1,000, and AED 0, and deductions AED 500, AED 0, and AED 1,000, when totals are computed,
     then `total_basic = AED 15,000.00`, `total_allowances = AED 3,000.00`,
     `total_deductions = AED 1,500.00`, `total_net = AED 16,500.00`, and
     `total_gross = AED 18,000.00`.
  2. Given a file total net of AED 16,500.00 and a payroll net payable of AED 16,499.99, when compared
     with a tolerance of AED 0.00, then the check fails and approval is blocked with UPR-E-004.
  3. Given a file with 3 lines but a stated line count of 4, when totals are computed, then the check
     fails and the file returns to `Draft`.

#### UPR-FR-014 — Approve and release the WPS file

- **Priority:** Must
- **Actors:** WPS Officer, Payroll Manager, Finance and Treasury Controller
- **Statement:** The module shall require two independent approvals before release, prevent the
  preparer from approving or releasing the same file, freeze the file content at release, and record
  the release actor, time, payer account, and control totals.
- **Preconditions:** The file is `Validated`; control totals pass; the payer account is active.
- **Trigger:** Approval request or scheduled release.
- **Inputs:** File, approval decisions, payer account.
- **Outcome:** The file moves to `Approved` and then `Released`; release evidence is stored and the file
  becomes immutable.
- **Rules:** UPR-BR-008, UPR-BR-009
- **Acceptance criteria:**
  1. Given a validated file prepared by actor A, when actor A attempts to approve it, then the module
     rejects the action with UPR-E-024.
  2. Given approvals by actors B and C, when actor D releases the file, then the file is `Released`
     with `prepared_by = A`, `approved_by = B`, and `released_by = D`, and the content hash matches the
     approved content.
  3. Given a released file, when a line amount is edited, then the module rejects the edit with
     UPR-E-007 and offers a new version.
  4. Given a validated file with only one approval, when release is attempted, then the module rejects
     it with UPR-E-006.

#### UPR-FR-015 — Supersede or regenerate a WPS file

- **Priority:** Must
- **Actors:** WPS Officer, Payroll Manager
- **Statement:** The module shall create a new file version when a released file is rejected or needs
  correction, retain the superseded version unchanged, require a reason and approval, and prevent the
  superseded file from being submitted again.
- **Preconditions:** A file exists in `Released`, `Submitted`, `Rejected`, or `Accepted`; a correction
  reason is recorded.
- **Trigger:** Channel rejection, line correction, bank change, or a payroll correction.
- **Inputs:** Prior file, correction reason, corrected payroll data, approval.
- **Outcome:** A new `Draft` file with `supersedes_file_id`; the prior file becomes `Superseded`.
- **Rules:** UPR-BR-009
- **Acceptance criteria:**
  1. Given a rejected file with 2 rejected lines, when a new version is created, then the new file
     contains the corrected lines and `file_version = prior + 1`, and the prior file is `Superseded`.
  2. Given a superseded file, when submission is attempted, then the module rejects it with UPR-E-007.
  3. Given a new version with no reason, when creation is attempted, then the module rejects it with
     UPR-E-005.

### 3.5 WPS Submission, Evidence, and Reconciliation

#### UPR-FR-016 — Record WPS submission evidence

- **Priority:** Must
- **Actors:** WPS Officer
- **Statement:** The module shall record, for every WPS file submission, the channel, submission time,
  submitting actor, authority or bank reference, accepted and rejected line counts, accepted amount,
  rejection details, and evidence attachments, and shall make the submission record immutable.
- **Preconditions:** The file is `Released`; the submission channel is configured.
- **Trigger:** Submission to a bank, exchange house, MoHRE portal, CSB platform, or manual upload.
- **Inputs:** File, channel response, evidence attachments.
- **Outcome:** A `WpsSubmission` in `Recorded`, `Accepted`, `PartiallyAccepted`, or `Rejected` status.
- **Rules:** UPR-BR-010, UPR-BR-027
- **Interfaces:** EXT-UPR-CSB-01
- **Acceptance criteria:**
  1. Given a released file with 100 lines and an accepted response for 100 lines, when the submission
     is recorded, then `accepted_line_count = 100`, `rejected_line_count = 0`, and the file becomes
     `Accepted`.
  2. Given a response that rejects 2 lines, when recorded, then the submission is `PartiallyAccepted`,
     the 2 rejection reasons are stored, and the file becomes `Rejected`.
  3. Given a submission with no channel reference and no evidence attachment, when recorded, then the
     module rejects it with UPR-E-025.

#### UPR-FR-017 — Reconcile WPS submission to payroll and bank

- **Priority:** Must
- **Actors:** WPS Officer, Finance and Treasury Controller
- **Statement:** The module shall reconcile the WPS file total, the submitted amount, the bank debits,
  and the payroll net payable, identify differences by employee and amount, require investigation and
  evidence for every difference, and close the obligation only when the reconciliation is signed off.
- **Preconditions:** A submission exists; bank settlement or debit evidence is available.
- **Trigger:** Bank settlement, statement import, or month-end reconciliation.
- **Inputs:** File, submission, bank debits, payroll totals, tolerance.
- **Outcome:** A reconciliation result with matched, unmatched, and short-paid items; sign-off evidence.
- **Rules:** UPR-BR-007, UPR-BR-010, UPR-BR-027
- **Acceptance criteria:**
  1. Given a file total of AED 16,500.00, an accepted amount of AED 16,500.00, and bank debits of
     AED 16,500.00, when reconciled, then the reconciliation is zero and the obligation can be closed.
  2. Given a file total of AED 16,500.00 and bank debits of AED 15,000.00, when reconciled, then the
     difference of AED 1,500.00 is listed by employee and the obligation cannot be closed with
     UPR-E-009.
  3. Given a bank debit for an employee not in the file, when reconciled, then the unmatched debit is
     listed and the reconciliation remains open.

#### UPR-FR-018 — Record partial payment, shortfall, and remediation

- **Priority:** Must
- **Actors:** WPS Officer, UAE Payroll Compliance Officer
- **Statement:** The module shall record the reason for a partial payment or shortfall, the amount
  outstanding, the remediation plan, the responsible actor, the due date of each remediation action,
  and the evidence of completion, and shall update the obligation status when remediation is proven.
- **Preconditions:** The obligation is `OnTimePartial`, `Shortfall`, or `Late`.
- **Trigger:** Payment evidence below total wages due, or a compliance case.
- **Inputs:** Paid amount, outstanding amount, reason, remediation plan, evidence.
- **Outcome:** A remediation record linked to the obligation and compliance case; status becomes
  `Remedied` when the outstanding amount is paid and evidenced.
- **Rules:** UPR-BR-006, UPR-BR-010
- **Acceptance criteria:**
  1. Given total wages due of AED 1,000,000 and AED 830,000 paid, when remediation is recorded with a
     plan to pay AED 170,000 by 2026-07-10, then the outstanding amount is AED 170,000 and the status
     remains `Shortfall`.
  2. Given the remaining AED 170,000 is paid and evidenced on 2026-07-09, when remediation is closed,
     then the status becomes `Remedied` and the historical ratio remains 0.830000 for the due-date test.
  3. Given a remediation plan with no responsible actor or due date, when saved, then the module rejects
     it with UPR-E-025.

### 3.6 WPS Compliance Escalation

#### UPR-FR-019 — Evaluate WPS escalation stages

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, WPS Officer
- **Statement:** The module shall create dated escalation events for day 2, day 5, day 11, day 16, and
  day 21 after the due date when the obligation remains unpaid or below the threshold, apply the
  configured stage conditions and establishment-size conditions, and record the action required and
  evidence.
- **Preconditions:** The obligation is `Shortfall` or `Late` after the due date.
- **Trigger:** Daily monitoring from the due date.
- **Inputs:** Obligation, due date, rule pack, establishment size and sector, payment evidence.
- **Outcome:** `WpsComplianceEvent` records with stage dates, actions, and status.
- **Rules:** UPR-BR-011, UPR-CALC-002
- **Acceptance criteria:**
  1. Given a due date of 2026-07-01 and no payment by 2026-07-02, when escalation is evaluated, then a
     `DAY_2_ALERT` event is created for 2026-07-02.
  2. Given continued non-payment, when the month progresses, then events are created for 2026-07-05,
     2026-07-11, 2026-07-16, and 2026-07-21, each once.
  3. Given an establishment with 20 employees, when the day 16 stage is evaluated, then the
     twenty-five-worker condition is not met and the stage is recorded as not applicable with a reason.

#### UPR-FR-020 — Manage a WPS compliance case

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, Payroll Manager
- **Statement:** The module shall open a compliance case for every shortfall or late obligation, assign
  an owner, track actions and deadlines, record authority correspondence and notices, link the case to
  the obligation and escalation events, and close it only when the payment is remedied and the evidence
  is complete.
- **Preconditions:** A `Shortfall` or `Late` obligation exists.
- **Trigger:** Escalation stage, shortfall assessment, or authority notice.
- **Inputs:** Obligation, escalation events, correspondence, remediation evidence.
- **Outcome:** A compliance case with status, owner, actions, correspondence, and closure evidence.
- **Rules:** UPR-BR-011, UPR-BR-027
- **Acceptance criteria:**
  1. Given a shortfall of AED 170,000, when the case is opened, then it has an owner, a remediation
     deadline, and links to the obligation and day 2 event.
  2. Given a case with an open day 11 action, when closure is attempted, then the module rejects it with
     UPR-E-010.
  3. Given full payment and complete evidence, when the case is closed, then the obligation becomes
     `Remedied` and the closure is written to the audit trail.

---
### 3.7 End-of-Service Benefits

#### UPR-FR-021 — Determine EOSB eligibility and scheme

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, HRS Data Steward
- **Statement:** The module shall determine whether an employee is eligible for statutory EOSB, is
  covered by a pension scheme instead, has elected the Savings Scheme, or has no EOSB entitlement,
  using nationality, contract type, sector, continuous service, and the effective rule pack.
- **Preconditions:** An active employee profile exists with service start date, nationality category,
  contract type, and establishment profile.
- **Trigger:** Hire, service anniversary, classification change, termination, or savings-scheme election.
- **Inputs:** Employee profile, establishment profile, service record, rule pack.
- **Outcome:** An `EosbEntitlement` with scheme `STATUTORY`, `SAVINGS_SCHEME`, `PENSION`, or
  `NOT_APPLICABLE`, and a reason.
- **Rules:** UPR-BR-002, UPR-BR-012
- **Acceptance criteria:**
  1. Given an expatriate full-time private-sector employee with 11 months of continuous service, when
     eligibility is determined, then the module records `NOT_APPLICABLE` with reason
     `LESS_THAN_ONE_YEAR` and raises no accrual.
  2. Given the same employee at 12 months of continuous service, when eligibility is determined, then
     `scheme = STATUTORY` and monthly accrual starts from the first full month after eligibility.
  3. Given a UAE national covered by GPSSA, when eligibility is determined, then `scheme = PENSION` and
     the module does not create a statutory EOSB accrual.
  4. Given an eligible employee whose employer has enrolled them in the Savings Scheme with an
     election date of 2026-07-01, when eligibility is determined, then `scheme = SAVINGS_SCHEME` from
     that date and the pre-election entitlement is preserved.

#### UPR-FR-022 — Calculate EOSB entitlement at a date

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, Internal Auditor
- **Statement:** The module shall calculate the EOSB entitlement at a date from the last basic wage,
  continuous service, 21 days per year for the first five years, 30 days per year thereafter,
  pro-rata service for the partial year, unpaid-absence exclusion, and the two-year cap.
- **Preconditions:** An `EosbEntitlement` in `Provisional` or `Confirmed` exists; basic wage and service
  dates are present.
- **Trigger:** Monthly accrual, termination, audit recalculation, or a rule-pack change impact run.
- **Inputs:** Basic wage, total wage, service start and end, unpaid-absence days, rule pack.
- **Outcome:** Accrued days, accrued amount, cap amount, and capped amount with calculation evidence.
- **Rules:** UPR-BR-013, UPR-BR-026, UPR-CALC-003
- **Acceptance criteria:**
  1. Given a basic wage of AED 12,000 and exactly 5 years of service (1,825 service days), when the entitlement is
     calculated, then the daily basic wage is AED 394.520548, the entitlement is 105 days, and the
     amount is AED 41,424.66.
  2. Given the same wage and exactly 6 years of service (2,190 service days), when calculated, then the entitlement is
     135 days and the amount is AED 53,260.27.
  3. Given 5 years, 7 months, and 12 days of service, when calculated, then the post-five-year band
     contributes 18.246575 days, total days are 123.246575, and the amount is AED 48,623.31.
  4. Given a basic wage of AED 60,000, total wage of AED 75,000, and 40 years of service (14,600 service
     days), when calculated, then the uncapped amount is AED 2,278,356.16 and the capped amount is AED 1,800,000.00.
  5. Given a service end date before the service start date, when the entitlement is calculated, then
     the module rejects it with UPR-E-013.

#### UPR-FR-023 — Accrue EOSB monthly and hand off to payroll

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, Payroll Manager
- **Statement:** The module shall calculate a monthly EOSB accrual for each eligible employee,
  remeasure the entitlement when the basic wage changes, post the movement to a period accrual record,
  and hand the accrual amount to PYR as a payroll accrual input without creating a journal.
- **Preconditions:** A committed payroll run exists; the entitlement is `Provisional` or `Confirmed`.
- **Trigger:** Payroll run commitment or month-end accrual.
- **Inputs:** Prior closing balance, entitlement at period end, settlements in the period, payroll run.
- **Outcome:** An `EosbAccrual` with opening, accrual, settlements, closing, and handoff status.
- **Rules:** UPR-BR-012, UPR-BR-027
- **Interfaces:** EXT-UPR-PYR-01
- **Acceptance criteria:**
  1. Given an opening balance of AED 20,000, an entitlement at period end of AED 25,000, and no
     settlement, when the accrual is calculated, then `accrual_amount = AED 5,000.00` and
     `closing_balance = AED 25,000.00`.
  2. Given a basic-wage increase that raises the entitlement by AED 2,500 more than the normal monthly
     movement, when the accrual is recalculated, then the remeasurement is included in
     `accrual_amount` and the reason is recorded.
  3. Given a second accrual for the same employee and payroll period, when created, then the module
     rejects it with UPR-E-014.

#### UPR-FR-024 — Calculate EOSB on termination

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, Payroll Manager
- **Statement:** The module shall calculate the EOSB settlement at termination using the last basic
  wage, service to the termination date, the applicable bands and cap, the termination reason, and
  only permitted offsets with legal basis, and shall record the result in `EosbSettlement`.
- **Preconditions:** The employee is `Ended`; the entitlement is `Confirmed`; the termination reason and
  date are evidenced.
- **Trigger:** Termination, resignation, contract end, dismissal, death, or mutual agreement.
- **Inputs:** Entitlement, termination date and reason, basic wage, permitted offsets, rule pack.
- **Outcome:** An `EosbSettlement` with gross EOSB, cap, payable, permitted offsets, and net EOSB.
- **Rules:** UPR-BR-012, UPR-BR-013, UPR-BR-014, UPR-CALC-004
- **Acceptance criteria:**
  1. Given 6 years of service and a basic wage of AED 12,000, when the settlement is calculated, then
     `gross_eosb = AED 53,260.27`, and with AED 3,000 of permitted offsets the `net_eosb` is
     AED 50,260.27.
  2. Given a resignation after 4 years of service, when the settlement is calculated, then no
     resignation-reduction factor is applied and the full statutory amount is payable.
  3. Given a proposed offset with no legal basis or evidence, when the settlement is calculated, then
     the module rejects the offset with UPR-E-015 and keeps the gross EOSB unchanged.

#### UPR-FR-025 — Administer the Savings Scheme alternative

- **Priority:** Should
- **Actors:** UAE Payroll Compliance Officer, HRS Data Steward
- **Statement:** The module shall record an employee's Savings Scheme election, calculate and preserve
  the statutory entitlement accrued before the election date, stop statutory accrual from the election
  date, and record fund contributions as separate evidence without treating them as EOSB.
- **Preconditions:** The employer participates in the scheme; the employee is eligible; the election is
  evidenced and approved.
- **Trigger:** Employee election, employer enrollment, or a change to the scheme.
- **Inputs:** Election date, fund reference, pre-election entitlement, contribution schedule.
- **Outcome:** The entitlement becomes `TransferredToSavings`; the pre-election amount is preserved; a
  separate savings contribution record is retained.
- **Rules:** UPR-BR-015
- **Acceptance criteria:**
  1. Given an entitlement of AED 40,000 on 2026-06-30 and an election effective 2026-07-01, when the
     election is recorded, then the pre-election amount is AED 40,000.00, statutory accrual stops on
     2026-07-01, and the status is `TransferredToSavings`.
  2. Given a savings contribution of AED 2,000 in July 2026, when recorded, then it is shown separately
     from EOSB and does not reduce or increase the pre-election entitlement.
  3. Given an election without employee evidence or employer approval, when recorded, then the module
     rejects it with UPR-E-025.

### 3.8 GPSSA and ADPF Pension Contributions

#### UPR-FR-026 — Determine pension eligibility, authority, and track

- **Priority:** Must
- **Actors:** Pension Administrator, HRS Data Steward
- **Statement:** The module shall determine whether a UAE or GCC national is covered by GPSSA, ADPF,
  or the GCC extension programme, whether the legacy 20% track, the new-entrant 26% track, or the configured GCC extension track applies,
  and whether the private or public sector split applies, using registration date, employer emirate, employer sector, and the effective rule pack.
- **Preconditions:** The employee's nationality and pension registration data are present; the
  establishment has an emirate and pension authority.
- **Trigger:** Hire, pension registration, transfer between authorities, sector change, or rule-pack
  activation.
- **Inputs:** Employee profile, establishment profile, registration date, authority rules.
- **Outcome:** A pension applicability result with `authority`, `track`, `sector`, and effective dates.
- **Rules:** UPR-BR-016
- **Acceptance criteria:**
  1. Given a UAE national first registered with GPSSA in 2024 in a Dubai private-sector establishment,
     when eligibility is determined, then `authority = GPSSA`, `track = NEW_26`, and
     `sector = PRIVATE`.
  2. Given a UAE national registered with GPSSA in 2018, when eligibility is determined, then
     `track = LEGACY_20`.
  3. Given a UAE national employed in Abu Dhabi, when eligibility is determined, then
     `authority = ADPF` and the ADPF parameter set applies.
  4. Given a GCC national registered through the GCC extension programme, when eligibility is
     determined, then `authority = GCC_EXTENSION`, `track = GCC_CONFIGURED`, and the GCC extension
     parameter set applies.
  5. Given a UAE national whose registration date is missing, when eligibility is determined, then the
     module rejects the result with UPR-E-016 and does not default to a track.

#### UPR-FR-027 — Calculate pension contributions and the authority split

- **Priority:** Must
- **Actors:** Pension Administrator, Finance and Treasury Controller
- **Statement:** The module shall calculate the monthly pension contribution on the capped pensionable
  salary, apply the legacy 20%, new-entrant 26%, or configured GCC extension rates, split the amount between employee, employer,
  and government according to the authority, track, and sector, and record the government 2.5%
  private-sector subsidy where it applies.
- **Preconditions:** Pension eligibility and track are determined; pensionable salary is present; the
  rule pack is effective.
- **Trigger:** Monthly pension assessment, joiner, leaver, salary change, or retroactive adjustment.
- **Inputs:** Pensionable salary, authority, track, sector, rates, cap, proration factor.
- **Outcome:** A `GpssaContribution` with employee, employer, government, and total amounts.
- **Rules:** UPR-BR-017, UPR-BR-018, UPR-CALC-005
- **Acceptance criteria:**
  1. Given a legacy private-sector employee with a pensionable salary of AED 30,000, when the
     contribution is calculated, then the total is AED 6,000.00: employee AED 1,500.00, employer
     AED 3,750.00, and government AED 750.00.
  2. Given a new-entrant private-sector employee with a pensionable salary of AED 30,000, when
     calculated, then the total is AED 7,800.00: employee AED 3,300.00, employer AED 4,500.00, and
     government AED 0.00.
  3. Given a new-entrant private-sector employee with a pensionable salary of AED 15,000, when
     calculated using the baseline funding split, then the total is AED 3,900.00: employee
     AED 1,650.00, employer cash share AED 1,875.00, and government AED 375.00 paid on the employer's
     behalf (see UPR-OQ-006).
  4. Given a new-entrant private-sector employee with a pensionable salary of AED 80,000, when
     calculated, then the pensionable salary is capped at AED 70,000.00 and the total is AED 18,200.00:
     employee AED 7,700.00, employer AED 10,500.00, and government AED 0.00.
  5. Given rates whose employee, employer, and government shares sum to 20.1% on the legacy track, when
     the contribution is calculated, then the module rejects it with UPR-E-017.

#### UPR-FR-028 — Prorate and adjust pension contributions

- **Priority:** Must
- **Actors:** Pension Administrator
- **Statement:** The module shall prorate a contribution for a joiner or leaver by the contributed days
  in the month, apply the correct wage basis for the joiner, calculate retroactive differences when a
  salary change is backdated, and record an adjustment linked to the original contribution.
- **Preconditions:** The contribution month, join or leave date, and wage basis are known.
- **Trigger:** Join, leave, backdated salary change, authority correction, or retroactive registration.
- **Inputs:** Contribution month, days contributed, pensionable salary, prior contribution, adjustment
  reason.
- **Outcome:** A prorated or adjusted `GpssaContribution` with a factor and a link to the original.
- **Rules:** UPR-BR-017, UPR-BR-019, UPR-CALC-006
- **Acceptance criteria:**
  1. Given a legacy private-sector joiner on 2026-06-16 with a pensionable salary of AED 30,000, when
     the June contribution is calculated, then the factor is 15/30 = 0.500000, the total is
     AED 3,000.00, and the split is AED 750.00 / AED 1,875.00 / AED 375.00.
  2. Given a legacy private-sector leaver on 2026-06-10 with the same salary, when the June
     contribution is calculated, then the factor is 10/30 = 0.333333, the total is AED 2,000.00, and
     the split is AED 500.00 / AED 1,250.00 / AED 250.00.
  3. Given a salary increase from AED 30,000 to AED 33,000 effective 2026-01-01 but processed in June
     2026, when the retroactive adjustment is calculated, then the monthly difference is AED 600.00,
     the five-month difference is AED 3,000.00, and the split is AED 750.00 / AED 1,875.00 /
     AED 375.00.
  4. Given 31 contributed days in a 30-day month, when the contribution is calculated, then the module
     rejects the factor with UPR-E-017.

#### UPR-FR-029 — Prepare the pension filing and payment evidence

- **Priority:** Must
- **Actors:** Pension Administrator, Finance and Treasury Controller
- **Statement:** The module shall assemble the monthly filing per establishment, authority, and
  contribution month from the approved contributions, validate that filing totals equal the sum of
  contributions, record the filing and payment references, and reconcile the accepted filing to the
  payment.
- **Preconditions:** All contributions for the month are `Assessed`; the filing due date is known; the
  rule pack is effective.
- **Trigger:** Monthly filing cycle or an authority-requested correction.
- **Inputs:** Contributions, establishment, authority, filing due date, payment evidence.
- **Outcome:** A `GpssaFiling` in `Validated`, `Approved`, `Filed`, `Accepted`, `Paid`, `Reconciled`,
  or `Closed`, with evidence.
- **Rules:** UPR-BR-017, UPR-BR-019
- **Acceptance criteria:**
  1. Given three contributions totalling AED 12,000.00, when the filing is assembled, then
     `contribution_count = 3`, `total_amount = AED 12,000.00`, and the filing can be validated.
  2. Given a filing total of AED 12,000.00 and a contribution register total of AED 11,999.99, when
     validated, then the module rejects the filing with UPR-E-018.
  3. Given an accepted filing with a payment reference for AED 12,000.00, when reconciled, then the
     filing becomes `Reconciled` and the evidence pack is complete.

### 3.9 Involuntary Loss of Employment

#### UPR-FR-030 — Determine ILOE eligibility and exemption

- **Priority:** Must
- **Actors:** ILOE Administrator, HRS Data Steward
- **Statement:** The module shall determine whether an employee is eligible for ILOE or falls within a
  configured exemption category, and shall require evidence for every exemption.
- **Preconditions:** The employee has an active classification and a work permit status.
- **Trigger:** Hire, contract change, status change, or annual policy renewal.
- **Inputs:** Nationality, contract type, work permit, age, pensioner status, ownership status, rule
  pack.
- **Outcome:** An `IloeEnrollment` with status `Pending`, `Active`, or `Exempt` and a reason.
- **Rules:** UPR-BR-020
- **Acceptance criteria:**
  1. Given a private-sector employee with a basic wage of AED 12,000 and a valid work permit, when
     eligibility is determined, then `status = Pending`, `category = A`, and enrollment is required.
  2. Given an owner of the employing company, when eligibility is determined, then `status = Exempt`
     with reason `INVESTOR_OWNER` and no premium is assessed.
  3. Given a domestic worker, a temporary-contract worker, an employee under 18, or a pensioner who
     rejoins, when eligibility is determined, then the configured exemption applies and evidence is
     required.
  4. Given an exemption with no evidence reference, when eligibility is determined, then the module
     rejects it with UPR-E-002.

#### UPR-FR-031 — Calculate ILOE premium and VAT

- **Priority:** Must
- **Actors:** ILOE Administrator, Payroll Manager
- **Statement:** The module shall determine the ILOE category from the basic wage threshold, calculate
  the monthly or annual base premium, add VAT at the configured rate, apply the configured payer policy,
  and record the employee and employer cost shares.
- **Preconditions:** The enrollment is `Active` or `Pending`; the basic wage is present; the VAT rate is
  configured.
- **Trigger:** Enrollment, renewal, monthly premium assessment, or category change.
- **Inputs:** Basic wage, category threshold, category premium, VAT rate, payer policy.
- **Outcome:** An `IloePremium` with base premium, VAT, total, and payer.
- **Rules:** UPR-BR-021, UPR-CALC-007
- **Acceptance criteria:**
  1. Given a Category A employee with a basic wage of AED 12,000, when the monthly premium is
     calculated, then the base premium is AED 5.00, VAT is AED 0.25, and the total is AED 5.25.
  2. Given the same employee paying annually, when the annual premium is calculated, then the base
     premium is AED 60.00, VAT is AED 3.00, and the total is AED 63.00.
  3. Given a Category B employee with a basic wage of AED 25,000, when the monthly premium is
     calculated, then the base premium is AED 10.00, VAT is AED 0.50, the total is AED 10.50, and the
     annual total is AED 126.00.
  4. Given an employer-pays policy, when the premium is assessed, then the employer bears the total and
     the employee cost is AED 0.00 with the policy recorded.
  5. Given an exempt employee, when a premium is assessed, then the module rejects it with UPR-E-020.

#### UPR-FR-032 — Record ILOE enrollment, renewal, and lapse

- **Priority:** Must
- **Actors:** ILOE Administrator
- **Statement:** The module shall record the ILOE policy number, category, policy period, premium,
  payer, renewal date, lapse, and cancellation, and shall alert the administrator before expiry and
  after a missed premium.
- **Preconditions:** Eligibility is determined; the employee is not exempt.
- **Trigger:** Enrollment, policy renewal, non-payment, termination, or exemption change.
- **Inputs:** Policy reference, period, premium, payment evidence, lapse notice.
- **Outcome:** Enrollment status transitions with evidence; premiums stop on cancellation.
- **Rules:** UPR-BR-020, UPR-BR-021
- **Acceptance criteria:**
  1. Given a new enrollment effective 2026-07-01 for one year, when activated, then
     `policy_end_date = 2027-06-30` and monthly premiums start in July 2026.
  2. Given no premium payment for the configured grace period, when the lapse is recorded, then the
     status is `Lapsed`, further premiums stop, and an alert is raised.
  3. Given a termination effective 2026-08-31, when the enrollment is cancelled, then no premium is
     assessed for September 2026 and the claim evidence is retained.

#### UPR-FR-033 — Prepare ILOE claim evidence

- **Priority:** Could
- **Actors:** ILOE Administrator, HRS Data Steward
- **Statement:** The module shall produce, for an eligible involuntary termination, a claim evidence
  pack containing the termination reason, service dates, basic-wage history for the last six months,
  ILOE contribution history, and the calculated benefit reference, without submitting the claim on the
  employee's behalf.
- **Preconditions:** The termination is involuntary and evidenced; the employee was enrolled and
  contributions are recorded.
- **Trigger:** Employee request or termination processing.
- **Inputs:** Termination record, wage history, enrollment, premium history, rule pack.
- **Outcome:** A claim evidence pack with the 60% average-basic-salary calculation and the applicable
  monthly and aggregate caps.
- **Rules:** UPR-BR-021
- **Acceptance criteria:**
  1. Given a six-month average basic wage of AED 8,000, when the benefit reference is calculated, then
     the monthly reference is AED 4,800.00, within the Category A cap of AED 10,000.00.
  2. Given a resignation, when claim evidence is requested, then the module marks the termination as
     not eligible for an ILOE claim and does not produce a benefit reference.
  3. Given a missing premium month in the contribution history, when the pack is requested, then the
     module lists the gap and marks the pack incomplete.

---
### 3.10 Emiratisation

#### UPR-FR-034 — Capture the semi-annual Emiratisation snapshot

- **Priority:** Must
- **Actors:** Emiratisation Officer, HRS Data Steward
- **Statement:** The module shall capture, at the configured semi-annual snapshot dates, the
  establishment's total headcount, skilled-job count, Emirati skilled-job count, and the supporting
  employee list, and shall calculate the Emirati percentage in skilled jobs.
- **Preconditions:** The establishment is active; employee classifications and job-skill levels are
  available for the snapshot date.
- **Trigger:** 30 June and 31 December snapshot cycles, or an authority-requested correction.
- **Inputs:** Employee classification, job-skill mapping, establishment profile, rule pack.
- **Outcome:** An `EmiratisationSnapshot` in `Draft` or `Calculated` with counts and percentage.
- **Rules:** UPR-BR-022
- **Acceptance criteria:**
  1. Given 1,000 employees, 800 skilled jobs, and 80 Emirati employees in skilled jobs, when the
     snapshot is captured, then `emirati_percentage = 0.100000` because the denominator is the
     skilled-job count, and a 10% target produces a gap of zero.
  2. Given the same establishment with 64 Emirati employees in 800 skilled jobs, when captured, then
     the percentage is 0.080000 and the gap against a 10% target is 16 positions.
  3. Given an employee with `job_skill_level = NOT_CLASSIFIED`, when the snapshot is captured, then the
     employee is excluded from the skilled-job count and listed as a classification exception.

#### UPR-FR-035 — Calculate the Emiratisation target and gap

- **Priority:** Must
- **Actors:** Emiratisation Officer, Payroll Manager
- **Statement:** The module shall calculate the applicable target percentage for the snapshot period
  from the effective-dated target table, convert it into a target headcount, calculate the gap against
  the Emirati skilled-job count, and apply the 20–49 employee sector variant where configured.
- **Preconditions:** An approved or calculated snapshot exists; the establishment category is known.
- **Trigger:** Snapshot calculation, target-table change, or contribution projection.
- **Inputs:** Snapshot, target table, establishment category, rule pack.
- **Outcome:** `target_percentage`, `target_count`, and `gap_count` on the snapshot.
- **Rules:** UPR-BR-022, UPR-CALC-008
- **Acceptance criteria:**
  1. Given 800 skilled jobs, 64 Emirati employees, and a 2026 target of 10%, when the target is
     calculated, then `target_count = 80`, `gap_count = 16`, and the current percentage is 0.080000.
  2. Given the 30 June 2026 semi-annual milestone of 9%, when calculated, then `target_count = 72`
     and `gap_count = 8`.
  3. Given an establishment with 30 employees in a covered sector, when the category is applied, then
     the 20–49 variant applies and the 50+ percentage target is not used.
  4. Given a snapshot year with no effective target row, when the target is calculated, then the module
     rejects it with UPR-E-022.

#### UPR-FR-036 — Calculate Emiratisation contributions and fines

- **Priority:** Must
- **Actors:** Emiratisation Officer, Finance and Treasury Controller
- **Statement:** The module shall calculate the monthly contribution for each missing Emirati position
  in a 50+ establishment, calculate the applicable annual contribution for a covered 20–49
  establishment, record the rate and effective period, and separately record any fine or penalty
  evidence without adjudicating it.
- **Preconditions:** The snapshot is `Approved` or `Filed`; the contribution rate is effective.
- **Trigger:** Monthly contribution cycle, semi-annual assessment, or authority notice.
- **Inputs:** Snapshot gap, contribution rate, establishment category, rule pack.
- **Outcome:** An `EmiratisationContribution` with missing positions, rate, amount, and status.
- **Rules:** UPR-BR-023, UPR-CALC-009
- **Acceptance criteria:**
  1. Given a gap of 16 positions and a monthly rate of AED 10,000 per position, when the contribution
     is calculated, then the monthly amount is AED 160,000.00.
  2. Given a gap of 20 positions and a monthly rate of AED 10,000, when calculated, then the amount is
     AED 200,000.00.
  3. Given a covered 20–49 establishment with one missed national and a 2025 annual rate of
     AED 108,000, when calculated, then the contribution is AED 108,000.00 for the year.
  4. Given a rate that is not effective for the calculation month, when calculation is attempted, then
     the module rejects it with UPR-E-022.

#### UPR-FR-037 — Produce Nafis and Emiratisation evidence

- **Priority:** Should
- **Actors:** Emiratisation Officer, Internal Auditor
- **Statement:** The module shall produce an evidence pack supporting the Emiratisation position,
  including the snapshot employee list, skilled-job classification, Emirati headcount, salary
  evidence, vacancy and training evidence references, and the contribution calculation.
- **Preconditions:** An approved snapshot and contribution assessment exist.
- **Trigger:** Semi-annual filing, Nafis reporting, audit, or authority request.
- **Inputs:** Snapshot, contribution, employee list, vacancy and training evidence.
- **Outcome:** A reproducible evidence pack with source references and exception list.
- **Rules:** UPR-BR-022, UPR-BR-027
- **Acceptance criteria:**
  1. Given an approved snapshot with 64 Emirati skilled employees, when the pack is produced, then it
     lists 64 employees, the 16-position gap, and the monthly contribution.
  2. Given a missing salary evidence reference for one employee, when the pack is produced, then the
     employee is listed as an exception and the pack is marked incomplete.
  3. Given a request for the prior semi-annual period, when the pack is produced, then it uses the
     snapshot and rule pack that were effective for that period.

### 3.11 Final Settlement

#### UPR-FR-038 — Assemble the final settlement

- **Priority:** Must
- **Actors:** UAE Payroll Compliance Officer, Payroll Manager
- **Statement:** The module shall assemble a final settlement from the EOSB settlement, unpaid salary,
  leave payout, notice pay, other contractual entitlements, permitted deductions, loans, and statutory
  adjustments, and shall calculate the net amount in AED.
- **Preconditions:** The employee is terminated; payroll has final unpaid salary and leave data; the
  EOSB settlement is calculated.
- **Trigger:** Termination processing or final payroll run.
- **Inputs:** EOSB settlement, unpaid salary, leave days and rate, notice, other entitlements,
  deductions, loan balances.
- **Outcome:** A `FinalSettlement` in `Calculated` with component amounts and net.
- **Rules:** UPR-BR-024, UPR-CALC-010
- **Acceptance criteria:**
  1. Given an EOSB component of AED 53,260.27 with no EOSB-specific offset, leave payout of
     AED 4,931.51, notice pay of AED 14,794.52, no other entitlements, and deductions of AED 4,479.45,
     when assembled, then the net is AED 68,506.85.
  2. Given a loan balance of AED 3,000.00 and unpaid leave of 3 days at AED 493.150685, when assembled,
     then the deductions are AED 4,479.45 and the deduction types are itemised.
  3. Given a settlement with no EOSB component for a statutory-eligible employee, when assembled, then
     the module raises UPR-E-013.

#### UPR-FR-039 — Validate final settlement components and offsets

- **Priority:** Must
- **Actors:** Payroll Manager, Finance and Treasury Controller
- **Statement:** The module shall validate that every component is supported by evidence, that every
  deduction is permitted by the rule pack, that the EOSB is not reduced below the statutory amount
  except through a legally permitted offset, that the net is not negative without recovery approval,
  and that the approver is not the preparer.
- **Preconditions:** A `Calculated` final settlement exists.
- **Trigger:** Review or approval.
- **Inputs:** Settlement components, evidence, permitted deduction list, approvals.
- **Outcome:** Validation result; the settlement moves to `Reviewed` or is rejected with itemised
  errors.
- **Rules:** UPR-BR-024, UPR-BR-027
- **Acceptance criteria:**
  1. Given a settlement with a permitted loan deduction and a permitted unpaid-leave deduction, when
     validated, then it moves to `Reviewed`.
  2. Given a deduction for damage without a legal basis or evidence, when validated, then the module
     rejects it with UPR-E-015.
  3. Given a negative net of AED 1,000.00 without a recovery approval, when validated, then the module
     rejects it with UPR-E-023.

#### UPR-FR-040 — Issue the final settlement statement and payment handoff

- **Priority:** Must
- **Actors:** Payroll Manager, Finance and Treasury Controller
- **Statement:** The module shall issue an immutable final settlement statement, record the payment
  method and reference, hand the payment instruction to PYR or CSB, and close the settlement only when
  payment evidence is recorded.
- **Preconditions:** The settlement is `Approved`.
- **Trigger:** Approval or payment execution.
- **Inputs:** Approved settlement, payment method, payment reference, delivery evidence.
- **Outcome:** A `FinalSettlement` in `Paid` or `Closed` with statement reference and evidence.
- **Rules:** UPR-BR-024, UPR-BR-027
- **Interfaces:** EXT-UPR-PYR-01, EXT-UPR-CSB-01
- **Acceptance criteria:**
  1. Given an approved settlement of AED 68,506.85 paid by bank transfer, when the payment reference is
     recorded, then the status is `Paid` and the statement reference is present.
  2. Given a settlement paid by WPS, when the WPS line is included in the wage-month file, then the
     settlement is linked to the WPS file and not double-counted in the wage obligation.
  3. Given an approved settlement with no payment evidence, when closure is attempted, then the module
     rejects it with UPR-E-025.

### 3.12 Controls, Manual Filing, and Audit

#### UPR-FR-041 — Enforce segregation of duties and approvals

- **Priority:** Must
- **Actors:** Payroll Manager, UAE Payroll Compliance Officer, Finance and Treasury Controller, Legal
  and Regulatory Reviewer
- **Statement:** The module shall enforce the configured segregation-of-duties pairs and approval
  matrix for WPS file release, final settlement approval, rule-pack activation, filing approval, and
  manual evidence, and shall record every decision with actor, role, timestamp, policy, and reason.
- **Preconditions:** The relevant object is in an approval-requiring state; the approval policy is
  effective.
- **Trigger:** Approval, rejection, release, or override.
- **Inputs:** Object, actor, role, policy, decision, reason.
- **Outcome:** Approval evidence; the object moves to the next state or is rejected.
- **Rules:** UPR-BR-008, UPR-BR-027
- **Acceptance criteria:**
  1. Given a WPS file prepared by actor A, when actor A attempts approval, then the module rejects it
     with UPR-E-024.
  2. Given a final settlement above the configured threshold, when only one approver has approved,
     then the settlement cannot move to `Approved`.
  3. Given a rule pack submitted for activation, when the legal reviewer and payroll manager have both
     approved, then activation is allowed and both decisions are recorded.

#### UPR-FR-042 — Export manual filing and payment packs

- **Priority:** Must
- **Actors:** WPS Officer, Pension Administrator, ILOE Administrator, Emiratisation Officer
- **Statement:** The module shall produce, when an integrated authority or bank channel is unavailable,
  a manual filing or payment pack for WPS, GPSSA/ADPF, ILOE, Emiratisation, or final settlement,
  containing the business content, control totals, approval evidence, and a record for the external
  reference and confirmation.
- **Preconditions:** The underlying assessment is approved; the manual mode is permitted by policy.
- **Trigger:** Channel outage, absence of an integration, authority request, or a pilot entity.
- **Inputs:** Assessment, file, control totals, approvals, channel configuration.
- **Outcome:** An export pack and a manual evidence record with external reference, date, actor, and
  attachment.
- **Rules:** UPR-BR-027
- **Acceptance criteria:**
  1. Given a WPS file that cannot be submitted through CSB, when the manual pack is produced, then it
     contains the file lines, control totals, approval evidence, and a blank external-reference record.
  2. Given a manual GPSSA filing confirmed with reference `GPSSA-2026-07-001`, when the evidence is
     recorded, then the filing can move to `Filed` and the reference is immutable.
  3. Given a manual pack with no approval evidence, when export is attempted, then the module rejects
     it with UPR-E-025.

#### UPR-FR-043 — Perform a compliance audit sample and recalculation

- **Priority:** Should
- **Actors:** Internal Auditor, UAE Payroll Compliance Officer
- **Statement:** The module shall select a compliance sample by establishment, wage month, statutory
  scheme, and employee, recalculate the sampled assessments from the recorded inputs and rule pack,
  compare the result with the original, and record the sample, variance, and conclusion.
- **Preconditions:** Assessments and their input snapshots are retained; the auditor has view access.
- **Trigger:** Monthly control, quarterly audit, or authority inquiry.
- **Inputs:** Sample criteria, assessments, input snapshots, rule pack.
- **Outcome:** An audit sample record with original amount, recalculated amount, variance, and
  conclusion.
- **Rules:** UPR-BR-013, UPR-BR-017, UPR-BR-022, UPR-BR-026
- **Acceptance criteria:**
  1. Given a sample of 25 WPS lines, when recalculated, then every line's net wage and the file total
     match the original within AED 0.00.
  2. Given a sample EOSB recalculation that differs by AED 0.02, when recorded, then the variance is
     reported and the assessment is flagged for review.
  3. Given a sample with a missing input snapshot, when recalculated, then the sample is marked
     incomplete and the auditor is informed which input is missing.

---
## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| UPR-BR-001 | An employee has exactly one active UAE classification on any date; a new classification closes the prior version the day before its effective date. | All employees | On save and on every assessment | UPR-E-001 |
| UPR-BR-002 | UAE and GCC nationals covered by a pension scheme are not statutory EOSB beneficiaries; expatriates are not pension contributors. | All employees | On classification and assessment | UPR-E-001 |
| UPR-BR-003 | An employee or establishment is excluded from WPS, or exempt from ILOE, only when the rule pack defines the category and evidence is attached and approved. | WPS and ILOE | On classification and file release | UPR-E-002 |
| UPR-BR-004 | The WPS wage month is the preceding Gregorian month; the due date is the first day of the following Gregorian month; no grace period applies and the due date is not moved for weekends or holidays. | WPS | Obligation creation | UPR-E-003 |
| UPR-BR-005 | The WPS payable wage is the wage due after lawful deductions and unpaid-absence adjustments; the 85% test compares on-time credits with total WPS payable wages of eligible employees. | WPS | Obligation assessment | UPR-E-009 |
| UPR-BR-006 | Passing the 85% test does not waive unpaid wages; the unpaid balance remains an employee-level obligation and must be remediated. | WPS | Obligation assessment and closure | UPR-E-009 |
| UPR-BR-007 | A WPS file is releasable only when its line count and control totals equal the file lines and reconcile to the payroll net payable within the configured tolerance. | WPS files | Validation and release | UPR-E-004 |
| UPR-BR-008 | A WPS file requires two independent approvals and a separate releaser; the preparer cannot approve or release the same file. | WPS files | Approval and release | UPR-E-024 |
| UPR-BR-009 | A released WPS file is immutable; a correction creates a new version with a reason and approval, and the prior version is superseded. | WPS files | Release and correction | UPR-E-007 |
| UPR-BR-010 | Every WPS submission is recorded with channel, reference, accepted and rejected counts, amount, and evidence; the submission record is immutable. | WPS submissions | Submission | UPR-E-008 |
| UPR-BR-011 | WPS escalation stages are dated from the due date using the configured offsets and are created once per stage; closure requires remediation and complete evidence. | WPS compliance | Daily monitoring and case closure | UPR-E-010 |
| UPR-BR-012 | Statutory EOSB requires an expatriate full-time private-sector employee with at least one year of continuous service; service excludes unpaid absence and the entitlement is pro-rata after the first year. | EOSB | Eligibility and settlement | UPR-E-013 |
| UPR-BR-013 | EOSB is calculated on the last basic wage, at 21 days per year for the first five years and 30 days per year thereafter, with the partial year pro-rated, and is capped at the configured two-year amount. | EOSB | Accrual and settlement | UPR-E-013 |
| UPR-BR-014 | Resignation does not reduce the EOSB rate; forfeiture or reduction requires a legal basis, evidence, and approval. | EOSB | Termination | UPR-E-013 |
| UPR-BR-015 | A Savings Scheme election preserves the statutory entitlement accrued before the election date and stops statutory accrual from that date; fund contributions are not EOSB. | EOSB | Election and monthly accrual | UPR-E-002 |
| UPR-BR-016 | Pension applies to UAE nationals covered by GPSSA or ADPF and to eligible GCC nationals; the authority, legacy 20% track, new-entrant 26% track, or configured GCC extension track, and the private or public sector are determined from registration date, emirate, and rule pack. | GPSSA/ADPF | Eligibility | UPR-E-016 |
| UPR-BR-017 | Pension is calculated on pensionable salary capped at the authority's monthly maximum; the private-sector GPSSA wage is fixed at the January salary for the year unless a retroactive change applies. | GPSSA/ADPF | Monthly contribution | UPR-E-017 |
| UPR-BR-018 | Legacy 20% and new-entrant 26% contributions are split between employee, employer, and government; for new-entrant private-sector salaries below the configured threshold, the 2.5% government share is recorded in place of the employer share. | GPSSA/ADPF | Monthly contribution | UPR-E-017 |
| UPR-BR-019 | Pension contributions are prorated by contributed days, retroactive differences are calculated on the wage difference and linked to the original contribution, and a filing is valid only when its totals equal the contribution register. | GPSSA/ADPF | Join, leave, retro, filing | UPR-E-018 |
| UPR-BR-020 | ILOE applies to eligible private and federal employees; investors who own the company, domestic workers, temporary-contract workers, juveniles under 18, and pensioners who rejoin are exempt with evidence. | ILOE | Eligibility | UPR-E-019 |
| UPR-BR-021 | The ILOE premium is AED 5 plus VAT for a basic wage at or below the configured threshold and AED 10 plus VAT above it; benefit evidence uses 60% of the six-month average basic salary, subject to the monthly, three-month claim, and twelve-month aggregate caps. | ILOE | Premium and claim evidence | UPR-E-020 |
| UPR-BR-022 | Emiratisation applies to establishments with 50 or more employees and, in covered sectors, 20–49 employees; the target is measured on skilled jobs with a 2% annual and 1% semi-annual increase, reaching the configured target by 2026. | Emiratisation | Semi-annual snapshot | UPR-E-021 |
| UPR-BR-023 | The Emiratisation contribution is charged per missing position per month at the effective rate; the 20–49 sector variant uses the configured annual amount per missed national. | Emiratisation | Monthly and semi-annual assessment | UPR-E-022 |
| UPR-BR-024 | A final settlement equals the sum of EOSB, unpaid salary, leave payout, notice pay, and other entitlements, less permitted deductions; the net cannot be negative without a recovery approval, and EOSB cannot be reduced without a legal basis. | Final settlement | Calculation and approval | UPR-E-023 |
| UPR-BR-025 | A rule pack must be approved, legally reviewed, and effective for the assessment date; active packs for the same jurisdiction may not overlap and must not leave a gap for an applicable assessment. | Rule packs | Activation and assessment | UPR-E-011, UPR-E-012 |
| UPR-BR-026 | Monetary results are rounded to AED minor units with half-up rounding at the final component; intermediate amounts carry at least six decimal places and rates at least twelve significant digits. | All calculations | Every calculation | UPR-E-023 |
| UPR-BR-027 | Statutory evidence is immutable, retained for the configured period, and sufficient to reproduce the calculation, filing, payment, and approval. | All evidence | Creation, correction, retention | UPR-E-025 |
| UPR-BR-028 | UPR never creates, sends, reverses, or accepts a journal entry; every payroll liability is posted by PYR. A UPR artifact is evidence, not an accounting entry. | All | Every business event | UPR-E-024 |

### 4.2 Calculation Rules

#### 4.2.1 Money, rates, and rounding *(shared definition, locally restated)*

- Amounts are exact decimal strings with an ISO 4217 currency; the UAE functional and payment currency is
  AED, with two minor units. Amounts in another currency are converted to AED by PYR, which supplies the
  AED equivalent and the rate used; UPR validates and stores both.
- Internal calculation precision is at least six decimal places for amounts and twelve significant
  digits for rates. Final statutory amounts are rounded to two decimals with `ROUND_HALF_UP`.
- The default rounding mode is half-up. A rule pack may specify a different statutory mode; if it does,
  the calculation note names it and the worked example demonstrates it.
- A rate is always quoted as **1 unit of `from` = rate units of `to`**, with rate type and effective
  date. UPR uses only the AED equivalent supplied with the payroll extract and records the rate date.
- Percentages are stored as decimals (`0.05` is 5%) and applied as `amount × rate`.
- Day counts are stated per calculation; EOSB uses a 365-day denominator, WPS uses a calendar-month
  period, and pension proration uses contributed calendar days over the configured 30-day month unless
  the authority rule pack states otherwise.
- The order of rounding is: compute the component at full precision, round the component to two
  decimals, then sum the rounded components. A document total is the sum of rounded components. Any
  residual of AED 0.01 is reported as a rounding difference; it is never hidden in an employee line.

#### UPR-CALC-001 — WPS payable wage and 85% compliance test

- **Inputs:** Gross wage for the wage month; lawful deduction amounts and types; unpaid-absence days
  and daily rate; AED equivalent and rate date; exclusion status and evidence; payment credits with
  value dates; threshold; rounding mode.
- **Formula:**

```text
unpaid_absence_amount = unpaid_absence_days x unpaid_absence_daily_rate
payable(employee) = ROUND(gross_wage - lawful_deductions - unpaid_absence_amount, 2)
total_wages_due   = SUM(payable(employee)) for eligible employees
paid_on_time      = SUM(credit) where credit.value_date <= due_date
compliance_ratio  = ROUND(paid_on_time / total_wages_due, 6) when total_wages_due > 0
threshold_amount  = ROUND(total_wages_due x threshold, 2)
shortfall         = MAX(threshold_amount - paid_on_time, 0)
unpaid_balance    = MAX(total_wages_due - paid_on_time, 0)
```

- **Rounding:** Each employee payable is rounded to AED 0.01 half-up; the ratio is rounded to six
  decimals; the threshold amount and shortfall are rounded to AED 0.01.
- **Sign convention:** All amounts are non-negative. Overpayments are not netted against another
  employee's shortfall and are not counted above 100% of that employee's payable.
- **Worked example:** Total wages due AED 1,000,000.00; paid on time AED 830,000.00. Ratio =
  0.830000. Threshold amount = 1,000,000.00 × 0.85 = AED 850,000.00. Shortfall = AED 20,000.00.
  Unpaid balance = AED 170,000.00. Status = `Shortfall`.
- **Edge cases:** `total_wages_due = 0` → `Excused`; paid amount greater than due → ratio capped at
  1.000000; a payment after the due date is excluded from the numerator and counted as late; a partial
  credit counts to the extent credited; an excluded employee is removed from both numerator and
  denominator.

#### UPR-CALC-002 — WPS escalation dates

- **Inputs:** Due date; stage numbers and offsets from the rule pack; establishment size and sector
  conditions; payment evidence.
- **Formula:**

```text
stage_date(n) = due_date + (n - 1) calendar days, for n in {2, 5, 11, 16, 21}
```

- **Rounding:** None; dates are calendar dates.
- **Sign convention:** Stage dates are on or after the due date; a stage is not created before the
  obligation becomes late or short.
- **Worked example:** Due date 2026-07-01. Day 2 = 2026-07-02; day 5 = 2026-07-05; day 11 =
  2026-07-11; day 16 = 2026-07-16; day 21 = 2026-07-21.
- **Edge cases:** Weekend or public holiday does not move the stage date; the action may be performed on
  the next business day but the stage date remains the calendar date. If the due date is the last day
  of a month, the stage dates fall in the following month. The day 16 and day 21 conditions depend on
  establishment size and sector and may be recorded as not applicable with a reason.

#### UPR-CALC-003 — EOSB daily wage, service, and band days

- **Inputs:** Last basic monthly wage; total monthly wage; service start and end dates; unpaid-absence
  days; rule pack band days, denominator, and cap months.
- **Formula:**

```text
daily_basic     = ROUND(basic_monthly x 12 / denominator, 6)       // denominator default 365
service_days    = termination_date - service_start_date + 1 - unpaid_absence_days
service_years   = service_days / denominator
full_years      = FLOOR(service_years)
partial_year    = service_years - full_years
first_band_days = 21 x MIN(full_years, 5)
later_band_days = 30 x MAX(full_years - 5, 0)
partial_days    = partial_year x (21 if full_years < 5 else 30)
total_days      = first_band_days + later_band_days + partial_days
```

- **Rounding:** `daily_basic` is rounded to six decimals; `total_days` is carried to six decimals;
  the final EOSB amount is rounded to AED 0.01 half-up.
- **Sign convention:** Service days and amounts are non-negative. A termination date before the start
  date is invalid. A negative `service_days` is rejected.
- **Worked example:** Basic AED 12,000.00. Daily basic = 12,000 × 12 / 365 = 144,000 / 365 =
  AED 394.520548. At 5 years: 105 days → AED 41,424.66. At 6 years: 105 + 30 = 135 days →
  AED 53,260.27. At 5 years, 7 months, 12 days: 222 days in the partial year, 222 / 365 = 0.608219,
  × 30 = 18.246575 days, total 123.246575 days → AED 48,623.31.
- **Edge cases:** Less than one year → no statutory entitlement. A service year is 365 service days;
  the examples use 1,825 days for 5 years and 2,190 days for 6 years. An anniversary that spans a leap
  day therefore produces a small pro-rata increment unless the rule pack selects anniversary-based
  service. Unpaid absence is deducted before service years are calculated. A part-time employee is
  pro-rated by contracted hours over full-time hours before the band calculation, and the pro-rata
  method is recorded.

#### UPR-CALC-004 — EOSB entitlement, cap, and settlement

- **Inputs:** Band days from UPR-CALC-003; daily basic wage; total monthly wage; cap months and cap
  basis from the rule pack; permitted offsets.
- **Formula:**

```text
gross_eosb   = ROUND(total_days x daily_basic, 2)
cap_amount   = ROUND(cap_months x monthly_cap_basis, 2)   // cap months default 24
eosb_payable = MIN(gross_eosb, cap_amount)
net_eosb     = ROUND(eosb_payable - permitted_offsets, 2)
```

- **Rounding:** Gross and cap amounts are rounded to AED 0.01 half-up; the payable is the lower of the
  two; offsets are summed at full precision and rounded once.
- **Sign convention:** Gross, cap, payable, and offsets are non-negative; `net_eosb >= 0`.
- **Worked example:** 6 years, basic AED 12,000.00, total wage AED 15,000.00, cap 24 months.
  Gross = 135 × 394.520548 = AED 53,260.27. Cap = 24 × 15,000.00 = AED 360,000.00. Payable =
  AED 53,260.27. With permitted offsets of AED 3,000.00, net EOSB = AED 50,260.27.
  For a 40-year employee with basic AED 60,000.00 and total wage AED 75,000.00: gross =
  1,155 × 1,972.602740 = AED 2,278,356.16; cap = 24 × 75,000.00 = AED 1,800,000.00; payable =
  AED 1,800,000.00.
- **Edge cases:** The cap basis is an open question (UPR-OQ-003); the default is total monthly wage but
  the rule pack may set basic wage. A zero or missing total wage falls back to basic wage only when the
  rule pack permits it, and the fallback is recorded. Death, disability, and dismissal for cause use the
  same entitlement formula but may have different settlement and forfeiture rules, which are configured
  and evidenced.

#### UPR-CALC-005 — Pension contribution and authority split

- **Inputs:** Pensionable salary; authority (GPSSA, ADPF, GCC extension); track (`LEGACY_20` or
  `NEW_26`); sector (private or public); rates; monthly cap; government subsidy threshold; proration
  factor.
- **Formula:**

```text
pensionable_salary = MIN(contract_pensionable_salary, cap)
employee_amount    = ROUND(pensionable_salary x employee_rate x factor, 2)
employer_amount    = ROUND(pensionable_salary x employer_rate x factor, 2)
government_amount  = ROUND(pensionable_salary x government_rate x factor, 2)
total_amount       = employee_amount + employer_amount + government_amount
```

- **Rate table (2026 baseline; effective-dated and configurable):**

| Authority | Track | Sector | Employee | Employer | Government | Total |
|---|---|---|---|---|---|---|
| GPSSA | `LEGACY_20` | Private | 5.0% | 12.5% | 2.5% | 20.0% |
| GPSSA | `LEGACY_20` | Public | 5.0% | 15.0% | 0.0% | 20.0% |
| GPSSA | `NEW_26` | Private, salary below AED 20,000 | 11.0% | 12.5% | 2.5% | 26.0% |
| GPSSA | `NEW_26` | Private, salary at or above AED 20,000 | 11.0% | 15.0% | 0.0% | 26.0% |
| GPSSA | `NEW_26` | Public | 11.0% | 15.0% | 0.0% | 26.0% |
| ADPF | `NEW_26` | Private or public | 11.0% | 15.0% | 0.0% | 26.0% |
| GCC extension | `GCC_CONFIGURED` | Configured | Configured | Configured | Configured | Configured |

  For the new-entrant private-sector row below AED 20,000, the statutory employer rate is 15%; the
  module records 12.5% as the employer cash share and 2.5% as the government share paid on the
  employer's behalf, so the total remains 26%. The rule pack stores both the statutory employer rate
  and the funding split; the treatment is flagged in UPR-OQ-006. ADPF employees insured before the Abu Dhabi 2023 law retain acquired rights;
  their legacy rate is configured in the ADPF pack and must not be inferred from GPSSA's 20%.
- **Rounding:** Each share is rounded to AED 0.01 half-up; the total is the sum of the rounded shares.
- **Sign convention:** All shares are non-negative; total equals the sum.
- **Worked example:** Legacy private, pensionable salary AED 30,000: employee 1,500.00, employer
  3,750.00, government 750.00, total 6,000.00. New-entrant private, AED 30,000: employee 3,300.00,
  employer 4,500.00, government 0.00, total 7,800.00. New-entrant private, AED 15,000: employee
  1,650.00, employer 1,875.00, government 375.00, total 3,900.00. New-entrant private, AED 80,000:
  pensionable salary capped at 70,000.00; employee 7,700.00, employer 10,500.00, government 0.00,
  total 18,200.00.
- **Edge cases:** Salary exactly at the AED 20,000 threshold receives no subsidy because the rule is
  "below" the threshold. A salary above the cap is capped before applying rates. A public-sector
  employee has no government share. ADPF uses its own cap (AED 100,000 baseline). GCC extension rates
  are configured and must not be assumed to equal GPSSA rates.

---
#### UPR-CALC-006 — Pension proration and retroactive adjustment

- **Inputs:** Contribution month; join date; leave date; pensionable salary; authority and track;
  prior contribution; backdated salary change; proration method.
- **Formula:**

```text
days_contributed = MIN(termination_date, month_end) - MAX(join_date, month_start) + 1
proration_factor = ROUND(days_contributed / 30, 6)        // 30-day month default
contribution     = ROUND(pensionable_salary x total_rate x proration_factor, 2)
retro_difference = (new_pensionable_salary - old_pensionable_salary)
retro_monthly    = ROUND(retro_difference x total_rate, 2)
retro_total      = retro_monthly x number_of_months
```

- **Rounding:** The factor is rounded to six decimals; each monthly contribution and the retro total are
  rounded to AED 0.01 half-up; shares are rounded separately and must sum to the rounded total.
- **Sign convention:** A positive difference increases contributions; a negative difference creates a
  refund or credit adjustment with approval. Days contributed are positive integers.
- **Worked example:** Legacy private-sector joiner on 2026-06-16, pensionable salary AED 30,000:
  days = 30 − 16 + 1 = 15; factor = 15/30 = 0.500000; total = 6,000 × 0.5 = AED 3,000.00; split
  AED 750.00 / AED 1,875.00 / AED 375.00. Leaver on 2026-06-10: days = 10; factor = 0.333333;
  total = AED 2,000.00; split AED 500.00 / AED 1,250.00 / AED 250.00. Retroactive increase from
  AED 30,000 to AED 33,000 effective 2026-01-01, processed in June: difference AED 3,000 × 20% =
  AED 600.00 per month; five months = AED 3,000.00; split AED 750.00 / AED 1,875.00 / AED 375.00.
- **Edge cases:** A joiner and leaver on the same day contributes one day. A joiner on the first day
  contributes the full month. A leaver on the last day contributes the full month. When the cap changes
  mid-year, the cap in force for each contribution month applies. A retroactive change that crosses a
  year-end creates one adjustment per contribution month, not a single annual amount. The 30-day
  method is a configured convention; the authority rule pack may require calendar days.

#### UPR-CALC-007 — ILOE premium, VAT, and benefit evidence

- **Inputs:** Basic wage; category threshold; category premiums; VAT rate; payer policy; policy period;
  six-month average basic wage; monthly benefit caps; claim length and aggregate limit.
- **Formula:**

```text
category     = A if basic_wage <= threshold else B
base_premium = premium_A if category = A else premium_B
vat_amount   = ROUND(base_premium x vat_rate, 2)
total_premium = base_premium + vat_amount
annual_total  = total_premium x 12
benefit_ref   = MIN(ROUND(average_basic_6m x 0.60, 2), monthly_cap(category))
```

- **Rounding:** Premium and VAT are rounded to AED 0.01 half-up; the annual total is the sum of twelve
  monthly totals or the annual base plus VAT, and both methods must agree.
- **Sign convention:** Premiums and VAT are non-negative. An employer-paid premium is an employer cost;
  an employee-paid premium is a payroll deduction. A shared policy records both shares and their sum.
- **Worked example:** Category A, basic AED 12,000: base AED 5.00, VAT AED 0.25, monthly total
  AED 5.25, annual total AED 63.00. Category B, basic AED 25,000: base AED 10.00, VAT AED 0.50,
  monthly total AED 10.50, annual total AED 126.00. Benefit reference, six-month average basic
  AED 8,000: 60% = AED 4,800.00, below the AED 10,000 Category A cap; three-month claim reference
  AED 14,400.00.
- **Edge cases:** Basic wage exactly at AED 16,000 is Category A because the rule is "at or below".
  A VAT rate change is effective-dated and applies to the premium period. When the policy is paid
  annually or quarterly, the full VAT for the period is added to the first instalment; the total for
  the period does not change. An exempt employee has no premium and no policy period. Benefit evidence
  uses the six months before loss of employment, not the policy period.

#### UPR-CALC-008 — Emiratisation target and gap

- **Inputs:** Snapshot period; total headcount; skilled-job count; Emirati skilled-job count; target
  table; establishment category; headcount threshold; 20–49 sector coverage.
- **Formula:**

```text
actual_percentage = ROUND(emirati_skilled_count / skilled_job_count, 6) when skilled_job_count > 0
target_percentage = target_table[snapshot_year][milestone]
target_count      = ROUND(target_percentage x skilled_job_count, 0)
gap_count         = MAX(target_count - emirati_skilled_count, 0)
```

- **Rounding:** Percentages are stored to six decimals; target count is rounded to a whole position
  half-up; the gap is a non-negative integer.
- **Sign convention:** Counts are non-negative integers. A negative gap is reported as zero and as a
  surplus position.
- **Worked example:** 800 skilled jobs, 64 Emirati employees in skilled jobs: actual = 0.080000. 2026
  target = 10%: target count = 80, gap = 16. At the 30 June 2026 milestone of 9%: target count = 72,
  gap = 8. An establishment with 1,000 employees, 800 skilled jobs, and 80 Emirati skilled employees
  has actual 0.100000 and gap 0.
- **Edge cases:** `skilled_job_count = 0` → actual and target are 0 and the establishment is reported
  as not measurable, not as compliant. An establishment with 49 employees is outside the 50+ rule but
  may be in the 20–49 variant. A headcount that crosses 50 during the period uses the headcount band in
  force at the snapshot date. An employee with `NOT_CLASSIFIED` skill level is excluded and reported as
  an exception.

#### UPR-CALC-009 — Emiratisation contribution and fine

- **Inputs:** Missing positions or missed nationals; monthly rate per position; annual 20–49 rate; number
  of months; effective date of the rate; category.
- **Formula:**

```text
monthly_contribution_50_plus = missing_positions x monthly_rate_per_position
annual_contribution_20_49    = missed_nationals x annual_rate_per_national
period_contribution          = monthly_contribution_50_plus x applicable_months
```

- **Rounding:** Rates and amounts are AED 0.01 half-up; the number of missing positions is a whole
  number.
- **Sign convention:** Contributions and fines are non-negative and separately identified. A fine is not
  netted against a contribution.
- **Worked example:** Gap 16, monthly rate AED 10,000: AED 160,000.00 per month. Gap 20: AED 200,000.00
  per month. Covered 20–49 establishment with one missed national at the 2025 annual rate of
  AED 108,000: AED 108,000.00 for the year.
- **Edge cases:** A rate change mid-month is prorated by days only when the rule pack says so;
  otherwise the rate in force at the assessment date applies. Multiple establishments are assessed
  separately even when owned by the same employer, unless the rule pack defines a consolidated
  establishment group. A contribution already paid is not assessed again. A fine for circumvention is
  recorded as separate evidence and is not calculated by UPR.

#### UPR-CALC-010 — Final settlement net

- **Inputs:** EOSB payable; unpaid salary; leave payout; notice pay; other entitlements; permitted
  deductions; recovery approval; currency.
- **Formula:**

```text
entitlements = unpaid_salary + leave_payout + notice_pay + other_entitlements + eosb_component
net_amount   = ROUND(entitlements - deductions, 2)
```

- **Rounding:** Each component is rounded to AED 0.01 half-up; the net is the sum of rounded components
  less rounded deductions.
- **Sign convention:** Entitlements and deductions are non-negative. The net may be negative only with a
  recovery approval and evidence; otherwise the settlement is blocked.
- **Worked example:** EOSB AED 53,260.27; leave payout AED 4,931.51; notice pay AED 14,794.52; other
  entitlements AED 0.00; deductions AED 4,479.45 (loan AED 3,000.00 plus three days of unpaid leave at
  AED 493.150685 per day = AED 1,479.45). Net = 53,260.27 + 4,931.51 + 14,794.52 − 4,479.45 =
  AED 68,506.85.
- **Edge cases:** A zero or negative leave balance produces no payout. Unpaid leave reduces the
  unpaid-salary component and is excluded from EOSB service; it is never deducted twice from the same
  component. Notice pay in lieu is included
  only when the employer terminates without notice or the contract requires it. An employee who owes
  the employer more than the entitlements produces a negative net that requires a recovery approval and
  a repayment plan. An EOSB offset already deducted in `EosbSettlement.net_eosb` is not deducted again
  in `FinalSettlement.deductions`. A settlement paid through WPS is linked to the WPS file and excluded from the wage
  obligation total.

### 4.3 Validation Rules

Validation rules use the reserved `UPR-BR-1xx` block so that every rule keeps the standard business-rule
identifier pattern. They are enforced at the stated timing and raise the listed business error.

| ID | Validation | Applies to | Failure |
|---|---|---|---|
| UPR-BR-101 | Every classification has nationality, contract type, service start, job-skill level, pension authority and track, EOSB scheme, WPS status, ILOE status, basic wage and total wage. | `UaeEmployeeProfile` | UPR-E-001 |
| UPR-BR-102 | Effective periods of one employee or establishment do not overlap and leave no unintended gap for an assessment date. | Profiles | UPR-E-001 |
| UPR-BR-103 | A UAE or GCC national covered by a pension scheme has `eosb_scheme = PENSION`; an expatriate has no pension authority. | Profiles | UPR-E-001 |
| UPR-BR-104 | A WPS exclusion or ILOE exemption has a reason code, evidence reference, effective period, and approver. | Profiles | UPR-E-002 |
| UPR-BR-105 | The establishment has a unique MoHRE identifier, a sector, an emirate, a zone, and a valid WPS applicability. | Establishment | UPR-E-002 |
| UPR-BR-106 | A WPS-included employee has a masked identity, a bank or approved channel, a positive net wage, and a currency equal to the file currency. | WPS file | UPR-E-003 |
| UPR-BR-107 | WPS line net equals basic plus allowances less deductions; totals equal the sum of lines; the file total equals the payroll net payable within tolerance. | WPS file | UPR-E-004 |
| UPR-BR-108 | The WPS wage month is a full Gregorian month and the due date is the first day of the following month. | WPS obligation | UPR-E-003 |
| UPR-BR-109 | A WPS file has two independent approvals and a separate releaser. | WPS file | UPR-E-024 |
| UPR-BR-110 | A released WPS file has no editable lines; a new version has a reason and references the superseded file. | WPS file | UPR-E-005, UPR-E-007 |
| UPR-BR-111 | A submission's accepted plus rejected lines equal the file line count and the accepted amount does not exceed the file total. | WPS submission | UPR-E-008 |
| UPR-BR-112 | EOSB service end is not before start; service is at least the configured qualifying period for a statutory entitlement; unpaid absence is excluded. | EOSB | UPR-E-013 |
| UPR-BR-113 | EOSB is calculated on basic wage; band days, pro-rata, and cap are present; the payable does not exceed the cap. | EOSB | UPR-E-013 |
| UPR-BR-114 | A pension track matches the registration date and authority; private-sector GPSSA uses the January wage basis unless a joiner or retroactive exception applies. | Pension | UPR-E-016 |
| UPR-BR-115 | Pensionable salary does not exceed the authority cap; the split rates sum to the track total; the government subsidy is present only below the threshold. | Pension | UPR-E-017 |
| UPR-BR-116 | A pension filing total equals the sum of contributions and the authority and month are unique per filing. | Pension filing | UPR-E-018 |
| UPR-BR-117 | An ILOE category matches the basic-wage threshold; an exempt employee has a reason and evidence and no premium. | ILOE | UPR-E-019 |
| UPR-BR-118 | An ILOE premium has base, VAT, total, payer, and a policy period covering the premium month. | ILOE | UPR-E-020 |
| UPR-BR-119 | Emiratisation counts satisfy `0 <= Emirati skilled <= skilled <= total`; target and gap are present; the snapshot date is a configured milestone. | Emiratisation | UPR-E-021 |
| UPR-BR-120 | An Emiratisation contribution uses an effective rate and its missing positions do not exceed the approved gap. | Emiratisation | UPR-E-022 |
| UPR-BR-121 | A final settlement has an EOSB component for every statutory-eligible employee; every deduction is permitted; the net is non-negative or recovery-approved. | Final settlement | UPR-E-023 |
| UPR-BR-122 | Every submitted, filed, paid, or closed artifact has the required approval and evidence reference. | All evidence | UPR-E-025 |

### 4.4 Error Catalog

Errors are business conditions, not technical messages. The recovery column states the business action.

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| UPR-E-001 | Employee classification is incomplete, inconsistent, or overlaps an active period. | "The UAE classification for this employee is incomplete or overlaps an existing period." | Correct the classification or end-date the prior version; re-run the assessment. |
| UPR-E-002 | WPS exclusion, ILOE exemption, or establishment exclusion lacks a valid category, evidence, or approval. | "The exclusion or exemption is not supported by evidence and approval." | Attach evidence and obtain approval, or remove the exclusion. |
| UPR-E-003 | Payroll extract is unavailable, incomplete, in the wrong currency, lacks an AED equivalent, or contains a zero or negative payable for an included employee. | "The payroll extract cannot support this assessment because required pay or currency data is missing." | Correct the payroll data or provide the AED equivalent and rate; retry. |
| UPR-E-004 | WPS line count or control totals do not agree with the file, payroll, or obligation. | "The WPS file totals do not reconcile to payroll." | Rebuild the file, correct the line or total, and revalidate. |
| UPR-E-005 | A second current WPS file is created without a supersede reason, or a duplicate file reference exists. | "A current WPS file already exists for this wage month." | Supersede the existing file with a reason, or use the existing file. |
| UPR-E-006 | WPS file is released before validation or the required approvals. | "The WPS file is not validated and approved for release." | Complete validation and the two approvals. |
| UPR-E-007 | A released or submitted WPS file is edited, or a superseded file is submitted. | "The WPS file is frozen and cannot be changed or resubmitted." | Create a new version with a reason and approval. |
| UPR-E-008 | WPS submission is rejected, partially accepted, or has no channel reference or evidence. | "The WPS submission was not fully accepted." | Correct the rejected lines, create a new file version, and resubmit. |
| UPR-E-009 | WPS payment is below the threshold, late, or unreconciled to the bank. | "WPS payment is late or below the required proportion." | Record remediation, pay the balance, and reconcile with evidence. |
| UPR-E-010 | A WPS compliance case is closed with an open action, an unremedied balance, or missing evidence. | "The WPS case cannot be closed while the balance or an action remains open." | Complete the action and attach the evidence before closure. |
| UPR-E-011 | Rule pack lacks a source reference, review date, legal-review reference, or checksum. | "The rule pack is incomplete and cannot be activated." | Complete the parameter source and legal review. |
| UPR-E-012 | Rule pack effective dates overlap another active pack or leave a gap for an applicable assessment. | "The rule pack dates overlap or leave a period without an applicable rule." | Correct the effective dates or add a bridging pack. |
| UPR-E-013 | EOSB eligibility or calculation basis is invalid, or the service period is less than the qualifying period. | "The employee does not meet the statutory EOSB conditions." | Correct the service, wage, or scheme data; do not create a statutory settlement. |
| UPR-E-014 | A duplicate EOSB accrual or settlement exists for the same employee and period or termination. | "An EOSB record already exists for this period or termination." | Use the existing record or reverse it with approval. |
| UPR-E-015 | An EOSB offset is not in the permitted list or has no legal basis or evidence. | "The proposed EOSB offset is not permitted." | Remove the offset or obtain a legal basis and approval. |
| UPR-E-016 | Pension eligibility, authority, track, or sector is inconsistent with registration or establishment data. | "The pension authority or track does not match the employee's registration." | Correct the registration date, authority, or establishment emirate. |
| UPR-E-017 | Pensionable salary or cap is missing, invalid, or the split does not sum to the track total. | "The pensionable salary or contribution split is invalid." | Correct the wage, cap, or rates and recalculate. |
| UPR-E-018 | Pension filing total does not equal the contribution register, or a filing for the same authority and month exists. | "The pension filing does not reconcile to the contribution register." | Correct the filing or contributions and revalidate. |
| UPR-E-019 | ILOE eligibility, exemption, or category is inconsistent with the basic wage or evidence. | "The ILOE category or exemption is not valid for this employee." | Correct the basic wage, exemption, or evidence. |
| UPR-E-020 | ILOE premium, VAT, policy period, or payer is invalid, or a premium is assessed for an exempt employee. | "The ILOE premium or policy period is invalid." | Correct the enrollment, category, or policy period. |
| UPR-E-021 | Emiratisation snapshot counts are inconsistent or the snapshot date is not a configured milestone. | "The Emiratisation snapshot counts or date are invalid." | Correct the headcount, skilled-job, or snapshot data. |
| UPR-E-022 | Emiratisation target or contribution rate is missing, not effective, or the contribution exceeds the approved gap. | "The Emiratisation rate or target is not available for this period." | Load the effective rule pack or correct the gap. |
| UPR-E-023 | Final settlement has an invalid component, a negative net without recovery approval, or a missing statutory EOSB. | "The final settlement is invalid or would produce a negative net." | Correct the component, obtain recovery approval, or add the EOSB. |
| UPR-E-024 | Segregation-of-duties or approval policy is violated. | "The same actor cannot complete both steps of this approval." | Assign an independent actor or obtain the required approval. |
| UPR-E-025 | Evidence for a manual filing, override, submission, or closure is incomplete. | "The evidence required for this step is incomplete." | Attach the missing reference or evidence and retry. |

---
## 5. Algorithms

### 5.1 UPR-ALG-001 — Classify an employee's statutory applicability

```text
ALGORITHM UPR-ALG-001 — Classify an employee's statutory applicability

INPUT:
  employee: EmployeeRegulatoryView
  payroll_employee: PayrollEmployeeView
  establishment: UaeEstablishmentProfile
  rule_pack: UaeRulePack
  as_of_date: date
OUTPUT:
  profile: UaeEmployeeProfile

PRECONDITIONS:
  - employee.employee_id = payroll_employee.employee_id
  - employee.service_start_date <= as_of_date
  - establishment.status = Active

POSTCONDITIONS:
  - exactly one profile version is Active on as_of_date
  - every scheme has a value and a reason
  - an exclusion or exemption has an evidence reference

STEPS:
  1. LET nationality := employee.nationality_category
  2. LET contract := employee.contract_type
  3. LET wps_status := ELIGIBLE
     IF establishment.wps_applicability = EXCLUDED THEN wps_status := NOT_APPLICABLE
     IF employee.wps_exclusion_reason <> NONE AND evidence_exists(employee) THEN
        wps_status := EXCLUDED
  4. IF nationality IN (UAE_NATIONAL, GCC_NATIONAL) THEN
        LET authority := establishment.pension_authority_default
        IF nationality = GCC_NATIONAL AND rule_pack.gpssa_parameters.gcc_extension_enabled THEN
           authority := GCC_EXTENSION
        IF authority = GCC_EXTENSION THEN
           LET track := GCC_CONFIGURED
        ELSE
           LET track := LEGACY_20 IF employee.pension_registration_date < 2023-10-31 ELSE NEW_26
        LET sector := establishment.employer_sector
        IF sector = MIXED THEN RAISE UPR-E-016
        LET eosb_scheme := PENSION
     ELSE
        LET authority := NONE
        LET track := NOT_APPLICABLE
        LET sector := NOT_APPLICABLE
        LET eosb_scheme := STATUTORY IF service_years(employee, as_of_date) >= 1
                            AND contract = FULL_TIME
                            AND establishment.employer_sector = PRIVATE
                            ELSE NOT_APPLICABLE
  5. IF employee.savings_scheme_election_date IS NOT NULL AND eosb_scheme = STATUTORY THEN
        eosb_scheme := SAVINGS_SCHEME
  6. LET iloe_status := ELIGIBLE
     IF employee.iloe_exemption_reason <> NONE THEN iloe_status := EXEMPT
  7. IF wps_status = EXCLUDED AND employee.wps_evidence_refs IS EMPTY THEN RAISE UPR-E-002
  8. IF iloe_status = EXEMPT AND employee.iloe_evidence_refs IS EMPTY THEN RAISE UPR-E-002
  9. IF track = NEW_26 AND employee.pension_registration_date IS NULL THEN RAISE UPR-E-016
 10. LET profile := SAVE_PROFILE(employee, establishment, nationality, contract, wps_status,
                    authority, track, sector, eosb_scheme, iloe_status, as_of_date)
 11. RETURN profile

ERRORS:
  - UPR-E-001 if a required classification field is missing or the effective period overlaps
  - UPR-E-002 if an exclusion or exemption has no evidence
  - UPR-E-016 if the pension track cannot be determined from the registration date

EXAMPLE:
  Expatriate, full-time, private sector, service start 2024-03-01, basic AED 5,000,
  as_of_date 2026-07-01, no exclusion:
  WPS = ELIGIBLE; EOSB = STATUTORY; pension authority = NONE; ILOE = ELIGIBLE.
```

### 5.2 UPR-ALG-002 — Resolve the effective rule pack

```text
ALGORITHM UPR-ALG-002 — Resolve the effective UAE rule pack

INPUT:
  jurisdiction: string(2)
  assessment_date: date
  rule_packs: list<UaeRulePack>
OUTPUT:
  rule_pack: UaeRulePack

PRECONDITIONS:
  - jurisdiction = AE
  - assessment_date is a valid calendar date

POSTCONDITIONS:
  - rule_pack.status = Active
  - rule_pack.effective_from <= assessment_date
  - rule_pack.effective_to IS NULL OR rule_pack.effective_to >= assessment_date
  - exactly one pack satisfies the conditions

STEPS:
  1. LET candidates := rule_packs WHERE jurisdiction = jurisdiction
        AND status = Active
        AND effective_from <= assessment_date
        AND (effective_to IS NULL OR effective_to >= assessment_date)
  2. IF COUNT(candidates) = 0 THEN RAISE UPR-E-012
  3. IF COUNT(candidates) > 1 THEN RAISE UPR-E-012
  4. LET rule_pack := candidates[1]
  5. IF rule_pack.legal_review_ref IS EMPTY OR rule_pack.source_refs IS EMPTY THEN
        RAISE UPR-E-011
  6. RETURN rule_pack

ERRORS:
  - UPR-E-011 if the pack is incomplete or not legally reviewed
  - UPR-E-012 if no pack or more than one pack is effective

EXAMPLE:
  Assessment date 2026-07-15. Pack 2026.1 is Active from 2026-01-01 to 2026-12-31 and
  pack 2025.2 is Superseded. The resolved pack is 2026.1.
```

### 5.3 UPR-ALG-003 — Build the WPS obligation and eligible population

```text
ALGORITHM UPR-ALG-003 — Build the WPS obligation and eligible population

INPUT:
  payroll_run: PayrollRunView
  employees: list<PayrollEmployeeView>
  profiles: list<UaeEmployeeProfile>
  establishment: UaeEstablishmentProfile
  rule_pack: UaeRulePack
OUTPUT:
  obligation: WpsObligation
  eligible: list<WpsPayable>

PRECONDITIONS:
  - payroll_run.status = Committed
  - payroll_run.period_start is the first day of a Gregorian month
  - payroll_run.period_end is the last day of the same month
  - establishment.wps_applicability = APPLICABLE

POSTCONDITIONS:
  - total_wages_due = SUM(eligible.payable)
  - eligible and excluded counts equal the population
  - due_date = first day of the month after wage_month

STEPS:
  1. LET wage_month := FORMAT(payroll_run.period_start, YYYY-MM)
  2. LET due_date := FIRST_DAY_OF_MONTH(ADD_MONTH(payroll_run.period_start, 1))
  3. LET eligible := EMPTY LIST
     LET excluded_count := 0
  4. FOR EACH employee IN employees:
        LET profile := FIND_ACTIVE(profiles, employee.employee_id, payroll_run.period_end)
        IF profile IS NULL THEN RAISE UPR-E-001
        IF profile.wps_status = EXCLUDED THEN
           excluded_count := excluded_count + 1
           CONTINUE
        IF profile.wps_status = NOT_APPLICABLE THEN CONTINUE
        IF employee.bank_account IS NULL AND employee.payment_method = WPS THEN
           RAISE UPR-E-003
        LET payable := ROUND(employee.gross_wage.amount
                        - SUM(employee.deductions WHERE lawful = true)
                        - unpaid_absence_amount(employee), 2)
        IF payable < 0 THEN RAISE UPR-E-003
        APPEND WpsPayable{employee.employee_id, payable, employee.net_wage,
                          employee.aed_equivalent_net} TO eligible
  5. LET total_due := SUM(eligible.payable)
  6. IF total_due = 0 THEN
        LET status := Excused
     ELSE
        LET status := Pending
  7. LET obligation := CREATE_WpsObligation(establishment, wage_month, due_date,
                        eligible, excluded_count, total_due, rule_pack, status)
  8. RETURN obligation, eligible

ERRORS:
  - UPR-E-001 if no active profile exists for an employee
  - UPR-E-002 if an exclusion is not evidenced
  - UPR-E-003 if the payroll extract is incomplete or a payable is negative

EXAMPLE:
  120 employees, 3 evidenced exclusions with AED 30,000 of wages, total net AED 1,000,000.
  Eligible = 117; total wages due = AED 970,000.00; due date for 2026-06 = 2026-07-01;
  status = Pending.
```

### 5.4 UPR-ALG-004 — Build, validate, and total the WPS file

```text
ALGORITHM UPR-ALG-004 — Build, validate, and total the WPS file

INPUT:
  obligation: WpsObligation
  eligible: list<WpsPayable>
  employees: list<PayrollEmployeeView>
  profiles: list<UaeEmployeeProfile>
  rule_pack: UaeRulePack
OUTPUT:
  wps_file: WpsPaymentFile
  lines: list<WpsFileLine>

PRECONDITIONS:
  - obligation.status IN (Pending, OnTimePartial, Shortfall, Late)
  - obligation.total_wages_due > 0
  - a current non-superseded file does not exist, or a supersede reason is approved

POSTCONDITIONS:
  - line_count = COUNT(lines)
  - total_net = SUM(lines.net_wage)
  - total_basic + total_allowances - total_deductions = total_net
  - file.status = Validated
  - every line has a validation status

STEPS:
  1. LET file := CREATE_FILE(obligation, version = NEXT_VERSION(obligation),
                    reference = SEQUENCE("WPS", obligation.wage_month))
  2. FOR EACH payable IN eligible:
        LET employee := FIND(employees, payable.employee_id)
        LET profile := FIND_ACTIVE(profiles, payable.employee_id, obligation.period_end)
        LET line := BUILD_LINE(file, employee, profile, payable,
                     basic = employee.basic_wage,
                     allowances = SUM(employee.allowances),
                     deductions = SUM(employee.deductions WHERE lawful = true)
                                  + unpaid_absence_amount(employee),
                     net = payable.payable,
                     payment_date = obligation.due_date,
                     exclusion_code = NONE)
        VALIDATE line:
          IF identity missing THEN line.validation_status := Invalid
          IF iban missing AND payment_method = WPS THEN line.validation_status := Invalid
          IF net <= 0 THEN line.validation_status := Invalid
          IF currency <> file.currency THEN line.validation_status := Invalid
          IF transfer_reference missing THEN line.validation_status := Warning
        APPEND line TO lines
  3. LET file.line_count := COUNT(lines)
  4. LET file.total_basic := SUM(lines.basic_wage)
     LET file.total_allowances := SUM(lines.allowances)
     LET file.total_deductions := SUM(lines.deductions)
     LET file.total_net := SUM(lines.net_wage)
     LET file.total_gross := file.total_basic + file.total_allowances
  5. IF file.total_basic + file.total_allowances - file.total_deductions <> file.total_net
        THEN RAISE UPR-E-004
  6. IF COUNT(lines WHERE validation_status = Invalid) > 0 THEN
        file.status := Draft
        RETURN file, lines
  7. LET file.control_checksum := CONTROL_CHECKSUM(lines ORDER BY employee_id)
  8. IF ABS(file.total_net - obligation.total_wages_due) > rule_pack.wps.tolerance THEN
        RAISE UPR-E-004
  9. file.status := Validated
 10. RETURN file, lines

ERRORS:
  - UPR-E-003 if a required employee field is missing
  - UPR-E-004 if a control total or the obligation total does not reconcile
  - UPR-E-005 if a current file exists without a supersede reason

EXAMPLE:
  Three lines: basic 5,000 + 4,000 + 6,000 = 15,000.00; allowances 2,000 + 1,000 + 0 =
  3,000.00; deductions 500 + 0 + 1,000 = 1,500.00; net 6,500 + 5,000 + 5,000 = 16,500.00;
  gross = 18,000.00; line_count = 3; file.status = Validated.
```

### 5.5 UPR-ALG-005 — Evaluate WPS compliance and escalation

```text
ALGORITHM UPR-ALG-005 — Evaluate WPS compliance and escalation

INPUT:
  obligation: WpsObligation
  payments: list<PaymentCredit>
  establishment: UaeEstablishmentProfile
  rule_pack: UaeRulePack
  as_of_date: date
OUTPUT:
  obligation_status: enum
  events: list<WpsComplianceEvent>

PRECONDITIONS:
  - obligation.due_date is known
  - every payment has a value date and amount in the obligation currency

POSTCONDITIONS:
  - compliance_ratio is set when total_wages_due > 0
  - stage events are dated exactly once per stage
  - an event is not created before its stage date

STEPS:
  1. LET paid_on_time := SUM(payment.amount WHERE payment.value_date <= obligation.due_date)
  2. LET paid_late := SUM(payment.amount WHERE payment.value_date > obligation.due_date)
  3. IF obligation.total_wages_due = 0 THEN
        obligation_status := Excused
     ELSE
        LET ratio := ROUND(paid_on_time / obligation.total_wages_due, 6)
        IF as_of_date > obligation.due_date AND paid_on_time < obligation.total_wages_due
           AND paid_late = 0 THEN obligation_status := Late
        ELSE IF ratio = 1 THEN obligation_status := OnTimeFull
        ELSE IF ratio >= rule_pack.wps.threshold THEN obligation_status := OnTimePartial
        ELSE obligation_status := Shortfall
  4. IF obligation_status IN (Shortfall, Late) THEN
        FOR EACH stage IN rule_pack.wps.escalation_stages ORDER BY day_number:
           LET stage_date := ADD_DAYS(obligation.due_date, stage.day_number - 1)
           IF as_of_date >= stage_date AND stage.condition_met(establishment) THEN
              IF NOT EXISTS_EVENT(obligation, stage) THEN
                 CREATE_EVENT(obligation, stage, stage_date, stage.action)
  5. IF obligation_status IN (Shortfall, Late, OnTimePartial) AND
        NOT EXISTS_CASE(obligation) THEN OPEN_CASE(obligation)
  6. IF paid_on_time + paid_late >= obligation.total_wages_due THEN
        obligation_status := Remedied
  7. RETURN obligation_status, events

ERRORS:
  - UPR-E-009 if a payment cannot be reconciled to the obligation
  - UPR-E-010 if a case is closed with an open action or unremedied balance

EXAMPLE:
  Total due AED 1,000,000.00; paid on time AED 830,000.00; paid late AED 0.00; due 2026-07-01;
  as_of 2026-07-03. Ratio = 0.830000; threshold = 0.85; status = Shortfall. Events created:
  day 2 on 2026-07-02. Day 5 on 2026-07-05 is not yet created.
```

### 5.6 UPR-ALG-006 — Calculate the EOSB entitlement

```text
ALGORITHM UPR-ALG-006 — Calculate the EOSB entitlement

INPUT:
  basic_wage: money
  total_wage: money
  service_start: date
  service_end: date
  unpaid_absence_days: decimal(6,2)
  scheme: enum
  rule_pack: UaeRulePack
OUTPUT:
  entitlement: EosbEntitlement

PRECONDITIONS:
  - service_end >= service_start
  - basic_wage.amount > 0
  - scheme = STATUTORY or the calculation is for scheme comparison

POSTCONDITIONS:
  - service_days = calendar days - unpaid absence days
  - total_days = 21 x min(full_years, 5) + 30 x max(full_years - 5, 0) + partial-year days
  - accrued_amount = MIN(total_days x daily_basic, cap_amount)

STEPS:
  1. LET service_days := DAYS_BETWEEN(service_start, service_end) + 1 - unpaid_absence_days
  2. IF service_days < 365 THEN
        RETURN NOT_APPLICABLE with reason LESS_THAN_ONE_YEAR
  3. LET daily_basic := ROUND(basic_wage.amount x 12 / rule_pack.eosb.denominator, 6)
  4. LET service_years := service_days / rule_pack.eosb.denominator
  5. LET full_years := FLOOR(service_years)
  6. LET partial_year := service_years - full_years
  7. LET band_days := rule_pack.eosb.first_band_days x MIN(full_years, 5)
                    + rule_pack.eosb.later_band_days x MAX(full_years - 5, 0)
  8. IF partial_year > 0 THEN
        LET partial_rate := rule_pack.eosb.first_band_days IF full_years < 5
                            ELSE rule_pack.eosb.later_band_days
        band_days := band_days + partial_year x partial_rate
  9. LET gross := ROUND(band_days x daily_basic, 2)
 10. LET cap_basis := total_wage.amount IF rule_pack.eosb.cap_basis = TOTAL_WAGE
                     ELSE basic_wage.amount
     LET cap := ROUND(rule_pack.eosb.cap_months x cap_basis, 2)
 11. LET payable := MIN(gross, cap)
 12. RETURN entitlement with band_days, daily_basic, gross, cap, payable, rule_pack

ERRORS:
  - UPR-E-013 if service_end < service_start, basic wage is missing, or scheme is not statutory
  - UPR-E-017 if the cap basis or cap months are missing from the rule pack

EXAMPLE:
  Basic AED 12,000.00; total AED 15,000.00; 2021-07-01 to 2027-07-01 (6 years); no unpaid
  absence. Daily = 144,000 / 365 = 394.520548. Days = 105 + 30 = 135. Gross = 53,260.27.
  Cap = 24 x 15,000.00 = 360,000.00. Payable = AED 53,260.27.
```

### 5.7 UPR-ALG-007 — Calculate the pension contribution

```text
ALGORITHM UPR-ALG-007 — Calculate the pension contribution

INPUT:
  employee: UaeEmployeeProfile
  payroll_employee: PayrollEmployeeView
  contribution_month: string(7)
  rule_pack: UaeRulePack
  days_contributed: int
OUTPUT:
  contribution: GpssaContribution

PRECONDITIONS:
  - employee.pension_authority IN (GPSSA, ADPF, GCC_EXTENSION)
  - employee.pension_track IN (LEGACY_20, NEW_26, GCC_CONFIGURED)
  - the pensionable salary is greater than zero
  - 1 <= days_contributed <= 30

POSTCONDITIONS:
  - pensionable_salary = MIN(contract_salary, cap)
  - employee + employer + government = total
  - total rate = 0.20 for LEGACY_20 and 0.26 for NEW_26
  - factor = days_contributed / 30

STEPS:
  1. LET params := rule_pack.gpssa_parameters[employee.pension_authority][employee.pension_track]
  2. LET wage_basis := params.wage_basis
     LET contract_salary := pensionable_salary(employee, contribution_month)
        IF employee.pension_authority = GPSSA AND employee.pension_sector = PRIVATE
           AND wage_basis = JANUARY_SALARY
           THEN contract_salary := JANUARY_SALARY(employee, YEAR(contribution_month))
  3. LET cap := params.monthly_cap
     LET pensionable := MIN(contract_salary, cap)
  4. LET factor := ROUND(days_contributed / params.proration_days, 6)
  5. LET employee_rate := params.employee_rate
     LET employer_rate := params.employer_rate
     LET government_rate := params.government_rate
  6. IF employee.pension_track = NEW_26
        AND employee.pension_sector = PRIVATE
        AND pensionable < params.government_subsidy_threshold
        AND government_rate = 0 THEN RAISE UPR-E-017
  7. LET employee_amt := ROUND(pensionable x employee_rate x factor, 2)
     LET employer_amt := ROUND(pensionable x employer_rate x factor, 2)
     LET government_amt := ROUND(pensionable x government_rate x factor, 2)
  8. LET total := employee_amt + employer_amt + government_amt
  9. IF ABS(total - ROUND(pensionable x factor x params.total_rate, 2)) > 0.02 THEN
        RAISE UPR-E-017
 10. RETURN contribution with wage_basis

ERRORS:
  - UPR-E-016 if authority, track, or sector is inconsistent
  - UPR-E-017 if the pensionable salary, cap, or rates are invalid

EXAMPLE:
  Legacy private, pensionable AED 30,000, 30 days: employee 1,500.00; employer 3,750.00;
  government 750.00; total 6,000.00.
  New private, pensionable AED 15,000, 30 days: employee 1,650.00; employer 1,875.00;
  government 375.00; total 3,900.00.
  New private, pensionable AED 80,000, cap 70,000: employee 7,700.00; employer 10,500.00;
  government 0.00; total 18,200.00.
```

### 5.8 UPR-ALG-008 — Calculate the ILOE premium

```text
ALGORITHM UPR-ALG-008 — Calculate the ILOE premium

INPUT:
  employee: UaeEmployeeProfile
  basic_wage: money
  policy_period_months: int
  payer: enum(EMPLOYEE, EMPLOYER, SHARED)
  rule_pack: UaeRulePack
OUTPUT:
  premium: IloePremium

PRECONDITIONS:
  - employee.iloe_status = ELIGIBLE
  - basic_wage.amount >= 0
  - policy_period_months IN (1, 3, 6, 12, 24)

POSTCONDITIONS:
  - category = A when basic_wage <= threshold, otherwise B
  - total = base + VAT
  - annual total = 12 x monthly total
  - exempt employees have no premium

STEPS:
  1. IF employee.iloe_status = EXEMPT THEN RETURN no premium
  2. LET category := A IF basic_wage.amount <= rule_pack.iloe.salary_threshold ELSE B
  3. LET base := rule_pack.iloe.premium[category]
  4. LET vat := ROUND(base x rule_pack.iloe.vat_rate, 2)
  5. LET monthly_total := base + vat
  6. LET period_total := monthly_total x policy_period_months
  7. LET benefit_ref := MIN(ROUND(average_basic_6m x rule_pack.iloe.benefit_rate, 2),
                           rule_pack.iloe.monthly_cap[category])
  8. LET employee_share, employer_share := SPLIT_BY_PAYER(monthly_total, payer)
  9. RETURN premium with category, base, vat, monthly_total, period_total, benefit_ref, shares

ERRORS:
  - UPR-E-019 if the category or exemption is invalid
  - UPR-E-020 if the premium, VAT, policy period, or payer is invalid

EXAMPLE:
  Basic AED 12,000, Category A: base 5.00; VAT 0.25; monthly total 5.25; annual 63.00.
  Basic AED 25,000, Category B: base 10.00; VAT 0.50; monthly total 10.50; annual 126.00.
  Benefit reference for a six-month average basic of AED 8,000: 4,800.00.
```

### 5.9 UPR-ALG-009 — Calculate Emiratisation target, gap, and contribution

```text
ALGORITHM UPR-ALG-009 — Calculate Emiratisation target, gap, and contribution

INPUT:
  establishment: UaeEstablishmentProfile
  employee_profiles: list<UaeEmployeeProfile>
  snapshot_date: date
  rule_pack: UaeRulePack
OUTPUT:
  snapshot: EmiratisationSnapshot
  contribution: EmiratisationContribution

PRECONDITIONS:
  - snapshot_date is a configured semi-annual snapshot date
  - every counted employee has a job_skill_level
  - establishment.emiratisation_category <> NOT_COVERED for a contribution

POSTCONDITIONS:
  - total_headcount >= skilled_job_count >= emirati_skilled_count
  - target_count = ROUND(target_percentage x skilled_job_count, 0)
  - gap_count = MAX(target_count - emirati_skilled_count, 0)
  - contribution = gap_count x rate for 50+, or annual rate for 20-49

STEPS:
  1. LET active := employees ACTIVE ON snapshot_date
  2. LET total_headcount := COUNT(active)
  3. LET skilled := active WHERE job_skill_level = SKILLED
     LET skilled_count := COUNT(skilled)
     LET emirati_count := COUNT(skilled WHERE nationality = UAE_NATIONAL)
  4. IF skilled_count = 0 THEN
        snapshot := CREATE(total_headcount, 0, 0, 0, 0, 0, NOT_MEASURABLE)
        RETURN snapshot, no contribution
  5. LET actual_pct := ROUND(emirati_count / skilled_count, 6)
  6. LET milestone := H1 IF MONTH(snapshot_date) <= 6 ELSE H2
     LET target_pct := rule_pack.emiratisation.target_table[YEAR(snapshot_date)][milestone]
  7. LET target_count := ROUND(target_pct x skilled_count, 0)
  8. LET gap := MAX(target_count - emirati_count, 0)
  9. IF establishment.category = GROWTH_50_PLUS THEN
        LET contribution := gap x rule_pack.emiratisation.monthly_rate_per_position
     ELSE IF establishment.category = SELECTED_SECTORS_20_49 THEN
        LET missing_nationals := MAX(rule_pack.emiratisation.required_nationals_20_49
                                     - emirati_count, 0)
        LET contribution := missing_nationals x rule_pack.emiratisation.annual_rate_20_49
     ELSE
        LET contribution := 0
 10. RETURN snapshot, contribution

ERRORS:
  - UPR-E-021 if the counts are inconsistent or the snapshot date is invalid
  - UPR-E-022 if the target or rate is not effective

EXAMPLE:
  800 skilled jobs; 64 Emirati skilled employees; 2026 target 10%. Actual = 0.080000;
  target = 80; gap = 16; monthly contribution = 16 x 10,000.00 = AED 160,000.00.
  At the 9% milestone: target = 72; gap = 8; contribution = AED 80,000.00.
```

### 5.10 UPR-ALG-010 — Assemble the final settlement

```text
ALGORITHM UPR-ALG-010 — Assemble the final settlement

INPUT:
  employee: UaeEmployeeProfile
  eosb: EosbSettlement or null
  unpaid_salary: money
  leave_days: decimal(6,2)
  leave_daily_rate: money
  notice_days: int
  notice_daily_rate: money
  other_entitlements: money
  deductions: list<Deduction>
  recovery_approved: bool
OUTPUT:
  settlement: FinalSettlement

PRECONDITIONS:
  - eosb IS NULL OR eosb.status IN (Calculated, Reviewed, Approved)
  - every deduction has a permitted type and evidence
  - notice and leave rates are stated and effective

POSTCONDITIONS:
  - net = EOSB + unpaid salary + leave payout + notice pay + other - deductions
  - net >= 0 unless recovery_approved = true
  - every deduction is itemised

STEPS:
  1. LET leave_payout := ROUND(leave_days x leave_daily_rate.amount, 2)
  2. LET notice_pay := ROUND(notice_days x notice_daily_rate.amount, 2)
  3. LET eosb_amount := 0
     IF eosb IS NOT NULL THEN eosb_amount := eosb.net_eosb.amount
     LET entitlements := eosb_amount + unpaid_salary.amount
                        + leave_payout + notice_pay + other_entitlements.amount
  4. LET deduction_total := 0
     FOR EACH deduction IN deductions:
        IF NOT PERMITTED(deduction.type) THEN RAISE UPR-E-015
        IF deduction.evidence_ref IS EMPTY THEN RAISE UPR-E-015
        deduction_total := deduction_total + deduction.amount
  5. LET net := ROUND(entitlements - deduction_total, 2)
  6. IF net < 0 AND NOT recovery_approved THEN RAISE UPR-E-023
  7. LET settlement := CREATE_FINAL_SETTLEMENT(employee, eosb, unpaid_salary,
                        leave_payout, notice_pay, other_entitlements,
                        deduction_total, net, status = Calculated)
  8. RETURN settlement

ERRORS:
  - UPR-E-015 if a deduction is not permitted or lacks evidence
  - UPR-E-023 if the net is negative without recovery approval or a component is invalid

EXAMPLE:
  EOSB 53,260.27; unpaid salary 0.00; leave 10 days at 493.150685 = 4,931.51; notice 30 days
  at 493.150685 = 14,794.52; other 0.00; deductions 3,000.00 loan + 1,479.45 unpaid leave =
  4,479.45. Net = 53,260.27 + 4,931.51 + 14,794.52 - 4,479.45 = AED 68,506.85.
```

---
## 6. End-to-End Processes

### 6.1 UPR-PROC-001 — Monthly WPS compliance cycle

- **Trigger:** The payroll run for a Gregorian month is committed, normally between the last day of the
  wage month and the first day of the following month.
- **Actors:** WPS Officer, Payroll Manager, UAE Payroll Compliance Officer, Finance and Treasury
  Controller, External Bank or Exchange House.
- **Steps:**
  1. UPR resolves the effective rule pack and creates the `WpsObligation` for the establishment and wage
     month, with the due date on the first day of the following month.
  2. UPR reads the committed payroll extract, validates employee classifications, applies evidenced
     exclusions, and calculates each eligible employee's WPS payable wage.
  3. UPR assembles the `WpsPaymentFile`, validates every line, computes control totals, and compares the
     file total to the payroll net payable.
  4. The WPS Officer submits the file for approval; the Payroll Manager and Compliance Officer approve
     independently; a separate actor releases it.
  5. The file is submitted through CSB or exported for manual upload. UPR records the submission channel,
     reference, accepted and rejected lines, and evidence.
  6. UPR reconciles the accepted amount to the bank debits and the payroll net payable. Differences are
     investigated by employee and amount.
  7. UPR evaluates the 85% test, records the ratio and status, creates escalation events where required,
     opens a compliance case, and assigns remediation.
  8. When the balance is paid and reconciled and the evidence pack is complete, the obligation and case
     are closed; the wage month is locked for WPS purposes.
- **Outputs:** WPS obligation, file, submission evidence, compliance ratio, escalation events, case,
  reconciliation, evidence pack.
- **Controls:** Dual approval and separate release; zero-tolerance control-total reconciliation; daily
  escalation monitoring; no closure with an open action.
- **Exceptions:** A rejected file is superseded by a new version. A shortfall remains open until paid.
  An excluded employee without evidence remains in the eligible population.

### 6.2 UPR-PROC-002 — EOSB accrual and termination settlement

- **Trigger:** Monthly payroll commitment for accrual; termination for settlement.
- **Actors:** UAE Payroll Compliance Officer, Payroll Manager, HRS Data Steward, Finance and Treasury
  Controller.
- **Steps:**
  1. UPR determines EOSB eligibility and scheme for each employee, including the one-year qualifying
     period and the pension or savings-scheme alternative.
  2. At each payroll period, UPR calculates the entitlement at period end, compares it with the opening
     balance and settlements, and records the accrual movement.
  3. UPR hands the accrual amount to PYR as a payroll accrual input; PYR posts the liability. UPR does not
     post.
  4. On termination, UPR calculates the EOSB settlement on the last basic wage, service to the
     termination date, bands, pro-rata, cap, and permitted offsets.
  5. The settlement is reviewed, approved, linked to the final settlement, paid through PYR or CSB, and
     closed with payment evidence.
- **Outputs:** EOSB entitlement, accrual, settlement, final settlement component, payment evidence.
- **Controls:** Basic-wage basis; one-year eligibility; cap check; offset legal basis; independent
  approval; accrual roll-forward reconciliation.
- **Exceptions:** A basic-wage change remeasures the entitlement; a savings election stops statutory
  accrual and preserves the pre-election amount; a forfeiture requires a legal basis and reversal path.

### 6.3 UPR-PROC-003 — Monthly pension contribution and filing

- **Trigger:** Monthly payroll close and the pension filing due date.
- **Actors:** Pension Administrator, Finance and Treasury Controller, HRS Data Steward, GPSSA or ADPF.
- **Steps:**
  1. UPR determines pension eligibility, authority, track, and sector for each UAE or GCC national.
  2. UPR calculates the pensionable salary, applies the authority cap, applies the legacy 20% or
     new-entrant 26% split, and records the government subsidy where applicable.
  3. UPR prorates joiners and leavers, calculates retroactive differences, and links adjustments to the
     original contribution.
  4. UPR assembles the monthly filing by establishment and authority, validates that totals equal the
     contribution register, and obtains approval.
  5. The filing is submitted through the authority channel or a manual pack; UPR records the authority
     reference, acceptance, payment reference, and reconciliation.
  6. UPR produces the contribution certificate or statement evidence for the period.
- **Outputs:** Contribution register, filing, payment evidence, reconciliation, certificate evidence.
- **Controls:** Authority and track validation; cap; January wage basis; filing total reconciliation;
  dual approval; immutable filing evidence.
- **Exceptions:** An authority rejection requires a corrected filing version. A retroactive registration
  creates contributions for prior months with a reason. A GCC extension case uses its own rates.

### 6.4 UPR-PROC-004 — ILOE enrollment and premium cycle

- **Trigger:** Hire, annual renewal, monthly premium assessment, or termination.
- **Actors:** ILOE Administrator, Payroll Manager, HRS Data Steward.
- **Steps:**
  1. UPR determines ILOE eligibility or exemption and records the evidence.
  2. UPR determines the category from the basic wage, calculates the base premium and VAT, and applies
     the payer policy.
  3. UPR records the policy number, period, premium, and payer; monthly premiums are assessed and, when
     employee-paid, handed to PYR as a deduction.
  4. UPR monitors renewal and lapse, alerts the administrator, and records renewal or cancellation.
  5. On involuntary termination, UPR produces the claim evidence pack with the six-month average basic
     wage and benefit reference; the employee submits the claim.
- **Outputs:** Enrollment, premium schedule, payment evidence, lapse/renewal record, claim evidence.
- **Controls:** Category threshold; exemption evidence; VAT; policy period; payer policy; renewal alert.
- **Exceptions:** An exempt employee has no premium; a lapse stops premiums but retains claim history; a
  resignation is not an eligible claim.

### 6.5 UPR-PROC-005 — Semi-annual Emiratisation assessment

- **Trigger:** The configured 30 June and 31 December snapshot dates.
- **Actors:** Emiratisation Officer, HRS Data Steward, Payroll Manager, Finance and Treasury Controller.
- **Steps:**
  1. UPR captures the establishment headcount, skilled-job count, Emirati skilled-job count, and the
     employee list as at the snapshot date.
  2. UPR calculates the actual percentage, the target percentage for the year and milestone, the target
     count, and the gap.
  3. UPR calculates the monthly contribution for a 50+ establishment or the annual contribution for a
     covered 20–49 establishment, and records any fine evidence separately.
  4. The snapshot and contribution are reviewed and approved; the snapshot is filed or retained with the
     Nafis and Emiratisation evidence pack.
  5. UPR monitors the position between snapshots and alerts the Emiratisation Officer when the gap
     changes materially.
- **Outputs:** Snapshot, contribution projection/assessment, Nafis evidence pack, exception list.
- **Controls:** Skilled-job classification; headcount threshold; target table; contribution rate;
  approval; source evidence.
- **Exceptions:** A `NOT_CLASSIFIED` job is excluded and reported; a headcount crossing the threshold is
  handled by the category in force at the snapshot date; a rate change is effective-dated.

### 6.6 UPR-PROC-006 — Final settlement and payment handoff

- **Trigger:** Termination is approved and the final payroll is ready.
- **Actors:** UAE Payroll Compliance Officer, Payroll Manager, Finance and Treasury Controller, HRS Data
  Steward.
- **Steps:**
  1. UPR confirms the termination date, last working date, reason, and final unpaid salary and leave.
  2. UPR links the EOSB settlement, calculates leave payout and notice pay, collects other
     entitlements, and validates every deduction.
  3. UPR assembles the final settlement, checks the net and approvals, and issues the statement.
  4. UPR hands the payment instruction to PYR or CSB, records the payment reference, and closes the
     settlement when payment evidence is complete.
- **Outputs:** Final settlement statement, payment instruction, payment evidence, employee delivery
  evidence.
- **Controls:** EOSB minimum; permitted deductions; negative-net recovery approval; independent review
  and approval; no double payment.
- **Exceptions:** A missing EOSB component for a statutory-eligible employee blocks assembly; a disputed deduction is removed or escalated;
  a WPS-paid settlement is linked to the WPS file and excluded from the wage obligation total.

### 6.7 UPR-PROC-007 — Rule-pack change and legal review

- **Trigger:** New or amended UAE law, resolution, authority circular, or scheduled periodic review.
- **Actors:** UAE Payroll Compliance Officer, Legal and Regulatory Reviewer, Payroll Manager, Finance and
  Treasury Controller.
- **Steps:**
  1. UPR creates a draft rule pack with the new parameters, source references, effective dates, and
     review date.
  2. The impact assessment lists affected open WPS obligations, EOSB entitlements, pension
     contributions, ILOE premiums, and Emiratisation snapshots.
  3. The legal reviewer confirms the rule, effective date, and applicability, and records the legal-review
     reference.
  4. The Payroll Manager approves; UPR activates the pack on its effective date or, for a retrospective
     change, with an approved retrospective activation and impact report.
  5. Prior packs are superseded, not deleted; every assessment keeps the pack identifier and version it
     used.
- **Outputs:** Rule pack version, legal-review evidence, impact report, activation record.
- **Controls:** Legal review; no overlap or gap; checksum; immutable history; retrospective approval.
- **Exceptions:** An unapproved or unsourced pack cannot be activated; an overlap is rejected; a
  retrospective change requires recalculation of affected assessments and a disclosure note.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: Payroll (`PYR`), whose contract is defined locally in §7.2 as
`EXT-UPR-PYR-01`. Optional peers: Human Resources (`HRS`), Cash and Bank (`CSB`), and General Ledger
(`GNL`), whose contracts and degraded modes are defined in §7.2, §7.3 and §7.7. UPR owns the UAE
compliance rule packs and statutory artifacts listed in §2.1; it owns none of the employee master, pay
calculation, bank execution, or ledger data. Every external entity has a local view in §2.2, every
interface has a local contract, stub, and conformance scenarios, and every shared convention is
restated locally.

| Data | Owner | UPR access | UPR storage |
|---|---|---|---|
| Employee master, contract, job, leave entitlement | HRS or PYR | Read through `EXT-UPR-HRS-01` or the local classification import | Effective-dated classification snapshot |
| Payroll run, gross-to-net, pay elements, payslips | PYR | Read through `EXT-UPR-PYR-01` | Payroll extract snapshot used for each assessment |
| Payroll liabilities and journals | PYR | None; PYR posts | No journal; UPR stores calculation results and evidence |
| Bank accounts and payment execution | CSB | Read bank view; send WPS file through `EXT-UPR-CSB-01` | Masked bank details and execution evidence |
| Ledger balances, periods, account purposes | GNL | Optional read-only through `EXT-UPR-GNL-01` | Balance snapshot for reconciliation only |
| WPS obligations, files, submissions, escalation | UPR | Owns | Yes |
| EOSB entitlements, accruals, settlements | UPR | Owns | Yes |
| GPSSA/ADPF contributions and filings | UPR | Owns | Yes |
| ILOE enrollments and premiums | UPR | Owns | Yes |
| Emiratisation snapshots and contributions | UPR | Owns | Yes |
| Final settlement statements | UPR | Owns | Yes |

Interfaces inventory:

| Interface | Direction | Dependency | Owner | Purpose |
|---|---|---|---|---|
| `EXT-UPR-PYR-01` | Bidirectional (PYR ↔ UPR) | Required | PYR for pay data; UPR for statutory results | Payroll run and employee extract; statutory assessment results |
| `EXT-UPR-HRS-01` | Inbound (HRS → UPR) | Optional | HRS | Nationality, contract, work permit, service, job-skill, termination data |
| `EXT-UPR-GNL-01` | Inbound (GNL → UPR) | Optional | GNL | Read-only payroll liability balances for reconciliation |
| `EXT-UPR-CSB-01` | Outbound (UPR → CSB) | Optional | CSB | WPS file execution, acknowledgement, rejection, settlement |

### 7.2 Required Inbound Interfaces

#### EXT-UPR-PYR-01 — Payroll run and employee data exchange (v1.0.0)

- **Direction:** Bidirectional. UPR requests a committed payroll extract from PYR; UPR returns statutory
  assessment results for that run.
- **Dependency:** Required.
- **Owner:** PYR owns the payroll run, employee pay data, and payroll liabilities. UPR owns the statutory
  assessment and evidence.
- **Purpose:** Give UPR the minimum committed payroll data needed to calculate WPS, EOSB, pension, ILOE,
  Emiratisation, and final settlement amounts; return the results so PYR can include them in the payroll
  liability posting and payment instruction.
- **Trigger:** Payroll run commitment; start of the monthly WPS cycle; termination; a correction run; a
  rule-pack impact run.
- **Request — get run extract:**

```json
{
  "request_id": "a1f4c0d2-6b4e-4f7a-9c1d-2e8b7a6f5d40",
  "operation": "GET_RUN_EXTRACT",
  "payroll_run_id": "4c2a8f10-3d7b-4a91-8e6f-1b5c9d0e2a73",
  "legal_entity_id": "8d7e6f5a-4b3c-2d1e-0f9a-8b7c6d5e4f32",
  "wage_month": "2026-06",
  "include": ["EMPLOYEES", "EARNINGS", "DEDUCTIONS", "BANK", "SERVICE"]
}
```

- **Response — run extract:**

```json
{
  "request_id": "a1f4c0d2-6b4e-4f7a-9c1d-2e8b7a6f5d40",
  "payroll_run_id": "4c2a8f10-3d7b-4a91-8e6f-1b5c9d0e2a73",
  "run_status": "Committed",
  "period_start": "2026-06-01",
  "period_end": "2026-06-30",
  "pay_date": "2026-07-01",
  "currency": "AED",
  "employees": [
    {
      "employee_id": "e1a2b3c4-d5e6-4f70-8192-a3b4c5d6e7f8",
      "establishment_id": "b9c8d7e6-f5a4-4b3c-9d2e-1f0a9b8c7d6e",
      "full_name": "A. Employee",
      "identity_type": "EMIRATES_ID",
      "identity_number_masked": "784-****-*******-1",
      "join_date": "2024-03-01",
      "termination_date": null,
      "basic_wage": {"amount": "5000.00", "currency": "AED"},
      "allowances": [{"type": "HOUSING", "amount": {"amount": "2000.00", "currency": "AED"}}],
      "deductions": [{"type": "LOAN", "amount": {"amount": "500.00", "currency": "AED"}, "lawful": true}],
      "gross_wage": {"amount": "7000.00", "currency": "AED"},
      "net_wage": {"amount": "6500.00", "currency": "AED"},
      "aed_equivalent_net": {"amount": "6500.00", "currency": "AED"},
      "aed_rate_used": "1.000000000000",
      "bank_account": {"iban_masked": "AE**...**1234", "bank_name": "Example Bank"},
      "payment_method": "WPS",
      "unpaid_absence_days": "0.00",
      "leave_days_payable": "0.00"
    }
  ],
  "totals": {"employee_count": 1, "gross_wage": "7000.00", "net_wage": "6500.00"}
}
```

- **Request — publish statutory results:**

```json
{
  "request_id": "a1f4c0d2-6b4e-4f7a-9c1d-2e8b7a6f5d40",
  "operation": "PUBLISH_STATUTORY_RESULTS",
  "payroll_run_id": "4c2a8f10-3d7b-4a91-8e6f-1b5c9d0e2a73",
  "rule_pack_id": "2f3e4d5c-6b7a-8c9d-0e1f-2a3b4c5d6e7f",
  "results": [
    {"employee_id": "e1a2b3c4-d5e6-4f70-8192-a3b4c5d6e7f8",
     "wps_net_payable": {"amount": "6500.00", "currency": "AED"},
     "eosb_accrual": {"amount": "287.67", "currency": "AED"},
     "pension_employee": {"amount": "0.00", "currency": "AED"},
     "pension_employer": {"amount": "0.00", "currency": "AED"},
     "iloe_base_premium": {"amount": "5.00", "currency": "AED"},
     "iloe_vat": {"amount": "0.25", "currency": "AED"},
     "iloe_total": {"amount": "5.25", "currency": "AED"},
     "status": "Assessed"}
  ],
  "result_hash": "9f2c1e...",
  "calculated_at": "2026-07-01T08:15:00+04:00"
}
```

- **Success result:** The extract contains every employee in the run, all required fields, and a
  `Committed` status. The result publication is accepted once and returns a result acknowledgement with
  the same `request_id`.
- **Business errors:** UPR-E-001 (classification missing for an employee), UPR-E-003 (extract
  incomplete, currency mismatch, missing AED equivalent), UPR-E-004 (file or assessment total does not
  reconcile), UPR-E-013 (EOSB data invalid), UPR-E-017 (pension wage or split invalid). If PYR refuses
  the request, UPR records the peer `code` and `message` and maps the refusal to UPR-E-003.
- **Idempotency:** `request_id` identifies the exchange; `payroll_run_id` and `rule_pack_id` identify
  the result version. Replaying the same `request_id` returns the original response and does not create
  a second assessment. A new rule pack creates a new result version with the same run and a new
  `request_id`; PYR must retain both versions.
- **Timing:** Extract is requested after run commitment and before the WPS file is assembled. Results
  are published before PYR commits payroll liabilities or prepares the payment instruction. If PYR
  commits before results are accepted, PYR must not treat the statutory amounts as final.
- **Standalone stub:** A local payroll extract file with the same JSON shape is loaded through a manual
  import. The stub validates the header, employee count, currency, and totals; assigns deterministic
  employee IDs where missing; and returns the same result shape. The stub fixture contains at least
  one expatriate, one UAE national, one GCC national, one WPS-excluded employee, and one ILOE-exempt
  employee.
- **Data ownership:** UPR stores a snapshot of the extract and results used for each assessment. UPR
  never writes payroll runs, pay elements, payslips, or payroll liabilities. PYR may store the statutory
  results and must not assume they are journals.
- **Conformance scenarios:**
  1. Committed run with 3 employees and complete data → extract accepted, 3 assessments created.
  2. Run in `Calculated` status → request rejected with UPR-E-003; no assessment created.
  3. Replay the same `request_id` → original result returned; no duplicate assessment.
  4. Employee with no active classification → extract accepted but that employee is rejected with
     UPR-E-001; the other employees are assessed.

#### 7.2.1 Optional Inbound Interfaces

#### EXT-UPR-HRS-01 — Employee regulatory data feed (v1.0.0)

- **Direction:** Inbound (HRS → UPR).
- **Dependency:** Optional.
- **Owner:** HRS; UPR consumes and snapshots.
- **Purpose:** Supply nationality, contract, work permit, service, job-skill, unpaid leave, and
  termination reason data that PYR does not own.
- **Trigger:** Hire, change, termination, leave approval, or a daily reconciliation feed.
- **Request:**

```json
{
  "feed_batch_id": "c7d8e9f0-1a2b-4c3d-8e9f-0a1b2c3d4e5f",
  "sequence": 1042,
  "sent_at": "2026-07-01T09:00:00+04:00",
  "records": [
    {"record_id": "d1e2f3a4-b5c6-4d7e-8f90-a1b2c3d4e5f6",
     "record_type": "EMPLOYEE_REGULATORY",
     "employee_id": "e1a2b3c4-d5e6-4f70-8192-a3b4c5d6e7f8",
     "nationality_code": "IN",
     "nationality_category": "EXPATRIATE",
     "contract_type": "FULL_TIME",
     "work_permit_type": "EMPLOYMENT",
     "service_start_date": "2024-03-01",
     "job_skill_level": "SKILLED",
     "job_title": "Accountant",
     "unpaid_leave_periods": [],
     "change_effective_date": "2026-07-01"}
  ]
}
```

- **Response:**

```json
{"feed_batch_id": "c7d8e9f0-1a2b-4c3d-8e9f-0a1b2c3d4e5f",
 "accepted": 1, "rejected": 0,
 "errors": []}
```

- **Success result:** Every record accepted, or partial acceptance with per-record errors; accepted
  records create or update effective-dated profiles.
- **Business errors:** UPR-E-001 (invalid or overlapping classification), UPR-E-002 (exclusion or
  exemption without evidence).
- **Idempotency:** `record_id` is unique; a replay does not duplicate a profile version. A stale
  `sequence` is rejected and does not overwrite newer data.
- **Timing:** Before the next assessment. A late hire record does not retroactively change a released
  WPS file; it creates a correction assessment and, where applicable, a new WPS file version.
- **Standalone stub:** A manual classification import with the same record shape; the stub validates
  required fields, evidence references, and effective dates.
- **Data ownership:** UPR stores the effective-dated profile and the evidence reference; it does not
  write HRS employee records.
- **Conformance scenarios:**
  1. Valid expatriate record → profile created and included in the next assessment.
  2. UAE national with `eosb_scheme = STATUTORY` → rejected with UPR-E-001; prior profile unchanged.
  3. Replay the same `record_id` → no duplicate; accepted count unchanged.
  4. Stale sequence → batch rejected; stored profiles unchanged.

#### EXT-UPR-GNL-01 — Payroll liability balance inquiry (v1.0.0)

- **Direction:** Inbound response to a UPR inquiry (UPR → GNL).
- **Dependency:** Optional.
- **Owner:** GNL; UPR reads only.
- **Purpose:** Compare UPR's statutory liability evidence with PYR's posted payroll liability balances for
  reconciliation. This interface never posts and never changes a balance.
- **Trigger:** Statutory reconciliation, period close, or audit sample.
- **Request:**

```json
{
  "request_id": "f1a2b3c4-d5e6-4f70-8192-a3b4c5d6e7f8",
  "ledger_id": "a9b8c7d6-e5f4-4a3b-9c2d-1e0f9a8b7c6d",
  "legal_entity_id": "8d7e6f5a-4b3c-2d1e-0f9a-8b7c6d5e4f32",
  "period_id": "b1c2d3e4-f5a6-4b7c-8d9e-0f1a2b3c4d5e",
  "account_purposes": ["PAYROLL_PAYABLE", "PAYROLL_ACCRUAL", "SOCIAL_INSURANCE_PAYABLE",
                       "BENEFIT_PAYABLE", "PAYROLL_CLEARING"]
}
```

- **Response:**

```json
{
  "request_id": "f1a2b3c4-d5e6-4f70-8192-a3b4c5d6e7f8",
  "balances": [
    {"account_purpose": "SOCIAL_INSURANCE_PAYABLE", "account_code": "220300",
     "closing_balance": {"amount": "6000.00", "currency": "AED"},
     "last_posting_date": "2026-06-30"}
  ],
  "as_of": "2026-06-30T23:59:59+04:00"
}
```

- **Success result:** Balances returned for the requested purposes; missing purposes are listed as
  unmapped.
- **Business errors:** UPR-E-003 if GNL is unavailable or the period is unknown; UPR-E-025 if the
  response is incomplete for a reconciliation.
- **Idempotency:** `request_id` is unique; the inquiry changes nothing and may be repeated safely.
- **Timing:** At reconciliation; a stale response is rejected by comparing `as_of` with the
  reconciliation date.
- **Standalone stub:** A local balance table with deterministic balances for the configured purposes;
  returns `unmapped` for any purpose not in the stub chart.
- **Data ownership:** UPR stores only the balance snapshot used in the reconciliation; it never writes
  GNL accounts, periods, or journals.
- **Conformance scenarios:**
  1. All purposes mapped and balances returned → reconciliation can compare.
  2. One purpose unmapped → the purpose is listed; reconciliation is incomplete but not blocked.
  3. GNL unavailable → UPR falls back to PYR-reported liability totals and flags the reconciliation.
  4. Replay the same `request_id` → identical response; no side effect.

### 7.3 Provided Outbound Interfaces

#### EXT-UPR-CSB-01 — WPS file execution and settlement confirmation (v1.0.0)

- **Direction:** Outbound request and inbound response (UPR → CSB → bank or exchange house).
- **Dependency:** Optional.
- **Owner:** CSB owns bank accounts, payment execution, and settlement. UPR owns the WPS file, its
  statutory content, and the evidence.
- **Purpose:** Deliver a released WPS payment file for execution and receive the submission,
  rejection, and settlement result that UPR needs for the obligation.
- **Trigger:** WPS file reaches `Released`.
- **Request:**

```json
{
  "request_id": "1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d",
  "wps_file_id": "2b3c4d5e-6f7a-4b8c-9d0e-1f2a3b4c5d6e",
  "file_reference": "WPS-2026-06-001",
  "establishment_id": "b9c8d7e6-f5a4-4b3c-9d2e-1f0a9b8c7d6e",
  "payer_bank_account_id": "3c4d5e6f-7a8b-4c9d-0e1f-2a3b4c5d6e7f",
  "wage_month": "2026-06",
  "due_date": "2026-07-01",
  "currency": "AED",
  "line_count": 3,
  "total_net": {"amount": "16500.00", "currency": "AED"},
  "control_checksum": "7d1e9a...",
  "lines": [
    {"employee_id": "e1a2b3c4-d5e6-4f70-8192-a3b4c5d6e7f8",
     "iban_masked": "AE**...**1234",
     "net_wage": {"amount": "6500.00", "currency": "AED"},
     "payment_date": "2026-07-01"},
    {"employee_id": "f2b3c4d5-e6f7-4a8b-9c0d-1e2f3a4b5c6d",
     "iban_masked": "AE**...**5678",
     "net_wage": {"amount": "5000.00", "currency": "AED"},
     "payment_date": "2026-07-01"},
    {"employee_id": "a3c4d5e6-f7a8-4b9c-0d1e-2f3a4b5c6d7e",
     "iban_masked": "AE**...**9012",
     "net_wage": {"amount": "5000.00", "currency": "AED"},
     "payment_date": "2026-07-01"}
  ]
}
```

- **Response:**

```json
{
  "request_id": "1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d",
  "wps_file_id": "2b3c4d5e-6f7a-4b8c-9d0e-1f2a3b4c5d6e",
  "channel_reference": "CSB-WPS-2026-06-0001",
  "status": "Accepted",
  "accepted_line_count": 3,
  "rejected_line_count": 0,
  "accepted_amount": {"amount": "16500.00", "currency": "AED"},
  "settlement_date": "2026-07-01",
  "rejections": []
}
```

- **Success result:** The file is accepted with all lines, or a controlled partial acceptance with
  rejection details; UPR records the submission and reconciles the accepted amount.
- **Business errors:** UPR-E-008 (submission rejected or partially accepted), UPR-E-009 (settlement
  amount or date does not reconcile), UPR-E-025 (no channel reference or evidence). CSB may return its
  own business error code; UPR stores it and presents the UPR error that governs the business step.
- **Idempotency:** `request_id` and `file_reference` are unique. Replaying a request returns the
  original channel result and does not pay twice. A new file version uses a new `file_reference`.
- **Timing:** After release and before the due date. A file released after the due date is still
  submitted and the obligation is marked `Late`.
- **Standalone stub:** A local file store that accepts any released file with a valid checksum, returns
  a deterministic channel reference and acceptance, and can be configured to reject a chosen line or
  the whole file. It never moves money.
- **Data ownership:** CSB owns the bank leg and execution record; UPR stores only the masked file,
  channel reference, accepted and rejected counts, settlement amount, and evidence. UPR does not
  reconcile the bank account itself.
- **Conformance scenarios:**
  1. Released file with 3 valid lines → accepted once; UPR records submission and accepted amount.
  2. One line rejected → partial acceptance; UPR records rejection and requires a new version.
  3. Same `request_id` replayed → original result returned; no second payment.
  4. File total differs from the response accepted amount → UPR-E-009; obligation remains open.

---
### 7.4 Published Events

All events are business facts in the past tense, versioned, and named
`evt.upr.<object>.<action>`. Payloads carry internal identifiers, not unmasked identity numbers.

| Event | Version | Trigger | Ordering key | Idempotency key | Primary consumers |
|---|---|---|---|---|---|
| `evt.upr.wps.file.generated` | 1.0.0 | WPS file reaches `Validated` | `establishment_id + wage_month` | `wps_file_id + file_version` | PYR, Compliance reporting |
| `evt.upr.wps.file.released` | 1.0.0 | WPS file reaches `Released` | `establishment_id + wage_month` | `wps_file_id + file_version` | CSB, PYR, Compliance reporting |
| `evt.upr.wps.submission.recorded` | 1.0.0 | Submission evidence recorded | `establishment_id + wage_month` | `submission_id` | PYR, CSB, Compliance reporting |
| `evt.upr.wps.obligation.status_changed` | 1.0.0 | Obligation status changes | `establishment_id + wage_month` | `obligation_id + status + changed_at` | Compliance reporting, Finance |
| `evt.upr.wps.escalation.raised` | 1.0.0 | Escalation stage created | `establishment_id + wage_month` | `compliance_event_id` | Compliance case, Payroll Manager |
| `evt.upr.eosb.accrued` | 1.0.0 | Monthly accrual accepted by PYR | `employee_id + period` | `accrual_id` | PYR, GNL (reference only) |
| `evt.upr.eosb.settled` | 1.0.0 | EOSB settlement approved or paid | `employee_id + termination_date` | `eosb_settlement_id` | PYR, Finance |
| `evt.upr.pension.contribution.assessed` | 1.0.0 | Pension contribution assessed | `establishment_id + contribution_month` | `gpssa_contribution_id` | PYR, Finance |
| `evt.upr.iloe.premium.assessed` | 1.0.0 | ILOE premium assessed | `establishment_id + premium_month` | `iloe_premium_id` | PYR, Finance |
| `evt.upr.emiratisation.snapshot.completed` | 1.0.0 | Snapshot approved or filed | `establishment_id + snapshot_period` | `emiratisation_snapshot_id` | Compliance reporting, Finance |
| `evt.upr.final_settlement.issued` | 1.0.0 | Final settlement statement issued | `employee_id + termination_date` | `final_settlement_id` | PYR, CSB, Finance |

Minimum payloads:

```json
{
  "evt.upr.wps.file.generated": {
    "wps_file_id": "uuid", "obligation_id": "uuid", "establishment_id": "uuid",
    "wage_month": "2026-06", "due_date": "2026-07-01", "line_count": 3,
    "total_net": "16500.00", "currency": "AED", "rule_pack_id": "uuid",
    "generated_at": "datetime"
  },
  "evt.upr.wps.file.released": {
    "wps_file_id": "uuid", "establishment_id": "uuid", "wage_month": "2026-06",
    "released_by": "uuid", "released_at": "datetime", "total_net": "16500.00"
  },
  "evt.upr.wps.submission.recorded": {
    "submission_id": "uuid", "wps_file_id": "uuid", "channel": "BANK",
    "accepted_line_count": 3, "rejected_line_count": 0,
    "accepted_amount": "16500.00", "channel_reference": "string"
  },
  "evt.upr.wps.obligation.status_changed": {
    "obligation_id": "uuid", "establishment_id": "uuid", "wage_month": "2026-06",
    "from_status": "Pending", "to_status": "Shortfall",
    "compliance_ratio": "0.830000", "changed_at": "datetime"
  },
  "evt.upr.wps.escalation.raised": {
    "compliance_event_id": "uuid", "obligation_id": "uuid", "stage": "DAY_2_ALERT",
    "stage_date": "2026-07-02", "action_required": "string"
  },
  "evt.upr.eosb.accrued": {
    "accrual_id": "uuid", "employee_id": "uuid", "period_start": "2026-06-01",
    "period_end": "2026-06-30", "accrual_amount": "394.52",
    "closing_balance": "5000.00", "rule_pack_id": "uuid"
  },
  "evt.upr.eosb.settled": {
    "eosb_settlement_id": "uuid", "employee_id": "uuid", "termination_date": "2026-07-01",
    "service_years": "6.0000", "eosb_payable": "53260.27", "net_eosb": "50260.27"
  },
  "evt.upr.pension.contribution.assessed": {
    "gpssa_contribution_id": "uuid", "employee_id": "uuid", "contribution_month": "2026-06",
    "authority": "GPSSA", "track": "NEW_26", "pensionable_wage": "15000.00",
    "employee_amount": "1650.00", "employer_amount": "1875.00",
    "government_amount": "375.00", "total_amount": "3900.00"
  },
  "evt.upr.iloe.premium.assessed": {
    "iloe_premium_id": "uuid", "employee_id": "uuid", "premium_month": "2026-06",
    "category": "A", "base_premium": "5.00", "vat_amount": "0.25",
    "total_premium": "5.25", "payer": "EMPLOYEE"
  },
  "evt.upr.emiratisation.snapshot.completed": {
    "emiratisation_snapshot_id": "uuid", "establishment_id": "uuid",
    "snapshot_period": "H1", "period_end_date": "2026-06-30",
    "skilled_job_count": 800, "emirati_skilled_count": 64,
    "target_count": 80, "gap_count": 16
  },
  "evt.upr.final_settlement.issued": {
    "final_settlement_id": "uuid", "employee_id": "uuid", "termination_date": "2026-07-01",
    "net_amount": "68506.85", "payment_method": "BANK_TRANSFER", "statement_reference": "string"
  }
}
```

Duplicate and out-of-order behavior: a consumer must be idempotent by the stated idempotency key. A
duplicate event is ignored after the first application. Events are ordered by the ordering key; an
out-of-order event is applied if its business effect is still valid, otherwise it is stored and
reported as a sequence exception. Unknown optional payload fields are ignored; an unknown event name
or major version is rejected and reported, never guessed.

### 7.5 Consumed Events

| Event | Producer | UPR behavior | Duplicate | Out-of-order | Unknown |
|---|---|---|---|---|---|
| `evt.pyr.run.committed` | PYR | Starts the WPS and statutory assessment for the run | Ignored by `payroll_run_id` | If a later run is already committed, the older event is stored and flagged; it does not overwrite the newer assessment | Ignored with a recorded exception |
| `evt.pyr.run.reversed` | PYR | Marks linked assessments as requiring reversal or correction; no journal is reversed by UPR | Ignored by `payroll_run_id + reversal_id` | Applied only if the reversal is for the current run version | Ignored with a recorded exception |
| `evt.hrs.employee.terminated` | HRS | Opens the EOSB and final settlement workflow | Ignored by `employee_id + termination_date` | If a later termination exists, the older event is stored and flagged | Ignored with a recorded exception |
| `evt.hrs.employee.changed` | HRS | Updates the effective-dated classification or flags a review | Ignored by `employee_id + effective_date + change_type` | A stale `effective_date` does not overwrite a newer profile | Ignored with a recorded exception |
| `evt.csb.payment.settled` | CSB | Updates WPS or final settlement payment evidence and reconciliation | Ignored by `bank_account_id + payment_reference` | Applied only if the settlement date is not older than the recorded evidence | Ignored with a recorded exception |

UPR never changes payroll, employee, bank, or ledger data in response to a consumed event. It changes
only its own assessments and evidence.

### 7.6 General Ledger Posting Contract

**UPR posts no journal entries.** UPR does not create a `JournalEntry`, does not call a GNL posting
interface, does not own or map an account purpose, does not define a posting template, does not
determine a posting period, and does not reverse or reclassify a journal. There is no debit/credit
example in this specification because UPR has no posting. Every accounting consequence of a UPR
calculation is posted by PYR under PYR's own contract.

| Business event | Accounting consequence | Posting module | UPR artifact | Timing |
|---|---|---|---|---|
| WPS file released and paid | Reduce payroll payable and bank; any unpaid balance remains a liability | PYR | WPS file, submission, settlement reconciliation | On PYR payment posting |
| EOSB monthly accrual | Increase EOSB expense and accrual | PYR | `EosbAccrual` and handoff result | On payroll commit |
| EOSB settlement | Reduce EOSB accrual/liability and recognize the payment | PYR | `EosbSettlement` and final settlement component | On settlement payment |
| Pension contribution | Recognize employee withholding, employer expense, and government share | PYR | Contribution register and filing evidence | On payroll commit or filing |
| ILOE premium | Recognize employee deduction or employer benefit cost | PYR | Premium register and payment evidence | On payroll commit or premium payment |
| Emiratisation contribution | Recognize the statutory contribution or fine expense | PYR | Snapshot and contribution assessment | On assessment or payment |
| Final settlement | Settle payroll liabilities and pay net | PYR | Final settlement statement and payment reference | On final settlement payment |

The contract boundary is therefore:

| Item | UPR | PYR |
|---|---|---|
| Gross-to-net pay | Consumes | Owns |
| Payroll liability account purposes | None | Owns and maps |
| Journal entry and posting date | None | Owns |
| Period acceptance and reversal | None | Owns |
| Rounding and residual in the journal | Supplies exact statutory amounts; no residual allocation | Rounds and balances the journal |
| Payment execution | Prepares WPS file and evidence | Owns the payroll payment instruction and bank leg through CSB |
| Statutory evidence | Owns | Stores a reference |

- **Account purposes used for reconciliation only:** UPR may read `PAYROLL_PAYABLE`, `PAYROLL_ACCRUAL`,
  `SOCIAL_INSURANCE_PAYABLE`, `BENEFIT_PAYABLE`, and `PAYROLL_CLEARING` through `EXT-UPR-GNL-01`. It
  never writes them and never asserts a mapping.
- **Rounding and residual:** UPR supplies amounts rounded to AED 0.01 per component. PYR is responsible
  for any journal-level residual and must not change the statutory amount to make a journal balance.
- **Idempotency:** a UPR result version is unique by `payroll_run_id + rule_pack_id + result_hash`. PYR
  may receive a corrected result version; it must retain the prior version and post only one liability
  per source event.
- **Rejection behavior:** if PYR rejects a UPR result because an employee is unknown or a period is
  closed, UPR stores the rejection, keeps the evidence in `Calculated`/`Rejected` state, and does not
  mark the statutory obligation as final. UPR does not retry a posting, because there is no posting.
- **No implicit posting:** a UPR report, filing, settlement statement, or event is never a substitute
  for a journal. If an implementation creates a journal from a UPR artifact, that is a PYR
  responsibility and a separate conformance concern.

### 7.7 Standalone and Degraded Modes

| Missing peer or channel | Capability lost | What still works | Actor information | Retained for later completion | Production allowed |
|---|---|---|---|---|---|
| PYR | Committed payroll, liability posting, payment instruction | UPR calculates from an imported payroll extract; WPS, EOSB, pension, ILOE, Emiratisation, and final settlement evidence are produced | Assessment is marked `ManualExtract`; the compliance officer and finance controller are informed that no payroll liability has been posted | Extract, assessments, files, and evidence are retained; PYR can accept results later through `EXT-UPR-PYR-01` | Conditional: allowed for calculation and filing evidence with dual review; not allowed as the payroll system of record or as a substitute for PYR posting |
| HRS | Automated nationality, contract, work-permit, service, job-skill, termination data | Manual classification import and evidence upload; all statutory calculations continue | Profiles are marked `ManualSource`; the HRS data steward must confirm before filing | Import batch and evidence are retained | Yes, with manual classification evidence |
| CSB | Automated WPS file execution, bank acknowledgement, settlement matching | WPS file export for manual upload; manual submission reference and settlement evidence; final settlement payment handoff by PYR | WPS Officer is informed that execution is manual and the due date is unchanged | File, manual reference, and bank evidence are retained for reconciliation | Yes, with manual payment and reconciliation evidence |
| GNL | Automated liability balance inquiry for reconciliation | UPR reconciles against PYR-reported liability totals; all statutory work continues | Reconciliation is marked `PYR-Basis`; the finance controller is informed of the reduced independent evidence | PYR totals and reconciliation workpaper are retained | Yes; UPR does not post, so no accounting capability is lost |
| Authority or bank channel | Integrated submission or acknowledgement | Manual filing or payment pack with control totals, approval, and external reference | The administrator is informed that the step is manual and the deadline is unchanged | Pack, reference, and confirmation are retained | Yes, with manual evidence and dual review |
| UAE bank calendar | Holiday-aware funding planning | Default Saturday/Sunday weekend and configured holidays; due date never moves | Treasury is informed of the next banking day for funding only | Calendar can be loaded later; due date and evidence are unchanged | Yes |

Manual modes do not relax any statutory deadline, approval, or evidence requirement. A manual step is
valid only when the actor, timestamp, external reference, and evidence are recorded.

### 7.8 Contract Test Scenarios

| ID | Interface | Scenario | Expected result |
|---|---|---|---|
| UPR-CT-001 | EXT-UPR-PYR-01 | Committed run with 3 complete employees | Extract accepted; 3 assessments created; result published once |
| UPR-CT-002 | EXT-UPR-PYR-01 | Run in `Calculated` status | Rejected with UPR-E-003; no assessment |
| UPR-CT-003 | EXT-UPR-PYR-01 | Replay the same `request_id` | Original result returned; no duplicate assessment |
| UPR-CT-004 | EXT-UPR-PYR-01 | Employee without an active classification | Other employees assessed; that employee rejected with UPR-E-001 |
| UPR-CT-005 | EXT-UPR-PYR-01 | Payroll run reversed after assessment | Linked assessments flagged; no journal reversed by UPR; PYR handles the posting reversal |
| UPR-CT-006 | EXT-UPR-PYR-01 | Rule pack changes after the first result | New result version with a new `request_id`; prior version retained |
| UPR-CT-007 | EXT-UPR-HRS-01 | Valid expatriate record | Profile created; included in next assessment |
| UPR-CT-008 | EXT-UPR-HRS-01 | UAE national with statutory EOSB | Rejected with UPR-E-001; prior profile unchanged |
| UPR-CT-009 | EXT-UPR-HRS-01 | Replay the same `record_id` | No duplicate; accepted count unchanged |
| UPR-CT-010 | EXT-UPR-HRS-01 | Stale `sequence` | Batch rejected; stored profiles unchanged |
| UPR-CT-011 | EXT-UPR-CSB-01 | Released file with 3 valid lines | Accepted once; submission and settlement recorded |
| UPR-CT-012 | EXT-UPR-CSB-01 | One line rejected | Partial acceptance; new file version required; obligation open |
| UPR-CT-013 | EXT-UPR-CSB-01 | Replay the same `request_id` | Original result returned; no second payment |
| UPR-CT-014 | EXT-UPR-CSB-01 | Accepted amount differs from file total | UPR-E-009; reconciliation open |
| UPR-CT-015 | EXT-UPR-GNL-01 | All purposes mapped | Balance snapshot returned; reconciliation compares |
| UPR-CT-016 | EXT-UPR-GNL-01 | One purpose unmapped | Purpose listed; reconciliation incomplete, not blocked |
| UPR-CT-017 | EXT-UPR-GNL-01 | GNL unavailable | Fallback to PYR totals; reconciliation marked `PYR-Basis` |
| UPR-CT-018 | Consumed event | Duplicate `evt.pyr.run.committed` | Ignored; no duplicate assessment |
| UPR-CT-019 | Consumed event | Out-of-order `evt.csb.payment.settled` | Stored and flagged; newer evidence not overwritten |
| UPR-CT-020 | Consumed event | Unknown event name | Rejected and reported; no data change |
| UPR-CT-021 | EXT-UPR-CSB-01 | Manual mode with no channel reference | UPR-E-025; submission not marked accepted |
| UPR-CT-022 | EXT-UPR-PYR-01 | PYR rejects a result because the period is closed | Result kept as `Rejected`; obligation not marked final; evidence retained |

## 8. Reports and Inquiries

Reports are business inquiries. Layout, chart type, and rendering are out of scope. Every report states
its grain, parameters, columns, totals, drill-down, recipients, and reconciliation purpose.

### 8.1 UPR-RPT-001 — WPS monthly compliance summary

- **Business question:** Which establishments are compliant for the wage month, and where is the
  exposure?
- **Grain:** One row per establishment and wage month.
- **Parameters:** Legal entity, establishment, wage month, status, sector, employee-count band.
- **Columns:** Wage month, establishment, due date, eligible count, excluded count, total wages due,
  paid on time, paid late, compliance ratio, threshold, status, open escalation stage, open case.
- **Totals:** Count of establishments by status; total wages due, paid, and unpaid; weighted compliance
  ratio.
- **Drill-down:** `WpsObligation` → `WpsPaymentFile` → `WpsFileLine`; escalation events and case.
- **Recipients:** Payroll Manager, UAE Payroll Compliance Officer, Finance Controller.
- **Reconciliation purpose:** Proves that every establishment and wage month has an assessed obligation
  and that the 85% test is complete.

### 8.2 UPR-RPT-002 — WPS payment file register

- **Business question:** Which WPS files exist, in which version, and what are their control totals?
- **Grain:** One row per WPS file version.
- **Parameters:** Legal entity, establishment, wage month, status, prepared/approved/released dates.
- **Columns:** File reference, version, wage month, due date, status, line count, total basic, total
  allowances, total deductions, total net, checksum, prepared by, approved by, released by, superseded
  file.
- **Totals:** File count by status; total net by month and establishment.
- **Drill-down:** File → lines; approval evidence; submission.
- **Recipients:** WPS Officer, Internal Auditor.
- **Reconciliation purpose:** Proves file version control and that no released file was edited.

### 8.3 UPR-RPT-003 — WPS 85% test and shortfall

- **Business question:** What is the paid-on-time ratio, what is the threshold amount, and who is
  unpaid?
- **Grain:** One row per obligation; a second section at employee level.
- **Parameters:** Wage month, establishment, status, minimum ratio.
- **Columns:** Establishment, wage month, total wages due, paid on time, ratio, threshold, threshold
  amount, shortfall, unpaid balance, employee count unpaid, largest unpaid employee.
- **Totals:** Total shortfall, total unpaid, count of obligations below threshold.
- **Drill-down:** Obligation → employee-level unpaid list → WPS line and payment evidence.
- **Recipients:** Compliance Officer, Payroll Manager, Finance Controller.
- **Reconciliation purpose:** Separates the 85% compliance test from the employee-level arrears
  obligation.

### 8.4 UPR-RPT-004 — WPS escalation and case aging

- **Business question:** Which obligations have reached a day 2/5/11/16/21 stage, and how old are the
  open actions?
- **Grain:** One row per compliance event or open case.
- **Parameters:** Stage, status, establishment, due date range, owner, aging bucket.
- **Columns:** Establishment, wage month, due date, stage, stage date, action, status, case owner,
  days open, next deadline, evidence status.
- **Totals:** Event count by stage and status; aged case count; overdue actions.
- **Drill-down:** Event → obligation → case → correspondence and evidence.
- **Recipients:** Compliance Officer, Payroll Manager, Legal.
- **Reconciliation purpose:** Proves escalation dates are calculated correctly and actions are not
  dropped.

### 8.5 UPR-RPT-005 — WPS submission and reconciliation evidence

- **Business question:** Does the submitted and settled amount equal the file and the payroll?
- **Grain:** One row per submission and reconciliation.
- **Parameters:** Establishment, wage month, channel, status, difference tolerance.
- **Columns:** File reference, channel, submitted at, channel reference, accepted lines, rejected
  lines, accepted amount, bank settled amount, payroll net payable, difference, reconciliation status,
  sign-off.
- **Totals:** Total submitted, accepted, settled, and difference.
- **Drill-down:** Submission → file lines → bank settlement evidence.
- **Recipients:** WPS Officer, Finance Controller, Internal Auditor.
- **Reconciliation purpose:** Proves the three-way agreement between file, submission, and bank.

### 8.6 UPR-RPT-006 — EOSB entitlement register

- **Business question:** What is each employee's EOSB entitlement, scheme, service, and cap position?
- **Grain:** One row per employee entitlement at a date.
- **Parameters:** Legal entity, establishment, scheme, service band, as-of date, nationality category.
- **Columns:** Employee, establishment, scheme, service start, service years, last basic wage, last
  total wage, accrued days, accrued amount, cap, payable, status, rule pack.
- **Totals:** Accrued amount, payable amount, cap-limited count, by scheme and establishment.
- **Drill-down:** Entitlement → accruals and settlements; wage history.
- **Recipients:** Payroll Manager, Finance Controller, Actuarial/Finance.
- **Reconciliation purpose:** Supports the EOSB liability and the basic-wage basis review.

### 8.7 UPR-RPT-007 — EOSB accrual and liability movement

- **Business question:** How did the EOSB liability move during the period, and does it roll forward?
- **Grain:** One row per employee and payroll period.
- **Parameters:** Legal entity, period, establishment, scheme.
- **Columns:** Opening balance, accrual, remeasurement, settlements, closing balance, handoff status,
  PYR acceptance, variance.
- **Totals:** Opening, accrual, settlements, closing; variance to PYR-reported liability.
- **Drill-down:** Accrual → entitlement → calculation evidence → PYR result.
- **Recipients:** Finance Controller, Payroll Manager, Internal Auditor.
- **Reconciliation purpose:** Proves `opening + accrual − settlements = closing` and agreement with PYR.

### 8.8 UPR-RPT-008 — EOSB settlement statement

- **Business question:** What EOSB is due at termination, and how was it calculated?
- **Grain:** One row per EOSB settlement.
- **Parameters:** Employee, termination date range, establishment, status, termination reason.
- **Columns:** Employee, termination date, reason, service years, band days, basic wage, daily wage,
  gross, cap, payable, permitted offsets, net, approval, payment reference.
- **Totals:** Gross, payable, offsets, net; count by reason.
- **Drill-down:** Settlement → entitlement → service and wage evidence → final settlement.
- **Recipients:** Employee, Payroll Manager, Finance.
- **Reconciliation purpose:** Provides the employee-facing and audit evidence for the statutory
  calculation.

### 8.9 UPR-RPT-009 — Pension contribution register

- **Business question:** What pension contribution is due per employee, authority, track, and month?
- **Grain:** One row per employee, authority, and contribution month.
- **Parameters:** Legal entity, establishment, authority, track, sector, month, status.
- **Columns:** Employee, authority, track, sector, pensionable wage, cap, days, factor, employee
  amount, employer amount, government amount, total, filing, status.
- **Totals:** Employee, employer, government, total; count by authority and track.
- **Drill-down:** Contribution → filing → employee pension profile and wage basis.
- **Recipients:** Pension Administrator, Finance Controller.
- **Reconciliation purpose:** Proves the split, cap, and filing totals.

### 8.10 UPR-RPT-010 — Pension filing reconciliation

- **Business question:** Does the filed and paid pension amount equal the contribution register?
- **Grain:** One row per filing.
- **Parameters:** Authority, establishment, contribution month, status.
- **Columns:** Filing reference, authority, month, contribution count, total wage, employee total,
  employer total, government total, total amount, filed amount, paid amount, difference, status,
  authority reference, payment reference.
- **Totals:** Filed, accepted, paid, difference.
- **Drill-down:** Filing → contributions → payment evidence.
- **Recipients:** Pension Administrator, Finance Controller, Internal Auditor.
- **Reconciliation purpose:** Proves filing-to-register and payment-to-filing agreement.

### 8.11 UPR-RPT-011 — ILOE enrollment and premium register

- **Business question:** Who is enrolled, in which category, at what premium, and who pays?
- **Grain:** One row per employee enrollment and premium month.
- **Parameters:** Legal entity, establishment, category, payer, policy period, status.
- **Columns:** Employee, category, basic wage at enrollment, policy start/end, base premium, VAT,
  monthly total, annual total, payer, employee share, employer share, status, lapse/renewal.
- **Totals:** Premium and VAT by category and payer; active, lapsed, and exempt counts.
- **Drill-down:** Enrollment → premiums → payment evidence → claim evidence.
- **Recipients:** ILOE Administrator, Payroll Manager.
- **Reconciliation purpose:** Proves every eligible employee is enrolled and every premium is assessed.

### 8.12 UPR-RPT-012 — ILOE exemption and lapse report

- **Business question:** Which employees are exempt, why, and which policies have lapsed?
- **Grain:** One row per exemption or lapsed enrollment.
- **Parameters:** Establishment, exemption reason, lapse date range, status.
- **Columns:** Employee, exemption reason, evidence reference, approver, effective period, policy,
  lapse date, arrears, renewal action.
- **Totals:** Exempt count by reason; lapsed count and premium at risk.
- **Drill-down:** Enrollment → evidence → renewal or cancellation.
- **Recipients:** ILOE Administrator, Compliance Officer, Internal Auditor.
- **Reconciliation purpose:** Prevents unsupported exemptions and unnoticed lapses.

### 8.13 UPR-RPT-013 — Emiratisation snapshot and gap

- **Business question:** What is the establishment's Emirati skilled-job percentage, target, and gap?
- **Grain:** One row per establishment and snapshot period.
- **Parameters:** Legal entity, establishment, year, snapshot period, category.
- **Columns:** Total headcount, skilled jobs, Emirati skilled count, actual percentage, target
  percentage, target count, gap, category, status, approver, snapshot date.
- **Totals:** Headcount, skilled jobs, Emirati count, gap; weighted percentage.
- **Drill-down:** Snapshot → employee list → job-skill classification and evidence.
- **Recipients:** Emiratisation Officer, HRS, Payroll Manager.
- **Reconciliation purpose:** Proves the target calculation and the contribution base.

### 8.14 UPR-RPT-014 — Emiratisation contribution projection

- **Business question:** What contribution or fine is projected for the current and next periods?
- **Grain:** One row per establishment and calculation month.
- **Parameters:** Legal entity, establishment, month range, scenario (current gap, target gap).
- **Columns:** Missing positions, rate, monthly amount, annualised amount, months, status, authority
  reference, payment reference.
- **Totals:** Monthly and annualised contribution; count of establishments with a gap.
- **Drill-down:** Contribution → snapshot → gap → rate.
- **Recipients:** Finance Controller, Emiratisation Officer.
- **Reconciliation purpose:** Supports budgeting and the monthly contribution accrual.

### 8.15 UPR-RPT-015 — Final settlement register

- **Business question:** Which final settlements are due, approved, paid, or blocked?
- **Grain:** One row per final settlement.
- **Parameters:** Legal entity, establishment, termination date range, status, payment method.
- **Columns:** Employee, termination date, EOSB, unpaid salary, leave, notice, other, deductions, net,
  status, approver, statement reference, payment reference.
- **Totals:** Components, deductions, net; count by status.
- **Drill-down:** Settlement → EOSB settlement → payment evidence → employee statement.
- **Recipients:** Payroll Manager, Finance Controller, HRS.
- **Reconciliation purpose:** Proves every termination has a complete and approved settlement.

### 8.16 UPR-RPT-016 — UAE compliance exception and audit report

- **Business question:** Which exceptions, missing evidence, late filings, or recalculation variances
  require action?
- **Grain:** One row per exception or audit finding.
- **Parameters:** Legal entity, scheme, date range, severity, owner, status.
- **Columns:** Exception type, object, employee or establishment, date, description, rule, severity,
  owner, due date, status, evidence, resolution.
- **Totals:** Exception count by scheme, severity, and status; overdue count.
- **Drill-down:** Exception → source object → evidence → resolution.
- **Recipients:** Compliance Officer, Internal Auditor, Payroll Manager.
- **Reconciliation purpose:** Consolidates control failures and audit samples into one actionable
  inventory.

---
## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The following capability pairs must not be held by the same actor for the same object. The module
records the pair and the actors; it does not prescribe how roles are assigned.

| # | Capability A | Capability B | Protected object | Rationale |
|---|---|---|---|---|
| SoD-01 | Create or change employee classification | Approve classification or exclusion | `UaeEmployeeProfile` | Prevents an unsupported exclusion or scheme change. |
| SoD-02 | Prepare WPS file | Approve WPS file | `WpsPaymentFile` | Prevents an unreviewed statutory payment file. |
| SoD-03 | Approve WPS file | Release WPS file | `WpsPaymentFile` | Separates approval from execution. |
| SoD-04 | Release WPS file | Record submission evidence | `WpsSubmission` | Separates execution from self-attestation. |
| SoD-05 | Record bank settlement | Sign off WPS reconciliation | `WpsObligation` | Prevents a self-approved settlement difference. |
| SoD-06 | Calculate EOSB settlement | Approve EOSB or final settlement | `EosbSettlement`, `FinalSettlement` | Protects the employee's statutory entitlement. |
| SoD-07 | Maintain pension rates or rule pack | Approve pension filing | `GpssaFiling` | Prevents a rate change from covering a filing error. |
| SoD-08 | Maintain Emiratisation snapshot | Approve contribution or fine | `EmiratisationSnapshot` | Protects the contribution base. |
| SoD-09 | Maintain rule pack | Approve or activate rule pack | `UaeRulePack` | Separates preparation from legal and management approval. |
| SoD-10 | Record manual filing evidence | Approve compliance closure | `WpsComplianceEvent`, any filing | Prevents unsupported manual closure. |

### 9.2 Approval Matrix

| Object or action | Threshold or condition | Required approvals | Dual control |
|---|---|---|---|
| WPS file release | Any file | Payroll Manager and UAE Payroll Compliance Officer; separate releaser | Yes |
| WPS file release | Total net at or above the configured high-value threshold (UPR-CFG-007, default AED 1,000,000) | Above plus Finance and Treasury Controller | Yes |
| WPS manual filing or export | Any manual pack | Compliance Officer and Payroll Manager | Yes |
| EOSB settlement | Any statutory settlement | Payroll Manager; Finance Controller above the configured settlement threshold (UPR-CFG-027, default AED 50,000) | Yes |
| EOSB or final settlement offset | Any offset above the configured offset threshold (UPR-CFG-028, default AED 5,000) | Finance Controller plus legal basis evidence | Yes |
| Final settlement | Any termination | Payroll Manager and Finance Controller | Yes |
| Pension filing | Any filing | Pension Administrator and Finance Controller | Yes |
| ILOE exemption | Any exemption | ILOE Administrator and Compliance Officer | Yes |
| Emiratisation snapshot and contribution | Any period | Emiratisation Officer and Payroll Manager | Yes |
| Rule pack activation | Any version | Legal and Regulatory Reviewer and Payroll Manager | Yes |
| Retrospective rule-pack activation | Any retrospective change | Above plus Finance Controller and a disclosed impact report | Yes |
| Manual override of a calculated statutory amount | Any override | Compliance Officer, Payroll Manager, and reason with evidence | Yes |

Delegation is permitted only when the delegate holds the same capability and is recorded in the
approval evidence. An approval cannot be satisfied by the same actor in two required steps.

### 9.3 Audit Trail

The module retains, for every statutory artifact:

- the object identifier and version;
- the actor, role, timestamp, and approval policy for every create, change, approve, release, file, pay,
  correct, or close action;
- the rule pack identifier and version used;
- the input snapshot, including payroll extract hash, employee classification version, wage basis, and
  evidence references;
- the calculation result and the control totals;
- the external reference and acknowledgement for every submission or filing;
- the reason and evidence for every override, exclusion, exemption, offset, forfeiture, or retrospective
  change;
- the reconciliation result and sign-off;
- the retention and legal-hold status.

Audit evidence is immutable after the business event. A correction creates a new version that references
the original; it never overwrites the original. View access is restricted to the compliance officer,
payroll manager, finance controller, internal auditor, and authorized external auditor; employee-facing
reports show masked identifiers and only the employee's own amounts.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| WPS file total vs payroll net payable | Every file | AED 0.00, or the configured tolerance | Rebuild the file; no release until zero |
| WPS submission accepted amount vs file total | Every submission | AED 0.00 | Investigate rejected or missing lines; create a new version |
| WPS bank settlement vs submission | Every settlement | AED 0.00 | List by employee; do not close until resolved or remediated |
| WPS obligation total vs eligible employee sum | Every obligation | AED 0.00 | Recalculate; correct the population |
| EOSB opening + accrual − settlements vs closing | Every period | AED 0.01 rounding | Investigate the employee; correct the accrual or settlement |
| EOSB liability vs PYR-reported liability | Period close | AED 0.01 per employee, documented | Reconcile by employee; PYR corrects the posting, UPR corrects evidence |
| Pension filing vs contribution register | Every filing | AED 0.00 | Correct the filing; do not file a mismatched total |
| Pension payment vs accepted filing | Every payment | AED 0.00 | Investigate underpayment or overpayment; adjust next filing |
| ILOE premium register vs payment | Monthly | AED 0.00 | Correct enrollment or payment evidence |
| Emiratisation snapshot headcount vs active employee count | Semi-annual | Zero, with joiner/leaver list | Reconcile the employee list; correct the snapshot |
| Final settlement statement vs payment instruction | Every settlement | AED 0.00 | Stop payment; correct the settlement |
| Rule pack effective coverage | Every assessment | No gap, no overlap | Load a bridging pack or correct dates |

Period controls:

- A wage month is locked for WPS purposes when its obligation is `Closed`. A correction after lock
  requires a new obligation version, a reason, and compliance-officer approval.
- A contribution month is locked when its pension filing is `Closed`. A correction creates an adjustment
  in the next open filing or a reopened filing with authority evidence.
- A semi-annual Emiratisation period is locked when its snapshot is `Filed`. A correction creates a
  superseding snapshot with approval.
- A final settlement is locked when `Closed`; a reversal requires Finance Controller approval and a new
  settlement.
- A rule pack cannot be changed while it is `Active`; a change creates a new version.

### 9.5 Compliance and Retention

| Record | Jurisdiction | Minimum retention (default) | Legal hold | Access |
|---|---|---|---|---|
| WPS obligation, file, submission, escalation, reconciliation | UAE | 5 years after the wage month | Yes | Compliance, payroll, finance, auditor |
| EOSB entitlement, accrual, settlement, final settlement | UAE | 5 years after termination, or longer if a dispute is open | Yes | Payroll, finance, auditor, employee (own record) |
| GPSSA/ADPF contribution and filing | UAE | 5 years after the contribution month | Yes | Pension administrator, finance, auditor |
| ILOE enrollment, premium, claim evidence | UAE | 5 years after the policy period end | Yes | ILOE administrator, payroll, auditor |
| Emiratisation snapshot, contribution, Nafis evidence | UAE | 5 years after the snapshot period | Yes | Emiratisation officer, compliance, auditor |
| Rule pack, legal review, impact report | UAE | 5 years after the pack is retired | Yes | Legal, compliance, auditor |
| Manual filing and payment evidence | UAE | 5 years after the filing or payment | Yes | Compliance, finance, auditor |

Retention is configurable within the legal maximum and is effective-dated. A legal hold suspends
disposal for the affected records. Personal identifiers are masked in reports and evidence packs except
where an authority filing requires the full identifier; the full value is restricted to the filing role
and the auditor.

## 10. Configuration Parameters

All parameters are effective-dated, scoped by legal entity and establishment where applicable, and
carried in a `UaeRulePack` version. The default column states the 2026 baseline; it is not a timeless
truth. Changing a parameter creates a new rule-pack version and requires the approvals in §9.2.

| ID | Parameter | Type | Default | Allowed values / range | Scope | Business effect |
|---|---|---|---|---|---|---|
| UPR-CFG-001 | Rule-pack resolution date basis | enum | Assessment date | Assessment date, document date, period end | Module | Selects the pack effective on the assessment date; a different basis must be justified and recorded. |
| UPR-CFG-002 | WPS due-date rule | object | First day of the following Gregorian month, no grace | Fixed first-day rule; no weekend or holiday shift | Legal entity | Sets the WPS deadline and all escalation dates. |
| UPR-CFG-003 | WPS compliance threshold | decimal(5,4) | 0.8500 | 0.0000–1.0000 | Legal entity | Determines pass, partial, and shortfall status. |
| UPR-CFG-004 | WPS exclusions | object | Seven employee categories and four employer categories from the 2026 rule set | Configured list with evidence requirement | Legal entity | Removes an employee or employer from WPS compliance only with evidence. |
| UPR-CFG-005 | WPS escalation offsets and actions | object | 2, 5, 11, 16, 21 days; actions per the 2026 rule set | Ordered offsets; action text; size and sector conditions | Legal entity | Creates the dated compliance events and required actions. |
| UPR-CFG-006 | WPS control-total tolerance | money | AED 0.00 | 0.00–1.00 | Legal entity | Sets the permitted difference between file, payroll, and obligation totals. |
| UPR-CFG-007 | WPS high-value release threshold | money | AED 1,000,000.00 | 0.00–100,000,000.00 | Legal entity | Adds the Finance Controller approval above the threshold. |
| UPR-CFG-008 | EOSB qualifying service | int | 12 months | 0–60 months | Jurisdiction | Below the threshold no statutory EOSB is created. |
| UPR-CFG-009 | EOSB first-band days per year | decimal(6,3) | 21.000 | 0.000–30.000 | Jurisdiction | Days accrued for each of the first five years. |
| UPR-CFG-010 | EOSB later-band days per year | decimal(6,3) | 30.000 | 0.000–30.000 | Jurisdiction | Days accrued for each year after the fifth. |
| UPR-CFG-011 | EOSB cap | object | 24 months, total wage basis | 0–60 months; basic or total wage basis | Jurisdiction | Caps the EOSB payable; the basis is a legal-review question. |
| UPR-CFG-012 | EOSB daily-wage denominator | int | 365 | 360, 365, 366 | Jurisdiction | Converts monthly basic wage to a daily rate. |
| UPR-CFG-013 | Savings Scheme enablement and funds | object | Disabled unless the employer enrolls | Enabled/disabled; approved fund list | Legal entity | Stops statutory accrual after election and preserves the prior entitlement. |
| UPR-CFG-014 | Pension authorities, tracks, rates, and caps | object | GPSSA legacy 20% (5/12.5/2.5 private; 5/15 public); GPSSA new 26% (11/15, government 2.5% below AED 20,000); ADPF 26%; caps AED 70,000 / AED 100,000 | Authority, track, sector, rates, subsidy threshold, cap | Authority and legal entity | Determines the pension contribution and split. |
| UPR-CFG-015 | Pension contribution-wage basis | enum | GPSSA private January salary; GPSSA public actual monthly; ADPF configured | January salary, joining salary, actual monthly, retroactive | Authority and sector | Selects the pensionable salary for the month. |
| UPR-CFG-016 | Pension proration method | object | 30-day month; contributed days | 30-day month, calendar days, authority-specific | Authority | Prorates joiners, leavers, and partial months. |
| UPR-CFG-017 | Pension filing deadline | object | Day 15 of the following month | Day 1–28; authority-specific | Authority | Sets the filing due date and late-filing alert. |
| UPR-CFG-018 | ILOE salary threshold | money | AED 16,000.00 | 0.00–50,000.00 | Jurisdiction | Separates Category A and Category B. |
| UPR-CFG-019 | ILOE premiums and benefit reference caps | object | AED 5.00 Category A; AED 10.00 Category B; 60% benefit; AED 10,000/20,000 monthly caps; 3 months per claim; 12 months aggregate | Configured premiums, benefit rate, caps, and periods | Jurisdiction | Sets the premium and the claim evidence reference limits. |
| UPR-CFG-020 | ILOE VAT rate | decimal(5,4) | 0.0500 | 0.0000–0.1500 | Jurisdiction | Adds VAT to the premium; the full period VAT is added to the first instalment. |
| UPR-CFG-021 | ILOE payer policy | enum | Employee | Employee, employer, shared | Legal entity | Determines who bears the premium and the payroll deduction. |
| UPR-CFG-022 | Emiratisation coverage thresholds | object | 50+ employees; 20–49 in 14 covered sectors | Headcount threshold; sector list; maintain rule | Legal entity | Determines whether the establishment is covered and which variant applies. |
| UPR-CFG-023 | Emiratisation target table and snapshot dates | object | 2% annual, 1% semi-annual, 10% by 2026; 30 June and 31 December | Year and milestone percentages; snapshot dates | Jurisdiction | Sets the target percentage, target count, and semi-annual cycle. |
| UPR-CFG-024 | Emiratisation contribution rates | object | AED 10,000 per missing position per month; AED 108,000 annual for the 20–49 variant | 0–100,000 per month; 0–500,000 annual | Jurisdiction | Sets the contribution or fine amount. |
| UPR-CFG-025 | Emirati private-sector minimum salary | money | AED 6,000.00 per month | 0.00–20,000.00 | Jurisdiction | Wage floor for UAE nationals in the private sector; used in classification and evidence checks. |
| UPR-CFG-026 | Evidence retention period | int | 5 years | 1–10 years or the legal maximum | Jurisdiction | Sets disposal eligibility; legal hold overrides. |
| UPR-CFG-027 | Final settlement approval threshold | money | AED 50,000.00 | 0.00–10,000,000.00 | Legal entity | Adds the Finance Controller approval above the threshold. |
| UPR-CFG-028 | EOSB or final settlement offset approval threshold | money | AED 5,000.00 | 0.00–1,000,000.00 | Legal entity | Requires Finance Controller approval and legal-basis evidence above the threshold. |

## 11. Edge Cases and Error Handling

| # | Edge case | Business handling | Error or outcome |
|---|---|---|---|
| 1 | WPS due date falls on a weekend or public holiday | The due date is not moved; treasury must fund and initiate earlier. The bank calendar informs the actor of the last banking day. | Due date unchanged; late payment if credited after it. |
| 2 | Employee has no IBAN or bank account | The employee is not silently excluded. Use an approved alternative channel with evidence, or hold the line and escalate. | UPR-E-003 if no channel; WPS file not released. |
| 3 | New joiner starts on the last day of the wage month | The employee is included with the payable wage for that day; pension and ILOE are prorated; WPS line is created if a wage is due. | Correct calculation; no error. |
| 4 | Employee terminates before payday | Final settlement handles unpaid salary, leave, notice, and EOSB; the employee is removed from the next WPS wage obligation. | UPR-E-013 if EOSB basis is invalid. |
| 5 | Full-month unpaid leave with evidence | The employee is excluded from that wage month's WPS population; the exclusion is evidenced and approved. | Exclusion shown in the obligation; no payable. |
| 6 | Partial-month unpaid leave | The payable wage is reduced by the unpaid-absence amount; EOSB service excludes the unpaid days. | Correct calculation; no double deduction. |
| 7 | Absconding report is filed after the WPS file is released | Do not edit the released file. Record the exclusion for the next obligation and, if the employee was paid, reconcile the payment. | UPR-E-007 if edit attempted; correction version if needed. |
| 8 | Salary is paid in a foreign currency | PYR supplies the AED equivalent and rate date; UPR validates and uses the AED amount for the 85% test and control totals. | UPR-E-003 if the AED equivalent or rate is missing. |
| 9 | Net pay is zero or negative for an included employee | A zero net is invalid for a WPS line; a negative net is blocked and escalated as a payroll error. | UPR-E-003; line `Invalid`. |
| 10 | Bonus or commission is paid in the wage month | Include only the amount that is a contractual wage under the rule pack; discretionary or reimbursement amounts are excluded and documented. | Reclassification evidence; no silent exclusion. |
| 11 | Basic wage changes mid-month | EOSB uses the last basic wage at the calculation date; pension follows the January basis or the joiner/retro rule; WPS uses the actual payable for the month. | Remeasurement recorded; no retroactive rewrite. |
| 12 | Employee is rehired after a break | Apply the configured continuity rule. A new service period starts unless the rule pack treats the break as continuous; the prior settlement remains closed. | New entitlement; no double settlement. |
| 13 | Employee has less than one year of service at termination | No statutory EOSB; other final settlement components may still apply. | UPR-E-013 if a statutory settlement is attempted. |
| 14 | Employee reaches age 60 or becomes a pensioner | Pension eligibility and ILOE exemption are re-evaluated; the change is effective-dated, not retroactive unless the rule pack says so. | New profile version; no automatic retro adjustment. |
| 15 | GCC national joins or leaves the GCC extension programme | Authority and track are re-evaluated; contributions use the GCC extension parameters, not GPSSA defaults. | UPR-E-016 if authority or track is missing. |
| 16 | ILOE category changes during the policy period | The category is re-determined at renewal or at the effective date in the rule pack; the premium is not recalculated retroactively unless required. | UPR-E-019 if the category evidence is inconsistent. |
| 17 | Headcount crosses 49/50 at the snapshot date | Use the headcount band and category in force on the snapshot date; do not average the period. | Correct category; no contribution if not covered. |
| 18 | Establishment has multiple MoHRE identifiers | Each establishment is assessed separately; a consolidated view is reporting only. | No merged obligation without a rule-pack group. |
| 19 | Free-zone or offshore establishment | Apply the configured labour-law applicability and rule pack; do not assume mainland WPS, GPSSA, or Emiratisation rules. | UPR-E-002 if applicability is missing. |
| 20 | Rule pack has a gap or overlap | Block the affected assessment and require a bridging or corrected pack. | UPR-E-012. |
| 21 | Leap year | EOSB keeps the configured 365 denominator; the extra day increases service days. WPS and pension periods are calendar months. | Correct calculation; no special rounding. |
| 22 | Bank rejects one line or the whole file | A released file is not edited. Create a new version for the rejected lines or the whole file, with a reason and approval. | UPR-E-008; new version. |
| 23 | Duplicate submission or duplicate event | The idempotency key returns the original result; no second payment or assessment. | Duplicate ignored; audit note. |
| 24 | Manual filing is the only channel | Produce the pack with control totals and approvals; record the external reference and confirmation. | UPR-E-025 if evidence is incomplete. |
| 25 | Final settlement net would be negative | Stop the settlement; obtain a recovery approval and repayment plan, or correct the deductions. | UPR-E-023. |

---
## 12. Assumptions and Open Questions

### 12.1 Assumptions

| ID | Assumption | Impact if false |
|---|---|---|
| UPR-AS-001 | PYR is the payroll system of record and supplies a committed, complete extract; UPR does not calculate gross-to-net. | UPR cannot produce a complete statutory assessment; the manual extract mode must be used and the payroll result independently assured. |
| UPR-AS-002 | AED is the functional and payment currency; a foreign-currency payroll is converted by PYR with a recorded rate and AED equivalent. | The 85% test and control totals would need a local rate source and a different reconciliation design. |
| UPR-AS-003 | The default applicability is UAE federal mainland private-sector law; free-zone, offshore, and financial free zones are configured with their own rule packs and legal review. | A single federal rule pack would over-apply or under-apply the law. |
| UPR-AS-004 | One establishment is one MoHRE-registered employing unit; a legal entity may have several. | A consolidated obligation would misstate the establishment-level filing. |
| UPR-AS-005 | Effective dates are Gregorian calendar dates; a Hijri date is displayed only where an authority requires it and is not used for calculation. | Date-boundary calculations would differ. |
| UPR-AS-006 | UPR records legal rules but does not provide legal advice; a qualified reviewer approves every rule pack and every forfeiture or offset. | Unreviewed legal positions would be presented as compliance. |
| UPR-AS-007 | Employees are identified by masked Emirates ID, passport, or residence number; full identifiers are restricted to filing evidence. | Privacy and access controls would be insufficient. |
| UPR-AS-008 | The 2026 baseline is a starting rule pack, not a permanent truth; rates, thresholds, caps, and deadlines are reviewed at least annually and on every official change. | Hard-coded values would become non-compliant. |

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution | Owner |
|---|---|---|---|---|
| UPR-OQ-001 | Is the WPS 85% denominator total wages before or after lawful deductions, and how are new joiners, leavers, unpaid leave, and excluded employees treated in the denominator? | A different denominator changes the compliance ratio and shortfall. | Obtain MoHRE written guidance or legal opinion; configure the denominator method and evidence it; keep the current method as the default. | Legal and Regulatory Reviewer |
| UPR-OQ-002 | Are escalation days counted from the due date as day 1 (day 2 = due + 1) or as two clear days after (day 2 = due + 2), and do the 25/50-worker tiers apply by establishment or by employer group? | Stage dates and referral thresholds could shift by one day or by group. | Confirm with MoHRE and the 2026 resolution; configure the offset and group rule; retain the current reading as default. | Legal and Regulatory Reviewer |
| UPR-OQ-003 | Is the EOSB two-year cap based on the last total wage or the last basic wage, and does the cap apply before or after permitted offsets? | The cap can change the payable for long-service or high-wage employees. | Obtain legal opinion on Article 51 and the implementing rules; keep `TOTAL_WAGE` as the default and record the basis on every settlement. | Legal and Regulatory Reviewer |
| UPR-OQ-004 | Which deductions or forfeitures may lawfully reduce EOSB on dismissal for cause, and how are unpaid leave and part-time service treated? | An impermissible offset underpaysthe employee; an omitted offset overpays. | Define a permitted-deduction list with legal citations; require evidence and approval; review each dismissal case. | Legal and Regulatory Reviewer |
| UPR-OQ-005 | What exactly is included in GPSSA/ADPF pensionable salary, what are the current minimum and maximum, and how is a joiner after January treated? | The contribution base and cap determine the amount filed. | Confirm with GPSSA/ADPF and the authority rule pack; configure inclusions, caps, and joiner basis; do not hard-code. | Pension Administrator |
| UPR-OQ-006 | For the new-entrant 26% track below AED 20,000, does the government pay 2.5% on behalf of the employer in addition to the employer's 15%, or is the employer's cash share reduced to 12.5%? | The employer cost and the government share presentation differ. | Confirm with GPSSA and the 2023 law; configure the statutory rate and the funding split separately; keep 26% total. | Pension Administrator |
| UPR-OQ-007 | Is ILOE premium VAT recoverable, who bears it when the employer pays, and what evidence satisfies each exemption? | The payroll deduction and employer cost differ. | Confirm with the tax authority and ILOE; configure the payer policy and VAT treatment; retain exemption evidence. | ILOE Administrator |
| UPR-OQ-008 | How is a "skilled job" defined for Emiratisation, does the target apply to total headcount or skilled jobs only, and how is the 20–49 variant maintained after 2025? | The target count, gap, and contribution change materially. | Confirm with MoHRE/Nafis; configure the job-skill mapping and target base; retain the current skilled-job denominator as default. | Emiratisation Officer |
| UPR-OQ-009 | Which free zones and offshore entities are subject to WPS, GPSSA, ILOE, Emiratisation, and federal EOSB, and which have their own rules? | Applying the mainland pack could be non-compliant. | Obtain zone-specific legal confirmation; create a rule pack per zone; default to `FREE_ZONE_SPECIFIC` and block filing until reviewed. | Legal and Regulatory Reviewer |
| UPR-OQ-010 | What is the required retention period for WPS, EOSB, pension, ILOE, and Emiratisation records, and when may full identifiers be disclosed? | Disposal or disclosure could breach record-keeping or privacy rules. | Confirm with legal counsel and the authorities; configure retention and access; keep the five-year default and legal hold. | Legal and Regulatory Reviewer |
| UPR-OQ-011 | Are domestic workers covered by WPS, EOSB, and ILOE in the same way as private-sector employees, and which authority rules apply? | The domestic-worker population may be misclassified. | Confirm with MoHRE and the domestic-worker rules; create a separate rule pack and evidence requirements. | Legal and Regulatory Reviewer |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| # | Source | Publisher | URL | Accessed | What it informed |
|---|---|---|---|---|---|
| S1 | Payment of salaries/wages | UAE Government (u.ae) | https://u.ae/en/information-and-services/jobs/Sector-of-employment/employment-in-the-private-sector/payment-of-wages | 2026-12-07 | WPS due date on the first day of the following Gregorian month, 85% rule, day 2/5/11/16/21 measures, employee and employer exclusions, no statutory minimum wage. |
| S2 | Wages Protection System guidance and Ministerial Resolution No. 340 of 2026 | MoHRE | https://www.mohre.gov.ae/en/guidance-and-awareness-portal-new/wages-protection-system | 2026-12-07 | Monthly WPS payment through approved banks, exchange houses, and financial institutions; official link to Resolution No. 340 of 2026. |
| S3 | Pensions and social security for UAE citizens | UAE Government (u.ae) | https://u.ae/en/information-and-services/jobs/Sector-of-employment/working-in-uae-government-sector/pensions-and-social-security-for-uae-citizens | 2026-12-07 | GPSSA and ADPF authorities; legacy 20% and new-entrant 26% tracks; 11% employee / 15% employer; government 2.5% below AED 20,000; AED 70,000 federal private-sector cap; ADPF AED 100,000 cap; GCC extension programme. |
| S4 | Federal Decree-Law No. 57 of 2023 on Pension and Social Security | GPSSA | https://gpssa.gov.ae/en/Pages/NewsDetail.aspx?newsId=492 | 2026-12-07 | New-entrant track from 31 October 2023, 26% contribution, 11%/15% split, government 2.5% private-sector support below AED 20,000. |
| S5 | Abu Dhabi Pension Fund — About Us | ADPF | https://www.pension.gov.ae/en-us/Pages/AboutUs.aspx | 2026-12-07 | Separate Abu Dhabi pension authority and scheme. |
| S6 | Employing Emiratis in the private sector | UAE Government (u.ae) | https://u.ae/en/information-and-services/jobs/Sector-of-employment/employment-in-the-private-sector/emiratis-employment-in-private-sector | 2026-12-07 | 50+ employee 2% annual growth and 10% by 2026; AED 10,000 monthly contribution; 20–49 employee sector variant; GPSSA private-sector 5%/12.5%/2.5% split; Emirati private-sector minimum salary AED 6,000 from 1 January 2026 (not a general minimum wage). |
| S7 | Involuntary Loss of Employment Scheme | ILOE | https://www.iloe.ae/ | 2026-12-07 | Eligibility and exemptions; AED 5/10 plus VAT; 60% benefit; AED 10,000/20,000 monthly caps; three months per claim; twelve-month aggregate. |
| S8 | Federal Decree-Law No. 33 of 2021 and MoHRE Awareness Guide for New Employers (Companies) | UAE / MoHRE | https://www.mohre.gov.ae/assets/download/a0c8474e/%D9%85%D8%B1%D8%B3%D9%88%D9%85%20%D8%A8%D9%82%D8%A7%D9%86%D9%88%D9%86%20%D8%A7%D8%AA%D8%AD%D8%A7%D8%AF%D9%8A%20%D8%B1%D9%82%D9%85%2033%20%D9%84%D8%B3%D9%86%D8%A9%202021%20%D8%A8%D8%B4%D8%A3%D9%86%20%D8%AA%D9%86%D8%B8%D9%8A%D9%85%20%D8%B9%D9%84%D8%A7%D9%82%D8%A7%D8%AA%20%D8%A7%D9%84%D8%B9%D9%85%D9%84%20%D9%88%D8%AA%D8%B9%D8%AF%D9%8A%D9%84%D8%A7%D8%AA%D9%87_638990570577815564.pdf.aspx and https://www.mohre.gov.ae/assets/download/f0819991/Awareness%20Guide%20for%20New%20Employers%20Companies%20-%20EN_639011571513592816.pdf.aspx | 2026-12-07 | EOSB for expatriate full-time employees after one year: 21 days' basic wage for the first five years, 30 days thereafter, last basic wage; voluntary Savings Scheme and preservation of prior entitlement. |

Source limitations, recorded honestly: the Resolution No. 340 of 2026 and the MoHRE employer
awareness guide are PDF documents; in the authoring environment their URLs were opened but the PDF
text could not be rendered, so the WPS and EOSB facts above were verified through the official u.ae
and MoHRE HTML pages that link and summarise them. The GPSSA news link for Decree-Law No. 57 of 2023
resolved to the GPSSA home page during authoring; the 26% facts were verified on the official u.ae
pensions page, which links to that news item. The Abu Dhabi Pension Fund page was opened but its
content is largely navigational; the ADPF cap and 26% split used here come from the official u.ae
pensions page. The MoHRE Savings Scheme guidance page
(https://www.mohre.gov.ae/en/guidance-and-awareness-portal-new/alternative-end-of-service-benefits-system)
was also opened for the voluntary alternative and the preservation of prior entitlement. No source
code, repository, database schema, or private API was used.

### 13.2 Derivation Notes

**Sourced (S) statements:**

- **S1:** WPS wages for the previous month are due on the first day of each Gregorian month; at least
  85% of total wages due must be paid on time; measures begin on day 2 and continue on days 5, 11, 16,
  and 21; the listed employee and employer categories are excluded.
- **S2:** WPS payments are made through banks, exchange houses, or financial institutions authorised by
  the Central Bank; Resolution No. 340 of 2026 is the governing instrument linked by MoHRE.
- **S3/S4/S5:** UAE nationals are covered by GPSSA or ADPF; employees registered before 31 October 2023
  remain on the legacy 20% track; new entrants from 31 October 2023 use the 26% track with 11% employee
  and 15% employer, and the government pays 2.5% for private-sector pensionable salaries below
  AED 20,000; the federal private-sector pensionable cap is AED 70,000 and the ADPF cap is AED 100,000;
  GCC nationals are covered through the GCC extension programme.
- **S6:** Establishments with 50 or more employees must increase Emiratisation in skilled jobs by 2% a
  year, reaching 10% by 2026, with a 1% semi-annual step; the monthly contribution is AED 10,000 per
  missing position; the 20–49 employee variant applies in covered sectors; the GPSSA private-sector
  split is 5% employee, 12.5% employer, and 2.5% government.
- **S7:** ILOE covers eligible private and federal employees; investors who own the company, domestic
  workers, temporary-contract workers, juveniles under 18, and pensioners who rejoin are exempt; the
  premium is AED 5 or AED 10 plus VAT by basic-wage category; the benefit is 60% of the six-month
  average basic salary, capped at AED 10,000/20,000 per month, for three months per claim and twelve
  months over the work life.
- **S8:** Under Article 51, expatriate full-time private-sector employees with at least one year of
  continuous service are entitled to 21 days' basic wage per year for the first five years and 30 days thereafter,
  calculated on the last basic wage; the Savings Scheme is a voluntary alternative that preserves the
  prior entitlement.

**Derived (D) statements:**

- **D1:** The entity model, lifecycles, state machines, and invariants in §2 are the project's business
  analysis, not a restatement of any source.
- **D2:** The control-total method, file versioning, dual approval, release separation, submission
  evidence, three-way reconciliation, and compliance case are derived controls that make the statutory
  obligation auditable.
- **D3:** The treatment of partial payments, the separation of the 85% test from employee-level arrears,
  the evidence requirement for exclusions, and the manual filing mode are derived business rules.
- **D4:** The EOSB cap basis, the WPS denominator and day-count reading, the pensionable-salary
  inclusions, the ILOE VAT treatment, and the Emiratisation skilled-job definition are flagged as open
  questions because the public sources do not settle them unambiguously.
- **D5:** All worked examples and rounding conventions are the project's own arithmetic, constructed to
  be reproducible; they do not represent an authority calculation.
- **D6:** The 20–49 Emiratisation example uses the 2025 annual rate of AED 108,000 because that is the
  published figure; the current rate is configuration, not a hard-coded value.
- **D7:** The UPR module never posts journals; the posting boundary in §7.6 is a project ownership
  decision consistent with PYR as the payroll posting module.

---
## Appendix A. Requirement Index

Every functional requirement is listed with its priority and the section that defines it.

| ID | Title | Priority | Section |
|---|---|---|---|
| UPR-FR-001 | Maintain an effective-dated UAE employee classification | Must | §3.1 |
| UPR-FR-002 | Maintain the establishment compliance profile | Must | §3.1 |
| UPR-FR-003 | Determine statutory applicability on a date | Must | §3.1 |
| UPR-FR-004 | Maintain classification when HRS is absent | Should | §3.1 |
| UPR-FR-005 | Maintain an effective-dated UAE rule pack | Must | §3.2 |
| UPR-FR-006 | Approve, activate, and supersede a rule pack | Must | §3.2 |
| UPR-FR-007 | Assess the impact of a rule-pack change | Should | §3.2 |
| UPR-FR-008 | Determine the WPS wage month and due date | Must | §3.3 |
| UPR-FR-009 | Determine WPS payable wages and exclusions | Must | §3.3 |
| UPR-FR-010 | Assess the 85% on-time payment test | Must | §3.3 |
| UPR-FR-011 | Assemble the WPS payment file | Must | §3.4 |
| UPR-FR-012 | Validate WPS file content | Must | §3.4 |
| UPR-FR-013 | Compute and verify WPS control totals | Must | §3.4 |
| UPR-FR-014 | Approve and release the WPS file | Must | §3.4 |
| UPR-FR-015 | Supersede or regenerate a WPS file | Must | §3.4 |
| UPR-FR-016 | Record WPS submission evidence | Must | §3.5 |
| UPR-FR-017 | Reconcile WPS submission to payroll and bank | Must | §3.5 |
| UPR-FR-018 | Record partial payment, shortfall, and remediation | Must | §3.5 |
| UPR-FR-019 | Evaluate WPS escalation stages | Must | §3.6 |
| UPR-FR-020 | Manage a WPS compliance case | Must | §3.6 |
| UPR-FR-021 | Determine EOSB eligibility and scheme | Must | §3.7 |
| UPR-FR-022 | Calculate EOSB entitlement at a date | Must | §3.7 |
| UPR-FR-023 | Accrue EOSB monthly and hand off to payroll | Must | §3.7 |
| UPR-FR-024 | Calculate EOSB on termination | Must | §3.7 |
| UPR-FR-025 | Administer the Savings Scheme alternative | Should | §3.7 |
| UPR-FR-026 | Determine pension eligibility, authority, and track | Must | §3.8 |
| UPR-FR-027 | Calculate pension contributions and the authority split | Must | §3.8 |
| UPR-FR-028 | Prorate and adjust pension contributions | Must | §3.8 |
| UPR-FR-029 | Prepare the pension filing and payment evidence | Must | §3.8 |
| UPR-FR-030 | Determine ILOE eligibility and exemption | Must | §3.9 |
| UPR-FR-031 | Calculate ILOE premium and VAT | Must | §3.9 |
| UPR-FR-032 | Record ILOE enrollment, renewal, and lapse | Must | §3.9 |
| UPR-FR-033 | Prepare ILOE claim evidence | Could | §3.9 |
| UPR-FR-034 | Capture the semi-annual Emiratisation snapshot | Must | §3.10 |
| UPR-FR-035 | Calculate the Emiratisation target and gap | Must | §3.10 |
| UPR-FR-036 | Calculate Emiratisation contributions and fines | Must | §3.10 |
| UPR-FR-037 | Produce Nafis and Emiratisation evidence | Should | §3.10 |
| UPR-FR-038 | Assemble the final settlement | Must | §3.11 |
| UPR-FR-039 | Validate final settlement components and offsets | Must | §3.11 |
| UPR-FR-040 | Issue the final settlement statement and payment handoff | Must | §3.11 |
| UPR-FR-041 | Enforce segregation of duties and approvals | Must | §3.12 |
| UPR-FR-042 | Export manual filing and payment packs | Must | §3.12 |
| UPR-FR-043 | Perform a compliance audit sample and recalculation | Should | §3.12 |

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **85% test** | The WPS compliance ratio test: at least 85% of total WPS payable wages must be paid on time; passing does not waive unpaid wages. |
| **ADPF** | Abu Dhabi Pension Fund, the Abu Dhabi pension authority with its own contribution and pensionable-salary rules. |
| **Basic wage** | The fixed monthly basic component of pay, excluding allowances, overtime, bonuses, commissions, and benefits in kind. |
| **Control total** | A business total proving completeness: record count, total basic, allowances, deductions, net, gross, and checksum. |
| **Contribution month** | The Gregorian month for which a pension contribution or filing is due. |
| **Contribution wage** | The pensionable salary actually used for a pension contribution month, after the authority cap. |
| **Due date** | The date by which WPS wages must reach employee accounts; under the 2026 baseline, the first day of the Gregorian month following the wage month. |
| **Emiratisation** | The obligation to increase UAE national employment in skilled jobs, measured semi-annually for covered establishments. |
| **EOSB** | End-of-service benefit: the statutory gratuity for eligible expatriate employees, based on the last basic wage and service. |
| **Establishment** | A MoHRE-registered employing unit with its own establishment identifier and compliance profile. |
| **Evidence pack** | The immutable set of files, references, approvals, acknowledgements, and reconciliations proving a statutory obligation. |
| **Final settlement** | The statement and payment handoff of all amounts due at termination. |
| **GPSSA** | General Pension and Social Security Authority, the federal UAE pension authority. |
| **ILOE** | Involuntary Loss of Employment scheme, the UAE unemployment insurance scheme. |
| **ILOE category** | Category A at or below the basic-wage threshold and Category B above it, selecting premium and benefit caps. |
| **Lawful deduction** | A deduction permitted by contract or law, recorded with type and evidence, which reduces the WPS payable wage. |
| **Manual filing mode** | A mode in which UPR produces a pack for external filing or payment and records the external reference and evidence. |
| **Nafis** | The Emirati Talent Competitiveness Council programme supporting Emirati employment. |
| **Pensionable salary** | The wage base for pension contributions, subject to authority inclusions, exclusions, and a monthly cap. |
| **Pension track** | `LEGACY_20` for employees registered before 31 October 2023, or `NEW_26` for new entrants on or after that date. |
| **Rule pack** | A versioned, effective-dated, approved set of UAE statutory parameters and applicability rules. |
| **Savings Scheme** | The voluntary EOSB alternative under which contributions are invested, preserving the pre-election entitlement. |
| **Service** | Continuous employment from start to termination, excluding unpaid absence and other configured exclusions. |
| **Skilled job** | A job classified as skilled under the establishment's configured job-skill mapping. |
| **Statutory assessment** | A UPR calculation result for WPS, EOSB, pension, ILOE, Emiratisation, or final settlement. |
| **Total wage** | Basic wage plus fixed contractual allowances and other contractual cash entitlements before deductions. |
| **UAE national** | A citizen of the United Arab Emirates, covered by GPSSA or ADPF when eligible. |
| **GCC national** | A citizen of a Gulf Cooperation Council state, covered through the GCC extension programme where eligible. |
| **Wage month** | The Gregorian month for which wages are due. |
| **WPS** | Wage Protection System, the UAE system for paying private-sector wages through approved channels. |
| **WPS exclusion** | A configured employee or employer category removed from WPS compliance, subject to evidence. |
| **WPS payable wage** | The wage due to an eligible employee for the wage month after lawful deductions and unpaid-absence adjustments. |

## Appendix C. Standalone Build Checklist

A team can build and accept UPR with this specification and the following local kit. No other module
specification is required.

- [ ] **Scope and actors:** Confirm the 12 capabilities, 12 actors, in-scope and out-of-scope lists, and
      the statutory boundary.
- [ ] **Entities:** Implement the 20 owned entities with fields, invariants, and lifecycles, including
      effective-dated profiles and rule packs.
- [ ] **External views:** Implement `PayrollRunView`, `PayrollEmployeeView`, `EmployeeRegulatoryView`,
      `BankAccountView`, `LedgerBalanceView`, and `LegalEntityView` with freshness and fallback
      behavior.
- [ ] **Rule pack:** Load a 2026 baseline pack with WPS, EOSB, GPSSA/ADPF legacy and new tracks, ILOE,
      and Emiratisation parameters, source references, legal-review reference, and checksum.
- [ ] **PYR stub:** Provide a committed payroll extract fixture with at least one expatriate, one UAE
      national, one GCC national, one WPS-excluded employee, and one ILOE-exempt employee; support the
      two operations of `EXT-UPR-PYR-01`.
- [ ] **HRS stub:** Provide a manual classification import with valid and invalid records, evidence
      references, and a stale-sequence case.
- [ ] **CSB stub:** Provide a file sink that accepts or rejects a WPS file, returns a deterministic
      reference, and never moves money.
- [ ] **GNL stub:** Provide a read-only balance table for the reconciliation purposes; return `unmapped`
      for a purpose outside the stub chart.
- [ ] **WPS:** Build obligation creation, eligible population, 85% test, file assembly, validation,
      control totals, dual approval, release, submission, reconciliation, and escalation.
- [ ] **EOSB:** Build eligibility, service and band calculation, daily wage, cap, monthly accrual,
      remeasurement, settlement, permitted offsets, and savings-scheme election.
- [ ] **Pension:** Build authority/track/sector determination, legacy and new rates, government subsidy,
      caps, proration, retro adjustment, filing, and payment reconciliation.
- [ ] **ILOE:** Build eligibility and exemptions, category, premium, VAT, payer policy, enrollment,
      renewal, lapse, and claim evidence.
- [ ] **Emiratisation:** Build the semi-annual snapshot, skilled-job count, target table, gap,
      contribution, 20–49 variant, and Nafis evidence pack.
- [ ] **Final settlement:** Build component assembly, permitted deductions, negative-net control,
      approval, statement, and payment handoff.
- [ ] **Reports:** Implement the 16 reports with grain, parameters, columns, totals, drill-down, and
      reconciliation purpose.
- [ ] **Controls:** Implement the 10 SoD pairs, the approval matrix, audit trail, reconciliation,
      period locks, and retention.
- [ ] **Configuration:** Implement the 28 parameters with defaults, scope, effective dating, and
      rule-pack versioning.
- [ ] **Events:** Publish the 11 events with payloads, ordering keys, and idempotency; consume the 5
      events with duplicate and out-of-order behavior.
- [ ] **Degraded modes:** Demonstrate PYR-absent manual extract, HRS-absent manual classification,
      CSB-absent manual WPS upload, GNL-absent PYR-basis reconciliation, and authority-absent manual filing.
- [ ] **Contract tests:** Pass `UPR-CT-001` to `UPR-CT-022`.
- [ ] **Arithmetic:** Recompute the WPS 85% example, EOSB at 5/6 years and 5y7m12d, the EOSB cap,
      the legacy/new pension splits, the proration, the ILOE premiums, the Emiratisation gap, and the
      final settlement to the stated amounts.
- [ ] **Evidence:** Prove that a submitted file, filing, approval, and settlement cannot be edited and
      that a correction creates a linked version.
- [ ] **No posting:** Prove that no UPR operation creates, sends, or reverses a journal and that PYR
      remains the only payroll posting module.
- [ ] **Self-containment review:** Answer the five questions in the project standard's §3.2 using this
      file only.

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

**Global data in this module:** UAE rule-pack templates may be global library data; calculations, WPS files, contributions, settlements, and evidence are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| WpsObligation | `(tenant_id, legal_entity_id, wage_month)` |
| WpsPaymentFile | `(tenant_id, wps_obligation_id, file_version)` |
| EosbEntitlement | `(tenant_id, employee_id, entitlement_id)` |
| GpssaContribution | `(tenant_id, legal_entity_id, employee_id, contribution_month)` |
| IloeEnrollment | `(tenant_id, employee_id, policy_number)` |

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

