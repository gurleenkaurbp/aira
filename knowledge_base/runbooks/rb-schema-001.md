# Database Schema Mismatch

Document ID: RB-SCHEMA-001
Service: inventory-service
Document type: runbook

# Database Schema Mismatch

## Symptoms
- Missing-column or SQL grammar exceptions.
- Application version expects a schema not present in the database.
- Migration history differs from release expectations.

## Investigation
1. Compare application release with migration version metadata.
2. Identify the missing or incompatible schema element.
3. Review migration execution logs.
4. Confirm whether deployment sequencing was correct.

## Safety
Never run schema-changing SQL automatically. Recommend a reviewed migration plan.
