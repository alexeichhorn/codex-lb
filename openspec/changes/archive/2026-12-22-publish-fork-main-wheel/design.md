## Context

Hatch already includes built dashboard assets. The versioned release workflow builds them with Bun.

## Goals / Non-Goals

Keep a single install URL across commits and version bumps. Leave release versions, runtime behavior and PyPI publishing alone.

## Decisions

Use a rolling GitHub prerelease named `main-wheel`. Give the wheel a fixed development version in the build checkout so its filename matches its metadata. Use a fresh uvx environment on each launch because a cached environment can keep the previous wheel. Pass the verified wheel to a separate publisher that runs no project code.

## Risks / Trade-offs

GitHub replaces an asset by deleting it before upload. A failed upload may require rerunning the workflow. Serialize publication so two uploads cannot race.
