
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.auth import require_roles

from app.schemas.incident import IncidentResponse
from app.schemas.application_log import ApplicationLogResponse
from app.schemas.deployment import DeploymentResponse
from app.schemas.service_health import ServiceHealthResponse
from app.schemas.incident_evidence import IncidentEvidenceResponse
from app.schemas.investigation import InvestigationSummaryResponse

from app.services.incident_service import (
    IncidentService,
    IncidentNotFoundError,
)
from app.services.application_log_service import ApplicationLogService
from app.services.deployment_service import DeploymentService
from app.services.service_health_service import ServiceHealthService
from app.services.incident_evidence_service import IncidentEvidenceService
from app.services.investigation_service import InvestigationService


router = APIRouter(
    prefix="/api/v1/incidents",
    tags=["Incidents"],
)


# --------------------------------------------------
# 1. Get incident details
# --------------------------------------------------

@router.get(
    "/{incident_id}",
    response_model=IncidentResponse,
    dependencies=[
        Depends(
            require_roles("ADMIN", "SRE", "DEVELOPER", "VIEWER")
        )
    ],
)
def get_incident(
    incident_id: str,
    db: Session = Depends(get_db),
):
    try:
        return IncidentService.get_incident(
            db=db,
            incident_id=incident_id,
        )
    except IncidentNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


# --------------------------------------------------
# 2. Get incident application logs
# --------------------------------------------------

@router.get(
    "/{incident_id}/logs",
    response_model=list[ApplicationLogResponse],
    dependencies=[
        Depends(
            require_roles("ADMIN", "SRE", "DEVELOPER", "VIEWER")
        )
    ],
)
def get_incident_logs(
    incident_id: str,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    try:
        return ApplicationLogService.get_logs_for_incident(
            db=db,
            incident_id=incident_id,
            limit=limit,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


# --------------------------------------------------
# 3. Get incident-related deployments
# --------------------------------------------------

@router.get(
    "/{incident_id}/deployments",
    response_model=list[DeploymentResponse],
    dependencies=[
        Depends(
            require_roles("ADMIN", "SRE", "DEVELOPER", "VIEWER")
        )
    ],
)
def get_incident_deployments(
    incident_id: str,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    try:
        incident = IncidentService.get_incident(
            db=db,
            incident_id=incident_id,
        )

        return DeploymentService.get_deployments_for_service(
            db=db,
            service_name=incident.service_name,
            start_time=start_time,
            end_time=end_time,
            limit=limit,
        )

    except IncidentNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


# --------------------------------------------------
# 4. Get incident-related service health
# --------------------------------------------------

@router.get(
    "/{incident_id}/health",
    response_model=list[ServiceHealthResponse],
    dependencies=[
        Depends(
            require_roles("ADMIN", "SRE", "DEVELOPER", "VIEWER")
        )
    ],
)
def get_incident_health(
    incident_id: str,
    start_time: datetime | None = Query(default=None),
    end_time: datetime | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    try:
        incident = IncidentService.get_incident(
            db=db,
            incident_id=incident_id,
        )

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

        return ServiceHealthService.get_health_for_service(
            db=db,
            service_name=incident.service_name,
            start_time=effective_start,
            end_time=effective_end,
            limit=limit,
        )

    except IncidentNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


# --------------------------------------------------
# 5. Get consolidated incident evidence
# --------------------------------------------------

@router.get(
    "/{incident_id}/evidence",
    response_model=IncidentEvidenceResponse,
    dependencies=[
        Depends(
            require_roles("ADMIN", "SRE", "DEVELOPER", "VIEWER")
        )
    ],
)
def get_incident_evidence(
    incident_id: str,
    start_time: datetime | None = Query(default=None),
    end_time: datetime | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    try:
        return IncidentEvidenceService.get_incident_evidence(
            db=db,
            incident_id=incident_id,
            start_time=start_time,
            end_time=end_time,
            limit=limit,
        )

    except IncidentNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


# --------------------------------------------------
# 6. Get previous investigations for an incident
# --------------------------------------------------

@router.get(
    "/{incident_id}/investigations",
    response_model=list[InvestigationSummaryResponse],
    dependencies=[
        Depends(
            require_roles("ADMIN", "SRE", "DEVELOPER", "VIEWER")
        )
    ],
)
def get_incident_investigations(
    incident_id: str,
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Retrieve previous investigations for an incident.

    Returns saved investigation metadata ordered from newest
    to oldest. This endpoint does not invoke the AI orchestrator.
    """

    try:
        # Verify that the incident exists.
        IncidentService.get_incident(
            db=db,
            incident_id=incident_id,
        )

        # Retrieve previously saved investigations.
        return InvestigationService.get_investigations_for_incident(
            db=db,
            incident_id=incident_id,
            limit=limit,
        )

    except IncidentNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc
