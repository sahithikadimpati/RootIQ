
import io
import pandas as pd
import pytest

from reporting.csv_report_generator import generate_csv_report


def test_csv_report_contains_required_columns():

    data = pd.DataFrame({
        "cpu_usage": [95, 40],
        "memory_usage": [50, 60],
        "disk_usage": [40, 50],
        "anomaly": [True, False],
        "severity": ["High", "Normal"],
        "severity_reason": ["High CPU usage", "No anomaly detected"]
    })

    csv_report = generate_csv_report(data)
    result = pd.read_csv(io.StringIO(csv_report))

    assert "cpu_usage" in result.columns
    assert "memory_usage" in result.columns
    assert "disk_usage" in result.columns
    assert "status" in result.columns
    assert "severity" in result.columns


def test_csv_report_contains_correct_status():

    data = pd.DataFrame({
        "cpu_usage": [95, 40],
        "memory_usage": [50, 60],
        "disk_usage": [40, 50],
        "anomaly": [True, False],
        "severity": ["High", "Normal"]
    })

    csv_report = generate_csv_report(data)
    result = pd.read_csv(io.StringIO(csv_report))

    assert result.loc[0, "status"] == "Anomaly"
    assert result.loc[1, "status"] == "Normal"


def test_csv_report_rejects_empty_data():

    data = pd.DataFrame()

    with pytest.raises(ValueError):
        generate_csv_report(data)


def test_csv_report_rejects_invalid_input():

    with pytest.raises(TypeError):
        generate_csv_report("invalid data")

def test_csv_contains_severity_and_findings():

    data = pd.DataFrame({
        "cpu_usage": [95],
        "memory_usage": [50],
        "disk_usage": [40],
        "anomaly": [True],
        "severity": ["High"],
        "findings": ["CPU usage exceeded 85%"]
    })

    csv_output = generate_csv_report(data)

    assert "High" in csv_output
    assert "CPU usage exceeded 85%" in csv_output
    assert "Anomaly" in csv_output
