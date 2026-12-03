
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application_log import ApplicationLog


class ApplicationLogRepository:

    @staticmethod
    def get_logs_by_incident(
        db: Session,
        incident_id: str,
        limit: int = 100
    ) -> list[ApplicationLog]:

        statement = (
            select(ApplicationLog)
            .where(ApplicationLog.incident_id == incident_id)
            .order_by(ApplicationLog.logged_at.asc())
            .limit(limit)
        )

        return list(db.scalars(statement).all())
