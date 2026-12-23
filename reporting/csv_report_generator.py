
import pandas as pd


def generate_csv_report(results):
    """Convert monitoring results into a downloadable CSV report."""

    if not isinstance(results, pd.DataFrame):
        raise TypeError("Results must be a pandas DataFrame.")

    if results.empty:
        raise ValueError("Cannot generate a CSV report from empty data.")

    report = results.copy()

    # Add readable anomaly status
    if "anomaly" in report.columns:
        report["status"] = report["anomaly"].map({
            True: "Anomaly",
            False: "Normal"
        })

    # Put important columns first
    preferred_columns = [
        "timestamp",
        "cpu_usage",
        "memory_usage",
        "disk_usage",
        "response_time",
        "error_rate",
        "status",
        "severity",
        "severity_reason",
        "findings"
    ]

    available_columns = [
        column for column in preferred_columns
        if column in report.columns
    ]

    remaining_columns = [
        column for column in report.columns
        if column not in available_columns
    ]

    report = report[available_columns + remaining_columns]

    return report.to_csv(index=False)
