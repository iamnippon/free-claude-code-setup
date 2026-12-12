## Version 2.7: Amazon Nova, the right AI for each job, and install only what you want

### 🧩 Install only what you want, add the rest later
- **Skip anything during the install; it still finishes.** Only Python is required. If Claude Code, the translator, document tools, Offline mode or a system package is skipped or fails, the installer carries on and ends with a list of what's installed.
- **SETUP screen in the launcher** (key `0`): every part shows as installed, partly installed or missing. Click a missing part: it says what it does and how much it downloads, asks first, then installs it in a terminal window. Starting a mode that needs a missing part (for example OFFLINE) offers to install it. The menu shows "2 NOT INSTALLED" while anything is missing. From the command line: `claude-free-setup`.

### 🔑 API KEYS screen
Key `9` in the launcher shows every provider as SAVED or NOT ADDED. Click one to get:
- its step-by-step guide and a button that opens its sign-up page;
- a hidden box to paste the key;
- **SAVE & TEST**: the key is saved only on this computer (readable by you only), the translator restarts, and one tiny test request shows right away whether the key works;
- **OPEN KEY FOLDER**: opens the folder where your keys are kept.

Keys that look wrong (too short, a Nova key pasted for another provider, a bad Cloudflare account ID) are refused before saving. Claude Free now uses only the providers you have keys for; with no keys at all it uses Kilo's free models.

### 📦 New free provider: Amazon Nova
A free key from nova.amazon.com/dev (no card) gives **500 requests a day on Nova 2 Lite** and 250 on Nova Pro (reads pictures). Free supply goes to **almost 1 billion tokens a month** (~960M). Tested: a real Claude Free task (write and run a Python script) done correctly on Nova 2 Lite in 61 s, 3 steps, 27,732 tokens.

### 🎯 The right AI for each job, even inside one task
Every AI has a strengths profile (coding, pictures, speed, writing, memory, free quota), and each step goes to the best one for its job. The step after a failed command or test goes to the strongest coder left. Safety checks and the explorer go to providers that count requests instead of tokens, so they no longer use up Munito's daily tokens. Measured on a "run the tests, fix the bug" task: tests passed in 5 steps and 28,003 tokens (+3% vs before).

### 🚪 No Claude account needed, and no login screen
A brand-new Claude Code opened Claude Free on "Select login method", which stopped people without a plan. Claude Free and Offline now start straight away, with no Claude account. The README has a step-by-step guide to all 8 free keys, to follow **before** installing.

### Platforms
Linux, macOS, and Windows 10/11 through WSL. The automatic install test passes on Ubuntu 24.04 and macOS.
