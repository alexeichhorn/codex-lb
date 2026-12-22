## MODIFIED Requirements

### Requirement: Upstream Responses event size budget
The default receive limit for upstream Responses SSE events and WebSocket messages SHALL remain 16 MiB. The default outgoing WebSocket `response.create` limit MUST match the 128 MiB Responses ingress budget and apply to the complete serialized message, including account metadata. Both limits MUST be fixed in code. The separate inline-image HTTP bridge limit still applies.

#### Scenario: built-in tool output exceeds the old 2 MiB limit
- **WHEN** upstream Responses traffic includes a single SSE event or websocket message frame larger than 2 MiB but not larger than 16 MiB
- **THEN** the proxy continues processing the event instead of closing the upstream websocket locally with `1009 message too big`

#### Scenario: Media history fits the outgoing budget
- **WHEN** a native WebSocket turn or compaction trigger includes historical audio and the serialized request fits the default budget
- **THEN** the proxy MUST preserve the audio even when the request exceeds 16 MiB

#### Scenario: Final metadata pushes a request over budget
- **WHEN** a native WebSocket request fits during preparation but exceeds 128 MiB after the proxy adds installation metadata
- **THEN** the proxy MUST emit `response.failed` with `payload_too_large` and MUST NOT send the request upstream

#### Scenario: The event budget is not an environment setting
- **WHEN** the process starts with `CODEX_LB_MAX_SSE_EVENT_BYTES` or `CODEX_LB_UPSTREAM_RESPONSE_CREATE_MAX_BYTES` set
- **THEN** the values are ignored, startup logs the removed-setting warning once, and the 16 MiB incoming and 128 MiB default outgoing budgets apply
