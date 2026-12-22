## ADDED Requirements

### Requirement: Fork workflow triggers

In `alexeichhorn/codex-lb`, GitHub Actions SHALL run only PR validation and the rolling dashboard wheel. Upstream requirements for release automation, Pages, labeling, budget workflows and branch protection placeholders apply only to the upstream repository.

#### Scenario: Pull request changes

- **WHEN** a pull request opens, reopens or receives new commits
- **THEN** CI runs once with checks selected by changed paths
- **AND** unrelated backend tests skip before runner or database setup
- **AND** editing metadata or marking the PR ready does not restart CI

#### Scenario: Main advances

- **WHEN** a push updates `main`
- **THEN** only the dashboard wheel workflow runs
