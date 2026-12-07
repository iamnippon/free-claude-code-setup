# Setup guide for AI assistants

You are helping someone install **free-claude-code-setup**: Claude Code connected to free AI
models (Gemini, NVIDIA Nemotron via OpenRouter, Groq) through a local LiteLLM translator, plus
optional offline models (Ollama), while keeping their Claude Pro login separate. Follow this guide
step by step. Run the checks, read the output, and fix problems with the troubleshooting table.
Explain things simply: the user may not be technical.

## Rules

- **Never ask the user to paste an API key into the chat**, and never print, log or commit one.
  Keys are entered only through `claude-free-keys` (hidden input), which saves them to
  `~/.claude-free/<provider>-key` with mode 600.
- Everything here is **free**. Never suggest paid plans or adding credit. Tell OpenRouter users to
  set their key's credit limit to **$0**.
- **Never touch `~/.claude/` or the user's Pro login.** Never add `ANTHROPIC_*` variables to
  `~/.bashrc` directly or to `~/.claude/settings.json`; the commands set them per process.
- Ask before running `sudo` yourself. If you cannot run commands, give one command at a time and
  ask the user to paste the output.

## 1. Check the computer

Minimum: Ubuntu 24.04+/Debian 13+ 64-bit, 4 GB RAM, 3 GB free disk, internet, one free key.
Offline mode: 16 GB RAM (about 8 GB free) and +7 GB disk; the big model needs 24 GB RAM and +13 GB disk.

```bash
cat /etc/os-release | head -2      # Ubuntu 24.04+ or Debian 13+ (others: install packages by hand)
free -g | head -2                  # offline mode wants 14+ GB total RAM
python3 --version                  # 3.10+
command -v claude && claude --version
```

## 2. Install

```bash
curl -fsSL https://raw.githubusercontent.com/iamnippon/free-claude-code-setup/main/setup.sh | bash
```

Or, from a clone of the repo: `./install.sh`. Both are safe to run again; they keep existing keys
and back up changed config files as `*.bak`.

The installer:
1. installs `curl git python3-venv python3-pip zenity gnome-terminal` (asks for sudo)
2. installs Claude Code with the official installer if `claude` is missing
3. installs LiteLLM into `~/.local/share/claude-free-proxy/venv` and copies `config.yaml`,
   `usage_logger.py` and `run.sh` there
4. creates `~/.claude-free/proxy-key` (a random local password) and runs `claude-free-keys`, where
   the user pastes free keys. Gemini is the most important, because the default model is `gemini-lite`
5. installs the commands `claude-launcher`, `claude-free-usage` and `claude-free-keys` to
   `~/.local/bin`, adds the menu entry, and adds a small block to `~/.bashrc` that loads
   `~/.config/claude-free/claude-free.sh` (which defines `claude-free`, `claude-free-direct`,
   `claude-free-models`, `claude-local` and `claude-local-big`)
6. starts the user service `claude-free-proxy` (LiteLLM on 127.0.0.1:4000)
7. optionally installs Ollama, a speed tweak (`/etc/systemd/system/ollama.service.d/override.conf`)
   and `qwen3.5:9b` for offline mode

Where to get the free keys:
- Gemini: https://aistudio.google.com/apikey
- OpenRouter: https://openrouter.ai/settings/keys (set the credit limit to $0)
- Groq: https://console.groq.com/keys

## 3. Verify

Open a **new** terminal first, so `~/.bashrc` is reloaded.

```bash
type claude-free claude-local | head -2                    # both: "is a function"
systemctl --user is-active claude-free-proxy               # active
curl -s http://127.0.0.1:4000/health/liveliness            # "I'm alive!"
claude-free-models                                         # list of model names
ls -l ~/.claude-free/*-key                                 # -rw------- files, never print their contents
claude-free-usage --no-live                                # usage summary
```

Then, in a project folder: `claude-free -p "Reply with exactly: ok"` should print `ok` within
seconds. Or open **Claude Launcher → Check which free models are working right now**.

## 4. Daily use

- `claude-free` for everyday work; `/model <name>` switches models; `claude-free-models` lists them
- `claude` for the Pro plan (important work); start a **new session** when switching providers
- `claude-local` offline; the first reply takes 1–2 min on a CPU
- `claude-free-usage` shows how much free quota is left; limits are set in `~/.claude-free/limits.json`

## Files

| What | Where |
|---|---|
| Commands | `~/.config/claude-free/claude-free.sh` (loaded from `~/.bashrc`) |
| Keys (private) | `~/.claude-free/{gemini,openrouter,groq,proxy}-key` |
| Free / offline Claude Code settings and history | `~/.claude-free/`, `~/.claude-local/` |
| Translator | `~/.local/share/claude-free-proxy/` (`config.yaml`, `run.sh`, `usage_logger.py`, `venv/`) |
| Translator service | `~/.config/systemd/user/claude-free-proxy.service` |
| Usage log (no message text) | `~/.claude-free/usage.log` |
| Launcher | `~/.local/bin/claude-launcher`, `~/.local/share/applications/claude-launcher.desktop` |

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `claude-free: command not found` | Open a new terminal, or run `source ~/.bashrc`. Check the `free-claude-code-setup` block is in `~/.bashrc` |
| `claude: command not found` | Run `curl -fsSL https://claude.ai/install.sh \| bash`, then open a new terminal |
| Can't connect / ECONNREFUSED 127.0.0.1:4000 | `systemctl --user restart claude-free-proxy`, then `journalctl --user -u claude-free-proxy -n 50`. Meanwhile use `claude-free-direct` (needs an OpenRouter key) |
| Translator won't start: `No such file …/venv/bin/litellm` | Run `./install.sh` again (it reinstalls LiteLLM) |
| `401` / authentication error | A provider key is wrong or revoked: the user makes a new one and runs `claude-free-keys`. If the error mentions the proxy, check that `~/.claude-free/proxy-key` exists and restart the service |
| `429`, "quota exceeded", "free-models-per-day" | Daily free limit reached. Fallback tries other providers; otherwise wait for the reset or use `claude` / `claude-local`. `claude-free-usage` shows the state |
| Gemini error mentioning `CachedContent` | Already handled by `usage_logger.py` (it strips cache marks). If it appears, make sure `config.yaml` has `callbacks: usage_logger.usage_logger_instance` |
| "Invalid signature in thinking block" | The user switched providers inside one conversation: start a new session |
| A free model was removed (`404`, "model not found") | Free models change. Edit `~/.local/share/claude-free-proxy/config.yaml` (model list and fallbacks), then `systemctl --user restart claude-free-proxy`. See https://openrouter.ai/models?q=free |
| `claude` (Pro) suddenly asks to log in or uses the wrong model | Some `ANTHROPIC_*` variable leaked into the shell or `~/.claude/settings.json`: remove it, open a new terminal, run `claude` → `/login` |
| `claude-local` extremely slow | Normal on a CPU for the first reply (1–2 min). Close browsers; check `ollama ps`. Needs the translator running |
| Launcher doesn't open a terminal | It needs `gnome-terminal` and `zenity`. On other desktops, use the commands in a terminal instead |

## Uninstall

```bash
~/free-claude-code-setup/uninstall.sh   # keeps keys, history, Claude Code, Pro login, Ollama
```
