---
id: TASK-009
type: task
title: Start this item: branch, progress note, live status strip
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T2:Start this item: branch, progress note, live status strip
area: branches
---

## What it is
A **Start** button on a planned item. Claude makes a branch for it, moves it to doing, keeps a short progress note on the item, and the status strip shows the live step ("running tests 3/5").

## Evidence
- ▶ Start on every planned task (roadmap row and item page); shows Starting… / Queued until the file says doing
- If Claude is already on a task, Start asks to queue it after that one
- Start sends `planner-start-<ID>`; Claude branches (`item/<ID>-…`), sets doing and `branch:`, keeps `## Progress` (Now / Next / Blocked on) and reports steps to the strip
- Verify on a task with a branch sends `planner-merge-<ID>`, so Claude merges it (until TASK-011's review page)
- Checked headless; your first real Start is the end-to-end test

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 07:36 Claude explained it (level 1, saved in explain/TASK-009.md)
- 2026-11-30 08:20 Claude marked it done (built at your request); waiting for you to verify
- 2026-11-30 07:51 you verified it
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T2 → M1; area → branches (it was in T2)
