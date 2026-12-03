CREATE OR REPLACE VIEW v_incident_summary AS
SELECT i.incident_id, i.title, i.severity, i.status, i.service_name,
       i.environment, i.opened_at,
       COUNT(l.log_id) AS log_count,
       COUNT(*) FILTER (WHERE l.level='ERROR') AS error_log_count
FROM incidents i
LEFT JOIN application_logs l ON l.incident_id=i.incident_id
GROUP BY i.incident_id;

CREATE OR REPLACE VIEW v_demo_incident_evidence AS
SELECT i.incident_id, i.title, i.service_name, i.opened_at,
       d.deployment_id, d.version, d.deployed_at,
       h.snapshot_id, h.db_pool_utilisation_pct, h.error_rate_pct, h.p95_latency_ms
FROM incidents i
LEFT JOIN LATERAL (
    SELECT * FROM deployments d
    WHERE d.service_name=i.service_name AND d.deployed_at <= i.opened_at + INTERVAL '4 hours'
    ORDER BY ABS(EXTRACT(EPOCH FROM (d.deployed_at-i.opened_at))) LIMIT 1
) d ON TRUE
LEFT JOIN LATERAL (
    SELECT * FROM service_health h
    WHERE h.service_name=i.service_name
    ORDER BY ABS(EXTRACT(EPOCH FROM (h.captured_at-i.opened_at))) LIMIT 1
) h ON TRUE
WHERE i.incident_id='INC-1001';
