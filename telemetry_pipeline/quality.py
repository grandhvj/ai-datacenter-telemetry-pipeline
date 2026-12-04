"""Data quality checks for telemetry rows."""
def run_checks(rows):
    checks = {"total_rows": len(rows), "null_fields": 0, "out_of_range_temp": 0,
              "negative_power": 0, "duplicate_keys": 0}
    seen = set()
    for r in rows:
        if any(v in (None, "") for v in r.values()): checks["null_fields"] += 1
        if not (0 < float(r["gpu_temp_c"]) < 120): checks["out_of_range_temp"] += 1
        if float(r["power_kw"]) < 0: checks["negative_power"] += 1
        key = (r["timestamp"], r["rack_id"])
        if key in seen: checks["duplicate_keys"] += 1
        seen.add(key)
    checks["passed"] = checks["null_fields"] == 0 and checks["duplicate_keys"] == 0 and checks["negative_power"] == 0
    return checks
