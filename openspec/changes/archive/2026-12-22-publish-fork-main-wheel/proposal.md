## Why

Installing the fork from Git leaves out the ignored dashboard build. The proxy starts, but opening the dashboard returns HTTP 503.

## What Changes

Build the frontend on pushes to the fork's main branch. Publish a verified Python wheel at a stable prerelease URL and document how to run it with uvx.

## Capabilities

### Modified Capabilities

- `release-automation`: Distribute the fork's main build independently of versioned releases.

## Impact

Only the fork's publishing job needs repository write access. The existing PyPI, container and release workflows stay unchanged.
