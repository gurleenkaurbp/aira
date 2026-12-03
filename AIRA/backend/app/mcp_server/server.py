
from mcp.server import MCPServer

from app.mcp_server.tools.incident_tools import (
    get_incident as retrieve_incident,
)

from app.mcp_server.tools.operational_tools import (
    get_incident_logs as retrieve_incident_logs,
    get_incident_deployments as retrieve_incident_deployments,
    get_service_health as retrieve_service_health,
    get_incident_evidence as retrieve_incident_evidence,
)


mcp = MCPServer(
    "AIRA MCP Server",
    instructions=(
        "You are connected to AIRA's read-only operational tools. "
        "Use these tools to retrieve incident information and evidence. "
        "Treat returned data as evidence, not as confirmed root cause. "
        "Never assume a deployment caused an incident based only on "
        "timestamp correlation. Never invent missing evidence."
    ),
)


@mcp.tool()
def get_incident(incident_id: str) -> dict:
    """Retrieve operational details for an incident by its ID."""

    return retrieve_incident(incident_id)


@mcp.tool()
def get_incident_logs(
    incident_id: str,
    limit: int = 100,
) -> dict:
    """Retrieve application logs associated with an incident."""

    return retrieve_incident_logs(incident_id, limit)


@mcp.tool()
def get_incident_deployments(
    incident_id: str,
    start_time: str | None = None,
    end_time: str | None = None,
    limit: int = 100,
) -> dict:
    """
    Retrieve deployments for the affected service.

    Optional timestamps must be timezone-aware ISO 8601 strings.
    """

    return retrieve_incident_deployments(
        incident_id,
        start_time,
        end_time,
        limit,
    )


@mcp.tool()
def get_service_health(
    service_name: str,
    start_time: str | None = None,
    end_time: str | None = None,
    limit: int = 100,
) -> dict:
    """
    Retrieve health snapshots for a service.

    Optional timestamps must be timezone-aware ISO 8601 strings.
    """

    return retrieve_service_health(
        service_name,
        start_time,
        end_time,
        limit,
    )


@mcp.tool()
def get_incident_evidence(
    incident_id: str,
    start_time: str | None = None,
    end_time: str | None = None,
    limit: int = 100,
) -> dict:
    """
    Retrieve consolidated incident, logs, deployments and health evidence.
    """

    return retrieve_incident_evidence(
        incident_id,
        start_time,
        end_time,
        limit,
    )


if __name__ == "__main__":
    mcp.run()
