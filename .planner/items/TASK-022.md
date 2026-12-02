---
id: TASK-022
type: task
title: Start in parallel (worktrees)
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T5:Start in parallel (worktrees)
branch: item/TASK-022-parallel
area: features
---

## What it is
Start several items at once. Each runs in its own git worktree so the changes don't collide. One at a time stays the default.

## Summary
- Pressing ▶ Start while I'm on another task now asks, right on the row: **Queue after it** (highlighted, still the default), **⇉ Start now, in parallel**, or **✕**. The old browser pop-up is gone.
- A parallel task gets its own copy of the repo, a git worktree next to it (`<repo>-worktrees/<ID>`), on its own branch, so the two tasks' changes can't collide. New command: `planner.py worktree` (and `--remove` after the merge).
- I hand the parallel task to a background helper and keep listening for your buttons. The rules keep every `.planner` edit in the main repo, so the page and the merge stay clean.
- The strip shows each running task: **Claude on 2 tasks · TASK-022: … · TASK-023: …**. Finishing one leaves the other showing.

## Evidence
- Folder-mode test with TASK-022 in doing: ▶ Start on TASK-023 showed the three choices. ⇉ in parallel sent `start` with `note: parallel with TASK-022`, didn't set `queued:`, and the button changed to "Starting…". On BUG-001, ✕ put ▶ Start back, and Queue after it set `queued: after TASK-022` with `note: queue after TASK-022`. Each wrote the right history line.
- `planner.py worktree` on a scratch git repo: it made the worktree and branch and wrote `branch:` and `worktree:` on the item; a second call reused it. A commit in the worktree showed up in `planner.py review` (1 file, +1). The merge from the main repo worked while the item file there had uncommitted edits, and `--remove` cleared the worktree and its folder. A Windows-path bug (backslashes in `re.sub`) turned up and is fixed.
- `progress` with two items: both were listed, and finishing one left the other as the current step; finishing the last went back to listening. Screenshot of the two-task strip and the choice row checked.
- **Not tested yet:** a real parallel run with a helper doing the work. That needs you to press ⇉ on something.

**To check:** while I'm on the next task, press ▶ Start on another planned task and pick **⇉ Start now, in parallel**. Then watch the strip show both.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 17:44 you pressed Start (queued after TASK-011)
- 2026-11-30 17:49 Claude queued it after TASK-015: one task at a time, in the order you pressed Start
- 2026-11-30 18:07 Claude started it on branch item/TASK-022-parallel (TASK-015 is merged)
- 2026-11-30 18:10 Claude marked it done on branch item/TASK-022-parallel; waiting for you to review
- 2026-11-30 18:13 you verified it
- 2026-11-30 18:13 Claude merged item/TASK-022-parallel into main and deleted the branch
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T5 → M1; area → features (it was in T5)
