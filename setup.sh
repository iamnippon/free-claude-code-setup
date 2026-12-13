#!/usr/bin/env bash
# One-line installer:
#   curl -fsSL https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.sh | bash
# Downloads (or updates) TokenQuest into ~/tokenquest (older installs: ~/free-claude-code-setup) and runs install.sh.
set -euo pipefail
REPO="https://github.com/iamnippon/tokenquest.git"
# The project was called free-claude-code-setup before; an existing copy there is kept and updated.
if [[ -n "${FREE_CLAUDE_DIR:-}" ]]; then DEST="$FREE_CLAUDE_DIR"
elif [[ -d "$HOME/free-claude-code-setup/.git" && ! -d "$HOME/tokenquest/.git" ]]; then DEST="$HOME/free-claude-code-setup"
else DEST="$HOME/tokenquest"; fi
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
  echo "Updating $DEST ..."; git -C "$DEST" remote set-url origin "$REPO" 2>/dev/null
  if ! git -C "$DEST" pull --ff-only; then
    # never keep running the old version: save any local edits (git stash list shows them), then take the newest
    echo "The normal update did not work; saving local changes with git stash and getting the newest version ..."
    git -C "$DEST" stash push -u -m "before TokenQuest update" >/dev/null 2>&1 || true
    git -C "$DEST" fetch --depth 1 origin main && git -C "$DEST" reset --hard FETCH_HEAD
  fi
  # keep only the newest version's history, so updates never pile up old versions (only in copies this
  # installer made: they are "shallow"; a full developer clone keeps its history)
  if [[ -f "$(git -C "$DEST" rev-parse --absolute-git-dir)/shallow" ]]; then
    git -C "$DEST" config remote.origin.tagOpt --no-tags          # release tags would keep old versions
    git -C "$DEST" tag -l | xargs -r git -C "$DEST" tag -d >/dev/null
    git -C "$DEST" fetch -q --depth 1 origin main 2>/dev/null &&
      git -C "$DEST" reflog expire --expire=now --all && git -C "$DEST" gc -q --prune=now 2>/dev/null || true
  fi
else
  echo "Downloading to $DEST ..."; git clone --depth 1 "$REPO" "$DEST"
fi
exec "$DEST/install.sh" "$@"
