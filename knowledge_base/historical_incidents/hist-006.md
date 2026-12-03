# Historical Incident HIST-006: HTTP worker thread saturation

Document ID: HIST-006
Document type: historical_incident
Service: order-service
Scenario code: THREAD_POOL_SATURATION

## Observed symptoms
Request queue grows and thread pool is exhausted

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: thread pool saturation.

## Resolution notes
Inspect thread pool metrics and blocked calls

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
