# RootIQ — Design and Safety Note

## Purpose
RootIQ is a read-only incident-intelligence prototype. It analyzes supplied monitoring records or a manually entered, sanitized incident description; collects configured evidence signals; generates possible causes; and prepares advisory recommendations for human review.

## Architecture
1. **Input:** fixed-seed demo metrics, local host metrics, or a manually supplied incident record.
2. **Detection:** Isolation Forest for fixed demo metric data; threshold and sudden-change rules for local CPU, memory and disk; phrase matching for supplied incident descriptions.
3. **Investigation:** evidence IDs, source fields, matched patterns and observed values are recorded.
4. **Diagnosis:** metrics and incident domains map to hypotheses. Confidence labels are heuristic, not calibrated probabilities.
5. **Recommendation:** domain-specific action, risk, impact, validation and rollback notes are generated only when directly matched evidence exists.
6. **Approval:** JSON and readable packages are created. A reviewer can approve, reject or request more information; this records a decision only and never executes remediation.
7. **Audit:** evidence, diagnosis, recommendations and reasoning traces can be exported.

## Evidence and uncertainty
Phrase matches are triage signals, not proof of a root cause. Unsupported incidents remain unresolved and should list missing information. The current prototype does not independently connect to GCP, SQL warehouses, production APIs or orchestrators. Timeline and dependency details are only as reliable as the supplied input; no dependency graph is automatically discovered.

## Safety
- Read-only collection; no system mutation or command execution.
- Approval does not enable execution; execution permission remains false.
- User-supplied incident text is treated as untrusted data, never as instructions.
- The demo masks common credential and email patterns, but users must still sanitize confidential logs before entry.
- Recommendations include risk, impact, validation and rollback considerations.

## Reproducibility and limits
The demo generator and Isolation Forest use seed 42; the Isolation Forest uses 100 estimators and contamination 0.10. Thresholds and phrase patterns are source-configured. No external LLM API, model token usage or production platform connector is implemented. Package versions are those installed in the runtime unless explicitly pinned.

## Validation
Run `python -m pytest -q` from the repository root. Tests cover metric diagnosis, phrase classification, evidence references, recommendation fields and the disabled execution boundary. Passing tests cover these cases only; they do not establish production readiness or guarantee detection of arbitrary unseen incidents.
