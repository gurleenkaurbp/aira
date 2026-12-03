
import pytest

from app.db.database import SessionLocal
from app.services.incident_service import (
    IncidentService,
    IncidentNotFoundError
)


def test_get_existing_incident():

    db = SessionLocal()

    try:
        incident = IncidentService.get_incident(
            db,
            "INC-1001"
        )

        assert incident is not None
        assert incident.incident_id == "INC-1001"
        assert incident.title == (
            "Customer Order API returns HTTP 500 "
            "after deployment 2.4.1"
        )
        assert incident.severity == "P1"
        assert incident.status == "INVESTIGATING"
        assert incident.service_name == "customer-service"

    finally:
        db.close()


def test_get_non_existing_incident():

    db = SessionLocal()

    try:

        with pytest.raises(IncidentNotFoundError) as exc_info:

            IncidentService.get_incident(
                db,
                "INC-9999"
            )

        assert "INC-9999" in str(exc_info.value)

    finally:
        db.close()
