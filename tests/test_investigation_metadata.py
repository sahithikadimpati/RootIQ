import pandas as pd

from agent.investigation_agent import investigate_anomalies


def test_missing_or_invalid_event_metadata_is_reported():
    frame = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "Pipeline failed during ingestion",
        "timestamp": "not-a-valid-time",
        "service": "",
        "dependency_context": "",
    }])
    result = investigate_anomalies(frame)[0]
    missing = " ".join(result["missing_information"]).lower()
    assert "timestamp" in missing
    assert "service" in missing
    assert "dependency" in missing


def test_valid_event_metadata_is_not_reported_missing():
    frame = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "Pipeline failed during ingestion",
        "timestamp": "2026-12-29T12:00:00Z",
        "service": "orders",
        "dependency_context": "source-api",
    }])
    result = investigate_anomalies(frame)[0]
    missing = " ".join(result["missing_information"]).lower()
    assert "timestamp" not in missing
    assert "service or component" not in missing
    assert "dependency context" not in missing
