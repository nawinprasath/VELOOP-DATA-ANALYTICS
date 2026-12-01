# VELOOP Rewards Analytics — Task 01 Documentation Package

**Review state:** Consolidated review package for the seven simulated processed CSV datasets. Owner approval and production integration remain pending.

## Core analytics documentation

- [KPI catalogue, event tracking inventory, and data dictionary workbook](VELOOP_Analytics_Documentation_Pack.xlsx)
- [Logical data model](analytics-model/VELOOP_Logical_Data_Model.md)
- [ER diagram source](analytics-model/VELOOP_ER_Diagram.mmd)
- [SQLite-compatible staging schema](analytics-model/VELOOP_Analytics_Schema.sql)
- [Production integration plan and source contracts](VELOOP_Production_Integration_Plan.md)

Workbook audit: 34 KPI entries, 35 observed event names, and 94 dictionary rows covering all 94 fields across the seven CSVs. The workbook distinguishes simulated observations from proposed production properties. 68 field definitions are marked inferred/confirm, and exact production triggers for the 35 observed events await owner confirmation.

## Reporting, governance, and handoff

- [Consolidated project report](VELOOP_Final_Project_Report.md)
- [Data governance draft](VELOOP_Data_Governance.md)
- [Developer handoff](VELOOP_Developer_Handoff.md)
- [Validation evidence and reproducible checks](VELOOP_Validation_Evidence.md)

## Run the validation

From the repository root:

```text
python -m unittest discover -s tests -p test_*.py -v
python scripts/validate_processed_data.py
```

The validator reads the seven files without changing them, profiles quality and relationships, and loads them into the in-memory SQLite staging schema for a foreign-key check. It does not connect to VELOOP production systems.

## Release boundary

Current dashboard figures are based only on simulated data. Wallet balances/transactions, withdrawal outcomes, qualified referral conversions, and reward amounts/credits/payouts remain unavailable until VELOOP provides approved source access, field definitions, privacy approvals, and acceptance criteria.
