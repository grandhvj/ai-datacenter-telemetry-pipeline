# Real-Time AI Data Center Telemetry Pipeline & Anomaly Detection

![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-blue)

A personal data engineering portfolio project by **Varun Raj Grandhi** that ingests
**synthetic** server telemetry for generic AI-server-class racks (e.g. NVIDIA GB300-class systems,
mentioned only as a public example of an AI server class), runs it through an ETL pipeline with
data quality checks, detects anomalies, and exports warehouse tables and Power BI-ready datasets.

## Architecture

```mermaid
flowchart TD
    A[Telemetry generator<br/>synthetic, generic AI-server racks] --> B[Extract<br/>CSV: GPU temp, power, utilisation, network throughput]
    B --> C{Data quality checks<br/>nulls · ranges · duplicates}
    C -->|passed| D[Transform<br/>hourly aggregation per rack]
    C -->|failed| X[Quality report in metrics.json]
    D --> E[Load<br/>SQLite warehouse · schema.sql<br/>Snowflake-ready design]
    E --> F[Anomaly detection<br/>Isolation Forest, z-score fallback]
    F --> G[Exports<br/>Power BI CSV · anomalies.csv · metrics.json]
    H[Airflow DAG<br/>dags/telemetry_dag.py] -. schedules hourly .-> B
```

See [docs/architecture.md](docs/architecture.md) for design decisions, data flow, and trade-offs.

## Tech stack
Python · SQL · SQLite (local warehouse) · Snowflake-ready schema · Apache Airflow · scikit-learn (optional) · Power BI

## Project structure

```
ai-datacenter-telemetry-pipeline/
├── .github/workflows/ci.yml     # CI: tests + full pipeline run (Python 3.11/3.12)
├── dags/
│   └── telemetry_dag.py         # Airflow DAG — hourly schedule in production
├── docs/
│   └── architecture.md          # Design decisions, data flow, trade-offs
├── examples/
│   ├── sample_metrics.json      # Real metrics.json from a sample run
│   └── sample_anomalies.csv     # First rows of a real anomalies export
├── telemetry_pipeline/
│   ├── __init__.py
│   ├── generate_data.py         # Synthetic telemetry generator
│   ├── etl.py                   # Extract / transform / load
│   ├── quality.py               # Data quality checks
│   └── anomaly.py               # Isolation Forest / z-score anomaly detection
├── tests/
│   └── test_pipeline.py         # Smoke tests
├── run_pipeline.py              # Entry point: full run + exports
├── schema.sql                   # Warehouse schema (Snowflake-ready design)
├── requirements.txt
├── CHANGELOG.md
└── README.md
```

## How to run
```bash
python run_pipeline.py        # generates data, runs ETL + quality + anomaly detection, writes output/
python tests/test_pipeline.py # smoke tests
```
No dependencies are required for the core run — it uses only the Python standard library,
with an automatic fallback if scikit-learn is not installed.

## Sample output

Real output from running `python run_pipeline.py` (z-score path, scikit-learn not installed):

```json
{
  "rows_loaded": 1440,
  "racks": 12,
  "quality": {
    "total_rows": 1440,
    "null_fields": 0,
    "out_of_range_temp": 0,
    "negative_power": 0,
    "duplicate_keys": 0,
    "passed": true
  },
  "anomalies_detected": 38,
  "anomaly_method": "zscore",
  "agg_hourly_rows": 360
}
Exports written to .../ai-datacenter-telemetry-pipeline/output
```

Full sample artifacts are committed under [`examples/`](examples/):
[`sample_metrics.json`](examples/sample_metrics.json) and
[`sample_anomalies.csv`](examples/sample_anomalies.csv) (first 15 flagged readings).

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

## Roadmap / Future improvements
- Stream ingestion (Kafka/Kinesis) instead of batch CSV generation
- Load directly into Snowflake with dbt models and tests on top of the current schema
- Seasonal/time-series-aware anomaly detection (the current detectors are point-based)
- Alerting on quality-gate failures (Slack/email) instead of only reporting them in `metrics.json`
- A small dashboard (Streamlit or Power BI service) over the hourly aggregate table

## Contributing
Contributions, issues, and suggestions are welcome — feel free to open an issue or a pull request.

> **Disclaimer:** This is a personal portfolio project. All data is **synthetic / sample data**
> generated for demonstration only, and all content reflects generic, publicly-known industry
> best practice. It is **not affiliated with, endorsed by, or using data, procedures, or
> information from any employer**.

## License
MIT — see [LICENSE](LICENSE).
