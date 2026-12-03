---
id: FEAT-022
type: feature
title: Drop milestones: work is grouped by area, big features become parent items
status: doing
source: you
created: 2026-12-02
round: FEAT-022-plan.html
area: features
rank: 2
branch: item/FEAT-022-drop-milestones-work-is-groupe
worktree: D:\claude\planning_skill-worktrees\FEAT-022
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

## What gets built
From round FEAT-022-plan.html:
- [ ] planner.py: plan-feature writes a big feature as a parent (status: split) with its tasks as child items (part_of:), in its area; no command asks for or writes a milestone (seed, plan-feature, the session summary); plan-change is retired
- [ ] A new project's first plan (seed) writes parent items per big piece of work instead of milestones T0…
- [ ] The Tracker: the roadmap shows areas, each parent with its progress and its tasks folded under it (D-131); milestones M1/M2 and old plan changes only under History; the item's Links field no longer offers milestones
- [ ] The plan page (round.html): tickets show a parent with its tasks; the milestone-file diff is gone
- [ ] The docs (SKILL.md, tracker.md, rounds.md) describe areas and parent items only
- [ ] Done when: no planning command asks for or writes a milestone; the Tracker shows areas with M1/M2 only under History; the docs describe areas and parent items only; a big feature's plan approves into a parent with tasks; a new project's first build works without milestones

## History
- 2026-12-02 20:39 made from your answer in FEAT-019's round 3 ("two items"); in the inbox
- 2026-12-02 20:57 you pressed Propose a fix on this feature; as you decided in BUG-032 (features get a plan), Claude drafted the plan page FEAT-022-plan straight away, no questions
- 2026-12-02 21:02 planned through round FEAT-022-plan.html (you approved the plan): area features, 6 build line(s) as its checklist; no milestone change
- 2026-12-02 21:03 you pressed Start (in parallel with FEAT-019)
- 2026-12-02 21:03 you asked for it in parallel with FEAT-019; Claude started it in its own worktree on item/FEAT-022-drop-milestones-work-is-groupe
