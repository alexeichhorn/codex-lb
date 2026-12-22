## ADDED Requirements

### Requirement: HTTP compaction shares the Responses body budget

The HTTP ingress guards MUST apply the 128 MiB Responses budget to both raw and decompressed bodies on `/backend-api/codex/responses/compact` and `/v1/responses/compact`. Other paths MUST retain their existing limits.

#### Scenario: Conversation exceeds the general budget

- **WHEN** a compact request exceeds 32 MiB but both representations fit the Responses budget
- **THEN** the request proceeds to normal authorization and validation

#### Scenario: Compaction exceeds the Responses budget

- **WHEN** either the raw or decompressed compact body exceeds the Responses budget
- **THEN** the service returns HTTP 413 with `error.code = payload_too_large` and `error.type = invalid_request_error` before forwarding
