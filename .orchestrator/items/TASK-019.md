---
id: TASK-019
type: task
title: Session start reads .planner in your order
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T4:Session start reads .planner in your order
branch: item/TASK-019-session-start-reads-planner-in
worktree: D:\claude\planning_skill-worktrees\TASK-019
area: other
---

## What it is
A new Claude session reads `.planner` in the order you choose (plan, open items, recent decisions, progress notes), so it picks up where the last session stopped.

## Summary
- A new Claude session now gets what it needs in sections, in the order you choose: in progress, waiting on you, up next, recent decisions, the plan.
- You set that order on the Plan tab, in a new card "What a new Claude session reads first": drag the sections; Reset puts back the default.
- The order is saved as `read_order:` in `.planner/project.md`; nothing else in that file changes.
- Recent decisions show the 10 newest accepted ones (once TASK-016's decision files exist), and the plan section shows each milestone's progress.

## Evidence
- `session-start` on this repo, default order (33 lines in all; the first 25):
  ```text
  # Planner project: Planner
  This repo tracks its plan and work in `.planner/` with the planner skill. The user works in the Tracker page and presses buttons there; start the server and the waiter (as background tasks) so those reach you:
      "C:\Program Files (x86)\Microsoft Visual Studio\Shared\Python39_64\python.exe" "D:\claude\planning_skill-worktrees\TASK-019\skill\planner\scripts\serve_board.py" serve --dir mockups --out feedback --planner .planner
      "C:\Program Files (x86)\Microsoft Visual Studio\Shared\Python39_64\python.exe" "D:\claude\planning_skill-worktrees\TASK-019\skill\planner\scripts\serve_board.py" wait --out feedback --planner .planner
  Read the planner skill's references/tracker.md for how to handle each event.
  ## In progress (pick up from the progress note)
  - TASK-016 Decision files; round answers logged automatically on branch `item/TASK-016-decision-files-round-answers-l`
  - TASK-019 Session start reads .planner in your order on branch `item/TASK-019-session-start-reads-planner-in`
  - Done, not merged yet (waiting for the user's review):
    - BUG-008 claude asking for permission to read a directory was not seen in the planner on `item/BUG-008-permission-waits`
    - TASK-017 Claude's choices and lessons → Needs you on `item/TASK-017-claude-s-choices-and-lessons-n`
    - TASK-018 Decisions tab grouped by area, superseded links on `item/TASK-018-decisions-tab-grouped-by-area`
  ## Waiting on the user
  - To review: 3 (BUG-008, TASK-017, TASK-018)
  - Inbox to triage: 3
  ## Up next (queued, in order)
  - nothing queued
  ## Recent decisions
  - none recorded yet (.planner/decisions/)
  ## The plan (milestones, closed / total)
  ```
- With `read_order: decisions, plan, progress` in a scratch copy of `.planner`, plus 4 seeded decisions, the sections came out as Recent decisions, The plan, In progress, then Waiting and Up next (the ones the list leaves out follow in the default order). The decisions list showed D-003 and D-002 newest first, skipped D-001 (superseded), and D-004 (proposed) showed under "Decisions waiting for their OK" instead.
- In that copy, queued tasks showed in chain order (`1. TASK-023 (after TASK-019)`, `2. TASK-020 (after TASK-023)`), and a `## Progress` note showed its Now / Next / Blocked on lines under the task.
- Page, folder-mode test: dragging "Recent decisions" to the top wrote `read_order: decisions, progress, waiting, queue, plan` into `project.md`, keeping `name`, `plan`, `pages`, `feedback` and the text below the header. A second drag (progress to the bottom) saved again, and Reset removed `read_order:` (back to the default), leaving the rest as it was. Reset is greyed out while the order is the default.
  ![Plan tab: What a new Claude session reads first, after dragging Recent decisions to the top](shots/TASK-019/190153-ro.png)
- It also fixes a crash: `session-start` used to fail on this Windows console when a title had a `→` (cp1252). It now writes UTF-8.
**To check:** open the Plan tab, drag a section and see `read_order:` appear in `.planner/project.md`; then start a new Claude session here and ask "where are we and why".

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 18:56 you pressed Start (in parallel with BUG-008)
- 2026-11-30 18:57 Claude started it in parallel with BUG-008 and the rest of T4, in its own worktree on branch item/TASK-019-session-start-reads-planner-in
- 2026-11-30 19:02 Claude marked it done on branch item/TASK-019-session-start-reads-planner-in (worked in parallel, in its own worktree); waiting for you to review
- 2026-11-30 19:05 you verified it
- 2026-11-30 22:42 Claude merged the branch into main and deleted it and its worktree (resolved a conflict in tracker.html where needed)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T4 → M1; area → other (it was in T4)
