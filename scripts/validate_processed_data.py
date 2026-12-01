#!/usr/bin/env python3
"""Read-only profiler and relationship validator for VELOOP processed CSVs.

The validator never changes input files. It prints a JSON report to stdout;
pass --output to save a copy of that report elsewhere.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Iterable


DATASETS = {
    "users": {"key": ("user_id",)},
    "daily_activity": {"key": ("user_id", "activity_date")},
    "sessions": {"key": ("session_id",)},
    "task_activity": {"key": ("activity_id",)},
    "feature_events": {"key": ("event_id",)},
    "feature_usage": {"key": ("feature_name",)},
    # milestones.csv has no independent source key; the staging schema creates
    # a warehouse surrogate only when it loads the file.
    "milestones": {"key": None},
}

RELATIONSHIPS = (
    ("daily_activity", "user_id", "users", "user_id", False),
    ("sessions", "user_id", "users", "user_id", False),
    ("task_activity", "user_id", "users", "user_id", False),
    ("feature_events", "user_id", "users", "user_id", False),
    ("milestones", "user_id", "users", "user_id", False),
    ("task_activity", "session_id", "sessions", "session_id", False),
    ("feature_events", "session_id", "sessions", "session_id", False),
    ("milestones", "session_id", "sessions", "session_id", True),
)


def missing(value: str | None) -> bool:
    return value is None or not value.strip()


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames:
            raise ValueError(f"CSV has no header: {path}")
        headers = list(reader.fieldnames)
        if len(headers) != len(set(headers)):
            raise ValueError(f"CSV contains duplicate column names: {path}")
        rows = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"CSV row has more fields than its header at line {line_number}: {path}")
            rows.append({name: row.get(name) or "" for name in headers})
    return headers, rows


def repeated_records(rows: Iterable[dict[str, str]], columns: tuple[str, ...]) -> int:
    seen: set[tuple[str, ...]] = set()
    repeated = 0
    for row in rows:
        values = tuple(row.get(column, "") or "" for column in columns)
        if values in seen:
            repeated += 1
        else:
            seen.add(values)
    return repeated


def key_profile(rows: list[dict[str, str]], key: tuple[str, ...]) -> dict[str, int]:
    missing_rows = sum(any(missing(row.get(column)) for column in key) for row in rows)
    counts = Counter(
        tuple((row.get(column) or "").strip() for column in key)
        for row in rows
        if not any(missing(row.get(column)) for column in key)
    )
    return {
        "rows_missing_key": missing_rows,
        "duplicate_key_rows_after_first": sum(count - 1 for count in counts.values() if count > 1),
    }


def relationship_profile(
    source_rows: list[dict[str, str]],
    source_column: str,
    target_rows: list[dict[str, str]],
    target_column: str,
    nullable: bool,
) -> dict[str, int]:
    target_keys = {
        (row.get(target_column) or "").strip()
        for row in target_rows
        if not missing(row.get(target_column))
    }
    missing_refs = sum(missing(row.get(source_column)) for row in source_rows)
    orphan_refs = sum(
        not missing(row.get(source_column))
        and (row.get(source_column) or "").strip() not in target_keys
        for row in source_rows
    )
    return {
        "nullable": nullable,
        "missing_source_references": missing_refs,
        "orphan_source_references": orphan_refs,
    }


def validate_staging_schema(data: dict, schema_path: Path) -> dict:
    """Load all processed CSV rows into an in-memory SQLite staging schema."""
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema_path.read_text(encoding="utf-8"))
        loaded = {}
        for table, (headers, rows) in data.items():
            columns = ", ".join('"' + column.replace('"', '""') + '"' for column in headers)
            placeholders = ", ".join("?" for _ in headers)
            statement = f'INSERT INTO "{table}" ({columns}) VALUES ({placeholders})'
            try:
                connection.executemany(
                    statement,
                    [tuple(None if missing(row[column]) else row[column] for column in headers) for row in rows],
                )
            except sqlite3.IntegrityError as error:
                raise ValueError(f"SQLite load failed for table {table}: {error}") from error
            loaded[table] = connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        violations = connection.execute("PRAGMA foreign_key_check").fetchall()
        return {
            "status": "pass" if not violations else "review",
            "tables_loaded": len(loaded),
            "rows_loaded": sum(loaded.values()),
            "rows_by_table": loaded,
            "foreign_key_violation_count": len(violations),
        }
    finally:
        connection.close()


def analyze(data_dir: Path) -> dict:
    data: dict[str, tuple[list[str], list[dict[str, str]]]] = {}
    datasets = {}
    total_rows = 0
    total_cells = 0
    total_missing = 0
    total_exact_duplicates = 0

    for name, definition in DATASETS.items():
        path = data_dir / f"{name}.csv"
        if not path.is_file():
            raise FileNotFoundError(f"Required processed CSV is missing: {path}")
        headers, rows = read_csv(path)
        data[name] = (headers, rows)
        missing_by_column = {
            column: sum(missing(row.get(column)) for row in rows)
            for column in headers
        }
        missing_by_column = {column: count for column, count in missing_by_column.items() if count}
        exact_duplicates = repeated_records(rows, tuple(headers))
        key = definition["key"]
        entry = {
            "path": path.as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "rows": len(rows),
            "columns": len(headers),
            "column_names": headers,
            "missing_cells": sum(missing_by_column.values()),
            "missing_by_column": missing_by_column,
            "exact_duplicate_rows_after_first": exact_duplicates,
            "candidate_key": list(key) if key else None,
            "candidate_key_profile": key_profile(rows, key) if key else None,
        }
        datasets[name] = entry
        total_rows += len(rows)
        total_cells += len(rows) * len(headers)
        total_missing += entry["missing_cells"]
        total_exact_duplicates += exact_duplicates

    relationships = {}
    for source, source_column, target, target_column, nullable in RELATIONSHIPS:
        label = f"{source}.{source_column}->{target}.{target_column}"
        relationships[label] = relationship_profile(
            data[source][1], source_column, data[target][1], target_column, nullable
        )

    sessions_by_id = {
        (row.get("session_id") or "").strip(): (row.get("user_id") or "").strip()
        for row in data["sessions"][1]
        if not missing(row.get("session_id"))
    }
    session_owner_mismatches = {}
    for name in ("task_activity", "feature_events", "milestones"):
        session_owner_mismatches[name] = sum(
            not missing(row.get("session_id"))
            and (row.get("session_id") or "").strip() in sessions_by_id
            and (row.get("user_id") or "").strip()
            != sessions_by_id[(row.get("session_id") or "").strip()]
            for row in data[name][1]
        )

    users = data["users"][1]
    sessions = data["sessions"][1]
    daily = data["daily_activity"][1]
    tasks = data["task_activity"][1]
    findings = {
        "required_sessions_exit_feature_missing": sum(missing(row.get("exit_feature")) for row in sessions),
        "users_negative_days_since_registration": sum(
            not missing(row.get("days_since_registration"))
            and float(row["days_since_registration"]) < 0
            for row in users
        ),
        "daily_completed_task_count_greater_than_task_count": sum(
            not missing(row.get("completed_task_count"))
            and not missing(row.get("task_count"))
            and float(row["completed_task_count"]) > float(row["task_count"])
            for row in daily
        ),
        "failed_or_abandoned_tasks_missing_failure_reason": sum(
            (row.get("task_status") or "").strip().casefold() in {"failed", "abandoned"}
            and missing(row.get("failure_reason"))
            for row in tasks
        ),
        "referral_acquired_users_missing_referral_detail": sum(
            (row.get("acquisition_source") or "").strip().casefold() == "referral"
            and missing(row.get("referral_source_detail"))
            for row in users
        ),
    }

    event_names = sorted({
        (row.get("event_name") or "").strip()
        for row in data["feature_events"][1]
        if not missing(row.get("event_name"))
    })
    return {
        "scope": "Seven processed simulated CSV files only; not VELOOP production transactions.",
        "dataset_count": len(datasets),
        "total_rows": total_rows,
        "total_cells": total_cells,
        "total_missing_cells": total_missing,
        "total_missing_cell_percent": round(total_missing / total_cells * 100, 4) if total_cells else 0.0,
        "total_exact_duplicate_rows_after_first": total_exact_duplicates,
        "observed_event_name_count": len(event_names),
        "observed_event_names": event_names,
        "datasets": datasets,
        "relationships": relationships,
        "session_user_consistency_mismatch_rows": session_owner_mismatches,
        "business_rule_findings": findings,
        "interpretation": {
            "missing_cells": "Profile only; optional or status-conditional nulls are not automatically defects.",
            "task_count_comparison": "Review only; source definition does not confirm equal date basis or aggregation grain.",
            "production_boundary": "Wallet, withdrawals, referral conversions, reward amounts, credits, and payouts require approved transaction sources.",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--schema-path", type=Path, default=Path("docs/analytics-model/VELOOP_Analytics_Schema.sql"))
    parser.add_argument("--output", type=Path, help="Optional JSON report path; input CSVs remain read-only.")
    args = parser.parse_args()
    report = analyze(args.data_dir)
    if args.schema_path.is_file():
        data = {
            name: read_csv(args.data_dir / f"{name}.csv")
            for name in DATASETS
        }
        report["staging_schema_validation"] = validate_staging_schema(data, args.schema_path)
    else:
        report["staging_schema_validation"] = {
            "status": "not_run",
            "reason": f"Schema SQL file not found: {args.schema_path}",
        }
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

