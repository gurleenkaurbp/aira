
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.database import SessionLocal, get_db
from app.dependencies.auth import get_current_user


# --------------------------------------------------
# Test database dependency
# --------------------------------------------------

def override_get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# --------------------------------------------------
# Test authentication dependency
# --------------------------------------------------

def override_get_current_user():
    """
    Simulates an authenticated administrator.

    This override is used only by the test client.
    Production authentication remains unchanged.
    """
    return SimpleNamespace(
        user_id="test-admin-id",
        username="test_admin",
        role="ADMIN",
        is_active=True
    )


# --------------------------------------------------
# Test client fixture
# --------------------------------------------------

@pytest.fixture
def client():

    app.dependency_overrides[get_db] = override_get_db

    app.dependency_overrides[
        get_current_user
    ] = override_get_current_user

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


# --------------------------------------------------
# Test 1: Retrieve complete incident evidence
# --------------------------------------------------

def test_get_complete_incident_evidence(client):

    response = client.get(
        "/api/v1/incidents/INC-1001/evidence"
    )

    assert response.status_code == 200

    data = response.json()

    assert "incident" in data
    assert "application_logs" in data
    assert "deployments" in data
    assert "service_health" in data

    assert data["incident"]["incident_id"] == "INC-1001"
    assert data["incident"]["service_name"] == "customer-service"

    assert len(data["application_logs"]) == 10
    assert len(data["deployments"]) == 1
    assert len(data["service_health"]) == 3


# --------------------------------------------------
# Test 2: Verify custom time-window filtering
# --------------------------------------------------

def test_get_incident_evidence_with_time_window(client):

    response = client.get(
        "/api/v1/incidents/INC-1001/evidence",
        params={
            "start_time": "2026-10-01T09:30:00+05:30",
            "end_time": "2026-10-01T17:30:00+05:30"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["application_logs"]) == 10
    assert len(data["deployments"]) == 1
    assert len(data["service_health"]) == 3


# --------------------------------------------------
# Test 3: Unknown incident
# --------------------------------------------------

def test_get_evidence_for_unknown_incident(client):

    response = client.get(
        "/api/v1/incidents/INC-9999/evidence"
    )

    assert response.status_code == 404


# --------------------------------------------------
# Test 4: Invalid time range
# --------------------------------------------------

def test_get_evidence_with_invalid_time_range(client):

    response = client.get(
        "/api/v1/incidents/INC-1001/evidence",
        params={
            "start_time": "2026-10-10T00:00:00+05:30",
            "end_time": "2026-10-01T00:00:00+05:30"
        }
    )

    assert response.status_code == 400


# --------------------------------------------------
# Test 5: Invalid limit
# --------------------------------------------------

def test_get_evidence_with_invalid_limit(client):

    response = client.get(
        "/api/v1/incidents/INC-1001/evidence",
        params={
            "limit": 0
        }
    )

    assert response.status_code == 422


# --------------------------------------------------
# Test 6: Ground-truth protection
# --------------------------------------------------

def test_evidence_response_does_not_expose_ground_truth(client):

    response = client.get(
        "/api/v1/incidents/INC-1001/evidence"
    )

    assert response.status_code == 200

    response_text = response.text

    forbidden_fields = [
        "scenario_code",
        "known_root_cause",
        "resolution_summary"
    ]

    for field in forbidden_fields:
        assert field not in response_text
