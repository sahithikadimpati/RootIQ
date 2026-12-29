"""Read-only, multi-event data-platform incident triage page."""
import json
import re
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from agent.investigation_agent import investigate_anomalies
from diagnosis.root_cause_engine import diagnose_root_cause
from remediation.recommendation_engine import generate_recommendations
from reasoning.reasoning_trace import generate_reasoning_trace
from approval.approval_package import (
    generate_approval_package,
    generate_human_readable_package,
)
from approval.approval_workflow import (
    submit_approval_decision,
    is_approval_pending,
)
from detection.severity_classifier import classify_platform_incident_severity

st.set_page_config(
    page_title="RootIQ Platform Incident Lab",
    page_icon="🔎",
    layout="wide",
)
st.title("RootIQ — Data Platform Incident Lab")
st.caption(
    "Read-only triage of supplied, sanitized incident events. "
    "No external systems are connected or modified."
)

SAMPLES = {
    "Pipeline failure": "Pipeline failed during data ingestion. Task load_orders returned HTTP 503 from upstream source.",
    "Schema mismatch": "Schema mismatch detected: producer changed customer_id from integer to string; consumer contract validation failed.",
    "SQL transformation": "SQL query failed: column not found in transformation model daily_revenue.",
    "API rate limit": "API returned HTTP 429 too many requests; dependency unavailable during ingestion.",
    "Authentication": "Authentication failed with HTTP 401; service identity token expired.",
    "Cloud degradation": "GCP service degradation reported; resource exhausted after a configuration error.",
    "Data quality": "Data validation failed: duplicate records and unexpected null values.",
    "Application defect": "Framework application error: unhandled exception in data processing worker.",
}


def mask_sensitive_text(value):
    """Mask common secret and email patterns; not a complete DLP control."""
    value = str(value or "")
    rules = [
        (r"(?i)(password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*[^\s,;]+", r"\1=[REDACTED]"),
        (r"\bAKIA[0-9A-Z]{16}\b", "[REDACTED_AWS_KEY]"),
        (r"(?i)bearer\s+[A-Za-z0-9._~+/=-]+", "Bearer [REDACTED]"),
        (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]"),
    ]
    for pattern, replacement in rules:
        value = re.sub(pattern, replacement, value)
    return value[:5000]


choice = st.selectbox("Sample incident", ["Custom"] + list(SAMPLES))
description = st.text_area(
    "Primary incident description or sanitized log excerpt",
    value="" if choice == "Custom" else SAMPLES[choice],
    height=120,
    max_chars=5000,
)
service = st.text_input("Affected service/component", "orders-ingestion", max_chars=120)
dependency_text = st.text_input(
    "Known dependencies (optional; comma-separated)",
    "source-api, warehouse",
    max_chars=300,
)
timestamp = st.text_input(
    "Primary event timestamp (ISO 8601; optional)",
    datetime.now(timezone.utc).isoformat(),
    max_chars=80,
)
additional_events = st.text_area(
    "Additional timeline events (optional)",
    placeholder=(
        "One event per line, format:\n"
        "2026-12-29T12:03:00Z | source-api | HTTP 503 returned\n"
        "2026-12-29T12:04:00Z | orders-ingestion | Pipeline task failed"
    ),
    height=120,
)

st.caption(
    "Timeline format: timestamp | service/component | event description. "
    "Events are sorted by supplied timestamps; RootIQ does not infer causality "
    "or discover dependency graphs."
)

if st.button("Investigate incident", type="primary"):
    raw_events = [{
        "timestamp": timestamp.strip(),
        "service": service,
        "description": description,
    }]
    invalid_lines = []

    for line_number, line in enumerate(additional_events.splitlines(), start=1):
        if not line.strip():
            continue
        parts = line.split("|", 2)
        if len(parts) != 3:
            invalid_lines.append(line_number)
            continue
        raw_events.append({
            "timestamp": parts[0].strip(),
            "service": parts[1].strip(),
            "description": parts[2].strip(),
        })

    if invalid_lines:
        st.error(
            "These additional event lines do not match "
            "'timestamp | service | description': "
            + ", ".join(map(str, invalid_lines))
        )
    elif not any(str(item["description"]).strip() for item in raw_events):
        st.error("Enter at least one incident description.")
    else:
        event_records = []
        severities = []

        for item in raw_events:
            safe_description = mask_sensitive_text(item["description"])
            safe_service = mask_sensitive_text(item["service"])
            safe_timestamp = mask_sensitive_text(item["timestamp"])
            severity = classify_platform_incident_severity(safe_description)
            severities.append(severity)

            event_records.append({
                # Supplied events are explicitly submitted for triage.
                # This is not an independent production alert detector.
                "anomaly": True,
                "severity": severity["severity"],
                "severity_reason": severity["severity_reason"],
                "incident_description": safe_description,
                "service": safe_service,
                "dependency_context": mask_sensitive_text(dependency_text),
                "timestamp": safe_timestamp,
            })

        frame = pd.DataFrame(event_records)
        investigations = investigate_anomalies(frame)
        diagnoses = diagnose_root_cause(investigations)
        recommendations = generate_recommendations(investigations, diagnoses)
        traces = generate_reasoning_trace(
            investigations, diagnoses, recommendations
        )
        packages = generate_approval_package(
            investigations, diagnoses, recommendations, traces
        )

        st.session_state["platform_incident_result"] = {
            "events": event_records,
            "severities": severities,
            "investigations": investigations,
            "diagnoses": diagnoses,
            "recommendations": recommendations,
            "traces": traces,
            "packages": packages,
        }

if "platform_incident_result" in st.session_state:
    result = st.session_state["platform_incident_result"]
    st.divider()
    st.subheader("Supplied event timeline")

    timeline = pd.DataFrame(result["events"])
    timeline["initial_severity"] = [
        item["severity"] for item in result["severities"]
    ]
    timeline["_parsed_time"] = pd.to_datetime(
        timeline["timestamp"], errors="coerce", utc=True
    )
    timeline = timeline.sort_values(
        "_parsed_time", kind="stable", na_position="last"
    )
    st.dataframe(
        timeline.drop(columns=["_parsed_time"]),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(
        "Severity is a rule-based initial triage label, not a validated "
        "business-impact or SLA assessment. Timestamp order does not prove causality."
    )
    st.write(
        "**Known dependency context supplied by user:**",
        mask_sensitive_text(dependency_text) or "Not supplied",
    )
    st.caption(
        "The dependency text is context only. RootIQ does not build or verify "
        "a dependency graph from this field."
    )

    for index, (investigation, diagnosis, recommendation) in enumerate(zip(
        result["investigations"],
        result["diagnoses"],
        result["recommendations"],
    )):
        st.divider()
        st.header("Event " + str(index + 1))
        severity = result["severities"][index]
        st.metric("Initial severity", severity["severity"])
        st.caption(severity["severity_reason"])

        st.subheader("Investigation")
        st.write(investigation["summary"])
        st.write(
            "**Incident domains:**",
            ", ".join(investigation["incident_domains"]) or "Unclassified",
        )
        if investigation["evidence"]:
            st.dataframe(
                pd.DataFrame(investigation["evidence"]),
                hide_index=True,
                use_container_width=True,
            )
        else:
            st.warning(
                "No configured evidence pattern matched. RootIQ cannot infer "
                "a cause; collect more relevant logs or telemetry."
            )

        st.subheader("Root-cause hypotheses")
        st.write(diagnosis["diagnosis"])
        st.write(
            "**Confidence:**",
            diagnosis["confidence"],
            "| **Confirmed:** No",
        )
        for cause in diagnosis["possible_causes"]:
            st.markdown("**" + cause["cause"] + "**")
            st.write(cause["explanation"])
            st.write(
                "Evidence references:",
                ", ".join(cause["evidence_references"]) or "No evidence ID supplied",
            )
        st.write("**Missing information:**")
        if diagnosis.get("missing_information"):
            for missing in diagnosis["missing_information"]:
                st.write("- " + missing)
        else:
            st.write("No additional missing fields were flagged by the current checks.")

        st.subheader("Remediation recommendations")
        if recommendation["recommendations"]:
            for item in recommendation["recommendations"]:
                st.markdown("**" + item["metric"] + "**")
                for field in ("action", "risk", "impact", "validation", "rollback"):
                    st.write(field.title() + ": " + item[field])
                st.caption(
                    "Evidence: "
                    + ", ".join(item["supporting_evidence"])
                    + " | Execution allowed: No"
                )
        else:
            st.info(recommendation["message"])

    st.subheader("Human approval")
    for package in result["packages"]:
        approval = package["approval"]
        with st.expander(
            package["incident_id"] + " — " + approval["decision"],
            expanded=True,
        ):
            if is_approval_pending(approval):
                with st.form("platform_review_" + package["incident_id"]):
                    decision = st.selectbox(
                        "Decision",
                        ["Select a decision", "Approved", "Rejected", "Needs More Information"],
                        index=0,
                        key="platform_decision_" + package["incident_id"],
                    )
                    reviewer = st.text_input(
                        "Reviewer",
                        key="platform_reviewer_" + package["incident_id"],
                    )
                    comment = st.text_area(
                        "Comment",
                        key="platform_comment_" + package["incident_id"],
                    )
                    submitted = st.form_submit_button("Record decision")
                if submitted:
                    if decision == "Select a decision":
                        st.error("Choose Approved, Rejected, or Needs More Information before recording a review.")
                    else:
                        try:
                            submit_approval_decision(
                                approval, decision, reviewer, comment
                            )
                            st.success(
                                "Decision recorded. No remediation was executed."
                            )
                            st.rerun()
                        except ValueError as exc:
                            st.error(str(exc))
            else:
                st.write("Decision:", approval["decision"])
                st.write("Reviewer:", approval["reviewer"])
                st.write("Comment:", approval.get("review_comment", ""))
            st.caption(
                "Execution allowed: No | Execution status: Not executed"
            )

    st.subheader("Incident package downloads")
    st.download_button(
        "Download approval package JSON",
        json.dumps(result["packages"], indent=2, default=str),
        "rootiq_platform_approval.json",
        "application/json",
    )
    readable = "\n\n".join(
        generate_human_readable_package(package)
        for package in result["packages"]
    )
    st.download_button(
        "Download readable approval package",
        readable,
        "rootiq_platform_approval.txt",
        "text/plain",
    )
    st.download_button(
        "Download reasoning trace",
        json.dumps(result["traces"], indent=2, default=str),
        "rootiq_platform_reasoning_trace.json",
        "application/json",
    )
