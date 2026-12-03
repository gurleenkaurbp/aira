
from sqlalchemy import select

from app.db.database import SessionLocal
from app.models.application_log import ApplicationLog


def test_application_log_model():
    db = SessionLocal()

    try:
        statement = (
            select(ApplicationLog)
            .where(ApplicationLog.incident_id == "INC-1001")
            .order_by(ApplicationLog.logged_at)
        )

        logs = db.scalars(statement).all()

        assert len(logs) == 10

        first_log = logs[0]

        assert first_log.log_id == "LOG-5001"
        assert first_log.incident_id == "INC-1001"
        assert first_log.service_name == "customer-service"
        assert first_log.level == "ERROR"

        print(f"Total logs retrieved: {len(logs)}")

    finally:
        db.close()
