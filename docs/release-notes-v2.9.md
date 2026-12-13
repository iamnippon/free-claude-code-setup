## Version 2.9: smarter token saving, test-first coding, /sudo, and a Windows shortcut fix

### 🪙 Smarter token saving (ideas from OmniRoute)
Four ideas from the open-source [OmniRoute](https://github.com/diegosouzapw/OmniRoute) gateway, rewritten for Claude Free's translator. They work by themselves; there's nothing to switch on.

- **Noisy command output is filtered.** Long output from tests, installs and builds drops the lines nobody needs: passing tests, download progress, "Requirement already satisfied", colour codes, a line repeated hundreds of times. Errors, warnings, failures and the final summary always stay, and a note says how many lines were hidden. A `pytest -v` run with 300 passing tests went from **10,039 to 1,690 characters**.
- **The same output is sent once.** Reading an unchanged file again, or getting exactly the same output twice, sends a short "same as above" note instead. The earlier copy is left alone, so the provider's cache keeps working.
- **One model per task.** Once a model has answered a step, the task stays on it while it works and is good enough for the job. Switching mid-task throws away the cache and makes the new model re-read everything.
- **A provider that is down is skipped as a whole.** When 2 of its models give server errors within 2 minutes, all its models are skipped for 1–15 minutes, instead of being tried one by one.

Measured on a real bug-fix task (install packages, run 301 tests, fix, re-run): **14% less conversation text** than v2.8. The more tests, builds and installs a task runs, the more it saves. Tasks that only read documents don't change.

### 🧪 Test-first coding add-ons (ideas from ECC)
Three small add-ons based on [ECC](https://github.com/affaan-m/ECC). They're written small on purpose: the full ECC pack would add about 5,000 tokens to every request.

- **`/tdd <task>`**: build or fix something test-first. The AI writes tests for everything the task needs, checks that they fail, fixes the code (never the tests), then runs the whole suite once.
- **A quick check after every edit**: Python, JavaScript, shell, JSON, YAML, TOML, XML, PHP, Ruby and Go files are checked by their own fast checker right after the AI edits them. A syntax error goes straight back to the AI; a good file costs nothing.
- **Build-error hints**: the first time a command fails with a known kind of error (Python, pytest, Node/npm, TypeScript, Rust, Java/Kotlin, Go, missing command, permission), the AI gets one short tip on how to read it, e.g. "read the LAST traceback line first".

Tested on a small project with 2 bugs and 1 new function, then checked by 8 hidden tests the AI never saw:

| | Requests | Input tokens | Hidden tests |
|---|---|---|---|
| Plain request (v2.8) | 12 | 136K | 8/8 |
| **`/tdd` (v2.9)** | **10** | **114K** | **8/8** (and it wrote 16 tests of its own) |

Free models vary from run to run, so take this as an indication, not proof.

### 🔓 abliteration.ai with `/sudo` (PAID, opt-in)
- A new optional provider: a less filtered model. **It is paid**: about $1 per million tokens in and $3 out ([pricing](https://abliteration.ai/pricing)). Everything else in this project stays free.
- **Used only when you ask:** type `/sudo <task>` in Claude Free. It's never chosen automatically and never used as a backup.
- Spends as little as possible: old output is shortened, and cache markers are kept, so repeated input costs $0.10 instead of $1 per million tokens.
- Add the key in the launcher's **🔑 API KEYS → abliteration.ai (PAID)** screen, or with `claude-free-keys`. Without a loaded key, `/sudo` tells you in plain words what to do, and nothing is sent or charged.

### 🔧 Fixes
- **Windows: the Desktop "Claude Launcher" shortcut showed a "Windows Subsystem for Linux" help box** instead of opening the launcher, because `wslg.exe` doesn't accept the `-e` option. It now uses `--`. Tested on a real Windows 11 PC: the shortcut opens the launcher, and all 16 Windows commands work, also from a folder with a space in its name. **To fix an existing install:** run the Windows install line again, or paste the one-line fix from the README's Windows section into PowerShell. Linux and Mac aren't affected.
- `claude-write` understands page counts written as words ("a one-page essay", "two page summary"), so it gets the length right by itself, and says "1 page" instead of "1 pages".

### Updating
Run the install line again (Linux/Mac: the `curl … | bash` line; Windows: the PowerShell line). Your keys and settings are kept.
