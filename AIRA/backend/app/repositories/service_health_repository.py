
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.service_health import ServiceHealth


class ServiceHealthRepository:

    @staticmethod
    def get_snapshots_by_service(
        db: Session,
        service_name: str,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int = 100
    ) -> list[ServiceHealth]:

        statement = select(ServiceHealth).where(
            ServiceHealth.service_name == service_name
        )

        if start_time is not None:
            statement = statement.where(
                ServiceHealth.captured_at >= start_time
            )

        if end_time is not None:
            statement = statement.where(
                ServiceHealth.captured_at <= end_time
            )

        statement = (
            statement
            .order_by(ServiceHealth.captured_at.asc())
            .limit(limit)
        )

        return list(db.scalars(statement).all())
