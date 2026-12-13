## Version 3.2: learns which AI works best on your computer

### 🧠 It learns from your own use
Until now, Claude Free picked an AI for each job (normal coding steps, fixing a failed test, helper agents, documents) from fixed ratings. Now it also learns from real use on your computer. After each step it notes:

- **Did it work?** Whether the command or test that AI ran next passed or failed.
- **Did it answer?** Whether the AI errored or timed out.
- **How fast was it?**

Next time, the AI that has worked better for that kind of job is tried first. Fewer failed steps means fewer retries, so fewer tokens and less waiting.

It is careful not to be unfair:
- One bad result barely counts, and old results fade after a week or two.
- Running out of free quota is not held against an AI.
- Neither is a step that was blocked by a permission prompt.

It's saved in `~/.claude-free/learned.json`, which holds only AI names and numbers, so it survives restarts. To see what it has learned:

```
claude-free-usage --learned
```

To start over, delete that file.

### 🚀 Power boosts in the README
A new **Power boosts** section lists everything TokenQuest adds to Claude Code, what each boost does for you, and where the idea came from, with thanks to [OmniRoute](https://github.com/diegosouzapw/OmniRoute) and [ECC](https://github.com/affaan-m/ECC):
- **Picks the right AI, and learns:** right AI per job, learning, staying on one AI per task, skipping a provider that's down.
- **Saves tokens:** noisy-output filters, repeated output sent once, history trimming, text instead of pictures.
- **Coding power-ups:** `/tdd`, a syntax check after every edit, fix hints, save points.
- **Everyday tools:** documents, reading any file, internet search, Offline, privacy, the energy meter.

### Tested
- Unit tests: an AI whose steps keep failing loses first place, the choice survives a restart, old results fade, and quota limits and permission prompts don't count.
- Two live coding tasks passed (8 and 10 tests) while it recorded the results.
- Automatic tests pass on Linux, Mac and Windows.

### Updating
Run the install line again. Your keys and settings are kept.
- **Linux / Mac:** `curl -fsSL https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.sh | bash`
- **Windows (PowerShell):** `powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.ps1 | iex"`
