---
id: TASK-013
type: task
title: Verified flow with evidence you accept
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T3:Verified flow with evidence you accept
branch: item/TASK-013-evidence
area: bugs
---

## What it is
Done items carry evidence such as test runs, screenshots and steps to reproduce. Accepting the evidence makes the item verified. Today's ✓ Verify button is the simple first version.

## Summary
- In a review, each evidence point is now a row you can tick: **✓** means you checked it and it holds. Your ticks are saved with the item, so you can review in several sittings. **Accept all** ticks the rest.
- **Not convinced** on a point opens Reopen with that point already quoted, so you only add what's wrong.
- Evidence Claude gathers later (**Gather evidence**, from TASK-012) joins the same list, marked with where it came from.
- Merge & done still works before every point is ticked: the ticks help you review, they don't block you.
- Not in this version: screenshots shown inline. Evidence describes what Claude looked at; images need the page to serve files other than .md and .json.

## Evidence
- Folder-mode test on a stand-in copy of TASK-012 (set back to done): ticking the first point wrote `accepted: 6y2gyh` to the item and showed "1 of 3 accepted"; nothing was added to History for a single tick (only when everything is accepted).
- **Not convinced** on the second point opened the reopen box with `Not convinced by "Rendered the item page with a proposal (screenshot checked): the proposal bar sits under…": ` and the cursor at the end.
- Screenshot checked: the summary, the evidence rows with their checkboxes, "To check:" under the list, then Merge & done and Reopen.
- An edited point loses its tick, because ticks are stored as a short hash of the point's text. The docs tell Claude to rewrite only the points that changed after a reopen.

**To check:** this is the first review with the new list. Tick the points you believe, press **Not convinced** on one to see the quote (then Cancel), and finish with **✓ Merge & done**.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 17:44 you pressed Start (queued after TASK-011)
- 2026-11-30 17:49 Claude queued it after TASK-012: one task at a time, in the order you pressed Start
- 2026-11-30 17:52 Claude started it on branch item/TASK-013-evidence (TASK-012 is merged)
- 2026-11-30 17:54 Claude marked it done on branch item/TASK-013-evidence; waiting for you to review
- 2026-11-30 17:56 you verified it
- 2026-11-30 17:56 Claude merged item/TASK-013-evidence into main and deleted the branch
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T3 → M1; area → bugs (it was in T3)
