# Real-Time AI Data Center Telemetry Pipeline & Anomaly Detection

A personal data engineering portfolio project by **Varun Raj Grandhi** that ingests
**synthetic** server telemetry for generic AI-server-class racks (e.g. NVIDIA GB300-class systems,
mentioned only as a public example of an AI server class), runs it through an ETL pipeline with
data quality checks, detects anomalies, and exports warehouse tables and Power BI-ready datasets.

## Architecture
```
Telemetry generator (synthetic, generic AI-server racks)
    -> Extract (CSV rows: GPU temp, power, utilisation, network throughput)
    -> Data quality checks (nulls, ranges, duplicates)
    -> Transform (hourly aggregation per rack)
    -> Load (SQLite warehouse, schema.sql — Snowflake-ready design)
    -> Anomaly detection (IsolationForest if scikit-learn is installed, z-score fallback)
    -> Exports (Power BI-ready CSVs + metrics.json)
Airflow DAG (dags/telemetry_dag.py) schedules the same pipeline hourly in production.
```

## Tech stack
Python - SQL - SQLite (local warehouse) - Snowflake-ready schema - Apache Airflow - scikit-learn (optional) - Power BI

## How to run
```bash
python run_pipeline.py        # generates data, runs ETL + quality + anomaly detection, writes output/
python tests/test_pipeline.py # smoke tests
```
No dependencies are required for the core run — it uses only the Python standard library,
with an automatic fallback if scikit-learn is not installed.

## Sample output
```json
{
  "rows_loaded": 1440,
  "racks": 12,
  "quality": {"total_rows": 1440, "null_fields": 0, "duplicate_keys": 0, "passed": true},
  "anomalies_detected": 43,
  "anomaly_method": "isolation_forest (or zscore fallback)"
}
```
(Exact counts vary with the detection method available.)

## Outputs
- `output/powerbi_rack_hourly.csv` — hourly rack metrics, ready to load into Power BI
- `output/anomalies.csv` — flagged anomalous readings
- `output/metrics.json` — run summary and data quality results
- `data/telemetry_warehouse.db` — SQLite warehouse built from `schema.sql`

## Why this project
AI data centers live or die on telemetry: temperature, power, utilisation and network throughput
can signal failures before they take workloads down. This project demonstrates standard data
engineering work — pipelines, warehouse modelling, data quality, and ML-based anomaly detection —
on fully synthetic telemetry for generic high-density AI compute racks.

> **Disclaimer:** This is a personal portfolio project. All data is **synthetic / sample data**
> generated for demonstration only, and all content reflects generic, publicly-known industry
> best practice. It is **not affiliated with, endorsed by, or using data, procedures, or
> information from any employer**.

## License
MIT
