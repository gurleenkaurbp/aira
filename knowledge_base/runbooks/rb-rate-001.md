# Upstream Rate Limiting

Document ID: RB-RATE-001
Service: payment-service
Document type: runbook

# Upstream Rate Limiting

## Symptoms
- HTTP 429 responses increase.
- Retry-after headers are present.
- Request success rate falls under traffic spikes.

## Investigation
1. Inspect response status and retry-after metadata.
2. Compare request rate with provider limits.
3. Review retry and exponential backoff behaviour.
4. Identify traffic bursts and duplicate requests.

## Safe recommendations
Review rate budgets, backoff and request shaping. Do not increase provider quotas automatically.
