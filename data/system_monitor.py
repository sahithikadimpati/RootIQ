
import time
import psutil


def collect_system_metrics():
    """Collect a read-only snapshot of system metrics."""

    try:
        cpu_usage = psutil.cpu_percent(interval=1)
        memory_usage = psutil.virtual_memory().percent
        disk_usage = psutil.disk_usage("/").percent

        return {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "cpu_usage": cpu_usage,
            "memory_usage": memory_usage,
            "disk_usage": disk_usage,
            "response_time": 0.0,
            "error_rate": 0.0
        }

    except (psutil.Error, OSError) as error:
        raise RuntimeError(
            f"Unable to collect system metrics: {error}"
        ) from error


def collect_monitoring_history(samples=5, interval=1):
    """Collect multiple system snapshots safely."""

    if not isinstance(samples, int) or isinstance(samples, bool) or samples < 1:
        raise ValueError("Samples must be a positive integer.")

    if not isinstance(interval, (int, float)) or isinstance(interval, bool) or interval < 0:
        raise ValueError("Interval must be a non-negative number.")

    history = []

    for index in range(samples):

        metrics = collect_system_metrics()
        history.append(metrics)

        if index < samples - 1 and interval > 0:
            time.sleep(interval)

    return history
