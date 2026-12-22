## ADDED Requirements

### Requirement: Dashboard wheel for the fork's main branch

On pushes to `alexeichhorn/codex-lb` main, the fork workflow SHALL build the dashboard and package it with the proxy. Only the fork's publish job SHALL have write access. The wheel SHALL be available through one documented uvx command independent of versioned releases.

#### Scenario: A merge updates the fork without a version bump

- **WHEN** a merge to main builds successfully with the same project version
- **THEN** running the same command again installs the new build and serves the dashboard, JavaScript and CSS without a local frontend build

#### Scenario: The wheel lacks dashboard assets

- **WHEN** the wheel lacks the dashboard entry page, JavaScript or CSS
- **THEN** verification fails before the workflow can replace the published wheel

#### Scenario: Another repository receives the workflow

- **WHEN** a push lands on main in any other repository
- **THEN** the fork workflow skips both jobs
