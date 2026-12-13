# TokenQuest guide: what you can do, and how

The same guides are in the app: open TokenQuest and click **📖 HOW TO USE** (or press **H**). There, each example has a **COPY** button and a button that starts the right mode.

| Task | For |
|---|---|
| 🚀 [First steps: how it works](#first-steps-how-it-works) | Everyone · read this first |
| 🌐 [Build a website](#build-a-website) | Students · coders · small businesses |
| 📄 [Create documents](#create-documents) | Students · job seekers · offices |
| 🔍 [Check and understand files](#check-and-understand-files) | Students · researchers · everyone |
| 🐞 [Fix an error or a bug](#fix-an-error-or-a-bug) | Coders · students learning to code |
| 🧪 [Build an app or program](#build-an-app-or-program) | Coders · final-year projects |
| 📚 [Study and learn](#study-and-learn) | Students |
| 🔎 [Research with sources](#research-with-sources) | Students · writers · everyone |
| 🪙 [Save tokens and stay within limits](#save-tokens-and-stay-within-limits) | Everyone |
| 🔒 [Privacy: which mode for what](#privacy-which-mode-for-what) | Everyone · important |

---

## 🚀 First steps: how it works

*Everyone · read this first.* What the modes are, and how one task goes from start to finish.

TokenQuest opens an AI helper inside a project folder. You tell it in plain words what you want; it reads your files, runs commands and writes code or documents there, and asks before doing anything risky. You choose WHERE the AI comes from: Claude Pro (your paid Claude account, the strongest), Claude Free (free AI services, no credit card) or Offline (a small AI on this computer, no internet).

**Step by step**

1. Make or pick a folder for your work, e.g. a new empty folder called my-website. The AI only works inside the folder you choose.
2. In the launcher, press 1 for CLAUDE FREE (or 2 for Pro, 3 for Offline). Pick the folder when asked. A terminal window opens.
3. Type what you want in normal words and press Enter. Be specific: what to make, for whom, how it should look or behave.
4. The AI shows each change or command and may ask permission. Read it, then answer yes or no. You stay in control.
5. When it's done, check the result (open the file, run the program). Ask for changes in the same window: "make the title bigger", "the button doesn't work".
6. Type /exit to close. Your files stay in the folder. Next time, CONTINUE (8) or /savepoint helps you pick up where you left off.

**Examples to copy** (replace the `<parts>` with your own)

```text
Look around this folder and tell me in 5 lines what this project is and how to run it.
```
```text
I'm a beginner. Explain what you are about to do before each step, in simple words.
```

**Tips for good results**

- One task per session works best. Start a new session (or type /clear) for an unrelated task: shorter conversations use far fewer tokens.
- ENERGY LEFT (6) shows how much free usage is left today. Free limits refill every day.
- If a free model is slow or busy, nothing is lost: Claude Free switches to another free model by itself.

---

## 🌐 Build a website

*Students · coders · small businesses.* A portfolio, a landing page or a small web app, from an empty folder to a page you can open.

The AI can write the whole site: HTML, CSS and JavaScript for a simple site, or a React/Next.js project for a web app. Start simple: one page that works, then improve it step by step.

**Step by step**

1. Make a new empty folder (e.g. my-portfolio) and start CLAUDE FREE (1) in it.
2. Describe the site: who it's for, the sections, the style and colours, and what must work (a contact form, a menu on phones). Paste your real text if you have it.
3. Ask for a plain HTML/CSS/JS site first: it opens with a double-click on index.html, with nothing to install.
4. Open index.html in your browser. Look at it on a narrow window too, to see the phone layout.
5. Ask for changes one at a time: "make the header sticky", "add a dark mode button", "the gallery images overlap on phones". You can also drag a screenshot into the terminal and say what's wrong.
6. When you're happy, ask: "How do I put this online for free with GitHub Pages? Give me the steps."

**Examples to copy** (replace the `<parts>` with your own)

```text
Build a one-page portfolio website for a computer science student named <your name>: sections About, Projects (3 cards), Skills and Contact. Modern, clean, dark blue and white, works well on phones. Plain HTML, CSS and JavaScript in index.html, style.css and script.js. No frameworks.
```
```text
Build a landing page for a small bakery called <name> in <city>: hero section with a big photo placeholder, menu with prices, opening hours, a map link and a contact form that opens the visitor's email app. Warm colours, mobile-first.
```
```text
Create a to-do list web app in plain HTML/CSS/JS: add, edit, delete and tick tasks, filter All/Active/Done, saved in localStorage so tasks survive a reload. Then test it by explaining how each feature works.
```

**Tips for good results**

- Plain HTML/CSS/JS uses far fewer tokens and works without installing anything. Ask for React or Next.js only when you really need an app.
- Give real content (your text, names, prices). The AI's placeholder text makes the page look unfinished.
- If something looks wrong, describe what you see and where ("on a phone, the menu covers the title"). That works better than "fix the design".

---

## 📄 Create documents

*Students · job seekers · offices.* Essays, reports, CVs, cover letters, slides and spreadsheets as PDF, Word, PowerPoint or Excel.

Claude Free has a document tool (claude-write) that writes and builds a finished file in ONE cheap request: about 10 times fewer tokens than a normal conversation. Just ask for the document and name the file type you want. It even fits a page count: ask for "2 pages" and you get 2 pages.

**Step by step**

1. Start CLAUDE FREE (1) in the folder where the file should go (e.g. Documents/school).
2. Ask for the document and say the file type: PDF, Word (.docx), PowerPoint (.pptx) or Excel (.xlsx).
3. Say the length ("2 pages", "8 slides"), who it's for, and the tone. Paste any facts, notes or requirements it must use.
4. The file appears in the folder, with a Markdown (.md) copy next to it. Open the file to check it.
5. Ask for changes: "make the conclusion shorter", "add a table comparing the three options". It rebuilds the file.

**Examples to copy** (replace the `<parts>` with your own)

```text
Write a 2-page essay on how renewable energy can help developing countries, for a university class: introduction, three arguments with examples, a counter-argument and a conclusion. Save it as renewable-energy.pdf.
```
```text
Make a one-page CV as cv.docx for a fresh computer science graduate. Use these facts: <paste your education, projects, skills>. Clear headings, no photo.
```
```text
Create 8 slides as pitch.pptx introducing our student club's coding workshop: the problem, what we teach, schedule, cost (free), how to join.
```
```text
Make a monthly student budget as budget.xlsx: income, rent, food, transport, phone, savings, with totals and a formula that shows what's left.
```

**Tips for good results**

- For school work, use the document as a starting point: check the facts, add your own ideas and sources, and follow your school's rules on AI.
- Your words go to a free AI service. For private documents (contracts, medical, client work), use CLAUDE PRO (2) or OFFLINE (3) instead.
- To change only a little, edit the .md file yourself and ask "rebuild the PDF from the .md": no new writing needed.

---

## 🔍 Check and understand files

*Students · researchers · everyone.* Summarise PDFs, read scanned pages and pictures, compare documents, pull out numbers and tables.

Put the files in your project folder and ask questions about them. The AI reads PDFs, Word, Excel, PowerPoint, CSV, e-books, pictures and even scanned pages (it reads the text off the image). It reads only what's needed, so even long files stay cheap.

**Step by step**

1. Copy the files into a folder (e.g. Documents/paper-review) and start CLAUDE FREE (1) in it.
2. Ask a clear question about a named file: what you want to know, and in what form (a summary, a table, a list of dates).
3. For long documents, ask for the outline first, then about the parts you need.
4. Ask it to quote the page or section for important answers, so you can check them yourself.
5. Ask for the result as a file if you need one: "put this table in summary.xlsx".

**Examples to copy** (replace the `<parts>` with your own)

```text
Summarise lecture-notes.pdf in 10 bullet points for exam revision, then list the 5 terms I must know with one-line definitions.
```
```text
Compare contract-v1.pdf and contract-v2.pdf: list every change in a table (section, old text, new text).
```
```text
Read the scanned receipts in the receipts folder and make expenses.xlsx with date, shop, amount and total.
```
```text
What does this error screenshot mean, and how do I fix it? (drag the picture into the terminal first)
```

**Tips for good results**

- Private or confidential files (IDs, contracts, client or company data): use CLAUDE PRO (2) or OFFLINE (3), never the free services.
- Ask it to say the page number for each fact. AI can misread a scanned number, so check the ones that matter.
- Name the exact file. "Read everything" in a big folder wastes tokens.

---

## 🐞 Fix an error or a bug

*Coders · students learning to code.* Paste the error, let it find the cause, fix it and prove the fix with a test.

Give the AI the exact error and how to make it happen. It reads the code, finds the cause and fixes it. With /tdd it first writes a test that shows the bug, so you know the fix really works and the bug can't quietly come back.

**Step by step**

1. Start CLAUDE FREE (1) in your project folder (the folder with the code, not a single file).
2. Paste the full error message and say what you did right before it (the command you ran, the button you clicked).
3. Say what should happen instead. One bug per message works best.
4. For a tricky bug, type /tdd followed by the description: it writes a failing test first, then fixes the code.
5. Run the program yourself once more to confirm. Ask "explain the cause in simple words" if you want to learn from it.

**Examples to copy** (replace the `<parts>` with your own)

```text
When I run python app.py I get this error: <paste the full error>. It started after I added the login page. Find the cause and fix it.
```
```text
/tdd The cart total is wrong when an item has a discount and quantity above 1: 2 items of 100 with 10% off shows 190 instead of 180.
```
```text
The tests fail with: <paste the failing test output>. Fix the code, not the tests, and run the tests again.
```

**Tips for good results**

- Paste the whole error, not just the last line. The useful part is often in the middle.
- After each edit, TokenQuest checks the file for syntax errors by itself, so typos are caught at once.
- If the same fix fails twice, try CLAUDE PRO (2) for that one problem: the strongest model costs fewer attempts.

---

## 🧪 Build an app or program

*Coders · final-year projects.* A script, a command-line tool, an API or a full project, built step by step with tests.

For anything bigger than one page, plan first, then build in small pieces with tests. /tdd makes the AI write tests for each feature before the code, so mistakes are caught early instead of at the end.

**Step by step**

1. Start CLAUDE FREE (1) in a new folder for the project.
2. Ask for a plan first: "Plan a <app> in <language>. List the files, the features in order, and how to run it. Don't write code yet."
3. Read the plan, change what you don't like, then build it feature by feature: "/tdd build feature 1 from the plan".
4. Run it yourself after each feature. Commit with git when a feature works ("commit this with a short message").
5. At the end, ask for a README: how to install, run and use it.

**Examples to copy** (replace the `<parts>` with your own)

```text
Plan a Python command-line expense tracker: add an expense, list by month, total per category, saved in a CSV file. List the files, the features in order and the tests. Don't write code yet.
```
```text
/tdd Build feature 1 from the plan: adding an expense with date, amount and category, with input checks.
```
```text
Create a REST API in Node.js with Express for a library: books (add, list, search by title, delete) stored in a JSON file, with tests. Explain how to run it.
```

**Tips for good results**

- Small steps cost fewer tokens and break less. "Build the whole app" in one message often ends half-done.
- Use git: after each working feature, commit. If the AI breaks something later, you can go back.
- When Pro runs out in the middle, CONTINUE (8) carries the same work on with Claude Free.

---

## 📚 Study and learn

*Students.* Understand code and concepts, practise with quizzes, and check your own work.

Use the AI as a patient tutor: ask it to explain, give examples, quiz you and check your answers. You learn the most when you try first and ask it to review, rather than asking for the finished answer.

**Step by step**

1. Start CLAUDE FREE (1) in your course folder (put your notes and code there).
2. Tell it your level and your goal: "I'm in first year, I don't get recursion, exam on Friday."
3. Ask for an explanation with a small example, then for exercises, easy to hard.
4. Solve them yourself, then paste your answer and ask it to check and explain your mistakes.
5. Ask for a one-page summary or flashcards to revise from (it can make a PDF or Excel file).

**Examples to copy** (replace the `<parts>` with your own)

```text
Explain recursion to a first-year student using a simple example in Python, then give me 5 exercises from easy to hard. Don't show the solutions until I ask.
```
```text
Here is my solution: <paste code>. Don't rewrite it. Tell me what's wrong, why, and give me a hint to fix it myself.
```
```text
Read chapter3.pdf and make 20 flashcards (question; answer) as flashcards.xlsx for exam revision.
```
```text
Explain line by line what main.py does, in simple words, as if I'm new to programming.
```

**Tips for good results**

- Follow your school's rules on AI. Using it to learn and check your work is very different from handing in its work as yours.
- Ask "why" after every answer. The explanation is what you'll need in the exam.
- For facts, dates and sources, ask it to search the internet with sources (see Research with sources).

---

## 🔎 Research with sources

*Students · writers · everyone.* Answers from the internet with numbered sources you can check.

Claude Free can search the internet by itself (the claude-search tool). It reads the best pages and answers in a few sentences with numbered sources and links, using few tokens. Without a search key it uses Wikipedia; add a free Tavily key in API KEYS (9) for the whole web.

**Step by step**

1. Start CLAUDE FREE (1) in any folder.
2. Ask your question and add "with sources".
3. Open the links for anything important and check them yourself.
4. For a deeper look, ask for "a detailed answer with sources"; for a list of pages only, ask for "just the links".
5. Ask it to put the findings in a document if you need one (see Create documents).

**Examples to copy** (replace the `<parts>` with your own)

```text
What are the current free tiers of the main cloud hosting services for a student project? Answer with sources.
```
```text
Give me a detailed answer with sources: how does the EU AI Act affect a small app that uses AI?
```
```text
Find 5 good free resources to learn SQL, just the links with one line each.
```

**Tips for good results**

- Don't search for private information: your question goes to the search service and the free AI.
- Asking the same question again within 24 hours costs 0 tokens: the answer is saved.
- No Tavily key yet? Searches use Wikipedia only: good for general knowledge, weak for news.

---

## 🪙 Save tokens and stay within limits

*Everyone.* Make the free daily limits last, and what to do when they run out.

Every message sends the whole conversation to the AI again, so long conversations cost much more than short ones. TokenQuest already trims old output, filters noisy logs and reuses cached parts, but how you work matters most.

**Step by step**

1. One task per session: type /clear (or start a new session) when you move to something unrelated.
2. Be specific and name files: "in src/cart.js, fix the total" is cheaper than "fix my app".
3. Use /savepoint before a long break; next time, CONTINUE (8) picks it up without re-reading everything.
4. Check ENERGY LEFT (6) now and then. When a provider is used up, Claude Free moves to the next one by itself.
5. Add more free keys in API KEYS (9): each one adds its own daily allowance.

**Examples to copy** (replace the `<parts>` with your own)

```text
/savepoint
```
```text
Only change src/cart.js. Don't read other files unless you must.
```

**Tips for good results**

- Documents via the document tool cost about 10 times fewer tokens than writing them in a conversation.
- Big pasted logs are expensive: paste the error and the 20 lines around it, not the whole file.
- When Pro's limit is reached, CONTINUE (8) carries the same task on with Claude Free.

---

## 🔒 Privacy: which mode for what

*Everyone · important.* What leaves your computer in each mode, and which one to use for private work.

Claude Free sends your messages and the files the AI reads to free AI services on the internet. Free services may keep or learn from what you send. Claude Pro uses your Claude account. Offline sends nothing anywhere: the AI runs on this computer.

**Step by step**

1. Public or school material, your own hobby code: CLAUDE FREE (1) is fine.
2. Private, client, company or confidential material, ID documents, passwords: use CLAUDE PRO (2) or OFFLINE (3).
3. No internet, or must not leave this computer at all: OFFLINE (3). It's slower and simpler, but nothing is sent.
4. Never paste passwords or API keys into a conversation. Keys belong only in API KEYS (9).
5. Pictures and screenshots go to the AI too: crop out private details first.

**Tips for good results**

- Your API keys are saved only on this computer, readable only by you.
- /sudo sends that task to abliteration.ai, a PAID service: only use it on purpose.

---

[◀ Back to the README](../README.md)
