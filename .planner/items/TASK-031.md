---
id: TASK-031
type: task
title: Roadmap with areas
status: verified
links: M2
part_of: FEAT-016
source: PC-006
created: 2026-12-02
seed: plan:M2:Roadmap with areas (FEAT-016): the current milestone on top with its tasks, the areas below with their open work, closed milestones folded at the bottom
branch: item/TASK-031-roadmap-with-areas
worktree: D:\claude\planning_skill-worktrees\TASK-031
base: main
area: other
---

## What it is
Roadmap with areas (FEAT-016): the current milestone on top with its tasks, the areas below with their open work, closed milestones folded at the bottom.

From PC-006's rounds (feature FEAT-016):
- Round 1, Q1: T0–T6 become one closed milestone, and their names seed the areas. Q3: the current milestone on top, the areas below. Q4: all 5 Done when lines.
- Round 2: they're called Areas (Q1), a fifth area "Everything else" (Q2), and a new milestone with 3 tasks (Q3).
- Round 3: M IDs (M1 First build, M2) (Q1), and items name their area with a short word (Q2).

## Summary
- The roadmap now shows the milestones still open on top (today T3 and M2), then an "Areas" section with each of the 5 areas, in order, and its open work, so you see where things stand by area and not only by milestone.
- Items without an area yet sit in a small "No area yet" group until TASK-032 gives every item one; a milestone's open tasks also show under their area, as agreed in the round.
- Closed milestones (T0–T6 today, or one M1 after TASK-032) fold into one "Closed milestones" box at the bottom, above Later.
- Projects without an `areas/` folder see the roadmap exactly as before.

## Evidence
- Loaded the Tracker headlessly on a scratch copy of this project (status, queue, events removed): T3 and M2 on top with their bars and tasks, the 5 areas below (all "nothing open", since no item has an area yet), FEAT-014/FEAT-016's tasks under "No area yet", "Closed milestones · 6 closed" folded; no CONSOLE errors.
  ![Real project copy: open milestones on top, areas, No area yet, closed milestones folded](shots/TASK-031/082657-a.png)
- On the copy, gave FEAT-014 area bugs, TASK-031 area features and added two planned test items (triage, branches; one linked to M2): each area lists its own items with a count, TASK-900 shows both in M2 and under branches, and the opened fold shows T0–T6 with their "closed" folds; no CONSOLE errors.
  ![Copy with areas set: each area lists its open items; Closed milestones fold opened](shots/TASK-031/082657-a2.png)
- Replaced T0, T1, T2, T4, T5, T6 in the copy with one M1 (links rewritten): M1 "24 / 24 closed" sits inside the Closed milestones fold; no CONSOLE errors.
  ![T0–T6 merged into one closed M1, folded at the bottom](shots/TASK-031/082657-m1.png)
- Deleted the `areas` folder in a second copy: the roadmap shows all milestones in order with no Areas section, as before; no CONSOLE errors.
  ![No areas folder: roadmap as before](shots/TASK-031/082657-b.png)

## History
- 2026-12-02 08:18 created from plan change PC-006 (you approved it)
- 2026-12-02 08:19 you pressed Start
- 2026-12-02 08:20 Claude queued it after TASK-030: you pressed Start on 4 items at once and work goes one at a time
- 2026-12-02 08:22 you started it now, in parallel with TASK-030
- 2026-12-02 08:23 Claude started it in parallel (you pressed Start now, in parallel), in its own worktree, stacked on TASK-030 (it needs the areas)
- 2026-12-02 08:25 TASK-030 is merged, so it builds on main now
- 2026-12-02 08:27 Claude finished it: done, waiting for your review
- 2026-12-02 08:28 you verified it
- 2026-12-02 08:29 merged to main by Claude (you pressed Merge & done)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): area → other (nothing more specific)
