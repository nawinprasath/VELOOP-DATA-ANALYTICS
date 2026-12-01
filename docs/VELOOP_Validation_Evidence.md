# VELOOP Rewards Analytics — Validation Evidence

**Status:** Evidence summary for review  
**Environment/data:** Local validation against the seven processed simulated CSV files and current repository reports; no production data used.

## Evidence summary

| Check | Result | Evidence / interpretation |
|---|---:|---|
| Dataset row total | 65,944 | Sum of the seven processed CSV row counts. |
| Exact duplicate rows | 0 | Existing duplicate profile across all seven files. |
| Candidate key duplicates | 0 | Candidate keys checked per logical model; dataset profile describes candidate keys as unique and non-null. |
| Missing cells | 11,953 | Task Activity 10,494; Users 953; Sessions 466; Milestones 40. Missingness is not automatically a defect. |
| Invalid user/session references | 0 | Existing referential-integrity report: Sessions to Users; Feature Events to Users/Sessions; Task Activity to Users/Sessions; Milestones to Users/Sessions. |
| Required Sessions.exit_feature missing | 466 rows | Source dictionary marks the field Required; surfaced as a source-quality finding. |
| Negative Users.days_since_registration | 4 rows | Source validation is >=0; surfaced without correction. |
| Daily task count comparison | 423 rows | completed_task_count > task_count; source definitions do not establish same date basis/aggregation semantics, so result remains review/pending definition. |

## Schema load validation

The draft SQLite-compatible schema was executed in an in-memory database with foreign-key enforcement enabled. All seven CSVs loaded successfully:

| Table | Rows loaded |
|---|---:|
| users | 1,000 |
| sessions | 7,913 |
| daily_activity | 6,667 |
| feature_events | 35,704 |
| task_activity | 9,846 |
| milestones | 4,799 |
| feature_usage | 15 |
| **Total** | **65,944** |

SQLite PRAGMA foreign_key_check returned **0 violations**. A generated sequential milestone_sk was assigned for the test load because the source milestone CSV has no independent ID; the CSV itself was not changed.

## Interpretation and limits

- Results describe the supplied simulated files and current draft schema only.
- A successful load proves column/type/key compatibility for these files; it does not confirm production data contracts or business meaning.
- The 423 task-count rows remain unresolved until task-count grain/date basis is confirmed.
- No Wallet, Withdrawal, Referral conversion, reward amount, credit or payout transaction checks can be run because those source data are absent.
- This summary does not claim that a full dashboard UI regression suite or production integration test was run.
- Re-run profiling and schema validation against each approved production extract before use; retain dated outputs and source/version metadata.
