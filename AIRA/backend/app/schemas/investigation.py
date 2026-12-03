
from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class InvestigationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    incident_id: str = Field(min_length=1, max_length=40)
    mode: Literal["STANDARD"] = "STANDARD"


class InvestigationSummaryResponse(BaseModel):
    """Metadata returned when listing investigations."""

    model_config = ConfigDict(from_attributes=True)

    investigation_id: UUID
    incident_id: str | None
    requested_by: str
    user_role: str
    mode: str
    model_name: str | None
    prompt_version: str | None
    status: str
    started_at: datetime
    completed_at: datetime | None
    total_latency_ms: int | None


class InvestigationDetailResponse(BaseModel):
    """Complete investigation record, including its saved report."""

    model_config = ConfigDict(from_attributes=True)

    investigation_id: UUID
    incident_id: str | None
    requested_by: str
    user_role: str
    mode: str
    model_name: str | None
    prompt_version: str | None
    status: str
    started_at: datetime
    completed_at: datetime | None
    total_latency_ms: int | None
    report: dict[str, Any] | None
