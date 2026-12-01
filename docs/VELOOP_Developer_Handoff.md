# VELOOP Rewards Analytics — Developer Handoff

**Status:** Handoff package for review; not a production deployment handoff.
**Repository:** nawinprasath/VELOOP-DATA-ANALYTICS
**Review branch:** codex/task01-completion-20261201

## Repository map

- `dashboard/app.py` — Streamlit dashboard.
- `data/processed/` — seven simulated CSV files used by the dashboard.
- `scripts/build_processed_data.py` — validates source workbook sheets and can rebuild the processed CSVs.
- `scripts/validate_processed_data.py` — read-only CSV profiling, key/reference checks, and optional in-memory SQLite staging validation.
- `tests/test_validate_processed_data.py` — standard-library unittest coverage for validator behavior.
- `notebooks/` — source analysis/pipeline notebook.
- `outputs/` — existing reports and dashboard screenshots.
- `docs/` — KPI/event/data dictionary workbook; logical model, ER diagram, SQL schema; consolidated report; governance; validation evidence; production integration plan.

The documentation workbook is `docs/VELOOP_Analytics_Documentation_Pack.xlsx`. It covers 34 KPIs, 35 observed simulated event names, and all 94 processed CSV fields. 68 field definitions and all production event triggers still require source/business-owner confirmation.

## Local setup

From the repository root:

1. Create and activate a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Launch the dashboard with `streamlit run dashboard/app.py`.

The dashboard reads only processed CSVs in its configured repository-relative locations. Current files are simulated; do not label them production metrics.

## Validation and evidence

From the repository root run:

```text
python -m unittest discover -s tests -p test_*.py -v
python scripts/validate_processed_data.py
```

The validator is read-only by default. It prints JSON to stdout. `--output <path>` is optional and writes only the generated report. To inspect a different data copy, pass `--data-dir <path>`; to test a schema file, pass `--schema-path <path>`.

For a processed-data rebuild, first run `python scripts/build_processed_data.py` to inspect source workbook schemas. Only run `python scripts/build_processed_data.py --write` after reviewing and approving the expected outputs; that command rewrites the processed CSV files.

## Model and production boundary

- Consult `docs/analytics-model/VELOOP_Logical_Data_Model.md` for grains, keys, relationships, and open decisions.
- `docs/analytics-model/VELOOP_Analytics_Schema.sql` is a SQLite-compatible staging design for the seven current simulated files, not a production warehouse schema.
- `feature_usage` is a derived aggregate snapshot, not raw event data.
- `milestones.csv` has no source milestone identifier; the staging loader generates `milestone_sk`.
- Wallet, withdrawal, referral conversion, and reward-value metrics are unavailable from the current source files. Do not derive them from flags or claim markers.
- Follow `docs/VELOOP_Production_Integration_Plan.md` for requested source contracts and implementation gates.

## Production handoff prerequisites

1. VELOOP system/data owners provide approved read-only source access or representative extracts and schema/refresh contracts.
2. Product/business owners confirm event triggers, KPI calculations, task date basis, timezone, transaction statuses, amounts/units, reversals, and deduplication.
3. Data/privacy owners approve identifiers, pseudonymization, permitted fields, access audience, retention, and incident handling.
4. Engineering runs non-production load/reconciliation and dashboard acceptance tests, then documents environment secrets, monitoring, rollback, and deployment ownership.

Until those prerequisites are met and approved, no production connector is implemented and no deployment should be treated as a live VELOOP transaction analytics system.
