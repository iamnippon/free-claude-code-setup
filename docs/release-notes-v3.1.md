## Version 3.1: Windows fixes

### 🪟 The Claude terminal no longer closes by itself (Windows)
On Windows, the Claude terminal opened from TokenQuest could close by itself a few seconds after it opened, even while you were typing.

- **Why:** Windows shuts Ubuntu down a few seconds after its last Windows program ends, and the terminal TokenQuest opens didn't count. TokenQuest closed itself right after opening the terminal, so Ubuntu, and the terminal with it, went down moments later.
- **Now:** TokenQuest hides and keeps running until you close the terminal, then quits. If you open TokenQuest again in the meantime, you get a fresh menu.
- Linux and Mac work as before.

### ♻️ Updates replace the old version cleanly
- **Windows:** the update also removes old "Claude Launcher" entries that Windows put in the Start menu by itself, and tells you which version is now installed.
- **If the normal update fails,** for example because files were edited by hand, your edits are kept as a backup (`git stash`) and the newest version is installed. Before, the old version stayed in place.
- **No growing space:** each update keeps only the newest version, about 15 MB in all, however often you update.

### 🖼 New link preview
A new picture shows when you share the project link.

### Updating
Run the install line again. Your keys and settings are kept.
- **Windows (PowerShell):** `powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.ps1 | iex"`
  Then open TokenQuest again from the Desktop shortcut. If an old icon is pinned to the taskbar, unpin it and pin TokenQuest instead.
- **Linux / Mac:** `curl -fsSL https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.sh | bash`

All the 3.0 features (the TokenQuest name, HOW TO USE guides, the honest energy meter) are described in the [3.0 release](https://github.com/iamnippon/tokenquest/releases/tag/v3.0).
