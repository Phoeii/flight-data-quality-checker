# Flight Data Quality Checker

A modular Python data engineering pipeline that performs automated data quality checks on real-world airline flight data, quarantines invalid records with detailed error reasons, and loads clean data into an SQLite database.

## Features
- **Required Field Validation:** Detects missing/NULL values in `yr`, `mo`, and `carrier` fields.
- **Temporal & Logic Checks:** Flags invalid years (outside `2000-2030`) and months (outside `1-12`).
- **Duplicate Detection:** Prevents duplicate entries for the same `(yr, mo, carrier)` composite key.
- **Business Rule Validation:** Quarantines negative flight, cancellation, diversion, delay, or distance values, as well as records where cancellations/diversions exceed total flights.
- **Quarantine & Reporting:** Exports clean records to `clean_flights.csv` and SQLite (`flights_quality.db`), isolates faulty rows with failure reasons in `quarantine_flights.csv`, and generates summary metrics in `quality_report.json`.

## Project Structure
```text
flight-data-quality/
├── data/
│   ├── raw/          # Raw CSV dataset (flights.csv)
│   └── output/       # Clean/quarantine CSVs, JSON report, and SQLite DB
├── src/
│   ├── validator.py  # Data quality rule engine
│   └── database.py   # SQLite schema and loading operations
├── main.py           # Pipeline orchestration script
├── .gitignore
└── README.md
```

## How to Run
```bash
py main.py
```

## Data Source & Test Scenario
This project uses monthly carrier summary data (`agg_monthly_carrier.csv` → `flights.csv`) from the **US Flight On-Time Performance (2010–2026)** dataset on Kaggle.

**Note (Fault Injection / Testing):** Because the original dataset is pre-cleaned, it returned a 100% pass rate on the initial run. To verify the validation and quarantine pipeline, **3 intentionally corrupted records** were appended to `data/raw/flights.csv`:
- Invalid year (`2049`)
- Invalid month (`-55`)
- Duplicate record (`2020-08 G4`)

The pipeline successfully detects and isolates all 3 records into `data/output/quarantine_flights.csv`.