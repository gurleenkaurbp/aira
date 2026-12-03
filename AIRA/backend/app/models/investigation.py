
from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, String, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base
from app.models.incident import Incident

class Investigation(Base):
    """
    SQLAlchemy model for the existing PostgreSQL investigations table.

    This table stores AIRA investigation execution metadata and
    the resulting JSON report. It does not store operational evidence
    or evaluation ground truth.
    """

    __tablename__ = "investigations"

    investigation_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    incident_id: Mapped[str | None] = mapped_column(
        String(40),
        ForeignKey("incidents.incident_id"),
        nullable=True
    )

    requested_by: Mapped[str] = mapped_column(
        String(120),
        nullable=False
    )

    user_role: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    mode: Mapped[str] = mapped_column(
        String(40),
        nullable=False
    )

    model_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    prompt_version: Mapped[str | None] = mapped_column(
        String(40),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    result_json: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True
    )

    total_latency_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )
