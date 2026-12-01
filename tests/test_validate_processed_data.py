import tempfile
import unittest
import sys
from pathlib import Path

script_dir = Path(__file__).resolve().parents[1] / "scripts"
if not script_dir.is_dir():
    script_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(script_dir))

from validate_processed_data import (
    key_profile,
    read_csv,
    relationship_profile,
    repeated_records,
    validate_staging_schema,
)


class ValidatorTests(unittest.TestCase):
    def test_csv_reader_preserves_quoted_commas_and_newlines(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "sample.csv"
            path.write_text('id,note\n1,"one, two"\n2,"line one\nline two"\n', encoding="utf-8")
            headers, rows = read_csv(path)
        self.assertEqual(headers, ["id", "note"])
        self.assertEqual(rows[0]["note"], "one, two")
        self.assertEqual(rows[1]["note"].replace("\r\n", "\n"), "line one\nline two")

    def test_duplicate_profile_counts_repeated_rows_after_first(self):
        rows = [{"id": "a"}, {"id": "a"}, {"id": "b"}, {"id": "a"}]
        self.assertEqual(repeated_records(rows, ("id",)), 2)

    def test_composite_key_reports_missing_and_repeated_rows(self):
        rows = [
            {"user": "u1", "date": "d1"},
            {"user": "u1", "date": "d1"},
            {"user": "", "date": "d2"},
        ]
        self.assertEqual(
            key_profile(rows, ("user", "date")),
            {"rows_missing_key": 1, "duplicate_key_rows_after_first": 1},
        )

    def test_relationship_distinguishes_nullable_reference_from_orphan(self):
        source = [{"session": "s1"}, {"session": "missing"}, {"session": ""}]
        target = [{"id": "s1"}]
        result = relationship_profile(source, "session", target, "id", True)
        self.assertEqual(result["missing_source_references"], 1)
        self.assertEqual(result["orphan_source_references"], 1)
        self.assertTrue(result["nullable"])

    def test_schema_loader_treats_blank_nullable_reference_as_null(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            schema = Path(temp_dir) / "schema.sql"
            schema.write_text(
                "PRAGMA foreign_keys = ON;"
                "CREATE TABLE users (user_id TEXT PRIMARY KEY);"
                "CREATE TABLE milestones (milestone_sk INTEGER PRIMARY KEY, "
                "user_id TEXT NOT NULL, session_id TEXT, "
                "FOREIGN KEY (user_id) REFERENCES users(user_id));",
                encoding="utf-8",
            )
            data = {
                "users": (["user_id"], [{"user_id": "u1"}]),
                "milestones": (
                    ["user_id", "session_id"],
                    [{"user_id": "u1", "session_id": ""}],
                ),
            }
            result = validate_staging_schema(data, schema)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["rows_loaded"], 2)
        self.assertEqual(result["foreign_key_violation_count"], 0)


if __name__ == "__main__":
    unittest.main()

