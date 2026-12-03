---
id: FEAT-022
type: feature
title: Drop milestones: work is grouped by area, big features become parent items
status: verified
source: you
created: 2026-12-02
round: FEAT-022-plan.html
area: features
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

## Summary
- Planning no longer uses milestones. Approving a big feature's plan (`plan-feature --split`) makes it a parent item in its area, with each build line as a planned child task. A new project's first plan (`seed --plan`) does the same for each big piece of work. `plan-change` is retired.
- The roadmap shows each area with its open work. A parent appears once, with a progress bar, and its tasks are folded under it. M1, M2 and the old plan changes show only in a folded History box at the bottom. The Links field no longer offers milestones, and a project with no milestones loads fine.
- Plan pages tag a parent ticket "parent · N tasks" and group "Where they land" by area. The milestone tags and the milestone diff are gone.
- The docs describe only areas and parent items. Old milestones and plan changes are described as read-only history.

## Evidence
- A fresh project with `init` then `seed --plan` (3 areas, 3 pieces): 2 parents and 4 planned tasks, no milestones folder. A rerun adds nothing.
- `plan-feature --split` on an inbox feature: it becomes a parent with 2 child tasks in its area. A rerun keeps it as is.
- `--milestone` is rejected as an unknown option, and `plan-change` prints its retired message.
- The Tracker on a copy of this project's data plus a test parent with 3 tasks: the parent appears once, with its tasks under it; M1, M2 and PC-001…006 only under History; 0 script errors.
- The FEAT-022, FEAT-016 and first project plan pages rebuilt with the new round.html: 0 script errors. A parent ticket shows "parent · 3 tasks" and no diff.

**To check:** open the roadmap. Each area should show its open work, and M1/M2 should appear only under History at the bottom.

## History
- 2026-12-02 20:39 made from your answer in FEAT-019's round 3 ("two items"); in the inbox
- 2026-12-02 20:57 you pressed Propose a fix on this feature; as you decided in BUG-032 (features get a plan), Claude drafted the plan page FEAT-022-plan straight away, no questions
- 2026-12-02 21:02 planned through round FEAT-022-plan.html (you approved the plan): area features, 6 build line(s) as its checklist; no milestone change
- 2026-12-02 21:03 you pressed Start (in parallel with FEAT-019)
- 2026-12-02 21:03 you asked for it in parallel with FEAT-019; Claude started it in its own worktree on item/FEAT-022-drop-milestones-work-is-groupe
- 2026-12-02 22:27 Claude built it (in its worktree); done, waiting for your review. Merge after FEAT-019, before FEAT-021
- 2026-12-03 05:53 you verified it
- 2026-12-03 05:53 merged to main by Claude (you pressed Merge & done)
