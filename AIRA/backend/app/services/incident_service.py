
from sqlalchemy.orm import Session

from app.models.incident import Incident
from app.repositories.incident_repository import IncidentRepository


class IncidentNotFoundError(Exception):
    """
    Business exception raised when an incident
    cannot be found in the database.
    """
    pass


class IncidentService:
    """
    Service responsible for incident retrieval
    and incident-related business logic.
    """

    @staticmethod
    def get_incident(
        db: Session,
        incident_id: str
    ) -> Incident:
        """
        Retrieve an incident using its ID.

        Args:
            db: SQLAlchemy database session.
            incident_id: Unique incident identifier.

        Returns:
            Incident object.

        Raises:
            IncidentNotFoundError:
                If the requested incident does not exist.
        """

        incident = IncidentRepository.get_incident_by_id(
            db,
            incident_id
        )

        if incident is None:
            raise IncidentNotFoundError(
                f"Incident '{incident_id}' was not found."
            )

        return incident
