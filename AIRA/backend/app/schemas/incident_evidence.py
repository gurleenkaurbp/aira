from pydantic import BaseModel

from app.schemas.incident import IncidentResponse
from app.schemas.application_log import ApplicationLogResponse
from app.schemas.deployment import DeploymentResponse
from app.schemas.service_health import ServiceHealthResponse


class IncidentEvidenceResponse(BaseModel):
    incident: IncidentResponse
    application_logs: list[ApplicationLogResponse]
    deployments: list[DeploymentResponse]
    service_health: list[ServiceHealthResponse]