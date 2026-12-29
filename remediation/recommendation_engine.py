
def generate_recommendations(investigations, diagnoses):
    """
    Generate evidence-linked remediation recommendations.

    This module only advises engineers.
    It never changes systems, configurations, or infrastructure.
    """

    recommendations = []

    recommendation_templates = {
        "cpu_usage": {
            "action": (
                "Investigate processes contributing to high CPU usage. "
                "Review recent workload changes and application performance."
            ),
            "risk": "Changing workloads may affect application performance.",
            "impact": "High CPU usage may increase processing delays.",
            "validation": (
                "Compare CPU utilization and response times before "
                "and after an engineer-approved change."
            ),
            "rollback": (
                "Restore the previous workload or configuration "
                "if performance becomes worse."
            )
        },
        "memory_usage": {
            "action": (
                "Review memory-consuming processes and investigate "
                "possible memory leaks or abnormal workload growth."
            ),
            "risk": "Workload or memory configuration changes may affect stability.",
            "impact": "Memory pressure may cause slow processing or service instability.",
            "validation": (
                "Monitor memory utilization and application stability "
                "after an approved change."
            ),
            "rollback": (
                "Restore the previous memory configuration or workload "
                "if instability increases."
            )
        },
        "disk_usage": {
            "action": (
                "Inspect storage utilization, large files, and storage "
                "growth trends. Identify safe cleanup opportunities."
            ),
            "risk": "Incorrect cleanup may remove required application data.",
            "impact": "Limited storage may interrupt data processing or application operations.",
            "validation": (
                "Verify available storage and confirm application "
                "operations remain healthy."
            ),
            "rollback": (
                "Restore affected data from an approved backup "
                "if a cleanup operation causes problems."
            )
        },
        "response_time": {
            "action": (
                "Investigate slow application operations and dependency "
                "latency. Review relevant service and performance logs."
            ),
            "risk": "Application or dependency changes may introduce new latency.",
            "impact": "Slow response times may affect service availability and user experience.",
            "validation": (
                "Compare response-time measurements and error rates "
                "against the baseline."
            ),
            "rollback": (
                "Revert the approved application or dependency change "
                "if response times deteriorate."
            )
        },
        "error_rate": {
            "action": (
                "Inspect application errors and dependency failures. "
                "Review recent deployments and relevant error logs."
            ),
            "risk": "Changes to application or dependency settings may introduce new errors.",
            "impact": "Elevated errors may interrupt application workflows.",
            "validation": (
                "Verify that error rates decrease and affected workflows "
                "complete successfully."
            ),
            "rollback": (
                "Restore the previous approved application or dependency "
                "configuration if errors increase."
            )
        }
    }

    diagnosis_by_record = {
        item["record"]: item
        for item in diagnoses
    }

    for investigation in investigations:

        record = investigation["record"]
        diagnosis = diagnosis_by_record.get(record, {})

        evidence = investigation.get("evidence", [])
        abnormal_metrics = investigation.get("abnormal_metrics", [])

        # Do not recommend changes without supporting evidence.
        if not evidence or not abnormal_metrics:
            recommendations.append({
                "record": record,
                "status": "Insufficient evidence",
                "recommendations": [],
                "message": (
                    "No remediation recommendation generated. "
                    "Additional investigation is required."
                )
            })
            continue

        incident_recommendations = []

        for metric in abnormal_metrics:

            template = recommendation_templates.get(metric)

            if not template:
                continue

            supporting_evidence = [
                item for item in evidence
                if item.get("metric") == metric
            ]

            # Require evidence directly associated with this metric.
            if not supporting_evidence:
                continue

            evidence_references = [
                f"E{evidence.index(item) + 1}"
                for item in supporting_evidence
            ]

            incident_recommendations.append({
                "metric": metric,
                "action": template["action"],
                "risk": template["risk"],
                "impact": template["impact"],
                "validation": template["validation"],
                "rollback": template["rollback"],
                "supporting_evidence": evidence_references,
                "root_cause_confidence": diagnosis.get(
                    "confidence", "Insufficient evidence"
                ),
                "root_cause_confirmed": False,
                "execution_allowed": False
            })

        recommendations.append({
            "record": record,
            "status": (
                "Recommendations available"
                if incident_recommendations
                else "Insufficient evidence"
            ),
            "recommendations": incident_recommendations,
            "message": (
                "Recommendations are advisory only. "
                "Human review is required before any action."
            )
        })

    return recommendations
