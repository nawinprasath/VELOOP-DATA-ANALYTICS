"""Export the approved workbook sheets to the dashboard's processed CSVs."""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "data" / "processed"

DATASETS = {
    "users.csv": ("VELoop_Rewards_Data_01.xlsx", "Users_1000_Clean"),
    "sessions.csv": ("VELOOP_Simulated_User_Behavior_1000.xlsx", "02_Sessions"),
    "feature_events.csv": ("VELOOP_Simulated_User_Behavior_1000.xlsx", "03_Feature_Events"),
    "daily_activity.csv": ("VELOOP_Simulated_User_Behavior_1000.xlsx", "04_Daily_Activity"),
    "task_activity.csv": ("VELOOP_Simulated_User_Behavior_1000.xlsx", "05_Task_Activity"),
    "milestones.csv": ("VELOOP_Simulated_User_Behavior_1000.xlsx", "06_Milestones"),
    "feature_usage.csv": ("VELOOP_Simulated_User_Behavior_1000.xlsx", "07_Feature_Usage"),
}


def load_source_sheets() -> dict[str, pd.DataFrame]:
    missing = sorted({workbook for workbook, _ in DATASETS.values()
                      if not (RAW_DIR / workbook).is_file()})
    if missing:
        paths = "\n".join(f"- {RAW_DIR / workbook}" for workbook in missing)
        raise FileNotFoundError(
            "Required source workbook(s) are missing. Add the supplied files to data/raw:\n"
            + paths
        )

    frames = {}
    for filename, (workbook, sheet) in DATASETS.items():
        frames[filename] = pd.read_excel(RAW_DIR / workbook, sheet_name=sheet)
    return frames


def validate_schemas(frames: dict[str, pd.DataFrame]) -> None:
    problems = []
    for filename, frame in frames.items():
        reference = OUTPUT_DIR / filename
        if not reference.is_file():
            problems.append(f"Missing schema reference: {reference}")
            continue
        expected = pd.read_csv(reference, nrows=0).columns.tolist()
        actual = frame.columns.tolist()
        if actual != expected:
            problems.append(
                f"{filename} columns do not match the committed schema. "
                f"Expected {expected}; received {actual}."
            )
    if problems:
        raise ValueError("Source schema validation failed:\n- " + "\n- ".join(problems))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write",
        action="store_true",
        help="Replace processed CSVs after all source sheets pass schema validation.",
    )
    args = parser.parse_args()

    frames = load_source_sheets()
    validate_schemas(frames)

    if not args.write:
        for filename, frame in frames.items():
            print(f"Schema OK: {filename} ({len(frame):,} rows, {len(frame.columns)} columns)")
        print("No files written. Re-run with --write to rebuild data/processed/.")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="velop-rebuild-", dir=OUTPUT_DIR) as temp_dir:
        staged = Path(temp_dir)
        for filename, frame in frames.items():
            frame.to_csv(staged / filename, index=False)
        for filename in DATASETS:
            (staged / filename).replace(OUTPUT_DIR / filename)

    for filename, frame in frames.items():
        print(f"Rebuilt {filename}: {len(frame):,} rows, {len(frame.columns)} columns")


if __name__ == "__main__":
    main()
