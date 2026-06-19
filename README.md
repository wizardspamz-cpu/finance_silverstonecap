# Mutual Fund Research Lab

A local full-stack mutual fund screening website for Indian mutual funds, branded as Silverstone Capital Research. It includes:

- Risk-profile questionnaire and recommendation ranking.
- One-click AMFI NAV refresh into a local SQLite database and CSV export.
- RupeeVest-style configurable screener columns, filtering, sorting and comparison.
- Rolling return, SIP return, planner and portfolio tracker APIs.
- Provider-ready data model for factsheet metrics such as AUM, expense ratio, manager, holdings, sector weights, alpha, beta, Sharpe, Sortino, drawdown and tracking error.
- Customized mutual fund picker and theme-based mutual fund baskets.

## Run

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Local Data

Refresh stores data on this PC:

- SQLite: `data/silverstone_funds.db`
- Excel-ready CSV: `data/silverstone_screener_export.csv`
- JSON cache: `data/catalog.json`

## Official Data Update

Run:

```powershell
python scripts\update_official_data.py
```

This downloads official AMFI raw files, updates SQLite, exports CSV, and writes `data/official_update_report.json`. See `docs/official-data-pipeline.md`.

## Data Sources

The app currently pulls official NAV and scheme metadata from AMFI:

- `https://portal.amfiindia.com/spages/NAVAll.txt`

Historical NAV is requested on demand through `api.mfapi.in`, which mirrors AMFI NAV history. Rich factsheet/portfolio fields should be connected through licensed AMC/RTAs/factsheet feeds or explicit APIs, not by uncontrolled scraping of restricted websites.
