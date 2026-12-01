-- VELOOP Rewards Analytics logical/staging schema
-- SQLite-compatible. Based on seven simulated processed CSV files only.
-- This schema is not a production VELOOP transaction schema.
-- ISO 8601 date/time strings are kept as TEXT in staging; confirm timezone policy.

PRAGMA foreign_keys = ON;

CREATE TABLE users (
    user_id TEXT PRIMARY KEY,
    full_name TEXT,
    email TEXT,
    age INTEGER,
    gender TEXT,
    state TEXT,
    city TEXT,
    registration_datetime TEXT,
    acquisition_source TEXT,
    referral_source_detail TEXT,
    primary_device TEXT,
    platform TEXT,
    account_status TEXT,
    email_verification_status TEXT,
    onboarding_status TEXT,
    last_login_datetime TEXT,
    lifetime_sessions INTEGER,
    active_days INTEGER,
    xp_balance INTEGER,
    referral_code TEXT,
    days_since_registration REAL,
    is_active_7d TEXT,
    is_active_30d TEXT,
    consent_status TEXT,
    marketing_opt_in TEXT,
    account_created_via TEXT,
    country TEXT
);

CREATE TABLE sessions (
    session_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    session_start TEXT,
    session_end TEXT,
    session_duration_seconds INTEGER,
    device TEXT,
    platform TEXT,
    entry_point TEXT,
    exit_feature TEXT,
    events_in_session INTEGER,
    features_used_count INTEGER,
    session_status TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE daily_activity (
    user_id TEXT NOT NULL,
    activity_date TEXT NOT NULL,
    session_count INTEGER,
    session_duration_minutes REAL,
    event_count INTEGER,
    feature_count INTEGER,
    task_count INTEGER,
    completed_task_count INTEGER,
    reward_activity_count INTEGER,
    xp_activity_count INTEGER,
    streak_activity TEXT,
    daily_reward_claimed TEXT,
    mission_activity TEXT,
    spin_activity TEXT,
    referral_activity TEXT,
    wallet_activity TEXT,
    active_flag TEXT,
    PRIMARY KEY (user_id, activity_date),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE feature_events (
    event_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    session_id TEXT NOT NULL,
    event_datetime TEXT,
    feature_name TEXT,
    event_name TEXT,
    event_status TEXT,
    device TEXT,
    platform TEXT,
    acquisition_source TEXT,
    sequence_number INTEGER,
    reward_related_flag TEXT,
    xp_related_flag TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);

CREATE TABLE task_activity (
    activity_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    task_id TEXT,
    task_category TEXT,
    task_viewed_at TEXT,
    task_started_at TEXT,
    task_completed_at TEXT,
    task_status TEXT,
    failure_reason TEXT,
    reward_status TEXT,
    device TEXT,
    session_id TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);

CREATE TABLE milestones (
    milestone_sk INTEGER PRIMARY KEY,
    user_id TEXT NOT NULL,
    milestone_type TEXT,
    milestone_datetime TEXT,
    milestone_value REAL,
    source_event TEXT,
    session_id TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);

-- Derived summary snapshot; source CSV contains one row per feature_name.
-- This is not an event fact table and has no user/session foreign key.
CREATE TABLE feature_usage (
    feature_name TEXT PRIMARY KEY,
    unique_users INTEGER,
    total_events INTEGER,
    sessions_with_feature INTEGER,
    users_with_success_event INTEGER,
    events_per_user REAL,
    sessions_per_user REAL
);

CREATE INDEX idx_sessions_user ON sessions(user_id);
CREATE INDEX idx_daily_activity_date ON daily_activity(activity_date);
CREATE INDEX idx_feature_events_user_time ON feature_events(user_id, event_datetime);
CREATE INDEX idx_feature_events_session ON feature_events(session_id);
CREATE INDEX idx_task_activity_user ON task_activity(user_id);
CREATE INDEX idx_task_activity_session ON task_activity(session_id);
CREATE INDEX idx_milestones_user_time ON milestones(user_id, milestone_datetime);
CREATE INDEX idx_milestones_session ON milestones(session_id);

