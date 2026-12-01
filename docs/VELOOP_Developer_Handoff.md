# VELOOP Rewards Analytics — Developer Handoff

**Status:** Draft handoff for review  
**Repository:** nawinprasath/VELOOP-DATA-ANALYTICS  
**Review branch:** docs/velop-data-model-review

## Repository map

- dashboard/app.py — Streamlit dashboard.
- data/processed/ — seven CSVs used by the dashboard.
- scripts/build_processed_data.py — validates source workbook sheets and can rebuild processed CSVs.
- notebooks/ — analysis/pipeline notebook.
- outputs/ — analytics reports and dashboard screenshots (existing project artifacts).
- docs/ — review drafts: KPI/event/data dictionary workbook, logical model, ER diagram source, schema, this handoff and companion governance/report/evidence.

The source workbooks belong under data/raw/ locally and are ignored by Git. They are not in the public repository.

## Local setup

From the repository root:

1. Create a Python virtual environment using your operating system's standard command.
2. Activate it.
3. Install dependencies with **pip install -r requirements.txt**.
4. Launch the dashboard with **streamlit run dashboard/app.py**.

The dashboard searches for processed files in data/processed/ and supported fallback locations relative to the dashboard directory. Keep the normal repository location unless a deployment platform requires otherwise.

## Processed-data rebuild

The source workbooks expected by scripts/build_processed_data.py are:

- data/raw/VELoop_Rewards_Data_01.xlsx
- data/raw/VELOOP_Simulated_User_Behavior_1000.xlsx

First run schema inspection without writing: **python scripts/build_processed_data.py**

After reviewing schema validation, rebuild explicitly: **python scripts/build_processed_data.py --write**

The rebuild command writes the seven output CSVs. Do not use --write until approved source workbooks and expected output changes are confirmed.

## Data/model handoff

- Consult docs/analytics-model/VELOOP_Logical_Data_Model.md for grains, keys, relationships and open decisions.
- docs/analytics-model/VELOOP_Analytics_Schema.sql is a SQLite-compatible staging design, not a production warehouse schema.
- feature_usage is a derived summary; it is not an event fact.
- milestones.csv has no source milestone identifier; the staging schema assigns a generated milestone_sk.
- Confirm date/timezone and task-count definitions before treating review findings as defects.
- All current data is simulated. Do not describe dashboard values as actual production metrics.

## Production integration checklist

1. Obtain approved, least-privilege read access and source contracts from VELOOP owners.
2. Map source user identity to an approved analytics key; avoid exposing direct identifiers in dashboard layers.
3. Agree event/transaction IDs, deduplication, status lifecycle, retries/reversals, amount/currency, timestamps/timezone and refresh expectations.
4. Add Wallet, Withdrawal, Referral conversion and reward-credit entities only from real approved transaction sources.
5. Implement staging and reconciliation with source counts and controlled exception reporting.
6. Have business owners approve KPI definitions and acceptance criteria; have data/privacy owners approve field use, retention and audience.
7. Validate in non-production; review dashboard labels and access before release.
8. Document deployment owner, environment configuration, monitoring and rollback procedure.

## Current release boundary

The files in this branch are drafts for review. They have not been merged to main, and no deployment was initiated. Merge and deployment must follow the repository owner's review and release process.
