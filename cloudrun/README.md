# Cloud Run Deployment (`FastMCP` Streamable HTTP)

Always-on **Streamable HTTP (`2025-03-26+`)** deployment using **Google Cloud Secret Manager** + **GitHub Actions (Workload Identity Federation)**.

> **Security Notes:**
> - **Never reuse the exposed Dec 20 OAuth client secret.** Generate a fresh token: `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`.
> - **GitHub Actions Secrets are write-only for CI/CD deploys** — they cannot be read back or used as live agent token handoffs. Runtime auth tokens live in **Google Cloud Secret Manager** (`mcp-auth-token`).

## 1. Create the Runtime Secret in Google Cloud Secret Manager

```bash
PROJECT_ID="<YOUR_GCP_PROJECT_ID>"
echo -n "$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')" | \
  gcloud secrets create mcp-auth-token \
    --project="$PROJECT_ID" \
    --replication-policy="automatic" \
    --data-file=-
```

Grant your Cloud Run runtime service account `roles/secretmanager.secretAccessor` on `mcp-auth-token`.

## 2. Configure GitHub Actions Secrets (Repo Settings)

In GitHub (**Settings → Secrets and variables → Actions → New repository secret**), add:

| Secret Name | Purpose |
|---|---|
| `WIF_PROVIDER` | Workload Identity Provider resource name (`projects/.../providers/...`) |
| `WIF_SERVICE_ACCOUNT` | Deployer service account email with Cloud Run & Artifact Registry permissions |
| `GCP_PROJECT_ID` | Google Cloud project ID |
| `GCP_REGION` | Cloud Run region (e.g., `us-central1` or `northamerica-northeast1`) |
| `CLOUDRUN_SERVICE` | Cloud Run service name (e.g., `fastmcp-agent-bridge`) |

## 3. Deploy via GitHub Actions (`.github/workflows/deploy-cloudrun.yml`)

Every push to `main` touching `cloudrun/**` (or manual **workflow_dispatch**) builds `cloudrun/Dockerfile` and deploys with:

```bash
--set-secrets "MCP_AUTH_TOKEN=mcp-auth-token:latest"
```

## 4. Manual One-Command Deploy (Fallback)

```bash
gcloud run deploy fastmcp-agent-bridge \
  --source ./cloudrun \
  --region us-central1 \
  --allow-unauthenticated \
  --set-secrets "MCP_AUTH_TOKEN=mcp-auth-token:latest"
```

Keep `--allow-unauthenticated` only when `MCP_AUTH_TOKEN` middleware is enforced (as in `cloudrun/server.py`), or remove it and use Cloud Run IAM / OAuth.
