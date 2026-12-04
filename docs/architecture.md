# Architecture

This document explains how the telemetry pipeline is designed, how data flows
through it, and the trade-offs behind the main decisions.

## Design goals

1. **Runnable anywhere.** The core pipeline uses only the Python standard
   library, so a reviewer can clone the repo and run it with no dependency
   installation. Optional components (scikit-learn, Airflow) layer on top
   without being hard requirements.
2. **Data quality is a gate, not an afterthought.** Every load is checked for
   nulls, duplicate keys, out-of-range temperatures, and negative power before
   anything downstream consumes it.
3. **Warehouse-first modelling.** Data lands in a small, explicit relational
   schema (`schema.sql`) rather than loose CSVs, so the same design ports to a
   cloud warehouse (the DDL is written to be Snowflake-compatible in shape).

## Data flow

```
generate_data.py        Synthetic readings: timestamp, rack_id, GPU temp,
        |               power (kW), GPU utilisation, network throughput.
        v
etl.py                  Extract -> validate -> load into SQLite using
        |               schema.sql; builds the hourly aggregate table.
        v
quality.py              Null / duplicate / range checks; returns a quality
        |               report dict that is embedded in metrics.json.
        v
anomaly.py              Scores every reading. Uses Isolation Forest when
        |               scikit-learn is installed, otherwise a z-score
        |               detector over the same feature set.
        v
run_pipeline.py         Orchestrates the run and writes the exports:
                        output/powerbi_rack_hourly.csv,
                        output/anomalies.csv, output/metrics.json.
```

`dags/telemetry_dag.py` wraps the same entry point as an hourly Airflow DAG
for a production-style schedule; locally, `run_pipeline.py` is the scheduler.

## Key decisions and trade-offs

- **SQLite locally, Snowflake-shaped schema.** SQLite keeps the demo
  zero-infrastructure. The trade-off is concurrency and scale — acceptable for
  a portfolio-scale dataset (1,440 rows per run), and the schema avoids
  SQLite-only types so the load step can be repointed at a real warehouse.
- **Dual anomaly detectors.** Isolation Forest is the better detector for
  multi-dimensional outliers, but it adds a heavy dependency. The z-score
  fallback keeps the pipeline runnable everywhere at the cost of only catching
  univariate extremes. Both paths emit the same output shape
  (`anomaly_score`, `method`) so downstream consumers don't care which ran.
- **Hourly aggregation as the serving layer.** Raw readings are kept in the
  warehouse, but dashboards read the hourly aggregate (360 rows per run).
  That mirrors the raw/mart/serving split used in production warehouses and
  keeps BI queries cheap.
- **Synthetic data with injected anomalies.** The generator plants readings
  outside normal operating ranges so the detector has real positives to find.
  The trade-off is realism of the *distribution* — production telemetry is
  noisier and strongly seasonal, which is noted in the roadmap.

## Failure handling

- Quality failures are reported in `metrics.json` (`quality.passed`) rather
  than silently dropped; a failing check is visible in the run summary.
- If scikit-learn is missing, anomaly detection degrades gracefully to the
  z-score path instead of failing the run.
