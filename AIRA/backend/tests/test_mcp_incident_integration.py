
import asyncio
import json

from sqlalchemy import text

from mcp import Client

from app.db.database import SessionLocal
from app.mcp_server.server import mcp


def test_mcp_get_incident_from_postgresql():

    # First verify the actual database identity.
    db = SessionLocal()

    try:
        database_identity = db.execute(
            text("SELECT current_user, current_database()")
        ).one()

        assert database_identity.current_user == "aira_app"
        assert database_identity.current_database == "aira_db"

    finally:
        db.close()

    # Now call the actual MCP tool through the MCP client.
    async def run_test():

        async with Client(mcp) as client:

            result = await client.call_tool(
                "get_incident",
                {"incident_id": "INC-1001"},
            )

            assert not result.is_error
            assert result.content

            incident = json.loads(result.content[0].text)

            assert incident["incident_id"] == "INC-1001"
            assert incident["severity"] == "P1"
            assert incident["status"] == "INVESTIGATING"
            assert incident["service_name"] == "customer-service"

            # Verify ground-truth fields are absent.
            assert "scenario_code" not in incident
            assert "known_root_cause" not in incident
            assert "resolution_summary" not in incident

            print("\nREAL MCP DATABASE INTEGRATION TEST")
            print("Database user: aira_app")
            print("Database: aira_db")
            print("Incident:", incident["incident_id"])
            print("Service:", incident["service_name"])
            print("Severity:", incident["severity"])
            print("Status:", incident["status"])
            print("Ground-truth fields: Not exposed")

    asyncio.run(run_test())
