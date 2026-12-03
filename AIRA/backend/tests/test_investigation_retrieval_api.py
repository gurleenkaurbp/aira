
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.services.investigation_service import (
    InvestigationService,
    InvestigationNotFoundError,
)


TEST_INVESTIGATION_ID = UUID(
    "de6810cd-7f0d-4264-b0f8-f84827f260cd"
)


@pytest.fixture
def api_client():
    def override_get_db():
        yield None

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()


def set_test_user(role: str):
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        user_id="test-user-id",
        username="test_user",
        role=role,
        is_active=True,
    )


def sample_investigation():
    return SimpleNamespace(
        investigation_id=TEST_INVESTIGATION_ID,
        incident_id="INC-1001",
        requested_by="aira_admin",
        user_role="ADMIN",
        mode="STANDARD",
        model_name="llama3.2:1b",
        prompt_version="v1.1",
        status="COMPLETED",
        started_at=datetime.now(timezone.utc),
        completed_at=datetime.now(timezone.utc),
        total_latency_ms=92009,
        result_json={
            "executive_summary": "Database connection pool exhaustion observed.",
            "confidence": "LOW",
        },
    )


def test_admin_can_retrieve_investigation(api_client, monkeypatch):
    set_test_user("ADMIN")

    monkeypatch.setattr(
        InvestigationService,
        "get_investigation",
        lambda db, investigation_id: sample_investigation(),
    )

    response = api_client.get(
        f"/api/v1/investigations/{TEST_INVESTIGATION_ID}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["investigation_id"] == str(TEST_INVESTIGATION_ID)
    assert data["incident_id"] == "INC-1001"
    assert data["status"] == "COMPLETED"
    assert data["model_name"] == "llama3.2:1b"
    assert data["report"]["confidence"] == "LOW"


def test_viewer_can_retrieve_investigation(api_client, monkeypatch):
    set_test_user("VIEWER")

    monkeypatch.setattr(
        InvestigationService,
        "get_investigation",
        lambda db, investigation_id: sample_investigation(),
    )

    response = api_client.get(
        f"/api/v1/investigations/{TEST_INVESTIGATION_ID}"
    )

    assert response.status_code == 200


def test_missing_investigation_returns_404(api_client, monkeypatch):
    set_test_user("ADMIN")

    def raise_not_found(db, investigation_id):
        raise InvestigationNotFoundError("Investigation not found.")

    monkeypatch.setattr(
        InvestigationService,
        "get_investigation",
        raise_not_found,
    )

    response = api_client.get(
        f"/api/v1/investigations/{TEST_INVESTIGATION_ID}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Investigation not found."


def test_unauthenticated_user_cannot_retrieve_investigation(api_client):
    response = api_client.get(
        f"/api/v1/investigations/{TEST_INVESTIGATION_ID}"
    )

    assert response.status_code == 401
