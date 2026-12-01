# VELOOP Rewards Analytics — Data Governance Draft

**Status:** Proposed working controls for review  
**Data scope:** Simulated processed files and future production integration

## 1. Purpose and scope

This draft describes minimum governance controls for the analytics repository and dashboard. It does not assert a legal compliance determination or replace VELOOP policy. Current dashboard outputs are based on simulated data and must be identified as such.

## 2. Data classification and minimization

- Treat full_name, email, city, referral_code, and any future stable user identifier as personal or linkable data.
- Keep direct identifiers out of routine dashboard views, screenshots, sample exports and public documentation unless a documented purpose requires them.
- Prefer a stable pseudonymous analytics key for production reporting; store the mapping separately under a restricted owner.
- Do not infer consent or marketing permission from account activity. Respect the source consent and opt-in fields and have the data owner define their production meaning.
- The current public processed data is simulated. Do not upload raw source workbooks or real transaction/user data to a public repository.

## 3. Ownership and approvals

| Responsibility | Accountable role | Minimum responsibility |
|---|---|---|
| Business definitions | VELOOP product/business owner | Approve KPI meaning, event semantics, date basis, status rules and acceptance criteria. |
| Source data | VELOOP system/data owner | Approve source access, schema, refresh, lineage and quality contracts. |
| Analytics model | Analytics owner | Maintain model, transformations, validation evidence and metric version history. |
| Access/privacy | Authorized data/privacy owner | Approve field access, minimization, retention and incident handling under VELOOP policy. |
| Dashboard/release | Engineering owner | Review code/schema, deployment configuration, monitoring and rollback path. |

Names and operational contacts should be filled in by VELOOP; none are invented here.

## 4. Data quality and lineage controls

- Record source, extraction time, dataset version, schema version, transformation version and row counts for each refresh.
- Run required-field, key uniqueness, foreign-key, timestamp, domain and business-rule checks before publishing.
- Label each check as Pass, Review, or Pending definition; never auto-correct values without an approved rule.
- Preserve source values and produce a reviewable exception report for failures.
- Current issues to track: 466 required Sessions.exit_feature values missing; 4 negative Users.days_since_registration values; 423 daily task-count comparisons pending definition.
- The documentation workbook contains 68 of 94 field definitions marked inferred/confirm, and the exact production triggers for all 35 observed events need product-owner confirmation before those items become production contracts.
- Reconfirm profile numbers on every production refresh; simulated-file figures are baseline evidence only.

## 5. Access, retention and sharing

- Apply least-privilege access to raw, processed and transaction data, with separate read and write permissions where available.
- Restrict personal and transaction fields to approved roles; use aggregated or pseudonymous data for broad dashboard access.
- Set retention and deletion periods through VELOOP policy before production data ingestion; do not invent a retention period in this draft.
- Review repository visibility before adding any real or sensitive data. The current GitHub repository is public; keep real user/transaction data out of it.
- Limit exports and screenshots to the minimum fields needed; review access logs and sharing settings under the owner's established process.

## 6. Production transaction boundary

Do not derive wallet balances, withdrawal outcomes, referral conversion or reward value from activity flags. Production integration requires owner-approved source contracts and definitions, including transaction/event identifiers, user mapping, status lifecycle, amount and currency, timestamps/timezone, reversals, retries and deduplication.

Wallet, Withdrawal, Referral conversion and reward-credit records should remain unavailable until appropriate source records are approved and validated.

## 7. Change management and incident handling

- Version metric definitions and schemas; record reviewer, approval date and effective date.
- Require peer review for code/schema changes and business-owner sign-off for KPI or event-definition changes.
- Validate in a non-production environment before release; document rollback and data-reprocessing approach.
- Route suspected exposure, corruption or unauthorized access through VELOOP's existing incident process. Contacts and timelines must be supplied by the organization.

## 8. Open governance decisions

Confirm data owner and approvers; user key/pseudonymization strategy; permitted fields and audiences; retention/deletion rules; consent/opt-in interpretation; refresh cadence and lineage expectations; production source access; incident contacts; and release approval path.
