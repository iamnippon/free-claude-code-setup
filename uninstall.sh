#!/usr/bin/env bash
# Removes claude-free / claude-local commands, the translator and the launcher.
# Keeps: your keys and free/offline chat history (~/.claude-free, ~/.claude-local),
# Claude Code itself, your Pro login (~/.claude), Ollama and its models.
set -uo pipefail
"$HOME/.local/bin/claude-free-service" stop 2>/dev/null
if [[ "$(uname)" == Darwin ]]; then
  rm -f ~/Library/LaunchAgents/local.claude-free-proxy.plist
  rm -rf ~/Applications/"TokenQuest.app" ~/Applications/"Claude Launcher.app"
  # the Ollama login item added by the installer (Ollama and its models stay)
  launchctl bootout "gui/$(id -u)/local.ollama" 2>/dev/null; rm -f ~/Library/LaunchAgents/local.ollama.plist
else
  systemctl --user disable --now claude-free-proxy 2>/dev/null
  rm -f ~/.config/systemd/user/claude-free-proxy.service
  systemctl --user daemon-reload
fi
rm -rf ~/.local/share/claude-free-proxy ~/.local/share/claude-free-tools ~/.config/claude-free ~/.cache/claude-search ~/.claude-free/maps
rm -f ~/.local/bin/tokenquest ~/.local/bin/claude-launcher ~/.local/bin/claude-launcher-game ~/.local/bin/claude-launcher-classic \
      ~/.local/bin/claude-free-usage ~/.local/bin/claude-free-statusline ~/.local/bin/claude-free-keys \
      ~/.local/bin/claude-free-service ~/.local/bin/claude-free-splash \
      ~/.local/bin/claude-free-map ~/.local/bin/claude-continue ~/.local/bin/claude-peek ~/.local/bin/claude-make ~/.local/bin/claude-write ~/.local/bin/claude-free-taskcost ~/.local/bin/claude-free-fixpath ~/.local/bin/claude-free-check ~/.local/bin/claude-free-setup ~/.local/bin/claude-search \
      ~/.claude/commands/savepoint.md ~/.claude-free/commands/savepoint.md ~/.claude-free/commands/sudo.md ~/.claude-free/commands/tdd.md ~/.claude-local/commands/savepoint.md \
      ~/.claude-free/agents/explorer.md \
      ~/.local/share/applications/claude-launcher.desktop ~/.local/share/icons/claude-launcher.svg \
      ~/.local/share/icons/hicolor/scalable/apps/claude-launcher.svg
# remove the neon "Claude Game" terminal profile (your default profile is untouched)
UUID=c1a0de9a-6a3e-4c0d-9e11-c1a0de9a3e11
# Terminal settings are shared by the whole user account (not by $HOME), so a test uninstall
# with another HOME must not touch them.
REAL_HOME=$(getent passwd "$(id -un)" 2>/dev/null | cut -d: -f6); REAL_HOME=${REAL_HOME:-$HOME}
if [[ "$HOME" == "$REAL_HOME" && "${CLAUDE_FREE_TEST:-0}" != 1 ]] && command -v gsettings >/dev/null && gsettings list-schemas 2>/dev/null | grep -qx org.gnome.Terminal.ProfilesList; then
  L=$(gsettings get org.gnome.Terminal.ProfilesList list)
  gsettings set org.gnome.Terminal.ProfilesList list "$(sed "s/, '$UUID'//; s/'$UUID', //" <<<"$L")"
  dconf reset -f "/org/gnome/terminal/legacy/profiles:/:$UUID/" 2>/dev/null
fi
# remove the block from shell start-up files (works with both GNU and macOS sed)
for RC in ~/.bashrc ~/.zshrc; do
  [[ -f "$RC" ]] || continue
  T="$(mktemp)"
  sed '/# >>> free-claude-code-setup >>>/,/# <<< free-claude-code-setup <<</d' "$RC" > "$T" && cat "$T" > "$RC"
  rm -f "$T"
done
echo "Removed. To also delete your free keys and history:  rm -rf ~/.claude-free ~/.claude-local"
