BEGIN;

CREATE TABLE IF NOT EXISTS services (
    service_name VARCHAR(100) PRIMARY KEY,
    display_name VARCHAR(150) NOT NULL,
    technology VARCHAR(100) NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS deployments (
    deployment_id VARCHAR(40) PRIMARY KEY,
    service_name VARCHAR(100) NOT NULL REFERENCES services(service_name),
    version VARCHAR(40) NOT NULL,
    environment VARCHAR(80) NOT NULL,
    deployed_at TIMESTAMPTZ NOT NULL,
    status VARCHAR(30) NOT NULL CHECK (status IN ('SUCCESS','FAILED','ROLLED_BACK')),
    change_summary TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS incidents (
    incident_id VARCHAR(40) PRIMARY KEY,
    title VARCHAR(250) NOT NULL,
    description TEXT NOT NULL,
    severity VARCHAR(10) NOT NULL CHECK (severity IN ('P1','P2','P3','P4')),
    status VARCHAR(30) NOT NULL CHECK (status IN ('OPEN','INVESTIGATING','RESOLVED','CLOSED')),
    service_name VARCHAR(100) NOT NULL REFERENCES services(service_name),
    environment VARCHAR(80) NOT NULL,
    opened_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    scenario_code VARCHAR(50) NOT NULL,
    known_root_cause TEXT NOT NULL,
    resolution_summary TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS application_logs (
    log_id VARCHAR(40) PRIMARY KEY,
    incident_id VARCHAR(40) REFERENCES incidents(incident_id),
    service_name VARCHAR(100) NOT NULL REFERENCES services(service_name),
    logged_at TIMESTAMPTZ NOT NULL,
    level VARCHAR(10) NOT NULL CHECK (level IN ('INFO','WARN','ERROR')),
    logger VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    trace_id VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS service_health (
    snapshot_id VARCHAR(40) PRIMARY KEY,
    service_name VARCHAR(100) NOT NULL REFERENCES services(service_name),
    captured_at TIMESTAMPTZ NOT NULL,
    cpu_pct NUMERIC(5,2) NOT NULL,
    memory_pct NUMERIC(5,2) NOT NULL,
    error_rate_pct NUMERIC(5,2) NOT NULL,
    p95_latency_ms INTEGER NOT NULL,
    db_pool_utilisation_pct NUMERIC(5,2) NOT NULL,
    availability_pct NUMERIC(6,3) NOT NULL
);

CREATE TABLE IF NOT EXISTS runbook_documents (
    document_id VARCHAR(80) PRIMARY KEY,
    title VARCHAR(250) NOT NULL,
    document_type VARCHAR(50) NOT NULL,
    service_name VARCHAR(100) REFERENCES services(service_name),
    file_path TEXT NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS investigations (
    investigation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    incident_id VARCHAR(40) REFERENCES incidents(incident_id),
    requested_by VARCHAR(120) NOT NULL,
    user_role VARCHAR(30) NOT NULL,
    mode VARCHAR(40) NOT NULL,
    model_name VARCHAR(150),
    prompt_version VARCHAR(40),
    status VARCHAR(30) NOT NULL,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    result_json JSONB,
    total_latency_ms INTEGER
);

CREATE TABLE IF NOT EXISTS audit_events (
    audit_id BIGSERIAL PRIMARY KEY,
    event_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    actor_id VARCHAR(120) NOT NULL,
    actor_role VARCHAR(30) NOT NULL,
    event_type VARCHAR(80) NOT NULL,
    resource_id VARCHAR(120),
    tool_name VARCHAR(120),
    outcome VARCHAR(30) NOT NULL,
    details JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_incidents_service_opened ON incidents(service_name, opened_at DESC);
CREATE INDEX IF NOT EXISTS idx_logs_service_time ON application_logs(service_name, logged_at DESC);
CREATE INDEX IF NOT EXISTS idx_logs_incident ON application_logs(incident_id);
CREATE INDEX IF NOT EXISTS idx_deployments_service_time ON deployments(service_name, deployed_at DESC);
CREATE INDEX IF NOT EXISTS idx_health_service_time ON service_health(service_name, captured_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_event_time ON audit_events(event_time DESC);

COMMIT;
