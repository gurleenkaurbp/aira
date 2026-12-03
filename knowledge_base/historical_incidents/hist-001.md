# Historical Incident HIST-001: Database connection pool exhaustion

Document ID: HIST-001
Document type: historical_incident
Service: customer-service
Scenario code: DB_POOL_EXHAUSTION

## Observed symptoms
Hikari pool reaches maximum; acquisition timeout

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: database pool exhaustion.

## Resolution notes
Inspect connection leaks, pool sizing and slow queries; human approval required for config changes

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
