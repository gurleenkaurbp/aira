
import logging

from app.db.database import SessionLocal
from app.schemas.incident import IncidentResponse
from app.services.incident_service import (
    IncidentNotFoundError,
    IncidentService,
)

logger = logging.getLogger(__name__)


def get_incident(incident_id: str) -> dict:
    """
    Retrieve operational details for an incident.

    This tool is read-only and exposes only the fields
    defined in IncidentResponse.

    Args:
        incident_id: Unique incident identifier, e.g. INC-1001.

    Returns:
        A dictionary containing operational incident details
        or a safe error response.
    """

    # Validate the input before accessing the database.
    incident_id = incident_id.strip()

    if not incident_id:
        return {
            "error": "Incident ID cannot be empty."
        }

    if len(incident_id) > 40:
        return {
            "error": "Incident ID exceeds the maximum allowed length."
        }

    db = SessionLocal()

    try:
        incident = IncidentService.get_incident(
            db=db,
            incident_id=incident_id,
        )

        # Serialize using the approved operational schema.
        response = IncidentResponse.model_validate(incident)

        return response.model_dump(mode="json")

    except IncidentNotFoundError:
        return {
            "error": f"Incident '{incident_id}' was not found."
        }

    except Exception:
        # Do not expose database credentials, SQL, or stack traces
        # to the AI agent.
        logger.exception(
            "Unexpected error retrieving incident %s",
            incident_id,
        )

        return {
            "error": "Unable to retrieve incident due to an internal error."
        }

    finally:
        db.close()
