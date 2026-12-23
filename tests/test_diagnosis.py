
import pandas as pd

from agent.investigation_agent import investigate_anomalies
from diagnosis.root_cause_engine import diagnose_root_cause


def test_investigation_identifies_high_cpu():

    data = pd.DataFrame({
        "cpu_usage": [95],
        "memory_usage": [50],
        "disk_usage": [40],
        "response_time": [1200],
        "error_rate": [1],
        "anomaly": [True]
    })

    investigations = investigate_anomalies(data)

    assert len(investigations) == 1
    assert "cpu_usage" in investigations[0]["abnormal_metrics"]
    assert "response_time" in investigations[0]["abnormal_metrics"]


def test_diagnosis_generates_possible_causes():

    investigation = [{
        "record": 0,
        "abnormal_metrics": ["cpu_usage", "response_time"],
        "evidence": [
            {"metric": "cpu_usage", "observed_value": 95},
            {"metric": "response_time", "observed_value": 1200}
        ]
    }]

    diagnoses = diagnose_root_cause(investigation)

    assert len(diagnoses) == 1
    assert len(diagnoses[0]["possible_causes"]) > 0
    assert diagnoses[0]["confidence"] == "Moderate"


def test_diagnosis_is_not_confirmed():

    investigation = [{
        "record": 0,
        "abnormal_metrics": ["cpu_usage"],
        "evidence": [
            {"metric": "cpu_usage", "observed_value": 95}
        ]
    }]

    diagnoses = diagnose_root_cause(investigation)

    assert diagnoses[0]["confirmed"] == False
    assert diagnoses[0]["confidence"] == "Limited"

def test_investigation_generates_summary():

    data = pd.DataFrame({
        "cpu_usage": [95],
        "memory_usage": [50],
        "disk_usage": [40],
        "response_time": [100],
        "error_rate": [1],
        "anomaly": [True]
    })

    investigations = investigate_anomalies(data)

    assert "summary" in investigations[0]
    assert "cpu_usage" in investigations[0]["summary"]


def test_diagnosis_generates_explanation():

    investigation = [{
        "record": 0,
        "abnormal_metrics": ["cpu_usage"],
        "evidence": [
            {
                "metric": "cpu_usage",
                "observed_value": 95,
                "finding": "cpu_usage exceeded its threshold"
            }
        ]
    }]

    diagnoses = diagnose_root_cause(investigation)

    cause = diagnoses[0]["possible_causes"][0]

    assert "explanation" in cause
    assert len(cause["explanation"]) > 0
