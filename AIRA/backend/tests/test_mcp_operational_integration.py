
import asyncio
import json

from sqlalchemy import text
from mcp import Client

from app.db.database import SessionLocal
from app.mcp_server.server import mcp


async def call_mcp_tool(client, tool_name, arguments):
    result = await client.call_tool(tool_name, arguments)

    assert not result.is_error, (
        f"{tool_name} failed: {result.content}"
    )

    return json.loads(result.content[0].text)


def test_all_mcp_tools_against_real_postgresql():

    async def run_integration_test():

        # Verify the application is connected using the restricted account.
        db = SessionLocal()

        try:
            identity = db.execute(
                text("SELECT current_user, current_database()")
            ).one()

            assert identity[0] == "aira_app"
            assert identity[1] == "aira_db"

        finally:
            db.close()

        async with Client(mcp) as client:

            print("\nREAL MCP OPERATIONAL INTEGRATION TEST")
            print("Database user:", identity[0])
            print("Database:", identity[1])

            # 1. Retrieve incident
            incident = await call_mcp_tool(
                client,
                "get_incident",
                {"incident_id": "INC-1001"},
            )

            assert incident["incident_id"] == "INC-1001"
            assert incident["service_name"] == "customer-service"

            print("\n1. Incident")
            print("Incident ID:", incident["incident_id"])
            print("Severity:", incident["severity"])

            # 2. Retrieve application logs
            logs = await call_mcp_tool(
                client,
                "get_incident_logs",
                {"incident_id": "INC-1001"},
            )

            assert logs["incident_id"] == "INC-1001"
            assert logs["count"] > 0

            print("\n2. Application logs")
            print("Log count:", logs["count"])

            # 3. Retrieve deployments
            deployments = await call_mcp_tool(
                client,
                "get_incident_deployments",
                {"incident_id": "INC-1001"},
            )

            assert deployments["service_name"] == "customer-service"
            assert deployments["count"] > 0

            print("\n3. Deployments")
            print("Deployment count:", deployments["count"])

            for deployment in deployments["deployments"]:
                print(
                    deployment["deployment_id"],
                    deployment["version"],
                    deployment["deployed_at"],
                )

            # 4. Retrieve service health
            health = await call_mcp_tool(
                client,
                "get_service_health",
                {"service_name": "customer-service"},
            )

            assert health["service_name"] == "customer-service"
            assert health["count"] > 0

            print("\n4. Service health")
            print("Health snapshot count:", health["count"])

            for snapshot in health["service_health"]:
                print(
                    snapshot["captured_at"],
                    "DB pool utilisation:",
                    snapshot["db_pool_utilisation_pct"],
                )

            # 5. Retrieve consolidated incident evidence
            evidence = await call_mcp_tool(
                client,
                "get_incident_evidence",
                {"incident_id": "INC-1001"},
            )

            assert evidence["incident"]["incident_id"] == "INC-1001"
            assert len(evidence["application_logs"]) > 0
            assert len(evidence["deployments"]) > 0
            assert len(evidence["service_health"]) > 0

            # Ground-truth fields must never reach the MCP response.
            assert "known_root_cause" not in evidence["incident"]
            assert "scenario_code" not in evidence["incident"]
            assert "resolution_summary" not in evidence["incident"]

            print("\n5. Consolidated evidence")
            print("Logs:", len(evidence["application_logs"]))
            print("Deployments:", len(evidence["deployments"]))
            print("Health snapshots:", len(evidence["service_health"]))
            print("Ground-truth fields: Not exposed")

            print("\nALL FIVE MCP TOOLS PASSED REAL DATABASE VALIDATION")

    asyncio.run(run_integration_test())
