# Cloud Run Deployment (`FastMCP` Streamable HTTP)

Persistent, always-on companion to `colab_fastmcp_agent_bridge.ipynb`.

## Environment Variables
| Variable | Required | Default | Purpose |
|---|---|---|---|
| `PORT` | No | `8080` | Listening port injected by Cloud Run. |
| `MCP_AUTH_TOKEN` | **Yes** | — | Fresh Bearer token stored in Secret Manager (`503` if unset). |
| `MCP_SERVER_NAME` | No | `colab-fastmcp-agent-bridge` | MCP server identity name. |
| `MCP_PATH` | No | `/mcp` | Streamable HTTP endpoint path. |
| `MCP_WORKSPACE_ROOT` | No | `/app/workspace` | Scoped directory for `list_workspace_files` / `read_workspace_file`. |
| `MCP_OUTPUT_ROOT` | No | `/app/output` | Scoped directory for `write_output_file`. |

## Quick Deploy
```bash
# 1. Generate a FRESH secret (NEVER reuse the exposed Dec 20 OAuth client secret)
FRESH_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
printf '%s' "$FRESH_TOKEN" | gcloud secrets create mcp-auth-token --data-file=-

# 2. Deploy from cloudrun/ directory
cd cloudrun
gcloud run deploy colab-fastmcp-agent-bridge \
  --source . \
  --region <REGION> \
  --set-secrets MCP_AUTH_TOKEN=mcp-auth-token:latest \
  --no-allow-unauthenticated
```

## Connecting Gemini Cloud / Connected Apps
- Gemini's remote MCP platform requires **Streamable HTTP (`2025-03-26+`)** over public HTTPS and **OAuth 2.0** (plus IAM `roles/run.invoker` when Cloud Run requires service auth).
- Register fresh OAuth credentials in your identity provider with redirect URI `https://vertexaisearch.cloud.google.com/oauth-redirect`. Do **not** reuse any exposed December 20 OAuth secret.
- Health probe: `GET /health` (unauthenticated liveness check). MCP endpoint: `POST /mcp` (authenticated Streamable HTTP).
