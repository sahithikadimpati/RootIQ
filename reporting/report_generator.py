
from datetime import datetime


def generate_report(investigations, diagnoses):
    """Generate a structured anomaly diagnosis report."""

    report = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_anomalies": len(investigations),
        "investigations": investigations,
        "diagnoses": diagnoses
    }

    return report
