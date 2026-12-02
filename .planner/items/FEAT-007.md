---
id: FEAT-007
type: feature
title: include the same claude status in the up next section
status: verified
source: you
created: 2026-11-30
suggest_links: M1
suggest_priority: medium
suggest_why: Up next (FEAT-003) shows the running tasks as "now" with only their title and Stop, while the step line from FEAT-004 sits further down, under the task's row in its milestone. Up next is where you look to see what I'm doing, so the status belongs there too. It's the same area as BUG-006 (starting tasks in Up next, being built now in parallel).
approved: Proposed fix · 2026-11-30 18:53
branch: item/FEAT-007-status-in-up-next
base: main
area: branches
---

## Proposed fix · 2026-11-30 18:53
- In **Up next**, each running task ("now") gets the same status line it has under its roadmap row (FEAT-004's `workLine`):
  - the pulsing dot;
  - the current step;
  - the step number and the time so far;
  - grey with "no update for N min" when it's stale.

  The line sits right under the task's row in Up next. Clicking it opens the task's live panel, as it does on the roadmap.
- The line under the task's row in its milestone stays, so a task you open from the roadmap still shows it. The two lines are the same component, so they always agree.
- Starting tasks (BUG-006, done and waiting for review) show no step line, since I haven't reported a step for them yet.
- File: `assets/tracker.html` (one call to the existing `workLine()` inside `upNext()`, plus a small indent style).

**Why this way:** Up next is where you look first to see what I'm on. The line already exists and updates live, so this only places it there.

**Risks:** none worth noting. The roadmap gets one line taller per running task.

**How I'd test it:** a folder-mode run with two running tasks (one fresh, one stale) and one queued task. Up next shows each running task's step line, fresh and grey, and none on the queued task. Clicking a line opens that task.

## Summary
- **Up next** now shows the same status line under each running task as the roadmap does: the current step, which step it is and the time so far. It turns grey with "no update for N min" when it's stale. Click it to open the task's live panel.
- Starting and queued tasks get no line, since there's no step yet.

## Evidence
- Folder-mode test with two running stand-in tasks, one fresh and one 40 minutes stale. Up next showed "Testing worktree add / remove on a scratch repo · step 4 · 14 min" under the first, and the grey "Waiting on a fixture · step 1 · 40 min · no update for 40 min" under the second.
  ![Up next: each running task's step line, fresh and stale](shots/FEAT-007/185515-f007.png)
- One line of code in `upNext()` reuses FEAT-004's `workLine()`, plus one CSS rule for the indent, so the Up next line and the roadmap line always agree.
- This branch is stacked on FEAT-006 (done, not merged yet), so its button also merges FEAT-006.

**To check:** open the Roadmap while I'm on BUG-008, which starts now. Its step line should be in Up next.

## History
- 2026-11-30 18:50 created by you (quick-add)
- 2026-11-30 18:51 Claude suggested triage: links T2, priority medium (same area as BUG-006)
- 2026-11-30 18:53 Claude proposed a fix (the step line in Up next too); waiting for your approval
- 2026-11-30 18:54 you approved Claude's fix (Proposed fix · 2026-11-30 18:53) and it's queued after FEAT-006
- 2026-11-30 18:54 Claude started it on branch item/FEAT-007-status-in-up-next, stacked on FEAT-006 (done, not merged yet), building the approved fix
- 2026-11-30 18:55 Claude marked it done on branch item/FEAT-007-status-in-up-next (stacked on FEAT-006); waiting for you to review
- 2026-11-30 18:57 you verified it
- 2026-11-30 18:59 Claude merged item/FEAT-007-status-in-up-next into main and deleted the branch
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): suggest_links T2 → M1; area → branches (triage suggested T2)
