# VELOOP Rewards Analytics — Consolidated Project Report

**Status:** Review draft  
**Scope:** Repository audit, processed-data profiling, dashboard review, analytics documentation, logical model and staging schema  
**Data basis:** Seven simulated processed CSV files. No production transaction feed was available.

## Executive summary

The repository provides a Streamlit dashboard, processed CSV datasets, and pipeline code for engagement, sessions, task activity, feature use, simulated reward-related signals, and data-quality checks. The processed files total **65,944 rows**. The audit found **11,953 missing cells**, **0 exact duplicate rows**, unique/non-null candidate keys, and **0 invalid user/session references** in the checked relationships.

The dashboard and documentation must be read as a demonstration over simulated data. No actual VELOOP Wallet balance or transaction, Withdrawal, Referral conversion, reward amount, or payout data is present. Production performance conclusions are therefore out of scope.

## Data inventory and evidence

| Processed dataset | Rows | Columns | Observed grain / key |
|---|---:|---:|---|
| users.csv | 1,000 | 27 | One user; user_id |
| sessions.csv | 7,913 | 12 | One session; session_id |
| daily_activity.csv | 6,667 | 17 | One user and activity date; user_id + activity_date |
| feature_events.csv | 35,704 | 13 | One event; event_id |
| task_activity.csv | 9,846 | 12 | One task activity; activity_id |
| milestones.csv | 4,799 | 6 | One milestone occurrence; warehouse surrogate needed |
| feature_usage.csv | 15 | 7 | One summary row per feature_name |
| **Total** | **65,944** | — | Across seven CSV files |

## Profile results

- Exact duplicate rows: **0** across the seven files.
- Candidate keys checked: **0 duplicate key values/tuples**; candidate keys are reported non-null in the repository profile.
- Referential checks: **0 invalid references** for sessions to users; events to users/sessions; tasks to users/sessions; milestones to users/sessions. Milestones.session_id is nullable.
- Missing cells: **11,953** total—Task Activity **10,494**, Users **953**, Sessions **466**, Milestones **40**.
- Confirmed dictionary-based findings in the source workbook: **466** Sessions rows are missing exit_feature although its source definition says Required; **4** Users rows have negative days_since_registration despite a >=0 rule.
- Pending definition: **423** Daily Activity rows have completed_task_count > task_count; the source dictionary does not define the task counts' date basis or aggregation semantics.
- Missing cells are not automatically defects; interpret them against status and source-field rules.

## Dashboard and analytics documentation

The dashboard reads the seven processed files and contains Executive Overview, User Engagement, Task Performance, Feature Usage, Product Activity, and Data Quality views. Data-quality checks distinguish observed file properties from checks awaiting confirmed business definitions.

The documentation workbook contains **34 KPI entries**, **35 observed event names** with tracking notes, and **94 processed-field dictionary entries**. The logical model, ER diagram source, and SQLite-compatible staging SQL schema are in docs/analytics-model/.

## Known limitations and risks

1. All seven datasets are simulated; counts do not describe production users or business performance.
2. wallet_activity, referral_activity, reward-related flags and claim markers are activity signals only. They do not provide balances, amounts, conversion, credits or payouts.
3. No withdrawal dataset or field exists.
4. feature_usage is a derived aggregate snapshot and should not be treated as raw event data.
5. The source user file includes personal fields such as name, email, city and referral code; analytical use should minimize exposure.
6. Daily activity timezone/grain, task metric definitions, production event deduplication and retention rules need owner confirmation.

## Deliverables and review state

- Repository audit and dashboard wording update: dashboard/app.py change is limited to the task-count check label/recommendation and is staged on the review branch.
- KPI catalogue, event tracking notes and data dictionary: docs/VELOOP_Analytics_Documentation_Pack.xlsx.
- Logical data model: docs/analytics-model/VELOOP_Logical_Data_Model.md.
- ER diagram source: docs/analytics-model/VELOOP_ER_Diagram.mmd.
- Staging SQL: docs/analytics-model/VELOOP_Analytics_Schema.sql.
- Governance, developer handoff and validation evidence: companion documents in this folder.

These are review-branch drafts. They have not been merged to main or deployed.

## Decisions needed

Before production adoption, the VELOOP data/product owners should confirm daily date basis and timezone, task count definitions, production event contracts and deduplication, privacy/retention/access rules, and transaction sources and definitions for Wallet, Withdrawals, Referrals and reward credits.
