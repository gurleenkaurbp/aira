from datetime import timedelta, datetime

from sqlalchemy.orm import Session

from app.services.incident_service import IncidentService
from app.services.application_log_service import ApplicationLogService
from app.services.deployment_service import DeploymentService
from app.services.service_health_service import ServiceHealthService


class IncidentEvidenceService:

    DEFAULT_LIMIT = 100

    @staticmethod
    def get_incident_evidence(
        db: Session,
        incident_id: str,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int = DEFAULT_LIMIT
    ) -> dict:

        # 1. Retrieve incident details.
        incident = IncidentService.get_incident(
            db=db,
            incident_id=incident_id
        )

        # 2. Define the evidence collection time window.
        # If no boundaries are provided, use four hours
        # before and after the incident opening time.
        effective_start = (
            start_time
            if start_time is not None
            else incident.opened_at - timedelta(hours=4)
        )

        effective_end = (
            end_time
            if end_time is not None
            else incident.opened_at + timedelta(hours=4)
        )

        if effective_start > effective_end:
            raise ValueError(
                "Start time cannot be after end time."
            )

        # 3. Retrieve application logs.
        # The existing log service retrieves logs by incident ID.
        application_logs = (
            ApplicationLogService.get_logs_for_incident(
                db=db,
                incident_id=incident_id,
                limit=limit
            )
        )

        # 4. Retrieve deployments for the incident's service.
        deployments = (
            DeploymentService.get_deployments_for_service(
                db=db,
                service_name=incident.service_name,
                start_time=effective_start,
                end_time=effective_end,
                limit=limit
            )
        )

        # 5. Retrieve health snapshots for the incident's service.
        service_health = (
            ServiceHealthService.get_health_for_service(
                db=db,
                service_name=incident.service_name,
                start_time=effective_start,
                end_time=effective_end,
                limit=limit
            )
        )

        # 6. Return all evidence.
        return {
            "incident": incident,
            "application_logs": application_logs,
            "deployments": deployments,
            "service_health": service_health
        }