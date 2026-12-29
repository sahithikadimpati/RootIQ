# RootIQ — Usage Declaration

## Runtime and libraries
- Python (development environment: Python 3.12.7)
- Streamlit for the user interface
- pandas and NumPy for tabular data
- scikit-learn Isolation Forest: 100 estimators, contamination 0.10, random_state 42
- Plotly for charts
- psutil for read-only local CPU, memory and disk snapshots
- pytest for automated tests

## Models and external services
- No external generative-AI model or LLM API is called by the reviewed application code.
- No LLM tokens are consumed.
- No production GCP, SQL warehouse, data pipeline or API connector is currently implemented.
- GitHub hosts the source repository; it is not called by the running application.

## Prompts, tools and configuration
- External LLM prompts: none.
- External LLM tool calls: zero.
- Demo data seed: 42.
- Isolation Forest random_state: 42.
- Detection thresholds and incident phrase patterns are maintained in source code.
- The incident matcher is rule-based, not an LLM agent.

## Submission accuracy
Do not claim production platform integration unless a real read-only connector is added, configured and demonstrated. Record exact installed package versions from the final environment using `python -m pip freeze` if the event requires them.
