---
id: FEAT-022
type: feature
title: Drop milestones: work is grouped by area, big features become parent items
status: inbox
source: you
created: 2026-12-02
suggest_area: features
suggest_priority: high
suggest_type: feature
suggest_why: It changes the planning model (planner.py, the Tracker, the plan page, the docs), which is the features area. High: FEAT-019 (the Plan tab) waits for it.
round: FEAT-022-plan.html
---

## What it is
Remove milestones from the planner. You decided this in FEAT-019's discovery rounds 2 and 3 (D-125 to D-128).
- **Work is grouped by area only.** Areas never close.
- **A big feature's plan, when approved, writes a parent item in its area with its tasks as child items**, instead of a plan change to the milestone files. The parent holds the "Done when", and it closes when its last task is verified.
- **M1, M2 and the old T0–T6 stay as read-only history.** Nothing is deleted.
- **What it touches:** `planner.py` (seed, plan-change, plan-feature, the session summary; about 70 places), the Tracker (the roadmap, the Plan tab, plan changes, item links), the plan page (`round.html`: milestone tickets and the milestone-file diff) and the docs (`tracker.md`, `rounds.md`, `SKILL.md`).

## Done when
- No planning command asks for or writes a milestone
- The Tracker shows areas; M1/M2 only under History
- The docs and SKILL.md describe areas and parent items only
- A big feature's plan approves into a parent item with tasks
- A new project's first build works without milestones

FEAT-019 (the Plan tab) builds on this one.

## History
- 2026-12-02 20:39 made from your answer in FEAT-019's round 3 ("two items"); in the inbox
- 2026-12-02 20:57 you pressed Propose a fix on this feature; as you decided in BUG-032 (features get a plan), Claude drafted the plan page FEAT-022-plan straight away, no questions
