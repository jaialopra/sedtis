# Planned GCC Verticals

This directory contains **planning placeholders** for GCC vertical domains. They are **not** part of
the 36 core modules, have **no `SPEC.md`**, are **not registered** in the structural checker, and are
**not counted** in the corpus totals.

The current build focus is the core: make the 36 modules functionally complete, elegant, usable, and
comprehensive before writing full vertical specifications.

## Verticals

| Tier | ID | Domain | Directory | Status |
|---|---|---|---|---|
| 1 | `LLD` | Local Logistics and Distribution | `verticals/LocalLogistics/` | Planned — no `SPEC.md` |
| 1 | `PFM` | Property and Facilities Management | `verticals/PropertyFacilitiesManagement/` | Planned — no `SPEC.md` |
| 1 | `WMS` | Warehousing and 3PL | `verticals/Warehousing3PL/` | Planned — no `SPEC.md` |
| 2 | `CON` | Contracting and Construction | `verticals/ContractingConstruction/` | Planned — no `SPEC.md` |
| 2 | `DEA` | Equipment Dealership | `verticals/EquipmentDealership/` | Planned — no `SPEC.md` |
| 2 | `EQR` | Equipment Rental | `verticals/EquipmentRental/` | Planned — no `SPEC.md` |
| 2 | `FZE` | Free Zone / Economic Zone Operator | `verticals/FreeZoneOperator/` | Planned — no `SPEC.md` |
| 2 | `GOV` | Government Contracting and Tenders | `verticals/GovernmentContracting/` | Planned — no `SPEC.md` |
| 2 | `ISF` | Islamic Finance | `verticals/IslamicFinance/` | Planned — no `SPEC.md` |
| 2 | `MPS` | Manpower, Staffing, and Visa Services | `verticals/ManpowerStaffing/` | Planned — no `SPEC.md` |
| 2 | `OAM` | Owners Association and Community Management | `verticals/OwnersAssociation/` | Planned — no `SPEC.md` |
| 3 | `CLD` | Cold Chain and Food Distribution | `verticals/ColdChain/` | Planned — no `SPEC.md` |
| 3 | `EDU` | Education | `verticals/Education/` | Planned — no `SPEC.md` |
| 3 | `EVT` | Events and Hospitality | `verticals/EventsHospitality/` | Planned — no `SPEC.md` |
| 3 | `FSV` | Facility Services | `verticals/FacilityServices/` | Planned — no `SPEC.md` |
| 3 | `HCR` | Healthcare | `verticals/Healthcare/` | Planned — no `SPEC.md` |
| 3 | `RTL` | Retail and F&B Chain | `verticals/RetailFNB/` | Planned — no `SPEC.md` |
| 4 | `COW` | Co-Working / Serviced Offices | `verticals/Coworking/` | Planned — no `SPEC.md` |
| 4 | `DCS` | Document Clearing / Visa Services | `verticals/DocumentClearing/` | Planned — no `SPEC.md` |
| 4 | `ESG` | ESG and Energy Reporting | `verticals/ESGReporting/` | Planned — no `SPEC.md` |
| 4 | `HOL` | Holiday Homes / Short-Term Rental | `verticals/HolidayHomes/` | Planned — no `SPEC.md` |
| 4 | `PKG` | Parking Management | `verticals/ParkingManagement/` | Planned — no `SPEC.md` |
| 4 | `REB` | Real Estate Brokerage | `verticals/RealEstateBrokerage/` | Planned — no `SPEC.md` |
| 4 | `STA` | Staff Accommodation | `verticals/StaffAccommodation/` | Planned — no `SPEC.md` |
| 4 | `TIC` | Testing / Inspection / Calibration | `verticals/TestingInspectionCalibration/` | Planned — no `SPEC.md` |
| 4 | `UTL` | Utility Sub-metering / ESI | `verticals/UtilitySubmetering/` | Planned — no `SPEC.md` |

## Rules

- A vertical becomes a module only when it has a complete `SPEC.md` and is registered in
  `_meta/tools/check_specs.py`.
- Do not implement from these READMEs; they are scope placeholders.
- The broad scope and sub-modules are in `_meta/gcc-vertical-outlines.md`.
- When a vertical is prioritized, follow `_meta/specification-standard.md`, add it to the checker,
  and update README, module map, shared dictionary, and consistency reports.
