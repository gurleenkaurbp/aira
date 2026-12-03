# Historical Incident HIST-003: Kafka consumer lag

Document ID: HIST-003
Document type: historical_incident
Service: notification-service
Scenario code: KAFKA_LAG

## Observed symptoms
Consumer lag rises and messages are delayed

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: kafka consumer lag.

## Resolution notes
Inspect consumer health, broker connectivity and processing exceptions

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
