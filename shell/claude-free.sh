# >>> claude-local >>>  (Claude Code offline on Ollama; keeps Pro login separate)
# Fast mode: --bare + few tools (~1,200-token requests instead of ~20,000) and thinking
# switched off by the local translator. First reply ~1-2 min instead of ~45 min.
_claude_ollama() {
  local model="$1"; shift
  if ! curl -s -m 3 -o /dev/null http://127.0.0.1:4000/health/liveliness; then
    echo "Starting the local translator..." >&2; systemctl --user start claude-free-proxy
    for i in $(seq 1 30); do curl -s -m 2 -o /dev/null http://127.0.0.1:4000/health/liveliness && break; sleep 2; done
  fi
  CLAUDE_CONFIG_DIR="$HOME/.claude-local" \
  CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
  CLAUDE_CODE_MAX_CONTEXT_TOKENS=32768 \
  API_TIMEOUT_MS=1800000 \
  ANTHROPIC_BASE_URL=http://127.0.0.1:4000 \
  ANTHROPIC_AUTH_TOKEN= \
  ANTHROPIC_API_KEY="$(cat "$HOME/.claude-free/proxy-key")" \
  ANTHROPIC_DEFAULT_OPUS_MODEL="$model" \
  ANTHROPIC_DEFAULT_SONNET_MODEL="$model" \
  ANTHROPIC_DEFAULT_HAIKU_MODEL="$model" \
  CLAUDE_CODE_SUBAGENT_MODEL="$model" \
  claude --bare --tools Read,Edit,Write,Bash --model "$model" "$@"
}
claude-local()     { _claude_ollama local-qwen "$@"; }     # qwen3.5:9b - recommended, can read images
claude-local-big() { _claude_ollama local-gpt-oss "$@"; }  # gpt-oss:20b - slower, ~14 GB RAM
# <<< claude-local <<<

# >>> claude-free >>>  (Claude Code on free models; keeps Pro login separate)
# claude-free        : Gemini + NVIDIA + OpenRouter through the local translator (auto-fallback)
# claude-free-direct : OpenRouter only, no translator (backup if the translator is down)
# Switch models inside with /model <name>; list: claude-free-models
_claude_free_env() {
  CLAUDE_CONFIG_DIR="$HOME/.claude-free" ANTHROPIC_API_KEY= \
  ANTHROPIC_DEFAULT_OPUS_MODEL="$2" ANTHROPIC_DEFAULT_SONNET_MODEL="$2" ANTHROPIC_DEFAULT_FABLE_MODEL="$2" \
  ANTHROPIC_DEFAULT_HAIKU_MODEL="$3" CLAUDE_CODE_SUBAGENT_MODEL="$2" CLAUDE_CODE_MAX_CONTEXT_TOKENS=200000 \
  ANTHROPIC_BASE_URL="$1" ANTHROPIC_AUTH_TOKEN="$4" claude --model "$2" "${@:5}"
}
claude-free() {
  if ! curl -s -m 3 -o /dev/null http://127.0.0.1:4000/health/liveliness; then
    echo "Translator not running; starting it..." >&2; systemctl --user start claude-free-proxy
    for i in $(seq 1 30); do curl -s -m 2 -o /dev/null http://127.0.0.1:4000/health/liveliness && break; sleep 2; done
  fi
  _claude_free_env http://127.0.0.1:4000 "${CLAUDE_FREE_MODEL:-gemini-lite}" "${CLAUDE_FREE_FAST_MODEL:-groq-oss-20b}" "$(cat "$HOME/.claude-free/proxy-key")" "$@"
}
claude-free-direct() {
  _claude_free_env https://openrouter.ai/api "${CLAUDE_FREE_MODEL:-openrouter/free}" "${CLAUDE_FREE_FAST_MODEL:-nvidia/nemotron-3.5-lightning:free}" "$(cat "$HOME/.claude-free/openrouter-key")" "$@"
}
claude-free-models() {
  grep -E '^  - model_name:' "$HOME/.local/share/claude-free-proxy/config.yaml" | awk '{print "  " $3}'
}
# <<< claude-free <<<
