#!/usr/bin/env python3
"""Structural and self-containment checks for ERP module specifications.

This is a review aid, not a substitute for reading the specification. It checks
headings, identifiers, placeholders, interface-block completeness, and basic
self-containment signals. Exit code 1 if any error is found.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

MODULES = {
    "GNL": "GeneralLedger",
    "ACP": "AccountsPayable",
    "ACR": "AccountsReceivable",
    "CSB": "CashAndBank",
    "FAS": "FixedAssets",
    "HRS": "HumanResources",
    "MCR": "MultiCurrency",
    "PYR": "Payroll",
    "PDC": "PostDatedCheques",
    "PSC": "PayrollScripting",
    "PPL": "PayrollPlugin",
    "UPR": "UAEPayrollRegulatoryCompliance",
    "UEI": "UAEEInvoicingCompliance",
    "ZAT": "SaudiZatca",
    "SRC": "SaudiRegulatoryCompliance",
    "VAT": "GCCVAT",
    "GED": "GCCEmployeeDocuments",
    "JUR": "RegulatoryJurisdiction",
    "CSL": "CustomizationScripting",
    "DEP": "FlexibleDepreciation",
    "RIN": "RI18n",
    "RLN": "RL10n",
    "QPR": "QatarPayrollRegulatoryCompliance",
    "GDT": "GCCDirectTax",
    "GEC": "GCCExciseAndCustoms",
    "TNA": "TimeAndAttendance",
    "MDM": "MasterData",
    "SAL": "SalesOrderManagement",
    "PUR": "Procurement",
    "INV": "InventoryWarehouse",
    "EXP": "ExpenseManagement",
    "CRM": "CRM",
    "PRJ": "Projects",
    "HLP": "Helpdesk",
    "SUB": "SubscriptionBilling",
    "DOC": "DocumentManagement",
}

REQUIRED_HEADINGS = [
    "## Revision History",
    "## 1. Purpose and Scope",
    "### 1.1 Purpose",
    "### 1.2 Business Outcomes",
    "### 1.3 In Scope",
    "### 1.4 Out of Scope",
    "### 1.5 Actors and Roles",
    "### 1.6 Definitions Used in This Specification",
    "## 2. Domain Model",
    "### 2.1 Owned Entities",
    "### 2.2 External Entity Views",
    "### 2.3 Entity Relationships",
    "### 2.4 State Machines and Lifecycles",
    "### 2.5 Key Invariants",
    "## 3. Functional Requirements",
    "## 4. Business Rules and Calculations",
    "### 4.1 Rule Catalog",
    "### 4.2 Calculation Rules",
    "### 4.3 Validation Rules",
    "### 4.4 Error Catalog",
    "## 5. Algorithms",
    "## 6. End-to-End Processes",
    "## 7. External Interfaces and Self-Containment",
    "### 7.1 Ownership and Dependency Boundary",
    "### 7.2 Required Inbound Interfaces",
    "### 7.3 Provided Outbound Interfaces",
    "### 7.4 Published Events",
    "### 7.5 Consumed Events",
    "### 7.6 General Ledger Posting Contract",
    "### 7.7 Standalone and Degraded Modes",
    "### 7.8 Contract Test Scenarios",
    "## 8. Reports and Inquiries",
    "## 9. Controls, Audit, and Compliance",
    "### 9.1 Segregation of Duties",
    "### 9.2 Approval Matrix",
    "### 9.3 Audit Trail",
    "### 9.4 Reconciliation and Period Controls",
    "### 9.5 Compliance and Retention",
    "## 10. Configuration Parameters",
    "## 11. Edge Cases and Error Handling",
    "## 12. Assumptions and Open Questions",
    "## 13. Sources and Derivation Notes",
    "### 13.1 Public Sources Consulted",
    "### 13.2 Derivation Notes",
    "## Appendix A. Requirement Index",
    "## Appendix B. Glossary",
    "## Appendix C. Standalone Build Checklist",
    "## Appendix D. Platform Conformance",
]

ID_RE = re.compile(r"\b([A-Z]{2,3})-(FR|BR|CALC|ALG|PROC|RPT|CFG|E|OQ)-(\d{3})\b")
FR_HEADING_RE = re.compile(r"^####\s+([A-Z]{2,3}-FR-\d{3})\b", re.M)
DEF_LINE_RE = re.compile(
    r"^(?:#{2,6}\s+.*?|\s*\|\s*(?:\*\*|`)?)"
    r"([A-Z]{2,3}-(?:FR|BR|CALC|ALG|PROC|RPT|CFG|E|OQ)-\d{3})\b",
    re.M,
)
EXT_HEADING_RE = re.compile(r"^#{3,6}\s+.*?\b(EXT-[A-Z]{2,3}-[A-Z]{2,10}-\d{2})\b", re.M)
PLACEHOLDERS = re.compile(
    r"\b(TODO|TBD|FIXME|XXX|lorem ipsum|to be completed|placeholder)\b|<!--\s*APPEND\s*-->",
    re.I,
)
SELF_CONTAINMENT_RE = re.compile(
    r"(?i)\b(?:see|refer to|as defined in|according to)\b[^.\n]{0,100}"
    r"(?:SPEC\.md|module\s+[A-Z]{2,3}\b|shared-dictionary|_meta/)"
)
URL_RE = re.compile(r"https?://[^\s)>\]]+")


def parse_front_matter(text: str) -> dict[str, str]:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not match:
        return {}
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return data


def section(text: str, start: str, end: str | None) -> str:
    start_idx = text.find(start)
    if start_idx < 0:
        return ""
    if end is None:
        return text[start_idx:]
    end_idx = text.find(end, start_idx + len(start))
    if end_idx < 0:
        return text[start_idx:]
    return text[start_idx:end_idx]


def check_module(module_id: str, directory: str) -> tuple[list[str], list[str], dict[str, int]]:
    errors: list[str] = []
    warnings: list[str] = []
    counts: dict[str, int] = {}
    path = ROOT / directory / "SPEC.md"

    if not path.exists():
        errors.append(f"missing file: {path}")
        return errors, warnings, counts

    text = path.read_text(encoding="utf-8")
    counts["lines"] = text.count("\n") + 1
    counts["words"] = len(text.split())

    # Front matter
    fm = parse_front_matter(text)
    if not fm:
        errors.append("missing or malformed YAML front matter")
    else:
        if fm.get("module_id") != module_id:
            errors.append(f"front matter module_id={fm.get('module_id')!r}, expected {module_id!r}")
        if not fm.get("spec_version"):
            errors.append("front matter missing spec_version")
        if not fm.get("status"):
            errors.append("front matter missing status")
        if not fm.get("implementation_profile"):
            errors.append("front matter missing implementation_profile")
        if fm.get("tenancy") != "tenant_id":
            errors.append("front matter tenancy must be tenant_id")

    # Title
    lines = text.splitlines()
    title_line = next((line for line in lines[:30] if line.startswith("# ")), "")
    if "Functional Specification" not in title_line:
        warnings.append(f"no H1 functional-specification title found near the top: {title_line!r}")

    # Headings in order
    positions = []
    for heading in REQUIRED_HEADINGS:
        idx = text.find(heading)
        if idx < 0:
            errors.append(f"missing required heading: {heading}")
        else:
            positions.append((idx, heading))
    if positions != sorted(positions):
        errors.append("required headings are out of order")

    # Identifiers
    all_ids = {m.group(0) for m in ID_RE.finditer(text)}
    defined_ids = set(DEF_LINE_RE.findall(text))
    undefined = sorted(
        i for i in (all_ids - defined_ids) if i.startswith(module_id + "-")
    )
    if undefined:
        errors.append(f"referenced but undefined local IDs: {', '.join(undefined)}")

    fr_headings = FR_HEADING_RE.findall(text)
    counts["fr_headings"] = len(fr_headings)
    if len(fr_headings) != len(set(fr_headings)):
        duplicates = sorted({x for x in fr_headings if fr_headings.count(x) > 1})
        errors.append(f"duplicate FR headings: {', '.join(duplicates)}")
    counts["fr_unique"] = len(set(fr_headings))

    appendix_a = section(text, "## Appendix A. Requirement Index", "## Appendix B. Glossary")
    appendix_frs = set(re.findall(r"\b[A-Z]{2,3}-FR-\d{3}\b", appendix_a))
    missing_in_index = sorted(set(fr_headings) - appendix_frs)
    extra_in_index = sorted(appendix_frs - set(fr_headings))
    if missing_in_index:
        errors.append(f"FRs missing from Appendix A: {', '.join(missing_in_index)}")
    if extra_in_index:
        errors.append(f"Appendix A lists unknown FRs: {', '.join(extra_in_index)}")

    foreign_ids = sorted(
        {i for i in all_ids if not i.startswith(module_id + "-")}
    )
    if foreign_ids:
        warnings.append(
            "foreign-module IDs mentioned (verify they are described locally): "
            + ", ".join(foreign_ids[:15])
            + (" ..." if len(foreign_ids) > 15 else "")
        )

    # Placeholders
    for match in PLACEHOLDERS.finditer(text):
        line = text.count("\n", 0, match.start()) + 1
        errors.append(f"placeholder {match.group(0)!r} at line {line}")

    # Self-containment signals
    for match in SELF_CONTAINMENT_RE.finditer(text):
        line = text.count("\n", 0, match.start()) + 1
        warnings.append(
            f"possible normative cross-spec reference at line {line}: "
            f"{match.group(0).strip()[:120]!r}"
        )
    if "_meta/" in text:
        warnings.append("mentions _meta/ (must not be a normative dependency)")

    # Interfaces
    ext_matches = list(EXT_HEADING_RE.finditer(text))
    counts["interfaces"] = len(ext_matches)
    for i, match in enumerate(ext_matches):
        start = match.start()
        end = ext_matches[i + 1].start() if i + 1 < len(ext_matches) else len(text)
        block = text[start:end]
        for label in ("Direction", "Required", "Optional", "Standalone stub", "Conformance scenario"):
            if label.lower() not in block.lower():
                # Required/Optional is an either/or label; handle separately
                if label in ("Required", "Optional"):
                    continue
                warnings.append(f"{match.group(1)}: missing {label!r} label")
        if "required" not in block.lower() and "optional" not in block.lower():
            warnings.append(f"{match.group(1)}: does not declare Required/Optional")
        if "idempot" not in block.lower():
            warnings.append(f"{match.group(1)}: does not discuss idempotency")

    if counts["interfaces"] == 0:
        errors.append("no interface blocks found (#### EXT-...)")

    # Platform conformance
    if "tenant_id" not in text:
        errors.append("no tenant_id reference (platform conformance)")
    if "BigDecimal" not in text:
        errors.append("no BigDecimal reference (exact decimal conformance)")
    if "NUMERIC" not in text:
        errors.append("no NUMERIC reference (PostgreSQL conformance)")

    # Events
    events = set(re.findall(r"\bevt\.[a-z]{2,3}\.[a-z0-9_.]+\b", text))
    counts["events"] = len(events)
    published = section(text, "### 7.4 Published Events", "### 7.5 Consumed Events")
    consumed = section(text, "### 7.5 Consumed Events", "### 7.6 General Ledger Posting Contract")
    if not published.strip():
        errors.append("section 7.4 Published Events is empty")
    if not consumed.strip():
        errors.append("section 7.5 Consumed Events is empty")
    if events and "evt." not in published and "evt." not in consumed:
        warnings.append("event names found outside the published/consumed sections")

    # Posting section
    posting = section(
        text,
        "### 7.6 General Ledger Posting Contract",
        "### 7.7 Standalone and Degraded Modes",
    )
    if not posting.strip():
        errors.append("section 7.6 General Ledger Posting Contract is empty")

    # Sources
    sources = section(text, "### 13.1 Public Sources Consulted", "### 13.2 Derivation Notes")
    urls = sorted(set(URL_RE.findall(sources)))
    counts["source_urls"] = len(urls)
    if len(urls) < 3:
        warnings.append(f"only {len(urls)} source URLs in 13.1")
    if "2026-12-06" not in sources and "access" not in sources.lower():
        warnings.append("sources do not show an access date")

    # Counts of artifacts
    counts["br"] = len(set(re.findall(r"\b[A-Z]{2,3}-BR-\d{3}\b", text)))
    counts["calc"] = len(set(re.findall(r"\b[A-Z]{2,3}-CALC-\d{3}\b", text)))
    counts["alg"] = len(set(re.findall(r"\b[A-Z]{2,3}-ALG-\d{3}\b", text)))
    counts["rpt"] = len(set(re.findall(r"\b[A-Z]{2,3}-RPT-\d{3}\b", text)))
    counts["cfg"] = len(set(re.findall(r"\b[A-Z]{2,3}-CFG-\d{3}\b", text)))
    counts["errors"] = len(set(re.findall(r"\b[A-Z]{2,3}-E-\d{3}\b", text)))
    counts["oqs"] = len(set(re.findall(r"\b[A-Z]{2,3}-OQ-\d{3}\b", text)))

    if counts.get("fr_unique", 0) < 25:
        warnings.append(f"only {counts.get('fr_unique', 0)} FRs (target 35-55)")
    if counts.get("alg", 0) < 4:
        warnings.append(f"only {counts.get('alg', 0)} algorithms (target 6-12)")
    if counts.get("rpt", 0) < 6:
        warnings.append(f"only {counts.get('rpt', 0)} reports (target 10-20)")

    return errors, warnings, counts


def main() -> int:
    any_error = False
    print("ERP specification structural checks")
    print("=" * 78)
    for module_id, directory in MODULES.items():
        errors, warnings, counts = check_module(module_id, directory)
        status = "FAIL" if errors else "PASS"
        print(f"\n[{status}] {module_id:3} {directory}")
        if counts:
            print(
                "  counts: "
                + ", ".join(f"{k}={v}" for k, v in counts.items())
            )
        for err in errors:
            print(f"  ERROR: {err}")
        for warning in warnings:
            print(f"  warn:  {warning}")
        any_error = any_error or bool(errors)
    print("\n" + "=" * 78)
    print("FAIL" if any_error else "All structural checks passed.")
    return 1 if any_error else 0


if __name__ == "__main__":
    sys.exit(main())
