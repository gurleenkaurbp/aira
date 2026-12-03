
from datetime import datetime

from app.db.database import SessionLocal
from app.repositories.deployment_repository import (
    DeploymentRepository
)


def test_get_deployments_by_service():

    db = SessionLocal()

    try:
        deployments = (
            DeploymentRepository.get_deployments_by_service(
                db=db,
                service_name="customer-service"
            )
        )

        assert len(deployments) == 6

        assert deployments[0].deployment_id == "DEP-2026"
        assert deployments[-1].deployment_id == "DEP-2001"

        timestamps = [
            deployment.deployed_at
            for deployment in deployments
        ]

        assert timestamps == sorted(timestamps, reverse=True)

        print(f"Retrieved deployments: {len(deployments)}")
        print(f"Latest: {deployments[0].deployment_id}")
        print(f"Oldest: {deployments[-1].deployment_id}")

    finally:
        db.close()


def test_get_deployments_with_time_window():

    db = SessionLocal()

    try:
        deployments = (
            DeploymentRepository.get_deployments_by_service(
                db=db,
                service_name="customer-service",
                start_time=datetime.fromisoformat(
                    "2026-10-01T00:00:00+05:30"
                ),
                end_time=datetime.fromisoformat(
                    "2026-10-02T00:00:00+05:30"
                )
            )
        )

        assert len(deployments) == 1
        assert deployments[0].deployment_id == "DEP-2001"

        print(
            f"Deployments in time window: {len(deployments)}"
        )

    finally:
        db.close()
