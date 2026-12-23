
def investigate_anomalies(data):
    """Investigate anomalies using thresholds and sudden-change findings."""

    investigations = []

    thresholds = {
        "cpu_usage": 85,
        "memory_usage": 85,
        "disk_usage": 90,
        "response_time": 1000,
        "error_rate": 5
    }

    anomaly_rows = data[data["anomaly"] == True]

    for index, row in anomaly_rows.iterrows():

        evidence = []
        abnormal_metrics = []

        # Check configured thresholds
        for metric, threshold in thresholds.items():

            if metric not in data.columns:
                continue

            value = row[metric]

            if value > threshold:

                abnormal_metrics.append(metric)

                evidence.append({
                    "metric": metric,
                    "observed_value": round(float(value), 2),
                    "threshold": threshold,
                    "finding": f"{metric} exceeded its threshold",
                    "evidence_type": "threshold"
                })

        # Include sudden-change findings
        detector_findings = row.get("findings", "")

        if isinstance(detector_findings, str):

            for finding in detector_findings.split(";"):

                finding = finding.strip()

                if not finding:
                    continue

                for metric in [
                    "cpu_usage",
                    "memory_usage",
                    "disk_usage"
                ]:

                    if finding.startswith(
                        f"Sudden increase in {metric}:"
                    ):

                        if metric not in abnormal_metrics:
                            abnormal_metrics.append(metric)

                        evidence.append({
                            "metric": metric,
                            "finding": finding,
                            "evidence_type": "sudden_change"
                        })

        # Check relationships between abnormal metrics
        relationships = [
            (
                "cpu_usage",
                "response_time",
                "High CPU usage and slow response time occurred together."
            ),
            (
                "memory_usage",
                "response_time",
                "High memory usage and slow response time occurred together."
            ),
            (
                "error_rate",
                "response_time",
                "High error rate and slow response time occurred together."
            )
        ]

        for metric1, metric2, description in relationships:

            if (
                metric1 in abnormal_metrics
                and metric2 in abnormal_metrics
            ):
                evidence.append({
                    "finding": description,
                    "evidence_type": "metric_relationship"
                })

        # Generate investigation summary
        if abnormal_metrics:

            summary = (
                "Unusual behaviour detected in: "
                + ", ".join(abnormal_metrics)
                + ". Supporting evidence was identified."
            )

        else:

            summary = (
                "Anomaly detected, but no configured threshold "
                "or sudden-change evidence was identified. "
                "Further investigation is required."
            )

        investigations.append({
            "record": int(index),
            "evidence": evidence,
            "abnormal_metrics": abnormal_metrics,
            "evidence_count": len(evidence),
            "summary": summary,
            "status": (
                "Evidence found"
                if evidence
                else "Further investigation required"
            )
        })

    return investigations
