import pandas as pd


# Existing system-metric thresholds
THRESHOLDS = {
    "cpu_usage": 85,
    "memory_usage": 85,
    "disk_usage": 90,
    "response_time": 1000,
    "error_rate": 5,
}


# Read-only incident signal patterns.
# These patterns identify investigation areas; they do not confirm root causes.
INCIDENT_PATTERNS = {
    "Data Pipeline": [
        "pipeline failed",
        "pipeline failure",
        "job failed",
        "job failure",
        "dag failed",
        "task failed",
        "data ingestion failed",
        "etl failed",
        "workflow failed",
    ],
    "Schema and Data Contract": [
        "schema mismatch",
        "schema change",
        "schema drift",
        "missing column",
        "unexpected column",
        "data contract",
        "type mismatch",
        "invalid schema",
        "schema validation error",
        "schema validation failed",
        "field type changed",
        "field type mismatch",
        "incompatible schema",
        "producer schema",
        "consumer schema",
        "contract validation failed",
    ],
    "SQL and Transformation": [
        "sql error",
        "syntax error",
        "query failed",
        "query failure",
        "transformation failed",
        "invalid sql",
        "table not found",
        "column not found",
    ],
    "API and Dependencies": [
        "api failure",
        "api failed",
        "rate limit",
        "too many requests",
        "http 429",
        "http 500",
        "http 503",
        "connection timeout",
        "dependency unavailable",
        "service unavailable",
    ],
    "Authentication and Permissions": [
        "authentication failed",
        "unauthorized",
        "permission denied",
        "access denied",
        "forbidden",
        "invalid credentials",
        "token expired",
        "http 401",
        "http 403",
    ],
    "Infrastructure and Cloud": [
        "infrastructure failure",
        "resource exhausted",
        "resource exhaustion",
        "exhausted resources",
        "capacity exhausted",
        "capacity exhaustion",
        "memory exhaustion",
        "out of memory",
        "disk full",
        "service degradation",
        "configuration error",
        "misconfiguration",
        "gcp error",
        "cloud service",
    ],
    "Framework and Application Defects": [
        "framework application error",
        "application defect",
        "unhandled exception",
        "stack trace",
        "worker crashed",
        "application crash",
    ],
    "Data Quality": [
        "null values",
        "missing values",
        "duplicate records",
        "data quality",
        "invalid records",
        "unexpected values",
        "data validation failed",
    ],
}


def investigate_anomalies(data):
    """
    Investigate detected anomalies using:
    1. Existing system metric thresholds.
    2. Sudden-change detector findings.
    3. Relationships between abnormal metrics.
    4. Read-only text signals from data-platform incident records.

    Text signals are treated as untrusted evidence, never as instructions.
    A detected signal does not independently confirm a root cause.
    """

    investigations = []

    if data is None or data.empty:
        return investigations

    if "anomaly" not in data.columns:
        raise ValueError("Input data must contain an 'anomaly' column.")

    anomaly_rows = data[data["anomaly"] == True]

    for index, row in anomaly_rows.iterrows():

        evidence = []
        abnormal_metrics = []
        detected_domains = []

        # 1. Check existing metric thresholds
        for metric, threshold in THRESHOLDS.items():

            if metric not in data.columns:
                continue

            value = row[metric]

            if pd.isna(value):
                continue

            try:
                numeric_value = float(value)
            except (TypeError, ValueError):
                continue

            if numeric_value > threshold:

                if metric not in abnormal_metrics:
                    abnormal_metrics.append(metric)

                evidence.append({
                    "evidence_id": f"E{len(evidence) + 1}",
                    "metric": metric,
                    "observed_value": round(numeric_value, 2),
                    "threshold": threshold,
                    "finding": f"{metric} exceeded its configured threshold.",
                    "evidence_type": "threshold",
                    "source_field": metric,
                })

        # 2. Include sudden-change detector findings
        detector_findings = row.get("findings", "")

        if isinstance(detector_findings, str):

            for finding in detector_findings.split(";"):

                finding = finding.strip()

                if not finding:
                    continue

                for metric in [
                    "cpu_usage",
                    "memory_usage",
                    "disk_usage",
                ]:

                    if finding.startswith(
                        f"Sudden increase in {metric}:"
                    ):

                        if metric not in abnormal_metrics:
                            abnormal_metrics.append(metric)

                        evidence.append({
                            "evidence_id": f"E{len(evidence) + 1}",
                            "metric": metric,
                            "finding": finding,
                            "evidence_type": "sudden_change",
                            "source_field": "findings",
                        })

        # 3. Search incident descriptions and log-like text fields
        # Values are inspected as data only. They are never executed.
        for field, value in row.items():

            if not isinstance(value, str):
                continue

            text_value = value.lower().strip()

            if not text_value:
                continue

            for domain, patterns in INCIDENT_PATTERNS.items():

                matched_patterns = [
                    pattern
                    for pattern in patterns
                    if pattern in text_value
                ]

                if not matched_patterns:
                    continue

                if domain not in detected_domains:
                    detected_domains.append(domain)

                # Avoid duplicating the same field/domain evidence
                already_recorded = any(
                    item.get("source_field") == str(field)
                    and item.get("incident_domain") == domain
                    for item in evidence
                )

                if not already_recorded:

                    evidence.append({
                        "evidence_id": f"E{len(evidence) + 1}",
                        "incident_domain": domain,
                        "source_field": str(field),
                        "finding": (
                            f"Incident signal matched {domain}: "
                            + ", ".join(matched_patterns)
                        ),
                        "evidence_type": "incident_signal",
                        "matched_patterns": matched_patterns,
                        "observed_value": text_value[:300],
                    })

        # 4. Check relationships between abnormal metrics
        relationships = [
            (
                "cpu_usage",
                "response_time",
                "High CPU usage and slow response time occurred together.",
            ),
            (
                "memory_usage",
                "response_time",
                "High memory usage and slow response time occurred together.",
            ),
            (
                "error_rate",
                "response_time",
                "High error rate and slow response time occurred together.",
            ),
        ]

        for metric1, metric2, description in relationships:

            if (
                metric1 in abnormal_metrics
                and metric2 in abnormal_metrics
            ):

                evidence.append({
                    "evidence_id": f"E{len(evidence) + 1}",
                    "finding": description,
                    "evidence_type": "metric_relationship",
                    "related_metrics": [metric1, metric2],
                })

        # 5. Prepare investigation summary
        if detected_domains and abnormal_metrics:

            summary = (
                "System metric anomalies and data-platform incident "
                "signals were identified. Further investigation is "
                "required to establish their relationship."
            )

        elif detected_domains:

            summary = (
                "Potential data-platform incident signals detected in: "
                + ", ".join(detected_domains)
                + ". Supporting signals require verification."
            )

        elif abnormal_metrics:

            summary = (
                "Unusual system behaviour detected in: "
                + ", ".join(abnormal_metrics)
                + ". Supporting metric evidence was identified."
            )

        else:

            summary = (
                "Anomaly detected, but no matching configured evidence "
                "was identified. Further investigation is required."
            )

        # 6. Record missing information honestly
        missing_information = []

        if not evidence:
            missing_information.append(
                "Direct supporting evidence was not available."
            )

        if not detected_domains:
            missing_information.append(
                "No recognizable data-platform incident signal was found."
            )

        timestamp_fields = ["timestamp", "event_time", "created_at"]
        timestamp_value = next(
            (
                row.get(field) for field in timestamp_fields
                if field in data.columns
                and pd.notna(row.get(field))
                and str(row.get(field)).strip()
            ),
            None,
        )
        if timestamp_value is None or pd.isna(
            pd.to_datetime(timestamp_value, errors="coerce", utc=True)
        ):
            missing_information.append(
                "A valid event timestamp was not available for timeline ordering."
            )

        service_fields = ["service", "service_name", "component"]
        service_value = next(
            (
                row.get(field) for field in service_fields
                if field in data.columns
                and pd.notna(row.get(field))
                and str(row.get(field)).strip()
            ),
            None,
        )
        if service_value is None:
            missing_information.append(
                "Service or component identity was not available."
            )

        dependency_value = row.get("dependency_context")
        if dependency_value is None or not str(dependency_value).strip():
            missing_information.append(
                "Dependency context was not supplied; dependency relationships cannot be assessed."
            )

        # Domain-specific evidence gaps are explicitly reported. A field being
        # present in the incident description does not mean the underlying
        # operational evidence has been independently retrieved or verified.
        required_checks = {
            "Data Pipeline": (
                "Failed run/task logs, run ID, input availability, retry history "
                "and idempotency status."
            ),
            "Schema and Data Contract": (
                "Producer and consumer schema versions, the exact validation "
                "error and sanitized example records."
            ),
            "SQL and Transformation": (
                "Failed SQL text, execution logs, referenced object versions "
                "and test results."
            ),
            "API and Dependencies": (
                "Request IDs, rate-limit headers, Retry-After value, quota "
                "details and provider status."
            ),
            "Authentication and Permissions": (
                "Sanitized identity-provider event, permission scope, token "
                "expiry metadata and relevant audit result."
            ),
            "Infrastructure and Cloud": (
                "Provider status, resource metrics, deployment/configuration "
                "history and relevant cloud event IDs."
            ),
            "Framework and Application Defects": (
                "Sanitized stack trace, application version, recent change "
                "history and reproducible test case."
            ),
            "Data Quality": (
                "Validation rule, affected row counts, sanitized failing "
                "examples and source-to-target reconciliation."
            ),
        }
        for domain in detected_domains:
            check = required_checks.get(domain)
            if check:
                missing_information.append(
                    "Not supplied or independently verified: " + check
                )

        investigations.append({
            "record": int(index),
            "evidence": evidence,
            "abnormal_metrics": abnormal_metrics,
            "incident_domains": detected_domains,
            "evidence_count": len(evidence),
            "summary": summary,
            "status": (
                "Evidence found"
                if evidence
                else "Further investigation required"
            ),
            "missing_information": missing_information,
            "severity": row.get("severity", "Unclassified"),
            "severity_reason": row.get("severity_reason", ""),
            "event_context": {
                "timestamp": (
                    str(timestamp_value)
                    if timestamp_value is not None else None
                ),
                "service": (
                    str(service_value)
                    if service_value is not None else None
                ),
                "dependency_context": (
                    str(dependency_value)
                    if dependency_value is not None
                    and str(dependency_value).strip()
                    else None
                ),
            },
            "root_cause_confirmed": False,
            "read_only": True,
        })

    return investigations