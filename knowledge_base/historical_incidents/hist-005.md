# Historical Incident HIST-005: Upstream dependency timeout

Document ID: HIST-005
Document type: historical_incident
Service: payment-service
Scenario code: UPSTREAM_TIMEOUT

## Observed symptoms
Requests to dependent service exceed timeout

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: upstream dependency timeout.

## Resolution notes
Check dependency health, timeout settings and trace IDs

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
