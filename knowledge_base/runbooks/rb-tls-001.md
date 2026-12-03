# TLS Certificate Validation Failure

Document ID: RB-TLS-001
Service: payment-service
Document type: runbook

# TLS Certificate Validation Failure

## Symptoms
- TLS handshake fails.
- Certificate expired or trust chain cannot be built.
- Outbound dependency calls fail.

## Investigation
1. Inspect certificate subject, issuer and expiry metadata.
2. Validate trust chain using approved non-secret diagnostics.
3. Compare certificate rotation events and deployment timeline.

## Safety
Never expose private keys or secret material. Certificate replacement requires authorised human action.
