# Disk Space Pressure

Document ID: RB-DISK-001
Service: inventory-service
Document type: runbook

# Disk Space Pressure

## Symptoms
- Filesystem usage approaches capacity.
- Writes fail with no-space errors.
- Log partition growth is abnormal.

## Investigation
1. Identify affected filesystem and mount.
2. Review log rotation and temporary-file growth.
3. Check recent volume or traffic changes.
4. Confirm whether application writes are failing.

## Safe recommendations
Escalate cleanup or capacity changes to an authorised operator. Never delete files automatically.
