# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-03

Initial release.

### Added
- Synthetic telemetry generator for generic AI-server-class racks
  (timestamp, rack, GPU temperature, power, utilisation, network throughput).
- ETL pipeline (`telemetry_pipeline/etl.py`) that extracts, validates, and
  loads readings into a SQLite warehouse built from `schema.sql`
  (Snowflake-ready schema design).
- Data quality checks (`telemetry_pipeline/quality.py`): null fields,
  duplicate keys, out-of-range temperatures, and negative power, reported in
  the run metrics.
- Anomaly detection (`telemetry_pipeline/anomaly.py`): Isolation Forest when
  scikit-learn is installed, with an automatic z-score fallback.
- Hourly per-rack aggregation exported as a Power BI-ready CSV, plus
  `anomalies.csv` and a `metrics.json` run summary.
- Airflow DAG (`dags/telemetry_dag.py`) scheduling the pipeline hourly.
- Smoke tests (`tests/test_pipeline.py`), sample outputs under `examples/`,
  architecture notes under `docs/`, and a GitHub Actions CI workflow.
