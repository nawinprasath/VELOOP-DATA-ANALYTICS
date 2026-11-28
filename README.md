# VELOOP Rewards Analytics Dashboard

An interactive Streamlit dashboard and data analytics pipeline for exploring user engagement, sessions, task performance, feature usage, simulated reward activity, and data quality.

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

## Data Scope and Limitations

The dashboard uses seven processed CSV files in `data/processed/`. The public repository does not include the original Excel workbooks.

- Reward-related event flags and daily reward claim markers support activity counts only. They do not provide reward amounts, wallet credits, or payout transactions.
- Daily activity contains simulated `referral_activity` and `wallet_activity` Yes/No flags. These show activity signals only; they do not establish referral conversion, wallet balances, or transaction amounts.
- No withdrawal dataset or withdrawal field is present.
- Referral conversion, wallet balance, reward value, and withdrawal analytics need transaction-level data and confirmed business definitions. They are shown as unavailable; no business figures are inferred.
- Data Quality checks report properties of the supplied files. A check is marked pending verification when the files do not define a safe comparison rule.

## Run Locally

```bash
git clone https://github.com/nawinprasath/VELOOP-DATA-ANALYTICS.git
cd VELOOP-DATA-ANALYTICS
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Keep the `data/processed/` directory alongside `dashboard/app.py` as shown below. To rerun the raw-data pipeline, provide the approved source workbooks in the locations expected by the notebook; those workbooks are not published in this repository.

## Project Structure

```text
VELOOP-DATA-ANALYTICS/
├── dashboard/
│   └── app.py
├── data/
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
├── outputs/
│   └── dashboard_screenshots/
├── requirements.txt
└── README.md
```

## Project Status

- Data cleaning and processed datasets: included.
- Interactive dashboard and data quality profiling: available in this repository.
- Product analytics backed by actual rewards, wallet, withdrawal, or referral transactions: pending source data and business definitions.
- GitHub source: [nawinprasath/VELOOP-DATA-ANALYTICS](https://github.com/nawinprasath/VELOOP-DATA-ANALYTICS).
- Dashboard: [veloop-rewards-analytics.streamlit.app](https://veloop-rewards-analytics.streamlit.app/).

## Author

Nawin Prasath
