#!/bin/bash
# Starts the claude-free translator (LiteLLM on 127.0.0.1:4000).
# Keys are read at start-up from private files in ~/.claude-free (never stored in this repo).
K=$HOME/.claude-free
DIR="$(cd "$(dirname "$0")" && pwd)"
export LITELLM_MASTER_KEY="$(cat "$K/proxy-key")"
export OPENROUTER_API_KEY="$(cat "$K/openrouter-key" 2>/dev/null)"
export GEMINI_API_KEY="$(cat "$K/gemini-key" 2>/dev/null)"
export GROQ_API_KEY="$(cat "$K/groq-key" 2>/dev/null)"
export LITELLM_LOCAL_MODEL_COST_MAP=True   # start without internet
export LITELLM_TELEMETRY=False LITELLM_LOG=ERROR NO_DOCS=True
cd "$DIR"   # so LiteLLM can import usage_logger.py
exec "$DIR/venv/bin/litellm" --config "$DIR/config.yaml" --host 127.0.0.1 --port 4000
