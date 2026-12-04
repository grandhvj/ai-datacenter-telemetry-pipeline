"""Anomaly detection: z-score per rack (stdlib), with optional sklearn IsolationForest."""
import statistics

def detect_anomalies(rows, z_thresh=3.0):
    try:
        return _detect_sklearn(rows)
    except Exception:
        return _detect_zscore(rows, z_thresh)

def _detect_zscore(rows, z_thresh=3.0):
    by_rack = {}
    for r in rows: by_rack.setdefault(r["rack_id"], []).append(r)
    flagged = []
    for rack, rs in by_rack.items():
        temps = [float(r["gpu_temp_c"]) for r in rs]
        if len(temps) < 5: continue
        mu, sd = statistics.mean(temps), statistics.pstdev(temps) or 1.0
        for r in rs:
            z = abs(float(r["gpu_temp_c"]) - mu) / sd
            if z >= z_thresh:
                flagged.append({**r, "anomaly_score": round(z, 2), "method": "zscore"})
    return flagged

def _detect_sklearn(rows):
    from sklearn.ensemble import IsolationForest
    import numpy as np
    feats = [[float(r["gpu_temp_c"]), float(r["power_kw"]), float(r["gpu_util_pct"]), float(r["network_gbps"])] for r in rows]
    model = IsolationForest(contamination=0.03, random_state=42)
    preds = model.fit_predict(np.array(feats))
    return [{**r, "anomaly_score": 1.0, "method": "isolation_forest"} for r, p in zip(rows, preds) if p == -1]
