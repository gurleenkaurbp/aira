
from sqlalchemy.orm import Session

from app.models.application_log import ApplicationLog
from app.repositories.application_log_repository import (
    ApplicationLogRepository
)


class ApplicationLogService:

    DEFAULT_LIMIT = 100
    MAX_LIMIT = 500

    @staticmethod
    def get_logs_for_incident(
        db: Session,
        incident_id: str,
        limit: int = DEFAULT_LIMIT
    ) -> list[ApplicationLog]:

        if not incident_id or not incident_id.strip():
            raise ValueError("Incident ID cannot be empty.")

        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        if limit > ApplicationLogService.MAX_LIMIT:
            raise ValueError(
                f"Limit cannot exceed "
                f"{ApplicationLogService.MAX_LIMIT}."
            )

        return ApplicationLogRepository.get_logs_by_incident(
            db=db,
            incident_id=incident_id,
            limit=limit
        )
