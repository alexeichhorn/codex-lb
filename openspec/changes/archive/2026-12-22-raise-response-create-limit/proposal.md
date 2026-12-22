## Why

Codex resends history on normal turns and compaction requests. A 15 MiB send limit rejects audio histories that fit the 128 MiB Responses ingress limit.

## What Changes

- Use the Responses ingress budget for the default outgoing WebSocket request limit.
- Preserve inbound limits, transport selection, bridge image rules and replay checks.

## Capabilities

### Modified Capabilities

- `responses-api-compat` sets independent send and receive limits.

## Impact

The streaming client's existing four-request aggregate allowance grows to 512 MiB of serialized data. Upstream services may impose lower limits. The deployment guide references the Responses limits.
