# HTTP Worker Thread Saturation

Document ID: RB-THREAD-001
Service: order-service
Document type: runbook

# HTTP Worker Thread Saturation

## Symptoms
- Active request threads reach the configured maximum.
- Request queue grows.
- Latency increases even when CPU is moderate.

## Investigation
1. Review active thread count and queue size.
2. Inspect blocked calls and thread dumps through approved procedures.
3. Check slow downstream dependencies.
4. Compare traffic and deployment changes.

## Safe recommendations
Identify blocking operations and dependency latency. Do not increase thread pools without capacity review.
