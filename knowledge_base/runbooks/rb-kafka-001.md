# Kafka Consumer Lag

Document ID: RB-KAFKA-001
Service: notification-service
Document type: runbook

# Kafka Consumer Lag

## Symptoms
- Consumer lag increases.
- Notifications are delayed.
- Retry and processing exception counts rise.

## Investigation
1. Inspect consumer group lag over time.
2. Check broker connectivity and rebalance events.
3. Review consumer processing exceptions and throughput.
4. Compare recent deployment changes.
5. Determine whether message volume or processing time changed.

## Safe recommendations
Review concurrency, processing time and retry policy with the service owner. Do not alter broker or consumer configuration automatically.
