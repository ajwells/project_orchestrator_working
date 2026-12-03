---
id: TASK-020
type: task
title: Discovery round for a feature → plan diff → change log
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T5:Discovery round for a feature → plan diff → change log
branch: item/TASK-020-discovery-round-for-a-feature (merged)
area: features
---

## What it is
A new feature gets its own short round of questions. The answers become a proposed change to the plan, shown as a diff for you to approve, and are kept in a change log.

## Summary
- Feature items (inbox or planned) now have a **Run a discovery round** button. Claude then asks a short round of questions about that feature.
- The answers become a **plan change**: a diff of the milestone files, shown on the Plan tab in a new **Plan changes** card. You press **✓ Approve** or **Not this…** (with a note).
- Approved changes are applied by Claude and logged in `.planner/plan-changes/CHANGELOG.md`. The Plan tab shows the log, newest first.
- The rules for Claude are in `references/tracker.md` (new section "A feature's discovery round", plus two event rows). `references/rounds.md` has a short note on feature rounds.

## Evidence
- Folder-mode test (stand-in folder, headless Edge): on planned feature FEAT-012 the work box shows `Investigate | Propose a fix | Gather evidence | Run a discovery round`. Pressing it wrote the event `discover FEAT-012`. Planned bug BUG-001 has no such button, and inbox feature FEAT-013 does.
  ![A planned feature item: the new Run a discovery round button](shots/TASK-020/224748-shotitem.png)
- A seeded `PC-001.md` holding a real `git diff --no-index` of a stand-in `milestones/M2.md` shows in the Plan tab with the review page's coloured diff (`milestones/M2.md +2 −0`, added lines green, hunk header blue). A plain unified diff without a `diff --git` line (PC-002) renders the same way.
  ![Plan tab: Plan changes card with two proposed diffs and the change log newest first](shots/TASK-020/224748-shot.png)
- **✓ Approve** on PC-001 wrote `status: approved`, added the history line `you approved it` and sent the event `planchange PC-001 (approve)`. The card then left the list.
- **Not this…** on PC-002 opened a note form. Sending "M2 is full; put it in M3" wrote `status: rejected` and the history line `you turned it down: M2 is full; put it in M3`, and sent `planchange PC-002 (M2 is full; put it in M3)`. The milestone file was unchanged.
  ![Not this... opens a note form under the plan change](shots/TASK-020/224748-shotno.png)
- A seeded `CHANGELOG.md` with three lines (oldest first in the file) shows newest first: PC-000c, PC-000b, PC-000a.
- The test log has no page errors. Harness: `C:\Users\TABARI~1\AppData\Local\Temp\claude\0c05ec56ebec0cfc\d56e8f22-6861-4489-b7e7-490762fad778\scratchpad\task-020\make_test.py`, log: `C:\Users\TABARI~1\AppData\Local\Temp\claude\0c05ec56ebec0cfc\d56e8f22-6861-4489-b7e7-490762fad778\scratchpad\task-020\test_log.txt`.
- Commit `5b7c54c` on `item/TASK-020-discovery-round-for-a-feature`. `tracker.html` keeps its CRLF line endings, and `examples/msgdef/.planner/planner.html` is a copy of it.

**To check:** open a feature item and press Run a discovery round. Then put a `PC-001.md` in `.planner/plan-changes/` (the format is in tracker.md) and look at the Plan tab.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 20:49 you pressed Start (in parallel with TASK-016)
- 2026-11-30 22:42 Claude started it in parallel with TASK-016 and the others you started, in its own worktree on branch item/TASK-020-discovery-round-for-a-feature
- 2026-11-30 22:50 Claude marked it done on branch item/TASK-020-discovery-round-for-a-feature (worked in parallel, in its own worktree); waiting for you to review
- 2026-12-01 07:40 you verified it
- 2026-12-01 07:42 Claude merged item/TASK-020-discovery-round-for-a-feature into main
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T5 → M1; area → features (it was in T5)
