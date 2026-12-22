## Context

The fork has no required check names or merge queue. The rolling wheel uses GitHub's built-in token.

## Goals / Non-Goals

Keep useful PR checks and the wheel. Leave the app, release tools and GitHub settings alone.

## Decisions

Delete unused workflows so GitHub stops creating runs. Use the default pull request events and apply the backend filter once per job. Keep strict documentation builds for PRs touching site inputs.

## Risks / Trade-offs

Direct pushes bypass PR tests. Upstream merges can bring workflows back, so check the workflow triggers during sync.
