
from data.system_monitor import (
    collect_system_metrics,
    collect_monitoring_history
)


def test_collect_system_metrics():

    metrics = collect_system_metrics()

    assert "cpu_usage" in metrics
    assert "memory_usage" in metrics
    assert "disk_usage" in metrics
    assert 0 <= metrics["cpu_usage"] <= 100
    assert 0 <= metrics["memory_usage"] <= 100
    assert 0 <= metrics["disk_usage"] <= 100


def test_collect_monitoring_history():

    history = collect_monitoring_history(
        samples=2,
        interval=0
    )

    assert len(history) == 2

    for metrics in history:
        assert "timestamp" in metrics
        assert "cpu_usage" in metrics
        assert "memory_usage" in metrics
        assert "disk_usage" in metrics


def test_monitoring_history_rejects_zero_samples():

    try:
        collect_monitoring_history(samples=0)
        assert False, "Expected ValueError"

    except ValueError:
        assert True
