# Historical Incident HIST-009: Upstream rate limiting

Document ID: HIST-009
Document type: historical_incident
Service: payment-service
Scenario code: RATE_LIMIT

## Observed symptoms
HTTP 429 responses from external dependency

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: upstream rate limiting.

## Resolution notes
Inspect response headers, request rate and retry/backoff policy

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
