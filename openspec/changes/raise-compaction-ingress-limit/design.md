## Context

Both HTTP guards call `request_body_limit_for_path` with the application-relative path.

## Goals / Non-Goals

Admit the same history for compaction and generation. Keep routing, authorization and upstream limits unchanged.

## Decisions

Add the two compact paths to the existing exact matches. Prefix matching would also raise the limit on unrelated subpaths.

## Risks / Trade-offs

Larger compact requests can consume more memory. The same fixed cap still bounds each representation independently.
