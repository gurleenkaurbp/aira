# AIRA Implementation Plan

## 1. Project objective
Build a locally runnable, demonstrable AI Incident Management and Root Cause Analysis Agent. It accepts an incident description or incident ID, gathers structured operational evidence from PostgreSQL, retrieves relevant runbooks and historical incident narratives using RAG, invokes read-only tools exposed through MCP, and produces an evidence-grounded investigation report.

## 2. University deliverables
1. **Report:** problem, related concepts, dataset collection/synthesis, architecture, model selection, implementation, guardrails, evaluation methodology, results, limitations and future work.
2. **Presentation:** problem statement, proposed approach, detailed solution steps, data preparation, model selection, RAG/MCP/agent workflow, guardrails, evaluation and measured results.
3. **Video (maximum 10 minutes):** narrate the slides and demonstrate the actual application. Every claimed feature must be shown working.

## 3. Seven-day plan

### Day 1 — Environment, database and synthetic data
- Create project repository and Python virtual environment.
- Start PostgreSQL and connect using pgAdmin.
- Execute `db/01_schema.sql`, `db/02_seed_data.sql`, `db/03_views.sql`.
- Validate row counts and inspect `INC-1001`.
- Create FastAPI health endpoint and database connection.
**Exit criteria:** database contains 5 services, 30 deployments, 50 incidents and 500 log records; API can query an incident.

### Day 2 — Knowledge base and RAG
- Review the supplied runbooks and historical incident markdown files.
- Implement ingestion: load documents, attach metadata, chunk, embed and store in Chroma.
- Implement semantic retrieval with top-k and metadata filters.
- Return source document, chunk and relevance score with every retrieved result.
- Test at least 10 questions, including one with no relevant evidence.
**Exit criteria:** RAG returns relevant documents and source references; no-evidence case is handled honestly.

### Day 3 — Read-only MCP tools
- Implement an MCP server with the tools in `contracts/mcp_tools.md`.
- Tools query PostgreSQL using parameterised, read-only SQL.
- Add input validation, limits, timeouts and structured error responses.
- Test each tool independently and through an MCP client.
**Exit criteria:** the agent/client can retrieve incident details, logs, deployment history, service health and similar incidents through MCP.

### Day 4 — Agent orchestration and investigation report
- Implement an explicit investigation state machine rather than an unconstrained autonomous loop.
- Workflow: validate request → authorise → fetch incident → gather logs/deployments/health → retrieve RAG context → form hypotheses → verify each hypothesis against evidence → generate report.
- Keep a maximum tool-call budget and timeout.
- Produce probable cause, evidence, confidence rationale, alternatives, recommended checks and limitations.
**Exit criteria:** `INC-1001` produces an evidence-backed report with source IDs and no fabricated evidence.

### Day 5 — Guardrails and security
- Implement input validation and prompt-injection handling.
- Enforce role-based access for `viewer`, `engineer` and `admin`.
- Keep all operational tools read-only.
- Block requests for secrets, credentials, personal data unrelated to the incident, or destructive actions.
- Validate output claims against gathered evidence IDs.
- Add audit events for tool calls and blocked requests.
**Exit criteria:** demonstrate a permitted investigation, an unauthorised request blocked, a prompt-injection attempt rejected, and a destructive action request refused.

### Day 6 — Evaluation, comparison and UI
- Run the fixed evaluation dataset in `evals/evaluation_cases.jsonl`.
- Compare three modes on the same cases:
  A. LLM-only (no retrieval/tools)
  B. LLM + RAG
  C. Agent + RAG + MCP + evidence verification
- Calculate root-cause exact/normalised match, evidence coverage, retrieval hit@k, tool selection success, unsupported-claim rate, guardrail block rate and latency.
- Build React dashboard: incident list, incident detail, "Investigate" action, live investigation steps and final report.
- Capture actual results; do not pre-fill target numbers as achieved results.
**Exit criteria:** evaluation runner exports CSV/JSON results; dashboard demonstrates the end-to-end workflow.

### Day 7 — Stabilisation and submission
- Re-run tests from a clean start.
- Fix critical defects; freeze dataset, prompts and model versions.
- Prepare report and slides from actual implementation and measured results.
- Record a 9–10 minute video using the slides and live demonstration.
- Include limitations and failure cases.
**Exit criteria:** reproducible local demo, report, slides and video.

## 4. Prioritisation
**Must-have:** PostgreSQL schema and data, RAG, at least 4 MCP tools, deterministic investigation workflow, read-only policy, basic RBAC, guardrail tests, evaluation runner and one polished demo scenario.

**Should-have:** React dashboard, streaming progress, 3-way baseline comparison, audit log.

**Could-have:** Zammad integration, advanced reranker, graph visualisation, Docker Compose, tracing platform. Do not let these delay core deliverables.

## 5. Suggested 10-minute video
- 0:00–0:45 — problem and impact
- 0:45–1:30 — architecture and technologies
- 1:30–2:30 — data sources, synthetic dataset and model choices
- 2:30–5:30 — live demo of incident investigation (INC-1001)
- 5:30–6:30 — RAG citations and MCP tool calls
- 6:30–7:30 — guardrails and role-based access demo
- 7:30–8:45 — evaluation methodology and actual results
- 8:45–9:30 — limitations, lessons and conclusion

## 6. Report structure
1. Abstract
2. Problem statement and objectives
3. Background: LLM, RAG, embeddings, vector search, MCP, agents, guardrails and evaluation
4. Requirements and scope
5. Dataset design and collection/synthesis
6. Architecture and technology selection
7. Implementation details: ingestion, RAG, MCP, orchestration, security
8. Experimental design and evaluation metrics
9. Results (actual measured values only)
10. Failure analysis and limitations
11. Conclusion and future work
12. References and appendices

## 7. Evaluation principles
- Use the same fixed test cases across all three system modes.
- Do not tune prompts on the final test set; keep a small development set separate.
- Report denominator and numerator for every percentage.
- Include failures, unknown/insufficient-evidence cases and security tests.
- Ground-truth root causes are synthetic labels authored before running the model.
- A correct answer must cite evidence IDs that actually exist in the retrieved context.
