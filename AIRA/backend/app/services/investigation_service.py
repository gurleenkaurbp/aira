
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.investigation import Investigation
from app.repositories.investigation_repository import InvestigationRepository


class InvestigationNotFoundError(Exception):
    """Raised when an investigation record cannot be found."""


class InvestigationService:
    """
    Business logic for the investigation lifecycle.

    Lifecycle:
        RUNNING -> COMPLETED
        RUNNING -> FAILED
    """

    @staticmethod
    def start_investigation(
        db: Session,
        *,
        incident_id: str | None,
        requested_by: str,
        user_role: str,
        mode: str = "STANDARD",
        model_name: str | None = None,
        prompt_version: str | None = None
    ) -> Investigation:
        try:
            investigation = InvestigationRepository.create(
                db,
                incident_id=incident_id,
                requested_by=requested_by,
                user_role=user_role,
                mode=mode,
                model_name=model_name,
                prompt_version=prompt_version,
                status="RUNNING"
            )

            db.commit()
            return investigation

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def complete_investigation(
        db: Session,
        investigation_id: UUID,
        *,
        result_json: dict,
        total_latency_ms: int
    ) -> Investigation:
        if total_latency_ms < 0:
            raise ValueError("total_latency_ms cannot be negative.")

        try:
            investigation = InvestigationRepository.get_by_id(
                db,
                investigation_id
            )

            if investigation is None:
                raise InvestigationNotFoundError(
                    f"Investigation '{investigation_id}' was not found."
                )

            if investigation.status != "RUNNING":
                raise ValueError(
                    "Only RUNNING investigations can be completed."
                )

            InvestigationRepository.complete(
                db,
                investigation,
                result_json=result_json,
                total_latency_ms=total_latency_ms
            )

            db.commit()
            return investigation

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def fail_investigation(
        db: Session,
        investigation_id: UUID,
        *,
        total_latency_ms: int
    ) -> Investigation:
        if total_latency_ms < 0:
            raise ValueError("total_latency_ms cannot be negative.")

        try:
            investigation = InvestigationRepository.get_by_id(
                db,
                investigation_id
            )

            if investigation is None:
                raise InvestigationNotFoundError(
                    f"Investigation '{investigation_id}' was not found."
                )

            if investigation.status != "RUNNING":
                raise ValueError(
                    "Only RUNNING investigations can be marked FAILED."
                )

            InvestigationRepository.fail(
                db,
                investigation,
                total_latency_ms=total_latency_ms
            )

            db.commit()
            return investigation

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_investigation(
        db: Session,
        investigation_id: UUID
    ) -> Investigation:
        investigation = InvestigationRepository.get_by_id(
            db,
            investigation_id
        )

        if investigation is None:
            raise InvestigationNotFoundError(
                f"Investigation '{investigation_id}' was not found."
            )

        return investigation

    @staticmethod
    def get_investigations_for_incident(
        db: Session,
        incident_id: str,
        limit: int = 10
    ) -> list[Investigation]:
        if limit < 1 or limit > 100:
            raise ValueError("limit must be between 1 and 100.")

        return InvestigationRepository.get_latest_by_incident(
            db,
            incident_id,
            limit
        )
