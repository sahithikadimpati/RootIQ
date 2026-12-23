
from reporting.report_generator import generate_report


def test_report_contains_required_fields():

    investigations = [
        {
            "record": 0,
            "evidence": [{"metric": "cpu_usage"}],
            "abnormal_metrics": ["cpu_usage"],
            "evidence_count": 1,
            "status": "Evidence found"
        }
    ]

    diagnoses = [
        {
            "record": 0,
            "diagnosis": "Possible contributing causes identified.",
            "possible_causes": [
                {
                    "cause": "Heavy processing",
                    "supporting_metric": "cpu_usage"
                }
            ],
            "evidence": [{"metric": "cpu_usage"}],
            "confidence": "Limited",
            "confirmed": False
        }
    ]

    report = generate_report(investigations, diagnoses)

    assert "generated_at" in report
    assert "total_anomalies" in report
    assert "investigations" in report
    assert "diagnoses" in report


def test_report_counts_anomalies():

    investigations = [
        {"record": 0},
        {"record": 1},
        {"record": 2}
    ]

    diagnoses = []

    report = generate_report(investigations, diagnoses)

    assert report["total_anomalies"] == 3


def test_report_preserves_diagnosis():

    investigations = []
    diagnoses = [
        {
            "record": 0,
            "confidence": "Moderate",
            "confirmed": False
        }
    ]

    report = generate_report(investigations, diagnoses)

    assert report["diagnoses"][0]["confidence"] == "Moderate"
    assert report["diagnoses"][0]["confirmed"] == False
