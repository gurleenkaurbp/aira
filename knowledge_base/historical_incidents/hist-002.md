# Historical Incident HIST-002: Invalid database configuration

Document ID: HIST-002
Document type: historical_incident
Service: customer-service
Scenario code: BAD_CONFIG

## Observed symptoms
Datasource URL or credential reference is invalid after deployment

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: invalid datasource configuration.

## Resolution notes
Compare deployment configuration with last known-good version; verify secret reference without exposing secret

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
