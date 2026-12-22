## Why

The fork publishes a dashboard wheel. Upstream release jobs fail without a release token, Pages deployment returns 404, and marking a draft ready restarts CI on the same commit.

## What Changes

Keep one path-filtered PR workflow and the existing main wheel. Remove upstream publishing, repository housekeeping and duplicate test runs.

## Capabilities

### Modified Capabilities

- `github-automation` defines which workflows run in the fork.

## Impact

Only GitHub Actions and their workflow tests change. Direct pushes to main build and verify the wheel without running the PR suite.
