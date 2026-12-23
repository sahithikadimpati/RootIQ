
def diagnose_root_cause(investigations):
    """Generate evidence-based root cause hypotheses."""

    diagnoses = []

    cause_mapping = {
        "cpu_usage": "Heavy processing or inefficient application code",
        "memory_usage": "Memory-intensive tasks or possible memory pressure",
        "disk_usage": "High storage utilization",
        "response_time": "Slow application processing or dependency delays",
        "error_rate": "Application errors or dependency failures"
    }

    explanation_mapping = {
        "cpu_usage": (
            "CPU usage was unusually high or increased suddenly. "
            "This may indicate heavy processing."
        ),
        "memory_usage": (
            "Memory usage was unusually high or increased suddenly. "
            "This may indicate memory pressure."
        ),
        "disk_usage": (
            "Disk utilization was unusually high or increased suddenly. "
            "This may indicate limited available storage."
        ),
        "response_time": (
            "Response time exceeded the configured threshold. "
            "This may indicate slow processing or dependency delays."
        ),
        "error_rate": (
            "The error rate exceeded the configured threshold. "
            "This may indicate application or dependency problems."
        )
    }

    for investigation in investigations:

        abnormal_metrics = investigation["abnormal_metrics"]
        evidence = investigation["evidence"]

        possible_causes = []

        # Generate individual possible causes
        for metric in abnormal_metrics:

            metric_evidence = [
                item for item in evidence
                if item.get("metric") == metric
            ]

            possible_causes.append({
                "cause": cause_mapping.get(
                    metric,
                    "Unusual metric behaviour requiring further investigation"
                ),
                "explanation": explanation_mapping.get(
                    metric,
                    "The metric showed unusual behaviour."
                ),
                "supporting_metric": metric,
                "supporting_evidence": metric_evidence
            })

        # Identify possible relationships between metrics
        combinations = [
            (
                "cpu_usage",
                "response_time",
                "High CPU load may be contributing to slow response times."
            ),
            (
                "memory_usage",
                "response_time",
                "Memory pressure may be contributing to slow response times."
            ),
            (
                "error_rate",
                "response_time",
                "Application or dependency problems may be affecting response times."
            )
        ]

        for metric1, metric2, cause in combinations:

            if (
                metric1 in abnormal_metrics
                and metric2 in abnormal_metrics
            ):

                possible_causes.append({
                    "cause": cause,
                    "explanation": (
                        f"Both {metric1} and {metric2} showed "
                        "abnormal behaviour in the same record. "
                        "This relationship does not prove causation."
                    ),
                    "supporting_metric": f"{metric1} + {metric2}",
                    "supporting_evidence": [
                        item for item in evidence
                        if item.get("metric") in [metric1, metric2]
                    ]
                })

        # Assign heuristic confidence labels
        if len(abnormal_metrics) >= 2:
            confidence = "Moderate"

        elif len(abnormal_metrics) == 1:
            confidence = "Limited"

        else:
            confidence = "Insufficient evidence"

        diagnosis = (
            "Possible contributing causes identified."
            if possible_causes
            else "Root cause remains unclear."
        )

        diagnoses.append({
            "record": investigation["record"],
            "diagnosis": diagnosis,
            "possible_causes": possible_causes,
            "evidence": evidence,
            "confidence": confidence,
            "confirmed": False
        })

    return diagnoses
