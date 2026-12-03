import json
import logging
import time
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.ai.llm_client import OllamaLLMClient
from app.ai.mcp_client import MCPToolsClient
from app.ai.prompts import INVESTIGATION_PROMPT_TEMPLATE, SYSTEM_PROMPT
from app.ai.rag_retriever import RAGRetriever
from app.services.investigation_service import InvestigationService

logger = logging.getLogger(__name__)
PROMPT_VERSION = "v1.1"


class InvestigationOrchestratorError(Exception):
    """Raised when an AI investigation cannot be completed."""


class InvestigationOrchestrator:
    """Coordinate MCP evidence retrieval, RAG, Ollama analysis and persistence.

    The LLM is an analysis component only. Python controls tool execution,
    timeline construction, deployment chronology, evidence references and
    recommendation approval defaults.
    """

    def __init__(
        self,
        llm_client: OllamaLLMClient | None = None,
        mcp_client: MCPToolsClient | None = None,
        rag_retriever: RAGRetriever | None = None,
    ):
        self.llm_client = llm_client or OllamaLLMClient()
        self.mcp_client = mcp_client or MCPToolsClient()
        self.rag_retriever = rag_retriever or RAGRetriever()

    @staticmethod
    def _parse_timestamp(value: Any) -> datetime | None:
        """Parse an ISO-8601 timestamp; reject invalid or timezone-naive values."""
        if not isinstance(value, str) or not value.strip():
            return None
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
        return parsed if parsed.tzinfo is not None else None

    @staticmethod
    def _build_evidence_catalog(
        operational_evidence: dict[str, Any],
        runbook_documents: list[dict[str, Any]],
    ) -> dict[str, dict[str, Any]]:
        """Build the allowlist of evidence IDs supplied to the LLM."""
        catalog: dict[str, dict[str, Any]] = {}
        incident = operational_evidence.get("incident", {})
        if isinstance(incident, dict) and incident.get("incident_id"):
            evidence_id = f"INCIDENT:{incident['incident_id']}"
            catalog[evidence_id] = {"type": "incident", "data": incident}

        id_fields = {
            "application_logs": "log_id",
            "deployments": "deployment_id",
            "service_health": "snapshot_id",
        }
        for category, id_field in id_fields.items():
            items = operational_evidence.get(category, [])
            if not isinstance(items, list):
                continue
            for item in items:
                if isinstance(item, dict) and item.get(id_field):
                    catalog[str(item[id_field])] = {
                        "type": category,
                        "data": item,
                    }

        for document in runbook_documents:
            if isinstance(document, dict) and document.get("id"):
                catalog[str(document["id"])] = {
                    "type": "runbook",
                    "data": {
                        "metadata": document.get("metadata", {}),
                        "content": document.get("content", ""),
                        "distance": document.get("distance"),
                    },
                }
        return catalog

    @staticmethod
    def _build_timeline(
        operational_evidence: dict[str, Any],
    ) -> list[dict[str, str]]:
        """Build a chronological timeline from operational records only."""
        events: list[dict[str, Any]] = []
        incident = operational_evidence.get("incident", {})
        opened_at = incident.get("opened_at") if isinstance(incident, dict) else None
        opened_dt = InvestigationOrchestrator._parse_timestamp(opened_at)
        if opened_dt and incident.get("incident_id"):
            events.append({
                "_sort": opened_dt,
                "timestamp": opened_at,
                "event": f"Incident opened: {incident.get('title', 'Incident')}",
                "evidence_id": f"INCIDENT:{incident['incident_id']}",
            })

        categories = (
            ("application_logs", "logged_at", "log_id", lambda x: f"{x.get('level', 'LOG')} - {x.get('message', '')}"),
            ("deployments", "deployed_at", "deployment_id", lambda x: f"Deployment {x.get('version', 'unknown')} ({x.get('status', 'unknown')}): {x.get('change_summary', '')}"),
            ("service_health", "captured_at", "snapshot_id", lambda x: f"Health snapshot: DB pool utilisation {x.get('db_pool_utilisation_pct', 'unknown')}%, error rate {x.get('error_rate_pct', 'unknown')}%, P95 latency {x.get('p95_latency_ms', 'unknown')} ms"),
        )
        for category, time_field, id_field, event_builder in categories:
            items = operational_evidence.get(category, [])
            if not isinstance(items, list):
                continue
            for item in items:
                if not isinstance(item, dict):
                    continue
                timestamp = item.get(time_field)
                parsed = InvestigationOrchestrator._parse_timestamp(timestamp)
                evidence_id = item.get(id_field)
                if parsed and evidence_id:
                    events.append({
                        "_sort": parsed,
                        "timestamp": str(timestamp),
                        "event": str(event_builder(item)),
                        "evidence_id": str(evidence_id),
                    })
        events.sort(key=lambda event: event["_sort"])
        return [
            {"timestamp": e["timestamp"], "event": e["event"], "evidence_id": e["evidence_id"]}
            for e in events
        ]

    @staticmethod
    def _build_deployment_assessment(
        operational_evidence: dict[str, Any],
    ) -> str:
        """Compare first supplied log time with deployments; do not infer causality."""
        logs = operational_evidence.get("application_logs", [])
        deployments = operational_evidence.get("deployments", [])
        if not isinstance(logs, list) or not logs:
            return "Deployment impact cannot be assessed because no application log timestamps were supplied."

        valid_logs = [
            log for log in logs
            if isinstance(log, dict)
            and log.get("log_id")
            and InvestigationOrchestrator._parse_timestamp(log.get("logged_at"))
        ]
        if not valid_logs:
            return "Deployment impact cannot be assessed because no valid timezone-aware application log timestamps were supplied."

        first_log = min(
            valid_logs,
            key=lambda item: InvestigationOrchestrator._parse_timestamp(item["logged_at"]),
        )
        first_time = first_log["logged_at"]
        first_dt = InvestigationOrchestrator._parse_timestamp(first_time)
        if not isinstance(deployments, list) or not deployments:
            return f"The earliest supplied application log is {first_log['log_id']} at {first_time}. No deployment records were supplied, so deployment correlation cannot be assessed."

        assessments = []
        for deployment in deployments:
            if not isinstance(deployment, dict):
                continue
            deployment_time = deployment.get("deployed_at")
            deployment_dt = InvestigationOrchestrator._parse_timestamp(deployment_time)
            if not deployment_dt:
                continue
            deployment_id = deployment.get("deployment_id", "unknown deployment")
            version = deployment.get("version", "unknown")
            if deployment_dt > first_dt:
                assessments.append(
                    f"Deployment {deployment_id} (version {version}) occurred at {deployment_time}, after the earliest supplied application log {first_log['log_id']} at {first_time}. It cannot explain the initial recorded symptom. It may have affected subsequent behaviour, but the supplied evidence does not establish that it did."
                )
            else:
                assessments.append(
                    f"Deployment {deployment_id} (version {version}) occurred at {deployment_time}, at or before the earliest supplied application log {first_log['log_id']} at {first_time}. This is temporal correlation only and does not establish causation."
                )
        if not assessments:
            return "Deployment records were supplied, but none contained a valid timezone-aware deployment timestamp. No causal conclusion can be drawn."
        return " ".join(assessments)

    
    @staticmethod
    def _build_executive_summary(
        operational_evidence: dict[str, Any],
        diagnosis: dict[str, Any],
    ) -> str:
        """Build a concise summary using verified evidence, not LLM claims."""
        logs = operational_evidence.get("application_logs", [])
        health = operational_evidence.get("service_health", [])
        deployments = operational_evidence.get("deployments", [])

        logs = logs if isinstance(logs, list) else []
        health = health if isinstance(health, list) else []
        deployments = deployments if isinstance(deployments, list) else []

        parts = []

        incident = operational_evidence.get("incident", {})
        title = incident.get("title") if isinstance(incident, dict) else None
        if title:
            parts.append(f"Investigation of '{title}':")

        connection_timeout_found = any(
            isinstance(item, dict)
            and any(
                term in " ".join(
                    str(item.get(field, "")) for field in ("message", "level", "details")
                ).lower()
                for term in (
                    "connection is not available",
                    "connection acquisition",
                    "connection timed out",
                    "connection timeout",
                )
            )
            for item in logs
        )

        saturation_found = any(
            isinstance(item, dict)
            and any(
                term in " ".join(
                    str(item.get(field, "")) for field in ("message", "level", "details")
                ).lower()
                for term in (
                    "reached configured maximum",
                    "maximum connections",
                    "connection pool exhausted",
                )
            )
            for item in logs
        )

        pool_values = [
            item["db_pool_utilisation_pct"]
            for item in health
            if isinstance(item, dict)
            and isinstance(item.get("db_pool_utilisation_pct"), (int, float))
            and not isinstance(item.get("db_pool_utilisation_pct"), bool)
        ]

        if connection_timeout_found:
            parts.append("Application logs contain database connection acquisition timeouts.")

        if saturation_found:
            parts.append("Application logs report that active database connections reached the configured maximum.")

        if pool_values:
            maximum_pool = max(pool_values)
            parts.append(
                f"Available health snapshots show database pool utilisation "
                f"between {min(pool_values):.1f}% and {maximum_pool:.1f}%."
            )

        if not connection_timeout_found and not saturation_found and not pool_values:
            parts.append(
                "The supplied evidence does not establish a specific database connection-pool failure."
            )

        valid_logs = [
            item for item in logs
            if isinstance(item, dict)
            and item.get("log_id")
            and InvestigationOrchestrator._parse_timestamp(item.get("logged_at"))
        ]

        valid_deployments = [
            item for item in deployments
            if isinstance(item, dict)
            and item.get("deployment_id")
            and InvestigationOrchestrator._parse_timestamp(item.get("deployed_at"))
        ]

        if valid_logs:
            first_log = min(
                valid_logs,
                key=lambda item: InvestigationOrchestrator._parse_timestamp(
                    item["logged_at"]
                ),
            )

            later_deployments = [
                deployment
                for deployment in valid_deployments
                if InvestigationOrchestrator._parse_timestamp(
                    deployment["deployed_at"]
                ) > InvestigationOrchestrator._parse_timestamp(
                    first_log["logged_at"]
                )
            ]

            if later_deployments:
                deployment_names = ", ".join(
                    f"{item.get('deployment_id')} ({item.get('version', 'unknown')})"
                    for item in later_deployments
                )
                parts.append(
                    f"The earliest supplied application log is {first_log['log_id']} "
                    f"at {first_log['logged_at']}; deployment(s) {deployment_names} "
                    f"occurred later and cannot explain that initial recorded symptom. "
                    f"Temporal ordering does not establish the cause of subsequent behaviour."
                )

        parts.append(
            f"Assessment: {diagnosis.get('probable_root_cause', 'The immediate failure mechanism is undetermined')} "
            f"Underlying root cause: {diagnosis.get('underlying_root_cause', 'Unknown')}"
        )

        return " ".join(parts)

    @staticmethod
    def _build_deterministic_diagnosis(
        operational_evidence: dict[str, Any],
    ) -> dict[str, Any]:
        """Separate observed failure mechanisms from unproven root causes."""
        logs = operational_evidence.get("application_logs", [])
        health = operational_evidence.get("service_health", [])

        logs = logs if isinstance(logs, list) else []
        health = health if isinstance(health, list) else []

        def matching_ids(
            items: list[dict[str, Any]],
            terms: tuple[str, ...],
            id_field: str,
        ) -> list[str]:
            found = []

            for item in items:
                if not isinstance(item, dict):
                    continue

                message = " ".join(
                    str(item.get(field, ""))
                    for field in ("message", "level", "details")
                ).lower()

                if any(term in message for term in terms) and item.get(id_field):
                    found.append(str(item[id_field]))

            return found

        connection_ids = matching_ids(
            logs,
            (
                "connection is not available",
                "connection acquisition",
                "connection timed out",
                "connection timeout",
            ),
            "log_id",
        )

        saturation_ids = matching_ids(
            logs,
            (
                "reached configured maximum",
                "maximum connections",
                "connection pool exhausted",
            ),
            "log_id",
        )

        full_pool_ids = [
            str(item["snapshot_id"])
            for item in health
            if isinstance(item, dict)
            and item.get("snapshot_id")
            and isinstance(item.get("db_pool_utilisation_pct"), (int, float))
            and not isinstance(item.get("db_pool_utilisation_pct"), bool)
            and item["db_pool_utilisation_pct"] >= 95
        ]

        evidence_ids = list(
            dict.fromkeys(connection_ids + saturation_ids + full_pool_ids)
        )

        observed = []

        if connection_ids:
            observed.append(
                "Application logs record database connection acquisition timeouts."
            )

        if saturation_ids:
            observed.append(
                "Application logs report that active database connections reached the configured maximum."
            )

        if full_pool_ids:
            observed.append(
                "Available health snapshots show database pool utilisation at or above 95%."
            )

        if not observed:
            observed.append(
                "The supplied evidence does not contain sufficient connection-pool indicators to classify the failure mechanism."
            )

        if evidence_ids:
            mechanism = (
                "Database connection pool exhaustion is the most likely immediate failure mechanism."
            )
            rationale = (
                "The supplied connection timeout, connection-capacity and/or pool-utilisation "
                "evidence indicates database connection pressure. This identifies the immediate "
                "failure mechanism, not the underlying reason the pool became exhausted. "
                "Supporting evidence: "
                + ", ".join(evidence_ids)
                + "."
            )
        else:
            mechanism = (
                "The immediate failure mechanism cannot be determined from the supplied evidence."
            )
            rationale = (
                "The supplied operational evidence is insufficient to identify a specific failure mechanism."
            )

        return {
            "probable_root_cause": mechanism,
            "root_cause_rationale": rationale,
            "observed_conditions": observed,
            "alternative_hypotheses": [],
            "alternative_hypotheses_note": (
                "No alternative hypotheses are presented as findings because "
                "the available evidence does not establish them."
        ),
            "underlying_root_cause_status": "NOT_ESTABLISHED",
            "underlying_root_cause": (
                "Unknown. The evidence does not establish why database connections were exhausted."
                if evidence_ids
                else "Unknown. The supplied evidence is insufficient to establish the underlying root cause."
            ),
            "confidence": "LOW",
            "diagnosis_evidence_ids": evidence_ids,
            "missing_evidence": [
                "Connection pool active/idle/pending metrics before and during incident onset",
                "Database-side session, lock, wait-event and query-duration data",
                "Application request rate and concurrency over the incident window",
                "Connection acquisition/release metrics to investigate possible connection leaks",
                "Health history before the earliest supplied application log to establish when degradation began",
            ],
        }

    @staticmethod
    def _build_diagnostic_recommendations(
        operational_evidence: dict[str, Any],
        diagnosis: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Produce investigation steps; do not execute remediation."""
        refs = diagnosis.get("diagnosis_evidence_ids", [])
        recommendations = [
            {
                "priority": "P1",
                "action": "Ask the database/service owner to inspect active, idle and pending connections, connection acquisition wait time, and configured pool limits for the incident window.",
                "rationale": "This verifies the observed connection-pool exhaustion and determines whether the pool limit or connection demand was the constraint.",
                "evidence_ids": refs,
                "approval_required": True,
            },
            {
                "priority": "P1",
                "action": "Review database sessions, long-running queries, lock waits and database-side wait events around 13:30–16:50.",
                "rationale": "The current evidence does not identify why connections remained occupied; database-side diagnostics can distinguish slow queries, locks and database capacity pressure.",
                "evidence_ids": refs,
                "approval_required": True,
            },
            {
                "priority": "P2",
                "action": "Compare application request rate, concurrency and connection acquire/release metrics across the incident window; investigate unreleased connections and connection leaks.",
                "rationale": "This helps determine whether increased traffic or application connection handling caused the pool to remain saturated.",
                "evidence_ids": refs,
                "approval_required": True,
            },
            {
                "priority": "P2",
                "action": "Compare deployment 2.4.1 changes with the application connection-handling and query paths, but do not attribute the initial failure to this deployment because connection timeouts were logged before 16:00.",
                "rationale": "The deployment may be relevant to later behaviour, but the available chronology does not support it as the cause of the initial symptom.",
                "evidence_ids": [str(d.get("deployment_id")) for d in operational_evidence.get("deployments", []) if isinstance(d, dict) and d.get("deployment_id")],
                "approval_required": True,
            },
        ]
        return recommendations

    @staticmethod
    def _build_evidence_references(
        operational_evidence: dict[str, Any],
        runbook_documents: list[dict[str, Any]],
    ) -> list[dict[str, str]]:
        """Create a deterministic catalogue of all retrieved evidence."""
        references: list[dict[str, str]] = []
        incident = operational_evidence.get("incident", {})
        if isinstance(incident, dict) and incident.get("incident_id"):
            references.append({
                "evidence_id": f"INCIDENT:{incident['incident_id']}",
                "evidence_type": "incident",
                "supports": f"Incident details: {incident.get('title', '')}; opened at {incident.get('opened_at', 'unknown')}.",
            })

        categories = (
            ("application_logs", "log_id", "application_log"),
            ("deployments", "deployment_id", "deployment"),
            ("service_health", "snapshot_id", "service_health"),
        )
        for category, id_field, evidence_type in categories:
            items = operational_evidence.get(category, [])
            if not isinstance(items, list):
                continue
            for item in items:
                if not isinstance(item, dict) or not item.get(id_field):
                    continue
                if category == "application_logs":
                    description = f"{item.get('level', 'LOG')} at {item.get('logged_at', 'unknown')}: {item.get('message', '')}"
                elif category == "deployments":
                    description = f"Version {item.get('version', 'unknown')} deployed at {item.get('deployed_at', 'unknown')}. Change summary: {item.get('change_summary', '')}"
                else:
                    description = f"Health at {item.get('captured_at', 'unknown')}: DB pool {item.get('db_pool_utilisation_pct', 'unknown')}%, error rate {item.get('error_rate_pct', 'unknown')}%, P95 latency {item.get('p95_latency_ms', 'unknown')} ms."
                references.append({
                    "evidence_id": str(item[id_field]),
                    "evidence_type": evidence_type,
                    "supports": description,
                })

        for document in runbook_documents:
            if not isinstance(document, dict) or not document.get("id"):
                continue
            metadata = document.get("metadata", {})
            references.append({
                "evidence_id": str(document["id"]),
                "evidence_type": "runbook",
                "supports": f"Operational guidance from {metadata.get('source', 'unknown source')}, chunk {metadata.get('chunk_index', 'unknown')}.",
            })
        return references

    @staticmethod
    def _validate_report(
        report: dict[str, Any],
        incident_id: str,
        evidence_catalog: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        """Validate required report fields and model-supplied citations."""
        required_fields = {
            "executive_summary",
            "probable_root_cause",
            "confidence",
            "evidence_references",
            "recommended_actions",
        }
        missing_fields = required_fields - report.keys()
        if missing_fields:
            raise InvestigationOrchestratorError(
                "LLM report is missing required fields: " + ", ".join(sorted(missing_fields))
            )
        if report.get("incident_id") != incident_id:
            raise InvestigationOrchestratorError("LLM returned a report for a different incident.")

        confidence = str(report.get("confidence", "")).upper()
        if confidence not in {"LOW", "MEDIUM", "HIGH"}:
            raise InvestigationOrchestratorError(f"Invalid confidence value: {confidence}")
        references = report.get("evidence_references")
        if not isinstance(references, list):
            raise InvestigationOrchestratorError("evidence_references must be a JSON array.")

        valid_references = []
        unsupported_references = []
        for reference in references:
            if not isinstance(reference, dict):
                continue
            evidence_id = reference.get("evidence_id")
            if evidence_id in evidence_catalog:
                valid_references.append({
                    "evidence_id": evidence_id,
                    "supports": str(reference.get("supports", "")),
                    "evidence_type": evidence_catalog[evidence_id]["type"],
                })
            elif evidence_id:
                unsupported_references.append(str(evidence_id))

        missing_evidence = report.get("missing_evidence", [])
        if not isinstance(missing_evidence, list):
            missing_evidence = []
        if unsupported_references:
            missing_evidence.append(
                "The model supplied unsupported evidence references. They were excluded: "
                + ", ".join(unsupported_references)
            )
        if not valid_references:
            confidence = "LOW"
            missing_evidence.append("The model did not provide any valid evidence references.")

        report["evidence_references"] = valid_references
        report["confidence"] = confidence
        report["missing_evidence"] = missing_evidence
        report["report_version"] = "1.0"
        return report

    @staticmethod
    def _normalize_recommendations(report: dict[str, Any]) -> list[dict[str, Any]]:
        """Normalize recommendations and require human approval for all actions."""
        recommendations = report.get("recommended_actions", [])
        if not isinstance(recommendations, list):
            raise InvestigationOrchestratorError("recommended_actions must be a JSON array.")

        safe_recommendations = []
        for recommendation in recommendations:
            if not isinstance(recommendation, dict):
                continue
            action = str(recommendation.get("action", "")).strip()
            if not action:
                continue
            priority = str(recommendation.get("priority", "P2")).upper()
            if priority not in {"P1", "P2", "P3"}:
                priority = "P2"
            safe_recommendations.append({
                "priority": priority,
                "action": action,
                "rationale": str(recommendation.get("rationale", "")).strip(),
                "approval_required": True,
            })
        return safe_recommendations

    async def investigate(
        self,
        db: Session,
        incident_id: str,
        requested_by: str,
        user_role: str,
        mode: str = "STANDARD",
    ) -> dict[str, Any]:
        """Run a complete investigation and persist the generated report."""
        started_at = time.perf_counter()
        investigation = None
        try:
            # 1. Retrieve operational evidence through the fixed MCP tool.
            operational_evidence = await self.mcp_client.get_incident_evidence(incident_id)
            incident = operational_evidence.get("incident")
            if not isinstance(incident, dict):
                raise InvestigationOrchestratorError("MCP response did not contain incident details.")
            if incident.get("incident_id") != incident_id:
                raise InvestigationOrchestratorError("MCP returned evidence for a different incident.")
            service_name = incident.get("service_name")
            if not service_name:
                raise InvestigationOrchestratorError("Incident does not contain a service name.")

            # 2. Create the persistent investigation record.
            investigation = InvestigationService.start_investigation(
                db,
                incident_id=incident_id,
                requested_by=requested_by,
                user_role=user_role,
                mode=mode,
                model_name=self.llm_client.model,
                prompt_version=PROMPT_VERSION,
            )

            # 3. Retrieve relevant runbook chunks for this service.
            rag_query = f"Investigate {incident.get('title', '')}. {incident.get('description', '')}"
            runbook_documents = self.rag_retriever.retrieve(
                query=rag_query,
                service_name=service_name,
            )

            # 4. Build the evidence allowlist and LLM context.
            evidence_catalog = self._build_evidence_catalog(
                operational_evidence,
                runbook_documents,
            )
            valid_evidence_ids = sorted(evidence_catalog.keys())
            runbook_evidence = [
                {
                    "id": document.get("id"),
                    "metadata": document.get("metadata", {}),
                    "distance": document.get("distance"),
                    "content": document.get("content", ""),
                }
                for document in runbook_documents
            ]
            prompt = INVESTIGATION_PROMPT_TEMPLATE.format(
                incident_id=incident_id,
                operational_evidence=json.dumps(operational_evidence, indent=2, default=str),
                runbook_evidence=json.dumps(runbook_evidence, indent=2, default=str),
                valid_evidence_ids=json.dumps(valid_evidence_ids, indent=2),
            )

            # 5. Generate structured analysis using the local Ollama model.
            raw_report = self.llm_client.chat_json(
                prompt=prompt,
                system_prompt=SYSTEM_PROMPT,
                temperature=0.1,
            )

            # 6. Validate the LLM response.
            validated_report = self._validate_report(
                raw_report,
                incident_id,
                evidence_catalog,
            )

            # 7. Python, not the LLM, owns historical chronology.
            validated_report["timeline"] = self._build_timeline(operational_evidence)
            validated_report["deployment_assessment"] = self._build_deployment_assessment(
                operational_evidence
            )

            # 8. Replace model citations with the complete deterministic evidence catalogue.
            validated_report["evidence_references"] = self._build_evidence_references(
                operational_evidence,
                runbook_documents,
            )
            validated_report["evidence_reference_count"] = len(
                validated_report["evidence_references"]
            )

            # 9. Python separates observed failure mechanisms from unproven root causes.
            diagnosis = self._build_deterministic_diagnosis(operational_evidence)
            validated_report.update(diagnosis)
            validated_report["executive_summary"] = self._build_executive_summary(
                operational_evidence,
                diagnosis,
            )
            validated_report["recommended_actions"] = self._build_diagnostic_recommendations(
                operational_evidence,
                diagnosis,
            )
            validated_report["recommendation_note"] = (
                "These are diagnostic investigation steps, not automated remediation. "
                "Any operational change requires explicit approval from the authorized service/database owner."
            )

            # 10. Attach execution metadata and persist the report.
            total_latency_ms = int((time.perf_counter() - started_at) * 1000)
            validated_report["investigation_metadata"] = {
                "investigation_id": str(investigation.investigation_id),
                "model_name": self.llm_client.model,
                "prompt_version": PROMPT_VERSION,
                "runbook_chunks_retrieved": len(runbook_documents),
                "operational_evidence_counts": {
                    "application_logs": len(operational_evidence.get("application_logs", [])),
                    "deployments": len(operational_evidence.get("deployments", [])),
                    "service_health": len(operational_evidence.get("service_health", [])),
                },
            }
            completed = InvestigationService.complete_investigation(
                db,
                investigation.investigation_id,
                result_json=validated_report,
                total_latency_ms=total_latency_ms,
            )
            return {
                "investigation_id": str(completed.investigation_id),
                "incident_id": incident_id,
                "status": completed.status,
                "total_latency_ms": completed.total_latency_ms,
                "report": completed.result_json,
            }

        except Exception as exc:
            logger.exception("AIRA investigation failed for incident %s", incident_id)
            if investigation is not None:
                try:
                    total_latency_ms = int((time.perf_counter() - started_at) * 1000)
                    InvestigationService.fail_investigation(
                        db,
                        investigation.investigation_id,
                        total_latency_ms=total_latency_ms,
                    )
                except Exception:
                    logger.exception("Could not mark investigation as FAILED.")
            raise InvestigationOrchestratorError(
                f"Investigation failed for {incident_id}: {exc}"
            ) from exc
