
from datetime import datetime, timezone


def generate_approval_package(
    investigations,
    diagnoses,
    recommendations,
    reasoning_traces
):
    """Generate a complete, evidence-backed approval package."""

    diagnosis_by_record = {
        item["record"]: item for item in diagnoses
    }

    recommendation_by_record = {
        item["record"]: item for item in recommendations
    }

    trace_by_record = {
        item["record"]: item for item in reasoning_traces
    }

    packages = []

    for investigation in investigations:

        record = investigation["record"]

        diagnosis = diagnosis_by_record.get(record, {})
        recommendation = recommendation_by_record.get(record, {})
        trace = trace_by_record.get(record, {})

        evidence = investigation.get("evidence", [])

        package = {
            "package_version": "1.0",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "incident_id": f"ROOTIQ-{int(record) + 1}",
            "incident_summary": investigation.get("summary", ""),
            "investigation_status": investigation.get("status", ""),
            "severity": investigation.get("severity", "Unclassified"),
            "severity_reason": investigation.get("severity_reason", ""),
            "event_context": investigation.get("event_context", {}),
            "root_cause": {
                "diagnosis": diagnosis.get(
                    "diagnosis", "Unavailable"
                ),
                "confidence": diagnosis.get(
                    "confidence", "Insufficient evidence"
                ),
                "confirmed": False,
                "possible_causes": diagnosis.get(
                    "possible_causes", []
                )
            },
            "evidence": evidence,
            "recommendations": recommendation.get(
                "recommendations", []
            ),
            "recommendation_status": recommendation.get(
                "status", "Unavailable"
            ),
            "reasoning_trace": trace,
            "approval": {
                "decision": "Pending",
                "reviewer": None,
                "review_comment": "",
                "execution_allowed": False,
                "execution_status": "Not executed"
            },
            "safety": {
                "read_only": True,
                "automatic_remediation": False,
                "human_approval_required": True
            }
        }

        packages.append(package)

    return packages


def generate_human_readable_package(package):
    """Convert an approval package into a readable report."""

    lines = [
        "ROOTIQ - INCIDENT APPROVAL PACKAGE",
        "=" * 45,
        f"Incident ID: {package['incident_id']}",
        f"Created: {package['created_at']}",
        "",
        "INCIDENT SUMMARY",
        "-" * 25,
        package["incident_summary"],
        "",
        "EVENT CONTEXT",
        "-" * 25,
        f"Timestamp: {package.get('event_context', {}).get('timestamp') or 'Not supplied'}",
        f"Service: {package.get('event_context', {}).get('service') or 'Not supplied'}",
        f"Known dependencies: {package.get('event_context', {}).get('dependency_context') or 'Not supplied'}",
        f"Initial severity: {package.get('severity', 'Unclassified')}",
        f"Severity basis: {package.get('severity_reason', 'Not supplied')}",
        "",
        "ROOT CAUSE DIAGNOSIS",
        "-" * 25,
        package["root_cause"]["diagnosis"],
        f"Confidence: {package['root_cause']['confidence']}",
        "Confirmed: No",
        "",
        "SUPPORTING EVIDENCE",
        "-" * 25
    ]

    for index, item in enumerate(package["evidence"], start=1):
        evidence_id = item.get("evidence_id", f"E{index}")
        lines.append(
            f"{evidence_id}: {item.get('finding', 'Not specified')}"
        )

        if item.get("metric"):
            lines.append(f"Metric: {item['metric']}")

        if item.get("observed_value") is not None:
            lines.append(
                f"Observed value: {item['observed_value']}"
            )

        if item.get("threshold") is not None:
            lines.append(f"Threshold: {item['threshold']}")

    lines.extend([
        "",
        "REMEDIATION RECOMMENDATIONS",
        "-" * 25
    ])

    for index, item in enumerate(
        package["recommendations"], start=1
    ):
        lines.extend([
            f"Recommendation {index}",
            f"Action: {item['action']}",
            f"Risk: {item['risk']}",
            f"Impact: {item['impact']}",
            f"Validation: {item['validation']}",
            f"Rollback: {item['rollback']}",
            f"Evidence references: {', '.join(item['supporting_evidence'])}",
            ""
        ])

    lines.extend([
        "HUMAN APPROVAL",
        "-" * 25,
        f"Decision: {package['approval']['decision']}",
        "Execution status: Not executed",
        "",
        "SAFETY",
        "-" * 25,
        "Read-only: Yes",
        "Automatic remediation: Disabled",
        "Human approval required: Yes"
    ])

    return "\n".join(lines)
