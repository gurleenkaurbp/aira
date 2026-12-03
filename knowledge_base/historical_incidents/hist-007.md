# Historical Incident HIST-007: Disk space pressure

Document ID: HIST-007
Document type: historical_incident
Service: inventory-service
Scenario code: DISK_PRESSURE

## Observed symptoms
Disk usage reaches critical threshold

## Investigation notes
Synthetic historical incident for training and demonstration. The service team correlated timestamps, logs, deployment metadata and service health. The scenario category was recorded as: disk pressure.

## Resolution notes
Inspect disk usage, log rotation and temporary files

## Lessons learned
Correlate multiple independent evidence sources. A deployment near the incident start is a lead, not proof of causation. Verify with logs and service metrics before concluding.
