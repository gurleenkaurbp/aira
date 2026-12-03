
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ApplicationLogResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    log_id: str
    incident_id: str | None
    service_name: str
    logged_at: datetime
    level: str
    logger: str
    message: str
    trace_id: str
