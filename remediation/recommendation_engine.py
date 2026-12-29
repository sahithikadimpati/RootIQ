"""Evidence-linked, advisory-only remediation recommendations."""

METRIC_TEMPLATES = {
    "cpu_usage": ("Investigate CPU-consuming processes and recent workload changes.", "Workload changes may affect stability.", "High CPU can increase processing latency.", "Compare CPU, throughput and latency with baseline.", "Revert the approved workload change if health worsens."),
    "memory_usage": ("Inspect memory-consuming processes, workload growth and possible leaks.", "Memory changes may affect service stability.", "Memory pressure can slow or interrupt processing.", "Compare memory use and application health with baseline.", "Restore the previous approved configuration if stability worsens."),
    "disk_usage": ("Review storage growth, large files and retention policies.", "Incorrect cleanup can remove required data.", "Low storage can interrupt processing.", "Verify capacity and application health after an approved change.", "Restore affected data from an approved backup if needed."),
    "response_time": ("Inspect slow operations, service latency and dependency response times.", "Application changes can introduce new latency.", "Slow responses can reduce availability.", "Compare latency percentiles and error rates with baseline.", "Revert the approved application or dependency change if latency worsens."),
    "error_rate": ("Review error samples, recent deployments and dependency failures.", "Changes can introduce additional errors.", "Elevated errors can interrupt workflows.", "Confirm error rates fall and workflows complete.", "Restore the previous approved release if errors increase."),
}

DOMAIN_TEMPLATES = {
    "Data Pipeline": ("Inspect failed runs, task logs, retries, input availability and orchestration changes.", "Retries can duplicate or omit data if idempotency is not verified.", "Pipeline failures can make downstream data stale or incomplete.", "Confirm successful completion, expected row counts and downstream freshness.", "Restore the last known-good pipeline version and reconcile partial outputs."),
    "Schema and Data Contract": ("Compare producer and consumer schema versions, field types, nullability and contract history.", "A compatibility change can break consumers or alter data meaning.", "Schema incompatibility can block ingestion or transformations.", "Run contract tests and verify downstream consumers.", "Restore the last compatible schema or contract version."),
    "SQL and Transformation": ("Review the failed query, referenced objects, recent SQL changes and execution details.", "Query changes can alter business logic, data volume or cost.", "Transformation failures can produce missing or incorrect datasets.", "Run reviewed tests and compare output counts and key aggregates.", "Restore the last known-good transformation and reconcile partial outputs."),
    "API and Dependencies": ("Inspect response codes, request IDs, latency, rate-limit headers and dependency health.", "Aggressive retries can amplify load or duplicate requests.", "Dependency failures can interrupt ingestion and downstream workflows.", "Verify successful requests, acceptable latency and stable retry volume.", "Restore the previous approved timeout, retry or routing configuration."),
    "Authentication and Permissions": ("Review sanitized identity events, permission changes, token-expiry metadata and least-privilege policy.", "Over-broad access changes can expose data.", "Access failures can prevent jobs from reaching required resources.", "Verify only the required identity permissions and inspect audit logs.", "Restore the previous approved access policy; never expose credentials."),
    "Infrastructure and Cloud": ("Correlate service-health events, resource pressure and configuration history.", "Infrastructure changes can affect availability, capacity and cost.", "Cloud degradation can affect dependent services.", "Verify component health, resource headroom and end-to-end checks.", "Restore the last known-good infrastructure or configuration revision."),
    "Data Quality": ("Inspect validation failures, null and duplicate distributions, source freshness and rejected records.", "Relaxing validation can allow invalid data to propagate.", "Poor-quality data can create inaccurate downstream outputs.", "Re-run quality checks and compare completeness, uniqueness and validity.", "Restore previous validation rules and quarantine affected outputs."),
    "Framework and Application Defects": ("Inspect sanitized logs, stack traces, recent code changes and reproducibility details.", "Code changes can introduce regressions.", "Application defects can interrupt processing or produce incorrect results.", "Run targeted regression tests and verify the workflow end to end.", "Revert to the last known-good application release if regressions occur."),
}


def _references(items):
    return [
        str(item.get("evidence_id") or f"E{index + 1}")
        for index, item in items
    ]


def generate_recommendations(investigations, diagnoses):
    """Generate evidence-linked recommendations; never execute changes."""
    diagnosis_by_record = {
        item.get("record"): item for item in diagnoses
    }
    output = []

    for investigation in investigations:
        record = investigation.get("record")
        diagnosis = diagnosis_by_record.get(record, {})
        evidence = investigation.get("evidence", [])
        proposed = []

        for metric in investigation.get("abnormal_metrics", []):
            template = METRIC_TEMPLATES.get(metric)
            if template is None:
                continue
            matched = [
                (i, item) for i, item in enumerate(evidence)
                if item.get("metric") == metric
            ]
            if not matched:
                continue
            action, risk, impact, validation, rollback = template
            proposed.append({
                "metric": metric,
                "action": action,
                "risk": risk,
                "impact": impact,
                "validation": validation,
                "rollback": rollback,
                "supporting_evidence": _references(matched),
                "root_cause_confidence": diagnosis.get("confidence", "Insufficient evidence"),
                "root_cause_confirmed": False,
                "execution_allowed": False,
            })

        for domain in investigation.get("incident_domains", []):
            template = DOMAIN_TEMPLATES.get(domain)
            if template is None:
                continue
            matched = [
                (i, item) for i, item in enumerate(evidence)
                if item.get("incident_domain") == domain
            ]
            if not matched:
                continue
            action, risk, impact, validation, rollback = template
            proposed.append({
                "metric": domain,
                "action": action,
                "risk": risk,
                "impact": impact,
                "validation": validation,
                "rollback": rollback,
                "supporting_evidence": _references(matched),
                "root_cause_confidence": diagnosis.get("confidence", "Insufficient evidence"),
                "root_cause_confirmed": False,
                "execution_allowed": False,
            })

        output.append({
            "record": record,
            "status": "Recommendations available" if proposed else "Insufficient evidence",
            "recommendations": proposed,
            "message": (
                "Recommendations are advisory only. Human review is required."
                if proposed else
                "No recommendation generated because directly matched evidence is unavailable."
            ),
        })

    return output
