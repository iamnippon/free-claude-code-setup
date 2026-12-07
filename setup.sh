#!/usr/bin/env bash
# One-line installer:
#   curl -fsSL https://raw.githubusercontent.com/iamnippon/free-claude-code-setup/main/setup.sh | bash
# Downloads (or updates) the project into ~/free-claude-code-setup and runs install.sh.
set -euo pipefail
REPO="https://github.com/iamnippon/free-claude-code-setup.git"
DEST="${FREE_CLAUDE_DIR:-$HOME/free-claude-code-setup}"
if ! command -v git >/dev/null; then
  echo "Installing git (needs your password) ..."
  sudo apt-get update -qq && sudo apt-get install -y git
fi
if [[ -d "$DEST/.git" ]]; then
  echo "Updating $DEST ..."; git -C "$DEST" pull --ff-only
else
  echo "Downloading to $DEST ..."; git clone --depth 1 "$REPO" "$DEST"
fi
exec "$DEST/install.sh" "$@"
