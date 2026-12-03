# Database Connection Pool Exhaustion

Document ID: RB-DB-001
Service: customer-service
Document type: runbook

# Database Connection Pool Exhaustion

## Symptoms
- Connection acquisition timeout exceptions.
- Active connections at configured maximum.
- API latency and HTTP 5xx errors increase.
- Slow queries or leaked connections may keep connections occupied.

## Investigation
1. Compare pool utilisation with configured maximum.
2. Inspect connection acquisition timeout counts.
3. Review slow query duration and database saturation.
4. Check whether connections are closed in all code paths.
5. Compare pool settings and application changes with the previous release.

## Safe recommendations
- Collect thread dumps and database connection statistics.
- Review connection lifecycle and slow queries.
- Propose configuration changes for human review.
- Do not automatically change pool size or restart services.
