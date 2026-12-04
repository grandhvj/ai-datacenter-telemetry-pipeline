"""Generate SYNTHETIC sample telemetry for generic AI-server-class racks (e.g. GB300-class)."""
import csv, random
from datetime import datetime, timedelta

RACKS = [f"GB300-R{i:02d}" for i in range(1, 9)] + [f"HPR-R{i:02d}" for i in range(1, 5)]

def generate(rows_per_rack=120, seed=42):
    rng = random.Random(seed)
    start = datetime(2026, 11, 1, 0, 0, 0)
    rows = []
    for rack in RACKS:
        base_temp = rng.uniform(58, 66)
        for i in range(rows_per_rack):
            ts = start + timedelta(minutes=15 * i)
            # Normal operation, with a few injected anomalies
            anomaly = rng.random() < 0.03
            temp = base_temp + rng.gauss(0, 2.5) + (18 if anomaly else 0)
            power = rng.gauss(42, 4) + (14 if anomaly else 0)  # kW per rack
            util = min(99, max(5, rng.gauss(78, 10) + (15 if anomaly else 0)))
            throughput = rng.gauss(185, 22) - (70 if anomaly else 0)  # Gbps
            rows.append({
                "timestamp": ts.isoformat(), "rack_id": rack,
                "gpu_temp_c": round(temp, 2), "power_kw": round(max(power, 1), 2),
                "gpu_util_pct": round(util, 2), "network_gbps": round(max(throughput, 1), 2),
            })
    rows.sort(key=lambda r: (r["timestamp"], r["rack_id"]))
    return rows

def write_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
