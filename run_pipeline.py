"""Run the full telemetry pipeline and export Power BI-ready CSVs."""
import csv, json, pathlib
from telemetry_pipeline.etl import run

ROOT = pathlib.Path(__file__).parent

def main():
    metrics, anomalies, agg_rows = run(ROOT/"data"/"telemetry_warehouse.db", ROOT/"schema.sql")
    out = ROOT/"output"; out.mkdir(exist_ok=True)
    with open(out/"powerbi_rack_hourly.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["rack_id","hour","avg_temp_c","max_temp_c","avg_power_kw","avg_util_pct","avg_network_gbps","anomaly_count"]); w.writerows(agg_rows)
    with open(out/"anomalies.csv", "w", newline="") as f:
        if anomalies:
            w = csv.DictWriter(f, fieldnames=list(anomalies[0].keys())); w.writeheader(); w.writerows(anomalies)
    (out/"metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))
    print(f"Exports written to {out}")

if __name__ == "__main__": main()
