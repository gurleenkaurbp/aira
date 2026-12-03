
import logging
from functools import lru_cache
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.ai.investigation_orchestrator import InvestigationOrchestrator
from app.db.database import get_db
from app.dependencies.auth import require_roles
from app.models.aira_user import AIRAUser
from app.schemas.investigation import (
    InvestigationRequest,
    InvestigationDetailResponse,
)
from app.services.investigation_service import (
    InvestigationService,
    InvestigationNotFoundError,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/investigations",
    tags=["Investigations"],
)


@lru_cache()
def get_investigation_orchestrator():
    return InvestigationOrchestrator()


# --------------------------------------------------
# 1. Start a new investigation
# --------------------------------------------------

@router.post("")
async def create_investigation(
    request: InvestigationRequest,
    db: Session = Depends(get_db),
    current_user: AIRAUser = Depends(
        require_roles("ADMIN", "SRE")
    ),
    orchestrator: InvestigationOrchestrator = Depends(
        get_investigation_orchestrator
    ),
):
    """
    Start an AI investigation for an incident.

    Only ADMIN and SRE users can initiate investigations.
    The authenticated user's identity and role are used.
    """

    try:
        result = await orchestrator.investigate(
            db=db,
            incident_id=request.incident_id,
            requested_by=current_user.username,
            user_role=current_user.role,
            mode=request.mode,
        )

        return result

    except Exception as exc:
        logger.exception(
            "Investigation failed for incident %s",
            request.incident_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Investigation could not be completed.",
        ) from exc


# --------------------------------------------------
# 2. Retrieve a previously saved investigation
# --------------------------------------------------

@router.get(
    "/{investigation_id}",
    response_model=InvestigationDetailResponse,
)
def get_investigation(
    investigation_id: UUID,
    db: Session = Depends(get_db),
    current_user: AIRAUser = Depends(
        require_roles(
            "ADMIN",
            "SRE",
            "DEVELOPER",
            "VIEWER",
        )
    ),
):
    """
    Retrieve a previously saved investigation and its report.

    All authenticated AIRA roles can view investigation results.
    This endpoint does not invoke the AI orchestrator.
    """

    try:
        investigation = InvestigationService.get_investigation(
            db=db,
            investigation_id=investigation_id,
        )

        return {
            "investigation_id": investigation.investigation_id,
            "incident_id": investigation.incident_id,
            "requested_by": investigation.requested_by,
            "user_role": investigation.user_role,
            "mode": investigation.mode,
            "model_name": investigation.model_name,
            "prompt_version": investigation.prompt_version,
            "status": investigation.status,
            "started_at": investigation.started_at,
            "completed_at": investigation.completed_at,
            "total_latency_ms": investigation.total_latency_ms,
            "report": investigation.result_json,
        }

    except InvestigationNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc
