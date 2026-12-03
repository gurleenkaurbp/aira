
from datetime import datetime

from sqlalchemy import String, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class Incident(Base):
    """
    SQLAlchemy model representing the operational
    fields of the existing PostgreSQL incidents table.

    This is a read-only application projection.

    Evaluation ground-truth fields are deliberately
    excluded:
        - scenario_code
        - known_root_cause
        - resolution_summary
    """

    __tablename__ = "incidents"

    # Primary key
    incident_id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True
    )

    # Incident information
    title: Mapped[str] = mapped_column(
        String(250),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    # Incident classification
    severity: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    # Affected service information
    service_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    environment: Mapped[str] = mapped_column(
        String(80),
        nullable=False
    )

    # Timestamps
    opened_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
