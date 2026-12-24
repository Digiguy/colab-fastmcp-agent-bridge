# colab-fastmcp-agent-bridge

FastMCP **Streamable HTTP (`2025-03-26+`)** bridge for Google Colab plus a clean, persistent **Google Cloud Run** deployment (`cloudrun/`).

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Digiguy/colab-fastmcp-agent-bridge/blob/main/colab_fastmcp_agent_bridge.ipynb)

Direct launch URL: `https://colab.research.google.com/github/Digiguy/colab-fastmcp-agent-bridge/blob/main/colab_fastmcp_agent_bridge.ipynb`

## Storage Split: Google Drive vs. GitHub
- **Google Drive (`.GeminIChat/ColabNotebooks`):** Active primary notebook (`colab_fastmcp_agent_bridge.ipynb`), `ColabWorkDir`, and `ColabOutput`.
- **GitHub (this repo):** Versioned notebook backup + backend server/deployment code (`cloudrun/`). No backend source code is stored in Drive.

## Ephemeral Colab Caveats
- Free Colab runtimes cap at 12 hours and disconnect when idle, wiping local disk state.
- Colab has no native public inbound HTTPS endpoint (Cell 6 provides commented-out `cloudflared` and `ngrok` quick tunnels for active sessions only).
- For always-on Gemini cloud/web MCP connectors, deploy `cloudrun/` instead.

## iPhone-Friendly Cloud Run & Security Checklist
1. Generate a **fresh** bearer token (`openssl rand -urlsafe 32` or Python `secrets.token_urlsafe(32)`) and store it in Secret Manager — **never** reuse the exposed December 20 OAuth client secret.
2. Deploy `cloudrun/` with `gcloud run deploy` (see `cloudrun/README.md`).
3. Put Google Cloud IAM (`roles/run.invoker`) or a public OAuth 2.0 provider in front of `/mcp` before registering it as a Gemini Connected App.
4. Keep `/health` public only for liveness probes; keep `/mcp` strictly authenticated.
