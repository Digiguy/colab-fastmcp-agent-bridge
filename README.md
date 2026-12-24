# colab-fastmcp-agent-bridge

Two ways to run a **FastMCP Streamable HTTP (`2025-03-26+`)** bridge:

1. **Google Colab (ephemeral, one-time collapsing `SessionGate`)**: Open [`colab_fastmcp_agent_bridge.ipynb`](https://colab.research.google.com/github/Digiguy/colab-fastmcp-agent-bridge/blob/main/colab_fastmcp_agent_bridge.ipynb) directly in Colab.
2. **Google Cloud Run (persistent, Secret Manager + GitHub Actions)**: Deploy `cloudrun/` using Workload Identity Federation (`.github/workflows/deploy-cloudrun.yml`).

## Quick Links

- **Direct GitHub → Colab launch:** [Open in Colab](https://colab.research.google.com/github/Digiguy/colab-fastmcp-agent-bridge/blob/main/colab_fastmcp_agent_bridge.ipynb)
- **Primary Drive copy:** `.GeminIChat/ColabNotebooks/colab_fastmcp_agent_bridge_v2.ipynb`

## Auth & Secret Hygiene

| Environment | Where Long-Term Secrets Live | Runtime Token Model |
|---|---|---|
| **Google Colab** | **Colab Secrets (`google.colab.userdata`)** — key icon on left sidebar, **Notebook access** ON (`NGROK_AUTHTOKEN`, `CLOUDFLARE_TUNNEL_TOKEN`) | **One-time collapsing `SessionGate`** in VM RAM: single-use `bootstrap_nonce` burned on first valid `initialize`, locked to one `Mcp-Session-Id` + short-lived `session_token` (30-min default TTL + `revoke_now()`). |
| **Cloud Run** | **Google Cloud Secret Manager** (`mcp-auth-token`) mounted via `--set-secrets` | Persistent bearer auth read from `MCP_AUTH_TOKEN` env var (see [`cloudrun/README.md`](cloudrun/README.md)). |
| **GitHub Actions** | **GitHub Repository Secrets** (`WIF_PROVIDER`, `WIF_SERVICE_ACCOUNT`, `GCP_PROJECT_ID`, `GCP_REGION`, `CLOUDRUN_SERVICE`) | **Write-only for CI/CD deploys** — never usable as live agent token handoffs. |

> **Important:** Never hardcode credentials in notebooks or repos, and **never reuse the exposed Dec 20 OAuth client secret**. Generate fresh secrets for every deployment.

## Repository Layout

- `colab_fastmcp_agent_bridge.ipynb` — Reusable Colab notebook with Cell 0 placeholder table, `google.colab.userdata` helper, `SessionGate`, 5 scoped tools, 4-part collapsing smoke test, `revoke_now()`, and optional tunnel cells.
- `cloudrun/` — Always-on Cloud Run FastMCP server (`server.py`, `Dockerfile`, `requirements.txt`, `README.md`).
- `.github/workflows/deploy-cloudrun.yml` — Workload Identity Federation CI/CD workflow deploying `cloudrun/` with Secret Manager injection.
