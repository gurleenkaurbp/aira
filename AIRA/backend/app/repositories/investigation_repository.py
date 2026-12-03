
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investigation import Investigation


class InvestigationRepository:
    """
    Database operations for investigation records.

    Unlike the operational evidence repositories, this repository
    supports writes to the dedicated investigations table only.
    """

    @staticmethod
    def create(
        db: Session,
        *,
        incident_id: str | None,
        requested_by: str,
        user_role: str,
        mode: str,
        model_name: str | None,
        prompt_version: str | None,
        status: str = "RUNNING"
    ) -> Investigation:
        investigation = Investigation(
            incident_id=incident_id,
            requested_by=requested_by,
            user_role=user_role,
            mode=mode,
            model_name=model_name,
            prompt_version=prompt_version,
            status=status
        )

        db.add(investigation)
        db.flush()
        db.refresh(investigation)

        return investigation

    @staticmethod
    def get_by_id(
        db: Session,
        investigation_id: UUID
    ) -> Investigation | None:
        return db.get(Investigation, investigation_id)

    @staticmethod
    def get_latest_by_incident(
        db: Session,
        incident_id: str,
        limit: int = 10
    ) -> list[Investigation]:
        statement = (
            select(Investigation)
            .where(Investigation.incident_id == incident_id)
            .order_by(Investigation.started_at.desc())
            .limit(limit)
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def complete(
        db: Session,
        investigation: Investigation,
        *,
        result_json: dict,
        total_latency_ms: int
    ) -> Investigation:
        investigation.status = "COMPLETED"
        investigation.result_json = result_json
        investigation.total_latency_ms = total_latency_ms
        investigation.completed_at = datetime.now().astimezone()

        db.flush()
        db.refresh(investigation)

        return investigation

    @staticmethod
    def fail(
        db: Session,
        investigation: Investigation,
        *,
        total_latency_ms: int
    ) -> Investigation:
        investigation.status = "FAILED"
        investigation.total_latency_ms = total_latency_ms
        investigation.completed_at = datetime.now().astimezone()

        db.flush()
        db.refresh(investigation)

        return investigation
