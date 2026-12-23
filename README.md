# ollama-mcp

A minimal stdio MCP server that lets CLI coding agents (`agy` and `grok`) offload mechanical work to local Ollama models.

## Why

Cloud coding agents are great at architecture, multi-file edits, and final debugging, but reading huge logs, diffs, or boilerplate into cloud context wastes tokens and adds noise. `ollama-mcp` keeps high-input, low-output chores local so raw files never leave your machine and cloud context stays focused on the hard parts.

## How It Works

`agy` and `grok` launch `server.py` over stdio MCP. The server exposes two tools backed by Ollama's HTTP API (default `http://127.0.0.1:11434`, 120s timeout):

- `ask_local(prompt, model="qwen", input_path=None, think=False)` — reads `input_path` directly from disk when provided, calls `/api/chat` with `stream: false`, and returns only the model's answer (no thinking spam by default).
- `list_local_models()` — returns the tags available from `/api/tags`.

Two local model aliases handle the split:
- `qwen` (`qwen3.5:9b`) — fast default for summaries, logs, diffs, regex, boilerplate, and commit messages.
- `gemma` (`gemma4:12b`) — stronger option for code explanations, single-file reasoning, and schoolwork.

The same repo works across machines:
- **WSL2:** mirrored networking reaches Windows Ollama directly at `http://127.0.0.1:11434`.
- **Mac:** set `OLLAMA_HOST=http://<tailscale-ip>:11434` to hit the same Ollama server over Tailscale.

## Setup

Requires Python 3.10+ and [`uv`](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/notrayhan/ollama-mcp.git ~/projects/ollama-mcp
cd ~/projects/ollama-mcp
uv sync
```

Register the server (on Mac, add `-e OLLAMA_HOST=http://<tailscale-ip>:11434` and adjust the repo path):

```bash
# agy (~/.gemini/config/mcp_config.json)
agy mcp add -e OLLAMA_HOST=http://127.0.0.1:11434 ollama ~/projects/ollama-mcp/.venv/bin/python ~/projects/ollama-mcp/server.py

# grok (~/.grok/config.toml)
grok mcp add ollama -e OLLAMA_HOST=http://127.0.0.1:11434 -- ~/projects/ollama-mcp/.venv/bin/python ~/projects/ollama-mcp/server.py
```

## Routing Rule

Drop this into `~/.gemini/config/GEMINI.md`, `~/.grok/rules/ollama.md`, or a project's `AGENTS.md`:

```markdown
Delegate high-input/low-output mechanical chores (log summaries, diff summaries, regex, boilerplate, commit messages) to the local `ollama` MCP tool `ask_local`.
When analyzing a local file or log, pass `input_path` so the raw file never enters cloud context.
Use `model="qwen"` for fast mechanical tasks and `model="gemma"` for heavier single-file reasoning or explanations.
Leave `think=False` unless a reasoning task genuinely benefits from chain-of-thought output.
Keep multi-file edits, architecture decisions, and final debugging in the cloud model.
```
