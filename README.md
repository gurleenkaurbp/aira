# AIRA — AI Incident Root Cause Analysis Agent

A local, synthetic-data proof of concept for incident investigation using PostgreSQL, RAG, an MCP tool server, an LLM orchestrator, guardrails and evaluations.

## Important scope and safety
- All records and incidents are synthetic.
- PostgreSQL is the source of truth for structured operational data.
- Chroma is intended for semantic retrieval of runbooks and historical incident narratives.
- The agent is read-only: it may recommend remediation, but must not execute restarts, rollbacks, configuration changes, SQL writes, or other production-changing actions.
- The included SQL is intended for a local development database only.

## Quick start for the data
1. Create a PostgreSQL database, e.g. `aira`.
2. Run `db/01_schema.sql`.
3. Run `db/02_seed_data.sql`.
4. Run `db/03_views.sql`.
5. Inspect tables in pgAdmin.

Example using psql:
```bash
createdb aira
psql -d aira -f db/01_schema.sql
psql -d aira -f db/02_seed_data.sql
psql -d aira -f db/03_views.sql
```

The SQL seed contains 5 services, 30 deployments, 50 incidents, and 500 application log records.

## Starter bundle contents
- `SPEC.md`: build specification for GitHub Copilot or an AI coding assistant.
- `IMPLEMENTATION_PLAN.md`: seven-day execution plan and deliverables.
- `db/`: executable PostgreSQL schema, seed data and views.
- `data/`: CSV copies of the synthetic operational data.
- `knowledge_base/`: runbooks and historical incident narratives for RAG ingestion.
- `evals/`: ground-truth evaluation cases and metric definitions.
- `contracts/`: MCP tool contracts and API outline.
- `prompts/`: system prompt and investigation prompt.

## Recommended implementation stack
- Python 3.11+
- FastAPI
- PostgreSQL 15+
- pgAdmin (database administration)
- ChromaDB
- Sentence Transformers embeddings (e.g. `all-MiniLM-L6-v2`)
- Ollama local LLM (select an installed instruction model; record exact model/tag in the report)
- MCP Python SDK
- React + Vite
- pytest

Model names and versions must be recorded from the actual environment. Do not claim a model was used unless it was run.

## Suggested repository layout for the application
```text
aira/
  backend/
    app/
      api/              # FastAPI routes
      core/             # settings, logging, security
      db/               # SQLAlchemy models, repositories
      rag/              # ingestion, chunking, retrieval
      agent/            # orchestration and investigation state machine
      mcp_server/       # MCP tools backed by read-only repositories
      guardrails/       # input/output validation, policy checks
      evals/            # evaluation runner and metric calculations
  frontend/
  db/
  data/
  knowledge_base/
  evals/
  docs/
```

## Demo scenario
Use incident `INC-1001` ("Customer Order API returns HTTP 500 after deployment 2.4.1"). The agent should retrieve relevant deployment, log, service-health and historical incident evidence, then produce a cautious probable-root-cause report with citations to evidence IDs.

## Reproducibility
Keep a record of:
- OS and runtime versions
- exact LLM and embedding model names/versions
- prompt version/hash
- dataset version
- vector collection configuration
- evaluation dataset version and results
- test date and run configuration
