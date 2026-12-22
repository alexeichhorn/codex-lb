## Why

Compaction sends the conversation that the client needs to shorten. A 34.7 MiB history fits a regular Responses request but hits the general 32 MiB HTTP limit during compaction.

## What Changes

Apply the existing 128 MiB Responses budget to both raw and decompressed HTTP bodies on the native and v1 compact endpoints.

## Capabilities

### Modified Capabilities

- `responses-api-compat` extends Responses HTTP admission to compaction.

## Impact

Only the two compact paths join the existing route list. Other HTTP budgets, WebSocket limits and upstream forwarding stay unchanged.
