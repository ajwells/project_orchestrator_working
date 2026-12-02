---
id: TASK-017
type: task
title: Claude's choices and lessons → Needs you
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T4:Claude's choices and lessons → Needs you
branch: item/TASK-017-claude-s-choices-and-lessons-n
worktree: D:\claude\planning_skill-worktrees\TASK-017
area: other
---

## What it is
When Claude makes a call on its own (a library, a default) or learns a lesson worth keeping, it writes a decision that waits in Needs you. It only counts once you OK it.

## Summary
- Needs you has a new **Decisions to OK** section, between To review and the drop zone. It lists every decision Claude proposed (its own calls and its lessons).
- Click a row to read the Decision and Why. **✓ OK** accepts it. **Not this…** turns it down with a one-line note that goes to Claude. **OK all** appears when there are two or more.
- Proposed decisions count in the "needs you" badge and the Needs you tab count.
- The skill docs now tell Claude to write a proposed decision whenever it makes a call on its own or learns a lesson, and then to carry on. They also say what to do when you turn one down.

## Evidence
- In a folder-mode test with three proposed decisions (one a lesson) and one accepted, only the three proposed ones show, labelled "Claude's call" / "lesson" with their area. The badge reads 4: the three decisions plus one inbox item.
  ![Decisions to OK in Needs you: a lesson folded open, Not this... note on D-004](shots/TASK-017/190046-t017.png)
- ✓ OK on D-002 wrote `status: accepted` and the History line `you OK'd it`. The section and badge dropped to 2 / 3.
- Not this… on D-004 with a note wrote `status: rejected` and the History line `you turned it down: Use 9600, the receiver can't do more`. It also wrote `events/…-planner-decision-D-004.json` carrying that note.
- OK all (shown only for 2 or more) accepted all three re-proposed decisions, each with a `you OK'd it` line. The section then disappeared.
- `references/tracker.md` has a `planner-decision-<ID>` events row (before `planner-merge-<ID>`) and a closing paragraph on writing proposed decisions (`planner.py decide … --status proposed`).
**To check:** open Needs you while a decision has `status: proposed`. Click it to read it, then try ✓ OK or Not this… and look at the file in `.planner/decisions/`.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 18:56 you pressed Start (in parallel with BUG-008)
- 2026-11-30 18:57 Claude started it in parallel with BUG-008 and the rest of T4, in its own worktree on branch item/TASK-017-claude-s-choices-and-lessons-n
- 2026-11-30 19:01 Claude marked it done on branch item/TASK-017-claude-s-choices-and-lessons-n (worked in parallel, in its own worktree); waiting for you to review
- 2026-11-30 19:03 you verified it
- 2026-11-30 22:42 Claude merged the branch into main and deleted it and its worktree (resolved a conflict in tracker.html where needed)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T4 → M1; area → other (it was in T4)
