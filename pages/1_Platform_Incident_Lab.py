"""Read-only data-platform incident demonstration page."""
import json
import re
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from agent.investigation_agent import investigate_anomalies
from diagnosis.root_cause_engine import diagnose_root_cause
from remediation.recommendation_engine import generate_recommendations
from reasoning.reasoning_trace import generate_reasoning_trace
from approval.approval_package import generate_approval_package, generate_human_readable_package
from approval.approval_workflow import submit_approval_decision, is_approval_pending
from reporting.report_generator import generate_report
from detection.severity_classifier import classify_platform_incident_severity

st.set_page_config(page_title="RootIQ Platform Incident Lab", page_icon="🔎", layout="wide")
st.title("RootIQ — Data Platform Incident Lab")
st.caption("Read-only analysis of supplied, sanitized incident records. No external systems are connected or modified.")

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
    "Incident description or sanitized log excerpt",
    value="" if choice == "Custom" else SAMPLES[choice],
    height=140,
    max_chars=5000,
)
service = st.text_input("Service/component", "orders-ingestion", max_chars=120)
dependency_text = st.text_input("Known dependencies (optional)", "source-api, warehouse", max_chars=300)
timestamp = st.text_input("Event timestamp (ISO 8601; optional)", datetime.now(timezone.utc).isoformat(), max_chars=80)

if st.button("Investigate incident", type="primary"):
    safe_description = mask_sensitive_text(description)
    safe_service = mask_sensitive_text(service)
    safe_dependencies = mask_sensitive_text(dependency_text)
    if not safe_description.strip():
        st.error("Enter an incident description.")
    else:
        # User-submitted records are explicitly marked for investigation.
        # This is a triage demo, not an independent production alert detector.
        frame = pd.DataFrame([{
            "anomaly": True,
            "incident_description": safe_description,
            "log_excerpt": safe_description,
            "severity": severity,
            "service": safe_service,
            "dependency_context": safe_dependencies,
            "timestamp": timestamp.strip(),
        }])
        severity = classify_platform_incident_severity(safe_description)
        investigations = investigate_anomalies(frame)
        diagnoses = diagnose_root_cause(investigations)
        recommendations = generate_recommendations(investigations, diagnoses)
        traces = generate_reasoning_trace(investigations, diagnoses, recommendations)
        packages = generate_approval_package(investigations, diagnoses, recommendations, traces)
        st.session_state["platform_incident_result"] = {
            "investigations": investigations,
            "diagnoses": diagnoses,
            "recommendations": recommendations,
            "traces": traces,
            "packages": packages,
            "report": generate_report(investigations, diagnoses),
            "service": safe_service,
            "dependencies": safe_dependencies,
        }

if "platform_incident_result" in st.session_state:
    result = st.session_state["platform_incident_result"]
    st.divider()
    st.write("**Service:**", result["service"] or "Not supplied")
    st.write("**Known dependencies:**", result["dependencies"] or "Not supplied")
    st.metric("Initial severity (heuristic)", result["severity"]["severity"])
    st.caption(result["severity"]["severity_reason"])

    for investigation, diagnosis, recommendation in zip(
        result["investigations"], result["diagnoses"], result["recommendations"]
    ):
        st.subheader("Investigation")
        st.write(investigation["summary"])
        st.write("**Incident domains:**", ", ".join(investigation["incident_domains"]) or "Unclassified")
        if investigation["evidence"]:
            st.dataframe(pd.DataFrame(investigation["evidence"]), hide_index=True, use_container_width=True)
        else:
            st.warning("No configured evidence pattern matched. RootIQ cannot infer a cause; collect additional logs.")

        st.subheader("Diagnosis")
        st.write(diagnosis["diagnosis"])
        st.write("**Confidence:**", diagnosis["confidence"], "| **Confirmed:** No")
        for cause in diagnosis["possible_causes"]:
            st.markdown("**" + cause["cause"] + "**")
            st.write(cause["explanation"])
            st.write("Evidence references:", ", ".join(cause["evidence_references"]) or "No evidence ID supplied")
        st.write("**Missing information:**")
        for missing in diagnosis.get("missing_information", []):
            st.write("- " + missing)

        st.subheader("Remediation recommendations")
        if recommendation["recommendations"]:
            for item in recommendation["recommendations"]:
                st.markdown("**" + item["metric"] + "**")
                for field in ("action", "risk", "impact", "validation", "rollback"):
                    st.write(field.title() + ": " + item[field])
                st.caption("Evidence: " + ", ".join(item["supporting_evidence"]) + " | Execution allowed: No")
        else:
            st.info(recommendation["message"])

    st.subheader("Human approval")
    for package in result["packages"]:
        approval = package["approval"]
        with st.expander(package["incident_id"] + " — " + approval["decision"], expanded=True):
            if is_approval_pending(approval):
                with st.form("platform_review_" + package["incident_id"]):
                    decision = st.selectbox("Decision", ["Approved", "Rejected", "Needs More Information"], key="platform_decision_" + package["incident_id"])
                    reviewer = st.text_input("Reviewer", key="platform_reviewer_" + package["incident_id"])
                    comment = st.text_area("Comment", key="platform_comment_" + package["incident_id"])
                    submitted = st.form_submit_button("Record decision")
                if submitted:
                    try:
                        submit_approval_decision(approval, decision, reviewer, comment)
                        st.success("Decision recorded. No remediation was executed.")
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
            else:
                st.write("Decision:", approval["decision"])
                st.write("Reviewer:", approval["reviewer"])
                st.write("Comment:", approval.get("review_comment", ""))
            st.caption("Execution allowed: No | Execution status: Not executed")

    st.subheader("Incident package downloads")
    st.download_button("Download approval package JSON", json.dumps(result["packages"], indent=2, default=str), "rootiq_platform_approval.json", "application/json")
    readable = "\n\n".join(generate_human_readable_package(p) for p in result["packages"])
    st.download_button("Download readable approval package", readable, "rootiq_platform_approval.txt", "text/plain")
    st.download_button("Download reasoning trace", json.dumps(result["traces"], indent=2, default=str), "rootiq_platform_reasoning_trace.json", "application/json")
