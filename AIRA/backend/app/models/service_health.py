
from datetime import datetime
from decimal import Decimal

from sqlalchemy import String, DateTime, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class ServiceHealth(Base):
    __tablename__ = "service_health"

    snapshot_id: Mapped[str] = mapped_column(
        String,
        primary_key=True
    )

    service_name: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    captured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    cpu_pct: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False
    )

    memory_pct: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False
    )

    error_rate_pct: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False
    )

    p95_latency_ms: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    db_pool_utilisation_pct: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False
    )

    availability_pct: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False
    )
