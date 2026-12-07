#!/usr/bin/env bash
# One-command setup: Claude Code with FREE models (Gemini, NVIDIA Nemotron, Groq),
# optional OFFLINE models (Ollama), and your Claude Pro login kept separate and untouched.
#
#   ./install.sh            # safe to run again (updates files, keeps your keys)
#
# Nothing secret is stored in this repo: each user pastes their own free keys,
# which are saved only in ~/.claude-free/*-key (readable by that user only).
set -euo pipefail
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
PROXY_DIR="$HOME/.local/share/claude-free-proxy"
KEY_DIR="$HOME/.claude-free"
LOCAL_DIR="$HOME/.claude-local"
BIN="$HOME/.local/bin"
TEST="${CLAUDE_FREE_TEST:-0}"   # 1 = copy files only (no apt, sudo, services or downloads)
say()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m!! %s\033[0m\n' "$*"; }
have_tty() { ( : < /dev/tty ) 2>/dev/null; }
ask_yes() {  # question, default (y/n)
  local def="$2" a
  have_tty || { [[ "$def" == y ]]; return; }
  read -r -p "$1 [$( [[ $def == y ]] && echo Y/n || echo y/N )] " a < /dev/tty || a=""
  a="${a:-$def}"; [[ "$a" =~ ^[Yy] ]]
}

# ---------------------------------------------------------------- 1. system packages
if [[ "$TEST" != 1 ]]; then
  say "Checking system packages"
  PKGS=(curl git python3-venv python3-pip zenity)
  command -v gnome-shell >/dev/null && PKGS+=(gnome-terminal)
  MISSING=()
  for p in "${PKGS[@]}"; do dpkg -s "$p" >/dev/null 2>&1 || MISSING+=("$p"); done
  if ((${#MISSING[@]})); then
    if command -v apt-get >/dev/null; then
      echo "Installing: ${MISSING[*]} (needs your password)"
      sudo apt-get update -qq && sudo apt-get install -y "${MISSING[@]}"
    else
      warn "Not Debian/Ubuntu: please install ${MISSING[*]} yourself, then run this again."
    fi
  else
    echo "All present."
  fi

  # ---------------------------------------------------------------- 2. Claude Code
  say "Claude Code"
  export PATH="$BIN:$PATH"
  if command -v claude >/dev/null; then
    echo "Already installed: $(claude --version 2>/dev/null | head -1)"
  else
    echo "Installing Claude Code (official installer) ..."
    curl -fsSL https://claude.ai/install.sh | bash
  fi
fi

# ---------------------------------------------------------------- 3. translator (LiteLLM)
say "Installing the free-model translator (LiteLLM)"
mkdir -p "$PROXY_DIR"
for f in config.yaml usage_logger.py run.sh; do
  if [[ -f "$PROXY_DIR/$f" ]] && ! cmp -s "$REPO_DIR/proxy/$f" "$PROXY_DIR/$f"; then
    cp "$PROXY_DIR/$f" "$PROXY_DIR/$f.bak"   # keep your own changes
  fi
  cp "$REPO_DIR/proxy/$f" "$PROXY_DIR/$f"
done
chmod 700 "$PROXY_DIR/run.sh"; chmod 600 "$PROXY_DIR/config.yaml"
if [[ "$TEST" != 1 ]]; then
  [[ -x "$PROXY_DIR/venv/bin/litellm" ]] || {
    python3 -m venv "$PROXY_DIR/venv"
    "$PROXY_DIR/venv/bin/pip" install -q --upgrade pip
    echo "Downloading LiteLLM (a few minutes) ..."
  }
  "$PROXY_DIR/venv/bin/pip" install -q -r "$REPO_DIR/proxy/requirements.txt"
fi

# ---------------------------------------------------------------- 4. keys (your own, free)
say "Your free AI keys"
mkdir -p "$KEY_DIR" "$LOCAL_DIR"; chmod 700 "$KEY_DIR"
if [[ ! -s "$KEY_DIR/proxy-key" ]]; then   # password between Claude Code and the local translator
  (umask 077; printf 'sk-local-%s' "$(head -c 24 /dev/urandom | od -An -tx1 | tr -d ' \n')" > "$KEY_DIR/proxy-key")
fi
[[ -f "$KEY_DIR/limits.json" ]] || cp "$REPO_DIR/config/limits.json" "$KEY_DIR/limits.json"
[[ -f "$KEY_DIR/settings.json" ]] || cp "$REPO_DIR/config/claude-free-settings.json" "$KEY_DIR/settings.json"
[[ -f "$LOCAL_DIR/settings.json" ]] || cp "$REPO_DIR/config/claude-local-settings.json" "$LOCAL_DIR/settings.json"
if ls "$KEY_DIR"/{gemini,openrouter,groq}-key >/dev/null 2>&1; then
  echo "Keys already saved. To add or change them later: claude-free-keys"
elif [[ "$TEST" != 1 ]] && have_tty; then
  echo "Make free keys (no credit card) and paste them. At least one is needed."
  "$REPO_DIR/bin/claude-free-keys"
else
  warn "No keys yet. Run  claude-free-keys  to add your free keys."
fi

# ---------------------------------------------------------------- 5. commands, launcher, shell
say "Adding commands and the Claude Launcher app"
mkdir -p "$BIN" "$HOME/.config/claude-free" "$HOME/.local/share/applications" "$HOME/.local/share/icons"
install -m 755 "$REPO_DIR"/bin/claude-launcher "$REPO_DIR"/bin/claude-free-usage "$REPO_DIR"/bin/claude-free-keys "$BIN/"
cp "$REPO_DIR/shell/claude-free.sh" "$HOME/.config/claude-free/claude-free.sh"
cp "$REPO_DIR/assets/claude-launcher.svg" "$HOME/.local/share/icons/claude-launcher.svg"
cat > "$HOME/.local/share/applications/claude-launcher.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Claude Launcher
GenericName=AI coding assistant launcher
Comment=Start Claude Code with Pro, free models or offline
Exec=$BIN/claude-launcher
Icon=$HOME/.local/share/icons/claude-launcher.svg
Terminal=false
Categories=Development;
Keywords=claude;ai;code;gemini;ollama;
StartupNotify=true
EOF
touch "$HOME/.bashrc"
if grep -q "claude-free()" "$HOME/.bashrc"; then
  echo "~/.bashrc already defines claude-free; left as is."
elif ! grep -q ">>> free-claude-code-setup >>>" "$HOME/.bashrc"; then
  cat >> "$HOME/.bashrc" <<'EOF'

# >>> free-claude-code-setup >>>  (claude-free, claude-local; keeps your Pro login separate)
[ -f "$HOME/.config/claude-free/claude-free.sh" ] && . "$HOME/.config/claude-free/claude-free.sh"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) export PATH="$HOME/.local/bin:$PATH" ;; esac
# <<< free-claude-code-setup <<<
EOF
  echo "Added to ~/.bashrc"
fi

# ---------------------------------------------------------------- 6. background translator service
if [[ "$TEST" != 1 ]]; then
  say "Starting the translator service"
  mkdir -p "$HOME/.config/systemd/user"
  cat > "$HOME/.config/systemd/user/claude-free-proxy.service" <<'EOF'
[Unit]
Description=claude-free translator (LiteLLM, localhost:4000)
After=network-online.target

[Service]
ExecStart=%h/.local/share/claude-free-proxy/run.sh
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload
  systemctl --user enable claude-free-proxy >/dev/null 2>&1
  systemctl --user restart claude-free-proxy
  for _ in $(seq 1 40); do curl -s -m 2 -o /dev/null http://127.0.0.1:4000/health/liveliness && break; sleep 2; done
  if curl -s -m 2 -o /dev/null http://127.0.0.1:4000/health/liveliness; then echo "Translator is running."
  else warn "Translator did not start yet. Check: journalctl --user -u claude-free-proxy -n 30"; fi

  # ---------------------------------------------------------------- 7. optional offline mode
  say "Optional: OFFLINE mode (Ollama, runs on your computer)"
  RAM_GB=$(awk '/MemTotal/{printf "%d", $2/1024/1024}' /proc/meminfo)
  echo "Your computer has ${RAM_GB} GB RAM. Offline mode needs about 8 GB free RAM and 7 GB disk."
  DEF=n; (( RAM_GB >= 14 )) && DEF=y
  if ask_yes "Install offline mode (claude-local)?" "$DEF"; then
    command -v ollama >/dev/null || curl -fsSL https://ollama.com/install.sh | sh
    if [[ -d /etc/systemd/system ]] && command -v ollama >/dev/null; then
      sudo mkdir -p /etc/systemd/system/ollama.service.d
      sudo cp "$REPO_DIR/config/ollama-override.conf" /etc/systemd/system/ollama.service.d/override.conf
      sudo systemctl daemon-reload && sudo systemctl restart ollama || true
      for _ in $(seq 1 15); do ollama list >/dev/null 2>&1 && break; sleep 1; done
      ollama list | awk '{print $1}' | grep -qx "qwen3.5:9b" || ollama pull qwen3.5:9b
      echo "Offline mode ready: claude-local.  Bigger (needs ~16 GB RAM): ollama pull gpt-oss:20b  then claude-local-big"
    fi
  else
    echo "Skipped. Run ./install.sh again any time to add it."
  fi
fi

say "Done!"
echo "Open a NEW terminal, go to a project folder and run:   claude-free"
echo "Or open the app menu and start  Claude Launcher."
echo "Your normal  claude  (Pro) login is unchanged."
