
from sqlalchemy.orm import Session

from app.models.incident import Incident


class IncidentRepository:
    """
    Repository responsible for retrieving
    incident records from PostgreSQL.

    This repository provides read-only access.
    """

    @staticmethod
    def get_incident_by_id(
        db: Session,
        incident_id: str
    ) -> Incident | None:
        """
        Retrieve an incident using its primary key.

        Args:
            db: SQLAlchemy database session.
            incident_id: Unique incident identifier.

        Returns:
            Incident object if found.
            None if the incident does not exist.
        """

        return db.get(Incident, incident_id)
