---
id: FEAT-024
type: feature
title: Add a location where all completed and verified bugs, features, etc. reside
status: verified
source: you
created: 2026-12-03
round: FEAT-024-plan.html
area: other
branch: item/FEAT-024-done-view-v2
worktree: D:\claude\planning_skill-worktrees\FEAT-024
---

## What gets built
From round FEAT-024-plan.html:
- [x] A Done view beside the roadmap (Roadmap · Needs you · Done · Requirements · Activity), with its count
- [x] It holds every verified item, and dismissed ones marked as dropped; items waiting for your review stay in Needs you
- [x] Grouped by when it was verified, newest first: Today, This week, then one group per month, each month folded except the newest
- [x] Each row: ID, type, title, its area and when it was verified; clicking opens the item page
- [x] A search box (ID, title and the item's text: summary, evidence, findings) and bug / feature / task filters
- [x] Done when: every verified item is in it and nothing open is; verifying an item moves it there at once; searching finds an old item by ID or a word in its text; the roadmap still shows only open work

## Summary
- **Done** is a new view beside the roadmap (Roadmap · Needs you · **Done 90** · Requirements · Activity), with its count.
- It holds every verified (or merged) item, plus dismissed ones struck through and marked **dropped**. Items waiting for your review stay in Needs you.
- It's grouped newest first: **Today**, **This week**, then one group per month, with only the newest month open. Each row shows the ID, title, area and when the item was verified, and clicking a row opens its item page.
- The search box looks through the ID, the title and the item's whole text, and keeps focus while you type. The All / Bugs / Features / Tasks filters show counts.

## Evidence
- Headless, on a copy of this project's data:
  - 90 finished items, 0 of them open, and none waiting for review. 2 are dropped.
  - Groups: Today · 7, This week · 83. With two items back-dated in the test, ▾ November 2026 is open and ▸ October 2026 is folded.
  - Searching "keep-alive" (a word only in BUG-034's findings) finds BUG-034, and "BUG-034" finds it by ID. Focus stays in the box.
  - The Tasks filter shows only TASK items (33). The roadmap shows 0 verified items.
  - Items verified during the test appear at the top of Today, and clicking a row opens the item. 0 script errors.
  ![The Done view (on a test copy)](shots/FEAT-024/083238-done.png)

**To check:** open Tracker → Done and search a word you remember from an old fix.

## History
- 2026-12-03 07:42 created by you (quick-add)
- 2026-12-03 07:44 Claude triaged it: suggests Everything else, medium
- 2026-12-03 07:47 you asked for a discovery round; Claude made FEAT-024-discover (where finished work lives, grouping, what rows show, done-when)
- 2026-12-03 07:46 you answered round 1 (a Done view, by date, rows and search, done-when: D-144..D-147) and asked for more; Claude made round 2 (FEAT-024-discover-2)
- 2026-12-03 08:07 you answered round 2 (D-148..D-150) and chose Propose the plan; Claude made the plan page FEAT-024-plan
- 2026-12-03 08:28 planned through round FEAT-024-plan.html (you approved the plan): area other, 6 build line(s) as its checklist
- 2026-12-03 08:28 you pressed Start
- 2026-12-03 08:33 Claude started it (approved plan) on item/FEAT-024-done-view
- 2026-12-03 08:40 Claude built it; done, waiting for your review
- 2026-12-03 17:53 you verified it
- 2026-12-03 18:05 Claude replayed it onto the project-orchestrator layout after FEAT-021 merged, on item/FEAT-024-done-view-v2 (rechecked headless, 0 script errors)
- 2026-12-03 18:01 merged to main by Claude (you pressed Merge & done at 17:53; Claude missed the press until now)
