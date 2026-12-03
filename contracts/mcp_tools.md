# MCP Tool Contracts

All tools are read-only and backed by PostgreSQL repository functions. Do not expose arbitrary SQL.

## Common rules
- Require authenticated user context and role `engineer` or `admin` for investigation tools.
- Validate all arguments.
- Apply hard result limits and query timeouts.
- Return JSON-serialisable structured objects.
- Redact secrets and unnecessary personal data.
- Audit every invocation.

## 1. get_incident
Input:
```json
{"incident_id":"INC-1001"}
```
Returns: incident ID, title, description, severity, status, service name, environment, opened timestamp, updated timestamp. Must exclude `known_root_cause` and `resolution_summary` during normal inference.

## 2. search_logs
Input:
```json
{"service_name":"customer-service","start_time":"2026-10-01T09:00:00Z","end_time":"2026-10-01T12:00:00Z","severity":"ERROR","limit":50}
```
Returns: log ID, timestamp, service, level, logger, message, trace ID. Max limit 100.

## 3. get_deployment_history
Input:
```json
{"service_name":"customer-service","start_time":"2026-10-01T00:00:00Z","end_time":"2026-10-02T00:00:00Z","limit":20}
```
Returns: deployment ID, service, version, environment, deployed_at, status, change summary. Max limit 50.

## 4. get_service_health
Input:
```json
{"service_name":"customer-service","timestamp_window_minutes":120}
```
Returns recent CPU, memory, error rate, request latency, database pool utilisation and availability snapshots. Window maximum 1440 minutes.

## 5. find_similar_incidents
Input:
```json
{"query":"HTTP 500 database connection timeout after deployment","service_name":"customer-service","limit":5}
```
Returns similar historical incident metadata and similarity score. Exclude ground-truth cause/resolution from the model-facing response; retrieve narratives through RAG separately. Max limit 10.

## Error shape
```json
{"ok":false,"error":{"code":"INVALID_ARGUMENT","message":"limit must be between 1 and 100"}}
```
