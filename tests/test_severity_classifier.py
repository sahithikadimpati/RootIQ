import pandas as pd

from detection.severity_classifier import classify_anomaly_severity


def test_normal_record():

    data = pd.DataFrame({
        "cpu_usage": [40],
        "memory_usage": [50],
        "disk_usage": [40],
        "response_time": [100],
        "error_rate": [1],
        "anomaly": [False]
    })

    result = classify_anomaly_severity(data)

    assert result.iloc[0]["severity"] == "Normal"


def test_low_severity():

    data = pd.DataFrame({
        "cpu_usage": [50],
        "memory_usage": [50],
        "disk_usage": [40],
        "response_time": [100],
        "error_rate": [1],
        "anomaly": [True]
    })

    result = classify_anomaly_severity(data)

    assert result.iloc[0]["severity"] == "Low"


def test_medium_severity():

    data = pd.DataFrame({
        "cpu_usage": [90],
        "memory_usage": [50],
        "disk_usage": [40],
        "response_time": [100],
        "error_rate": [1],
        "anomaly": [True]
    })

    result = classify_anomaly_severity(data)

    assert result.iloc[0]["severity"] == "Medium"


def test_high_severity():

    data = pd.DataFrame({
        "cpu_usage": [96],
        "memory_usage": [50],
        "disk_usage": [40],
        "response_time": [100],
        "error_rate": [1],
        "anomaly": [True]
    })

    result = classify_anomaly_severity(data)

    assert result.iloc[0]["severity"] == "High"