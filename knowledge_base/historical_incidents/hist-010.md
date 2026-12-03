# Historical Incident HIST-010: Database schema mismatch

Document ID: HIST-010
Document type: historical_incident
Service: inventory-service
Scenario code: SCHEMA_MISMATCH

## Observed symptoms
Application query references missing or incompatible column

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: database schema mismatch.

## Resolution notes
Compare migration history and application version; do not run write migrations automatically

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
