# Setup guide for AI assistants

You are helping someone install **TokenQuest** (repo iamnippon/tokenquest, called free-claude-code-setup before v3.0): Claude Code connected to free AI
models (Munito, Google Gemini, Z.ai, NVIDIA Nemotron via OpenRouter, Cloudflare Workers AI, Groq,
Kilo Gateway, Amazon Nova) through a local LiteLLM translator that picks the model for each request (version 2), plus
optional offline models (Ollama), while keeping their Claude Pro login separate. Follow this guide
step by step. Run the checks, read the output, and fix problems with the troubleshooting table.
Explain things simply: the user may not be technical.

## Rules

- **Never ask the user to paste an API key into the chat**, and never print, log or commit one.
  Keys are entered only through `claude-free-keys` (hidden input) or the launcher's API KEYS screen
  (a hidden password box), which save them to `~/.claude-free/<provider>-key` with mode 600.
- Everything here is **free**. Never suggest paid plans or adding credit. Tell OpenRouter users to
  set their key's credit limit to **$0**.
- **Never touch `~/.claude/` or the user's Pro login.** Never add `ANTHROPIC_*` variables to
  `~/.bashrc` directly or to `~/.claude/settings.json`; the commands set them per process.
- Ask before running `sudo` yourself. If you cannot run commands, give one command at a time and
  ask the user to paste the output.

## Token saving and continuing (version 2.4)

- `claude-free` passes `--tools Bash,Read,Edit,Write,Glob,Grep,Agent` (override: `CLAUDE_FREE_TOOLS=all` or a list).
  Sub-agents use the `auto-agent` model group (mid-tier). An `explorer` agent lives in `~/.claude-free/agents/`.
- Model choice is per step, by job: `_job()` in `usage_logger.py` picks main, fix (newest tool_result has `is_error`
  or error text such as a Traceback, "2 failed", "error:"), vision, long, write (no tools), fast, check, agent or
  explore (system prompt "You are a fast code explorer"). `_ranked()` scores the `STRENGTHS` table with the job's
  `JOBS` weights (code, see, speed, prose, supply, ctx, and whether quota counts tokens or requests) and skips used-up
  or busy models. The job is logged as `"kind"` in `usage.log` (absent = main). Edit the tables, not lists.
- The translator removes the `# userEmail` section from requests and logs `cached` prompt tokens in `usage.log`.
- `/savepoint` (in `~/.claude`, `~/.claude-free`, `~/.claude-local` `commands/`) writes `.claude/PROGRESS.md`.
  `claude-continue [--local|--pro|--private]` continues from it, or builds `.claude/PROGRESS.auto.md` locally
  from the newest session transcript for the folder. A `.claude/private` file forces Offline/Pro.
- Auto mode's safety-check requests (system prompt "You are a security monitor", no tools) are routed to the
  `check` job in `usage_logger.py` and logged with `"kind": "check"`. Free/Offline settings pre-allow a short list of
  read-only Bash commands (`permissions.allow`) so they skip the check; the installer adds them without removing yours.
- `claude-peek FILE` prints any file cheaply (documents as text, images via OCR, big code as an outline). It is
  pre-allowed (`Bash(claude-peek:*)`) and a marked "reading tips" block in `~/.claude-free/CLAUDE.md` and
  `~/.claude-local/CLAUDE.md` tells the model to use it first (`config/reading-tips.md`; your own text is kept).
- Text instead of pictures: on the FIRST `Read` of an image/PDF file, `usage_logger.py` replaces the picture
  tool_result with OCR (tesseract) / pdftotext text when the file has enough text; later reads of the same file pass
  the picture through, and so does the first read of a file the model already ran `claude-peek` on. Pasted chat images are untouched. Disable with `CLAUDE_FREE_OCR_FIRST=0` (proxy env).
- Busy handling: `num_retries: 0`; a group that fails with 500/502/503/504/529/429/408/timeout is skipped by `auto`
  for 1, 2, 4, 8 ... up to 15 minutes while it keeps failing (reset by a success; the router's own cooldown is ignored).
- `claude-make SOURCE OUTPUT` builds documents (PDF/PNG via Chrome or LibreOffice; docx/pptx/xlsx via python-docx,
  python-pptx, openpyxl in `~/.local/share/claude-free-tools/venv`; odt/odp/ods/rtf via LibreOffice). It writes only
  document types inside the current/source folder and only replaces files listed in `~/.claude-free/made-files.txt`.
  Pre-allowed as `Bash(claude-make:*)`; the tips block also covers documents and code (Edit, write big files in parts).
  PDF/PNG engine order: Chrome/Chromium/Edge/Brave, then WeasyPrint (tools venv, works on WSL with no browser), then
  LibreOffice. `CLAUDE_MAKE_PDF_ENGINE=weasyprint` forces WeasyPrint.
- `permissions.additionalDirectories` in Free/Offline settings lists system program folders the model may read without a
  safety check (Linux/WSL: `/usr`, `/opt`; Mac: `/usr/bin`, `/usr/lib`, `/usr/libexec`, `/usr/share`, Java). The
  installer adds only folders that exist and that the user cannot write (checked two levels deep).
- `claude-write "request" out.ext` writes a document with one proxy request (`thinking` disabled, no tools), saves the
  Markdown next to it and runs `claude-make` (`--pages N` for PDFs when the request names a page count). Pre-allowed;
  output must be inside the current folder. `claude-make --pages N` fits PDFs by text size (9.5-12.5 pt).
- Offline runs `claude --bare` (prompt ~5x smaller), which skips settings hooks and CLAUDE.md. Its shell function
  passes `--permission-mode default` (wins over Claude Code's "make auto the default" offer, which rewrites
  settings) and a one-line `--append-system-prompt` about relative and quoted paths.
- Offline sets `CLAUDE_CODE_MAX_OUTPUT_TOKENS=4096`: otherwise Claude Code reserves its default output budget inside the
  32,768-token window and autocompacts on almost every turn.
- `_hide_spaced_cwd` in `usage_logger.py` (local-* models only): when the CWD / "Primary working directory" path
  has a space, it is replaced with "." in the system prompt and first messages. The 2B model copied the full path
  unquoted even when told not to; Claude Code's Read/Edit accept relative paths.
- Permission modes: Offline settings have `permissions.defaultMode: "default"` (auto mode's ~30K-token check times
  out on a CPU model; the installer sets it only if the user has none). Claude Free's shell function adds
  `--permission-mode default` from 2027-01-15, when Claude Code's auto mode checks only on Anthropic's servers;
  `CLAUDE_FREE_PERMISSION_MODE=<mode>` overrides it, an explicit `--permission-mode` wins. Allow rules skip
  checks in every mode, so keep read-only commands in `permissions.allow`.
- `claude-free-fixpath` is a PreToolUse hook (matcher Bash) in Claude Free settings: it replaces the unquoted project
  path (only when it contains a space) with `.` via `updatedInput`. It sets no permission decision.
- Trimming (`_trim_history` in `usage_logger.py`, auto models only): tool results beyond the last KEEP_RESULTS=6 become a
  one-line note (results under 400 chars stay), plus big Write/Edit inputs of those steps; the cut moves every
  TRIM_CHUNK=8 results so the prefix stays cache-stable. Munito counts cached tokens toward its daily limit.
- `claude-free-map --session` is a SessionStart hook (Claude Free): in a git folder or one with >=3 code files it writes
  `~/.claude-free/maps/<name>-<hash>.md` (refreshed after a day) and adds a one-line note via additionalContext.
  `~/.claude-free/maps` is in `additionalDirectories`, so reading it needs no safety check.
- `claude-peek`: scanned PDFs are OCR'd (pdftoppm 200 dpi + tesseract, first 10 pages, temp dir); output is cut into
  12K-character parts (`--from N`); `--full` prints everything.
- `claude-free-setup` lists and installs the optional parts (claude, translator, docs, offline, offline-big, keys);
  `status --json` feeds the launcher's SETUP screen; `install PART --yes` is what SETUP runs in a terminal. It reads
  `~/.local/share/claude-free-tools/setup/` (requirements.txt, ollama-override.conf). install.sh calls it for the
  translator, document tools and Offline, and never stops on a failed optional part.
- The launcher's API KEYS screen reads `~/.config/claude-free/providers.json` (from `config/providers.json`: name, url,
  steps, key prefix, test model). The translator skips providers whose key is empty (`_NO_KEY` in usage_logger.py).
- Windows: `setup.ps1` (run with `powershell -ExecutionPolicy Bypass -c "irm .../setup.ps1 | iex"`, never the Linux
  `curl | bash` line in CMD). It installs WSL/Ubuntu (`wsl --install -d Ubuntu --web-download --no-launch`), makes the
  Ubuntu user and systemd via a root script file (`wsl -u root`), runs setup.sh inside Ubuntu, then writes .cmd shims to
  %LOCALAPPDATA%\FreeClaudeCode\bin (on the user PATH; each runs `wsl.exe -d Ubuntu --cd "%CD%" -e /bin/bash -ic "cmd \"$@\""`)
  and "TokenQuest" shortcuts (Desktop, Start menu; old "Claude Launcher" ones are removed; wslg.exe if present, with `--` before the command because
  wslg.exe rejects `-e`; wsl.exe accepts `--` too). FCC_REMOVE=1 removes the Windows parts,
  FCC_TEST=1 skips WSL (CI), FCC_DISTRO picks a distro.
- Name: the project is **TokenQuest** since v3.0. Only visible names changed (launcher title, app/shortcut names,
  docs, repo). Commands (`claude-free`, `claude-launcher`, ...), config dirs, the ~/.bashrc marker and the Windows
  folder %LOCALAPPDATA%\FreeClaudeCode keep their old names so existing installs keep working. `tokenquest` is an
  extra command that opens the launcher. setup.sh keeps using ~/free-claude-code-setup if that clone exists.
- HOW TO USE guides: `config/guide.json` (installed to ~/.config/claude-free/guide.json) feeds the launcher's
  HOW TO USE screens (key H) and `docs/GUIDE.md` (run `python3 scripts/make-guide-md.py` after editing; CI checks
  they match). ABOUT screen (key A): creator iamnippon, version from `VERSION`.
- ECC-style add-ons (Claude Free only): `/tdd` (~/.claude-free/commands/tdd.md, batch tests: one failing run, fix,
  one full run; a one-test-at-a-time version cost 2.6x the tokens), `claude-free-check` (PostToolUse hook on
  Edit|Write|MultiEdit; syntax check only, exit 2 + stderr on error, silent otherwise; never runs project code), and
  `_add_fix_hints` in usage_logger.py (first failure of each kind gets one `[Claude Free tip: …]`; runs last, after
  dedupe; deterministic). The full ECC pack is not installed: its rules alone are ~5K tokens per request.
- Windows (WSL) shuts Ubuntu down seconds after the last Windows-side program (wslg.exe/wsl.exe) ends; WSLg
  windows don't count. So on WSL the launcher opens gnome-terminal with --wait, hides itself and stays running
  until that terminal closes (STAY_WITH_TERMINAL; CLAUDE_LAUNCHER_STAY=1 forces it for tests). If it quit at once,
  the Claude terminal would close by itself a few seconds later. Opening TokenQuest again shows a new window.
- Learning (usage_logger.py, ~/.claude-free/learned.json, names and numbers only): per "job|model" moving
  averages of step (did the task's next tool result fail? judged in _learn_from_last_step when the next request
  arrives; person's own messages and permission-blocked steps are skipped), ok (server errors/timeouts only, not
  daily limits) and secs. _learned_bonus adds at most +-LEARN_MAX to _ranked's score, scaled by sample count and
  fading with a 7-day half-life. claude-free-usage --learned shows it. When testing live, don't let the AI install
  packages (give it a venv; it once pip-installed pytest into the user's system Python).
- claude-free-usage prints NOKEY (not YES) for a provider whose key file is missing (Cloudflare also needs
  cloudflare-account); Kilo needs no key. The launcher shows NOKEY as an empty grey bar / "NO KEY" card, sorted last.
- Token saving in usage_logger.py runs in this order for auto requests: `_filter_outputs` (Bash, Grep and Glob
  outputs: secrets hidden in every output by `_redact`; then, for outputs >= 1,500 chars: test/install/build/git/curl
  noise lines dropped by the Bash command, search results grouped by file (`_group_matches`), path lists one line per
  folder (`_group_paths`), library stack frames folded (`_fold_traces`), pretty JSON one value per line
  (`_compact_json`), error lines a filter dropped put back (`_recover_critical`); kept only if >= 10% shorter),
  `_trim_history`, `_dedupe_outputs` (a LATER identical tool output becomes a note; the earlier one is never changed,
  for the cache), `_add_fix_hints`, then `_retire_old_pastes`. All of it is deterministic, so the conversation prefix
  stays byte-identical between steps. Read tool results are never filtered or redacted (the AI edits from them).
- Sticky routing: `_task_key` (hash of the first user message + system start) -> `_last_good` model, set on success
  for jobs main/fix/long/agent/explore, dropped on failure. `_sticky_ok` keeps it only if it can do the job and its
  code score is within 1 of the best available (equal for "fix").
- Provider breaker: `_mark_busy` benches a whole provider (`_provider_busy`, 1-15 min) after server errors from 2 of its
  models within 2 minutes, or after one 429 on an ACCOUNT_WIDE provider. A success clears it.
- `claude-search` (pre-allowed in Claude Free): Tavily (`~/.claude-free/tavily-key`, 1,000/month) or Wikipedia without
  a key. Quick = 1 search, Tavily's own answer if any (0 AI tokens), else best passages (~3.5K chars) -> 1 AI call via the
  translator (thinking off). --deep = <=3 planned queries, best passages of <=7 pages (~9K chars) -> 1 AI call.
  Answers are cached 24 h in ~/.cache/claude-search. `--check` tests the Tavily key (exit 0 ok, 2 bad key, 3 used up).
  Never let the AI fetch pages with curl/python instead: each costs a ~33K-token safety check.
- `claude-free-taskcost` is a Stop hook in Claude Free settings: it sums `usage.log` lines between the user's last
  message and the end of the task and shows "🧾 Task: … tokens sent …" (two sessions at the same time mix their totals).
- `claude-free-map` writes `.claude/PROJECT_MAP.md` and a short pointer block in the project's `CLAUDE.md`.
  Both it and the `--session` map (in `~/.claude-free/maps/`) list the project's most-used functions/classes with line
  numbers (`key_code`: regex definitions per language, PageRank over "file uses a name defined in file", <= 6,000
  chars, <= 12 per file, test files and nested functions left out; 2.5 s time limit in `--session`).

## Version 3.4: map budget and MCP

- `bin/claude-free-map` takes `--budget small|medium|large` (2K/6K/12K chars), `--tokens N` (N×4 chars) and
  `--seconds N` for the code scan; `_parse_budget()` reads the flags and `CLAUDE_FREE_MAP_TOKENS`. The `--session` hook
  calls it with no flags, so the automatic map keeps its 6,000-character default.
- `bin/claude-free-mcp` is a stdio MCP server (standard library only, no LiteLLM): `quota_status`, `models`,
  `route_preview`, `usage_recent`. It reads `usage.log`, `used-up.json`, `learned.json` and the translator's
  `config.yaml` (found via `CLAUDE_FREE_PROXY_DIR`, the repo's `proxy/` or `~/.local/share/claude-free-proxy`) and
  writes nothing. Register it with `claude mcp add tokenquest -- ~/.local/bin/claude-free-mcp`. Tests feed it fake
  state files and talk JSON-RPC over a pipe (`tests/test_mcp.py`).

## Version 3.3: routing, safety and tests

- Per-request fallbacks: for auto/auto-fast/auto-agent the pre-call hook sets `data["fallbacks"] = [{chosen: [...]}]`
  from `_fallbacks()` (same job's candidates, only providers with a key, not busy/used up, max 2 per provider, at most
  MAX_FALLBACKS=4; vision only to models that can see; long only to models whose ctx fits). LiteLLM 1.111 uses this
  INSTEAD of config.yaml's fallbacks (no nested chains). config.yaml's lists stay as the safety net for named models.
- LiteLLM reports only the FIRST failed model of a request to `async_log_failure_event`. `async_pre_call_deployment_hook`
  (`_note_attempt`) reads `litellm_metadata.previous_models` before every attempt and `async_post_call_failure_hook`
  (`_request_failed`) records the rest, so every failed attempt is in usage.log once (`_first_report` dedups), marked
  busy and learned from.
- Size: `_estimate_tokens` counts pictures as IMAGE_TOKENS (1,600) and PDFs by size, not their base64 length, and
  non-English text by its real characters (LONG_TOKENS = 120,000 makes the job "long"). `_task_key` hashes the WHOLE
  first user message (the first 4,000 chars were the same CLAUDE.md in every conversation of a project).
- Z.ai's daily-limit code counts only as a quoted code ("1113"), so "211130 tokens" in another error no longer marks
  a provider used up for the day.
- Pictures/PDFs pasted into a typed message are replaced by a note with their OCR/PDF text once IMAGE_TURNS=2 newer
  typed messages follow (`_retire_old_pastes`; the job stops being "vision"). Off: `CLAUDE_FREE_KEEP_IMAGES=1`.
- Policy file: `~/.claude-free/policy.py` (`CLAUDE_FREE_POLICY`, set by run.sh; the Codex Edition sets `CODEX_POLICY`)
  with `before_request(ctx)` / `after_response(ctx)`; example in `config/policy.example.py` (installed as
  `~/.claude-free/policy.example.py`). Reloaded on change; errors go to `policy.log` and are ignored; `ctx.deny()`
  refuses the request (403). A model changed by the policy gets its own fallback list.
- TokenQuest: Codex Edition runs its own copy of this translator: `CLAUDE_FREE_DIR` moves keys/records (usage.log,
  used-up.json, learned.json, policy.log; also read by claude-free-usage), every model has
  `use_chat_completions_api: true` (Responses API -> chat; Claude Code requests unaffected) and
  `request_timeout: 1800` (cloud models keep their own `timeout`). Reinstalling TokenQuest keeps it working.
- `claude-free-fixpath` (PreToolUse, Bash) also returns `permissionDecision: "ask"` for pre-allowed commands with an
  option that writes or reads any file: `git diff/log/show --output`, `git diff --no-index`, `tree -o`, `date -f`, `jq`
  with `--rawfile/--slurpfile/-f` or a path outside the project.
- The status line and the 🧾 task line read the conversation file from the end (`lines_backwards`); they used to read
  all of it (0.6-0.8 s per refresh at 100 MB).
- Tests (no keys, no internet; never touch ~/.claude-free): `python3 -m unittest discover -s tests -v`.
  `tests/test_proxy_integration.py` runs the real LiteLLM (TokenQuest's venv, or `TQ_LITELLM=path`) with every model
  pointed at `tests/fake_provider.py`; it is skipped when LiteLLM is missing. CI runs all of them after installing.

## 1. Check the computer

**macOS:** supported directly (macOS 13+, Apple Silicon recommended, admin account). `setup.sh`
installs Apple's Command Line Tools if missing (the user clicks Install in a pop-up); `install.sh`
installs Homebrew if missing (needs the Mac password and Return), then `python pygobject3 gtk4
librsvg` with brew, runs the translator as a launchd agent (`~/Library/LaunchAgents/
local.claude-free-proxy.plist`, log `~/Library/Logs/claude-free-proxy.log`), adds the shell block to
`~/.zshrc` and `~/.bashrc`, and creates `~/Applications/TokenQuest.app`. Offline mode installs
Ollama with brew and runs it as `local.ollama` with the same speed settings as Linux. Use
`claude-free-service start|restart|stop|status|logs` instead of `systemctl` on every system. If the
launcher can't open Terminal: System Settings → Privacy & Security → Automation.

**Windows:** not supported natively. It runs inside WSL (Ubuntu) on Windows 11 or Windows 10 21H2+
(64-bit, virtualization enabled, not in S mode). Have the user run `wsl --install -d Ubuntu` in an
admin PowerShell, restart, then do everything below inside the Ubuntu window. `install.sh` detects
WSL (`/proc/version` contains "microsoft"); if systemd is off it adds `systemd=true` under `[boot]`
in `/etc/wsl.conf` and asks the user to run `wsl --shutdown` and re-run the install line. Projects
should live in the Ubuntu home folder (not `/mnt/c`) for speed. If the launcher window does not
open, run `wsl --update` in PowerShell. WSL gets about half of the PC's RAM by default.


Minimum: Ubuntu 24.04+/Debian 13+ 64-bit, 4 GB RAM, 3 GB free disk, internet, one free key.
Offline mode: 8 GB RAM (about 4 GB free) and +3 GB disk; the big model needs 24 GB RAM and +13 GB disk.

```bash
cat /etc/os-release | head -2      # Ubuntu 24.04+ or Debian 13+ (others: install packages by hand)
free -g | head -2                  # offline mode wants 8+ GB total RAM
python3 --version                  # 3.10+
command -v claude && claude --version
```

## 2. Install

```bash
curl -fsSL https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.sh | bash
```

Or, from a clone of the repo: `./install.sh`. Both are safe to run again; they keep existing keys
and back up changed config files as `*.bak`.

The installer:
1. installs `curl git python3-venv python3-pip zenity gnome-terminal` (asks for sudo)
2. installs Claude Code with the official installer if `claude` is missing
3. installs LiteLLM into `~/.local/share/claude-free-proxy/venv` and copies `config.yaml`,
   `usage_logger.py` and `run.sh` there
4. creates `~/.claude-free/proxy-key` (a random local password) and runs `claude-free-keys`, where
   the user pastes free keys. Munito (main coding model) and Gemini (images) matter most; the default
   model is `auto`, which picks a model per request and skips providers that are used up
5. installs the commands `claude-launcher` (GTK 4 game launcher, with `claude-launcher-classic` as
   fallback), `claude-free-usage`, `claude-free-statusline` (the HUD) and `claude-free-keys` to
   `~/.local/bin`, adds the menu entry, and adds a small block to `~/.bashrc` that loads
   `~/.config/claude-free/claude-free.sh` (which defines `claude-free`, `claude-free-direct`,
   `claude-free-models`, `claude-local` and `claude-local-big`), and adds the neon "Claude Game"
   GNOME Terminal profile (the default profile is not changed)
6. starts the user service `claude-free-proxy` (LiteLLM on 127.0.0.1:4000)
7. optionally installs Ollama, a speed tweak (`/etc/systemd/system/ollama.service.d/override.conf`)
   and `qwen3.5:2b` for offline mode

Where to get the free keys:
- Munito AI: https://munito.ai (API keys page; ~2M tokens/day per model, no card)
- Gemini: https://aistudio.google.com/apikey
- Z.ai: https://z.ai/manage-apikey/apikey-list
- OpenRouter: https://openrouter.ai/settings/keys (set the credit limit to $0)
- Cloudflare Workers AI: https://dash.cloudflare.com/profile/api-tokens (token with Workers AI
  permission, plus the 32-character account ID; `claude-free-keys` asks for both)
- Groq: https://console.groq.com/keys
- Kilo Gateway (optional; its `:free` models also work with no key, 200 requests/hour per internet
  address): https://app.kilo.ai → Your Profile → API key at the bottom. Never add credit
- Amazon Nova: https://nova.amazon.com/dev (Amazon sign-in → Generate Key; "Free" quota tier, no card).
  OpenAI-compatible at `https://api.nova.amazon.com/v1`. Used: `nova-2-lite-v1` (500/day, 20/min) as `nova-lite`
  and `nova-pro-v1` (250/day, 5/min, images) as `nova-pro`. `nova-2-pro-v1` is listed but a free key gets
  "model not found". `claude-free-keys` asks for Nova LAST: tell the user to press Enter on every earlier
  question, or the key lands in the wrong file

## 3. Verify

Open a **new** terminal first, so `~/.bashrc` is reloaded.

```bash
type claude-free claude-local | head -2                    # both: "is a function"
claude-free-service status                                 # running
curl -s http://127.0.0.1:4000/health/liveliness            # "I'm alive!"
claude-free-models                                         # list of model names
ls -l ~/.claude-free/*-key                                 # -rw------- files, never print their contents
claude-free-usage --no-live                                # usage summary
```

Then, in a project folder: `claude-free -p "Reply with exactly: ok"` should print `ok` within
seconds. Or open **TokenQuest → Scan Models** (key 7): green lamps are online.

## 4. Daily use

- `claude-free` for everyday work; it picks the model itself. To force one: `CLAUDE_FREE_MODEL=<name> claude-free`
  (`claude-free-models` lists them). The HUD at the bottom shows which models wrote each reply
- `claude` for the Pro plan (important work); start a **new session** when switching providers
- `claude-local` offline; the first reply takes 1–2 min on a CPU
- `claude-free-usage` shows how much free quota is left; limits are set in `~/.claude-free/limits.json`

## Files

| What | Where |
|---|---|
| Commands | `~/.config/claude-free/claude-free.sh` (loaded from `~/.bashrc`) |
| Keys (private) | `~/.claude-free/{munito,gemini,zai,openrouter,cloudflare,groq,kilo,nova,proxy}-key`, `cloudflare-account` |
| Free / offline Claude Code settings and history | `~/.claude-free/`, `~/.claude-local/` |
| Translator | `~/.local/share/claude-free-proxy/` (`config.yaml`, `run.sh`, `usage_logger.py`, `venv/`) |
| Translator service | `~/.config/systemd/user/claude-free-proxy.service` |
| Usage log (no message text) | `~/.claude-free/usage.log` |
| Your own routing rules (optional) | `~/.claude-free/policy.py` (example: `policy.example.py`), errors in `policy.log` |
| Launcher | `~/.local/bin/claude-launcher`, `~/.local/share/applications/claude-launcher.desktop` |

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `claude-free` / `claude-local` opens on "Select login method" | No Claude account is needed. The installer sets `"hasCompletedOnboarding": true` in `~/.claude-free/.claude.json` and `~/.claude-local/.claude.json` (never `~/.claude`); run `./install.sh` again. "Not logged in · run /login" in the footer is normal |
| `claude-free: command not found` | Open a new terminal, or run `source ~/.bashrc`. Check the `free-claude-code-setup` block is in `~/.bashrc` (the marker keeps its old name on purpose) |
| `claude: command not found` | Run `curl -fsSL https://claude.ai/install.sh \| bash`, then open a new terminal |
| Can't connect / ECONNREFUSED 127.0.0.1:4000 | `claude-free-service restart`, then `claude-free-service logs`. Meanwhile use `claude-free-direct` (needs an OpenRouter key) |
| Translator won't start: `No such file …/venv/bin/litellm` | Run `./install.sh` again (it reinstalls LiteLLM) |
| `401` / authentication error | A provider key is wrong or revoked: the user makes a new one and runs `claude-free-keys`. If the error mentions the proxy, check that `~/.claude-free/proxy-key` exists and restart the service |
| `429`, "quota exceeded", "free-models-per-day" | Daily free limit reached. Fallback tries other providers; otherwise wait for the reset or use `claude` / `claude-local`. `claude-free-usage` shows the state |
| Gemini error mentioning `CachedContent` | Already handled by `usage_logger.py` (it strips cache marks). If it appears, make sure `config.yaml` has `callbacks: usage_logger.usage_logger_instance` |
| "Invalid signature in thinking block" | The user switched providers inside one conversation: start a new session |
| "Blocked by your TokenQuest policy: …" | The user's `~/.claude-free/policy.py` refused the request (`ctx.deny`). Change or delete that file; it is read again automatically |
| Claude asks before `git diff --output=…`, `tree -o …`, `date -f …` or `jq` on a file outside the project | On purpose (`claude-free-fixpath` safety net): those options write or read any file. Normal `git diff`, `tree`, `jq` still run without asking |
| A pasted screenshot is "removed by TokenQuest" | After two more typed messages it becomes a note with its text, so a stronger coding model can take over. Paste it again if needed, or set `CLAUDE_FREE_KEEP_IMAGES=1` in `~/.local/share/claude-free-proxy/run.sh` and `claude-free-service restart` |
| A free model was removed (`404`, "model not found") | Free models change. Edit `~/.local/share/claude-free-proxy/config.yaml` (model list and fallbacks), then `claude-free-service restart`. See https://openrouter.ai/models?q=free |
| `claude` (Pro) suddenly asks to log in or uses the wrong model | Some `ANTHROPIC_*` variable leaked into the shell or `~/.claude/settings.json`: remove it, open a new terminal, run `claude` → `/login` |
| `claude-local` extremely slow | Normal on a CPU for the first reply (1–2 min). Close browsers; check `ollama ps`. Needs the translator running |
| Launcher doesn't open a terminal | It needs `gnome-terminal` and `zenity`. On other desktops, use the commands in a terminal instead |

## Uninstall

```bash
~/tokenquest/uninstall.sh   # (before v3.0: ~/free-claude-code-setup/uninstall.sh) keeps keys, history, Claude Code, Pro login, Ollama
```
