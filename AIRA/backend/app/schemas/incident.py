
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class IncidentResponse(BaseModel):
    """
    API response schema for incident retrieval.

    Only operational incident information is exposed.

    Evaluation ground-truth fields are intentionally
    excluded from this response.
    """

    model_config = ConfigDict(
        from_attributes=True
    )

    incident_id: str
    title: str
    description: str
    severity: str
    status: str
    service_name: str
    environment: str
    opened_at: datetime
    updated_at: datetime
