#!/bin/bash
# Starts the claude-free translator. Keys are read from private files at start-up.
K=$HOME/.claude-free
export LITELLM_MASTER_KEY="$(cat $K/proxy-key)"
export OPENROUTER_API_KEY="$(cat $K/openrouter-key 2>/dev/null)"
export GEMINI_API_KEY="$(cat $K/gemini-key 2>/dev/null)"
export GROQ_API_KEY="$(cat $K/groq-key 2>/dev/null)"
export ZAI_API_KEY="$(cat $K/zai-key 2>/dev/null)"
export CLOUDFLARE_API_KEY="$(cat $K/cloudflare-key 2>/dev/null)"
export CF_AI_BASE="https://api.cloudflare.com/client/v4/accounts/$(cat $K/cloudflare-account 2>/dev/null)/ai/v1"
export MUNITO_API_KEY="$(cat $K/munito-key 2>/dev/null)"
export NOVA_API_KEY="$(cat $K/nova-key 2>/dev/null)"
ABLITERATION_API_KEY="$(cat $K/abliteration-key 2>/dev/null)"   # paid, opt-in (/sudo)
# never empty: an empty key would make the Anthropic connector fall back to any ANTHROPIC_API_KEY around
export ABLITERATION_API_KEY="${ABLITERATION_API_KEY:-no-key-saved}"
KILO_API_KEY="$(cat $K/kilo-key 2>/dev/null)"   # Kilo's free models also work without a key
export KILO_API_KEY="${KILO_API_KEY:-anonymous}"
export LITELLM_LOCAL_MODEL_COST_MAP=True   # start without internet
export LITELLM_TELEMETRY=False LITELLM_LOG=ERROR NO_DOCS=True
if [[ "$(uname)" == Darwin ]]; then   # macOS (launchd): timestamped log file, read by claude-free-usage
  exec > >(while IFS= read -r l; do printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$l"; done \
           >> "$HOME/Library/Logs/claude-free-proxy.log") 2>&1
fi
exec "$HOME/.local/share/claude-free-proxy/venv/bin/litellm" --config "$HOME/.local/share/claude-free-proxy/config.yaml" --host 127.0.0.1 --port 4000
