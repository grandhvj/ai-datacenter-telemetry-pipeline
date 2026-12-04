-- Warehouse-style schema (SQLite locally; Snowflake-compatible types/logic)
CREATE TABLE IF NOT EXISTS dim_rack (
    rack_id TEXT PRIMARY KEY, rack_type TEXT, site TEXT DEFAULT 'Sample Site'
);
CREATE TABLE IF NOT EXISTS fact_telemetry (
    timestamp TEXT, rack_id TEXT REFERENCES dim_rack(rack_id),
    gpu_temp_c REAL, power_kw REAL, gpu_util_pct REAL, network_gbps REAL,
    is_anomaly INTEGER DEFAULT 0, PRIMARY KEY (timestamp, rack_id)
);
CREATE TABLE IF NOT EXISTS agg_rack_hourly (
    rack_id TEXT, hour TEXT, avg_temp_c REAL, max_temp_c REAL,
    avg_power_kw REAL, avg_util_pct REAL, avg_network_gbps REAL, anomaly_count INTEGER,
    PRIMARY KEY (rack_id, hour)
);
