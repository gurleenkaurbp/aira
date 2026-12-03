
from datetime import datetime

from sqlalchemy import String, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class ApplicationLog(Base):
    __tablename__ = "application_logs"

    log_id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True
    )

    incident_id: Mapped[str | None] = mapped_column(
        String(40),
        nullable=True
    )

    service_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    logged_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    level: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    logger: Mapped[str] = mapped_column(
        String(250),
        nullable=False
    )

    message: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    trace_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
