
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.service_health import ServiceHealth
from app.repositories.service_health_repository import (
    ServiceHealthRepository
)


class ServiceHealthService:

    DEFAULT_LIMIT = 100
    MAX_LIMIT = 500

    @staticmethod
    def get_health_for_service(
        db: Session,
        service_name: str,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int = DEFAULT_LIMIT
    ) -> list[ServiceHealth]:

        if not service_name or not service_name.strip():
            raise ValueError("Service name cannot be empty.")

        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        if limit > ServiceHealthService.MAX_LIMIT:
            raise ValueError(
                f"Limit cannot exceed "
                f"{ServiceHealthService.MAX_LIMIT}."
            )

        if (
            start_time is not None
            and end_time is not None
            and start_time > end_time
        ):
            raise ValueError(
                "Start time cannot be after end time."
            )

        return ServiceHealthRepository.get_snapshots_by_service(
            db=db,
            service_name=service_name,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
