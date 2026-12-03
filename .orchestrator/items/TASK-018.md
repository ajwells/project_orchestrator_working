---
id: TASK-018
type: task
title: Decisions tab grouped by area, superseded links
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T4:Decisions tab grouped by area, superseded links
branch: item/TASK-018-decisions-tab-grouped-by-area
worktree: D:\claude\planning_skill-worktrees\TASK-018
area: other
---

## What it is
The Decisions tab lists decisions grouped by area (protocol, UI, build …). A decision that replaces an older one links to it, and the old one shows as superseded.

## Summary
- The Decisions tab now groups decisions by area (alphabetical, with a count each) and has a filter row: All, Accepted, Waiting for OK, Superseded, Rejected. "All" leaves superseded ones out and says how many are hidden.
- Each row shows the ID, title, a status chip, the date and where it came from (a round and question, your call, Claude's call, or a lesson).
- A superseded decision is struck through with "→ replaced by D-…"; the newer one shows "replaces D-…". Both are links.
- Clicking a row opens a page for that decision: its fields, Decision / Why / Alternatives, the replaces / replaced-by links, and its History, with ← Back. The "coming in T4" note is gone.

## Evidence
- Folder-mode test with 8 decisions in 3 areas (build, protocol, ui): groups come out as build 3, protocol 2, ui 2; the filter counts are All 7, Accepted 5, Waiting for OK 1, Superseded 1, Rejected 1; the footer says "1 superseded decision hidden".
  ![Decisions tab: grouped by area with counts, filter row, D-006 linking to the D-002 it replaces](shots/TASK-018/190059-dec_list.png)
- Under Superseded, only D-002 shows, struck through (computed `line-through`), with "→ replaced by D-006". Waiting for OK shows only D-007; Rejected shows only D-005.
- The links navigate: D-006 in D-002's row opens D-006's page ("Replaces D-002 …"); D-002 there opens D-002's page (struck title, "→ Replaced by D-006 …"). ← Back returns to the list with the filter kept.
  ![Detail page of superseded D-002: struck title, link to D-006, Decision/Why/Alternatives, History](shots/TASK-018/190059-dec_detail2.png)
- Clicking a row (D-008, a lesson) and pressing Enter on a focused row (D-003) both open the page with Decision, Why, Alternatives and History. Switching to Tracker and back to Decisions returns to the list. No script errors.
- Links show in both directions even if only one of the two files names the other (computed from `supersedes` and `superseded_by` across all decisions).
- Only `decisionsTab()`, the new `decisionPage()`, one `render()` line, a separate click handler, and CSS after `.items.flat` changed; the page reads the existing `D` array and writes nothing. The example copy `examples/msgdef/.planner/planner.html` matches.
- **To check:** open the Decisions tab once TASK-016 has written real decision files, try each filter, and click through a supersede pair.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 18:56 you pressed Start (in parallel with BUG-008)
- 2026-11-30 18:57 Claude started it in parallel with BUG-008 and the rest of T4, in its own worktree on branch item/TASK-018-decisions-tab-grouped-by-area
- 2026-11-30 19:00 Claude marked it done on branch item/TASK-018-decisions-tab-grouped-by-area (worked in parallel, in its own worktree); waiting for you to review
- 2026-11-30 19:04 you verified it
- 2026-11-30 22:42 Claude merged the branch into main and deleted it and its worktree (resolved a conflict in tracker.html where needed)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T4 → M1; area → other (it was in T4)
