---
id: TASK-023
type: task
title: Board, Requirements, Activity tabs; since-you-were-here
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T5:Board, Requirements, Activity tabs; since-you-were-here
branch: item/TASK-023-board-requirements-activity-ta (merged)
area: features
---

## What it is
Finish the other views: the requirement tree with each requirement's items and status, a full activity feed, and a "since you were last here" summary.

## Summary
- The Board now has six columns: inbox, planned, doing, review, verified and **later**. Dragging between them still changes the status.
- Requirements shows a tree: each group, each requirement, the items linked to it, and a done count. It reads `.planner/requirements/R1.md` files (id, title, one `- R1.1 text` bullet per requirement) plus every `R…` ID in items' `links:`. This repo has none yet, so it shows an empty state that says how to add them.
- Activity is one feed of every item's and decision's History lines, newest first, with All / You / Claude filters, 50 at a time and **Show more**.
- The Roadmap starts with a **Since you were last here** box: what Claude finished, new inbox items, decisions waiting for your OK, and merges, each linked. It doesn't show on a first visit, and **Dismiss** hides it until something new happens.

## Evidence
- Since you were last here, with the last visit set to an hour ago on the real items (plus a test proposed decision): it listed 3 finished (TASK-020, BUG-009, TASK-016), 1 decision (D-001) and 3 merges (TASK-017/018/019). New inbox items show too: with the visit set 4 hours ago it also listed BUG-011, FEAT-009 and BUG-010. After **Dismiss** the box was gone and the stored `dismissed` time was the newest entry's. On a first visit (nothing stored) there was no box.
  ![Roadmap: since you were last here (last visit 1 h ago)](shots/TASK-023/224903-since_shot.png)
- Board: columns came out as inbox=4, planned=0, doing=2, review=3, verified=35, later=0 with no "Arrives in" note. Dragging BUG-007 onto **later** wrote `status: later` to its file, and the card moved to that column.
  ![Board: six columns, later included](shots/TASK-023/224903-board_shot.png)
- Requirements, with msgdef's requirement tree (R1 to R6, from the msgdef plan) written as `requirements/R1.md` … plus 10 test items: R2 showed "3 / 5 done", R2.2 showed "2 / 2 done" with BUG-014 and TASK-002, and the summary said "7 groups · 30 requirements · 19 with no items yet". An item linked to R7.1, which has no file, still showed up under an R7 group marked "not in requirements/".
  ![Requirements: msgdef tree with items and done counts](shots/TASK-023/224903-reqs_shot.png)
- Requirements in this repo, which has no requirement files and no R links: it shows "No requirements yet" and says how to add them.
  ![Requirements: empty state in this repo](shots/TASK-023/224903-reqs_empty.png)
- Activity on the real items: 267 lines in all (You 97, Claude 146). It shows 50, newest first, and **Show more** goes to 100. The Claude and You filters showed only their own lines. The decision's line linked to the Decisions tab, and clicking an item ID opened that item.
  ![Activity: one feed, All / You / Claude filters](shots/TASK-023/224903-activity_shot.png)
- Changes are in `skill/planner/assets/tracker.html`: `board()`, `reqs()`, `activity()`, and the new `sinceBox()`, which is called at the top of `roadmap()`. Outside my part, `load()` gained one line to read `.planner/requirements/`. It's copied to `examples/msgdef/.planner/planner.html`. Commit 02083ef on branch item/TASK-023-board-requirements-activity-ta.

**To check:** open the Tracker and look at the Board (is there a later column?), Requirements, and Activity (try the filters and Show more). For the Roadmap box, go away for a while and come back after Claude has finished something.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 20:49 you pressed Start (in parallel with TASK-016)
- 2026-11-30 22:42 Claude started it in parallel with TASK-016 and the others you started, in its own worktree on branch item/TASK-023-board-requirements-activity-ta
- 2026-11-30 22:50 Claude marked it done on branch item/TASK-023-board-requirements-activity-ta (worked in parallel, in its own worktree); waiting for you to review
- 2026-12-01 07:40 you verified it
- 2026-12-01 07:42 Claude merged item/TASK-023-board-requirements-activity-ta into main
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T5 → M1; area → features (it was in T5)
