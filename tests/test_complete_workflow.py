
import pandas as pd

from detection.anomaly_detector import detect_live_anomalies
from detection.severity_classifier import classify_anomaly_severity
from agent.investigation_agent import investigate_anomalies
from diagnosis.root_cause_engine import diagnose_root_cause
from reporting.report_generator import generate_report
from reporting.csv_report_generator import generate_csv_report


def test_complete_anomaly_workflow():

    data = pd.DataFrame({
        "timestamp": [
            "2026-12-23 10:00:00",
            "2026-12-23 10:00:01"
        ],
        "cpu_usage": [40, 95],
        "memory_usage": [50, 55],
        "disk_usage": [40, 45],
        "response_time": [100, 100],
        "error_rate": [1, 1]
    })

    detected = detect_live_anomalies(data)

    classified = classify_anomaly_severity(detected)

    investigations = investigate_anomalies(classified)

    diagnoses = diagnose_root_cause(investigations)

    json_report = generate_report(
        investigations,
        diagnoses
    )

    csv_report = generate_csv_report(classified)

    assert classified["anomaly"].any()
    assert len(investigations) > 0
    assert len(diagnoses) > 0
    assert json_report["total_anomalies"] == len(investigations)
    assert "severity" in csv_report
    assert "High" in csv_report
