# Datasource Configuration Validation

Document ID: RB-DB-002
Service: customer-service
Document type: runbook

# Datasource Configuration Validation

## Symptoms
- Connection pool fails during application startup.
- Authentication or datasource URL errors appear after deployment.
- Database connectivity checks fail.

## Investigation
1. Verify datasource host and database name against approved configuration inventory.
2. Verify secret reference exists without printing secret values.
3. Compare current and previous release configuration metadata.
4. Check network reachability and database availability.

## Safety
Never print passwords, tokens, private keys or full secret values. Do not change configuration automatically.
