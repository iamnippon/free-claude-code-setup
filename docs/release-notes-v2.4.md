## Version 2.4: smart token saving, documents and "When Pro runs out"

Claude Free now does the same work with far fewer tokens, makes finished documents, and picks up where Claude Pro stopped.

### Measured on real tasks (Claude Free, auto mode)

| Task | Before | Now |
|---|---|---|
| "Create a 3-page PDF essay" | ~242K tokens sent, 6 safety checks, **no PDF** | **~42K sent (~9.6K new), 0 checks, finished PDF in 30 s** |
| Question about a screenshot (image step) | 7,488 new tokens | **277** new tokens |
| Fixed cost of every step | ~12,600 tokens | **~6,900** (45% less), up to 97% re-used from cache |

### What's new

**📄 Documents in a few steps: `claude-make`**
One Markdown, HTML or CSV file becomes a **PDF, Word, PowerPoint, Excel, OpenDocument, web page or image**. It reports the page or slide count and warns when a PDF's last page is nearly empty. It works without a browser too, so it also works on Windows (WSL).

**🔎 Files read cheaply: `claude-peek`**
PDFs, Word, Excel, PowerPoint, images (OCR) and big code files are read as text or as an outline instead of page pictures or whole files. Even when the AI reads a text-heavy image or PDF directly, the translator sends its text instead of pictures. A second read gets the real picture.

**🛡 Fewer safety checks in auto mode**
Read-only and harmless commands (also when chained), `claude-peek`, `claude-make` and looking in system program folders no longer trigger the ~30K-token safety check. Commands that run code or change files are still checked. Remaining checks use a mid-tier model.

**⚡ Faster and steadier**
- Only the 7 tools free models use well are loaded.
- A failing provider is skipped at once, for 1 → 2 → 4 … up to 15 minutes while it keeps failing, so there are no 10–25 s waits and the cache stays warm.
- Sub-agents use a mid-tier model.
- An explorer sub-agent and `claude-free-map` (project map) keep reading out of the main conversation.

**⏩ When Pro runs out**
Type `/savepoint` in Claude, then use the launcher's **CONTINUE** tile (or `claude-continue`) to carry on in Free, Offline or Pro. Forgot to save? An automatic save point is built on your computer, with no AI. Private projects continue Offline only. The launcher now asks which project folder to open every time.

**🔒 Privacy**
Your account e-mail is no longer sent to free providers.

### Platforms
Linux, macOS, and Windows 10/11 through WSL. The automatic install test passes on Ubuntu 24.04 and macOS.

### Update
Run the install line again. Your keys and settings are kept:
```bash
curl -fsSL https://raw.githubusercontent.com/iamnippon/free-claude-code-setup/main/setup.sh | bash
```
