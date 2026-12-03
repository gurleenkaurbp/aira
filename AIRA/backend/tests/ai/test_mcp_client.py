
import asyncio

from app.ai.mcp_client import MCPToolsClient


def test_mcp_client_calls_all_operational_tools():

    async def run_test():

        client = MCPToolsClient()

        incident = await client.get_incident("INC-1001")

        assert incident["incident_id"] == "INC-1001"

        logs = await client.get_incident_logs("INC-1001")

        assert logs["count"] > 0

        deployments = await client.get_incident_deployments(
            "INC-1001"
        )

        assert deployments["count"] > 0

        health = await client.get_service_health(
            "customer-service"
        )

        assert health["count"] > 0

        evidence = await client.get_incident_evidence(
            "INC-1001"
        )

        assert evidence["incident"]["incident_id"] == "INC-1001"

        assert len(evidence["application_logs"]) > 0
        assert len(evidence["deployments"]) > 0
        assert len(evidence["service_health"]) > 0

        assert "known_root_cause" not in evidence["incident"]

        print("\nAIRA MCP CLIENT INTEGRATION TEST")
        print("Incident:", incident["incident_id"])
        print("Logs:", logs["count"])
        print("Deployments:", deployments["count"])
        print("Health snapshots:", health["count"])
        print("Consolidated evidence retrieved successfully")
        print("Ground-truth fields: Not exposed")

    asyncio.run(run_test())
