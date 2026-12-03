
from datetime import datetime

import pytest

from app.db.database import SessionLocal
from app.models.service_health import ServiceHealth
from app.repositories.service_health_repository import (
    ServiceHealthRepository
)
from app.services.service_health_service import ServiceHealthService


def test_service_health_model_and_repository():

    db = SessionLocal()

    try:
        snapshots = ServiceHealthRepository.get_snapshots_by_service(
            db=db,
            service_name="customer-service"
        )

        assert len(snapshots) == 22
        assert snapshots[0].snapshot_id == "H-7001"
        assert snapshots[0].db_pool_utilisation_pct == 100

        timestamps = [item.captured_at for item in snapshots]
        assert timestamps == sorted(timestamps)

        print(f"Customer service snapshots: {len(snapshots)}")

    finally:
        db.close()


def test_health_time_window():

    db = SessionLocal()

    try:
        snapshots = ServiceHealthService.get_health_for_service(
            db=db,
            service_name="customer-service",
            start_time=datetime.fromisoformat(
                "2026-10-01T09:30:00+05:30"
            ),
            end_time=datetime.fromisoformat(
                "2026-10-01T17:30:00+05:30"
            )
        )

        assert len(snapshots) == 3
        assert snapshots[0].snapshot_id == "H-7001"

        print(f"Snapshots in time window: {len(snapshots)}")

    finally:
        db.close()


def test_empty_service_name():

    db = SessionLocal()

    try:
        with pytest.raises(ValueError):
            ServiceHealthService.get_health_for_service(
                db=db,
                service_name=" "
            )

    finally:
        db.close()


def test_invalid_limit():

    db = SessionLocal()

    try:
        with pytest.raises(ValueError):
            ServiceHealthService.get_health_for_service(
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
            ServiceHealthService.get_health_for_service(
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
            ServiceHealthService.get_health_for_service(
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
