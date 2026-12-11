#!/usr/bin/env bash
# One-command setup (version 2): Claude Code with FREE models (Munito, Google Gemini, Z.ai,
# NVIDIA Nemotron via OpenRouter, Cloudflare, Groq, Kilo, Amazon Nova) picked automatically, optional OFFLINE
# models (Ollama), a game-style launcher, and your Claude Pro login kept separate and untouched.
#
#   ./install.sh            # safe to run again (updates files, keeps your keys)
#
# Works on Linux (Ubuntu/Debian), Windows through WSL, and macOS (13+, Homebrew).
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
OFFLINE="${CLAUDE_FREE_OFFLINE:-}"   # y / n = answer the offline-mode question in advance
IS_MAC=0; [[ "$(uname)" == Darwin ]] && IS_MAC=1
PY=python3
say()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m!! %s\033[0m\n' "$*"; }
have_tty() { ( : < /dev/tty ) 2>/dev/null; }
ask_yes() {  # question, default (y/n)
  local def="$2" a
  have_tty || { [[ "$def" == y ]]; return; }
  read -r -p "$1 [$( [[ $def == y ]] && echo Y/n || echo y/N )] " a < /dev/tty || a=""
  a="${a:-$def}"; [[ "$a" =~ ^[Yy] ]]
}

# Windows (WSL): same install, plus a check that background services (systemd) are on.
IS_WSL=0; grep -qi microsoft /proc/version 2>/dev/null && IS_WSL=1
if [[ "$IS_WSL" == 1 && "$TEST" != 1 && "$(ps -p 1 -o comm= 2>/dev/null)" != systemd ]]; then
  say "One-time Windows (WSL) step"
  echo "Claude Free needs WSL's background services (systemd). Switching them on (needs your password) ..."
  if ! grep -q '^systemd=true' /etc/wsl.conf 2>/dev/null; then
    printf '\n[boot]\nsystemd=true\n' | sudo tee -a /etc/wsl.conf >/dev/null
  fi
  echo
  echo "Done. Now:"
  echo "  1. Close this Ubuntu window."
  echo "  2. Open PowerShell and run:   wsl --shutdown"
  echo "  3. Open Ubuntu again and run the same install line again."
  exit 0
fi

# ---------------------------------------------------------------- 1. system packages
brew_env() { for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do [[ -x "$b" ]] && { eval "$("$b" shellenv)"; return 0; }; done; return 1; }
if [[ "$IS_MAC" == 1 && "$TEST" != 1 ]]; then
  say "Checking Homebrew and packages (macOS)"
  command -v brew >/dev/null || brew_env || true
  if ! command -v brew >/dev/null; then
    echo "Installing Homebrew, the standard Mac package manager."
    echo "It asks for your Mac password and to press RETURN."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)" < /dev/tty
    brew_env
  fi
  echo "Installing Python and the launcher's window toolkit (a few minutes the first time) ..."
  brew install -q python pygobject3 gtk4 librsvg poppler tesseract
  PY="$(brew --prefix)/bin/python3"
fi
if [[ "$IS_MAC" != 1 && "$TEST" != 1 ]]; then
  say "Checking system packages"
  PKGS=(curl git python3-venv python3-pip zenity python3-gi gir1.2-gtk-4.0 poppler-utils tesseract-ocr catdoc libpango-1.0-0 libpangoft2-1.0-0)
  command -v gnome-shell >/dev/null && PKGS+=(gnome-terminal)
  if [[ "$IS_WSL" == 1 ]]; then   # windows open on the Windows desktop through WSLg
    for p in gnome-terminal dbus-x11 fonts-ubuntu fonts-noto-color-emoji; do
      apt-cache show "$p" >/dev/null 2>&1 && PKGS+=("$p")
    done
  fi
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
fi
if [[ "$TEST" != 1 ]]; then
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
    "$PY" -m venv "$PROXY_DIR/venv"
    "$PROXY_DIR/venv/bin/pip" install -q --upgrade pip
    echo "Downloading LiteLLM (a few minutes) ..."
  }
  "$PROXY_DIR/venv/bin/pip" install -q -r "$REPO_DIR/proxy/requirements.txt"
  # document tools for claude-make (Word, PowerPoint, Excel, Markdown), in their own small venv
  TOOLS_VENV="$HOME/.local/share/claude-free-tools/venv"
  [[ -x "$TOOLS_VENV/bin/python" ]] || "$PY" -m venv "$TOOLS_VENV"
  "$TOOLS_VENV/bin/pip" install -q --disable-pip-version-check markdown python-docx python-pptx openpyxl weasyprint
fi

# ---------------------------------------------------------------- 4. keys (your own, free)
say "Your free AI keys"
mkdir -p "$KEY_DIR" "$LOCAL_DIR"; chmod 700 "$KEY_DIR"
if [[ ! -s "$KEY_DIR/proxy-key" ]]; then   # password between Claude Code and the local translator
  (umask 077; printf 'sk-local-%s' "$(head -c 24 /dev/urandom | od -An -tx1 | tr -d ' \n')" > "$KEY_DIR/proxy-key")
fi
[[ -f "$KEY_DIR/limits.json" ]] || cp "$REPO_DIR/config/limits.json" "$KEY_DIR/limits.json"
# No Claude Pro needed: Free and Offline talk to the local translator, not to Anthropic. A brand-new Claude Code
# still opens on "Select login method" (subscription / Console / cloud), which stops people without a plan.
# Marking first-run setup as done in OUR folders skips that screen (and the colour picker). ~/.claude is untouched.
for D in "$KEY_DIR" "$LOCAL_DIR"; do
  "$PY" - "$D/.claude.json" <<'PY'
import json, os, sys
p = sys.argv[1]
try:
    cur = json.load(open(p))
except FileNotFoundError:
    cur = {}
except Exception:
    sys.exit(0)            # unreadable: leave it alone
if not cur.get("hasCompletedOnboarding"):
    cur["hasCompletedOnboarding"] = True
    cur.setdefault("theme", "dark")
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(cur, f, indent=2)
PY
done
# Claude Code settings for free/offline: game colours, game "thinking" words, energy HUD.
# Existing settings are kept; only missing keys are added (statusLine only if you have none).
"$PY" - "$REPO_DIR" "$KEY_DIR" "$LOCAL_DIR" "$BIN" <<'PY'
import json, os, sys
repo, free_dir, local_dir, bin_dir = sys.argv[1:]


def system_dirs():
    if sys.platform == "darwin":   # not /usr/local, /opt/homebrew or /Applications: those are writable on a Mac
        cands = ["/usr/bin", "/usr/lib", "/usr/libexec", "/usr/share", "/Library/Java/JavaVirtualMachines"]
    else:                          # Linux and Windows (WSL); never /mnt/c (Windows files are writable)
        cands = ["/usr", "/opt"]
    me = os.getuid()
    def locked(d):
        if not os.path.isdir(d) or os.access(d, os.W_OK):
            return False
        for root, dirs, _ in os.walk(d):          # no folder inside (2 levels) that you own or can write
            if root.count(os.sep) - d.count(os.sep) >= 2:
                dirs[:] = []
            for x in dirs:
                p = os.path.join(root, x)
                try:
                    if os.lstat(p).st_uid == me or os.access(p, os.W_OK):
                        return False
                except OSError:
                    pass
        return True
    return [d for d in cands if locked(d)]
for src, dst, hud in (("claude-free-settings.json", free_dir, True), ("claude-local-settings.json", local_dir, False)):
    path = os.path.join(dst, "settings.json")
    try:
        cur = json.load(open(path))
    except Exception:
        cur = {}
    new = json.load(open(os.path.join(repo, "config", src)))
    if cur.get("theme") in (None, "dark"):
        cur["theme"] = new["theme"]
    for k in ("spinnerVerbs", "spinnerTipsEnabled", "env"):
        if k in new and k not in cur:
            cur[k] = new[k]
    # read-only commands that skip auto mode's safety check (each check costs ~30K tokens); yours are kept
    perms = cur.setdefault("permissions", {})
    perms["allow"] = perms.get("allow", []) + [x for x in new.get("permissions", {}).get("allow", []) if x not in perms.get("allow", [])]
    # Offline starts in "ask me" mode: auto mode's ~30K-token safety check is too slow for a model on the CPU.
    # Only set when you have not chosen a mode yourself.
    if "defaultMode" in new.get("permissions", {}) and "defaultMode" not in perms:
        perms["defaultMode"] = new["permissions"]["defaultMode"]
    # system program folders the AI may LOOK at without a ~30K-token safety check (e.g. "where is Java?").
    # Only folders you cannot change without your password are added (checked on this computer).
    extra = perms.setdefault("additionalDirectories", [])
    for d in system_dirs():
        if d not in extra:
            extra.append(d)
    if "Grinding XP" in json.dumps(cur.get("spinnerVerbs", {})):   # our v2.0 words -> new spooky set
        cur["spinnerVerbs"] = new["spinnerVerbs"]
    # one line after every task: how many tokens it used (Stop hook; yours are kept).
    # Only Claude Free: Offline runs with --bare (a much smaller prompt), which skips hooks.
    stop = cur.setdefault("hooks", {}).setdefault("Stop", []) if hud else []
    if not any("claude-free-taskcost" in h.get("command", "") for e in stop for h in e.get("hooks", [])):
        stop.append({"hooks": [{"type": "command", "command": os.path.join(bin_dir, "claude-free-taskcost"), "timeout": 10}]})
    # fixes unquoted project paths with spaces before a command runs (small models get this wrong)
    pre = cur["hooks"].setdefault("PreToolUse", []) if hud else []
    if not any("claude-free-fixpath" in h.get("command", "") for e in pre for h in e.get("hooks", [])):
        pre.append({"matcher": "Bash", "hooks": [{"type": "command", "command": os.path.join(bin_dir, "claude-free-fixpath"), "timeout": 5}]})
    # project map at session start, kept outside the project (Claude Free only)
    start = cur["hooks"].setdefault("SessionStart", []) if hud else []
    if not any("claude-free-map" in h.get("command", "") for e in start for h in e.get("hooks", [])):
        start.append({"hooks": [{"type": "command", "command": os.path.join(bin_dir, "claude-free-map") + " --session", "timeout": 10}]})
    if hud:
        maps = os.path.join(free_dir, "maps")
        os.makedirs(maps, exist_ok=True)
        if maps not in extra:
            extra.append(maps)   # the AI may read its maps without a safety check
    if hud and "statusLine" not in cur:
        cur["statusLine"] = {"type": "command", "command": os.path.join(bin_dir, "claude-free-statusline"), "padding": 0}
    json.dump(cur, open(path, "w"), indent=2)
PY
if ls "$KEY_DIR"/{munito,gemini,zai,openrouter,cloudflare,groq}-key >/dev/null 2>&1; then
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
install -m 755 "$REPO_DIR"/bin/claude-launcher "$REPO_DIR"/bin/claude-launcher-game "$REPO_DIR"/bin/claude-launcher-classic \
  "$REPO_DIR"/bin/claude-free-usage "$REPO_DIR"/bin/claude-free-statusline "$REPO_DIR"/bin/claude-free-keys \
  "$REPO_DIR"/bin/claude-free-service "$REPO_DIR"/bin/claude-free-splash \
  "$REPO_DIR"/bin/claude-free-map "$REPO_DIR"/bin/claude-continue "$REPO_DIR"/bin/claude-peek \
  "$REPO_DIR"/bin/claude-make "$REPO_DIR"/bin/claude-write "$REPO_DIR"/bin/claude-free-taskcost "$REPO_DIR"/bin/claude-free-fixpath "$BIN/"
# "read files cheaply" tips for Free and Offline (a marked block in their CLAUDE.md; your own text is kept)
for D in "$KEY_DIR" "$LOCAL_DIR"; do
  "$PY" - "$REPO_DIR/config/reading-tips.md" "$D/CLAUDE.md" <<'PY'
import os, re, sys
tips, path = open(sys.argv[1]).read().strip() + "\n", sys.argv[2]
cur = open(path).read() if os.path.exists(path) else ""
block = re.compile(r"<!-- claude-free:reading-tips:start -->.*?<!-- claude-free:reading-tips:end -->\n?", re.S)
cur = block.sub(lambda m: tips, cur) if block.search(cur) else (cur.rstrip("\n") + "\n\n" if cur.strip() else "") + tips
open(path, "w").write(cur)
PY
done
# explorer sub-agent (Free) and the /savepoint command (Pro, Free and Offline; a small text file each)
mkdir -p "$KEY_DIR/agents"
cp "$REPO_DIR/config/agents/explorer.md" "$KEY_DIR/agents/explorer.md"
for D in "$HOME/.claude" "$KEY_DIR" "$LOCAL_DIR"; do
  mkdir -p "$D/commands" && cp "$REPO_DIR/config/commands/savepoint.md" "$D/commands/savepoint.md"
done
mkdir -p "$HOME/.config/claude-launcher"
cp "$REPO_DIR/shell/claude-free.sh" "$HOME/.config/claude-free/claude-free.sh"
if [[ "$IS_MAC" == 1 ]]; then
  # A small "Claude Launcher" app in ~/Applications (find it with Spotlight: Cmd+Space)
  APP="$HOME/Applications/Claude Launcher.app"
  mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
  printf '#!/bin/bash\nexec "$HOME/.local/bin/claude-launcher"\n' > "$APP/Contents/MacOS/claude-launcher"
  chmod 755 "$APP/Contents/MacOS/claude-launcher"
  cat > "$APP/Contents/Info.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>Claude Launcher</string>
  <key>CFBundleDisplayName</key><string>Claude Launcher</string>
  <key>CFBundleIdentifier</key><string>local.claude.launcher.app</string>
  <key>CFBundleExecutable</key><string>claude-launcher</string>
  <key>CFBundleIconFile</key><string>claude-launcher</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleVersion</key><string>2.2</string>
  <key>LSMinimumSystemVersion</key><string>13.0</string>
</dict></plist>
EOF
  if command -v rsvg-convert >/dev/null && command -v iconutil >/dev/null; then
    SET="$(mktemp -d)/claude-launcher.iconset"; mkdir -p "$SET"
    for n in 16 32 128 256 512; do
      rsvg-convert -w $n -h $n "$REPO_DIR/assets/claude-launcher.svg" -o "$SET/icon_${n}x${n}.png"
      rsvg-convert -w $((n*2)) -h $((n*2)) "$REPO_DIR/assets/claude-launcher.svg" -o "$SET/icon_${n}x${n}@2x.png"
    done
    iconutil -c icns "$SET" -o "$APP/Contents/Resources/claude-launcher.icns" || true
  fi
  touch "$APP"
else
  mkdir -p "$HOME/.local/share/icons/hicolor/scalable/apps"
  cp "$REPO_DIR/assets/claude-launcher.svg" "$HOME/.local/share/icons/claude-launcher.svg"
  cp "$REPO_DIR/assets/claude-launcher.svg" "$HOME/.local/share/icons/hicolor/scalable/apps/claude-launcher.svg"
  command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" >/dev/null 2>&1 || true
  cat > "$HOME/.local/share/applications/claude-launcher.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Claude Launcher
GenericName=AI coding assistant launcher
Comment=Start Claude Code with Pro, free models or offline
Exec=$BIN/claude-launcher
Icon=claude-launcher
StartupWMClass=local.claude.launcher
Terminal=false
Categories=Development;
Keywords=claude;ai;code;gemini;ollama;
StartupNotify=true
EOF
fi
RCS=("$HOME/.bashrc"); [[ "$IS_MAC" == 1 ]] && RCS+=("$HOME/.zshrc")   # macOS Terminal uses zsh
for RC in "${RCS[@]}"; do
  touch "$RC"
  if grep -q "claude-free()" "$RC"; then
    echo "$RC already defines claude-free; left as is."
  elif ! grep -q ">>> free-claude-code-setup >>>" "$RC"; then
    cat >> "$RC" <<'EOF'

# >>> free-claude-code-setup >>>  (claude-free, claude-local; keeps your Pro login separate)
for _b in /opt/homebrew/bin/brew /usr/local/bin/brew; do [ "$(uname)" = Darwin ] && [ -x "$_b" ] && eval "$("$_b" shellenv)" && break; done; unset _b
[ -f "$HOME/.config/claude-free/claude-free.sh" ] && . "$HOME/.config/claude-free/claude-free.sh"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) export PATH="$HOME/.local/bin:$PATH" ;; esac
# <<< free-claude-code-setup <<<
EOF
    echo "Added to $RC"
  fi
done

# ---------------------------------------------------------------- 5b. neon "Claude Game" terminal profile
# A NEW GNOME Terminal profile used by the launcher. Your default profile is not changed.
if [[ "$TEST" != 1 ]] && command -v gnome-terminal >/dev/null && command -v gsettings >/dev/null \
   && gsettings list-schemas 2>/dev/null | grep -qx org.gnome.Terminal.ProfilesList; then
  say "Adding the neon 'Claude Game' terminal profile"
  UUID=c1a0de9a-6a3e-4c0d-9e11-c1a0de9a3e11
  P="org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$UUID/"
  gsettings set "$P" visible-name 'Claude Game'
  gsettings set "$P" use-theme-colors false
  gsettings set "$P" background-color '#050409'
  gsettings set "$P" foreground-color '#e8e6ff'
  gsettings set "$P" palette "['#1b1836', '#ff2a4d', '#39ff88', '#ffd166', '#5c8cff', '#b48cff', '#3ad7ff', '#cfc9ff', '#4a4480', '#ff8fa3', '#7dffb0', '#ffe29a', '#8fb0ff', '#d2b8ff', '#8ae8ff', '#ffffff']"
  gsettings set "$P" bold-is-bright true
  gsettings set "$P" cursor-colors-set true
  gsettings set "$P" cursor-background-color '#ffd166'
  gsettings set "$P" cursor-foreground-color '#0b0a1a'
  gsettings set "$P" cursor-shape 'block'
  gsettings set "$P" cursor-blink-mode 'on'
  gsettings set "$P" highlight-colors-set true
  gsettings set "$P" highlight-background-color '#b48cff'
  gsettings set "$P" highlight-foreground-color '#0b0a1a'
  gsettings set "$P" use-system-font false
  gsettings set "$P" font 'Ubuntu Mono 14'
  gsettings set "$P" default-size-columns 110
  gsettings set "$P" default-size-rows 34
  gsettings set "$P" scrollbar-policy 'never'
  gsettings set "$P" audible-bell false
  L=$(gsettings get org.gnome.Terminal.ProfilesList list)
  if ! grep -q "$UUID" <<<"$L"; then
    if [[ "$L" == "@as []" || "$L" == "[]" ]]; then
      D=$(gsettings get org.gnome.Terminal.ProfilesList default | tr -d "'")
      gsettings set org.gnome.Terminal.ProfilesList list "['$D', '$UUID']"
    else
      gsettings set org.gnome.Terminal.ProfilesList list "${L%]}, '$UUID']"
    fi
  fi
  echo "Done (your default terminal profile is unchanged)."
fi

# ---------------------------------------------------------------- 6. background translator service
if [[ "$TEST" != 1 ]]; then
  say "Starting the translator service"
  if [[ "$IS_MAC" == 1 ]]; then
    mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"
    cat > "$HOME/Library/LaunchAgents/local.claude-free-proxy.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>local.claude-free-proxy</string>
  <key>ProgramArguments</key><array><string>$PROXY_DIR/run.sh</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><dict><key>SuccessfulExit</key><false/></dict>
  <key>ThrottleInterval</key><integer>5</integer>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/claude-free-proxy.log</string>
</dict></plist>
EOF
    launchctl bootout "gui/$(id -u)/local.claude-free-proxy" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/local.claude-free-proxy.plist"
  else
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
  fi
  for _ in $(seq 1 40); do curl -s -m 2 -o /dev/null http://127.0.0.1:4000/health/liveliness && break; sleep 2; done
  if curl -s -m 2 -o /dev/null http://127.0.0.1:4000/health/liveliness; then echo "Translator is running."
  else warn "Translator did not start yet. Check: claude-free-service logs"; fi

  # ---------------------------------------------------------------- 7. optional offline mode
  say "Optional: OFFLINE mode (Ollama, runs on your computer)"
  if [[ "$IS_MAC" == 1 ]]; then RAM_GB=$(( $(sysctl -n hw.memsize) / 1024 / 1024 / 1024 ))
  else RAM_GB=$(awk '/MemTotal/{printf "%d", $2/1024/1024}' /proc/meminfo); fi
  echo "Your computer has ${RAM_GB} GB RAM. Offline mode needs about 4 GB free RAM and 3 GB disk."
  DEF=n; (( RAM_GB >= 8 )) && DEF=y
  case "$OFFLINE" in [Yy]*) WANT=y ;; [Nn]*) WANT=n ;; *) ask_yes "Install offline mode (claude-local)?" "$DEF" && WANT=y || WANT=n ;; esac
  if [[ "$WANT" == y && "$IS_MAC" == 1 ]]; then
    # macOS: Ollama from Homebrew, run at login with the same speed settings as on Linux
    command -v ollama >/dev/null || brew install -q ollama
    if ! curl -s -m 2 -o /dev/null http://127.0.0.1:11434; then   # not already running (e.g. the Ollama app)
      cat > "$HOME/Library/LaunchAgents/local.ollama.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>local.ollama</string>
  <key>ProgramArguments</key><array><string>$(command -v ollama)</string><string>serve</string></array>
  <key>EnvironmentVariables</key><dict>
    <key>OLLAMA_FLASH_ATTENTION</key><string>1</string>
    <key>OLLAMA_KV_CACHE_TYPE</key><string>q8_0</string>
    <key>OLLAMA_NUM_PARALLEL</key><string>1</string>
    <key>OLLAMA_CONTEXT_LENGTH</key><string>32768</string>
    <key>OLLAMA_KEEP_ALIVE</key><string>30m</string>
  </dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
</dict></plist>
EOF
      launchctl bootout "gui/$(id -u)/local.ollama" 2>/dev/null || true
      launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/local.ollama.plist"
      for _ in $(seq 1 15); do ollama list >/dev/null 2>&1 && break; sleep 1; done
    fi
    ollama list | awk '{print $1}' | grep -qx "qwen3.5:2b" || ollama pull qwen3.5:2b
    echo "Offline mode ready: claude-local.  Bigger (needs ~16 GB RAM): ollama pull gpt-oss:20b  then claude-local-big"
  elif [[ "$WANT" == y ]]; then
    command -v ollama >/dev/null || curl -fsSL https://ollama.com/install.sh | sh
    if [[ -d /etc/systemd/system ]] && command -v ollama >/dev/null; then
      sudo mkdir -p /etc/systemd/system/ollama.service.d
      sudo cp "$REPO_DIR/config/ollama-override.conf" /etc/systemd/system/ollama.service.d/override.conf
      sudo systemctl daemon-reload && sudo systemctl restart ollama || true
      for _ in $(seq 1 15); do ollama list >/dev/null 2>&1 && break; sleep 1; done
      ollama list | awk '{print $1}' | grep -qx "qwen3.5:2b" || ollama pull qwen3.5:2b
      echo "Offline mode ready: claude-local.  Bigger (needs ~16 GB RAM): ollama pull gpt-oss:20b  then claude-local-big"
    fi
  else
    echo "Skipped. Run ./install.sh again any time to add it."
  fi
fi

say "Done!"
echo "Open a NEW terminal, go to a project folder and run:   claude-free"
if [[ "$IS_MAC" == 1 ]]; then
  echo "Or press Cmd+Space, type  Claude Launcher  and press Enter (game-style: arrows + Enter, 1-8, F = project)."
  echo "The first time it opens a Terminal window, macOS asks to allow it: click OK."
else
  echo "Or open the app menu and start  Claude Launcher  (game-style: arrows + Enter, 1-8, F = project)."
fi
echo "Your normal  claude  (Pro) login is unchanged."
if [[ "$IS_WSL" == 1 ]]; then
  echo
  echo "Windows tip: keep your projects inside Ubuntu (e.g. ~/projects), not on C:, for speed."
  echo "Start the launcher by typing  claude-launcher  in Ubuntu (it may also appear in the Start menu)."
fi
