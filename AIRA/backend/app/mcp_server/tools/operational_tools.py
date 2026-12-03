
import logging
from datetime import datetime, timedelta
from typing import Any

from app.db.database import SessionLocal
from app.schemas.application_log import ApplicationLogResponse
from app.schemas.deployment import DeploymentResponse
from app.schemas.service_health import ServiceHealthResponse
from app.schemas.incident_evidence import IncidentEvidenceResponse

from app.services.incident_service import (
    IncidentNotFoundError,
    IncidentService,
)
from app.services.application_log_service import ApplicationLogService
from app.services.deployment_service import DeploymentService
from app.services.service_health_service import ServiceHealthService
from app.services.incident_evidence_service import IncidentEvidenceService


logger = logging.getLogger(__name__)


def _parse_datetime(value: str | None, field_name: str) -> datetime | None:
    """Parse an optional ISO 8601 timestamp."""

    if value is None:
        return None

    if not value.strip():
        raise ValueError(f"{field_name} cannot be empty.")

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))

        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError(
                f"{field_name} must include a timezone, such as +05:30 or Z."
            )

        return parsed

    except ValueError as exc:
        raise ValueError(
            f"{field_name} must be a valid timezone-aware ISO 8601 timestamp."
        ) from exc

def _incident_time_window(
    incident: Any,
    start_time: datetime | None,
    end_time: datetime | None,
) -> tuple[datetime, datetime]:
    """Use an explicit time window or default to four hours around opening."""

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
        raise ValueError("Start time cannot be after end time.")

    return effective_start, effective_end


def _error(message: str) -> dict[str, str]:
    return {"error": message}


def get_incident_logs(
    incident_id: str,
    limit: int = 100,
) -> dict[str, Any]:
    """Retrieve application logs associated with an incident."""

    incident_id = incident_id.strip()

    if not incident_id:
        return _error("Incident ID cannot be empty.")

    if len(incident_id) > 40:
        return _error("Incident ID exceeds the maximum allowed length.")

    db = SessionLocal()

    try:
        # Confirm that the incident exists before retrieving its logs.
        IncidentService.get_incident(db, incident_id)

        logs = ApplicationLogService.get_logs_for_incident(
            db=db,
            incident_id=incident_id,
            limit=limit,
        )

        return {
            "incident_id": incident_id,
            "count": len(logs),
            "application_logs": [
                ApplicationLogResponse.model_validate(log).model_dump(
                    mode="json"
                )
                for log in logs
            ],
        }

    except IncidentNotFoundError:
        return _error(f"Incident '{incident_id}' was not found.")

    except ValueError as exc:
        return _error(str(exc))

    except Exception:
        logger.exception("Failed to retrieve logs for %s", incident_id)
        return _error("Unable to retrieve incident logs due to an internal error.")

    finally:
        db.close()


def get_incident_deployments(
    incident_id: str,
    start_time: str | None = None,
    end_time: str | None = None,
    limit: int = 100,
) -> dict[str, Any]:
    """Retrieve deployments for the service affected by an incident."""

    incident_id = incident_id.strip()

    if not incident_id:
        return _error("Incident ID cannot be empty.")

    if len(incident_id) > 40:
        return _error("Incident ID exceeds the maximum allowed length.")

    db = SessionLocal()

    try:
        incident = IncidentService.get_incident(db, incident_id)

        parsed_start = _parse_datetime(start_time, "start_time")
        parsed_end = _parse_datetime(end_time, "end_time")

        effective_start, effective_end = _incident_time_window(
            incident,
            parsed_start,
            parsed_end,
        )

        deployments = DeploymentService.get_deployments_for_service(
            db=db,
            service_name=incident.service_name,
            start_time=effective_start,
            end_time=effective_end,
            limit=limit,
        )

        return {
            "incident_id": incident_id,
            "service_name": incident.service_name,
            "start_time": effective_start.isoformat(),
            "end_time": effective_end.isoformat(),
            "count": len(deployments),
            "deployments": [
                DeploymentResponse.model_validate(deployment).model_dump(
                    mode="json"
                )
                for deployment in deployments
            ],
        }

    except IncidentNotFoundError:
        return _error(f"Incident '{incident_id}' was not found.")

    except ValueError as exc:
        return _error(str(exc))

    except Exception:
        logger.exception(
            "Failed to retrieve deployments for %s",
            incident_id,
        )
        return _error(
            "Unable to retrieve incident deployments due to an internal error."
        )

    finally:
        db.close()


def get_service_health(
    service_name: str,
    start_time: str | None = None,
    end_time: str | None = None,
    limit: int = 100,
) -> dict[str, Any]:
    """Retrieve health snapshots for a service."""

    service_name = service_name.strip()

    if not service_name:
        return _error("Service name cannot be empty.")

    if len(service_name) > 100:
        return _error("Service name exceeds the maximum allowed length.")

    db = SessionLocal()

    try:
        parsed_start = _parse_datetime(start_time, "start_time")
        parsed_end = _parse_datetime(end_time, "end_time")

        snapshots = ServiceHealthService.get_health_for_service(
            db=db,
            service_name=service_name,
            start_time=parsed_start,
            end_time=parsed_end,
            limit=limit,
        )

        return {
            "service_name": service_name,
            "count": len(snapshots),
            "service_health": [
                ServiceHealthResponse.model_validate(snapshot).model_dump(
                    mode="json"
                )
                for snapshot in snapshots
            ],
        }

    except ValueError as exc:
        return _error(str(exc))

    except Exception:
        logger.exception(
            "Failed to retrieve service health for %s",
            service_name,
        )
        return _error(
            "Unable to retrieve service health due to an internal error."
        )

    finally:
        db.close()


def get_incident_evidence(
    incident_id: str,
    start_time: str | None = None,
    end_time: str | None = None,
    limit: int = 100,
) -> dict[str, Any]:
    """Retrieve consolidated incident, logs, deployments and health evidence."""

    incident_id = incident_id.strip()

    if not incident_id:
        return _error("Incident ID cannot be empty.")

    if len(incident_id) > 40:
        return _error("Incident ID exceeds the maximum allowed length.")

    db = SessionLocal()

    try:
        parsed_start = _parse_datetime(start_time, "start_time")
        parsed_end = _parse_datetime(end_time, "end_time")

        evidence = IncidentEvidenceService.get_incident_evidence(
            db=db,
            incident_id=incident_id,
            start_time=parsed_start,
            end_time=parsed_end,
            limit=limit,
        )

        response = IncidentEvidenceResponse.model_validate(evidence)

        return response.model_dump(mode="json")

    except IncidentNotFoundError:
        return _error(f"Incident '{incident_id}' was not found.")

    except ValueError as exc:
        return _error(str(exc))

    except Exception:
        logger.exception(
            "Failed to retrieve consolidated evidence for %s",
            incident_id,
        )
        return _error(
            "Unable to retrieve incident evidence due to an internal error."
        )

    finally:
        db.close()
