---
module_id: TNA
module_name: Time and Attendance
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [HRS]
  optional: [PYR, GED, JUR, CSB]
provides_to: [PYR, HRS, GED]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Time and Attendance — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-08 | ERP Functional Specs project | Initial specification of the Time and Attendance module (TNA): biometric devices and enrollment, punch capture and offline sync, shifts and rosters, attendance calculation, overtime and exceptions, timesheets, payroll time input, biometric privacy, audit, and reporting. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Time and Attendance module (TNA) captures when employees work, applies the organization's shifts,
rosters, calendars, and attendance rules, calculates worked time, lateness, absence, and overtime, and
hands an approved time input to Payroll. It supports **biometric check-in and check-out** — fingerprint,
face, palm, or another approved modality — together with manual, mobile, and device-file capture.

TNA is a **time-capture, calculation, approval, and evidence** module. It does not own the employee
master, leave entitlement, pay calculation, or payroll posting. HRS owns the employee and leave; PYR owns
gross-to-net pay and payroll postings; TNA supplies the approved time and attendance input. TNA does not
open doors or control physical access; that belongs to a separate security system. TNA stores
biometric **templates and match results**, not raw fingerprint images or face images, unless a
separate, approved evidentiary capture is explicitly configured.

The module is deliberately **device-neutral and privacy-aware**. A biometric terminal is an external
capture device; TNA defines the business events, the template lifecycle, the matching outcome, the
attendance rules, and the evidence, not the vendor SDK or the physical installation.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Every employee's attendance is captured and explainable | Every attendance day has punches, a shift, a roster, a calculated result, and an approval status. |
| Biometric capture is reliable and auditable | Every punch has a device, a template match result, a timestamp, a direction, and an evidence hash. |
| Offline terminals do not lose time | Every device buffer is synced, deduplicated, and reconciled to the device log. |
| Overtime and premiums are correct | Every overtime hour has a rule, a rate category, an approval, and a payroll input. |
| Exceptions are resolved before payroll | Missing punches, device failures, and disputes have an owner, a correction, and an approval before the payroll cut-off. |
| Leave and attendance agree | Approved leave reduces expected time and does not create a false absence. |
| Biometric data is lawful and protected | Consent, notice, template protection, retention, deletion, and access are recorded and auditable. |
| The module works before its peers exist | An employee import, a manual punch register, and an export mode allow standalone acceptance without HRS or PYR. |

### 1.3 In Scope

1. **Biometric devices.** Registration, site/zone assignment, direction, time zone, clock synchronization,
   health, firmware/version reference, offline buffer, and device lifecycle.
2. **Biometric enrollment.** Employee enrollment, template version, modality, quality result, consent,
   activation, suspension, renewal, deletion, and audit. Templates are matched by the device or a
   certified matcher; TNA records the result.
3. **Punch capture.** Check-in, check-out, break start/end, transfer, overtime start/end, manual punch,
   mobile punch, and device-file import; duplicate and conflict detection.
4. **Offline capture and sync.** Local buffering, batch sync, sequence reconciliation, clock-skew
   detection, and replay protection.
5. **Shifts and rosters.** Shift definitions, patterns, rotation, roster assignment, shift swaps,
   holidays, rest days, and grace periods.
6. **Attendance calculation.** Worked time, late arrival, early departure, absence, overtime, night
   premium, holiday/rest-day premium, paid/unpaid break, rounding, and day/period aggregation.
7. **Leave integration.** Approved leave reduces expected time; leave types and balances remain in HRS.
8. **Exceptions and corrections.** Missing punch, device failure, biometric mismatch, unauthorized
   overtime, and disputed time; correction, approval, and evidence.
9. **Timesheets.** Period timesheet, employee/manager approval, lock, and payroll cut-off.
10. **Payroll time input.** Approved regular, overtime, premium, absence, and paid/unpaid hours handed to
    PYR, with reconciliation.
11. **Privacy, audit, and reporting.** Consent, notice, access, masking, retention, deletion, legal hold,
    audit trail, and attendance/device/compliance reports.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Employee master, contract, job, org unit, leave entitlement and balances | Owned by HRS. TNA consumes a local view. |
| Gross-to-net pay, pay elements, statutory deductions, payroll postings | Owned by PYR. TNA supplies hours and premium categories. |
| Physical access control, door opening, turnstiles, CCTV | Owned by a separate security/access-control system. TNA may consume a capture event but does not control access. |
| Raw biometric images and vendor SDKs | TNA stores templates and match results; the device or certified matcher performs the match. |
| Device installation, cabling, power, and network | Physical/IT operations. TNA records the device and its status. |
| Payroll tax, social insurance, EOSB, WPS | Owned by PYR and the payroll regulatory modules. |
| Project costing and billing of time | Owned by Projects (when present); TNA supplies approved hours. |
| Legal advice on biometric privacy | External. TNA records consent, notice, and the legal review. |
| Technical protocol, device SDK, database schema, UI | Project-wide exclusion. TNA defines business events, fields, statuses, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Time and Attendance Administrator** | Owns devices, shifts, rosters, rules, and the attendance calendar; resolves configuration issues. |
| **HRS Administrator** | Maintains employee data and leave; confirms employment status and eligibility. |
| **Payroll Manager** | Consumes the approved time input; reconciles hours to payroll. |
| **Line Manager** | Reviews attendance, approves timesheets, overtime, and corrections. |
| **Employee** | Checks in/out, views their attendance, requests a correction, and confirms their timesheet. |
| **Biometric Device** | Captures a template match and a punch event; buffers offline; syncs to TNA. |
| **Device Technician** | Installs, enrolls, maintains, and retires devices; records evidence. |
| **Data Protection Officer** | Approves biometric notice, consent, retention, access, and deletion. |
| **Internal Auditor** | Samples punches, calculations, corrections, approvals, and device logs. |
| **External Device Vendor** | Supplies the device and firmware; supports the integration. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **TNA** | The Time and Attendance module. |
| **Biometric device** | A terminal that captures a biometric modality and produces a match result and punch event. |
| **Biometric template** | A mathematical representation of a biometric feature used for matching; not a raw image. |
| **Enrollment** | The process of capturing and activating an employee's biometric template on a device or matcher. |
| **Punch** | A check-in, check-out, break, transfer, or overtime event with a timestamp, device, direction, and match result. |
| **Direction** | Whether a punch is `IN`, `OUT`, `BREAK_START`, `BREAK_END`, `TRANSFER`, `OT_START`, or `OT_END`. |
| **Shift** | A defined working window with start, end, break, grace, and premium rules. |
| **Roster** | The assignment of shifts to employees over a period. |
| **Attendance day** | The calculated attendance result for an employee and work date. |
| **Expected time** | The time the employee is scheduled to work after leave, holiday, and rest-day adjustments. |
| **Worked time** | The time actually worked, net of unpaid breaks and adjusted for approved events. |
| **Overtime** | Time worked beyond the scheduled or statutory threshold, subject to the configured rule. |
| **Exception** | A missing, conflicting, or unauthorized attendance event that requires resolution. |
| **Timesheet** | The period summary of attendance, overtime, and exceptions approved for payroll. |
| **Payroll time input** | The approved hours and premium categories handed to Payroll. |
| **Device buffer** | The local queue of punches on a device when it cannot reach TNA. |
| **Match result** | The outcome of a biometric match: matched, rejected, ambiguous, or device error. |

---

## 2. Domain Model

### 2.1 Owned Entities

TNA owns biometric devices, enrollments, punch events, shift patterns, roster assignments, attendance
days, exceptions, timesheets, payroll time inputs, and attendance rule packs. It does not own the
employee master, leave balances, pay elements, payroll results, or access-control decisions.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key and every tenant-scoped unique key, foreign key, and index. Global reference
entities are listed in Appendix D. Every money, rate, percentage, quantity, and duration is an exact
decimal equivalent to Java `BigDecimal`, stored as PostgreSQL `NUMERIC`; binary floating point is not
used.

#### 2.1.1 BiometricDevice

```json
{
  "name": "BiometricDevice",
  "description": "A biometric terminal registered to a site and zone, with modality, direction, clock, and status.",
  "identity": ["tenant_id", "device_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "device_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "device_code", "type": "string(60)", "required": true},
    {"name": "serial_number", "type": "string(80)", "required": true},
    {"name": "site_id", "type": "uuid", "required": true},
    {"name": "zone_code", "type": "string(40)", "required": true},
    {"name": "modality", "type": "enum(FINGERPRINT|FACE|PALM|IRIS|CARD|PIN|MULTI)", "required": true},
    {"name": "direction_mode", "type": "enum(IN_OUT|IN_ONLY|OUT_ONLY|MULTI)", "required": true},
    {"name": "time_zone", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(REGISTERED|ACTIVE|OFFLINE|MAINTENANCE|RETIRED)", "required": true},
    {"name": "last_seen_at", "type": "datetime", "required": false},
    {"name": "firmware_version", "type": "string(40)", "required": false}
  ],
  "invariants": [
    "serial_number is unique within the tenant",
    "a RETIRED device accepts no new punches",
    "the device time zone is a configured IANA zone",
    "an ACTIVE device has at least one enrollment or a configured enrollment mode"
  ]
}
```

#### 2.1.2 BiometricEnrollment

```json
{
  "name": "BiometricEnrollment",
  "description": "An employee's biometric enrollment on a device or matcher, with consent, template version, and status.",
  "identity": ["tenant_id", "enrollment_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "enrollment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "device_id", "type": "ref(BiometricDevice)", "required": false},
    {"name": "modality", "type": "enum(FINGERPRINT|FACE|PALM|IRIS|MULTI)", "required": true},
    {"name": "template_version", "type": "string(40)", "required": true},
    {"name": "template_ref", "type": "string(120)", "required": true},
    {"name": "quality_score", "type": "decimal(9,4)", "required": false},
    {"name": "consent_ref", "type": "string(120)", "required": true},
    {"name": "status", "type": "enum(PENDING|ACTIVE|SUSPENDED|EXPIRED|REVOKED)", "required": true},
    {"name": "enrolled_at", "type": "datetime", "required": true},
    {"name": "expires_on", "type": "date", "required": false}
  ],
  "invariants": [
    "one ACTIVE enrollment per employee, device, and modality",
    "an ACTIVE enrollment has a consent reference",
    "a template reference is not a raw biometric image",
    "a REVOKED enrollment cannot produce a new match"
  ]
}
```

#### 2.1.3 PunchEvent

```json
{
  "name": "PunchEvent",
  "description": "A captured attendance event with employee, device, timestamp, direction, match result, and source.",
  "identity": ["tenant_id", "punch_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "punch_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "device_id", "type": "ref(BiometricDevice)", "required": false},
    {"name": "punch_at", "type": "datetime", "required": true},
    {"name": "direction", "type": "enum(IN|OUT|BREAK_START|BREAK_END|TRANSFER|OT_START|OT_END)", "required": true},
    {"name": "source", "type": "enum(BIOMETRIC|CARD|PIN|MANUAL|MOBILE|FILE|API)", "required": true},
    {"name": "match_result", "type": "enum(MATCHED|REJECTED|AMBIGUOUS|DEVICE_ERROR|NOT_APPLICABLE)", "required": true},
    {"name": "device_sequence", "type": "integer", "required": false},
    {"name": "offline_captured", "type": "bool", "required": true},
    {"name": "status", "type": "enum(RAW|ACCEPTED|DUPLICATE|CONFLICT|CORRECTED|VOID)", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "punch_at is within the device's clock-skew tolerance",
    "a BIOMETRIC punch has a match_result other than NOT_APPLICABLE",
    "a DUPLICATE or VOID punch is not used in attendance calculation",
    "a punch is immutable after ACCEPTED; a correction creates a new event"
  ]
}
```

#### 2.1.4 ShiftPattern

```json
{
  "name": "ShiftPattern",
  "description": "A shift definition with start, end, break, grace, and premium rules.",
  "identity": ["tenant_id", "shift_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "shift_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "shift_code", "type": "string(40)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "start_time", "type": "time", "required": true},
    {"name": "end_time", "type": "time", "required": true},
    {"name": "break_minutes", "type": "integer", "required": true},
    {"name": "grace_in_minutes", "type": "integer", "required": true},
    {"name": "grace_out_minutes", "type": "integer", "required": true},
    {"name": "night_shift", "type": "bool", "required": true},
    {"name": "overtime_rule_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|DEPRECATED|RETIRED)", "required": true}
  ],
  "invariants": [
    "shift_code is unique within the tenant",
    "break_minutes is less than the shift duration",
    "a shift across midnight is marked night_shift",
    "a RETIRED shift is not assigned to a new roster"
  ]
}
```

#### 2.1.5 RosterAssignment

```json
{
  "name": "RosterAssignment",
  "description": "The assignment of a shift to an employee for a work date, with rest day and holiday flags.",
  "identity": ["tenant_id", "roster_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "roster_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "work_date", "type": "date", "required": true},
    {"name": "shift_id", "type": "ref(ShiftPattern)", "required": true},
    {"name": "is_rest_day", "type": "bool", "required": true},
    {"name": "is_holiday", "type": "bool", "required": true},
    {"name": "status", "type": "enum(PLANNED|CONFIRMED|SWAPPED|CANCELLED)", "required": true},
    {"name": "source", "type": "enum(ROSTER|SWAP|OVERTIME|MANUAL)", "required": true}
  ],
  "invariants": [
    "one active roster per employee and work date",
    "a rest day has no expected working time",
    "a holiday is derived from the configured calendar or overridden with evidence",
    "a swap preserves the prior assignment for audit"
  ]
}
```

#### 2.1.6 AttendanceDay

```json
{
  "name": "AttendanceDay",
  "description": "The calculated attendance result for an employee and work date.",
  "identity": ["tenant_id", "attendance_day_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "attendance_day_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "work_date", "type": "date", "required": true},
    {"name": "shift_id", "type": "ref(ShiftPattern)", "required": false},
    {"name": "expected_minutes", "type": "integer", "required": true},
    {"name": "worked_minutes", "type": "integer", "required": true},
    {"name": "late_minutes", "type": "integer", "required": true},
    {"name": "early_leave_minutes", "type": "integer", "required": true},
    {"name": "absence_minutes", "type": "integer", "required": true},
    {"name": "overtime_minutes", "type": "integer", "required": true},
    {"name": "paid_leave_minutes", "type": "integer", "required": true},
    {"name": "status", "type": "enum(OPEN|CALCULATED|EXCEPTION|APPROVED|LOCKED|PAID)", "required": true},
    {"name": "rule_pack_id", "type": "ref(TnaRulePack)", "required": true}
  ],
  "invariants": [
    "worked_minutes is not negative",
    "expected_minutes is zero on a rest day or full-day approved leave",
    "late_minutes and early_leave_minutes are not negative",
    "a LOCKED or PAID day is immutable; a correction creates an adjustment"
  ]
}
```

#### 2.1.7 AttendanceException

```json
{
  "name": "AttendanceException",
  "description": "A missing, conflicting, or unauthorized attendance event that requires resolution.",
  "identity": ["tenant_id", "exception_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "exception_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "work_date", "type": "date", "required": true},
    {"name": "exception_type", "type": "enum(MISSING_PUNCH|DUPLICATE_PUNCH|CLOCK_SKEW|DEVICE_OFFLINE|BIOMETRIC_MISMATCH|UNAUTHORIZED_OVERTIME|LEAVE_CONFLICT|OTHER)",
     "required": true},
    {"name": "severity", "type": "enum(LOW|MEDIUM|HIGH|CRITICAL)", "required": true},
    {"name": "status", "type": "enum(OPEN|IN_REVIEW|CORRECTED|APPROVED|REJECTED|CLOSED)", "required": true},
    {"name": "owner_role", "type": "string(80)", "required": true},
    {"name": "correction_ref", "type": "string(120)", "required": false},
    {"name": "evidence_ref", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "a CLOSED exception has a resolution and evidence",
    "a HIGH or CRITICAL exception has a line-manager approval",
    "an exception is never deleted; it is closed or rejected"
  ]
}
```

#### 2.1.8 Timesheet

```json
{
  "name": "Timesheet",
  "description": "A period summary of attendance, overtime, and exceptions approved for payroll.",
  "identity": ["tenant_id", "timesheet_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "timesheet_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "regular_minutes", "type": "integer", "required": true},
    {"name": "overtime_minutes", "type": "integer", "required": true},
    {"name": "premium_minutes", "type": "integer", "required": true},
    {"name": "absence_minutes", "type": "integer", "required": true},
    {"name": "paid_leave_minutes", "type": "integer", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|APPROVED|REJECTED|LOCKED|PAID)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false}
  ],
  "invariants": [
    "period_end is later than period_start",
    "regular + overtime + premium + absence + paid leave equals the period total",
    "an APPROVED timesheet is immutable; a correction creates a new version",
    "a PAID timesheet is reconciled to payroll"
  ]
}
```

#### 2.1.9 PayrollTimeInput

```json
{
  "name": "PayrollTimeInput",
  "description": "The approved hours and premium categories handed to Payroll for a period.",
  "identity": ["tenant_id", "time_input_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "time_input_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "timesheet_id", "type": "ref(Timesheet)", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "lines", "type": "array(object(code, minutes, rate_category, cost_center))", "required": true},
    {"name": "status", "type": "enum(PREPARED|SENT|ACCEPTED|REJECTED|RECONCILED)", "required": true},
    {"name": "hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "the sum of line minutes equals the approved timesheet total",
    "each line has a payroll code and a rate category",
    "an ACCEPTED input is reconciled to PYR before it is closed"
  ]
}
```

#### 2.1.10 TnaRulePack

```json
{
  "name": "TnaRulePack",
  "description": "An effective-dated set of attendance rules for a jurisdiction, site, or employee population.",
  "identity": ["tenant_id", "rule_pack_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(20)", "required": false},
    {"name": "domain_code", "type": "enum(ATTENDANCE|OVERTIME|ROUNDING|BIOMETRIC|CALENDAR)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "parameters", "type": "object", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_references", "type": "array(string(120))", "required": false},
    {"name": "legal_review_status", "type": "enum(PENDING|APPROVED|REJECTED|NOT_REQUIRED)", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUPERSEDED|RETIRED)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "one ACTIVE pack per domain, jurisdiction, and date",
    "a pack used for a statutory rule has an APPROVED legal review",
    "a SUPERSEDED pack remains readable for reconstruction"
  ]
}
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by TNA | Freshness | Fallback |
|---|---|---|---|---|
| Employee | HRS | employee ID, legal entity, org unit, job, employment type, status, work location, manager | Daily or on change | Manual employee import |
| Leave request | HRS | employee, leave type, start, end, approved minutes, status | On approval | Manual leave register |
| Holiday calendar | HRS/JUR | date, jurisdiction, holiday name, paid/unpaid | Annual or on change | Manual calendar |
| Jurisdiction / labor rules | JUR | jurisdiction, overtime and working-time parameters | At rule-pack activation | Manual rule pack |
| Document / work eligibility | GED | employee, document type, expiry, eligibility status | Daily | Manual eligibility check |
| Payroll period and codes | PYR | period, pay group, time-input codes, cut-off | At payroll close | Manual payroll code list |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `BiometricDevice` → `BiometricEnrollment` | one to many | A device may host many enrollments. |
| `BiometricEnrollment` → `PunchEvent` | one to many | A punch cites the enrollment or device match. |
| `ShiftPattern` → `RosterAssignment` | one to many | A shift is assigned to many employees and dates. |
| `RosterAssignment` → `AttendanceDay` | one to many | A work date has one attendance day. |
| `AttendanceDay` → `AttendanceException` | one to many | An attendance day may have exceptions. |
| `Timesheet` → `AttendanceDay` | one to many | A timesheet aggregates attendance days. |
| `Timesheet` → `PayrollTimeInput` | one to one | An approved timesheet produces one current input. |
| `TnaRulePack` → `AttendanceDay` | one to many | Every calculation cites the pack. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 Biometric Device

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Register | Serial and site known | `REGISTERED` | Device record |
| `REGISTERED` | Activate | Enrollment and connectivity verified | `ACTIVE` | Accepts punches |
| `ACTIVE` | Go offline | Heartbeat missed | `OFFLINE` | Buffer mode |
| `OFFLINE` | Reconnect | Sync succeeds | `ACTIVE` | Buffered punches imported |
| `ACTIVE` | Maintain | Firmware/service | `MAINTENANCE` | Punches paused or buffered |
| any | Retire | No dependency | `RETIRED` | No new punches |

#### 2.4.2 Punch Event

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Capture | Device/employee known | `RAW` | Event stored |
| `RAW` | Accept | Match and clock valid, no duplicate | `ACCEPTED` | Used in attendance |
| `RAW` | Duplicate | Same employee, device, direction, and window | `DUPLICATE` | Excluded |
| `RAW` | Conflict | Contradictory direction or time | `CONFLICT` | Exception opened |
| `ACCEPTED` | Correct | Approved correction | `CORRECTED` | New event and audit |

#### 2.4.3 Attendance Day

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open | Roster and punches available | `OPEN` | Day record |
| `OPEN` | Calculate | Rules and leave applied | `CALCULATED` | Minutes computed |
| `CALCULATED` | Exception | Missing/conflicting punch | `EXCEPTION` | Case opened |
| `CALCULATED` or `EXCEPTION` | Approve | Manager approves | `APPROVED` | Timesheet eligible |
| `APPROVED` | Lock | Payroll cut-off | `LOCKED` | Immutable |
| `LOCKED` | Pay | Payroll accepted | `PAID` | Reconciled |

#### 2.4.4 Timesheet

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Period and days available | `DRAFT` | Aggregation |
| `DRAFT` | Submit | Employee confirms | `SUBMITTED` | Manager review |
| `SUBMITTED` | Approve | Manager approves | `APPROVED` | Payroll input |
| `SUBMITTED` | Reject | Manager rejects | `REJECTED` | Rework |
| `APPROVED` | Lock | Payroll cut-off | `LOCKED` | Immutable |
| `LOCKED` | Pay | Payroll accepts | `PAID` | Reconciled |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| TNA-INV-001 | Every punch has an employee, a timestamp, a direction, a source, and a match result. |
| TNA-INV-002 | A biometric template is never stored as a raw image in the core attendance record. |
| TNA-INV-003 | An active enrollment has a consent reference and a template version. |
| TNA-INV-004 | A duplicate or conflicting punch is excluded from calculation until resolved. |
| TNA-INV-005 | Every attendance day cites the rule pack used. |
| TNA-INV-006 | Approved leave reduces expected time and does not create a false absence. |
| TNA-INV-007 | Overtime is calculated only under an active rule and an approval. |
| TNA-INV-008 | A locked or paid attendance day is immutable; a correction creates an adjustment. |
| TNA-INV-009 | A payroll time input reconciles to the approved timesheet. |
| TNA-INV-010 | Biometric access, changes, and deletions are audited. |
| TNA-INV-011 | TNA posts no journal entries and calculates no gross-to-net pay. |
| TNA-INV-012 | Money, rates, percentages, and durations are exact decimals stored as `NUMERIC`. |
| TNA-INV-013 | Every tenant-scoped record begins its primary key with `tenant_id`. |

---

## 3. Functional Requirements

### 3.1 Devices and Enrollment

#### TNA-FR-001 — Register a biometric device

- **Priority:** Must
- **Actors:** Time and Attendance Administrator, Device Technician
- **Statement:** The module shall register a biometric device with its code, serial number, site, zone,
  modality, direction mode, time zone, firmware reference, and status.
- **Preconditions:** The site and zone exist.
- **Trigger:** Device installation or replacement.
- **Outcome:** A `BiometricDevice` in `REGISTERED` or `ACTIVE`.
- **Rules:** TNA-BR-001, TNA-BR-002
- **Acceptance criteria:**
  1. Given a fingerprint terminal at a Dubai site, when registered, then the device records the site,
     zone, modality, and time zone.
  2. Given a duplicate serial number, when saved, then the module rejects it with TNA-E-001.
  3. Given a retired device, when a new punch arrives, then the module rejects the punch with
     TNA-E-002.

#### TNA-FR-002 — Enroll an employee biometric

- **Priority:** Must
- **Actors:** HRS Administrator, Time and Attendance Administrator
- **Statement:** The module shall enroll an employee's biometric template on a device or matcher, with
  the modality, template version, quality result, consent reference, activation date, and status.
- **Preconditions:** The employee is active; consent is recorded.
- **Trigger:** Hire, device change, or re-enrollment.
- **Outcome:** A `BiometricEnrollment` in `ACTIVE` or `PENDING`.
- **Rules:** TNA-BR-003, TNA-BR-004
- **Acceptance criteria:**
  1. Given an active employee with consent, when enrolled, then the enrollment is `ACTIVE` and the
     template reference is recorded.
  2. Given an enrollment without consent, when saved, then the module rejects it with TNA-E-003.
  3. Given a second active enrollment for the same employee, device, and modality, when saved, then
     the module rejects it with TNA-E-004.

#### TNA-FR-003 — Manage consent and template lifecycle

- **Priority:** Must
- **Actors:** Data Protection Officer, HRS Administrator
- **Statement:** The module shall record biometric notice and consent, support template suspension,
  renewal, revocation, and deletion, and shall prevent a revoked template from producing a new match.
- **Preconditions:** The enrollment exists.
- **Trigger:** Consent change, employee exit, device change, or retention expiry.
- **Outcome:** An updated enrollment with an auditable lifecycle.
- **Rules:** TNA-BR-005, TNA-BR-006
- **Acceptance criteria:**
  1. Given a revoked consent, when the employee punches, then the punch is rejected and the consent
     status is recorded.
  2. Given an employee exit, when the template is deleted, then the deletion is audited and the
     template reference is voided.
  3. Given a retention expiry, when the template is reviewed, then the template is deleted or renewed
     with evidence.

#### TNA-FR-004 — Assign a device to a site and direction

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall assign each device to a site and zone, define its direction mode
  (in/out/multi), and enforce the assignment when a punch is attributed.
- **Preconditions:** The device and site exist.
- **Trigger:** Installation, relocation, or a direction change.
- **Outcome:** An updated device assignment with effective dates.
- **Rules:** TNA-BR-007
- **Acceptance criteria:**
  1. Given an IN-only device, when a check-out is captured, then the module records a direction
     conflict with TNA-E-005.
  2. Given a device relocation, when effective-dated, then the prior assignment remains for historical
     punches.
  3. Given a multi-direction device, when a punch is captured, then the direction is inferred from the
     employee's last accepted punch and the configured rule.

#### TNA-FR-005 — Monitor device health and offline buffer

- **Priority:** Must
- **Actors:** Time and Attendance Administrator, Device Technician
- **Statement:** The module shall monitor device heartbeat, clock skew, buffer depth, firmware, and
  status, and shall alert when a device is offline or its buffer is approaching capacity.
- **Preconditions:** The device is active.
- **Trigger:** Heartbeat, scheduled check, or a device event.
- **Outcome:** A device-health record and an alert.
- **Rules:** TNA-BR-008
- **Acceptance criteria:**
  1. Given no heartbeat for the configured interval, when monitoring runs, then the device is `OFFLINE`
     and an alert is raised.
  2. Given a clock skew above the tolerance, when detected, then the punches are flagged with
     TNA-E-006.
  3. Given a buffer above the warning threshold, when detected, then the technician is notified.

### 3.2 Punch Capture

#### TNA-FR-006 — Capture a check-in

- **Priority:** Must
- **Actors:** Employee, Biometric Device
- **Statement:** The module shall capture a check-in with the employee, device, timestamp, direction,
  source, match result, and device sequence, and shall validate the enrollment, consent, and clock.
- **Preconditions:** The employee has an active enrollment or an approved alternative method.
- **Trigger:** Biometric check-in.
- **Outcome:** A `PunchEvent` in `ACCEPTED` or `CONFLICT`.
- **Rules:** TNA-BR-009, TNA-BR-010
- **Acceptance criteria:**
  1. Given a valid fingerprint match, when the employee checks in, then the punch is `ACCEPTED` with
     source `BIOMETRIC` and result `MATCHED`.
  2. Given a rejected match, when the employee tries again, then the rejection is recorded and the
     fallback method is offered.
  3. Given a punch outside the device's active window, when captured, then the punch is flagged with
     TNA-E-007.

#### TNA-FR-007 — Capture a check-out

- **Priority:** Must
- **Actors:** Employee, Biometric Device
- **Statement:** The module shall capture a check-out and shall pair it with the employee's open
  check-in for the work date and shift.
- **Preconditions:** An accepted check-in exists or the configuration allows an open check-out.
- **Trigger:** Biometric check-out.
- **Outcome:** A `PunchEvent` in `ACCEPTED` and a paired interval.
- **Rules:** TNA-BR-010, TNA-BR-011
- **Acceptance criteria:**
  1. Given an open check-in, when the employee checks out, then the interval is closed and the worked
     minutes are calculated.
  2. Given no open check-in, when a check-out is captured, then the module opens an exception with
     TNA-E-008.
  3. Given a check-out before the check-in, when captured, then the punch is `CONFLICT`.

#### TNA-FR-008 — Capture break and transfer events

- **Priority:** Should
- **Actors:** Employee, Biometric Device
- **Statement:** The module shall capture break start/end and transfer events, deduct unpaid breaks,
  and attribute transfer time to the configured cost object.
- **Preconditions:** The employee is checked in.
- **Trigger:** Break or transfer.
- **Outcome:** A `PunchEvent` and a break or transfer interval.
- **Rules:** TNA-BR-012
- **Acceptance criteria:**
  1. Given a 30-minute unpaid break, when the break ends, then 30 minutes are deducted from worked
     time.
  2. Given a paid break, when configured, then the break is not deducted.
  3. Given a transfer to a site, when captured, then the transfer interval and cost object are
     recorded.

#### TNA-FR-009 — Detect duplicate or conflicting punches

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall detect a duplicate punch within the configured window and a
  conflicting direction or overlapping interval, and shall exclude the event from calculation until it
  is resolved.
- **Preconditions:** A punch is being accepted.
- **Trigger:** Punch capture or sync.
- **Outcome:** A `DUPLICATE` or `CONFLICT` punch and, where needed, an exception.
- **Rules:** TNA-BR-013
- **Acceptance criteria:**
  1. Given the same employee, device, direction, and timestamp within the window, when the second
     punch arrives, then it is `DUPLICATE`.
  2. Given two check-ins without an intervening check-out, when the second arrives, then it is
     `CONFLICT` and an exception is opened.
  3. Given a resolved conflict, when the correction is approved, then the original is retained and the
     replacement is linked.

#### TNA-FR-010 — Sync offline punches

- **Priority:** Must
- **Actors:** Device Technician, Time and Attendance Administrator
- **Statement:** The module shall import buffered punches in device sequence, detect gaps and duplicates,
  reconcile the device log, and preserve the original offline flag.
- **Preconditions:** The device was offline and has a buffer.
- **Trigger:** Reconnection or scheduled sync.
- **Outcome:** Imported punches and a sync reconciliation record.
- **Rules:** TNA-BR-014
- **Acceptance criteria:**
  1. Given 100 buffered punches, when synced, then all 100 are imported once and the sequence is
     reconciled.
  2. Given a sequence gap, when synced, then the gap is reported with TNA-E-009.
  3. Given a replay of the same batch, when synced, then the punches are not duplicated.

#### TNA-FR-011 — Capture a manual punch with evidence

- **Priority:** Must
- **Actors:** Line Manager, Time and Attendance Administrator
- **Statement:** The module shall capture a manual punch or correction with the reason, evidence,
  approver, and effective time, and shall mark it as a non-biometric source.
- **Preconditions:** The employee and work date exist.
- **Trigger:** Missing punch, device failure, or dispute.
- **Outcome:** A `PunchEvent` with source `MANUAL` and an approval.
- **Rules:** TNA-BR-015
- **Acceptance criteria:**
  1. Given a missing check-out, when a manual punch is recorded, then the reason and evidence are
     required.
  2. Given a manual punch without approval, when saved, then the module rejects it with TNA-E-010.
  3. Given a manual punch, when attendance is calculated, then the source is shown and the result is
     flagged for audit.

### 3.3 Shifts and Rosters

#### TNA-FR-012 — Define a shift

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall define a shift with start, end, break, grace periods, night-shift
  flag, and overtime rule, and shall support shifts that cross midnight.
- **Preconditions:** The site and calendar exist.
- **Trigger:** A new shift or a shift change.
- **Outcome:** A `ShiftPattern` in `ACTIVE` or `DEPRECATED`.
- **Rules:** TNA-BR-016
- **Acceptance criteria:**
  1. Given a 22:00–06:00 shift, when saved, then it is marked night shift and the overnight duration is
     calculated.
  2. Given a break longer than the shift, when saved, then the module rejects it with TNA-E-011.
  3. Given a retired shift, when assigned to a new roster, then the module rejects it with TNA-E-012.

#### TNA-FR-013 — Assign a roster

- **Priority:** Must
- **Actors:** Time and Attendance Administrator, Line Manager
- **Statement:** The module shall assign shifts to employees over a period, mark rest days and
  holidays, and enforce one active roster per employee and work date.
- **Preconditions:** The shift and employee exist.
- **Trigger:** Roster planning or a change.
- **Outcome:** A `RosterAssignment` in `PLANNED` or `CONFIRMED`.
- **Rules:** TNA-BR-017
- **Acceptance criteria:**
  1. Given a weekly roster, when confirmed, then each employee has one shift per work date.
  2. Given a duplicate assignment for the same employee and date, when saved, then the module rejects
     it with TNA-E-013.
  3. Given a rest day, when attendance is calculated, then expected time is zero.

#### TNA-FR-014 — Apply calendars and holidays

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall apply the site, jurisdiction, and employee calendars, including
  public holidays, rest days, and configured exceptions, to expected time and premium calculation.
- **Preconditions:** The calendar exists.
- **Trigger:** Roster planning or calculation.
- **Outcome:** A calendar-applied attendance day.
- **Rules:** TNA-BR-018
- **Acceptance criteria:**
  1. Given a public holiday, when the employee works, then the holiday premium rule applies.
  2. Given a holiday with no work, when calculated, then expected time is zero and the day is not an
     absence.
  3. Given a calendar change after the payroll lock, when recalculated, then a correction is required.

#### TNA-FR-015 — Handle a shift swap

- **Priority:** Should
- **Actors:** Line Manager, Time and Attendance Administrator
- **Statement:** The module shall record a shift swap between employees, preserve the prior assignment,
  require approval, and recalculate both employees' expected time.
- **Preconditions:** Both employees have assignments.
- **Trigger:** Swap request.
- **Outcome:** Swapped rosters with approval evidence.
- **Rules:** TNA-BR-019
- **Acceptance criteria:**
  1. Given an approved swap, when confirmed, then both rosters show the swapped shift and the prior
     assignment is retained.
  2. Given a swap without approval, when saved, then the module rejects it with TNA-E-014.
  3. Given a swap after the payroll lock, when approved, then an adjustment is required.

### 3.4 Attendance Calculation

#### TNA-FR-016 — Calculate worked time

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall calculate worked time from accepted punches, pairing check-in and
  check-out, deducting unpaid breaks, and applying the configured rounding.
- **Preconditions:** The punches and roster exist.
- **Trigger:** End of day, sync, or scheduled calculation.
- **Outcome:** An `AttendanceDay` with worked minutes and the rule pack.
- **Rules:** TNA-BR-020, TNA-BR-021
- **Acceptance criteria:**
  1. Given check-in 08:00 and check-out 17:00 with a 60-minute unpaid break, when calculated, then
     worked time is 480 minutes.
  2. Given a rounding rule of 15 minutes, when the punch is 08:07, then the rounded time follows the
     configured direction.
  3. Given an overnight shift, when calculated, then the interval crosses midnight correctly.

#### TNA-FR-017 — Calculate lateness and early leave

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall compare the accepted punches to the shift start and end, apply grace
  periods, and calculate late and early-leave minutes.
- **Preconditions:** The shift and punches exist.
- **Trigger:** Attendance calculation.
- **Outcome:** Late and early-leave minutes on the attendance day.
- **Rules:** TNA-BR-021
- **Acceptance criteria:**
  1. Given a shift start 08:00, grace 10 minutes, and check-in 08:07, when calculated, then lateness is
     zero.
  2. Given check-in 08:15, when calculated, then lateness is 5 minutes after grace.
  3. Given an approved late arrival, when calculated, then the lateness is excused and recorded.

#### TNA-FR-018 — Calculate absence

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall calculate absence from expected time minus worked time, approved paid
  leave, approved unpaid leave, and excused time.
- **Preconditions:** The roster and leave data exist.
- **Trigger:** Attendance calculation.
- **Outcome:** Absence minutes on the attendance day.
- **Rules:** TNA-BR-022
- **Acceptance criteria:**
  1. Given expected 480 minutes, worked 480, when calculated, then absence is zero.
  2. Given expected 480, worked 0, and approved paid leave 480, when calculated, then absence is zero
     and paid leave is 480.
  3. Given expected 480, worked 240, and no leave, when calculated, then absence is 240 minutes.

#### TNA-FR-019 — Calculate overtime

- **Priority:** Must
- **Actors:** Time and Attendance Administrator, Line Manager
- **Statement:** The module shall calculate overtime under the active rule, distinguish approved and
  unapproved overtime, and apply daily, weekly, and period thresholds.
- **Preconditions:** The worked time and rule exist.
- **Trigger:** Attendance calculation or approval.
- **Outcome:** Overtime minutes and a rate category.
- **Rules:** TNA-BR-023, TNA-BR-024
- **Acceptance criteria:**
  1. Given a daily threshold of 480 minutes and 540 worked, when calculated, then 60 overtime minutes
     are recorded.
  2. Given unapproved overtime, when calculated, then the minutes are held and an exception is opened.
  3. Given a weekly threshold, when the week exceeds it, then the weekly overtime rule applies.


#### TNA-FR-020 — Calculate night, holiday, and rest-day premiums

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall classify worked minutes as regular, night, holiday, or rest-day under
  the active rule pack, and shall assign the premium category used by Payroll.
- **Preconditions:** The shift, calendar, and punches exist.
- **Trigger:** Attendance calculation.
- **Outcome:** Premium minutes by category on the attendance day.
- **Rules:** TNA-BR-025
- **Acceptance criteria:**
  1. Given a night shift from 22:00 to 06:00, when calculated, then the night minutes are classified.
  2. Given work on a public holiday, when calculated, then the holiday premium category applies.
  3. Given work on a rest day, when calculated, then the rest-day premium category applies and the
     configured approval is required.

#### TNA-FR-021 — Calculate payable hours by category

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall summarize the period's regular, overtime, premium, absence, and paid
  leave minutes into payable categories with the cost object where configured.
- **Preconditions:** The attendance days are calculated or approved.
- **Trigger:** Timesheet preparation.
- **Outcome:** A categorized payable-hours summary.
- **Rules:** TNA-BR-026
- **Acceptance criteria:**
  1. Given a period with 9,600 regular minutes and 300 overtime minutes, when summarized, then the
     categories are separate and reconcile to the total.
  2. Given a cost-center allocation, when summarized, then each line carries the cost object.
  3. Given an uncategorized minute, when summarized, then the module rejects the summary with
     TNA-E-016.

#### TNA-FR-022 — Integrate approved leave

- **Priority:** Must
- **Actors:** HRS Administrator, Line Manager
- **Statement:** The module shall consume approved leave, reduce expected time for the leave period,
  distinguish paid and unpaid leave, and prevent a leave day from being calculated as an absence.
- **Preconditions:** The leave request is approved in HRS.
- **Trigger:** Leave approval or attendance calculation.
- **Outcome:** An attendance day with paid or unpaid leave minutes.
- **Rules:** TNA-BR-022
- **Acceptance criteria:**
  1. Given a full-day approved paid leave, when calculated, then expected time is zero and paid leave
     is 480 minutes.
  2. Given a half-day leave, when calculated, then expected time is reduced by the leave minutes.
  3. Given a leave request that overlaps a punch, when calculated, then a leave conflict exception is
     opened.

### 3.5 Exceptions and Corrections

#### TNA-FR-023 — Detect missing punches

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall detect a missing check-in or check-out at the end of the work date or
  sync, open an exception, and hold the attendance day from payroll until resolved.
- **Preconditions:** The roster and punches exist.
- **Trigger:** End of day, sync, or scheduled calculation.
- **Outcome:** An `AttendanceException` with type `MISSING_PUNCH`.
- **Rules:** TNA-BR-027
- **Acceptance criteria:**
  1. Given a check-in without a check-out, when the day closes, then a missing-punch exception is
     opened.
  2. Given a resolved exception, when approved, then the attendance day recalculates.
  3. Given an unresolved exception at payroll cut-off, then the day is held and reported.

#### TNA-FR-024 — Correct an attendance record

- **Priority:** Must
- **Actors:** Line Manager, Time and Attendance Administrator
- **Statement:** The module shall correct a punch or attendance day with the reason, evidence, effective
  time, and the original value, and shall create a linked adjustment rather than editing the original.
- **Preconditions:** The record exists and is not locked.
- **Trigger:** Exception, dispute, or audit finding.
- **Outcome:** A correction record and a recalculated attendance day.
- **Rules:** TNA-BR-028
- **Acceptance criteria:**
  1. Given a missing check-out, when corrected with evidence, then the original is retained and the
     correction is linked.
  2. Given a locked day, when a correction is attempted, then an adjustment is required.
  3. Given a correction without a reason, when saved, then the module rejects it with TNA-E-017.

#### TNA-FR-025 — Approve a correction

- **Priority:** Must
- **Actors:** Line Manager, HRS Administrator
- **Statement:** The module shall route a correction for approval, enforce segregation of duties, and
  record the approval before the correction affects payroll.
- **Preconditions:** The correction is submitted.
- **Trigger:** Approval.
- **Outcome:** An approved correction with evidence.
- **Rules:** TNA-BR-028, TNA-BR-029
- **Acceptance criteria:**
  1. Given a correction above the configured threshold, when approved, then a second approver is
     required.
  2. Given the same person who requested the correction, when approval is attempted, then the module
     rejects it with TNA-E-018.
  3. Given approval, when the timesheet is rebuilt, then the correction is included and referenced.

#### TNA-FR-026 — Escalate unresolved exceptions

- **Priority:** Must
- **Actors:** Time and Attendance Administrator, Line Manager
- **Statement:** The module shall age exceptions, escalate them at the configured thresholds, and report
  them before the payroll cut-off.
- **Preconditions:** An open exception exists.
- **Trigger:** Scheduled aging or cut-off.
- **Outcome:** An escalation record and a cut-off exception report.
- **Rules:** TNA-BR-030
- **Acceptance criteria:**
  1. Given an exception open beyond the configured age, when the aging runs, then it is escalated.
  2. Given an unresolved exception at cut-off, when payroll input is prepared, then the employee is
     flagged and the input is held or adjusted per policy.
  3. Given a closed exception, when aged, then it is excluded.

### 3.6 Timesheets and Payroll

#### TNA-FR-027 — Build a timesheet

- **Priority:** Must
- **Actors:** Time and Attendance Administrator, Employee
- **Statement:** The module shall build a period timesheet for an employee from the attendance days,
  exceptions, leave, and adjustments, and shall show the totals and the source days.
- **Preconditions:** The period days are calculated.
- **Trigger:** Period close or employee submission.
- **Outcome:** A `Timesheet` in `DRAFT` or `SUBMITTED`.
- **Rules:** TNA-BR-031
- **Acceptance criteria:**
  1. Given a month of attendance days, when the timesheet is built, then the totals equal the sum of
     the days.
  2. Given an open exception, when the timesheet is submitted, then the module blocks it with
     TNA-E-019.
  3. Given a mid-period joiner, when the timesheet is built, then only the active days are included.

#### TNA-FR-028 — Approve a timesheet

- **Priority:** Must
- **Actors:** Line Manager, Employee
- **Statement:** The module shall route a timesheet for employee confirmation and manager approval,
  record both, and lock it at the payroll cut-off.
- **Preconditions:** The timesheet is complete.
- **Trigger:** Submission or cut-off.
- **Outcome:** An `APPROVED` or `REJECTED` timesheet.
- **Rules:** TNA-BR-032
- **Acceptance criteria:**
  1. Given employee confirmation and manager approval, when approved, then the timesheet is
     `APPROVED`.
  2. Given a rejection, when recorded, then the reason is stored and the timesheet returns to `DRAFT`.
  3. Given the cut-off, when the timesheet is approved, then it is `LOCKED`.

#### TNA-FR-029 — Produce payroll time input

- **Priority:** Must
- **Actors:** Payroll Manager, Time and Attendance Administrator
- **Statement:** The module shall produce a payroll time input with the approved regular, overtime,
  premium, absence, and paid-leave minutes, the payroll codes, the rate categories, and the cost
  objects.
- **Preconditions:** The timesheet is approved.
- **Trigger:** Payroll cycle.
- **Outcome:** A `PayrollTimeInput` in `PREPARED` or `SENT`.
- **Rules:** TNA-BR-033
- **Acceptance criteria:**
  1. Given an approved timesheet, when the input is produced, then the line minutes equal the
     timesheet totals.
  2. Given a missing payroll code, when produced, then the module rejects the input with TNA-E-020.
  3. Given a reissued input, when sent, then the prior version is superseded and retained.

#### TNA-FR-030 — Reconcile payroll time input

- **Priority:** Must
- **Actors:** Payroll Manager, Internal Auditor
- **Statement:** The module shall reconcile the payroll time input to the payroll result, detect missing
  or extra hours, and record the reconciliation evidence.
- **Preconditions:** The payroll result exists.
- **Trigger:** Payroll close or audit.
- **Outcome:** A reconciliation result and a variance case.
- **Rules:** TNA-BR-034
- **Acceptance criteria:**
  1. Given an input of 10,000 minutes and a payroll of 10,000 minutes, when reconciled, then the result
     is `RECONCILED`.
  2. Given a 60-minute variance, when reconciled, then a case is opened and the employee is identified.
  3. Given a reconciled period, when audited, then the evidence is retrievable.

### 3.7 Privacy, Audit, and Reporting

#### TNA-FR-031 — Protect biometric templates

- **Priority:** Must
- **Actors:** Data Protection Officer, Internal Auditor
- **Statement:** The module shall store biometric templates in a protected form, restrict access to
  authorized roles, mask or avoid displaying templates, log every access, and never expose a template
  in a report or event.
- **Preconditions:** An enrollment exists.
- **Trigger:** Enrollment, match, access, or export.
- **Outcome:** A protected template reference and an access record.
- **Rules:** TNA-BR-035
- **Acceptance criteria:**
  1. Given a template, when an unauthorized role requests it, then access is denied and logged.
  2. Given a report, when it includes an employee, then the template is not included.
  3. Given a match request, when the device returns a result, then only the result and a reference are
     stored.

#### TNA-FR-032 — Retain and delete biometric data

- **Priority:** Must
- **Actors:** Data Protection Officer, HRS Administrator
- **Statement:** The module shall apply the configured retention period, delete or anonymize biometric
  data at expiry, support employee deletion requests, and retain the deletion evidence.
- **Preconditions:** An enrollment or punch exists.
- **Trigger:** Retention expiry, exit, or a data-subject request.
- **Outcome:** A deletion or anonymization record.
- **Rules:** TNA-BR-036
- **Acceptance criteria:**
  1. Given an expired enrollment, when retention runs, then the template is deleted and the deletion is
     evidenced.
  2. Given an employee exit, when the exit process runs, then the template is deleted within the
     configured period.
  3. Given a legal hold, when deletion is requested, then deletion is blocked and the hold is recorded.

#### TNA-FR-033 — Audit access and changes

- **Priority:** Must
- **Actors:** Internal Auditor
- **Statement:** The module shall audit every device, enrollment, punch correction, roster change,
  timesheet approval, payroll input, and template access with the actor, timestamp, reason, and
  evidence.
- **Preconditions:** An action occurs.
- **Trigger:** Any state change.
- **Outcome:** An append-only audit record.
- **Rules:** TNA-BR-037
- **Acceptance criteria:**
  1. Given a punch correction, when audited, then the before and after values are visible.
  2. Given a template access, when audited, then the actor and purpose are recorded.
  3. Given a deleted record, when audited, then the deletion evidence remains.

#### TNA-FR-034 — Produce attendance reports

- **Priority:** Must
- **Actors:** Time and Attendance Administrator, Line Manager
- **Statement:** The module shall produce the reports in §8 with the stated grain, parameters, and
  reconciliation purpose, filtered by tenant, site, and period.
- **Preconditions:** The underlying records exist.
- **Trigger:** Management review, payroll, or audit.
- **Outcome:** A report with a version reference and reconciliation.
- **Rules:** TNA-BR-038
- **Acceptance criteria:**
  1. Given an attendance register, when generated, then the totals reconcile to the timesheets.
  2. Given a device-health report, when generated, then the offline and buffer status is current.
  3. Given a biometric audit report, when generated, then it reconciles to the access log.

### 3.8 Interfaces and Degraded Modes

#### TNA-FR-035 — Consume employee and leave data

- **Priority:** Must
- **Actors:** HRS Administrator
- **Statement:** The module shall consume the employee, org, work location, manager, employment status,
  and approved leave data needed for roster and attendance, and shall record the source and freshness.
- **Preconditions:** HRS is available or a manual import is used.
- **Trigger:** Daily sync, hire, transfer, or leave approval.
- **Outcome:** A local employee and leave view.
- **Rules:** TNA-BR-039
- **Acceptance criteria:**
  1. Given a new hire, when synced, then the employee is available for roster assignment.
  2. Given an approved leave, when synced, then the expected time is reduced.
  3. Given a stale employee record, when attendance is calculated, then the stale flag is shown.

#### TNA-FR-036 — Hand off payroll time input

- **Priority:** Must
- **Actors:** Payroll Manager
- **Statement:** The module shall hand off the approved payroll time input to PYR with the business key,
  control total, and evidence, and shall record the acceptance or rejection.
- **Preconditions:** The input is prepared.
- **Trigger:** Payroll cycle.
- **Outcome:** An accepted input and a reconciliation reference.
- **Rules:** TNA-BR-040
- **Acceptance criteria:**
  1. Given an input of 10,000 minutes, when handed off, then PYR accepts or rejects with a reason.
  2. Given a rejection, when recorded, then the input is corrected and re-sent.
  3. Given a re-send, when accepted, then the prior input is superseded.

#### TNA-FR-037 — Operate without HRS, PYR, or a device

- **Priority:** Must
- **Actors:** Time and Attendance Administrator
- **Statement:** The module shall operate in a standalone mode with a manual employee import, a manual
  punch register, a manual approval, and an export file, with every manual step visible and audited.
- **Preconditions:** The optional peers are absent.
- **Trigger:** Standalone deployment or peer outage.
- **Outcome:** Attendance and payroll input with a degraded-mode marker.
- **Rules:** TNA-BR-041
- **Acceptance criteria:**
  1. Given no HRS, when an employee file is imported, then rosters and attendance run and the degraded
     mode is shown.
  2. Given no device, when punches are imported manually, then attendance is calculated and the source
     is recorded.
  3. Given no PYR, when a payroll input is exported, then the file and evidence are retained.


---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| TNA-BR-001 | A device is uniquely identified by serial number within the tenant and has a site, zone, modality, and time zone. | Devices | Save | TNA-E-001 |
| TNA-BR-002 | A retired device accepts no new punches. | Devices | Capture | TNA-E-002 |
| TNA-BR-003 | An active biometric enrollment has a consent reference and a template version. | Enrollment | Activation | TNA-E-003 |
| TNA-BR-004 | One active enrollment exists per employee, device, and modality. | Enrollment | Save | TNA-E-004 |
| TNA-BR-005 | Consent withdrawal, exit, or retention expiry revokes or deletes the template. | Privacy | Lifecycle | TNA-E-023 |
| TNA-BR-006 | A template is never stored as a raw image in the core attendance record. | Privacy | Storage | TNA-E-023 |
| TNA-BR-007 | A device's site, zone, and direction assignment is effective-dated and enforced at capture. | Devices | Capture | TNA-E-005 |
| TNA-BR-008 | Device heartbeat, clock skew, and buffer depth are monitored and alerted. | Devices | Monitoring | TNA-E-006 |
| TNA-BR-009 | A check-in is accepted only for an active employee, active enrollment, and valid device. | Capture | Capture | TNA-E-007 |
| TNA-BR-010 | A check-out pairs with the employee's open check-in for the work date and shift. | Capture | Capture | TNA-E-008 |
| TNA-BR-011 | A check-out without an open check-in opens an exception. | Capture | Capture | TNA-E-008 |
| TNA-BR-012 | Break and transfer events are captured with direction and cost object, and unpaid breaks are deducted. | Capture | Calculation | TNA-E-012 |
| TNA-BR-013 | A duplicate or conflicting punch is excluded until resolved. | Capture | Validation | TNA-E-025, TNA-E-026 |
| TNA-BR-014 | Offline punches are imported once, in sequence, with gaps and duplicates reconciled. | Capture | Sync | TNA-E-009 |
| TNA-BR-015 | A manual punch has a reason, evidence, and approval. | Capture | Approval | TNA-E-010 |
| TNA-BR-016 | A shift has valid start, end, break, grace, and night-shift attributes. | Shifts | Save | TNA-E-011 |
| TNA-BR-017 | One active roster assignment exists per employee and work date. | Rosters | Save | TNA-E-013 |
| TNA-BR-018 | Calendars and holidays drive expected time and premium classification. | Rosters | Calculation | TNA-E-015 |
| TNA-BR-019 | A shift swap is approved and preserves the prior assignment. | Rosters | Approval | TNA-E-014 |
| TNA-BR-020 | Worked time is the paired interval minus unpaid breaks, subject to rounding. | Attendance | Calculation | TNA-E-015 |
| TNA-BR-021 | Lateness and early leave apply the configured grace and rounding. | Attendance | Calculation | TNA-E-015 |
| TNA-BR-022 | Approved leave reduces expected time and prevents a false absence. | Attendance | Calculation | TNA-E-027 |
| TNA-BR-023 | Overtime is calculated only under an active rule and the configured threshold. | Overtime | Calculation | TNA-E-015 |
| TNA-BR-024 | Unapproved overtime is held and exceptioned. | Overtime | Approval | TNA-E-019 |
| TNA-BR-025 | Night, holiday, and rest-day minutes are classified into premium categories. | Attendance | Calculation | TNA-E-015 |
| TNA-BR-026 | Payable hours are categorized and reconcile to the attendance days. | Payroll input | Calculation | TNA-E-016 |
| TNA-BR-027 | A missing punch opens an exception and holds the day from payroll. | Exceptions | Detection | TNA-E-019 |
| TNA-BR-028 | A correction is linked, approved, and evidenced; a locked day requires an adjustment. | Exceptions | Approval | TNA-E-017 |
| TNA-BR-029 | The requester cannot approve their own correction above the threshold. | Segregation | Approval | TNA-E-018 |
| TNA-BR-030 | Open exceptions are aged, escalated, and reported before the payroll cut-off. | Exceptions | Monitoring | TNA-E-019 |
| TNA-BR-031 | A timesheet total equals the sum of its attendance days. | Timesheet | Calculation | TNA-E-028 |
| TNA-BR-032 | A timesheet is confirmed by the employee, approved by the manager, and locked at cut-off. | Timesheet | Approval | TNA-E-019 |
| TNA-BR-033 | A payroll time input uses configured payroll codes and reconciles to the timesheet. | Payroll input | Handoff | TNA-E-020 |
| TNA-BR-034 | The payroll time input is reconciled to the payroll result; a variance is investigated. | Payroll input | Reconciliation | TNA-E-022 |
| TNA-BR-035 | Biometric templates and access are protected, masked, and logged. | Privacy | Access | TNA-E-023 |
| TNA-BR-036 | Biometric data is retained, deleted, or anonymized under the configured policy and legal hold. | Privacy | Retention | TNA-E-024 |
| TNA-BR-037 | Every device, enrollment, correction, approval, and access change is audited. | Audit | All | TNA-E-030 |
| TNA-BR-038 | Every report reconciles to its source and shows the period and rule pack. | Reporting | Report | TNA-E-028 |
| TNA-BR-039 | HRS employee and leave data is consumed with a freshness indicator. | Interface | Sync | TNA-E-030 |
| TNA-BR-040 | The payroll handoff has a business key, control total, and reconciliation. | Interface | Handoff | TNA-E-021 |
| TNA-BR-041 | A degraded mode is visible on every result and evidence record. | Degraded mode | All | TNA-E-030 |

### 4.2 Calculation Rules

#### TNA-CALC-001 — Worked minutes

**Formula:**

```text
worked_minutes = max(0, (check_out − check_in) minutes − unpaid_break_minutes)
```

**Rounding:** Per the configured rounding rule (none, nearest 5/10/15 minutes, or up/down).

**Example:** Check-in 08:00, check-out 17:00, unpaid break 60 → 480 minutes.

**Edge cases:** An overnight shift adds 24 hours to the end. A break without an end uses the scheduled
break. A missing punch is an exception, not a zero.

#### TNA-CALC-002 — Lateness and early leave

**Formula:**

```text
late_minutes = max(0, check_in − shift_start − grace_in)
early_leave_minutes = max(0, shift_end − check_out − grace_out)
```

**Rounding:** Per the rounding rule.

**Example:** Shift 08:00, grace 10, check-in 08:15 → late 5 minutes.

**Edge cases:** An approved late arrival is excused. An overnight shift uses the next-day end time.

#### TNA-CALC-003 — Absence

**Formula:**

```text
absence_minutes = max(0, expected_minutes − worked_minutes − paid_leave_minutes
                        − unpaid_leave_minutes − excused_minutes)
```

**Rounding:** Per the rounding rule.

**Example:** Expected 480, worked 240, no leave → absence 240.

**Edge cases:** A full-day approved paid leave sets expected time to zero. A holiday with no work is not
an absence.

#### TNA-CALC-004 — Overtime

**Formula:**

```text
daily_overtime = max(0, worked_minutes − daily_threshold)
weekly_overtime = max(0, week_worked_minutes − weekly_threshold)
overtime_minutes = max(daily_overtime, weekly_overtime) per the configured rule
```

**Rounding:** Per the rounding rule.

**Example:** Daily threshold 480; worked 540 → 60 overtime minutes.

**Edge cases:** Unapproved overtime is held. A rest-day or holiday rule may apply before the daily
threshold.

#### TNA-CALC-005 — Premium split

**Formula:**

```text
night_minutes = overlap(worked_interval, night_window)
holiday_minutes = overlap(worked_interval, holiday_window)
rest_day_minutes = worked_minutes when the roster date is a rest day
regular_minutes = worked_minutes − night − holiday − rest_day
```

**Rounding:** Per the rounding rule.

**Example:** 22:00–06:00 shift with a 22:00–06:00 night window → 480 night minutes.

**Edge cases:** Overlapping categories use the configured priority (holiday over night, rest day over
night) and are not double-counted.

#### TNA-CALC-006 — Rounding

**Formula:**

```text
rounded = floor((minutes + increment/2) / increment) * increment   // nearest
rounded = ceil(minutes / increment) * increment                    // up
rounded = floor(minutes / increment) * increment                   // down
```

**Rounding:** The configured increment and direction; the rounding point is the punch or the day total,
not both.

**Example:** 8:07 with a 15-minute nearest rule → 8:00; 8:08 → 8:15.

**Edge cases:** Rounding is applied once per day, not per punch and again per day. A statutory rule
overrides the configured rounding.

#### TNA-CALC-007 — Payroll input total

**Formula:**

```text
input_minutes = regular + overtime + premium + absence + paid_leave
```

**Rounding:** Whole minutes.

**Example:** 9,600 + 300 + 120 + 0 + 480 = 10,500.

**Edge cases:** A missing category is rejected. A negative line is rejected.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| TNA-VR-001 | Device serial number is unique and the site/zone exists. | TNA-E-001 |
| TNA-VR-002 | Enrollment has consent and a template reference. | TNA-E-003 |
| TNA-VR-003 | Punch has employee, time, direction, source, and match result. | TNA-E-007 |
| TNA-VR-004 | Punch time is within the clock-skew tolerance. | TNA-E-006 |
| TNA-VR-005 | Roster is unique per employee and work date. | TNA-E-013 |
| TNA-VR-006 | Shift break is shorter than the shift. | TNA-E-011 |
| TNA-VR-007 | Correction has a reason and an approver. | TNA-E-017 |
| TNA-VR-008 | Timesheet total equals the sum of days. | TNA-E-028 |
| TNA-VR-009 | Payroll input has a code for every category. | TNA-E-020 |
| TNA-VR-010 | Biometric access is role-authorized. | TNA-E-023 |
| TNA-VR-011 | Deletion respects retention and legal hold. | TNA-E-024 |
| TNA-VR-012 | Evidence hash is 64 hexadecimal characters. | TNA-E-030 |

### 4.4 Error Catalog

| ID | Meaning | Trigger | Recovery |
|---|---|---|---|
| TNA-E-001 | Duplicate or incomplete device. | Serial exists or site/zone missing. | Correct the device record. |
| TNA-E-002 | Retired device used. | A punch arrives from a retired device. | Route the punch to an active device. |
| TNA-E-003 | Enrollment without consent or template. | Missing consent or template reference. | Record consent and re-enroll. |
| TNA-E-004 | Duplicate active enrollment. | A second active enrollment for the same employee/device/modality. | Suspend or revoke the prior enrollment. |
| TNA-E-005 | Direction or site conflict. | A punch contradicts the device direction or assignment. | Correct the device or the punch. |
| TNA-E-006 | Clock skew above tolerance. | Device time differs from the reference. | Synchronize the clock and flag the punches. |
| TNA-E-007 | Invalid punch. | Missing employee, inactive enrollment, or invalid device. | Correct the source or enroll the employee. |
| TNA-E-008 | Check-out without check-in. | No open check-in. | Open an exception and correct. |
| TNA-E-009 | Offline sequence gap. | Missing device sequence numbers. | Re-sync or recover the device log. |
| TNA-E-010 | Manual punch without approval. | Missing reason, evidence, or approver. | Complete the manual punch. |
| TNA-E-011 | Invalid shift. | Break longer than shift or invalid times. | Correct the shift. |
| TNA-E-012 | Retired shift assigned. | A new roster uses a retired shift. | Use an active shift. |
| TNA-E-013 | Duplicate roster. | Two active assignments for the same employee and date. | Correct the roster. |
| TNA-E-014 | Unapproved shift swap. | Swap without approval. | Approve or cancel the swap. |
| TNA-E-015 | Missing or invalid attendance rule. | No active rule pack or invalid parameter. | Activate a valid rule pack. |
| TNA-E-016 | Uncategorized payable minutes. | A minute has no payroll category. | Map the category. |
| TNA-E-017 | Correction without reason or evidence. | Missing reason or evidence. | Complete the correction. |
| TNA-E-018 | Segregation-of-duties violation. | Requester approves their own correction. | Assign another approver. |
| TNA-E-019 | Open exception at cut-off. | Unresolved exception at payroll cut-off. | Resolve or hold the employee. |
| TNA-E-020 | Missing payroll code. | A category has no payroll code. | Configure the code. |
| TNA-E-021 | Payroll handoff mismatch. | Input total differs from the timesheet. | Correct and re-send. |
| TNA-E-022 | Payroll reconciliation variance. | Payroll result differs from the input. | Investigate and correct. |
| TNA-E-023 | Biometric access denied or template exposed. | Unauthorized access or template in output. | Block, log, and remediate. |
| TNA-E-024 | Deletion blocked by retention or hold. | Deletion before expiry or during a hold. | Respect the retention/hold. |
| TNA-E-025 | Duplicate punch. | Same employee/device/direction within the window. | Exclude the duplicate. |
| TNA-E-026 | Overlapping interval. | Two check-ins without a check-out. | Resolve the conflict. |
| TNA-E-027 | Leave conflict. | Punch overlaps approved leave. | Resolve with HRS and the employee. |
| TNA-E-028 | Timesheet or report total mismatch. | Total differs from the source days. | Correct the source or the total. |
| TNA-E-029 | Device buffer overflow. | Buffer exceeds capacity. | Recover the log and re-sync. |
| TNA-E-030 | Evidence missing or corrupt. | A punch, correction, or approval lacks evidence. | Restore the evidence. |


---

## 5. Algorithms

### 5.1 TNA-ALG-001 — Validate and accept a punch

**Inputs:** Device, employee match, timestamp, direction, source, enrollment, rule pack.

**Outputs:** Accepted, duplicate, or conflict punch, and an exception where needed.

**Preconditions:** The device and employee are active; the enrollment is active.

**Postconditions:** The punch is immutable once accepted; a duplicate/conflict is excluded.

```text
STEPS:
  1. LET device := ACTIVE device FOR punch.device
     IF device = null THEN RAISE TNA-E-002
  2. LET enrollment := ACTIVE enrollment FOR employee, device, punch.modality
     IF enrollment = null OR enrollment.consent_ref = null THEN RAISE TNA-E-003
  3. IF abs(punch.punch_at − device.reference_time) > tolerance THEN RAISE TNA-E-006
  4. LET duplicate := FIND punch WHERE employee = punch.employee
       AND device = device AND direction = punch.direction
       AND abs(punch_at − punch.punch_at) <= duplicate_window
     IF duplicate EXISTS THEN RETURN DUPLICATE
  5. LET open := FIND accepted punch WHERE employee = punch.employee
       AND direction IN (IN, BREAK_START, OT_START) AND paired = false
  6. IF punch.direction = OUT AND open = null THEN
       CREATE exception(MISSING_CHECK_IN, employee, work_date)
       RETURN CONFLICT
  7. IF punch.direction = IN AND open.direction = IN THEN
       CREATE exception(OVERLAPPING_INTERVAL, employee, work_date)
       RETURN CONFLICT
  8. SET punch.status := ACCEPTED
  9. RETURN ACCEPTED
```

**Errors:** TNA-E-002, TNA-E-003, TNA-E-005, TNA-E-006, TNA-E-025, TNA-E-026.

**Example:** A valid fingerprint check-in at 08:00 is accepted; a second check-in at 08:05 is a
duplicate within the 2-minute window.

### 5.2 TNA-ALG-002 — Sync an offline batch

**Inputs:** Device, buffered punches, last sequence, device log.

**Outputs:** Imported punches, gap report, reconciliation.

**Preconditions:** The device was offline and has a buffer.

**Postconditions:** Each punch is imported once; a gap is reported.

```text
STEPS:
  1. LET batch := ordered punches FROM device.buffer
  2. FOR EACH punch IN batch:
       IF punch.sequence <= last_sequence THEN CONTINUE
       IF punch.sequence > last_sequence + 1 THEN
         ADD gap(last_sequence + 1, punch.sequence − 1)
       SET punch.offline_captured := true
       ACCEPT punch USING TNA-ALG-001
       SET last_sequence := punch.sequence
  3. IF gaps NOT EMPTY THEN CREATE exception(DEVICE_SEQUENCE_GAP, device, gaps)
  4. RETURN {imported, gaps, last_sequence}
```

**Errors:** TNA-E-009, TNA-E-029.

**Example:** 100 buffered punches with a gap at sequence 57–58 produce two gaps and 98 imported punches.

### 5.3 TNA-ALG-003 — Calculate an attendance day

**Inputs:** Employee, work date, roster, punches, leave, rule pack.

**Outputs:** Worked, late, early, absence, overtime, premium, and paid leave minutes.

**Preconditions:** The roster and punches are available.

**Postconditions:** The day cites the rule pack and any exception.

```text
STEPS:
  1. LET roster := ACTIVE roster FOR employee, work_date
  2. LET pack := ACTIVE pack FOR ATTENDANCE ON work_date
  3. LET expected := IF roster.rest_day OR holiday THEN 0 ELSE roster.shift.minutes
  4. LET punches := ACCEPTED punches FOR employee, work_date
  5. LET intervals := pair(punches)
  6. LET worked := SUM(interval.minutes) − unpaid_breaks
  7. LET late := CALC-002(check_in, shift_start, grace_in)
  8. LET early := CALC-002(check_out, shift_end, grace_out)
  9. LET leave := approved_leave(employee, work_date)
 10. LET absence := CALC-003(expected, worked, leave)
 11. LET overtime := CALC-004(worked, pack)
 12. LET premium := CALC-005(intervals, pack)
 13. IF missing_punch THEN CREATE exception(MISSING_PUNCH)
 14. RETURN {expected, worked, late, early, absence, overtime, premium, leave, pack}
```

**Errors:** TNA-E-008, TNA-E-015, TNA-E-019, TNA-E-027.

**Example:** 08:00–17:00, 60-minute break, no leave → 480 worked; late 0; absence 0.

### 5.4 TNA-ALG-004 — Calculate overtime and premium

**Inputs:** Worked intervals, shift, calendar, rule pack, approvals.

**Outputs:** Overtime and premium minutes by category.

**Preconditions:** The worked time is calculated.

**Postconditions:** Unapproved overtime is held; premium categories are not double-counted.

```text
STEPS:
  1. LET daily := MAX(0, worked − pack.daily_threshold)
  2. LET weekly := MAX(0, week_worked − pack.weekly_threshold)
  3. LET overtime := MAX(daily, weekly) per pack.rule
  4. IF overtime > 0 AND NOT approved_overtime(employee, date) THEN
       CREATE exception(UNAUTHORIZED_OVERTIME); SET overtime := 0
  5. LET night := overlap(intervals, pack.night_window)
  6. LET holiday := IF holiday THEN worked ELSE 0
  7. LET rest := IF rest_day THEN worked ELSE 0
  8. LET regular := worked − night − holiday − rest − overtime
  9. RETURN {overtime, night, holiday, rest, regular}
```

**Errors:** TNA-E-019, TNA-E-015.

**Example:** 540 worked against a 480 threshold → 60 overtime; a 22:00–06:00 shift → 480 night.

### 5.5 TNA-ALG-005 — Build a timesheet

**Inputs:** Employee, period, attendance days, exceptions, adjustments.

**Outputs:** Timesheet with totals and status.

**Preconditions:** The period days are calculated.

**Postconditions:** The total equals the sum of days; open exceptions block submission.

```text
STEPS:
  1. LET days := attendance days FOR employee, period
  2. IF any day.status = EXCEPTION THEN RAISE TNA-E-019
  3. LET regular := SUM(day.regular)
  4. LET overtime := SUM(day.overtime)
  5. LET premium := SUM(day.premium)
  6. LET absence := SUM(day.absence)
  7. LET leave := SUM(day.paid_leave)
  8. LET total := regular + overtime + premium + absence + leave
  9. RETURN timesheet(total, status: DRAFT)
```

**Errors:** TNA-E-019, TNA-E-028.

**Example:** 9,600 + 300 + 120 + 0 + 480 = 10,500 minutes.

### 5.6 TNA-ALG-006 — Reconcile payroll input

**Inputs:** Approved timesheet, payroll time input, payroll result.

**Outputs:** Reconciliation result and variance cases.

**Preconditions:** The payroll result exists.

**Postconditions:** The input and payroll agree or a case is open.

```text
STEPS:
  1. LET input := SUM(time_input.lines.minutes)
  2. LET payroll := SUM(payroll.result.minutes)
  3. IF input = payroll THEN RETURN RECONCILED
  4. LET variance := payroll − input
  5. CREATE case(VARIANCE, employee, variance)
  6. RETURN {status: OPEN, variance}
```

**Errors:** TNA-E-021, TNA-E-022.

**Example:** Input 10,000; payroll 10,060 → variance +60 minutes.

### 5.7 TNA-ALG-007 — Detect exceptions

**Inputs:** Attendance day, punches, roster, leave, rule pack.

**Outputs:** Exception list with type, severity, and owner.

**Preconditions:** The day is calculated.

**Postconditions:** Every exception has an owner and a status.

```text
STEPS:
  1. IF check_in = null OR check_out = null THEN ADD MISSING_PUNCH
  2. IF duplicate_punch THEN ADD DUPLICATE_PUNCH
  3. IF clock_skew > tolerance THEN ADD CLOCK_SKEW
  4. IF device = null OR device.status = OFFLINE THEN ADD DEVICE_OFFLINE
  5. IF biometric_match = REJECTED OR AMBIGUOUS THEN ADD BIOMETRIC_MISMATCH
  6. IF overtime > 0 AND NOT approved THEN ADD UNAUTHORIZED_OVERTIME
  7. IF leave_conflict THEN ADD LEAVE_CONFLICT
  8. RETURN exceptions
```

**Errors:** TNA-E-019, TNA-E-027.

**Example:** A check-in with no check-out creates a `MISSING_PUNCH` exception owned by the line manager.

---

## 6. End-to-End Processes

### 6.1 TNA-PROC-001 — Daily attendance cycle

**Purpose:** Capture punches, calculate attendance, and surface exceptions.

**Actors:** Employee, Time and Attendance Administrator, Line Manager.

**Trigger:** Workday and scheduled calculation.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Employee | Check in/out biometrically. | TNA-FR-006, TNA-FR-007 | Punches |
| 2 | System | Validate, deduplicate, and pair punches. | TNA-ALG-001 | Accepted intervals |
| 3 | System | Apply roster, leave, and rules. | TNA-ALG-003 | Attendance day |
| 4 | System | Calculate overtime and premiums. | TNA-ALG-004 | Minutes by category |
| 5 | Time and Attendance Administrator | Review exceptions. | TNA-FR-023 | Exception list |
| 6 | Line Manager | Resolve or approve corrections. | TNA-FR-024, TNA-FR-025 | Approved day |

**Outputs:** Attendance days, exceptions, approved corrections.

**Exceptions:** A device outage triggers offline sync and a device exception.

### 6.2 TNA-PROC-002 — Device onboarding

**Purpose:** Register, configure, test, and activate a biometric device.

**Actors:** Device Technician, Time and Attendance Administrator, Data Protection Officer.

**Trigger:** New site or device replacement.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Device Technician | Install and connect the device. | TNA-FR-001 | Registered device |
| 2 | Time and Attendance Administrator | Assign site, zone, direction, and time zone. | TNA-FR-004 | Configured device |
| 3 | Data Protection Officer | Approve the biometric notice and device location. | TNA-BR-035 | Approval |
| 4 | Device Technician | Test enrollment, punch, and sync. | TNA-FR-002, TNA-FR-010 | Test evidence |
| 5 | Time and Attendance Administrator | Activate the device. | TNA-FR-001 | Active device |

**Outputs:** Active device, test evidence, notice approval.

**Exceptions:** A failed test keeps the device in `MAINTENANCE` and blocks production use.

### 6.3 TNA-PROC-003 — Employee enrollment

**Purpose:** Enroll, verify, and activate an employee's biometric template.

**Actors:** HRS Administrator, Time and Attendance Administrator, Employee.

**Trigger:** Hire or device change.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | HRS Administrator | Confirm employee identity and consent. | TNA-FR-003 | Consent |
| 2 | Time and Attendance Administrator | Capture the template and quality. | TNA-FR-002 | Enrollment |
| 3 | Employee | Verify a test punch. | TNA-FR-006 | Test evidence |
| 4 | Time and Attendance Administrator | Activate the enrollment. | TNA-FR-002 | Active enrollment |

**Outputs:** Active enrollment, consent, test evidence.

**Exceptions:** A poor-quality template is rejected and re-captured; a consent refusal uses the approved
alternative method.

### 6.4 TNA-PROC-004 — Exception resolution

**Purpose:** Resolve missing punches, conflicts, and unauthorized overtime before payroll.

**Actors:** Line Manager, Time and Attendance Administrator, HRS Administrator.

**Trigger:** Exception or payroll cut-off.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | System | Detect and assign the exception. | TNA-ALG-007 | Exception |
| 2 | Line Manager | Review evidence and propose a correction. | TNA-FR-024 | Correction |
| 3 | HRS Administrator | Approve where required. | TNA-FR-025 | Approval |
| 4 | System | Recalculate the day. | TNA-ALG-003 | Approved day |
| 5 | Time and Attendance Administrator | Close the exception. | TNA-FR-026 | Closure evidence |

**Outputs:** Resolved exception, corrected day, audit evidence.

**Exceptions:** An unresolved exception at cut-off holds the employee's payroll input and is reported.

### 6.5 TNA-PROC-005 — Payroll cycle

**Purpose:** Build, approve, hand off, and reconcile the period time input.

**Actors:** Time and Attendance Administrator, Employee, Line Manager, Payroll Manager.

**Trigger:** Payroll period close.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | System | Build the timesheet. | TNA-FR-027 | Draft timesheet |
| 2 | Employee | Confirm the timesheet. | TNA-FR-028 | Confirmation |
| 3 | Line Manager | Approve the timesheet. | TNA-FR-028 | Approved timesheet |
| 4 | Time and Attendance Administrator | Produce the payroll input. | TNA-FR-029 | Time input |
| 5 | Payroll Manager | Accept and process. | TNA-FR-036 | Payroll result |
| 6 | Payroll Manager | Reconcile the input to payroll. | TNA-FR-030 | Reconciliation |

**Outputs:** Approved timesheet, payroll input, reconciliation.

**Exceptions:** A rejected input is corrected and re-sent; a variance is investigated before close.

### 6.6 TNA-PROC-006 — Roster planning

**Purpose:** Plan shifts, rest days, holidays, and swaps for a period.

**Actors:** Time and Attendance Administrator, Line Manager.

**Trigger:** Weekly or monthly planning.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Time and Attendance Administrator | Select shifts and calendars. | TNA-FR-012, TNA-FR-014 | Shift plan |
| 2 | Line Manager | Assign employees and rest days. | TNA-FR-013 | Roster |
| 3 | Line Manager | Approve swaps. | TNA-FR-015 | Swapped roster |
| 4 | Time and Attendance Administrator | Publish the roster. | TNA-FR-013 | Confirmed roster |

**Outputs:** Confirmed roster and swap evidence.

**Exceptions:** A duplicate assignment or a retired shift blocks publication.

### 6.7 TNA-PROC-007 — Biometric retention and deletion

**Purpose:** Retain, delete, or anonymize biometric data lawfully.

**Actors:** Data Protection Officer, HRS Administrator, Internal Auditor.

**Trigger:** Retention expiry, employee exit, or a data-subject request.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | System | Identify expired or exited enrollments. | TNA-FR-032 | Deletion list |
| 2 | Data Protection Officer | Confirm no legal hold. | TNA-BR-036 | Approval |
| 3 | HRS Administrator | Execute deletion. | TNA-FR-032 | Deletion record |
| 4 | Internal Auditor | Verify the deletion and audit log. | TNA-FR-033 | Audit evidence |

**Outputs:** Deletion record, audit evidence.

**Exceptions:** A legal hold blocks deletion and is recorded.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: HRS, represented by the local view in §2.2 and the contracts in §7.2.
Optional peers: PYR, GED, JUR, and CSB. Their contracts are in §7.2 and §7.3; their degraded modes are in
§7.7. Every external entity used normatively has a local view in §2.2. Every event, status, error, and
convention used normatively is defined in this file.

TNA owns devices, enrollments, punches, shifts, rosters, attendance days, exceptions, timesheets,
payroll time inputs, and rule packs. It does not own the employee master, leave balances, pay elements,
payroll results, access-control decisions, or journals.

| Data | Owner | TNA access | TNA write behavior |
|---|---|---|---|
| Devices, enrollments, punches, shifts, rosters, attendance, exceptions, timesheets, inputs, rule packs | TNA | Read and write | TNA is the sole writer. |
| Employee, org, manager, employment status | HRS | Read-only view | Never written by TNA. |
| Leave request and balance | HRS | Read-only view | Never written by TNA. |
| Payroll period, codes, results | PYR | Read-only view and input | Never written by PYR. |
| Documents and work eligibility | GED | Read-only view | Never written by TNA. |
| Jurisdiction and labor rules | JUR | Read-only view | Never written by TNA. |
| Journals, payroll expense, liabilities | GNL | None | TNA posts nothing; PYR posts. |

### 7.2 Required Inbound Interfaces

#### EXT-TNA-HRS-01 — Consume employee and leave data (v1.0.0)

- **Direction:** Inbound request/response (HRS → TNA).
- **Dependency:** Required.
- **Owner:** Human Resources.
- **Consumer:** TNA.
- **Purpose:** Supply the employee, org, work location, manager, employment status, and approved leave
  needed for roster and attendance.
- **Trigger:** Daily sync, hire, transfer, or leave approval.
- **Request:** `{"tenant_id": "uuid", "as_of": "2026-12-01", "employee_ids": [], "include_leave": true}`
- **Response:** `{"employees": [{"employee_id": "uuid", "status": "ACTIVE", "location": "uuid", "manager": "uuid"}], "leave": [], "hash": "hex64"}`
- **Success result:** The employee and leave view is current and hashed.
- **Business errors:** TNA-E-030 stale/missing data.
- **Idempotency:** The key is tenant and as-of; a replay returns the same view and hash.
- **Timing:** Daily and before attendance calculation.
- **Standalone stub:** A manual employee and leave import with the same fields.
- **Data ownership:** HRS owns the data; TNA stores the local view and hash.
- **Conformance scenario:** A new hire and an approved leave are accepted; a stale view is flagged.

#### EXT-TNA-DEVICE-01 — Receive device punches and sync (v1.0.0)

- **Direction:** Inbound request (biometric device/vendor → TNA).
- **Dependency:** Required for biometric capture.
- **Owner:** Device vendor.
- **Consumer:** TNA.
- **Purpose:** Deliver punch events, match results, device sequence, and offline batches.
- **Trigger:** Real-time punch or scheduled sync.
- **Request:** `{"device_serial": "string", "sequence": 0, "punches": [{"employee_ref": "string", "punch_at": "datetime", "direction": "IN", "match_result": "MATCHED"}]}`
- **Response:** `{"status": "Accepted", "accepted": 0, "duplicates": 0, "exceptions": 0}`
- **Success result:** The punches are accepted or flagged, and the device sequence is advanced.
- **Business errors:** TNA-E-006, TNA-E-009, TNA-E-025.
- **Idempotency:** The key is device serial and sequence; a replay returns the same result.
- **Timing:** Real-time or on reconnection.
- **Standalone stub:** A device-file import with the same fields.
- **Data ownership:** The device owns the raw capture; TNA stores the business event and hash.
- **Conformance scenario:** A 100-punch batch imports once; a replay is idempotent.

### 7.3 Provided Outbound Interfaces

#### EXT-TNA-PYR-01 — Hand off payroll time input (v1.0.0)

- **Direction:** Outbound request/response (TNA → PYR).
- **Dependency:** Optional; a file export is the fallback.
- **Owner:** TNA.
- **Consumer:** Payroll.
- **Purpose:** Supply approved regular, overtime, premium, absence, and paid-leave minutes with payroll
  codes and cost objects.
- **Trigger:** Payroll cycle.
- **Request:**

```json
{
  "time_input_id": "uuid",
  "employee_id": "uuid",
  "period_start": "2026-11-01",
  "period_end": "2026-11-30",
  "lines": [
    {"code": "REG", "minutes": 9600, "rate_category": "NORMAL", "cost_center": "CC-01"},
    {"code": "OT", "minutes": 300, "rate_category": "OT_125", "cost_center": "CC-01"}
  ],
  "control_total": 10500,
  "hash": "hex64"
}
```

- **Response:** `{"status": "Accepted", "payroll_input_id": "uuid"}`
- **Success result:** PYR accepts the input and reconciles it to the payroll result.
- **Business errors:** TNA-E-020, TNA-E-021, TNA-E-022.
- **Idempotency:** The key is `time_input_id` and version; a replay returns the same acceptance.
- **Timing:** Before the payroll cut-off.
- **Standalone stub:** A payroll input file with the same fields.
- **Data ownership:** TNA owns the input; PYR owns the payroll result.
- **Conformance scenario:** A 10,500-minute input is accepted; a 10,560-minute payroll creates a
  variance case.

#### EXT-TNA-GED-01 — Read work-eligibility status (v1.0.0)

- **Direction:** Inbound response (GED → TNA).
- **Dependency:** Optional; a manual check is the fallback.
- **Owner:** GCC Employee Documents.
- **Consumer:** TNA.
- **Purpose:** Confirm the employee's work-eligibility status before rostering or payroll handoff.
- **Trigger:** Roster planning or payroll cut-off.
- **Request:** `{"employee_id": "uuid", "as_of": "date"}`
- **Response:** `{"eligible": true, "documents": [], "expiry": "date"}`
- **Success result:** The eligibility status is current.
- **Business errors:** TNA-E-030 stale/missing data.
- **Idempotency:** The key is employee and date; a replay returns the same status.
- **Timing:** Before payroll handoff.
- **Standalone stub:** A manual eligibility register.
- **Data ownership:** GED owns the documents; TNA stores the status.
- **Conformance scenario:** An expired document flags the employee and blocks or warns per policy.

### 7.4 Published Events

| Event | Trigger | Payload | Consumers |
|---|---|---|---|
| `evt.tna.punch.accepted` | A punch is accepted. | tenant, employee, device, time, direction, match | Attendance, audit |
| `evt.tna.attendance.calculated` | An attendance day is calculated. | tenant, employee, date, worked, late, absence, overtime | PYR, HRS, audit |
| `evt.tna.exception.opened` | An exception is opened. | tenant, employee, date, type, severity, owner | Line manager, HRS |
| `evt.tna.timesheet.approved` | A timesheet is approved. | tenant, employee, period, totals | PYR, audit |
| `evt.tna.biometric.deleted` | A template is deleted. | tenant, employee, reason, date | DPO, audit |

### 7.5 Consumed Events

| Event | Source | Reaction |
|---|---|---|
| `evt.hrs.employee.changed` | HRS | Refresh the employee view and roster eligibility. |
| `evt.hrs.leave.approved` | HRS | Reduce expected time and recalculate the day. |
| `evt.pyr.payroll.committed` | PYR | Reconcile the time input to the payroll result. |
| `evt.ged.document.expired` | GED | Flag eligibility and, where configured, block the handoff. |
| `evt.jur.pack.published` | JUR | Check whether a new attendance rule pack is available. |

### 7.6 General Ledger Posting Contract

**TNA posts no journal entries.** It owns no ledger account, posting template, or accounting period.
Payroll (PYR) posts payroll expense and liabilities; TNA supplies approved hours and premium categories.
If a consumer asks TNA for a journal, the answer is always "not owned."

### 7.7 Standalone and Degraded Modes

| Missing peer | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| HRS | Manual employee and leave import. | Employee, leave, and hash. | Allowed for a single site; visibly flagged. |
| PYR | Payroll input file export. | Timesheet, input, and evidence. | Allowed; payroll is processed outside TNA. |
| GED | Manual eligibility check. | Eligibility status and evidence. | Allowed; the check is advisory unless configured to block. |
| JUR | Manual rule pack. | Pack, source, and hash. | Allowed; pack is approved manually. |
| Device | Manual punch register. | Punches and evidence. | Allowed; source is recorded as manual. |

A degraded mode is visible on every result and evidence record. TNA never presents a manual punch or a
fixture as a biometric event.

### 7.8 Contract Test Scenarios

1. **Biometric check-in:** A matched fingerprint at 08:00 is accepted with source `BIOMETRIC`.
2. **Duplicate punch:** A second check-in at 08:05 is `DUPLICATE` and excluded.
3. **Offline sync:** 100 buffered punches import once; a replay is idempotent.
4. **Attendance:** 08:00–17:00 with a 60-minute break → 480 worked minutes.
5. **Overtime:** 540 worked against a 480 threshold → 60 overtime minutes; unapproved → exception.
6. **Leave:** A full-day paid leave sets expected time to zero and paid leave to 480.
7. **Payroll input:** 10,500 minutes is accepted; a 10,560 payroll result creates a 60-minute variance.
8. **Biometric deletion:** An exited employee's template is deleted and audited.


---

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| TNA-RPT-001 | Attendance register | Employee × day | Period, site, org unit | Shift, punches, worked, late, absence, overtime, status | Reconciles attendance to the timesheet. |
| TNA-RPT-002 | Daily exception register | Exception | Date, site, type, status | Employee, type, severity, owner, age, resolution | Drives resolution before payroll. |
| TNA-RPT-003 | Overtime register | Employee × period | Period, site, approval | Overtime minutes, category, approval, cost center | Reconciles overtime to payroll. |
| TNA-RPT-004 | Lateness and absence | Employee × period | Period, site | Late, early, absence, leave, trend | Supports management action. |
| TNA-RPT-005 | Timesheet register | Timesheet | Period, site, status | Employee, regular, overtime, premium, absence, leave, status | Reconciles approved timesheets. |
| TNA-RPT-006 | Payroll input reconciliation | Employee × period | Period, payroll run | Input minutes, payroll minutes, variance, status | Proves the payroll handoff. |
| TNA-RPT-007 | Device health | Device | Site, date | Status, last seen, buffer, clock skew, firmware | Prevents lost punches. |
| TNA-RPT-008 | Biometric enrollment and audit | Employee × device | Site, date | Enrollment status, consent, template version, access | Proves lawful biometric use. |
| TNA-RPT-009 | Roster | Employee × day | Period, site | Shift, rest day, holiday, swap, status | Reconciles expected time. |
| TNA-RPT-010 | Leave and attendance reconciliation | Employee × period | Period, leave type | Approved leave, attendance leave, conflict | Proves leave and attendance agree. |
| TNA-RPT-011 | Retention and deletion audit | Enrollment | Date range, site | Enrolled, expired, deleted, hold, evidence | Proves retention compliance. |
| TNA-RPT-012 | Attendance evidence index | Evidence record | Period, site | Type, object, actor, hash, retention | Supports audit and reconstruction. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and shows the period and rule pack.
2. A report total reconciles to the underlying days or timesheets; a mismatch is an error.
3. A report never displays a biometric template or raw biometric image.
4. A historical report uses the rule pack and roster effective on the work date.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Device registration | Device Technician | Time and Attendance Administrator | Device Technician | Internal Auditor |
| Enrollment | HRS Administrator | Time and Attendance Administrator | HRS Administrator | Internal Auditor |
| Roster | Line Manager | Time and Attendance Administrator | Line Manager | Internal Auditor |
| Punch correction | Line Manager | HRS Administrator (above threshold, second approver) | Time and Attendance Administrator | Internal Auditor |
| Timesheet | Employee | Line Manager | Time and Attendance Administrator | Internal Auditor |
| Payroll input | Time and Attendance Administrator | Payroll Manager | Payroll Manager | Internal Auditor |
| Biometric deletion | HRS Administrator | Data Protection Officer | HRS Administrator | Internal Auditor |

No actor may approve their own correction, timesheet, or payroll input, or delete a template without the
Data Protection Officer approval.

### 9.2 Approval Matrix

| Item | Line manager | HRS administrator | TNA administrator | DPO | Payroll manager |
|---|---|---|---|---|---|
| Punch correction | Required | Required above threshold | Advisory | Not required | Not required |
| Overtime | Required | Advisory | Not required | Not required | Not required |
| Timesheet | Required | Advisory | Advisory | Not required | Not required |
| Roster | Required | Advisory | Required | Not required | Not required |
| Payroll input | Advisory | Not required | Required | Not required | Required |
| Biometric enrollment | Not required | Required | Required | Advisory | Not required |
| Biometric deletion | Not required | Required | Required | Required | Not required |

### 9.3 Audit Trail

Every device, enrollment, punch, correction, roster, swap, timesheet, payroll input, retention action,
and template access records the actor, role, timestamp, tenant, object, prior and new state, reason, and
evidence hash. The trail is append-only. An accepted punch or approved timesheet is immutable; a
correction creates a linked adjustment.

### 9.4 Reconciliation and Period Controls

1. **Punch:** accepted + duplicate + conflict + corrected = captured.
2. **Attendance:** expected = worked + paid leave + unpaid leave + absence + excused.
3. **Timesheet:** total = sum of attendance days.
4. **Payroll:** input minutes = payroll minutes, or a variance case is open.
5. **Biometric:** enrollments = active + suspended + expired + revoked + deleted.
6. **Period control:** a correction after payroll lock creates an adjustment and is routed to the next
   payroll or the approved off-cycle.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Device and enrollment | Life of the device/enrollment plus the configured period | Yes | Template deletion is separately audited. |
| Punch and attendance | Configured period, not less than the labor/payroll record period | Yes | Includes corrections and approvals. |
| Roster and shift | Configured period | Yes | Includes swaps. |
| Timesheet and payroll input | Configured period | Yes | Includes reconciliation. |
| Biometric consent and access | Configured period | Yes | Retained after template deletion as evidence. |
| Deletion and retention evidence | Configured period | Yes | Proves lawful deletion. |

Biometric data is sensitive personal data. The retention period, consent, notice, access, cross-border
transfer, and deletion must be reviewed by the Data Protection Officer and local counsel.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| TNA-CFG-001 | Duplicate punch window | duration (minutes) | 2 | Tenant | Duplicate detection. |
| TNA-CFG-002 | Clock skew tolerance | duration (minutes) | 5 | Tenant | Device clock validation. |
| TNA-CFG-003 | Rounding increment | integer (minutes) | 0 | Tenant | Punch rounding. |
| TNA-CFG-004 | Rounding direction | enum(NEAREST/UP/DOWN) | NEAREST | Tenant | Rounding behavior. |
| TNA-CFG-005 | Daily overtime threshold | integer (minutes) | 480 | Country | Daily overtime. |
| TNA-CFG-006 | Weekly overtime threshold | integer (minutes) | 2400 | Country | Weekly overtime. |
| TNA-CFG-007 | Overtime approval required | bool | true | Tenant | Unapproved overtime is held. |
| TNA-CFG-008 | Grace in default | integer (minutes) | 10 | Site | Lateness grace. |
| TNA-CFG-009 | Grace out default | integer (minutes) | 10 | Site | Early-leave grace. |
| TNA-CFG-010 | Unpaid break default | integer (minutes) | 60 | Site | Break deduction. |
| TNA-CFG-011 | Night window start | time | 22:00 | Country | Night premium. |
| TNA-CFG-012 | Night window end | time | 06:00 | Country | Night premium. |
| TNA-CFG-013 | Device heartbeat interval | duration (minutes) | 5 | Tenant | Offline detection. |
| TNA-CFG-014 | Device buffer warning | integer (punches) | 500 | Tenant | Buffer alert. |
| TNA-CFG-015 | Payroll cut-off day | integer | 2 | Tenant | Timesheet lock. |
| TNA-CFG-016 | Correction approval threshold | integer (minutes) | 60 | Tenant | Second approver. |
| TNA-CFG-017 | Biometric retention period | duration (months) | 24 | Country | Template retention. |
| TNA-CFG-018 | Consent validity | duration (months) | 24 | Country | Consent renewal. |
| TNA-CFG-019 | Payroll code mapping | object | REG, OT, PREM, ABS, LEAVE | Tenant | Payroll handoff. |
| TNA-CFG-020 | Evidence retention period | duration (years) | 10 | Tenant | Minimum retention. |

Configuration changes are effective-dated, approved, and cited in every affected calculation.

---

## 11. Edge Cases and Error Handling

1. **A device is offline for a week.** Punches are buffered, synced in sequence, and flagged; a buffer
   overflow is treated as a critical incident.
2. **An employee forgets to check out.** A missing-punch exception opens; a manual correction with
   evidence closes it.
3. **An employee checks in at two devices.** The duplicate/conflict rule applies; one event is
   accepted and the other is exceptioned.
4. **A shift crosses midnight.** The interval is split into the correct work date and premium window.
5. **A public holiday is declared after the roster is published.** The calendar is updated and affected
   days are recalculated; the prior roster is retained.
6. **An employee works on a rest day without approval.** The time is recorded and an unauthorized
   overtime/rest-day exception is opened.
7. **A biometric match is rejected repeatedly.** The employee uses the approved fallback method; the
   rejection is audited.
8. **An employee refuses biometric enrollment.** The approved alternative method is used and the
   refusal is recorded.
9. **A template must be deleted during a payroll dispute.** A legal hold blocks deletion and is
   recorded.
10. **A timesheet is approved after the payroll lock.** An adjustment is created for the next payroll or
    the approved off-cycle.
11. **A leave request is approved after attendance is calculated.** The day is recalculated and a leave
    conflict is resolved.
12. **A device clock is wrong.** The punches are flagged with clock skew; the device is synchronized and
    the affected punches are reviewed.
13. **A payroll input is rejected.** The input is corrected, re-sent, and the prior version is retained.
14. **A tenant has multiple sites in different time zones.** Each device and site uses its configured
    time zone; the work date is derived per site.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. HRS is the employee and leave master; TNA consumes a local view.
2. Biometric capture is performed by a certified device or matcher; TNA stores the result and a template
   reference, not raw biometric images.
3. Local law and the Data Protection Officer govern consent, notice, retention, and cross-border
   transfer.
4. Working-time, overtime, and rest-day rules are effective-dated configuration, not legal advice.
5. Payroll codes and rate categories are configured with PYR.
6. A device may buffer punches offline; the buffer is finite and monitored.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| TNA-OQ-001 | Which biometric modalities are lawful and accepted in each jurisdiction? | Enrollment and privacy. | Confirm with local counsel and the DPO; configure the allowed modalities. |
| TNA-OQ-002 | What consent, notice, and retention rules apply to biometric data? | Lawful processing. | Confirm per country; keep the policy effective-dated. |
| TNA-OQ-003 | What are the statutory working-time, overtime, and rest-day rules? | Pay and compliance. | Confirm with labor counsel; configure by jurisdiction. |
| TNA-OQ-004 | Is punching at a shared device enough, or is location evidence required? | Fraud and privacy. | Confirm policy; avoid continuous location tracking unless justified. |
| TNA-OQ-005 | What is the maximum offline buffer period? | Data loss risk. | Set by device capacity and business continuity; alert before overflow. |
| TNA-OQ-006 | How should a biometric template be deleted on employee exit? | Privacy compliance. | Delete within the configured period; retain the deletion evidence. |
| TNA-OQ-007 | Can a mobile check-in replace a biometric device? | Cost and fraud. | Allow only with an approved method and evidence. |
| TNA-OQ-008 | How should cross-border biometric data transfer be handled? | Privacy. | Confirm with the DPO; use local storage or an approved transfer mechanism. |
| TNA-OQ-009 | What is the fallback when a biometric device fails? | Continuity. | Use a manual or PIN method with approval and evidence. |
| TNA-OQ-010 | How should rest-day and holiday premiums interact? | Payroll. | Confirm with labor counsel; configure a priority to avoid double counting. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Personal data protection in the UAE | UAE Government | https://u.ae/en/about-the-uae/digital-uae/data/data-protection-laws | Consent, notice, and data-subject rights | 2026-12-08 |
| S2 | Personal Data Protection Law | Saudi Data and AI Authority | https://sdaia.gov.sa/en/Pages/PersonalDataProtection.aspx | Saudi PDPL concepts | 2026-12-08 |
| S3 | Personal Data Privacy Protection Law | Qatar Government | https://www.dpp.gov.qa/ | Qatar PDPPL concepts | 2026-12-08 |
| S4 | Working time | International Labour Organization | https://www.ilo.org/topics/working-time | Working-time and rest-period concepts | 2026-12-08 |
| S5 | ISO 8601 date and time format | International Organization for Standardization | https://www.iso.org/iso-8601-date-and-time-format.html | Date, time, and duration conventions | 2026-12-08 |
| S6 | Biometric standards | National Institute of Standards and Technology | https://www.nist.gov/programs-projects/biometric | Template and match concepts | 2026-12-08 |
| S7 | UAE labour law and working hours | UAE Ministry of Human Resources and Emiratisation | https://www.mohre.gov.ae/ | Working-time context | 2026-12-08 |
| S8 | Saudi labor law | Ministry of Human Resources and Social Development | https://www.hrsd.gov.sa/en | Working-time and leave context | 2026-12-08 |

### 13.2 Derivation Notes

1. **Biometric capture is a business event, not a device SDK.** TNA defines the template lifecycle,
   match result, punch, and evidence; the device performs the match.
2. **Time calculation is rule-driven.** Shifts, rosters, calendars, grace, rounding, overtime, and
   premiums are effective-dated configuration.
3. **Privacy is a first-class control.** Templates are protected, access is logged, retention is
   enforced, and deletion is evidenced.
4. **Payroll is downstream.** TNA supplies approved hours and categories; PYR calculates pay and posts.
5. **No physical access control.** TNA does not open doors or control turnstiles; that is a separate
   security system.
6. **No vendor source code, repository, database schema, or internal design was used.** The model is
   derived from public standards, public labor/privacy guidance, and first-principles time-and-
   attendance analysis.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| TNA-FR-001 | Register a biometric device | Must | 3.1 |
| TNA-FR-002 | Enroll an employee biometric | Must | 3.1 |
| TNA-FR-003 | Manage consent and template lifecycle | Must | 3.1 |
| TNA-FR-004 | Assign a device to a site and direction | Must | 3.1 |
| TNA-FR-005 | Monitor device health and offline buffer | Must | 3.1 |
| TNA-FR-006 | Capture a check-in | Must | 3.2 |
| TNA-FR-007 | Capture a check-out | Must | 3.2 |
| TNA-FR-008 | Capture break and transfer events | Should | 3.2 |
| TNA-FR-009 | Detect duplicate or conflicting punches | Must | 3.2 |
| TNA-FR-010 | Sync offline punches | Must | 3.2 |
| TNA-FR-011 | Capture a manual punch with evidence | Must | 3.2 |
| TNA-FR-012 | Define a shift | Must | 3.3 |
| TNA-FR-013 | Assign a roster | Must | 3.3 |
| TNA-FR-014 | Apply calendars and holidays | Must | 3.3 |
| TNA-FR-015 | Handle a shift swap | Should | 3.3 |
| TNA-FR-016 | Calculate worked time | Must | 3.4 |
| TNA-FR-017 | Calculate lateness and early leave | Must | 3.4 |
| TNA-FR-018 | Calculate absence | Must | 3.4 |
| TNA-FR-019 | Calculate overtime | Must | 3.4 |
| TNA-FR-020 | Calculate night, holiday, and rest-day premiums | Must | 3.4 |
| TNA-FR-021 | Calculate payable hours by category | Must | 3.4 |
| TNA-FR-022 | Integrate approved leave | Must | 3.4 |
| TNA-FR-023 | Detect missing punches | Must | 3.5 |
| TNA-FR-024 | Correct an attendance record | Must | 3.5 |
| TNA-FR-025 | Approve a correction | Must | 3.5 |
| TNA-FR-026 | Escalate unresolved exceptions | Must | 3.5 |
| TNA-FR-027 | Build a timesheet | Must | 3.6 |
| TNA-FR-028 | Approve a timesheet | Must | 3.6 |
| TNA-FR-029 | Produce payroll time input | Must | 3.6 |
| TNA-FR-030 | Reconcile payroll time input | Must | 3.6 |
| TNA-FR-031 | Protect biometric templates | Must | 3.7 |
| TNA-FR-032 | Retain and delete biometric data | Must | 3.7 |
| TNA-FR-033 | Audit access and changes | Must | 3.7 |
| TNA-FR-034 | Produce attendance reports | Must | 3.7 |
| TNA-FR-035 | Consume employee and leave data | Must | 3.8 |
| TNA-FR-036 | Hand off payroll time input | Must | 3.8 |
| TNA-FR-037 | Operate without HRS, PYR, or a device | Must | 3.8 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Biometric device** | A terminal that captures a biometric modality and produces a match result. |
| **Template** | A mathematical biometric representation, not a raw image. |
| **Enrollment** | The capture and activation of an employee's template. |
| **Punch** | A check-in, check-out, break, transfer, or overtime event. |
| **Shift** | A defined working window with break and grace rules. |
| **Roster** | The assignment of shifts to employees over a period. |
| **Attendance day** | The calculated result for an employee and work date. |
| **Worked time** | Time worked, net of unpaid breaks. |
| **Overtime** | Time beyond the configured threshold. |
| **Exception** | A missing, conflicting, or unauthorized event. |
| **Timesheet** | The period summary approved for payroll. |
| **Payroll input** | The approved hours and categories handed to PYR. |
| **Match result** | Matched, rejected, ambiguous, or device error. |
| **Degraded mode** | A visible manual mode used when a peer or device is absent. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create devices, site/zone assignments, enrollments, and consent records.
- [ ] Implement punch capture, duplicate/conflict detection, and offline sync.
- [ ] Implement shifts, rosters, calendars, and swaps.
- [ ] Implement attendance, overtime, premium, leave, and rounding calculations.
- [ ] Implement exceptions, corrections, and approvals.
- [ ] Implement timesheets, payroll input, and reconciliation.
- [ ] Implement biometric protection, retention, deletion, and audit.
- [ ] Implement the reports in §8 and the controls in §9.
- [ ] Implement the configuration parameters in §10 and the degraded modes in §7.7.
- [ ] Recompute the worked examples in §4 and §5.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All TNA tables use `NUMERIC` for money, rates, percentages, and
   durations, and integer minutes. No `money`, `real`, `double precision`, `float4`, or `float8` is
   used for a business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Money, rates, and percentages use exact decimal
   arithmetic; binary floating point is not used. JSON payloads carry decimals as strings.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
4. **Immutability.** Accepted punches, approved timesheets, and locked days are immutable; corrections
   create linked adjustments.
5. **Dates and times.** Business dates are ISO 8601 Gregorian; timestamps are stored with time zone and
   converted to the site's configured zone.
6. **Privacy.** Biometric templates are stored in a protected form; access is logged; reports never
   expose a template.
7. **Hashes.** Punch, timesheet, and evidence hashes use the configured digest method.
8. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, and the report reconciliation in §9.4.

---

