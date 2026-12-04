"""ETL: extract generated telemetry, transform/aggregate, load into SQLite warehouse."""
import sqlite3, json
from collections import defaultdict
from .generate_data import generate
from .quality import run_checks
from .anomaly import detect_anomalies

def run(db_path, schema_path):
    rows = generate()
    quality = run_checks(rows)
    anomalies = detect_anomalies(rows)
    anomaly_keys = {(a["timestamp"], a["rack_id"]) for a in anomalies}
    conn = sqlite3.connect(db_path); cur = conn.cursor()
    cur.executescript(open(schema_path).read())
    racks = sorted({r["rack_id"] for r in rows})
    cur.executemany("INSERT OR REPLACE INTO dim_rack VALUES (?,?,?)",
                    [(r, "GB300" if r.startswith("GB300") else "HPR", "Sample Site") for r in racks])
    cur.executemany("INSERT OR REPLACE INTO fact_telemetry VALUES (?,?,?,?,?,?,?)",
                    [(r["timestamp"], r["rack_id"], r["gpu_temp_c"], r["power_kw"], r["gpu_util_pct"],
                      r["network_gbps"], 1 if (r["timestamp"], r["rack_id"]) in anomaly_keys else 0) for r in rows])
    agg = defaultdict(list)
    for r in rows: agg[(r["rack_id"], r["timestamp"][:13])].append(r)
    agg_rows = []
    for (rack, hour), rs in sorted(agg.items()):
        agg_rows.append((rack, hour, round(sum(float(x["gpu_temp_c"]) for x in rs)/len(rs), 2),
                         max(float(x["gpu_temp_c"]) for x in rs),
                         round(sum(float(x["power_kw"]) for x in rs)/len(rs), 2),
                         round(sum(float(x["gpu_util_pct"]) for x in rs)/len(rs), 2),
                         round(sum(float(x["network_gbps"]) for x in rs)/len(rs), 2),
                         sum(1 for x in rs if (x["timestamp"], x["rack_id"]) in anomaly_keys)))
    cur.executemany("INSERT OR REPLACE INTO agg_rack_hourly VALUES (?,?,?,?,?,?,?,?)", agg_rows)
    conn.commit(); conn.close()
    metrics = {"rows_loaded": len(rows), "racks": len(racks), "quality": quality,
               "anomalies_detected": len(anomalies), "anomaly_method": anomalies[0]["method"] if anomalies else "none",
               "agg_hourly_rows": len(agg_rows)}
    return metrics, anomalies, agg_rows
