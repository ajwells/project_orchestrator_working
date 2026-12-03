---
id: TASK-011
type: task
title: Item page with summary-first review and Merge & done
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T2:Item page with summary-first review and Merge & done
branch: item/TASK-011-item-page
area: branches
---

## What it is
When Claude finishes an item, its page shows a short summary first (what changed, why, the evidence), then the diff, with **Merge & done** to merge the branch or **Reopen** to send it back.

## Summary
- A finished item's page now opens with **Ready for your review**: Claude's summary of what changed and why, then the buttons.
- Under it, **What changed**: the branch's commits and its diff, one fold per file with added and removed lines coloured.
- The button reads **✓ Merge & done** when the item has a branch (here and in Needs you). It merges the branch into main, just as Verify did.
- History moves into a fold at the bottom, so the review isn't buried under it.

## Evidence
- `planner.py review --repo . --item TASK-011` wrote `.planner/review/TASK-011.md` from this branch (5 files, +227 −25); this page shows that file.
- Rendered headless in folder mode with the real item and review files: summary card, buttons, the diff for 5 files, and the History fold all show (light and dark).
- The skill's docs now say: when an item is done, write `## Summary` and `## Evidence`, then run `planner.py review`.

**To check:** open TASK-011 from Needs you. You should see the summary first and the diff below it. Then press **✓ Merge & done**, or Reopen with a note.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 07:52 you pressed Start (queued after TASK-024)
- 2026-11-30 08:46 Claude queued it after TASK-024 and TASK-010: one task at a time, in the order you pressed Start
- 2026-11-30 17:43 you pressed Start
- 2026-11-30 17:46 Claude started it on branch item/TASK-011-item-page (TASK-010 is merged)
- 2026-11-30 17:46 Claude marked it done on branch item/TASK-011-item-page; waiting for you to review
- 2026-11-30 17:46 you verified it
- 2026-11-30 17:48 Claude merged item/TASK-011-item-page into main and deleted the branch (with two small fixes made after your verify: the summary now comes before the fields, and a false "diff cut short" note is gone)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T2 → M1; area → branches (it was in T2)
