import pandas as pd
import pytest

from agent.investigation_agent import investigate_anomalies
from diagnosis.root_cause_engine import diagnose_root_cause
from remediation.recommendation_engine import generate_recommendations


@pytest.mark.parametrize("description,domain", [
    ("Pipeline failed during ingestion", "Data Pipeline"),
    ("Schema mismatch in producer contract", "Schema and Data Contract"),
    ("SQL query failed: table not found", "SQL and Transformation"),
    ("API returned HTTP 503 service unavailable", "API and Dependencies"),
    ("Authentication failed with HTTP 401", "Authentication and Permissions"),
    ("GCP service degradation: resource exhausted", "Infrastructure and Cloud"),
    ("Data validation failed: duplicate records", "Data Quality"),
    ("Framework application error in worker", "Framework and Application Defects"),
])
def test_domain_recommendation_is_evidence_linked(description, domain):
    frame = pd.DataFrame([{
        "anomaly": True,
        "incident_description": description,
        "service": "test-service",
        "timestamp": "2026-12-29T12:00:00Z",
    }])
    investigations = investigate_anomalies(frame)
    assert domain in investigations[0]["incident_domains"]
    diagnoses = diagnose_root_cause(investigations)
    result = generate_recommendations(investigations, diagnoses)[0]
    assert result["recommendations"]
    recommendation = result["recommendations"][0]
    assert recommendation["supporting_evidence"]
    assert recommendation["risk"]
    assert recommendation["impact"]
    assert recommendation["validation"]
    assert recommendation["rollback"]
    assert recommendation["execution_allowed"] is False


def test_unknown_incident_does_not_receive_invented_recommendation():
    frame = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "An unfamiliar event occurred in a custom service.",
    }])
    investigations = investigate_anomalies(frame)
    diagnoses = diagnose_root_cause(investigations)
    result = generate_recommendations(investigations, diagnoses)[0]
    assert result["status"] == "Insufficient evidence"
    assert result["recommendations"] == []


def test_metric_recommendation_uses_original_evidence_id():
    investigations = [{
        "record": 4,
        "abnormal_metrics": ["cpu_usage"],
        "incident_domains": [],
        "evidence": [{"evidence_id": "E7", "metric": "cpu_usage", "finding": "CPU high"}],
    }]
    result = generate_recommendations(investigations, [{"record": 4, "confidence": "Limited"}])[0]
    assert result["recommendations"][0]["supporting_evidence"] == ["E7"]
    assert result["recommendations"][0]["execution_allowed"] is False
