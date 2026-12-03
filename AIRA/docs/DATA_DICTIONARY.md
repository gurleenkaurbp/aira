# Data Dictionary

## services
Service catalogue. Primary key: `service_name`.

## deployments
Synthetic deployment events. Primary key: `deployment_id`; FK to services. Deployment history is available to inference.

## incidents
Incident metadata. Primary key: `incident_id`. `known_root_cause` and `resolution_summary` are evaluation ground truth and MUST NOT be selected by inference queries or exposed through MCP tools.

## application_logs
Synthetic timestamped logs. Each row has a `log_id`, optional `incident_id`, service, level, message and trace ID.

## service_health
Synthetic periodic metrics: CPU, memory, error rate, p95 latency, DB pool utilisation and availability.

## runbook_documents
Document catalogue for the RAG corpus. The source files are Markdown under `knowledge_base/`.

## investigations
Stores execution metadata and result JSON. Avoid storing secrets or raw sensitive prompts.

## audit_events
Records security decisions and tool execution metadata. Redact sensitive arguments.
