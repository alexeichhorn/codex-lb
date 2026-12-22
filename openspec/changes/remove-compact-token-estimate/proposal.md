## Why

The proxy estimates tokens from escaped JSON length. A screenshot, tool result or large message can cause local history loss or rejection before the model sees the request.

## What Changes

Remove the compact input estimate, history trimming and final size check. Let the upstream enforce its context window. Preserve HTTP admission and ownership checks.

## Capabilities

### Modified Capabilities

- `responses-api-compat` forwards normalized compact history regardless of its estimated token count.

## Impact

Native compact requests and terminal compaction triggers can send larger histories. File references in those histories remain subject to account ownership.
