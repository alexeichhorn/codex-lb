# Fork builds from main

[Wheel requirements](spec.md#requirement-dashboard-wheel-for-the-forks-main-branch)

A Git checkout omits `app/static`, so a source install can serve the API while the dashboard returns 503. Building with Bun before packaging lets Hatch include those files.

The fork's `main-wheel` prerelease uses distribution version `0.dev0` to keep the download URL stable. For example, two merges with application version `1.25.0-beta.9` produce the same wheel filename. The asset label identifies the commit. The tag stays at the initial commit.

In local tests, uvx 0.14.0 reused the old tool environment even after refreshing the package. The [install command](../../../docs/getting-started.md#run-the-alexeichhorn-fork-from-main) bypasses that cache.

The publishing job uses GitHub's workflow token so creating the prerelease does not trigger the versioned release workflow. If an upload fails after GitHub removes the old asset, rerun the workflow for the current main commit.
