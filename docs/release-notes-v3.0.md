## Version 3.0: TokenQuest

![Tour of TokenQuest](https://raw.githubusercontent.com/iamnippon/tokenquest/main/docs/tour.gif)

### 🎮 A new name: TokenQuest
The project is now **TokenQuest**: free AI coding for Claude Code, with no credit card. The repo moved to [iamnippon/tokenquest](https://github.com/iamnippon/tokenquest), and the old address forwards there.

- The launcher, the Windows Desktop and Start-menu shortcut, and the Mac app are now called **TokenQuest**. Old shortcuts and the old Mac app are removed when you update.
- **Nothing to redo.** The commands (`claude-free`, `claude-local` and the rest), your keys and your settings stay as they are.
- New command: `tokenquest` opens the launcher.

### 📖 HOW TO USE: guides inside the app
Click **📖 HOW TO USE** (or press **H**) and pick what you want to do:

| | |
|---|---|
| 🚀 First steps: how it works | 🌐 Build a website |
| 📄 Create documents | 🔍 Check and understand files |
| 🐞 Fix an error or a bug | 🧪 Build an app or program |
| 📚 Study and learn | 🔎 Research with sources |
| 🪙 Save tokens and stay within limits | 🔒 Privacy: which mode for what |

Each guide shows what the AI can do, the steps, **examples you can copy with one click**, tips for good results, and a button that starts the right mode. The same guides are in [docs/GUIDE.md](https://github.com/iamnippon/tokenquest/blob/main/docs/GUIDE.md).

### ℹ About
A new **ABOUT** screen (press **A**): what TokenQuest is, the version, who made it (**iamnippon**), and links to the project page and to report a problem.

### 📊 An honest energy meter
Before, a provider you hadn't added a key for showed a **full** energy bar, as if it had free usage for you. Now it shows an **empty bar marked NO KEY**: on the main screen, on Energy Left, and in `claude-free-usage`. Energy Left also has an **API KEYS** button, so you can add the missing keys straight away.

### 🗑 Removed: abliteration.ai and `/sudo`
It was the only paid option. TokenQuest is free-only again, and updating removes the `/sudo` command. If you saved a key for it, it stays in `~/.claude-free/abliteration-key` until you delete it.

### Also in this release (from 2.9)
- **Smarter token saving:** noisy test, install and build output is filtered; the same output is sent only once; each task stays on one AI; a provider that is down is skipped as a whole.
- **Test-first coding:** `/tdd <task>`, a syntax check after every edit, and short hints when a build fails.
- **Windows:** the Desktop shortcut opens the launcher (it showed a WSL help box before).

### Updating
Run the install line again. Your keys and settings are kept.
- **Linux / Mac:** `curl -fsSL https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.sh | bash`
- **Windows (PowerShell):** `powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.ps1 | iex"`
