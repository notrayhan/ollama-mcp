# ollama-mcp

> **Status: Retired / Archived**  
> This project is intentionally parked for reference. I transitioned my main workflow to OpenCode v2, which connects directly to local Ollama models natively, and now use `agy` for separate tasks where this bridge is no longer needed.

## Why I Built This

I built this lightweight Python MCP bridge to offload smaller coding and helper tasks (summarizing logs, parsing diffs, regex, and boilerplate) to local Ollama models. Delegating mechanical, token-heavy chores locally kept raw context on-device and stretched out my `agy` cloud usage quota for complex reasoning and multi-file work.

## Why I Retired It

I moved my primary daily driver to OpenCode v2, which discovers and routes to local Ollama models natively without needing an intermediary MCP server. With `agy` also reserved for separate tasks where local model offloading isn't required, maintaining a custom middleware layer became redundant. I parked this repo once native tooling covered the use case out of the box.

## How It Works

A single-file stdio MCP server built with the official Python `mcp` SDK and managed with `uv`. It talks directly to Ollama's local HTTP API without external HTTP dependencies, exposing two core tools:

- `ask_local(prompt, model="qwen", input_path=None, think=False)`: Reads local files directly from disk when `input_path` is specified, queries Ollama, and returns the response without cloud context round-trips.
- `list_local_models()`: Discovers locally installed models available at `/api/tags`.

## Setup (Reference)

Requires Python 3.10+ and [`uv`](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/notrayhan/ollama-mcp.git
cd ollama-mcp
uv sync
```

Run or register the server via stdio:

```bash
uv run python server.py
```

Set `OLLAMA_HOST` (defaults to `http://127.0.0.1:11434`) if reaching an Ollama instance across a local or private network.
