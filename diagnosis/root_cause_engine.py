
def diagnose_root_cause(investigations):
    """
    Generate evidence-linked root cause hypotheses.

    Diagnoses are hypotheses, not confirmed causes.
    Evidence references are included whenever IDs are available.
    """

    diagnoses = []

    metric_causes = {
        "cpu_usage": (
            "Heavy processing or inefficient application code",
            "Unusually high CPU usage may indicate heavy processing."
        ),
        "memory_usage": (
            "Memory-intensive tasks or possible memory pressure",
            "Unusually high memory usage may indicate memory pressure."
        ),
        "disk_usage": (
            "High storage utilization",
            "Unusually high disk utilization may indicate limited storage."
        ),
        "response_time": (
            "Slow application processing or dependency delays",
            "Response time exceeded the configured threshold."
        ),
        "error_rate": (
            "Application errors or dependency failures",
            "The error rate exceeded the configured threshold."
        ),
    }

    domain_causes = {
        "Data Pipeline": (
            "Pipeline execution or orchestration failure",
            "A pipeline-related failure signal was observed. "
            "Pipeline logs and task execution history should be checked."
        ),
        "Schema and Data Contract": (
            "Possible schema or data-contract incompatibility",
            "A schema-related signal was observed. "
            "Producer and consumer schemas should be compared."
        ),
        "SQL and Transformation": (
            "Possible SQL query or transformation failure",
            "A query or transformation error signal was observed. "
            "The query and execution logs require review."
        ),
        "API and Dependencies": (
            "Possible API or external dependency failure",
            "An API or dependency failure signal was observed. "
            "Service health and response codes require review."
        ),
        "Authentication and Permissions": (
            "Possible authentication or authorization failure",
            "An access-related signal was observed. "
            "Identity and permissions require review."
        ),
        "Infrastructure and Cloud": (
            "Possible infrastructure or cloud configuration issue",
            "An infrastructure-related signal was observed. "
            "Service health and configuration history require review."
        ),
        "Framework and Application Defects": (
            "Possible framework or application defect",
            "An application error signal was observed. Sanitized stack traces, recent code changes and reproduction details require review."
        ),
        "Data Quality": (
            "Possible source-data quality or validation failure",
            "A data-quality signal was observed. "
            "Source records and validation results require review."
        ),
    }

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
        ),
    ]

    for investigation in investigations:

        abnormal_metrics = investigation.get("abnormal_metrics", [])
        evidence = investigation.get("evidence", [])
        incident_domains = investigation.get("incident_domains", [])

        possible_causes = []

        # 1. Metric-based hypotheses
        for metric in abnormal_metrics:

            cause_info = metric_causes.get(metric)

            if not cause_info:
                continue

            cause, explanation = cause_info

            metric_evidence = [
                item for item in evidence
                if item.get("metric") == metric
            ]

            evidence_ids = [
                item["evidence_id"]
                for item in metric_evidence
                if item.get("evidence_id")
            ]

            possible_causes.append({
                "cause": cause,
                "explanation": explanation,
                "supporting_metric": metric,
                "supporting_evidence": metric_evidence,
                "evidence_references": evidence_ids,
                "confidence": (
                    "Limited" if metric_evidence else "Insufficient"
                ),
                "confirmed": False,
            })

        # 2. Data-platform incident hypotheses
        for domain in incident_domains:

            cause_info = domain_causes.get(domain)

            if not cause_info:
                continue

            cause, explanation = cause_info

            domain_evidence = [
                item for item in evidence
                if item.get("incident_domain") == domain
            ]

            evidence_ids = [
                item["evidence_id"]
                for item in domain_evidence
                if item.get("evidence_id")
            ]

            if not domain_evidence:
                continue

            possible_causes.append({
                "cause": cause,
                "explanation": explanation,
                "supporting_metric": domain,
                "supporting_evidence": domain_evidence,
                "evidence_references": evidence_ids,
                "confidence": "Limited",
                "confirmed": False,
            })

        # 3. Relationships between metrics
        for metric1, metric2, cause in combinations:

            if metric1 in abnormal_metrics and metric2 in abnormal_metrics:

                relationship_evidence = [
                    item for item in evidence
                    if (
                        item.get("metric") in [metric1, metric2]
                        or metric1 in item.get("related_metrics", [])
                        or metric2 in item.get("related_metrics", [])
                    )
                ]

                possible_causes.append({
                    "cause": cause,
                    "explanation": (
                        f"Both {metric1} and {metric2} showed abnormal "
                        "behaviour. This relationship does not establish "
                        "that one caused the other."
                    ),
                    "supporting_metric": f"{metric1} + {metric2}",
                    "supporting_evidence": relationship_evidence,
                    "evidence_references": [
                        item["evidence_id"]
                        for item in relationship_evidence
                        if item.get("evidence_id")
                    ],
                    "confidence": "Limited",
                    "confirmed": False,
                })

        # 4. Overall confidence
        # Evidence records count even when they do not have evidence IDs.
        evidence_count = len(evidence)

        if not possible_causes or evidence_count == 0:
            confidence = "Insufficient evidence"

        elif evidence_count >= 2 and len(abnormal_metrics) >= 2:
            # Multiple phrase matches in a supplied description are not
            # independent operational verification. Keep text-only incident
            # hypotheses at Limited confidence.
            confidence = "Moderate"

        else:
            confidence = "Limited"

        # 5. Diagnosis summary
        if possible_causes:
            diagnosis_text = (
                "Possible contributing causes identified. "
                "Independent verification is required."
            )
        else:
            diagnosis_text = (
                "Root cause remains unclear because sufficient "
                "supporting evidence is unavailable."
            )

        # 6. Final diagnosis
        diagnoses.append({
            "record": investigation.get("record"),
            "diagnosis": diagnosis_text,
            "possible_causes": possible_causes,
            "evidence": evidence,
            "evidence_references": [
                item["evidence_id"]
                for item in evidence
                if item.get("evidence_id")
            ],
            "confidence": confidence,
            "confirmed": False,
            "missing_information": investigation.get(
                "missing_information", []
            ),
            "read_only": True,
        })

    return diagnoses
