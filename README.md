
# RootIQ – AI-Powered Anomaly Detection

## Project Overview

RootIQ is an AI-powered anomaly detection system designed to monitor system metrics, identify unusual behaviour, investigate detected anomalies, and suggest possible root causes.

It provides a dashboard for monitoring system health and understanding unusual system activity.

## Key Features

- **Anomaly Detection:** Identifies unusual system behaviour.
- **Severity Classification:** Classifies anomalies as Low, Medium, or High.
- **Investigation:** Examines anomalies and their supporting evidence.
- **Root Cause Diagnosis:** Suggests possible causes based on detected evidence.
- **System Monitoring:** Collects CPU, memory, and disk usage.
- **Dashboard:** Displays monitoring results using Streamlit.
- **Report Generation:** Exports reports in JSON and CSV formats.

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

```text
RootIQ/
│
├── agent/
│   └── investigation_agent.py
│
├── data/
│   └── system_monitor.py
│
├── detection/
│   ├── anomaly_detector.py
│   └── severity_classifier.py
│
├── diagnosis/
│   └── root_cause_engine.py
│
├── reporting/
│   ├── report_generator.py
│   └── csv_report_generator.py
│
├── tests/
│
├── app.py
└── requirements.txt
```

## Monitoring Modes

### 1. Demo Mode
Uses sample system metrics and Isolation Forest to demonstrate anomaly detection.

### 2. Live System Monitoring
Collects real-time system metric snapshots and checks for unusual values and sudden changes.

## How RootIQ Works

1. Collects system metrics.
2. Detects unusual behaviour.
3. Classifies anomaly severity.
4. Investigates detected anomalies.
5. Identifies possible root causes.
6. Generates downloadable reports.

## Installation

Clone or download the project.

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

## Run Tests

```bash
python -m pytest -v
```

## Important Note

RootIQ provides possible root cause suggestions based on available evidence. These suggestions are not confirmed diagnoses.

Severity thresholds and confidence labels are rule-based and intended for demonstration.

Live monitoring collects a batch of system snapshots when requested. It does not run continuously in the background.
