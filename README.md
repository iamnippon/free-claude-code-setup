# Free Claude Code: Pro, Free and Offline · Version 2 🎮

Use **Claude Code** (the AI coding assistant) with **free AI models**, or completely **offline**, from a friendly **game-style launcher**. Your **Claude Pro** login stays separate, so you can save Pro for important work.

🐧 **Linux** · 🍎 **macOS** ([Mac users](#mac-users)) · 🪟 **Windows 10/11** through WSL ([Windows users](#windows-users))

![Demo: pick a mode, check energy, scan models, and watch the HUD switch AIs](docs/demo.gif)

<sub>▶ [Watch the full-quality video](docs/demo.mp4)</sub>

**What's new in version 2**
- 🧠 **One AI that picks the model for you.** Six free providers: Munito, Google Gemini, Z.ai, NVIDIA (via OpenRouter), Cloudflare and Groq. When one runs out, the next takes over by itself.
- ⚡ **Up to ~300 million free tokens a month** (about 10 million a day) when you add all the keys.
- 💸 **Uses about half the tokens**: old outputs and images are shrunk before they are re-sent.
- 🎮 **Game-style launcher and terminal**: see how much energy each AI has left, what it's used for and when it refills.

> Unofficial community setup, not made by or affiliated with Anthropic.

---

## 1. Will it work on my computer?

| | Free mode (online) | Offline mode | Offline "big" model |
|---|---|---|---|
| **System** | Ubuntu 24.04+ or Debian 13+ (64-bit), macOS 13+, or Windows 10/11 with WSL | same | same |
| **Processor** | 64-bit Intel or AMD | 4+ cores | 4+ cores |
| **Memory (RAM)** | **4 GB** | **8 GB** (needs ~4 GB free) | **24 GB** (needs ~15 GB free) |
| **Free disk space** | **3 GB** | +3 GB | +13 GB |
| **Internet** | Needed | Only for installing | Only for installing |
| **Graphics card** | Not needed | Not needed (a GPU makes it faster) | Not needed |
| **Accounts** | At least one free key (see below) | none | none |

The launcher and game terminal work on the normal Ubuntu (GNOME) desktop, on macOS and on Windows (WSL). On other Linux desktops, use the commands in a terminal.

### Mac users

Runs **directly on macOS**, no extra system needed.

| | Requirement | How to check |
|---|---|---|
| **macOS** | **macOS 13 Ventura or newer** | Apple menu  → About This Mac |
| **Chip** | **Apple Silicon (M1 or newer)** recommended. Intel Macs work for free mode; offline mode is slow on them | Same window: "Chip" or "Processor" |
| **Memory (RAM)** | **8 GB** for free mode, **16 GB** for offline mode | Same window: "Memory" |
| **Disk** | About **6 GB** free (the installer adds Homebrew, Python and the launcher's window toolkit) | Apple menu → System Settings → General → Storage |
| **Account** | An **administrator** account (to install Homebrew) | System Settings → Users & Groups |

**Install:** press <kbd>Cmd</kbd>+<kbd>Space</kbd>, type **Terminal**, press Enter, and follow [3. Install](#3-install-about-10-minutes) below. Paste with <kbd>Cmd</kbd>+<kbd>V</kbd>. The first time it can take 15–20 minutes:
- A window may ask to install Apple's **Command Line Tools**: click **Install** and wait. The installer continues by itself.
- If you don't have **Homebrew** (the usual Mac package manager), it installs it. Type your Mac password and press <kbd>Return</kbd> when asked.

**Using it on a Mac:** press <kbd>Cmd</kbd>+<kbd>Space</kbd>, type **Claude Launcher**, press Enter. The first time it opens a Terminal window, macOS asks *"Claude Launcher wants to control Terminal"*: click **OK**.

Good to know:
- **Offline mode is fast on Apple Silicon:** replies take seconds, not minutes.
- **The launcher window looks a little different** from normal Mac apps, because it uses a cross-platform toolkit.
- **Claude opens in the Mac's own Terminal** with dark neon colours. The full neon colour set is Linux-only for now.

### Windows users

> **This is not a native Windows app (yet).** It runs inside **WSL**, Microsoft's free, built-in way to run Ubuntu on Windows. Everything works the same as on Linux, including the launcher and game terminal, which open as normal windows. A native Windows version may come later.

**What you need:**

| | Requirement | How to check |
|---|---|---|
| **Windows** | **Windows 11**, or **Windows 10 version 21H2 or newer**, 64-bit | Press <kbd>Win</kbd>+<kbd>R</kbd>, type `winver`, press Enter |
| **Virtualization** | Must be **Enabled** | Task Manager → Performance → CPU → "Virtualization". If it says Disabled, switch it on in your PC's BIOS settings |
| **Memory (RAM)** | **8 GB** for free mode, **16 GB** for offline mode | Settings → System → About |
| **S mode** | Must be **off** | Settings → System → Activation. Leaving S mode is free |

Not supported: Windows 7, 8 and 8.1, 32-bit Windows, and computers where your school or office blocks WSL. Windows on ARM (e.g. Snapdragon laptops) is untested.

**Install on Windows (one extra step):**

1. Right-click the **Start** button → **Terminal (Admin)** or **PowerShell (Admin)**, then run:
   ```powershell
   wsl --install -d Ubuntu
   ```
2. **Restart** your computer. Ubuntu opens by itself; choose a username and password (they're only for Ubuntu).
3. In the **Ubuntu** window, follow [3. Install](#3-install-about-10-minutes) below, same as Linux.
   - The first time, the installer may ask you to restart WSL: close Ubuntu, run `wsl --shutdown` in PowerShell, open **Ubuntu** from the Start menu, and run the install line again.

**Using it on Windows:** open **Ubuntu** from the Start menu, then type `claude-launcher` (it may also appear in the Start menu as *Claude Launcher*). Keep your projects inside Ubuntu, e.g. `~/projects`, not on `C:`, because it's much faster.

---

## 2. Get your free keys (10 minutes)

You need **at least one**. Every extra key adds more free AI per day. None need a credit card.

| | Provider | Get a free key | Free per day | Used for |
|---|---|---|---|---|
| 🧠 | ⭐ **Munito AI** | https://munito.ai → API keys | ~6M tokens | Main brain: writes your code |
| 👁 | ⭐ **Google Gemini** | https://aistudio.google.com/apikey | ~1,000 requests | Reads images, first backup |
| ⚡ | **Z.ai (GLM)** | https://z.ai/manage-apikey/apikey-list | not published | Fast backup |
| 🐉 | **OpenRouter** (NVIDIA) | https://openrouter.ai/settings/keys | ~50 requests | Big-model backup. Set the key's **credit limit to 0** |
| ☁ | **Cloudflare Workers AI** | https://dash.cloudflare.com/profile/api-tokens | ~20–25 big requests | Emergency backup. Needs a token *and* your account ID |
| 🏃 | **Groq** | https://console.groq.com/keys | 1,000 small requests | Small background jobs |

Keep your keys private and never post them online.

---

## 3. Install (about 10 minutes)

**Step 1.** Open the **Terminal**: press <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>T</kbd>.

**Step 2.** Copy this line, paste it with <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>, and press <kbd>Enter</kbd>:

```bash
curl -fsSL https://raw.githubusercontent.com/iamnippon/free-claude-code-setup/main/setup.sh | bash
```

**Step 3.** Answer the questions:
- **Password:** your computer password. Nothing shows while you type; that's normal.
- **Keys:** paste each key, then press <kbd>Enter</kbd>. The key stays hidden. Press <kbd>Enter</kbd> to skip any you don't have.
- **Offline mode?** Answer **Y** if you have 8 GB RAM or more.

**Step 4.** When it says **Done!**, close the Terminal. ✅

Already on version 1? Run the same line again. Your keys are kept; then run `claude-free-keys` to add the new providers.

---

## 4. How to use it

### The launcher

Press the <kbd>Super</kbd> (Windows-logo) key, type **Claude Launcher**, and open it. Look for the robot icon.

| Key | What it does |
|---|---|
| <kbd>←</kbd> <kbd>→</kbd> <kbd>↑</kbd> <kbd>↓</kbd> + <kbd>Enter</kbd> | Choose a mode, then **choose the project folder** (your last one is pre-selected), and start |
| <kbd>1</kbd>–<kbd>8</kbd> | Jump straight to a mode |
| <kbd>F</kbd> | Change the pre-selected project folder |
| <kbd>R</kbd> | Refresh the energy bars |
| <kbd>Esc</kbd> | Back / quit |

| Mode | What it uses |
|---|---|
| ⚡ **Claude Free** | Free cloud AI, best model picked for you |
| 👑 **Claude Pro** | Your Claude Pro plan, for important work |
| 📴 **Offline** / 🐉 **Offline Big** | AI on your own computer, no internet |
| 💬 **Quick Chat** | Fast offline answers, no file editing |
| 📊 **Energy Left** | How much free AI is left, per provider |
| 📡 **Scan Models** | Which free models are online right now |
| ⏩ **Continue** | Pro ran out? Carry on in Free, Offline or Pro from your last save point ([see below](#when-pro-runs-out)) |

### Energy Left: how much is left, and when it refills

One card per AI: what it's used for, an energy bar, **READY / BUSY / USED UP**, what's left, and a refill countdown.

![Energy Left screen](docs/screenshots/energy.png)

### Scan Models: who is online

Green means online (with its answer time), yellow means busy or slow, red means used up for today. Yellow and red are fine: Claude Free skips them automatically.

![Scan Models screen](docs/screenshots/scan.png)

### The game terminal

Every start begins with a short animated intro: a glowing AI eye made of characters opens, looks around and blinks (crimson for Claude Free, cyan for Offline). Press any key to skip it, or turn it off with `export CLAUDE_FREE_SPLASH=0`.

![Animated ASCII eye intro](docs/screenshots/splash.png)

Claude opens in a dark **Claude Game** terminal (your normal terminal profile is not changed). The 3 lines at the bottom are your game **HUD**:

![The 3-line game HUD](docs/screenshots/hud.png)

| HUD line | What it shows |
|---|---|
| 🎮 **PRESS START** / ⚔ **QUEST** / ✔ **QUEST DONE** | What's happening now, and which AIs wrote this reply, e.g. *Munito DeepSeek 82% + Gemini 18% · 7 moves* |
| ⚠ **… busy · switching player** | One AI is busy; the next one is taking over |
| 👾 **PARTY** | Your free AI team with an energy bar each (green → yellow → red, ✖ KO = used up today). The one writing right now is marked **▶** |
| 🏆 **LVL** · ⚔ **moves today** · 🔥 **streak** | Your level and XP grow with every move Claude makes; the streak counts days in a row you've used it; ↻ shows when energy refills |

While it works, Claude says things like *Summoning…*, *Opening the third eye…*, *Raising dead code…* or *Fighting the boss…*

### Or in a terminal

Inside your project folder:

| Command | What it uses | Cost |
|---|---|---|
| `claude-free` | Free cloud AI, picks the model, switches when one runs out | Free |
| `claude` | Your Claude Pro plan | Your subscription |
| `claude-local` | Offline model on your computer | Free |
| `claude-free-usage` | Free usage left today (`--details` for more) | — |
| `claude-free-keys` | Add or change your free keys | — |
| `claude-continue` | Continue your last work in Claude Free (`--local` Offline, `--pro` Pro) | — |
| `claude-make source.md out.pdf` | Turn one Markdown/HTML/CSV file into a finished PDF, Word, PowerPoint, Excel, OpenDocument, web page or image | — |
| `claude-peek file` | Show any document, image or code file as cheap text (what the free AI uses) | — |
| `claude-free-map` | Write a compact project map so any Claude finds files in fewer steps | — |
| `/savepoint` | *(inside Claude)* Save your progress to `.claude/PROGRESS.md` | — |

**Save your Pro usage:** start with `claude-free`. If it gets stuck on something hard, open a **new** session with `claude` (Pro).

**Privacy:** free providers may learn from what you send. For private or client code, use `claude` (Pro) or `claude-local` (offline).

---

### When Pro runs out

Claude Pro has usage limits. When you hit one in the middle of a task, you don't have to explain everything again:

1. **Before you stop** (or when Claude warns you're close to the limit), type **`/savepoint`** in Claude. It writes `.claude/PROGRESS.md`: goal, what's done, what's half-done, decisions, next steps, files changed and how to test.
2. **Continue:** open the launcher → **⏩ CONTINUE** → **FREE**. Or run `claude-continue` in your project folder. The free AI reads the save point and carries on from the next step, updating `PROGRESS.md` as it goes.
3. **Pro has reset?** `claude-continue --pro`: Pro picks up everything the free AI did in between.

- **Forgot to save?** `claude-continue` builds an automatic save point from your last session **on your computer, with no AI and nothing sent anywhere**: your last requests, the files changed, the last answer and git status.
- **Private or client code:** run `claude-continue --private` once in that project. From then on it continues **Offline** (or Pro), never on free cloud AIs.
- **Good to know:** the free AI is not as strong as Pro. It's good at clear next steps, less good at hard design decisions, so a clear save point helps a lot.

## 5. How much free AI do I get?

With **all six keys**, roughly:

| | Per day | Per month |
|---|---|---|
| Munito (3 coding models × 2M) | ~6M tokens | ~180M |
| Google Gemini, Z.ai, OpenRouter, Cloudflare, Groq together | ~4M tokens | ~120M |
| **Total** | **~10M tokens** | **~300M tokens** |

About 7M a day is published by the providers; the rest depends on Gemini and Z.ai, which don't publish exact limits. One normal coding task uses about 100K–500K tokens, so that's roughly **20–100 tasks a day**. Providers change their free limits often.

**Refill times:** Munito, OpenRouter and Cloudflare at midnight UTC · Gemini at midnight US Pacific · Groq every 24 hours.

### How it saves tokens

Every step Claude takes re-sends its instructions and tool list before your actual work. Version 2.4 measured and cut that fixed load:

| Per step | Before | Now |
|---|---|---|
| Tool descriptions | ~8,000 tokens (12 tools) | ~4,300 tokens (7 tools) |
| Total fixed load | ~12,600 tokens | **~6,900 tokens (about 45% less)** |
| Re-used from the provider's cache (Munito, from the 2nd step) | 0% | **up to ~97%** |

- **Only the tools free models use well:** Bash, Read, Edit, Write, Glob, Grep and Agent. Tools that never work on free models, like web search, are left out. Need all of them? `CLAUDE_FREE_TOOLS=all claude-free`.
- **Caching:** a conversation stays on the same AI unless it runs out, so the provider can re-use the repeated start of each request. The HUD shows **♻ % cached** for each reply.
- **Explorer sub-agent:** for "where is X / how does Y work", Claude can send an *explorer* that reads files in its own separate context and returns only a short summary. All that reading never enters your main conversation.
- **Sub-agents use a mid-tier model** (Munito GLM first), so the main model's daily quota lasts longer.
- **Auto mode's safety check is cheaper.** In auto permission mode, Claude Code asks the AI "is this command safe?" before running it, and each check sends ~30,000 tokens. Read-only commands such as `pdfinfo`, `file`, `wc`, `git log`, `git diff`, `fc-list` and common `--version` checks are pre-allowed, so they skip the check, also when chained with `&&`, `;` or `|`. The free AI is told to prefer such simple commands over loops and `python -c` when it only looks around. Any other check goes to a mid-tier model, not your main one, and the HUD doesn't count it as a move. Your own allow rules in `~/.claude-free/settings.json` are kept.
- **Files are read in their cheapest form.** `claude-peek` turns any file into text before the AI reads it: PDF, Word, Excel, PowerPoint, OpenDocument, HTML, CSV and EPUB become plain text, images give their text (OCR), and big code files give an outline with line numbers, so only the needed lines are read. The free AI is told to use it first. That keeps the conversation on the main model with its cache, instead of switching to a vision model for page pictures. A 3-page PDF is about 2,300 tokens as text, and an 800-line code file's outline is about 4% of the file.
- **Text instead of pictures, automatically.** Even when the AI reads an image or PDF file directly, the translator checks it first. If it's mostly text (OCR for images, the text layer for PDFs), it sends the text instead of the pictures, so the task stays on the same AI with its cache. Measured on a screenshot: 7,488 → 277 new tokens. If the AI needs to *see* it (layout, photo, chart, design), it reads the file again and gets the real picture. If the AI already ran `claude-peek` on that file, its first read gets the picture straight away. Images you paste into the chat are never changed. Turn it off with `CLAUDE_FREE_OCR_FIRST=0` in the translator's environment.
- **Busy or failing AIs are skipped at once.** When a provider says it's busy or has a server error, the translator moves to the next AI straight away and skips the failing one: 1 minute after the first failure, then 2, 4, 8, up to 15 minutes while it keeps failing. Its first success resets this. Your conversation stays on one AI, so its cache stays warm and you don't wait 10–25 seconds at the start of each task.
- **Documents in a few steps.** Asked for a PDF, Word file, slides or a spreadsheet, the free AI writes the content once as simple Markdown and runs `claude-make`, which builds the finished file (clean styling, page or slide count reported). No checking fonts or installed tools first, no safety checks. Measured (Claude Free, auto mode): a **3-page PDF** in 6 steps, 28 s, ~48K tokens sent (81% cached), 0 safety checks; a **6-slide PowerPoint** with speaker notes in 4 steps, 14 s. Before, a similar PDF request used ~242K tokens and never produced the file.
- **Code without waste.** The free AI is told to change files with Edit instead of rewriting them, and to write big files in parts, so a failed reply loses little. Measured: a tested Python to-do app in 4 steps, 30 s (only running the code is safety-checked).
- **Project map:** `claude-free-map` writes a compact map of your project. Claude reads it only when needed, instead of opening files one by one.
- **Privacy:** your account e-mail, which Claude Code adds to its background context, is removed before any request leaves your computer.
- Claude keeps up to **120K tokens** of conversation, then summarises the oldest part.
- File reads are capped at **12K tokens** and command output at **15K characters**.
- Old tool outputs are shortened and old images replaced by a short note before they are sent again.
- Images go only to models that can see them, so a text-only model is never sent an image.

---

## 🤖 Need help? Ask any AI

Copy this message into **ChatGPT, Claude, Gemini or any AI chat**:

> Help me install and set up this free Claude Code setup on my Linux computer, step by step.
> Follow the guide at https://github.com/iamnippon/free-claude-code-setup/blob/main/AGENTS.md
> Give me one command at a time and tell me what to look for in the output.

AI coding tools such as Claude Code, Codex, Cursor and Gemini CLI read [`AGENTS.md`](AGENTS.md) automatically when you open this folder.

---

## Common problems

| Problem | Fix |
|---|---|
| `claude-free: command not found` | Close the Terminal and open a new one |
| HUD says *busy · switching player* for a long time | Open **Scan Models**. If all are red, today's free use is finished: use Pro or Offline |
| "Can't connect" | Run `claude-free-service restart` |
| `401` or "invalid key" | Make a new key, then run `claude-free-keys` |
| Launcher looks like the old grey menu | Install the GTK parts: `sudo apt install python3-gi gir1.2-gtk-4.0` |
| Offline: "issue with the selected model" | Run `ollama pull qwen3.5:2b` |
| Claude says it can't use a tool it needs | Free mode loads fewer tools to save tokens. Start it with `CLAUDE_FREE_TOOLS=all claude-free` |
| Offline is slow | Normal on a laptop: the first reply takes 1–2 minutes. Close Chrome and keep it plugged in |
| **Mac:** Claude Launcher shows "could not open its window" | Run the install line again in Terminal. Meanwhile use `claude-free` in Terminal |
| **Mac:** the launcher doesn't open Terminal | System Settings → Privacy & Security → Automation → allow Claude Launcher to control **Terminal** |
| **Mac:** "Can't connect" | Run `claude-free-service restart` |
| **Windows:** `wsl --install` fails or says virtualization is off | Switch on virtualization in the BIOS (often called *Intel VT-x*, *SVM* or *AMD-V*), restart, try again |
| **Windows:** launcher window doesn't open | Update WSL: run `wsl --update` in PowerShell, then `wsl --shutdown`, and open Ubuntu again |

More problems and fixes: [AGENTS.md](AGENTS.md#troubleshooting).

---

## Update or remove

- **Update:** run the install line again. Your keys and settings are kept.
- **Remove:** `~/free-claude-code-setup/uninstall.sh`. This keeps your keys, Claude Code and your Pro login.

<details>
<summary><b>How it works (for advanced users)</b></summary>

Claude Code can talk to any Anthropic-compatible server. `claude-free` points it at a small local translator (LiteLLM on `127.0.0.1:4000`). For every request, the translator:

1. Picks the kind of job: **main** (coding), **vision** (has an image), **long** (very long conversation) or **fast** (small background job).
2. Takes the first model for that job that hasn't used up its daily limit:

| Job | Order |
|---|---|
| Main | Munito DeepSeek → Munito GLM → Gemini Flash-Lite → Z.ai GLM → Munito DeepSeek-V4 → NVIDIA Nemotron → Cloudflare gpt-oss → OpenRouter |
| Images | Gemini → Munito Qwen → Gemma → OpenRouter |
| Long | Gemini Flash-Lite → Munito DeepSeek → Munito GLM → Z.ai GLM |
| Fast | Groq gpt-oss-20b → Munito GLM → Z.ai GLM → Gemini Flash-Lite |

3. If a model is busy or hits its limit, switches to the next one and remembers it until the provider's refill time.

To force one model: `CLAUDE_FREE_MODEL=<name> claude-free`; list them with `claude-free-models`. Edit `~/.local/share/claude-free-proxy/config.yaml` to add or swap models.

Each command uses its own settings folder (`~/.claude-free`, `~/.claude-local`), so your Pro login in `~/.claude` is never touched. Keys are stored only in `~/.claude-free/<provider>-key` (readable by you only).

**Providers not used:** Mistral (its free plan no longer includes the API), Cerebras (needs a card), NVIDIA direct (not available in every country; NVIDIA models come through OpenRouter instead).
</details>

---

## Version history

### Version 2.4: smart token saving and "When Pro runs out"
- **About 45% less sent with every step:** free mode loads only the tools free models use well (measured: ~12,600 → ~6,900 tokens per step).
- **Prompt caching measured and shown:** Munito re-uses up to ~97% of each request from its cache; the HUD shows ♻ % cached.
- **Explorer sub-agent** and a **mid-tier model for sub-agents**, so file-reading stays out of the main conversation and the main quota lasts longer.
- **`claude-free-map`:** compact project map, read only when needed.
- **`/savepoint` and `claude-continue`:** save your progress and continue in Free, Offline or Pro, with an automatic save point when you forgot (built locally, no AI). Private projects continue Offline only.
- Launcher: always asks which project folder to open before starting (the last one is pre-selected).
- Launcher: the **⏩ CONTINUE** tile replaces Backup Free (still available as `claude-free-direct`).
- Privacy: your account e-mail is no longer sent to free providers.
- **`claude-make`**: one Markdown/HTML/CSV file becomes a PDF, Word, PowerPoint, Excel, OpenDocument, web page or image. Pre-allowed: it only writes document types, only in the project folder, and never replaces a file it didn't make. Plus short tips that stop over-planning for documents and code.
- **`claude-peek`**: documents, spreadsheets, slides, images (OCR) and big code files are read as text or an outline, not as page pictures or whole files. The installer adds `poppler-utils`, `tesseract-ocr` and `catdoc` for it.
- Text-heavy images and PDFs read by the AI are sent as text, not pictures (first read; a second read gets the picture).
- A busy provider is skipped for a minute instead of retried (saved up to a minute of waiting per step).
- Background jobs (titles, summaries) no longer try Groq first; it rejected them.
- Auto mode's safety check: read-only commands skip it, the rest use a mid-tier model (a real PDF task went from ~64K to ~32K tokens).

### Version 2.3: spooky game intro and game HUD
- Animated ASCII-art intro: a glowing AI eye opens, looks around and blinks before Claude starts. Crimson for Claude Free, cyan for Offline. Any key skips it; `CLAUDE_FREE_SPLASH=0` turns it off.
- New 3-line game HUD: quest status, your AI **party** with energy bars (the one writing now is marked ▶), and a **player** line with level, XP, moves today, day streak and refill countdown.
- Darker, spookier terminal colours and new "thinking" words (*Summoning…*, *Opening the third eye…*, *Raising dead code…*).

### Version 2.2: macOS support
- Runs **directly on macOS 13+** with the same single install line. On a Mac the installer sets up Homebrew, a login service for the translator, a *Claude Launcher* app (find it with Spotlight) and fast offline mode with Ollama.
- New `claude-free-service` command to start, restart or check the translator on any system.
- Automatic install tests on fresh Linux and macOS machines on every change.

### Version 2.1: Windows support (through WSL)
- Runs on **Windows 10/11** through WSL, with the same single install line. The installer notices WSL and switches on what it needs.
- Clear Windows requirements and install steps in this README. Not a native Windows app yet.

### Version 2 (December 2026): smarter, cheaper, game-style
- **One AI for everything:** `claude-free` now picks the model for each request (coding, images, long chats, small jobs). No more choosing models by hand.
- **More free providers:** added **Munito AI** (main brain, ~6M tokens/day), **Z.ai GLM** and **Cloudflare Workers AI**, next to Google Gemini, OpenRouter/NVIDIA and Groq. Up to **~300M free tokens a month**.
- **Automatic switching on limits:** when a provider runs out, it is skipped until its refill time, and the next one takes over.
- **Token saving:** about **half the tokens** per task: smaller context, capped file reads and command output, old outputs and images shrunk before re-sending.
- **Game-style launcher** (GTK 4): neon mode tiles, keyboard controls, project picker, live energy bars, an **Energy Left** screen with per-provider cards and refill countdowns, and a **Scan Models** screen with green/yellow/red lamps.
- **Game terminal:** neon **Claude Game** terminal profile, game "thinking" words and a **HUD** showing which AI wrote each reply and how much energy is left.
- **New robot icon** for the launcher.
- **Offline mode is lighter:** now uses `qwen3.5:2b` (needs ~4 GB free RAM instead of ~8 GB).
- The old simple launcher is kept as a fallback if GTK 4 is missing.

### Version 1: first release
- **Three ways to run Claude Code:** `claude` (Pro), `claude-free` (free cloud models) and `claude-local` (offline with Ollama), each with its own settings folder so the Pro login is never touched.
- **Free models** from Google Gemini, NVIDIA (via OpenRouter) and Groq through a local LiteLLM translator, with a fixed fallback order.
- **Offline mode** with `qwen3.5:9b`, plus `gpt-oss:20b` as the big model.
- **Claude Launcher** (simple menu): choose Pro, Free or Offline, then a model, then a folder.
- **`claude-free-usage`** text meter for today's free usage, and **`claude-free-keys`** to save keys with hidden input.
- **One-line install**, uninstaller, and an `AGENTS.md` guide so any AI assistant can help with setup.

## License

MIT. Free to use, share and change.
