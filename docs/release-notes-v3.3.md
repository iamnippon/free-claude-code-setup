## Version 3.3: smarter backups, more token saving, safer

Ideas for this version came from some of the strongest open-source projects for AI coding tools, with thanks:
[rtk](https://github.com/rtk-ai/rtk), [token-saver](https://github.com/ppgranger/token-saver), [Tamp](https://github.com/sliday/tamp),
[aider](https://github.com/Aider-AI/aider) and [claude-code-router](https://github.com/musistudio/claude-code-router).
The code is written for TokenQuest; nothing of theirs is bundled.

### 🛟 Backups chosen for each request
When the free AI that was picked for a step fails (busy, overloaded, out of quota), another one takes over. Until now the
backups came from fixed lists, which also tried AIs you have no key for, AIs already known to be busy or used up for
the day, AIs that can't see for a request with a picture, and small AIs for very long conversations. Those tries could
only fail, and each one cost time.

Now every request carries its own short list of backups: at most 4, at most 2 from one provider, and only AIs that can
take that request right now.

**Every failed try is counted, too.** Before, the translator only heard about the first AI that failed. Backups that
failed after it were not skipped next time, not learned from, and missing from `claude-free-usage`. Now each one is.

### ✂️ More token saving
- **Search results** name each file once instead of on every line. **Long file lists** (`find`, the Glob tool) become
  one line per folder. Measured: a 400-file `find` 51,109 → 12,725 characters; a project-wide `grep -rn` 24,909 → 17,447.
- **Error traces:** stack frames inside installed libraries are folded. Your own code's frames and every error message
  stay. Measured: a Python error through three libraries 10,805 → 3,780 characters.
- **JSON** printed by a command is sent one value per line instead of deeply indented.
- **`git clone`/`git pull` and download progress** is filtered like test and install output already was.
- **Nothing important is lost:** if a filter would hide an error line, that line is put back at the end.
- **An old pasted screenshot becomes text.** A picture pasted into the chat was sent again with every step and kept the
  whole task on the few AIs that can see, which are weaker coders. Two messages later it now becomes a short note with
  the text found in it, and the stronger coding AIs take over. (Turn it off: `CLAUDE_FREE_KEEP_IMAGES=1` in the
  translator's environment.)
- **Sizes are counted correctly:** a screenshot counts as about 1,600 tokens, not by the length of its encoded data, and
  text in Bengali, Hindi, Chinese and other languages by its real letters. Requests are no longer mistaken for very long
  ones and sent to a slower AI.

### 🗺 The project map shows the most-used code
The automatic project map now lists the functions and classes that the rest of your project uses most, with their line
numbers. The AI can open the right file at the right line instead of exploring file by file. It takes well under a
second, also on big projects.

### 🔐 Safer
- **Secrets stay on your computer.** API keys, tokens, passwords and private keys in command output (`env`,
  `cat .env`, a `grep` that finds a key) are hidden before a request goes to a free AI. Your files are not changed, and
  files the AI reads to edit are sent as they are.
- **Safety net for commands that run without asking.** A few read-only commands are allowed without a question
  (`git diff`, `tree`, `date`, `jq`). Some of their options can write or read any file, for example
  `git diff --output=~/.bashrc` or `date -f ~/.ssh/id_rsa`. With such an option, you are now asked first.

### 🧩 Your own rules (optional)
Make `~/.claude-free/policy.py` to change how requests are handled: always use a certain AI for one kind of job, add an
instruction such as "answer briefly", or refuse requests that contain something you never want to send. An example
with explanations is installed as `~/.claude-free/policy.example.py`. The file is read again when you change it, and a
mistake in it is written to `~/.claude-free/policy.log` and ignored, so it can never break TokenQuest.

### 🛠 Fixes
- A number such as "211130 tokens" in an error message no longer marks Z.ai as used up for the whole day.
- Two different conversations in the same project are no longer treated as one task.
- The random OpenRouter model is no longer used as a backup for pictures (it often can't see them).
- **The status line no longer slows down in long sessions.** It read the whole conversation file on every refresh,
  0.6–0.8 seconds for a 100 MB conversation. It now reads from the end: under a millisecond. The 🧾 task line too.

### 🤝 Works with TokenQuest: Codex Edition
The Codex Edition runs its own copy of this translator. Its settings (its own folder for keys and records, OpenAI
"Responses" requests, a longer time limit for offline models) are now part of TokenQuest, so updating TokenQuest no
longer undoes them.

### Tested
- 48 automatic tests, no keys and no internet needed. They include the real translator answering through a fake AI
  provider: backups are tried in the right order, every failed try is recorded once, pictures only go to AIs that can
  see, old screenshots are retired, secrets never reach the provider, your rules work, and Codex requests still work.
- The tests run on every change, on Linux and Mac, after installing.

### Updating
Run the install line again. Your keys and settings are kept.
- **Linux / Mac:** `curl -fsSL https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.sh | bash`
- **Windows (PowerShell):** `powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.ps1 | iex"`
