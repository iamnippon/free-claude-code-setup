## Version 3.4: your map, your size, MCP

### 🗺 `claude-free-map` fits the job

The project map has two parts: fixed sections (stack, commands, how to run the tests) and a "key code" section that
grows with the project. Until now the key-code section always stopped at 6,000 characters, which can be too much for a
weak or slow model and too little for a big codebase.

- `--budget small|medium|large` caps it at about 2,000 / 6,000 / 12,000 characters.
- `--tokens N` caps it at about N tokens (counted as N×4 characters), `--seconds N` gives the code scan a different
  time budget (default 2.5 s).
- `CLAUDE_FREE_MAP_TOKENS=N` in the translator's environment does the same for the automatic session map.

The automatic session map keeps its old default, so maps you already have and what the hook writes are unchanged.

### 🔌 New `claude-free-mcp`: TokenQuest over MCP

A small Model Context Protocol server over stdio, standard library only (no LiteLLM; it starts in milliseconds), so any
MCP client — Claude Code, Cursor, Zed, a script — can ask TokenQuest questions:

- **`quota_status`** — today's requests, failures and tokens per provider, and which providers are used up for the day
  (from `~/.claude-free/usage.log` and `used-up.json`).
- **`models`** — the served model names and the real model behind each (from the translator's `config.yaml`).
- **`route_preview`** — which models have worked best for a kind of task (`main`, `fast`, `write`, `check`, `fix`,
  `vision`, `agent`, `plan`), from the learning file, with used-up providers skipped.
- **`usage_recent`** — the last attempts, one line each.

It is read-only and local: it opens only TokenQuest's own files and sends nothing anywhere. Add it once:

```
claude mcp add tokenquest -- ~/.local/bin/claude-free-mcp
```

`CLAUDE_FREE_DIR` moves the state directory (the Codex Edition's is picked up automatically) and `CLAUDE_FREE_PROXY_DIR`
points at the translator's folder if `config.yaml` is not in the usual place.
