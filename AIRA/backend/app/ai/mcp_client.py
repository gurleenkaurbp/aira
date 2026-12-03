
import json
from typing import Any

from mcp import Client

from app.mcp_server.server import mcp


class MCPClientError(Exception):
    """Raised when an MCP operational tool call fails."""


class MCPToolsClient:
    """Client for AIRA's existing read-only MCP operational tools."""

    async def call_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> dict[str, Any]:
        """Invoke an MCP tool and return its JSON response."""

        try:
            async with Client(mcp) as client:
                result = await client.call_tool(
                    tool_name,
                    arguments,
                )

            if result.is_error:
                raise MCPClientError(
                    f"MCP tool '{tool_name}' returned an error."
                )

            if not result.content:
                raise MCPClientError(
                    f"MCP tool '{tool_name}' returned no content."
                )

            text_content = result.content[0].text
            response = json.loads(text_content)

            if not isinstance(response, dict):
                raise MCPClientError(
                    f"MCP tool '{tool_name}' returned an invalid response."
                )

            if "error" in response:
                raise MCPClientError(response["error"])

            return response

        except MCPClientError:
            raise

        except Exception as exc:
            raise MCPClientError(
                f"Failed to call MCP tool '{tool_name}': {exc}"
            ) from exc

    async def get_incident(self, incident_id: str) -> dict[str, Any]:
        return await self.call_tool(
            "get_incident",
            {"incident_id": incident_id},
        )

    async def get_incident_logs(
        self,
        incident_id: str,
        limit: int = 100,
    ) -> dict[str, Any]:
        return await self.call_tool(
            "get_incident_logs",
            {
                "incident_id": incident_id,
                "limit": limit,
            },
        )

    async def get_incident_deployments(
        self,
        incident_id: str,
        limit: int = 100,
    ) -> dict[str, Any]:
        return await self.call_tool(
            "get_incident_deployments",
            {
                "incident_id": incident_id,
                "limit": limit,
            },
        )

    async def get_service_health(
        self,
        service_name: str,
        limit: int = 100,
    ) -> dict[str, Any]:
        return await self.call_tool(
            "get_service_health",
            {
                "service_name": service_name,
                "limit": limit,
            },
        )

    async def get_incident_evidence(
        self,
        incident_id: str,
        limit: int = 100,
    ) -> dict[str, Any]:
        return await self.call_tool(
            "get_incident_evidence",
            {
                "incident_id": incident_id,
                "limit": limit,
            },
        )
