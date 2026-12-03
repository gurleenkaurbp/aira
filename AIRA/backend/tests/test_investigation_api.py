from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.api.investigation import get_investigation_orchestrator


class FakeOrchestrator:
    def __init__(self):
        self.investigate = AsyncMock(
            return_value={
                "investigation_id": "test-investigation-id",
                "incident_id": "INC-1001",
                "status": "COMPLETED",
                "total_latency_ms": 1000,
                "report": {
                    "executive_summary": "Mock investigation completed."
                },
            }
        )


@pytest.fixture
def api_client():
    fake_orchestrator = FakeOrchestrator()

    def override_get_db():
        yield None

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[
        get_investigation_orchestrator
    ] = lambda: fake_orchestrator

    try:
        with TestClient(app) as client:
            yield client, fake_orchestrator
    finally:
        app.dependency_overrides.clear()


def set_test_user(role: str):
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        user_id="test-user-id",
        username="test_user",
        role=role,
        is_active=True,
    )


def test_admin_can_start_investigation(api_client):
    client, fake_orchestrator = api_client
    set_test_user("ADMIN")

    response = client.post(
        "/api/v1/investigations",
        json={
            "incident_id": "INC-1001",
            "mode": "STANDARD",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "COMPLETED"

    fake_orchestrator.investigate.assert_awaited_once()

    call_args = fake_orchestrator.investigate.await_args.kwargs

    assert call_args["requested_by"] == "test_user"
    assert call_args["user_role"] == "ADMIN"


def test_sre_can_start_investigation(api_client):
    client, fake_orchestrator = api_client
    set_test_user("SRE")

    response = client.post(
        "/api/v1/investigations",
        json={
            "incident_id": "INC-1001",
            "mode": "STANDARD",
        },
    )

    assert response.status_code == 200
    fake_orchestrator.investigate.assert_awaited_once()

    call_args = fake_orchestrator.investigate.await_args.kwargs

    assert call_args["requested_by"] == "test_user"
    assert call_args["user_role"] == "SRE"


@pytest.mark.parametrize("role", ["VIEWER", "DEVELOPER"])
def test_non_operational_roles_cannot_start_investigation(
    api_client,
    role,
):
    client, fake_orchestrator = api_client
    set_test_user(role)

    response = client.post(
        "/api/v1/investigations",
        json={
            "incident_id": "INC-1001",
            "mode": "STANDARD",
        },
    )

    assert response.status_code == 403
    fake_orchestrator.investigate.assert_not_awaited()


def test_client_cannot_supply_requested_by(api_client):
    client, fake_orchestrator = api_client
    set_test_user("ADMIN")

    response = client.post(
        "/api/v1/investigations",
        json={
            "incident_id": "INC-1001",
            "mode": "STANDARD",
            "requested_by": "someone_else",
        },
    )

    assert response.status_code == 422
    fake_orchestrator.investigate.assert_not_awaited()


def test_client_cannot_supply_user_role(api_client):
    client, fake_orchestrator = api_client
    set_test_user("ADMIN")

    response = client.post(
        "/api/v1/investigations",
        json={
            "incident_id": "INC-1001",
            "mode": "STANDARD",
            "user_role": "ADMIN",
        },
    )

    assert response.status_code == 422
    fake_orchestrator.investigate.assert_not_awaited()