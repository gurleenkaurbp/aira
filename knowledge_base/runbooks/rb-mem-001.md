# JVM Memory Pressure

Document ID: RB-MEM-001
Service: order-service
Document type: runbook

# JVM Memory Pressure

## Symptoms
- Heap utilisation remains high.
- Full garbage collections increase.
- GC pauses correlate with latency and request failures.

## Investigation
1. Compare heap and container memory trends.
2. Inspect GC pause duration and frequency.
3. Review recent release changes and traffic.
4. Collect a heap dump only under approved operational procedures.

## Safe recommendations
Request human review of heap sizing, memory leaks and traffic patterns. Never collect or expose sensitive heap contents automatically.
