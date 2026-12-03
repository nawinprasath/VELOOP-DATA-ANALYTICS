# VELOOP Rewards Analytics Dashboard

An interactive Streamlit dashboard and source-data analysis notebook for exploring user engagement, sessions, task performance, feature usage, simulated reward activity, and data quality across seven processed CSV datasets.

> **Data note:** The supplied datasets are simulated. Dashboard metrics describe those files only and must not be treated as actual VELOOP production performance.

## Live Dashboard

[Open the VELOOP Rewards Analytics Dashboard](https://veloop-rewards-analytics.streamlit.app/)

## Dashboard Pages

- **Executive Overview:** Summary metrics and dataset snapshot.
- **User Engagement:** Daily and weekly activity and session trends.
- **Task Performance:** Task status distribution and failure reasons.
- **Feature Usage:** Feature event and adoption comparisons.
- **Product Activity:** Simulated reward-related event and claim signals, plus coverage status for requested product areas.
- **Data Quality:** Dynamic missing-value and duplicate profiling, supported validation checks, recommendations, and checks pending a confirmed business rule.

## Task 01 Documentation and Validation

The [documentation index](docs/README.md) links the KPI catalogue, event tracking inventory, data dictionary, logical model, ER diagram, SQL staging schema, consolidated report, governance draft, developer handoff, validation evidence, and production integration plan.

Run the repository validation from the project root:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
python scripts/validate_processed_data.py
```

These checks cover the supplied simulated CSVs and staging schema only. They do not connect to VELOOP production transactions.

## Data Scope and Limitations

The dashboard uses seven processed CSV files in `data/processed/`. The public repository does not include the original Excel workbooks.

- Reward-related event flags and daily reward claim markers support activity counts only. They do not provide reward amounts, wallet credits, or payout transactions.
- Daily activity contains simulated `referral_activity` and `wallet_activity` Yes/No flags. These show activity signals only; they do not establish referral conversion, wallet balances, or transaction amounts.
- No withdrawal dataset or withdrawal field is present.
- **Production transaction analytics are pending because the required transaction-level data was not provided.** Wallet balances, withdrawals, referral conversions, and reward payouts cannot be verified or calculated from the supplied simulated datasets. These metrics can be integrated once the relevant transaction data and confirmed business definitions are available.
- Data Quality checks report properties of the supplied files. A check is marked pending verification when the files do not define a safe comparison rule.

## Verified Data Quality Profile

The seven processed CSVs currently contain **65,944 rows**, **11,953 missing cells**, and **0 exact duplicate rows**. Missing cells are concentrated in Task Activity (10,494), Users (953), Sessions (466), and Milestones (40). These are missing-cell counts, not a count of confirmed defects. The Data Quality page shows observed status or event patterns separately from fields that still need review.

The configured record-key fields are unique and non-null in the supplied files. User and session references match their parent datasets wherever the reference is present, and rows with a session reference use that session's recorded user. These checks describe the published simulated CSVs and do not establish production data quality.

The provided source workbook dictionaries identify two confirmed review findings in the supplied data: 466 Sessions rows have no `exit_feature`, although the field is marked Required, and 4 Users rows have negative `days_since_registration` values, although the field's validation is `>=0`. These values are surfaced for correction at source; the dashboard does not invent replacements. Referral detail and task failure-reason nulls align with their conditional definitions in the source dictionaries.

## Run Locally

```bash
git clone https://github.com/nawinprasath/VELOOP-DATA-ANALYTICS.git
cd VELOOP-DATA-ANALYTICS
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Keep the `data/processed/` directory at the repository root; the dashboard also supports a copy under `dashboard/data/processed/`. The notebook and CSV rebuild script expect the source workbooks at:

```text
data/raw/VELoop_Rewards_Data_01.xlsx
data/raw/VELOOP_Simulated_User_Behavior_1000.xlsx
```

The supplied source workbooks are kept locally in `data/raw/` and ignored by Git, so they are not added to public commits. If you have the files, add them to that folder. The notebook reports their expected locations when they are missing. To check source sheet schemas without writing files, run:

```bash
python scripts/build_processed_data.py
```

After reviewing the schema summary, rebuild the processed CSVs explicitly with:

```bash
python scripts/build_processed_data.py --write
```

The rebuild script validates all seven sheet schemas before writing. The committed processed CSVs remain available for running the dashboard without the source workbooks.

## Project Structure

```text
VELOOP-DATA-ANALYTICS/
├── dashboard/
│   └── app.py
├── data/
│   ├── raw/                   # Source workbooks (kept local, ignored by Git)
│   └── processed/
│       ├── daily_activity.csv
│       ├── feature_events.csv
│       ├── feature_usage.csv
│       ├── milestones.csv
│       ├── sessions.csv
│       ├── task_activity.csv
│       └── users.csv
├── notebooks/
│   └── VELOOP_Data_Pipeline.ipynb
├── scripts/
│   └── build_processed_data.py
├── outputs/
│   └── dashboard_screenshots/
├── requirements.txt
└── README.md
```

## Project Status

- Data cleaning and processed datasets: included.
- Interactive dashboard and data quality profiling: available in this repository.
- Production transaction analytics for wallet balances, withdrawals, referral conversions, and reward payouts: pending because the required transaction-level data and business definitions were not provided.
- GitHub source: [nawinprasath/VELOOP-DATA-ANALYTICS](https://github.com/nawinprasath/VELOOP-DATA-ANALYTICS).
- Dashboard: [veloop-rewards-analytics.streamlit.app](https://veloop-rewards-analytics.streamlit.app/).

## Author

Nawin Prasath
