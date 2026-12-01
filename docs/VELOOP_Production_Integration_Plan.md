# VELOOP Rewards Analytics — Production Integration Plan

**Status:** Design and source-request plan; no production connection has been made.
**Current baseline:** Seven simulated processed CSVs only.

## Current boundary

The dashboard reads `data/processed/` CSVs. The daily `wallet_activity` and `referral_activity` flags, reward-related event flags, and daily reward-claim markers indicate simulated activity only. They do not establish a posted wallet credit, a balance, a successful withdrawal, a qualified referral, or a reward amount. The repository contains no withdrawal transaction source. Do not join these flags to financial outcomes or present the dashboard's values as production performance.

## Proposed integration flow

```mermaid
flowchart LR
    A[VELOOP approved read-only APIs or exports] --> B[Restricted immutable landing zone]
    B --> C[Schema, freshness, identity, and reconciliation checks]
    C --> D[Staging with pseudonymous analytics user key]
    D --> E[Conformed event and transaction facts]
    E --> F[Metric layer with owner-approved definitions]
    F --> G[Aggregated read-only dashboard]
    C --> H[Restricted exception report and source reconciliation]
```

Use an approved API, warehouse read replica, or scheduled export selected by VELOOP's system owner. Keep credentials in the deployment secret manager, outside GitHub. Keep raw personal and financial records in a restricted environment; the public repository must continue to contain simulated/sample data only. The dashboard should consume curated aggregates or a read-only semantic layer, not connect directly to payment or wallet production systems.

## Source contracts to request

| Domain | Minimum fields / source facts | Analytics purpose | Required owner decisions |
|---|---|---|---|
| User identity | Stable source user key; account created/closed timestamps; account state; approved acquisition/referral attribution | Pseudonymous user dimension and joins | Identity mapping, deletion behavior, allowed fields, timezone |
| Product events | Immutable event ID or idempotency key; pseudonymous user key; session ID where applicable; event name; occurred-at timestamp with timezone; status; schema/app version; required event properties | Event funnels, feature adoption, session journeys | Trigger point, success semantics, retry/deduplication, event retention |
| Wallet ledger | Wallet transaction ID; user key; credit/debit/adjustment type; amount; currency or reward unit; lifecycle status; created/posted/reversed timestamps; source/reference transaction ID; idempotency key | Posted credits/debits, balances from ledger, reconciliation | Balance source of truth, pending vs posted, reversals, currency/unit rules |
| Withdrawals | Withdrawal ID; user key; requested amount/currency; fee if applicable; requested/updated/settled timestamps; status history; non-sensitive provider reference; failure/reversal code | Request funnel, success/failure, settlement latency and amount | Status map, treatment of cancelled/reversed requests, fees, payout completion |
| Referrals | Referral ID; referrer and referred-user keys; referral-code attribution; lifecycle timestamps; eligibility/qualification status; reward transaction reference | Referral attribution, qualified conversion, reward linkage | Qualification rule, attribution window, self-referral/fraud exclusions, privacy |
| Reward transactions | Reward transaction ID; user key; reward source/type; amount and unit; claim/approval/credit/reversal status and timestamps; linked wallet transaction or source activity; idempotency key | Issued vs claimed vs approved vs credited reward analytics | State transitions, valuation, expiry, reversals, transaction linkage |

Do not ingest bank-account, card, password, authentication-secret, or unnecessary free-text fields for analytics. A provider reference must be tokenized or minimized by the source owner.

## Canonical model additions after contracts are approved

Retain the current simulated staging tables as demonstration inputs. Add separate production facts rather than overloading activity flags:

- `fact_product_event` at one row per deduplicated source event.
- `fact_wallet_transaction` at one row per immutable ledger transaction or ledger adjustment.
- `fact_withdrawal_lifecycle` at one row per withdrawal, with status-history rows if the source is stateful.
- `fact_referral_lifecycle` at one row per referral relationship, with explicit qualification timestamps and status history where needed.
- `fact_reward_transaction` at one row per reward issue/claim/approval/credit/reversal record, linked to source activity and wallet ledger where supplied.
- Conformed `dim_user`, `dim_date`, `dim_feature`, and approved status/source dimensions with effective dates where source history requires them.

Store source identifiers in the restricted staging layer and use a stable pseudonymous `analytics_user_key` downstream. Preserve source IDs only where permitted for idempotency, lineage, and reconciliation; apply least privilege to access.

## Validation and reconciliation gates

Before any production dashboard is enabled, require:

1. Source schema and refresh contract approved by the source owner, with extraction timestamp, schema version, timezone, and expected cadence.
2. Required-column, uniqueness, domain/status, timestamp-order, foreign-key, duplicate/idempotency, and late-arrival checks on each batch.
3. Amount and unit checks that allow legitimate reversal/adjustment signs as explicitly defined by the source owner.
4. Row-count and monetary reconciliation by batch, currency/unit, status, and source system against source control totals. Investigate every unexplained difference.
5. Pseudonymization, field minimization, access roles, retention/deletion, audit logging, and incident path approved by VELOOP data/privacy owners.
6. Non-production integration tests and business acceptance tests for pending, posted, failed, cancelled, reversed, retried, and duplicate cases.
7. KPI, status mapping, event triggers, report labels, dashboard access, rollback, and monitoring approved before production release.

## KPI mapping rules

- Count wallet activity only from ledger transactions using the approved posted/settled state; derive a balance only from an approved opening balance plus ordered ledger movements, or use a separately approved balance snapshot.
- Count withdrawals by lifecycle state and distinguish requested, processing, paid, failed, cancelled, and reversed outcomes; never equate a request with a payout.
- Count referral conversion only after the approved qualification event and attribution rule; a referral code or share event alone is not a conversion.
- Report reward issued, claimed, approved, credited, expired, and reversed separately. A feature event or claim marker is not proof of wallet credit.

## Minimum VELOOP inputs needed to implement

- Read-only sandbox/API or warehouse access, or approved representative transaction extracts for the domains above.
- Data owner and product owner names/roles, source-of-truth choices, field definitions, allowed status maps, timezone, refresh expectations, and acceptance thresholds.
- Data/privacy approval for identifiers, fields, access audience, retention, and public-repository boundaries.

Until those inputs are supplied and approved, this plan is the handoff for integration; the production data connector and transaction KPIs remain unimplemented and unavailable.

