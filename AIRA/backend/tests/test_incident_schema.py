
from datetime import datetime

from app.schemas.incident import IncidentResponse


def test_incident_response_schema():

    incident_data = {
        "incident_id": "INC-1001",
        "title": "Customer Order API returns HTTP 500",
        "description": "API returning HTTP 500 after deployment.",
        "severity": "P1",
        "status": "INVESTIGATING",
        "service_name": "customer-service",
        "environment": "production-simulated",
        "opened_at": datetime.fromisoformat(
            "2026-10-01T13:30:00+05:30"
        ),
        "updated_at": datetime.fromisoformat(
            "2026-10-01T14:30:00+05:30"
        )
    }

    response = IncidentResponse.model_validate(
        incident_data
    )

    assert response.incident_id == "INC-1001"
    assert response.severity == "P1"
    assert response.service_name == "customer-service"


def test_ground_truth_fields_are_not_exposed():

    incident_fields = IncidentResponse.model_fields

    assert "scenario_code" not in incident_fields
    assert "known_root_cause" not in incident_fields
    assert "resolution_summary" not in incident_fields


def test_incident_response_json_serialization():

    incident_data = {
        "incident_id": "INC-1001",
        "title": "Customer Order API returns HTTP 500",
        "description": "API returning HTTP 500 after deployment.",
        "severity": "P1",
        "status": "INVESTIGATING",
        "service_name": "customer-service",
        "environment": "production-simulated",
        "opened_at": datetime.fromisoformat(
            "2026-10-01T13:30:00+05:30"
        ),
        "updated_at": datetime.fromisoformat(
            "2026-10-01T14:30:00+05:30"
        )
    }

    response = IncidentResponse.model_validate(
        incident_data
    )

    json_response = response.model_dump(mode="json")

    assert json_response["incident_id"] == "INC-1001"
    assert isinstance(json_response["opened_at"], str)
