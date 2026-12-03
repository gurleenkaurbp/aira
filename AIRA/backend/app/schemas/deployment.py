
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DeploymentResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    deployment_id: str
    service_name: str
    version: str
    environment: str
    deployed_at: datetime
    status: str
    change_summary: str
