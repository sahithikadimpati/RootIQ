
def generate_reasoning_trace(investigations, diagnoses, recommendations):
    """Build an auditable trace of the incident investigation."""

    diagnosis_by_record = {
        item["record"]: item for item in diagnoses
    }

    recommendation_by_record = {
        item["record"]: item for item in recommendations
    }

    traces = []

    for investigation in investigations:

        record = investigation["record"]
        diagnosis = diagnosis_by_record.get(record, {})
        recommendation = recommendation_by_record.get(record, {})

        evidence = investigation.get("evidence", [])

        evidence_trace = []

        for index, item in enumerate(evidence, start=1):
            evidence_trace.append({
                "evidence_id": item.get("evidence_id", f"E{index}"),
                "source_field": item.get("source_field"),
                "incident_domain": item.get("incident_domain"),
                "metric": item.get("metric", "Not specified"),
                "finding": item.get("finding", "Not specified"),
                "observed_value": item.get("observed_value"),
                "threshold": item.get("threshold"),
                "evidence_type": item.get("evidence_type", "Unknown")
            })

        missing_information = []

        if not evidence:
            missing_information.append(
                "No supporting evidence was collected."
            )

        if not diagnosis.get("possible_causes"):
            missing_information.append(
                "No supported root-cause hypothesis was identified."
            )

        if diagnosis.get("confidence") == "Limited":
            missing_information.append(
                "Additional logs and dependency evidence are needed "
                "to strengthen the diagnosis."
            )

        if diagnosis.get("confidence") == "Insufficient evidence":
            missing_information.append(
                "More monitoring data and investigation are required."
            )

        traces.append({
            "record": record,
            "event_context": investigation.get("event_context", {}),
            "severity": investigation.get("severity", "Unclassified"),
            "severity_reason": investigation.get("severity_reason", ""),
            "steps": [
                {
                    "stage": "Detection",
                    "result": "Anomaly detected"
                },
                {
                    "stage": "Investigation",
                    "result": investigation.get("summary", "")
                },
                {
                    "stage": "Diagnosis",
                    "result": diagnosis.get("diagnosis", "Unavailable"),
                    "confidence": diagnosis.get(
                        "confidence", "Insufficient evidence"
                    ),
                    "confirmed": False
                },
                {
                    "stage": "Recommendation",
                    "result": recommendation.get(
                        "status", "Unavailable"
                    )
                }
            ],
            "evidence": evidence_trace,
            "missing_information": missing_information,
            "execution_performed": False
        })

    return traces
