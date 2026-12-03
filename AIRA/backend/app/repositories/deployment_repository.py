
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.deployment import Deployment


class DeploymentRepository:

    @staticmethod
    def get_deployments_by_service(
        db: Session,
        service_name: str,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int = 100
    ) -> list[Deployment]:

        statement = select(Deployment).where(
            Deployment.service_name == service_name
        )

        if start_time is not None:
            statement = statement.where(
                Deployment.deployed_at >= start_time
            )

        if end_time is not None:
            statement = statement.where(
                Deployment.deployed_at <= end_time
            )

        statement = (
            statement
            .order_by(Deployment.deployed_at.desc())
            .limit(limit)
        )

        return list(db.scalars(statement).all())
