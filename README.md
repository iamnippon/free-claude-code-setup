# Free Claude Code Setup: Pro, Free and Offline

Use **Claude Code** with **free AI models** (Google Gemini, NVIDIA Nemotron, Groq) and **offline models** (Ollama). Your **Claude Pro** login stays separate and untouched, so you save Pro usage for important work.

> Unofficial community setup, not made by or affiliated with Anthropic. Claude Code is Anthropic's tool; this only connects it to other providers' free models.

| Command | Models | Speed | Cost |
|---|---|---|---|
| `claude` | Claude (your Pro plan) | Fast | Your subscription |
| `claude-free` | Gemini + NVIDIA Nemotron + Groq free models, **auto-fallback** | Fast (seconds) | **Free**, daily limits per provider |
| `claude-free-direct` | OpenRouter only (backup if the translator is down) | Fast | Free, ~50 requests/day |
| `claude-local` | qwen3.5:9b **on your computer** | Slow at first (1–2 min), small tasks | **Free**, no internet |
| `claude-local-big` | gpt-oss:20b on your computer | Slower, needs ~16 GB RAM | Free |

Plus a **Claude Launcher** app: click it, pick Free / Pro / Offline, pick a model and a project folder, and Claude Code opens. It also shows **how much free usage is left today**.

## Install: one line

Works on **Ubuntu 24.04+ / Debian 13+**. Open a terminal and paste:

```bash
curl -fsSL https://raw.githubusercontent.com/iamnippon/free-claude-code-setup/main/setup.sh | bash
```

The installer:
1. Installs Claude Code if you don't have it, plus a small local "translator" (LiteLLM) that lets Claude Code talk to free models.
2. Asks for **your own free keys**. Paste at least one; the input is hidden.
   - **Google Gemini** (recommended): https://aistudio.google.com/apikey
   - **OpenRouter** (NVIDIA Nemotron and other free models): https://openrouter.ai/settings/keys. Set its credit limit to **$0** so it can never charge you.
   - **Groq** (very fast): https://console.groq.com/keys
3. Adds the commands and the **Claude Launcher** app.
4. Optionally installs **offline mode** (Ollama + qwen3.5:9b, about 7 GB).

Then open a **new** terminal, go to a project folder and run `claude-free`, or open **Claude Launcher** from the app menu.

- **Keys:** stored only on your computer (`~/.claude-free/*-key`, readable by you only). They are never uploaded or shared. To add or change keys later, run `claude-free-keys`.
- **Update:** run the same install line again.
- **Remove:** `~/free-claude-code-setup/uninstall.sh`

## 🤖 Let any AI set it up for you

Copy this into **ChatGPT, Claude, Gemini or any AI assistant**:

> Help me install and set up this free Claude Code setup on my Linux computer, step by step.
> Follow the guide at https://github.com/iamnippon/free-claude-code-setup/blob/main/AGENTS.md
> Give me one command at a time and tell me what to look for in the output.

AI coding tools such as Claude Code, Codex, Cursor and Gemini CLI read [`AGENTS.md`](AGENTS.md) automatically when you open this folder.

## Free models

Switch models inside `claude-free` with `/model <name>`, list them with `claude-free-models`, or start with one: `CLAUDE_FREE_MODEL=nemotron-ultra claude-free`.

| Rating | `/model …` | Best for | Notes |
|---|---|---|---|
| ✅ Good: heavy + light | `gemini-lite` (default) | Everything | Google Flash-Lite. Most reliable |
| ✅ Good: heavy work | `nemotron-ultra` | Big changes, hard bugs | NVIDIA 550B, the strongest. Sometimes busy |
| ✅ Good: light work | `nemotron-fast` | Quick edits, questions | NVIDIA via OpenRouter |
| ✅ Good: light work | `openrouter-free` | Quick edits, questions | Any free model; quality varies |
| ⚠️ Small jobs only | `groq-oss-20b`, `groq-oss-120b` | Background jobs (used automatically) | Too small for real tasks on the free tier |
| ⚠️ Small jobs only | `gemma` | — | Free per-minute limit too small |
| ❌ Avoid | `gemini-flash` | — | Tiny free limit; switches to `gemini-lite` |

If a model is busy or out of quota, `claude-free` **automatically tries the next good one**: `gemini-lite` → `nemotron-ultra` → `openrouter-free` → `nemotron-fast`.

The models above were tested in December 2026. Free models change often: edit `~/.local/share/claude-free-proxy/config.yaml` to add or swap them.

## How much free usage is left?

Open **Claude Launcher → Free usage left today**, or run `claude-free-usage` (add `--details` for the full table).

| Provider | Free limit (approx.) | Resets |
|---|---|---|
| OpenRouter (incl. Nemotron) | ~50 requests/day, all free models together | Midnight UTC |
| Gemini Flash-Lite | Set by Google; varies | Midnight US Pacific |
| Groq | 1,000 requests/day, small requests only | Rolling 24 h |

One Claude Code task can use 10–50 requests. When everything is used up, switch to `claude` (Pro) or `claude-local` until the reset. More keys mean more free requests.

## Saving your Pro usage

1. Start a task in `claude-free`.
2. If the free model gets stuck, switch to `claude` (Pro). **Start a new session**; don't switch providers in the middle of one.
3. Use Pro for planning, tricky bugs and big changes. Use free models for simple edits and boilerplate.

## Rules that keep Pro safe

- Each command has its own settings folder: Pro `~/.claude`, free `~/.claude-free`, offline `~/.claude-local`.
- Never put `ANTHROPIC_*` settings in `~/.bashrc` directly or in `~/.claude/settings.json`.
- **Privacy:** free providers may use what you send to improve their models. Don't use `claude-free` for confidential or client code; use `claude` (Pro) or `claude-local` (offline) for that.

## Quick fixes

| Problem | Fix |
|---|---|
| `claude-free` hangs or says "overloaded" | Press Esc, then `/model gemini-lite` or `/model openrouter-free`, or try again later |
| `claude-free` can't connect | `systemctl --user restart claude-free-proxy`; meanwhile use `claude-free-direct` |
| `429` / rate limit / quota exceeded | That provider's daily free limit is reached. Fallback usually handles it; otherwise use `claude` or `claude-local`, or wait for the reset |
| `401` / invalid key | Make a new key, then run `claude-free-keys` |
| `claude` (Pro) asks to log in | Run `claude`, then `/login`. Check that `~/.claude/settings.json` has no `ANTHROPIC_*` lines |
| `claude-local` slow | The first reply takes 1–2 minutes on a CPU. Close big apps and keep the laptop plugged in |
| Computer slow after offline use | `ollama stop qwen3.5:9b` frees the memory |

More fixes are in [AGENTS.md](AGENTS.md#troubleshooting).

## How it works

Claude Code can talk to any server that speaks the Anthropic API (`ANTHROPIC_BASE_URL`). `claude-free` points it at a small **LiteLLM** translator on `127.0.0.1:4000`. The translator forwards each request to Gemini, OpenRouter, Groq or Ollama, and moves to the next provider when one is busy. It also logs request counts (never message text) for the usage display. Each command uses its own settings folder (`CLAUDE_CONFIG_DIR`), so your Pro login is never touched.

## License

MIT. Use it, share it, change it.
