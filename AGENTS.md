# AGENTS.md — ollama-mcp

## Overview
Minimal Python stdio MCP server that lets CLI coding agents (`agy`, `grok`, `opencode`) offload high-input, low-output mechanical chores to local Ollama models so raw files and logs stay off cloud context.

## Current Snapshot
- **Branch**: `main` at `1942af9` (`Rewrite README at a higher level`), clean working tree, pushed to `https://github.com/notrayhan/ollama-mcp`.
- **Active CLI registrations on WSL2**:
  - `agy`: `~/.gemini/config/mcp_config.json` + routing rule in `~/.gemini/config/GEMINI.md` (verified live with `list_local_models`, `qwen` + `input_path`, and `gemma`).
  - `grok`: `~/.grok/config.toml` + routing rule in `~/.grok/rules/ollama.md` (`grok mcp doctor ollama` healthy, 2 tools discovered).
  - `opencode`: `~/opencode.json` (launches via `uv run --directory ~/projects/ollama-mcp python server.py`).
- **Still unverified**: MacBook connectivity over Tailscale (`OLLAMA_HOST=http://<tailscale-ip>:11434`), `think=True` output, and a live model-triggered tool call inside `grok`.

## Architecture & Key Files
- `server.py` — Single-file stdio MCP server using official `mcp` v2.x (`from mcp.server.mcpserver import MCPServer` — note `FastMCP` was renamed to `MCPServer` in `mcp` v2.x), stdlib `urllib.request`, `120s` timeout, and `OLLAMA_HOST` env var (default `http://127.0.0.1:11434`):
  - `ask_local(prompt: str, model: str = "qwen", input_path: str | None = None, think: bool = False) -> str` — reads `input_path` directly from disk, POSTs to `/api/chat` with `stream: false`, passes `think` through, returns concise errors on unreachable host / 404 model / unreadable file.
  - `list_local_models() -> list[str]` — queries `/api/tags` and returns available model names.
- `pyproject.toml` + `uv.lock` — Python `>=3.10`, `mcp>=2.0.0` (locked at `2.4.1`). Managed via `uv` (`~/.local/bin/uv`) because WSL system Python 3.14 lacked `pip`/`ensurepip`.
- `.gitignore` — Excludes `.venv/`, `__pycache__/`, `*.py[cod]`, `.env*`, `.grok/`, `.gemini/`, `mcp_config.local.json`, `.DS_Store`.
- `README.md` — Intentionally concise and high-level (Why, How It Works, Setup one-liners, 5-line Routing Rule — no raw JSON/TOML config walls).

## Local Ollama & Networking Context
- **WSL2**: Mirrored networking reaches Windows Ollama directly at `http://127.0.0.1:11434`.
- **MacBook**: Uses the same repo with `OLLAMA_HOST=http://<tailscale-ip>:11434` over Tailscale.
- **Local model aliases**:
  - `qwen` (`qwen3.5:9b`, fast daily driver ~41 tok/s) — summaries, logs, diffs, regex, boilerplate, commit messages.
  - `gemma` (`gemma4:12b`, stronger, ~15s cold load) — code explanations, single-file reasoning, schoolwork.

## Hard Rules & Constraints
- **Never write to stdout** in `server.py` — stdout is reserved for MCP JSON-RPC over stdio.
- **Never commit real Tailscale IPs** (`100.64.*`), local machine configs, or secrets — always use `<tailscale-ip>` placeholders in docs and code.
- **Keep it minimal**: No extra HTTP dependencies (stick to stdlib `urllib`) and keep just the two tools unless the user explicitly expands scope.
- **File-read caution**: `ask_local` reads any path readable by the local user without a file-size cap or directory allowlist; do not pass huge binary files or secret files to `input_path`.

## Commands & Verification
```bash
uv sync                                        # create/update .venv from uv.lock
.venv/bin/python -m py_compile server.py       # syntax check
```
Before pushing changes to `server.py`, run an end-to-end stdio MCP smoke test against live Ollama verifying `list_tools`, `list_local_models`, `ask_local` (with and without `input_path`, `think=False`), missing-model 404 handling, and missing-file error handling.

## Shared Routing Rule (Canonical 5 Lines)
```markdown
Delegate high-input/low-output mechanical chores (log summaries, diff summaries, regex, boilerplate, commit messages) to the local `ollama` MCP tool `ask_local`.
When analyzing a local file or log, pass `input_path` so the raw file never enters cloud context.
Use `model="qwen"` for fast mechanical tasks and `model="gemma"` for heavier single-file reasoning or explanations.
Leave `think=False` unless a reasoning task genuinely benefits from chain-of-thought output.
Keep multi-file edits, architecture decisions, and final debugging in the cloud model.
```

## Workflow & Guardrails
- **Git**: Commit author `rayhan <54970814+notrayhan@users.noreply.github.io>`. Wait for user approval before committing/pushing unless explicitly requested.
- **Preferred skills**: `ponytail`, `simple-english`.
