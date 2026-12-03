# Upstream Dependency Timeout

Document ID: RB-UP-001
Service: payment-service
Document type: runbook

# Upstream Dependency Timeout

## Symptoms
- Calls to a downstream provider exceed configured timeout.
- Circuit breaker opens.
- API latency and errors increase.

## Investigation
1. Correlate trace IDs across caller and dependency.
2. Inspect downstream latency and availability.
3. Review timeout and retry behaviour.
4. Check whether failures began after a deployment or provider event.

## Safe recommendations
Review retry budgets, circuit breaker settings and provider status. Avoid retry storms and do not change production configuration automatically.
