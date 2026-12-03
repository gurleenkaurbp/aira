
from sqlalchemy import select

from app.db.database import SessionLocal
from app.models.deployment import Deployment


def test_deployment_model():

    db = SessionLocal()

    try:
        statement = (
            select(Deployment)
            .where(
                Deployment.deployment_id == "DEP-2001"
            )
        )

        deployment = db.scalars(statement).first()

        assert deployment is not None
        assert deployment.service_name == "customer-service"
        assert deployment.version == "2.4.1"
        assert deployment.status == "SUCCESS"

        print(f"Deployment ID: {deployment.deployment_id}")
        print(f"Version: {deployment.version}")
        print(f"Status: {deployment.status}")

    finally:
        db.close()
