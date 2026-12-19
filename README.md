# TokenQuest: free AI coding for Claude Code. Almost 1 billion free tokens a month, no credit card 🎮

[![Version 3.4](https://img.shields.io/badge/version-3.4-39ff88)](https://github.com/iamnippon/tokenquest/releases) [![MIT licence](https://img.shields.io/badge/licence-MIT-blue)](LICENSE) [![Tests](https://github.com/iamnippon/tokenquest/actions/workflows/install-test.yml/badge.svg)](https://github.com/iamnippon/tokenquest/actions/workflows/install-test.yml) ![Linux · macOS · Windows](https://img.shields.io/badge/runs%20on-Linux%20%C2%B7%20macOS%20%C2%B7%20Windows-ffd166) ![No credit card](https://img.shields.io/badge/credit%20card-not%20needed-ff9f1c)

**TokenQuest** lets you use **Claude Code** (the AI coding assistant) with **8 free AI providers**, or completely **offline**, from a game-style launcher. **No credit card, no paid plan.** Your **Claude Pro** login stays separate, so you save Pro for the hard work.

| | |
|---|---|
| 🎁 **Free AI** | **~960M tokens a month** (about 32M a day, roughly 60–320 coding tasks a day) |
| 💳 **No card needed** | **$0**. Every provider has a free tier you sign up for without a credit card |
| 🧠 **Smart** | Picks the right AI for each step: the strongest coder to fix a failing test, a fast one to read files, one that can see for pictures |
| 💸 **Efficient** | **42% fewer tokens** than version 1 on the same real task: each free token goes ~1.7× further |
| 🔁 **Never stuck** | When one AI runs out or is busy, the next takes over by itself |
| 🙅 **No Claude Pro needed** | Free and Offline need no Claude account or plan: [no login screen](#no-claude-pro-or-no-claude-account-at-all-no-problem) |
| 🔒 **Safe** | If you do have Pro, its login is never touched; keys stay only on your computer |
| 💻 **Runs on** | 🐧 Linux · 🍎 macOS ([Mac users](#mac-users)) · 🪟 Windows 10/11 through WSL ([Windows users](#windows-users)) |

![Tour of TokenQuest: the launcher, step-by-step guides, energy left, model scan and about](docs/tour.gif)

<sub>▶ [Watch a real task from start to finish](docs/demo.mp4) (recorded with version 2, before the new name)</sub>

### 🆕 New in 3.4, 3.3, 3.2 and 3.1

- **3.4: your map, your size, and an MCP server.** `claude-free-map --budget small|medium|large` (or `--tokens N`, `--seconds N`) writes a project map that fits the AI and the session you have; the automatic map is unchanged. `claude-free-mcp` answers quota, model and routing questions from any MCP client. [Details](#version-34-your-map-your-size-mcp)
- **3.3: smarter backups, more token saving, safer.** When an AI fails, the backups are chosen for that request (with a key, not busy, able to see your picture), and every failed try is remembered. Search results, file lists, error traces and JSON are sent shorter; keys and passwords in command output never leave your computer; an old pasted screenshot stops tying you to a weaker AI; the project map lists the most-used code with line numbers; the status line no longer slows down in long sessions; optional rules of your own (`policy.py`). [Details](#version-33-smarter-backups-more-saving-safer)
- **3.2: it learns which AI works best on your computer** and picks that one first. See [Power boosts](#-power-boosts-what-tokenquest-adds-to-claude-code).
- **3.1, Windows fixes:** the Claude terminal no longer closes by itself after a few seconds, and updating cleanly replaces the old version without using more space each time. [Details](#version-31-windows-fixes)

- **New name: TokenQuest.** Same commands, same keys, nothing to redo: just run the install line again to update.
- **📖 HOW TO USE** inside the app: 10 step-by-step guides for what students and coders do most (build a website, make documents, check files, fix bugs, build an app, study, research), with examples you can copy in one click. Also in [docs/GUIDE.md](docs/GUIDE.md).
- **Smarter token saving:** noisy test/install/build output is filtered, repeated output is sent once, and each task stays on one AI so its cache keeps working.
- **Test-first coding:** `/tdd <task>`, an automatic syntax check after every edit, and short hints when a build fails.
- **Honest energy meter:** providers you haven't added a key for show an empty bar marked **NO KEY**, not a full one.
- **ℹ ABOUT** screen, a `tokenquest` command, and a fixed Windows Desktop shortcut.
- [All changes in 3.0](#version-30-tokenquest)

## ⚡ Quick start (about 25 minutes)

1. **Get your free keys first:** make free accounts and copy their API keys into a private note ([step-by-step for all 8](#2-get-your-free-keys-do-this-before-you-install-15-minutes)). At least one; ⭐ [Munito](https://munito.ai) and ⭐ [Google Gemini](https://aistudio.google.com/apikey) give the most.
2. **Install:** open a Terminal and run this, then paste each key when it asks for that provider:
   ```bash
   curl -fsSL https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.sh | bash
   ```
3. **Use it:** open **TokenQuest**, or type `claude-free` in your project folder. New to this? Click **📖 HOW TO USE** in the app, or read the [guide](docs/GUIDE.md).

Step-by-step help: [Get your keys](#2-get-your-free-keys-do-this-before-you-install-15-minutes) · [Will it work on my computer?](#3-will-it-work-on-my-computer) · [Install in detail](#4-install-about-10-minutes) · [How to use it](#5-how-to-use-it)

## 📖 How to use: step-by-step guides

New to AI coding? The app has a **📖 HOW TO USE** button (or press **H**) with a guide for each common task: what it can do, the steps, examples you can copy with one click, and tips. The same guides are in **[docs/GUIDE.md](docs/GUIDE.md)**:

| I want to… | Guide |
|---|---|
| Understand how it works | [🚀 First steps](docs/GUIDE.md#first-steps-how-it-works) |
| Build a website (portfolio, landing page, web app) | [🌐 Build a website](docs/GUIDE.md#build-a-website) |
| Make a PDF, Word, PowerPoint or Excel file | [📄 Create documents](docs/GUIDE.md#create-documents) |
| Summarise or check PDFs, scans, pictures | [🔍 Check and understand files](docs/GUIDE.md#check-and-understand-files) |
| Fix an error or a bug | [🐞 Fix an error or a bug](docs/GUIDE.md#fix-an-error-or-a-bug) |
| Build an app or a final-year project | [🧪 Build an app or program](docs/GUIDE.md#build-an-app-or-program) |
| Learn and revise (students) | [📚 Study and learn](docs/GUIDE.md#study-and-learn) |
| Get answers from the internet with sources | [🔎 Research with sources](docs/GUIDE.md#research-with-sources) |
| Make the free limits last | [🪙 Save tokens](docs/GUIDE.md#save-tokens-and-stay-within-limits) |
| Know what's private | [🔒 Privacy](docs/GUIDE.md#privacy-which-mode-for-what) |

> Unofficial community setup, not made by or affiliated with Anthropic.

---

## 🚀 Power boosts: what TokenQuest adds to Claude Code

Plain Claude Code with a free AI runs out of quota fast and gets stuck when that AI is busy. These boosts are what make it work for free, all day. They run by themselves; you don't have to switch anything on.

**🧠 Picks the right AI, and learns**

| Boost | What it does for you | Idea from |
|---|---|---|
| **Right AI for each job** | Normal coding steps, fixing a failed test, reading pictures, writing documents, quick background jobs: each goes to the free AI that suits it best. | TokenQuest |
| **Learns what works on your computer** 🆕 | Remembers which AI's steps actually work (did the command or test it ran pass?), which ones error or time out, and how fast each answers. Next time it picks the better one first. Kept across restarts, fades if not refreshed. See it with `claude-free-usage --learned`. | TokenQuest |
| **Stays on one AI per task** | Once an AI is doing well on a task, the next steps stay with it, so the provider's cache keeps working (cheaper and faster). It moves on only if that AI fails or a much better coder is needed. | [OmniRoute](https://github.com/diegosouzapw/OmniRoute) ("last-known-good" routing) |
| **Skips a provider that's down** | When two models of one provider fail within two minutes, the whole provider is skipped for a while, instead of trying its models one by one. | [OmniRoute](https://github.com/diegosouzapw/OmniRoute) (circuit breaker) |
| **Busy AI? Next one takes over** | A busy or failing AI is skipped for 1 to 15 minutes, and the next one answers at once. | TokenQuest |
| **Backups chosen for each request** 🆕 | If the chosen AI fails, the next ones are picked for that request: only providers you have a key for, not busy or used up, able to see your picture or hold a long conversation, at most two per provider. Every failed try is counted, so it is skipped next time. | TokenQuest |
| **Your own rules** 🆕 | Optional: a small `policy.py` can pick a model, add instructions or refuse requests (for example "never send this project to provider X"). Errors in it are ignored, so it can't break anything. | [claude-code-router](https://github.com/musistudio/claude-code-router) (custom router) |
| **Knows what's used up** | Remembers which providers hit today's free limit and skips them until they refill. | TokenQuest |

**✂️ Saves tokens** (more details in [How it saves tokens](#6-how-it-saves-tokens))

| Boost | What it does for you | Idea from |
|---|---|---|
| **Filters noisy output** | Long output from tests, installs, builds, `git clone/pull` and downloads is cut to what matters: errors, warnings, the summary. Measured: a pytest run 12,308 → 716 characters, a pip install 7,584 → 786. Error lines are never lost: any a filter would hide are put back. | [OmniRoute](https://github.com/diegosouzapw/OmniRoute) (command-aware filters), [token-saver](https://github.com/ppgranger/token-saver) (error-line recovery) |
| **Shorter search results and file lists** 🆕 | `grep`/search results name each file once; long file lists (`find`, the Glob tool) become one line per folder. Measured: a 400-file `find` 51,109 → 12,725 characters, a project-wide `grep -rn` 24,909 → 17,447. | [rtk](https://github.com/rtk-ai/rtk), [token-saver](https://github.com/ppgranger/token-saver) |
| **Shorter error traces and JSON** 🆕 | Stack frames inside installed libraries are folded (your own code's frames and every error message stay); pretty-printed JSON is sent one value per line. Measured: a Python error through three libraries 10,805 → 3,780 characters. | [token-saver](https://github.com/ppgranger/token-saver), [Tamp](https://github.com/sliday/tamp) |
| **Old pasted pictures become text** 🆕 | A screenshot you pasted is sent again with every step and keeps the whole task on the few AIs that can see. Two messages later it becomes a short note with the text found in it, and the stronger coding AIs take over. | [Tamp](https://github.com/sliday/tamp) (stale images) |
| **Sends repeated output once** | If a command prints exactly the same thing again, the AI gets a short note instead of a second copy. | [OmniRoute](https://github.com/diegosouzapw/OmniRoute) (deduplication) |
| **Trims old history** | Old command output becomes a one-line note; recent steps stay whole. Measured: −35% on a 79-step website task, −60% on a 27-PDF task. | TokenQuest |
| **Text instead of pictures** | Screenshots and PDFs that are mostly text are sent as text (OCR), about 7,500 → 280 tokens for a screenshot. | TokenQuest |
| **Smaller fixed load** | Only the tools free AIs use well, cheaper safety checks, a project map instead of exploring: about 45% less sent on every step. | TokenQuest |

**🧪 Coding power-ups**

| Boost | What it does for you | Idea from |
|---|---|---|
| **`/tdd <task>`** | Test-first coding: the AI writes the tests for the whole task, checks they fail, writes the code, and runs all tests in one go until they pass. | [ECC](https://github.com/affaan-m/ECC) |
| **Syntax check after every edit** | Right after the AI edits a Python, JavaScript, shell, JSON, YAML, TOML or XML file, it's checked. A broken file is reported to the AI at once, not three steps later. | [ECC](https://github.com/affaan-m/ECC) (post-edit hooks) |
| **Fix hints** | When a build or test fails, the AI gets a one-line hint for that kind of error (missing command, permission, pytest, Node, Python, TypeScript, Rust, Java, Go). | [ECC](https://github.com/affaan-m/ECC) |
| **Save points** | `/savepoint` writes your progress down, so Pro, Free or Offline can carry on later. | TokenQuest |
| **Project map with the most-used code** 🆕 | The automatic project map now lists the functions and classes the rest of the project uses most, with line numbers, so the AI opens the right file at the right line instead of exploring. | [aider](https://github.com/Aider-AI/aider) (repo map) |

**🎒 Everyday tools**

| Boost | What it does for you |
|---|---|
| **Documents in one request** | `claude-write` makes a PDF, Word file or slides with one short request (a 3-page essay in about 1,500 tokens). |
| **Reads any file cheaply** | `claude-peek` turns PDF, Word, Excel, PowerPoint, HTML and images into text first. |
| **Internet search** | `claude-search` finds and reads web pages for research with sources. |
| **Offline mode** | AI on your own computer, no internet, nothing leaves it. |
| **Privacy** | Your e-mail address is removed from every request before it leaves your computer. |
| **Secrets stay home** 🆕 | API keys, tokens, passwords and private keys in command output (`env`, `cat .env`, a `grep` that finds a key) are hidden before a request goes to a free AI. Your files are not changed. Idea from [token-saver](https://github.com/ppgranger/token-saver). |
| **Safety net** 🆕 | The few read-only commands that run without asking (`git diff`, `tree`, `date`, `jq`) now ask first when an option would write or read any file, like `git diff --output=~/.bashrc`. |
| **Energy meter** | See how much free AI is left per provider and when it refills; **NO KEY** when one isn't set up. |

Thanks to the open-source projects [OmniRoute](https://github.com/diegosouzapw/OmniRoute), [ECC](https://github.com/affaan-m/ECC), [rtk](https://github.com/rtk-ai/rtk), [token-saver](https://github.com/ppgranger/token-saver), [Tamp](https://github.com/sliday/tamp), [aider](https://github.com/Aider-AI/aider) and [claude-code-router](https://github.com/musistudio/claude-code-router) for the ideas marked above. The code here is written for TokenQuest; nothing of theirs is bundled.

## 1. How much free AI do I get?

With **all eight providers**, roughly:

| | Per day | Per month |
|---|---|---|
| Munito (3 coding models × 2M) | ~6M tokens | ~180M |
| Google Gemini, Z.ai, OpenRouter, Cloudflare, Groq together | ~4M tokens | ~120M |
| Kilo Gateway (2 busy hours a day × ~4.5M) | ~9M tokens | ~270M |
| Amazon Nova (Nova 2 Lite: 500 requests × ~26K) | ~13M tokens | ~390M |
| **Total** | **~32M tokens** | **~960M tokens: almost 1 billion** |

**Almost 1 billion tokens a month (~960M), totally free:** no card, no paid plan, no trial that runs out. About 20M a day comes from published limits (Munito's tokens, Nova's requests); the rest depends on Gemini and Z.ai, which don't publish exact limits, and on how much you use Kilo. One normal coding task uses about 100K–500K tokens, so that's roughly **60–320 tasks a day**. Providers change their free limits often.

**Supply is only half of it.** Without a token manager, a coding agent burns through any amount: it re-sends its instructions, tool list and old file contents on every step. Claude Free's translator manages every request centrally (see *How it saves tokens* below): it trims what's re-sent, keeps conversations on one AI so its cache is re-used, sends text instead of pictures, and moves small jobs to cheaper models. Measured on the same real task, version 2.6 sent **42% fewer tokens than version 1** (1,861,777 → 1,086,376), so each of those almost 1 billion tokens goes about **1.7× further**.

<details>
<summary><b>Where these numbers come from</b> (requests to tokens, refill times)</summary>

**Kilo in tokens:** Kilo counts requests (200 an hour), not tokens. In our usage log, one Claude Free step averaged **26,155 tokens**, or **18,801** when small background jobs are counted too (776 requests). So 200 requests ≈ **4–5M tokens an hour**. It's a backup, used only when the others are busy or used up, so most days it adds much less. The 200 are per internet address: everyone on your Wi-Fi shares them.

**Nova in tokens:** Amazon also counts requests: 500 a day on Nova 2 Lite (20 a minute), plus 250 a day on Nova Pro, which is kept for pictures and not counted in the table. At the same ~26,000 tokens per step, 500 requests ≈ **13M tokens a day**. In a real test task (write and run a Python script), Nova 2 Lite used 3 steps and 27,732 tokens, so short tasks use much less per step.

**Refill times:** Munito, OpenRouter and Cloudflare at midnight UTC · Gemini at midnight US Pacific · Groq every 24 hours · Kilo Gateway every hour · Amazon Nova daily (Amazon doesn't say at what time).
</details>

---

## 2. Get your free keys (do this before you install, ~15 minutes)

The installer asks you to paste your keys, so **make the accounts and copy the keys first**. You need **at least one**; every extra key adds more free AI per day. **None needs a credit card.** Best start: ⭐ **Munito** and ⭐ **Google Gemini**.

**Before you start**
- Open a **private note on your own computer** (for example a text file in your home folder) and paste each key into it as you get it, with the provider's name next to it.
- **Copy a key the moment it appears.** Some sites show it only once; if you miss it, just make a new one.
- Never post keys online, in a chat or on GitHub. If one leaks, delete it on the provider's site and make a new one.

| Order asked | Provider | Where to get the key | Free | Used for |
|---|---|---|---|---|
| 1 | 🧠 ⭐ **Munito AI** | https://munito.ai | ~6M tokens a day | Main brain: writes your code |
| 2 | 👁 ⭐ **Google Gemini** | https://aistudio.google.com/apikey | ~1,000 requests a day | Reads images, first backup |
| 3 | ⚡ **Z.ai (GLM)** | https://z.ai/manage-apikey/apikey-list | not published | Fast backup |
| 4 | 🐉 **OpenRouter** (NVIDIA) | https://openrouter.ai/settings/keys | ~50 requests a day | Big-model backup |
| 5 | ☁ **Cloudflare Workers AI** | https://dash.cloudflare.com | ~20–25 big requests a day | Emergency backup (a token **and** an account ID) |
| 6 | 🏃 **Groq** | https://console.groq.com/keys | 1,000 small requests a day | Small background jobs |
| 7 | 🪁 **Kilo Gateway** *(optional)* | https://app.kilo.ai | 200 requests an hour (~4–5M tokens) | Backup: NVIDIA Nemotron 550B, Meta Muse Ember. Works without a key |
| 8 | 📦 **Amazon Nova** | https://nova.amazon.com/dev | 500 requests a day on Nova 2 Lite (~13M tokens) + 250 on Nova Pro | Backup coder, reads images |

### Step by step for each provider

Click a provider to open its steps. Button names can change a little over time; look for "API keys".

<details>
<summary><b>1. 🧠 Munito AI</b> (main brain)</summary>

1. Go to https://munito.ai and **sign up** with your email.
2. Open the **API keys** page from your account menu.
3. **Create a new key**, give it a name like `claude free`, and copy it into your note.
</details>

<details>
<summary><b>2. 👁 Google Gemini</b></summary>

1. Go to https://aistudio.google.com/apikey and **sign in with your Google account**. Accept the terms the first time.
2. Click **Create API key** (if it asks for a project, let it create one).
3. Copy the key (it starts with `AIza`) into your note.
</details>

<details>
<summary><b>3. ⚡ Z.ai (GLM)</b></summary>

1. Go to https://z.ai and **sign up**.
2. Open https://z.ai/manage-apikey/apikey-list.
3. **Create a new API key** and copy it into your note.
</details>

<details>
<summary><b>4. 🐉 OpenRouter</b> (NVIDIA Nemotron)</summary>

1. Go to https://openrouter.ai and **sign in** (Google, GitHub or email).
2. Open https://openrouter.ai/settings/keys and click **Create API Key**.
3. **Set the credit limit to `0`**. This keeps it free: it can never spend money.
4. Copy the key (it starts with `sk-or-`) into your note.
</details>

<details>
<summary><b>5. ☁ Cloudflare Workers AI</b> (needs 2 things: a token and your account ID)</summary>

1. Go to https://dash.cloudflare.com and **sign up** (the Free plan; no card needed).
2. In the left menu open **AI → Workers AI**, then choose **Use REST API**.
3. Click **Create a Workers AI API Token**, then **Create API Token**, and copy the token into your note.
4. On the same page, copy your **Account ID** (32 letters and numbers) into your note too. The installer asks for it right after the token.
</details>

<details>
<summary><b>6. 🏃 Groq</b></summary>

1. Go to https://console.groq.com and **sign in**.
2. Open https://console.groq.com/keys and click **Create API Key**.
3. Copy the key (it starts with `gsk_`) into your note. It is shown only once.
</details>

<details>
<summary><b>7. 🪁 Kilo Gateway</b> (optional: works even without a key)</summary>

1. Go to https://app.kilo.ai and **sign in**.
2. Open **Your Profile** on your personal account (not an organization) and scroll to the bottom.
3. Copy your **API key** into your note. Don't add credit: Claude Free uses only Kilo's free models.
</details>

<details>
<summary><b>8. 📦 Amazon Nova</b></summary>

1. Go to https://nova.amazon.com/dev and **sign in with your Amazon account** (or create one; no card needed).
2. Open the **API keys** page and click **Generate Key**. Name it `claude free`. Its quota tier should say **Free**.
3. Copy the key (it looks like `1234abcd-…-…-…-…`) into your note.
</details>

Got your keys? Now [check your computer](#3-will-it-work-on-my-computer) and [install](#4-install-about-10-minutes). Forgot one or want to add more later? Open **TokenQuest → 🔑 API KEYS**: it lists every provider, shows which keys you have, has these same steps for each one, and a box to paste the key (or run `claude-free-keys`).

---

## 3. Will it work on my computer?

| | Free mode (online) | Offline mode | Offline "big" model |
|---|---|---|---|
| **System** | Ubuntu 24.04+ or Debian 13+ (64-bit), macOS 13+, or Windows 10/11 with WSL | same | same |
| **Processor** | 64-bit Intel or AMD | 4+ cores | 4+ cores |
| **Memory (RAM)** | **4 GB** | **8 GB** (needs ~4 GB free) | **24 GB** (needs ~15 GB free) |
| **Free disk space** | **3 GB** | +3 GB | +13 GB |
| **Internet** | Needed | Only for installing | Only for installing |
| **Graphics card** | Not needed | Not needed (a GPU makes it faster) | Not needed |
| **Accounts** | At least one free key (see above). **No Claude account or Pro plan** | none | none |

The launcher and game terminal work on the normal Ubuntu (GNOME) desktop, on macOS and on Windows (WSL). On other Linux desktops, use the commands in a terminal.

### No Claude Pro, or no Claude account at all? No problem

- **Claude Code itself is free to install.** The installer downloads it for you with Anthropic's official installer.
- **Claude Free and Offline don't use Anthropic at all.** They talk to the free AIs through the translator on your own computer, so you need **no Claude account, no Pro plan and no login**. Only the plain `claude` command (Pro mode) needs a paid Claude plan.
- **The installer skips Claude Code's login screen** for Free and Offline. A brand-new Claude Code would otherwise open on *"Select login method: Claude account with subscription / Anthropic Console / 3rd-party platform"*, which stops people without a plan. Your own `claude` (Pro) settings are not touched.
- **First start in a folder** asks *"Is this a project you created or one you trust?"*: choose **Yes, I trust this folder** (arrow down, then <kbd>Enter</kbd>).
- **"Not logged in · run /login"** at the bottom of the screen is normal. Ignore it; don't run `/login`.
- Still see *"Select login method"*? You have an older install: run the install line again, then start `claude-free` again.

Measured on a fresh setup with no Claude account: Claude Free went straight to the trust question, then answered a prompt through Munito, with no login screen.

### Mac users

Runs **directly on macOS**, no extra system needed.

| | Requirement | How to check |
|---|---|---|
| **macOS** | **macOS 13 Ventura or newer** | Apple menu  → About This Mac |
| **Chip** | **Apple Silicon (M1 or newer)** recommended. Intel Macs work for free mode; offline mode is slow on them | Same window: "Chip" or "Processor" |
| **Memory (RAM)** | **8 GB** for free mode, **16 GB** for offline mode | Same window: "Memory" |
| **Disk** | About **6 GB** free (the installer adds Homebrew, Python and the launcher's window toolkit) | Apple menu → System Settings → General → Storage |
| **Account** | An **administrator** account (to install Homebrew) | System Settings → Users & Groups |

**Install:** press <kbd>Cmd</kbd>+<kbd>Space</kbd>, type **Terminal**, press Enter, and follow [4. Install](#4-install-about-10-minutes) below. Paste with <kbd>Cmd</kbd>+<kbd>V</kbd>. The first time it can take 15–20 minutes:
- A window may ask to install Apple's **Command Line Tools**: click **Install** and wait. The installer continues by itself.
- If you don't have **Homebrew** (the usual Mac package manager), it installs it. Type your Mac password and press <kbd>Return</kbd> when asked.

**Using it on a Mac:** press <kbd>Cmd</kbd>+<kbd>Space</kbd>, type **TokenQuest**, press Enter. The first time it opens a Terminal window, macOS asks *"TokenQuest wants to control Terminal"*: click **OK**.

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

**Install on Windows (one line, in CMD or PowerShell):**

Press <kbd>Win</kbd>+<kbd>R</kbd>, type `cmd`, press Enter, then paste this line and press Enter:

```bat
powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.ps1 | iex"
```

> ⚠️ **Don't use the Linux line (`curl … | bash`) in CMD.** In CMD, `bash` means WSL, which fails with *"Windows Subsystem for Linux has no installed distributions"* until Ubuntu is installed. The Windows line above does that for you.

It does everything by itself:
1. **Installs WSL and Ubuntu** if they're missing. Windows may ask for permission. If it says to restart, **restart and paste the same line again**: it continues where it stopped.
2. **Asks you to choose an Ubuntu user name and password** (only for Ubuntu; nothing shows while you type the password), and switches on what WSL needs.
3. **Runs the normal installer inside Ubuntu**: it asks for that Ubuntu password and your free keys (Enter skips any; you can add them later in the launcher).
4. **Adds the commands to Windows:** `claude-free`, `claude-local`, `claude-launcher`, `claude-search`, `claude-free-keys` and more work in **any CMD or PowerShell window, in any folder**. (`claude-pro` starts Claude Pro inside Ubuntu.)
5. **Puts a "TokenQuest" shortcut on your Desktop** and in the Start menu. Double-click it to open the game launcher.

**Using it on Windows:** double-click **TokenQuest** on the Desktop, or open a **new** CMD or PowerShell window, go to your project folder and type `claude-free`. Projects inside Ubuntu (in File Explorer under **Linux → Ubuntu → home**) are much faster than folders on `C:`. Run the same install line again any time to update. To remove the Windows commands and shortcut: in CMD run `set FCC_REMOVE=1` and then the install line.

**If the shortcut shows a "Windows Subsystem for Linux" help box** (installs before this fix): run the install line again, or paste this one line into PowerShell:
```powershell
$sh=New-Object -ComObject WScript.Shell; foreach($l in "$([Environment]::GetFolderPath('Desktop'))\Claude Launcher.lnk","$([Environment]::GetFolderPath('Programs'))\Claude Launcher.lnk"){if(Test-Path $l){$s=$sh.CreateShortcut($l); if($s.TargetPath -like '*wslg.exe'){$s.Arguments=$s.Arguments -replace ' -e /bin/bash',' -- /bin/bash'; $s.Save(); "Fixed: $l"}}}
```

---

## 4. Install (about 10 minutes)

> 🪟 **On Windows, use the Windows line instead:** see [Windows users](#windows-users). This section is for Linux and Mac.

**Step 1.** Open the **Terminal**: press <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>T</kbd>.

**Step 2.** Copy this line, paste it with <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>, and press <kbd>Enter</kbd>:

```bash
curl -fsSL https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.sh | bash
```

**Step 3.** Answer the questions:
- **Password:** your computer password. Nothing shows while you type; that's normal.
- **Keys:** have your note with the keys from [2. Get your free keys](#2-get-your-free-keys-do-this-before-you-install-15-minutes) open. The installer asks for them **one at a time, in this order**:

  | # | It asks for | You paste |
  |---|---|---|
  | 1 | Munito AI | your Munito key |
  | 2 | Google Gemini | your Gemini key (`AIza…`) |
  | 3 | Z.ai GLM | your Z.ai key |
  | 4 | OpenRouter | your OpenRouter key (`sk-or-…`) |
  | 5 | Cloudflare Workers AI | your Cloudflare token, then **your account ID** on the next question |
  | 6 | Groq | your Groq key (`gsk_…`) |
  | 7 | Kilo Gateway | your Kilo key, or just Enter |
  | 8 | Amazon Nova | your Nova key |

  **Read the provider name on each question** before pasting. Paste the key, press <kbd>Enter</kbd>; nothing shows while you paste, that's normal, and it says `saved`. For a provider you don't have, just press <kbd>Enter</kbd> to skip. (An Amazon Nova key pasted at the wrong question is saved as Nova anyway.)
- **Document tools?** Answer **Y** to read PDFs, Word, Excel and scanned pages and to make documents (about 250 MB).
- **Offline mode?** Answer **Y** if you have 8 GB RAM or more.
- **Skip anything you like.** The install finishes either way and ends with a list of what's installed. Add a skipped part later from **TokenQuest → 🧩 SETUP** (it asks before downloading), or with `claude-free-setup`. Missing keys can be added in **🔑 API KEYS**.

**Step 4.** When it says **Done!**, close the Terminal. ✅

Already on version 1? Run the same line again. Your keys are kept; then run `claude-free-keys` to add the new providers.

---

## 5. How to use it

### The launcher

Press the <kbd>Super</kbd> (Windows-logo) key, type **TokenQuest**, and open it. Look for the robot icon.

| Key | What it does |
|---|---|
| <kbd>←</kbd> <kbd>→</kbd> <kbd>↑</kbd> <kbd>↓</kbd> + <kbd>Enter</kbd> | Choose a mode, then **choose the project folder** (your last one is pre-selected), and start |
| <kbd>1</kbd>–<kbd>9</kbd>, <kbd>0</kbd> | Jump straight to a mode |
| <kbd>H</kbd> | 📖 **How to use**: step-by-step guides with examples to copy |
| <kbd>A</kbd> | ℹ **About**: version and who made it |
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
| 🔑 **API Keys** | Add or change your free keys, with the steps for each provider |
| 🧩 **Setup** | Install parts you skipped (Offline, document tools…) |

![The TokenQuest launcher](docs/screenshots/launcher-menu.png)

### How to use: guides inside the app

Click **📖 HOW TO USE** (or press <kbd>H</kbd>) and pick what you want to do. Each guide shows what the AI can do, the steps, examples with a **COPY** button, tips, and a button that starts the right mode.

![HOW TO USE: pick a task](docs/screenshots/guide.png)

![A guide: Build a website](docs/screenshots/guide-website.png)

### Energy Left: how much is left, and when it refills

One card per AI: what it's used for, an energy bar, **READY / BUSY / USED UP / NO KEY**, what's left, and a refill countdown. A provider you haven't added a key for shows an empty bar marked **NO KEY**: add its key in **🔑 API KEYS**.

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

**After every task** Claude Free shows one line with what the task cost, for example:

> 🧾 Task: 15,000 tokens sent (7,768 new · 48% from cache) · 1,724 written · 3 steps · 41 s

### Or in a terminal

Inside your project folder:

| Command | What it uses | Cost |
|---|---|---|
| `claude-free` | Free cloud AI, picks the model, switches when one runs out | Free |
| `claude` | Your Claude Pro plan | Your subscription |
| `claude-local` | Offline model on your computer | Free |
| `claude-free-usage` | Free usage left today (`--details` for more) | — |
| `claude-free-keys` | Add or change your free keys (or the launcher's 🔑 API KEYS screen) | — |
| `claude-search "question"` | Search the internet: a short answer with numbered sources (`--deep` for harder questions, `--links` for just the list). Claude Free uses it by itself | Few tokens |
| `claude-free-setup` | See what's installed; add a part you skipped (`claude-free-setup install offline`) | — |
| `claude-continue` | Continue your last work in Claude Free (`--local` Offline, `--pro` Pro) | — |
| `claude-write "3-page essay on …" essay.pdf` | Write a whole document with **one** cheap request (PDF, Word, slides, Excel); fits page counts | — |
| `claude-make source.md out.pdf` | Turn one Markdown/HTML/CSV file into a finished PDF, Word, PowerPoint, Excel, OpenDocument, web page or image | — |
| `claude-peek file` | Show any document, image or code file as cheap text (what the free AI uses) | — |
| `claude-free-map` | Write a compact project map so any Claude finds files in fewer steps (`--budget small\|medium\|large`, `--tokens N`) | — |
| `claude-free-mcp` | MCP server: today's quota, configured models and routing advice for any MCP client | — |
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

---

## 6. How it saves tokens

Every step Claude takes re-sends its instructions and tool list before your actual work. Version 2.4 measured and cut that fixed load:

| Per step | Before | Now |
|---|---|---|
| Tool descriptions | ~8,000 tokens (12 tools) | ~4,300 tokens (7 tools) |
| Total fixed load | ~12,600 tokens | **~6,900 tokens (about 45% less)** |
| Re-used from the provider's cache (Munito, from the 2nd step) | 0% | **up to ~97%** |

- **Only the tools free models use well:** Bash, Read, Edit, Write, Glob, Grep and Agent. Tools that never work on free models, like web search, are left out. Need all of them? `CLAUDE_FREE_TOOLS=all claude-free`.
- **Caching:** a conversation stays on the same AI unless it runs out, so the provider can re-use the repeated start of each request. The HUD shows **♻ % cached** for each reply.
- **Explorer sub-agent:** for "where is X / how does Y work", Claude can send an *explorer* that reads files in its own separate context and returns only a short summary. All that reading never enters your main conversation.
- **Each job goes to the AI that suits it** (see *How it works* below): the step after a failed test goes to the strongest coder, the explorer and safety checks go to providers that count requests instead of tokens (one big read costs one request, not 30,000 tokens of Munito's quota), and other sub-agents use a mid-tier model, so the main model's daily quota lasts longer.
- **Auto mode's safety check is cheaper.** In auto permission mode, Claude Code asks the AI "is this command safe?" before running it, and each check sends ~30,000 tokens. Read-only commands such as `pdfinfo`, `file`, `wc`, `git log`, `git diff`, `fc-list` and common `--version` checks are pre-allowed, so they skip the check, also when chained with `&&`, `;` or `|`. The free AI is told to prefer such simple commands over loops and `python -c` when it only looks around. Any other check goes to a mid-tier model, not your main one, and the HUD doesn't count it as a move. Your own allow rules in `~/.claude-free/settings.json` are kept. **Offline** uses "ask me" mode instead, and **from 15 January 2027** Claude Free does too, because Claude Code then checks auto mode actions only on Anthropic's servers.
- **Files are read in their cheapest form.** `claude-peek` turns any file into text before the AI reads it: PDF, Word, Excel, PowerPoint, OpenDocument, HTML, CSV and EPUB become plain text, images give their text (OCR), and big code files give an outline with line numbers, so only the needed lines are read. The free AI is told to use it first. That keeps the conversation on the main model with its cache, instead of switching to a vision model for page pictures. A 3-page PDF is about 2,300 tokens as text, and an 800-line code file's outline is about 4% of the file.
- **Text instead of pictures, automatically.** Even when the AI reads an image or PDF file directly, the translator checks it first. If it's mostly text (OCR for images, the text layer for PDFs), it sends the text instead of the pictures, so the task stays on the same AI with its cache. Measured on a screenshot: 7,488 → 277 new tokens. If the AI needs to *see* it (layout, photo, chart, design), it reads the file again and gets the real picture. If the AI already ran `claude-peek` on that file, its first read gets the picture straight away. Images you paste into the chat are never changed. Turn it off with `CLAUDE_FREE_OCR_FIRST=0` in the translator's environment.
- **Looking at system folders is free.** Commands that only look at program folders (for example "where is Java?") don't trigger a safety check. Only folders you can't change without your password are added; your home folder and private files are still checked.
- **It learns which AI works best on your computer.** After each step, the translator notes whether the command or test that AI ran worked, whether the AI errored or timed out, and how fast it was. Next time, the AI that has worked better for that kind of job is tried first. Fewer failed steps means fewer retries and fewer tokens. It's saved in `~/.claude-free/learned.json` (only AI names and numbers), recent use counts most, and old results fade after a week or two. `claude-free-usage --learned` shows what it has learned; delete the file to start over.
- **Busy or failing AIs are skipped at once.** When a provider says it's busy or has a server error, the translator moves to the next AI straight away and skips the failing one: 1 minute after the first failure, then 2, 4, 8, up to 15 minutes while it keeps failing. Its first success resets this. Your conversation stays on one AI, so its cache stays warm and you don't wait 10–25 seconds at the start of each task.
- **Documents with one request: `claude-write`.** `claude-write "3-page essay on AI's contribution to humanity" essay.pdf` sends one short request (no agent loop, no tool list, hidden "thinking" switched off), then builds the file. Measured: **a 3-page essay in ~1,500 tokens and 14 s**, versus ~42,000 through Claude Free. Page counts are fitted exactly by adjusting the text size slightly (`claude-make --pages 3`), at no token cost. Claude Free uses it by itself for standalone documents (~15,000 tokens).
- **Documents in a few steps.** Asked for a PDF, Word file, slides or a spreadsheet, the free AI writes the content once as simple Markdown and runs `claude-make`, which builds the finished file (clean styling, page or slide count reported). No checking fonts or installed tools first, no safety checks. Measured (Claude Free, auto mode): a **3-page PDF** in 6 steps, 28 s, ~48K tokens sent (81% cached), 0 safety checks; a **6-slide PowerPoint** with speaker notes in 4 steps, 14 s. Before, a similar PDF request used ~242K tokens and never produced the file.
- **Code without waste.** The free AI is told to change files with Edit instead of rewriting them, and to write big files in parts, so a failed reply loses little. Measured: a tested Python to-do app in 4 steps, 30 s (only running the code is safety-checked).
- **Project map, automatically.** When Claude Free starts in a project (a git folder or one with code files), it makes a compact map (stack, the most-used functions and classes with their line numbers, folders, files with sizes) in `~/.claude-free/maps/`, outside your project, and tells the AI where it is: one short note instead of many exploring steps. It refreshes once a day and takes well under a second. `claude-free-map` still writes a map into the project itself if you want one for Pro and Offline too; from 3.4, `--budget small|medium|large` (or `--tokens N`, `--seconds N`) sets how much it writes.
- **Scanned PDFs are read by OCR inside `claude-peek`** (first 10 pages), so the AI no longer opens 5–7 MB page pictures or runs OCR tools itself (that caused failed requests and safety checks).
- **`claude-peek` output comes in parts of ~12K characters** (under Claude Free's 15K command-output limit), so nothing is cut off, saved to a file and read twice. The last line says how to get the next part.
- **JSON is read with `jq`** (pre-allowed) instead of `python3 -c`, which needed a ~35K-token safety check each time.
- **PDF pictures go straight to a model that can see them.** A PDF opened as pictures used to go to a text-only model first, fail and fall back.
- **Measured after these changes** (same questions as a real session, on a copy of the project): "check this project" **111,946 → 29,645** tokens sent (8 → 3 steps); "do you understand its home page?" **313,207 → 64,129** (7 → 4 steps, 4 → 0 safety checks). Made-up scanned PDFs with a planted mismatch: found in 11 s, 4 steps, 34K tokens, 0 checks, 0 failed requests.
- **After a big task the 🧾 line suggests /clear** when the conversation passes ~40K tokens per step, so a new, unrelated question doesn't drag the whole old conversation along.
- **Privacy:** your account e-mail, which Claude Code adds to its background context, is removed before any request leaves your computer.
- Claude keeps up to **120K tokens** of conversation, then summarises the oldest part.
- File reads are capped at **12K tokens** and command output at **15K characters**.
- **Old command output is replaced by a one-line note.** The last 6 outputs stay whole; older ones become "[old output removed … it began: …]" (the AI runs or reads it again if it still needs it), and so do big old file writes. The cut point moves only every 8 outputs, so the provider's cache keeps working. Replayed on a real 79-step website task: **−35%** tokens sent; on the 27-PDF task **−60%**. This matters because free providers count every token sent, also cached ones, against the daily limit.
- Images go only to models that can see them, so a text-only model is never sent an image. That includes the backups: a picture request only falls back to models that can see.
- **Search results, file lists, error traces and JSON are sent shorter** (3.3). Search hits name each file once, long file lists become one line per folder, stack frames inside installed libraries are folded (your own code's frames and all error messages stay), pretty JSON becomes one value per line. Any error line a filter would have dropped is put back at the end. Measured: a 400-file `find` −76%, a project-wide `grep -rn` −30%, a Python error through three libraries −66%. Like the other filters, the result depends only on the output itself, so the cache keeps working.
- **An old pasted picture becomes text** (3.3). A screenshot pasted into the chat used to be sent again with every step (~1,600 tokens each) and kept the whole task on the few AIs that can see, which are weaker coders. After you have typed two more messages it becomes a short note with the text found in it, so the stronger coding AIs take over. Turn it off with `CLAUDE_FREE_KEEP_IMAGES=1` in the translator's environment.
- **Secrets are hidden** (3.3). Keys, tokens, passwords and private keys in command output are replaced by "[secret hidden by TokenQuest]" before a request leaves your computer (free tiers may keep what you send them). Files you or the AI read with the Read tool are never changed, so editing them works as before.
- **Size is counted correctly** (3.3). A pasted screenshot counts as ~1,600 tokens, not by the length of its encoded data, and text in other languages (Bengali, Hindi, Chinese…) by its real letters, so a request is no longer mistaken for a very long one and sent to a slower AI.

---

## 🤖 Need help? Ask any AI

Copy this message into **ChatGPT, Claude, Gemini or any AI chat**:

> Help me install and set up this free Claude Code setup on my Linux computer, step by step.
> Follow the guide at https://github.com/iamnippon/tokenquest/blob/main/AGENTS.md
> Give me one command at a time and tell me what to look for in the output.

AI coding tools such as Claude Code, Codex, Cursor and Gemini CLI read [`AGENTS.md`](AGENTS.md) automatically when you open this folder.

---

## Common problems

| Problem | Fix |
|---|---|
| `claude-free: command not found` | Close the Terminal and open a new one |
| Claude Free asks *"Select login method"* | You don't need a Claude account. Run the install line again (it skips this screen), then start `claude-free` again |
| HUD says *busy · switching player* for a long time | Open **Scan Models**. If all are red, today's free use is finished: use Pro or Offline |
| "Can't connect" | Run `claude-free-service restart` |
| `401` or "invalid key" | Make a new key, then run `claude-free-keys` |
| Launcher looks like the old grey menu | Install the GTK parts: `sudo apt install python3-gi gir1.2-gtk-4.0` |
| Offline: "issue with the selected model" | Run `ollama pull qwen3.5:2b` |
| Claude says it can't use a tool it needs | Free mode loads fewer tools to save tokens. Start it with `CLAUDE_FREE_TOOLS=all claude-free` |
| Offline is slow | Normal on a laptop: the first reply takes 1–2 minutes. Close Chrome and keep it plugged in |
| **Mac:** TokenQuest shows "could not open its window" | Run the install line again in Terminal. Meanwhile use `claude-free` in Terminal |
| **Mac:** the launcher doesn't open Terminal | System Settings → Privacy & Security → Automation → allow TokenQuest to control **Terminal** |
| **Mac:** "Can't connect" | Run `claude-free-service restart` |
| **Windows:** `wsl --install` fails or says virtualization is off | Switch on virtualization in the BIOS (often called *Intel VT-x*, *SVM* or *AMD-V*), restart, try again |
| **Windows:** launcher window doesn't open | Update WSL: run `wsl --update` in PowerShell, then `wsl --shutdown`, and open Ubuntu again |

More problems and fixes: [AGENTS.md](AGENTS.md#troubleshooting).

---

## Update or remove

- **Update:** run the install line again. Your keys and settings are kept.
- **Remove:** `~/tokenquest/uninstall.sh` (installs from before v3.0: `~/free-claude-code-setup/uninstall.sh`). This keeps your keys, Claude Code and your Pro login.

<details>
<summary><b>How it works (for advanced users)</b></summary>

Claude Code can talk to any Anthropic-compatible server. `claude-free` points it at a small local translator (LiteLLM on `127.0.0.1:4000`). For every request, the translator:

1. Works out the **job** of this one step, even in the middle of a task:

| Job | When | Best suited (first choices today) |
|---|---|---|
| Main | a normal coding step | good coder with plenty of quota: Munito DeepSeek → Munito GLM → Munito DeepSeek-V4 → Gemini → Nova 2 Lite |
| **Fix** | the step right after a failed command or test | the **strongest coder** left: Munito DeepSeek → NVIDIA Nemotron 550B → Kilo Nemotron |
| Images | the request has a picture | best at seeing: Gemini → Munito Qwen → Nova Pro → Kilo Muse |
| Long | a very long conversation | only models that can hold it, best coder first |
| Write | a document with no tools (`claude-write`) | best writer: Gemini → Munito DeepSeek |
| Explore | the explorer sub-agent reading files | fast, big memory, quota counted per request: Gemini → Nova 2 Lite |
| Check | auto mode's "is this command safe?" | fast, quota counted per request: Gemini → Nova 2 Lite |
| Fast | titles and summaries | fast, quota counted in tokens: Munito GLM → Gemini |

2. Scores every AI for that job from its **strengths** (coding, seeing, speed, writing, how much it can read, how much free quota it has, and whether that quota counts requests or tokens) and takes the best one that isn't used up or busy. The strengths are a table at the top of `~/.local/share/claude-free-proxy/usage_logger.py` (`STRENGTHS`, `JOBS`); edit it to change who does what.
3. Keeps the main thread on one AI otherwise, so the provider's cache keeps working; after a fix step it goes straight back.
4. If a model is busy or hits its limit, switches to the next one and remembers it until the provider's refill time. `usage.log` says which job each request was for (`"kind"`).

To force one model: `CLAUDE_FREE_MODEL=<name> claude-free`; list them with `claude-free-models`. Edit `~/.local/share/claude-free-proxy/config.yaml` to add or swap models.

Each command uses its own settings folder (`~/.claude-free`, `~/.claude-local`), so your Pro login in `~/.claude` is never touched. Keys are stored only in `~/.claude-free/<provider>-key` (readable by you only).

**Providers not used:** Mistral (its free plan no longer includes the API), Cerebras (needs a card), NVIDIA direct (not available in every country; NVIDIA models come through OpenRouter and Kilo instead). Checked in December 2026 and also left out: Ollama Cloud and LongCat (now paid per token), Hugging Face and SiliconFlow (no free credit, or only a one-time one), OpenCode Zen (its free models work only inside the OpenCode app), Cohere (1,000 calls a month, about 25 tasks), ModelScope (needs a verified Alibaba Cloud account), OVHcloud (a key needs a payment method), GitHub Models (reported retired).
</details>

---

## About

![About TokenQuest](docs/screenshots/about.png)

**TokenQuest** was created by **[iamnippon](https://github.com/iamnippon)**. It is open source under the MIT licence: free to use, change and share. Ideas were borrowed with thanks from the open-source projects [OmniRoute](https://github.com/diegosouzapw/OmniRoute) and [ECC](https://github.com/affaan-m/ECC).

TokenQuest is an independent project. It is not made by, or affiliated with, Anthropic. Claude and Claude Code are Anthropic's products.

---

## Version history

### Version 3.4: your map, your size, MCP
- **`claude-free-map` fits the job.** New `--budget small|medium|large` presets (about 2K, 6K and 12K characters), plus `--tokens N` and `--seconds N` for exact limits and `CLAUDE_FREE_MAP_TOKENS` in the translator's environment. The automatic session map keeps its old default, so existing maps and caches are unchanged.
- **New `claude-free-mcp`: TokenQuest over MCP.** A small stdio server, standard library only (no LiteLLM, starts in milliseconds), that answers `quota_status` (today's requests and tokens per provider, and which providers are used up), `models` (served names and the real model behind each), `route_preview` (which models have worked best for a kind of task) and `usage_recent` (the last attempts). Read-only, local files only: it sends nothing anywhere. Add it with `claude mcp add tokenquest -- ~/.local/bin/claude-free-mcp`.

### Version 3.3: smarter backups, more saving, safer
- **Backups chosen for each request.** When the chosen AI fails, the translator no longer walks fixed lists that tried AIs you have no key for, AIs that were busy or used up, text-only AIs for pictures and small AIs for long conversations. Each request now carries its own short list of backups (at most 4, at most 2 per provider) that can take it right now.
- **Every failed try is counted.** The translator only heard about the first failed AI of a request; the backups that failed after it were not marked busy, not learned from and missing from `claude-free-usage`. Now each one is.
- **Shorter search results, file lists, error traces and JSON**, `git clone/pull` and download progress filtered, and error lines a filter would drop are put back. Ideas from [rtk](https://github.com/rtk-ai/rtk), [token-saver](https://github.com/ppgranger/token-saver) and [Tamp](https://github.com/sliday/tamp).
- **Secrets stay home:** keys, tokens and passwords in command output are hidden before a request goes to a free AI.
- **An old pasted screenshot becomes text** two messages later, so the stronger coding AIs take over again.
- **The project map lists the most-used code with line numbers** (idea from [aider](https://github.com/Aider-AI/aider)'s repo map).
- **Your own rules:** an optional `~/.claude-free/policy.py` (example installed next to it as `policy.example.py`), idea from [claude-code-router](https://github.com/musistudio/claude-code-router).
- **Safety net:** `git diff --output=…`, `tree -o …`, `date -f …` and `jq` on files outside the project ask first.
- **Fixes:** a size such as "211130 tokens" in an error no longer marks Z.ai as used up for the day; two conversations in the same project no longer count as one task; a big screenshot or non-English text no longer makes a request look "very long"; the random OpenRouter model is no longer a backup for pictures.
- **Faster status line in long sessions:** it read the whole conversation file on every refresh (0.6–0.8 s at 100 MB); now it reads from the end (under 1 ms).
- **Works with TokenQuest: Codex Edition:** the Codex Edition's own translator uses this one; its settings are now built in, so updating TokenQuest no longer undoes them.
- **Automatic tests:** 48 tests, including the real translator against a fake AI provider (no keys, no internet), run on every change.

### Version 3.2: learns which AI works best
- **Learns which AI works best on your computer.** After each step it notes whether the command or test that AI ran worked, whether the AI errored or timed out, and how fast it was, and tries the better AI first next time. Saved in `~/.claude-free/learned.json` (names and numbers only), recent use counts most, old results fade. Steps blocked by a permission prompt don't count against the AI. `claude-free-usage --learned` shows it. Tested: two live coding tasks passed (8 and 10 tests, 49 s and 36 s) while it recorded the results.
- **README: a Power boosts section** listing everything TokenQuest adds, with credit to OmniRoute and ECC for the ideas they inspired.

### Version 3.1: Windows fixes
- **Windows: the Claude terminal no longer closes by itself.** Windows shuts Ubuntu down a few seconds after its last Windows program ends, and the terminal TokenQuest opens didn't count. TokenQuest closed itself right after opening it, so the terminal closed a few seconds later, even while you were typing. Now TokenQuest hides and keeps running until you close the terminal. Opening TokenQuest again meanwhile shows a fresh menu. Linux and Mac are unchanged.
- **Updates replace the old version cleanly.** The Windows update also removes old "Claude Launcher" entries that Windows put in the Start menu by itself, and tells you which version is now installed. If the normal update fails, it keeps any local edits as a backup (`git stash`) and gets the newest version, instead of leaving the old one in place.
- **Updates don't use more space each time.** Only the newest version is kept (about 15 MB in all), however often you update.
- New picture for links to the project (social preview).

### Version 3.0: TokenQuest
- **New name: TokenQuest** (the repo is now [iamnippon/tokenquest](https://github.com/iamnippon/tokenquest); the old address forwards there). The launcher, the Desktop/Start-menu shortcut and the Mac app are called TokenQuest; old shortcuts and the old Mac app are removed when you update. The commands (`claude-free`, `claude-local`…), your keys and settings stay as they are, and the new `tokenquest` command opens the launcher.
- **📖 HOW TO USE** (key <kbd>H</kbd>): 10 guides for beginners: first steps, build a website, create documents, check and understand files, fix an error, build an app, study and learn, research with sources, save tokens, and privacy. Each has what it can do, the steps, examples to copy with one click, tips, and a button that starts the right mode. The same guides are in [docs/GUIDE.md](docs/GUIDE.md).
- **ℹ ABOUT** (key <kbd>A</kbd>): what TokenQuest is, the version, who made it, and links to the project and to report a problem.
- **Honest energy meter:** a provider you haven't added a key for used to show a full bar, as if it had free usage. It now shows an empty bar marked **NO KEY** (in the launcher, on Energy Left and in `claude-free-usage`), and Energy Left has an **API KEYS** button.
- **Removed: abliteration.ai and `/sudo`.** It was the only paid option; TokenQuest is free-only again. Updating removes the `/sudo` command. A key you saved for it stays in `~/.claude-free/abliteration-key` until you delete it.
- New screenshots and a short tour at the top of this page.

### Version 2.9: smarter token saving, test-first coding, /sudo, and Windows shortcut fix

**Smarter token saving (ideas from OmniRoute)**
Four ideas borrowed from the open-source [OmniRoute](https://github.com/diegosouzapw/OmniRoute) gateway, written for this translator:
- **Noisy command output is filtered.** Long output from tests, installs and builds loses the lines nobody needs: passing tests, download progress, "Requirement already satisfied", colour codes, lines repeated hundreds of times. Errors, warnings, failures and the final summary are always kept, and a note says how many lines were hidden. A `pytest -v` run with 300 passing tests went from 10,039 to 1,690 characters.
- **The same output is sent once.** Reading an unchanged file again, or getting exactly the same output twice, sends a short "same as above" note instead. The earlier copy stays as it was, so the provider's cache keeps working.
- **One model per task.** Once a model has answered a step, the rest of the task stays on it while it works and is good enough for the job. Switching mid-task throws away the cache and makes the new model re-read everything. A failed step, a used-up quota, or a job that needs a clearly better coder still moves it on.
- **A provider that is down is skipped as a whole.** When 2 models of one provider give server errors within 2 minutes, all its models are skipped for 1–15 minutes, instead of being tried one by one. On OpenRouter, Cloudflare and Kilo, where the limit covers the whole account, one "too many requests" is enough.
- Measured: a real bug-fix task that installs packages and runs 301 tests sent 14% less conversation text. The gain grows with the number of test, build and install runs in a task. Tasks that only read documents don't change.

**Test-first coding add-ons (ideas from ECC)**
Three small add-ons for coding with Claude Free, based on ideas from [ECC](https://github.com/affaan-m/ECC) but written small, because the full pack would add about 5,000 tokens to every request:
- **`/tdd <task>`**: build or fix something test-first. The AI writes the tests for everything the task needs, checks that they fail, fixes the code (never the tests), then runs the whole suite once. In a test with two bugs and a new function, it used 10 requests instead of 12 and 16% less input than a plain request, wrote 16 tests, and passed all 8 hidden checks.
- **Quick check after every edit**: when the AI edits a Python, JavaScript, shell, JSON, YAML, TOML, XML, PHP, Ruby or Go file, that language's own fast checker looks at the file at once. A syntax error goes straight back to the AI; a good file costs nothing.
- **Build-error hints**: the first time a command fails with a known kind of error (Python traceback, pytest, Node/npm, TypeScript, Rust, Java/Kotlin build, Go, missing command, permission), the AI gets one short hint on how to read that error, e.g. "read the LAST traceback line first". Each hint is sent once per task.

**abliteration.ai with /sudo (paid, opt-in)**
- **New optional provider: abliteration.ai**, a less filtered model (it doesn't refuse as often). **It is PAID**: about $1 per million tokens in and $3 out ([pricing](https://abliteration.ai/pricing)). A free account needs no card and may come with a little trial credit, but a whole Claude Code task uses many requests, so expect to buy credit. Everything else in this project stays free.
- **Used only when you ask for it:** type `/sudo <task>` in Claude Free and that task goes to abliteration.ai. Claude Free never picks it by itself and never uses it as a backup. To use it for a whole session: `CLAUDE_FREE_MODEL=abliteration claude-free`.
- **Spends as little as possible:** old command output is shortened before it's re-sent (the same token diet as the free models), and Claude Code's cache markers are kept, so repeated input costs $0.10 instead of $1 per million tokens.
- **`/sudo` without a loaded key** now says so in plain words, and nothing is sent or charged: either "no key saved yet" (with where to add one), or "saved after the translator started: run `claude-free-service restart`".
- **Add the key** in the launcher's **🔑 API KEYS → abliteration.ai (PAID)** screen (it has the steps; SAVE & TEST sends one tiny paid request), or with `claude-free-keys`. Without a key, `/sudo` just says the key is missing: nothing is sent with any other key.
- Tested without a key: normal Claude Free requests still go to the free models, `/sudo` goes to abliteration.ai, and the translator never chose it for any job.

**Fixes**
- **Fixed:** the "Claude Launcher" shortcut on Windows showed a "Windows Subsystem for Linux" help box instead of opening the launcher. `wslg.exe` doesn't accept the `-e` option the shortcut used; it now uses `--`, which works for both `wslg.exe` and `wsl.exe` (tested on a real Windows 11 PC: the shortcut opens the launcher, and all 16 Windows commands work, also from a folder with a space in its name). To fix an existing install, run the Windows install line again, or run the one-line fix in the Windows section above.
- `claude-write` now understands page counts in words ("a one-page essay", "two page summary", "a single page"), so it fixes the length itself. It also says "1 page", not "1 pages".

### Version 2.8: internet search, a bigger terminal, and a real Windows installer
- **One-line Windows install from CMD or PowerShell** (`setup.ps1`): installs WSL and Ubuntu if missing (continues after a restart), creates the Ubuntu user, switches on WSL's background services, runs the normal installer inside Ubuntu, then makes `claude-free`, `claude-local`, `claude-launcher`, `claude-search` and the other commands work in **any CMD or PowerShell window and folder**, and puts a **Claude Launcher shortcut on the Desktop** and in the Start menu. Before, pasting the Linux line in CMD failed with "Windows Subsystem for Linux has no installed distributions", and after installing, CMD didn't know `claude-free`. The automatic tests now also run on Windows (the Windows side; GitHub's Windows machines can't run Ubuntu inside WSL).
- **Claude Free can search the internet.** Ask anything that needs current facts (news, prices, versions, docs, "who is…") and Claude Free runs the new `claude-search` command by itself: it searches, reads the most relevant parts of the best pages, and answers in a few sentences with numbered **[1] sources** and their links. You can also run it yourself: `claude-search "question"`, `claude-search --deep "harder question"` (up to 3 searches, reads whole pages), `claude-search --links "..."` (just the list, 0 AI tokens).
- **Built not to waste tokens.** The same question within 24 hours gets the saved answer (0 tokens). A quick search uses the search service's own answer when it has one (0 AI tokens). Otherwise only the most relevant passages of each page go to the AI, once, with its hidden thinking off: about **900 tokens** for a quick answer and **~2,000–2,400** for a deep one. Claude Free's conversation receives only the finished answer, not the pages. Measured on "Who is the current UN Secretary-General, and when did their term start? Give sources." in Claude Free: the first try, where the AI fetched pages itself, used **318,056 tokens and 7 safety checks**; with `claude-search` it used **36,807 tokens (−88%), 0 checks, 20 s**, with the right answer and sources.
- **Whole web with a free Tavily key** (1,000 searches a month, no card): add it in the launcher's **🔑 API KEYS** screen (it has the steps; SAVE & TEST checks the key) or with `claude-free-keys`. Without a key it searches **Wikipedia** only, which is good for general knowledge but misses news and many specific pages. Your question goes to the search service and your free AI, so don't search for private material. (Gemini's Google Search and Groq's search models aren't free any more, and DuckDuckGo blocks automatic searches, so they aren't used.)
- **The launcher's Claude window opens maximized** (Linux, Mac and Windows) instead of a small 80-column window. Prefer a normal size? Put the word `standard` in `~/.config/claude-launcher/window` (140 × 42, resizable).
- **Fixed:** an uninstall run with a different home folder (used in tests) could remove your neon "Claude Game" terminal profile. It now leaves your terminal settings alone in that case.

### Version 2.7: Amazon Nova, the right AI for each job, and install only what you want
- **Skip anything during the install; it still finishes.** Only Python is required. If Claude Code, the translator, document tools, Offline mode or a system package fails or is skipped, the installer carries on and ends with a list of what's installed. Tested on a fresh install with nothing downloaded and no keys.
- **Add skipped parts later, from the launcher.** The new **🧩 SETUP** screen (key `0`) shows every part as installed, partly installed or missing. Click a missing one: it says what it does and how much it downloads, asks first, and installs it in a terminal window. Starting a mode that needs a missing part (for example OFFLINE) offers to install it instead. The menu shows "2 NOT INSTALLED" while anything is missing. Same from the command line: `claude-free-setup`.
- **🔑 API KEYS screen** (key `9`): every provider with SAVED / NOT ADDED, a click opens its step-by-step guide, a button for its sign-up page, and a hidden box to paste the key. **SAVE & TEST** stores it only on this computer (readable by you only), restarts the translator and sends one tiny test request, so you know right away if the key works. **OPEN KEY FOLDER** opens the folder where the keys are kept. Wrong-looking keys (too short, a Nova key on another provider, a bad Cloudflare account ID) are refused before saving.
- **Claude Free uses only the keys you have.** Providers with no key are never chosen, so no time is lost on failed requests. With no keys at all it uses Kilo's free models.
- **No Claude Pro or Claude account needed, and now no login screen.** A brand-new Claude Code opened Claude Free on "Select login method" (subscription, Console or cloud), which stopped people without a plan. The installer now marks first-run setup as done in Claude Free's and Offline's own settings folders, so they start straight away. Tested on a fresh setup with no Claude account: straight to "Do you trust this folder?", then an answer through Munito. The README also has a step-by-step guide to getting all 8 free keys **before** installing, in the order the installer asks for them.
- **The right AI for each job, even inside one task.** Instead of one fixed order, every AI has a strengths profile (coding, seeing pictures, speed, writing, memory, free quota) and each step is matched to the job it is: a normal coding step, **fixing after a failed command or test** (goes to the strongest coder left), reading for the explorer, a safety check, a document, a picture or a title. Jobs that send a lot and get a short answer (safety checks, the explorer) now go to providers that count requests instead of tokens, so they no longer eat Munito's daily tokens. Measured on a "run the tests, fix the bug" task with Munito DeepSeek used up: the step after the failing test went to NVIDIA Nemotron 550B, the rest stayed on Munito, tests passed; 5 steps and **28,003 tokens vs 27,158 before (+3%)**, because the stronger model counts the same text as slightly more tokens. An explorer question was answered correctly with its ~17,000 tokens of reading on Gemini's request quota instead of Munito's.
- **New free provider: Amazon Nova.** A free key from nova.amazon.com/dev (no card) gives **500 requests a day on Nova 2 Lite** (20 a minute) and 250 on Nova Pro. Nova 2 Lite comes right after Munito DeepSeek-V4 in `auto`, so it takes over when Munito and Gemini run low; Nova Pro reads pictures. Free supply goes from ~570M to **almost 1 billion tokens a month** (~960M). Save the key with `claude-free-keys` (it asks for Amazon Nova last). Tested through the translator: a tool call on both models, a red test picture named correctly by Nova Pro (Nova 2 Lite said "black", so it gets no pictures), and a real Claude Free task, writing and running a Python script, done correctly on Nova 2 Lite in **61 s, 3 steps, 27,732 tokens**. Nova 2 Pro is listed on the keys page but a free key gets "model not found", so it isn't used.

### Version 2.6: a token diet, a new free provider, and safer Offline
- **New free provider: Kilo Gateway.** 200 free requests an hour, no card, and it works even without a key (`claude-free-keys` asks for an optional one). It adds a second NVIDIA Nemotron 550B with its own limit, and Meta Muse Ember 1.1 (reads images, 1M-token context). Both come after the existing backups in `auto`, so your other models are used first. Free supply goes from ~300M to **~570M tokens a month** (counting 2 busy Kilo hours a day). Tested: a tool call on each model, a red test picture named correctly by Muse, and a real Claude Free task (write and run a Python script) done correctly on each model alone: Nemotron 79 s, Muse 62 s. Like most free providers here, Kilo's free models may keep prompts to improve their models.
- **Offline starts in "ask me" mode.** Auto mode's safety check sends ~30,000 tokens to the AI before a command runs; a small model on the CPU can't read that in time, so commands failed with "local-qwen is temporarily unavailable (timed out)". Now Offline asks you instead, with 0 checks. Pre-allowed commands still run at once. The mode is given on the command line, so it stays even if Claude Code offers to make auto mode the default (`CLAUDE_LOCAL_PERMISSION_MODE=<mode>` changes it).
- **Claude Free is ready for 15 January 2027.** From then on Claude Code checks auto mode actions only on Anthropic's servers, which free models can't use. From that date Claude Free starts in "ask me" mode by itself; allowed commands, reading and searching still run without asking. `CLAUDE_FREE_PERMISSION_MODE=auto claude-free` keeps auto mode while Claude Code allows it.
- **More commands run without a check:** version checks for Java, Maven, Gradle, C/C++, Docker, Rust, .NET, PHP, Ruby, Kotlin, Flutter, Deno, Bun, Yarn and pnpm, plus `pip show`, `npm view`, `git remote -v` (72 in total).
- **Folders with spaces in their name work.** Small models often write a folder like `Final Doc` without quotes, so the command broke or was blocked. In Claude Free a small hook now rewrites the project's own unquoted path to `.` before the command runs (it never approves anything). Offline's minimal mode (prompts ~5× smaller) skips hooks, and its small model ignored written instructions, so there the local translator shows the folder to the model as `.` when its path has a space; the model then writes `./src/App.java`, which always works.
- **Tips:** Claude Free finds files with the built-in Glob and Grep (no command, no check) and quotes paths with spaces.
- **Offline no longer compacts every few steps.** Claude Code kept ~32,000 tokens free for the answer inside Offline's 32,768-token window, so even tiny conversations were summarised over and over ("Autocompact is thrashing"). Answers are now capped at 4,096 tokens. Measured on "in the folder find the java file, tell me what it is about" in a folder named `Final Doc`: before, it failed after 60 s (safety-check timeout); now **25 s, 3 requests, 4,112 tokens, correct answer**.
- **Measured against version 1** on a real task in Claude Free: reading a folder of PDFs and comparing them. A plain "hi" went from ~13,000 tokens to 7,050, almost all of it from cache.

  | Read a folder of documents and compare them | Version 1 | Now | Change |
  |---|---|---|---|
  | Steps | 51 | 42 | −18% |
  | Tokens sent | 1,861,777 | **1,086,376** | **−42%** |
  | Sent per step | ~36,500 | ~25,900 | −29% |
  | From cache | not measured | 728,272 (67%) | |
  | New tokens | ~1.86M | **~358,000** | **about −80%** |
  | Written | 15,187 | 23,555 | +55% |

  The two requests were worded differently, and version 1 didn't record cache use, so its "new tokens" figure assumes nothing was cached.
- **Correction:** the 🧾 token line from version 2.5 works in Claude Free only, not Offline (Offline's minimal mode skips hooks; its tokens are free and unlimited anyway).

### Version 2.5: one-request documents and a token line after every task
- **`claude-write`**: a whole document (PDF, Word, PowerPoint, Excel) from one cheap request. A 3-page essay: ~1,500 tokens in 14 s, versus ~42,000 through Claude Free. Claude Free uses it for standalone documents (~15,000 tokens, 0 safety checks).
- **`claude-make --pages N`**: fits a PDF to exactly N pages by adjusting the text size (9.5–12.5 pt), with no extra AI request.
- **🧾 A line after every task** in Claude Free: tokens sent, new vs from cache, written, steps, safety checks and time.

### Version 2.4: smart token saving, documents and "When Pro runs out"
**Measured on real tasks (Claude Free, auto mode):** "Create a 3-page PDF essay" went from ~242K tokens sent with no PDF at all to **~42K sent, ~9.6K new, 0 safety checks, a finished 3-page PDF in 30 s**. A screenshot question's image step went from 7,488 to **277** new tokens.

**Fewer tokens every step**
- Free mode loads only the 7 tools free models use well: ~12,600 → ~6,900 tokens per step (45% less).
- Prompt caching measured and shown: up to ~97% of each step is re-used; the HUD shows ♻ % cached.
- Explorer sub-agent, and sub-agents on a mid-tier model; `claude-free-map` for a compact project map.

**Files read cheaply**
- `claude-peek`: documents, spreadsheets, slides, images (OCR) and big code files are read as text or an outline.
- Text-heavy images and PDFs are sent as text even when the AI reads them directly. A second read, or a read after `claude-peek`, gets the real picture.

**Documents and code in a few steps**
- `claude-make`: one Markdown/HTML/CSV file becomes a PDF, Word, PowerPoint, Excel, OpenDocument, web page or image. It reports pages and slides, and warns when a PDF's last page is nearly empty. It works without a browser too (built-in PDF engine), so it also works on Windows (WSL).
- Short tips stop over-planning (no font or tool hunting, content first) and keep code edits small (Edit instead of rewriting, big files in parts).

**Fewer safety checks (auto mode)**
- Read-only and harmless commands are pre-allowed (also when chained), as are `claude-peek` and `claude-make`. Remaining checks go to a mid-tier model and aren't counted as moves.
- The AI may look in system program folders (`/usr`, `/opt` on Linux and Windows/WSL; `/usr/bin`, `/usr/lib`, `/usr/share` and Java on Mac) without a check. The installer only adds folders you can't change without your password.

**Reliability**
- A busy or failing provider is skipped at once: 1 minute, then 2, 4 … up to 15 minutes while it keeps failing. No more 10–25 s waits, and the cache stays warm.
- Background jobs (titles, summaries) no longer try Groq first.

**When Pro runs out**
- `/savepoint` and `claude-continue` (or the launcher's **⏩ CONTINUE** tile): carry on in Free, Offline or Pro. If you forgot to save, an automatic save point is built on your computer (no AI). Private projects continue Offline only.
- The launcher asks which project folder to open every time (the last one is pre-selected).

**Privacy:** your account e-mail is no longer sent to free providers.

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
