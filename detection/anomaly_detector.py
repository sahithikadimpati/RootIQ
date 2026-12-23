
import pandas as pd
from sklearn.ensemble import IsolationForest


REQUIRED_COLUMNS = [
    "cpu_usage",
    "memory_usage",
    "disk_usage",
    "response_time",
    "error_rate"
]


LIVE_REQUIRED_COLUMNS = [
    "cpu_usage",
    "memory_usage",
    "disk_usage"
]


def validate_metrics(data, required_columns):
    """Validate monitoring data before anomaly detection."""

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    missing = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    if data.empty:
        raise ValueError("Input data cannot be empty.")

    metrics = data[required_columns].copy()

    for column in required_columns:
        metrics[column] = pd.to_numeric(
            metrics[column],
            errors="coerce"
        )

    if metrics.isnull().any().any():
        raise ValueError(
            "Input data contains missing or non-numeric values."
        )

    if not metrics.map(
        lambda value: pd.notna(value) and abs(value) != float("inf")
    ).all().all():
        raise ValueError("Input data contains invalid numeric values.")

    return metrics


def detect_anomalies(data):
    """Detect unusual system metrics using Isolation Forest."""

    metrics = validate_metrics(data, REQUIRED_COLUMNS)

    model = IsolationForest(
        n_estimators=100,
        contamination=0.10,
        random_state=42
    )

    predictions = model.fit_predict(metrics)

    result = data.copy()
    result["anomaly"] = predictions == -1

    return result


def detect_live_anomalies(data):
    """Detect threshold-based and sudden-change anomalies."""

    metrics = validate_metrics(data, LIVE_REQUIRED_COLUMNS)

    thresholds = {
        "cpu_usage": 85,
        "memory_usage": 85,
        "disk_usage": 90
    }

    change_thresholds = {
        "cpu_usage": 30,
        "memory_usage": 20,
        "disk_usage": 15
    }

    result = data.copy()

    for column in LIVE_REQUIRED_COLUMNS:
        result[column] = metrics[column]

    result["anomaly"] = False
    result["findings"] = ""

    for index in range(len(result)):

        row = result.iloc[index]
        findings = []

        for metric, threshold in thresholds.items():

            if row[metric] > threshold:
                findings.append(
                    f"{metric} exceeded {threshold}%"
                )

        if index > 0:

            previous_row = result.iloc[index - 1]

            for metric, threshold in change_thresholds.items():

                change = row[metric] - previous_row[metric]

                if change >= threshold:
                    findings.append(
                        f"Sudden increase in {metric}: "
                        f"{change:.1f} percentage points"
                    )

        result.at[result.index[index], "anomaly"] = bool(findings)

        result.at[result.index[index], "findings"] = (
            "; ".join(findings)
        )

    return result
