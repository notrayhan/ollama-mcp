"""Minimal stdio MCP server for delegating mechanical tasks to local Ollama models."""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from mcp.server.mcpserver import MCPServer

DEFAULT_HOST = "http://127.0.0.1:11434"
TIMEOUT_SECONDS = 120

mcp = MCPServer("ollama-mcp")


def _ollama_host() -> str:
    return (os.environ.get("OLLAMA_HOST") or DEFAULT_HOST).strip().rstrip("/")


def _request_json(
    path: str,
    payload: dict | None = None,
    *,
    model: str | None = None,
) -> dict:
    host = _ollama_host()
    url = f"{host}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers)

    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(body).get("error", body)
        except json.JSONDecodeError:
            detail = body
        detail = detail.strip() or exc.reason
        if exc.code == 404 and model:
            raise RuntimeError(
                f"Model '{model}' not found on Ollama at {host}. "
                "Call list_local_models to see available tags."
            ) from None
        raise RuntimeError(f"Ollama HTTP {exc.code} at {host}: {detail}") from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Ollama unreachable at {host}: {exc.reason}") from None
    except TimeoutError:
        raise RuntimeError(
            f"Ollama request timed out after {TIMEOUT_SECONDS}s at {host}."
        ) from None
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON response from Ollama at {host}: {exc}") from None


@mcp.tool()
def ask_local(
    prompt: str,
    model: str = "qwen",
    input_path: str | None = None,
    think: bool = False,
) -> str:
    """Send a prompt (and optional local file read off disk) to a local Ollama model."""
    content = prompt
    if input_path is not None:
        path = Path(input_path).expanduser()
        try:
            file_text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            return f"Error reading input_path '{input_path}': {exc.strerror or exc}"
        content = f"{prompt}\n\n---\nFile: {path}\n\n{file_text}"

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "stream": False,
        "think": think,
    }
    try:
        result = _request_json("/api/chat", payload, model=model)
    except RuntimeError as exc:
        return f"Error: {exc}"

    if "error" in result:
        return f"Error: {result['error']}"
    return result.get("message", {}).get("content", "")


@mcp.tool()
def list_local_models() -> list[str]:
    """List model names currently available on the local Ollama server."""
    result = _request_json("/api/tags")
    return [m["name"] for m in result.get("models", []) if "name" in m]


if __name__ == "__main__":
    mcp.run(transport="stdio")
