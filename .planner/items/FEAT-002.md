---
id: FEAT-002
type: feature
title: queued tasks should continue after the previous task is completed without waiting for task verification
status: planned
source: you
created: 2026-11-30
suggest_links: T2
suggest_priority: high
suggest_why: It changes the queue rule from TASK-010 ("start the next item once X is verified and merged"), which is what keeps you waiting between tasks right now. The next task would branch off the previous one's done branch instead of main; if you reopen the earlier one, Claude fixes it there and merges the fix into the later branch. Small: a rule change in the skill plus a note on the button.
approved: Proposed fix · 2026-11-30 17:55
queued: after TASK-022
rank: 26
---

## Proposed fix · 2026-11-30 17:55
- **New queue rule:** once a task is done (waiting for your review), I start the next queued one right away. I no longer wait for you to verify and merge.
- **Stacked branches:** the next task branches off the previous task's branch, not main, so it builds on code you haven't merged yet. Its page says so: "builds on TASK-013 (not merged yet)".
- **Merging in order:** Merge & done on a later task first merges the earlier unmerged ones it builds on, oldest first. The button says so: "✓ Merge & done (also merges TASK-013)". You can still review each one separately.
- **When you reopen an earlier task:** I fix it on its own branch, then merge that fix forward into each later branch, so the later tasks keep building on the corrected code. The task I'm working on finishes first, unless you press Stop (FEAT-003).
- **The review diff** for a stacked task shows only its own changes (compared with the branch it builds on), not the earlier tasks' changes too.
- Files: `references/tracker.md` (queue rule, stacked branches, merge order, reopen forward-merge), `scripts/planner.py review` (compare with the parent branch), `assets/tracker.html` (the "builds on" line and the Merge & done label), `SKILL.md`.

**Why this way:** you said you don't want the queue to wait on reviews. Stacking keeps each task's diff small and reviewable without holding up work. The cost is that tasks depend on each other until they're merged, which is why merges go oldest first.

**Risks:** a long stack of unmerged tasks means a reopen near the bottom ripples upward, and forward-merges can conflict. If one does, I stop and explain it in the task's chat rather than guessing. Keep it to about 3 unmerged tasks: past that, I'd wait for a review before starting another (a `max_unmerged: 3` line in project.md, which you can change).

**How I'd test it:** a scratch repo with three queued tasks: check that each branch comes off the one before; check the review diff shows only the task's own commits; Merge & done on the third merges all three in order; reopen the first and check the fix reaches the other two.

**With FEAT-003:** the Up next list would show which tasks are stacked and unmerged, so the two fit together.

## History
- 2026-11-30 17:53 created by you (quick-add)
- 2026-11-30 17:55 Claude suggested triage: links T2, priority high
- 2026-11-30 17:55 Claude proposed a fix (continue on done, stacked branches, merge in order); waiting for your approval
- 2026-11-30 17:57 you approved Claude's fix (Proposed fix · 2026-11-30 17:55) and it's queued after TASK-014
- 2026-11-30 17:57 Claude queued it after TASK-022: one task at a time, in the order you pressed Start (TASK-015 and TASK-022 were pressed earlier). Drag it forward once FEAT-003 adds reordering, or tell me in its chat
