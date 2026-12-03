
import pytest

from app.db.database import SessionLocal
from app.services.application_log_service import ApplicationLogService


def test_get_logs_for_incident():

    db = SessionLocal()

    try:
        logs = ApplicationLogService.get_logs_for_incident(
            db=db,
            incident_id="INC-1001"
        )

        assert len(logs) == 10
        assert logs[0].log_id == "LOG-5001"

        print(f"Service retrieved {len(logs)} logs")

    finally:
        db.close()


def test_empty_incident_id():

    db = SessionLocal()

    try:
        with pytest.raises(ValueError):
            ApplicationLogService.get_logs_for_incident(
                db=db,
                incident_id=" "
            )

    finally:
        db.close()


def test_invalid_limit():

    db = SessionLocal()

    try:
        with pytest.raises(ValueError):
            ApplicationLogService.get_logs_for_incident(
                db=db,
                incident_id="INC-1001",
                limit=0
            )

    finally:
        db.close()


def test_limit_exceeds_maximum():

    db = SessionLocal()

    try:
        with pytest.raises(ValueError):
            ApplicationLogService.get_logs_for_incident(
                db=db,
                incident_id="INC-1001",
                limit=1000
            )

    finally:
        db.close()
