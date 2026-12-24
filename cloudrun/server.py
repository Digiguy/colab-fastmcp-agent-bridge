\"\"\"Persistent FastMCP Streamable HTTP server for Google Cloud Run.\"\"\"

import hmac
import os
from pathlib import Path

import uvicorn
from fastmcp import FastMCP
from starlette.responses import JSONResponse

SERVER_NAME = os.environ.get("MCP_SERVER_NAME", "colab-fastmcp-agent-bridge")
MCP_PATH = os.environ.get("MCP_PATH", "/mcp")
PORT = int(os.environ.get("PORT", "8080"))
WORKSPACE_ROOT = Path(os.environ.get("MCP_WORKSPACE_ROOT", "/app/workspace")).resolve()
OUTPUT_ROOT = Path(os.environ.get("MCP_OUTPUT_ROOT", "/app/output")).resolve()
AUTH_TOKEN = os.environ.get("MCP_AUTH_TOKEN", "")

WORKSPACE_ROOT.mkdir(parents=True, exist_ok=True)
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)


def _safe_resolve(base: Path, rel_path: str) -> Path:
    """Prevent directory traversal outside the configured base directory."""
    target = (base / rel_path).resolve()
    if target != base and base not in target.parents:
        raise ValueError(f"Access denied outside {base.name}: {rel_path}")
    return target


mcp = FastMCP(SERVER_NAME)


@mcp.tool()
def health_check() -> dict:
    """Return service status and configured workspace directories."""
    return {
        "status": "ok",
        "server": SERVER_NAME,
        "workspace_root": str(WORKSPACE_ROOT),
        "output_root": str(OUTPUT_ROOT),
    }


@mcp.tool()
def list_workspace_files(subdir: str = ".", max_items: int = 100) -> list[str]:
    """List files inside WORKSPACE_ROOT."""
    folder = _safe_resolve(WORKSPACE_ROOT, subdir)
    if not folder.exists():
        return []
    return sorted(p.name for p in folder.iterdir())[:max(1, min(max_items, 500))]


@mcp.tool()
def read_workspace_file(rel_path: str, max_chars: int = 20000) -> str:
    """Read a UTF-8 text file inside WORKSPACE_ROOT."""
    target = _safe_resolve(WORKSPACE_ROOT, rel_path)
    return target.read_text(encoding="utf-8", errors="replace")[:max_chars]


@mcp.tool()
def write_output_file(rel_path: str, content: str) -> str:
    """Write a UTF-8 text file inside OUTPUT_ROOT."""
    target = _safe_resolve(OUTPUT_ROOT, rel_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Saved {len(content)} chars to {rel_path}"


asgi_app = mcp.http_app(path=MCP_PATH, transport="streamable-http")


async def app(scope, receive, send):
    if scope["type"] == "http":
        path = scope.get("path", "")
        if path == "/health":
            resp = JSONResponse({"status": "ok", "server": SERVER_NAME})
            await resp(scope, receive, send)
            return
        if not AUTH_TOKEN:
            resp = JSONResponse(
                {"error": "Server misconfigured: MCP_AUTH_TOKEN is required."},
                status_code=503,
            )
            await resp(scope, receive, send)
            return
        headers = dict(scope.get("headers", []))
        auth_val = headers.get(b"authorization", b"").decode("latin1")
        if not hmac.compare_digest(auth_val, f"Bearer {AUTH_TOKEN}"):
            resp = JSONResponse({"error": "Unauthorized"}, status_code=401)
            await resp(scope, receive, send)
            return
    await asgi_app(scope, receive, send)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)
