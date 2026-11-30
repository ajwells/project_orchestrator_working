---
id: FEAT-002
type: feature
title: queued tasks should continue after the previous task is completed without waiting for task verification
status: inbox
source: you
created: 2026-11-30
suggest_links: T2
suggest_priority: high
suggest_why: It changes the queue rule from TASK-010 ("start the next item once X is verified and merged"), which is what keeps you waiting between tasks right now. The next task would branch off the previous one's done branch instead of main; if you reopen the earlier one, Claude fixes it there and merges the fix into the later branch. Small: a rule change in the skill plus a note on the button.
---

## History
- 2026-11-30 17:53 created by you (quick-add)
- 2026-11-30 17:55 Claude suggested triage: links T2, priority high
