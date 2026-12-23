# ollama-mcp

Minimal stdio MCP server that lets CLI coding agents (`agy`, `grok`) delegate mechanical tasks to local Ollama models.

## Tools

- `ask_local(prompt, model="qwen", input_path=None, think=False) -> str` — sends a prompt to `$OLLAMA_HOST/api/chat` (`stream: false`, 120s timeout). When `input_path` is set, reads the file directly from disk so large logs or files never enter cloud context.
- `list_local_models() -> list[str]` — returns model names from `$OLLAMA_HOST/api/tags`.

Default model tags:
- `qwen` (`qwen3.5:9b`) — fast daily driver for summaries, logs, regex, diffs, boilerplate.
- `gemma` (`gemma4:12b`) — stronger single-file reasoning, code explanations, schoolwork.

## Setup

Requires Python 3.10+ and [`uv`](https://docs.astral.sh/uv/) (or a standard `venv` with `pip install mcp`).

```bash
git clone <repo-url> ~/projects/ollama-mcp
cd ~/projects/ollama-mcp
uv sync
```

## Configuration

`OLLAMA_HOST` defaults to `http://127.0.0.1:11434`.

- **WSL2 (mirrored networking to Windows Ollama):** leave `OLLAMA_HOST` unset or set `http://127.0.0.1:11434`.
- **Mac (over Tailscale):** set `OLLAMA_HOST=http://<tailscale-ip>:11434`.

### `agy` (`~/.gemini/config/mcp_config.json`)

```bash
# WSL2
agy mcp add ollama ~/projects/ollama-mcp/.venv/bin/python ~/projects/ollama-mcp/server.py

# Mac (replace <tailscale-ip>)
agy mcp add -e OLLAMA_HOST=http://<tailscale-ip>:11434 ollama ~/projects/ollama-mcp/.venv/bin/python ~/projects/ollama-mcp/server.py
```

Or add manually:

```json
{
  "mcpServers": {
    "ollama": {
      "command": "/home/<user>/projects/ollama-mcp/.venv/bin/python",
      "args": ["/home/<user>/projects/ollama-mcp/server.py"],
      "env": {
        "OLLAMA_HOST": "http://127.0.0.1:11434"
      }
    }
  }
}
```

### `grok` (`~/.grok/config.toml`)

```bash
# WSL2
grok mcp add ollama -- ~/projects/ollama-mcp/.venv/bin/python ~/projects/ollama-mcp/server.py

# Mac (replace <tailscale-ip>)
grok mcp add ollama -e OLLAMA_HOST=http://<tailscale-ip>:11434 -- ~/projects/ollama-mcp/.venv/bin/python ~/projects/ollama-mcp/server.py
```

Or add manually:

```toml
[mcp_servers.ollama]
command = "/home/<user>/projects/ollama-mcp/.venv/bin/python"
args = ["/home/<user>/projects/ollama-mcp/server.py"]
env = { OLLAMA_HOST = "http://127.0.0.1:11434" }
tool_timeout_sec = 130
```

## Shared Routing Rule

Drop this into `AGENTS.md`, `GEMINI.md`, or `~/.grok/rules/ollama.md`:

```markdown
Delegate high-input/low-output mechanical chores (log summaries, diff summaries, regex, boilerplate, commit messages) to the local `ollama` MCP tool `ask_local`.
When analyzing a local file or log, pass `input_path` so the raw file never enters cloud context.
Use `model="qwen"` for fast mechanical tasks and `model="gemma"` for heavier single-file reasoning or explanations.
Leave `think=False` unless a reasoning task genuinely benefits from chain-of-thought output.
Keep multi-file edits, architecture decisions, and final debugging in the cloud model.
```
