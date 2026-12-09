## Version 2.5: one-request documents and a token line after every task

### ✍ `claude-write`: a whole document from one cheap request
```bash
claude-write "3-page essay on AI's contribution to humanity" essay.pdf
claude-write "8 slides introducing our bakery to investors" pitch.pptx
claude-write "monthly budget for a university student" budget.xlsx
```
One short request to the free AI (no agent loop, no tool list, hidden "thinking" switched off), then the finished file. The Markdown source is saved next to it, so you can edit it and rebuild.

| Same 3-page essay | Tokens | Time |
|---|---|---|
| Claude Free (v2.4) | ~42,000 sent | ~30 s |
| **`claude-write`** | **~1,500** | **14 s** |
| Claude Free now (it calls `claude-write` by itself) | ~15,000 sent, 0 safety checks | ~40 s |

Works for PDF, Word, PowerPoint, Excel and OpenDocument.

### 📏 Exact page counts at no token cost
`claude-make essay.md essay.pdf --pages 3` fits a PDF to exactly 3 well-filled pages by adjusting the text size a little (9.5–12.5 pt). `claude-write` uses it automatically when you ask for a number of pages.

### 🧾 A line after every task
Claude Free and Offline now show what each task cost, as soon as it finishes:

> 🧾 Task: 15,000 tokens sent (7,768 new · 48% from cache) · 1,724 written · 3 steps · 41 s

It counts Claude's steps, safety checks and background jobs.

### Platforms
Linux, macOS, and Windows 10/11 through WSL. The automatic install test passes on Ubuntu 24.04 and macOS.

### Update
Run the install line again. Your keys and settings are kept:
```bash
curl -fsSL https://raw.githubusercontent.com/iamnippon/free-claude-code-setup/main/setup.sh | bash
```
