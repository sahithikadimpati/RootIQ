import pandas as pd

from agent.investigation_agent import investigate_anomalies
from diagnosis.root_cause_engine import diagnose_root_cause
from approval.approval_package import generate_approval_package


def test_pipeline_failure_detection():

    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "Pipeline failed during data ingestion"
    }])

    investigations = investigate_anomalies(data)

    assert investigations
    assert "Data Pipeline" in investigations[0]["incident_domains"]


def test_schema_failure_detection():

    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "Schema mismatch detected"
    }])

    investigations = investigate_anomalies(data)

    assert "Schema and Data Contract" in investigations[0]["incident_domains"]


def test_sql_failure_detection():

    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "SQL query failed"
    }])

    investigations = investigate_anomalies(data)

    assert "SQL and Transformation" in investigations[0]["incident_domains"]


def test_api_failure_detection():

    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "API returned HTTP 503"
    }])

    investigations = investigate_anomalies(data)

    assert "API and Dependencies" in investigations[0]["incident_domains"]


def test_authentication_failure_detection():

    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "Authentication failed with HTTP 401"
    }])

    investigations = investigate_anomalies(data)

    assert "Authentication and Permissions" in investigations[0]["incident_domains"]


def test_diagnosis_contains_evidence_references():

    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "Pipeline failed"
    }])

    investigations = investigate_anomalies(data)
    diagnoses = diagnose_root_cause(investigations)

    assert diagnoses
    assert diagnoses[0]["possible_causes"]
    assert diagnoses[0]["evidence_references"]
    assert diagnoses[0]["confirmed"] is False


def test_normal_records_are_not_investigated():

    data = pd.DataFrame([{
        "anomaly": False,
        "incident_description": "Pipeline failed"
    }])

    assert investigate_anomalies(data) == []


def test_api_incident_reports_unverified_operational_evidence_gaps():
    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": "API returned HTTP 429 too many requests",
        "service": "customer-ingestion",
        "timestamp": "2026-12-29T12:00:00Z",
        "dependency_context": "external-api",
    }])
    investigation = investigate_anomalies(data)[0]
    missing = " ".join(investigation["missing_information"]).lower()
    assert "request ids" in missing
    assert "retry-after" in missing
    assert "provider status" in missing



def test_schema_validation_error_and_field_type_change_are_detected():
    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": (
            "Incoming customer_id field changed from integer to string; "
            "downstream schema validation error."
        )
    }])
    investigations = investigate_anomalies(data)
    assert "Schema and Data Contract" in investigations[0]["incident_domains"]
    missing = " ".join(investigations[0]["missing_information"]).lower()
    assert "producer and consumer schema versions" in missing



def test_multiple_text_domains_do_not_inflate_root_cause_confidence():
    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": (
            "Pipeline failed and external API returned HTTP 503."
        )
    }])
    investigations = investigate_anomalies(data)
    diagnoses = diagnose_root_cause(investigations)
    assert len(investigations[0]["incident_domains"]) >= 2
    assert diagnoses[0]["confidence"] == "Limited"
    assert diagnoses[0]["confirmed"] is False



def test_resource_exhaustion_incident_is_classified_as_infrastructure():
    data = pd.DataFrame([{
        "anomaly": True,
        "incident_description": (
            "The production data processing service is experiencing "
            "resource exhaustion. Processing jobs are failing and "
            "downstream reports are delayed."
        ),
    }])
    investigation = investigate_anomalies(data)[0]
    assert "Infrastructure and Cloud" in investigation["incident_domains"]
    evidence = [
        item for item in investigation["evidence"]
        if item.get("incident_domain") == "Infrastructure and Cloud"
    ]
    assert evidence
    assert "resource exhaustion" in " ".join(
        evidence[0]["matched_patterns"]
    )



def test_approval_package_uses_one_based_incident_id():
    investigations = [{
        "record": 0,
        "summary": "A test incident",
        "evidence": [],
        "severity": "Unclassified",
    }]
    packages = generate_approval_package(
        investigations,
        [],
        [],
        [],
    )
    assert packages[0]["incident_id"] == "ROOTIQ-1"
