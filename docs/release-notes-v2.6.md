## Version 2.6: a token diet, a new free provider, and safer Offline

### 💸 A token diet for Claude Free
Measured on the same questions as a real session, run on a copy of the same website project:

| | Version 2.5 | **Version 2.6** |
|---|---|---|
| "check this project and tell me what it's about" | 8 steps, 111,946 tokens sent | **3 steps, 29,645 (−74%)** |
| "do you understand its home page?" | 7 steps, 313,207 tokens, 4 safety checks | **4 steps, 64,129 (−80%), 0 checks** |
| 3 scanned PDFs with a planted mismatch | — | **found in 11–22 s, 4 steps, ~34K tokens, 0 checks** |

What changed:
- **Old command output becomes a one-line note** once it's more than 6 outputs old; the cut moves every 8 outputs, so the provider's cache keeps working. Replayed on two real long tasks: −35% and −60% tokens sent. This matters because free providers count cached tokens against the daily limit too.
- **A project map, automatically.** When Claude Free starts in a project, it makes a compact map in `~/.claude-free/maps/` (outside your project) and tells the AI where it is. Reading it needs no safety check.
- **`claude-peek` reads scanned PDFs with OCR** (first 10 pages), so the AI no longer opens 5–7 MB page pictures or runs OCR tools itself.
- **`claude-peek` output comes in 12K-character parts** (`--from N`), under Claude Free's output limit, so nothing is cut off and read twice.
- **JSON is read with `jq`** (pre-allowed) instead of `python3 -c`, which needed a ~35K-token safety check each time.
- **The 🧾 line suggests `/clear`** when a conversation passes ~40K tokens per step.
- **PDF pictures go straight to a model that can see them**, instead of failing on a text-only model first.

### 🪁 New free provider: Kilo Gateway
200 free requests an hour, no card, works even without a key (`claude-free-keys` asks for an optional one). It adds a second NVIDIA Nemotron 550B with its own limit, and Meta Muse Ember 1.1 (reads images, 1M-token context). Both are backups after your other models. Tested: a tool call on each, a test picture named correctly by Muse, and a real Claude Free task (write and run a Python script) finished correctly on each model on its own: Nemotron 79 s, Muse 62 s. Like most free providers here, Kilo's free models may keep prompts to improve their models.

### 🔒 Offline starts in "ask me" mode
Auto mode's safety check sends ~30,000 tokens to the AI before a command runs; a small model on a laptop CPU can't read that in time. Offline now asks you instead. Pre-allowed commands still run at once. `CLAUDE_LOCAL_PERMISSION_MODE=<mode>` changes it.

### 📅 Claude Free is ready for 15 January 2027
From then on Claude Code checks auto mode actions only on Anthropic's servers, which free models can't use. From that date Claude Free starts in "ask me" mode by itself. `CLAUDE_FREE_PERMISSION_MODE=auto claude-free` keeps auto mode while Claude Code allows it.

### Also
- 72 commands run without a check, including version checks for Java, Maven, Gradle, C/C++, Docker, Rust, .NET and more.
- Folders with spaces in their names work in Free and Offline.
- Offline no longer compacts every few steps: "find the java file" in a folder named `Final Doc` went from failing after 60 s to 25 s, 3 requests, 4,112 tokens.
- Correction: the 🧾 token line works in Claude Free only, not Offline.

### Platforms
Linux, macOS, and Windows 10/11 through WSL. The automatic install test passes on Ubuntu 24.04 and macOS.
