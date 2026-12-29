# RootIQ – AI-Powered Anomaly Detection

## Project Overview

RootIQ is an AI-powered system designed to monitor system metrics, detect unusual behaviour, investigate anomalies, identify possible root causes, and recommend appropriate remediation actions.

It provides an interactive Streamlit dashboard that helps users understand system health, examine supporting evidence, and review recommendations through a human approval workflow.

## Key Features

- Anomaly Detection: Identifies unusual system behaviour using Isolation Forest and monitoring rules.
- Severity Classification: Classifies detected anomalies as Low, Medium, or High.
- System Monitoring: Collects CPU, memory, disk, response time, and error-rate metrics.
- Anomaly Investigation: Examines detected anomalies and collects supporting evidence.
- Platform Incident Lab: A Streamlit page for manually supplied, sanitized data-platform incident descriptions across pipeline, schema, SQL, API, access, cloud, data-quality and application-defect categories.
- Root Cause Diagnosis: Identifies possible contributing causes based on available evidence.
- Remediation Recommendations: Suggests possible actions to address detected issues.
- Reasoning Traces: Displays the reasoning behind investigation results and recommendations.
- Human Approval Workflow: Allows reviewers to approve or reject proposed recommendations.
- Incident Approval Packages: Generates structured incident reports containing evidence, diagnoses, recommendations, and approval decisions.
- Report Generation: Exports monitoring results in JSON and CSV formats.
- Interactive Dashboard: Displays monitoring results, severity distribution, investigation findings, and approval status.

## Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- Plotly
- Psutil
- Pytest

## Project Structure

RootIQ/
|
|-- agent/
|   |-- investigation_agent.py
|
|-- approval/
|   |-- approval_package.py
|   |-- approval_workflow.py
|
|-- data/
|   |-- system_monitor.py
|
|-- detection/
|   |-- anomaly_detector.py
|   |-- severity_classifier.py
|
|-- diagnosis/
|   |-- root_cause_engine.py
|
|-- reasoning/
|   |-- reasoning_trace.py
|
|-- remediation/
|   |-- recommendation_engine.py
|
|-- reporting/
|   |-- report_generator.py
|   |-- csv_report_generator.py
|
|-- tests/
|
|-- app.py
|-- requirements.txt
|-- README.md
|-- .gitignore

## Monitoring Modes

### 1. Demo Mode

Uses generated sample system metrics to demonstrate anomaly detection, investigation, diagnosis, and recommendation workflows.

### 2. Live System Monitoring

Collects local host CPU, memory and disk snapshots and checks for unusual values and sudden changes. It is not a production data-platform connector.

### 3. Platform Incident Lab

Open the **Platform Incident Lab** page from the Streamlit sidebar. Choose a sample incident or enter a sanitized incident description. RootIQ applies configured phrase matching, generates evidence-linked hypotheses and domain-specific advisory recommendations, and creates an approval package. The initial severity label is heuristic and must be verified by a human reviewer.

## How RootIQ Works

1. Collects system metrics.
2. Detects unusual system behaviour.
3. Classifies anomaly severity.
4. Investigates detected anomalies.
5. Identifies possible root causes.
6. Generates remediation recommendations.
7. Produces reasoning traces explaining the results.
8. Generates incident approval packages.
9. Allows human reviewers to approve or reject recommendations.
10. Generates downloadable JSON and CSV reports.

## Platform Incident Scope and Limitations

- Platform incident inputs are manually supplied demo records; RootIQ does not independently ingest GCP, SQL warehouse, API, ticketing or orchestrator telemetry.
- Phrase matching is a rule-based triage method. It can miss unseen wording and can produce false positives.
- A matched phrase is not proof of a root cause. Confidence labels are heuristic, not calibrated probabilities.
- Timeline and dependency reconstruction require actual timestamped event records and dependency metadata; the demo does not discover dependency graphs.
- Sanitize logs before pasting them. Common secret and email patterns are masked, but this is not a complete data-loss-prevention system.

## Human Approval and Safety

RootIQ follows a human-in-the-loop approach.

- Recommendations are advisory only.
- Human approval is required before any proposed action could be considered.
- Automatic remediation is disabled.
- Execution status is tracked separately from approval decisions.
- Root cause suggestions are hypotheses and are not automatically confirmed.

## Installation

Clone the repository:

git clone https://github.com/sahithikadimpati/RootIQ.git

Navigate to the project directory:

cd RootIQ

Install dependencies:

pip install -r requirements.txt

## Run the Application

python -m streamlit run app.py

Open the local URL displayed in the terminal.

## Run Tests

python -m pytest -v

## Important Notes

- RootIQ is a demonstration and monitoring system, not an autonomous system administration tool.
- Root cause diagnoses depend on available evidence and may have limited confidence.
- Recommendations do not guarantee that a proposed action will resolve an issue.
- Live monitoring collects a batch of system snapshots when requested; it does not run continuously in the background.

## Project Repository

GitHub: https://github.com/sahithikadimpati/RootIQ