# Free Claude Code: Pro, Free and Offline

Use **Claude Code** (the AI coding assistant) with **free AI models** from Google Gemini, NVIDIA and Groq, or completely **offline**. Your **Claude Pro** login stays separate, so you can save Pro for important work.

- ✅ **Free models** with automatic switching when one is busy or used up
- ✅ **Offline mode**: no internet, your code stays on your computer
- ✅ **Claude Launcher** app: click, choose, start. No typing commands
- ✅ **Usage meter**: shows how much free usage is left today
- ✅ **One-line install.** Everyone uses their **own** free keys; nothing is shared

> Unofficial community setup, not made by or affiliated with Anthropic.

---

## 1. Will it work on my computer?

| | Free mode (online) | Offline mode | Offline "big" model |
|---|---|---|---|
| **System** | Ubuntu 24.04+ or Debian 13+ (64-bit) | same | same |
| **Processor** | 64-bit Intel or AMD | 4+ cores (Intel Core i5 / Ryzen 5 or better) | 4+ cores |
| **Memory (RAM)** | **4 GB** minimum | **16 GB** (needs ~8 GB free) | **24 GB** (needs ~15 GB free) |
| **Free disk space** | **3 GB** | +7 GB | +13 GB |
| **Internet** | Needed | Only for installing | Only for installing |
| **Graphics card** | Not needed | Not needed (a GPU makes it much faster) | Not needed |
| **Accounts** | One free key: Google, OpenRouter or Groq | none | none |

The Claude Launcher app works on the normal Ubuntu (GNOME) desktop. On other desktops, use the commands in a terminal.

<sub>Tested on a laptop with an Intel Core i5-1035G1, 24 GB RAM and no graphics card: free models answer in seconds; offline takes 1–2 minutes for the first reply.</sub>

---

## 2. Get your free key(s) (5 minutes)

You need **at least one**. More keys mean more free use per day.

| Provider | Get a free key here | Notes |
|---|---|---|
| ⭐ **Google Gemini** (recommended) | https://aistudio.google.com/apikey | Sign in with Google → **Create API key** |
| **OpenRouter** (NVIDIA models) | https://openrouter.ai/settings/keys | Sign up → **Create key** → set its **credit limit to 0** so it can never charge you |
| **Groq** (very fast) | https://console.groq.com/keys | Sign up → **Create API Key** |

None of them need a credit card. Keep your keys private and never post them online.

---

## 3. Install (about 10 minutes)

**Step 1.** Open the **Terminal**: press <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>T</kbd>.

**Step 2.** Copy this line, paste it into the Terminal with <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>, and press <kbd>Enter</kbd>:

```bash
curl -fsSL https://raw.githubusercontent.com/iamnippon/free-claude-code-setup/main/setup.sh | bash
```

**Step 3.** Answer the questions:
- **Password:** type your computer password. Nothing shows while you type; that's normal.
- **Keys:** paste each key you made, with <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>, then press <kbd>Enter</kbd>. The key stays hidden. Press <kbd>Enter</kbd> to skip any you don't have.
- **Offline mode?** Answer **Y** if you have 16 GB RAM or more, otherwise **N**.

**Step 4.** When it says **Done!**, close the Terminal.

That's all. ✅

---

## 4. How to use it

**Easiest:** press the <kbd>Super</kbd> (Windows-logo) key, type **Claude Launcher**, and open it.
1. Choose **Claude Free**, **Pro** or **Offline**.
2. Choose a model. The default is fine.
3. Choose your project folder.

Claude Code opens, ready to use.

**Or in a terminal**, inside your project folder:

| Command | What it uses | Cost |
|---|---|---|
| `claude-free` | Free models (Gemini, NVIDIA, Groq), auto-switching | Free |
| `claude` | Your Claude Pro plan | Your subscription |
| `claude-local` | Offline model on your computer | Free |
| `claude-free-usage` | Shows the free usage left today | — |
| `claude-free-keys` | Add or change your free keys | — |

**Save your Pro usage:** start with `claude-free`. If it gets stuck on something hard, open a **new** session with `claude` (Pro).

**Privacy:** free providers may learn from what you send. For private or client code, use `claude` (Pro) or `claude-local` (offline).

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
| Says "overloaded" or hangs | Press <kbd>Esc</kbd>, type `/model gemini-lite`, and try again |
| "Can't connect" | Run `systemctl --user restart claude-free-proxy` |
| `429`, "quota" or "limit" | Today's free use is finished. Use `claude` (Pro) or `claude-local`, or wait for the reset (`claude-free-usage` shows when) |
| `401` or "invalid key" | Make a new key, then run `claude-free-keys` |
| Offline is very slow | Normal on a laptop: the first reply takes 1–2 minutes. Close Chrome and keep it plugged in |

More problems and fixes: [AGENTS.md](AGENTS.md#troubleshooting).

---

## Update or remove

- **Update:** run the install line again. Your keys are kept.
- **Remove:** `~/free-claude-code-setup/uninstall.sh`. This keeps your keys, Claude Code and your Pro login.

<details>
<summary><b>Free models: which to choose (for advanced users)</b></summary>

Switch inside `claude-free` with `/model <name>`, or list them with `claude-free-models`.

| Rating | `/model …` | Best for |
|---|---|---|
| ✅ Good: heavy + light | `gemini-lite` (default) | Everything; most reliable |
| ✅ Good: heavy work | `nemotron-ultra` | Big changes and hard bugs. NVIDIA 550B, the strongest; sometimes busy |
| ✅ Good: light work | `nemotron-fast`, `openrouter-free` | Quick edits and questions |
| ⚠️ Small jobs only | `groq-oss-20b`, `groq-oss-120b`, `gemma` | Used automatically for background jobs |
| ❌ Avoid | `gemini-flash` | Tiny free limit |

When a model is busy or used up, it automatically moves on: `gemini-lite` → `nemotron-ultra` → `openrouter-free` → `nemotron-fast`. Free models change often; edit `~/.local/share/claude-free-proxy/config.yaml` to add or swap them.

Approximate free limits: OpenRouter ~50 requests/day (resets at midnight UTC); Gemini varies (resets at midnight US Pacific); Groq 1,000 small requests/day. One Claude Code task uses 10–50 requests.

**How it works:** Claude Code can talk to any Anthropic-compatible server. `claude-free` points it at a small local translator (LiteLLM on `127.0.0.1:4000`). The translator forwards requests to Gemini, OpenRouter, Groq or Ollama and switches providers when one is busy. Each command uses its own settings folder (`~/.claude-free`, `~/.claude-local`), so your Pro login in `~/.claude` is never touched.
</details>

## License

MIT. Free to use, share and change.
