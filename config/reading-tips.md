<!-- claude-free:reading-tips:start -->
# Reading files cheaply (claude-free)
- Before reading a document, spreadsheet, image or code file over ~300 lines, run `claude-peek <file>` (read-only, works for PDF, Word, Excel, PowerPoint, OpenDocument, HTML, CSV, EPUB, images and code).
- Documents give their text, images give their text (OCR) and size, big code files give an outline with line numbers.
- Use Read on a PDF or image only if claude-peek says there is no text, or you must see the layout or picture.
- For big code files, Read only the needed lines (offset/limit) from the outline. Always Read a file before editing it.

# Commands (auto mode checks each unknown command, ~30K tokens)
- To look around, use simple commands, alone or joined with `&&`, `;` or `|`: `ls`, `cat`, `grep`, `which` (not `command -v`), `fc-list`, `tool --version`. These run at once.
- Avoid `for`/`while` loops and `python -c` just to inspect things: each one needs a slow safety check. Use one plain command with several arguments instead.
<!-- claude-free:reading-tips:end -->
