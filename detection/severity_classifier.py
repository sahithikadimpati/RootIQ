
import pandas as pd


def classify_anomaly_severity(data):
    """Assign Low, Medium, or High severity to detected anomalies."""

    result = data.copy()

    normal_thresholds = {
        "cpu_usage": 85,
        "memory_usage": 85,
        "disk_usage": 90,
        "response_time": 1000,
        "error_rate": 5
    }

    high_thresholds = {
        "cpu_usage": 95,
        "memory_usage": 95,
        "disk_usage": 95,
        "response_time": 2000,
        "error_rate": 10
    }

    result["severity"] = "Normal"
    result["severity_reason"] = "No anomaly detected."

    for index, row in result.iterrows():

        if not bool(row["anomaly"]):
            continue

        high_reasons = []
        medium_reasons = []

        for metric, threshold in normal_thresholds.items():

            if metric not in result.columns:
                continue

            value = row[metric]

            if pd.isna(value):
                continue

            try:
                value = float(value)
            except (TypeError, ValueError):
                continue

            if value > threshold:

                if value >= high_thresholds[metric]:

                    high_reasons.append(
                        f"{metric} reached {value:.1f} "
                        f"(high severity limit: "
                        f"{high_thresholds[metric]})"
                    )

                else:

                    medium_reasons.append(
                        f"{metric} exceeded {threshold}"
                    )

        findings = str(row.get("findings", ""))

        if "Sudden increase" in findings:
            medium_reasons.append(
                "A sudden increase in system metrics was detected."
            )

        if high_reasons:

            severity = "High"
            reasons = high_reasons + medium_reasons

        elif medium_reasons:

            severity = "Medium"
            reasons = medium_reasons

        else:

            severity = "Low"
            reasons = [
                "Anomaly detected, but no configured severity "
                "threshold was exceeded."
            ]

        result.at[index, "severity"] = severity
        result.at[index, "severity_reason"] = "; ".join(reasons)

    return result
