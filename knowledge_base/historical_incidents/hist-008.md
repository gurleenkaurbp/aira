# Historical Incident HIST-008: TLS certificate validation failure

Document ID: HIST-008
Document type: historical_incident
Service: payment-service
Scenario code: CERT_EXPIRY

## Observed symptoms
TLS handshake fails due to certificate validity/trust issue

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: TLS certificate validation failure.

## Resolution notes
Inspect certificate expiry and trust chain; do not expose private keys

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
