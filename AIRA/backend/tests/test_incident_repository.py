
from app.db.database import SessionLocal
from app.repositories.incident_repository import IncidentRepository


def test_retrieve_existing_incident():

    db = SessionLocal()

    try:
        incident = IncidentRepository.get_incident_by_id(
            db,
            "INC-1001"
        )

        assert incident is not None
        assert incident.incident_id == "INC-1001"
        assert incident.severity == "P1"
        assert incident.status == "INVESTIGATING"
        assert incident.service_name == "customer-service"

        # Evaluation ground-truth fields must not
        # be mapped or available on this ORM object.
        assert not hasattr(incident, "known_root_cause")
        assert not hasattr(incident, "scenario_code")
        assert not hasattr(incident, "resolution_summary")

    finally:
        db.close()


def test_retrieve_non_existing_incident():

    db = SessionLocal()

    try:
        incident = IncidentRepository.get_incident_by_id(
            db,
            "INC-9999"
        )

        assert incident is None

    finally:
        db.close()
