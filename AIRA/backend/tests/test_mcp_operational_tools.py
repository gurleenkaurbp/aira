
import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

from mcp import Client

from app.mcp_server.server import mcp
from app.mcp_server.tools import operational_tools as tools


def setup_mock_db(monkeypatch):
    mock_db = MagicMock()
    monkeypatch.setattr(tools, "SessionLocal", lambda: mock_db)
    return mock_db


def sample_incident():
    return SimpleNamespace(
        incident_id="INC-1001",
        title="Customer Order API returns HTTP 500",
        description="Database connection acquisition timeouts.",
        severity="P1",
        status="INVESTIGATING",
        service_name="customer-service",
        environment="production-simulated",
        opened_at=datetime(2026, 10, 1, 13, 30, tzinfo=timezone.utc),
        updated_at=datetime(2026, 10, 1, 14, 30, tzinfo=timezone.utc),
    )


def test_get_incident_logs(monkeypatch):
    mock_db = setup_mock_db(monkeypatch)

    monkeypatch.setattr(
        tools.IncidentService,
        "get_incident",
        lambda db, incident_id: sample_incident(),
    )

    log = SimpleNamespace(
        log_id="LOG-1001",
        incident_id="INC-1001",
        service_name="customer-service",
        logged_at=datetime(2026, 10, 1, 13, 35, tzinfo=timezone.utc),
        level="ERROR",
        logger="CustomerOrderController",
        message="Database connection timeout",
        trace_id="TRACE-1001",
    )

    monkeypatch.setattr(
        tools.ApplicationLogService,
        "get_logs_for_incident",
        lambda db, incident_id, limit: [log],
    )

    result = tools.get_incident_logs("INC-1001")

    assert result["count"] == 1
    assert result["application_logs"][0]["log_id"] == "LOG-1001"
    assert result["application_logs"][0]["level"] == "ERROR"

    mock_db.close.assert_called_once()


def test_get_incident_deployments(monkeypatch):
    mock_db = setup_mock_db(monkeypatch)

    monkeypatch.setattr(
        tools.IncidentService,
        "get_incident",
        lambda db, incident_id: sample_incident(),
    )

    deployment = SimpleNamespace(
        deployment_id="DEP-2001",
        service_name="customer-service",
        version="2.4.1",
        environment="production-simulated",
        deployed_at=datetime(2026, 10, 1, 16, 0, tzinfo=timezone.utc),
        status="SUCCESS",
        change_summary="Customer order query update",
    )

    monkeypatch.setattr(
        tools.DeploymentService,
        "get_deployments_for_service",
        lambda db, service_name, start_time, end_time, limit: [deployment],
    )

    result = tools.get_incident_deployments("INC-1001")

    assert result["service_name"] == "customer-service"
    assert result["count"] == 1
    assert result["deployments"][0]["deployment_id"] == "DEP-2001"

    mock_db.close.assert_called_once()


def test_get_service_health(monkeypatch):
    mock_db = setup_mock_db(monkeypatch)

    snapshot = SimpleNamespace(
        snapshot_id="HEALTH-1001",
        service_name="customer-service",
        captured_at=datetime(2026, 10, 1, 16, 30, tzinfo=timezone.utc),
        cpu_pct=25,
        memory_pct=60,
        error_rate_pct=12.5,
        p95_latency_ms=3200,
        db_pool_utilisation_pct=100,
        availability_pct=98.5,
    )

    monkeypatch.setattr(
        tools.ServiceHealthService,
        "get_health_for_service",
        lambda db, service_name, start_time, end_time, limit: [snapshot],
    )

    result = tools.get_service_health("customer-service")

    assert result["count"] == 1
    assert result["service_health"][0]["snapshot_id"] == "HEALTH-1001"
    assert result["service_health"][0]["db_pool_utilisation_pct"] == "100"

    mock_db.close.assert_called_once()


def test_get_incident_evidence(monkeypatch):
    mock_db = setup_mock_db(monkeypatch)

    incident = sample_incident()

    evidence = {
        "incident": incident,
        "application_logs": [],
        "deployments": [],
        "service_health": [],
    }

    monkeypatch.setattr(
        tools.IncidentEvidenceService,
        "get_incident_evidence",
        lambda db, incident_id, start_time, end_time, limit: evidence,
    )

    result = tools.get_incident_evidence("INC-1001")

    assert result["incident"]["incident_id"] == "INC-1001"
    assert result["incident"]["service_name"] == "customer-service"
    assert result["application_logs"] == []
    assert result["deployments"] == []
    assert result["service_health"] == []

    assert "known_root_cause" not in result["incident"]

    mock_db.close.assert_called_once()


def test_invalid_timestamp_is_rejected(monkeypatch):
    setup_mock_db(monkeypatch)

    result = tools.get_service_health(
        service_name="customer-service",
        start_time="not-a-date",
    )

    assert "error" in result
    assert "ISO 8601" in result["error"]


def test_naive_timestamp_is_rejected(monkeypatch):
    setup_mock_db(monkeypatch)

    result = tools.get_service_health(
        service_name="customer-service",
        start_time="2026-10-01T13:30:00",
    )

    assert "error" in result
    assert "timezone" in result["error"]


def test_mcp_server_registers_all_five_tools():
    async def run_test():
        async with Client(mcp) as client:
            result = await client.list_tools()

            tool_names = {
                tool.name for tool in result.tools
            }

            expected_tools = {
                "get_incident",
                "get_incident_logs",
                "get_incident_deployments",
                "get_service_health",
                "get_incident_evidence",
            }

            assert expected_tools.issubset(tool_names)

    asyncio.run(run_test())
