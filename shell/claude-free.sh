# >>> claude-local >>>  (Claude Code offline on Ollama; keeps Pro login separate)
# Fast mode: --bare + few tools (~1,200-token requests instead of ~20,000) and thinking
# switched off by the local translator. First reply ~1-2 min instead of ~45 min.
# Animated intro (glowing ASCII eye, ~3 s, any key skips). Off: export CLAUDE_FREE_SPLASH=0
_claude_splash() {
  local theme="$1"; shift
  case " $* " in *" -p "*|*" --print "*) return 0 ;; esac
  [ -t 1 ] && [ -x "$HOME/.local/bin/claude-free-splash" ] && "$HOME/.local/bin/claude-free-splash" "$theme"
  return 0
}
_claude_ollama() {
  local model="$1"; shift
  # "Ask me" mode: auto mode's ~30K-token safety check times out on a model running on the CPU.
  # Given on the command line so it wins over settings. CLAUDE_LOCAL_PERMISSION_MODE=<mode> changes it.
  local extra=(--append-system-prompt "Work in the current folder with relative paths such as ./src/App.java, never the full path. Put any path with spaces in quotes. To find files: find . -name '*.java'")
  local mode="${CLAUDE_LOCAL_PERMISSION_MODE:-default}"
  case " $* " in *" --permission-mode"*) mode= ;; esac
  [ -n "$mode" ] && extra+=(--permission-mode "$mode")
  _claude_splash local "$@"
  if ! curl -s -m 3 -o /dev/null http://127.0.0.1:4000/health/liveliness; then
    echo "Starting the local translator..." >&2; "$HOME/.local/bin/claude-free-service" start
    for i in $(seq 1 30); do curl -s -m 2 -o /dev/null http://127.0.0.1:4000/health/liveliness && break; sleep 2; done
  fi
  CLAUDE_CONFIG_DIR="$HOME/.claude-local" \
  CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
  CLAUDE_CODE_MAX_CONTEXT_TOKENS=32768 \
  CLAUDE_CODE_MAX_OUTPUT_TOKENS=4096 \
  API_TIMEOUT_MS=1800000 \
  ANTHROPIC_BASE_URL=http://127.0.0.1:4000 \
  ANTHROPIC_AUTH_TOKEN= \
  ANTHROPIC_API_KEY="$(cat "$HOME/.claude-free/proxy-key")" \
  ANTHROPIC_DEFAULT_OPUS_MODEL="$model" \
  ANTHROPIC_DEFAULT_SONNET_MODEL="$model" \
  ANTHROPIC_DEFAULT_HAIKU_MODEL="$model" \
  CLAUDE_CODE_SUBAGENT_MODEL="$model" \
  claude --bare --tools Read,Edit,Write,Bash --model "$model" "${extra[@]}" "$@"
}
claude-local()     { _claude_ollama local-qwen "$@"; }     # qwen3.5:2b - small and quick; best for small edits and questions
claude-local-big() { _claude_ollama local-gpt-oss "$@"; }  # gpt-oss:20b - slower, ~14 GB RAM
# <<< claude-local <<<

# >>> claude-free >>>  (Claude Code on free models; keeps Pro login separate)
# claude-free        : free cloud models; picks the model for each request automatically
#                      (images -> a model that can see; daily limit hit -> next provider)
# claude-free-direct : OpenRouter only, no translator (backup if the translator is down)
# Token saving: 120K context (auto-summarises earlier), file reads capped at 12K tokens,
# command output at 15K characters; the translator also shrinks old outputs/images.
# Switch models inside with /model <name>; list: claude-free-models
_claude_free_env() {
  CLAUDE_CONFIG_DIR="$HOME/.claude-free" ANTHROPIC_API_KEY= \
  ANTHROPIC_DEFAULT_OPUS_MODEL="${CLAUDE_FREE_PLAN_MODEL:-auto-plan}" ANTHROPIC_DEFAULT_SONNET_MODEL="$2" ANTHROPIC_DEFAULT_FABLE_MODEL="$2" \
  ANTHROPIC_DEFAULT_HAIKU_MODEL="$3" CLAUDE_CODE_SUBAGENT_MODEL="${CLAUDE_FREE_AGENT_MODEL:-$2}" CLAUDE_CODE_MAX_CONTEXT_TOKENS=120000 \
  CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS=12000 BASH_MAX_OUTPUT_LENGTH=15000 \
  ANTHROPIC_BASE_URL="$1" ANTHROPIC_AUTH_TOKEN="$4" claude --model "$2" "${@:5}"
}
claude-free() {
  if ! curl -s -m 3 -o /dev/null http://127.0.0.1:4000/health/liveliness; then
    echo "Translator not running; starting it..." >&2; "$HOME/.local/bin/claude-free-service" start
    for i in $(seq 1 30); do curl -s -m 2 -o /dev/null http://127.0.0.1:4000/health/liveliness && break; sleep 2; done
  fi
  _claude_splash free "$@"
  # Token saving: only the tools free models use well (about 43% less sent with every step).
  # CLAUDE_FREE_TOOLS=all gives back every tool; or set your own comma-separated list.
  local tools=(--tools "${CLAUDE_FREE_TOOLS:-Bash,Read,Edit,Write,Glob,Grep,Agent}")
  [ "${CLAUDE_FREE_TOOLS:-}" = all ] && tools=()
  # From 15 Jan 2027 Claude Code's auto mode checks actions only on Anthropic's servers, which free models
  # can't use. Then start in "ask me" mode (allowed commands still run at once). CLAUDE_FREE_PERMISSION_MODE=auto keeps auto.
  local mode="${CLAUDE_FREE_PERMISSION_MODE:-}"
  [ -z "$mode" ] && [ "$(date +%Y%m%d)" -ge 20270115 ] && mode=default
  case " $* " in *" --permission-mode"*) mode= ;; esac
  [ -n "$mode" ] && tools+=(--permission-mode "$mode")
  CLAUDE_FREE_AGENT_MODEL="${CLAUDE_FREE_AGENT_MODEL:-auto-agent}" \
  _claude_free_env http://127.0.0.1:4000 "${CLAUDE_FREE_MODEL:-auto}" "${CLAUDE_FREE_FAST_MODEL:-auto-fast}" "$(cat "$HOME/.claude-free/proxy-key")" "${tools[@]}" "$@"
}
claude-free-direct() {
  _claude_free_env https://openrouter.ai/api "${CLAUDE_FREE_MODEL:-openrouter/free}" "${CLAUDE_FREE_FAST_MODEL:-nvidia/nemotron-3.5-lightning:free}" "$(cat "$HOME/.claude-free/openrouter-key")" "$@"
}
claude-free-models() {
  echo "Normally: auto (picks for you). To force one model: CLAUDE_FREE_MODEL=<name> claude-free"
  grep -E '^  - model_name:' "$HOME/.local/share/claude-free-proxy/config.yaml" | awk '{print $3}' | grep -v -e '^auto' -e '^local-' -e quick | sed 's/^/  /'
}
# <<< claude-free <<<
