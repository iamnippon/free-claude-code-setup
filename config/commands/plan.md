---
description: Plan a change on the strongest model (architect sub-agent) before implementing
argument-hint: the task to plan, e.g. "add a --dry-run flag to claude-free-map"
---
Delegate to the architect sub-agent (Agent tool, subagent_type "architect") with the task: $ARGUMENTS

Wait for its plan, then show the user a short summary of the steps before making any edits. Do not start editing until the user approves the plan.
