from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ServiceHealthResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    snapshot_id: str
    service_name: str
    captured_at: datetime
    cpu_pct: Decimal
    memory_pct: Decimal
    error_rate_pct: Decimal
    p95_latency_ms: int
    db_pool_utilisation_pct: Decimal
    availability_pct: Decimal