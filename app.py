import json

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from detection.anomaly_detector import (
    detect_anomalies,
    detect_live_anomalies
)
from detection.severity_classifier import classify_anomaly_severity
from agent.investigation_agent import investigate_anomalies
from diagnosis.root_cause_engine import diagnose_root_cause
from reporting.report_generator import generate_report
from reporting.csv_report_generator import generate_csv_report
from data.system_monitor import collect_monitoring_history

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


st.set_page_config(
    page_title="RootIQ",
    page_icon="🔍",
    layout="wide"
)

# Project Header
st.title("RootIQ – AI-Powered Anomaly Detection")

st.caption(
    "An intelligent system for detecting unusual system behaviour, "
    "investigating anomalies, and identifying possible root causes."
)

# About RootIQ
with st.expander("About RootIQ", expanded=False):

    st.markdown("""
    ### Project Overview

    RootIQ is an AI-powered anomaly detection system designed
    to monitor system metrics and identify unusual behaviour.

    ### Key Features

    - **Anomaly Detection:** Identifies unusual system activity.
    - **Severity Classification:** Classifies anomalies as Low,
      Medium, or High.
    - **Investigation:** Examines detected anomalies and supporting evidence.
    - **Root Cause Diagnosis:** Suggests possible contributing causes.
    - **Report Generation:** Exports monitoring and diagnosis reports
      in JSON and CSV formats.

    ### Technologies Used

    - Python
    - Streamlit
    - Pandas and NumPy
    - Scikit-learn
    - Plotly
    - Psutil

    ### Monitoring Modes

    - **Demo Mode:** Uses sample data to demonstrate anomaly detection.
    - **Live System Monitoring:** Collects actual system metrics.

    ### How RootIQ Works

    1. Collects system metrics.
    2. Detects unusual behaviour.
    3. Classifies anomaly severity.
    4. Investigates supporting evidence.
    5. Suggests possible root causes.
    6. Generates downloadable reports.

    Note: Suggested root causes are hypotheses and are not
    automatically confirmed.
    """)


# Monitoring Mode
monitoring_mode = st.selectbox(
    "Select Monitoring Mode",
    ["Demo Mode", "Live System Monitoring"]
)


@st.cache_data
def generate_sample_data():

    np.random.seed(42)

    rows = 100

    data = pd.DataFrame({
        "cpu_usage": np.random.uniform(20, 75, rows),
        "memory_usage": np.random.uniform(30, 80, rows),
        "disk_usage": np.random.uniform(20, 85, rows),
        "response_time": np.random.uniform(100, 800, rows),
        "error_rate": np.random.uniform(0, 4, rows)
    })

    data.loc[[10, 25, 60], "cpu_usage"] = [95, 98, 92]
    data.loc[[15, 45], "memory_usage"] = [96, 94]
    data.loc[[30, 75], "response_time"] = [1500, 1800]
    data.loc[[20, 80], "error_rate"] = [8, 9]

    return data


# Run Anomaly Detection
if st.button("Run anomaly detection", type="primary"):

    try:

        with st.spinner("Collecting and analyzing system metrics..."):

            if monitoring_mode == "Demo Mode":

                data = generate_sample_data()
                results = detect_anomalies(data)

            else:

                history = collect_monitoring_history(
                    samples=5,
                    interval=1
                )

                data = pd.DataFrame(history)
                results = detect_live_anomalies(data)

            results = classify_anomaly_severity(results)

            investigations = investigate_anomalies(results)

            diagnoses = diagnose_root_cause(investigations)

            recommendations = generate_recommendations(
                investigations,
                diagnoses
            )

            reasoning_traces = generate_reasoning_trace(
                investigations,
                diagnoses,
                recommendations
            )

            approval_packages = generate_approval_package(
                investigations,
                diagnoses,
                recommendations,
                reasoning_traces
            )

            report = generate_report(
                investigations,
                diagnoses
            )

            st.session_state["results"] = results
            st.session_state["report"] = report
            st.session_state["recommendations"] = recommendations
            st.session_state["reasoning_traces"] = reasoning_traces
            st.session_state["approval_packages"] = approval_packages
            st.session_state["selected_mode"] = monitoring_mode

            st.session_state.pop("monitoring_error", None)

    except Exception as error:

        st.session_state["monitoring_error"] = str(error)

        st.session_state.pop("results", None)
        st.session_state.pop("report", None)
        st.session_state.pop("recommendations", None)
        st.session_state.pop("reasoning_traces", None)
        st.session_state.pop("approval_packages", None)
        st.session_state.pop("selected_mode", None)


# Display Dashboard
if "monitoring_error" in st.session_state:

    st.error(
        f"Monitoring failed: {st.session_state['monitoring_error']}"
    )

elif "results" in st.session_state:

    results = st.session_state["results"]
    report = st.session_state["report"]
    recommendations = st.session_state.get("recommendations", [])
    reasoning_traces = st.session_state.get("reasoning_traces", [])
    approval_packages = st.session_state.get("approval_packages", [])
    selected_mode = st.session_state["selected_mode"]

    st.write(f"Monitoring mode: {selected_mode}")

    total = len(results)
    anomaly_count = int(results["anomaly"].sum())

    # Summary Metrics
    col1, col2, col3 = st.columns(3)

    col1.metric("Total records", total)
    col2.metric("Anomalies detected", anomaly_count)
    col3.metric("Normal records", total - anomaly_count)

    # Severity Summary
    st.subheader("Anomaly Severity Summary")

    severity_counts = (
        results.loc[results["anomaly"], "severity"]
        .value_counts()
        .reindex(["High", "Medium", "Low"], fill_value=0)
    )

    severity1, severity2, severity3 = st.columns(3)

    severity1.metric("High Severity", int(severity_counts["High"]))
    severity2.metric("Medium Severity", int(severity_counts["Medium"]))
    severity3.metric("Low Severity", int(severity_counts["Low"]))

    # Severity Distribution
    st.subheader("Severity Distribution")

    if anomaly_count > 0:

        severity_chart_data = pd.DataFrame({
            "Severity": severity_counts.index,
            "Count": severity_counts.values
        })

        severity_chart = px.pie(
            severity_chart_data,
            names="Severity",
            values="Count",
            title="Distribution of Detected Anomalies",
            color="Severity",
            color_discrete_map={
                "High": "#DC2626",
                "Medium": "#F59E0B",
                "Low": "#16A34A"
            },
            hole=0.4
        )

        severity_chart.update_traces(
            textposition="inside",
            textinfo="label+percent+value"
        )

        st.plotly_chart(severity_chart, width="stretch")

    else:

        st.info("No anomalies available for severity visualization.")

    # Live System Health
    st.subheader("Live System Health")

    if selected_mode == "Live System Monitoring":

        latest = results.iloc[-1]

        cpu = float(latest["cpu_usage"])
        memory = float(latest["memory_usage"])
        disk = float(latest["disk_usage"])

        health1, health2, health3 = st.columns(3)

        with health1:

            st.metric(
                "CPU Usage",
                f"{cpu:.1f}%",
                "High" if cpu > 85 else "Normal"
            )

            st.progress(min(max(cpu / 100, 0.0), 1.0))

        with health2:

            st.metric(
                "Memory Usage",
                f"{memory:.1f}%",
                "High" if memory > 85 else "Normal"
            )

            st.progress(min(max(memory / 100, 0.0), 1.0))

        with health3:

            st.metric(
                "Disk Usage",
                f"{disk:.1f}%",
                "High" if disk > 90 else "Normal"
            )

            st.progress(min(max(disk / 100, 0.0), 1.0))

    else:

        st.info(
            "Select Live System Monitoring to view live system health."
        )

    # System Metrics
    st.subheader("System Metrics")

    available_metrics = [
        "cpu_usage",
        "memory_usage",
        "disk_usage"
    ]

    if selected_mode == "Demo Mode":

        available_metrics.extend([
            "response_time",
            "error_rate"
        ])

    metric = st.selectbox("Choose a metric", available_metrics)

    if selected_mode == "Live System Monitoring":

        chart = px.line(
            results,
            x="timestamp",
            y=metric,
            markers=True,
            title=f"{metric.replace('_', ' ').title()} Over Time"
        )

    else:

        chart = px.line(
            results,
            y=metric,
            title=f"{metric.replace('_', ' ').title()} Over Records"
        )

    st.plotly_chart(chart, width="stretch")

    # Monitoring History
    st.subheader("Monitoring History")

    history_table = results.reset_index(drop=True).copy()

    history_table.insert(0, "record", range(1, len(history_table) + 1))

    history_table["status"] = history_table["anomaly"].map({
        True: "Anomaly",
        False: "Normal"
    })

    if "findings" not in history_table.columns:

        history_table["findings"] = history_table["anomaly"].map({
            True: "Statistical outlier detected; review required.",
            False: "No anomaly detected."
        })

    else:

        history_table["findings"] = history_table["findings"].replace(
            "",
            "No configured threshold or sudden-change rule triggered."
        )

    display_columns = ["record"]

    if "timestamp" in history_table.columns:
        display_columns.append("timestamp")

    display_columns.extend([
        "cpu_usage",
        "memory_usage",
        "disk_usage"
    ])

    if selected_mode == "Demo Mode":

        display_columns.extend([
            "response_time",
            "error_rate"
        ])

    display_columns.extend([
        "status",
        "severity",
        "severity_reason",
        "findings"
    ])

    st.dataframe(
        history_table[display_columns],
        width="stretch",
        hide_index=True
    )

    # Detected Anomalies
    st.subheader("Detected Anomalies")

    anomaly_results = results[results["anomaly"]]

    if anomaly_results.empty:

        st.success("No anomalies detected in the collected records.")

    else:

        st.dataframe(anomaly_results, width="stretch")

    # Investigation Results
    st.subheader("Investigation Results")

    if report["investigations"]:

        for investigation in report["investigations"]:

            record_index = investigation["record"]
            record_number = record_index + 1
            severity = results.loc[record_index, "severity"]

            with st.expander(
                f"Record {record_number} – {severity} Severity – "
                f"{investigation['status']}"
            ):

                # Investigation Summary
                st.write("**Investigation Summary:**")

                st.info(
                    investigation.get(
                        "summary",
                        "No investigation summary available."
                    )
                )

                # Abnormal Metrics
                st.write("**Abnormal Metrics:**")

                if investigation["abnormal_metrics"]:

                    for abnormal_metric in investigation["abnormal_metrics"]:

                        st.write(
                            f"- {abnormal_metric.replace('_', ' ').title()}"
                        )

                else:

                    st.info("No abnormal metrics identified.")

                # Evidence Count
                st.write(
                    f"**Total supporting evidence:** "
                    f"{investigation['evidence_count']}"
                )

                # Supporting Evidence
                st.write("**Supporting Evidence:**")

                if investigation["evidence"]:

                    for item in investigation["evidence"]:

                        st.markdown(
                            f"- {item.get('finding', 'Evidence recorded')}"
                        )

                        if "observed_value" in item:

                            st.caption(
                                f"Observed value: {item['observed_value']} "
                                f"| Threshold: "
                                f"{item.get('threshold', 'Not applicable')}"
                            )

                        if item.get("evidence_type"):

                            st.caption(
                                f"Evidence type: "
                                f"{item['evidence_type'].replace('_', ' ').title()}"
                            )

                else:

                    st.warning(
                        "No supporting evidence available. "
                        "Further investigation is required."
                    )

    else:

        st.info("No anomalies require investigation.")

    # Root Cause Diagnosis
    st.subheader("Root Cause Diagnosis")

    if report["diagnoses"]:

        for diagnosis in report["diagnoses"]:

            record_index = diagnosis["record"]
            record_number = record_index + 1
            severity = results.loc[record_index, "severity"]

            with st.expander(
                f"Record {record_number} – {severity} Severity – "
                f"{diagnosis['confidence']} confidence"
            ):

                st.write(f"**Diagnosis:** {diagnosis['diagnosis']}")

                st.write(f"**Confidence:** {diagnosis['confidence']}")

                st.warning(
                    "Possible causes are hypotheses, not confirmed root causes."
                )

                if diagnosis["possible_causes"]:

                    st.write("**Possible Contributing Causes:**")

                    for cause_number, cause in enumerate(
                        diagnosis["possible_causes"],
                        start=1
                    ):

                        st.markdown(
                            f"**{cause_number}. {cause['cause']}**"
                        )

                        st.write(
                            f"**Explanation:** "
                            f"{cause.get('explanation', 'No explanation available.')}"
                        )

                        st.caption(
                            f"Supporting metric: {cause['supporting_metric']}"
                        )

                        supporting_evidence = cause.get(
                            "supporting_evidence",
                            []
                        )

                        if supporting_evidence:

                            st.write("Supporting evidence:")

                            for item in supporting_evidence:

                                finding = item.get("finding")

                                if finding:
                                    st.write(f"- {finding}")

                                if "observed_value" in item:

                                    st.caption(
                                        f"Observed value: {item['observed_value']} "
                                        f"| Threshold: "
                                        f"{item.get('threshold', 'Not applicable')}"
                                    )

                        else:

                            st.caption(
                                "No direct supporting evidence was attached."
                            )

                        st.divider()

                else:

                    st.info(
                        "Insufficient evidence to suggest a possible cause."
                    )

                st.write(
                    "**Confirmation Status:** "
                    + (
                        "Confirmed"
                        if diagnosis.get("confirmed", False)
                        else "Not confirmed"
                    )
                )

    else:

        st.info("No root cause diagnosis is required.")

    # Level 2: Remediation Recommendations
    st.divider()
    st.header("Remediation Recommendations")

    st.caption(
        "Recommendations are advisory only. RootIQ does not modify "
        "applications, configurations, infrastructure, or data."
    )

    if recommendations:

        for item in recommendations:

            record_number = item["record"] + 1

            with st.expander(
                f"Record {record_number} – {item['status']}"
            ):

                st.write(item.get("message", ""))

                if item.get("recommendations"):

                    for number, recommendation in enumerate(
                        item["recommendations"],
                        start=1
                    ):

                        st.markdown(
                            f"**Recommendation {number}: "
                            f"{recommendation['metric']}**"
                        )

                        st.write(
                            f"**Suggested action:** {recommendation['action']}"
                        )

                        st.write(
                            f"**Risk:** {recommendation['risk']}"
                        )

                        st.write(
                            f"**Potential impact:** {recommendation['impact']}"
                        )

                        st.write(
                            f"**Validation:** {recommendation['validation']}"
                        )

                        st.write(
                            f"**Rollback:** {recommendation['rollback']}"
                        )

                        st.caption(
                            "Evidence references: "
                            + ", ".join(
                                recommendation["supporting_evidence"]
                            )
                        )

                        st.caption(
                            "Execution allowed: No | "
                            "Root cause confirmed: No"
                        )

                        st.divider()

                else:

                    st.info(
                        "No change recommendation is provided because "
                        "the available evidence is insufficient."
                    )

    else:

        st.info("No remediation recommendations are available.")

    # Investigation Reasoning Traces
    st.header("Investigation Reasoning Traces")

    if reasoning_traces:

        for trace in reasoning_traces:

            with st.expander(
                f"Reasoning trace – Record {trace['record'] + 1}"
            ):

                for step in trace["steps"]:

                    st.markdown(f"**{step['stage']}**")
                    st.write(step["result"])

                    if "confidence" in step:

                        st.caption(
                            f"Confidence: {step['confidence']} | "
                            f"Confirmed: No"
                        )

                st.write("**Evidence trace**")

                if trace["evidence"]:

                    st.dataframe(
                        pd.DataFrame(trace["evidence"]),
                        width="stretch",
                        hide_index=True
                    )

                else:

                    st.info("No evidence was collected.")

                st.write("**Missing information**")

                if trace["missing_information"]:

                    for missing in trace["missing_information"]:

                        st.write(f"- {missing}")

                else:

                    st.write(
                        "No additional missing information was recorded."
                    )

    # Human Approval Gate
    st.header("Human Approval Gate")

    st.warning(
        "This is a review-only gate. Selecting Approved records an engineer's "
        "decision; it does not execute or apply any remediation."
    )

    if approval_packages:

        for package in approval_packages:

            approval = package["approval"]
            incident_id = package["incident_id"]

            with st.expander(
                f"{incident_id} – Approval: {approval['decision']}",
                expanded=True
            ):

                st.write(package["incident_summary"])

                st.write(
                    f"Recommendation status: "
                    f"{package['recommendation_status']}"
                )

                if is_approval_pending(approval):

                    with st.form(key=f"approval_form_{incident_id}"):

                        decision = st.selectbox(
                            "Human review decision",
                            [
                                "Approved",
                                "Rejected",
                                "Needs More Information"
                            ],
                            key=f"decision_{incident_id}"
                        )

                        reviewer = st.text_input(
                            "Reviewer name",
                            key=f"reviewer_{incident_id}"
                        )

                        comment = st.text_area(
                            "Review comment",
                            key=f"comment_{incident_id}"
                        )

                        submitted = st.form_submit_button(
                            "Submit review decision"
                        )

                    if submitted:

                        try:

                            submit_approval_decision(
                                approval,
                                decision,
                                reviewer,
                                comment
                            )

                            st.session_state["approval_packages"] = approval_packages

                            st.success(
                                f"Decision recorded for {incident_id}. "
                                "No remediation was executed."
                            )

                            st.rerun()

                        except ValueError as error:

                            st.error(str(error))

                else:

                    st.write(f"**Decision:** {approval['decision']}")
                    st.write(f"**Reviewer:** {approval['reviewer']}")

                    st.write(
                        f"**Review comment:** "
                        f"{approval.get('review_comment', '') or 'None'}"
                    )

                st.caption(
                    f"Execution status: {approval['execution_status']} | "
                    "Execution allowed: No"
                )

    # Download Approval Packages
    st.header("Approval Package Downloads")

    if approval_packages:

        packages_json = json.dumps(
            approval_packages,
            indent=4,
            default=str
        )

        readable_packages = "\n\n" + (
            "\n\n" + "=" * 60 + "\n\n"
        ).join(
            generate_human_readable_package(package)
            for package in approval_packages
        )

        package_col1, package_col2 = st.columns(2)

        with package_col1:

            st.download_button(
                "Download Approval Packages (JSON)",
                data=packages_json,
                file_name="rootiq_approval_packages.json",
                mime="application/json",
                width="stretch"
            )

        with package_col2:

            st.download_button(
                "Download Human-Readable Approval Packages",
                data=readable_packages,
                file_name="rootiq_approval_packages.txt",
                mime="text/plain",
                width="stretch"
            )

    else:

        st.info("No approval packages are available.")

    # Download Reports
    st.subheader("Download Reports")

    report_json = json.dumps(
        report,
        indent=4,
        default=str
    )

    report_csv = generate_csv_report(results)

    download1, download2 = st.columns(2)

    with download1:

        st.download_button(
            "Download JSON Report",
            data=report_json,
            file_name="rootiq_report.json",
            mime="application/json",
            width="stretch"
        )

    with download2:

        st.download_button(
            "Download CSV Report",
            data=report_csv,
            file_name="rootiq_monitoring_report.csv",
            mime="text/csv",
            width="stretch"
        )

else:

    st.write("Click **Run anomaly detection** to start the analysis.")