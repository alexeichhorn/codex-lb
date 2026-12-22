## Context

Compaction estimated one token per four serialized characters. The same threshold controlled item selection and final validation after image inlining.

## Goals / Non-Goals

Send complete normalized history without changing transport limits, trigger validation, model policy, or replay rules.

## Decisions

Remove the estimate at both stages. Keep normalization, including removal of invalid local fallback items. Resolve file ownership across the supplied history. Preserve upstream error handling and reservation settlement.

## Risks / Trade-offs

Requests can take more memory and bandwidth, and the upstream can reject a context that previously fit after trimming. Clients receive that error through the usual proxy path.
