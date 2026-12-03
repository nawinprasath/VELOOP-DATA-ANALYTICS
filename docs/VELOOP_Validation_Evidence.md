# VELOOP Rewards Analytics — Validation Evidence

**Status:** Reproducible review evidence; executed 2026-12-01 against the seven processed simulated CSV files. No production data was used.

## Source identity

The audit copy in the supplied local data folder was verified byte-for-byte against each GitHub `main` CSV using Git blob SHA-1 and file length. The SHA values below identify the exact source blobs used for this run.

| Dataset | Rows | Columns | Missing cells | Git blob SHA |
|---|---:|---:|---:|---|
| users.csv | 1,000 | 27 | 953 | a3ff36e3f55b55df38268e0998164f6bffa6d8db |
| daily_activity.csv | 6,667 | 17 | 0 | f5e047c126bceb7e8574a775212e6d5aa66cf27e |
| sessions.csv | 7,913 | 12 | 466 | 4bae5de8c9d51086a7c2188b42714f1ad6c2e5d5 |
| task_activity.csv | 9,846 | 12 | 10,494 | be1604035db9db23071ed7d0e8668732a9e13fcb |
| feature_events.csv | 35,704 | 13 | 0 | 5a15098bca2c367657368a79a68c4cf317e30aad |
| feature_usage.csv | 15 | 7 | 0 | 180f757506bc17008d17953d0fd784b2812ad7d0 |
| milestones.csv | 4,799 | 6 | 40 | e9217df0f85e51bedb93cd05f774ac389b39aceb |
| **Total** | **65,944** | **94** | **11,953** | — |

Missing cells are 1.4121% of 846,498 cells. Missingness is profiled, not automatically treated as a defect.

## Profile and relationship results

- Exact duplicate rows: **0** across the seven files.
- Candidate keys with missing or repeated values: **0** for Users.user_id, Sessions.session_id, Task Activity.activity_id, Feature Events.event_id, Feature Usage.feature_name, and the Daily Activity (user_id, activity_date) composite. Milestones has no source record key; the staging schema generates milestone_sk.
- Orphan references: **0** across all eight checked user/session relationships. Session-to-user consistency mismatches: **0** for task, event, and milestone rows.
- Milestones.session_id is blank in **40** rows; it is nullable in the logical model and staged as SQL NULL.
- Dictionary-based findings: **466** Sessions rows lack exit_feature although the source dictionary marks it Required; **4** Users rows have negative days_since_registration although the source rule is >=0.
- **423** Daily Activity rows have completed_task_count > task_count. This remains a review signal because the source does not specify whether the metrics share the same date basis and aggregation grain.
- Conditional-field checks: **0** Failed/Abandoned task records lack failure_reason, and **0** referral-acquired Users rows lack referral_source_detail.

## Documentation workbook audit

- The workbook has four sheets: Start Here, KPI Catalogue, Event Tracking, and Data Dictionary.
- KPI Catalogue: **34** uniquely identified entries; each entry has a KPI name, definition/calculation, grain, source fields, dashboard page, sample value, and limitation/status.
- Event Tracking: **35** unique observed event names; all six inventory fields are populated. The documented 35 event row counts and status distributions match the processed Feature Events CSV exactly. The workbook labels the triggers as simulated observations whose exact production definition requires owner confirmation.
- Data Dictionary: **94** unique dataset/field pairs; coverage matches all **94/94** columns in the seven processed CSVs with no missing or extra fields. **68/94** definitions are marked inferred/confirm rather than sourced definitions.
- Wallet, withdrawal, referral conversion, and reward transaction KPIs are explicitly marked unavailable where source data is absent. Proposed properties are not represented as observed production events.

- ER diagram and SQL schema have matching column names for all **7/7** tables, including the generated milestone_sk; the diagram enumerates all 95 staging columns.

1. `python -m unittest discover -s tests -p test_*.py -v` — **5 tests passed**. Tests cover quoted CSV parsing, duplicate counting, composite-key checks, nullable/orphan relationship handling, and treating a blank nullable session reference as SQL NULL.
2. `python scripts/validate_processed_data.py` — **65,944 rows**, **11,953 missing cells**, **0 duplicate rows**, 35 observed event names, and no orphan references or session-owner mismatches.
3. In-memory SQLite staging load using `docs/analytics-model/VELOOP_Analytics_Schema.sql` — all **7 tables** and **65,944 rows** loaded; `PRAGMA foreign_key_check` returned **0 violations**. Milestones received a generated milestone_sk because the source CSV has no independent ID.

## Limits of this evidence

This validates the simulated CSV profile and draft SQLite staging schema only. It is not a full Streamlit UI regression suite, production integration test, security review, reconciliation against live ledger totals, or business-owner approval. No actual Wallet, Withdrawal, Referral conversion, reward amount, wallet-credit, or payout transaction data is present. Re-run the checks on each approved production extract and preserve its dated version and source hashes.

## Local rerun — 2026-12-03

The checks were rerun from the local GitHub ZIP copy. The run covered the seven processed simulated CSV files only; no production data was used.

- Unit tests: 5 passed.
- Processed-data validator: 65,944 rows, 11,953 missing cells, and 0 exact duplicate rows.
- SQLite staging validation: 7 tables and 65,944 rows loaded; 0 foreign-key violations.
- Event inventory: 35 observed event names.

This rerun does not independently re-verify the GitHub source hashes listed above. It is not a production integration test or business-owner approval.
