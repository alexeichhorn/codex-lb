# Getting Started

codex-lb runs with zero configuration — every setting has a working default, and Docker vs. host paths are auto-detected.

## Quick Start

```bash
# Docker (recommended)
docker volume create codex-lb-data
docker run -d --name codex-lb \
  -p 2455:2455 -p 1455:1455 \
  -v codex-lb-data:/var/lib/codex-lb \
  ghcr.io/soju06/codex-lb:latest

# or uvx
uvx codex-lb

# or Nix
nix run github:Soju06/codex-lb
```

Open [localhost:2455](http://localhost:2455) → Add account → Done.

Next: point your coding agent at codex-lb — see [Client Setup](client-setup.md).

## Run the alexeichhorn fork from main

After the first successful [main wheel build](https://github.com/alexeichhorn/codex-lb/actions/workflows/main-wheel.yml), run the proxy with the dashboard included. You only need uv.

```bash
uvx --no-cache --from https://github.com/alexeichhorn/codex-lb/releases/download/main-wheel/codex_lb-0.dev0-py3-none-any.whl codex-lb
```

The [rolling prerelease](https://github.com/alexeichhorn/codex-lb/releases/tag/main-wheel) reuses the same wheel URL and shows the source commit beside the download. `--no-cache` fetches the wheel and its dependencies on each launch so uvx picks up new builds even when the version stays the same.

*Spec: [release-automation](https://github.com/alexeichhorn/codex-lb/tree/main/openspec/specs/release-automation)*

## Remote setup (bootstrap token)

When accessing the dashboard remotely for the first time, a bootstrap token is required to set the initial password.

**Auto-generated (default):** On first startup (no password configured), the server generates a one-time token and prints it to logs:

```bash
docker logs codex-lb
# ============================================
#   Dashboard bootstrap token (first-run):
#   <token>
# ============================================
```

Open the dashboard → enter the token + new password → done. The token is shared across replicas and remains valid until a password is set. In multi-replica setups, replicas must share the same encryption key (the Helm chart default) for restart recovery to work — see [Kubernetes deployment](deployment/kubernetes.md).

**Manual token:** To use a fixed token instead, set the env var before starting:

```bash
docker run -d --name codex-lb \
  -e CODEX_LB_DASHBOARD_BOOTSTRAP_TOKEN=your-secret-token \
  -p 2455:2455 -p 1455:1455 \
  -v codex-lb-data:/var/lib/codex-lb \
  ghcr.io/soju06/codex-lb:latest
```

**Local access** (localhost) bypasses bootstrap entirely — no token needed.

Running behind a reverse proxy or exposing codex-lb to other machines? See [Remote Access](deployment/remote.md) and [Authentication](authentication.md).

---

*Spec: [deployment-installation](https://github.com/Soju06/codex-lb/tree/main/openspec/specs/deployment-installation)*
