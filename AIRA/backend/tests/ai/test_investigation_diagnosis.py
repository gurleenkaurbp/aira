
from app.ai.investigation_orchestrator import InvestigationOrchestrator


def sample_evidence():
    return {
        "incident": {
            "incident_id": "INC-1001",
            "title": "Customer Order API returns HTTP 500 after deployment 2.4.1",
            "opened_at": "2026-10-01T13:30:00+05:30",
        },
        "application_logs": [
            {
                "log_id": "LOG-5001",
                "logged_at": "2026-10-01T13:30:00+05:30",
                "level": "ERROR",
                "message": (
                    "HikariPool-1 - Connection is not available, "
                    "request timed out after 30000ms"
                ),
            },
            {
                "log_id": "LOG-5251",
                "logged_at": "2026-10-01T13:40:00+05:30",
                "level": "WARN",
                "message": "Active database connections reached configured maximum",
            },
        ],
        "deployments": [
            {
                "deployment_id": "DEP-2001",
                "version": "2.4.1",
                "deployed_at": "2026-10-01T16:00:00+05:30",
                "status": "SUCCESS",
            }
        ],
        "service_health": [
            {
                "snapshot_id": "H-7001",
                "captured_at": "2026-10-01T16:30:00+05:30",
                "db_pool_utilisation_pct": 100.0,
                "error_rate_pct": 12.5,
                "p95_latency_ms": 3200,
            },
            {
                "snapshot_id": "H-7002",
                "captured_at": "2026-10-01T16:40:00+05:30",
                "db_pool_utilisation_pct": 100.0,
                "error_rate_pct": 12.5,
                "p95_latency_ms": 3200,
            },
        ],
    }


def test_diagnosis_reports_actual_full_pool_health_snapshots():
    diagnosis = InvestigationOrchestrator._build_deterministic_diagnosis(
        sample_evidence()
    )

    assert (
        "Available health snapshots show database pool utilisation at or above 95%."
        in diagnosis["observed_conditions"]
    )

    assert "H-7001" in diagnosis["diagnosis_evidence_ids"]
    assert "H-7002" in diagnosis["diagnosis_evidence_ids"]


def test_diagnosis_does_not_claim_full_pool_without_supporting_health_data():
    evidence = sample_evidence()
    evidence["service_health"] = [
        {
            "snapshot_id": "H-7003",
            "db_pool_utilisation_pct": 70.0,
        }
    ]

    diagnosis = InvestigationOrchestrator._build_deterministic_diagnosis(
        evidence
    )

    assert not any(
        "utilisation at or above 95%" in condition
        for condition in diagnosis["observed_conditions"]
    )


def test_executive_summary_does_not_blame_later_deployment():
    evidence = sample_evidence()

    diagnosis = InvestigationOrchestrator._build_deterministic_diagnosis(
        evidence
    )

    summary = InvestigationOrchestrator._build_executive_summary(
        evidence,
        diagnosis,
    )

    assert "100.0%" in summary
    assert "LOG-5001" in summary
    assert "DEP-2001" in summary
    assert "cannot explain that initial recorded symptom" in summary
    assert "shortly after deployment" not in summary.lower()

def test_diagnosis_does_not_present_unsupported_alternatives():
    diagnosis = InvestigationOrchestrator._build_deterministic_diagnosis(
        sample_evidence()
    )

    assert diagnosis["alternative_hypotheses"] == []

    assert (
        "does not establish them"
        in diagnosis["alternative_hypotheses_note"]
    )

def test_diagnosis_does_not_invent_connection_timeout():
    evidence = sample_evidence()
    evidence["application_logs"] = [
        {
            "log_id": "LOG-9001",
            "logged_at": "2026-10-01T13:30:00+05:30",
            "level": "INFO",
            "message": "Request received",
        }
    ]
    evidence["service_health"] = []

    diagnosis = InvestigationOrchestrator._build_deterministic_diagnosis(
        evidence
    )

    assert not any(
        "connection acquisition timeouts" in condition
        for condition in diagnosis["observed_conditions"]
    )
    assert diagnosis["confidence"] == "LOW"
    assert diagnosis["diagnosis_evidence_ids"] == []

    
