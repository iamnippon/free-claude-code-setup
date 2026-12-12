## Version 2.8: internet search, a bigger terminal, and a real Windows installer

### 🔎 Claude Free can search the internet
Ask anything that needs current facts (news, prices, versions, docs, "who is…"). Claude Free runs the new `claude-search` command by itself: it searches, reads the most relevant parts of the best pages, and answers in a few sentences with numbered **[1] sources** and their links.

You can also run it yourself:
```bash
claude-search "question"
claude-search --deep "a harder question with several parts"
claude-search --links "just give me the list of pages"
```

**Built not to waste tokens:**
- The same question within 24 hours gets the saved answer: **0 tokens**.
- A quick search uses the search service's own answer when it has one: **0 AI tokens**. Otherwise about **900 tokens**; a deep search about **2,000–2,400**.
- Claude Free's conversation receives only the finished answer, never whole pages.

| "Who is the current UN Secretary-General, and when did their term start? Give sources." | Tokens sent | Safety checks | Time |
|---|---|---|---|
| AI fetching pages itself | 318,056 | 7 | 51 s |
| **With `claude-search`** | **36,807 (−88%)** | **0** | **20 s** |

**For the whole web, add a free Tavily key** (1,000 searches a month, no card) in the launcher's **🔑 API KEYS** screen. It has the steps, and SAVE & TEST checks the key. Without a key, search uses **Wikipedia** only: good for general knowledge, but it misses news and many specific pages. Your question goes to the search service and your free AI, so don't search for private material.

### 🪟 A real Windows installer
Paste one line in **CMD or PowerShell**:
```bat
powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/iamnippon/free-claude-code-setup/main/setup.ps1 | iex"
```
It does five things:
1. Installs WSL and Ubuntu if they're missing, and continues after a restart.
2. Creates your Ubuntu user and switches on the background services WSL needs.
3. Runs the normal installer inside Ubuntu.
4. Makes `claude-free`, `claude-local`, `claude-launcher`, `claude-search` and the other commands work in **any CMD or PowerShell window, in any folder**.
5. Adds a **Claude Launcher shortcut on the Desktop** and in the Start menu.

Before, pasting the Linux line in CMD failed with "Windows Subsystem for Linux has no installed distributions", and after installing, CMD didn't know `claude-free`.

The Windows side is tested automatically on GitHub's Windows machines: the commands, PATH entry, shortcuts and icon are created, and removing them works. Those machines can't run Ubuntu inside WSL, so installing Ubuntu and running the commands through it hasn't been tested on a real Windows PC yet. Please report anything that goes wrong.

### 🖥 Bigger Claude window
The launcher's Claude terminal opens **maximized** on Linux, Mac and Windows. Prefer a normal size? Put the word `standard` in `~/.config/claude-launcher/window` (140 × 42, resizable).

### Fixed
An uninstall run with a different home folder (used in tests) could remove your neon "Claude Game" terminal profile. It now leaves your terminal settings alone in that case.

### Platforms
Linux, macOS, and Windows 10/11 (through WSL). Automatic tests pass on Ubuntu 24.04, macOS and Windows.
