import json
import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

from mcp import Client

from app.mcp_server.server import mcp
from app.mcp_server.tools import incident_tools


def create_mock_incident():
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


def setup_mock_database(monkeypatch):
    mock_db = MagicMock()

    monkeypatch.setattr(
        incident_tools,
        "SessionLocal",
        lambda: mock_db,
    )

    return mock_db


def test_get_incident_returns_operational_fields(monkeypatch):
    mock_db = setup_mock_database(monkeypatch)
    mock_incident = create_mock_incident()

    monkeypatch.setattr(
        incident_tools.IncidentService,
        "get_incident",
        lambda db, incident_id: mock_incident,
    )

    result = incident_tools.get_incident("INC-1001")

    assert result["incident_id"] == "INC-1001"
    assert result["severity"] == "P1"
    assert result["service_name"] == "customer-service"

    # Ground-truth fields must never be exposed.
    assert "scenario_code" not in result
    assert "known_root_cause" not in result
    assert "resolution_summary" not in result

    mock_db.close.assert_called_once()


def test_get_incident_returns_error_when_not_found(monkeypatch):
    mock_db = setup_mock_database(monkeypatch)

    def raise_not_found(db, incident_id):
        raise incident_tools.IncidentNotFoundError(
            "Incident not found"
        )

    monkeypatch.setattr(
        incident_tools.IncidentService,
        "get_incident",
        raise_not_found,
    )

    result = incident_tools.get_incident("INC-9999")

    assert result == {
        "error": "Incident 'INC-9999' was not found."
    }

    mock_db.close.assert_called_once()


def test_get_incident_rejects_empty_id():
    result = incident_tools.get_incident("   ")

    assert result == {
        "error": "Incident ID cannot be empty."
    }


def test_mcp_server_exposes_get_incident_tool():
    async def run_test():
        async with Client(mcp) as client:
            result = await client.list_tools()

            tool_names = [
                tool.name for tool in result.tools
            ]

            assert "get_incident" in tool_names

    asyncio.run(run_test())



def test_mcp_client_can_call_get_incident(monkeypatch):
    setup_mock_database(monkeypatch)
    mock_incident = create_mock_incident()

    monkeypatch.setattr(
        incident_tools.IncidentService,
        "get_incident",
        lambda db, incident_id: mock_incident,
    )

    async def run_test():
        async with Client(mcp) as client:
            result = await client.call_tool(
                "get_incident",
                {"incident_id": "INC-1001"},
            )

            # Verify MCP execution succeeded.
            assert not result.is_error

            # This tool currently returns JSON as text content.
            assert len(result.content) > 0

            response_data = json.loads(
                result.content[0].text
            )

            assert response_data["incident_id"] == "INC-1001"
            assert response_data["service_name"] == "customer-service"
            assert response_data["severity"] == "P1"

            # Verify ground-truth fields are not exposed.
            assert "known_root_cause" not in response_data
            assert "scenario_code" not in response_data
            assert "resolution_summary" not in response_data

    asyncio.run(run_test())

