---
module_id: PPL
module_name: Payroll Plugin
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [PYR]
  optional: [PSC, HRS, CSB, GNL]
provides_to: [PYR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Payroll Plugin — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial specification: plugin identity and catalog, capability and data-access declaration, manifest validation, compatibility and dependency resolution, certification and sandbox, scoped installation and activation, configuration, upgrade and rollback, suspension and uninstall, monitoring and end-of-life, governance and reporting. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the Payroll Plugin module (module ID
`PPL`). The module governs the lifecycle of **payroll localization and extension packs** — called
*plugins* in this document — that add country rules, pay elements, calculation functions, statutory
reports, payment-file formats, validations, event handlers, and data views to a payroll platform.

PPL is a governance and control module, not a payroll calculator. It decides which plugin, at which
version, may be installed and activated for which legal entity, country, or pay group, and from which
effective date. It validates what a plugin declares about itself, certifies that the declaration is
true in a controlled sandbox, assesses compatibility and dependencies, approves production use,
records scoped activation, and manages upgrade, rollback, suspension, uninstall, retention, security
advisories, and end-of-life.

The module exists because payroll localization is unavoidable and dangerous: a country pack that
silently changes a pay element, writes an employee's pay data, suppresses a validation, or bypasses a
payroll approval can cause incorrect pay, statutory filing errors, and audit findings. PPL makes the
boundary explicit: a plugin may extend payroll only through declared extension points and declared
data-access scopes. It may never write core payroll data, post a journal, approve payroll, or bypass a
control. The payroll platform remains the owner of payroll calculation, approval, and posting; PPL
owns the plugin registry, certification evidence, compatibility decisions, and activation record.

This specification is written for business stakeholders who confirm plugin governance policy, and for
an independent implementation team that must build, test, and accept the module using this document
alone.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Only qualified plugins reach production | Every active installation references an approved plugin version, a valid certification, a satisfied dependency closure, and a recorded scope approval. |
| Every payroll scope runs one governed version | For each exclusive capability binding and scope, exactly one version is active on any payroll date; overlaps and orphan bindings are zero. |
| Plugins extend payroll without corrupting it | No plugin writes a core payroll object, posts a journal, changes an approval, or suppresses a control; every undeclared operation is rejected and raised as an incident. |
| Upgrades and rollbacks are controlled | Every upgrade has an impact assessment, approval, pre-upgrade snapshot, post-upgrade verification, and a defined rollback position. |
| Security and end-of-life exposure is visible | Every active installation is assessed against open advisories and support end dates; critical advisories are contained within the configured response time. |
| Payroll continues when plugins or peers are unavailable | Core payroll operates with no plugin; PPL still registers, validates, certifies, and reports in standalone mode. |
| Plugin governance is audit-ready | Every lifecycle action carries actor, role, timestamp, reason, approval, and immutable evidence, and reconciles to the payroll platform's activation bindings. |

### 1.3 In Scope

1. Plugin identity: plugin code and identifier namespace, name, vendor, category, country or region,
   description, support contacts, licence terms, and catalog status.
2. Vendor governance: vendor registration and qualification, attestations, security contact,
   re-attestation, and vendor suspension.
3. Plugin versions: semantic version, package evidence and checksum, release notes, submission,
   immutability, withdrawal, supersession, and support end date.
4. Capability declaration against the extension-point types defined in §1.6: pay element,
   calculation function, statutory report, payment file, validation, event handler, and data view.
5. Data-access declaration: which payroll data a capability reads, which plugin-owned data it writes,
   and which core payroll objects it may never write.
6. Manifest validation: required metadata, semantic version syntax, dependency and conflict
   declarations, configuration schema, migration behavior, uninstall behavior, secret handling, and
   vendor attestation.
7. Compatibility and dependency management: platform version, country, interface-contract version,
   script-runtime version, other plugins, dependency closure, activation order, cycles, and
   exclusive-binding conflicts.
8. Certification and sandbox: functional test suites, calculation fixtures, statutory report and
   payment-file validation, security and data-access review, certification decision, conditions,
   validity, and recertification.
9. Approval and release governance: production approval of a version, approval of an installation
   for a scope, licence entitlement, segregation of duties, and emergency approval.
10. Installation and scoped activation for global, country, legal-entity, and pay-group scopes,
    including effective dates, scheduled activation, version pinning, and runtime isolation.
11. Plugin configuration: declared parameters, defaults, validation, effective dating, drift,
    export, and import between scopes.
12. Upgrade, rollback, and data migration: impact assessment, risk-based approval, pre-upgrade
    snapshot, post-upgrade verification, rollback safety, forward-only changes, and data disposition.
13. Suspension, uninstall, and retention: suspension reasons, open obligations, dependent plugins,
    data export, retention classes, legal hold, deletion, and successor handling.
14. Monitoring and support: execution health, error-rate thresholds, security advisories, version
    drift, end-of-life, vendor exit, and incident escalation.
15. Reporting and audit: plugin inventory, compatibility matrix, activation schedule, certification
    status, upgrade and rollback history, advisory exposure, health, licence compliance, and an
    immutable lifecycle audit trail.

### 1.4 Out of Scope

1. **Code loading, packaging technology, classpaths, dependency injection, process isolation, and
   runtime internals.** PPL governs what a plugin may do and where it may be active, not how its code
   is loaded or executed.
2. **Payroll calculation.** Gross-to-net, tax, social insurance, proration, retro pay, payslips, and
   payroll postings are owned by Payroll (PYR). PPL never computes an employee's pay.
3. **Authoring the statutory content of a plugin.** A vendor or localization team creates the rules,
   reports, and files. PPL validates, certifies, activates, and monitors them.
4. **General ledger posting.** PPL posts no journal, defines no account purpose, and has no posting
   template; §7.6 states the contract explicitly.
5. **A marketplace implementation.** Listing, pricing, checkout, ratings, revenue sharing, and public
   storefront behavior are excluded. A vendor package feed is treated as an optional external input.
6. **Source-code inspection, decompilation, or repository management.** Certification is evidence-based
   and behavior-based; PPL does not review source code.
7. **User-interface design, navigation, screen layout, and visual design.**
8. **Technical security implementation** such as encryption, key management, authentication
   mechanisms, network controls, and vulnerability scanning. PPL defines business access rules,
   data-access declarations, evidence, and segregation of duties.
9. **Infrastructure, performance, availability, backup, and disaster recovery targets**, except where
   a business deadline (payroll cutoff, statutory filing date, advisory response time) is intrinsic.
10. **Employment-law interpretation and legal advice.** Jurisdiction-specific retention periods,
    filing obligations, and data-protection rules are configuration with a jurisdiction and review
    date, not universal statements in this specification.

### 1.5 Actors and Roles

| Actor | Business responsibility | May not |
|---|---|---|
| **Payroll Platform Owner** | Accountable for the payroll platform and the plugin portfolio; approves production use and high-risk changes; owns the plugin roadmap and vendor relationship. | Certify a plugin or execute an installation without a second approver where segregation is required. |
| **Payroll Platform Administrator** | Maintains the plugin registry, submits manifests for validation, installs versions, schedules activations, configures parameters, executes approved upgrades and rollbacks. | Approve the production use, installation, or activation that they execute; approve their own configuration. |
| **Localization Vendor** | Owns the plugin identity and versions; supplies the manifest, package evidence, attestation, support contacts, release notes, and end-of-life notice; remediates defects and advisories. | Certify its own plugin, approve production use, approve an installation, or access production payroll data without customer authorization. |
| **Certification Reviewer** | Independently executes or reviews the certification suite, judges functional, statutory, and data-access evidence, and signs the certification decision. | Approve the same version for production; be employed by, or contracted to, the plugin vendor. |
| **Security and Compliance Reviewer** | Reviews data-access scope, control-bypass risk, vendor attestations, advisories, and regulatory evidence; may suspend a plugin in an emergency. | Certify functional correctness alone; approve a plugin they certified. |
| **Payroll Manager** | Business owner of the payroll scope; approves installation, activation, upgrade, rollback, suspension, and uninstall for the legal entities and pay groups they own. | Execute the technical activation they approve; approve a change outside their scope. |
| **Implementation Consultant** | Configures plugins and prepares upgrades for a customer; prepares impact assessments and test evidence. | Approve production use, installation, upgrade, rollback, or uninstall; approve their own configuration. |
| **Support Engineer** | Monitors execution health, triages plugin incidents, coordinates vendor remediation, and prepares advisory response. | Approve a suspension lift, rollback, or uninstall; alter certification or approval evidence. |
| **Payroll Data Owner** | Accountable for plugin and payroll data retention, export, legal hold, and disposal; approves the retention and disposition decision. | Approve the change that created the data, or execute a disposal that the Payroll Manager has not approved. |
| **Internal Auditor** | Reads the registry, certification evidence, approvals, activation history, audit trail, and reconciliation reports. | Create, change, approve, suspend, install, or uninstall anything. |

A person may hold more than one role in a small organization, except where §9.1 prohibits the
combination. Role assignment is effective-dated and recorded.

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **Payroll plugin** | A vendor-supplied localization or extension pack that adds declared capabilities to a payroll platform through declared extension points. A plugin is identified by a plugin code and delivered in versions. |
| **Localization pack** | A plugin whose primary purpose is to supply country-specific pay elements, calculation rules, statutory reports, payment-file formats, and parameters for one or more countries. |
| **Extension pack** | A plugin whose primary purpose is to add a non-country capability such as an integration, a data view, a validation, or an event handler. |
| **Extension point** | A named, versioned business seam at which the payroll platform permits a plugin to contribute a capability. The seven types are `PAY_ELEMENT`, `CALCULATION_FUNCTION`, `STATUTORY_REPORT`, `PAYMENT_FILE`, `VALIDATION`, `EVENT_HANDLER`, and `DATA_VIEW`. |
| **Capability** | One declared contribution of a plugin at one extension point, with a capability code, a binding key, a country scope, an output contract, and a data-access declaration. |
| **Binding key** | The business key that identifies what a capability binds to, for example `PAY_ELEMENT:AE_END_OF_SERVICE_PROVISION` or `PAYMENT_FILE:AE_WPS_BANK_FILE`. An exclusive binding key may be bound by only one active plugin version per scope. |
| **Manifest** | The vendor's structured declaration for one plugin version: identity, version, compatibility, capabilities, dependencies, conflicts, data access, configuration schema, migration, uninstall, retention, support, and attestation. |
| **Package evidence** | The immutable reference, checksum, size, and vendor attestation for the delivered plugin package. PPL records the evidence; it does not inspect source code. |
| **Plugin scope** | The business scope at which a plugin is installed or activated: `GLOBAL`, `COUNTRY`, `LEGAL_ENTITY`, or `PAY_GROUP`. Specificity increases from global to pay group. |
| **Activation** | The effective-dated business decision that a plugin version's declared capabilities are live for a scope. Activation creates or changes the payroll platform's extension-point bindings. |
| **Certification** | The independent, evidence-based decision that a plugin version conforms to its manifest, passes the mandatory test suite, covers every declared capability, and respects its data-access declaration. |
| **Sandbox** | A controlled certification environment populated with synthetic or properly masked payroll data and versioned fixtures. Production payroll data is never used for certification. |
| **Compatibility range** | The set of payroll platform versions, country packs, interface-contract versions, and script-runtime versions with which a plugin version declares itself compatible. |
| **Dependency closure** | The complete set of plugins and platform components required, directly and transitively, to activate a proposed plugin set, with a resolved version for each. |
| **Exclusive binding** | A binding key for which only one active plugin version may exist per scope on a payroll date. Statutory reports, payment files, and pay-element codes are normally exclusive. |
| **Core payroll data** | Payroll-owned business objects that a plugin may never write: pay-element master, employee pay data, payroll runs, payslips, tax profiles, social-insurance schemes, payment instructions, approvals, period controls, audit trail, and journals. |
| **Control bypass** | Any plugin behavior that changes an approval, suppresses a validation, overrides a period lock, alters audit evidence, executes a posting, or performs an operation outside its declared capability and data-access scope. |
| **Plugin data** | Data created and owned by a plugin under its declared write scopes: plugin configuration, calculation outputs, report register, file register, and plugin audit. |
| **Version pin** | A deliberate activation of a lower plugin version at a more specific scope than the version active at a broader scope, for a defined period, with approval and an upgrade plan. |
| **Rollback** | The controlled return of an installation to a prior version after an upgrade, with a safety check, data disposition, approval, and post-rollback verification. |
| **Suspension** | The immediate or planned withdrawal of a plugin's active capabilities for a scope without removing its installation, configuration, or data. |
| **Uninstall** | The removal of an installation and its active bindings for a scope, with dependent-plugin, obligation, export, and retention checks. |
| **Retention class** | The classification in the manifest that determines how long plugin data is kept after uninstall or supersession: `PAYROLL_STATUTORY`, `OPERATIONAL`, `CONFIGURATION`, or `TRANSIENT`. |
| **Vendor attestation** | The vendor's signed business statement that a version conforms to its manifest, contains no undeclared data access, and is supported for a stated period. |
| **Security advisory** | A vendor, internal security, auditor, or regulator notice that a plugin version has a security, defect, regulatory, licence, or end-of-life issue requiring assessment and action. |
| **End-of-life (EOL)** | The date after which a vendor no longer supports a plugin version or plugin. After EOL, no new activation is permitted and existing installations must be upgraded, replaced, or retired. |
| **Plugin set** | The complete set of plugin versions proposed or active for one scope on one payroll date, including their dependency closure. |

**Shared conventions used in this specification** *(shared definition, locally restated)*:

- **Money** is `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. Amounts are exact
  decimal strings, never binary floating point. The default scale is the ISO 4217 minor-unit scale
  (AED 2, SAR 2, USD 2, JPY 0, KWD 3). Final amounts are rounded half-up to the target currency's
  minor units. PPL uses money only for certification fixture comparison and for configured
  thresholds; it calculates no employee pay and posts no journal.
- **Dates** are ISO 8601 calendar dates (`YYYY-MM-DD`); timestamps are ISO 8601 with an offset.
  Effective dates are inclusive; effective-to dates are exclusive.
- **Rates** are not used by this module. No currency conversion is performed. When a fixture or
  threshold carries an amount, its currency is stated and is not converted.
- **Versions** are semantic versions `MAJOR.MINOR.PATCH` with optional pre-release and build
  metadata, compared by the precedence rules in §5.1 and PPL-ALG-001.
- **Status vocabulary**: this module uses the status values defined in §2.4. Other modules may use
  different statuses for their own objects.

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


PPL owns the plugin registry and every governance record described below. It does not own payroll
data, employee data, journals, or bank data. The entity definitions are logical: implementations may
store them differently, provided the business content, invariants, and history are preserved.

#### 2.1.1 Plugin and version identity

```json
{
  "name": "Plugin",
  "kind": "aggregate_root",
  "description": "A payroll localization or extension pack registered under a vendor-owned code.",
  "identity": ["plugin_id"],
  "fields": [
    {"name": "plugin_id", "type": "uuid", "required": true, "immutable": true, "description": "Internal immutable identifier."},
    {"name": "plugin_code", "type": "string(80)", "required": true, "immutable": true, "description": "Vendor-owned reverse-domain business code of lowercase letters, digits, dots and hyphens, for example acme.ae.payroll.core. Unique for all time."},
    {"name": "name", "type": "string(120)", "required": true, "description": "Business name shown in the catalog and reports."},
    {"name": "vendor_id", "type": "ref(PluginVendor)", "required": true},
    {"name": "category", "type": "enum(COUNTRY_PACK|STATUTORY_REPORT|PAYMENT_FILE|CALCULATION_EXTENSION|INTEGRATION|DATA_VIEW|UTILITY)", "required": true},
    {"name": "country_codes", "type": "array(string(2))", "required": true, "min_items": 1, "description": "ISO 3166-1 alpha-2 countries or regions the plugin is intended for."},
    {"name": "description", "type": "string(1000)", "required": true},
    {"name": "support_contact", "type": "object{name,email,phone,time_zone}", "required": true},
    {"name": "security_contact", "type": "object{name,email,response_hours}", "required": true},
    {"name": "licence_terms_reference", "type": "string(200)", "required": true, "description": "Reference to the recorded licence terms, not the terms themselves."},
    {"name": "status", "type": "enum(Registered|Validated|Approved|Deprecated|Retired)", "required": true},
    {"name": "current_approved_version_id", "type": "ref(PluginVersion)", "required": false},
    {"name": "registered_on", "type": "date", "required": true, "immutable": true},
    {"name": "retired_on", "type": "date", "required": false}
  ],
  "invariants": [
    "plugin_code is unique across all plugins and is never reused, including after retirement",
    "status = Approved implies current_approved_version_id references a PluginVersion with status = Approved",
    "status = Registered implies current_approved_version_id is absent",
    "status = Retired implies no PluginInstallation for this plugin has a status other than Uninstalled",
    "every country_code is an ISO 3166-1 alpha-2 code",
    "vendor_id references a PluginVendor with status = Approved before this plugin can become Approved"
  ],
  "lifecycle": "PPL-SM-001"
}
```

```json
{
  "name": "PluginVersion",
  "kind": "entity",
  "description": "One immutable released version of a plugin, with its package evidence and approval state.",
  "identity": ["version_id"],
  "fields": [
    {"name": "version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "plugin_id", "type": "ref(Plugin)", "required": true, "immutable": true},
    {"name": "version", "type": "string(40)", "required": true, "immutable": true, "description": "Semantic version MAJOR.MINOR.PATCH with optional pre-release and build metadata."},
    {"name": "release_notes", "type": "string(4000)", "required": true},
    {"name": "package_reference", "type": "string(300)", "required": true, "immutable": true, "description": "Immutable reference to the delivered package evidence."},
    {"name": "package_checksum", "type": "string(64)", "required": true, "immutable": true},
    {"name": "vendor_attestation_reference", "type": "string(300)", "required": true, "immutable": true},
    {"name": "submitted_on", "type": "date", "required": true, "immutable": true},
    {"name": "submitted_by", "type": "string(120)", "required": true, "immutable": true},
    {"name": "manifest_id", "type": "ref(PluginManifest)", "required": true},
    {"name": "certification_id", "type": "ref(PluginCertification)", "required": false},
    {"name": "status", "type": "enum(Received|ManifestValid|Certified|Approved|Superseded|Withdrawn|Revoked)", "required": true},
    {"name": "approved_on", "type": "date", "required": false},
    {"name": "approved_by", "type": "string(120)", "required": false},
    {"name": "superseded_by_version_id", "type": "ref(PluginVersion)", "required": false},
    {"name": "support_end_date", "type": "date", "required": true},
    {"name": "withdrawal_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "version is unique within plugin_id",
    "version conforms to the semantic-version grammar in §4.3",
    "status in (ManifestValid, Certified, Approved, Superseded, Withdrawn, Revoked) implies manifest_id references a PluginManifest with status = Valid",
    "status = Approved implies certification_id references a PluginCertification with decision Pass or ConditionalPass that was valid on approved_on; later expiry blocks new activation but does not retroactively change the approval",
    "status = Superseded implies superseded_by_version_id references a version of the same plugin with higher precedence and status = Approved",
    "package_checksum, package_reference, and vendor_attestation_reference are immutable after submission",
    "support_end_date is on or after submitted_on",
    "a version with status = Withdrawn or Revoked cannot be installed or activated"
  ],
  "lifecycle": "PPL-SM-002"
}
```

```json
{
  "name": "PluginManifest",
  "kind": "entity",
  "description": "The vendor's structured declaration for one plugin version and the PPL validation result.",
  "identity": ["manifest_id"],
  "fields": [
    {"name": "manifest_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(PluginVersion)", "required": true, "immutable": true},
    {"name": "manifest_format_version", "type": "string(10)", "required": true, "description": "Supported values are 2.0 and 2.1."},
    {"name": "required_platform_range", "type": "string(120)", "required": true, "description": "Version range over the payroll platform version."},
    {"name": "required_script_runtime_range", "type": "string(120)", "required": false},
    {"name": "declared_capability_ids", "type": "array(ref(PluginCapability))", "required": true, "min_items": 1},
    {"name": "dependency_ids", "type": "array(ref(PluginDependency))", "required": true},
    {"name": "conflicts", "type": "array(object{conflict_type,target_code,version_range,binding_key,reason})", "required": true},
    {"name": "data_access", "type": "object{reads:array(string),writes:array(string)}", "required": true},
    {"name": "configuration_schema", "type": "array(object{code,value_type,required,default_value,allowed_values,effective_dated})", "required": true},
    {"name": "migration", "type": "object{required:bool,reversible:bool,data_objects:array(string),forward_behavior,rollback_behavior}", "required": true},
    {"name": "uninstall", "type": "object{retention_class,export_required,dependent_action,data_disposition}", "required": true},
    {"name": "support", "type": "object{support_end_date,security_contact,incident_process_reference}", "required": true},
    {"name": "checksum", "type": "string(64)", "required": true, "immutable": true},
    {"name": "vendor_attestation", "type": "object{attested_by,attested_on,statement_reference}", "required": true},
    {"name": "secret_references", "type": "array(string(200))", "required": true, "description": "References to secrets held outside the plugin; values are never present."},
    {"name": "status", "type": "enum(Valid|Invalid)", "required": true},
    {"name": "validated_on", "type": "date", "required": false},
    {"name": "validated_by", "type": "string(120)", "required": false},
    {"name": "findings", "type": "array(object{code,severity,field,message})", "required": true}
  ],
  "invariants": [
    "every declared_capability_id references a PluginCapability whose version_id = this.version_id",
    "data_access.writes contains only the plugin-owned write scopes listed in §2.5",
    "data_access.writes contains none of the core payroll objects listed in §2.5",
    "configuration_schema declares every configuration parameter referenced by a capability, and no undeclared parameter is accepted",
    "migration and uninstall declarations are present for every version; a version with no migration states required = false and data_objects = []",
    "no field contains a secret value; secret_references contains references only",
    "checksum equals the package_checksum on the referenced PluginVersion",
    "status = Invalid implies findings contains at least one error-severity finding",
    "status = Valid implies findings contains no error-severity finding and validated_on is present"
  ]
}
```

```json
{
  "name": "PluginCapability",
  "kind": "entity",
  "description": "One declared contribution of a plugin version at an extension point, with its binding key, outputs, and data access.",
  "identity": ["capability_id"],
  "fields": [
    {"name": "capability_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(PluginVersion)", "required": true, "immutable": true},
    {"name": "capability_code", "type": "string(80)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "extension_point_type", "type": "enum(PAY_ELEMENT|CALCULATION_FUNCTION|STATUTORY_REPORT|PAYMENT_FILE|VALIDATION|EVENT_HANDLER|DATA_VIEW)", "required": true},
    {"name": "binding_key", "type": "string(120)", "required": true, "immutable": true, "description": "Business key in the form TYPE:UPPER_SNAKE_CODE, for example PAYMENT_FILE:AE_WPS_BANK_FILE."},
    {"name": "exclusive", "type": "bool", "required": true},
    {"name": "country_codes", "type": "array(string(2))", "required": true, "min_items": 1},
    {"name": "description", "type": "string(1000)", "required": true},
    {"name": "data_access", "type": "object{reads:array(string),writes:array(string)}", "required": true},
    {"name": "configuration_parameter_codes", "type": "array(string(60))", "required": true},
    {"name": "output_contract", "type": "object{output_type,element_code,element_type,report_code,format_code,contract_version,read_only}", "required": true},
    {"name": "certification_test_ids", "type": "array(string(40))", "required": true},
    {"name": "status", "type": "enum(Declared|Certified|Rejected)", "required": true}
  ],
  "invariants": [
    "capability_code is unique within version_id",
    "binding_key has the form <EXTENSION_POINT_TYPE>:<UPPER_SNAKE_CODE> and its prefix equals extension_point_type",
    "extension_point_type = DATA_VIEW implies data_access.writes is empty and output_contract.read_only = true",
    "extension_point_type = STATUTORY_REPORT implies country_codes has at least one country and output_contract.report_code is present",
    "extension_point_type = PAYMENT_FILE implies output_contract.format_code is present",
    "extension_point_type = PAY_ELEMENT implies output_contract.element_code and output_contract.element_type are present",
    "extension_point_type = VALIDATION may block a payroll step but may not approve, override, or suppress an existing control",
    "no capability declares journal posting, approval, period control, or a write to a core payroll object",
    "exclusive = true is required for PAY_ELEMENT, STATUTORY_REPORT, and PAYMENT_FILE; VALIDATION, EVENT_HANDLER, and DATA_VIEW are non-exclusive",
    "status = Certified implies certification_test_ids covers at least one positive and one negative test for the capability"
  ]
}
```

```json
{
  "name": "PluginDependency",
  "kind": "entity",
  "description": "One declared dependency of a plugin version on the platform, another plugin, a country pack, a script runtime, or an interface contract.",
  "identity": ["dependency_id"],
  "fields": [
    {"name": "dependency_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(PluginVersion)", "required": true, "immutable": true},
    {"name": "dependency_type", "type": "enum(PLATFORM|PLUGIN|COUNTRY_PACK|SCRIPT_RUNTIME|INTERFACE_CONTRACT)", "required": true},
    {"name": "target_code", "type": "string(80)", "required": true, "description": "PAYROLL_PLATFORM for PLATFORM; plugin code for PLUGIN; country-pack code for COUNTRY_PACK; PSC for SCRIPT_RUNTIME; contract name for INTERFACE_CONTRACT."},
    {"name": "target_name", "type": "string(120)", "required": true},
    {"name": "version_range", "type": "string(120)", "required": true},
    {"name": "optional", "type": "bool", "required": true},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "resolution_status", "type": "enum(NotEvaluated|Satisfied|Unsatisfied|Waived)", "required": true},
    {"name": "resolved_version", "type": "string(40)", "required": false},
    {"name": "resolved_on", "type": "date", "required": false}
  ],
  "invariants": [
    "target_code is not the plugin_code of the owning version",
    "version_range conforms to the range grammar in §4.3",
    "dependency_type = PLATFORM implies target_code = PAYROLL_PLATFORM",
    "dependency_type = SCRIPT_RUNTIME implies target_code = PSC",
    "resolution_status = Satisfied implies resolved_version is present and satisfies version_range",
    "optional = true and resolution_status = Unsatisfied does not block activation, but every affected capability is reported as degraded",
    "optional = false and resolution_status in (NotEvaluated, Unsatisfied) blocks certification and activation"
  ]
}
```

```json
{
  "name": "PluginVendor",
  "kind": "entity",
  "description": "The legal entity that owns and supports one or more payroll plugins.",
  "identity": ["vendor_id"],
  "fields": [
    {"name": "vendor_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "vendor_code", "type": "string(40)", "required": true, "immutable": true, "description": "Short unique code used as the first segment of plugin codes."},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "status", "type": "enum(Provisional|Approved|Suspended|Blocked)", "required": true},
    {"name": "primary_contact", "type": "object{name,email,phone}", "required": true},
    {"name": "support_contact", "type": "object{name,email,phone,time_zone,support_hours}", "required": true},
    {"name": "security_contact", "type": "object{name,email,response_hours}", "required": true},
    {"name": "attestations", "type": "array(object{attestation_type,valid_from,valid_to,evidence_reference})", "required": true},
    {"name": "approved_on", "type": "date", "required": false},
    {"name": "reattestation_due", "type": "date", "required": false},
    {"name": "suspension_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "vendor_code is unique across all vendors and is never reused",
    "status = Approved implies an approved security attestation, a support contact, and a security contact are present",
    "status in (Suspended, Blocked) implies suspension_reason is present",
    "reattestation_due is no later than the configured re-attestation interval in CFG-022 after the most recent approved security attestation",
    "status = Approved is required before a plugin owned by the vendor can be approved or newly activated"
  ],
  "lifecycle": "PPL-SM-010"
}
```

```json
{
  "name": "PluginLicence",
  "kind": "entity",
  "description": "The customer's commercial entitlement to install and use a plugin.",
  "identity": ["licence_id"],
  "fields": [
    {"name": "licence_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "plugin_id", "type": "ref(Plugin)", "required": true},
    {"name": "vendor_id", "type": "ref(PluginVendor)", "required": true},
    {"name": "licence_type", "type": "enum(SUBSCRIPTION|PERPETUAL|TRIAL|OEM)", "required": true},
    {"name": "entitled_scope_count", "type": "int", "required": true, "description": "Maximum number of concurrently installed scopes."},
    {"name": "entitled_countries", "type": "array(string(2))", "required": true},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Expired|Terminated)", "required": true},
    {"name": "support_level", "type": "enum(STANDARD|PREMIUM|NONE)", "required": true},
    {"name": "terms_reference", "type": "string(200)", "required": true}
  ],
  "invariants": [
    "entitled_scope_count is greater than or equal to zero",
    "valid_to is absent for a perpetual licence and is on or after valid_from for every other type",
    "status = Active implies the current date is within valid_from and valid_to, or valid_to is absent",
    "an installation can reference only an Active licence",
    "the number of non-uninstalled installations referencing the licence does not exceed entitled_scope_count"
  ],
  "lifecycle": "PPL-SM-012"
}
```

```json
{
  "name": "PluginCompatibilityAssessment",
  "kind": "entity",
  "description": "The result of assessing one plugin version, or one plugin set, against a platform version, country, and scope.",
  "identity": ["assessment_id"],
  "fields": [
    {"name": "assessment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(PluginVersion)", "required": true},
    {"name": "plugin_set_hash", "type": "string(64)", "required": true, "description": "Deterministic hash of the proposed plugin set, platform version, country, and scope."},
    {"name": "platform_version", "type": "string(40)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "scope", "type": "object{scope_type,legal_entity_id,pay_group_id}", "required": true},
    {"name": "result", "type": "enum(Compatible|Incompatible|Conditional)", "required": true},
    {"name": "reasons", "type": "array(object{code,severity,message})", "required": true},
    {"name": "resolved_dependencies", "type": "array(object{plugin_code,resolved_version,activation_order})", "required": true},
    {"name": "conflicts", "type": "array(object{binding_key,plugin_code_a,plugin_code_b,message})", "required": true},
    {"name": "assessed_on", "type": "date", "required": true},
    {"name": "assessed_by", "type": "string(120)", "required": true},
    {"name": "valid_until", "type": "date", "required": true},
    {"name": "waiver_reference", "type": "string(120)", "required": false},
    {"name": "algorithm_reference", "type": "string(20)", "required": true}
  ],
  "invariants": [
    "valid_until = assessed_on + 30 days",
    "result = Incompatible implies reasons contains at least one blocking reason",
    "result = Compatible implies conflicts is empty, every required dependency is satisfied, and no reason has blocking severity",
    "result = Conditional implies every reason has non-blocking severity or waiver_reference is present",
    "algorithm_reference identifies the version of PPL-ALG-002 used"
  ]
}
```

```json
{
  "name": "PluginCertification",
  "kind": "entity",
  "description": "The independent certification decision for one plugin version, with its test evidence, coverage, validity, and conditions.",
  "identity": ["certification_id"],
  "fields": [
    {"name": "certification_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(PluginVersion)", "required": true, "immutable": true},
    {"name": "status", "type": "enum(NotStarted|InProgress|Passed|Conditional|Failed|Expired|Revoked)", "required": true},
    {"name": "test_suite_version", "type": "string(40)", "required": true},
    {"name": "total_tests", "type": "int", "required": true},
    {"name": "passed_tests", "type": "int", "required": true},
    {"name": "failed_tests", "type": "int", "required": true},
    {"name": "critical_failures", "type": "int", "required": true},
    {"name": "capability_coverage_percent", "type": "decimal(5,2)", "required": true},
    {"name": "weighted_score", "type": "decimal(5,2)", "required": true},
    {"name": "decision", "type": "enum(Pass|ConditionalPass|Fail)", "required": false},
    {"name": "decision_reason", "type": "string(1000)", "required": false},
    {"name": "decided_by", "type": "string(120)", "required": false},
    {"name": "decided_on", "type": "date", "required": false},
    {"name": "valid_from", "type": "date", "required": false},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "conditions", "type": "array(object{condition_code,description,due_date,evidence_reference})", "required": true},
    {"name": "recertification_due", "type": "date", "required": false},
    {"name": "evidence_reference", "type": "string(300)", "required": true},
    {"name": "security_review_reference", "type": "string(300)", "required": false},
    {"name": "revoked_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "passed_tests + failed_tests = total_tests",
    "total_tests is greater than zero",
    "decision = Pass implies critical_failures = 0, failed_tests = 0, and capability_coverage_percent = 100.00",
    "decision = ConditionalPass implies critical_failures = 0, capability_coverage_percent = 100.00, failed_tests is between 1 and 3, and passed_tests / total_tests is at least the configured minimum in CFG-008",
    "decision = Pass implies valid_to is no later than the configured validity period in CFG-007 after decided_on",
    "decision = ConditionalPass implies conditions is non-empty and valid_to is no later than six months after decided_on",
    "status = Revoked implies revoked_reason is present",
    "status in (Passed, Conditional) implies decided_by, decided_on, valid_from, and valid_to are present, and security_review_reference is present"
  ],
  "lifecycle": "PPL-SM-004"
}
```

```json
{
  "name": "PluginTestRun",
  "kind": "entity",
  "description": "One execution of the certification suite against a plugin version in the sandbox.",
  "identity": ["test_run_id"],
  "fields": [
    {"name": "test_run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "certification_id", "type": "ref(PluginCertification)", "required": true, "description": "Certification supporting the currently installed version at the time it became current."},
    {"name": "suite_version", "type": "string(40)", "required": true},
    {"name": "environment", "type": "enum(SANDBOX_FIXTURE|SANDBOX_MASKED)", "required": true},
    {"name": "started_on", "type": "datetime", "required": true},
    {"name": "completed_on", "type": "datetime", "required": false},
    {"name": "total_tests", "type": "int", "required": true},
    {"name": "passed_tests", "type": "int", "required": true},
    {"name": "failed_tests", "type": "int", "required": true},
    {"name": "critical_failures", "type": "int", "required": true},
    {"name": "capability_coverage_percent", "type": "decimal(5,2)", "required": true},
    {"name": "fixture_set_version", "type": "string(40)", "required": true},
    {"name": "result", "type": "enum(Pass|Conditional|Fail|Incomplete)", "required": true},
    {"name": "findings", "type": "array(object{test_id,capability_code,severity,expected_value,actual_value,message})", "required": true},
    {"name": "evidence_reference", "type": "string(300)", "required": true},
    {"name": "executed_by", "type": "string(120)", "required": true}
  ],
  "invariants": [
    "passed_tests + failed_tests is less than or equal to total_tests",
    "result = Pass implies failed_tests = 0 and completed_on is present",
    "result = Conditional implies critical_failures = 0, failed_tests is between 1 and 3, and completed_on is present",
    "result = Incomplete implies completed_on is present and failed_tests may be zero",
    "environment is never a production payroll environment",
    "every run is immutable after completion; a re-run creates a new test_run_id",
    "capability_coverage_percent counts a declared capability as covered only when at least one positive and one negative test for it executed"
  ]
}
```

```json
{
  "name": "PluginInstallation",
  "kind": "aggregate_root",
  "description": "The presence of one plugin version for one scope, from installation through suspension and uninstall.",
  "identity": ["installation_id"],
  "fields": [
    {"name": "installation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "plugin_id", "type": "ref(Plugin)", "required": true, "immutable": true},
    {"name": "installed_version_id", "type": "ref(PluginVersion)", "required": true},
    {"name": "scope", "type": "object{scope_type:enum(GLOBAL|COUNTRY|LEGAL_ENTITY|PAY_GROUP),country_code,legal_entity_id,pay_group_id}", "required": true, "immutable": true},
    {"name": "status", "type": "enum(Installed|Activated|Upgraded|RolledBack|Suspended|Uninstalled)", "required": true},
    {"name": "installed_on", "type": "date", "required": true, "immutable": true},
    {"name": "installed_by", "type": "string(120)", "required": true, "immutable": true},
    {"name": "approved_by", "type": "string(120)", "required": true},
    {"name": "approval_reference", "type": "string(120)", "required": true},
    {"name": "certification_id", "type": "ref(PluginCertification)", "required": true},
    {"name": "licence_id", "type": "ref(PluginLicence)", "required": true},
    {"name": "health_status", "type": "enum(Healthy|Degraded|Critical|Unknown)", "required": true},
    {"name": "retention_until", "type": "date", "required": false},
    {"name": "last_transition_on", "type": "datetime", "required": true}
  ],
  "invariants": [
    "at most one PluginInstallation exists for a given plugin_id and scope, regardless of status",
    "scope_type = GLOBAL implies country_code, legal_entity_id, and pay_group_id are absent",
    "scope_type = COUNTRY implies country_code is present and legal_entity_id and pay_group_id are absent",
    "scope_type = LEGAL_ENTITY implies country_code and legal_entity_id are present and pay_group_id is absent",
    "scope_type = PAY_GROUP implies country_code, legal_entity_id, and pay_group_id are present",
    "status in (Activated, Upgraded, RolledBack) implies an Activation for this installation has status = Active",
    "status = Suspended implies no Activation for this installation has status = Active",
    "status = Uninstalled implies no Activation for this installation has status in (Scheduled, Active) and retention_until is present",
    "certification_id references the certification that supported installed_version_id when it became current; a version change updates it and records an audit entry",
    "health_status = Unknown until the first PluginHealthAssessment with status Healthy, Degraded, or Critical; an InsufficientData assessment does not change it"
  ],
  "lifecycle": "PPL-SM-003"
}
```

```json
{
  "name": "PluginActivation",
  "kind": "entity",
  "description": "The effective-dated decision that a plugin version's declared capabilities are live for a scope, and the resulting payroll extension-point bindings.",
  "identity": ["activation_id"],
  "fields": [
    {"name": "activation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "installation_id", "type": "ref(PluginInstallation)", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(PluginVersion)", "required": true},
    {"name": "scope", "type": "object{scope_type,country_code,legal_entity_id,pay_group_id}", "required": true, "immutable": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false, "description": "Exclusive end date; absent means open-ended."},
    {"name": "status", "type": "enum(Scheduled|Active|Ended|Revoked)", "required": true},
    {"name": "binding_keys", "type": "array(string(120))", "required": true, "min_items": 1},
    {"name": "pr_binding_reference", "type": "string(120)", "required": false},
    {"name": "configuration_id", "type": "ref(PluginConfiguration)", "required": false},
    {"name": "approved_by", "type": "string(120)", "required": true},
    {"name": "activated_by", "type": "string(120)", "required": true},
    {"name": "activated_on", "type": "datetime", "required": true},
    {"name": "ended_on", "type": "datetime", "required": false},
    {"name": "end_reason", "type": "enum(UPGRADE|ROLLBACK|SUSPENSION|UNINSTALL|EXPIRY|REVOCATION)", "required": false}
  ],
  "invariants": [
    "scope equals the scope of the referenced PluginInstallation",
    "effective_from is the first day of a payroll period for every pay group in scope",
    "effective_to is absent or later than effective_from",
    "for every binding_key, no other Activation with status in (Scheduled, Active) overlaps effective dates at the same scope",
    "status = Active implies pr_binding_reference is present and version_id = installation.installed_version_id",
    "status = Scheduled implies effective_from is in the future and pr_binding_reference is absent",
    "status = Ended or Revoked implies ended_on and end_reason are present",
    "at most one Activation per installation has status = Active",
    "binding_keys equals the set of exclusive and non-exclusive binding keys of the version's certified capabilities that are in scope on effective_from"
  ],
  "lifecycle": "PPL-SM-003"
}
```

```json
{
  "name": "PluginConfiguration",
  "kind": "entity",
  "description": "One approved, effective-dated set of plugin parameter values for an installation.",
  "identity": ["configuration_id"],
  "fields": [
    {"name": "configuration_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "installation_id", "type": "ref(PluginInstallation)", "required": true, "immutable": true},
    {"name": "version_id", "type": "ref(PluginVersion)", "required": true},
    {"name": "config_version", "type": "int", "required": true},
    {"name": "status", "type": "enum(Draft|Validated|Approved|Active|Superseded|Cancelled)", "required": true},
    {"name": "parameters", "type": "array(object{code,value,value_type,effective_from,effective_to})", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "validated_on", "type": "date", "required": false},
    {"name": "validated_by", "type": "string(120)", "required": false},
    {"name": "approved_by", "type": "string(120)", "required": false},
    {"name": "supersedes_configuration_id", "type": "ref(PluginConfiguration)", "required": false},
    {"name": "content_checksum", "type": "string(64)", "required": true},
    {"name": "secret_references", "type": "array(string(200))", "required": true}
  ],
  "invariants": [
    "config_version is unique within installation_id and increases by one for each new configuration",
    "every parameter code appears at most once per effective_from date",
    "every parameter code is declared in the version's manifest configuration_schema",
    "every parameter value conforms to its declared value_type and allowed_values",
    "no parameter value is a secret; secrets appear only as secret_references",
    "status = Active implies approved_by and validated_on are present, content_checksum is recorded, and no other configuration for the installation has status = Active",
    "status = Superseded implies a later configuration for the same installation has status = Active",
    "effective_from is within the effective period of an Activation for the installation",
    "changing a parameter that is effective-dated and locked by a closed payroll period creates a new configuration from the next open period"
  ],
  "lifecycle": "PPL-SM-011"
}
```

```json
{
  "name": "PluginUpgrade",
  "kind": "entity",
  "description": "A planned or executed change of an installation from one plugin version to another, with its impact assessment, approval, snapshot, and verification.",
  "identity": ["upgrade_id"],
  "fields": [
    {"name": "upgrade_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "installation_id", "type": "ref(PluginInstallation)", "required": true, "immutable": true},
    {"name": "from_version_id", "type": "ref(PluginVersion)", "required": true, "immutable": true},
    {"name": "to_version_id", "type": "ref(PluginVersion)", "required": true, "immutable": true},
    {"name": "status", "type": "enum(Planned|Assessed|Approved|Executing|Completed|Failed|RolledBack|Cancelled)", "required": true},
    {"name": "impact_assessment", "type": "object{breaking_changes,data_migration_required,data_migration_reversible,new_required_dependencies,open_payroll_runs,dependent_plugin_count,configuration_changes,open_obligations}", "required": true},
    {"name": "risk_score", "type": "decimal(5,2)", "required": false},
    {"name": "risk_band", "type": "enum(Low|Medium|High|Critical)", "required": false},
    {"name": "planned_window_start", "type": "datetime", "required": true},
    {"name": "planned_window_end", "type": "datetime", "required": true},
    {"name": "approved_by", "type": "string(120)", "required": false},
    {"name": "approved_on", "type": "datetime", "required": false},
    {"name": "approval_reference", "type": "string(120)", "required": false},
    {"name": "executed_on", "type": "datetime", "required": false},
    {"name": "pre_upgrade_snapshot_reference", "type": "string(300)", "required": false},
    {"name": "migration_reconciliation", "type": "object{records_before,records_after,control_total_before,control_total_after,result}", "required": false},
    {"name": "post_verification_status", "type": "enum(NotStarted|InProgress|Passed|Failed)", "required": true},
    {"name": "post_verification_completed_on", "type": "datetime", "required": false},
    {"name": "rollback_available_until", "type": "date", "required": false},
    {"name": "notes", "type": "string(1000)", "required": false}
  ],
  "invariants": [
    "to_version_id references a version of the same plugin with higher precedence than from_version_id",
    "to_version_id references a PluginVersion with status = Approved and a certification valid on planned_window_start",
    "status in (Approved, Executing, Completed, Failed, RolledBack) implies approved_by and approved_on are present",
    "status = Completed implies post_verification_status = Passed and post_verification_completed_on is present",
    "status = Completed and impact_assessment.data_migration_required = true implies migration_reconciliation.result = Reconciled",
    "rollback_available_until = executed_on date + the configured rollback window in CFG-010",
    "planned_window_start falls outside a payroll run freeze window and before the first payroll period to which the new version applies",
    "a second Upgrade for the same installation cannot start while another Upgrade is in status (Assessed, Approved, Executing)"
  ],
  "lifecycle": "PPL-SM-005"
}
```

```json
{
  "name": "PluginRollback",
  "kind": "entity",
  "description": "A controlled return of an upgraded installation to its prior version, with a safety check and data disposition.",
  "identity": ["rollback_id"],
  "fields": [
    {"name": "rollback_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "upgrade_id", "type": "ref(PluginUpgrade)", "required": true, "immutable": true},
    {"name": "installation_id", "type": "ref(PluginInstallation)", "required": true, "immutable": true},
    {"name": "from_version_id", "type": "ref(PluginVersion)", "required": true, "immutable": true, "description": "The version being abandoned."},
    {"name": "to_version_id", "type": "ref(PluginVersion)", "required": true, "immutable": true, "description": "The prior version being restored."},
    {"name": "reason_code", "type": "enum(DEFECT|SECURITY|COMPATIBILITY|DATA_INTEGRITY|VENDOR_WITHDRAWAL|REGULATORY|OTHER)", "required": true},
    {"name": "status", "type": "enum(Requested|SafetyCheckFailed|Approved|Executing|Completed|Failed|Rejected)", "required": true},
    {"name": "safety_check_result", "type": "object{window_open,data_reversible,committed_runs_since_upgrade,statutory_filings_since_upgrade,dependent_plugins_affected,result,reasons}", "required": true},
    {"name": "data_disposition", "type": "enum(RESTORE_SNAPSHOT|FORWARD_FIX|NO_DATA_WRITTEN)", "required": true},
    {"name": "requested_by", "type": "string(120)", "required": true},
    {"name": "requested_on", "type": "datetime", "required": true},
    {"name": "approved_by", "type": "string(120)", "required": false},
    {"name": "approved_on", "type": "datetime", "required": false},
    {"name": "approval_reference", "type": "string(120)", "required": false},
    {"name": "executed_on", "type": "datetime", "required": false},
    {"name": "post_verification_status", "type": "enum(NotStarted|InProgress|Passed|Failed)", "required": true},
    {"name": "evidence_reference", "type": "string(300)", "required": true}
  ],
  "invariants": [
    "to_version_id references a lower-precedence version of the same plugin than from_version_id",
    "to_version_id references a version with a certification that was valid when it was previously active",
    "status in (Approved, Executing, Completed) implies safety_check_result.result = Safe and approved_by is present",
    "status = Completed implies post_verification_status = Passed and the installation is active on to_version_id",
    "data_disposition = RESTORE_SNAPSHOT is permitted only when no statutory filing has occurred since the upgrade",
    "a rollback does not edit or delete any payroll run, payslip, or journal; corrections to payroll remain Payroll's decisions"
  ],
  "lifecycle": "PPL-SM-006"
}
```

```json
{
  "name": "PluginSuspension",
  "kind": "entity",
  "description": "The withdrawal of a plugin's active capabilities for a scope without uninstalling it.",
  "identity": ["suspension_id"],
  "fields": [
    {"name": "suspension_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "installation_id", "type": "ref(PluginInstallation)", "required": true, "immutable": true},
    {"name": "scope", "type": "object{scope_type,country_code,legal_entity_id,pay_group_id}", "required": true, "immutable": true},
    {"name": "reason_code", "type": "enum(SECURITY_ADVISORY|HEALTH_THRESHOLD|CERTIFICATION_EXPIRY|VENDOR_SUSPENDED|PAYROLL_MANAGER_REQUEST|REGULATORY|OTHER)", "required": true},
    {"name": "severity", "type": "enum(Critical|High|Medium|Low)", "required": true},
    {"name": "status", "type": "enum(Active|Lifted|ConvertedToUninstall)", "required": true},
    {"name": "effective_from", "type": "datetime", "required": true},
    {"name": "suspended_by", "type": "string(120)", "required": true},
    {"name": "approved_by", "type": "string(120)", "required": false},
    {"name": "approval_reference", "type": "string(120)", "required": false},
    {"name": "open_obligations", "type": "array(object{obligation_type,description,due_date,owner})", "required": true},
    {"name": "lifted_on", "type": "datetime", "required": false},
    {"name": "lifted_by", "type": "string(120)", "required": false},
    {"name": "lift_evidence_reference", "type": "string(300)", "required": false},
    {"name": "converted_to_removal_id", "type": "ref(PluginRemoval)", "required": false}
  ],
  "invariants": [
    "status = Active implies no Activation for the installation has status = Active",
    "open_obligations records every statutory report, payment file, data export, or reconciliation that remains due at suspension",
    "an emergency suspension without approved_by must be ratified by the Payroll Platform Owner within 24 hours",
    "status = Lifted implies lifted_on, lifted_by, and lift_evidence_reference are present and the remediation that caused the suspension is evidenced",
    "status = ConvertedToUninstall implies converted_to_removal_id is present",
    "suspension does not delete configuration, plugin data, or audit evidence"
  ],
  "lifecycle": "PPL-SM-007"
}
```

```json
{
  "name": "PluginRemoval",
  "kind": "entity",
  "description": "The request and execution of a plugin uninstall for a scope, with obligation, dependency, export, and retention checks.",
  "identity": ["removal_id"],
  "fields": [
    {"name": "removal_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "installation_id", "type": "ref(PluginInstallation)", "required": true, "immutable": true},
    {"name": "reason_code", "type": "enum(END_OF_LIFE|REPLACED|NO_LONGER_REQUIRED|VENDOR_EXIT|SECURITY|COST|OTHER)", "required": true},
    {"name": "status", "type": "enum(Requested|Blocked|Approved|Executed|Rejected)", "required": true},
    {"name": "requested_by", "type": "string(120)", "required": true},
    {"name": "requested_on", "type": "datetime", "required": true},
    {"name": "approved_by", "type": "string(120)", "required": false},
    {"name": "approved_on", "type": "datetime", "required": false},
    {"name": "approval_reference", "type": "string(120)", "required": false},
    {"name": "executed_on", "type": "datetime", "required": false},
    {"name": "open_obligations", "type": "array(object{obligation_type,description,due_date,owner})", "required": true},
    {"name": "dependent_plugin_ids", "type": "array(ref(Plugin))", "required": true},
    {"name": "data_disposition", "type": "enum(EXPORT_AND_RETAIN|RETAIN|DELETE_AFTER_RETENTION|TRANSFER_TO_SUCCESSOR)", "required": true},
    {"name": "successor_plugin_id", "type": "ref(Plugin)", "required": false},
    {"name": "export_reference", "type": "string(300)", "required": false},
    {"name": "retention_until", "type": "date", "required": false},
    {"name": "deletion_evidence_reference", "type": "string(300)", "required": false},
    {"name": "blocking_reason", "type": "string(1000)", "required": false}
  ],
  "invariants": [
    "status = Blocked implies blocking_reason is present and open_obligations or dependent_plugin_ids is non-empty",
    "status = Approved implies approved_by is present and no blocking condition remains",
    "status = Executed implies the installation status is Uninstalled, no Activation is Scheduled or Active, and open_obligations is empty",
    "data_disposition = EXPORT_AND_RETAIN implies export_reference is present",
    "data_disposition = TRANSFER_TO_SUCCESSOR implies successor_plugin_id is present and the successor is Approved",
    "retention_until is on or after the execution date and is derived from the manifest retention class and the jurisdiction retention policy",
    "no plugin data is deleted before retention_until unless a legal-hold exception is recorded; deletion requires deletion_evidence_reference"
  ],
  "lifecycle": "PPL-SM-008"
}
```

```json
{
  "name": "PluginAdvisory",
  "kind": "entity",
  "description": "A security, defect, regulatory, licence, or end-of-life notice affecting one or more plugin versions.",
  "identity": ["advisory_id"],
  "fields": [
    {"name": "advisory_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "advisory_code", "type": "string(40)", "required": true, "immutable": true},
    {"name": "type", "type": "enum(SECURITY|DEFECT|REGULATORY|END_OF_LIFE|LICENCE)", "required": true},
    {"name": "severity", "type": "enum(Critical|High|Medium|Low)", "required": true},
    {"name": "plugin_id", "type": "ref(Plugin)", "required": true},
    {"name": "affected_version_range", "type": "string(120)", "required": true},
    {"name": "title", "type": "string(200)", "required": true},
    {"name": "description", "type": "string(2000)", "required": true},
    {"name": "published_on", "type": "datetime", "required": true},
    {"name": "source", "type": "enum(VENDOR|INTERNAL_SECURITY|AUDITOR|REGULATOR|CUSTOMER)", "required": true},
    {"name": "required_action", "type": "string(1000)", "required": true},
    {"name": "remediation_deadline", "type": "date", "required": true},
    {"name": "status", "type": "enum(Open|Acknowledged|Remediated|Closed|Withdrawn)", "required": true},
    {"name": "acknowledged_on", "type": "datetime", "required": false},
    {"name": "acknowledged_by", "type": "string(120)", "required": false},
    {"name": "affected_installation_count", "type": "int", "required": true},
    {"name": "auto_suspend_applied", "type": "bool", "required": true},
    {"name": "closed_on", "type": "datetime", "required": false},
    {"name": "closure_evidence_reference", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "affected_version_range conforms to the range grammar in §4.3",
    "affected_installation_count equals the number of non-uninstalled installations whose active or installed version satisfies affected_version_range at publication",
    "status = Acknowledged implies acknowledged_on and acknowledged_by are present",
    "status = Closed implies closure_evidence_reference is present and every affected installation has been remediated, suspended, or uninstalled",
    "severity = Critical implies auto_suspend_applied is true when CFG-016 requires automatic suspension",
    "a withdrawn advisory remains readable and is never deleted"
  ],
  "lifecycle": "PPL-SM-009"
}
```

```json
{
  "name": "PluginHealthAssessment",
  "kind": "entity",
  "description": "A periodic assessment of plugin execution health for one installation, derived from payroll execution results.",
  "identity": ["assessment_id"],
  "fields": [
    {"name": "assessment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "installation_id", "type": "ref(PluginInstallation)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "execution_count", "type": "int", "required": true},
    {"name": "error_count", "type": "int", "required": true},
    {"name": "critical_error_count", "type": "int", "required": true},
    {"name": "error_rate", "type": "decimal(7,4)", "required": true, "description": "Percentage, two decimal places."},
    {"name": "threshold", "type": "decimal(7,4)", "required": true},
    {"name": "status", "type": "enum(Healthy|Degraded|Critical|InsufficientData)", "required": true},
    {"name": "consecutive_breaches", "type": "int", "required": true},
    {"name": "assessed_on", "type": "datetime", "required": true},
    {"name": "findings", "type": "array(string(500))", "required": true},
    {"name": "action_required", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "period_end is on or after period_start",
    "error_count is less than or equal to execution_count",
    "error_rate = ROUND(error_count / execution_count * 100, 2) when execution_count > 0, otherwise 0.00",
    "status = Critical when critical_error_count > 0, or when execution_count is at least the minimum and error_rate is greater than 5.00",
    "status = InsufficientData when critical_error_count = 0 and execution_count is below the minimum in CFG-014",
    "status = Degraded when execution_count is at least the minimum and error_rate is greater than the threshold in CFG-013 and less than or equal to 5.00",
    "status = Healthy when execution_count is at least the minimum and error_rate is less than or equal to the threshold and critical_error_count = 0",
    "consecutive_breaches increases by one for each consecutive Degraded or Critical assessment and resets to zero after a Healthy assessment"
  ]
}
```

```json
{
  "name": "PluginAuditEntry",
  "kind": "entity",
  "description": "An immutable record of one plugin lifecycle action, approval, or control decision.",
  "identity": ["audit_id"],
  "fields": [
    {"name": "audit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "occurred_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "actor_id", "type": "string(120)", "required": true, "immutable": true},
    {"name": "actor_role", "type": "string(80)", "required": true, "immutable": true},
    {"name": "action", "type": "enum(REGISTER|VALIDATE|CERTIFY|APPROVE|INSTALL|ACTIVATE|SUSPEND|RESUME|UPGRADE|ROLLBACK|UNINSTALL|CONFIGURE|PUBLISH_ADVISORY|RETIRE)", "required": true, "immutable": true},
    {"name": "object_type", "type": "string(60)", "required": true, "immutable": true},
    {"name": "object_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "scope", "type": "object{scope_type,country_code,legal_entity_id,pay_group_id}", "required": false, "immutable": true},
    {"name": "from_status", "type": "string(40)", "required": false, "immutable": true},
    {"name": "to_status", "type": "string(40)", "required": false, "immutable": true},
    {"name": "reason", "type": "string(1000)", "required": false, "immutable": true},
    {"name": "approval_reference", "type": "string(120)", "required": false, "immutable": true},
    {"name": "evidence_reference", "type": "string(300)", "required": false, "immutable": true},
    {"name": "correlation_id", "type": "uuid", "required": true, "immutable": true}
  ],
  "invariants": [
    "entries are append-only and are never updated or deleted",
    "actor_id and actor_role are recorded for every entry",
    "from_status and to_status are recorded for every status transition",
    "approval_reference is present for every action that required approval",
    "correlation_id groups all entries produced by one lifecycle request"
  ]
}
```

### 2.2 External Entity Views

Each view is a local, minimal definition of data owned outside PPL. PPL stores the identifier and
the values needed as business evidence; it never writes the external record. If an external view is
unavailable, the fallback in its definition applies, and §7.7 defines the resulting degraded mode.

```json
{
  "name": "PayrollPlatformView",
  "owner": "Payroll (PYR)",
  "purpose": "Minimum payroll platform data required to assess compatibility and register extension-point bindings.",
  "fields": [
    {"name": "platform_version", "type": "string(40)", "required": true},
    {"name": "registry_version", "type": "string(40)", "required": true, "description": "Version of the extension-point registry contract."},
    {"name": "extension_points", "type": "array(object{code,type,contract_version,exclusive,allowed_data_access})", "required": true},
    {"name": "supported_country_codes", "type": "array(string(2))", "required": true},
    {"name": "pay_groups", "type": "array(object{pay_group_id,code,legal_entity_id,country_code,currency,pay_frequency,period_pattern,status})", "required": true},
    {"name": "payroll_run_states", "type": "array(object{pay_group_id,period_start,period_end,status})", "required": true},
    {"name": "latest_committed_run", "type": "object{pay_group_id,period_start,committed_on}", "required": false}
  ],
  "freshness": "Read at compatibility assessment, installation, activation, upgrade, rollback, and health assessment. The platform version, registry version, and run states used for a decision are snapshotted on the decision record.",
  "fallback": "If PYR is unavailable, PPL still registers, validates, certifies, and reports, but cannot assess platform compatibility, install, activate, upgrade, or roll back; existing records remain readable."
}
```

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master data, read through Payroll (PYR)",
  "purpose": "Legal-entity identity, country, and currency needed to validate scope and legal reporting boundaries.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "parent_legal_entity_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Closed)", "required": true}
  ],
  "freshness": "Read at installation and activation. The legal-entity country and currency are snapshotted on the installation.",
  "fallback": "PPL uses the legal-entity values carried in PayrollPlatformView.pay_groups; if neither is available, installation is blocked and the actor is told that the legal entity cannot be confirmed."
}
```

```json
{
  "name": "ScriptRuntimeView",
  "owner": "Payroll Scripting (PSC)",
  "purpose": "Script-runtime version and published function contracts needed to certify calculation-function capabilities.",
  "fields": [
    {"name": "runtime_version", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(Active|Suspended|Unavailable)", "required": true},
    {"name": "available_function_codes", "type": "array(string(80))", "required": true},
    {"name": "function_contract_versions", "type": "array(object{function_code,contract_version})", "required": true},
    {"name": "last_published_on", "type": "datetime", "required": false}
  ],
  "freshness": "Read at certification and activation of a version that declares a CALCULATION_FUNCTION capability.",
  "fallback": "A plugin with a CALCULATION_FUNCTION capability cannot be certified or newly activated; plugins without calculation functions continue normally."
}
```

```json
{
  "name": "WorkforceScopeView",
  "owner": "Human Resources (HRS)",
  "purpose": "Headcount by scope for upgrade impact, licence reconciliation, and advisory exposure.",
  "fields": [
    {"name": "scope", "type": "object{scope_type,country_code,legal_entity_id,pay_group_id}", "required": true},
    {"name": "active_employee_count", "type": "int", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "source", "type": "enum(HRS|MANUAL)", "required": true}
  ],
  "freshness": "Read at upgrade impact assessment and monthly licence reconciliation. The count and as-of date are stored on the assessment.",
  "fallback": "The Payroll Manager enters a manual headcount, marked MANUAL; impact reports state that the count is manual and the licence reconciliation requires the Payroll Manager's attestation."
}
```

```json
{
  "name": "PaymentFileContractView",
  "owner": "Cash and Bank (CSB)",
  "purpose": "Accepted payment-file format, fields, and control totals used to certify a PAYMENT_FILE capability.",
  "fields": [
    {"name": "format_code", "type": "string(40)", "required": true},
    {"name": "format_version", "type": "string(20)", "required": true},
    {"name": "status", "type": "enum(Active|Retired)", "required": true},
    {"name": "required_fields", "type": "array(string(80))", "required": true},
    {"name": "control_totals", "type": "array(string(40))", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "freshness": "Read at certification and activation of a PAYMENT_FILE capability; the format version is snapshotted on the certification.",
  "fallback": "PPL relies on the bank's written format contract attached to the certification evidence and requires the Payroll Manager to attest that the file was accepted by the bank; the plugin remains conditionally certifiable."
}
```

```json
{
  "name": "LedgerDimensionView",
  "owner": "General Ledger (GNL)",
  "purpose": "Read-only dimension and account-reference metadata used to certify a DATA_VIEW capability that reads ledger dimensions.",
  "fields": [
    {"name": "dimension_code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "freshness": "Read at certification of a DATA_VIEW capability that declares a ledger-dimension read. PPL stores no ledger balances.",
  "fallback": "A DATA_VIEW capability that reads ledger dimensions cannot be certified or newly activated; other capabilities continue. PPL never posts and never validates an accounting period."
}
```

```json
{
  "name": "VendorPackageView",
  "owner": "External vendor package feed or manual upload",
  "purpose": "Package publication evidence for a plugin version, used to verify that the submitted package is the vendor's published package.",
  "fields": [
    {"name": "package_reference", "type": "string(300)", "required": true},
    {"name": "plugin_code", "type": "string(80)", "required": true},
    {"name": "version", "type": "string(40)", "required": true},
    {"name": "checksum", "type": "string(64)", "required": true},
    {"name": "published_on", "type": "datetime", "required": true},
    {"name": "attestation_reference", "type": "string(300)", "required": true},
    {"name": "status", "type": "enum(PUBLISHED|WITHDRAWN|SUPERSEDED)", "required": true}
  ],
  "freshness": "Read at version submission. The feed status is rechecked before installation.",
  "fallback": "The vendor uploads the package manually; PPL records the checksum, attestation reference, and uploading actor, and marks the source MANUAL in the audit trail."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Business meaning |
|---|---|---|
| `Plugin` → `PluginVersion` | 1 : many | A plugin has one or more released versions; a version belongs to exactly one plugin. |
| `PluginVersion` → `PluginManifest` | 1 : 1 | Every version has exactly one manifest; the manifest is immutable with the version. |
| `PluginVersion` → `PluginCapability` | 1 : many | A version declares one or more capabilities, each at one extension point. |
| `PluginVersion` → `PluginDependency` | 1 : many | A version declares zero or more dependencies. |
| `PluginVersion` → `PluginCertification` | 1 : many | A version may be certified more than once over its life (initial, renewal, re-test); only one certification is current. |
| `PluginCertification` → `PluginTestRun` | 1 : many | Each certification decision is supported by one or more sandbox test runs. |
| `Plugin` → `PluginLicence` | 1 : many | A plugin may have one or more customer entitlements by country or contract. |
| `PluginInstallation` → `Plugin` / `PluginVersion` | many : 1 | An installation references exactly one plugin and one installed version. |
| `PluginInstallation` → `PluginActivation` | 1 : many | An installation may have scheduled, active, ended, and revoked activations over time. |
| `PluginInstallation` → `PluginConfiguration` | 1 : many | An installation has versioned configuration sets; at most one is active. |
| `PluginInstallation` → `PluginUpgrade` | 1 : many | An installation may be upgraded repeatedly. |
| `PluginUpgrade` → `PluginRollback` | 1 : 0..1 | An upgrade may have one executed or attempted rollback. |
| `PluginInstallation` → `PluginSuspension` | 1 : many | An installation may be suspended and resumed more than once. |
| `PluginInstallation` → `PluginRemoval` | 1 : 0..1 | An installation is uninstalled at most once; the removal record survives the installation. |
| `Plugin` → `PluginAdvisory` | 1 : many | A plugin may have multiple advisories over its life. |
| `PluginInstallation` → `PluginHealthAssessment` | 1 : many | Health is assessed per installation per period. |
| `PluginAuditEntry` → all | many : 1 | Every lifecycle action on any entity produces one or more audit entries. |

Key business chains:

1. **Catalog chain:** `PluginVendor` → `Plugin` → `PluginVersion` → `PluginManifest` → `PluginCapability` /
   `PluginDependency`.
2. **Assurance chain:** `PluginVersion` → `PluginCertification` → `PluginTestRun`; a version cannot be
   approved without a current certification.
3. **Production chain:** `PluginInstallation` → `PluginActivation` → payroll extension-point binding;
   configuration, upgrades, suspension, and removal all hang from the installation.
4. **Assurance-to-production link:** the `certification_id` on the installation must be the
   certification that supported the installed version when it became current; a later revocation
   changes the installation's risk state but does not rewrite history.

### 2.4 State Machines and Lifecycles

Every state has a business meaning. A transition is caused by a business event, guarded by a business
condition, and produces observable side effects. No transition is defined by a user-interface action.
Terminal states are named explicitly. Status values that are derived assessment results rather than
lifecycles (`PluginManifest.status`, `PluginDependency.resolution_status`, `PluginTestRun.result`,
`PluginCapability.status`, `PluginCompatibilityAssessment.result`, `PluginHealthAssessment.status`) are
stated with their entity; they do not have a separate lifecycle.

#### PPL-SM-001 — Plugin catalog lifecycle

States: **Registered** (identity and vendor recorded; no approved version), **Validated** (at least one
version has a valid manifest and a passed or conditional certification), **Approved** (at least one
version is approved for production), **Deprecated** (the vendor has announced end-of-life or a
successor, or the last approved version was revoked or withdrawn; existing installations continue but
new activation stops), **Retired** (no installation remains and the catalog entry is closed
permanently).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Registered | First version certified | Vendor Approved; manifest Valid; certification Passed or Conditional | Validated | Audit entry; version status Certified |
| Registered | Vendor withdraws plugin before approval | No installation exists | Retired | Catalog closure evidence; `evt.ppl.plugin.retired` |
| Validated | First version approved for production | Certification valid; production approval recorded | Approved | `evt.ppl.plugin.approved`; `current_approved_version_id` set |
| Validated | Plugin abandoned before production approval | No installation exists | Retired | Catalog closure evidence; audit entry |
| Approved | Vendor announces end-of-life or successor | End-of-life date and successor or retirement plan recorded | Deprecated | End-of-life advisory; new activation blocked from the configured date |
| Approved | Last approved version is revoked or withdrawn | No other Approved version exists | Deprecated | `current_approved_version_id` cleared; existing installations flagged for suspension or rollback review |
| Deprecated | A new version is approved and support is restored | Vendor Approved; certification valid; successor plan updated | Approved | New `current_approved_version_id`; activation permitted again |
| Deprecated | Last installation uninstalled and retention recorded | No installation in a status other than Uninstalled | Retired | `evt.ppl.plugin.retired`; catalog closed |

Retired is terminal. A retired plugin code is never reused.

#### PPL-SM-002 — Plugin version lifecycle

States: **Received** (submitted; manifest not yet valid), **ManifestValid** (manifest passed validation),
**Certified** (certification passed or conditionally passed), **Approved** (approved for production),
**Superseded** (a newer approved version replaced it), **Withdrawn** (vendor withdrew it from new use),
**Revoked** (PPL revoked it for security or regulatory cause).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Received | Manifest validation passes | No error-severity finding | ManifestValid | `evt.ppl.plugin.validated`; manifest status Valid |
| Received | Vendor withdraws a rejected submission | Manifest invalid or submission superseded | Withdrawn | Version excluded from certification; audit entry |
| ManifestValid | Certification decision is Pass or ConditionalPass | Certification completed by an independent reviewer | Certified | Certification record linked; version becomes eligible for approval |
| ManifestValid | Vendor withdraws before certification | No production approval exists | Withdrawn | No new install; audit entry |
| Certified | Production approval recorded | Approval matrix and SoD satisfied | Approved | `evt.ppl.plugin.approved`; plugin may become Approved |
| Certified | Certification revoked before approval | Revocation evidence recorded | Revoked | Version blocked; audit entry |
| Approved | Newer version of the same plugin approved | Newer version has higher precedence | Superseded | No new installation of the old version; existing installations remain until upgrade, rollback, or removal |
| Approved | Vendor withdraws from new use | No active installation is forced to change | Withdrawn | No new installation; existing installations flagged; plugin becomes Deprecated if no other Approved version exists |
| Approved | Security or regulatory revocation | Advisory or regulator evidence; affected installations assessed | Revoked | Advisories raised; installations assessed for suspension or rollback; plugin becomes Deprecated if no other Approved version exists |

Superseded, Withdrawn, and Revoked are terminal for that version. A correction is a new version, never
an edit.

#### PPL-SM-003 — Installation and activation lifecycle

Installation states: **Installed** (version present for the scope, not active), **Activated** (capabilities
live and verified), **Upgraded** (new version executed, post-upgrade verification in progress),
**RolledBack** (prior version restored, post-rollback verification in progress), **Suspended**
(capabilities withdrawn without uninstall), **Uninstalled** (bindings removed; data retained).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Installed | Activation becomes effective | Scope approval; certification valid; PYR binding registered; no payroll freeze | Activated | `evt.ppl.plugin.activated`; activation status Active |
| Activated | Upgrade execution starts | Impact assessed and approved; snapshot recorded | Upgraded | New version binding registered; post-upgrade verification starts |
| Upgraded | Post-upgrade verification passes | Verification runs and period requirement met; no critical error | Activated | Upgrade Completed; `evt.ppl.plugin.upgraded` |
| Upgraded | Rollback completes | Rollback safety check passed and approved | RolledBack | Prior version binding restored; post-rollback verification starts |
| RolledBack | Post-rollback verification passes | Prior version executes without critical error | Activated | Rollback Completed; `evt.ppl.plugin.rolled_back` |
| Activated | Suspension takes effect | Suspension reason and open obligations recorded | Suspended | `evt.ppl.plugin.suspended`; active activation Revoked |
| Upgraded | Suspension takes effect during verification | Same as above | Suspended | Verification paused; suspension recorded |
| RolledBack | Suspension takes effect during verification | Same as above | Suspended | Verification paused; suspension recorded |
| Suspended | Suspension lifted | Remediation evidence; approval; no open blocking obligation | Activated | `evt.ppl.plugin.resumed`; new activation effective |
| Installed, Activated, Upgraded, RolledBack, or Suspended | Removal executed | No active activation; obligations cleared; export and retention completed; approval | Uninstalled | `evt.ppl.plugin.uninstalled`; licence scope released |

Activation transitions are part of the same lifecycle:

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Scheduled | Effective date reached | PYR binding succeeds; certification still valid; no payroll freeze | Active | Capabilities live; installation becomes Activated |
| Scheduled | Activation cancelled before effective date | Approval for cancellation; no payroll depends on it | Revoked | Binding request withdrawn; audit entry |
| Active | Upgrade, rollback, uninstall, or expiry ends the activation | Successor activation or removal recorded | Ended | Binding ended with end reason; history retained |
| Active | Emergency suspension | Security advisory or control breach | Revoked | Binding withdrawn; installation Suspended |

Uninstalled is terminal for the installation; the record and its evidence are retained.

#### PPL-SM-004 — Certification lifecycle

States: **NotStarted**, **InProgress** (sandbox suite or review underway), **Passed**, **Conditional**
(passed with non-critical defects and a remediation plan), **Failed**, **Expired**, **Revoked**.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| NotStarted | Certification opened | Test suite version and certification reviewer assigned | InProgress | Test runs may be recorded |
| InProgress | Decision Pass | All mandatory tests pass; critical failures zero; coverage 100.00 percent | Passed | Valid for the configured period; `evt.ppl.plugin.certified` |
| InProgress | Decision ConditionalPass | Critical failures zero; coverage 100.00 percent; failed tests 1 to 3; pass rate at least the configured minimum in CFG-008 | Conditional | Conditions with due dates; shorter validity; `evt.ppl.plugin.certified` |
| InProgress | Decision Fail | Any critical failure, coverage below 100.00 percent, or pass rate below 95 percent | Failed | Version cannot be approved; findings retained |
| Failed | Retest opened after remediation | New test run and evidence | InProgress | Prior failure retained for history |
| Passed or Conditional | Validity end date reached | No recertification completed | Expired | No new activation; existing installations enter grace then suspension |
| Passed or Conditional | Certification revoked | Security, regulatory, or evidence-integrity finding | Revoked | Advisories raised; installations assessed |

Expired and Revoked are terminal for that certification record; recertification creates a new record.

#### PPL-SM-005 — Upgrade lifecycle

States: **Planned**, **Assessed** (impact assessment complete), **Approved**, **Executing**,
**Completed**, **Failed**, **RolledBack**, **Cancelled**.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Planned | Impact assessment completed | Compatibility compatible; target version certified and approved | Assessed | Risk score and band calculated by PPL-ALG-004 |
| Assessed | Approval recorded | Approver authority matches risk band; no SoD breach | Approved | Approval evidence; upgrade window reserved |
| Assessed | Approval refused or request withdrawn | Reason recorded | Cancelled | No change to installation |
| Approved | Execution starts | Window open; no payroll freeze; snapshot recorded | Executing | Installation status Upgraded; new binding requested |
| Approved | Request withdrawn before execution | No change has been made | Cancelled | Window released |
| Executing | Execution and post-upgrade verification pass | Verification requirement met; no critical error | Completed | `evt.ppl.plugin.upgraded`; prior version retained for rollback |
| Executing | Execution or verification fails | Failure evidence recorded | Failed | Installation remains Upgraded or Suspended; rollback decision required |
| Failed | Rollback completes | Rollback safety check passed and approved | RolledBack | `evt.ppl.plugin.rolled_back`; prior version active |

Completed, RolledBack, and Cancelled are terminal for the upgrade record.

#### PPL-SM-006 — Rollback lifecycle

States: **Requested**, **SafetyCheckFailed**, **Approved**, **Executing**, **Completed**, **Failed**,
**Rejected**.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Requested | Safety check fails | Window closed, irreversible data written, committed run not reversed, or statutory filing since upgrade | SafetyCheckFailed | Reasons recorded; forward-fix option offered |
| Requested | Approval refused | Reason recorded | Rejected | Installation remains on current version |
| Requested | Safety check passes and approval recorded | Target version was previously certified and is still supported | Approved | Rollback window and data disposition fixed |
| Approved | Execution starts | No payroll run in progress; snapshot or disposition ready | Executing | Current activation ended; target binding requested |
| Executing | Rollback and verification pass | Target version executes; no critical error | Completed | Installation RolledBack then Activated; `evt.ppl.plugin.rolled_back` |
| Executing | Rollback fails | Failure evidence recorded | Failed | Incident raised; forward-fix or vendor escalation required |

Completed, Failed, Rejected, and SafetyCheckFailed are terminal for that rollback request; a new
request creates a new record.

#### PPL-SM-007 — Suspension lifecycle

States: **Active** (suspension in force), **Lifted** (capabilities restored), **ConvertedToUninstall**
(suspension became a removal).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Active | Suspension lifted | Remediation evidence; approval; obligations cleared | Lifted | New activation effective; `evt.ppl.plugin.resumed` |
| Active | Uninstall approved while suspended | Removal preconditions met | ConvertedToUninstall | Removal record linked; suspension closed |

Lifted and ConvertedToUninstall are terminal for that suspension.

#### PPL-SM-008 — Removal lifecycle

States: **Requested**, **Blocked**, **Approved**, **Executed**, **Rejected**.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Requested | Blocking condition detected | Open obligation or dependent active plugin | Blocked | Blocking reason and responsible owner recorded |
| Blocked | Blocking condition resolved | Obligations cleared or dependents removed | Approved | Approval evidence recorded |
| Requested | No blocking condition and approval recorded | Export and retention decision complete | Approved | Removal scheduled outside payroll freeze |
| Requested | Approval refused | Reason recorded | Rejected | Installation remains |
| Approved | Removal executed | No active activation; export complete; retention date set | Executed | Installation Uninstalled; bindings removed; licence scope released; `evt.ppl.plugin.uninstalled` |

Executed and Rejected are terminal.

#### PPL-SM-009 — Advisory lifecycle

States: **Open**, **Acknowledged** (owner and action assigned), **Remediated** (fix or containment
evidenced), **Closed**, **Withdrawn**.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Open | Advisory acknowledged | Responsible actor and deadline recorded | Acknowledged | Acknowledgement time recorded against the response target |
| Acknowledged | Remediation evidenced | Fix, upgrade, suspension, or uninstall evidence | Remediated | Affected installations reassessed |
| Remediated | Closure approved | Every affected installation remediated, suspended, or uninstalled | Closed | Closure evidence; advisory closed |
| Open, Acknowledged, or Remediated | Advisory withdrawn | Source retracts or finding is invalid | Withdrawn | Affected installations reassessed; record retained |

Closed and Withdrawn are terminal.

#### PPL-SM-010 — Vendor lifecycle

States: **Provisional** (registered, due diligence incomplete), **Approved** (eligible to own and support
production plugins), **Suspended** (temporarily barred from new versions and activations), **Blocked**
(permanently barred pending legal or executive decision).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Provisional | Due diligence approved | Legal identity, support, security contact, and attestation verified | Approved | Vendor eligible for plugin approval |
| Approved | Attestation lapse, security incident, or support failure | Suspension reason recorded | Suspended | New versions and activations blocked; existing installations flagged |
| Suspended | Remediation approved | Current attestation and remediation evidence | Approved | Vendor reinstated; affected plugins reassessed |
| Suspended | Serious or unresolved finding | Legal or executive decision recorded | Blocked | Vendor and plugins blocked; exit plan required |
| Approved or Provisional | Fraud, sanctions, or legal prohibition | Decision evidence recorded | Blocked | Vendor blocked; all plugins reviewed for suspension |

Blocked is terminal until an explicit executive reinstatement, which creates a new approval record.

#### PPL-SM-011 — Configuration lifecycle

States: **Draft**, **Validated**, **Approved**, **Active**, **Superseded**, **Cancelled**.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Validation passes | Values conform to schema; referenced pay elements and dimensions exist | Validated | Validation evidence recorded |
| Draft or Validated | Configuration cancelled | No payroll period depends on it | Cancelled | No effect on the active configuration |
| Validated | Approval recorded | Payroll Manager approval; no SoD breach | Approved | Configuration eligible for activation |
| Approved | Effective date reached | Activation effective; no payroll freeze | Active | Prior active configuration becomes Superseded |
| Approved | Cancelled before effective date | No period depends on it | Cancelled | Installation continues on the prior configuration |
| Active | New configuration becomes active | New configuration Approved and effective | Superseded | History retained; drift report updated |

Superseded and Cancelled are terminal.

#### PPL-SM-012 — Licence lifecycle

States: **Active** (the entitlement is usable), **Expired** (the validity end date has passed),
**Terminated** (the contract ended early or was replaced).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Active | Validity end date reached | No renewal recorded | Expired | New installation blocked; existing installations remain until removal or renewal |
| Active | Contract terminated or replaced | Replacement entitlement or termination evidence recorded | Terminated | New installation blocked; licence count reconciliation updated |
| Expired | Renewal recorded | New valid_from and valid_to | Active | Installation permitted again within the renewed entitlement |

Expired and Terminated are terminal unless a renewal creates a new Active period on the same licence
record.

### 2.5 Key Invariants

**Data-scope vocabulary.** Manifest validation, certification review, and runtime monitoring use the
names below. A capability may declare read scopes from the first row and write scopes from the second
row only; the third row is never writable by a plugin. A restricted read requires a stated statutory
or operational purpose and reviewer approval.

| Class | Scope names |
|---|---|
| Read-only payroll data (declared read required) | `PAY_ELEMENT_DEFINITION`, `EMPLOYEE_PAY_DATA`, `PAYROLL_RESULT`, `PAYSLIP`, `STATUTORY_PARAMETER`, `PAY_GROUP`, `LEGAL_ENTITY`, `COST_CENTER`, `BANK_DETAIL`, `TIME_LEAVE_INPUT` |
| Plugin-owned writes | `PLUGIN_CONFIGURATION`, `PLUGIN_CALCULATION_OUTPUT`, `PLUGIN_REPORT_REGISTER`, `PLUGIN_FILE_REGISTER`, `PLUGIN_AUDIT` |
| Never writable (core payroll) | `PAY_ELEMENT_MASTER`, `PAYROLL_RUN`, `PAYSLIP`, `TAX_PROFILE`, `SOCIAL_INSURANCE_SCHEME`, `PAYMENT_INSTRUCTION`, `APPROVAL`, `PERIOD_CONTROL`, `JOURNAL`, `PAYROLL_AUDIT_TRAIL` |

A read scope and a write scope may share a name only for `PAYSLIP`, which may be read when declared but
may never be written. `BANK_DETAIL` reads are masked to the fields the capability needs; full bank
details are never exposed to a plugin.

These invariants hold after every committed business transaction. "Check point" states when the
invariant is enforced; an invariant that cannot be satisfied blocks the transaction.

| ID | Invariant | Check point |
|---|---|---|
| PPL-INV-001 | A plugin has at most one `current_approved_version_id`, and it references an Approved version. | Production approval, retirement |
| PPL-INV-002 | No installation is activated without a certification whose status is Passed or Conditional and whose validity covers the activation date. | Installation, activation, upgrade, periodic reconciliation |
| PPL-INV-003 | No installation is activated without a recorded scope approval by an authorized Payroll Manager. | Activation |
| PPL-INV-004 | For every exclusive binding key and scope, at most one activation is Active or Scheduled on any payroll date. | Activation, upgrade, rollback |
| PPL-INV-005 | The most specific applicable scope wins; two activations at the same specificity covering the same date and binding key are ambiguous and block activation. | Activation scope resolution (PPL-ALG-003) |
| PPL-INV-006 | No plugin capability writes a core payroll object. The only permitted writes are `PLUGIN_CONFIGURATION`, `PLUGIN_CALCULATION_OUTPUT`, `PLUGIN_REPORT_REGISTER`, `PLUGIN_FILE_REGISTER`, and `PLUGIN_AUDIT`. | Manifest validation, certification, runtime monitoring |
| PPL-INV-007 | No plugin or PPL operation creates a journal entry, journal line, debit, credit, account purpose, posting template, or reversal. | Manifest validation, certification, activation |
| PPL-INV-008 | No plugin changes an approval, approval status, approval evidence, segregation-of-duties decision, period lock, or audit entry. | Manifest validation, certification, runtime monitoring |
| PPL-INV-009 | A plugin performs only operations covered by its declared capabilities and declared data-access scopes; an undeclared operation is rejected and raised as a control-breach incident. | Runtime monitoring, health assessment |
| PPL-INV-010 | A released version is immutable; a correction is a new version with a new `version_id` and a new manifest checksum. | Version submission, certification, installation |
| PPL-INV-011 | The manifest checksum equals the package checksum recorded on the version. | Validation, certification, installation |
| PPL-INV-012 | An activation has a complete dependency closure, and every required dependency is satisfied at the resolved version. | Compatibility assessment, activation |
| PPL-INV-013 | A vendor, its employees, and its contracted agents cannot certify, approve, install, or activate their own plugin for production. | Approval, certification, SoD review |
| PPL-INV-014 | Every activation effective date is the first day of a payroll period for every pay group in scope, unless an approved CFG-005 exception is recorded; no activation date is inside a closed payroll period. | Activation, upgrade, rollback |
| PPL-INV-015 | An upgrade targets a higher-precedence version that is Approved and certified on the planned window date. | Upgrade assessment, execution |
| PPL-INV-016 | A rollback targets a previously certified version, passes the safety check, and does not edit or delete payroll results, payslips, or journals. | Rollback request, execution |
| PPL-INV-017 | Plugin data is retained until its retention date or legal-hold release, whichever is later; deletion requires evidence. | Uninstall, retention review, disposal |
| PPL-INV-018 | Audit entries are append-only and are never updated or deleted. | Every lifecycle action |
| PPL-INV-019 | The number of non-uninstalled installations does not exceed the licensed scope count. | Installation, periodic licence reconciliation |
| PPL-INV-020 | A suspended installation has no active capabilities and blocks new payroll calculations for every pay group in its scope until the suspension is lifted. | Suspension, payroll period control |
| PPL-INV-021 | A plugin version in status Withdrawn, Revoked, Superseded, or Retired cannot be newly installed or activated, except by an approved rollback to a previously certified version. | Installation, activation, rollback |
| PPL-INV-022 | A plugin code, vendor code, advisory code, and certification record are never reused. | Registration, advisory publication |

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement states one business decision. Priorities use
MoSCoW. Every requirement is acceptable using this specification and the stubs in §7.8.

### 3.1 Plugin Identity, Catalog, and Vendor Governance

#### PPL-FR-001 — Register a plugin identity

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Localization Vendor
- **Statement:** The module shall register a payroll plugin with a unique vendor-owned plugin code,
  business name, vendor, category, at least one ISO 3166-1 country, description, support contact,
  security contact, and licence-terms reference before any version of that plugin can be submitted.
- **Preconditions:** The vendor is registered with status Provisional or Approved; the plugin code has
  never been used.
- **Trigger:** A vendor or administrator requests catalog registration.
- **Inputs:** Plugin identity fields; vendor identifier; country list; support and security contacts.
- **Outcome:** A `Plugin` exists in status `Registered` with an immutable `plugin_id` and
  `plugin_code`; no version, certification, installation, or activation exists yet.
- **Rules:** PPL-BR-001, PPL-BR-002
- **Acceptance criteria:**
  1. Given an unused code `acme.ae.payroll.core` and an Approved vendor, when registration is
     requested, then a Registered plugin exists and the code is reserved permanently.
  2. Given an existing code registered to another vendor, when registration is requested, then the
     module rejects it with PPL-E-001 and preserves the existing plugin.
  3. Given a vendor with status Blocked, when registration is requested, then the module rejects it
     with PPL-E-002.

#### PPL-FR-002 — Register and qualify a vendor

- **Priority:** Must
- **Actors:** Payroll Platform Owner, Security and Compliance Reviewer, Localization Vendor
- **Statement:** The module shall register a vendor as Provisional, approve it only after legal
  identity, support capability, security contact, and current attestation are evidenced, and record
  every suspension, block, reinstatement, and re-attestation due date.
- **Preconditions:** Vendor legal name and registration country are known.
- **Trigger:** New vendor onboarding, annual re-attestation, or a vendor incident.
- **Inputs:** Legal identity evidence, support and security contacts, attestation type and validity,
  licence terms.
- **Outcome:** A `PluginVendor` in status `Provisional`, `Approved`, `Suspended`, or `Blocked`, with
  attestation dates and a re-attestation due date.
- **Rules:** PPL-BR-002, PPL-BR-055
- **Acceptance criteria:**
  1. Given complete identity, support, and security evidence, when the Payroll Platform Owner and
     Security and Compliance Reviewer approve, then the vendor becomes Approved and its plugins become
     eligible for production approval.
  2. Given an attestation expiring on 2027-03-31, when the vendor is approved on 2026-12-07, then the
     re-attestation due date is no later than 2027-03-31 and an attestation-lapse task is raised 60
     days before it.
  3. Given a vendor suspended for a security incident, when a new version is submitted, then the
     submission is rejected with PPL-E-002 and existing installations are flagged in the vendor
     exposure report.

#### PPL-FR-003 — Submit a plugin version with package evidence

- **Priority:** Must
- **Actors:** Localization Vendor, Payroll Platform Administrator
- **Statement:** The module shall accept a plugin version submission only with a semantic version, a
  version-unique release, release notes, a package reference and checksum, a vendor attestation, a
  support end date, and a manifest, and shall treat the submitted version as immutable thereafter.
- **Preconditions:** The plugin exists and the vendor is Provisional or Approved; the version has not
  been submitted before for this plugin.
- **Trigger:** Vendor releases a new plugin version.
- **Inputs:** Version number, release notes, package evidence, attestation, support end date, manifest.
- **Outcome:** A `PluginVersion` in status `Received` and a `PluginManifest` in status `Valid` or
  `Invalid` after validation.
- **Rules:** PPL-BR-003, PPL-BR-004, PPL-BR-008
- **Acceptance criteria:**
  1. Given version `4.2.0`, a matching checksum, and a complete manifest, when submitted, then the
     version exists in status Received and its package evidence is immutable.
  2. Given version `4.2` or `v4.2.0`, when submitted, then the module rejects it with PPL-E-004.
  3. Given a package checksum that differs from the vendor attestation, when submitted, then the
     module rejects it with PPL-E-025 and creates no certifiable version.

### 3.2 Capability and Data-Access Declaration

#### PPL-FR-004 — Declare capabilities and extension-point bindings

- **Priority:** Must
- **Actors:** Localization Vendor, Certification Reviewer
- **Statement:** The module shall require every plugin capability to declare one of the seven
  extension-point types, a unique capability code, a binding key, exclusivity, country scope, output
  contract, and the certification tests that cover it, and shall reject any capability that declares
  posting, approval, period control, or a write to core payroll data.
- **Preconditions:** A manifest exists for the version.
- **Trigger:** Manifest submission or revision before validation.
- **Inputs:** Capability declarations, output contracts, binding keys, country scope.
- **Outcome:** `PluginCapability` records in status `Declared`; the manifest references them.
- **Rules:** PPL-BR-004, PPL-BR-005
- **Acceptance criteria:**
  1. Given a `PAYMENT_FILE` capability with binding key `PAYMENT_FILE:AE_WPS_BANK_FILE` and format
     code `AE_WPS_V2`, when the manifest is validated, then the capability is accepted as exclusive
     and its output contract is recorded.
  2. Given a capability of type `JOURNAL_POSTING`, when declared, then the module rejects it with
     PPL-E-010.
  3. Given a `DATA_VIEW` capability that declares a write scope, when declared, then the module
     rejects it with PPL-E-010.

#### PPL-FR-005 — Declare data access scope

- **Priority:** Must
- **Actors:** Localization Vendor, Security and Compliance Reviewer
- **Statement:** The module shall require every capability and every manifest to declare the payroll
  data it reads and the plugin-owned data it writes, shall permit writes only to
  `PLUGIN_CONFIGURATION`, `PLUGIN_CALCULATION_OUTPUT`, `PLUGIN_REPORT_REGISTER`,
  `PLUGIN_FILE_REGISTER`, and `PLUGIN_AUDIT`, and shall prohibit reads or writes of any core payroll
  object not declared.
- **Preconditions:** A manifest exists.
- **Trigger:** Capability declaration or security review.
- **Inputs:** Read scopes, write scopes, justification for restricted reads.
- **Outcome:** Declared data-access sets on the manifest and each capability; restricted reads flagged
  for review.
- **Rules:** PPL-BR-006, PPL-BR-007
- **Acceptance criteria:**
  1. Given a statutory report that reads `PAYROLL_RESULT` and writes
     `PLUGIN_REPORT_REGISTER`, when declared, then the access set is accepted and marked read-mostly.
  2. Given a capability that writes `PAY_ELEMENT_MASTER`, when declared, then the module rejects it
     with PPL-E-010.
  3. Given a capability that reads `BANK_DETAIL` without a stated statutory purpose, when reviewed,
     then the reviewer must reject or record an approved exception with masked-field justification.

#### PPL-FR-006 — Declare a configuration schema

- **Priority:** Must
- **Actors:** Localization Vendor, Payroll Platform Administrator
- **Statement:** The module shall require a configuration schema that declares every plugin parameter
  with its code, value type, required flag, default, allowed values or range, and whether it is
  effective-dated, and shall reject any schema that contains a secret value rather than a reference to
  a secret held outside the plugin.
- **Preconditions:** A manifest exists.
- **Trigger:** Manifest submission.
- **Inputs:** Parameter declarations, defaults, allowed values, secret references.
- **Outcome:** A configuration schema on the manifest; every capability's parameter codes resolve to a
  schema entry.
- **Rules:** PPL-BR-008, PPL-BR-029
- **Acceptance criteria:**
  1. Given parameters `wps.establishment_id` (string, required) and `wps.rounding_mode`
     (enum, default `HALF_UP`), when validated, then both are accepted and available for
     configuration.
  2. Given a parameter whose default is a password value, when validated, then the module rejects it
     with PPL-E-011.
  3. Given a capability that references parameter `wps.establishment_id` but the schema does not
     declare it, when validated, then the module rejects the manifest with PPL-E-003.

### 3.3 Manifest Validation

#### PPL-FR-007 — Validate manifest completeness and format

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Localization Vendor
- **Statement:** The module shall validate every submitted manifest for a supported format version,
  required identity and support metadata, valid country codes, a support end date, a checksum that
  matches the package, a vendor attestation, and a non-empty capability set, and shall record each
  finding with its field and severity.
- **Preconditions:** A version and manifest have been submitted.
- **Trigger:** Version submission or resubmission of a corrected manifest for a new version.
- **Inputs:** Manifest, package evidence, vendor attestation, supported-format list.
- **Outcome:** Manifest status `Valid` or `Invalid` with findings; an Invalid manifest blocks
  certification and approval.
- **Rules:** PPL-BR-003, PPL-BR-004, PPL-BR-008
- **Acceptance criteria:**
  1. Given manifest format 2.1 with all required sections, when validated, then the manifest is Valid
     and the version moves to ManifestValid.
  2. Given a manifest with no support end date, when validated, then it is Invalid with an
     error-severity finding and PPL-E-003.
  3. Given manifest format 1.8, when validated, then it is Invalid with PPL-E-003 because the format
     is not supported.

#### PPL-FR-008 — Validate version, dependency, and conflict declarations

- **Priority:** Must
- **Actors:** Localization Vendor, Payroll Platform Administrator
- **Statement:** The module shall validate that the version is a well-formed semantic version, every
  dependency and conflict range uses the supported range grammar, no dependency names the plugin
  itself, no duplicate dependency or conflict target exists, and the declared dependency depth does
  not exceed the configured maximum.
- **Preconditions:** Manifest completeness has passed.
- **Trigger:** Manifest validation.
- **Inputs:** Version string, dependency list, conflict list, range grammar, maximum depth.
- **Outcome:** Valid or Invalid with field-level findings; unresolved structural defects block
  certification.
- **Rules:** PPL-BR-009, PPL-BR-010
- **Acceptance criteria:**
  1. Given version `4.10.0` and dependency range `^2.1.0`, when validated, then both are accepted and
     the range is normalised to `>=2.1.0 <3.0.0`.
  2. Given a dependency on the plugin's own code, when validated, then the manifest is Invalid with
     PPL-E-005.
  3. Given a dependency chain of depth 6 with the configured maximum 5, when validated, then the
     manifest is Invalid with PPL-E-006.

#### PPL-FR-009 — Validate migration, uninstall, and secret declarations

- **Priority:** Must
- **Actors:** Localization Vendor, Security and Compliance Reviewer
- **Statement:** The module shall require every version to declare whether data migration is required,
  whether it is reversible, which plugin data objects it changes, and how rollback behaves; shall
  require a retention class, export requirement, and dependent-plugin action for uninstall; and shall
  reject any manifest or configuration that contains a secret value instead of a secret reference.
- **Preconditions:** Manifest completeness has passed.
- **Trigger:** Manifest validation.
- **Inputs:** Migration declaration, uninstall declaration, secret references, retention class.
- **Outcome:** Valid or Invalid; an irreversible migration without a forward-fix plan is Invalid.
- **Rules:** PPL-BR-008, PPL-BR-037, PPL-BR-038
- **Acceptance criteria:**
  1. Given a reversible migration of two plugin data objects and a complete uninstall declaration,
     when validated, then the manifest is Valid.
  2. Given an irreversible migration with no forward-fix plan, when validated, then the manifest is
     Invalid with PPL-E-003.
  3. Given a manifest containing `"api_key": "sk-live-..."`, when validated, then it is Invalid with
     PPL-E-011 and the value is not stored.

### 3.4 Compatibility, Dependency, and Conflict Management

#### PPL-FR-010 — Assess platform and country compatibility

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Implementation Consultant
- **Statement:** The module shall assess a plugin version against the payroll platform version, the
  platform's supported countries, the declared interface-contract versions, the optional script-runtime
  version, and the vendor package status, and shall record a Compatible, Conditional, or Incompatible
  result with reasons and a validity end date.
- **Preconditions:** Manifest is Valid; PayrollPlatformView is available.
- **Trigger:** Installation request, upgrade assessment, platform upgrade, or periodic reassessment.
- **Inputs:** Platform version and registry version, country, interface contracts, script runtime,
  package feed status, dependency declarations.
- **Outcome:** A `PluginCompatibilityAssessment` valid for 30 days; an Incompatible result blocks
  installation and activation.
- **Rules:** PPL-BR-009, PPL-BR-010; PPL-ALG-002
- **Interfaces:** EXT-PPL-PYR-01, EXT-PPL-PSC-01, EXT-PPL-VENDOR-01
- **Acceptance criteria:**
  1. Given platform `12.3.0`, an AE pay group, and a version declaring `>=12.0.0 <13.0.0`, when
     assessed, then the result is Compatible with resolved platform `12.3.0`.
  2. Given platform `12.3.0` and a version declaring `>=13.0.0 <14.0.0`, when assessed, then the
     result is Incompatible with PPL-E-009.
  3. Given an optional script-runtime dependency that is absent, when assessed, then the result is
     Conditional, the affected calculation capability is marked degraded, and activation is permitted
     only if the capability declares a fallback.

#### PPL-FR-011 — Resolve dependency closure and activation order

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Localization Vendor
- **Statement:** The module shall resolve the complete dependency closure for a proposed plugin set,
  select the highest available version that satisfies every range, order the plugins so that a
  dependency activates before its dependent, and reject a missing required dependency, an unsatisfied
  range, a cycle, or a depth beyond the configured maximum.
- **Preconditions:** All candidate versions have Valid manifests and current certifications.
- **Trigger:** Installation, activation, upgrade, or plugin-set assessment.
- **Inputs:** Proposed plugin versions, registered version catalog, dependency declarations,
  platform version, country.
- **Outcome:** An ordered resolved dependency set stored on the compatibility assessment; no partial
  set is activated.
- **Rules:** PPL-BR-010, PPL-BR-011; PPL-ALG-002
- **Interfaces:** EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given `ae.payroll.core 4.1.0` depending on `ae.wps.file ^2.1.0`, and available `ae.wps.file`
     versions 2.0.5, 2.1.2, 2.2.0, and 3.0.0, when resolved, then 2.2.0 is selected and activation
     order is `ae.bank.contracts`, `ae.wps.file`, `ae.payroll.core`.
  2. Given a required dependency on a plugin version that is not registered, when resolved, then the
     module rejects the set with PPL-E-006.
  3. Given `A` requires `B` and `B` requires `A`, when resolved, then the module rejects the set with
     PPL-E-005 and identifies both plugins.

#### PPL-FR-012 — Detect conflicts and assess a plugin set

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Security and Compliance Reviewer
- **Statement:** The module shall detect declared plugin conflicts, two active or proposed plugins
  binding the same exclusive binding key in the same scope, duplicate capability codes within a
  version, and incompatible resolved versions of a shared dependency, and shall assess the whole
  plugin set rather than each plugin in isolation.
- **Preconditions:** The candidate set and its resolved dependency closure are known.
- **Trigger:** Installation, activation, upgrade, or periodic plugin-set reconciliation.
- **Inputs:** Capability binding keys, conflict declarations, resolved dependency versions, scope.
- **Outcome:** A set-level assessment with conflicts listed by binding key and plugin pair; any
  blocking conflict prevents activation of the whole set.
- **Rules:** PPL-BR-012; PPL-ALG-002
- **Acceptance criteria:**
  1. Given two plugins both binding `PAYMENT_FILE:AE_WPS_BANK_FILE` for legal entity `LE-100`, when
     assessed, then the set is Incompatible with PPL-E-008 and neither plugin is activated.
  2. Given two plugins that both declare a non-exclusive `VALIDATION` capability, when assessed, then
     the set is Compatible and both validations are active without conflict.
  3. Given `ae.wps.file 2.2.0` declaring a conflict with `ae.legacy.wps <3.0.0` and no such plugin in
     the set, when assessed, then the conflict is recorded as dormant and does not block.

### 3.5 Certification and Sandbox

#### PPL-FR-013 — Run functional certification tests

- **Priority:** Must
- **Actors:** Certification Reviewer, Localization Vendor
- **Statement:** The module shall execute the current certification suite in a sandbox against every
  declared capability, with at least one positive and one negative test per capability, calculation
  fixtures compared within the configured money tolerance, and no production payroll or employee data,
  and shall record the run, findings, coverage, and evidence.
- **Preconditions:** Manifest is Valid; certification is In Progress; a sandbox fixture set is
  available; the vendor supplies test data and expected results.
- **Trigger:** Certification start, remediation retest, or recertification.
- **Inputs:** Test suite version, fixture set, declared capabilities, expected amounts and outcomes.
- **Outcome:** A `PluginTestRun` with total, passed, failed, critical failures, capability coverage,
  findings, and evidence; an incomplete run cannot support a decision.
- **Rules:** PPL-BR-013, PPL-BR-014; PPL-CALC-001, PPL-CALC-002
- **Acceptance criteria:**
  1. Given 120 mandatory tests, 118 pass, 2 non-critical configuration tests fail, and all 8 declared
     capabilities are covered, when the run completes, then the run records 118 passed, 2 failed,
     0 critical, result Conditional, coverage 100.00 percent, and the two findings.
  2. Given a test that uses a production employee identifier, when the run is attempted, then the
     module rejects the run with PPL-E-027 and records no result.
  3. Given a declared capability with only a positive test, when coverage is calculated, then the
     capability is not covered and the certification cannot pass.

#### PPL-FR-014 — Validate statutory reports and payment files against fixtures

- **Priority:** Must
- **Actors:** Certification Reviewer, Payroll Manager, Localization Vendor
- **Statement:** The module shall test every statutory-report and payment-file capability against
  jurisdiction-specific fixtures for required content, control totals, employee and line counts, and
  at least one rejection scenario, and shall classify every such test as critical.
- **Preconditions:** Functional certification has started; a jurisdiction fixture set and the
  applicable file or report contract are available.
- **Trigger:** Certification of a version declaring `STATUTORY_REPORT` or `PAYMENT_FILE`.
- **Inputs:** Jurisdiction fixtures, expected report or file content, control totals, bank or authority
  contract version, rejection fixtures.
- **Outcome:** Critical test results recorded on the `PluginTestRun`; any failure prevents a Pass or
  ConditionalPass certification.
- **Rules:** PPL-BR-015; PPL-CALC-002
- **Interfaces:** EXT-PPL-CSB-01, EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given a WPS payment-file fixture with 250 employees, gross 1,250,000.00 AED and net 1,175,000.00
     AED, when the produced file reconciles exactly, then the test passes and the control totals are
     recorded.
  2. Given a fixture where the produced file total is 1,175,000.01 AED but the expected net is
     1,175,000.00 AED and the tolerance is 0.01 AED, when compared, then the difference of 0.01 is
     within tolerance and the test passes; a difference of 0.02 fails.
  3. Given a mandatory field `establishment_id` omitted from the report, when tested, then the test
     fails as critical with PPL-E-012 and the certification cannot pass.

#### PPL-FR-015 — Complete security and data-access review

- **Priority:** Must
- **Actors:** Security and Compliance Reviewer, Certification Reviewer
- **Statement:** The module shall require an independent review of the declared read and write scopes,
  core-payroll-write prohibition, posting prohibition, approval and period-control prohibition, secret
  handling, least-privilege justification, vendor attestation, and audit coverage before a Pass or
  ConditionalPass decision can be made.
- **Preconditions:** Functional and statutory tests have produced evidence; the manifest and data-access
  declarations are complete.
- **Trigger:** Certification decision preparation.
- **Inputs:** Manifest data-access matrix, capability declarations, vendor attestation, test findings,
  exception requests.
- **Outcome:** A security-review result recorded on the certification; any core write, posting,
  approval bypass, undeclared access, or secret finding is critical and prevents certification.
- **Rules:** PPL-BR-016, PPL-BR-006, PPL-BR-007
- **Acceptance criteria:**
  1. Given a plugin that reads `PAYROLL_RESULT` and `PAY_GROUP` and writes only
     `PLUGIN_CALCULATION_OUTPUT`, when reviewed, then the access is approved as least-privilege and the
     review is recorded.
  2. Given a capability that can change a payroll approval status, when reviewed, then the review
     fails as critical with PPL-E-010 and the certification cannot pass.
  3. Given a vendor attestation that expired before the test run, when reviewed, then the review fails
     with PPL-E-025.

#### PPL-FR-016 — Decide certification outcome, validity, and recertification

- **Priority:** Must
- **Actors:** Certification Reviewer
- **Statement:** The module shall apply the certification decision rules to the test runs and security
  review, issue Pass, ConditionalPass, or Fail, set the validity period and conditions, schedule
  recertification, and expire or revoke a certification when its validity ends or its basis is
  invalidated.
- **Preconditions:** Functional tests, statutory tests, and security review are complete.
- **Trigger:** Certification decision; validity expiry; security or regulatory revocation.
- **Inputs:** Test totals, critical failures, coverage, weighted score, conditions, decision authority.
- **Outcome:** A `PluginCertification` with decision, validity dates, conditions, and recertification
  due date; the version becomes Certified or remains unapproved.
- **Rules:** PPL-BR-017, PPL-BR-018; PPL-CALC-001; PPL-ALG-006
- **Acceptance criteria:**
  1. Given 118 of 120 tests passed, 0 critical failures, coverage 100.00 percent, and 2 non-critical
     failures, when decided, then the outcome is ConditionalPass valid for six months with a
     remediation plan due within 30 days.
  2. Given 119 of 120 tests passed but one critical statutory test failed, when decided, then the
     outcome is Fail and the version cannot be approved.
  3. Given a certification that expired on 2026-11-30, when a new activation is requested on
     2026-12-07, then the module rejects it with PPL-E-013.

### 3.6 Production Approval and Licence Entitlement

#### PPL-FR-017 — Approve a plugin version for production

- **Priority:** Must
- **Actors:** Payroll Platform Owner, Security and Compliance Reviewer
- **Statement:** The module shall approve a certified plugin version for production only when the
  Payroll Platform Owner and the Security and Compliance Reviewer both approve, the vendor is Approved,
  the certification is valid, and neither approver is the vendor, a vendor agent, the certifier, or the
  person who will install the version.
- **Preconditions:** Version is Certified; vendor is Approved; certification valid; SoD check passed.
- **Trigger:** Production release request.
- **Inputs:** Approval decisions, roles, certification evidence, and conditions.
- **Outcome:** Version status `Approved`; plugin may become Approved; approval evidence stored.
- **Rules:** PPL-BR-019, PPL-BR-055
- **Acceptance criteria:**
  1. Given a Certified version and two independent approvals, when approved, then the version becomes
     Approved and `evt.ppl.plugin.approved` is published.
  2. Given the vendor's own employee as the only approver, when approval is attempted, then the module
     rejects it with PPL-E-014.
  3. Given the Certification Reviewer who signed the certification as the sole production approver,
     when approval is attempted, then the module rejects it with PPL-E-014.

#### PPL-FR-018 — Approve an installation for a scope

- **Priority:** Must
- **Actors:** Payroll Manager, Security and Compliance Reviewer, Payroll Platform Administrator
- **Statement:** The module shall require the Payroll Manager who owns the legal entity or pay group to
  approve an installation for that scope, require the Security and Compliance Reviewer for a new
  country, a major version, or a new restricted data read, and reject approval by the implementation
  consultant, installer, or an actor outside the scope. For a global scope, the Payroll Platform Owner
  is the scope approver; for a country scope, each affected legal entity's Payroll Manager approves, or
  a Payroll Manager designated as country lead records delegated approval from each.
- **Preconditions:** Version Approved; compatibility assessment Compatible or Conditional; licence
  Active; scope known.
- **Trigger:** Installation request.
- **Inputs:** Scope, compatibility assessment, licence, certification, risk classification, approval
  decisions.
- **Outcome:** An approval reference on the installation; installation may proceed.
- **Rules:** PPL-BR-020, PPL-BR-055
- **Acceptance criteria:**
  1. Given an Approved version and a compatible assessment for `LE-100`, when the Payroll Manager for
     `LE-100` approves, then the installation is authorized.
  2. Given a Payroll Manager for `LE-200` approving an installation for `LE-100`, when approval is
     attempted, then the module rejects it with PPL-E-014.
  3. Given the implementation consultant who prepared the installation as the approver, when approval
     is attempted, then the module rejects it with PPL-E-014.

#### PPL-FR-019 — Verify licence entitlement before installation

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Payroll Platform Owner
- **Statement:** The module shall verify before installation that an Active licence exists for the
  plugin, that the scope's country is entitled, that the number of non-uninstalled installations does
  not exceed the entitled scope count, and that the licence's support level is not `NONE`, and shall
  block installation or require a recorded executive exception when it does not.
- **Preconditions:** Version Approved; scope known.
- **Trigger:** Installation request or periodic licence reconciliation.
- **Inputs:** Licence, existing installations, scope country, support level.
- **Outcome:** Licence verification result; installation blocked with PPL-E-023 when not entitled.
- **Rules:** PPL-BR-021; PPL-CALC-007
- **Acceptance criteria:**
  1. Given a licence for 12 scopes, 11 existing installations, and a new scope in an entitled country,
     when verified, then the installation is permitted and the used count becomes 12.
  2. Given 12 existing installations and an entitled count of 12, when a 13th installation is
     requested, then the module rejects it with PPL-E-023.
  3. Given a licence that expired on 2026-11-30, when installation is requested on 2026-12-07, then
     the module rejects it with PPL-E-023.

### 3.7 Installation and Scoped Activation

#### PPL-FR-020 — Install a plugin version for a scope

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Payroll Manager
- **Statement:** The module shall create an installation only when the version is Approved, the
  certification is valid, the compatibility assessment is Compatible or an approved Conditional, the
  licence is Active and sufficient, the package feed status is `PUBLISHED`, and scope approval is
  recorded, and shall create no active capability until a separate activation is effective.
- **Preconditions:** Version Approved; scope approval recorded; compatibility assessment valid;
  licence verified.
- **Trigger:** Approved installation request.
- **Inputs:** Plugin, version, scope, approval reference, certification, licence, assessment.
- **Outcome:** A `PluginInstallation` in status `Installed` with health `Unknown`; no extension-point
  binding is active.
- **Rules:** PPL-BR-022
- **Interfaces:** EXT-PPL-PYR-01, EXT-PPL-VENDOR-01
- **Acceptance criteria:**
  1. Given an Approved version, valid certification, Compatible assessment, and sufficient licence,
     when installed for `LE-100`, then the installation exists in status Installed and payroll is
     unchanged.
  2. Given a package that the vendor feed marks `WITHDRAWN`, when installation is requested, then the
     module rejects it with PPL-E-025.
  3. Given an existing installation for the same plugin and scope on version `4.1.0`, when installation
     of `4.2.0` is requested, then the module rejects the request with PPL-E-019 and directs the actor
     to the upgrade process; it does not create a second installation.

#### PPL-FR-021 — Activate a version with effective scope

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Payroll Manager
- **Statement:** The module shall activate an installed version for a global, country, legal-entity, or
  pay-group scope from an effective date that is the first day of a payroll period, unless an approved
  CFG-005 exception is recorded, shall register the declared extension-point bindings with the payroll
  platform, and shall refuse activation when an exclusive binding is already active in an overlapping
  scope, the period is closed, or payroll is in a change freeze.
- **Preconditions:** Installation exists; scope approval recorded; certification valid on the effective
  date; compatibility assessment valid; no freeze.
- **Trigger:** Activation request or scheduled effective date.
- **Inputs:** Installation, scope, effective date, binding keys, approval, PYR binding response.
- **Outcome:** A `PluginActivation` in status `Scheduled` or `Active`; installation status `Activated`;
  PYR binding reference stored.
- **Rules:** PPL-BR-023, PPL-BR-024, PPL-BR-025; PPL-ALG-003
- **Interfaces:** EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given an installation for country `AE` and a 2026-01-01 effective date, when activated, then the
     binding is registered and the installation is Activated for all AE pay groups from that date.
  2. Given an existing active activation for `PAYMENT_FILE:AE_WPS_BANK_FILE` at legal entity `LE-100`,
     when a second activation for the same binding key and overlapping period is requested, then the
     module rejects it with PPL-E-015.
  3. Given an effective date of 2026-01-15 for a monthly pay group, when activation is requested, then
     the module rejects it with PPL-E-016 because the date is not a payroll period start.

#### PPL-FR-022 — Enforce runtime capability and data isolation

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Support Engineer, Security and Compliance Reviewer
- **Statement:** The module shall bind only the capabilities and data-access scopes that were declared,
  certified, and activated, shall receive execution evidence from the payroll platform, and shall raise
  a control-breach incident when a plugin performs an operation outside its declared capability or data
  scope.
- **Preconditions:** Activation is Active.
- **Trigger:** Payroll execution, plugin operation, or health assessment.
- **Inputs:** Declared capability set, data-access matrix, execution evidence, PYR rejection notices.
- **Outcome:** Allowed operations proceed; undeclared operations are rejected by the payroll platform,
  recorded, and assessed; the installation health may become Degraded or Critical.
- **Rules:** PPL-BR-006, PPL-BR-026, PPL-BR-027
- **Interfaces:** EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given a certified `VALIDATION` capability that reads `PAYROLL_RESULT` and writes
     `PLUGIN_AUDIT`, when it executes within those scopes, then the execution is allowed and counted.
  2. Given an activated plugin that attempts to read `EMPLOYEE_PAY_DATA` without declaring it, when the
     operation occurs, then the payroll platform rejects it with PPL-E-027 and PPL records an incident.
  3. Given a plugin operation that is rejected twice in one health period, when health is assessed,
     then the installation is at least Degraded and the vendor is notified.

#### PPL-FR-023 — Prevent control bypass and core payroll writes

- **Priority:** Must
- **Actors:** Security and Compliance Reviewer, Payroll Manager, Internal Auditor
- **Statement:** The module shall prevent any plugin from approving or rejecting payroll, changing an
  approval or approval evidence, suppressing a validation or control error, overriding a period lock,
  creating or reversing a journal, editing an audit entry, or writing a core payroll object, and shall
  treat any attempt as a control-breach incident requiring review and possible suspension.
- **Preconditions:** Any plugin is installed or active.
- **Trigger:** Capability declaration, certification review, runtime operation, or audit review.
- **Inputs:** Capability type, data-access declaration, runtime evidence, audit evidence.
- **Outcome:** Prohibited declarations are rejected at manifest validation; prohibited runtime
  operations are rejected and recorded; the installation is reviewed for suspension.
- **Rules:** PPL-BR-007, PPL-BR-027, PPL-BR-046
- **Acceptance criteria:**
  1. Given a plugin that declares a capability to set a payroll run to Approved, when declared, then
     the module rejects it with PPL-E-010 and the version cannot be certified.
  2. Given an active plugin that attempts to create a journal entry through the payroll platform, when
     the attempt occurs, then it is rejected with PPL-E-027, no journal exists, and a Critical incident
     is raised.
  3. Given an active plugin that attempts to write `PAY_ELEMENT_MASTER`, when the attempt occurs, then
     it is rejected with PPL-E-010, the write does not occur, and the suspension review is opened
     within one business day.

#### PPL-FR-024 — Manage scheduled activation, expiry, and version pinning

- **Priority:** Should
- **Actors:** Payroll Platform Administrator, Payroll Manager
- **Statement:** The module shall schedule an activation up to the configured horizon, end an activation
  automatically on its effective-to date, and permit a lower version to be pinned at a more specific
  scope than the version active at a broader scope only with Payroll Manager approval, a supported
  version, and a dated upgrade plan.
- **Preconditions:** Installation exists; approval recorded; pin target is certified and supported.
- **Trigger:** Future-dated activation, expiry date reached, or scope-specific compatibility need.
- **Inputs:** Effective-from and effective-to dates, scope, version, pin justification, upgrade plan.
- **Outcome:** Scheduled activation, ended activation, or approved version pin recorded; pin is visible
  in the version-drift report.
- **Rules:** PPL-BR-025, PPL-BR-028; PPL-ALG-003
- **Interface:** EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given a request on 2026-12-07 for activation on 2027-02-01 and a horizon of 90 days, when
     scheduled, then the activation is Scheduled and becomes Active on 2027-02-01.
  2. Given country `AE` active on 2.3.0 and pay group `PG-100-SALES` approved to pin 2.2.0 until
     2026-09-30 with an upgrade plan, when resolved for 2026-08-15, then the pay group runs 2.2.0 and
     every other AE pay group runs 2.3.0.
  3. Given a pin request without a dated upgrade plan, when submitted, then the module rejects it with
     PPL-E-019.

### 3.8 Plugin Configuration

#### PPL-FR-025 — Configure plugin parameters with effective dates

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Payroll Manager, Implementation Consultant
- **Statement:** The module shall create a plugin configuration only from parameters declared in the
  certified manifest, with typed values inside the declared allowed range, effective dates inside the
  activation period, secret references instead of secret values, and an approval by the Payroll Manager
  before the configuration becomes Active.
- **Preconditions:** Installation exists; activation exists or is scheduled; configuration schema is
  certified.
- **Trigger:** Initial configuration or parameter change.
- **Inputs:** Parameter values, effective dates, secret references, approval.
- **Outcome:** A `PluginConfiguration` moving Draft → Validated → Approved → Active; the prior active
  configuration becomes Superseded.
- **Rules:** PPL-BR-029, PPL-BR-008
- **Acceptance criteria:**
  1. Given a certified schema and valid values for a new active configuration effective 2026-12-01,
     when approved, then the configuration becomes Active and the prior configuration is Superseded.
  2. Given a required parameter `wps.establishment_id` with no value, when validation is requested,
     then the module rejects it with PPL-E-018.
  3. Given `wps.rounding_mode = BANKERS` when the schema allows only `HALF_UP` and `DOWN`, when
     validation is requested, then the module rejects it with PPL-E-018.

#### PPL-FR-026 — Validate configuration and detect drift

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Internal Auditor
- **Statement:** The module shall validate configuration references such as pay-element codes,
  dimensions, payment-file formats, and country codes against the declared scope and available external
  views, and shall compare the effective configuration with the latest approved configuration, report
  any drift, and block activation of a drifted configuration until it is approved.
- **Preconditions:** Configuration exists; scope and version are known.
- **Trigger:** Configuration validation, activation, or periodic reconciliation.
- **Inputs:** Configuration values, schema, scope, pay-element and dimension views, approved baseline.
- **Outcome:** Validation result and drift findings; drifted configuration cannot become Active.
- **Rules:** PPL-BR-030
- **Interfaces:** EXT-PPL-PYR-01, EXT-PPL-GNL-01, EXT-PPL-CSB-01
- **Acceptance criteria:**
  1. Given all referenced pay elements and the collection account exist in scope, when validated, then
     the configuration passes and records no drift.
  2. Given a parameter changed directly outside the approval process, when drift is assessed, then the
     module reports a drift finding and blocks activation until the change is approved.
  3. Given a payment-file format that CSB marks Retired, when validated, then the module rejects the
     configuration with PPL-E-018.

#### PPL-FR-027 — Export and import configuration between scopes

- **Priority:** Should
- **Actors:** Payroll Platform Administrator, Implementation Consultant
- **Statement:** The module shall export an approved configuration as a versioned, checksummed package
  with its schema version, plugin version, scope, effective dates, approval evidence, and secret
  references, and shall import it into another scope only after revalidating the target scope, version,
  dependencies, and values and obtaining the target Payroll Manager's approval.
- **Preconditions:** Source configuration is Approved or Active; target installation exists.
- **Trigger:** Rollout of a proven configuration to another legal entity or pay group.
- **Inputs:** Source configuration, target scope, version mapping, approval.
- **Outcome:** An export package and, after validation and approval, a new target configuration; secret
  values are never exported.
- **Rules:** PPL-BR-031, PPL-BR-008
- **Acceptance criteria:**
  1. Given an Active configuration for `LE-100` and a compatible installation for `LE-200`, when
     exported and imported with target approval, then a Draft target configuration exists with the same
     parameter values and a new checksum.
  2. Given a target installation on a different major plugin version with an incompatible schema, when
     import is attempted, then the module rejects it with PPL-E-018.
  3. Given an export package whose checksum does not match its content, when import is attempted, then
     the module rejects it with PPL-E-025.

### 3.9 Upgrade, Rollback, and Data Migration

#### PPL-FR-028 — Assess upgrade impact

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Implementation Consultant, Payroll Manager
- **Statement:** The module shall assess an upgrade's breaking changes, data-migration requirement and
  reversibility, new required dependencies, open payroll runs, dependent plugins, configuration changes,
  open obligations, and certification status, calculate the risk score and band, and route approval to
  the authority required for that band.
- **Preconditions:** Target version Approved; current installation exists; compatibility can be assessed.
- **Trigger:** Upgrade request.
- **Inputs:** From and to versions, manifests, dependency closure, payroll run states, dependent plugin
  list, configuration differences, certification status.
- **Outcome:** A `PluginUpgrade` in status `Assessed` with impact assessment, risk score, risk band, and
  approval route; an incompatible or lower-precedence target is rejected.
- **Rules:** PPL-BR-032, PPL-BR-033; PPL-CALC-003; PPL-ALG-004
- **Interfaces:** EXT-PPL-PYR-01, EXT-PPL-HRS-01
- **Acceptance criteria:**
  1. Given an upgrade from 4.1.0 to 4.2.0 with no breaking change, a reversible migration, one new
     dependency, no open run, one dependent plugin, and two configuration changes, when assessed, then
     the risk score is 27.00 and the band is Medium.
  2. Given a major upgrade with breaking changes, an irreversible migration, two new required
     dependencies, an open calculated run, a Conditional certification, three dependent plugins, five
     configuration changes, and an open obligation, when assessed, then the score is capped at 100.00
     and the band is Critical; the request cannot be approved by the Payroll Manager alone.
  3. Given a target version lower than the installed version, when assessed, then the module rejects it
     with PPL-E-019 and directs the actor to rollback.

#### PPL-FR-029 — Execute upgrade with snapshot and verification

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Payroll Manager
- **Statement:** The module shall execute an approved upgrade only inside its approved window and
  outside a payroll freeze, record a pre-upgrade snapshot, register the new version's bindings, verify
  the upgrade over the configured number of consecutive payroll runs or 14 calendar days after the
  first committed post-upgrade run, whichever comes first, and complete or fail the upgrade on the
  evidence.
- **Preconditions:** Upgrade is Approved; window is open; no payroll run is in a freeze state; snapshot
  can be recorded.
- **Trigger:** Approved upgrade window.
- **Inputs:** Upgrade record, snapshot, new bindings, payroll run results, error evidence.
- **Outcome:** Upgrade `Completed` with verification evidence, or `Failed` with rollback decision;
  the target version's certification is recorded on the installation, and the installation returns to
  Activated only after verification passes.
- **Rules:** PPL-BR-034, PPL-BR-025
- **Interfaces:** EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given the first post-upgrade run commits and 14 calendar days pass without a critical plugin
     error, when verification is assessed, then the upgrade is Completed and the installation returns
     to Activated.
  2. Given a payroll run is Calculated and awaiting approval when the upgrade window opens, when
     execution is attempted, then the module rejects it with PPL-E-016.
  3. Given the first post-upgrade run produces a critical statutory-report error, when verification is
     assessed, then the upgrade is Failed and a rollback request is required.

#### PPL-FR-030 — Roll back an upgrade

- **Priority:** Must
- **Actors:** Payroll Manager, Payroll Platform Administrator, Security and Compliance Reviewer
- **Statement:** The module shall roll back an upgrade only when the rollback window is open, the prior
  version was previously certified and is still supported, the data disposition is safe, no payroll run
  has been committed after the upgrade unless it has been reversed through Payroll, and no statutory
  filing has occurred since the upgrade, and shall restore the prior version's binding with a recorded
  approval and post-rollback verification.
- **Preconditions:** Upgrade Completed or Failed; rollback requested; prior version known.
- **Trigger:** Defect, security, compatibility, data-integrity, or regulatory reason after upgrade.
- **Inputs:** Upgrade record, rollback reason, window, data disposition, committed run and filing
  evidence, approval.
- **Outcome:** A `PluginRollback` in status `Completed` with the prior version active, or
  `SafetyCheckFailed`/`Rejected` with reasons; payroll results are never edited.
- **Rules:** PPL-BR-035, PPL-BR-036; PPL-ALG-005
- **Interfaces:** EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given an upgrade executed on 2026-04-28, a rollback requested on 2026-05-05, no committed run, and
     reversible data, when approved and executed, then 4.1.0 is active again and verification passes.
  2. Given a rollback requested on 2026-05-18 after two committed runs and a statutory filing, when the
     safety check runs, then the rollback is blocked with PPL-E-020 and a forward-fix plan is required.
  3. Given a rollback window of 14 days and a request on the 15th day, when requested, then the module
     rejects it with PPL-E-020.

#### PPL-FR-031 — Handle data migration and forward-only changes

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Implementation Consultant, Payroll Manager
- **Statement:** The module shall execute only the data migration declared in the target manifest,
  validate migrated record counts and control totals against the pre-upgrade snapshot, and require an
  approved forward-fix plan, with statutory and data-owner sign-off, whenever a migration is
  irreversible or a rollback would lose plugin data.
- **Preconditions:** Upgrade is Approved; migration declaration is Valid; snapshot exists.
- **Trigger:** Upgrade execution with `data_migration_required = true`.
- **Inputs:** Migration declaration, pre-upgrade counts and totals, post-migration counts and totals,
  forward-fix plan.
- **Outcome:** Migration result with reconciliation evidence; an unexplained count or total difference
  fails the upgrade; irreversible migration is recorded as forward-only.
- **Rules:** PPL-BR-037, PPL-BR-038
- **Acceptance criteria:**
  1. Given 4,800 plugin calculation records before migration and 4,800 after, when reconciled, then the
     migration passes and the count is recorded.
  2. Given 4,800 records before and 4,797 after with no approved deletion, when reconciled, then the
     migration fails with PPL-E-032 and the upgrade is Failed.
  3. Given an irreversible migration, when the upgrade is approved, then the rollback position is
     recorded as forward-fix only and the Payroll Manager and data owner must approve that limitation.

### 3.10 Suspension, Uninstall, and Retention

#### PPL-FR-032 — Suspend a plugin activation

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Security and Compliance Reviewer, Payroll Manager
- **Statement:** The module shall suspend a plugin for a scope immediately or from a stated effective
  time, record the reason, severity, and every open statutory-report, payment-file, export, and
  reconciliation obligation, revoke the active binding, and block new payroll calculations for the
  scope until the suspension is lifted.
- **Preconditions:** Installation exists; a suspension reason is recorded.
- **Trigger:** Security advisory, health threshold, certification expiry, vendor suspension, regulatory
  direction, or Payroll Manager request.
- **Inputs:** Installation, scope, reason, severity, effective time, open obligations, approver or
  emergency justification.
- **Outcome:** A `PluginSuspension` in status `Active`; installation status `Suspended`; no active
  capability; payroll calculations blocked for the scope.
- **Rules:** PPL-BR-039, PPL-BR-040, PPL-BR-046
- **Interfaces:** EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given an active installation for `PG-100-SALES`, when suspended for a critical security advisory,
     then the activation is revoked, the next payroll calculation for that pay group is blocked with
     PPL-E-024, and the open obligations are listed.
  2. Given an emergency suspension by the Security and Compliance Reviewer without prior approval, when
     the suspension is recorded, then the Payroll Platform Owner must ratify it within 24 hours or the
     suspension is escalated.
  3. Given a suspension lifted after remediation evidence and approval, when lifted, then a new
     activation is effective and the next calculation is permitted.

#### PPL-FR-033 — Uninstall a plugin with dependency and obligation checks

- **Priority:** Must
- **Actors:** Payroll Manager, Payroll Platform Administrator, Payroll Platform Owner, Payroll Data Owner
- **Statement:** The module shall uninstall a plugin only when no payroll run is in progress for the
  scope, no statutory report, payment file, reconciliation, or data-export obligation remains open, no
  other active plugin requires it, the data disposition and export are complete, and the removal is
  approved, and shall release the licence scope while retaining plugin data for its retention period.
- **Preconditions:** Installation exists; no payroll run in progress in the scope; removal requested.
- **Trigger:** End of life, replacement, vendor exit, security, cost, or no-longer-required decision.
- **Inputs:** Installation, obligations, dependent plugins, data disposition, export, approval.
- **Outcome:** A `PluginRemoval` in status `Executed`; installation `Uninstalled`; bindings removed;
  licence scope released; retention date set.
- **Rules:** PPL-BR-041, PPL-BR-042
- **Interfaces:** EXT-PPL-PYR-01, EXT-PPL-HRS-01
- **Acceptance criteria:**
  1. Given no open obligation, no dependent plugin, and a completed export, when uninstall is approved
     and executed, then the installation is Uninstalled, the binding is gone, and the licence scope is
     released.
  2. Given an open WPS report for a closed period, when uninstall is requested, then the module blocks
     it with PPL-E-022 and names the obligation and owner.
  3. Given another active plugin depends on this plugin, when uninstall is requested, then the module
     blocks it with PPL-E-022 and proposes the dependent-first removal order.

#### PPL-FR-034 — Retain, export, and dispose of plugin data

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Payroll Manager, Payroll Data Owner, Internal Auditor
- **Statement:** The module shall determine the retention date from the manifest retention class, the
  jurisdiction retention policy, and any legal hold; shall require an export before deletion when the
  manifest or policy requires one; and shall delete plugin data only after the later of the retention
  date and the legal-hold release, with deletion evidence.
- **Preconditions:** Installation is Uninstalled or a superseded plugin data set exists.
- **Trigger:** Retention review, legal hold, disposal request, or successor transfer.
- **Inputs:** Retention class, jurisdiction policy, last business date, legal hold, export evidence.
- **Outcome:** Retention date, export reference, disposition action, and deletion evidence where
  applicable; no deletion before the retention date.
- **Rules:** PPL-BR-043, PPL-BR-044; PPL-CALC-006; PPL-ALG-008
- **Acceptance criteria:**
  1. Given a last payroll date of 2026-06-30, an 84-month retention period, and no legal hold, when the
     retention date is calculated, then it is 2033-06-30.
  2. Given the same data under a legal hold until 2034-01-15, when the retention date is calculated,
     then it is 2034-01-15 and no deletion is permitted before that date.
  3. Given a deletion request before the retention date, when attempted, then the module rejects it
     with PPL-E-022 and records the request.

### 3.11 Monitoring, Advisories, and End-of-Life

#### PPL-FR-035 — Monitor plugin execution health

- **Priority:** Must
- **Actors:** Support Engineer, Payroll Platform Administrator, Payroll Manager
- **Statement:** The module shall assess each active installation's execution health per payroll period
  using execution count, error count, critical error count, and error rate against the configured
  threshold, and shall notify the owner, recommend suspension after consecutive breaches, and suspend
  automatically when a critical error or control breach occurs.
- **Preconditions:** Installation is active; execution evidence is available from the payroll platform.
- **Trigger:** End of payroll period, critical error, or control-breach incident.
- **Inputs:** Execution results, error classifications, threshold, minimum executions, consecutive
  breach count.
- **Outcome:** A `PluginHealthAssessment` with status Healthy, Degraded, Critical, or InsufficientData;
  the installation health status is updated; a notification and action requirement are recorded.
- **Rules:** PPL-BR-045, PPL-BR-046; PPL-CALC-004; PPL-ALG-007
- **Interfaces:** EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given 4,800 executions and 12 errors in a period with a 2.00 percent threshold, when assessed,
     then the error rate is 0.25 percent and the status is Healthy.
  2. Given 3,200 executions and 96 errors, when assessed, then the error rate is 3.00 percent and the
     status is Degraded.
  3. Given three consecutive Degraded assessments, when the third is recorded, then a suspension
     recommendation is raised to the Payroll Manager.

#### PPL-FR-036 — Publish and manage security advisories

- **Priority:** Must
- **Actors:** Security and Compliance Reviewer, Support Engineer, Localization Vendor
- **Statement:** The module shall record a security, defect, regulatory, licence, or end-of-life
  advisory with its affected version range, severity, source, required action, and remediation
  deadline, calculate the number and percentage of affected active installations, track acknowledgement
  against the severity response target, and suspend affected installations automatically when the
  configured severity requires it.
- **Preconditions:** Plugin and versions exist.
- **Trigger:** Vendor notice, internal security finding, auditor finding, regulator direction, or
  customer report.
- **Inputs:** Advisory type, severity, affected range, source, required action, deadline.
- **Outcome:** A `PluginAdvisory` with exposure count and percentage, acknowledgement status, and any
  automatic suspensions; closure requires remediation evidence.
- **Rules:** PPL-BR-047, PPL-BR-048; PPL-CALC-008
- **Acceptance criteria:**
  1. Given 7 affected installations out of 40 active installations, when published, then the exposure
     count is 7 and the exposure percentage is 17.50 percent.
  2. Given a Critical advisory auto-suspend setting, when published, then every affected active
     installation is suspended within four hours and the Payroll Managers are notified.
  3. Given an advisory acknowledged after the severity response target, when reviewed, then the
     advisory is reported as a response breach and remains open.

#### PPL-FR-037 — Manage end-of-life and version drift

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Payroll Manager, Payroll Platform Owner
- **Statement:** The module shall track each plugin version's support end date, warn at the configured
  warning threshold, require a dated upgrade plan at the mandatory-upgrade threshold, block new
  activation at the activation-block threshold, identify installations running a version below the
  supported baseline, and retire a plugin only when no installation remains.
- **Preconditions:** Version support end date exists; installation and catalog data are available.
- **Trigger:** Daily end-of-life assessment, platform upgrade, or vendor notice.
- **Inputs:** Support end date, as-of date, installed version, supported baseline, upgrade plan.
- **Outcome:** End-of-life band, version-drift finding, block on new activation, and retirement
  evidence.
- **Rules:** PPL-BR-049, PPL-BR-050; PPL-CALC-005
- **Acceptance criteria:**
  1. Given a support end date of 2027-03-31 and an as-of date of 2026-12-07, when assessed, then 114
     days remain and the band is Plan.
  2. Given 25 days remain, when a new activation is requested, then the module rejects it with
     PPL-E-029 and names the end-of-life date.
  3. Given an installed version below the supported baseline with no upgrade plan, when the drift
     report runs, then the installation is High severity and a plan is required within 30 days.

#### PPL-FR-038 — Handle vendor suspension and exit

- **Priority:** Should
- **Actors:** Payroll Platform Owner, Security and Compliance Reviewer, Payroll Manager
- **Statement:** The module shall cascade a vendor suspension or block to every plugin owned by the
  vendor, prevent new version approval and new activation, flag existing installations, require a
  continuity plan covering support, data export, and successor or retirement, and record the plan's
  completion before the vendor is closed.
- **Preconditions:** Vendor status changed to Suspended or Blocked.
- **Trigger:** Vendor suspension, block, insolvency, or exit notice.
- **Inputs:** Vendor, affected plugins, installations, support obligations, data export, successor.
- **Outcome:** Vendor exposure report, blocked new activations, continuity plan with owners and dates,
  and evidence of completion or retirement.
- **Rules:** PPL-BR-051, PPL-BR-002
- **Acceptance criteria:**
  1. Given a vendor suspended on 2026-12-07 with three plugins and eight installations, when the
     cascade runs, then all eight installations are flagged, new activations are blocked with
     PPL-E-002, and a continuity plan is opened.
  2. Given a vendor with no successor and no support, when the continuity plan is approved, then every
     affected plugin is scheduled for export and uninstall before its support end date.
  3. Given a blocked vendor, when a new plugin registration is attempted under that vendor, then the
     module rejects it with PPL-E-002.

### 3.12 Reporting and Audit

#### PPL-FR-039 — Produce plugin governance reports and reconcile to payroll bindings

- **Priority:** Must
- **Actors:** Payroll Platform Administrator, Internal Auditor, Payroll Manager
- **Statement:** The module shall produce the reports in §8 on an as-of basis, reconcile active
  activations to the payroll platform's extension-point bindings, licence counts to installations,
  certifications to active versions, and effective configurations to approved configurations, and shall
  raise a reconciliation break for every orphan, missing, duplicate, or expired record.
- **Preconditions:** Registry, installation, activation, certification, licence, and configuration data
  exist; PYR binding data is available.
- **Trigger:** Scheduled report, period close, audit request, or reconciliation schedule.
- **Inputs:** As-of date, scope filter, registry and activation data, PYR bindings, licence, certification.
- **Outcome:** Reports and a reconciliation result; every break has an owner, severity, and resolution
  status.
- **Rules:** PPL-BR-052, PPL-BR-053
- **Interfaces:** EXT-PPL-PYR-01
- **Acceptance criteria:**
  1. Given an active activation in PPL with no corresponding PYR binding, when reconciled, then the
     report shows one orphan activation and a High-severity break.
  2. Given 13 non-uninstalled installations against a 12-scope licence, when reconciled, then the report
     shows one overage and the installation that caused it.
  3. Given a report run for 2026-12-07, when rerun for the same as-of date after no changes, then the
     totals and drill-down counts are identical.

#### PPL-FR-040 — Record and retain an immutable lifecycle audit trail

- **Priority:** Must
- **Actors:** Internal Auditor, Payroll Platform Administrator, Security and Compliance Reviewer
- **Statement:** The module shall record every registration, validation, certification, approval,
  installation, activation, suspension, upgrade, rollback, uninstall, configuration change, advisory,
  and retirement, with actor, role, timestamp, object, status change, reason, approval reference, and
  evidence, and shall make the trail append-only and readable by the Internal Auditor.
- **Preconditions:** A lifecycle action is attempted.
- **Trigger:** Any lifecycle action, successful or rejected.
- **Inputs:** Actor, role, action, object, statuses, reason, approval, evidence.
- **Outcome:** One or more `PluginAuditEntry` records with a correlation identifier; rejected actions
  are recorded with the rejection reason.
- **Rules:** PPL-BR-054, PPL-BR-053
- **Acceptance criteria:**
  1. Given a successful activation, when completed, then an audit entry records the actor, role,
     timestamp, from Installed to Activated, approval reference, and correlation identifier.
  2. Given an attempt to edit an existing audit entry, when attempted, then the module rejects it with
     PPL-E-003 and records the attempt; the original entry is unchanged.
  3. Given an action that requires approval but has no approval reference, when attempted, then the
     module blocks the action and records the rejection with PPL-E-014 or the applicable approval error.

### 3.13 Recertification and Periodic Assurance

#### PPL-FR-041 — Conduct periodic recertification and vendor attestation

- **Priority:** Must
- **Actors:** Certification Reviewer, Security and Compliance Reviewer, Localization Vendor
- **Statement:** The module shall open recertification before the certification expiry, require a new
  certification for a major version or any change to data-access scope, require a fresh vendor
  attestation at the configured interval, and require re-testing after a major payroll platform upgrade
  or a change to a certified interface contract.
- **Preconditions:** Version is Certified; platform version, data access, or attestation status changed,
  or expiry approaching.
- **Trigger:** Recertification due date, major platform upgrade, data-access change, attestation due
  date, or certification revocation.
- **Inputs:** Certification, platform version, manifest changes, vendor attestation, test suite version.
- **Outcome:** Recertification campaign, new certification record, vendor re-attestation, or expiry and
  suspension consequences.
- **Rules:** PPL-BR-018, PPL-BR-056
- **Acceptance criteria:**
  1. Given a certification expiring on 2027-06-30, when the recertification campaign opens 60 days
     before, then the version appears on the recertification worklist, the existing certification
     remains valid until expiry, and the new decision must be recorded before then.
  2. Given a data-access scope change from read-only to a new restricted read, when proposed, then the
     existing certification is invalidated for new activation and a new certification is required.
  3. Given a vendor attestation due on 2027-03-31 and not renewed by that date, when assessed, then the
     vendor is suspended and new activations are blocked with PPL-E-002.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are business policy. "Timing" states when the rule is enforced. Where a rule can fail for more
than one reason, the error column lists the applicable business errors.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PPL-BR-001 | A plugin code is unique for all time, owned by one vendor, and never reused after retirement. | All plugins | Registration | PPL-E-001 |
| PPL-BR-002 | A plugin can be approved for production, installed, or newly activated only when its vendor is Approved. A Provisional vendor may register plugins and submit versions but cannot reach production. | All vendors | Approval, installation, activation | PPL-E-002 |
| PPL-BR-003 | A released version, its package evidence, its checksum, and its manifest are immutable. A correction is a new version with a new identity. | All versions | Submission onward | PPL-E-003 |
| PPL-BR-004 | A capability uses only one of the seven extension-point types and may not declare journal posting, approval, period control, or a core payroll write. | All capabilities | Manifest validation | PPL-E-010 |
| PPL-BR-005 | A binding key has the form `TYPE:UPPER_SNAKE_CODE`; pay-element, statutory-report, and payment-file bindings are exclusive. | All capabilities | Manifest validation, activation | PPL-E-008 |
| PPL-BR-006 | Data access follows least privilege. A plugin may read only declared payroll data and may write only the five plugin-owned write scopes. | All capabilities | Manifest validation, certification, runtime | PPL-E-010 |
| PPL-BR-007 | No plugin or PPL operation writes a core payroll object, creates or reverses a journal, changes an approval, overrides a period lock, or edits audit evidence. | All plugins | All times | PPL-E-010 |
| PPL-BR-008 | A secret value never appears in a manifest, configuration, export, or report; only a reference to a secret held outside the plugin is permitted. | All manifests and configurations | Validation, configuration, export | PPL-E-011 |
| PPL-BR-009 | Compatibility requires the platform version to be inside the declared range, the country to be supported, interface-contract versions to match, and the declared script-runtime range to be satisfied. | All versions | Compatibility assessment | PPL-E-009 |
| PPL-BR-010 | A dependency closure is complete, acyclic, and no deeper than the configured maximum. A required dependency that is missing or unsatisfied blocks the set. | All plugin sets | Compatibility assessment | PPL-E-005, PPL-E-006 |
| PPL-BR-011 | Resolution selects the highest available version satisfying every constraint. A plugin set is activated in full or not at all. | All plugin sets | Compatibility assessment, activation | PPL-E-006 |
| PPL-BR-012 | An exclusive binding key has at most one active version per scope on a payroll date. A conflict blocks the whole plugin set. | All scopes | Activation, upgrade | PPL-E-008, PPL-E-015 |
| PPL-BR-013 | Certification covers every declared capability with at least one positive and one negative test; an uncovered capability cannot be certified. | All versions | Certification | PPL-E-012 |
| PPL-BR-014 | The sandbox uses synthetic or properly masked data only. Production payroll or employee data is never used. | All certification | Test execution | PPL-E-027 |
| PPL-BR-015 | Every statutory-report and payment-file test is critical and compares content, required fields, line and employee counts, and control totals. | Statutory and payment capabilities | Certification | PPL-E-012 |
| PPL-BR-016 | Certification requires an independent security and data-access review covering reads, writes, core-write prohibition, posting prohibition, approval prohibition, secret handling, and vendor attestation. | All versions | Certification | PPL-E-012 |
| PPL-BR-017 | Pass requires zero failed tests and zero critical failures with 100.00 percent coverage. ConditionalPass permits one to three non-critical failures, no critical failure, 100.00 percent coverage, and at least the configured minimum pass rate in CFG-008 (95 percent by default). Everything else is Fail. | All versions | Certification decision | PPL-E-012 |
| PPL-BR-018 | A Pass certification is valid for the configured period in CFG-007 (12 months by default) and a ConditionalPass for 6 months. A major version, a new data-access scope, a major platform upgrade, or a changed certified interface requires a new certification. An expired certification blocks new activation and gives existing installations a 30-day grace before suspension. Recertification opens 60 days before valid_to. | All versions | Certification, recertification | PPL-E-013 |
| PPL-BR-019 | Production approval requires the Payroll Platform Owner and the Security and Compliance Reviewer, a valid certification, an Approved vendor, and no segregation-of-duties breach. | All versions | Production approval | PPL-E-014 |
| PPL-BR-020 | Installation approval requires the Payroll Manager who owns the legal entity or pay group; a new country, major version, or new restricted read also requires the Security and Compliance Reviewer; the installer and implementation consultant cannot approve. | All installations | Installation approval | PPL-E-014 |
| PPL-BR-021 | Installation requires an Active licence that covers the country, the scope count, and the requested support level. | All installations | Installation | PPL-E-023 |
| PPL-BR-022 | Installation requires an Approved version, valid certification, Compatible or approved Conditional assessment, Active licence, `PUBLISHED` package status, and scope approval. | All installations | Installation | PPL-E-009, PPL-E-012, PPL-E-023, PPL-E-025 |
| PPL-BR-023 | An activation effective date is the first day of a payroll period for every pay group in scope, unless an approved CFG-005 exception is recorded, and is never inside a closed payroll period. | All activations | Activation | PPL-E-016 |
| PPL-BR-024 | For every exclusive binding key and scope, exactly one version is Active or Scheduled on a payroll date; the most specific scope wins and equal-specificity overlap is ambiguous. | All activations | Activation, resolution | PPL-E-015 |
| PPL-BR-025 | No activation, upgrade, rollback, or configuration change that affects a payroll calculation occurs during a payroll freeze. Emergency suspension is permitted and blocks calculation. | All scopes | Change execution | PPL-E-016 |
| PPL-BR-026 | A plugin executes only the capabilities and data scopes that are declared, certified, and active. | All active plugins | Runtime | PPL-E-027 |
| PPL-BR-027 | A control-bypass attempt is rejected, recorded as a Critical incident, and reviewed for suspension within one business day. | All active plugins | Runtime, review | PPL-E-027 |
| PPL-BR-028 | A version pin is permitted only for a certified, supported version at a more specific scope, with Payroll Manager approval and a dated upgrade plan. | All scopes | Activation | PPL-E-019 |
| PPL-BR-029 | Configuration uses only certified schema parameters, typed values inside the allowed range, effective dates inside the activation, and Payroll Manager approval before activation. | All installations | Configuration | PPL-E-018 |
| PPL-BR-030 | The effective configuration must equal the approved configuration. Drift blocks activation until the change is approved or reverted. | All installations | Configuration, reconciliation | PPL-E-018 |
| PPL-BR-031 | Configuration export and import preserve plugin version, schema version, checksum, effective dates, and approval evidence, and never carry secret values. | All configurations | Export, import | PPL-E-018, PPL-E-025 |
| PPL-BR-032 | An upgrade requires a completed impact assessment, a risk-band approval, a pre-upgrade snapshot, and a post-upgrade verification. | All upgrades | Upgrade | PPL-E-019 |
| PPL-BR-033 | An upgrade targets a higher-precedence version. A lower version is reached only through rollback. | All upgrades | Upgrade assessment | PPL-E-019 |
| PPL-BR-034 | Post-upgrade verification completes at the earlier of the configured number of consecutive payroll runs (three by default) or 14 calendar days after the first committed post-upgrade run, with at least one committed run; if no run occurs, verification remains open until the first run commits. | All upgrades | Upgrade verification | PPL-E-019 |
| PPL-BR-035 | A rollback is permitted only inside the configured window, to a previously certified and supported version, with safe data disposition, no unreversed committed run, and no statutory filing since the upgrade. Emergency approval does not bypass the safety check. | All rollbacks | Rollback | PPL-E-020 |
| PPL-BR-036 | A rollback never edits or deletes a payroll run, payslip, journal, payment instruction, or statutory filing. Payroll corrections remain Payroll's decision and process. | All rollbacks | Rollback | PPL-E-020, PPL-E-027 |
| PPL-BR-037 | Data migration is limited to the declared objects and is reconciled by record count and control total against the pre-upgrade snapshot. | All upgrades with migration | Upgrade execution | PPL-E-003, PPL-E-032 |
| PPL-BR-038 | An irreversible migration requires an approved forward-fix plan and sign-off by the Payroll Manager and the data owner before approval. | All irreversible migrations | Upgrade approval | PPL-E-019, PPL-E-032 |
| PPL-BR-039 | A suspension records its reason, severity, scope, effective time, and every open statutory, payment, export, and reconciliation obligation. | All suspensions | Suspension | PPL-E-024 |
| PPL-BR-040 | A suspension blocks new payroll calculations in its scope. An emergency suspension without prior approval is ratified within 24 hours. | All suspensions | Suspension, payroll | PPL-E-024 |
| PPL-BR-041 | Uninstall requires no payroll run in progress, no open obligation, no active dependent plugin, a completed export where required, retention set, and approval. | All removals | Uninstall | PPL-E-022 |
| PPL-BR-042 | Uninstall releases the licence scope and retains plugin data until its retention date; it never deletes payroll-owned records. | All removals | Uninstall | PPL-E-022 |
| PPL-BR-043 | Retention is the later of the manifest retention class applied to the last business date, the jurisdiction retention policy, and any legal hold. | All plugin data | Uninstall, retention review | PPL-E-022 |
| PPL-BR-044 | Deletion occurs only after the retention date and legal-hold release, with export where required, deletion evidence, and successor transfer where applicable. | All plugin data | Disposal | PPL-E-022 |
| PPL-BR-045 | Health is Healthy at or below the configured error-rate threshold, Degraded above it up to 5.00 percent, and Critical above 5.00 percent or on any critical error; minimum executions and consecutive breaches apply. | All installations | Health assessment | PPL-E-024 |
| PPL-BR-046 | A critical health result or a control breach triggers automatic suspension when configured; the configured number of consecutive Degraded results triggers a suspension recommendation. | All installations | Health, suspension | PPL-E-024 |
| PPL-BR-047 | Advisory severity determines the acknowledgement target from CFG-017 (defaults: Critical 4 hours, High 24 hours, Medium 72 hours, Low 168 hours). | All advisories | Advisory | PPL-E-024 |
| PPL-BR-048 | A Critical advisory suspends every affected active installation within four hours when configured; closure requires remediation evidence for every affected installation. | All advisories | Advisory, suspension | PPL-E-024 |
| PPL-BR-049 | End-of-life warns at the configured warning threshold (180 days by default), requires a dated upgrade plan at 90 days, and blocks new activation at the configured block threshold (30 days by default); an expired version cannot be newly activated. | All versions | End-of-life assessment | PPL-E-029 |
| PPL-BR-050 | A version below the supported baseline requires a dated upgrade plan within 30 days and is reported as version drift. | All installations | Drift assessment | PPL-E-029 |
| PPL-BR-051 | Vendor suspension or block cascades to every owned plugin, blocks new approval and activation, flags existing installations, and requires a continuity plan. | All vendors | Vendor status change | PPL-E-002 |
| PPL-BR-052 | Active activations reconcile to payroll bindings, licence counts to installations, certification to active versions, and effective configuration to approved configuration. Every break has an owner and resolution status. | All scopes | Period reconciliation | None; break is reported |
| PPL-BR-053 | Every report is reproducible as of its stated date and scope; rerunning an unchanged report yields identical totals and counts. | All reports | Reporting | None; report is rejected as non-reproducible |
| PPL-BR-054 | Every lifecycle action, including a rejected attempt, records actor, role, time, object, status change, reason, approval, and evidence; audit entries are append-only. | All lifecycle actions | Every action | PPL-E-003 |
| PPL-BR-055 | The same actor may not hold both sides of a prohibited capability pair in §9.1, including vendor and certifier, certifier and production approver, installer and scope approver, and auditor and any changer. | All governance | Every approval and execution | PPL-E-014 |
| PPL-BR-056 | Certification is renewed before expiry, vendor attestation is refreshed at the configured interval, and the vendor and Payroll Platform Owner receive a recertification campaign at 60 days before expiry. | All versions and vendors | Recertification | PPL-E-002, PPL-E-013 |

### 4.2 Calculation Rules

All percentages are held to two decimal places unless stated. Money amounts use the ISO 4217
minor-unit scale of their stated currency and are never converted by this module. Rounding is
half-up at the final step of each formula. *(Shared definition, locally restated.)*

#### PPL-CALC-001 — Certification coverage and weighted score

- **Inputs:** `functional_total`, `functional_passed`, `statutory_total`, `statutory_passed`,
  `security_total`, `security_passed`, `declared_capabilities`, `covered_capabilities`, `total_tests`,
  `failed_tests`, `critical_failures`.
- **Formula:**
  - `coverage = ROUND(covered_capabilities / declared_capabilities × 100, 2)`
  - `functional_rate = ROUND(functional_passed / functional_total × 100, 2)`
  - `statutory_rate = ROUND(statutory_passed / statutory_total × 100, 2)`
  - `security_rate = ROUND(security_passed / security_total × 100, 2)`
  - `weighted_score = ROUND(0.40 × functional_rate + 0.40 × statutory_rate + 0.20 × security_rate, 2)`
- **Rounding:** Category rates and coverage to two decimals; weighted score to two decimals at the
  end. No intermediate rounding beyond the stated category rates.
- **Sign convention:** All counts and rates are non-negative; a lower score is worse.
- **Decision link:** PPL-ALG-006 uses the coverage, failure count, and critical-failure count to decide
  Pass, ConditionalPass, or Fail; this calculation supplies the score and coverage.
- **Edge cases:** Any zero denominator makes the score 0.00 and the decision Fail. A missing category
  is treated as 0 tests and Fail. Coverage below 100.00 percent makes the decision Fail regardless of
  score.
- **Worked example:** 96 functional tests with 94 passed, 16 statutory tests with 16 passed, 8 security
  tests with 8 passed, 8 of 8 capabilities covered.
  - functional rate = 94 / 96 × 100 = 97.9166… → 97.92
  - statutory rate = 16 / 16 × 100 = 100.00
  - security rate = 8 / 8 × 100 = 100.00
  - weighted score = 0.40 × 97.92 + 0.40 × 100.00 + 0.20 × 100.00
    = 39.168 + 40.000 + 20.000 = 99.168 → **99.17**
  - passed = 118 of 120 = 98.33 percent; 2 non-critical failures; decision **ConditionalPass**.

#### PPL-CALC-002 — Certification fixture variance

- **Inputs:** `expected` (money), `actual` (money), `tolerance` (money, default 0.01).
- **Formula:** `variance = ROUND(actual.amount, MINOR_UNITS(actual.currency)) −
  ROUND(expected.amount, MINOR_UNITS(expected.currency))`; the fixture passes when
  `actual.currency = expected.currency` and `ABS(variance) ≤ tolerance.amount`.
- **Rounding:** Both amounts to the currency minor unit before subtraction. The tolerance is not
  rounded.
- **Sign convention:** Variance is `actual − expected`; a positive variance means the plugin produced
  more than expected. The test uses the absolute value.
- **Edge cases:** Different currencies fail without conversion. A missing expected or actual value
  fails. Negative amounts (deductions, reversals) are compared with their business sign.
- **Worked example:** Expected `12,345.67 AED`, actual `12,345.66 AED`, tolerance `0.01 AED`.
  - variance = 12,345.66 − 12,345.67 = **−0.01 AED**; `ABS(−0.01) = 0.01 ≤ 0.01` → **pass**.
  - actual `12,346.00 AED`: variance = **0.33 AED** → **fail**.
  - control total `1,175,000.00 AED` against expected `1,175,000.01 AED`: variance **−0.01 AED** →
    pass; against `1,175,000.02 AED`: variance **−0.02 AED** → fail.

#### PPL-CALC-003 — Upgrade risk score

- **Inputs:** `breaking_change` (bool), `migration_required` (bool), `migration_reversible` (bool),
  `new_required_dependencies` (count), `open_payroll_runs` (count), `certification_status`
  (Pass/Conditional/Expired), `dependent_plugin_count` (count), `configuration_changes` (count),
  `open_obligations` (count).
- **Formula:**

  ```text
  score := 0
  IF breaking_change THEN score := score + 30
  IF migration_required THEN
      IF migration_reversible THEN score := score + 5 ELSE score := score + 20
  score := score + MIN(15, 5 × new_required_dependencies)
  IF open_payroll_runs > 0 THEN score := score + 15
  IF certification_status = Conditional THEN score := score + 10
  ELSE IF certification_status = Expired THEN score := score + 25
  score := score + MIN(12, 3 × dependent_plugin_count)
  score := score + MIN(10, 2 × configuration_changes)
  IF open_obligations > 0 THEN score := score + 10
  score := MIN(100, score)
  ```

- **Bands:** Low 0–24; Medium 25–49; High 50–74; Critical 75–100.
- **Rounding:** Score is an integer from 0 to 100; display two decimals (`27.00`).
- **Sign convention:** Higher means more risk.
- **Edge cases:** Any breaking change automatically places the score at 30 or above. A missing
  certification is Expired. Negative counts are invalid input.
- **Worked example:** Minor upgrade 4.1.0 → 4.2.0, no breaking change, reversible migration, 1 new
  required dependency, 0 open runs, Conditional certification, 1 dependent plugin, 2 configuration
  changes, 0 open obligations:
  `0 + 5 + 5 + 0 + 10 + 3 + 4 + 0 = 27` → **27.00, Medium**.
  A major upgrade with a breaking change (30), irreversible migration (20), 2 new dependencies (10),
  an open run (15), expired certification (25), 3 dependents (9), 5 configuration changes (10), and
  an open obligation (10) = 129 → capped at **100.00, Critical**.

#### PPL-CALC-004 — Plugin health error rate

- **Inputs:** `execution_count`, `error_count`, `critical_error_count`, `threshold`
  (default 2.00 percent), `minimum_executions` (default 100).
- **Formula:** `error_rate = ROUND(error_count / execution_count × 100, 2)` when
  `execution_count > 0`, otherwise `0.00`.
- **Status:** `Critical` when `critical_error_count > 0`; otherwise `InsufficientData` when
  `execution_count < minimum_executions`; otherwise `Critical` when `error_rate > 5.00`; `Degraded`
  when `threshold < error_rate ≤ 5.00`; otherwise `Healthy`.
- **Rounding:** Error rate to two decimal places; the comparison uses the rounded value.
- **Sign convention:** Error rate is non-negative; lower is better.
- **Edge cases:** Zero executions produce InsufficientData, never Healthy. An error count greater than
  the execution count is invalid. A critical error is Critical regardless of rate or volume.
- **Worked example:**
  - 4,800 executions, 12 errors → 12 / 4,800 × 100 = **0.25 percent** → Healthy.
  - 3,200 executions, 96 errors → 96 / 3,200 × 100 = **3.00 percent** → Degraded.
  - 3,500 executions, 210 errors → 210 / 3,500 × 100 = **6.00 percent** → Critical.
  - 80 executions → InsufficientData even if the rate is 10.00 percent.

#### PPL-CALC-005 — End-of-life remaining days and version drift

- **Inputs:** `support_end_date`, `as_of_date`, `installed_version`, `supported_baseline_version`.
- **Formula:** `days_remaining = support_end_date − as_of_date` in calendar days.
- **Bands:** more than CFG-018 days = OK; more than 90 and up to CFG-018 = Plan; more than CFG-019
  and up to 90 = Mandatory upgrade; more than 0 and up to CFG-019 = Critical, block new activation;
  0 or fewer = Expired, no new activation and suspension review. With defaults 180 and 30, the bands
  are 91–180 Plan, 31–90 Mandatory, and 1–30 Critical.
- **Drift:** `installed_major < supported_baseline_major` is High when the gap is one major version and
  Critical when the gap is two or more; a missing support date is High with an unknown band.
- **Rounding:** Calendar-day difference; no fractional days.
- **Sign convention:** Positive means time remains; negative means expired.
- **Edge cases:** The as-of date is inclusive. Leap years count actual calendar days. A version with no
  support end date cannot be classified OK.
- **Worked example:** support ends `2027-03-31`, as-of `2026-12-07`:
  December remaining 24 days + January 31 + February 28 + March 31 = **114 days** → **Plan**.
  As-of `2027-03-06` gives 25 days → **Critical**, new activation blocked.

#### PPL-CALC-006 — Plugin data retention date

- **Inputs:** `last_business_date`, `retention_months`, `legal_hold_until`, `contractual_until`.
- **Formula:** `retention_until = MAX(add_months(last_business_date, retention_months),
  legal_hold_until, contractual_until)`.
- **Rounding:** Calendar-month arithmetic; the day is preserved unless the target month is shorter, in
  which case the last day of the target month is used.
- **Sign convention:** Later date governs; a legal hold always extends retention.
- **Edge cases:** A leap-day start `2028-02-29` plus 12 months becomes `2029-02-28`. A missing
  `last_business_date` uses the uninstall date. A missing `legal_hold_until` is ignored. A retention
  period shorter than a jurisdiction minimum is raised to the minimum.
- **Worked example:** last payroll date `2026-06-30`, retention 84 months:
  `2026-06-30 + 84 months = 2033-06-30`. Legal hold until `2034-01-15` gives
  `MAX(2033-06-30, 2034-01-15) = 2034-01-15`.

#### PPL-CALC-007 — Licence scope consumption

- **Inputs:** `entitled_scope_count`, `installations` with status.
- **Formula:** `used = COUNT(installations WHERE status <> Uninstalled)`;
  `available = entitled_scope_count − used`; `overage = MAX(0, used − entitled_scope_count)`.
- **Rounding:** Integer counts only.
- **Sign convention:** Positive available means capacity remains; negative is expressed as overage.
- **Edge cases:** A suspended installation still consumes a scope by default. An uninstalled
  installation releases its scope. A trial licence counts as one scope. A missing licence is treated
  as zero entitlement.
- **Worked example:** entitlement 12, 13 non-uninstalled installations →
  `used = 13`, `available = −1`, `overage = 1`. The 14th installation is blocked; the 13th is reported
  as an overage requiring an executive exception or an additional entitlement.

#### PPL-CALC-008 — Advisory exposure

- **Inputs:** `affected_active_installations`, `total_active_installations`.
- **Formula:** `exposure_percent = ROUND(affected / total × 100, 2)`; 0.00 when total is zero.
- **Rounding:** Two decimal places.
- **Sign convention:** Non-negative; higher means broader exposure.
- **Edge cases:** A suspended installation is counted as active for exposure because it remains
  installed and may contain the vulnerable version. An uninstalled installation is excluded. An
  advisory that affects a version range with no installed version reports 0.00 percent.
- **Worked example:** 7 affected out of 40 active → `7 / 40 × 100 = 17.50 percent`.

### 4.3 Validation Rules

| ID | Validation | Applies to | Failure result |
|---|---|---|---|
| PPL-VAL-001 | Required manifest metadata is present: plugin code, name, vendor, version, release notes, country list, platform range, capabilities, dependencies, data access, configuration schema, migration, uninstall, support, checksum, and attestation. | Every manifest | Invalid with PPL-E-003 and field-level findings |
| PPL-VAL-002 | A version is `MAJOR.MINOR.PATCH` with optional pre-release and build metadata; numeric identifiers have no leading zeroes; a pre-release is lower than its release. | Every version | PPL-E-004 |
| PPL-VAL-003 | A range uses `>=`, `>`, `<=`, `<`, `=`, `^`, `~`, `*`, comma for AND, and `\|\|` for OR; a caret range is `<next major`; a tilde range is `<next minor`; pre-release versions match only when the range says so or CFG-002 permits. | Dependencies and conflicts | PPL-E-004 |
| PPL-VAL-004 | A scope is internally consistent: GLOBAL has no country; COUNTRY has a country only; LEGAL_ENTITY has a country and legal entity; PAY_GROUP has a country, legal entity, and pay group; the pay group belongs to the legal entity and the legal entity's country matches the scope country. | Installations and activations | PPL-E-003 |
| PPL-VAL-005 | An activation effective date is the first day of a payroll period for every pay group in scope, unless an approved CFG-005 exception is recorded; it is not in a closed period and is within the scheduling horizon. | Activations | PPL-E-016 |
| PPL-VAL-006 | Every configuration value matches its declared type, required flag, allowed values or range, and effective-date rule; no undeclared parameter is accepted. | Configurations | PPL-E-018 |
| PPL-VAL-007 | No manifest, configuration, export, or report field contains a value matching a secret pattern (private key, password, token, live API key, connection string with credentials); only a reference is allowed. | Manifests, configurations, exports | PPL-E-011 |
| PPL-VAL-008 | The manifest checksum equals the package checksum on the version, and both equal the checksum in the package evidence or feed. | Versions and manifests | PPL-E-025 |
| PPL-VAL-009 | Every declared extension point exists in the current payroll registry, its contract version is supported, and the capability type matches the extension-point type. | Capabilities | PPL-E-009 |
| PPL-VAL-010 | Every read and write scope is in the data-scope vocabulary. A `DATA_VIEW` writes nothing; `PAY_ELEMENT` and `CALCULATION_FUNCTION` write only `PLUGIN_CALCULATION_OUTPUT` and `PLUGIN_AUDIT`; `STATUTORY_REPORT` writes only `PLUGIN_REPORT_REGISTER` and `PLUGIN_AUDIT`; `PAYMENT_FILE` writes only `PLUGIN_FILE_REGISTER` and `PLUGIN_AUDIT`; `VALIDATION` and `EVENT_HANDLER` write only `PLUGIN_AUDIT`; no write is a core payroll object. | Capabilities and manifests | PPL-E-010 |
| PPL-VAL-011 | Every required dependency target is registered or resolvable through the platform, and every conflict target is a valid plugin code or binding key. | Dependencies and conflicts | PPL-E-006 |
| PPL-VAL-012 | Every approval records actor, role, decision, timestamp, and authority for the scope; no prohibited role pair is present. | Approvals | PPL-E-014 |
| PPL-VAL-013 | A retention date is on or after the uninstall date, uses a valid retention class, and is not earlier than any legal hold. | Removals and retention records | PPL-E-022 |
| PPL-VAL-014 | The number of non-uninstalled installations does not exceed the entitled scope count. | Installations and licences | PPL-E-023 |
| PPL-VAL-015 | Every declared capability has at least one positive and one negative certification test and 100.00 percent coverage before a certification decision. | Certifications | PPL-E-012 |

### 4.4 Error Catalog

Business errors state what the actor must understand and what can be done next. They are not technical
messages.

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| PPL-E-001 | Plugin code already exists | "This plugin code is already registered and cannot be reused." | Choose a different vendor-owned code or open the existing plugin. |
| PPL-E-002 | Vendor is Provisional, Suspended, or Blocked for a production action | "The vendor is not eligible for this production action." | Complete vendor qualification, resolve the suspension, or use a different approved vendor. |
| PPL-E-003 | Manifest, version, or immutable record is invalid | "The manifest or version does not meet the required standard." | Correct the finding in a new version; released evidence cannot be edited. |
| PPL-E-004 | Invalid semantic version or version range | "The version or version range is not valid." | Use `MAJOR.MINOR.PATCH` and the supported range grammar. |
| PPL-E-005 | Dependency cycle or self-dependency | "The plugin depends on itself, directly or through a cycle." | Remove the cycle or change the dependency direction. |
| PPL-E-006 | Missing, unsatisfied, conflicting, or too-deep dependency | "A required plugin dependency cannot be satisfied." | Register or approve the dependency, relax the range, or reduce the dependency depth. |
| PPL-E-008 | Exclusive binding or capability conflict | "Another plugin already provides this exclusive capability in the scope." | Remove one plugin, change the binding, or use a non-exclusive capability. |
| PPL-E-009 | Incompatible platform, country, contract, or runtime | "The plugin is not compatible with this payroll platform, country, or contract version." | Use a compatible version or upgrade the platform or contract. |
| PPL-E-010 | Prohibited capability, core write, posting, approval, or period operation | "The plugin declares an operation that payroll does not permit." | Remove the prohibited capability; a plugin can never post, approve, or write core payroll data. |
| PPL-E-011 | Secret value detected | "A secret value cannot be stored in a manifest or configuration." | Replace the value with a reference to a secret held outside the plugin. |
| PPL-E-012 | Certification failed, missing, or required test failed | "The plugin version has not passed certification." | Remediate, retest, and obtain a new certification decision. |
| PPL-E-013 | Certification expired or revoked | "The certification for this version is no longer valid." | Recertify, upgrade to a certified version, or suspend the installation. |
| PPL-E-014 | Segregation-of-duties or authority violation | "This actor may not perform this action for this scope or record." | Assign the action to an authorized, independent actor. |
| PPL-E-015 | Activation overlap or ambiguous scope | "Another activation already covers this binding and scope, or the scope is ambiguous." | End the overlapping activation, choose a more specific scope, or remove the ambiguity. |
| PPL-E-016 | Activation or change timing violates the payroll calendar or freeze | "The requested date is not a payroll period start or payroll is frozen." | Choose the next open period start after the freeze. |
| PPL-E-018 | Configuration invalid | "The configuration is incomplete or contains a value that is not allowed." | Correct the parameter, effective date, or reference and revalidate. |
| PPL-E-019 | Upgrade or version change not permitted | "This version change is not permitted for the installation." | Use a higher certified version, complete the upgrade assessment, or use the rollback process. |
| PPL-E-020 | Rollback not permitted | "The rollback cannot be performed safely or the window has closed." | Use a forward fix, reverse the payroll run through Payroll, or escalate to the Payroll Platform Owner. |
| PPL-E-022 | Open obligation, dependent plugin, or retention blocks the action | "An open payroll obligation, dependent plugin, or retention rule prevents this action." | Resolve the obligation, remove the dependent first, or complete the export and retention decision. |
| PPL-E-023 | Licence missing, expired, or exceeded | "The plugin is not licensed for this scope or the entitlement is exhausted." | Obtain or extend the licence, uninstall an unused scope, or record an approved executive exception. |
| PPL-E-024 | Suspended plugin blocks the payroll operation | "The plugin is suspended for this scope and payroll cannot proceed." | Lift the suspension after remediation or uninstall the plugin and use an alternative. |
| PPL-E-025 | Checksum, attestation, or package status mismatch | "The package evidence does not match the submitted or published package." | Re-submit the correct package and attestation or withdraw the version. |
| PPL-E-027 | Undeclared operation, control breach, or production data in sandbox | "The plugin or test used an operation, data, or environment outside its permitted scope." | Stop the operation, investigate, suspend if required, and correct the plugin or test before reactivation. |
| PPL-E-029 | Unsupported, withdrawn, or end-of-life version | "This version is no longer supported for new activation." | Upgrade to a supported version or obtain an approved exception before the end-of-life block date. |
| PPL-E-032 | Migration reconciliation failure or data loss | "The migration did not preserve the expected records or totals." | Restore the snapshot, correct the migration, and re-run with reconciliation evidence. |

## 5. Algorithms

Algorithms are written in neutral pseudocode. Keywords are uppercase. `LET x := expression` assigns;
`=` compares. Money preserves currency; this module uses money only in fixture comparison. Rounding
follows §4.2 and the algorithm states its rounding point.

### 5.1 PPL-ALG-001 — Compare versions and evaluate a version range

```text
ALGORITHM PPL-ALG-001 — Compare two semantic versions and test range membership

INPUT:
  version_a: string
  version_b: string
  range: string                         // optional; when absent, only comparison is returned
OUTPUT:
  comparison: enum(LESS|EQUAL|GREATER)
  satisfies: bool                       // present only when range is supplied

PRECONDITIONS:
  - version_a and version_b conform to the grammar in §4.3
  - range, when present, conforms to the range grammar in §4.3

POSTCONDITIONS:
  - comparison is antisymmetric: COMPARE(a,b) = GREATER implies COMPARE(b,a) = LESS
  - build metadata never affects comparison
  - a pre-release version has lower precedence than its release

STEPS:
  1. LET pa := PARSE(version_a); LET pb := PARSE(version_b)
  2. FOR EACH part IN (major, minor, patch):
       IF pa.part < pb.part THEN RETURN LESS
       IF pa.part > pb.part THEN RETURN GREATER
  3. IF pa.prerelease is absent AND pb.prerelease is absent THEN comparison := EQUAL
     ELSE IF pa.prerelease is absent THEN comparison := GREATER
     ELSE IF pb.prerelease is absent THEN comparison := LESS
     ELSE comparison := COMPARE_PRERELEASE(pa.prerelease, pb.prerelease)
  4. IF range is absent THEN RETURN comparison
  5. LET clauses := SPLIT(range, "||")
  6. FOR EACH clause IN clauses:
       LET terms := SPLIT(clause, ",")
       LET clause_matches := TRUE
       FOR EACH term IN terms:
         LET comparator, target := PARSE_TERM(term)
         IF comparator = "^" THEN
             LET upper := NEXT_MAJOR(target)
             IF NOT (COMPARE(version_a,target) >= 0 AND COMPARE(version_a,upper) < 0) THEN
                 clause_matches := FALSE
         ELSE IF comparator = "~" THEN
             LET upper := NEXT_MINOR(target)
             IF NOT (COMPARE(version_a,target) >= 0 AND COMPARE(version_a,upper) < 0) THEN
                 clause_matches := FALSE
         ELSE IF comparator = "*" THEN
             IF NOT MATCHES_WILDCARD(version_a, target) THEN clause_matches := FALSE
         ELSE IF NOT SATISFIES_COMPARATOR(version_a, comparator, target) THEN
             clause_matches := FALSE
       IF clause_matches THEN
           IF pa.prerelease is present AND NOT CLAUSE_ADMITS_PRERELEASE(clause) AND
              NOT CFG-002 THEN RETURN FALSE
           RETURN TRUE
  7. RETURN FALSE

ERRORS:
  - PPL-E-004 if a version or range term is malformed or an operator is unsupported

EXAMPLE:
  COMPARE("4.10.0", "4.9.9") = GREATER (minor 10 > 9, not lexical)
  COMPARE("2.0.0", "2.0.0-rc.1") = GREATER (release outranks pre-release)
  "1.9.0" satisfies "^1.2.3" because 1.9.0 >= 1.2.3 and 1.9.0 < 2.0.0
  "2.0.0" does not satisfy "^1.2.3"
  "1.2.9" satisfies "~1.2.3" because 1.2.9 >= 1.2.3 and 1.2.9 < 1.3.0
  "3.1.0" satisfies ">=1.0.0 <2.0.0 || =3.1.0" (second clause)
```

### 5.2 PPL-ALG-002 — Resolve a compatible plugin set

```text
ALGORITHM PPL-ALG-002 — Resolve dependency closure, conflicts, and activation order

INPUT:
  requested: list<object{plugin_code, version_range}>
  platform_version: string
  country_code: string
  scope: object{scope_type, legal_entity_id, pay_group_id}
  catalog: list<PluginVersion>           // Registered versions with manifests and dependencies
  max_depth: int                         // CFG-003
OUTPUT:
  resolution: object{result:enum(Compatible|Conditional|Incompatible),
                     ordered_plugins:list<object{plugin_code,version,order}>,
                     degraded_capabilities:list<string>,
                     reasons:list<object{code,message}>}

PRECONDITIONS:
  - every requested plugin code is registered
  - platform_version is known from PayrollPlatformView
  - every candidate version has a Valid manifest

POSTCONDITIONS:
  - every required dependency of every selected version has a selected version satisfying its range
  - no selected version appears twice
  - ordered_plugins lists a dependency before its dependent
  - no exclusive binding key appears twice in the selected set for the scope

STEPS:
  1. LET selected := empty map<plugin_code, PluginVersion>
  2. LET visiting := empty set<plugin_code>
  3. LET degraded := empty list
  4. LET reasons := empty list
  5. DEFINE PROCEDURE RESOLVE(code, range, depth):
       IF code IN selected THEN
         IF SATISFIES(selected[code].version, range) THEN RETURN selected[code]
         ELSE RAISE PPL-E-006
       IF depth > max_depth THEN RAISE PPL-E-006
       IF code IN visiting THEN RAISE PPL-E-005
       LET candidates := [v IN catalog WHERE v.plugin_code = code
                          AND v.status = Approved
                          AND SATISFIES(v.version, range)
                          AND SATISFIES(v.version, v.manifest.required_platform_range)
                          AND country_code IN v.manifest.country_codes]
       IF candidates is empty THEN RAISE PPL-E-006
       ORDER candidates BY version DESCENDING
       FOR EACH candidate IN candidates:
         LET before := COPY(selected)
         ADD code TO visiting
         LET candidate_ok := TRUE
         FOR EACH dependency IN candidate.manifest.dependencies:
           IF dependency.dependency_type = PLUGIN THEN
             IF dependency.optional AND NO approved version exists THEN
                 APPEND dependency.target_code TO degraded
             ELSE
               TRY CALL RESOLVE(dependency.target_code, dependency.version_range, depth + 1)
               CATCH PPL-E-005 OR PPL-E-006 THEN candidate_ok := FALSE
           ELSE IF dependency.dependency_type = PLATFORM THEN
             IF NOT SATISFIES(platform_version, dependency.version_range) THEN candidate_ok := FALSE
           ELSE IF dependency.dependency_type = SCRIPT_RUNTIME THEN
             IF runtime is absent AND dependency.optional THEN APPEND "SCRIPT_RUNTIME" TO degraded
             ELSE IF runtime is absent THEN candidate_ok := FALSE
           ELSE IF dependency.dependency_type = INTERFACE_CONTRACT THEN
             IF NOT CONTRACT_VERSION_MATCHES(dependency) THEN candidate_ok := FALSE
           ELSE IF dependency.dependency_type = COUNTRY_PACK THEN
             IF NOT COUNTRY_PACK_PRESENT(country_code, dependency.version_range) THEN candidate_ok := FALSE
         REMOVE code FROM visiting
         IF candidate_ok THEN
             PUT candidate INTO selected
             RETURN candidate
         ELSE
             LET selected := before
       RAISE PPL-E-006
  6. FOR EACH request IN requested:
       CALL RESOLVE(request.plugin_code, request.version_range, 1)
  7. LET bindings := empty map<binding_key, plugin_code>
     FOR EACH version IN selected:
       FOR EACH capability IN version.manifest.capabilities:
         IF capability.exclusive THEN
           IF bindings contains capability.binding_key AND
              bindings[capability.binding_key] <> version.plugin_code THEN
             RAISE PPL-E-008
           PUT capability.binding_key -> version.plugin_code INTO bindings
  8. FOR EACH version IN selected:
       FOR EACH conflict IN version.manifest.conflicts:
         IF conflict.target_code IN selected AND
            SATISFIES(selected[conflict.target_code].version, conflict.version_range) THEN
           RAISE PPL-E-008
  9. LET ordered := TOPOLOGICAL_SORT(selected, dependency_edges)
     IF ordered is empty THEN RAISE PPL-E-005
 10. LET result := Compatible
     IF degraded is not empty THEN result := Conditional
     RETURN resolution{result, ordered, degraded, reasons}

ERRORS:
  - PPL-E-004 if a range is malformed
  - PPL-E-005 if a dependency cycle is found
  - PPL-E-006 if a required dependency is missing, unsatisfied, or too deep
  - PPL-E-008 if an exclusive binding or declared conflict is violated

EXAMPLE:
  platform 12.3.0; requested ae.payroll.core 4.1.0 (range =4.1.0)
  ae.payroll.core 4.1.0 requires platform >=12.0.0 <13.0.0, ae.wps.file ^2.1.0,
    and optional ae.gosi.report >=1.0.0
  ae.wps.file available: 2.0.5, 2.1.2, 2.2.0, 3.0.0 -> choose 2.2.0
  ae.wps.file 2.2.0 requires ae.bank.contracts ~1.4.0
  ae.bank.contracts available: 1.3.9, 1.4.0, 1.4.3, 1.5.0 -> choose 1.4.3
  optional ae.gosi.report absent -> degraded capability "GOSI_REPORT", result Conditional
  activation order: ae.bank.contracts 1.4.3 -> ae.wps.file 2.2.0 -> ae.payroll.core 4.1.0
```

### 5.3 PPL-ALG-003 — Resolve the activation in force for a scope

```text
ALGORITHM PPL-ALG-003 — Resolve the most specific activation for a binding key and date

INPUT:
  binding_key: string
  as_of_date: date
  target_scope: object{scope_type, country_code, legal_entity_id, pay_group_id}
  activations: list<PluginActivation>    // Scheduled, Active, Ended, Revoked; effective dates
OUTPUT:
  chosen: object{activation_id, version, scope_type, source}
  fallback_used: bool
  ambiguity: bool

PRECONDITIONS:
  - target_scope is internally consistent
  - as_of_date is a payroll date for the target scope

POSTCONDITIONS:
  - chosen activation is effective on as_of_date: effective_from <= as_of_date < effective_to
  - chosen has the highest specificity among effective activations for the binding key
  - if two effective activations share the highest specificity, ambiguity = TRUE and no chosen version

STEPS:
  1. LET candidates := [a IN activations WHERE a.binding_keys contains binding_key
                        AND a.status IN (Scheduled, Active)
                        AND a.effective_from <= as_of_date
                        AND (a.effective_to is absent OR as_of_date < a.effective_to)]
  2. LET ranked := empty list
     FOR EACH a IN candidates:
       IF SCOPE_MATCHES(a.scope, target_scope) THEN
         APPEND {a, SPECIFICITY(a.scope.scope_type)} TO ranked
  3. IF ranked is empty THEN RETURN chosen = NULL, fallback_used = TRUE, ambiguity = FALSE
  4. LET max_specificity := MAX(ranked.specificity)
  5. LET top := [r IN ranked WHERE r.specificity = max_specificity]
  6. IF COUNT(top) > 1 THEN
       RETURN chosen = NULL, fallback_used = FALSE, ambiguity = TRUE   // PPL-E-015
  7. LET winner := top[0].activation
  8. IF NOT CERTIFICATION_VALID(winner.version, as_of_date) THEN RAISE PPL-E-013
  9. RETURN chosen = winner, fallback_used = (max_specificity < SPECIFICITY(PAY_GROUP)),
     ambiguity = FALSE

ERRORS:
  - PPL-E-013 if the winning version's certification is not valid on as_of_date
  - PPL-E-015 if two activations share the highest specificity for the binding key
  - PPL-E-016 if as_of_date is not a payroll period date for the scope

EXAMPLE:
  PAYMENT_FILE:AE_WPS_BANK_FILE
  activation A: COUNTRY AE, version 2.2.0, effective 2026-01-01, open-ended
  activation B: LEGAL_ENTITY LE-100, version 2.3.0, effective 2026-04-01, open-ended
  activation C: PAY_GROUP PG-100-SALES, version 2.2.0, effective 2026-05-01, open-ended

  as_of 2026-03-15 -> A (COUNTRY) 2.2.0
  as_of 2026-04-15 -> B (LEGAL_ENTITY) 2.3.0 for LE-100; A 2.2.0 for other AE entities
  as_of 2026-05-15 -> C (PAY_GROUP) 2.2.0 for PG-100-SALES; B 2.3.0 for other LE-100 groups;
                      A 2.2.0 for other AE entities
```

### 5.4 PPL-ALG-004 — Assess upgrade impact and route approval

```text
ALGORITHM PPL-ALG-004 — Assess an upgrade and determine the approval authority

INPUT:
  from_version: PluginVersion
  to_version: PluginVersion
  platform_version: string
  planned_window_date: date
  scope: object
  payroll_run_states: list<object{pay_group_id,status}>
  dependent_plugins: list<PluginVersion>
  configuration_changes: int
  open_obligations: int
  certification: PluginCertification
OUTPUT:
  assessment: object{risk_score, risk_band, approval_route, blocking_reasons}

PRECONDITIONS:
  - from_version and to_version belong to the same plugin
  - to_version has a Valid manifest and an Approved status
  - platform compatibility has been assessed

POSTCONDITIONS:
  - risk_score is the value from PPL-CALC-003
  - risk_band is determined by the score bands in PPL-CALC-003
  - a blocking reason prevents approval regardless of score

STEPS:
  1. IF COMPARE(to_version.version, from_version.version) <= 0 THEN RAISE PPL-E-019
  2. IF NOT COMPATIBLE(to_version, platform_version, scope) THEN RAISE PPL-E-009
  3. IF certification.status NOT IN (Passed, Conditional) OR
        certification.valid_to < planned_window_date THEN RAISE PPL-E-013
  4. LET breaking := (MAJOR(to_version) > MAJOR(from_version)) OR
                     MANIFEST_DECLARES_BREAKING(to_version)
  5. LET migration := to_version.manifest.migration
  6. LET new_deps := COUNT(required dependencies in to_version not in from_version)
  7. LET open_runs := COUNT(payroll_run_states WHERE status IN (Calculated, Approved))
  8. LET dependents := COUNT(dependent_plugins)
  9. LET score := CALC-003(breaking, migration.required, migration.reversible,
                           new_deps, open_runs, certification.status,
                           dependents, configuration_changes, open_obligations)
 10. LET band := Low IF score <= 24 ELSE Medium IF score <= 49
                ELSE High IF score <= 74 ELSE Critical
 11. LET route :=
       Low      -> [Payroll Platform Administrator]
       Medium   -> [Payroll Manager]
       High     -> [Payroll Manager, Security and Compliance Reviewer]
       Critical -> [Payroll Manager, Security and Compliance Reviewer, Payroll Platform Owner]
 12. IF from_version.manifest.uninstall.retention_class = PAYROLL_STATUTORY AND
        migration.required AND NOT migration.reversible AND
        no approved forward-fix plan THEN
       APPEND "Irreversible statutory-data migration requires a forward-fix plan" TO blocking_reasons
 13. IF open_obligations > 0 AND band IN (High, Critical) THEN
       APPEND "Open obligations must be cleared before a high-risk upgrade" TO blocking_reasons
 14. RETURN assessment{score, band, route, blocking_reasons}

ERRORS:
  - PPL-E-019 if the target is not a higher version or the upgrade is structurally invalid
  - PPL-E-009 if the target is incompatible with platform, country, or contract
  - PPL-E-013 if the target certification is missing, expired, or not valid in the window

EXAMPLE:
  from 4.1.0 to 4.2.0; minor change; reversible migration of 2 plugin objects;
  1 new required dependency; 0 open runs; Conditional certification; 1 dependent plugin;
  2 configuration changes; 0 obligations
  -> score 27.00; band Medium; approval route [Payroll Manager]; no blocking reason
```

### 5.5 PPL-ALG-005 — Check rollback safety

```text
ALGORITHM PPL-ALG-005 — Decide whether an upgrade can be rolled back

INPUT:
  upgrade: PluginUpgrade
  requested_on: date
  target_version: PluginVersion
  committed_runs_since_upgrade: list<object{run_id,committed_on,reversed}>
  statutory_filings_since_upgrade: list<object{report_code,submitted_on}>
  migration: object{required,reversible,data_written}
  dependent_plugins: list<PluginVersion>
  window_days: int                       // CFG-010
OUTPUT:
  result: object{safe:bool, disposition:enum(NO_DATA_WRITTEN|RESTORE_SNAPSHOT|FORWARD_FIX),
                 reasons:list<string>}

PRECONDITIONS:
  - upgrade.status in (Completed, Failed)
  - target_version was previously certified and is still supported
  - requested_on is a business date

POSTCONDITIONS:
  - safe = TRUE only when every check passes
  - payroll results, payslips, journals, and statutory filings are never modified by the rollback

STEPS:
  1. LET reasons := empty list
  2. IF requested_on > ADD_DAYS(upgrade.executed_on, window_days) THEN
       APPEND "Rollback window closed on " + ADD_DAYS(upgrade.executed_on, window_days) TO reasons
  3. IF NOT CERTIFICATION_HISTORICALLY_VALID(target_version, upgrade.executed_on) THEN
       APPEND "Target version was not certified when it was active" TO reasons
  4. IF target_version.support_end_date < requested_on THEN
       APPEND "Target version is end-of-life" TO reasons
  5. LET unreversed := [r IN committed_runs_since_upgrade WHERE NOT r.reversed]
     IF COUNT(unreversed) > 0 THEN
       APPEND "Payroll runs committed after the upgrade have not been reversed by Payroll" TO reasons
  6. IF COUNT(statutory_filings_since_upgrade) > 0 THEN
       APPEND "A statutory filing has occurred since the upgrade" TO reasons
  7. IF migration.data_written AND NOT migration.reversible THEN
       APPEND "Post-upgrade data is not reversible without loss" TO reasons
  8. FOR EACH dependent IN dependent_plugins:
       IF NOT COMPATIBLE(dependent, target_version) THEN
         APPEND "Dependent " + dependent.plugin_code + " requires a newer version" TO reasons
  9. IF reasons is not empty THEN
       LET disposition := FORWARD_FIX
       IF migration.data_written = FALSE THEN disposition := NO_DATA_WRITTEN
       RETURN {safe:FALSE, disposition, reasons}
 10. LET disposition := NO_DATA_WRITTEN
     IF migration.required AND migration.reversible THEN disposition := RESTORE_SNAPSHOT
 11. IF COUNT(statutory_filings_since_upgrade) > 0 THEN disposition := FORWARD_FIX
 12. RETURN {safe:TRUE, disposition, reasons:[]}

ERRORS:
  - PPL-E-020 if any safety check fails
  - PPL-E-032 if the data disposition would lose plugin records without approval

EXAMPLE:
  upgrade executed 2026-04-28; window 14 days -> last safe date 2026-05-12
  request 2026-05-05; 0 committed runs; 0 filings; reversible migration; dependents compatible
  -> safe TRUE, disposition RESTORE_SNAPSHOT
  request 2026-05-18; 2 unreversed committed runs; 1 WPS filing; irreversible migration
  -> safe FALSE, reasons: window closed, committed runs not reversed, statutory filing, irreversible
     data; disposition FORWARD_FIX
```

### 5.6 PPL-ALG-006 — Decide a certification outcome

```text
ALGORITHM PPL-ALG-006 — Decide Pass, ConditionalPass, or Fail

INPUT:
  test_runs: list<PluginTestRun>          // all runs for one certification
  declared_capabilities: int
  covered_capabilities: int
  critical_failures: int
  failed_tests: int
  total_tests: int
  weighted_score: decimal
  cfg_validity_months: int                // CFG-007, default 12
  cfg_min_pass_rate: decimal              // CFG-008, default 95.00
OUTPUT:
  decision: enum(Pass|ConditionalPass|Fail)
  valid_from, valid_to: date
  conditions: list<object{code,description,due_date}>

PRECONDITIONS:
  - at least one completed test run exists
  - every declared capability has positive and negative tests

POSTCONDITIONS:
  - Fail produces no valid certification
  - ConditionalPass always has at least one condition and a remediation due date
  - valid_to is no later than decided_on + validity period

STEPS:
  1. LET coverage := ROUND(covered_capabilities / declared_capabilities * 100, 2)
  2. IF total_tests = 0 OR coverage < 100.00 THEN RETURN Fail
  3. LET pass_rate := ROUND((total_tests - failed_tests) / total_tests * 100, 2)
  4. IF critical_failures > 0 THEN RETURN Fail
  5. IF failed_tests = 0 THEN
       RETURN Pass, valid_from = decided_on, valid_to = ADD_MONTHS(decided_on, cfg_validity_months),
              conditions = []
  6. IF failed_tests BETWEEN 1 AND 3 AND pass_rate >= cfg_min_pass_rate THEN
       LET due := ADD_DAYS(decided_on, 30)
       RETURN ConditionalPass, valid_from = decided_on,
              valid_to = ADD_MONTHS(decided_on, 6),
              conditions = [{code:"REMEDIATE_NON_CRITICAL", due_date:due}]
  7. RETURN Fail

ERRORS:
  - PPL-E-012 if the decision is Fail or required evidence is missing

EXAMPLE:
  96 functional with 94 passed, 16 statutory with 16 passed, 8 security with 8 passed;
  total 120, failed 2, critical 0, coverage 8/8 = 100.00 percent, pass rate 98.33 percent
  -> ConditionalPass; valid for 6 months; remediation due in 30 days; weighted score 99.17
  119/120 passed but one critical statutory test failed -> Fail
  120/120 passed -> Pass; valid for 12 months
```

### 5.7 PPL-ALG-007 — Evaluate plugin health and decide the action

```text
ALGORITHM PPL-ALG-007 — Assess health and recommend or apply suspension

INPUT:
  execution_count: int
  error_count: int
  critical_error_count: int
  threshold: decimal                      // CFG-013
  minimum_executions: int                 // CFG-014
  prior_consecutive_breaches: int
  breach_limit: int                        // CFG-015
  auto_suspend_critical: bool
OUTPUT:
  status: enum(Healthy|Degraded|Critical|InsufficientData)
  consecutive_breaches: int
  action: enum(NONE|NOTIFY|RECOMMEND_SUSPENSION|SUSPEND)

PRECONDITIONS:
  - error_count <= execution_count
  - the assessment period is closed

POSTCONDITIONS:
  - a Critical status always produces at least NOTIFY and, when configured, SUSPEND
  - consecutive_breaches never decreases except after a Healthy assessment

STEPS:
  1. IF critical_error_count > 0 THEN
       LET breaches := prior_consecutive_breaches + 1
       LET action := SUSPEND IF auto_suspend_critical ELSE RECOMMEND_SUSPENSION
       RETURN Critical, breaches, action
  2. IF execution_count < minimum_executions THEN
       RETURN InsufficientData, prior_consecutive_breaches, NOTIFY
  3. LET rate := ROUND(error_count / execution_count * 100, 2)
  4. IF rate > 5.00 THEN
       LET breaches := prior_consecutive_breaches + 1
       LET action := SUSPEND IF auto_suspend_critical ELSE RECOMMEND_SUSPENSION
       RETURN Critical, breaches, action
  5. IF rate > threshold THEN
       LET breaches := prior_consecutive_breaches + 1
       IF breaches >= breach_limit THEN RETURN Degraded, breaches, RECOMMEND_SUSPENSION
       RETURN Degraded, breaches, NOTIFY
  6. RETURN Healthy, 0, NONE

ERRORS:
  - PPL-E-024 if status is Critical and the action is SUSPEND
  - the assessment is rejected if error_count > execution_count

EXAMPLE:
  4,800 executions, 12 errors, 0 critical, threshold 2.00 -> rate 0.25, Healthy, breaches 0, NONE
  3,200 executions, 96 errors, 0 critical, prior breaches 2 -> rate 3.00, Degraded, breaches 3,
    RECOMMEND_SUSPENSION
  3,500 executions, 210 errors, 0 critical -> rate 6.00, Critical, SUSPEND when configured
```

### 5.8 PPL-ALG-008 — Determine retention and disposition

```text
ALGORITHM PPL-ALG-008 — Determine plugin-data retention and disposition

INPUT:
  removal: PluginRemoval
  retention_class: enum(PAYROLL_STATUTORY|OPERATIONAL|CONFIGURATION|TRANSIENT)
  last_business_date: date                // optional
  jurisdiction_months: int                // CFG-021, or the country override
  legal_hold_until: date                  // optional
  contractual_until: date                 // optional
  export_required: bool
  successor_plugin_id: uuid               // optional
OUTPUT:
  retention_until: date
  disposition: enum(EXPORT_AND_RETAIN|RETAIN|TRANSFER_TO_SUCCESSOR|DELETE_AFTER_RETENTION)
  review_date: date

PRECONDITIONS:
  - removal.status = Approved
  - last_business_date is known or the uninstall date is used

POSTCONDITIONS:
  - retention_until is the latest of the class period, jurisdiction minimum, legal hold, and contract
  - no deletion before retention_until and legal-hold release
  - a statutory class always requires export before disposal

CLASS MONTHS (MONTHS_FOR_CLASS):
  - PAYROLL_STATUTORY = 84, CONFIGURATION = 84, OPERATIONAL = 36, TRANSIENT = 12

STEPS:
  1. LET class_months := MONTHS_FOR_CLASS(retention_class)
  2. LET base := last_business_date IF present ELSE removal.executed_on
  3. LET class_date := ADD_MONTHS(base, class_months)
  4. LET jurisdiction_date := ADD_MONTHS(base, jurisdiction_months)
  5. LET retention_until := MAX(class_date, jurisdiction_date, legal_hold_until, contractual_until)
  6. IF successor_plugin_id is present THEN disposition := TRANSFER_TO_SUCCESSOR
     ELSE IF export_required OR retention_class = PAYROLL_STATUTORY THEN
       disposition := EXPORT_AND_RETAIN
     ELSE IF retention_class = TRANSIENT THEN disposition := DELETE_AFTER_RETENTION
     ELSE disposition := RETAIN
  7. LET review_date := retention_until
  8. RETURN retention_until, disposition, review_date

ERRORS:
  - PPL-E-022 if a deletion is requested before retention_until or while a legal hold is active
  - PPL-E-032 if the export is incomplete and the disposition requires export

EXAMPLE:
  last payroll date 2026-06-30; retention class PAYROLL_STATUTORY with 84 months;
  jurisdiction minimum 60 months; legal hold until 2034-01-15; export required
  -> class date 2033-06-30; jurisdiction date 2031-06-30;
     retention_until = MAX(2033-06-30, 2031-06-30, 2034-01-15) = 2034-01-15
  -> disposition EXPORT_AND_RETAIN; review date 2034-01-15
```

## 6. End-to-End Processes

Each process names its trigger, actors, steps, outputs, controls, and business exceptions. Steps are
business decisions, not screen actions.

### 6.1 PPL-PROC-001 — Qualify a vendor and register a plugin

- **Trigger:** A new localization provider wants to supply a payroll plugin, or an existing vendor
  introduces a new plugin.
- **Actors:** Localization Vendor, Payroll Platform Owner, Security and Compliance Reviewer, Payroll
  Platform Administrator.
- **Steps:**
  1. The vendor supplies legal identity, registration country, support contact, security contact,
     support hours, attestation, and licence terms.
  2. The Security and Compliance Reviewer verifies the attestation and records its validity and
     evidence.
  3. The Payroll Platform Owner approves the vendor as `Approved` and records the re-attestation due
     date; otherwise the vendor remains `Provisional` or is `Blocked` with a reason.
  4. The vendor or administrator registers the plugin identity with a unique code, category, country
     list, description, support contact, and security contact.
  5. PPL verifies the code is unused and reserves it; the plugin is `Registered`.
- **Outputs:** Approved vendor, Registered plugin, reserved code, attestation evidence, audit entries.
- **Controls:** PPL-BR-001, PPL-BR-002, PPL-BR-055; vendor cannot approve itself; code never reused.
- **Exceptions:** Duplicate code (PPL-E-001); blocked vendor (PPL-E-002); incomplete identity
  (PPL-E-003).

### 6.2 PPL-PROC-002 — Validate a manifest and certify a version

- **Trigger:** A vendor submits a version and manifest.
- **Actors:** Localization Vendor, Payroll Platform Administrator, Certification Reviewer, Security
  and Compliance Reviewer.
- **Steps:**
  1. PPL validates manifest completeness, format, version syntax, ranges, dependencies, conflicts,
     data access, configuration schema, migration, uninstall, retention, and secret handling.
  2. If the manifest is Invalid, the version remains Received and the vendor must submit a new
     version; released evidence is never edited.
  3. If Valid, PPL assesses compatibility with the payroll platform version, country, interface
     contracts, and script runtime, and resolves the dependency closure for a reference scope.
  4. The Certification Reviewer executes the functional suite and the statutory and payment-file
     fixtures in the sandbox with synthetic or masked data; every declared capability gets a positive
     and a negative test.
  5. The Security and Compliance Reviewer reviews the data-access declaration, core-write and posting
     prohibitions, approval and period-control prohibitions, secret handling, and vendor attestation.
  6. The Certification Reviewer applies PPL-ALG-006 and records Pass, ConditionalPass, or Fail with
     validity, conditions, and recertification date.
  7. On Pass or ConditionalPass, the Payroll Platform Owner and Security and Compliance Reviewer
     approve the version for production under PPL-FR-017.
- **Outputs:** Valid manifest, compatibility assessment, test runs, certification, production
  approval, audit trail.
- **Controls:** PPL-BR-013 to PPL-BR-019; independent reviewer; no production data in sandbox; no
  vendor self-certification.
- **Exceptions:** Invalid manifest (PPL-E-003, PPL-E-004, PPL-E-011); dependency failure (PPL-E-005,
  PPL-E-006); certification failure (PPL-E-012); SoD breach (PPL-E-014).

### 6.3 PPL-PROC-003 — Install and activate a plugin for a scope

- **Trigger:** A Payroll Manager or administrator requests a certified plugin for a legal entity,
  country, or pay group.
- **Actors:** Payroll Platform Administrator, Payroll Manager, Security and Compliance Reviewer,
  Implementation Consultant.
- **Steps:**
  1. PPL confirms the version is Approved, the certification is valid, the assessment is Compatible or
     an approved Conditional, the licence covers the scope, and the package is still published.
  2. The Payroll Manager for the scope approves; a new country, major version, or new restricted read
     also requires the Security and Compliance Reviewer.
  3. PPL creates the installation in status Installed; no payroll capability is active.
  4. The administrator creates and validates the configuration from the certified schema, records
     secret references, and obtains Payroll Manager approval.
  5. The administrator requests activation for a payroll period start outside the freeze, up to the
     scheduling horizon.
  6. PPL resolves the scope against other activations (PPL-ALG-003), registers the declared bindings
     with the payroll platform (EXT-PPL-PYR-01), and records the activation as Scheduled or Active.
  7. At the effective date, PPL confirms the binding and certification and the installation becomes
     Activated; the payroll platform begins executing the declared capabilities.
- **Outputs:** Installation, active configuration, activation, payroll bindings, audit evidence.
- **Controls:** PPL-BR-020 to PPL-BR-025; one active exclusive binding per scope; period-start and
  freeze rules; least-privilege configuration.
- **Exceptions:** Licence issue (PPL-E-023); incompatible assessment (PPL-E-009); overlap
  (PPL-E-015); timing or freeze (PPL-E-016); invalid configuration (PPL-E-018).

### 6.4 PPL-PROC-004 — Upgrade a plugin

- **Trigger:** A newer certified version is available or a supported version approaches end-of-life.
- **Actors:** Payroll Platform Administrator, Implementation Consultant, Payroll Manager, Security
  and Compliance Reviewer, Payroll Platform Owner.
- **Steps:**
  1. PPL assesses impact: breaking changes, migration, dependencies, open runs, dependents,
     configuration changes, obligations, certification, and risk score (PPL-ALG-004).
  2. The required approval authority for the risk band approves; a High-risk upgrade also requires the
     Security and Compliance Reviewer, and a Critical-risk upgrade also requires the Payroll Platform
     Owner.
  3. At the approved window, outside the payroll freeze, PPL records the pre-upgrade snapshot and
     starts execution.
  4. The new version's bindings are registered; the installation becomes Upgraded; the old activation
     ends.
  5. PPL reconciles the migration, if any, by record count and control total against the
     pre-upgrade snapshot (PPL-FR-031).
  6. PPL verifies the upgrade over the configured number of consecutive payroll runs or 14 calendar days
     after the first committed post-upgrade run, whichever comes first.
  7. If verification passes, the upgrade is Completed and the installation returns to Activated; if it
     fails, the upgrade is Failed and a rollback decision is required.
- **Outputs:** Impact assessment, approval, snapshot, executed upgrade, migration reconciliation,
  verification evidence, audit trail.
- **Controls:** PPL-BR-032 to PPL-BR-038; risk-based approval; no upgrade during freeze; no payroll
  result edits.
- **Exceptions:** Incompatible target (PPL-E-009); certification issue (PPL-E-013); version change not
  permitted (PPL-E-019); timing (PPL-E-016); migration loss (PPL-E-032).

### 6.5 PPL-PROC-005 — Roll back an upgrade

- **Trigger:** A post-upgrade defect, security issue, compatibility problem, data-integrity issue, or
  regulatory direction.
- **Actors:** Payroll Manager, Payroll Platform Administrator, Security and Compliance Reviewer,
  Payroll Platform Owner.
- **Steps:**
  1. The requester records the reason and the target prior version.
  2. PPL runs the safety check (PPL-ALG-005): window, historical certification, committed runs,
     statutory filings, migration reversibility, and dependent compatibility.
  3. If unsafe, PPL records SafetyCheckFailed or Rejected and offers a forward-fix plan; no payroll
     result, payslip, journal, or filing is edited.
  4. If safe, the Payroll Manager and, for High or Critical cases, the Security and Compliance Reviewer
     approve the rollback and its data disposition.
  5. PPL executes at a time outside the payroll freeze, restores the prior version's binding, and
     verifies the next payroll run.
  6. The rollback is Completed only when the prior version executes without a critical error; the
     installation returns to Activated.
- **Outputs:** Safety result, approval, data disposition, rollback record, verification evidence.
- **Controls:** PPL-BR-035, PPL-BR-036; no rollback after statutory filing or unreversed committed run;
  window enforced.
- **Exceptions:** Window closed or unsafe (PPL-E-020); migration loss risk (PPL-E-032); control breach
  (PPL-E-027).

### 6.6 PPL-PROC-006 — Suspend, uninstall, and retain a plugin

- **Trigger:** Security advisory, health threshold, certification expiry, vendor suspension, end of
  life, replacement, or business decision to remove.
- **Actors:** Security and Compliance Reviewer, Payroll Platform Administrator, Payroll Manager,
  Payroll Platform Owner, Internal Auditor.
- **Steps:**
  1. For a suspension, PPL records reason, severity, effective time, and open obligations, revokes the
     active binding, and blocks new payroll calculations in scope; an emergency suspension is ratified
     within 24 hours.
  2. Remediation is evidenced and the suspension is lifted with approval, or the plugin moves to
     removal.
  3. For removal, PPL checks for an in-progress payroll run, open obligations, active dependents,
     export requirements, retention class, and licence release.
  4. If blocked, PPL records the blocking condition, owner, and due date; dependents are removed first.
  5. The Payroll Manager, Payroll Platform Owner, and data owner approve; PPL exports where required,
     removes the bindings, sets the retention date, and marks the installation Uninstalled.
  6. At the retention date and after legal-hold release, PPL disposes of or transfers the data with
     evidence.
- **Outputs:** Suspension, lift or removal, export, retention date, deletion or transfer evidence,
  licence release.
- **Controls:** PPL-BR-039 to PPL-BR-044; open obligations block removal; no deletion before retention;
  auditor visibility.
- **Exceptions:** Suspended plugin blocks payroll (PPL-E-024); obligation or dependent blocks removal
  (PPL-E-022); retention or hold blocks deletion (PPL-E-022).

### 6.7 PPL-PROC-007 — Respond to an advisory or end-of-life notice

- **Trigger:** Vendor security notice, internal finding, auditor finding, regulator direction, customer
  report, or support end date approaching.
- **Actors:** Security and Compliance Reviewer, Support Engineer, Payroll Platform Administrator,
  Payroll Manager, Localization Vendor.
- **Steps:**
  1. PPL records the advisory or end-of-life notice with type, severity, affected range, source,
     required action, and deadline, and calculates exposure.
  2. The responsible actor acknowledges within the severity target (4, 24, 72, or 168 hours).
  3. A Critical advisory or a critical health result triggers automatic suspension where configured;
     the Payroll Manager is notified and payroll calculations are blocked for the scope.
  4. The vendor remediates; PPL verifies the fix or the upgrade and reassesses every affected
     installation.
  5. Installations are upgraded, suspended, or uninstalled; the advisory is Remediated and then Closed
     only when every affected installation is addressed with evidence.
  6. For end-of-life, PPL warns at 180 days, requires a dated upgrade plan at 90 days, blocks new
     activation at 30 days, and retires the plugin when no installation remains.
- **Outputs:** Advisory record, exposure report, acknowledgement, suspension or upgrade actions,
  remediation and closure evidence, end-of-life plan.
- **Controls:** PPL-BR-045 to PPL-BR-051; response targets; closure evidence; vendor accountability.
- **Exceptions:** Missed acknowledgement target; unresolved Critical advisory; vendor exit without
  successor.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: **Payroll (PYR)**; its contract is defined in §7.2. Optional peers:
**Payroll Scripting (PSC)**, **Human Resources (HRS)**, **Cash and Bank (CSB)**, and **General Ledger
(GNL)**, plus an external vendor package feed; their contracts are defined in §7.3, and the behavior
when they are absent is defined in §7.7. Every external entity has a local view in §2.2, every
interface has a local contract, stub, and conformance scenarios in §7.8, and every event is defined in
§7.4 and §7.5.

**PPL owns:** the plugin catalog, vendor registry, plugin versions, manifests, capability and
data-access declarations, dependencies, compatibility assessments, licences referenced by the
registry, certifications, test runs, installations, activations, plugin configurations, upgrades,
rollbacks, suspensions, removals, advisories, health assessments, and lifecycle audit trail.

**PPL reads or snapshots:** payroll platform version and extension-point registry, pay groups, legal
entities, payroll run states, script-runtime versions and function contracts, workforce counts,
payment-file contracts, ledger dimension metadata, and vendor package publication status. PPL never
writes these records. It stores identifiers and the values needed as decision evidence.

| Boundary question | This module's answer |
|---|---|
| Who calculates pay? | **Payroll (PYR)**. PPL certifies and activates calculation functions and pay elements but never calculates an employee's gross or net pay. |
| Who approves payroll? | **Payroll (PYR)** owns payroll approval and its segregation of duties. PPL cannot approve, reject, or change a payroll approval, and a plugin that tries to do so is rejected at declaration or runtime. |
| Who posts journals? | **Payroll (PYR)** posts payroll journals through the general ledger. **PPL posts nothing.** It defines no journal, account purpose, posting template, reversal, or accounting period. See §7.6. |
| Who executes payments? | **Payroll (PYR)** or **Cash and Bank (CSB)** executes payments. PPL certifies a payment-file capability's format and control totals but never moves money or sends a bank instruction. |
| Who writes pilot payroll data? | Nobody but **Payroll (PYR)**. PPL permits plugin writes only to the five plugin-owned scopes in §2.5. |
| Who owns the plugin runtime? | **Payroll (PYR)** executes active plugins inside its extension points. PPL governs which version is active, for which scope, from which date, and under which declaration. |
| Who owns employee and bank data? | **Human Resources (HRS)** owns employee master data; **Cash and Bank (CSB)** owns bank and payment data. PPL reads only the declared views and stores no employee or bank master record. |
| What happens with no PYR? | PPL remains a registry, validator, certification harness, and reporting module. It cannot activate a plugin for production. §7.7 defines the mode. |

PPL has **no authority** to write `PayElement`, `EmployeePayData`, `PayrollRun`, `Payslip`,
`TaxProfile`, `SocialInsuranceScheme`, `PaymentInstruction`, `Journal`, `Approval`, `PeriodControl`, or
the payroll audit trail. It also cannot write another module's master data directly; every read is a
local view and every change is a request through a defined interface.

### 7.2 Required Inbound Interfaces

`EXT-PPL-PYR-01` is the only Required peer contract. PPL initiates the registry query and the activation
request; PYR's response is the required inbound contract that makes activation possible. The contract
also carries the execution evidence PPL needs for health assessment.

**Peer error codes.** These codes are defined locally as the receiving peer's business errors. They do
not require another specification.

| Code | Local meaning |
|---|---|
| `EXT-PPL-PYR-101` | The extension point is unknown or not available in the current platform version. |
| `EXT-PPL-PYR-102` | The extension-point contract version is not supported. |
| `EXT-PPL-PYR-103` | The legal entity, pay group, or payroll period is unknown or not open. |
| `EXT-PPL-PYR-104` | Another active binding already owns the exclusive binding key in the scope. |
| `EXT-PPL-PYR-105` | Payroll is in a freeze, the run is in progress, or the period is closed. |
| `EXT-PPL-PYR-106` | The requested capability attempts a core write, posting, approval, or period operation. |
| `EXT-PPL-PYR-107` | The approval reference is missing, invalid, or not authorized for the scope. |
| `EXT-PPL-PYR-108` | The activation request is a duplicate; the original result is returned. |
| `EXT-PPL-PYR-109` | The payroll registry is unavailable. |
| `EXT-PPL-PYR-110` | The activation identifier was reused with a different payload. |

#### EXT-PPL-PYR-01 — Payroll extension-point registry and activation (v1.0.0)

- **Direction:** Required peer contract, bidirectional request/response. PPL → PYR for
  `describeRegistry` and `registerActivation`; PYR → PPL for the response, the binding reference, and
  execution evidence. The inbound response is what this section defines as Required.
- **Dependency:** Required.
- **Owner:** Payroll (PYR) owns the extension-point registry, the binding record, and execution.
- **Purpose:** Let PPL discover the platform's extension points and scopes, register an effective-dated
  activation for a certified plugin version, and receive the execution evidence needed to assess
  health and verify an upgrade or rollback.
- **Trigger:** Compatibility assessment, activation, upgrade, rollback, suspension, uninstall, and
  each payroll period's health assessment.
- **Request contract (`describeRegistry`):**

```json
{
  "request_type": "describeRegistry",
  "request_id": "uuid",
  "platform_version": "12.3.0",
  "country_code": "AE",
  "as_of_date": "2026-12-07"
}
```

- **Response contract (`describeRegistry`):**

```json
{
  "request_id": "uuid",
  "platform_version": "12.3.0",
  "registry_version": "3.1.0",
  "extension_points": [
    {"code": "PAY_ELEMENT", "contract_version": "2.0.0", "exclusive": true,
     "allowed_data_access": ["PAY_ELEMENT_DEFINITION", "PLUGIN_CALCULATION_OUTPUT"]},
    {"code": "PAYMENT_FILE", "contract_version": "1.4.0", "exclusive": true,
     "allowed_data_access": ["PAYROLL_RESULT", "PAY_GROUP", "PLUGIN_FILE_REGISTER"]}
  ],
  "pay_groups": [
    {"pay_group_id": "uuid", "code": "PG-100-SALES", "legal_entity_id": "uuid",
     "country_code": "AE", "currency": "AED", "pay_frequency": "MONTHLY",
     "period_pattern": "CALENDAR_MONTH", "status": "Active"}
  ],
  "payroll_run_states": [
    {"pay_group_id": "uuid", "period_start": "2026-12-01", "period_end": "2026-12-31",
     "status": "Open"}
  ]
}
```

- **Request contract (`registerActivation`):**

```json
{
  "request_type": "registerActivation",
  "request_id": "uuid",
  "activation_id": "uuid",
  "installation_id": "uuid",
  "plugin_code": "acme.ae.payroll.core",
  "plugin_version": "4.2.0",
  "certification_reference": "CERT-2026-0042",
  "scope": {"scope_type": "LEGAL_ENTITY", "country_code": "AE",
            "legal_entity_id": "uuid", "pay_group_id": null},
  "effective_from": "2026-05-01",
  "effective_to": null,
  "binding_keys": ["PAY_ELEMENT:AE_EOSB_ACCRUAL", "STATUTORY_REPORT:AE_WPS_FILE"],
  "configuration_reference": "uuid",
  "approval_reference": "APR-2026-0187"
}
```

- **Response contract (`registerActivation`):**

```json
{
  "request_id": "uuid",
  "activation_id": "uuid",
  "status": "Accepted",
  "binding_reference": "PYR-BIND-2026-000431",
  "registered_bindings": ["PAY_ELEMENT:AE_EOSB_ACCRUAL", "STATUTORY_REPORT:AE_WPS_FILE"],
  "warnings": [],
  "errors": []
}
```

- **Success result:** `status = Accepted` with a stable `binding_reference`; the activation may
  become Active on its effective date.
- **Business errors:** `EXT-PPL-PYR-101` to `EXT-PPL-PYR-109` as registered above, mapped to the PPL
  error that is shown to the actor: 101/102 → PPL-E-009; 103 → PPL-E-003; 105 → PPL-E-016; 104 → PPL-E-015;
  106 → PPL-E-010; 107 → PPL-E-014; 108 → the original result with no error; 109 → the §7.7 no-PYR degraded-mode message, with no local error; 110 → PPL-E-003.
- **Idempotency:** `activation_id` is the idempotency key. A replay returns the original
  `binding_reference` and `Accepted` status with `EXT-PPL-PYR-108` in `warnings`; no second binding is
  created. A changed payload for the same `activation_id` is rejected with `EXT-PPL-PYR-110`.
- **Timing:** The registry is queried before compatibility assessment and again immediately before
  activation. Activation registration occurs before the effective date and before payroll calculates
  the first period. If PYR rejects, the activation remains Scheduled or is Revoked and the installation
  does not become Activated.
- **Execution evidence (`executionEvidence` operation, PYR → PPL):** PYR returns, per activation and
  payroll period, execution counts, error counts, critical error counts, and error classifications. PPL uses this evidence in
  PPL-ALG-007. Evidence is retained for the certification and health records.

```json
{
  "activation_id": "uuid",
  "binding_reference": "PYR-BIND-2026-000431",
  "period_start": "2026-05-01",
  "period_end": "2026-05-31",
  "execution_count": 4800,
  "error_count": 12,
  "critical_error_count": 0,
  "error_classifications": [
    {"code": "VALIDATION_REJECTED", "count": 8},
    {"code": "REPORT_OUTPUT_MISMATCH", "count": 4}
  ]
}
```
- **Standalone stub:** A local registry stub exposes the seven extension-point types with contract
  version `1.0.0`, two legal entities (`LE-100` AE, `LE-200` SA), pay groups `PG-100-SALES` and
  `PG-200-OPS`, monthly open periods, and an empty binding register. It accepts a valid registration,
  returns a deterministic `PYR-BIND-<hash>` reference, rejects duplicate exclusive bindings, unknown
  scopes, core-write capabilities, and freeze states.
- **Conformance scenarios:**
  1. Registry query for AE returns the seven extension points and the AE pay group -> PPL stores
     `registry_version = 3.1.0`.
  2. Valid activation for `LE-100` from 2026-05-01 -> Accepted with a binding reference; replay
     returns the same reference and no second binding.
  3. Second activation for the same exclusive binding key and overlapping period -> rejected with
     `EXT-PPL-PYR-104` / PPL-E-015.
  4. Activation during a Calculated run -> rejected with `EXT-PPL-PYR-105` / PPL-E-016; installation
     remains Installed.
  5. Activation requesting a core write -> rejected with `EXT-PPL-PYR-106` / PPL-E-010.

### 7.3 Provided Outbound Interfaces

All interfaces in this section are **Optional**. Each is versioned `1.0.0`. PPL must pass its own
acceptance suite against the stub before the peer exists. Absence never prevents registration,
manifest validation, certification of non-dependent capabilities, reporting, or audit.

**Peer error codes.**

| Code | Local meaning |
|---|---|
| `EXT-PPL-PSC-201` | The script-runtime version is outside the declared range. |
| `EXT-PPL-PSC-202` | A declared function contract is unknown or unsupported. |
| `EXT-PPL-PSC-203` | The script runtime is suspended or unavailable. |
| `EXT-PPL-HRS-301` | The workforce scope is unknown. |
| `EXT-PPL-HRS-302` | The workforce count is not available for the as-of date. |
| `EXT-PPL-CSB-401` | The payment-file format is unknown. |
| `EXT-PPL-CSB-402` | The payment-file format is retired or not effective. |
| `EXT-PPL-GNL-501` | A declared ledger dimension does not exist. |
| `EXT-PPL-GNL-502` | A declared ledger dimension is inactive on the date. |
| `EXT-PPL-VENDOR-601` | The vendor package reference is not found. |
| `EXT-PPL-VENDOR-602` | The package checksum does not match the published evidence. |
| `EXT-PPL-VENDOR-603` | The vendor has withdrawn the package. |

#### EXT-PPL-PSC-01 — Script-runtime contract lookup (v1.0.0)

- **Direction:** Outbound request, PPL → PSC; response PSC → PPL.
- **Dependency:** Optional.
- **Owner:** PSC owns the runtime version and function contracts; PPL owns the plugin declaration.
- **Purpose:** Confirm that a plugin's declared calculation functions exist, have compatible contract
  versions, and run on an available script runtime.
- **Trigger:** Certification or activation of a version declaring `CALCULATION_FUNCTION`.
- **Request:**

```json
{
  "request_id": "uuid",
  "plugin_code": "acme.ae.payroll.core",
  "plugin_version": "4.2.0",
  "required_runtime_range": ">=3.0.0 <4.0.0",
  "function_contracts": [
    {"function_code": "AE_EOSB_MONTHLY", "contract_version": "1.2.0"}
  ]
}
```

- **Response:**

```json
{
  "request_id": "uuid",
  "runtime_version": "3.4.1",
  "status": "Active",
  "compatible": true,
  "unsupported_functions": [],
  "errors": []
}
```

- **Success result:** `compatible = true` and the runtime version is recorded on the certification.
- **Business errors:** `EXT-PPL-PSC-201` → PPL-E-009; `EXT-PPL-PSC-202` → PPL-E-012;
  `EXT-PPL-PSC-203` → the §7.7 PSC degraded-mode message, with no local error.
- **Idempotency:** Read-only; repeating the request returns the current result and has no side effect.
- **Timing:** Before certification decision and immediately before activation.
- **Standalone stub:** Returns runtime `3.4.1`, status Active, and compatibility for contract versions
  `1.0.0`, `1.1.0`, and `1.2.0`; any other version is unsupported.
- **Conformance scenarios:**
  1. Declared range `>=3.0.0 <4.0.0` and contract 1.2.0 -> compatible.
  2. Declared range `>=4.0.0` -> `EXT-PPL-PSC-201` and no certification.
  3. Unknown function contract -> `EXT-PPL-PSC-202`, capability not certified.

#### EXT-PPL-HRS-01 — Workforce scope count (v1.0.0)

- **Direction:** Outbound request, PPL → HRS; response HRS → PPL.
- **Dependency:** Optional.
- **Owner:** HRS owns headcount; PPL uses the count for impact and licence reconciliation.
- **Purpose:** Obtain the active employee count for a scope to estimate upgrade and advisory impact and
  to reconcile licence usage.
- **Trigger:** Upgrade impact assessment, advisory exposure, monthly licence reconciliation.
- **Request:**

```json
{"request_id": "uuid", "scope": {"scope_type": "PAY_GROUP", "country_code": "AE",
 "legal_entity_id": "uuid", "pay_group_id": "uuid"}, "as_of_date": "2026-12-07"}
```

- **Response:**

```json
{"request_id": "uuid", "active_employee_count": 250, "as_of_date": "2026-12-07",
 "source": "HRS", "errors": []}
```

- **Success result:** A positive count with `source = HRS`.
- **Business errors:** `EXT-PPL-HRS-301` → PPL-E-003; `EXT-PPL-HRS-302` → manual count required.
- **Idempotency:** Read-only; same scope and date return the same count.
- **Timing:** Before an impact assessment and during monthly reconciliation.
- **Standalone stub:** Returns 250 for `PG-100-SALES`, 80 for `PG-200-OPS`, and `EXT-PPL-HRS-302` for
  any other scope.
- **Conformance scenarios:**
  1. Known scope -> 250 with source HRS.
  2. Unknown scope -> `EXT-PPL-HRS-301`; impact assessment requires a manual count.
  3. Count unavailable -> `EXT-PPL-HRS-302`; assessment proceeds with `source = MANUAL` and a warning.

#### EXT-PPL-CSB-01 — Payment-file contract lookup (v1.0.0)

- **Direction:** Outbound request, PPL → CSB; response CSB → PPL.
- **Dependency:** Optional.
- **Owner:** CSB owns the accepted bank-file contract; PPL certifies the plugin's output against it.
- **Purpose:** Confirm the format version, required fields, and control totals that a payment-file
  capability must produce.
- **Trigger:** Certification or activation of a `PAYMENT_FILE` capability.
- **Request:**

```json
{"request_id": "uuid", "format_code": "AE_WPS_V2", "country_code": "AE",
 "as_of_date": "2026-12-07"}
```

- **Response:**

```json
{"request_id": "uuid", "format_code": "AE_WPS_V2", "format_version": "2.1",
 "status": "Active",
 "required_fields": ["establishment_id", "employee_id", "iban", "basic_wage", "net_pay"],
 "control_totals": ["employee_count", "total_gross", "total_net"],
 "effective_from": "2026-01-01", "errors": []}
```

- **Success result:** Active contract returned; the version is snapshotted on the certification.
- **Business errors:** `EXT-PPL-CSB-401` → PPL-E-009; `EXT-PPL-CSB-402` → PPL-E-018.
- **Idempotency:** Read-only.
- **Timing:** Before certification of a payment-file capability and before activation.
- **Standalone stub:** Returns `AE_WPS_V2` version 2.1, the five required fields, and the three control
  totals; any other format returns `EXT-PPL-CSB-401`.
- **Conformance scenarios:**
  1. `AE_WPS_V2` -> active contract returned.
  2. Unknown format -> `EXT-PPL-CSB-401`; certification cannot pass.
  3. Retired format -> `EXT-PPL-CSB-402`; activation blocked.

#### EXT-PPL-GNL-01 — Ledger dimension lookup (v1.0.0)

- **Direction:** Outbound request, PPL → GNL; response GNL → PPL.
- **Dependency:** Optional.
- **Owner:** GNL owns dimensions and accounts; PPL reads metadata only.
- **Purpose:** Validate the dimensions a read-only `DATA_VIEW` capability declares; never read balances
  and never post.
- **Trigger:** Certification or activation of a `DATA_VIEW` capability that reads ledger dimensions.
- **Request:**

```json
{"request_id": "uuid", "dimension_codes": ["COST_CENTER", "PROJECT"],
 "as_of_date": "2026-12-07"}
```

- **Response:**

```json
{"request_id": "uuid", "dimensions": [
  {"dimension_code": "COST_CENTER", "name": "Cost center", "status": "Active",
   "effective_from": "2025-01-01", "effective_to": null}
 ], "errors": []}
```

- **Success result:** Every requested dimension is Active on the date.
- **Business errors:** `EXT-PPL-GNL-501` → PPL-E-009; `EXT-PPL-GNL-502` → PPL-E-009.
- **Idempotency:** Read-only.
- **Timing:** Before certification or activation of the data view.
- **Standalone stub:** Returns `COST_CENTER` and `PROJECT` as Active; any other code is unknown.
- **Conformance scenarios:**
  1. Known active dimensions -> validation passes.
  2. Unknown dimension -> `EXT-PPL-GNL-501`; data-view capability not certified.
  3. Inactive dimension -> `EXT-PPL-GNL-502`; activation blocked for that capability.

#### EXT-PPL-VENDOR-01 — Vendor package publication lookup (v1.0.0)

- **Direction:** Outbound request, PPL → external vendor feed or manual upload; response feed → PPL.
- **Dependency:** Optional external.
- **Owner:** The vendor or its package feed; PPL records the evidence.
- **Purpose:** Confirm that the submitted package is published, current, and matches its checksum and
  attestation.
- **Trigger:** Version submission, installation, and periodic version-drift review.
- **Request:**

```json
{"request_id": "uuid", "plugin_code": "acme.ae.payroll.core", "version": "4.2.0",
 "checksum": "9f2c...64-hex"}
```

- **Response:**

```json
{"request_id": "uuid", "status": "PUBLISHED", "published_on": "2026-11-20T09:00:00+04:00",
 "attestation_reference": "ATT-ACME-2026-0042", "errors": []}
```

- **Success result:** `PUBLISHED` with matching checksum and attestation.
- **Business errors:** `EXT-PPL-VENDOR-601` → PPL-E-025; `EXT-PPL-VENDOR-602` → PPL-E-025;
  `EXT-PPL-VENDOR-603` → PPL-E-029.
- **Idempotency:** Read-only; the same version and checksum return the same publication evidence.
- **Timing:** At submission and immediately before installation.
- **Standalone stub:** A local package fixture returns `PUBLISHED` for `4.2.0` with checksum
  `9f2c...`; `WITHDRAWN` for `4.0.1`; `SUPERSEDED` for `4.1.0`.
- **Conformance scenarios:**
  1. Published version with matching checksum -> accepted.
  2. Checksum mismatch -> `EXT-PPL-VENDOR-602` / PPL-E-025; no installation.
  3. Withdrawn package -> `EXT-PPL-VENDOR-603` / PPL-E-029; no new installation.

### 7.4 Published Events

All events are business facts in the past tense. The ordering key is `legal_entity_id` when the event
concerns a scope, otherwise `plugin_id`. The idempotency key is `event_id`; a consumer must apply an
event once. Events never carry secrets, unmasked employee identifiers, or payroll amounts beyond
operational totals. Version `1.0.0`.

| Event | Trigger | Primary consumers |
|---|---|---|
| `evt.ppl.plugin.registered` | Plugin identity registered | Reporting, procurement |
| `evt.ppl.plugin.validated` | Manifest validated | Certification, reporting |
| `evt.ppl.plugin.certified` | Certification decision recorded | Approval, reporting |
| `evt.ppl.plugin.approved` | Version approved for production | Installation, reporting |
| `evt.ppl.plugin.activated` | Activation becomes Active | Payroll (PYR), reporting |
| `evt.ppl.plugin.suspended` | Suspension becomes Active | Payroll (PYR), support, reporting |
| `evt.ppl.plugin.resumed` | Suspension lifted | Payroll (PYR), reporting |
| `evt.ppl.plugin.upgraded` | Upgrade verification passes | Payroll (PYR), reporting |
| `evt.ppl.plugin.rolled_back` | Rollback verification passes | Payroll (PYR), reporting |
| `evt.ppl.plugin.uninstalled` | Removal executed | Payroll (PYR), reporting, licence |
| `evt.ppl.advisory.published` | Advisory published | Security, support, Payroll (PYR) |
| `evt.ppl.plugin.retired` | Plugin catalog retired | Reporting, procurement |

```json
{
  "event": "evt.ppl.plugin.registered",
  "version": "1.0.0",
  "trigger": "A Plugin is committed in status Registered",
  "key": "plugin_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "plugin_id": "uuid",
    "plugin_code": "acme.ae.payroll.core",
    "vendor_id": "uuid",
    "country_codes": ["AE"],
    "registered_on": "2026-12-07"
  }
}
```

```json
{
  "event": "evt.ppl.plugin.validated",
  "version": "1.0.0",
  "trigger": "A manifest is committed in status Valid",
  "key": "plugin_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "plugin_id": "uuid",
    "version_id": "uuid",
    "version": "4.2.0",
    "manifest_status": "Valid",
    "validated_on": "2026-12-07"
  }
}
```

```json
{
  "event": "evt.ppl.plugin.certified",
  "version": "1.0.0",
  "trigger": "A certification decision Pass or ConditionalPass is recorded",
  "key": "plugin_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "certification_id": "uuid",
    "version_id": "uuid",
    "plugin_id": "uuid",
    "decision": "ConditionalPass",
    "valid_from": "2026-12-07",
    "valid_to": "2027-06-07",
    "capability_coverage_percent": "100.00"
  }
}
```

```json
{
  "event": "evt.ppl.plugin.approved",
  "version": "1.0.0",
  "trigger": "A plugin version is committed in status Approved",
  "key": "plugin_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "plugin_id": "uuid",
    "version_id": "uuid",
    "version": "4.2.0",
    "certification_id": "uuid",
    "approved_by": "actor-id",
    "approved_on": "2026-12-07"
  }
}
```

```json
{
  "event": "evt.ppl.plugin.activated",
  "version": "1.0.0",
  "trigger": "An activation is committed in status Active",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "activation_id": "uuid",
    "installation_id": "uuid",
    "plugin_id": "uuid",
    "plugin_version": "4.2.0",
    "scope": {"scope_type": "LEGAL_ENTITY", "country_code": "AE", "legal_entity_id": "uuid"},
    "effective_from": "2026-05-01",
    "binding_keys": ["PAY_ELEMENT:AE_EOSB_ACCRUAL", "STATUTORY_REPORT:AE_WPS_FILE"],
    "pr_binding_reference": "PYR-BIND-2026-000431",
    "activated_by": "actor-id"
  }
}
```

```json
{
  "event": "evt.ppl.plugin.suspended",
  "version": "1.0.0",
  "trigger": "A suspension is committed in status Active and the binding is revoked",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "suspension_id": "uuid",
    "installation_id": "uuid",
    "plugin_id": "uuid",
    "legal_entity_id": "uuid",
    "reason_code": "SECURITY_ADVISORY",
    "severity": "Critical",
    "effective_from": "2026-12-07T10:00:00+04:00",
    "open_obligation_count": 1
  }
}
```

```json
{
  "event": "evt.ppl.plugin.resumed",
  "version": "1.0.0",
  "trigger": "A suspension is lifted and a new activation is effective",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "suspension_id": "uuid",
    "installation_id": "uuid",
    "legal_entity_id": "uuid",
    "new_activation_id": "uuid",
    "resumed_on": "2026-12-12T09:00:00+04:00"
  }
}
```

```json
{
  "event": "evt.ppl.plugin.upgraded",
  "version": "1.0.0",
  "trigger": "An upgrade is committed in status Completed",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "upgrade_id": "uuid",
    "installation_id": "uuid",
    "plugin_id": "uuid",
    "legal_entity_id": "uuid",
    "from_version": "4.1.0",
    "to_version": "4.2.0",
    "executed_on": "2026-04-28T21:00:00+04:00",
    "verification_status": "Passed"
  }
}
```

```json
{
  "event": "evt.ppl.plugin.rolled_back",
  "version": "1.0.0",
  "trigger": "A rollback is committed in status Completed",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "rollback_id": "uuid",
    "upgrade_id": "uuid",
    "installation_id": "uuid",
    "legal_entity_id": "uuid",
    "from_version": "4.2.0",
    "to_version": "4.1.0",
    "reason_code": "DEFECT",
    "executed_on": "2026-05-05T20:00:00+04:00"
  }
}
```

```json
{
  "event": "evt.ppl.plugin.uninstalled",
  "version": "1.0.0",
  "trigger": "A removal is committed in status Executed",
  "key": "legal_entity_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "removal_id": "uuid",
    "installation_id": "uuid",
    "plugin_id": "uuid",
    "legal_entity_id": "uuid",
    "plugin_version": "4.1.0",
    "data_disposition": "EXPORT_AND_RETAIN",
    "retention_until": "2033-06-30"
  }
}
```

```json
{
  "event": "evt.ppl.advisory.published",
  "version": "1.0.0",
  "trigger": "A PluginAdvisory is committed in status Open",
  "key": "plugin_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "advisory_id": "uuid",
    "advisory_code": "PPL-ADV-2026-0007",
    "plugin_id": "uuid",
    "severity": "Critical",
    "type": "SECURITY",
    "affected_version_range": ">=4.0.0 <4.2.1",
    "affected_installation_count": 7,
    "remediation_deadline": "2026-12-14"
  }
}
```

```json
{
  "event": "evt.ppl.plugin.retired",
  "version": "1.0.0",
  "trigger": "A Plugin is committed in status Retired",
  "key": "plugin_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "plugin_id": "uuid",
    "plugin_code": "acme.ae.payroll.core",
    "retired_on": "2027-12-31"
  }
}
```

### 7.5 Consumed Events

PPL consumes payroll run events to know when a run is frozen, when execution evidence is available for
health assessment, and when a post-upgrade or post-rollback verification run has committed. Payload
fields below are the local contract.

| Event | Producer | Trigger | PPL behavior |
|---|---|---|---|
| `evt.pyr.run.calculated` | Payroll (PYR) | A payroll run is calculated | Records execution evidence for the pay group and period; marks the change-freeze window open; does not change plugin state |
| `evt.pyr.run.approved` | Payroll (PYR) | A payroll run is approved | Keeps the freeze open; blocks activation, upgrade, rollback, and configuration changes for the scope |
| `evt.pyr.run.committed` | Payroll (PYR) | A payroll run is committed and posted | Counts a verification run; records execution evidence; the freeze remains until payment or period close |
| `evt.pyr.run.reversed` | Payroll (PYR) | A payroll run is reversed | Marks the related verification evidence as reversed; a rollback safety check must be re-run |

```json
{
  "event": "evt.pyr.run.calculated",
  "version": "1.0.0",
  "key": "legal_entity_id",
  "payload": {
    "event_id": "uuid",
    "payroll_run_id": "uuid",
    "pay_group_id": "uuid",
    "legal_entity_id": "uuid",
    "period_start": "2026-05-01",
    "period_end": "2026-05-31",
    "gross_total": {"amount": "1250000.00", "currency": "AED"},
    "net_total": {"amount": "1175000.00", "currency": "AED"},
    "calculated_at": "2026-05-03T08:00:00+04:00"
  }
}
```

```json
{
  "event": "evt.pyr.run.approved",
  "version": "1.0.0",
  "key": "legal_entity_id",
  "payload": {
    "event_id": "uuid",
    "payroll_run_id": "uuid",
    "pay_group_id": "uuid",
    "legal_entity_id": "uuid",
    "approved_by": "actor-id",
    "approved_at": "2026-05-03T14:00:00+04:00"
  }
}
```

```json
{
  "event": "evt.pyr.run.committed",
  "version": "1.0.0",
  "key": "legal_entity_id",
  "payload": {
    "event_id": "uuid",
    "payroll_run_id": "uuid",
    "pay_group_id": "uuid",
    "legal_entity_id": "uuid",
    "journal_id": "uuid",
    "pay_date": "2026-05-25",
    "net_total": {"amount": "1175000.00", "currency": "AED"},
    "committed_at": "2026-05-24T18:00:00+04:00"
  }
}
```

```json
{
  "event": "evt.pyr.run.reversed",
  "version": "1.0.0",
  "key": "legal_entity_id",
  "payload": {
    "event_id": "uuid",
    "payroll_run_id": "uuid",
    "pay_group_id": "uuid",
    "legal_entity_id": "uuid",
    "reversal_journal_id": "uuid",
    "reason": "POST_UPGRADE_DEFECT",
    "reversed_at": "2026-05-18T11:00:00+04:00"
  }
}
```

**Duplicate, out-of-order, and unknown events.** A duplicate `event_id` is ignored and no second
assessment, freeze, or verification is created. An event older than the latest event for the same
`payroll_run_id` is ignored for state, but its evidence is retained. An event for an unknown pay group
or plugin scope is recorded as unapplied and raised in reconciliation; it does not create a scope.
Unknown optional fields are ignored. An unknown event name is logged and ignored.

### 7.6 General Ledger Posting Contract

#### 7.6.1 No posting by this module

**PPL does not post journals.** It creates no journal entry, no journal line, no debit or credit, no
account purpose, no posting template, no reversal, no accounting period selection, no rounding
residual, and no `source_event_id` for a ledger. It has no journal JSON schema and maps to no chart of
accounts. No plugin activated through PPL may post a journal either: a capability that declares
posting is rejected at manifest validation with PPL-E-010, and a runtime attempt is a control breach
under PPL-E-027.

| Business event | Accounting consequence | PPL action | Posting owner |
|---|---|---|---|
| Plugin activation or upgrade | None by itself; a plugin's statutory or pay-element output may later affect payroll cost | Register or change the extension-point binding | Payroll (PYR) when it calculates and commits pay; GNL when it accepts the payroll journal |
| Statutory report or payment file produced by a plugin | No journal; the report or file is an operational and statutory output | Record the capability, output register, and control totals as plugin data | Payroll (PYR) owns payroll postings; Cash and Bank (CSB) owns payment execution |
| Plugin suspension or uninstall | No journal; future payroll may lose a capability | Withdraw bindings and record obligations | Payroll (PYR) and GNL own any resulting payroll adjustment |
| Plugin configuration change | No journal; parameter values affect future plugin behavior only | Record the configuration and approval | Payroll (PYR) owns payroll; GNL owns ledger effects |
| Certification or advisory | No journal | Record evidence and exposure | None |

#### 7.6.2 What PPL exports instead of a journal

PPL exports governance evidence, not money:

| Export | Content | Consumer | Accounting content |
|---|---|---|---|
| Extension-point binding | Activation, plugin code, version, scope, effective dates, binding keys, approval reference | Payroll (PYR) | **None.** No account, amount, currency, debit, credit, journal, or posting date. |
| Certification evidence | Version, test totals, coverage, decision, validity, conditions, data-access review | Payroll Platform Owner, auditor | **None.** Fixture amounts are test data and are never posted. |
| Configuration metadata | Parameter codes, values where non-secret, effective dates, approval, checksum | Payroll (PYR) and auditor | **None.** No monetary ledger amount is derived by PPL. |
| Health and advisory evidence | Execution counts, error rates, affected installations, remediation status | Support, Payroll Manager, auditor | **None.** |
| Removal and retention evidence | Export reference, retention date, disposition, deletion evidence | Auditor, data owner | **None.** |

#### 7.6.3 Period, reversal, rounding, idempotency, and rejection

- **Accounting period:** PPL has no ledger period and never selects, opens, closes, or reopens one. Its
  operational calendar is the payroll period and payroll freeze received from Payroll (PYR).
- **Reversal:** PPL does not reverse journals. Reversing a payroll run is Payroll's decision and
  process; PPL only records that the run was reversed for its rollback safety check.
- **Rounding:** PPL rounds certification fixture amounts to the currency minor unit for comparison
  (PPL-CALC-002). It produces no journal rounding residual because it produces no journal.
- **Idempotency:** Activation is idempotent by `activation_id`; upgrade by `upgrade_id`; rollback by
  `rollback_id`; removal by `removal_id`; advisory by `advisory_code`. Replaying any lifecycle request
  returns the original result and creates no second business effect.
- **Rejection:** When Payroll (PYR) rejects a binding, PPL keeps the activation request, records the
  peer error mapped to a PPL error, leaves the installation not Activated, and allows a corrected
  request. No journal, payroll result, or approval is created, changed, or reversed by PPL.

### 7.7 Standalone and Degraded Modes

Payroll (PYR) is Required, so PPL cannot activate a plugin for production without it. All other peers
are Optional and every mode below is production-allowed, with the stated limitation. In every mode
PPL informs the actor in business terms, retains the data needed to complete the interaction later, and
never creates a shadow plugin, a manual binding, or a substitute posting.

| Peer absent | Capability lost | What still works | Actor message | Retained for later | Production allowed |
|---|---|---|---|---|---|
| **Payroll (PYR)** | Platform registry, compatibility assessment against a live platform, production activation, execution evidence, health assessment, upgrade and rollback binding | Plugin registration, manifest validation, dependency and conflict analysis against a declarative registry fixture, certification sandbox, approval, reporting, audit, retention planning | "Payroll is not connected. Plugins can be registered, validated, certified, and reported, but no plugin can be activated for production." | Registration, manifests, certification evidence, compatibility assessments with the fixture version, pending activation requests | **No** — activation and production use are blocked; development and certification are allowed |
| **Payroll Scripting (PSC)** | Certification and activation of `CALCULATION_FUNCTION` capabilities; script-runtime compatibility | All other capability types, registry, certification, activation, upgrade, rollback, reporting; plugins with no calculation function operate normally | "The script runtime is not connected. Calculation functions cannot be certified or activated; other plugin capabilities continue." | Function declarations, contract versions, certification test results; the capability is marked degraded and cannot be activated | Yes, with the calculation-function capability unavailable |
| **Human Resources (HRS)** | Automated workforce counts for impact, advisory exposure, and licence reconciliation | Impact assessment, licence verification, and reports using a manual count entered by the Payroll Manager and marked `MANUAL` | "Headcount is not available from HRS. Enter the count manually; reports will mark it as manual." | The manual count, its as-of date, the entering actor, and the scope; replaced automatically when HRS returns | Yes |
| **Cash and Bank (CSB)** | Automated payment-file contract lookup | Payment-file certification against the bank's written format contract attached to the evidence, plus Payroll Manager attestation that the bank accepted the file; all other capabilities continue | "The bank contract service is not connected. Payment-file certification uses the attached bank contract and requires your acceptance attestation." | The written contract, format version, required fields, control totals, attestation, and acceptance evidence | Yes, with conditional certification for the payment-file capability |
| **General Ledger (GNL)** | Certification and activation of a `DATA_VIEW` capability that reads ledger dimensions | All other capability types; PPL never posts, so no posting capability is lost | "The ledger is not connected. Data views that read ledger dimensions cannot be certified or activated; other capabilities continue." | Dimension declarations, validation requests, and the unsupported-capability finding | Yes, with the ledger-dimension data view unavailable |
| **Vendor package feed** | Automated package publication and withdrawal check | Manual upload of the package with checksum, attestation reference, and uploading actor; the source is marked `MANUAL` and the package is rechecked before installation where possible | "The vendor feed is not connected. Upload the package evidence manually; the source will be recorded as manual." | Package reference, checksum, attestation, uploader, and time; a later feed check can confirm or withdraw it | Yes, with manual package evidence |

**No-peer mode.** With no PYR, PPL is a complete registry, validator, certification harness, and
reporting module, but it cannot activate a plugin for production. With PYR present and all optional
peers absent, PPL continues to govern plugins; only the optional capabilities in the table are
degraded, and those degradations are visible on the affected installation, certification, and report.

### 7.8 Contract Test Scenarios

Every interface and event is accepted against its stub. The table is the minimum acceptance suite;
scenario IDs are referenced by certification evidence where relevant.

| ID | Interface or event | Scenario | Expected result |
|---|---|---|---|
| CT-01 | EXT-PPL-PYR-01 | Registry query for AE on 2026-12-07 | Declared extension points, `registry_version = 3.1.0`, and AE pay groups returned |
| CT-02 | EXT-PPL-PYR-01 | Valid activation for `LE-100` from 2026-05-01 | `Registered` with a binding reference; installation may become Activated |
| CT-03 | EXT-PPL-PYR-01 | Replay of the same `activation_id` | Original binding reference returned; no second binding; no duplicate event |
| CT-04 | EXT-PPL-PYR-01 | Second activation for the same exclusive binding key | Rejected with `EXT-PPL-PYR-104` / PPL-E-015; neither binding changes |
| CT-05 | EXT-PPL-PYR-01 | Activation while a run is Calculated | Rejected with `EXT-PPL-PYR-105` / PPL-E-016; installation remains Installed |
| CT-06 | EXT-PPL-PYR-01 | Activation requesting `PAY_ELEMENT_MASTER` write | Rejected with `EXT-PPL-PYR-106` / PPL-E-010; no write |
| CT-07 | EXT-PPL-PSC-01 | Runtime 3.4.1, range `>=3.0.0 <4.0.0`, contract 1.2.0 | Compatible; certification may pass |
| CT-08 | EXT-PPL-PSC-01 | Runtime 2.8.0, range `>=3.0.0` | `EXT-PPL-PSC-201`; calculation capability not certified |
| CT-09 | EXT-PPL-PSC-01 | Unknown function contract | `EXT-PPL-PSC-202`; capability not certified |
| CT-10 | EXT-PPL-HRS-01 | Count for `PG-100-SALES` on 2026-12-07 | 250, source HRS |
| CT-11 | EXT-PPL-HRS-01 | Count unavailable | `EXT-PPL-HRS-302`; manual count accepted and marked MANUAL |
| CT-12 | EXT-PPL-CSB-01 | `AE_WPS_V2` lookup | Active contract version 2.1, five required fields, three control totals |
| CT-13 | EXT-PPL-CSB-01 | Retired format lookup | `EXT-PPL-CSB-402`; payment-file activation blocked |
| CT-14 | EXT-PPL-GNL-01 | `COST_CENTER` and `PROJECT` active | Both valid; data-view capability may certify |
| CT-15 | EXT-PPL-GNL-01 | Inactive dimension | `EXT-PPL-GNL-502`; data-view capability not certified |
| CT-16 | EXT-PPL-VENDOR-01 | `4.2.0` published with matching checksum | `PUBLISHED`; installation permitted |
| CT-17 | EXT-PPL-VENDOR-01 | `4.0.1` withdrawn | `EXT-PPL-VENDOR-603` / PPL-E-029; no new installation |
| CT-18 | `evt.ppl.plugin.registered` | Same event delivered twice | Applied once by `event_id`; one catalog entry |
| CT-19 | `evt.ppl.plugin.activated` | Activation event arrives before its scheduled effective date | Applied on the effective date; no early capability |
| CT-20 | `evt.ppl.advisory.published` | Same advisory delivered twice | One advisory; exposure counted once |
| CT-21 | Standalone, no PYR | Register, validate, certify, and attempt activation | Registry and certification work; activation blocked with the no-PYR message; nothing posted |
| CT-22 | Standalone, no PSC | Certify a plugin with only statutory-report capabilities | Certification and activation succeed; calculation functions absent |
| CT-23 | Standalone, no HRS | Impact assessment with a manual count | Count marked MANUAL; assessment completes with a warning |
| CT-24 | Standalone, no CSB | Payment-file certification with attached bank contract | Conditional certification; Payroll Manager attestation required |
| CT-25 | Standalone, no GNL | Data view that reads ledger dimensions | Capability not certified; other capabilities certify and activate |
| CT-26 | Standalone, no vendor feed | Manual package upload with checksum and attestation | Source MANUAL; installation permitted; later feed check can withdraw |
| CT-27 | All peers and fixtures | End-to-end install, activate, upgrade, roll back, suspend, uninstall | Every state transition, event, journal-free outcome, and audit entry matches §2.4, §7.4, and §7.6 |

## 8. Reports and Inquiries

Every report is reproducible as of its stated date and scope. Reports state whether a count is derived
from PPL data, from a peer view, or from a manual entry. No report shows unmasked employee identifiers
or secret values.

#### PPL-RPT-001 — Plugin catalog and version register

- **Business question:** Which plugins and versions exist, who owns them, and what is their catalog
  status?
- **Grain:** One row per plugin version.
- **Parameters:** As-of date; vendor; country; category; status.
- **Columns:** Plugin code, plugin name, vendor, category, countries, version, version status,
  certification status, support end date, current approved version, plugin status.
- **Totals/subtotals:** Count of plugins by status, versions by status, and versions by country.
- **Drill-down:** `Plugin`, then `PluginVersion`.
- **Recipients:** Payroll Platform Owner, Payroll Platform Administrator, procurement.
- **Reconciliation purpose:** Confirms every Approved plugin has an Approved current version and a
  valid support date; detects versions with no owner or no country.

#### PPL-RPT-002 — Installed plugin inventory by scope

- **Business question:** Which plugin versions are installed where, and are they properly certified,
  licensed, and healthy?
- **Grain:** One row per installation.
- **Parameters:** As-of date; legal entity; country; pay group; plugin; installation status.
- **Columns:** Plugin, installed version, scope type and name, installation status, certification
  validity, licence reference, health status, last transition, retention date.
- **Totals/subtotals:** Installations by scope, status, country, and health.
- **Drill-down:** `PluginInstallation`, then `PluginActivation` and `PluginHealthAssessment`.
- **Recipients:** Payroll Managers, Payroll Platform Administrator, Internal Auditor.
- **Reconciliation purpose:** Reconciles installation count to licence count and to the payroll
  platform's binding register; flags installations on expired certification.

#### PPL-RPT-003 — Activation schedule and effective scope

- **Business question:** What is active or scheduled for each binding key and scope, from which date,
  and under which approval?
- **Grain:** One row per activation.
- **Parameters:** Date range; scope; binding key; status.
- **Columns:** Activation, plugin version, scope, effective-from, effective-to, status, binding keys,
  PYR binding reference, approval reference, activated-by.
- **Totals/subtotals:** Active, scheduled, and ended counts; overlaps by binding key.
- **Drill-down:** `PluginActivation`, then `PluginInstallation`.
- **Recipients:** Payroll Platform Administrator, Payroll Managers, Internal Auditor.
- **Reconciliation purpose:** Detects duplicate or missing bindings, gaps in coverage, and scheduled
  changes that fall outside a period start.

#### PPL-RPT-004 — Compatibility and dependency matrix

- **Business question:** Which plugin versions are compatible with which payroll platform versions and
  countries, and what must be installed with them?
- **Grain:** One row per plugin version × platform version × country.
- **Parameters:** Platform version; country; plugin; as-of date.
- **Columns:** Plugin version, platform version, country, result, blocking reasons, resolved
  dependencies and order, assessment date, validity end.
- **Totals/subtotals:** Count of compatible, conditional, and incompatible combinations.
- **Drill-down:** `PluginCompatibilityAssessment`, then resolved `PluginVersion` records.
- **Recipients:** Payroll Platform Administrator, implementation consultants, architects.
- **Reconciliation purpose:** Ensures every active installation has a current assessment and exposes
  combinations that will break after a platform upgrade.

#### PPL-RPT-005 — Conflict and activation-blocker report

- **Business question:** Which plugin sets cannot activate, and why?
- **Grain:** One row per conflict or blocker.
- **Parameters:** Scope; as-of date; severity; blocker type.
- **Columns:** Blocker type, binding key, plugin A, plugin B, scope, severity, reason, owner, due date,
  resolution status.
- **Totals/subtotals:** Blockers by type, severity, and scope.
- **Drill-down:** `PluginCompatibilityAssessment`, then the conflicting capabilities.
- **Recipients:** Payroll Platform Administrator, Security and Compliance Reviewer.
- **Reconciliation purpose:** Ensures no partial activation and no unresolved exclusive binding.

#### PPL-RPT-006 — Certification status, evidence, and expiry

- **Business question:** Is every version and installation supported by a valid certification, and
  what evidence and conditions apply?
- **Grain:** One row per certification.
- **Parameters:** As-of date; status; expiry window; vendor; country.
- **Columns:** Version, decision, coverage, total/passed/failed/critical, weighted score, decided-by,
  valid-from, valid-to, conditions, recertification due, evidence reference.
- **Totals/subtotals:** Certifications by decision and by expiry month.
- **Drill-down:** `PluginCertification`, then `PluginTestRun` findings.
- **Recipients:** Payroll Platform Owner, Certification Reviewer, Internal Auditor.
- **Reconciliation purpose:** Confirms no active installation relies on an expired or revoked
  certification and that every conditional certification has an open remediation.

#### PPL-RPT-007 — Failed validation and activation log

- **Business question:** What was rejected, at which stage, and what must change?
- **Grain:** One row per rejected validation, installation, activation, upgrade, or rollback attempt.
- **Parameters:** Date range; stage; error code; actor; plugin.
- **Columns:** Attempt time, object, stage, error code, business message, actor, role, reason, retry
  count, related audit entry.
- **Totals/subtotals:** Rejections by stage and error code.
- **Drill-down:** The rejected object and its audit entries.
- **Recipients:** Payroll Platform Administrator, Support Engineer, vendor.
- **Reconciliation purpose:** Detects repeated vendor defects, configuration errors, and attempted
  control bypasses.

#### PPL-RPT-008 — Upgrade and rollback register

- **Business question:** What changed, when, under which approval, and was it verified or rolled back?
- **Grain:** One row per upgrade and one row per rollback.
- **Parameters:** Date range; legal entity; plugin; risk band; status.
- **Columns:** Upgrade, installation, from/to version, risk score and band, approvers, execution
  window, verification result, snapshot reference, rollback status and reason, data disposition.
- **Totals/subtotals:** Upgrades and rollbacks by band and outcome; count of failed verifications.
- **Drill-down:** `PluginUpgrade`, then `PluginRollback`.
- **Recipients:** Payroll Managers, Payroll Platform Owner, Internal Auditor.
- **Reconciliation purpose:** Confirms every version change has an approval, snapshot, verification,
  and audit trail; detects installations with no upgrade path.

#### PPL-RPT-009 — Suspended, uninstalled, and retained plugin report

- **Business question:** What is suspended or removed, what obligations remain, and when may data be
  disposed of?
- **Grain:** One row per suspension or removal.
- **Parameters:** Status; date range; legal entity; retention date.
- **Columns:** Installation, plugin, status, reason, effective date, open obligations, data
  disposition, export reference, retention date, legal hold, deletion evidence.
- **Totals/subtotals:** Suspended and uninstalled counts; retained data by expiry year.
- **Drill-down:** `PluginSuspension` or `PluginRemoval`, then retention record.
- **Recipients:** Payroll Managers, data owner, Internal Auditor.
- **Reconciliation purpose:** Ensures no suspended plugin is executing, no obligation is forgotten, and
  no data is deleted before its retention date.

#### PPL-RPT-010 — End-of-life and version drift

- **Business question:** Which installed versions are approaching or past end-of-life, and what is the
  upgrade plan?
- **Grain:** One row per installation and version.
- **Parameters:** As-of date; legal entity; vendor; band.
- **Columns:** Plugin, installed version, support end date, days remaining, end-of-life band,
  supported baseline, drift severity, upgrade plan owner and date, blocked activation flag.
- **Totals/subtotals:** Installations by band and by vendor; count past end-of-life.
- **Drill-down:** `PluginVersion`, then `PluginInstallation` and the upgrade plan.
- **Recipients:** Payroll Platform Owner, Payroll Managers, procurement.
- **Reconciliation purpose:** Ensures every active installation has a supported version or a dated
  remediation plan.

#### PPL-RPT-011 — Security advisory exposure

- **Business question:** Which installations are exposed to open advisories, and is the response on
  time?
- **Grain:** One row per advisory × affected installation.
- **Parameters:** Severity; status; as-of date; plugin.
- **Columns:** Advisory code, type, severity, affected version range, installation, scope, exposure
  percentage, acknowledgement time, response target, remediation deadline, current action.
- **Totals/subtotals:** Affected installations and exposure percentage by advisory; overdue
  acknowledgements.
- **Drill-down:** `PluginAdvisory`, then `PluginInstallation` and suspension.
- **Recipients:** Security and Compliance Reviewer, Payroll Managers, Support Engineer.
- **Reconciliation purpose:** Confirms the advisory's affected count equals the installations actually
  exposed and that every Critical advisory has containment.

#### PPL-RPT-012 — Plugin health and error rate

- **Business question:** Are active plugins executing reliably, and which need intervention?
- **Grain:** One row per installation per assessment period.
- **Parameters:** Period; legal entity; pay group; status.
- **Columns:** Installation, executions, errors, critical errors, error rate, threshold, status,
  consecutive breaches, action required, execution evidence reference.
- **Totals/subtotals:** Executions and errors by plugin and scope; count of Degraded and Critical
  installations.
- **Drill-down:** `PluginHealthAssessment`, then the payroll run evidence.
- **Recipients:** Support Engineer, Payroll Managers, Payroll Platform Administrator.
- **Reconciliation purpose:** Confirms execution evidence matches the payroll periods and that every
  Critical result has an incident or suspension.

#### PPL-RPT-013 — Configuration and drift

- **Business question:** Is each installation running the approved configuration and are any
  parameters drifted or overdue for review?
- **Grain:** One row per installation configuration.
- **Parameters:** As-of date; legal entity; plugin; status.
- **Columns:** Configuration version, plugin version, effective-from, status, parameter count,
  secret-reference count, drift finding, approved-by, checksum.
- **Totals/subtotals:** Active and drifted configurations by scope.
- **Drill-down:** `PluginConfiguration`, then parameter history.
- **Recipients:** Payroll Platform Administrator, Internal Auditor.
- **Reconciliation purpose:** Confirms the effective configuration equals the approved configuration
  and that no secret value appears.

#### PPL-RPT-014 — Vendor, licence, and attestation compliance

- **Business question:** Are vendors eligible, attestations current, and licence entitlements
  respected?
- **Grain:** One row per vendor and one row per licence.
- **Parameters:** As-of date; vendor status; country; support level.
- **Columns:** Vendor, status, attestation valid-to, re-attestation due, plugins owned, installations,
  licence type, entitled/used/available/overage, support level, expiry.
- **Totals/subtotals:** Vendors by status; licensed versus used scopes; overage count.
- **Drill-down:** `PluginVendor` or `PluginLicence`, then installations.
- **Recipients:** Payroll Platform Owner, procurement, Internal Auditor.
- **Reconciliation purpose:** Confirms no production plugin depends on a suspended vendor, an expired
  attestation, or an exhausted licence.

#### PPL-RPT-015 — Lifecycle audit trail and reconciliation

- **Business question:** Who did what, when, under which approval, and do PPL records reconcile to the
  payroll platform?
- **Grain:** One row per audit entry, with a reconciliation section per scope.
- **Parameters:** Date range; actor; action; object; scope; reconciliation status.
- **Columns:** Time, actor, role, action, object, from/to status, reason, approval reference, evidence
  reference, correlation ID; reconciliation break type, owner, and resolution.
- **Totals/subtotals:** Actions by type and actor; open breaks by severity.
- **Drill-down:** The affected entity and its evidence.
- **Recipients:** Internal Auditor, Payroll Platform Owner, Security and Compliance Reviewer.
- **Reconciliation purpose:** Proves the audit trail is complete and that every active activation,
  licence, certification, and effective configuration reconciles to its source record.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The same actor may not hold both capabilities in a prohibited pair, whether directly or through a
delegation. A delegation inherits the prohibition.

| Capability A | Capability B | Why the pair is prohibited |
|---|---|---|
| Vendor employee or contracted agent for the plugin | Certify the plugin version | The vendor cannot attest to its own conformance. |
| Vendor employee or contracted agent for the plugin | Approve the version for production | The vendor cannot authorize its own production use. |
| Certification Reviewer for a version | Production approver for the same version | Certification must remain independent of the release decision. |
| Implementation Consultant or installer | Scope approver for the same installation, activation, upgrade, rollback, or uninstall | The person who prepares or executes a change cannot approve it. |
| Payroll Platform Administrator executing an activation, upgrade, rollback, or configuration | Approval of the same action | Execution and approval are separate. |
| Configuration preparer | Configuration approver | Prevents unreviewed parameter changes. |
| Rollback requester | Sole rollback approver | A failed change must be reviewed independently. |
| Internal Auditor | Any create, change, approve, suspend, install, upgrade, roll back, uninstall, or delete action | The auditor must remain independent of the activity under review. |
| Security and Compliance Reviewer who raised an advisory | Sole closure approver for that advisory | Containment and closure must be independently confirmed. |

**Additional access rules.** A vendor support user receives named, time-bound, customer-approved access
only; the access is recorded in the audit trail. PPL never grants a vendor standing production access.
A person with a certification role cannot also be the plugin's implementation consultant. A person may
hold the Payroll Platform Owner and Payroll Platform Administrator roles only in a small organization
where a second independent approver exists for every production approval.

### 9.2 Approval Matrix

| Action | Risk or scope | Required approvers | Evidence | Emergency path |
|---|---|---|---|---|
| Vendor approval | New or reinstated vendor | Payroll Platform Owner + Security and Compliance Reviewer | Identity, attestation, support and security contacts | None; a vendor is never approved in an emergency |
| Version production approval | Certified version | Payroll Platform Owner + Security and Compliance Reviewer | Certification, compatibility assessment, vendor status | None; production approval is not an emergency action |
| Installation | Standard scope | Payroll Manager of the scope; for a global scope, the Payroll Platform Owner; for a country scope, each affected Payroll Manager or a designated country lead | Approval, assessment, licence, certification | None |
| Installation | New country, major version, or new restricted read | Payroll Manager + Security and Compliance Reviewer | As above plus security review | None |
| Activation | Any scope | Payroll Manager; administrator executes | Approval, activation request, PYR binding | None |
| Configuration | Any active configuration | Payroll Manager; preparer cannot approve | Validated configuration, changed parameters | None |
| Upgrade | Low risk (0–24) | Payroll Platform Administrator | Impact assessment, snapshot | None |
| Upgrade | Medium risk (25–49) | Payroll Manager | Impact assessment, snapshot | None |
| Upgrade | High risk (50–74) | Payroll Manager + Security and Compliance Reviewer | As above plus security review | None |
| Upgrade | Critical risk (75–100) | Payroll Manager + Security and Compliance Reviewer + Payroll Platform Owner | As above plus change advisory record | None; schedule outside freeze |
| Rollback | Safe check passed | Payroll Manager; Security and Compliance Reviewer for security or high-risk cause | Safety result, data disposition | Emergency rollback may be approved by the Payroll Platform Owner and ratified by the Payroll Manager within one business day |
| Suspension | Any | Security and Compliance Reviewer or Payroll Manager | Reason, severity, obligations | Emergency suspension by the Security and Compliance Reviewer; ratified by the Payroll Platform Owner within 24 hours |
| Suspension lift | Any | Payroll Manager + Security and Compliance Reviewer | Remediation evidence | None |
| Uninstall | Any | Payroll Manager + Payroll Platform Owner; data owner for retention | Obligation clearance, export, retention | None |
| Advisory closure | Any | Security and Compliance Reviewer + advisory owner | Evidence for every affected installation | None |
| Retention deletion | After retention date | Data owner + Payroll Manager | Retention calculation, legal-hold release, deletion evidence | None while legal hold is active |

### 9.3 Audit Trail

Every lifecycle action produces an immutable `PluginAuditEntry` with actor, role, timestamp, object,
from and to status, reason, approval reference, evidence reference, and correlation identifier. Each
required approver records an individual approval entry under the shared approval reference; the single
`approved_by` field on an entity records the accountable final approver, while the approval reference
retains every approver, role, decision, and timestamp for SoD evidence.
Rejected attempts are recorded with the error and reason. The following are immutable business
evidence and are retained even after a plugin is retired:

- The manifest, package reference, checksum, and vendor attestation for every version.
- Certification decisions, test run totals, findings, coverage, conditions, and reviewer.
- Production, installation, activation, upgrade, rollback, suspension, lift, and uninstall approvals.
- Pre-upgrade snapshots, migration reconciliation counts and totals, and verification evidence.
- Advisory severity, affected range, exposure, acknowledgement time, remediation, and closure evidence.
- Health assessments, execution evidence references, and control-breach incidents.
- Configuration versions, approvals, checksums, retention dates, and deletion or transfer evidence.

The Internal Auditor can read the full trail and all evidence references. No role can edit or delete an
audit entry. A correction is a new entry that references the original. Audit evidence is retained for
the longer of ten years and the applicable jurisdiction retention period, and longer under legal hold.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Expected result | Break handling |
|---|---|---|---|
| PPL active activations vs payroll extension-point bindings | Each payroll period before calculation, and on demand | One matching binding per active activation; no orphan on either side | An orphan PPL activation is revoked; a payroll binding with no PPL activation blocks the affected payroll calculation until resolved; a High-severity break is raised |
| Licence entitlement vs non-uninstalled installations | Monthly and before each installation | Used count at or below entitlement | Block new installation; report overage; require additional entitlement or an executive exception |
| Certification validity vs active installations | Each payroll period and on certification change | Every active version has a valid certification | Block new activation; place the existing installation in a 30-day grace and then suspend |
| Effective configuration vs approved configuration | On each activation and monthly | No drift; checksum matches | Block activation until the drift is approved or reverted |
| Advisory affected count vs exposed installations | Daily while an advisory is open | Every affected installation is identified and actioned | Recalculate exposure; suspend uncontained Critical exposure |
| Retention date and legal hold vs plugin data | Quarterly and before any deletion | No data past retention without disposition; no deletion during hold | Stop deletion; raise incident; retain evidence |
| Plugin version vs supported baseline | Monthly | Every installation on a supported version or has a dated plan | Report drift; require plan within 30 days |

**Period controls.** PPL has no ledger period and never opens, closes, or reopens one. Its operational
controls are:

1. Activation and version change take effect on the first day of a payroll period, never retroactively.
2. The payroll freeze starts when a payroll run enters calculation and lasts until payment or period
   close, according to CFG-006. No activation, upgrade, rollback, or configuration change occurs during
   the freeze; emergency suspension is allowed and blocks the calculation.
3. A payroll period that is closed for input cannot receive a new activation or configuration effective
   date.
4. A reconciliation break that affects an active binding blocks the affected payroll calculation until
   the Payroll Platform Administrator and Payroll Manager resolve it, or the plugin is suspended.
5. Emergency suspension is the only lifecycle action permitted without a scheduled window; it requires
   ratification within 24 hours and a recorded open-obligation list.

### 9.5 Compliance and Retention

**Jurisdiction and effective dating.** Retention periods, statutory report obligations, and data
protection requirements differ by country. For the GCC operating context of this project, the
countries in scope are the UAE, Saudi Arabia, Qatar, Bahrain, Oman, and Kuwait; each requires its own
retention and data-protection review. PPL treats them as effective-dated configuration with a
jurisdiction and a review date. This specification does not assert a universal legal retention period
and does not provide legal advice.

| Record class | Default retention | Jurisdiction and review |
|---|---|---|
| Plugin registry, manifest, certification, approval, audit, advisory | 10 years after the last action | Global baseline; extended by legal hold or a longer local requirement |
| Payroll plugin data (`PAYROLL_STATUTORY` class) | 84 months after the last business date, or the country override in CFG-021 | Country-specific; legal review required before the first production activation in each country |
| Plugin configuration and activation history | 84 months after supersession or uninstall | Country-specific; legal review required |
| Health assessment and execution evidence | 36 months | Operational evidence; extend if an incident or advisory is open |
| Sandbox test evidence | 24 months after the certification decision | Certification evidence; extend for an open appeal or audit |

**Legal hold.** A legal hold from Legal, an auditor, a regulator, or a court overrides normal disposal.
PPL records the hold reference, scope, and release date; deletion is blocked until release, and the
block is reported.

**Data protection and vendor access.** Plugin data and payroll data are restricted. Sandbox
certification uses synthetic or properly masked data; production data is never copied into a sandbox.
Vendor support access is named, time-bound, purpose-bound, approved by the customer, and audited. A
cross-border access or transfer is reviewed by the data protection owner before approval. Reports mask
employee identifiers unless the recipient has a declared payroll role and a lawful purpose.

**Exit and portability.** On uninstall or vendor exit, PPL requires an export of plugin data in a
readable, documented structure, a retention decision, and a successor or retirement plan. The customer
retains the exported data and audit evidence after the vendor relationship ends.

---

## 10. Configuration Parameters

Configuration is business policy, not a settings screen. A parameter's scope states where it applies;
effective timing states when a change takes effect. Changes are approved and audited like any other
lifecycle action.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| PPL-CFG-001 | Platform compatibility policy | enum | `CURRENT_AND_PREVIOUS_MAJOR` | `CURRENT_MAJOR_ONLY`, `CURRENT_AND_PREVIOUS_MAJOR`, `CUSTOM` | Global | Sets which payroll platform major versions a plugin may declare and remain installable. | Next compatibility assessment |
| PPL-CFG-002 | Allow pre-release plugin versions | bool | `false` | `true`, `false` | Global | Permits a pre-release version to be certified or activated; production default is false. | Immediate for new submissions |
| PPL-CFG-003 | Maximum dependency depth | int | `5` | 1–10 | Global | Limits transitive dependency depth; a deeper set is rejected. | Immediate for new assessments |
| PPL-CFG-004 | Activation scheduling horizon | int (days) | `90` | 1–365 | Legal entity | How far ahead an activation may be scheduled. | Immediate for new requests |
| PPL-CFG-005 | Require activation at payroll period start | bool | `true` | `true`, `false` | Legal entity | When true, only a payroll period start is accepted; false requires a recorded Payroll Manager exception and is reported. | Immediate for new activations |
| PPL-CFG-006 | Payroll change freeze | enum | `CALCULATION_TO_PAYMENT` | `CALCULATION_TO_COMMIT`, `CALCULATION_TO_PAYMENT`, `NONE` | Legal entity | Defines the window in which activation, upgrade, rollback, and configuration changes are blocked. | Next payroll period |
| PPL-CFG-007 | Certification validity | int (months) | `12` | 1–36 | Global | Validity of a Pass certification; ConditionalPass is fixed at six months. | Next decision |
| PPL-CFG-008 | Minimum certification pass rate | decimal (%) | `95.00` | 90.00–100.00 | Global | Minimum pass rate for ConditionalPass; Pass still requires zero failures. | Next decision |
| PPL-CFG-009 | Certification fixture tolerance | money | `0.01` | 0.00–1.00 in the fixture currency | Global per currency | Maximum allowed difference between expected and actual fixture amount. | Next test run |
| PPL-CFG-010 | Rollback window | int (days) | `14` | 0–60 | Global | Days after upgrade execution in which a rollback may be requested; safety checks still apply. | Next upgrade |
| PPL-CFG-011 | Post-upgrade verification runs | int | `3` | 1–6 | Legal entity | Number of consecutive payroll runs required before verification can pass, bounded by 14 calendar days. | Next upgrade |
| PPL-CFG-012 | Health evaluation window | int (days) | `7` | 1–31 | Legal entity | Period over which execution health is assessed. | Next assessment period |
| PPL-CFG-013 | Health error-rate threshold | decimal (%) | `2.00` | 0.10–10.00 | Plugin category | Error rate above which health becomes Degraded; Critical remains above 5.00 or on a critical error. | Next assessment |
| PPL-CFG-014 | Minimum health executions | int | `100` | 10–10,000 | Plugin category | Below this count, health is InsufficientData rather than Healthy. | Next assessment |
| PPL-CFG-015 | Consecutive health breaches before suspension recommendation | int | `3` | 1–6 | Global | Number of consecutive Degraded assessments that triggers a suspension recommendation. | Next assessment |
| PPL-CFG-016 | Advisory auto-suspend severity | enum | `CRITICAL` | `CRITICAL`, `HIGH`, `NEVER` | Global | Severity at or above which affected active installations are suspended automatically. | Immediate on publication |
| PPL-CFG-017 | Advisory acknowledgement targets | object (hours) | `{Critical:4, High:24, Medium:72, Low:168}` | 1–720 hours per severity | Global | Response target for acknowledging an advisory; a miss is a response breach. | Next advisory |
| PPL-CFG-018 | End-of-life warning days | int (days) | `180` | 30–365 | Global | When the first end-of-life warning is raised; a dated upgrade plan is required at the mandatory-upgrade threshold, 90 days by default. | Next daily assessment |
| PPL-CFG-019 | End-of-life activation block days | int (days) | `30` | 0–180 | Global | When new activation of a version is blocked before its support end date. | Next daily assessment |
| PPL-CFG-020 | Default plugin-data retention | int (months) | `84` | 12–240 | Global | Baseline retention for plugin data when no country override applies. | Next retention calculation |
| PPL-CFG-021 | Jurisdiction retention overrides | object (months by ISO country) | `{}` (empty) | 12–240 months per country | Country | Country-specific retention that overrides the baseline; recorded with a jurisdiction and review date. | Next retention calculation |
| PPL-CFG-022 | Vendor re-attestation interval | int (months) | `12` | 6–24 | Global | Interval after which a vendor must refresh its security attestation; a lapse triggers suspension review. | Next vendor assessment |

## 11. Edge Cases and Error Handling

| ID | Situation | Handling | Error |
|---|---|---|---|
| PPL-EC-001 | Two vendors claim the same plugin code | The first registration owns the code permanently; the second is rejected and offered a vendor-prefixed alternative. | PPL-E-001 |
| PPL-EC-002 | Submitted package checksum differs from the published package | The version is rejected; no certification or installation occurs; the vendor must resubmit. | PPL-E-025 |
| PPL-EC-003 | A dependency diamond requires two incompatible versions of the same plugin | Resolution fails for the whole set; the requester must choose compatible versions or the vendor must widen its range. | PPL-E-006 |
| PPL-EC-004 | An optional dependency is absent | The set is Conditional; the affected capability is marked degraded and cannot execute; the rest activates. | None; warning |
| PPL-EC-005 | Certification expires in the middle of a payroll period | No new activation after expiry; the existing installation gets a 30-day grace period and is then suspended; the payroll manager is notified. | PPL-E-013 |
| PPL-EC-006 | A Critical advisory is published after activation | Every affected active installation is suspended within four hours when configured; payroll calculations are blocked until remediation. | PPL-E-024 |
| PPL-EC-007 | An activation is requested while a payroll run is Calculated | Rejected; the change is scheduled for the next open period start. | PPL-E-016 |
| PPL-EC-008 | An activation effective date falls in a closed payroll period | Rejected; no retroactive activation. | PPL-E-016 |
| PPL-EC-009 | Two activations at the same specificity cover the same date and binding key | Rejected as ambiguous; the administrator must end one or choose a more specific scope. | PPL-E-015 |
| PPL-EC-010 | A pay group needs to stay on an older version than its legal entity | A version pin is allowed with Payroll Manager approval, a supported version, and a dated upgrade plan; it is reported as a pin. | PPL-E-019 if the plan or support is missing |
| PPL-EC-011 | Rollback requested after a committed payroll run | Blocked unless Payroll reverses the run; PPL never reverses or edits payroll. A forward fix is the default. | PPL-E-020 |
| PPL-EC-012 | Rollback requested after a statutory filing | Blocked; forward fix or regulator-approved correction is required. | PPL-E-020 |
| PPL-EC-013 | Uninstall requested with an open statutory report | Blocked until the report is submitted or formally withdrawn; the obligation and owner are reported. | PPL-E-022 |
| PPL-EC-014 | Uninstall requested while another active plugin depends on it | Blocked; the dependent is removed or replaced first, and the order is proposed. | PPL-E-022 |
| PPL-EC-015 | Vendor is suspended while its plugin is active | New versions and activations are blocked; existing installations are flagged, and the continuity plan is opened. | PPL-E-002 |
| PPL-EC-016 | A plugin declares journal posting or a core payroll write | Rejected at manifest validation; no certification or activation is possible. | PPL-E-010 |
| PPL-EC-017 | A configuration contains a password or private key | Rejected; only a secret reference is accepted; the value is not stored. | PPL-E-011 |
| PPL-EC-018 | A configuration value is outside the declared range | Rejected; the active configuration is unchanged. | PPL-E-018 |
| PPL-EC-019 | The vendor's employee is the only production approver | Rejected; an independent approver is required. | PPL-E-014 |
| PPL-EC-020 | A platform upgrade invalidates a compatibility assessment | The assessment expires or becomes Incompatible; new activation is blocked until reassessed. | PPL-E-009 |
| PPL-EC-021 | A vendor withdraws an approved version | Existing installations continue until the end-of-life date; no new installation; the version is reported as drift. | PPL-E-029 |
| PPL-EC-022 | The same event is delivered twice | Applied once by `event_id`; no duplicate assessment, freeze, suspension, or verification. | None |
| PPL-EC-023 | Data migration leaves fewer records than the snapshot | The upgrade is Failed; the snapshot is restored or a forward fix is approved; a data-loss incident is raised. | PPL-E-032 |
| PPL-EC-024 | A legal hold is placed while disposal is scheduled | Disposal is stopped and the hold is recorded; retention extends to the hold release. | PPL-E-022 |
| PPL-EC-025 | A test run uses a production employee identifier | The run is rejected and no result is recorded; the certification cannot use that evidence. | PPL-E-027 |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. **A1 — Payroll extension-point registry.** Payroll (PYR) exposes the seven extension-point types, a
   versioned registry, and a binding register, and enforces the declared capability and data-access
   scope at execution. PPL governs the declaration and activation; PYR governs execution.
2. **A2 — Plugin-owned data space.** A plugin can write only its configuration, calculation output,
   report register, file register, and plugin audit; these are separable from core payroll objects for
   retention and export.
3. **A3 — Semantic versioning.** Vendors version plugins with `MAJOR.MINOR.PATCH` and treat a released
   version as immutable. A breaking change increments the major version.
4. **A4 — Independent fixtures.** Certification fixtures are supplied by the vendor or the
   certification team, reviewed independently, and contain synthetic or properly masked data.
5. **A5 — Retention defaults are policy.** The 84-month default and country overrides are policy
   defaults requiring legal review; they are not a statement of any jurisdiction's law.
6. **A6 — Manual fallbacks are acceptable.** A manual package upload, manual headcount, and written
   bank contract are acceptable evidence when the optional peer is absent, provided the source is
   recorded and approved.
7. **A7 — One governance registry.** One PPL registry governs all legal entities and countries in the
   payroll platform; scoping is by activation and installation, not by separate registries.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| PPL-OQ-001 | What retention period and legal-hold rules apply to plugin data in each country (UAE, Saudi Arabia, Qatar, Bahrain, Oman, Kuwait)? | The default 84 months and country overrides may be shorter or longer than local law; early deletion or over-retention creates legal risk. | Legal and data-protection review per country before first production activation; record the jurisdiction, period, source, and review date in CFG-021. |
| PPL-OQ-002 | Does a suspended installation continue to consume a licence scope? | Affects commercial cost and the licence overage calculation. | Default yes (PPL-CALC-007); confirm with procurement and the vendor contract. |
| PPL-OQ-003 | May a ConditionalPass certification ever cover a statutory report or payment file? | A conditional statutory capability could file incorrect data. | Current rule: every statutory and payment-file test is critical, so ConditionalPass cannot cover a failed statutory capability. Confirm with compliance. |
| PPL-OQ-004 | What continuity is required if a vendor becomes insolvent or exits? | Support, upgrades, and data access may stop; payroll continuity is at risk. | Require a continuity plan, data export, and successor or retirement plan (PPL-FR-038); decide whether data or continuity escrow is required by procurement. |
| PPL-OQ-005 | May vendor support access production payroll data from another country? | Cross-border access may require a transfer assessment or customer approval. | Data-protection review before granting named, time-bound access; record the approval and scope in the audit trail. |
| PPL-OQ-006 | May a pay group pin a lower version than its legal entity? | Supports staged rollouts but creates version drift and a broader support matrix. | Current rule allows it with approval and a dated plan (PPL-FR-024); confirm the policy with the Payroll Platform Owner. |
| PPL-OQ-007 | Is a 30-day compatibility-assessment validity sufficient for long payroll cycles? | An assessment could expire between approval and activation, forcing a reassessment. | Keep 30 days as the baseline; revisit if implementation experience shows a longer approval cycle. |
| PPL-OQ-008 | May a rollback occur after a statutory filing if the regulator approves a correction? | A regulator-approved correction may be the only lawful path, but PPL cannot edit a filing. | Treat as an exception requiring legal and regulatory approval; the correction is performed in the filing process, not by PPL, and the rollback remains blocked by default. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

Access date: 2026-12-07. All sources were opened on that date. No source code, repository, database schema, decompiled
artifact, private API, or vendor internal design document was used. Quotations are absent; the
specification paraphrases business concepts.

| ID | Source | Publisher | URL | What it informed |
|---|---|---|---|---|
| S1 | Writing a payroll localization (Odoo 20.0 documentation) | Odoo | https://www.odoo.com/documentation/20.0/developer/reference/standard_modules/payroll/localization.html | The concept of a country payroll localization as a package of salary structures, rules, parameters, work-entry configuration, reports, and declarations, with a manifest that declares its countries; that the payroll core computes nothing country-specific. |
| S2 | SAP SuccessFactors Employee Central Payroll | SAP | https://www.sap.com/products/hcm/employee-central-payroll.html | That a payroll vendor maintains localization coverage across many countries and that compliance with local regulations and tax laws is a vendor-supported, country-specific capability. |
| S3 | Select Country Extensions (Oracle Human Resources 25A) | Oracle | https://docs.oracle.com/en/cloud/saas/human-resources/faucf/select-country-extensions.html | That a country extension is selected per country and controls which payroll product or interface is used, and that a country may have payroll, payroll-interface, or HRS-only usage. |
| S4 | Define Elements, Balances, and Formulas (Oracle Human Resources) | Oracle | https://docs.oracle.com/en/cloud/saas/human-resources/faucf/define-elements-balances-and-formulas.html | That countries without a predefined extension can be configured with legislative data, element classifications, formulas, payment methods, and payroll definitions; that pay elements and calculation formulas are distinct extension concepts. |
| S5 | Functional validation of a Dynamics 365 Operations Apps offer in Microsoft Marketplace (Microsoft Learn) | Microsoft | https://learn.microsoft.com/en-us/partner-center/marketplace-offers/dynamics-365-operations-validation | That an app is functionally validated before publication, that evidence such as a demonstration and environment review is required, and that subsequent recertification has its own process. |
| S6 | Semantic Versioning 2.0.0 | Semantic Versioning project | https://semver.org/ | The `MAJOR.MINOR.PATCH` meaning, precedence rules, the immutability of a released version, and the practice of deprecating before removing. |

### 13.2 Derivation Notes

**S** means the statement is informed by a public source above. **D** means the statement is the
project's own business analysis and carries no third-party claim.

| Topic | Statement | Basis |
|---|---|---|
| Localization packaging | A payroll localization is a country-specific package of pay structures, rules, parameters, reports, and declarations, separate from the payroll core. | S1 |
| Vendor country coverage | A payroll vendor maintains and supports country localizations across many jurisdictions; local compliance is a vendor obligation. | S2 |
| Country extension choice | A country may use a full payroll extension, a payroll-interface extension, or HRS only; the choice controls feature availability. | S3 |
| Legislative configuration | Countries without a predefined extension can be configured with legislative data, element classifications, formulas, payment methods, and payroll definitions. | S4 |
| Certification evidence | A marketplace or vendor program validates functional behavior and environment evidence before publication and recertifies later. | S5 |
| Version semantics | Version precedence, immutability of a released version, and deprecation before removal are standard release practices. | S6 |
| Plugin lifecycle states | Registered, Validated, Approved, Installed, Activated, Suspended, Upgraded, RolledBack, Uninstalled, Retired, with the guards and side effects in §2.4. | D |
| Scoped activation | Global, country, legal-entity, and pay-group scopes with most-specific-wins resolution and period-start effective dates. | D |
| Data isolation | The five plugin-owned write scopes and the prohibition on core payroll writes, postings, approvals, and period control. | D |
| Certification thresholds | Pass at zero failures, ConditionalPass at one to three non-critical failures and at least the configured minimum pass rate (95 percent by default), Fail otherwise; configured/6 month validity. | D |
| Risk-based upgrade approval | The weighted risk score, bands, and approval route in PPL-CALC-003 and §9.2. | D |
| Rollback safety | Window, historical certification, committed-run, statutory-filing, migration, and dependent checks. | D |
| Health and advisory response | Error-rate bands, minimum executions, consecutive breaches, severity response targets, and automatic suspension. | D |
| Retention and disposition | Retention classes, jurisdiction overrides, legal hold, export, and deletion evidence; the numeric defaults are policy, not law. | D |
| Segregation of duties | The prohibited role pairs and approval matrix in §9. | D |
| Error catalog | The business errors and recovery paths in §4.4. | D |
| Jurisdiction-specific retention values | No universal period is asserted; each country is configured and reviewed. | D; legal review required (PPL-OQ-001) |

**Intellectual-property note.** This specification was written from public business documentation and
first-principles analysis. It does not copy source code, database structures, private interfaces, or
paragraphs from the sources. Any future addition of jurisdiction-specific statutory content must be
reviewed by the responsible legal or tax function before production use.

## Appendix A. Requirement Index

The module has **41 functional requirements** across 13 capabilities.

| ID | Title | Priority | Section |
|---|---|---|---|
| PPL-FR-001 | Register a plugin identity | Must | 3.1 |
| PPL-FR-002 | Register and qualify a vendor | Must | 3.1 |
| PPL-FR-003 | Submit a plugin version with package evidence | Must | 3.1 |
| PPL-FR-004 | Declare capabilities and extension-point bindings | Must | 3.2 |
| PPL-FR-005 | Declare data access scope | Must | 3.2 |
| PPL-FR-006 | Declare a configuration schema | Must | 3.2 |
| PPL-FR-007 | Validate manifest completeness and format | Must | 3.3 |
| PPL-FR-008 | Validate version, dependency, and conflict declarations | Must | 3.3 |
| PPL-FR-009 | Validate migration, uninstall, and secret declarations | Must | 3.3 |
| PPL-FR-010 | Assess platform and country compatibility | Must | 3.4 |
| PPL-FR-011 | Resolve dependency closure and activation order | Must | 3.4 |
| PPL-FR-012 | Detect conflicts and assess a plugin set | Must | 3.4 |
| PPL-FR-013 | Run functional certification tests | Must | 3.5 |
| PPL-FR-014 | Validate statutory reports and payment files against fixtures | Must | 3.5 |
| PPL-FR-015 | Complete security and data-access review | Must | 3.5 |
| PPL-FR-016 | Decide certification outcome, validity, and recertification | Must | 3.5 |
| PPL-FR-017 | Approve a plugin version for production | Must | 3.6 |
| PPL-FR-018 | Approve an installation for a scope | Must | 3.6 |
| PPL-FR-019 | Verify licence entitlement before installation | Must | 3.6 |
| PPL-FR-020 | Install a plugin version for a scope | Must | 3.7 |
| PPL-FR-021 | Activate a version with effective scope | Must | 3.7 |
| PPL-FR-022 | Enforce runtime capability and data isolation | Must | 3.7 |
| PPL-FR-023 | Prevent control bypass and core payroll writes | Must | 3.7 |
| PPL-FR-024 | Manage scheduled activation, expiry, and version pinning | Should | 3.7 |
| PPL-FR-025 | Configure plugin parameters with effective dates | Must | 3.8 |
| PPL-FR-026 | Validate configuration and detect drift | Must | 3.8 |
| PPL-FR-027 | Export and import configuration between scopes | Should | 3.8 |
| PPL-FR-028 | Assess upgrade impact | Must | 3.9 |
| PPL-FR-029 | Execute upgrade with snapshot and verification | Must | 3.9 |
| PPL-FR-030 | Roll back an upgrade | Must | 3.9 |
| PPL-FR-031 | Handle data migration and forward-only changes | Must | 3.9 |
| PPL-FR-032 | Suspend a plugin activation | Must | 3.10 |
| PPL-FR-033 | Uninstall a plugin with dependency and obligation checks | Must | 3.10 |
| PPL-FR-034 | Retain, export, and dispose of plugin data | Must | 3.10 |
| PPL-FR-035 | Monitor plugin execution health | Must | 3.11 |
| PPL-FR-036 | Publish and manage security advisories | Must | 3.11 |
| PPL-FR-037 | Manage end-of-life and version drift | Must | 3.11 |
| PPL-FR-038 | Handle vendor suspension and exit | Should | 3.11 |
| PPL-FR-039 | Produce plugin governance reports and reconcile to payroll bindings | Must | 3.12 |
| PPL-FR-040 | Record and retain an immutable lifecycle audit trail | Must | 3.12 |
| PPL-FR-041 | Conduct periodic recertification and vendor attestation | Must | 3.13 |

## Appendix B. Glossary

| Term | Meaning in this specification |
|---|---|
| **Activation order** | The sequence in which a resolved plugin set is activated so that every dependency is active before its dependent. |
| **Advisory exposure** | The count and percentage of active installations affected by an advisory, calculated by PPL-CALC-008. |
| **Binding key** | The business key a capability binds to, in the form `TYPE:UPPER_SNAKE_CODE`; exclusive keys admit one active provider per scope. |
| **Binding register** | The payroll platform's record of active extension-point bindings, owned by Payroll (PYR). |
| **Certification suite** | The versioned set of functional, statutory, payment-file, and security tests used for a certification decision. |
| **Certification validity** | The period for which a Pass or ConditionalPass decision supports activation; 12 or 6 months by default. |
| **Compatibility assessment** | The recorded result of checking a plugin version or set against platform version, country, contracts, runtime, dependencies, and conflicts. |
| **ConditionalPass** | A certification outcome for one to three non-critical test failures, no critical failure, 100 percent capability coverage, and at least the configured minimum pass rate (95 percent by default); valid six months with a remediation plan. |
| **Configuration drift** | A difference between the effective plugin configuration and the latest approved configuration. |
| **Control breach** | A plugin operation that changes or bypasses an approval, validation, period lock, audit entry, posting prohibition, or declared data-access boundary. A control-breach incident is recorded as a Critical audit entry and a `PluginHealthAssessment` finding; a vendor-caused incident also creates a `PluginAdvisory` of type `DEFECT`. |
| **Core payroll data** | Payroll-owned objects a plugin may never write: pay-element master, employee pay data, payroll runs, payslips, tax profiles, social-insurance schemes, payment instructions, approvals, period controls, audit trail, and journals. |
| **Dependency closure** | The complete transitive set of plugins and components required to activate a proposed plugin set, with a resolved version for each. |
| **Evidence reference** | A pointer to the immutable business evidence supporting a decision, such as a manifest, test run, approval, or snapshot. |
| **Exclusive binding** | A binding key for which only one active plugin version may exist per scope on a payroll date. |
| **Extension point** | A named, versioned business seam where a plugin contributes a capability; one of `PAY_ELEMENT`, `CALCULATION_FUNCTION`, `STATUTORY_REPORT`, `PAYMENT_FILE`, `VALIDATION`, `EVENT_HANDLER`, or `DATA_VIEW`. |
| **Fixture** | A controlled test input and expected output used in the sandbox, with synthetic or masked data. |
| **Freeze window** | The payroll period during which activation, upgrade, rollback, and configuration changes are blocked because a run is calculating, approved, or being paid. |
| **Legal hold** | A direction from Legal, an auditor, a regulator, or a court that blocks disposal of specified data beyond normal retention. |
| **Manifest** | The vendor's structured declaration for one plugin version, including identity, compatibility, capabilities, data access, configuration, migration, uninstall, retention, support, and attestation. |
| **Plugin** | A vendor-supplied payroll localization or extension pack registered under a unique code and delivered in versions. |
| **Plugin data** | Data a plugin owns under its declared write scopes: configuration, calculation output, report register, file register, and plugin audit. |
| **Plugin scope** | `GLOBAL`, `COUNTRY`, `LEGAL_ENTITY`, or `PAY_GROUP`; specificity increases in that order. |
| **Payroll run in progress** | A payroll run in status `Calculated`, `Approved`, or `Committed` that has not yet been paid or period-closed. |
| **Plugin set** | The complete set of plugin versions proposed or active for one scope on one payroll date, including the dependency closure. |
| **Retention class** | The manifest classification that drives retention: `PAYROLL_STATUTORY`, `OPERATIONAL`, `CONFIGURATION`, or `TRANSIENT`. |
| **Rollback window** | The configured number of days after an upgrade during which a rollback may be requested, subject to safety checks. |
| **Sandbox** | A controlled certification environment with synthetic or masked payroll data, separate from production. |
| **Semantic version** | A `MAJOR.MINOR.PATCH` version with optional pre-release and build metadata, compared by PPL-ALG-001. |
| **Supported baseline** | The lowest plugin version the vendor still supports for the payroll platform version in use; an installed version below it is version drift. |
| **Test run** | One execution of the certification suite against a plugin version, with totals, findings, coverage, and evidence. |
| **Vendor attestation** | The vendor's signed statement that a version conforms to its manifest, has no undeclared data access, and is supported for a stated period. |
| **Version pin** | A deliberate activation of a lower, still-supported version at a more specific scope than the version active at a broader scope, with approval and a dated upgrade plan. |

## Appendix C. Standalone Build Checklist

An independent team can build and accept PPL with this specification and the stubs in §7.8. The
minimum build kit is:

1. **Registry and catalog:** plugin identity, vendor, version, manifest, capability, dependency,
   conflict, licence, installation, activation, configuration, upgrade, rollback, suspension,
   removal, advisory, health, and audit records with the fields and invariants in §2.1.
2. **Manifest validator:** all validation rules in §4.3, with field-level findings and the errors in
   §4.4; no version can proceed on an Invalid manifest.
3. **Extension-point registry stub:** the seven extension-point types, contract version `1.0.0`, two
   legal entities, two pay groups, monthly open periods, and a binding register that accepts, rejects,
   and replays activation requests per `EXT-PPL-PYR-01`.
4. **Compatibility and dependency engine:** PPL-ALG-001 and PPL-ALG-002, including range grammar,
   highest-satisfying-version selection, cycle detection, depth limit, conflict detection, and
   activation order.
5. **Certification harness:** sandbox with fixture and masked-data modes, 120-test reference suite,
   statutory and payment-file critical tests, security review checklist, and the decision logic in
   PPL-ALG-006.
6. **Scope resolution:** PPL-ALG-003 with global, country, legal-entity, and pay-group specificity,
   effective dates, ambiguity detection, and version pinning.
7. **Lifecycle engine:** installation, activation, configuration, upgrade, rollback, suspension,
   removal, and retirement with the state machines in §2.4 and the audit entries in §9.3.
8. **Isolation controls:** declaration validation, runtime declared-scope enforcement, control-breach
   recording, and the prohibition on core writes, posting, approvals, and period control.
9. **Approval and SoD engine:** the approval matrix in §9.2 and the prohibited pairs in §9.1, with
   scope authority and emergency ratification.
10. **Events:** all published events in §7.4, consumed events in §7.5, duplicate and out-of-order
    behavior, and the no-posting contract in §7.6.
11. **Reports:** PPL-RPT-001 to PPL-RPT-015 with grain, parameters, totals, drill-down, and
    reconciliation meaning.
12. **Configuration and retention:** PPL-CFG-001 to PPL-CFG-022, retention calculation PPL-ALG-008,
    legal hold, export, and deletion evidence.
13. **Optional-peer stubs:** PSC, HRS, CSB, GNL, and vendor feed stubs with the success, business-failure,
    and unavailable scenarios in §7.8.
14. **Degraded modes:** every mode in §7.7, including the no-PYR mode that permits registry and
    certification but no production activation.
15. **Acceptance suite:** contract scenarios CT-01 to CT-27, the state transitions in §2.4, the
    calculations in §4.2, and the worked examples in §5.
16. **Evidence pack:** manifests, checksums, test runs, approvals, snapshots, migration reconciliation,
    advisories, health, retention, and audit trail available to the Internal Auditor.
17. **No-posting check:** no journal schema, no account purpose, no posting template, no reversal, and
    no `source_event_id` anywhere in the build; a plugin that declares posting is rejected.
18. **Open questions and assumptions:** PPL-OQ-001 to PPL-OQ-008 and A1 to A7 recorded as project
    decisions before production use in a new country.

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

**Global data in this module:** the plugin product catalog may be global; plugin versions, installations, activations, and certifications are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| PluginVersion | `(tenant_id, plugin_id, version_number)` |
| PluginInstallation | `(tenant_id, legal_entity_id, installation_id)` |
| PluginActivation | `(tenant_id, installation_id, effective_from)` |
| PluginCertification | `(tenant_id, plugin_version_id, certification_number)` |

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

