# Historical Incident HIST-004: Memory pressure / repeated GC

Document ID: HIST-004
Document type: historical_incident
Service: order-service
Scenario code: MEMORY_PRESSURE

## Observed symptoms
Heap usage and GC pause time increase

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: memory pressure.

## Resolution notes
Inspect heap profile, recent changes and memory limits

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
