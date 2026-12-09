---
description: Save your progress to .claude/PROGRESS.md so any AI (Pro, Free or Offline) can continue later
---
Write a save point for this work, so another AI can continue exactly where we are, even without this conversation.

Create or overwrite `.claude/PROGRESS.md` in the project folder (make the `.claude` folder if needed) with these sections, short and concrete, at most about 60 lines in total:

# Save point
- Saved: <date and time> by <which AI / mode you are>

## Goal
What we are trying to achieve, in 1-3 sentences.

## Done
Bullet list of what is finished (with file paths).

## In progress
What was half-done when we stopped, and its exact state.

## Decisions
Important choices made and why (so they are not undone).

## Next steps
Numbered, small, concrete steps in order. Each step should be doable on its own.

## Files changed
Paths of files created or changed in this work.

## How to test
Commands or clicks to check the work.

Do not include secrets, API keys or passwords. After writing it, reply with one line: "Save point written: .claude/PROGRESS.md".
$ARGUMENTS
