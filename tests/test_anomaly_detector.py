
import pandas as pd
import pytest

from detection.anomaly_detector import (
    detect_live_anomalies,
    detect_anomalies
)


def test_detects_sudden_cpu_increase():

    data = pd.DataFrame({
        "cpu_usage": [20, 60],
        "memory_usage": [50, 50],
        "disk_usage": [40, 40]
    })

    results = detect_live_anomalies(data)

    assert results.iloc[0]["anomaly"] == False
    assert results.iloc[1]["anomaly"] == True
    assert "Sudden increase in cpu_usage" in results.iloc[1]["findings"]


def test_detects_normal_system_usage():

    data = pd.DataFrame({
        "cpu_usage": [20, 25, 30],
        "memory_usage": [40, 42, 45],
        "disk_usage": [30, 32, 35]
    })

    results = detect_live_anomalies(data)

    assert results["anomaly"].sum() == 0


def test_detects_high_cpu_usage():

    data = pd.DataFrame({
        "cpu_usage": [50, 90],
        "memory_usage": [50, 50],
        "disk_usage": [40, 40]
    })

    results = detect_live_anomalies(data)

    assert results.iloc[1]["anomaly"] == True
    assert "cpu_usage exceeded 85%" in results.iloc[1]["findings"]


def test_rejects_missing_live_metric():

    data = pd.DataFrame({
        "cpu_usage": [50],
        "memory_usage": [40]
    })

    with pytest.raises(ValueError):
        detect_live_anomalies(data)


def test_rejects_empty_live_data():

    data = pd.DataFrame(
        columns=["cpu_usage", "memory_usage", "disk_usage"]
    )

    with pytest.raises(ValueError):
        detect_live_anomalies(data)


def test_rejects_invalid_live_metric():

    data = pd.DataFrame({
        "cpu_usage": ["invalid"],
        "memory_usage": [40],
        "disk_usage": [30]
    })

    with pytest.raises(ValueError):
        detect_live_anomalies(data)


def test_rejects_missing_demo_metric():

    data = pd.DataFrame({
        "cpu_usage": [50],
        "memory_usage": [40]
    })

    with pytest.raises(ValueError):
        detect_anomalies(data)
