# VELOOP Rewards Analytics — Logical Data Model

**Status:** Draft for review  
**Scope:** Seven processed CSV datasets and current dashboard implementation  
**Data provenance:** Simulated data only. This model does not describe verified VELOOP production transactions.

## Model overview

The model has a user entity at its center, with session, daily activity, event, task activity, and milestone records linked by the identifiers present in the processed files. `feature_usage` is a pre-aggregated feature summary derived from activity, so it is kept separate from the user-level event facts. The SQL schema is a SQLite-compatible logical/staging schema that preserves source fields and enforces only relationships supported by the current files. The ER diagram enumerates all 95 staging columns and has been checked against the SQL table definitions.

## Entities and observed grain

| Entity / source file | Rows × columns | Intended grain | Key used in draft | Notes |
|---|---:|---|---|---|
| Users (`users.csv`) | 1,000 × 27 | One simulated user | `user_id` | User profile and current account attributes. Contains personal contact fields in the source; the schema retains them for fidelity, but analytical extracts should minimize or remove them. |
| Sessions (`sessions.csv`) | 7,913 × 12 | One session | `session_id` | `user_id` references Users. |
| Daily Activity (`daily_activity.csv`) | 6,667 × 17 | One user per activity date, as observed | (`user_id`, `activity_date`) | This composite is unique in the supplied file. Confirm production aggregation rules and timezone before adoption. |
| Feature Events (`feature_events.csv`) | 35,704 × 13 | One event | `event_id` | `user_id` and `session_id` reference Users and Sessions. |
| Task Activity (`task_activity.csv`) | 9,846 × 12 | One task activity record | `activity_id` | `user_id` and `session_id` reference Users and Sessions. |
| Milestones (`milestones.csv`) | 4,799 × 6 | One milestone occurrence | Generated `milestone_sk` | Source has no standalone milestone ID; use a warehouse-generated surrogate on load. `user_id` references Users; nullable `session_id` references Sessions. |
| Feature Usage (`feature_usage.csv`) | 15 × 7 | One aggregate row per feature name | `feature_name` | Summary metrics, not event-level records; likely derived from feature events. No direct user foreign key. |

## Relationships and checks

- Users 1 → many Sessions, Daily Activity, Feature Events, Task Activity, and Milestones.
- Sessions 1 → many Feature Events, Task Activity, and Milestones. A milestone session reference can be absent.
- Daily Activity has no session key and must not be joined directly to individual sessions as if each daily row represented a session.
- Feature Usage summarizes by `feature_name`; joining it to event-level facts is a dimension/summary comparison, not a one-to-one relationship.
- The existing referential-integrity report records **0 invalid references** for session-to-user, event-to-user/session, task-to-user/session, and milestone-to-user/session checks. The milestone `session_id` field is nullable (40 missing values in the audit report).
- The seven files have **0 exact duplicate rows**. Candidate keys above were checked against the supplied files and had 0 duplicate key values/tuples.

## Data quality and interpretation limits

- The seven files total **65,944 rows**. The audit found **11,953 missing cells** overall; missingness is not automatically a defect. For example, task completion time and failure reason can be absent depending on task status.
- **423** daily activity rows have `completed_task_count > task_count`. The task-count meaning and date basis are not defined in the source dictionary; treat this as an unresolved validation issue, not a corrected fact.
- Reward, wallet, and referral columns are activity indicators or flags. They do not establish money/value, wallet balance, referral conversion, or payout transactions.
- No withdrawal dataset or withdrawal field exists in these seven CSVs.
- The current data does not support production claims. Before production use, confirm grain, event identity and deduplication, timezone, metric definitions, retention/privacy rules, and source-system ownership.

## Implementation notes

1. Load source files into staging tables using the included `VELOOP_Analytics_Schema.sql`.
2. Store ISO-formatted date/time values as text in SQLite staging; validate/convert to native timestamp types in a production warehouse after timezone rules are approved.
3. Assign `milestone_sk` during load; it is not present in the CSV.
4. Keep `feature_usage` marked as a derived snapshot and document its refresh date/process when one becomes available.
5. For production integration, obtain approved source contracts for Wallet, Withdrawals, Referrals, and reward transactions. Add separate transaction entities only after their identifiers, statuses, amounts, currencies, and lifecycle rules are confirmed.

## Review decisions needed before production adoption

- Confirm whether daily activity grain is exactly one row per user-local date or UTC date.
- Define `task_count` and `completed_task_count`, including whether counts are cumulative, daily, or based on another period.
- Confirm event uniqueness, retry/deduplication behavior, and whether session IDs can be null in production.
- Confirm retention and access rules for email, name, city, and other personal data.
- Supply production schemas and business definitions for wallet, withdrawals, referral conversions, and reward credits before extending this model.

