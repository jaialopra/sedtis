---
module_id: PRJ
module_name: Projects and Timesheets
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [HRS, GNL, ACR]
  optional: [SAL, EXP, TNA, MDM, DOC]
provides_to: [SAL, ACR, GNL, DOC]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Projects and Timesheets — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial specification of the Projects and Timesheets module (PRJ): project and work-breakdown structure, tasks, dependencies, milestones, calendars, assignments, timesheets, budgets, commitments, actual cost, cost allocation, billing methods, change control, revenue and cost recognition handoff, retention, profitability, resource planning, utilization, closure, and audit. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Projects and Timesheets module (PRJ) is the business system of record for **project work**: what
was promised, how it is broken down, who does it, when it is due, what it costs, what may be billed,
what revenue and cost are recognized, how changes are controlled, and how the project is closed.
PRJ covers the full engagement lifecycle from project registration and baseline approval through
scheduling, time capture, cost collection, billing determination, revenue recognition, change
control, profitability analysis, and closure.

PRJ is a **project-control and project-accounting evidence** module. It does not post journal
entries. The accounting consequence of a billing request is posted by Accounts Receivable (ACR) when
it issues the customer invoice, and the accounting consequence of cost and revenue recognition is
posted by General Ledger (GNL) when it accepts the recognition instruction defined in §7.6. PRJ owns
the project plan, the approved time, the budget, the commitment, the actual-cost attribution, the
billing determination, the recognition computation, and the audit evidence. It does not own the
customer master, the employee master, the supplier invoice, the general ledger, the bank account, or
the payroll result.

The module is deliberately **contract-method driven**. A project is governed by one billing method
and one revenue-recognition method, both effective-dated and approved. Every hour, cost, commitment,
billing request, and recognition amount carries the project, the work-breakdown node, the legal
entity, and the contract currency, so that project profitability can be reconstructed after the
event without relying on a later allocation guess.

PRJ also covers **timesheets** because approved time is the primary driver of service cost and
time-and-materials billing. Time may be captured in PRJ or supplied by Time and Attendance (TNA);
both paths produce the same approved-time evidence. PRJ never calculates payroll gross-to-net pay,
never values stock, and never executes a payment.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Every project has an approved baseline | A project cannot become `Active` without an approved budget version, an approved billing method, and an approved recognition method. |
| Work is structured and scheduled | Every task belongs to a work-breakdown node, has a duration and calendar, and its dependency network is acyclic. |
| Time is captured once and approved | Every billable hour traces to an approved timesheet line, a project, a task, a rate snapshot, and an approver. |
| Budget, commitment, and actual agree | For every project and period, approved budget = actual + commitment + available, within the configured tolerance. |
| Billing follows the contract | Every billing request names its method, its eligible basis, its retention, its contract-value cap, and its destination. |
| Revenue is recognizable and auditable | Every recognition run has an approved forecast, a method, a cumulative catch-up, a control total, and a GNL acceptance reference. |
| Change is controlled | No scope, schedule, budget, or contract-value change takes effect before its change request is approved. |
| Resources are planned and utilized | Every assignment has planned hours, a cost rate, a capacity check, and a utilization result. |
| Closure is complete | A project closes only after tasks, milestones, time, cost, billing, retention, and documents pass the closure checklist. |
| The module works before its peers exist | A manual customer and employee register, a local timesheet, a manual cost entry, and a billing export allow standalone acceptance without HRS, GNL, ACR, SAL, EXP, TNA, MDM, or DOC. |

### 1.3 In Scope

1. **Project registration and classification.** Project identity, project type, customer, legal entity,
   contract currency, contract value, manager, planned dates, calendar, billing method, recognition
   method, and status.
2. **Work-breakdown structure.** Hierarchical nodes, coding, roll-up, leaf-level task attachment, and
   structure changes under change control.
3. **Tasks, dependencies, and scheduling.** Task duration, effort, dates, dependency types, lag,
   forward and backward scheduling, critical path, baseline, progress, and remaining effort.
4. **Milestones.** Planned and actual dates, acceptance criteria, acceptance evidence, billing
   relevance, and status.
5. **Project calendar.** Working days, holidays, standard hours, time zone, and calendar exceptions.
6. **Assignments and roles.** Employee assignment to project and task, role, allocation percentage,
   planned hours, effective dates, cost rate, and bill rate.
7. **Timesheets.** Period policy, time capture, validation, submission, approval, rejection,
   correction, lock, TNA import, and evidence.
8. **Budget versions.** Baseline and revised budgets by work-breakdown node and cost category,
   contingency, submission, approval, supersession, and comparison.
9. **Commitments.** Contractual and purchase commitments, committed amount, consumption, available
   amount, control mode, and closure.
10. **Actual cost.** Labor cost from approved time, expense cost from EXP, ledger cost from GNL,
    manual accrual, cost category, work-breakdown attribution, and cost allocation.
11. **Billing.** Billing methods (time and materials, fixed fee, milestone, retainer), billing plans,
    billing requests, retention, contract-value cap, and handoff to SAL or ACR.
12. **Revenue and cost recognition.** Recognition method, percentage of completion, cumulative
    catch-up, contract asset and liability, and handoff to GNL.
13. **Change control.** Change request, impact assessment, approval, budget revision, contract-value
    revision, schedule revision, and implementation evidence.
14. **Profitability, forecasting, and resources.** Project profit and margin, estimate at completion,
    estimate to complete, resource plan, capacity, utilization, and forecast versions.
15. **Closure, retention, documents, and audit.** Closure checklist, final cost, final billing,
    retention release, document references, retention period, legal hold, and audit trail.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Journal creation, debit and credit determination, ledger posting, period close | Owned by GNL. PRJ supplies recognition instructions and evidence; GNL posts. |
| Customer invoice issuance, receivable open item, dunning, receipt application | Owned by ACR. PRJ supplies the billing request; ACR issues and posts the invoice. |
| Sales quotation, sales order pricing, order fulfilment, delivery | Owned by SAL. PRJ may receive an order reference or release a milestone for order-based invoicing. |
| Supplier invoice capture, supplier payment, withholding tax | Owned by ACP and GNL. PRJ consumes cost actuals, not supplier documents. |
| Expense claim policy, receipt validation, reimbursement | Owned by EXP. PRJ consumes the approved project-coded expense actual. |
| Employee master, leave, employment status, compensation | Owned by HRS. PRJ consumes a local resource view. |
| Payroll gross-to-net, pay elements, statutory deductions | Owned by PYR. PRJ never calculates pay. |
| Biometric capture, punch processing, attendance calculation, overtime premiums | Owned by TNA. PRJ may consume approved time. |
| Stock receipt, issue, valuation, consumption, manufacturing | Out of scope. PRJ has no stock transaction and no inventory valuation. |
| Fixed-asset capitalization and depreciation | Owned by FAS. PRJ may supply a project cost reference, but does not capitalize. |
| Bank payment execution and bank reconciliation | Owned by CSB. PRJ does not execute payments. |
| Customer, supplier, employee, and item master data stewardship | Owned by MDM and HRS. PRJ stores identifiers and snapshots. |
| Document content storage, versioning, retention, and legal hold | Owned by DOC. PRJ stores document references and required-document status. |
| Tax determination, tax returns, statutory filing | Owned by VAT and the direct-tax modules. PRJ records contract amounts without tax determination. |
| User-interface layout, navigation, visual design, API protocol, database schema, infrastructure | Project-wide exclusion. This specification defines business data, rules, events, and evidence only. |
| Legal interpretation of contract terms, revenue standards, or retention law | External. PRJ applies approved, effective-dated policy and records the basis. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Project Director** | Owns the project portfolio, approves projects above the delegated threshold, resolves escalations, and authorizes closure. |
| **Project Manager** | Registers the project, builds the work-breakdown structure and schedule, manages tasks, milestones, assignments, progress, and change requests. |
| **Project Controller** | Maintains budgets, commitments, forecasts, cost allocation, and profitability; reconciles budget to actual. |
| **Project Accountant** | Reviews billing determination, revenue and cost recognition, retention, and the handoff to ACR and GNL. |
| **Resource Manager** | Plans and approves resource assignments, monitors capacity and utilization, and resolves overallocation. |
| **Team Member** | Captures time against project and task, submits the timesheet, and corrects rejected lines. |
| **Timesheet Approver** | Reviews and approves or rejects team-member time; confirms billable status and task coding. |
| **Billing Specialist** | Prepares billing requests, confirms contract-value cap and retention, and monitors acceptance by SAL or ACR. |
| **Customer Representative** | Accepts milestones and confirms deliverable acceptance; does not approve internal cost or revenue. |
| **Finance Manager** | Approves recognition runs and revenue or cost adjustments above the delegated threshold. |
| **Internal Auditor** | Samples projects, time, cost, billing, recognition, changes, and closure evidence; tests segregation of duties. |
| **Data Steward** | Maintains project types, cost categories, calendars, rate tables, and configuration; resolves master-data exceptions. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **PRJ** | The Projects and Timesheets module. |
| **Project** | A bounded engagement with a customer, a contract value, a schedule, a budget, and a lifecycle. |
| **Project type** | A reusable classification that supplies default billing method, recognition method, cost categories, approval thresholds, and task template. |
| **Work-breakdown structure (WBS)** | The hierarchical decomposition of project scope into nodes, with tasks attached at leaf nodes. |
| **Task** | A unit of scheduled work with duration, effort, dates, assignee, progress, and a work-breakdown node. |
| **Dependency** | A logical link between two tasks with a type (finish-to-start, start-to-start, finish-to-finish, start-to-finish) and a lag in working days. |
| **Milestone** | A zero-duration checkpoint with a planned date, acceptance criteria, and, where the contract provides, a billing amount. |
| **Project calendar** | The effective working days, holidays, standard hours, and time zone used to convert duration to dates. |
| **Assignment** | The allocation of an employee to a project or task for a period, with a role, allocation percentage, planned hours, cost rate, and bill rate. |
| **Timesheet** | A period record of time by employee, project, task, date, hours, activity, and billable status, submitted for approval. |
| **Timesheet line** | One dated entry within a timesheet for a project, task, activity, hours, and billable flag. |
| **Budget version** | An approved or proposed project budget by work-breakdown node and cost category, with a version number and status. |
| **Baseline** | The approved budget version and schedule that performance is measured against. |
| **Commitment** | A contractual or purchase obligation that consumes project budget before the actual cost arrives. |
| **Actual cost** | A cost incurred for the project from approved time, an expense claim, a ledger cost, or an approved accrual. |
| **Cost allocation** | The distribution of a shared cost pool to projects or work-breakdown nodes by a stated driver. |
| **Billing method** | The contractual basis for invoicing: time and materials, fixed fee, milestone, or retainer. |
| **Billing plan** | The schedule of billing events, amounts or rates, retention, and destination for a project. |
| **Billing request** | The instruction PRJ sends to SAL or ACR to issue an invoice for a billing event. |
| **Retention** | A contractually withheld percentage of a certified amount, released on a defined condition. |
| **Revenue recognition** | The determination of revenue and cost of sales for a period under the approved recognition method. |
| **Percentage of completion** | Cumulative cost incurred divided by estimate at completion, used for over-time recognition. |
| **Estimate at completion (EAC)** | Forecast total cost of the project at completion. |
| **Estimate to complete (ETC)** | Forecast cost still required to complete the project. |
| **Contract asset** | Recognized revenue not yet billed, presented as an unbilled receivable. |
| **Contract liability** | Billing in excess of recognized revenue, presented as deferred revenue. |
| **Utilization** | Billable hours divided by available hours for a resource or role in a period. |
| **Change request** | A controlled proposal to change scope, schedule, budget, contract value, or billing or recognition method. |
| **Project closure** | The controlled end of a project after the closure checklist, final cost, final billing, retention decision, and evidence review. |
| **Degraded mode** | A visible manual or export mode used when an optional peer or service is unavailable. |

---

## 2. Domain Model

### 2.1 Owned Entities

Every entity below is owned by PRJ. `tenant_id` is present on every entity, is immutable, and is the
leading component of the primary key and of every natural unique key. It is omitted from individual
field lists only where the entity is a child of a tenant-scoped parent and inherits the parent's
`tenant_id`.

#### 2.1.1 Project

```json
{
  "name": "Project",
  "kind": "aggregate_root",
  "description": "A bounded customer engagement with contract value, schedule, budget, billing, and lifecycle.",
  "identity": ["tenant_id", "project_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "name", "type": "string(200)", "required": true},
    {"name": "project_type_id", "type": "ref(ProjectType)", "required": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "customer_name_snapshot", "type": "string(200)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "manager_id", "type": "ref(EmployeeView)", "required": true},
    {"name": "contract_currency", "type": "string(3)", "required": true, "immutable": true},
    {"name": "contract_value", "type": "money", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "planned_finish_date", "type": "date", "required": true},
    {"name": "actual_finish_date", "type": "date", "required": false},
    {"name": "calendar_id", "type": "ref(ProjectCalendar)", "required": true},
    {"name": "billing_method", "type": "enum(TIME_AND_MATERIALS|FIXED_FEE|MILESTONE|RETAINER)", "required": true},
    {"name": "recognition_method", "type": "enum(COST_TO_COST|MILESTONE|TIME_AND_MATERIALS|STRAIGHT_LINE)", "required": true},
    {"name": "retention_percent", "type": "decimal(5,2)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Active|OnHold|Closing|Closed|Cancelled|Archived)", "required": true},
    {"name": "wbs_root_id", "type": "ref(WbsNode)", "required": false},
    {"name": "current_budget_version_id", "type": "ref(BudgetVersion)", "required": false},
    {"name": "current_forecast_version_id", "type": "ref(ProjectForecast)", "required": false},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "start_date <= planned_finish_date",
    "contract_value.currency = contract_currency",
    "0 <= retention_percent <= 100",
    "status IN (Closed, Archived) IMPLIES actual_finish_date IS NOT NULL",
    "current_budget_version_id references a BudgetVersion in status Approved"
  ],
  "lifecycle": "PRJ-SM-001"
}
```

#### 2.1.2 ProjectType

```json
{
  "name": "ProjectType",
  "kind": "reference",
  "description": "Reusable classification that supplies default methods, categories, thresholds, and task templates. Each task-template item has wbs_code, task_name, duration_days, effort_hours, and role.",
  "identity": ["tenant_id", "project_type_id"],
  "fields": [
    {"name": "project_type_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "default_billing_method", "type": "enum(TIME_AND_MATERIALS|FIXED_FEE|MILESTONE|RETAINER)", "required": true},
    {"name": "default_recognition_method", "type": "enum(COST_TO_COST|MILESTONE|TIME_AND_MATERIALS|STRAIGHT_LINE)", "required": true},
    {"name": "cost_categories", "type": "array(string(40))", "required": true, "min_items": 1},
    {"name": "approval_threshold", "type": "money", "required": true},
    {"name": "task_template", "type": "array(object)", "required": false},
    {"name": "default_retention_percent", "type": "decimal(5,2)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "0 <= default_retention_percent <= 100",
    "approval_threshold.amount >= 0"
  ],
  "lifecycle": "Reference data; only Active types may be used for new projects."
}
```

#### 2.1.3 WbsNode

```json
{
  "name": "WbsNode",
  "kind": "entity",
  "description": "A hierarchical work-breakdown node that groups scope, tasks, budget, and cost.",
  "identity": ["tenant_id", "wbs_node_id"],
  "fields": [
    {"name": "wbs_node_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "parent_node_id", "type": "ref(WbsNode)", "required": false},
    {"name": "code", "type": "string(32)", "required": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "level", "type": "int", "required": true},
    {"name": "path", "type": "string(400)", "required": true},
    {"name": "rollup_method", "type": "enum(SUM|AVERAGE|NONE)", "required": true},
    {"name": "is_leaf", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Active|Closed)", "required": true}
  ],
  "invariants": [
    "level >= 1",
    "path begins with the project root and contains no cycle",
    "is_leaf = true implies no child node exists",
    "when rollup_method = SUM, the node's budget roll-up equals the sum of its child nodes' budget roll-ups"
  ],
  "lifecycle": "Nodes are created and renamed while the project is Draft or Active; structural changes after baseline require PRJ-FR-033."
}
```

#### 2.1.4 Task

```json
{
  "name": "Task",
  "kind": "entity",
  "description": "A scheduled unit of project work with duration, effort, dates, assignee, and progress.",
  "identity": ["tenant_id", "task_id"],
  "fields": [
    {"name": "task_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "wbs_node_id", "type": "ref(WbsNode)", "required": true},
    {"name": "code", "type": "string(32)", "required": true},
    {"name": "name", "type": "string(200)", "required": true},
    {"name": "duration_days", "type": "int", "required": true},
    {"name": "effort_hours", "type": "decimal(12,4)", "required": true},
    {"name": "planned_start_date", "type": "date", "required": true},
    {"name": "planned_finish_date", "type": "date", "required": true},
    {"name": "actual_start_date", "type": "date", "required": false},
    {"name": "actual_finish_date", "type": "date", "required": false},
    {"name": "percent_complete", "type": "decimal(5,2)", "required": true},
    {"name": "remaining_hours", "type": "decimal(12,4)", "required": true},
    {"name": "assignee_id", "type": "ref(EmployeeView)", "required": false},
    {"name": "billable", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|Planned|Ready|InProgress|Blocked|Completed|Cancelled)", "required": true}
  ],
  "invariants": [
    "duration_days >= 0",
    "0 <= percent_complete <= 100",
    "remaining_hours >= 0",
    "planned_start_date <= planned_finish_date",
    "status = Completed IMPLIES percent_complete = 100 and actual_finish_date IS NOT NULL"
  ],
  "lifecycle": "PRJ-SM-002"
}
```

#### 2.1.5 TaskDependency

```json
{
  "name": "TaskDependency",
  "kind": "relationship",
  "description": "A logical scheduling link between two tasks with a type and a working-day lag.",
  "identity": ["tenant_id", "dependency_id"],
  "fields": [
    {"name": "dependency_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "predecessor_task_id", "type": "ref(Task)", "required": true},
    {"name": "successor_task_id", "type": "ref(Task)", "required": true},
    {"name": "dependency_type", "type": "enum(FS|SS|FF|SF)", "required": true},
    {"name": "lag_days", "type": "int", "required": true},
    {"name": "status", "type": "enum(Active|Removed)", "required": true}
  ],
  "invariants": [
    "predecessor_task_id <> successor_task_id",
    "the directed graph of Active dependencies is acyclic",
    "lag_days >= -3650"
  ],
  "lifecycle": "Added, changed, or removed while the project is Draft or Active; removal is a soft status change for audit."
}
```

#### 2.1.6 Milestone

```json
{
  "name": "Milestone",
  "kind": "entity",
  "description": "A zero-duration checkpoint with acceptance evidence and optional billing amount.",
  "identity": ["tenant_id", "milestone_id"],
  "fields": [
    {"name": "milestone_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "task_id", "type": "ref(Task)", "required": false},
    {"name": "name", "type": "string(200)", "required": true},
    {"name": "planned_date", "type": "date", "required": true},
    {"name": "actual_date", "type": "date", "required": false},
    {"name": "acceptance_criteria", "type": "string(2000)", "required": true},
    {"name": "accepted_by", "type": "uuid", "required": false},
    {"name": "accepted_at", "type": "datetime", "required": false},
    {"name": "billing_amount", "type": "money", "required": false},
    {"name": "status", "type": "enum(Planned|InProgress|Achieved|Accepted|Invoiced|Cancelled)", "required": true}
  ],
  "invariants": [
    "planned_date >= project.start_date",
    "status IN (Accepted, Invoiced) IMPLIES accepted_by IS NOT NULL and accepted_at IS NOT NULL",
    "billing_amount is present when the milestone is a billing event"
  ],
  "lifecycle": "Planned → InProgress → Achieved → Accepted → Invoiced; cancellation is allowed before acceptance."
}
```

#### 2.1.7 ProjectAssignment

```json
{
  "name": "ProjectAssignment",
  "kind": "entity",
  "description": "The allocation of an employee to a project or task for a period with cost and bill rates.",
  "identity": ["tenant_id", "assignment_id"],
  "fields": [
    {"name": "assignment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "task_id", "type": "ref(Task)", "required": false},
    {"name": "employee_id", "type": "ref(EmployeeView)", "required": true},
    {"name": "role", "type": "string(80)", "required": true},
    {"name": "allocation_percent", "type": "decimal(5,2)", "required": true},
    {"name": "planned_hours", "type": "decimal(12,4)", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "cost_rate", "type": "rate", "required": true},
    {"name": "bill_rate", "type": "rate", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Planned|Active|Completed|Cancelled)", "required": true}
  ],
  "invariants": [
    "0 < allocation_percent <= 100",
    "planned_hours >= 0",
    "start_date <= end_date",
    "SUM(active allocation_percent for one employee and period) may exceed 100 only with an approved overallocation"
  ],
  "lifecycle": "Planned → Active → Completed; cancellation is allowed before completion."
}
```

#### 2.1.8 ProjectCalendar

```json
{
  "name": "ProjectCalendar",
  "kind": "reference",
  "description": "Working days, holidays, standard hours, and time zone used for scheduling.",
  "identity": ["tenant_id", "calendar_id"],
  "fields": [
    {"name": "calendar_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "time_zone", "type": "string(64)", "required": true},
    {"name": "working_days", "type": "array(string(3))", "required": true, "min_items": 1},
    {"name": "standard_hours_per_day", "type": "decimal(4,2)", "required": true},
    {"name": "holidays", "type": "array(date)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "0 < standard_hours_per_day <= 24",
    "working_days is a subset of MON, TUE, WED, THU, FRI, SAT, SUN",
    "effective_from <= effective_to when effective_to is present"
  ],
  "lifecycle": "Reference data; changes are effective-dated and never rewrite historical schedule evidence."
}
```

#### 2.1.9 Timesheet

```json
{
  "name": "Timesheet",
  "kind": "aggregate_root",
  "description": "A period record of employee time by project, task, date, hours, activity, and billable status.",
  "identity": ["tenant_id", "timesheet_id"],
  "fields": [
    {"name": "timesheet_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(EmployeeView)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Rejected|Locked)", "required": true},
    {"name": "total_hours", "type": "decimal(12,4)", "required": true},
    {"name": "billable_hours", "type": "decimal(12,4)", "required": true},
    {"name": "source", "type": "enum(PRJ|TNA)", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "lines", "type": "array(TimesheetLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "period_start <= period_end",
    "total_hours = SUM(lines.hours)",
    "billable_hours = SUM(lines.hours WHERE lines.billable = true)",
    "status = Approved IMPLIES approved_by IS NOT NULL and approved_by <> employee_id",
    "SUM(lines.hours for one work_date) <= 24"
  ],
  "lifecycle": "PRJ-SM-003"
}
```

#### 2.1.10 TimesheetLine

```json
{
  "name": "TimesheetLine",
  "kind": "child",
  "description": "One dated time entry within a timesheet, with snapshotted cost and bill rates.",
  "identity": ["tenant_id", "timesheet_id", "line_id"],
  "fields": [
    {"name": "line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "timesheet_id", "type": "ref(Timesheet)", "required": true, "immutable": true},
    {"name": "work_date", "type": "date", "required": true},
    {"name": "project_id", "type": "ref(Project)", "required": true},
    {"name": "task_id", "type": "ref(Task)", "required": true},
    {"name": "activity", "type": "string(80)", "required": true},
    {"name": "hours", "type": "decimal(9,4)", "required": true},
    {"name": "billable", "type": "bool", "required": true},
    {"name": "cost_rate_snapshot", "type": "rate", "required": true},
    {"name": "bill_rate_snapshot", "type": "rate", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "note", "type": "string(1000)", "required": false},
    {"name": "evidence_ref", "type": "ref(DocumentView)", "required": false}
  ],
  "invariants": [
    "0 < hours <= 24",
    "billable = true IMPLIES bill_rate_snapshot IS NOT NULL",
    "currency = project.contract_currency"
  ],
  "lifecycle": "Lines follow the parent timesheet; approved lines are immutable."
}
```

#### 2.1.11 BudgetVersion

```json
{
  "name": "BudgetVersion",
  "kind": "aggregate_root",
  "description": "A versioned project budget by work-breakdown node and cost category.",
  "identity": ["tenant_id", "budget_version_id"],
  "fields": [
    {"name": "budget_version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "version_number", "type": "int", "required": true},
    {"name": "basis", "type": "enum(ORIGINAL|REVISED|CHANGE|FORECAST)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Superseded|Rejected|Cancelled)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "contingency_amount", "type": "money", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "supersedes_version_id", "type": "ref(BudgetVersion)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "lines", "type": "array(BudgetLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "version_number is unique per project and increases by one",
    "total_amount = SUM(lines.amount) + contingency_amount",
    "status = Approved IMPLIES approved_by IS NOT NULL",
    "at most one version per project is Approved at any time"
  ],
  "lifecycle": "PRJ-SM-004"
}
```

#### 2.1.12 ProjectCommitment

```json
{
  "name": "ProjectCommitment",
  "kind": "entity",
  "description": "A contractual or purchase obligation that consumes project budget before actual cost.",
  "identity": ["tenant_id", "commitment_id"],
  "fields": [
    {"name": "commitment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "wbs_node_id", "type": "ref(WbsNode)", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": false},
    {"name": "reference", "type": "string(80)", "required": true},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "committed_amount", "type": "money", "required": true},
    {"name": "consumed_amount", "type": "money", "required": true},
    {"name": "available_amount", "type": "money", "required": true},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Open|PartiallyConsumed|Closed|Cancelled)", "required": true}
  ],
  "invariants": [
    "committed_amount.amount >= 0",
    "available_amount.amount = committed_amount.amount - consumed_amount.amount",
    "0 <= consumed_amount.amount <= committed_amount.amount",
    "status = Closed IMPLIES available_amount.amount = 0"
  ],
  "lifecycle": "Open → PartiallyConsumed → Closed; cancellation is allowed while available_amount > 0."
}
```

#### 2.1.13 CostActual

```json
{
  "name": "CostActual",
  "kind": "entity",
  "description": "A cost incurred for a project, attributed to a work-breakdown node and cost category.",
  "identity": ["tenant_id", "actual_id"],
  "fields": [
    {"name": "actual_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true},
    {"name": "wbs_node_id", "type": "ref(WbsNode)", "required": true},
    {"name": "cost_category", "type": "string(40)", "required": true},
    {"name": "source", "type": "enum(TIMESHEET|EXPENSE|LEDGER|ALLOCATION|ACCRUAL)", "required": true},
    {"name": "source_document_id", "type": "uuid", "required": true},
    {"name": "source_line_id", "type": "uuid", "required": false},
    {"name": "employee_id", "type": "uuid", "required": false},
    {"name": "amount", "type": "money", "required": true},
    {"name": "hours", "type": "decimal(12,4)", "required": false},
    {"name": "work_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "billable", "type": "bool", "required": true},
    {"name": "dimensions", "type": "object", "required": true},
    {"name": "reversal_of", "type": "ref(CostActual)", "required": false},
    {"name": "status", "type": "enum(Active|Reversed)", "required": true}
  ],
  "invariants": [
    "amount.currency = project.contract_currency",
    "work_date between project.start_date and project.actual_finish_date or project.planned_finish_date",
    "(source, source_document_id, source_line_id) is unique for Active records",
    "status = Reversed IMPLIES reversal_of IS NULL"
  ],
  "lifecycle": "Active → Reversed; reversal creates a linked record and never edits the original."
}
```

#### 2.1.14 CostAllocationRule

```json
{
  "name": "CostAllocationRule",
  "kind": "reference",
  "description": "A rule that distributes a shared cost pool to projects or work-breakdown nodes by a driver. Each target has project_id, optional wbs_node_id, and weight.",
  "identity": ["tenant_id", "allocation_rule_id"],
  "fields": [
    {"name": "allocation_rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "source_cost_pool", "type": "string(80)", "required": true},
    {"name": "driver", "type": "enum(DIRECT_COST|LABOR_HOURS|REVENUE|HEADCOUNT|MANUAL_PERCENT)", "required": true},
    {"name": "targets", "type": "array(object)", "required": true, "min_items": 1},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "SUM(target.weight) = 100.00 when driver = MANUAL_PERCENT",
    "each target names a project_id and, optionally, a wbs_node_id",
    "effective_from <= effective_to when effective_to is present"
  ],
  "lifecycle": "Reference data; a rule is never changed retroactively for an approved allocation run."
}
```

#### 2.1.15 BillingPlan

```json
{
  "name": "BillingPlan",
  "kind": "aggregate_root",
  "description": "The contractual schedule of billing events, retention, cap, and invoice destination.",
  "identity": ["tenant_id", "billing_plan_id"],
  "fields": [
    {"name": "billing_plan_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "billing_method", "type": "enum(TIME_AND_MATERIALS|FIXED_FEE|MILESTONE|RETAINER)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "cap_amount", "type": "money", "required": true},
    {"name": "retention_percent", "type": "decimal(5,2)", "required": true},
    {"name": "destination", "type": "enum(SAL|ACR)", "required": true},
    {"name": "lines", "type": "array(BillingLine)", "required": true, "min_items": 1},
    {"name": "status", "type": "enum(Draft|Approved|Active|Completed|Cancelled)", "required": true}
  ],
  "invariants": [
    "SUM(lines.amount) <= cap_amount.amount for FIXED_FEE, MILESTONE, and RETAINER",
    "0 <= retention_percent <= 100",
    "currency = project.contract_currency",
    "lines[*].milestone_id is present when trigger = MILESTONE"
  ],
  "lifecycle": "PRJ-SM-006"
}
```

#### 2.1.16 ChangeRequest

```json
{
  "name": "ChangeRequest",
  "kind": "aggregate_root",
  "description": "A controlled proposal to change scope, schedule, budget, contract value, billing, or recognition.",
  "identity": ["tenant_id", "change_request_id"],
  "fields": [
    {"name": "change_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "change_type", "type": "enum(SCOPE|SCHEDULE|BUDGET|CONTRACT_VALUE|BILLING_METHOD|RECOGNITION_METHOD)", "required": true},
    {"name": "description", "type": "string(2000)", "required": true},
    {"name": "reason", "type": "string(1000)", "required": true},
    {"name": "impact_amount", "type": "money", "required": true},
    {"name": "impact_days", "type": "int", "required": true},
    {"name": "contract_value_after", "type": "money", "required": false},
    {"name": "budget_version_after", "type": "ref(BudgetVersion)", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Rejected|Implemented|Cancelled)", "required": true},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "impact_amount.currency = project.contract_currency",
    "status = Approved IMPLIES approved_by IS NOT NULL and approved_by <> requested_by",
    "status = Implemented IMPLIES a budget version or contract value was revised"
  ],
  "lifecycle": "PRJ-SM-005"
}
```

#### 2.1.17 ProjectForecast

```json
{
  "name": "ProjectForecast",
  "kind": "aggregate_root",
  "description": "A versioned forecast of cost and completion used for recognition and profitability.",
  "identity": ["tenant_id", "forecast_id"],
  "fields": [
    {"name": "forecast_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "version_number", "type": "int", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "actual_cost", "type": "money", "required": true},
    {"name": "estimate_to_complete", "type": "money", "required": true},
    {"name": "estimate_at_completion", "type": "money", "required": true},
    {"name": "percent_complete", "type": "decimal(5,2)", "required": true},
    {"name": "forecast_margin", "type": "decimal(9,4)", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Superseded)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "estimate_at_completion.amount = actual_cost.amount + estimate_to_complete.amount",
    "0 <= percent_complete <= 100",
    "forecast_margin = (project.contract_value - estimate_at_completion) / project.contract_value"
  ],
  "lifecycle": "Draft → Approved → Superseded; a new approved version supersedes the prior version."
}
```

#### 2.1.18 RevenueRecognition

```json
{
  "name": "RevenueRecognition",
  "kind": "aggregate_root",
  "description": "The revenue and cost-of-sales determination for one project and period.",
  "identity": ["tenant_id", "recognition_id"],
  "fields": [
    {"name": "recognition_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "method", "type": "enum(COST_TO_COST|MILESTONE|TIME_AND_MATERIALS|STRAIGHT_LINE)", "required": true},
    {"name": "forecast_id", "type": "ref(ProjectForecast)", "required": true},
    {"name": "percent_complete", "type": "decimal(5,2)", "required": true},
    {"name": "cumulative_revenue", "type": "money", "required": true},
    {"name": "previously_recognized_revenue", "type": "money", "required": true},
    {"name": "current_revenue", "type": "money", "required": true},
    {"name": "cumulative_cost", "type": "money", "required": true},
    {"name": "previously_recognized_cost", "type": "money", "required": true},
    {"name": "current_cost", "type": "money", "required": true},
    {"name": "contract_asset", "type": "money", "required": true},
    {"name": "contract_liability", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Approved|Submitted|Accepted|Rejected|Reversed)", "required": true},
    {"name": "instruction_id", "type": "uuid", "required": false},
    {"name": "peer_journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "current_revenue.amount = cumulative_revenue.amount - previously_recognized_revenue.amount",
    "current_cost.amount = cumulative_cost.amount - previously_recognized_cost.amount",
    "contract_asset and contract_liability are never both positive",
    "status = Accepted IMPLIES instruction_id IS NOT NULL and peer_journal_id IS NOT NULL"
  ],
  "lifecycle": "PRJ-SM-007"
}
```

#### 2.1.19 RetentionRecord

```json
{
  "name": "RetentionRecord",
  "kind": "entity",
  "description": "Retention withheld from a billing request and its release evidence.",
  "identity": ["tenant_id", "retention_id"],
  "fields": [
    {"name": "retention_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "billing_request_id", "type": "uuid", "required": true},
    {"name": "certified_amount", "type": "money", "required": true},
    {"name": "retention_percent", "type": "decimal(5,2)", "required": true},
    {"name": "retention_amount", "type": "money", "required": true},
    {"name": "withheld_amount", "type": "money", "required": true},
    {"name": "released_amount", "type": "money", "required": true},
    {"name": "release_condition", "type": "string(200)", "required": true},
    {"name": "release_due_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Held|PartiallyReleased|Released|WrittenOff)", "required": true}
  ],
  "invariants": [
    "retention_amount.amount = ROUND_HALF_UP(certified_amount.amount * retention_percent / 100, MINOR_UNITS(certified_amount.currency))",
    "withheld_amount.amount = retention_amount.amount - released_amount.amount",
    "released_amount.amount <= retention_amount.amount"
  ],
  "lifecycle": "Held → PartiallyReleased → Released; write-off is allowed only with approved authority."
}
```

#### 2.1.20 ProjectClosure

```json
{
  "name": "ProjectClosure",
  "kind": "aggregate_root",
  "description": "The checklist and final evidence for closing a project. Each checklist item has item_code, result, evidence_ref, and note.",
  "identity": ["tenant_id", "closure_id"],
  "fields": [
    {"name": "closure_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "checklist", "type": "array(object)", "required": true, "min_items": 1},
    {"name": "final_cost", "type": "money", "required": true},
    {"name": "final_revenue", "type": "money", "required": true},
    {"name": "final_billing", "type": "money", "required": true},
    {"name": "retention_decision", "type": "enum(RELEASE|HOLD|WRITE_OFF|PARTIAL_RELEASE)", "required": true},
    {"name": "closed_by", "type": "uuid", "required": true},
    {"name": "closed_at", "type": "datetime", "required": true},
    {"name": "evidence_hash", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(Draft|Ready|Closed|Reopened)", "required": true}
  ],
  "invariants": [
    "every checklist item has a result (PASS, FAIL, or NOT_APPLICABLE) and an evidence reference",
    "status = Closed IMPLIES no checklist item has result FAIL",
    "final_cost.currency = final_revenue.currency = final_billing.currency = project.contract_currency"
  ],
  "lifecycle": "Draft → Ready → Closed; a reopened closure requires an approved reopen authority and creates a new closure version."
}
```

#### 2.1.21 BudgetLine

```json
{
  "name": "BudgetLine",
  "kind": "child",
  "description": "One budget amount for a work-breakdown node and cost category within a budget version.",
  "identity": ["tenant_id", "budget_version_id", "budget_line_id"],
  "fields": [
    {"name": "budget_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "budget_version_id", "type": "ref(BudgetVersion)", "required": true, "immutable": true},
    {"name": "wbs_node_id", "type": "ref(WbsNode)", "required": true},
    {"name": "cost_category", "type": "string(40)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "quantity", "type": "decimal(12,4)", "required": false},
    {"name": "note", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "amount.currency = budget_version.total_amount.currency",
    "the work-breakdown node belongs to the same project as the budget version"
  ],
  "lifecycle": "Follows the parent budget version; approved lines are immutable."
}
```

#### 2.1.22 BillingLine

```json
{
  "name": "BillingLine",
  "kind": "child",
  "description": "One scheduled billing event within a billing plan.",
  "identity": ["tenant_id", "billing_plan_id", "billing_line_id"],
  "fields": [
    {"name": "billing_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "billing_plan_id", "type": "ref(BillingPlan)", "required": true, "immutable": true},
    {"name": "sequence", "type": "int", "required": true},
    {"name": "trigger", "type": "enum(PERIOD|MILESTONE)", "required": true},
    {"name": "milestone_id", "type": "ref(Milestone)", "required": false},
    {"name": "amount", "type": "money", "required": false},
    {"name": "scheduled_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Planned|Requested|Invoiced|Cancelled)", "required": true}
  ],
  "invariants": [
    "trigger = MILESTONE IMPLIES milestone_id IS NOT NULL",
    "trigger = PERIOD IMPLIES scheduled_date IS NOT NULL",
    "amount is present when trigger IN (MILESTONE, PERIOD)"
  ],
  "lifecycle": "Planned → Requested → Invoiced; cancellation is allowed before invoicing."
}
```

#### 2.1.23 BillingRequest

```json
{
  "name": "BillingRequest",
  "kind": "aggregate_root",
  "description": "A request to SAL or ACR to issue an invoice for an eligible billing event. Each line has line_type, description, quantity_hours, unit_rate, net_amount, and source_ref.",
  "identity": ["tenant_id", "billing_request_id"],
  "fields": [
    {"name": "billing_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_version", "type": "int", "required": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "contract_reference", "type": "string(80)", "required": true},
    {"name": "payment_term_id", "type": "uuid", "required": false},
    {"name": "billing_plan_id", "type": "ref(BillingPlan)", "required": true},
    {"name": "billing_method", "type": "enum(TIME_AND_MATERIALS|FIXED_FEE|MILESTONE|RETAINER)", "required": true},
    {"name": "period_start", "type": "date", "required": false},
    {"name": "period_end", "type": "date", "required": false},
    {"name": "invoice_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "lines", "type": "array(object)", "required": true, "min_items": 1},
    {"name": "subtotal", "type": "money", "required": true},
    {"name": "retention_amount", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "destination", "type": "enum(SAL|ACR)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Accepted|Invoiced|Rejected|Cancelled)", "required": true},
    {"name": "destination_reference", "type": "string(80)", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "idempotency_key", "type": "string(120)", "required": true, "immutable": true}
  ],
  "invariants": [
    "subtotal.amount = SUM(lines.net_amount)",
    "net_amount.amount = subtotal.amount - retention_amount.amount",
    "net_amount.amount > 0",
    "currency = project.contract_currency",
    "status = Invoiced IMPLIES destination_reference IS NOT NULL",
    "(tenant_id, billing_request_id, request_version) is unique"
  ],
  "lifecycle": "PRJ-SM-006"
}
```

#### 2.1.24 RetainerBalance

```json
{
  "name": "RetainerBalance",
  "kind": "aggregate_root",
  "description": "The running balance of a retainer billed in advance and consumed by approved services.",
  "identity": ["tenant_id", "retainer_balance_id"],
  "fields": [
    {"name": "retainer_balance_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "project_id", "type": "ref(Project)", "required": true, "immutable": true},
    {"name": "billing_request_id", "type": "uuid", "required": false},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "opening_balance", "type": "money", "required": true},
    {"name": "retainer_billed", "type": "money", "required": true},
    {"name": "drawdown_hours", "type": "decimal(12,4)", "required": true},
    {"name": "drawdown_amount", "type": "money", "required": true},
    {"name": "refunded_amount", "type": "money", "required": true},
    {"name": "forfeited_amount", "type": "money", "required": true},
    {"name": "unused_amount", "type": "money", "required": true},
    {"name": "treatment", "type": "enum(CARRY_FORWARD|REFUND|FORFEIT)", "required": true},
    {"name": "closing_balance", "type": "money", "required": true},
    {"name": "status", "type": "enum(Open|Closed)", "required": true}
  ],
  "invariants": [
    "unused_amount.amount = MAX(0, opening_balance.amount + retainer_billed.amount - drawdown_amount.amount)",
    "closing_balance.amount = opening_balance.amount + retainer_billed.amount - drawdown_amount.amount - refunded_amount.amount - forfeited_amount.amount",
    "drawdown_amount.amount >= 0 and drawdown_hours >= 0",
    "drawdown_amount.amount <= opening_balance.amount + retainer_billed.amount",
    "closing_balance.amount >= 0",
    "refunded_amount.amount >= 0 and forfeited_amount.amount >= 0",
    "currency = project.contract_currency"
  ],
  "lifecycle": "Open → Closed; the unused-balance treatment is applied and evidenced at closure."
}
```

### 2.2 External Entity Views

#### 2.2.1 EmployeeView

```json
{
  "name": "EmployeeView",
  "owner": "Human Resources (HRS)",
  "purpose": "Minimum employee data required to assign resources, approve time, and snapshot cost rates.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "display_name", "type": "string(160)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "manager_id", "type": "uuid", "required": false},
    {"name": "job_role", "type": "string(80)", "required": true},
    {"name": "employment_status", "type": "enum(Active|OnLeave|Suspended|Terminated)", "required": true},
    {"name": "standard_hours_per_week", "type": "decimal(5,2)", "required": true},
    {"name": "cost_rate", "type": "rate", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false}
  ],
  "freshness": "Read when an assignment is created, when a timesheet is submitted, and when a rate is snapshotted.",
  "fallback": "If HRS is unavailable, a manual employee register with the same fields is used and marked as a degraded source."
}
```

#### 2.2.2 LedgerPeriodView

```json
{
  "name": "LedgerPeriodView",
  "owner": "General Ledger (GNL)",
  "purpose": "Determine whether a period accepts a recognition instruction and whether a cost actual is final.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "status", "type": "enum(Future|Open|SoftClosed|Closed|PermanentlyClosed)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true}
  ],
  "freshness": "Read before every recognition run and before every cost-actual import.",
  "fallback": "If GNL is unavailable, recognition is held in status Calculated and no instruction is sent."
}
```

#### 2.2.3 LedgerCostView

```json
{
  "name": "LedgerCostView",
  "owner": "General Ledger (GNL)",
  "purpose": "Supply posted costs tagged with a project dimension for project actual cost.",
  "fields": [
    {"name": "journal_id", "type": "uuid", "required": true},
    {"name": "journal_line_id", "type": "uuid", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "account_purpose", "type": "string(60)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "project_dimension", "type": "string(40)", "required": true},
    {"name": "wbs_dimension", "type": "string(40)", "required": false},
    {"name": "cost_center", "type": "string(40)", "required": false},
    {"name": "description", "type": "string(200)", "required": false}
  ],
  "freshness": "Read daily and before every profitability or recognition run.",
  "fallback": "If GNL is unavailable, manual cost entries are accepted and flagged; recognition is held."
}
```

#### 2.2.4 ExpenseClaimView

```json
{
  "name": "ExpenseClaimView",
  "owner": "Expense Management (EXP)",
  "purpose": "Supply approved, project-coded expense actuals with receipts and tax evidence references.",
  "fields": [
    {"name": "claim_id", "type": "uuid", "required": true},
    {"name": "claim_line_id", "type": "uuid", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "project_id", "type": "uuid", "required": true},
    {"name": "task_id", "type": "uuid", "required": false},
    {"name": "expense_date", "type": "date", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "cost_category", "type": "string(40)", "required": true},
    {"name": "billable", "type": "bool", "required": true},
    {"name": "receipt_ref", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Approved|Reimbursed|Rejected)", "required": true}
  ],
  "freshness": "Read when a claim is approved and on the daily actual-cost sync.",
  "fallback": "If EXP is unavailable, project expenses are captured manually with receipt references and flagged as degraded."
}
```

#### 2.2.5 TimeEntryView

```json
{
  "name": "TimeEntryView",
  "owner": "Time and Attendance (TNA)",
  "purpose": "Supply approved time with employee, project, task, date, hours, and premium category.",
  "fields": [
    {"name": "time_entry_id", "type": "uuid", "required": true},
    {"name": "timesheet_id", "type": "uuid", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "work_date", "type": "date", "required": true},
    {"name": "project_code", "type": "string(40)", "required": true},
    {"name": "task_code", "type": "string(40)", "required": false},
    {"name": "hours", "type": "decimal(9,4)", "required": true},
    {"name": "billable", "type": "bool", "required": true},
    {"name": "approved_at", "type": "datetime", "required": true},
    {"name": "hash", "type": "string(64)", "required": true}
  ],
  "freshness": "Read after the TNA approval event and before the PRJ time lock.",
  "fallback": "If TNA is unavailable, PRJ accepts local timesheets and records the capture source."
}
```

#### 2.2.6 SalesOrderView

```json
{
  "name": "SalesOrderView",
  "owner": "Sales and Order Management (SAL)",
  "purpose": "Identify the order or contract that authorizes an order-driven project and its billing release.",
  "fields": [
    {"name": "sales_order_id", "type": "uuid", "required": true},
    {"name": "order_number", "type": "string(32)", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "contract_value", "type": "money", "required": true},
    {"name": "status", "type": "enum(Confirmed|PartiallyDelivered|Completed|Cancelled)", "required": true}
  ],
  "freshness": "Read at project creation and when a milestone is released for order-based invoicing.",
  "fallback": "If SAL is unavailable, the project is created manually and the order reference is optional."
}
```

#### 2.2.7 CustomerView

```json
{
  "name": "CustomerView",
  "owner": "Master Data Management (MDM)",
  "purpose": "Identify the customer, billing currency, payment terms, and tax registration used for billing.",
  "fields": [
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "default_currency", "type": "string(3)", "required": true},
    {"name": "payment_term_id", "type": "uuid", "required": false},
    {"name": "tax_registration", "type": "string(40)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read at project creation and billing request; the project keeps an immutable name and currency snapshot.",
  "fallback": "If MDM is unavailable, a manual customer register with the same fields is used."
}
```

#### 2.2.8 DocumentView

```json
{
  "name": "DocumentView",
  "owner": "Document Management (DOC)",
  "purpose": "Confirm that a contract, purchase order, acceptance certificate, or handover document exists and is current.",
  "fields": [
    {"name": "document_id", "type": "uuid", "required": true},
    {"name": "document_type", "type": "enum(CONTRACT|PURCHASE_ORDER|ACCEPTANCE|CHANGE_ORDER|HANDOVER|OTHER)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Superseded|Expired|Archived)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "expiry_date", "type": "date", "required": false},
    {"name": "hash", "type": "string(64)", "required": true}
  ],
  "freshness": "Read at project approval, milestone acceptance, billing, and closure.",
  "fallback": "If DOC is unavailable, PRJ records the document reference and hash manually and flags the degraded source."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| Project → ProjectType | many-to-one | A project uses exactly one active project type. |
| Project → WbsNode | one-to-many | The root node is created with the project; every task attaches to one node. |
| WbsNode → WbsNode | one-to-many | Parent-child hierarchy; no cycles; maximum depth is configured. |
| Project → Task | one-to-many | Every task belongs to one project and one work-breakdown node. |
| Task → TaskDependency | one-to-many | A task may be predecessor or successor in many dependencies. |
| Project → Milestone | one-to-many | A milestone may be linked to one task or stand alone. |
| Project → ProjectAssignment | one-to-many | An employee may be assigned to many projects, subject to capacity. |
| Timesheet → TimesheetLine | one-to-many | Every line belongs to exactly one timesheet. |
| TimesheetLine → CostActual | one-to-one | An approved billable or non-billable line creates one labor cost actual. |
| Project → BudgetVersion | one-to-many | Exactly one approved version is current; history is retained. |
| Project → ProjectCommitment | one-to-many | Commitments consume budget and convert to actual cost on consumption. |
| Project → CostActual | one-to-many | Actual cost is attributed to a work-breakdown node and category. |
| CostAllocationRule → CostActual | one-to-many | An allocation run creates one actual per target. |
| Project → BillingPlan | one-to-one | One active billing plan per project and contract version. |
| Project → ChangeRequest | one-to-many | An approved change may create a budget version and a contract-value revision. |
| Project → ProjectForecast | one-to-many | One approved forecast is current; versions are retained. |
| Project → RevenueRecognition | one-to-many | One recognition record per project and period. |
| Project → RetentionRecord | one-to-many | Each billing event may withhold retention. |
| Project → RetainerBalance | one-to-many | Each retainer period has one balance record; unused amounts carry forward, refund, or forfeit per policy. |
| Project → ProjectClosure | one-to-one | One current closure record; reopen creates a new version. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 Project lifecycle (PRJ-SM-001)

| State | Meaning |
|---|---|
| `Draft` | Project is being prepared; no cost, time, or billing is accepted. |
| `Submitted` | Project is awaiting approval. |
| `Approved` | Project is approved but not yet operating. |
| `Active` | Project is operating; time, cost, commitments, and billing are accepted. |
| `OnHold` | Work is suspended; new time and cost are blocked unless an approved exception exists. |
| `Closing` | Work is complete; final cost, billing, retention, and checklist are being resolved. |
| `Closed` | Project is closed; no new time, cost, or change is accepted. |
| `Cancelled` | Project is abandoned before completion; remaining commitments are closed. |
| `Archived` | Project is retained for audit only; read-only. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Required fields, calendar, type, customer, contract value present | Submitted | Approval request raised |
| Submitted | Approve | Approver authorized; segregation of duties satisfied | Approved | Baseline budget and billing plan may be approved |
| Submitted | Reject | Reason recorded | Draft | Rejection reason stored |
| Approved | Activate | Approved budget version, approved billing plan, and approved recognition method exist | Active | Project dimension released to GNL |
| Active | Place on hold | Approved hold reason | OnHold | New time and cost blocked; existing records retained |
| OnHold | Resume | Hold reason resolved | Active | Work resumes; no retroactive approval |
| Active | Begin closure | Closure checklist started | Closing | New commitments blocked |
| Closing | Close | Checklist complete; final cost, billing, and retention decided | Closed | Final evidence hashed; closure event emitted |
| Closed | Reopen | Reopen authority approved; reason recorded | Active | New closure version created |
| Draft, Submitted, Approved, Active | Cancel | Cancellation authority approved | Cancelled | Open commitments cancelled; no further cost or billing |
| Closed | Archive | Retention period reached or archive approved | Archived | Record becomes read-only |

#### 2.4.2 Task lifecycle (PRJ-SM-002)

**States:** `Draft` (being defined), `Planned` (in the schedule), `Ready` (predecessors satisfied),
`InProgress` (work started), `Blocked` (work stopped), `Completed` (work finished), `Cancelled`
(removed from active scope).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Plan | Work-breakdown node and duration present | Planned | Task enters the schedule |
| Planned | Release | Predecessors satisfied or overlap approved | Ready | Assignment may start |
| Ready | Start | Actual start date recorded | InProgress | Actual start stored |
| InProgress | Block | Blocker reason recorded | Blocked | Progress frozen; escalation raised |
| Blocked | Resume | Blocker resolved | InProgress | Progress resumes |
| InProgress | Complete | Percent complete = 100 and acceptance evidence present | Completed | Actual finish stored; successor scheduling recalculated |
| Draft, Planned, Ready | Cancel | Cancellation approved | Cancelled | Task removed from active schedule |

#### 2.4.3 Timesheet lifecycle (PRJ-SM-003)

**States:** `Draft` (employee editing), `Submitted` (awaiting approval), `Approved` (accepted and
costed), `Rejected` (returned for correction), `Locked` (billing or period lock applied).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Lines valid; period open; hours within limits | Submitted | Approval request raised |
| Submitted | Approve | Approver authorized and not the employee | Approved | Time locked for cost and billing; labor cost actual created |
| Submitted | Reject | Rejection reason recorded | Rejected | Employee may correct and resubmit |
| Rejected | Submit | Corrections complete | Submitted | Prior rejection retained in history |
| Approved | Lock | Billing or accounting period lock | Locked | No correction except through an adjustment timesheet |
| Locked | Correct | Adjustment approved | Locked | Linked adjustment timesheet created |
| Locked | Unlock | Finance Manager authority; reason recorded | Approved | Unlock evidence stored; direct edits remain prohibited by PRJ-BR-018 |

#### 2.4.4 Budget version lifecycle (PRJ-SM-004)

**States:** `Draft` (being prepared), `Submitted` (awaiting approval), `Approved` (current
baseline), `Superseded` (replaced by a newer approved version), `Rejected` (returned before
approval), `Cancelled` (withdrawn before use).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Lines complete; total reconciles | Submitted | Approval request raised |
| Submitted | Approve | Approver authorized; project approved | Approved | Prior approved version becomes Superseded |
| Submitted | Reject | Reason recorded | Draft | Rejection retained |
| Approved | Supersede | Newer version approved | Superseded | New version becomes current |
| Draft, Submitted | Cancel | No dependent commitment or cost | Cancelled | Version retained for history |

#### 2.4.5 Change request lifecycle (PRJ-SM-005)

**States:** `Draft` (being prepared), `Submitted` (awaiting approval), `Approved` (may be
implemented), `Rejected` (not approved), `Implemented` (budget or contract revised), `Cancelled`
(withdrawn before implementation).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Impact amount, impact days, and reason present | Submitted | Approval request raised |
| Submitted | Approve | Approver authorized and not the requester | Approved | Change may be implemented |
| Submitted | Reject | Reason recorded | Rejected | Project remains unchanged |
| Approved | Implement | Budget version or contract value revised | Implemented | New budget version or contract value stored |
| Approved | Cancel | No implementation occurred | Cancelled | Approval evidence retained |

#### 2.4.6 Billing plan and billing request lifecycle (PRJ-SM-006)

**States:** Billing plan: `Draft` (being prepared), `Approved` (ready), `Active` (billing allowed),
`Completed` (all events billed or cancelled), `Cancelled` (withdrawn). Billing request states are
defined below the plan transition table.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Approve | Billing method, lines, cap, retention, destination present | Approved | Billing plan approved |
| Approved | Activate | Project Active | Active | Billing events may be requested |
| Active | Request billing | Billing event due and eligible | Active | Billing request created in status Draft |
| Active | Complete | All billing events invoiced or cancelled | Completed | No further billing |
| Draft, Approved, Active | Cancel | No open billing request | Cancelled | Plan retained for audit |

| Billing request state | Meaning |
|---|---|
| `Draft` | Request is being prepared. |
| `Submitted` | Request is ready for the destination. |
| `Accepted` | SAL or ACR accepted the request. |
| `Invoiced` | Destination confirmed the invoice. |
| `Rejected` | Destination rejected the request; reason recorded. |
| `Cancelled` | Request withdrawn before invoicing. |

#### 2.4.7 Revenue recognition lifecycle (PRJ-SM-007)

**States:** `Draft` (being prepared), `Calculated` (amounts computed), `Approved` (frozen for
submission), `Submitted` (instruction sent), `Accepted` (posted by GNL), `Rejected` (returned by
GNL), `Reversed` (reversal instructed).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Calculate | Approved forecast and open period exist | Calculated | Revenue and cost computed |
| Calculated | Approve | Finance Manager authorized | Approved | Amounts frozen for submission |
| Approved | Submit | Instruction complete and idempotency key present | Submitted | Instruction sent to GNL |
| Submitted | Accept | GNL accepted and posted | Accepted | Peer journal ID stored |
| Submitted | Reject | GNL rejected; reason recorded | Rejected | Amounts retained; correction required |
| Accepted | Reverse | Reversal authority approved | Reversed | Reversal instruction sent; original retained |

#### 2.4.8 Commitment lifecycle (PRJ-SM-008)

**States:** `Open` (available), `PartiallyConsumed` (some cost matched), `Closed` (fully consumed or
remaining amount released), `Cancelled` (released before use).

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Open | Consume | Actual cost or supplier invoice matched | PartiallyConsumed | Consumed amount increased |
| PartiallyConsumed | Consume fully | Available amount reaches zero | Closed | Commitment no longer consumes budget |
| Open, PartiallyConsumed | Cancel | No unreversed consumption | Cancelled | Available amount released |
| Open, PartiallyConsumed | Close | Remaining amount released by approval | Closed | Budget availability restored |

### 2.5 Key Invariants

1. **Project scope.** Every task, timesheet line, cost actual, commitment, billing line, and recognition record references exactly one project and one legal entity.
2. **Unique identity.** `project_number` is unique within a tenant and legal entity; work-breakdown code is unique within a project; task code is unique within a project.
3. **Baseline discipline.** A project cannot be `Active` without one approved budget version, one approved billing plan, and one approved recognition method.
4. **Approved time is immutable.** An approved or locked timesheet line is never edited; a correction creates a linked adjustment.
5. **Cost attribution.** Every `CostActual` has a work-breakdown node, a cost category, a source, a source document, and a contract currency equal to the project currency.
6. **Commitment control.** For every project and budget line, `committed + actual <= budget + approved_overrun`, evaluated at commitment entry and at period close.
7. **Billing cap.** Cumulative accepted billing requests plus retention never exceed the contract value plus approved change orders.
8. **Recognition balance.** `current_revenue = cumulative_revenue - previously_recognized_revenue` and `current_cost = cumulative_cost - previously_recognized_cost` for every recognition record.
9. **Contract position.** For every project and period, `contract_asset - contract_liability = cumulative_revenue - cumulative_billed`, and only one of the two is positive.
10. **Retention balance.** For every retention record, `withheld = retention - released`, and `released <= retention`.
11. **Approval independence.** A project manager, timesheet submitter, change requester, or recognition preparer never approves their own submission.
12. **Lifecycle integrity.** A closed project accepts no new time, cost, commitment, change request, or billing request; a reopen creates a new closure version and requires approved authority.
13. **Tenant isolation.** Every query, report, event, and interface payload is scoped by `tenant_id`; a cross-tenant reference is invalid.

---

## 3. Functional Requirements

Requirements are grouped by business capability. Priority uses MoSCoW. Every requirement is
acceptable using this specification and the contract test doubles in §7.8. Amounts are exact
decimals in the project contract currency; hours are exact decimals.

### 3.1 Project Setup and Structure

#### PRJ-FR-001 — Register a project

- **Priority:** Must
- **Actors:** Project Manager, Project Controller
- **Statement:** The module shall record a project with a unique project number, name, project type,
  customer, legal entity, project manager, contract currency, contract value, planned start and
  finish dates, calendar, billing method, recognition method, and retention percentage before any
  task, time, cost, commitment, or billing can be recorded.
- **Preconditions:** The customer is active; the legal entity is active; an active project type and
  an active calendar exist; the actor holds the project-create capability.
- **Trigger:** A signed contract, an approved internal initiative, or a confirmed sales order.
- **Outcome:** A `Project` exists in status `Draft` with an immutable internal identifier and a
  project number from the configured sequence; no task, timesheet, cost, or billing record exists.
- **Rules:** PRJ-BR-001, PRJ-BR-002, PRJ-BR-009
- **Interfaces:** EXT-PRJ-MDM-01, EXT-PRJ-HRS-01, EXT-PRJ-SAL-01
- **Acceptance criteria:**
  1. Given an active customer and an unused project number, when a project is registered with a
     contract value of 500,000.00 USD, then a `Draft` project exists, its contract currency is USD,
     its contract value is 500,000.00 USD, and no budget version is approved.
  2. Given an existing project number in the same tenant and legal entity, when registration is
     attempted, then the module rejects it with PRJ-E-001 and preserves the existing project.
  3. Given a missing contract currency, a negative contract value, or a planned finish before the
     planned start, when registration is attempted, then the module rejects it with PRJ-E-002 and
     creates no project.

#### PRJ-FR-002 — Classify a project by type and template

- **Priority:** Must
- **Actors:** Project Manager, Data Steward
- **Statement:** The module shall apply the selected project type's default billing method,
  recognition method, cost categories, retention percentage, approval threshold, and task template
  at project creation, and shall require a change request to change a default after project approval.
- **Preconditions:** The project exists in `Draft`; the project type is `Active`.
- **Trigger:** Selection of a project type during project registration or reclassification before
  approval.
- **Outcome:** The project carries a snapshot of the type defaults and the type identifier; the task
  template creates the initial work-breakdown and task skeleton.
- **Rules:** PRJ-BR-003, PRJ-BR-009, PRJ-BR-028
- **Acceptance criteria:**
  1. Given a project type with default billing method `TIME_AND_MATERIALS` and default recognition
     method `COST_TO_COST`, when the type is applied to a new project, then both defaults are
     populated and the project remains `Draft`.
  2. Given an approved project whose billing method must change from `FIXED_FEE` to `MILESTONE`,
     when the change is attempted directly, then the module rejects it with PRJ-E-032 and requires
     an approved change request.
  3. Given an inactive project type, when it is selected for a new project, then the module rejects
     it with PRJ-E-002.

#### PRJ-FR-003 — Build the work-breakdown structure

- **Priority:** Must
- **Actors:** Project Manager, Project Controller
- **Statement:** The module shall maintain a hierarchical work-breakdown structure for each project
  with a unique code per project, a parent node, a level, a roll-up method, and leaf status, and
  shall prevent cycles, orphan nodes, and duplicate codes.
- **Preconditions:** The project exists and is not `Closed`, `Cancelled`, or `Archived`.
- **Trigger:** Project planning or an approved scope change.
- **Outcome:** A `WbsNode` hierarchy exists with a single root, unique codes, and at least one leaf
  node capable of receiving tasks, budget, and cost.
- **Rules:** PRJ-BR-004, PRJ-BR-005
- **Acceptance criteria:**
  1. Given a project with a root node `1`, when a child node `1.1` and a grandchild `1.1.1` are
     added, then both nodes exist with levels 2 and 3 and the root's roll-up equals the sum of its
     children when the roll-up method is `SUM`.
  2. Given an existing code `1.1` in the same project, when another node with code `1.1` is created,
     then the module rejects it with PRJ-E-004.
  3. Given a parent node from another project or a parent that would create a cycle, when the node is
     saved, then the module rejects it with PRJ-E-003 and leaves the hierarchy unchanged.

#### PRJ-FR-004 — Maintain the project calendar

- **Priority:** Must
- **Actors:** Project Manager, Data Steward
- **Statement:** The module shall apply an effective-dated project calendar with working days,
  holidays, standard hours per day, and time zone, and shall calculate task dates in working days
  rather than calendar days.
- **Preconditions:** The calendar is active and effective for the project start date.
- **Trigger:** Project registration, calendar change, or schedule recalculation.
- **Outcome:** The project references one calendar; every task duration and dependency lag is
  interpreted in that calendar's working days; calendar changes do not rewrite approved schedule
  history.
- **Rules:** PRJ-BR-005, PRJ-CALC-001
- **Acceptance criteria:**
  1. Given a Monday-to-Friday calendar with eight standard hours and no holidays, when a five-day
     task starts on Monday 2026-01-05, then its planned finish is Friday 2026-01-09 and its effort
     at 100 percent allocation is 40.0000 hours.
  2. Given the same calendar with 2026-01-07 declared a holiday, when the five-day task starts on
     2026-01-05, then its planned finish is Monday 2026-01-12.
  3. Given a project whose calendar is inactive at the planned start date, when the project is
     submitted for approval, then the module rejects it with PRJ-E-002.

#### PRJ-FR-005 — Assign the project team and roles

- **Priority:** Must
- **Actors:** Project Manager, Resource Manager
- **Statement:** The module shall record the project manager, project controller, timesheet
  approvers, billing specialist, and team members with effective dates, and shall enforce that no
  actor approves their own time, change request, or recognition.
- **Preconditions:** The project exists; each employee is active in the local employee view.
- **Trigger:** Project approval, staffing change, or assignment change.
- **Outcome:** A project team exists with role assignments and effective dates; approval routing uses
  the team roles; a person may hold more than one role but may not approve their own submission.
- **Rules:** PRJ-BR-006, PRJ-BR-017, PRJ-BR-028
- **Acceptance criteria:**
  1. Given an active project, when a project manager, controller, and two timesheet approvers are
     assigned, then all four role records exist with effective dates and the project remains
     `Approved` or `Active`.
  2. Given a project manager who is also the only timesheet approver, when that manager submits a
     timesheet, then approval by the same person is rejected with PRJ-E-012.
  3. Given an employee whose employment status is `Terminated`, when the employee is assigned to the
     project, then the module rejects the assignment with PRJ-E-028.

#### PRJ-FR-006 — Manage the project lifecycle status

- **Priority:** Must
- **Actors:** Project Director, Project Manager, Finance Manager
- **Statement:** The module shall enforce the project lifecycle transitions in PRJ-SM-001, including
  submission, approval, activation, hold, resume, closure, cancellation, reopen, and archive, and
  shall block business transactions that are not permitted in the current status.
- **Preconditions:** The project exists; the actor holds the authority for the requested transition.
- **Trigger:** A lifecycle decision by an authorized actor or an automatic closure condition.
- **Outcome:** The project status changes with actor, timestamp, reason, and prior status recorded;
  dependent capabilities are enabled or blocked according to the new status.
- **Rules:** PRJ-BR-007, PRJ-BR-008, PRJ-BR-030
- **Acceptance criteria:**
  1. Given a `Draft` project with complete approval data, when it is submitted and approved by an
     authorized actor, then it moves to `Approved` and then to `Active` only after an approved budget
     version and an approved billing plan exist.
  2. Given an `Active` project, when it is placed `OnHold`, then new timesheet lines, cost actuals,
     commitments, and billing requests are rejected until it is resumed.
  3. Given a `Closing` project with an open checklist item, when closure is attempted, then the
     module rejects it with PRJ-E-033.

### 3.2 Tasks, Dependencies, and Milestones

#### PRJ-FR-007 — Create and estimate a task

- **Priority:** Must
- **Actors:** Project Manager, Team Member
- **Statement:** The module shall record a task with a work-breakdown node, unique code, name,
  duration in working days, effort hours, planned start and finish, assignee, billable flag, and
  status, and shall require the planned dates to fall inside the project's approved date range.
- **Preconditions:** The project is `Approved` or `Active`; the work-breakdown node is an active leaf.
- **Trigger:** Project planning, scope change, or schedule revision.
- **Outcome:** A `Task` exists in status `Planned` with duration, effort, and dates; the project
  schedule is marked for recalculation.
- **Rules:** PRJ-BR-010, PRJ-BR-012, PRJ-CALC-001
- **Acceptance criteria:**
  1. Given an active project starting 2026-01-05, when a task with five working days and 40.0000
     effort hours is created under a leaf node, then the task exists in status `Planned` and its
     planned finish is 2026-01-09.
  2. Given a task planned to finish after the project's planned finish date, when it is saved, then
     the module rejects it with PRJ-E-006.
  3. Given a task duration of zero and a milestone flag not set, when it is saved, then the module
     rejects it with PRJ-E-002.

#### PRJ-FR-008 — Link task dependencies

- **Priority:** Must
- **Actors:** Project Manager
- **Statement:** The module shall record finish-to-start, start-to-start, finish-to-finish, and
  start-to-finish dependencies between tasks in the same project with a lag in working days, and
  shall reject self-links, cross-project links, and dependency cycles.
- **Preconditions:** Both tasks exist in the same project and are not `Cancelled`.
- **Trigger:** Schedule planning or an approved schedule change.
- **Outcome:** A `TaskDependency` exists in status `Active`; the dependency graph remains acyclic; the
  schedule is marked for recalculation.
- **Rules:** PRJ-BR-011, PRJ-ALG-001
- **Acceptance criteria:**
  1. Given tasks A and B in the same project, when a finish-to-start dependency with a lag of two
     working days is created, then the dependency exists and B cannot start earlier than two working
     days after A finishes.
  2. Given tasks A and B, when A depends on B and B depends on A, then the module rejects the second
     link with PRJ-E-005 and preserves the first link.
  3. Given a task in another project, when a dependency is attempted, then the module rejects it with
     PRJ-E-005.

#### PRJ-FR-009 — Schedule tasks and detect the critical path

- **Priority:** Must
- **Actors:** Project Manager, Project Controller
- **Statement:** The module shall perform a forward and backward scheduling pass across the
  dependency network using the project calendar, calculate early and late dates, total float, and
  the critical path, and shall identify every task whose total float is zero.
- **Preconditions:** The project has a calendar, tasks with durations, and an acyclic dependency
  network.
- **Trigger:** Task creation, duration change, dependency change, calendar change, or an explicit
  schedule recalculation.
- **Outcome:** Each task has early start, early finish, late start, late finish, total float, and a
  critical-path flag; the project forecast finish is the maximum early finish.
- **Rules:** PRJ-BR-011, PRJ-CALC-001, PRJ-ALG-001
- **Acceptance criteria:**
  1. Given a Monday-to-Friday calendar, project start 2026-01-05, task A lasting five days, task B
     lasting three days with finish-to-start after A, task C lasting four days with start-to-start
     after A plus two days, and task D lasting two days with finish-to-start after B and C, when the
     schedule is calculated, then A is 2026-01-05 to 2026-01-09, B is 2026-01-12 to 2026-01-14,
     C is 2026-01-07 to 2026-01-12, D is 2026-01-15 to 2026-01-16, and the critical path is A, B, D.
  2. Given the same network, when float is calculated, then task C has two working days of total
     float and tasks A, B, and D have zero float.
  3. Given a dependency cycle introduced by a schedule change, when recalculation is attempted, then
     the module rejects it with PRJ-E-005 and retains the last valid schedule.

#### PRJ-FR-010 — Track task progress and completion

- **Priority:** Must
- **Actors:** Project Manager, Team Member
- **Statement:** The module shall record task progress as percent complete, remaining effort, actual
  start, and actual finish, and shall require 100 percent complete and an actual finish date before
  a task can be marked `Completed`.
- **Preconditions:** The task is `Planned`, `Ready`, `InProgress`, or `Blocked`.
- **Trigger:** Progress report, timesheet approval, or task completion decision.
- **Outcome:** The task progress, remaining effort, and actual dates are updated; successor
  scheduling is recalculated; a completed task emits a completion event.
- **Rules:** PRJ-BR-012, PRJ-BR-030
- **Acceptance criteria:**
  1. Given a task with 40.0000 effort hours, when progress of 50 percent is recorded with 20.0000
     remaining hours, then the task remains `InProgress` and the percent complete is 50.00.
  2. Given a task at 90 percent complete with no actual finish date, when completion is requested,
     then the module rejects it with PRJ-E-002.
  3. Given a project in status `Closed`, when progress is recorded, then the module rejects it with
     PRJ-E-033.

#### PRJ-FR-011 — Define and accept a milestone

- **Priority:** Must
- **Actors:** Project Manager, Customer Representative
- **Statement:** The module shall record a milestone with a planned date, acceptance criteria,
  optional billing amount, acceptance evidence, and acceptance actor, and shall permit billing for
  the milestone only after it is in status `Accepted`.
- **Preconditions:** The project is `Approved` or `Active`; the milestone planned date is on or after
  the project start date.
- **Trigger:** Contract milestone definition or delivery of the milestone deliverable.
- **Outcome:** A `Milestone` exists; acceptance records the accepting actor, timestamp, evidence
  reference, and status `Accepted`; a billing event becomes eligible.
- **Rules:** PRJ-BR-013, PRJ-BR-027
- **Acceptance criteria:**
  1. Given a project starting 2026-01-05, when a milestone with planned date 2026-02-27 and an
     acceptance criterion is created, then the milestone exists in status `Planned`.
  2. Given a milestone with no acceptance evidence, when acceptance is attempted, then the module
     rejects it with PRJ-E-026.
  3. Given a milestone in status `Achieved`, when a billing request is prepared, then the module
     rejects it with PRJ-E-020 until the milestone is `Accepted`.

#### PRJ-FR-012 — Assign resources to project and task

- **Priority:** Must
- **Actors:** Project Manager, Resource Manager
- **Statement:** The module shall assign an employee to a project or task with a role, allocation
  percentage, planned hours, effective dates, cost rate, bill rate, and currency, and shall check
  the assignment against the employee's available capacity and the project's rate policy.
- **Preconditions:** The employee is active; the project is `Approved` or `Active`; a cost rate is
  effective for the assignment start date.
- **Trigger:** Staffing decision or resource plan.
- **Outcome:** A `ProjectAssignment` exists in status `Planned` or `Active`; the employee's capacity
  and the project's planned hours are updated; an overallocation requires an approved exception.
- **Rules:** PRJ-BR-014, PRJ-BR-025, PRJ-CALC-007
- **Acceptance criteria:**
  1. Given an employee with 160 available hours in a month, when a 50 percent assignment for 80
     planned hours is created, then the assignment exists and the employee's remaining capacity is
     80 hours.
  2. Given an employee already assigned at 100 percent for the same period, when a further 20 percent
     assignment is created without approval, then the module rejects it with PRJ-E-008.
  3. Given an employee with no effective cost rate, when the assignment is saved, then the module
     rejects it with PRJ-E-034.

---

### 3.3 Timesheets and Time Capture

#### PRJ-FR-013 — Configure the timesheet policy by project

- **Priority:** Must
- **Actors:** Project Manager, Data Steward
- **Statement:** The module shall apply an effective-dated timesheet policy per project that defines
  the period frequency, submission deadline, approval route, default billable flag, maximum daily
  and weekly hours, required task coding, and allowed activities.
- **Preconditions:** The project exists; a policy template is active; the policy effective date is
  within the project date range.
- **Trigger:** Project activation or an approved policy change.
- **Outcome:** A timesheet policy is attached to the project; new timesheets inherit the period,
  deadline, approval route, and validation limits.
- **Rules:** PRJ-BR-015, PRJ-BR-016, PRJ-BR-020
- **Acceptance criteria:**
  1. Given a project with a weekly period starting Monday and a submission deadline of two working
     days after period end, when a team member opens the period, then the period start is Monday,
     the period end is Sunday, and the deadline is Tuesday 23:59 in the project time zone.
  2. Given a policy with a maximum of 12.0000 hours per day, when a line would take a work date to
     12.5000 hours, then the module rejects it with PRJ-E-010.
  3. Given a timesheet period whose accounting period is locked, when a timesheet is submitted, then
     the module rejects it with PRJ-E-009.

#### PRJ-FR-014 — Capture time against project and task

- **Priority:** Must
- **Actors:** Team Member, Project Manager
- **Statement:** The module shall record a timesheet line with work date, project, task, activity,
  hours, billable flag, note, and optional evidence, and shall validate that the employee is assigned
  to the project, the task belongs to the project, and the date is inside the project date range.
- **Preconditions:** The timesheet is `Draft` or `Rejected`; the project is `Active`; the employee has
  an active assignment.
- **Trigger:** Daily or period time capture by the employee.
- **Outcome:** A `TimesheetLine` exists in the timesheet with snapshotted cost rate and, when
  billable, bill rate; the timesheet totals are recalculated.
- **Rules:** PRJ-BR-016, PRJ-BR-025
- **Acceptance criteria:**
  1. Given an active assignment with a cost rate of 25.00 USD per hour and a bill rate of 85.00 USD
     per hour, when six hours are captured on 2026-01-06 against an assigned task, then the line
     exists with 6.0000 hours, 25.00 cost rate, 85.00 bill rate, and USD currency.
  2. Given an identical date, project, task, and activity already captured, when a second identical
     line is added, then the module rejects it with PRJ-E-011.
  3. Given a task that is not assigned to the employee and no approved team-level assignment, when
     time is captured against it, then the module rejects it with PRJ-E-014.

#### PRJ-FR-015 — Validate and submit a timesheet

- **Priority:** Must
- **Actors:** Team Member
- **Statement:** The module shall validate that a timesheet has at least one line, that daily and
  weekly hours are within policy, that every line has a valid project and task, and that the period is
  open, and shall submit the timesheet for approval only when all validations pass.
- **Preconditions:** The timesheet is `Draft` or `Rejected`; the employee is active; the period is
  open.
- **Trigger:** Employee submission at the end of the period or an earlier submission.
- **Outcome:** The timesheet moves to `Submitted`, records the submission timestamp, and raises an
  approval request to the configured approver.
- **Rules:** PRJ-BR-015, PRJ-BR-016, PRJ-BR-017
- **Acceptance criteria:**
  1. Given a weekly timesheet with 40.0000 total hours and 32.0000 billable hours, when it is
     submitted before the deadline, then it moves to `Submitted` and the approver is notified.
  2. Given a timesheet with no lines, when submission is attempted, then the module rejects it with
     PRJ-E-036.
  3. Given a timesheet with 41.0000 hours on one work date, when submission is attempted, then the
     module rejects it with PRJ-E-010 and keeps the timesheet in `Draft`.

#### PRJ-FR-016 — Approve or reject a timesheet

- **Priority:** Must
- **Actors:** Timesheet Approver, Project Manager
- **Statement:** The module shall approve or reject a submitted timesheet, shall record the approver,
  timestamp, decision, and reason, and shall create labor cost actuals and billable-time evidence on
  approval.
- **Preconditions:** The timesheet is `Submitted`; the approver is authorized for the project and is
  not the employee.
- **Trigger:** Approval decision by the configured approver.
- **Outcome:** On approval, the timesheet becomes `Approved`, its lines become immutable, labor cost
  actuals are created at the snapshotted cost rate, billable time is released for billing, and
  `evt.prj.timesheet.approved` is emitted. On rejection, the timesheet becomes `Rejected` with a
  reason and may be corrected.
- **Rules:** PRJ-BR-017, PRJ-BR-018, PRJ-ALG-002
- **Acceptance criteria:**
  1. Given a submitted timesheet with 40.0000 hours at a cost rate of 25.00 USD, when an authorized
     approver approves it, then the timesheet is `Approved`, a labor cost actual of 1,000.00 USD is
     created, and the approver and timestamp are recorded.
  2. Given a timesheet submitted by the approver, when the approver attempts to approve it, then the
     module rejects the approval with PRJ-E-012.
  3. Given a timesheet for a period that became locked after submission, when approval is attempted,
     then the module rejects it with PRJ-E-009 and leaves it `Submitted`.

#### PRJ-FR-017 — Correct an approved timesheet

- **Priority:** Must
- **Actors:** Team Member, Timesheet Approver, Project Controller
- **Statement:** The module shall correct approved or locked time only through a linked adjustment
  timesheet that states the original timesheet, the corrected hours, the reason, and the cost and
  billing effect, and shall never edit the approved original.
- **Preconditions:** The original timesheet is `Approved` or `Locked`; the correction is within the
  configured correction window or has approved late-correction authority.
- **Trigger:** Discovered time error, dispute, or audit finding.
- **Outcome:** An adjustment timesheet exists in `Draft` or `Submitted` with a link to the original;
  the original remains unchanged; the net hours and cost are recalculated; a billing adjustment
  reference is recorded when the original time was already billed.
- **Rules:** PRJ-BR-018, PRJ-BR-020
- **Acceptance criteria:**
  1. Given an approved timesheet with 40.0000 hours, when an adjustment of positive 2.0000 hours is
     approved, then the employee's net time for the period is 42.0000 hours and the original
     timesheet still shows 40.0000 hours.
  2. Given an approved timesheet with no correction reason, when a correction is attempted, then the
     module rejects it with PRJ-E-036.
  3. Given time that was already included in an accepted billing request, when a negative correction
     is approved, then the module records a billing adjustment reference, retains the prior billing
     reference, and requires ACR to issue a credit note.

#### PRJ-FR-018 — Import approved time from TNA

- **Priority:** Should
- **Actors:** Project Controller, Time and Attendance Administrator
- **Statement:** The module shall consume approved time from TNA, map the employee, project, and task
  codes to local records, create timesheet evidence with source `TNA`, and reject entries
  whose project or task mapping is unknown.
- **Preconditions:** The TNA interface is available; the employee, project, and task mappings are
  active; the target period is open.
- **Trigger:** `evt.tna.timesheet.approved` or a scheduled TNA synchronization.
- **Outcome:** Timesheet evidence exists with source `TNA`, the TNA timesheet identifier, the source
  hash, and the approved hours; a replay of the same TNA identifier creates no duplicate.
- **Rules:** PRJ-BR-019, PRJ-BR-025
- **Interfaces:** EXT-PRJ-TNA-01
- **Acceptance criteria:**
  1. Given an approved TNA timesheet with 10 entries and 38.5000 hours, when it is imported, then 10
     local time entries exist with source `TNA` and total 38.5000 hours.
  2. Given the same TNA timesheet identifier, when the import is replayed, then the module returns the
     original result and creates no duplicate entries.
  3. Given a TNA entry whose project code is not mapped, when the import runs, then the entry is
     rejected with PRJ-E-017 and the remaining entries are imported.

#### PRJ-FR-019 — Lock time for billing and period close

- **Priority:** Must
- **Actors:** Project Controller, Finance Manager
- **Statement:** The module shall lock approved time for a project and period when billing is
  requested or when the accounting period closes, and shall reject any change to locked time except
  through an approved adjustment.
- **Preconditions:** The time is approved; the billing request or period close is authorized.
- **Trigger:** Billing request submission, period close, or an explicit time-lock decision.
- **Outcome:** The timesheet status becomes `Locked`; the locked hours and amounts are immutable; the
  lock actor, timestamp, and reason are recorded.
- **Rules:** PRJ-BR-020, PRJ-BR-027
- **Acceptance criteria:**
  1. Given approved time for January 2026, when the January billing request is submitted, then all
     included timesheets become `Locked` and their hours cannot be edited.
  2. Given a locked timesheet, when a late correction is captured directly, then the module rejects
     it with PRJ-E-009 and requires an adjustment.
  3. Given a locked timesheet, when an authorized Finance Manager unlocks it with a reason, then the
     unlock is recorded and the timesheet returns to `Approved`.

### 3.4 Budgets, Commitments, and Cost

#### PRJ-FR-020 — Create and approve a budget version

- **Priority:** Must
- **Actors:** Project Controller, Finance Manager
- **Statement:** The module shall create a budget version with lines by work-breakdown node and cost
  category, a contingency amount, a version number, a basis, and an effective date, and shall require
  approval before the version can control commitments, cost, or billing.
- **Preconditions:** The project is `Approved` or `Active`; the work-breakdown nodes are active; the
  budget currency equals the project contract currency.
- **Trigger:** Project baseline, annual budget, or an approved change request.
- **Outcome:** A `BudgetVersion` exists in status `Draft`, `Submitted`, or `Approved`; approval
  supersedes the prior approved version; the current budget total is available to commitment control.
- **Rules:** PRJ-BR-021, PRJ-BR-029, PRJ-CALC-009
- **Acceptance criteria:**
  1. Given a project with a 500,000.00 USD contract value, when a budget version with 400,000.00 USD
     of lines and 20,000.00 USD of contingency is approved, then the version total is 420,000.00 USD
     and the version is current.
  2. Given an unapproved budget version, when a commitment is recorded against it, then the module
     rejects the commitment with PRJ-E-015.
  3. Given an approved version, when a revised version is approved, then the prior version becomes
     `Superseded` and both versions remain available for audit.

#### PRJ-FR-021 — Record and consume a project commitment

- **Priority:** Must
- **Actors:** Project Controller, Project Manager
- **Statement:** The module shall record a commitment with a project, work-breakdown node, supplier
  or contract reference, committed amount, validity period, and control mode, and shall consume the
  commitment when the matching actual cost or supplier invoice is recorded.
- **Preconditions:** The project is `Active`; the budget version is approved; the work-breakdown node
  is active.
- **Trigger:** Signature of a subcontract, issue of a purchase commitment, or an approved project
  obligation.
- **Outcome:** A `ProjectCommitment` exists in status `Open`; the available amount is committed minus
  consumed; the project's available budget is reduced; a commitment above the available budget is
  blocked, warned, or allowed according to the configured control mode.
- **Rules:** PRJ-BR-022, PRJ-CALC-010
- **Acceptance criteria:**
  1. Given a commitment of 50,000.00 USD and consumption of 32,500.00 USD, when the commitment is
     reviewed, then the available amount is 17,500.00 USD and the status is `PartiallyConsumed`.
  2. Given a budget line with 10,000.00 USD available and a control mode of `BLOCK`, when a
     12,000.00 USD commitment is recorded, then the module rejects it with PRJ-E-016.
  3. Given an open commitment with no consumption, when it is cancelled with approval, then the
     available amount returns to the budget and the status becomes `Cancelled`.

#### PRJ-FR-022 — Capture project actual cost

- **Priority:** Must
- **Actors:** Project Controller, Project Accountant
- **Statement:** The module shall record actual cost from approved time, EXP expense claims, GNL
  ledger cost, approved allocation, or manual accrual, with project, work-breakdown node, cost
  category, source document, amount, work date, posting date, billable flag, and dimensions.
- **Preconditions:** The project is `Active` or `Closing`; the work-breakdown node is active; the
  source document is approved or the manual accrual is authorized.
- **Trigger:** Timesheet approval, expense approval, ledger cost sync, allocation run, or accrual
  decision.
- **Outcome:** A `CostActual` exists in status `Active`; the project actual cost and budget
  consumption are updated; a duplicate source document and line is rejected.
- **Rules:** PRJ-BR-023, PRJ-BR-034
- **Interfaces:** EXT-PRJ-EXP-01, EXT-PRJ-GNL-01
- **Acceptance criteria:**
  1. Given an approved expense claim line of 250.00 USD coded to a project and work-breakdown node,
     when it is imported, then a `CostActual` exists with source `EXPENSE`, amount 250.00 USD, and
     cost category from the claim.
  2. Given an actual cost without a work-breakdown node, when it is recorded, then the module rejects
     it with PRJ-E-017.
  3. Given an actual cost in EUR for a USD project, when it is recorded, then the module rejects it
     with PRJ-E-025.

#### PRJ-FR-023 — Apply a cost allocation rule

- **Priority:** Must
- **Actors:** Project Controller, Finance Manager
- **Statement:** The module shall allocate a shared cost pool to projects or work-breakdown nodes by
  a defined driver (direct cost, labor hours, revenue, headcount, or manual percentage), shall round
  each target amount to the currency minor unit, and shall assign the rounding residual so that the
  allocated total equals the source pool exactly.
- **Preconditions:** The rule is active and effective for the allocation date; every target has a
  positive driver weight; the source pool amount is known.
- **Trigger:** Period-end allocation run or an approved cost reallocation.
- **Outcome:** One `CostActual` per target with source `ALLOCATION`; the allocated total equals the
  source pool; the rule, driver values, and residual are recorded.
- **Rules:** PRJ-BR-024, PRJ-CALC-008, PRJ-ALG-005
- **Acceptance criteria:**
  1. Given a 12,000.00 USD pool allocated by labor hours of 1,200, 800, and 1,000, when the
     allocation runs, then the targets receive 4,800.00, 3,200.00, and 4,000.00 USD.
  2. Given a 10,000.00 USD pool allocated equally across three targets, when the allocation runs,
     then the targets receive 3,333.33, 3,333.33, and 3,333.34 USD and the total is 10,000.00 USD.
  3. Given a driver with zero total weight, when the allocation runs, then the module rejects it with
     PRJ-E-035.

#### PRJ-FR-024 — Import project expenses from EXP

- **Priority:** Should
- **Actors:** Project Controller, Project Accountant
- **Statement:** The module shall consume approved, project-coded expense claim lines from EXP,
  validate the project, task, cost category, currency, and billable flag, and create project actual
  cost without duplicating an already imported claim line.
- **Preconditions:** The EXP interface is available; the project is `Active`; the claim line is
  approved.
- **Trigger:** `evt.exp.claim.approved` or a scheduled expense synchronization.
- **Outcome:** A `CostActual` with source `EXPENSE`, the claim and line identifiers, the receipt
  reference, and the approved amount; a replay is idempotent.
- **Rules:** PRJ-BR-023, PRJ-BR-034
- **Interfaces:** EXT-PRJ-EXP-01
- **Acceptance criteria:**
  1. Given an approved claim line of 480.00 AED coded to a project, when it is imported into an AED
     project, then the actual cost is 480.00 AED and the receipt reference is stored.
  2. Given the same claim and line, when the import is replayed, then no second actual cost is
     created.
  3. Given an approved claim line with no project coding, when it is imported, then the module
     rejects it with PRJ-E-017.

#### PRJ-FR-025 — Maintain resource cost and bill rates

- **Priority:** Must
- **Actors:** Data Steward, Project Controller, Billing Specialist
- **Statement:** The module shall maintain effective-dated cost rates and bill rates by employee,
  role, project, and currency, shall snapshot the applicable rates onto each timesheet line and
  assignment, and shall not retroactively change a rate already used in approved time or billing.
- **Preconditions:** The employee and role exist; the rate effective date is within the assignment
  period; the actor holds the rate-maintenance capability.
- **Trigger:** Annual rate review, contract rate change, promotion, or project staffing.
- **Outcome:** A rate record exists with effective dates; new assignments and timesheet lines use the
  new rate; approved historical lines keep their snapshot.
- **Rules:** PRJ-BR-025
- **Acceptance criteria:**
  1. Given an employee with a cost rate of 25.00 USD and a bill rate of 85.00 USD effective
     2026-01-01, when time is captured on 2026-01-06, then both rates are snapshotted on the line.
  2. Given an approved timesheet with a snapshotted bill rate of 85.00 USD, when the rate table is
     changed to 95.00 USD effective 2026-02-01, then the January line remains at 85.00 USD.
  3. Given an assignment start date with no effective cost rate, when the assignment is saved, then
     the module rejects it with PRJ-E-034.

---

### 3.5 Billing and Revenue

#### PRJ-FR-026 — Determine the billing method

- **Priority:** Must
- **Actors:** Project Manager, Billing Specialist, Finance Manager
- **Statement:** The module shall determine one billing method for each project from the approved
  contract: time and materials, fixed fee, milestone, or retainer, and shall derive the billing plan
  structure, eligible basis, retention treatment, and invoice destination from that method.
- **Preconditions:** The project is `Approved`; the contract value and currency are recorded; the
  project type or contract supplies a billing method.
- **Trigger:** Project approval or an approved change request that changes the contract basis.
- **Outcome:** The project and its `BillingPlan` carry one billing method; the billing plan contains
  at least one billing line; the method is recorded with its approval evidence.
- **Rules:** PRJ-BR-009, PRJ-BR-026, PRJ-BR-027
- **Acceptance criteria:**
  1. Given a signed time-and-materials contract, when the project is approved, then the billing
     method is `TIME_AND_MATERIALS` and the billing plan allows period billing of approved billable
     time and reimbursable expenses.
  2. Given a fixed-fee contract with five equal installments, when the billing plan is approved, then
     the method is `FIXED_FEE` and five billing lines total the 500,000.00 USD contract value.
  3. Given a project with no billing method, when it is activated, then the module rejects activation
     with PRJ-E-019.

#### PRJ-FR-027 — Prepare time-and-materials billing

- **Priority:** Must
- **Actors:** Billing Specialist, Project Controller
- **Statement:** The module shall calculate a time-and-materials billing amount from approved
  billable hours multiplied by the snapshotted bill rate, plus approved reimbursable expenses, less
  discounts, less retention, and shall cap the cumulative billing at the contract value plus approved
  change orders.
- **Preconditions:** Approved billable time and approved reimbursable expenses exist for the billing
  period; the time is not already billed; the billing plan is active.
- **Trigger:** Period billing date or an on-demand billing request.
- **Outcome:** A billing request in `Draft` with time lines, expense lines, subtotal, retention, net
  amount, and contract-value check; the included time and expenses are marked as billed on
  submission.
- **Rules:** PRJ-BR-027, PRJ-CALC-003, PRJ-ALG-003
- **Acceptance criteria:**
  1. Given 120.0000 approved billable hours at 85.00 USD and 1,250.00 USD of approved reimbursable
     expenses, when the billing request is prepared with 10 percent retention, then the subtotal is
     11,450.00 USD, retention is 1,145.00 USD, and the net request is 10,305.00 USD.
  2. Given a contract value of 500,000.00 USD and prior certified billing of 495,000.00 USD, when a
     10,305.00 USD request is prepared, then the module rejects it with PRJ-E-021.
  3. Given the same time and expense already included in an accepted billing request, when another
     request is prepared, then the module rejects it with PRJ-E-027.

#### PRJ-FR-028 — Prepare fixed-fee and milestone billing

- **Priority:** Must
- **Actors:** Billing Specialist, Project Manager
- **Statement:** The module shall prepare fixed-fee billing from the approved installment schedule
  and milestone billing from an accepted milestone, and shall not release a milestone billing line
  before the milestone is accepted with evidence.
- **Preconditions:** The billing plan is active; the installment date is reached or the milestone is
  `Accepted`; the contract-value check passes.
- **Trigger:** Installment due date or milestone acceptance.
- **Outcome:** A billing request in `Draft` with the installment or milestone amount, retention, and
  evidence reference; the milestone becomes `Invoiced` when the request is accepted.
- **Rules:** PRJ-BR-013, PRJ-BR-027, PRJ-ALG-003
- **Acceptance criteria:**
  1. Given a fixed-fee plan with five installments of 100,000.00 USD, when the second installment is
     due, then a billing request for 100,000.00 USD less retention is prepared.
  2. Given an accepted milestone with a billing amount of 150,000.00 USD and 10 percent retention,
     when the request is prepared, then the request is 135,000.00 USD net of 15,000.00 USD retention.
  3. Given a milestone in status `Achieved` but not `Accepted`, when billing is prepared, then the
     module rejects it with PRJ-E-020.

#### PRJ-FR-029 — Manage retainer billing and drawdown

- **Priority:** Should
- **Actors:** Billing Specialist, Project Controller
- **Statement:** The module shall invoice a retainer at the configured period start, track the
  retainer balance, consume it by approved billable time or services at the contracted rate, and
  apply the configured treatment for unused retainer (carry forward, refund, or forfeit).
- **Preconditions:** The retainer billing plan is active; the retainer period is open; the drawdown
  rate is recorded.
- **Trigger:** Retainer period start, period end, or contract termination.
- **Outcome:** A retainer invoice request, a `RetainerBalance` record, drawdown consumption lines,
  and a period-end unused-balance treatment; the contract liability is updated.
- **Rules:** PRJ-BR-027, PRJ-ALG-003
- **Acceptance criteria:**
  1. Given a monthly retainer of 10,000.00 USD for 100 hours at 100.00 USD per hour, when 80.0000
     hours are approved in the month, then 8,000.00 USD is consumed and 2,000.00 USD remains unused.
  2. Given a carry-forward policy, when the month ends with 2,000.00 USD unused, then the balance is
     carried into the next period and no refund is issued.
  3. Given a refund policy, when the month ends with 2,000.00 USD unused, then a credit instruction
     for 2,000.00 USD is prepared for ACR.

#### PRJ-FR-030 — Submit a billing request to SAL or ACR

- **Priority:** Must
- **Actors:** Billing Specialist, Project Accountant
- **Statement:** The module shall submit an approved billing request to the configured destination,
  SAL for order-based invoicing or ACR for direct project invoicing, with the project, customer,
  contract reference, billing lines, retention, currency, and idempotency key, and shall record the
  destination response.
- **Preconditions:** The billing request is complete; the project is `Active` or `Closing`; the
  destination is configured; the accounting period for the invoice date is open.
- **Trigger:** Billing approval and destination submission.
- **Outcome:** The billing request moves to `Submitted`; the destination returns `Accepted` with an
  invoice reference or `Rejected` with a reason; the request is not sent twice.
- **Rules:** PRJ-BR-027, PRJ-BR-034
- **Interfaces:** EXT-PRJ-ACR-01, EXT-PRJ-SAL-01
- **Acceptance criteria:**
  1. Given a complete 10,305.00 USD billing request and an open period, when it is submitted to ACR,
     then ACR accepts it and returns an invoice reference; the request becomes `Accepted`.
  2. Given the same billing request idempotency key, when submission is replayed, then the module
     returns the original acceptance and does not create a second invoice request.
  3. Given a destination rejection for an invalid customer tax registration, when the rejection is
     received, then the request becomes `Rejected` with the reason and no invoice exists.

#### PRJ-FR-031 — Recognize revenue and cost of sales

- **Priority:** Must
- **Actors:** Project Accountant, Finance Manager
- **Statement:** The module shall recognize revenue and cost of sales for each project and period
  under the approved recognition method, compute cumulative and current amounts, calculate the
  contract asset or contract liability, and submit one recognition instruction to GNL for posting.
- **Preconditions:** The project is `Active` or `Closing`; an approved forecast exists for
  cost-to-cost recognition; the GNL period is open; the prior recognition is accepted or reversed.
- **Trigger:** Period-end recognition run or an approved revenue adjustment.
- **Outcome:** A `RevenueRecognition` record in status `Approved` and a recognition instruction to
  GNL; on acceptance, the peer journal reference is stored and `evt.prj.revenue.recognized` is
  emitted.
- **Rules:** PRJ-BR-032, PRJ-BR-033, PRJ-CALC-004, PRJ-ALG-004
- **Interfaces:** EXT-PRJ-GNL-02
- **Acceptance criteria:**
  1. Given a 500,000.00 USD contract, an EAC of 400,000.00 USD, cumulative actual cost of
     100,000.00 USD, and previously recognized revenue of 100,000.00 USD, when recognition runs,
     then the percentage of completion is 25.00 percent, cumulative revenue is 125,000.00 USD,
     current revenue is 25,000.00 USD, and current cost of sales is 20,000.00 USD for previously
     recognized cost of 80,000.00 USD.
  2. Given cumulative billing of 110,000.00 USD and cumulative revenue of 125,000.00 USD, when the
     contract position is calculated, then the contract asset is 15,000.00 USD and the contract
     liability is 0.00 USD.
  3. Given no approved forecast for a cost-to-cost project, when recognition runs, then the module
     rejects it with PRJ-E-023 and sends no instruction to GNL.

#### PRJ-FR-032 — Apply customer retention

- **Priority:** Must
- **Actors:** Billing Specialist, Project Accountant
- **Statement:** The module shall withhold the contract retention percentage from each certified
  billing amount, record the retention as a held balance with a release condition and due date, and
  release it only on the approved condition.
- **Preconditions:** The billing request is approved; the retention percentage is between zero and
  one hundred; the contract states the release condition.
- **Trigger:** Billing request approval, retention release decision, or project closure.
- **Outcome:** A `RetentionRecord` in status `Held`, `PartiallyReleased`, or `Released`; the billing
  net amount is reduced by the withheld amount; the release creates a billing adjustment or a
  separate release request.
- **Rules:** PRJ-BR-031, PRJ-CALC-006
- **Acceptance criteria:**
  1. Given a certified amount of 11,450.00 USD and a retention of 10 percent, when the billing
     request is approved, then 1,145.00 USD is withheld and the net request is 10,305.00 USD.
  2. Given a retention record of 1,145.00 USD and a release condition of final acceptance, when final
     acceptance is recorded, then the full 1,145.00 USD is released and the status becomes `Released`.
  3. Given a retention percentage of 110 percent, when the project is approved, then the module
     rejects it with PRJ-E-022.

### 3.6 Change Control

#### PRJ-FR-033 — Raise and approve a change request

- **Priority:** Must
- **Actors:** Project Manager, Project Director, Finance Manager
- **Statement:** The module shall record a change request with change type, description, reason,
  cost impact, schedule impact in days, contract-value impact, and proposed budget or method change,
  and shall require approval by an actor other than the requester before implementation.
- **Preconditions:** The project is `Active` or `Closing`; the change is within the actor's authority
  or is escalated to the required approver.
- **Trigger:** Customer change order, scope discovery, schedule slip, cost overrun, or contract
  variation.
- **Outcome:** A `ChangeRequest` exists in `Draft`, `Submitted`, `Approved`, `Rejected`, or
  `Implemented`; approval evidence is stored; an approved change may create a budget version or
  contract-value revision.
- **Rules:** PRJ-BR-028, PRJ-BR-036
- **Acceptance criteria:**
  1. Given an active project, when a scope change with a 25,000.00 USD cost impact and a 10-day
     schedule impact is approved, then the change request is `Approved` and may be implemented.
  2. Given a change request submitted by the Project Manager, when the same person attempts to
     approve it, then the module rejects the approval with PRJ-E-012.
  3. Given an approval above the actor's delegated threshold, when approval is attempted, then the
     module rejects it with PRJ-E-030 and routes it to the authorized approver.

#### PRJ-FR-034 — Revise budget and contract value after change approval

- **Priority:** Must
- **Actors:** Project Controller, Finance Manager
- **Statement:** The module shall implement an approved change by creating a new budget version
  and, where the contract changed, a new contract value, shall link both to the change request, and
  shall supersede the prior approved budget version without editing it.
- **Preconditions:** The change request is `Approved`; the new budget currency equals the project
  contract currency; the revised contract value is documented.
- **Trigger:** Implementation of an approved change request.
- **Outcome:** A new `BudgetVersion` in status `Approved` with basis `CHANGE`, a revised project
  contract value, a link to the change request, and status `Implemented` on the change request.
- **Rules:** PRJ-BR-028, PRJ-BR-029
- **Acceptance criteria:**
  1. Given an approved change with a 25,000.00 USD cost increase, when it is implemented, then a new
     budget version totals 445,000.00 USD against the prior 420,000.00 USD, and the prior version is
     `Superseded`.
  2. Given the same approved change and a contract-value increase of 25,000.00 USD, when it is
     implemented, then the project contract value becomes 525,000.00 USD and the change request is
     `Implemented`.
  3. Given an unapproved change request, when a budget revision is attempted, then the module rejects
     it with PRJ-E-032.

### 3.7 Profitability, Forecasting, and Resources

#### PRJ-FR-035 — Calculate project profitability

- **Priority:** Must
- **Actors:** Project Controller, Finance Manager
- **Statement:** The module shall calculate project revenue, cost, gross profit, and gross margin by
  project, period, work-breakdown node, and cost category, using recognized revenue and actual cost
  in the project contract currency.
- **Preconditions:** Revenue recognition and actual cost are available for the period; the project
  currency and the reporting currency are known.
- **Trigger:** Period-end close, management review, or an on-demand profitability inquiry.
- **Outcome:** A profitability result with revenue, cost, profit, margin percentage, budget
  comparison, and prior-period comparison; the result is reproducible from the underlying records.
- **Rules:** PRJ-CALC-005
- **Acceptance criteria:**
  1. Given recognized revenue of 125,000.00 USD and actual cost of 100,000.00 USD, when profitability
     is calculated, then gross profit is 25,000.00 USD and gross margin is 20.00 percent.
  2. Given a budget of 420,000.00 USD and an EAC of 380,000.00 USD, when profitability is calculated,
     then the forecast profit at completion is 120,000.00 USD and the forecast margin is 24.00 percent.
  3. Given a work-breakdown node with cost but no revenue, when profitability is calculated, then the
     node shows a negative margin and the project total remains the sum of its nodes.

#### PRJ-FR-036 — Forecast estimate at completion

- **Priority:** Must
- **Actors:** Project Controller, Project Manager, Finance Manager
- **Statement:** The module shall create a forecast version with actual cost, estimate to complete,
  estimate at completion, percent complete, forecast margin, and as-of date, and shall require
  approval before the forecast is used for revenue recognition.
- **Preconditions:** Actual cost is current; the project is `Active` or `Closing`; the forecast as-of
  date is within the project.
- **Trigger:** Monthly forecast cycle, significant scope change, or a recognition review.
- **Outcome:** A `ProjectForecast` in status `Draft`, `Approved`, or `Superseded`; the approved
  forecast becomes current; recognition uses only the approved current forecast.
- **Rules:** PRJ-BR-032, PRJ-CALC-010, PRJ-ALG-006
- **Acceptance criteria:**
  1. Given actual cost of 100,000.00 USD and an estimate to complete of 280,000.00 USD, when the
     forecast is approved, then the EAC is 380,000.00 USD and the forecast margin against a
     500,000.00 USD contract is 24.00 percent.
  2. Given an EAC below the actual cost to date, when the forecast is submitted, then the module
     rejects it with PRJ-E-002.
  3. Given a forecast older than the configured freshness limit, when recognition is attempted, then
     the module rejects it with PRJ-E-029 until a current forecast is approved.

#### PRJ-FR-037 — Plan resources and capacity

- **Priority:** Must
- **Actors:** Resource Manager, Project Manager
- **Statement:** The module shall create a resource plan by project, role, employee, and period with
  planned hours, allocation percentage, and full-time-equivalent demand, and shall compare demand
  with available capacity to identify gaps and overallocation.
- **Preconditions:** Projects are `Approved` or `Active`; roles and employees are active; the planning
  period is open.
- **Trigger:** Portfolio planning, project staffing, or a monthly resource review.
- **Outcome:** A resource plan with demand, supply, gap, and utilization by period; an overallocated
  employee or role is flagged; the plan may be approved as the staffing baseline.
- **Rules:** PRJ-BR-014, PRJ-CALC-007
- **Acceptance criteria:**
  1. Given a role with 1,000 available hours and 1,200 planned hours in a quarter, when the resource
     plan is calculated, then the demand is 1,200 hours, the supply is 1,000 hours, and the gap is
     200 hours.
  2. Given a planning period of 160 hours per full-time equivalent, when 1,200 hours of demand are
     planned, then the demand is 7.50 full-time equivalents.
  3. Given an employee assigned above 100 percent in the same period, when the plan is approved, then
     the module rejects it with PRJ-E-008 unless an approved overallocation exception exists.

#### PRJ-FR-038 — Calculate utilization

- **Priority:** Should
- **Actors:** Resource Manager, Project Controller
- **Statement:** The module shall calculate utilization as billable approved hours divided by
  available working hours for an employee, role, or project in a period, and shall report utilization
  against the configured target.
- **Preconditions:** Approved time and the project calendar are available for the period; the
  employee's available hours are recorded.
- **Trigger:** Monthly utilization review or an on-demand inquiry.
- **Outcome:** A utilization result with billable hours, available hours, utilization percentage,
  target, variance, and non-billable breakdown.
- **Rules:** PRJ-CALC-007
- **Acceptance criteria:**
  1. Given 1,240.0000 billable hours and 1,600.0000 available hours in a period, when utilization is
     calculated, then utilization is 77.50 percent.
  2. Given a target of 80.00 percent, when the result is 77.50 percent, then the variance is negative
     2.50 percentage points.
  3. Given 120.0000 non-billable training hours, when utilization is calculated, then those hours
     reduce available project hours and do not count as billable.

### 3.8 Closure, Documents, and Audit

#### PRJ-FR-039 — Close a project

- **Priority:** Must
- **Actors:** Project Director, Project Manager, Project Accountant
- **Statement:** The module shall close a project only after a closure checklist confirms that all
  tasks are completed or cancelled, all milestones are accepted or cancelled, all timesheets are
  approved or locked, all cost is posted or accrued, final billing is issued, retention is decided,
  and required documents are present.
- **Preconditions:** The project is `Active` or `Closing`; the closure checklist is complete; the
  actor holds closure authority.
- **Trigger:** Completion of project scope and final customer acceptance.
- **Outcome:** A `ProjectClosure` in status `Closed`, the project in status `Closed`, a final cost,
  revenue, and billing summary, a retention decision, an evidence hash, and
  `evt.prj.project.closed`.
- **Rules:** PRJ-BR-030, PRJ-ALG-007
- **Acceptance criteria:**
  1. Given a project with all checklist items passing, when closure is approved, then the project is
     `Closed`, the final cost and revenue are recorded, and the closure evidence hash is stored.
  2. Given an accepted milestone that has not been invoiced, when closure is attempted, then the
     module rejects it with PRJ-E-033 until the milestone is invoiced or cancelled.
  3. Given a closed project, when a new cost or billing request is attempted, then the module rejects
     it with PRJ-E-033.

#### PRJ-FR-040 — Release retention on closure

- **Priority:** Must
- **Actors:** Project Accountant, Finance Manager
- **Statement:** The module shall release held retention on the contractual release condition,
  including final acceptance or expiry of the defect period, and shall support full, partial, or
  written-off release with approval evidence.
- **Preconditions:** The retention record is `Held` or `PartiallyReleased`; the release condition is
  met; the approving actor has authority.
- **Trigger:** Final acceptance, defect-period expiry, or an approved write-off.
- **Outcome:** The retention record is updated with the released amount, release date, approver, and
  evidence; a release billing request or credit instruction is created where money is due.
- **Rules:** PRJ-BR-031, PRJ-CALC-006
- **Acceptance criteria:**
  1. Given a held retention of 1,145.00 USD and a met final-acceptance condition, when release is
     approved, then the full amount is released and the status is `Released`.
  2. Given a held retention of 1,145.00 USD and an approved 50 percent partial release, then
     572.50 USD is released and 572.50 USD remains held.
  3. Given a retention record whose defect period has not expired, when full release is attempted
     without a waiver, then the module rejects it with PRJ-E-033.

#### PRJ-FR-041 — Attach and control project documents

- **Priority:** Should
- **Actors:** Project Manager, Project Accountant
- **Statement:** The module shall record references to contracts, purchase commitments, change
  orders, milestone acceptance certificates, timesheet evidence, billing evidence, and handover
  documents, and shall require the document types configured for project approval, billing, and
  closure to be present, current, and unexpired.
- **Preconditions:** The referenced document exists in DOC or a manual document register; the
  document type is configured as required for the business event.
- **Trigger:** Project approval, milestone acceptance, billing request, or closure.
- **Outcome:** Document references are linked to the project or business object with version, status,
  effective date, expiry date, and hash; a missing or expired required document blocks the event.
- **Rules:** PRJ-BR-035
- **Interfaces:** EXT-PRJ-DOC-01
- **Acceptance criteria:**
  1. Given a contract document configured as required for project approval, when the project is
     approved with a current contract reference, then the approval succeeds and the reference is
     stored.
  2. Given a required acceptance certificate with status `Expired`, when a billing request is
     submitted, then the module rejects it with PRJ-E-026.
  3. Given a document reference from DOC, when DOC later supersedes the document, then PRJ retains
     the version used for the business event and shows the superseding version as current.

#### PRJ-FR-042 — Retain and audit project evidence

- **Priority:** Must
- **Actors:** Internal Auditor, Project Accountant
- **Statement:** The module shall retain an append-only audit trail for every project, task,
  timesheet, budget, commitment, cost, billing, recognition, change, retention, and closure event,
  including actor, role, timestamp, prior and new state, reason, and evidence hash, and shall
  reconstruct any project result from that evidence.
- **Preconditions:** The business event has occurred; the audit store is available.
- **Trigger:** Every create, update, approve, reject, reverse, lock, close, and reopen action.
- **Outcome:** An immutable audit record exists for the event; a reconstruction inquiry returns the
  same amounts, statuses, and decisions as the original business result.
- **Rules:** PRJ-BR-008, PRJ-BR-036
- **Acceptance criteria:**
  1. Given a project with time, cost, billing, and recognition history, when an auditor reconstructs
     the project as of a past date, then the reconstruction shows the same approved time, cost,
     billing, and revenue as the original records.
  2. Given an approved timesheet, when an actor attempts to change a line directly, then the module
     rejects the change and records the attempt in the audit trail.
  3. Given a deletion attempt on an accepted recognition or closed project, when deletion is
     requested, then the module rejects it and retains the record under legal hold.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PRJ-BR-001 | A project number is unique within a tenant and legal entity; the number is immutable after creation. | All projects | Project entry | PRJ-E-001 |
| PRJ-BR-002 | A project cannot be submitted without an active customer, a contract currency, a non-negative contract value, a valid date range, an active calendar, a project type, and a manager. | All projects | Submission and approval | PRJ-E-002 |
| PRJ-BR-003 | The project type defaults are snapshotted at creation; after approval, a default billing method, recognition method, retention percentage, or cost-category change requires an approved change request. | All projects | Creation and change | PRJ-E-032 |
| PRJ-BR-004 | A project has exactly one work-breakdown root; node codes are unique within the project; parent-child links are acyclic; only leaf nodes receive tasks, budget lines, commitments, and cost. | Work-breakdown structure | Node entry and structural change | PRJ-E-003, PRJ-E-004 |
| PRJ-BR-005 | Every task date and dependency lag is interpreted in the project calendar's working days; a calendar change is effective-dated and never rewrites approved schedule evidence. | Scheduling | Task and dependency entry; recalculation | PRJ-E-006 |
| PRJ-BR-006 | The project team records the manager, controller, timesheet approvers, billing specialist, and team members; no actor approves their own time, change, or recognition. | Team and approvals | Assignment and approval | PRJ-E-012, PRJ-E-028 |
| PRJ-BR-007 | Project status changes only through the transitions in PRJ-SM-001, with the stated guard and authority. | All projects | Every lifecycle transition | PRJ-E-033 |
| PRJ-BR-008 | A project in `Closed` or `Archived` status is immutable for time, cost, commitment, change, and billing; reopen requires approved authority and creates a new closure version. | Closed and archived projects | Any change | PRJ-E-033 |
| PRJ-BR-009 | A project has one billing method and one recognition method at approval; either changes only through an approved change request that also revises the billing plan or recognition basis. | All projects | Approval and change | PRJ-E-032 |
| PRJ-BR-010 | A task duration is non-negative, effort is non-negative, planned start is on or before planned finish, and both planned dates fall within the project date range. | All tasks | Task entry and schedule change | PRJ-E-006 |
| PRJ-BR-011 | A task dependency links two different tasks in the same project, uses one of `FS`, `SS`, `FF`, or `SF`, and never creates a cycle in the active dependency graph. | All dependencies | Dependency entry and recalculation | PRJ-E-005 |
| PRJ-BR-012 | Task progress is between zero and one hundred percent; `Completed` requires one hundred percent and an actual finish date; progress never decreases without an approved correction. | All tasks | Progress entry and completion | PRJ-E-002 |
| PRJ-BR-013 | A milestone billing line is released only when the milestone is `Accepted` with acceptance evidence from an authorized customer representative. | Milestone billing | Billing preparation | PRJ-E-020, PRJ-E-026 |
| PRJ-BR-014 | An assignment requires an active employee, a positive allocation up to one hundred percent, a planned-hours value, and an effective cost rate; total active allocation above one hundred percent requires an approved overallocation exception. | Assignments | Assignment entry and resource plan approval | PRJ-E-008, PRJ-E-028 |
| PRJ-BR-015 | A timesheet line is greater than zero and at most twenty-four hours; total hours per work date and per week do not exceed the configured project limits. | Timesheets | Line entry, submission, approval | PRJ-E-010 |
| PRJ-BR-016 | Every timesheet line names a project, a task, and an activity; the employee is assigned to the project; the same date, project, task, and activity is not duplicated in the same timesheet. | Timesheets | Line entry and submission | PRJ-E-011, PRJ-E-014 |
| PRJ-BR-017 | A timesheet is approved only from `Submitted` status, by an authorized approver who is not the employee, and with the approver, timestamp, and decision recorded. | Timesheet approval | Approval and rejection | PRJ-E-012, PRJ-E-013 |
| PRJ-BR-018 | Approved and locked time is immutable; a correction creates a linked adjustment timesheet with the original reference, corrected hours, reason, and cost and billing effect. | Approved time | Any correction | PRJ-E-036 |
| PRJ-BR-019 | A TNA import is idempotent by TNA timesheet identifier and source hash; a changed hash for the same identifier is treated as a correction and requires an approved adjustment; an unmapped employee, project, or task is rejected without discarding valid entries. | TNA time import | Import and replay | PRJ-E-011, PRJ-E-017 |
| PRJ-BR-020 | Time is locked when a billing request is submitted or the accounting period closes; locked time accepts only an approved adjustment and a linked billing adjustment. | Billing and period close | Lock, correction, unlock | PRJ-E-009 |
| PRJ-BR-021 | Only an approved budget version controls commitment, cost, and billing availability; at most one version is approved at a time. | All projects | Budget approval and use | PRJ-E-015 |
| PRJ-BR-022 | For every project and budget line, open commitments plus actual cost do not exceed the approved budget plus an approved overrun and the configured budget tolerance; the control mode in PRJ-CFG-011 and the commitment mode in PRJ-CFG-013 determine whether an overrun is allowed, warned, or blocked. | Commitments and cost | Commitment entry and period close | PRJ-E-016 |
| PRJ-BR-023 | Every actual cost names a project, an active work-breakdown node, a cost category, a source, and a source document or line; a duplicate source line is not recorded twice. | Actual cost | Cost entry and import | PRJ-E-017 |
| PRJ-BR-024 | A cost allocation distributes the entire source pool; each target amount is rounded to the currency minor unit and the residual is assigned by largest remainder; a zero total driver is invalid. | Cost allocation | Allocation run | PRJ-E-018, PRJ-E-035 |
| PRJ-BR-025 | Cost and bill rates are effective-dated and snapshotted onto assignments and timesheet lines; a rate change never alters approved time, accepted billing, or approved cost. | Rates | Assignment, time capture, billing | PRJ-E-034 |
| PRJ-BR-026 | A project has exactly one billing method, consistent with the contract and the billing plan, and one recognition method consistent with the revenue standard applied by the tenant. | Billing and recognition | Approval and change | PRJ-E-019 |
| PRJ-BR-027 | Cumulative certified billing never exceeds the contract value plus approved change orders; retention is withheld from the certified amount rather than added to it; the same time, expense, milestone, or installment is not billed twice; a destination rejection leaves the request unbilled. | Billing | Billing preparation and submission | PRJ-E-021, PRJ-E-027, PRJ-E-031 |
| PRJ-BR-028 | A change is implemented only after approval by an actor other than the requester and within that actor's delegated authority; the change record is linked to every resulting budget, contract, schedule, or method revision. | Change control | Change approval and implementation | PRJ-E-032, PRJ-E-012 |
| PRJ-BR-029 | An approved budget version is never edited; a revision creates a new version with a higher version number, a basis, and a link to the version it supersedes. | Budget versions | Revision and approval | PRJ-E-015 |
| PRJ-BR-030 | A project closes only when the closure checklist has no failing item: tasks completed or cancelled, milestones accepted or cancelled, time approved or locked, cost posted or accrued, final billing issued, retention decided, and required documents present. | Closure | Closure request and approval | PRJ-E-033 |
| PRJ-BR-031 | Retention is between zero and one hundred percent, is withheld from the certified amount, and is released only when the contractual release condition is met and approved. | Retention | Billing and closure | PRJ-E-022 |
| PRJ-BR-032 | Revenue and cost recognition use the approved current forecast; a missing, stale, or superseded forecast blocks cost-to-cost recognition. | Recognition | Recognition run | PRJ-E-023, PRJ-E-029 |
| PRJ-BR-033 | A recognition instruction is submitted only to an open GNL period, carries a unique source event identifier, and is never posted twice for the same project, period, and recognition type. | Recognition handoff | Instruction submission | PRJ-E-024 |
| PRJ-BR-034 | Project amounts are recorded in the contract currency; a source document in another currency is converted at the source-date rate and the rate and source currency are snapshotted. | All amounts | Entry and import | PRJ-E-025 |
| PRJ-BR-035 | Document types configured as required for project approval, milestone acceptance, billing, or closure must be present, current, and unexpired; an expired or superseded document blocks the event. | Documents | Approval, billing, closure | PRJ-E-026 |
| PRJ-BR-036 | Every approval states the actor, role, delegated authority, timestamp, decision, and evidence; an approval above the actor's authority is rejected and escalated, and every decision is written to the audit trail. | All approvals | Approval and audit | PRJ-E-030 |

### 4.2 Calculation Rules

**Rounding convention.** Monetary results use the half-up rule in the worked examples unless
PRJ-CFG-018 (recognition) or PRJ-CFG-019 (billing and retention) configures another statutory mode.
The configured mode is applied at the same rounding point and the worked examples remain the
reference for the default. Internal calculation precision is at least six decimal places for amounts
and twelve significant digits for rates.

#### PRJ-CALC-001 — Working-day duration and finish date

- **Inputs:** `start_date` (date), `duration_days` (integer working days), project calendar with
  working days and holidays.
- **Formula:** `finish_date = ADD_WORKING_DAYS(start_date, duration_days - 1)`; the duration is the
  count of working days in the inclusive interval.
- **Rounding:** None; dates are whole calendar days and working-day counts are integers.
- **Sign convention:** Duration is non-negative; a zero-duration task is a milestone only.
- **Worked example:** Start Monday 2026-01-05, duration 5, calendar Monday to Friday with no holidays:
  the working days are 2026-01-05, 06, 07, 08, and 09, so the finish is 2026-01-09. If 2026-01-07
  is a holiday, the finish is 2026-01-12.
- **Edge cases:** A start date on a non-working day moves forward to the next working day; a holiday
  on the finish date moves the finish forward; duration zero returns the start date for a milestone.

#### PRJ-CALC-002 — Effort and remaining effort

- **Inputs:** `duration_days`, `standard_hours_per_day`, `allocation_percent`, `percent_complete`.
- **Formula:** `effort_hours = duration_days * standard_hours_per_day * allocation_percent / 100`;
  `remaining_hours = effort_hours * (100 - percent_complete) / 100`.
- **Rounding:** Internal precision at least four decimal places; displayed hours round half-up to two
  decimal places only for presentation, never for cost.
- **Sign convention:** Effort and remaining effort are non-negative.
- **Worked example:** Five working days, eight standard hours, fifty percent allocation:
  `5 * 8 * 50 / 100 = 20.0000` effort hours. At fifty percent complete, remaining is
  `20.0000 * 50 / 100 = 10.0000` hours.
- **Edge cases:** Allocation zero is invalid; percent complete above one hundred is rejected;
  remaining effort may be entered directly by the project manager and then governs forecasting.

#### PRJ-CALC-003 — Time-and-materials billing amount

- **Inputs:** Approved billable hours `H`, snapshotted bill rate `R`, approved reimbursable expenses
  `E`, discount `D`, retention percentage `T`, contract value `C`, prior certified billing `B`,
  contract currency `currency`.
- **Formula:** `subtotal = ROUND_HALF_UP(SUM(H * R), MINOR_UNITS(currency)) + ROUND_HALF_UP(SUM(E), MINOR_UNITS(currency))`;
  `net_before_retention = subtotal - D`; `retention = ROUND_HALF_UP(net_before_retention * T / 100, MINOR_UNITS(currency))`;
  `net_request = net_before_retention - retention`; eligibility requires `B + net_request + retention <= C`.
- **Rounding:** Each hours-times-rate line rounds to the currency minor unit; the subtotal is the sum
  of rounded lines; retention rounds half-up to the currency minor unit.
- **Sign convention:** Billing amounts are positive; credits are negative adjustment requests.
- **Worked example:** `H = 120.0000`, `R = 85.00 USD`, `E = 1,250.00 USD`, `D = 0.00`, `T = 10`:
  time is `120 * 85 = 10,200.00`; subtotal is `10,200.00 + 1,250.00 = 11,450.00`; retention is
  `1,145.00`; net request is `10,305.00`.
- **Edge cases:** A bill rate of zero is invalid for billable time; a discount cannot make the
  subtotal negative; an expense already billed is excluded; a contract-value breach blocks the
  request; a credit note is a separate negative request.

#### PRJ-CALC-004 — Percentage-of-completion revenue and cost

- **Inputs:** Contract value `C`, estimate at completion `EAC`, cumulative actual cost `AC`,
  previously recognized revenue `PREV_REV`, previously recognized cost `PREV_COST`, cumulative billed `CUM_BILLED`.
- **Formula:** `POC = MIN(100, ROUND_HALF_UP(AC / EAC * 100, 4))`;
  `cumulative_revenue = ROUND_HALF_UP(C * POC / 100, MINOR_UNITS(C.currency))`;
  `current_revenue = cumulative_revenue - PREV_REV`;
  `current_cost = AC - PREV_COST`;
  `contract_asset = MAX(0, cumulative_revenue - CUM_BILLED)`;
  `contract_liability = MAX(0, CUM_BILLED - cumulative_revenue)`.
- **Rounding:** Percentage of completion to four decimal places; monetary results to the currency
  minor unit; current amounts are the difference of rounded cumulative amounts.
- **Sign convention:** Revenue and cost of sales are positive in the normal case; a negative current
  revenue is a cumulative catch-up reduction and is allowed.
- **Worked example:** `C = 500,000.00 USD`, `EAC = 400,000.00`, `AC = 100,000.00`, `PREV_REV = 100,000.00`,
  `PREV_COST = 80,000.00`, `CUM_BILLED = 110,000.00`: `POC = 25.0000`; cumulative revenue is `125,000.00`; current
  revenue is `25,000.00`; current cost is `20,000.00`; contract asset is `15,000.00`; contract
  liability is `0.00`.
- **Edge cases:** `EAC` zero or below actual cost is invalid; `POC` is capped at one hundred percent;
  a loss-making project still recognizes cost and a revenue amount that does not exceed the contract
  value; a change in EAC creates a cumulative catch-up in the current period.

#### PRJ-CALC-005 — Project gross profit and margin

- **Inputs:** Recognized revenue `R`, recognized cost `K`, contract value `C`, estimate at completion
  `EAC`.
- **Formula:** `gross_profit = R - K`; `gross_margin_percent = IF R = 0 THEN 0 ELSE ROUND_HALF_UP(gross_profit / R * 100, 2)`;
  `forecast_profit = C - EAC`; `forecast_margin_percent = IF C = 0 THEN 0 ELSE ROUND_HALF_UP(forecast_profit / C * 100, 2)`.
- **Rounding:** Money to the currency minor unit; percentages to two decimal places.
- **Sign convention:** A negative result is a loss and is shown with a minus sign.
- **Worked example:** Revenue `125,000.00 USD`, cost `100,000.00 USD`: gross profit is `25,000.00`
  and margin is `20.00` percent. Contract `500,000.00` and EAC `380,000.00`: forecast profit is
  `120,000.00` and forecast margin is `24.00` percent.
- **Edge cases:** Zero revenue returns zero margin rather than an error; a project with revenue but no
  cost shows one hundred percent margin and is flagged for review; currency conversion is completed
  before aggregation.

#### PRJ-CALC-006 — Retention amount and release

- **Inputs:** Certified amount `A`, retention percentage `T`, prior released amount `RR`.
- **Formula:** `retention = ROUND_HALF_UP(A * T / 100, MINOR_UNITS(A.currency))`;
  `withheld = retention - RR`; a release amount `X` is valid when `0 < X <= withheld`.
- **Rounding:** Half-up to the currency minor unit.
- **Sign convention:** Retention and release are positive; a write-off is a positive release with a
  loss reason, not a negative retention.
- **Worked example:** Certified `11,450.00 USD`, `T = 10`: retention is `1,145.00`; net billing is
  `11,450.00 - 1,145.00 = 10,305.00`. A fifty percent release is `572.50` and leaves `572.50` held.
- **Edge cases:** `T = 0` creates no retention record; `T = 100` withholds the full certified amount;
  release before the condition is met requires an approved waiver; a retention release after project
  closure creates a new billing adjustment.

#### PRJ-CALC-007 — Utilization

- **Inputs:** Approved billable hours `BH`, available working hours `AH`, target percentage `G`.
- **Formula:** `utilization_percent = IF AH = 0 THEN 0 ELSE ROUND_HALF_UP(BH / AH * 100, 2)`;
  `variance_points = utilization_percent - G`.
- **Rounding:** Two decimal places, half-up.
- **Sign convention:** Utilization and variance are percentages; a negative variance is below target.
- **Worked example:** `BH = 1,240.0000`, `AH = 1,600.0000`: utilization is `77.50` percent; against a
  target of `80.00` percent the variance is `-2.50` percentage points.
- **Edge cases:** Zero available hours returns zero and a data-quality flag; approved non-billable
  hours reduce available project hours but never count as billable; overtime hours count only when
  approved and billable.

#### PRJ-CALC-008 — Cost allocation with residual

- **Inputs:** Source pool `P`, target weights `w[i]` for `i = 1..n`, currency minor units `m`.
- **Formula:** `raw[i] = P * w[i] / SUM(w)`; `base[i] = ROUND_DOWN(raw[i], m)`;
  `residual = P - SUM(base)`; distribute one minor unit at a time to targets ordered by descending
  fractional remainder, then by target identifier.
- **Rounding:** Downward allocation to the minor unit, then residual assignment; the total always
  equals the pool.
- **Sign convention:** Allocation amounts are positive for a positive pool; a credit pool is
  allocated as negative amounts with the same residual rule.
- **Worked example:** Pool `12,000.00 USD` with weights `1,200`, `800`, `1,000` and total `3,000`:
  `4,800.00`, `3,200.00`, and `4,000.00`. Pool `10,000.00 USD` across three equal targets:
  `3,333.33`, `3,333.33`, `3,333.34`, with the residual cent assigned to the third target.
- **Edge cases:** Zero total weight is invalid; a single target receives the entire pool; rounding
  residual never exceeds `n - 1` minor units; a target with zero weight receives nothing.

#### PRJ-CALC-009 — Budget availability and variance

- **Inputs:** Approved budget `B`, actual cost `A`, open commitments `K`, approved overrun `O`,
  configured budget tolerance `TOL`.
- **Formula:** `available_budget = B + O + TOL - A - K`;
  `budget_variance = B - A`; `commitment_utilisation_percent = IF B + O + TOL = 0 THEN 0 ELSE ROUND_HALF_UP((A + K) / (B + O + TOL) * 100, 2)`.
- **Rounding:** Money to the currency minor unit; percentage to two decimal places.
- **Sign convention:** A negative available budget is an overrun and is shown with a minus sign.
- **Worked example:** `B = 420,000.00 USD`, `A = 100,000.00`, `K = 50,000.00`, `O = 0.00`,
  `TOL = 0.00`: available budget is `270,000.00`; budget variance is `320,000.00`; commitment
  utilization is `35.71` percent.
- **Edge cases:** An approved overrun increases availability; the configured tolerance adds control
  headroom without changing the approved budget; a cancelled commitment restores availability;
  budget lines in another currency are converted before aggregation.

#### PRJ-CALC-010 — Estimate at completion and estimate to complete

- **Inputs:** Actual cost `A`, estimate to complete `ETC`, contract value `C`, approved budget `B`.
- **Formula:** `EAC = A + ETC`; `forecast_profit = C - EAC`;
  `forecast_margin_percent = IF C = 0 THEN 0 ELSE ROUND_HALF_UP(forecast_profit / C * 100, 2)`;
  `variance_to_budget = B - EAC`.
- **Rounding:** Money to the currency minor unit; percentage to two decimal places.
- **Sign convention:** A positive variance is under budget; a negative variance is over budget.
- **Worked example:** `A = 100,000.00 USD`, `ETC = 280,000.00`, `C = 500,000.00`, `B = 420,000.00`:
  EAC is `380,000.00`; forecast profit is `120,000.00`; forecast margin is `24.00` percent; variance
  to budget is `40,000.00` under budget.
- **Edge cases:** EAC below actual cost is invalid; ETC zero is allowed only when the project is
  complete; a forecast change creates a new version and never edits an approved forecast.

### 4.3 Validation Rules

| Validation | Business rule | Enforcement point | Error |
|---|---|---|---|
| Project number format and uniqueness | PRJ-BR-001 | Project save | PRJ-E-001 |
| Contract value, currency, and date range | PRJ-BR-002 | Project submission | PRJ-E-002 |
| Work-breakdown parent and code uniqueness | PRJ-BR-004 | Node save | PRJ-E-003, PRJ-E-004 |
| Task dates inside project and calendar | PRJ-BR-005, PRJ-BR-010 | Task save and schedule run | PRJ-E-006 |
| Dependency type, self-link, cycle, and project boundary | PRJ-BR-011 | Dependency save and schedule run | PRJ-E-005 |
| Milestone date and acceptance evidence | PRJ-BR-013 | Milestone save and acceptance | PRJ-E-007, PRJ-E-020, PRJ-E-026 |
| Assignment capacity and active employee | PRJ-BR-014 | Assignment save and plan approval | PRJ-E-008, PRJ-E-028 |
| Timesheet hours, task, assignment, and duplicate line | PRJ-BR-015, PRJ-BR-016 | Line save and submission | PRJ-E-010, PRJ-E-011, PRJ-E-014 |
| Timesheet status and approver independence | PRJ-BR-017 | Approval | PRJ-E-012, PRJ-E-013 |
| Budget approval and version uniqueness | PRJ-BR-021, PRJ-BR-029 | Budget approval | PRJ-E-015 |
| Commitment against available budget | PRJ-BR-022 | Commitment save | PRJ-E-016 |
| Actual-cost coding and duplicate source | PRJ-BR-023 | Cost save and import | PRJ-E-017, PRJ-E-025 |
| Allocation total and driver weight | PRJ-BR-024 | Allocation run | PRJ-E-018, PRJ-E-035 |
| Rate existence and effective date | PRJ-BR-025 | Assignment, line, and billing | PRJ-E-034 |
| Billing method, contract cap, duplicate billing, and destination | PRJ-BR-026, PRJ-BR-027 | Billing preparation and submission | PRJ-E-019, PRJ-E-021, PRJ-E-027, PRJ-E-031 |
| Change approval and authority | PRJ-BR-028, PRJ-BR-036 | Change approval | PRJ-E-030, PRJ-E-032 |
| Closed-project immutability and closure checklist | PRJ-BR-008, PRJ-BR-030 | Any transaction and closure | PRJ-E-033 |
| Retention percentage and release condition | PRJ-BR-031 | Project approval and release | PRJ-E-022 |
| Forecast presence and freshness | PRJ-BR-032 | Recognition run | PRJ-E-023, PRJ-E-029 |
| Period status at the peer | PRJ-BR-033 | Instruction submission | PRJ-E-024 |
| Required documents and expiry | PRJ-BR-035 | Approval, billing, closure | PRJ-E-026 |

### 4.4 Error Catalog

Errors are grouped by capability. A business message is written for the actor, not for a developer.

#### 4.4.1 Project and structure errors

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| PRJ-E-001 | Duplicate project number in the tenant and legal entity | "This project number already exists for this legal entity." | Open the existing project or use the next number. |
| PRJ-E-002 | Required project, task, forecast, or approval data is missing or inconsistent | "The record is incomplete or inconsistent; review the required fields and dates." | Complete the missing data; do not override by approval. |
| PRJ-E-003 | Invalid work-breakdown parent, cross-project parent, or hierarchy cycle | "The work-breakdown parent is invalid for this project." | Select a parent in the same project that does not create a cycle. |
| PRJ-E-004 | Duplicate work-breakdown code in the project | "This work-breakdown code is already used in the project." | Choose a unique code. |
| PRJ-E-005 | Dependency cycle, self-link, or cross-project dependency | "The task dependency would create an invalid or circular schedule." | Remove the conflicting link or move the task to the correct project. |
| PRJ-E-006 | Task or milestone date outside the project date range or calendar | "The date is outside the project's approved date range or calendar." | Correct the date or approve a schedule change. |
| PRJ-E-007 | Milestone date before project start | "A milestone cannot be planned before the project starts." | Correct the milestone date. |
| PRJ-E-008 | Resource overallocated without an approved exception | "The resource is already allocated above the available capacity for this period." | Reduce the allocation or obtain an approved overallocation. |
| PRJ-E-030 | Approval above the actor's delegated authority | "Your approval authority does not cover this amount or change." | Route the approval to an authorized approver. |
| PRJ-E-032 | Change implemented without approval, or method changed without a change request | "An approved change request is required before this change can be implemented." | Raise and approve a change request. |
| PRJ-E-033 | Project closed, archived, or blocked by an incomplete closure checklist | "The project status does not allow this action; complete the closure checklist or reopen the project." | Complete closure, or obtain an approved reopen. |

#### 4.4.2 Time and resource errors

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| PRJ-E-009 | Period or billing lock prevents time change | "The time period is locked for billing or period close." | Use an approved adjustment with evidence. |
| PRJ-E-010 | Daily or weekly hours exceed the configured limit | "The recorded hours exceed the allowed daily or weekly limit." | Correct the hours or obtain an approved exception. |
| PRJ-E-011 | Duplicate timesheet line, imported entry, or source line | "This time or source line has already been recorded." | Open the existing record and correct it. |
| PRJ-E-012 | Self-approval of time, change, or recognition | "You cannot approve your own submission." | Route the approval to another authorized actor. |
| PRJ-E-013 | Timesheet is not in Submitted status | "Only a submitted timesheet can be approved or rejected." | Submit the timesheet first. |
| PRJ-E-014 | Task or project not assigned to the employee | "You are not assigned to this project or task." | Request an assignment or select an assigned task. |
| PRJ-E-028 | Employee inactive, terminated, or unavailable | "The employee is not active or available for this assignment." | Select an active employee or correct the employment status. |
| PRJ-E-034 | No effective cost or bill rate | "No effective rate exists for this employee, role, project, and date." | Maintain the rate or correct the effective date. |
| PRJ-E-036 | Timesheet has no lines, or a correction lacks a reason or original reference | "The timesheet or correction is incomplete." | Add at least one line, or record the correction reason and original reference. |

#### 4.4.3 Budget, commitment, and cost errors

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| PRJ-E-015 | Budget version is not approved or not current | "Only the approved current budget can control commitments, cost, or billing." | Approve a budget version or correct the reference. |
| PRJ-E-016 | Commitment would exceed available budget under a block control mode | "The commitment exceeds the available project budget." | Reduce the commitment, obtain an approved overrun, or change the control policy. |
| PRJ-E-017 | Actual cost or imported line has invalid project, task, category, or source coding | "The cost is not coded to a valid project, work-breakdown node, or cost category." | Correct the coding and re-import or re-enter. |
| PRJ-E-018 | Allocation total does not equal the source pool | "The allocation does not balance to the source cost pool." | Recalculate the allocation and assign the residual. |
| PRJ-E-025 | Currency mismatch between source document and project | "The amount currency does not match the project contract currency." | Convert at the source-date rate or correct the source currency. |
| PRJ-E-035 | Allocation driver has zero total weight | "The allocation driver has no weight to allocate." | Supply positive driver values or select another driver. |

#### 4.4.4 Billing, recognition, and retention errors

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| PRJ-E-019 | Billing or recognition method missing or invalid | "The project does not have a valid billing or recognition method." | Configure the method and approve the billing plan. |
| PRJ-E-020 | Milestone billing before acceptance | "The milestone must be accepted before it can be billed." | Record acceptance evidence and accept the milestone. |
| PRJ-E-021 | Billing would exceed the contract value plus approved changes | "The billing request exceeds the contract value." | Reduce the request or approve a contract-value change. |
| PRJ-E-022 | Retention percentage outside zero to one hundred | "The retention percentage is invalid." | Correct the retention percentage. |
| PRJ-E-023 | Recognition blocked by missing forecast or recognition basis | "Revenue recognition requires an approved forecast and recognition basis." | Approve a forecast and retry. |
| PRJ-E-024 | Peer accounting period is closed or unavailable | "The accounting period does not accept this instruction." | Select an open period or obtain an approved adjustment period. |
| PRJ-E-026 | Required document missing, expired, or superseded | "A required project document is missing, expired, or superseded." | Obtain a current document and link it to the project. |
| PRJ-E-027 | Duplicate billing request or already billed basis | "This billing basis has already been requested or billed." | Open the existing request or prepare a correction. |
| PRJ-E-029 | Forecast is stale or superseded | "The approved forecast is not current for this recognition period." | Approve a current forecast and recalculate. |
| PRJ-E-031 | Billing destination rejected the request | "The billing destination rejected the request; no invoice was issued." | Correct the rejection reason and resubmit. |
| PRJ-E-037 | GNL rejected the recognition instruction | "The ledger rejected the recognition instruction; no revenue or cost was posted." | Correct the period, currency, or recognition basis and resubmit the same instruction version. |

---

## 5. Algorithms

Algorithms use the neutral pseudocode of this specification. Money preserves currency; hours and
rates are exact decimals. Every algorithm states its rounding point and error behavior.

### 5.1 Task scheduling and critical path (PRJ-ALG-001)

```text
ALGORITHM PRJ-ALG-001 — Schedule a task network and identify the critical path

INPUT:
  project: Project
  tasks: list<Task>                     // same project, status not Cancelled
  dependencies: list<TaskDependency>    // status Active
  calendar: ProjectCalendar
OUTPUT:
  schedule: map<task_id, {early_start, early_finish, late_start, late_finish, float, critical}>
  project_finish: date

PRECONDITIONS:
  - every task has duration_days >= 0 and belongs to the project
  - the dependency graph is acyclic
  - the calendar is effective for the project date range

POSTCONDITIONS:
  - every successor starts no earlier than its dependency constraints allow
  - project_finish = MAX(early_finish of all tasks)
  - float = late_start - early_start, measured in working days
  - critical = (float = 0)

STEPS:
  1. LET ordered := TOPOLOGICAL_SORT(tasks, dependencies)
     IF ordered is empty THEN RAISE PRJ-E-005
  2. FOR EACH task IN ordered:
       LET es := project.start_date
       FOR EACH dependency d WHERE d.successor_task_id = task.task_id:
         LET p := task(d.predecessor_task_id)
         IF d.type = FS THEN LET candidate := ADD_WORKING_DAYS(p.early_finish, d.lag_days + 1)
         ELSE IF d.type = SS THEN LET candidate := ADD_WORKING_DAYS(p.early_start, d.lag_days)
         ELSE IF d.type = FF THEN LET candidate := ADD_WORKING_DAYS(p.early_finish, d.lag_days - task.duration_days + 1)
         ELSE LET candidate := ADD_WORKING_DAYS(p.early_start, d.lag_days - task.duration_days + 1)
         LET es := MAX(es, candidate)
       LET ef := ADD_WORKING_DAYS(es, task.duration_days - 1)
       SET schedule[task].early_start := es
       SET schedule[task].early_finish := ef
  3. LET project_finish := MAX(schedule[*].early_finish)
  4. FOR EACH task IN REVERSE topological order:
       LET lf := project_finish
       FOR EACH dependency d WHERE d.predecessor_task_id = task.task_id:
         LET s := task(d.successor_task_id)
         IF d.type = FS THEN LET candidate := ADD_WORKING_DAYS(s.late_start, -(d.lag_days + 1))
         ELSE IF d.type = SS THEN LET candidate := ADD_WORKING_DAYS(s.late_start, -d.lag_days + task.duration_days - 1)
         ELSE IF d.type = FF THEN LET candidate := ADD_WORKING_DAYS(s.late_finish, -d.lag_days)
         ELSE LET candidate := ADD_WORKING_DAYS(s.late_finish, -d.lag_days + task.duration_days - 1)
         LET lf := MIN(lf, candidate)
       LET ls := ADD_WORKING_DAYS(lf, -(task.duration_days - 1))
       SET schedule[task].late_finish := lf
       SET schedule[task].late_start := ls
       SET schedule[task].float := WORKING_DAYS_BETWEEN(ls, schedule[task].early_start)
       SET schedule[task].critical := (schedule[task].float = 0)
  5. RETURN schedule, project_finish

ERRORS:
  - PRJ-E-005 if the graph contains a cycle or a cross-project link
  - PRJ-E-006 if a computed date falls outside the project date range and no override is approved

EXAMPLE:
  Calendar Monday-Friday; project start 2026-01-05.
  A: 5 days, no predecessor → early 2026-01-05 to 2026-01-09.
  B: 3 days, FS after A → early 2026-01-12 to 2026-01-14.
  C: 4 days, SS after A with lag 2 → early 2026-01-07 to 2026-01-12.
  D: 2 days, FS after B and C → early 2026-01-15 to 2026-01-16.
  Project finish 2026-01-16. Backward pass gives C late start 2026-01-09 and float 2 days;
  A, B, and D have float 0 and form the critical path.
```

### 5.2 Timesheet approval and labor cost (PRJ-ALG-002)

```text
ALGORITHM PRJ-ALG-002 — Approve a timesheet and create labor cost evidence

INPUT:
  timesheet: Timesheet
  approver_id: uuid
  approval_time: datetime
OUTPUT:
  approved_timesheet: Timesheet
  labor_cost_actuals: list<CostActual>

PRECONDITIONS:
  - timesheet.status = Submitted
  - approver_id is authorized for the project and approver_id <> timesheet.employee_id
  - every line has an active project, task, and assignment
  - the period is open and not locked

POSTCONDITIONS:
  - timesheet.status = Approved
  - SUM(labor_cost_actuals.amount) = SUM(ROUND_HALF_UP(line.hours * line.cost_rate_snapshot, MINOR_UNITS(line.currency)))
  - billable hours are released for billing
  - the audit trail records approver, time, and decision

STEPS:
  1. VALIDATE approver authority and independence
     IF approver_id = timesheet.employee_id THEN RAISE PRJ-E-012
  2. FOR EACH line IN timesheet.lines:
       IF line.work_date outside project date range THEN RAISE PRJ-E-006
       LET daily_total := SUM(l.hours FOR l IN timesheet.lines WHERE l.work_date = line.work_date)
       IF daily_total > PRJ-CFG-007 THEN RAISE PRJ-E-010
       LET weekly_total := SUM(l.hours FOR l IN timesheet.lines WHERE l.work_date BETWEEN period_start AND period_end)
       IF weekly_total > PRJ-CFG-008 THEN RAISE PRJ-E-010
       IF line.project_id or line.task_id is inactive THEN RAISE PRJ-E-017
  3. FOR EACH line IN timesheet.lines:
       LET amount := ROUND_HALF_UP(line.hours * line.cost_rate_snapshot, MINOR_UNITS(line.currency))
       CREATE CostActual{
         project_id: line.project_id, wbs_node_id: task.wbs_node_id,
         cost_category: PRJ-CFG-010, source: "TIMESHEET",
         source_document_id: timesheet.timesheet_id, source_line_id: line.line_id,
         employee_id: timesheet.employee_id, amount: amount, hours: line.hours,
         work_date: line.work_date, posting_date: line.work_date,
         billable: line.billable, dimensions: {project, task, employee}
       }
  4. SET timesheet.status := Approved
     SET timesheet.approved_by := approver_id
     SET timesheet.approved_at := approval_time
  5. EMIT evt.prj.timesheet.approved
  6. RETURN timesheet, labor_cost_actuals

ERRORS:
  - PRJ-E-009 if the period is locked
  - PRJ-E-010 if the daily or weekly limit is exceeded
  - PRJ-E-012 if the approver is the employee
  - PRJ-E-014 if the employee is not assigned
  - PRJ-E-036 if the timesheet has no lines

EXAMPLE:
  40.0000 hours at a snapshotted cost rate of 25.00 USD → one labor cost actual of 1,000.00 USD.
  Billable hours 32.0000 at 85.00 USD are released for the next time-and-materials billing run.
```

### 5.3 Billing determination (PRJ-ALG-003)

```text
ALGORITHM PRJ-ALG-003 — Determine the billing amount for a project and period

INPUT:
  project: Project
  billing_plan: BillingPlan
  approved_time: list<TimesheetLine>
  approved_expenses: list<CostActual>
  accepted_milestones: list<Milestone>
  prior_accepted_billing: money
  approved_changes: money
  period: date range
OUTPUT:
  billing_request: BillingRequest

PRECONDITIONS:
  - project.status IN (Active, Closing)
  - billing_plan.status = Active
  - billing_plan.billing_method = project.billing_method
  - period is open for the destination

POSTCONDITIONS:
  - the request basis is eligible and not previously billed
  - retention is withheld and the net amount is positive
  - prior certified billing + request + retention <= contract value + approved changes

STEPS:
  1. LET method := project.billing_method
  2. IF method = TIME_AND_MATERIALS THEN
       LET time_amount := SUM(ROUND_HALF_UP(line.hours * line.bill_rate_snapshot, MINOR_UNITS(project.contract_currency)))
         FOR line IN approved_time WHERE line.billable AND NOT already_billed(line)
       LET expense_amount := SUM(ROUND_HALF_UP(cost.amount, MINOR_UNITS(project.contract_currency)))
         FOR cost IN approved_expenses WHERE cost.billable AND NOT already_billed(cost)
       LET basis := time_amount + expense_amount
     ELSE IF method = FIXED_FEE THEN
       LET basis := SUM(line.amount) FOR line IN billing_plan.lines
         WHERE line.trigger = PERIOD AND line.scheduled_date IN period AND NOT already_billed(line)
     ELSE IF method = MILESTONE THEN
       LET basis := SUM(m.billing_amount) FOR m IN accepted_milestones
         WHERE m.status = Accepted AND NOT already_billed(m)
     ELSE
       LET basis := SUM(line.amount) FOR line IN billing_plan.lines
         WHERE line.trigger = PERIOD AND line.scheduled_date = period.start AND NOT already_billed(line)
  3. IF basis = 0 THEN RAISE PRJ-E-027
  4. LET retention := ROUND_HALF_UP(basis * billing_plan.retention_percent / 100, MINOR_UNITS(project.contract_currency))
  5. LET net := basis - retention
  6. IF prior_accepted_billing + basis > project.contract_value + approved_changes THEN
       RAISE PRJ-E-021
  7. LET prepared_lines := BUILD_BILLING_LINES(method, approved_time, approved_expenses,
       accepted_milestones, billing_plan, period)
  8. CREATE BillingRequest{project_id: project.project_id, billing_plan_id: billing_plan.billing_plan_id,
       billing_method: method, lines: prepared_lines, subtotal: basis, retention_amount: retention,
       net_amount: net, destination: billing_plan.destination, status: Draft}
  9. RETURN billing_request

ERRORS:
  - PRJ-E-019 if the method is missing or inconsistent with the plan
  - PRJ-E-020 if a milestone is not accepted
  - PRJ-E-021 if the contract-value cap is breached
  - PRJ-E-027 if the basis is already billed or zero

EXAMPLE:
  Time and materials: 120.0000 billable hours at 85.00 USD = 10,200.00 USD;
  reimbursable expenses 1,250.00 USD; basis 11,450.00 USD; retention 10 percent = 1,145.00 USD;
  net request 10,305.00 USD; prior certified billing 0.00 against a 500,000.00 USD contract.
```

`BUILD_BILLING_LINES` is a local helper that expands eligible time, expense, milestone, or
installment records into billing lines and copies the source reference; it performs no amount change
and no eligibility or cap check.

### 5.4 Revenue and cost recognition (PRJ-ALG-004)

```text
ALGORITHM PRJ-ALG-004 — Recognize revenue and cost of sales for a period

INPUT:
  project: Project
  period: LedgerPeriodView
  forecast: ProjectForecast
  cumulative_cost: money
  cumulative_billed: money
  prior_recognition: RevenueRecognition or null
  approved_changes: money
  approved_billable_time: list<TimesheetLine>
  approved_reimbursable: money
  accepted_milestones: list<Milestone>
OUTPUT:
  recognition: RevenueRecognition
  gnl_instruction: RecognitionInstruction

PRECONDITIONS:
  - project.status IN (Active, Closing)
  - forecast.status = Approved and forecast is current
  - period.status = Open
  - cumulative_cost.currency = project.contract_currency

POSTCONDITIONS:
  - current_revenue = cumulative_revenue - prior.cumulative_revenue
  - current_cost = cumulative_cost - prior.cumulative_cost
  - contract_asset and contract_liability never both positive
  - one instruction exists per project, period, and recognition type

STEPS:
  1. LET prior_revenue := 0; LET prior_cost := 0
     IF prior_recognition IS NOT NULL THEN
       LET prior_revenue := prior_recognition.cumulative_revenue
       LET prior_cost := prior_recognition.cumulative_cost
  2. IF project.recognition_method = COST_TO_COST THEN
       IF forecast.estimate_at_completion <= 0 THEN RAISE PRJ-E-023
       LET poc := MIN(100, ROUND_HALF_UP(cumulative_cost / forecast.estimate_at_completion * 100, 4))
       LET cumulative_revenue := ROUND_HALF_UP(project.contract_value * poc / 100, MINOR_UNITS(project.contract_currency))
     ELSE IF project.recognition_method = MILESTONE THEN
       LET cumulative_revenue := SUM(m.billing_amount) FOR m IN accepted_milestones WHERE m.status = Accepted
     ELSE IF project.recognition_method = TIME_AND_MATERIALS THEN
       LET time_revenue := SUM(ROUND_HALF_UP(line.hours * line.bill_rate_snapshot, MINOR_UNITS(project.contract_currency)))
         FOR line IN approved_billable_time WHERE line.billable
       LET cumulative_revenue := time_revenue + approved_reimbursable
     ELSE
       LET elapsed := MAX(0, WORKING_DAYS_BETWEEN(project.start_date, MIN(period.period_end, project.planned_finish_date)))
       LET total := MAX(1, WORKING_DAYS_BETWEEN(project.start_date, project.planned_finish_date) + 1)
       LET cumulative_revenue := ROUND_HALF_UP(project.contract_value * elapsed / total, MINOR_UNITS(project.contract_currency))
  3. LET current_revenue := cumulative_revenue - prior_revenue
     LET current_cost := cumulative_cost - prior_cost
  4. LET contract_asset := MAX(0, cumulative_revenue - cumulative_billed)
     LET contract_liability := MAX(0, cumulative_billed - cumulative_revenue)
  5. CREATE RevenueRecognition{... status: Calculated}
  6. IF current_revenue + prior_revenue > project.contract_value + approved_changes THEN
       RAISE PRJ-E-021
  7. RETURN recognition, gnl_instruction

ERRORS:
  - PRJ-E-023 if the forecast is missing, not approved, or has an invalid EAC
  - PRJ-E-024 if the GNL period is not open
  - PRJ-E-025 if a currency mismatch exists
  - PRJ-E-029 if the forecast is stale

EXAMPLE:
  Contract 500,000.00 USD; EAC 400,000.00; cumulative cost 100,000.00; prior revenue 100,000.00;
  prior cost 80,000.00; cumulative billed 110,000.00.
  POC = 25.0000 percent; cumulative revenue 125,000.00; current revenue 25,000.00;
  current cost 20,000.00; contract asset 15,000.00; contract liability 0.00.
```

### 5.5 Shared cost allocation (PRJ-ALG-005)

```text
ALGORITHM PRJ-ALG-005 — Allocate a shared cost pool

INPUT:
  pool: money
  targets: list<{project_id, wbs_node_id, weight}>
  driver: enum(DIRECT_COST|LABOR_HOURS|REVENUE|HEADCOUNT|MANUAL_PERCENT)
  allocation_date: date
OUTPUT:
  allocations: list<CostActual>

PRECONDITIONS:
  - pool.amount <> 0
  - every weight >= 0 and SUM(weight) > 0
  - every target project is Active
  - the rule is effective on allocation_date

POSTCONDITIONS:
  - SUM(allocations.amount) = pool.amount
  - each allocation is rounded to the currency minor unit
  - the residual is assigned by largest fractional remainder

STEPS:
  1. LET total_weight := SUM(targets.weight)
     IF total_weight = 0 THEN RAISE PRJ-E-035
  2. FOR EACH target IN targets:
       LET raw := pool.amount * target.weight / total_weight
       LET base := ROUND_DOWN(raw, MINOR_UNITS(pool.currency))
       LET remainder := raw - base
       SET target.base := base; SET target.remainder := remainder
  3. LET residual := pool.amount - SUM(targets.base)
  4. ORDER targets BY remainder DESC, target.project_id ASC
  5. FOR i := 1 TO residual / MINOR_UNIT(pool.currency):
       SET targets[i].base := targets[i].base + MINOR_UNIT(pool.currency)
  6. FOR EACH target:
       CREATE CostActual{source: ALLOCATION, amount: target.base, ...}
  7. RETURN allocations

ERRORS:
  - PRJ-E-018 if the allocated total does not equal the pool
  - PRJ-E-035 if the driver weight is zero

EXAMPLE:
  Pool 10,000.00 USD across three equal targets: raw 3,333.333... each; base 3,333.33 each;
  residual 0.01; the largest remainder is the third target, which receives 3,333.34.
  Total 3,333.33 + 3,333.33 + 3,333.34 = 10,000.00 USD.
```

### 5.6 Forecast estimate at completion (PRJ-ALG-006)

```text
ALGORITHM PRJ-ALG-006 — Create and approve a project forecast

INPUT:
  project: Project
  actual_cost: money
  estimate_to_complete: money
  as_of_date: date
OUTPUT:
  forecast: ProjectForecast

PRECONDITIONS:
  - actual_cost.amount >= 0
  - estimate_to_complete.amount >= 0
  - as_of_date >= project.start_date

POSTCONDITIONS:
  - estimate_at_completion = actual_cost + estimate_to_complete
  - percent_complete is between 0 and 100
  - the approved forecast becomes current and supersedes the prior approved forecast

STEPS:
  1. LET eac := actual_cost + estimate_to_complete
     IF eac < actual_cost THEN RAISE PRJ-E-002
  2. IF eac = 0 THEN LET poc := 0
     ELSE LET poc := MIN(100, ROUND_HALF_UP(actual_cost / eac * 100, 2))
  3. LET forecast_profit := project.contract_value - eac
  4. LET forecast_margin := IF project.contract_value = 0 THEN 0
       ELSE ROUND_HALF_UP(forecast_profit / project.contract_value * 100, 4)
  5. CREATE ProjectForecast{actual_cost, estimate_to_complete, eac, poc, forecast_margin,
       version_number: prior + 1, status: Draft}
  6. APPROVE forecast
     SET prior approved forecast.status := Superseded
     SET project.current_forecast_version_id := forecast.forecast_id
  7. RETURN forecast

ERRORS:
  - PRJ-E-002 if EAC or ETC is invalid
  - PRJ-E-030 if the approver lacks authority for a forecast above the threshold
  - PRJ-E-029 if a stale forecast is used for recognition

EXAMPLE:
  Actual cost 100,000.00 USD; ETC 280,000.00; contract 500,000.00; budget 420,000.00.
  EAC 380,000.00; percent complete 26.32; forecast profit 120,000.00; margin 24.00 percent;
  variance to budget 40,000.00 under budget.
```

### 5.7 Project closure (PRJ-ALG-007)

```text
ALGORITHM PRJ-ALG-007 — Close a project

INPUT:
  project: Project
  closure: ProjectClosure
  retention_records: list<RetentionRecord>
  final_billing: BillingRequest or null
OUTPUT:
  closed_project: Project
  closure_evidence: ProjectClosure

PRECONDITIONS:
  - project.status IN (Active, Closing)
  - actor holds closure authority
  - every required document is present and current

POSTCONDITIONS:
  - no open task, unapproved time, unposted cost, open commitment, or unaccepted milestone remains
  - final cost, revenue, and billing are recorded
  - retention decision is recorded and any release is instructed
  - project.status = Closed and evidence hash is stored

STEPS:
  1. LET checklist := [
       TASKS_COMPLETE, MILESTONES_DECIDED, TIME_APPROVED, COST_POSTED,
       BILLING_FINAL, RETENTION_DECIDED, DOCUMENTS_PRESENT, FORECAST_FINAL
     ]
  2. FOR EACH item IN checklist:
       SET result := EVALUATE(item)
       IF result = FAIL THEN RAISE PRJ-E-033 WITH item
  3. LET final_cost := SUM(CostActual WHERE status = Active)
     LET final_revenue := SUM(RevenueRecognition WHERE status = Accepted)
     LET final_billing := SUM(BillingRequest WHERE status = Invoiced)
     LET retention := SUM(r.withheld_amount FOR r IN retention_records WHERE r.status IN (Held, PartiallyReleased))
  4. IF final_billing < final_revenue AND retention > 0 THEN
       PREPARE retention release or hold per closure.retention_decision
  5. IF final_billing < final_revenue THEN
       PREPARE final billing request for the difference
  6. SET closure.status := Closed
     SET closure.closed_at := NOW
     SET closure.evidence_hash := HASH(closure + final amounts + approvals)
     SET project.status := Closed
     SET project.actual_finish_date := closure.closed_at.date
  7. EMIT evt.prj.project.closed
  8. RETURN project, closure

ERRORS:
  - PRJ-E-020 if an accepted milestone is not invoiced
  - PRJ-E-026 if a required document is missing or expired
  - PRJ-E-033 if the checklist has a failing item or the project is already closed

EXAMPLE:
  Final cost 380,000.00 USD; final revenue 500,000.00; final billing 500,000.00;
  retention held 1,145.00 with final acceptance met → release 1,145.00 and close.
  If final acceptance is not met, retention remains Held and closure records that decision.
```

---

## 6. End-to-End Processes

### 6.1 PRJ-PROC-001 — Project initiation and approval

**Purpose:** Turn a signed opportunity or internal initiative into an approved, controlled project.

**Actors:** Project Manager, Project Director, Project Controller, Finance Manager.

**Trigger:** Signed contract, confirmed sales order, or approved internal initiative.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Project Manager | Register the project with customer, contract value, currency, dates, and type. | PRJ-FR-001, PRJ-FR-002 | Draft project |
| 2 | Project Manager | Build the work-breakdown root and attach the initial team. | PRJ-FR-003, PRJ-FR-005 | WBS and team |
| 3 | Project Controller | Prepare the baseline budget and billing plan. | PRJ-FR-020, PRJ-FR-026 | Draft budget and plan |
| 4 | Project Director | Approve the project and baseline. | PRJ-FR-006, PRJ-FR-020 | Approved project |
| 5 | Finance Manager | Confirm the recognition method and retention. | PRJ-FR-026, PRJ-FR-032 | Approved methods |
| 6 | Project Manager | Activate the project and release the project dimension. | PRJ-FR-006 | Active project |

**Outputs:** Active project, approved baseline, approved billing plan, project team, project dimension.

**Exceptions:** Missing contract, duplicate project number, inactive customer, or incomplete baseline
blocks approval with PRJ-E-001, PRJ-E-002, or PRJ-E-015.

### 6.2 PRJ-PROC-002 — Planning and scheduling

**Purpose:** Build a feasible, resourced schedule and identify the critical path before work starts.

**Actors:** Project Manager, Resource Manager, Team Member.

**Trigger:** Project approval or an approved scope or schedule change.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Project Manager | Create tasks under leaf work-breakdown nodes with duration and effort. | PRJ-FR-007 | Task list |
| 2 | Project Manager | Link tasks with dependency type and lag. | PRJ-FR-008 | Dependency network |
| 3 | Project Manager | Run the schedule and review float and critical path. | PRJ-FR-009, PRJ-ALG-001 | Scheduled dates |
| 4 | Resource Manager | Assign employees and confirm capacity. | PRJ-FR-012, PRJ-FR-037 | Assignments |
| 5 | Project Manager | Define milestones and acceptance criteria. | PRJ-FR-011 | Milestones |
| 6 | Project Director | Approve the schedule baseline. | PRJ-FR-009 | Baseline schedule |

**Outputs:** Approved schedule, critical path, assignments, milestones, and resource plan.

**Exceptions:** A cycle blocks scheduling with PRJ-E-005; an overallocation blocks assignment with
PRJ-E-008; a task outside the project date range is rejected with PRJ-E-006.

### 6.3 PRJ-PROC-003 — Time capture, approval, and cost

**Purpose:** Capture approved time once and convert it into project labor cost and billable evidence.

**Actors:** Team Member, Timesheet Approver, Project Controller.

**Trigger:** End of the daily or weekly time period.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Team Member | Capture dated time against project, task, and activity. | PRJ-FR-014 | Draft timesheet |
| 2 | Team Member | Submit the timesheet within the policy deadline. | PRJ-FR-015 | Submitted timesheet |
| 3 | Timesheet Approver | Review coding and billable status. | PRJ-FR-016 | Approved or rejected timesheet |
| 4 | System | Create labor cost actuals at the snapshotted cost rate. | PRJ-ALG-002 | Cost actuals |
| 5 | System | Release billable time for billing and emit the approval event. | PRJ-FR-016, §7.4 | Billing evidence |
| 6 | Project Controller | Lock time at billing or period close. | PRJ-FR-019 | Locked time |

**Outputs:** Approved timesheet, labor cost actuals, billable-time evidence, time lock.

**Exceptions:** Self-approval is rejected with PRJ-E-012; locked time requires an adjustment with
PRJ-E-009; a duplicate line is rejected with PRJ-E-011.

### 6.4 PRJ-PROC-004 — Budget, commitment, and cost control

**Purpose:** Keep approved budget, open commitments, and actual cost aligned and explain every
variance.

**Actors:** Project Controller, Project Manager, Finance Manager.

**Trigger:** Monthly control cycle, commitment request, or cost posting.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Project Controller | Approve the budget version and set the current baseline. | PRJ-FR-020 | Approved budget |
| 2 | Project Manager | Record commitments for subcontracts and purchase obligations. | PRJ-FR-021 | Commitments |
| 3 | System | Consume commitments as actual cost or supplier invoices arrive. | PRJ-FR-021, PRJ-FR-022 | Consumed commitments |
| 4 | Project Controller | Review budget, commitment, and actual variance. | PRJ-FR-022, PRJ-CALC-009 | Variance report |
| 5 | Project Controller | Run cost allocation for shared pools. | PRJ-FR-023, PRJ-ALG-005 | Allocated cost |
| 6 | Finance Manager | Approve an overrun or escalate to change control. | PRJ-FR-033, PRJ-BR-022 | Approved overrun or change |

**Outputs:** Approved budget, commitments, actual cost, allocation result, variance analysis.

**Exceptions:** A commitment above available budget is blocked with PRJ-E-016; unbudgeted cost is
rejected with PRJ-E-017; an allocation that does not balance is rejected with PRJ-E-018.

### 6.5 PRJ-PROC-005 — Billing and revenue recognition

**Purpose:** Bill the customer under the contract and recognize revenue and cost in the same period.

**Actors:** Billing Specialist, Project Accountant, Finance Manager.

**Trigger:** Billing date, milestone acceptance, period end, or retainer period start.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Billing Specialist | Determine the billing basis and prepare the request. | PRJ-FR-026, PRJ-FR-027, PRJ-FR-028 | Draft billing request |
| 2 | Billing Specialist | Apply retention and check the contract-value cap. | PRJ-FR-032, PRJ-CALC-003 | Net request |
| 3 | Project Accountant | Submit the request to SAL or ACR. | PRJ-FR-030 | Accepted or rejected request |
| 4 | Project Accountant | Run revenue and cost recognition for the period. | PRJ-FR-031, PRJ-ALG-004 | Recognition record |
| 5 | Finance Manager | Approve the recognition; the Project Accountant sends the instruction to GNL. | PRJ-FR-031 | Posted revenue and cost |
| 6 | Project Accountant | Reconcile contract asset, contract liability, and billing. | PRJ-CALC-004, PRJ-RPT-009 | Reconciled position |

**Outputs:** Customer invoice request, accepted billing, recognition record, GNL acceptance reference.

**Exceptions:** Billing before milestone acceptance is rejected with PRJ-E-020; a contract-value
breach is rejected with PRJ-E-021; missing forecast blocks recognition with PRJ-E-023; a closed GNL
period blocks the instruction with PRJ-E-024.

### 6.6 PRJ-PROC-006 — Change control

**Purpose:** Control scope, schedule, cost, contract, billing-method, and recognition-method changes.

**Actors:** Project Manager, Project Director, Finance Manager, Customer Representative.

**Trigger:** Customer change order, scope discovery, schedule slip, cost overrun, or contract
variation.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Project Manager | Raise the change request with impact amount and days. | PRJ-FR-033 | Draft change request |
| 2 | Project Controller | Assess budget, forecast, and billing impact. | PRJ-FR-036 | Impact assessment |
| 3 | Customer Representative | Confirm commercial acceptance where required. | PRJ-FR-033 | Customer evidence |
| 4 | Project Director or Finance Manager | Approve within delegated authority. | PRJ-FR-033, PRJ-BR-036 | Approved change |
| 5 | Project Controller | Create the revised budget version and contract value. | PRJ-FR-034 | Revised baseline |
| 6 | Project Manager | Update schedule and communicate the change. | PRJ-FR-009, PRJ-FR-033 | Implemented change |

**Outputs:** Approved change request, revised budget, revised contract value, updated schedule.

**Exceptions:** Unapproved implementation is rejected with PRJ-E-032; approval above authority is
rejected with PRJ-E-030; a closed project rejects changes with PRJ-E-033.

### 6.7 PRJ-PROC-007 — Resource planning and utilization

**Purpose:** Match project demand to available capacity and measure billable utilization.

**Actors:** Resource Manager, Project Manager, Project Controller.

**Trigger:** Portfolio planning, monthly resource review, or a new project approval.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Project Manager | Submit role and period demand from the project plan. | PRJ-FR-037 | Demand |
| 2 | Resource Manager | Confirm available capacity by employee and role. | PRJ-FR-037, PRJ-CALC-007 | Supply |
| 3 | Resource Manager | Resolve gaps, overallocation, and hiring needs. | PRJ-FR-037, PRJ-E-008 | Staffing plan |
| 4 | Project Controller | Calculate utilization against target. | PRJ-FR-038, PRJ-CALC-007 | Utilization result |
| 5 | Project Director | Approve the staffing baseline. | PRJ-FR-037 | Approved plan |

**Outputs:** Resource plan, capacity gap, staffing baseline, utilization report.

**Exceptions:** An unapproved overallocation is rejected with PRJ-E-008; a role with no available
capacity creates a gap that must be resolved before the plan is approved.

### 6.8 PRJ-PROC-008 — Project closure and retention release

**Purpose:** Close the project with complete financial, contractual, and documentary evidence.

**Actors:** Project Manager, Project Accountant, Project Director, Finance Manager.

**Trigger:** Final deliverable acceptance or contract termination.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Project Manager | Complete tasks, milestones, and handover evidence. | PRJ-FR-010, PRJ-FR-011 | Completion evidence |
| 2 | Project Accountant | Confirm all time, cost, commitments, and billing are final. | PRJ-FR-019, PRJ-FR-022, PRJ-FR-030 | Final financials |
| 3 | Project Accountant | Decide retention release, hold, or write-off. | PRJ-FR-040 | Retention decision |
| 4 | Project Manager | Run the closure checklist. | PRJ-FR-039, PRJ-ALG-007 | Closure record |
| 5 | Project Director | Approve closure within authority. | PRJ-FR-039 | Closed project |
| 6 | Internal Auditor | Sample closure evidence and retention release. | PRJ-FR-042 | Audit evidence |

**Outputs:** Closed project, final cost, final revenue, final billing, retention decision, evidence
hash.

**Exceptions:** An open milestone or missing document blocks closure with PRJ-E-020 or PRJ-E-026; an
incomplete checklist blocks closure with PRJ-E-033.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers are HRS, GNL, and ACR, represented by the local views in §2.2 and the
contracts in §7.2 and §7.3. Optional peers are SAL, EXP, TNA, MDM, and DOC; their contracts are in
§7.2 and §7.3 and their degraded modes are in §7.7. Every external entity used normatively has a
local view in §2.2. Every event, status, error, and convention used normatively is defined in this
file.

PRJ owns projects, work-breakdown structure, tasks, dependencies, milestones, calendars,
assignments, timesheets, budget versions, commitments, cost actuals, cost allocation rules, billing
plans, billing requests, change requests, forecasts, recognition records, retention records, and
closure records. PRJ does not own the employee master, the customer master, the supplier invoice,
the sales order, the expense claim, the ledger, the invoice, the payment, the document repository, or
the payroll result.

| Data | Owner | PRJ access | PRJ write behavior |
|---|---|---|---|
| Projects, work-breakdown structure, tasks, dependencies, milestones, calendars, assignments, timesheets, budgets, commitments, cost actuals, billing plans, billing requests, change requests, forecasts, recognition, retention, closure | PRJ | Read and write | PRJ is the sole writer. |
| Employee, manager, employment status, standard hours, cost rate reference | HRS | Read-only view | Never written by PRJ. |
| Customer, legal name, default currency, tax registration, payment terms | MDM | Read-only view | Never written by PRJ. |
| Ledger period status, functional currency, posted project cost | GNL | Read-only view | Never written by PRJ. |
| Customer invoice, receivable open item, invoice posting | ACR | Request and response | PRJ never issues or posts an invoice. |
| Sales order, order pricing, delivery | SAL | Read-only view and request | PRJ never changes an order. |
| Expense claim, receipt, reimbursement | EXP | Read-only view | Never written by PRJ. |
| Punch, attendance, approved time | TNA | Read-only view | Never written by PRJ. |
| Document content, version, retention, legal hold | DOC | Read-only view and reference | Never written by PRJ. |
| Journal entry, debit and credit, accounting period | GNL | Instruction only | PRJ posts no journal; GNL posts. |

### 7.2 Required Inbound Interfaces

#### EXT-PRJ-HRS-01 — Consume employee, role, and capacity data (v1.0.0)

- **Direction:** Inbound request/response (HRS → PRJ).
- **Dependency:** Required.
- **Owner:** Human Resources (HRS).
- **Consumer:** PRJ.
- **Purpose:** Supply active employees, role, manager, legal entity, employment status, standard
  hours, availability, and reference cost rate for assignment, timesheet approval, and utilization.
- **Trigger:** Daily sync, new hire, transfer, termination, or assignment creation.
- **Request:** `{"tenant_id": "uuid", "as_of": "2026-12-01", "employee_ids": [], "include_capacity": true}`
- **Response:**

```json
{
  "as_of": "2026-12-01",
  "employees": [
    {
      "employee_id": "uuid",
      "display_name": "string",
      "legal_entity_id": "uuid",
      "manager_id": "uuid",
      "job_role": "Senior Engineer",
      "employment_status": "Active",
      "standard_hours_per_week": "40.00",
      "cost_rate": "25.00",
      "currency": "USD",
      "available_hours": "160.00",
      "valid_from": "2026-01-01",
      "valid_to": null
    }
  ],
  "hash": "hex64"
}
```

- **Success result:** The employee and capacity view is current, hashed, and available to assignment
  and approval.
- **Business errors:** PRJ-E-025 currency mismatch; PRJ-E-028 employee inactive or unavailable;
  PRJ-E-034 no effective rate.
- **Idempotency:** The key is `tenant_id` and `as_of`; a replay returns the same view and hash.
- **Timing:** Daily, before assignment approval, and before timesheet approval when the employee
  status is in doubt.
- **Standalone stub:** A manual employee, capacity, and rate register with the same fields; a file
  import is permitted for acceptance.
- **Data ownership:** HRS owns the employee and employment data; PRJ stores the local view, the
  snapshot used for an assignment, and the hash.
- **Conformance scenarios:**
  1. An active employee with a 40-hour week and a 25.00 USD cost rate is accepted and becomes
     assignable.
  2. A terminated employee is rejected with PRJ-E-028 and cannot be assigned.
  3. A replay with the same `as_of` returns the same hash and creates no duplicate view.

#### EXT-PRJ-GNL-01 — Read period status and posted project cost (v1.0.0)

- **Direction:** Inbound request/response (GNL → PRJ).
- **Dependency:** Required.
- **Owner:** General Ledger (GNL).
- **Consumer:** PRJ.
- **Purpose:** Confirm whether a period accepts a recognition instruction and supply posted cost
  lines tagged with the project dimension for actual-cost and profitability reporting.
- **Trigger:** Period-end recognition, daily cost sync, or profitability inquiry.
- **Request:** `{"tenant_id": "uuid", "ledger_id": "uuid", "period_id": "uuid", "project_dimension": "PRJ-2026-014", "cursor": "string"}`
- **Response:**

```json
{
  "period": {"period_id": "uuid", "status": "Open", "start": "2026-12-01", "end": "2026-12-31", "functional_currency": "USD"},
  "cost_lines": [
    {"journal_id": "uuid", "journal_line_id": "uuid", "posting_date": "2026-12-05", "account_purpose": "project_subcontract_cost", "amount": "1250.00", "currency": "USD", "project_dimension": "PRJ-2026-014", "wbs_dimension": "1.1", "cost_center": "CC-100"}
  ],
  "next_cursor": "string",
  "hash": "hex64"
}
```

- **Success result:** The period status and the cost lines after the cursor are returned with a hash.
- **Business errors:** PRJ-E-024 period closed or unavailable; PRJ-E-025 currency mismatch.
- **Idempotency:** The key is `tenant_id`, `ledger_id`, `period_id`, and the source cursor; a replay
  returns the same page and hash.
- **Timing:** Before every recognition run and on the daily cost sync.
- **Standalone stub:** A manual period-status table and a cost-line import with the same fields.
- **Data ownership:** GNL owns the ledger, period, and posted journal; PRJ stores the local period
  view and the cost actual derived from each journal line.
- **Conformance scenarios:**
  1. An open period with two project cost lines returns both lines and a next cursor; PRJ records
     two cost actuals.
  2. A closed period is returned with status `Closed`; PRJ blocks recognition with PRJ-E-024.
  3. A replay of the same cursor returns the same lines and creates no duplicate cost actuals.

**Optional inbound interfaces.** The following interfaces are optional. Their degraded modes are
defined in §7.7.

#### EXT-PRJ-EXP-01 — Consume approved project expense actuals (v1.0.0)

- **Direction:** Inbound event and request/response (EXP → PRJ).
- **Dependency:** Optional; manual project expense entry is the fallback.
- **Owner:** Expense Management (EXP).
- **Consumer:** PRJ.
- **Purpose:** Supply approved expense claim lines coded to a project and task, with amount, cost
  category, billable flag, and receipt reference.
- **Trigger:** `evt.exp.claim.approved` or a scheduled claim sync.
- **Request:** `{"tenant_id": "uuid", "claim_id": "uuid", "claim_line_id": "uuid"}`
- **Response:**

```json
{
  "claim_id": "uuid",
  "claim_line_id": "uuid",
  "employee_id": "uuid",
  "project_id": "uuid",
  "task_id": "uuid",
  "expense_date": "2026-12-03",
  "amount": "480.00",
  "currency": "AED",
  "cost_category": "TRAVEL",
  "billable": true,
  "receipt_ref": "uuid",
  "status": "Approved"
}
```

- **Success result:** One project cost actual with source `EXPENSE`, the claim identifiers, and the
  receipt reference.
- **Business errors:** PRJ-E-017 invalid or missing project coding; PRJ-E-025 currency mismatch.
- **Idempotency:** The key is `tenant_id`, `claim_id`, and `claim_line_id`; a replay returns the
  original cost actual.
- **Timing:** At claim approval and on the daily actual-cost sync.
- **Standalone stub:** A manual expense import with the same fields and a receipt reference.
- **Data ownership:** EXP owns the claim, receipt, policy decision, and reimbursement; PRJ stores the
  project cost actual and the source reference.
- **Conformance scenarios:**
  1. An approved 480.00 AED travel line is imported into an AED project and creates one cost actual.
  2. A claim line without a project is rejected with PRJ-E-017 and remains available in EXP.
  3. The same claim line is replayed and no second cost actual is created.

#### EXT-PRJ-TNA-01 — Consume approved time entries (v1.0.0)

- **Direction:** Inbound event and request/response (TNA → PRJ).
- **Dependency:** Optional; local timesheets are the fallback.
- **Owner:** Time and Attendance (TNA).
- **Consumer:** PRJ.
- **Purpose:** Supply approved time by employee, project, task, date, hours, and billable flag when
  time capture is performed in TNA rather than in PRJ.
- **Trigger:** `evt.tna.timesheet.approved` or a scheduled time sync.
- **Request:** `{"tenant_id": "uuid", "tna_timesheet_id": "uuid", "period_start": "2026-12-01", "period_end": "2026-12-07"}`
- **Response:**

```json
{
  "tna_timesheet_id": "uuid",
  "employee_id": "uuid",
  "approved_at": "2026-12-08T09:15:00+04:00",
  "entries": [
    {"time_entry_id": "uuid", "work_date": "2026-12-01", "project_code": "PRJ-2026-014", "task_code": "2.1.3", "hours": "7.5000", "billable": true}
  ],
  "hash": "hex64"
}
```

- **Success result:** PRJ time entries with source `TNA`, the TNA identifiers, and the approved
  hours; a replay is idempotent.
- **Business errors:** PRJ-E-011 duplicate source entry; PRJ-E-017 unmapped project or task;
  PRJ-E-025 currency mismatch on the rate source.
- **Idempotency:** The key is `tenant_id`, `tna_timesheet_id`, and the payload hash; a replay returns
  the original import result.
- **Timing:** After TNA approval and before the PRJ time lock.
- **Standalone stub:** A manual timesheet import or local PRJ timesheet with the same fields.
- **Data ownership:** TNA owns the punch, attendance, and approved time; PRJ stores the project time
  evidence, cost actual, and billable amount derived from it.
- **Conformance scenarios:**
  1. An approved TNA timesheet with two entries imports both and creates two PRJ time entries.
  2. A replayed hash imports nothing and returns the original result.
  3. An entry with an unknown project code is rejected with PRJ-E-017 without discarding valid
     entries.

#### EXT-PRJ-MDM-01 — Read customer and legal-entity reference data (v1.0.0)

- **Direction:** Inbound request/response (MDM → PRJ).
- **Dependency:** Optional; a manual customer register is the fallback.
- **Owner:** Master Data Management (MDM).
- **Consumer:** PRJ.
- **Purpose:** Identify the customer, legal name, default currency, payment terms, and tax
  registration needed for the project and billing request.
- **Trigger:** Project creation, project approval, or billing request.
- **Request:** `{"tenant_id": "uuid", "customer_id": "uuid", "as_of": "2026-12-01"}`
- **Response:** `{"customer_id": "uuid", "legal_name": "string", "default_currency": "USD", "payment_term_id": "uuid", "tax_registration": "string", "status": "Active", "hash": "hex64"}`
- **Success result:** The customer view is current, active, and hashed; the project stores a name and
  currency snapshot.
- **Business errors:** PRJ-E-002 inactive or missing customer; PRJ-E-025 customer currency differs
  from the project contract currency and no approved conversion exists.
- **Idempotency:** The key is `tenant_id`, `customer_id`, and `as_of`; a replay returns the same view
  and hash.
- **Timing:** At project creation, project approval, and billing request.
- **Standalone stub:** A manual customer register with the same fields.
- **Data ownership:** MDM owns the customer record; PRJ stores the identifier, the name and currency
  snapshot, and the hash used for the business event.
- **Conformance scenarios:**
  1. An active customer with USD default currency is accepted for a USD project.
  2. A blocked customer is rejected with PRJ-E-002 and no project is created.
  3. A replay with the same `as_of` returns the same hash and creates no duplicate snapshot.

### 7.3 Provided Outbound Interfaces

#### EXT-PRJ-GNL-02 — Submit revenue and cost recognition instruction (v1.0.0)

- **Direction:** Outbound request/response (PRJ → GNL).
- **Dependency:** Required.
- **Owner:** PRJ.
- **Consumer:** General Ledger (GNL).
- **Purpose:** Ask GNL to post the revenue, cost of sales, contract asset, contract liability, and
  retention consequence of an approved recognition record. PRJ does not post; GNL determines the
  accounts, debits, credits, and journal.
- **Trigger:** `RevenueRecognition` reaches `Approved` and the GNL period is open.
- **Request:**

```json
{
  "instruction_id": "uuid",
  "source_event_id": "PRJ-REC-2026-12-0007",
  "instruction_type": "REVENUE_AND_COST",
  "tenant_id": "uuid",
  "legal_entity_id": "uuid",
  "project_id": "uuid",
  "period_id": "uuid",
  "recognition_method": "COST_TO_COST",
  "amounts": {
    "current_revenue": "25000.00",
    "current_cost": "20000.00",
    "contract_asset": "15000.00",
    "contract_liability": "0.00",
    "currency": "USD"
  },
  "dimensions": {"project": "PRJ-2026-014", "wbs": "2.1", "cost_center": "CC-100"},
  "reverses_instruction_id": null
}
```

- **Response:** `{"status": "Accepted", "journal_id": "uuid", "posted_at": "datetime"}` or `{"status": "Rejected", "reason_code": "PERIOD_CLOSED", "message": "string"}`
- **Success result:** GNL posts the instruction and returns a journal identifier; PRJ records the
  peer journal reference and the recognition becomes `Accepted`.
- **Business errors:** PRJ-E-021 contract-value cap; PRJ-E-023 missing or invalid recognition basis;
  PRJ-E-024 period closed; PRJ-E-025 currency mismatch; PRJ-E-037 instruction rejected by GNL.
- **Idempotency:** The key is `source_event_id`; a replay returns the original journal identifier and
  does not post twice.
- **Timing:** Before the period closes and before PRJ reports the recognition as posted.
- **Standalone stub:** A ledger stub that accepts an instruction, validates period status and
  currency, stores it, and returns a deterministic journal identifier; it rejects duplicates and
  closed periods.
- **Data ownership:** PRJ owns the recognition computation and evidence; GNL owns the journal,
  account determination, period, and ledger balance. PRJ never writes a journal line.
- **Conformance scenarios:**
  1. An approved recognition for an open period is accepted once and returns a journal identifier.
  2. A replay of the same `source_event_id` returns the original journal identifier with no second
     posting.
  3. A closed period is rejected with a peer reason mapped to PRJ-E-024; the recognition remains
     `Approved` and no journal exists.

#### EXT-PRJ-ACR-01 — Request a customer invoice (v1.0.0)

- **Direction:** Outbound request/response (PRJ → ACR).
- **Dependency:** Required.
- **Owner:** PRJ.
- **Consumer:** Accounts Receivable (ACR).
- **Purpose:** Ask ACR to issue the customer invoice for an accepted billing request, including
  project, customer, contract reference, billing lines, retention, currency, and tax-relevant
  references. ACR determines tax and posts the receivable and revenue.
- **Trigger:** Billing request reaches `Approved`.
- **Request:**

```json
{
  "billing_request_id": "uuid",
  "billing_request_version": 1,
  "tenant_id": "uuid",
  "legal_entity_id": "uuid",
  "project_id": "uuid",
  "project_number": "PRJ-2026-014",
  "customer_id": "uuid",
  "contract_reference": "CT-2026-014",
  "invoice_date": "2026-12-31",
  "currency": "USD",
  "lines": [
    {"line_type": "TIME", "description": "December services", "quantity_hours": "120.0000", "unit_rate": "85.00", "net_amount": "10200.00"},
    {"line_type": "EXPENSE", "description": "Reimbursable travel", "net_amount": "1250.00"}
  ],
  "subtotal": "11450.00",
  "retention_amount": "1145.00",
  "net_amount": "10305.00",
  "payment_term_id": "uuid"
}
```

- **Response:** `{"status": "Accepted", "invoice_id": "uuid", "invoice_number": "string"}` or `{"status": "Rejected", "reason_code": "string", "message": "string"}`
- **Success result:** ACR accepts the request, issues the invoice, and returns the invoice reference;
  PRJ records `Invoiced`.
- **Business errors:** PRJ-E-021 contract-value cap; PRJ-E-024 closed accounting period; PRJ-E-026
  missing or expired document; PRJ-E-031 destination rejection.
- **Idempotency:** The key is `billing_request_id` and `billing_request_version`; a replay returns
  the original invoice reference and does not issue a second invoice.
- **Timing:** At the billing date; the request is submitted before the invoice is reported as issued.
- **Standalone stub:** An invoice stub that accepts the request, validates customer, currency,
  period, and duplicate key, stores it, and returns a deterministic invoice identifier; it rejects
  duplicates.
- **Data ownership:** PRJ owns the billing determination, contract cap, retention, and project
  evidence; ACR owns the customer invoice, tax determination, receivable, and journal.
- **Conformance scenarios:**
  1. A 10,305.00 USD request is accepted and returns an invoice reference; PRJ becomes `Invoiced`.
  2. A replay with the same request identifier and version returns the original invoice and creates
     no second invoice.
  3. A rejection for a missing tax registration maps to PRJ-E-031; the request becomes `Rejected`
     and no invoice exists.

**Optional outbound interfaces.** The following interfaces are optional. Their degraded modes are
defined in §7.7.

#### EXT-PRJ-SAL-01 — Release an order-based billing milestone to SAL (v1.0.0)

- **Direction:** Outbound request/response (PRJ → SAL).
- **Dependency:** Optional; direct ACR invoicing is the fallback.
- **Owner:** PRJ.
- **Consumer:** Sales and Order Management (SAL).
- **Purpose:** Release an accepted milestone or installment to an order-driven sales process so SAL
  can confirm the billing event before ACR invoices it.
- **Trigger:** Billing request reaches `Approved` and the billing plan destination is `SAL`.
- **Request:** `{"tenant_id": "uuid", "billing_request_id": "uuid", "sales_order_id": "uuid", "milestone_id": "uuid", "amount": "150000.00", "currency": "USD", "accepted_at": "datetime"}`
- **Response:** `{"status": "Accepted", "release_id": "uuid"}` or `{"status": "Rejected", "reason_code": "string"}`
- **Success result:** SAL accepts the release and returns a release reference; PRJ then routes the
  invoice request to ACR or records the SAL invoice reference.
- **Business errors:** PRJ-E-020 milestone not accepted; PRJ-E-026 missing document; PRJ-E-031
  destination rejection.
- **Idempotency:** The key is `billing_request_id` and `milestone_id`; a replay returns the same
  release reference.
- **Timing:** After milestone acceptance and before invoice issuance.
- **Standalone stub:** A release stub that validates the order, amount, currency, and duplicate key
  and returns a deterministic release identifier.
- **Data ownership:** SAL owns the sales order, price, and delivery; PRJ owns the milestone
  acceptance and billing determination.
- **Conformance scenarios:**
  1. An accepted milestone is released to SAL and a release reference is returned.
  2. A replay of the same milestone returns the same release reference.
  3. A cancelled sales order rejects the release with PRJ-E-031; no invoice is requested.

#### EXT-PRJ-DOC-01 — Register and confirm project documents (v1.0.0)

- **Direction:** Outbound request/response for registration and inbound lookup (PRJ ↔ DOC).
- **Dependency:** Optional; a manual document reference is the fallback.
- **Owner:** Document Management (DOC).
- **Consumer:** PRJ.
- **Purpose:** Register or confirm the contract, change order, milestone acceptance certificate,
  timesheet evidence, billing evidence, and handover document, including version, status, effective
  date, expiry date, and hash.
- **Trigger:** Project approval, milestone acceptance, billing request, or closure.
- **Request:** `{"tenant_id": "uuid", "document_id": "uuid", "document_type": "ACCEPTANCE", "object_type": "Milestone", "object_id": "uuid", "required_status": "Approved"}`
- **Response:** `{"document_id": "uuid", "version": "3", "status": "Approved", "effective_date": "2026-12-01", "expiry_date": null, "hash": "hex64"}`
- **Success result:** The document reference is confirmed current and linked to the business object.
- **Business errors:** PRJ-E-026 document missing, expired, or superseded.
- **Idempotency:** The key is `tenant_id`, `document_id`, and `version`; a lookup is read-only and a
  registration replay returns the same reference.
- **Timing:** At approval, billing, and closure; before the event is committed.
- **Standalone stub:** A manual document register with the same fields; the hash is recorded from the
  supplied evidence.
- **Data ownership:** DOC owns document content, version, retention, and legal hold; PRJ stores the
  document identifier, version, status snapshot, and hash needed for audit.
- **Conformance scenarios:**
  1. A current approved acceptance certificate satisfies the milestone evidence requirement.
  2. An expired certificate blocks billing with PRJ-E-026.
  3. A superseded version remains linked to the historical business event while a newer version is
     shown as current.

### 7.4 Published Events

PRJ publishes business facts after the local transaction is committed. The ordering key is
`tenant_id` plus `project_id` unless stated otherwise. Every event carries `event_id`, `event_name`,
`event_version`, `tenant_id`, `occurred_at`, and `source_document_id`; consumers treat an unknown
event name as ignorable and an out-of-order event as a trigger to reread the current state.

| Event | Trigger | Payload | Consumers |
|---|---|---|---|
| `evt.prj.project.approved` | Project moves to `Approved`. | tenant, project, customer, legal entity, contract value, currency, approved by | GNL, ACR, SAL, audit |
| `evt.prj.project.status_changed` | Any lifecycle transition. | tenant, project, from status, to status, reason, actor | GNL, ACR, SAL, audit |
| `evt.prj.task.completed` | Task moves to `Completed`. | tenant, project, task, actual finish, percent complete | Project team, audit |
| `evt.prj.milestone.accepted` | Milestone moves to `Accepted`. | tenant, project, milestone, accepted at, accepted by, billing amount | SAL, ACR, audit |
| `evt.prj.timesheet.approved` | Timesheet moves to `Approved`. | tenant, employee, project, period, total hours, billable hours, approver | GNL, ACR, audit |
| `evt.prj.budget.approved` | Budget version moves to `Approved`. | tenant, project, version, total amount, contingency, currency | GNL, audit |
| `evt.prj.change.approved` | Change request moves to `Approved`. | tenant, project, change type, impact amount, impact days, contract value after | GNL, SAL, ACR, audit |
| `evt.prj.billing.requested` | Billing request moves to `Submitted`. | tenant, project, request, method, net amount, retention, destination | ACR, SAL, audit |
| `evt.prj.revenue.recognized` | Recognition moves to `Accepted`. | tenant, project, period, method, current revenue, current cost, journal | GNL, audit |
| `evt.prj.forecast.updated` | Forecast moves to `Approved`. | tenant, project, version, EAC, ETC, percent complete, margin | GNL, audit |
| `evt.prj.project.closed` | Project moves to `Closed`. | tenant, project, final cost, final revenue, final billing, retention decision | GNL, ACR, SAL, audit |

```json
{
  "event_name": "evt.prj.billing.requested",
  "event_version": "1.0.0",
  "event_id": "uuid",
  "tenant_id": "uuid",
  "occurred_at": "2026-12-31T18:00:00+04:00",
  "source_document_id": "uuid",
  "payload": {
    "project_id": "uuid",
    "project_number": "PRJ-2026-014",
    "billing_request_id": "uuid",
    "billing_method": "TIME_AND_MATERIALS",
    "currency": "USD",
    "net_amount": "10305.00",
    "retention_amount": "1145.00",
    "destination": "ACR"
  }
}
```

### 7.5 Consumed Events

PRJ consumes the following events. A duplicate event is ignored by its declared key; an event older
than the current local state is ignored after a state comparison; an unknown event name is logged and
ignored; a malformed payload is rejected and parked for business review.

| Event | Source | Reaction | Duplicate and ordering behavior |
|---|---|---|---|
| `evt.hrs.employee.changed` | HRS | Refresh the employee view; flag assignments, timesheets, or approvals that need review. | Key is employee and effective date; an older event does not overwrite a newer snapshot. |
| `evt.hrs.employee.terminated` | HRS | Block new assignments and flag open timesheets for final approval. | Key is employee and termination date; a duplicate is ignored. |
| `evt.tna.timesheet.approved` | TNA | Import approved time as PRJ time evidence with source `TNA`. | Key is TNA timesheet and hash; an out-of-order event is reconciled by period. |
| `evt.exp.claim.approved` | EXP | Import project-coded expense actuals. | Key is claim and claim line; a duplicate creates no actual cost. |
| `evt.gnl.period.status_changed` | GNL | Refresh the period view and block or enable recognition. | Key is ledger and period; the latest effective status wins. |
| `evt.gnl.journal.posted` | GNL | Reconcile posted project cost with PRJ cost actuals and record the peer journal reference. | Key is journal; a duplicate is ignored; an out-of-period journal is flagged. |
| `evt.acr.invoice.posted` | ACR | Confirm that a billing request was invoiced and record the invoice reference. | Key is billing request and invoice; a duplicate is ignored. |
| `evt.acr.invoice.reversed` | ACR | Flag the related billing request and create a billing adjustment task. | Key is invoice; an older reversal does not overwrite a later credit. |
| `evt.sal.order.confirmed` | SAL | Confirm the order reference and contract value for an order-driven project. | Key is sales order; an older confirmed event does not overwrite a newer version. |
| `evt.doc.document.published` | DOC | Refresh the document reference and required-document status. | Key is document and version; the latest version supersedes older versions. |

### 7.6 General Ledger Posting Contract

**PRJ posts no journal entries.** It owns no ledger account, no debit-and-credit template, no
accounting period, and no journal identifier of its own. PRJ computes project cost, billing,
revenue, and retention evidence; it never writes a journal line, never balances a debit and credit,
and never changes a ledger balance. ACR posts the customer invoice and receivable. GNL posts revenue,
cost of sales, contract assets, contract liabilities, and retention consequences through
`EXT-PRJ-GNL-02`.

| PRJ business event | Recipient | Instruction or request | Posting owner |
|---|---|---|---|
| Approved billing request | ACR | Issue customer invoice for the billing lines, retention, and net amount. | ACR posts the receivable, revenue, and tax. |
| Accepted milestone released to an order-driven sale | SAL | Confirm the billing event against the sales order. | SAL confirms; ACR posts the invoice. |
| Period revenue and cost recognition | GNL | Post current revenue, current cost of sales, contract asset, contract liability, and retention consequence. | GNL determines accounts and posts. |
| Retention release or write-off | ACR | Issue a retention release invoice or credit adjustment. | ACR posts the adjustment. |
| Cost actual from GNL | GNL | Read-only cost line with the project dimension. | GNL already posted the cost. |
| Cost actual from EXP | EXP | Read-only approved expense line. | EXP and ACP own the expense and supplier journal. |

**Recognition instruction contract.** PRJ sends only the business amounts and dimensions. GNL maps
the instruction type to its configured account purposes, determines debit and credit, validates the
period, and returns a journal identifier. The instruction is not a journal and contains no debit or
credit side.

- `instruction_type`: `REVENUE_AND_COST`, `REVENUE_ADJUSTMENT`, `COST_ADJUSTMENT`, or
  `RETENTION_RELEASE`.
- `amounts`: exact decimal strings in the project contract currency; no binary floating point.
- `dimensions`: project, work-breakdown node, legal entity, cost center, and any required GNL
  dimension values.
- `source_event_id`: unique per project, period, instruction type, and recognition version.
- `reverses_instruction_id`: present only when reversing a previously accepted instruction.

**Timing and rejection.** PRJ submits only when the GNL period is `Open`. If GNL rejects the
instruction, the recognition remains `Approved`, no peer journal reference is stored, and the
business actor sees the mapped local error (PRJ-E-024 for a closed period, PRJ-E-025 for a currency
mismatch, or PRJ-E-037 for a GNL rejection). PRJ retries only with the same
`source_event_id`; a changed amount requires a new recognition version and a new instruction.

**Reversal.** A reversal sends a new instruction with `reverses_instruction_id` and the negation of
the original amounts. The original recognition and journal reference remain immutable. GNL owns the
reversal journal and the period rule.

**No residual and no rounding line.** PRJ computes each recognized amount to the currency minor unit
before submission. It never sends a rounding residual to GNL and never asks GNL to balance a journal.
If the computed contract position changes, PRJ issues a new recognition version rather than an
adjusting journal line.

**Idempotency.** `source_event_id` is unique per tenant, project, period, instruction type, and
recognition version. A replay returns the original acceptance and journal identifier; it never posts
twice. GNL may reject a duplicate with a peer reason that PRJ maps to PRJ-E-037.

### 7.7 Standalone and Degraded Modes

| Missing peer | Capability lost | What still works | Actor message | Retained data | Production permission |
|---|---|---|---|---|---|
| HRS | Live employee, manager, capacity, and cost-rate feed | Manual employee register; assignment, approval, and utilization | "Employee data is from a manual register; verify employment status and rate." | Employee view, rate snapshot, hash | Allowed only as an approved contingency with monthly reconciliation; full production requires HRS. |
| GNL | Live period status and posted project cost | Local cost entry, recognition calculation, cost reporting | "Ledger period and cost feed are unavailable; recognition is held." | Recognition record, cost actuals, pending instruction list | Allowed for development and acceptance; production requires GNL before recognition is submitted. |
| ACR | Direct customer invoice issuance | Billing determination, retention, export file | "Invoice destination is unavailable; billing request is held." | Billing request, lines, retention, export | Allowed only as an approved contingency with manual invoice control; full production requires ACR. |
| SAL | Order-based milestone release | Direct ACR billing or billing export | "Order release is unavailable; the billing request remains held." | Milestone, release request, contract reference | Allowed if ACR or a manual order control is available. |
| EXP | Approved expense actuals | Manual project expense entry with receipt reference | "Expense feed is unavailable; expenses are manually coded and flagged." | Manual actual, receipt reference, source flag | Allowed with monthly reconciliation to EXP. |
| TNA | Approved time feed | Local PRJ timesheet capture and approval | "Time capture is local; TNA synchronization is pending." | Local timesheet, source flag, hash | Allowed; the capture source is visible on every line. |
| MDM | Customer and legal-entity reference data | Manual customer register and project snapshot | "Customer data is manual; confirm legal name, currency, and tax registration." | Customer snapshot, currency, hash | Allowed with a manual customer control. |
| DOC | Document version, expiry, and legal-hold service | Manual document reference and hash | "Document status is manually confirmed; verify expiry before billing." | Document reference, version, status, hash | Allowed for acceptance; production billing requires manual confirmation. |

A degraded mode is visible on every affected record, report, and event. PRJ never presents a manual
entry as a peer-confirmed record, and never releases a billing request or recognition instruction
that depends on a missing required peer without the explicit approved degraded-mode control.

### 7.8 Contract Test Scenarios

1. **Project approval:** A complete project with an approved budget and billing plan moves from
   `Draft` to `Active`; an incomplete project is rejected with PRJ-E-002.
2. **Schedule:** The four-task network in PRJ-ALG-001 produces the stated dates, float, and critical
   path; a cycle is rejected with PRJ-E-005.
3. **Timesheet approval:** A 40-hour timesheet at 25.00 USD creates a 1,000.00 USD labor cost actual;
   self-approval is rejected with PRJ-E-012.
4. **Time lock:** Locked time rejects a direct change with PRJ-E-009; an approved adjustment changes
   net time without changing the original.
5. **Budget control:** A commitment above available budget is blocked with PRJ-E-016 under `BLOCK`,
   warned under `WARN`, and accepted under `NONE`.
6. **Cost allocation:** A 12,000.00 USD pool allocated by 1,200, 800, and 1,000 hours produces
   4,800.00, 3,200.00, and 4,000.00 USD; a 10,000.00 USD equal split produces 3,333.33, 3,333.33,
   and 3,333.34 USD.
7. **Billing:** 120 hours at 85.00 USD plus 1,250.00 USD expenses with 10 percent retention produces
   a 10,305.00 USD request; a replay is idempotent; a contract-value breach is rejected with
   PRJ-E-021.
8. **Recognition:** A 25 percent completion on a 500,000.00 USD contract produces 125,000.00 USD
   cumulative revenue, 25,000.00 USD current revenue, and a 15,000.00 USD contract asset when
   cumulative billing is 110,000.00 USD.
9. **Change control:** An approved 25,000.00 USD change creates a 445,000.00 USD budget version and a
   525,000.00 USD contract value; an unapproved change is rejected with PRJ-E-032.
10. **Closure:** A complete checklist closes the project and releases 1,145.00 USD retention; an open
    milestone or missing document blocks closure with PRJ-E-020 or PRJ-E-026.

---

## 8. Reports and Inquiries

| ID | Report | Business question | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|---|
| PRJ-RPT-001 | Project register and status | Which projects are approved, active, on hold, closing, or closed? | Project | Legal entity, customer, manager, status, date range | Project number, name, customer, manager, contract value, currency, status, start, finish | Reconciles the project portfolio to the project master. |
| PRJ-RPT-002 | Work-breakdown and task schedule | What work is planned, by whom, and when? | Task | Project, work-breakdown node, status, date range | WBS code, task code, task, duration, effort, planned and actual dates, assignee, percent complete | Reconciles task effort to the project schedule baseline. |
| PRJ-RPT-003 | Critical path and float | Which tasks drive the project finish date? | Task | Project, as-of date | Early and late dates, total float, critical flag, predecessor and successor | Reconciles the schedule calculation to PRJ-ALG-001. |
| PRJ-RPT-004 | Timesheet register | What time was submitted, approved, rejected, or locked? | Timesheet | Employee, project, period, status, source | Employee, period, total hours, billable hours, status, approver, approval date, source | Reconciles approved time to labor cost actuals. |
| PRJ-RPT-005 | Billable time and billing variance | What approved time is billable and what has been billed? | Project × period × employee | Project, period, customer | Approved billable hours, billed hours, unbilled hours, bill rate, billable amount, variance | Reconciles billable time to billing requests. |
| PRJ-RPT-006 | Budget versus actual versus commitment | Is the project within budget, and what remains available? | Project × WBS × cost category | Project, period, cost category, version | Approved budget, actual cost, open commitment, available budget, utilization, variance | Reconciles budget, commitment, and actual cost under PRJ-CALC-009. |
| PRJ-RPT-007 | Cost allocation detail | How was a shared cost pool distributed and why? | Allocation run × target | Rule, date range, source pool | Rule, driver, weight, raw amount, allocated amount, residual, target project and WBS | Reconciles the allocated total to the source pool. |
| PRJ-RPT-008 | Billing schedule and status | What is due, requested, accepted, invoiced, or rejected? | Billing line | Project, customer, period, status, destination | Billing event, method, basis, retention, net amount, destination, status, invoice reference | Reconciles billing requests to invoices and contract value. |
| PRJ-RPT-009 | Revenue recognition and contract position | What revenue, cost, asset, and liability are recognized? | Project × period | Project, period, method, status | POC, cumulative and current revenue, cumulative and current cost, contract asset, contract liability, journal reference | Reconciles recognized revenue and cost to GNL and billing. |
| PRJ-RPT-010 | Project profitability | What is the project's revenue, cost, profit, and margin? | Project × period × WBS | Project, period, customer, manager | Revenue, cost, gross profit, margin percent, budget, forecast, variance | Reconciles profitability to recognition and actual cost. |
| PRJ-RPT-011 | Forecast and estimate at completion | What is the expected final cost, margin, and variance? | Project × forecast version | Project, as-of date, version | Actual cost, ETC, EAC, percent complete, forecast profit, margin, variance to budget | Reconciles the current forecast to PRJ-CALC-010. |
| PRJ-RPT-012 | Resource plan and capacity | Where is demand above or below available capacity? | Role × period × project | Period, role, legal entity, project | Planned hours, available hours, gap, FTE demand, overallocation flag | Reconciles the resource plan to assignments. |
| PRJ-RPT-013 | Utilization | How much approved time is billable against available capacity? | Employee × period | Period, employee, role, project, target | Billable hours, available hours, utilization percent, target, variance, non-billable hours | Reconciles utilization to approved time. |
| PRJ-RPT-014 | Change request log | What changed, why, who approved it, and what did it cost? | Change request | Project, type, status, date range | Change number, type, description, impact amount, impact days, requester, approver, status, implemented date | Reconciles approved changes to budget and contract revisions. |
| PRJ-RPT-015 | Retention register | What retention is held, released, or written off? | Retention record | Project, customer, status, due date | Certified amount, retention percent, retention amount, withheld, released, release condition, status | Reconciles held retention to billing and closure. |
| PRJ-RPT-016 | Closure and audit evidence index | Is closure complete and is the evidence reconstructable? | Project closure | Project, closure date, auditor | Checklist result, final cost, final revenue, final billing, retention decision, evidence hash, document references | Reconciles closure evidence to the project record. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and by the legal entities the actor may access.
2. A report total reconciles to the underlying business objects; a mismatch is an error, not a
   rounding difference.
3. A historical report uses the budget version, forecast, rate, calendar, and recognition method
   effective on the reporting date; later changes do not rewrite history.
4. Money is shown in the project contract currency and, where the report spans legal entities, in the
   reporting currency with the conversion rate and rate date.
5. Hours are shown to four decimal places in detail and two decimal places in summaries; summary
   rounding never changes the underlying detail.
6. A report never exposes a peer's confidential cost, margin, or employee data beyond the local view
   defined in §2.2.

### 8.2 Report Totals, Drill-Down, and Recipients

| Report | Totals and subtotals | Drill-down target | Typical recipients |
|---|---|---|---|
| PRJ-RPT-001 | Count by status; total contract value by currency | `Project` | Project Director, Project Manager, Project Controller |
| PRJ-RPT-002 | Total duration and effort by project and node | `Task` | Project Manager, Team Member |
| PRJ-RPT-003 | Count of critical tasks; total float by project | `TaskDependency` | Project Manager, Project Controller |
| PRJ-RPT-004 | Total, billable, and locked hours by period | `Timesheet` | Timesheet Approver, Project Controller |
| PRJ-RPT-005 | Billable, billed, and unbilled hours and amounts | `BillingRequest` | Billing Specialist, Project Accountant |
| PRJ-RPT-006 | Budget, actual, commitment, available, and variance totals | `BudgetVersion` | Project Controller, Finance Manager |
| PRJ-RPT-007 | Pool, allocated, and residual totals | `CostAllocationRule` | Project Controller, Finance Manager |
| PRJ-RPT-008 | Basis, retention, net, and invoiced totals | `BillingRequest` | Billing Specialist, Project Accountant |
| PRJ-RPT-009 | Revenue, cost, contract asset, and contract liability totals | `RevenueRecognition` | Project Accountant, Finance Manager |
| PRJ-RPT-010 | Revenue, cost, profit, and margin by project | `Project` | Project Director, Finance Manager |
| PRJ-RPT-011 | Actual, ETC, EAC, and variance totals | `ProjectForecast` | Project Manager, Project Controller |
| PRJ-RPT-012 | Demand, supply, gap, and FTE totals | `ProjectAssignment` | Resource Manager, Project Manager |
| PRJ-RPT-013 | Billable, available, and utilization totals | `TimesheetLine` | Resource Manager, Project Controller |
| PRJ-RPT-014 | Impact amount and impact days by change type | `ChangeRequest` | Project Director, Project Controller |
| PRJ-RPT-015 | Certified, withheld, released, and written-off totals | `RetentionRecord` | Project Accountant, Finance Manager |
| PRJ-RPT-016 | Final cost, revenue, billing, and checklist result totals | `ProjectClosure` | Internal Auditor, Project Director |

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Project registration and baseline | Project Manager | Project Director | Project Manager | Internal Auditor |
| Timesheet | Team Member | Timesheet Approver or Project Manager (not the employee) | Team Member | Internal Auditor |
| Timesheet correction | Team Member | Timesheet Approver | Project Controller | Internal Auditor |
| Budget version | Project Controller | Finance Manager | Project Controller | Internal Auditor |
| Commitment | Project Manager | Project Controller | Project Controller | Internal Auditor |
| Cost allocation | Project Controller | Finance Manager | Project Controller | Internal Auditor |
| Billing request | Billing Specialist | Project Accountant | Billing Specialist | Internal Auditor |
| Revenue recognition | Project Accountant | Finance Manager | Project Accountant | Internal Auditor |
| Change request | Project Manager | Project Director or Finance Manager (not the requester) | Project Manager | Internal Auditor |
| Retention release | Project Accountant | Finance Manager | Project Accountant | Internal Auditor |
| Project closure | Project Manager | Project Director | Project Manager | Internal Auditor |

No actor approves their own timesheet, change request, recognition, or closure. A Project Director
who is also the project manager may approve a project only when a second authorized approver concurs
and the concurrence is recorded.

### 9.2 Approval Matrix

| Item | Project Manager | Project Controller | Project Director | Finance Manager | Customer Representative |
|---|---|---|---|---|---|
| Project up to 250,000 USD | Prepare | Review | Approve | Not required | Not required |
| Project above 250,000 USD | Prepare | Review | Approve | Approve | Not required |
| Budget version | Prepare | Prepare | Review | Approve | Not required |
| Commitment above budget tolerance | Prepare | Review | Approve | Approve | Not required |
| Timesheet | Submit | Not required | Not required | Not required | Not required |
| Billing request | Not required | Review | Not required | Approve above threshold | Not required |
| Revenue recognition | Not required | Prepare | Not required | Approve | Not required |
| Change up to 50,000 USD | Prepare | Review | Approve | Not required | Confirm where contract changes |
| Change above 50,000 USD | Prepare | Review | Approve | Approve | Confirm where contract changes |
| Retention release | Not required | Prepare | Approve | Approve | Confirm final acceptance |
| Project closure | Prepare | Review | Approve | Review | Confirm handover where required |

Thresholds are configuration, effective-dated, and may be delegated only with a recorded delegation
that names the delegate, the amount, and the period.

### 9.3 Audit Trail

Every project, task, dependency, milestone, calendar, assignment, timesheet, budget version,
commitment, cost actual, allocation, billing plan, billing request, change request, forecast,
recognition, retention, and closure records the actor, role, tenant, timestamp, object, prior and new
state, reason, and evidence hash where applicable. The trail is append-only.

Approved timesheets, approved budgets, accepted billing requests, accepted recognition records,
released retention, and closed projects are immutable. A correction creates a linked adjustment or a
new version; it never overwrites the prior record. Audit evidence is retained for the configured
period and remains available after a project is archived.

### 9.4 Reconciliation and Period Controls

1. **Time:** submitted hours = approved hours + rejected hours + draft hours; approved billable hours
   = billed hours + unbilled hours.
2. **Cost:** actual cost = labor cost + expense cost + ledger cost + allocated cost + accrual cost;
   every cost has a source document and a work-breakdown node.
3. **Budget:** approved budget + approved overrun = actual cost + open commitment + available budget.
4. **Billing:** certified billing minus retention = net invoiced amount; cumulative certified
   billing never exceeds contract value plus approved change orders.
5. **Recognition:** cumulative revenue - cumulative cost = cumulative gross profit; contract asset -
   contract liability = cumulative revenue - cumulative billed.
6. **Retention:** retention amount = withheld + released + written off.
7. **Period control:** PRJ submits a recognition instruction only to an open period. A closed period
   accepts no instruction; a correction is routed to the next open period through an approved
   adjustment, and the original period remains unchanged.
8. **Billing control:** a billing request is locked when submitted; a correction after invoicing is a
   new billing adjustment linked to the original request and invoice.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Project master, WBS, tasks, milestones, schedule | Life of the project plus the configured period | Yes | Includes baseline and schedule history. |
| Timesheets and approvals | Configured period, not less than the labor and billing record period | Yes | Includes corrections and TNA source evidence. |
| Budget, commitment, cost, allocation | Configured period, not less than the financial record period | Yes | Includes source document references. |
| Billing plan, billing request, retention | Configured period, not less than the receivable and contract record period | Yes | Includes destination response and invoice reference. |
| Revenue and cost recognition | Configured period, not less than the financial reporting period | Yes | Includes forecast, computation, and GNL reference. |
| Change requests and approvals | Life of the project plus the configured period | Yes | Includes customer evidence and cost impact. |
| Closure evidence and audit trail | Configured period, not less than the financial and contract record period | Yes | Includes evidence hash and checklist. |
| Personal data in timesheets and assignments | Configured period; minimized to business need | Yes | Access is limited to the project, approval, and audit roles. |

Retention periods are configuration by jurisdiction and record class. A legal hold suspends deletion.
PRJ retains the evidence needed to reconstruct every project amount and decision, but does not store
document content; document retention and legal hold are owned by DOC.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| PRJ-CFG-001 | Default billing method | enum(TIME_AND_MATERIALS/FIXED_FEE/MILESTONE/RETAINER) | TIME_AND_MATERIALS | Tenant, project type | Supplies the billing method for a new project type. |
| PRJ-CFG-002 | Default recognition method | enum(COST_TO_COST/MILESTONE/TIME_AND_MATERIALS/STRAIGHT_LINE) | COST_TO_COST | Tenant, project type | Supplies the recognition method for a new project type. |
| PRJ-CFG-003 | Default retention percentage | decimal(5,2) | 0.00 | Tenant, project type, customer | Sets the retention withheld from certified billing. |
| PRJ-CFG-004 | Timesheet period frequency | enum(WEEKLY/BIWEEKLY/SEMI_MONTHLY/MONTHLY) | WEEKLY | Tenant, project | Sets the period start and end for time capture. |
| PRJ-CFG-005 | Submission deadline offset | integer (working days) | 2 | Tenant, project | Sets how many working days after period end submission is due. |
| PRJ-CFG-006 | Approval deadline offset | integer (working days) | 2 | Tenant, project | Sets how many working days after submission approval is due. |
| PRJ-CFG-007 | Maximum hours per day | decimal(4,2) | 12.00 | Tenant, project | Rejects a time line or daily total above the limit. |
| PRJ-CFG-008 | Maximum hours per week | decimal(5,2) | 60.00 | Tenant, project | Rejects a weekly total above the limit. |
| PRJ-CFG-009 | Default billable flag | bool | true | Project | Sets the default billable status for a new time line. |
| PRJ-CFG-010 | Default labor cost category | string(40) | LABOR | Tenant | Sets the cost category for labor actuals. |
| PRJ-CFG-011 | Budget control mode | enum(NONE/WARN/BLOCK) | WARN | Tenant, project | Controls whether a budget overrun is allowed, warned, or blocked. |
| PRJ-CFG-012 | Budget tolerance percentage | decimal(5,2) | 5.00 | Tenant, project | Allows a commitment or cost overrun within the tolerance before control applies. |
| PRJ-CFG-013 | Commitment control mode | enum(NONE/WARN/BLOCK) | BLOCK | Tenant, project | Controls whether a commitment above available budget is allowed, warned, or blocked. |
| PRJ-CFG-014 | Commitment warning threshold percentage | decimal(5,2) | 90.00 | Tenant, project | Warns when commitment consumption reaches the threshold. |
| PRJ-CFG-015 | Default allocation driver | enum(DIRECT_COST/LABOR_HOURS/REVENUE/HEADCOUNT/MANUAL_PERCENT) | LABOR_HOURS | Tenant | Selects the default driver for a new allocation rule. |
| PRJ-CFG-016 | Forecast freshness days | integer | 45 | Tenant, project | Defines when a forecast becomes stale for recognition. |
| PRJ-CFG-017 | EAC warning threshold percentage | decimal(5,2) | 10.00 | Tenant, project | Warns when EAC exceeds budget by the threshold. |
| PRJ-CFG-018 | Revenue rounding mode | enum(HALF_UP/HALF_EVEN/DOWN) | HALF_UP | Tenant, ledger | Sets the rounding mode for recognition amounts where statute allows. |
| PRJ-CFG-019 | Billing rounding mode | enum(HALF_UP/HALF_EVEN/DOWN) | HALF_UP | Tenant, ledger | Sets the rounding mode for billing amounts and retention. |
| PRJ-CFG-020 | Utilization target percentage | decimal(5,2) | 80.00 | Tenant, role, project | Sets the utilization target used in variance reporting. |
| PRJ-CFG-021 | Available hours per FTE per month | decimal(6,2) | 160.00 | Tenant, legal entity | Converts planned hours to full-time-equivalent demand. |
| PRJ-CFG-022 | Change approval threshold | money | 50,000 USD | Tenant, legal entity | Sets the amount above which a second approver is required. |
| PRJ-CFG-023 | Maximum WBS depth | integer | 8 | Tenant | Limits the work-breakdown hierarchy depth. |
| PRJ-CFG-024 | Timesheet correction window | integer (days) | 45 | Tenant, project | Sets how long after period end a correction may be submitted without special authority. |
| PRJ-CFG-025 | Closure checklist template | object | Standard checklist | Tenant, project type | Defines the mandatory closure items and evidence. |
| PRJ-CFG-026 | Evidence retention period | integer (years) | 10 | Tenant, jurisdiction | Sets the minimum retention for project evidence. |
| PRJ-CFG-027 | Archive retention period | integer (years) | 10 | Tenant, jurisdiction | Sets how long an archived project remains available. |
| PRJ-CFG-028 | Project number sequence | string(40) | PRJ-{YYYY}-{NNNN} | Tenant, legal entity | Defines the project number format and sequence. |
| PRJ-CFG-029 | Project approval threshold | money | 250,000 USD | Tenant, legal entity | Sets the amount above which Finance Manager approval is required for a new project. |

Configuration changes are effective-dated, approved, and cited in every affected calculation. A
change to a billing, recognition, retention, or approval parameter never rewrites an already approved
project, accepted billing, or accepted recognition.

---

## 11. Edge Cases and Error Handling

1. **The project runs beyond its planned finish.** The project remains `Active`; the schedule
   forecast finish moves, the EAC is revised, and the change is recorded. A finish-date extension
   that changes the contract requires a change request under PRJ-FR-033.
2. **A customer disputes a milestone after it was billed.** The milestone remains `Invoiced`; the
   dispute is recorded, a billing adjustment is prepared through ACR, and revenue recognition is
   reassessed in the current period. The original acceptance evidence is retained.
3. **A contract value increases after billing started.** An approved change request increases the
   contract value and the billing cap; prior billing is not rewritten, and the next billing request
   uses the revised cap.
4. **Time is approved after the period lock.** The time is captured in an adjustment timesheet, the
   original period remains unchanged, and the adjustment is routed to the next open billing or
   accounting period under PRJ-FR-017.
5. **An employee leaves during an active project.** HRS sends the termination event; PRJ blocks new
   assignments, flags open timesheets for final approval, and the resource manager reassigns remaining
   work.
6. **A shared cost pool has no driver data.** The allocation run is held with PRJ-E-035; the project
   controller supplies a manual percentage or postpones the allocation. The pool is never allocated
   by an assumed weight.
7. **The project is forecast to make a loss.** The EAC exceeds the contract value; recognition still
   records cost and the appropriate revenue, the forecast margin is negative, and the project is
   flagged for management review. No revenue above the contract value is recognized.
8. **A project changes contract currency.** The contract currency is immutable after project
   approval; a currency change requires a new project or an approved change that creates a new
   contract version and a new billing plan. Historical amounts remain in the original currency.
9. **Retention is not released because of an ongoing defect.** The retention remains `Held`; closure
   records a `HOLD` decision and the release condition, and the project may close with retention held
   if the contract permits it.
10. **A TNA import arrives twice or out of order.** The import key is the TNA timesheet identifier and
    hash; a duplicate is ignored, and an out-of-order event is reconciled by period before the time
    lock.
11. **A backdated cost arrives after project closure.** The cost is rejected with PRJ-E-033; an
    approved reopen creates a new closure version, the cost is recorded in the reopened period, and
    the closure evidence is recomputed.
12. **A change request is raised after closure.** The change is rejected with PRJ-E-033 unless the
    project is reopened; reopening requires the approved authority and a new closure version.
13. **An approved budget has zero contingency and a small overrun.** The configured budget control
    mode decides whether the overrun is blocked, warned, or allowed; an approved overrun increases
    available budget and is recorded as a change or a management approval.
14. **A resource leaves with an open assignment.** The assignment is closed at the leaving date, the
    resource plan is recalculated, and the gap is flagged. Time already approved is retained.
15. **A recognition instruction is reversed.** PRJ sends a reversal instruction with the original
    reference; the original recognition and journal reference remain immutable, and the reversal is
    linked in the audit trail.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. The tenant applies an accounting framework that permits over-time revenue recognition for
   eligible service and construction contracts; the approved recognition method is configuration,
   not a legal conclusion by PRJ.
2. The customer contract states the billing method, billing events, retention percentage, and
   retention release condition; PRJ applies the approved contract terms.
3. Approved time is the only basis for labor cost and time-and-materials billing; unapproved time is
   excluded.
4. Project amounts are held in one contract currency; source documents in another currency are
   converted at the source-date rate and the rate is retained.
5. HRS, GNL, and ACR are available in production; their absence is a visible degraded mode with the
   controls in §7.7.
6. Project documents are retained by DOC; PRJ retains the reference, version, status, and hash needed
   to prove which document supported a business event.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| PRJ-OQ-001 | Which revenue standard and recognition policy apply to each tenant and contract type? | Revenue timing and audit. | Confirm with the tenant's auditors; configure the recognition method per project type and contract. |
| PRJ-OQ-002 | Should cost-to-cost progress use actual cost, labor hours, or physical progress for each project type? | Revenue and margin. | Default to cost-to-cost for fixed-fee work; allow an approved input measure per project type. |
| PRJ-OQ-003 | What statutory retention limits and release conditions apply in each jurisdiction? | Cash flow and compliance. | Confirm with local counsel; keep retention percentage and release condition effective-dated. |
| PRJ-OQ-004 | How should a project in a contract currency other than the legal-entity functional currency be measured? | Profitability and reporting. | Confirm the translation policy; keep the contract currency immutable and report in functional currency. |
| PRJ-OQ-005 | Should unapproved overtime or premium time be included in project cost before payroll approval? | Cost accuracy. | Exclude until approved by TNA or PYR; accrue only with an approved forecast adjustment. |
| PRJ-OQ-006 | Are internal or capital projects in scope, and should their cost be capitalized? | Asset and cost accounting. | Confirm with the tenant; if in scope, hand capitalization evidence to FAS and keep PRJ non-posting. |
| PRJ-OQ-007 | How should intercompany project cross-charges be priced and evidenced? | Intercompany profit and tax. | Confirm the transfer-pricing policy; record the cross-charge as a cost allocation with an approved markup. |
| PRJ-OQ-008 | How should an unused retainer balance be treated at contract end? | Revenue and cash. | Confirm the contract terms; support carry-forward, refund, and forfeiture as configuration. |
| PRJ-OQ-009 | Should subcontractor commitments match supplier invoices automatically or by manual review? | Cost control. | Start with manual matching; add tolerance-based matching when ACP data is reliable. |
| PRJ-OQ-010 | What authority and evidence are required to reopen a closed project? | Control and audit. | Require a Project Director and Finance Manager dual approval, a reason, and a new closure version. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Project management — Odoo 18.0 documentation | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/services/project/project_management.html | Project, task, milestone, and project-document terminology | 2026-12-09 |
| S2 | Timesheets — Odoo 18.0 documentation | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/services/timesheets.html | Time capture and billable-time concepts | 2026-12-09 |
| S3 | Project Overview | Frappe Technologies | https://docs.frappe.io/erpnext/projects-introduction | Public description of project structure and project lifecycle concepts | 2026-12-09 |
| S4 | Timesheet | Frappe Technologies | https://docs.frappe.io/erpnext/timesheets | Public description of timesheet, approval, and billing concepts | 2026-12-09 |
| S5 | Project Costing | Frappe Technologies | https://docs.frappe.io/erpnext/project-costing | Public description of project costing and timesheet-based cost concepts | 2026-12-09 |
| S6 | IFRS 15 Revenue from Contracts with Customers | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ifrs-15-revenue-from-contracts-with-customers/ | Five-step revenue model, over-time recognition, and measure of progress | 2026-12-09 |

Only public vendor documentation and a public accounting standard were used. No source code,
repository, database schema, private interface, or internal vendor design was used. Descriptions are
paraphrased for business-domain purposes.

### 13.2 Derivation Notes

1. **(S)** Public project-management documentation describes projects as containers for tasks,
   milestones, assignments, and time, and describes timesheets as the link between time and project
   cost or billing. This specification adopts that business vocabulary but defines its own entities,
   statuses, controls, and interfaces.
2. **(S)** Public timesheet documentation describes submission and approval of time and the use of
   billable time for customer billing. This specification adds segregation of duties, lock rules,
   correction evidence, TNA import, and exact-decimal cost snapshots.
3. **(S)** IFRS 15 describes identifying performance obligations, determining transaction price,
   allocating price, and recognizing revenue when control transfers, including over-time progress
   measures. This specification applies those concepts as configurable recognition methods and does
   not provide accounting advice.
4. **(D)** Project control is modeled as **baseline plus change**, not as an editable plan. Approved
   budgets, schedules, billing plans, and forecasts are versions; changes create new versions.
5. **(D)** Time is modeled as **evidence**, not as a mutable total. Approved time creates labor cost
   actuals and billable-time evidence; a correction is a linked adjustment.
6. **(D)** Billing and revenue are deliberately separated. A project can bill ahead of revenue or
   recognize revenue ahead of billing; the difference is a contract liability or contract asset.
7. **(D)** PRJ posts no journals. The module computes and evidences; ACR owns the customer invoice and
   GNL owns the ledger. This keeps project accounting auditable without duplicating ledger logic.
8. **(D)** The module is contract-method driven: time and materials, fixed fee, milestone, and
   retainer are distinct billing behaviors, and cost-to-cost, milestone, time-and-materials, and
   straight-line are distinct recognition behaviors. The combination is configuration, not a single
   hard-coded process.
9. **(D)** Resource planning and utilization are included because project cost and billing depend on
   who is available and what proportion of their time is billable. Payroll calculation remains out of
   scope.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| PRJ-FR-001 | Register a project | Must | 3.1 |
| PRJ-FR-002 | Classify a project by type and template | Must | 3.1 |
| PRJ-FR-003 | Build the work-breakdown structure | Must | 3.1 |
| PRJ-FR-004 | Maintain the project calendar | Must | 3.1 |
| PRJ-FR-005 | Assign the project team and roles | Must | 3.1 |
| PRJ-FR-006 | Manage the project lifecycle status | Must | 3.1 |
| PRJ-FR-007 | Create and estimate a task | Must | 3.2 |
| PRJ-FR-008 | Link task dependencies | Must | 3.2 |
| PRJ-FR-009 | Schedule tasks and detect the critical path | Must | 3.2 |
| PRJ-FR-010 | Track task progress and completion | Must | 3.2 |
| PRJ-FR-011 | Define and accept a milestone | Must | 3.2 |
| PRJ-FR-012 | Assign resources to project and task | Must | 3.2 |
| PRJ-FR-013 | Configure the timesheet policy by project | Must | 3.3 |
| PRJ-FR-014 | Capture time against project and task | Must | 3.3 |
| PRJ-FR-015 | Validate and submit a timesheet | Must | 3.3 |
| PRJ-FR-016 | Approve or reject a timesheet | Must | 3.3 |
| PRJ-FR-017 | Correct an approved timesheet | Must | 3.3 |
| PRJ-FR-018 | Import approved time from TNA | Should | 3.3 |
| PRJ-FR-019 | Lock time for billing and period close | Must | 3.3 |
| PRJ-FR-020 | Create and approve a budget version | Must | 3.4 |
| PRJ-FR-021 | Record and consume a project commitment | Must | 3.4 |
| PRJ-FR-022 | Capture project actual cost | Must | 3.4 |
| PRJ-FR-023 | Apply a cost allocation rule | Must | 3.4 |
| PRJ-FR-024 | Import project expenses from EXP | Should | 3.4 |
| PRJ-FR-025 | Maintain resource cost and bill rates | Must | 3.4 |
| PRJ-FR-026 | Determine the billing method | Must | 3.5 |
| PRJ-FR-027 | Prepare time-and-materials billing | Must | 3.5 |
| PRJ-FR-028 | Prepare fixed-fee and milestone billing | Must | 3.5 |
| PRJ-FR-029 | Manage retainer billing and drawdown | Should | 3.5 |
| PRJ-FR-030 | Submit a billing request to SAL or ACR | Must | 3.5 |
| PRJ-FR-031 | Recognize revenue and cost of sales | Must | 3.5 |
| PRJ-FR-032 | Apply customer retention | Must | 3.5 |
| PRJ-FR-033 | Raise and approve a change request | Must | 3.6 |
| PRJ-FR-034 | Revise budget and contract value after change approval | Must | 3.6 |
| PRJ-FR-035 | Calculate project profitability | Must | 3.7 |
| PRJ-FR-036 | Forecast estimate at completion | Must | 3.7 |
| PRJ-FR-037 | Plan resources and capacity | Must | 3.7 |
| PRJ-FR-038 | Calculate utilization | Should | 3.7 |
| PRJ-FR-039 | Close a project | Must | 3.8 |
| PRJ-FR-040 | Release retention on closure | Must | 3.8 |
| PRJ-FR-041 | Attach and control project documents | Should | 3.8 |
| PRJ-FR-042 | Retain and audit project evidence | Must | 3.8 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Actual cost** | A cost incurred for the project from approved time, an expense claim, a ledger cost, an allocation, or an approved accrual. |
| **Assignment** | The allocation of an employee to a project or task for a period with a role, allocation percentage, planned hours, and rates. |
| **Baseline** | The approved budget version and schedule against which performance is measured. |
| **Billing method** | The contractual basis for invoicing: time and materials, fixed fee, milestone, or retainer. |
| **Billing plan** | The schedule of billing events, amounts or rates, retention, cap, and invoice destination for a project. |
| **Billing request** | The instruction PRJ sends to SAL or ACR to issue an invoice for an eligible billing event. |
| **Change request** | A controlled proposal to change scope, schedule, budget, contract value, billing method, or recognition method. |
| **Commitment** | A contractual or purchase obligation that consumes project budget before the actual cost arrives. |
| **Contract asset** | Recognized revenue not yet billed, presented as an unbilled receivable. |
| **Contract liability** | Billing in excess of recognized revenue, presented as deferred revenue. |
| **Cost allocation** | The distribution of a shared cost pool to projects or work-breakdown nodes by a stated driver. |
| **Critical path** | The sequence of tasks with zero total float that determines the project finish date. |
| **Degraded mode** | A visible manual or export mode used when an optional peer or service is unavailable. |
| **Dependency** | A logical link between tasks with a type (finish-to-start, start-to-start, finish-to-finish, start-to-finish) and a lag in working days. |
| **Estimate at completion (EAC)** | Forecast total project cost at completion. |
| **Estimate to complete (ETC)** | Forecast cost still required to complete the project. |
| **Milestone** | A zero-duration checkpoint with acceptance criteria and, where contracted, a billing amount. |
| **Percentage of completion** | Cumulative cost incurred divided by estimate at completion, used for over-time recognition. |
| **Project** | A bounded customer engagement with contract value, schedule, budget, billing, and lifecycle. |
| **Project calendar** | The working days, holidays, standard hours, and time zone used to convert duration to dates. |
| **Project closure** | The controlled end of a project after the closure checklist, final amounts, retention decision, and evidence review. |
| **Project type** | A reusable classification that supplies default billing method, recognition method, cost categories, thresholds, and task template. |
| **Retention** | A contractually withheld percentage of a certified amount, released on a defined condition. |
| **Revenue recognition** | The determination of revenue and cost of sales for a period under the approved method. |
| **Task** | A scheduled unit of project work with duration, effort, dates, assignee, progress, and a work-breakdown node. |
| **Timesheet** | A period record of employee time by project, task, date, hours, activity, and billable status. |
| **Utilization** | Billable approved hours divided by available working hours for a resource or role in a period. |
| **Work-breakdown structure (WBS)** | The hierarchical decomposition of project scope into nodes, with tasks attached at leaf nodes. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create project types, calendars, cost categories, rate tables, and project number sequences.
- [ ] Create projects, work-breakdown nodes, tasks, dependencies, milestones, and assignments.
- [ ] Implement forward and backward scheduling, float, and critical path.
- [ ] Implement timesheet capture, validation, submission, approval, correction, locking, and TNA import.
- [ ] Implement budget versions, commitments, actual cost, cost allocation, and budget control.
- [ ] Implement billing plans and the four billing methods: time and materials, fixed fee, milestone, and retainer.
- [ ] Implement retention, billing requests, destination responses, and contract-value control.
- [ ] Implement forecasts, percentage of completion, revenue and cost recognition, and the GNL instruction.
- [ ] Implement change control, budget revision, and contract-value revision.
- [ ] Implement profitability, resource planning, utilization, and the reports in §8.
- [ ] Implement closure, retention release, document references, audit trail, and retention controls.
- [ ] Implement the configuration parameters in §10 and the degraded modes in §7.7.
- [ ] Recompute the worked examples in §4 and §5 and pass the contract test scenarios in §7.8.
- [ ] Pass the project structural check with no PRJ error.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All PRJ tables use `NUMERIC` for money, rates, percentages, hours,
   quantities, and duration values. No `money`, `real`, `double precision`, `float4`, or `float8` is
   used for a business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Project amounts, rates, hours, percentages,
   retention, allocation weights, and recognition values use exact decimal arithmetic; binary
   floating point is not used. JSON payloads carry decimals as strings.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
   `Project` is keyed by `(tenant_id, project_id)`; child records carry `tenant_id` and a composite
   foreign key to the parent.
4. **Natural keys.** Representative natural keys are `(tenant_id, legal_entity_id, project_number)`
   for a project, `(tenant_id, project_id, code)` for a work-breakdown node and a task,
   `(tenant_id, timesheet_id, line_id)` for a timesheet line, and
   `(tenant_id, project_id, period_id, recognition_id)` for a recognition record.
5. **Immutability.** Approved timesheets, approved budget versions, accepted billing requests,
   accepted recognition records, released retention, and closed projects are immutable; corrections
   create linked adjustments or new versions.
6. **Dates and times.** Business dates are ISO 8601 Gregorian calendar dates; timestamps are ISO 8601
   with offset. Scheduling uses the project calendar and its configured time zone; daylight-saving
   transitions are handled by the calendar's time zone.
7. **Currency.** Each project records one contract currency; each amount records its currency; a
   conversion records the source currency, target currency, rate, rate type, and rate date. Amounts
   in different currencies are never added or compared without conversion.
8. **Hashes.** Timesheet, document, closure, and evidence hashes use the configured digest method and
   are stored with the business record they protect.
9. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, the arithmetic in §4 and §5, and the report reconciliation in §9.4.
10. **No journal ownership.** PRJ stores no journal, no debit or credit line, and no ledger balance.
    The GNL instruction is a business request with exact decimal strings, not a journal entry.

---

*End of specification.*
