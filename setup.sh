#!/usr/bin/env bash
# One-line installer:
#   curl -fsSL https://raw.githubusercontent.com/iamnippon/free-claude-code-setup/main/setup.sh | bash
# Downloads (or updates) the project into ~/free-claude-code-setup and runs install.sh.
set -euo pipefail
REPO="https://github.com/iamnippon/free-claude-code-setup.git"
DEST="${FREE_CLAUDE_DIR:-$HOME/free-claude-code-setup}"
if [[ "$(uname)" == Darwin ]]; then
  # macOS: git comes with Apple's free Command Line Tools
  if ! xcode-select -p >/dev/null 2>&1; then
    echo "Installing Apple's Command Line Tools (needed once)."
    echo "A window will open: click  Install  and wait for it to finish."
    xcode-select --install 2>/dev/null || true
    until xcode-select -p >/dev/null 2>&1; do sleep 10; done
    echo "Command Line Tools installed."
  fi
elif ! command -v git >/dev/null; then
  echo "Installing git (needs your password) ..."
  sudo apt-get update -qq && sudo apt-get install -y git
fi
if [[ -d "$DEST/.git" ]]; then
  echo "Updating $DEST ..."; git -C "$DEST" pull --ff-only
else
  echo "Downloading to $DEST ..."; git clone --depth 1 "$REPO" "$DEST"
fi
exec "$DEST/install.sh" "$@"
