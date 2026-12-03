
from app.db.database import SessionLocal
from app.repositories.application_log_repository import (
    ApplicationLogRepository
)


def test_get_logs_by_incident():

    db = SessionLocal()

    try:
        logs = ApplicationLogRepository.get_logs_by_incident(
            db=db,
            incident_id="INC-1001"
        )

        assert len(logs) == 10

        assert logs[0].log_id == "LOG-5001"
        assert logs[0].level == "ERROR"

        assert logs[-1].log_id == "LOG-5401"

        timestamps = [log.logged_at for log in logs]

        assert timestamps == sorted(timestamps)

        print(f"Retrieved {len(logs)} logs")
        print(f"First log: {logs[0].log_id}")
        print(f"Last log: {logs[-1].log_id}")

    finally:
        db.close()


def test_get_logs_with_limit():

    db = SessionLocal()

    try:
        logs = ApplicationLogRepository.get_logs_by_incident(
            db=db,
            incident_id="INC-1001",
            limit=3
        )

        assert len(logs) == 3

        print(f"Retrieved with limit: {len(logs)}")

    finally:
        db.close()
