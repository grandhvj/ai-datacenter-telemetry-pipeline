import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from telemetry_pipeline.generate_data import generate
from telemetry_pipeline.quality import run_checks
from telemetry_pipeline.anomaly import detect_anomalies

def test_generate_and_quality():
    rows = generate(rows_per_rack=20)
    assert len(rows) > 100
    q = run_checks(rows); assert q["passed"], q

def test_anomaly_detection_runs():
    rows = generate(rows_per_rack=60)
    flagged = detect_anomalies(rows)
    assert isinstance(flagged, list) and len(flagged) >= 1

if __name__ == "__main__":
    test_generate_and_quality(); test_anomaly_detection_runs(); print("ALL TESTS PASSED")
