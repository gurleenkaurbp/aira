
from datetime import datetime

import pytest

from app.db.database import SessionLocal
from app.services.deployment_service import DeploymentService


def test_get_deployments_for_service():

    db = SessionLocal()

    try:
        deployments = (
            DeploymentService.get_deployments_for_service(
                db=db,
                service_name="customer-service"
            )
        )

        assert len(deployments) == 6
        assert deployments[0].deployment_id == "DEP-2026"

        print(
            f"Service retrieved {len(deployments)} deployments"
        )

    finally:
        db.close()


def test_empty_service_name():

    db = SessionLocal()

    try:
        with pytest.raises(ValueError):
            DeploymentService.get_deployments_for_service(
                db=db,
                service_name=" "
            )

    finally:
        db.close()


def test_invalid_limit():

    db = SessionLocal()

    try:
        with pytest.raises(ValueError):
            DeploymentService.get_deployments_for_service(
                db=db,
                service_name="customer-service",
                limit=0
            )

    finally:
        db.close()


def test_limit_exceeds_maximum():

    db = SessionLocal()

    try:
        with pytest.raises(ValueError):
            DeploymentService.get_deployments_for_service(
                db=db,
                service_name="customer-service",
                limit=1000
            )

    finally:
        db.close()


def test_invalid_time_range():

    db = SessionLocal()

    try:
        with pytest.raises(ValueError):
            DeploymentService.get_deployments_for_service(
                db=db,
                service_name="customer-service",
                start_time=datetime.fromisoformat(
                    "2026-10-10T00:00:00+05:30"
                ),
                end_time=datetime.fromisoformat(
                    "2026-10-01T00:00:00+05:30"
                )
            )

    finally:
        db.close()
