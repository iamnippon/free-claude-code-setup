#!/usr/bin/env bash
# Removes claude-free / claude-local commands, the translator and the launcher.
# Keeps: your keys and free/offline chat history (~/.claude-free, ~/.claude-local),
# Claude Code itself, your Pro login (~/.claude), Ollama and its models.
set -uo pipefail
systemctl --user disable --now claude-free-proxy 2>/dev/null
rm -f ~/.config/systemd/user/claude-free-proxy.service
systemctl --user daemon-reload
rm -rf ~/.local/share/claude-free-proxy ~/.config/claude-free
rm -f ~/.local/bin/claude-launcher ~/.local/bin/claude-free-usage ~/.local/bin/claude-free-keys \
      ~/.local/share/applications/claude-launcher.desktop ~/.local/share/icons/claude-launcher.svg
sed -i '/# >>> free-claude-code-setup >>>/,/# <<< free-claude-code-setup <<</d' ~/.bashrc
echo "Removed. To also delete your free keys and history:  rm -rf ~/.claude-free ~/.claude-local"
