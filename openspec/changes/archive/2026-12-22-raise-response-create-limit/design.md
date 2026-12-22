## Context

The WebSocket receive ceiling previously determined how much history a client could send.

## Goals / Non-Goals

Allow larger outgoing turns without changing HTTP transport selection, compaction or retry eligibility.

## Decisions

Reuse the Responses ingress constant. Preparation, retry serialization and the final check after installation metadata all read the same default. Keep the separate 64 MiB inline-image bridge override.

## Risks / Trade-offs

The streaming client reserves up to four maximum requests in aggregate. Temporary copies consume additional memory. A peer can still close with 1009, so the existing replay restrictions remain necessary.
