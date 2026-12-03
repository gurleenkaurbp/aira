export interface TokenResponse { access_token:string; token_type:string; expires_in?:number }
export interface Incident { incident_id:string; title:string; description:string; severity:string; status:string; service_name:string; environment:string; opened_at:string; updated_at:string }
export interface ApplicationLog { log_id:string; incident_id?:string|null; service_name:string; logged_at:string; level:string; logger:string; message:string; trace_id:string }
export interface Deployment { deployment_id:string; service_name:string; version:string; environment:string; deployed_at:string; status:string; change_summary:string }
export interface ServiceHealth { snapshot_id:string; service_name:string; captured_at:string; cpu_pct:number; memory_pct:number; error_rate_pct:number; p95_latency_ms:number; db_pool_utilisation_pct:number; availability_pct:number }
export interface InvestigationSummary { investigation_id:string; incident_id:string|null; requested_by:string; user_role:string; mode:string; model_name:string|null; prompt_version:string|null; status:string; started_at:string; completed_at:string|null; total_latency_ms:number|null }
export interface EvidenceReference { evidence_id:string; evidence_type:string; supports:string }
export interface RecommendedAction { action:string; priority?:string; rationale?:string; approval_required?:boolean }
export interface InvestigationReport { incident_id?:string; executive_summary?:string; probable_root_cause?:string; confidence?:string; evidence_references?:EvidenceReference[]; observed_conditions?:string[]; missing_evidence?:string[]; recommended_actions?:RecommendedAction[]; recommendation_note?:string; investigation_metadata?:Record<string,unknown>; [key:string]:unknown }
export interface InvestigationResult { investigation_id:string; incident_id:string; status:string; total_latency_ms?:number|null; report?:InvestigationReport }
export interface InvestigationDetail extends InvestigationSummary { report:InvestigationReport|null }
