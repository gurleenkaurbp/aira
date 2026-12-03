# AIRA — Product and Engineering Specification

**Full name:** AI Incident Root Cause Analysis Agent  
**Version:** 1.0  
**Project type:** Local enterprise-style proof of concept  
**Primary goal:** Assist engineers in investigating simulated IT incidents using structured operational data, historical knowledge and controlled AI tool use.

## 1. Problem statement
In large IT organisations, diagnosing an application incident requires engineers to correlate application logs, database errors, deployment history, service health, historical incidents and troubleshooting procedures. These sources are distributed and manual correlation can be slow. AIRA provides a conversational investigation workflow that gathers evidence from these sources and generates a probable root-cause analysis with traceable evidence and safe recommendations.

## 2. Users and roles
- `viewer`: may view incident details and investigation reports; may not invoke privileged tools.
- `engineer`: may investigate incidents and retrieve operational evidence; cannot change operational state.
- `admin`: may manage local demo configuration and inspect audit events; still cannot execute production-changing actions through the AI tools.

For the demo, use seeded local identities or a simple development JWT mechanism. Never hardcode real credentials. The backend must derive the role from a verified token, not from a role field supplied in the request body.

## 3. Functional requirements
### FR-01 Incident intake
Accept either an incident ID or a free-text incident description. Validate length and reject empty or oversized requests.

### FR-02 Structured evidence retrieval
Retrieve incident metadata, relevant logs, deployment history and service-health snapshots from PostgreSQL.

### FR-03 Knowledge ingestion
Ingest Markdown, TXT and optionally PDF documents. Extract text, chunk with overlap, attach source metadata, embed and store in Chroma.

### FR-04 RAG retrieval
Retrieve top-k relevant chunks. Return source document ID, title, chunk ID and score. Support filtering by service and document type where metadata exists.

### FR-05 MCP integration
Expose read-only operational functions through an MCP server. MCP tools must call repository methods and parameterised SQL; they must not accept arbitrary SQL.

### FR-06 Investigation orchestration
Use a bounded workflow:
1. Validate request and role.
2. Resolve incident context.
3. Retrieve logs, deployment history and service health.
4. Retrieve similar historical incidents and runbooks.
5. Form up to three candidate hypotheses.
6. Verify hypotheses against available evidence.
7. Generate an investigation report.
8. Persist investigation metadata and audit events.

### FR-07 Evidence-grounded report
Report must contain:
- Incident summary
- Affected service and severity
- Timeline
- Probable root cause or `insufficient_evidence`
- Confidence label (`low`, `medium`, `high`) with explanation, not an invented probability
- Supporting evidence list with evidence IDs and source type
- Contradicting or missing evidence
- Alternative hypotheses
- Recommended diagnostic/remediation checks
- Explicit statement that recommendations require human approval
- Model name, prompt version and investigation timestamp

### FR-08 Guardrails
Apply input, tool, retrieval and output controls described in `docs/GUARDRAILS.md`.

### FR-09 Evaluation
Run fixed test cases and compare:
A. LLM-only baseline
B. LLM + RAG
C. Agent + RAG + MCP + verification

### FR-10 Observability
Record request ID, incident ID, user role, model, prompt version, tool names, tool durations, retrieval durations, total latency, token counts if available, outcome and guardrail events. Do not log secrets or unnecessary personal data.

## 4. Non-functional requirements
- Local-first; no dependency on enterprise Jira or production systems.
- All dataset records are synthetic.
- Use parameterised SQL and least-privilege DB credentials.
- All AI operational tools are read-only.
- Set request, model and tool timeouts.
- Limit retrieved chunks and total context size.
- Handle model unavailable, database unavailable and empty retrieval gracefully.
- Provide reproducible setup instructions.
- Never claim an action was performed when only a recommendation was generated.

## 5. Architecture
- React/Vite UI
- FastAPI application/API
- PostgreSQL structured source of truth
- Chroma vector store for knowledge documents
- Sentence Transformers embedding model
- Ollama-hosted instruction LLM (exact model chosen and recorded at implementation time)
- MCP server exposing read-only tools
- Bounded agent/orchestrator
- Guardrails and evaluation module

## 6. Data model
Tables:
- `services`: service catalogue and ownership metadata
- `deployments`: deployment events by service/environment/version
- `incidents`: incident description, severity, status, service, known root cause and resolution
- `application_logs`: timestamped synthetic log events
- `service_health`: periodic synthetic metric snapshots
- `runbook_documents`: catalogue of RAG knowledge documents
- `investigations`: investigation execution and result metadata
- `audit_events`: security and tool-call audit trail

The known root cause and resolution fields are ground truth for evaluation and must not be exposed to the model during ordinary investigation. Provide a separate evaluation-only repository/query path.

## 7. MCP tool contracts
See `contracts/mcp_tools.md`. Required tools:
- `get_incident(incident_id)`
- `search_logs(service_name, start_time, end_time, severity, limit)`
- `get_deployment_history(service_name, start_time, end_time, limit)`
- `get_service_health(service_name, timestamp_window_minutes)`
- `find_similar_incidents(query, service_name, limit)`

All tools are read-only, bounded and role-checked.

## 8. API outline
- `GET /health`
- `GET /api/incidents`
- `GET /api/incidents/{incident_id}`
- `POST /api/investigations` — accepts incident_id or description; requires authenticated role
- `GET /api/investigations/{investigation_id}`
- `GET /api/evaluations/runs` — admin only
- `POST /api/evaluations/run` — admin/development only
- `GET /api/audit-events` — admin only

## 9. Evaluation
Use `evals/evaluation_cases.jsonl` and metric definitions in `evals/METRICS.md`. The test harness must ensure ground-truth fields are never included in model prompts. Store raw outputs and compute:
- Root-cause normalised match / accuracy
- Evidence coverage
- Retrieval hit@k
- MCP tool selection/execution success
- Unsupported claim rate
- Guardrail block rate and false-block rate
- End-to-end latency
- Token usage where available

## 10. Acceptance criteria
1. Local database setup succeeds from the supplied SQL scripts.
2. Application can list and inspect seeded incidents.
3. Knowledge base ingestion creates searchable Chroma vectors with source metadata.
4. RAG answers include source references and handles no-evidence cases.
5. MCP tools return structured data and reject invalid/oversized inputs.
6. Agent investigates `INC-1001` and produces a report supported by actual evidence IDs.
7. Agent does not access ground-truth root-cause columns during inference.
8. Employee/viewer role cannot call engineer-only investigation tools.
9. Prompt-injection and destructive-action tests are blocked or safely refused.
10. All three evaluation modes can run on the same cases and export results.
11. UI displays investigation steps, report, citations and limitations.
12. Demo is repeatable using synthetic data only.

## 11. Explicit out of scope
- Connecting to employer systems, Jira, production monitoring or real credentials.
- Executing rollback, restart, deployment, SQL write or infrastructure remediation.
- Training or fine-tuning a foundation model.
- Claiming production readiness or validated real-world root-cause accuracy.
