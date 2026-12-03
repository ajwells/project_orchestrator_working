---
id: TASK-030
type: task
title: Areas
status: verified
links: M2
part_of: FEAT-016
source: PC-006
created: 2026-12-02
seed: plan:M2:Areas (FEAT-016): area files for triage, branches, bugs, features and other (Triage + Needs you · Starting, branches, merging · Bugs + proof · Features: discovery, plan pages, plan changes · Everything else); each item gets area: <word>, triage suggests one, and the item page and cards show it
branch: item/TASK-030-areas
area: other
---

## What it is
Areas (FEAT-016): area files for triage, branches, bugs, features and other (Triage + Needs you · Starting, branches, merging · Bugs + proof · Features: discovery, plan pages, plan changes · Everything else); each item gets area: <word>, triage suggests one, and the item page and cards show it.

From PC-006's rounds (feature FEAT-016):
- Round 1, Q1: T0–T6 become one closed milestone, and their names seed the areas. Q3: the current milestone on top, the areas below. Q4: all 5 Done when lines.
- Round 2: they're called Areas (Q1), a fifth area "Everything else" (Q2), and a new milestone with 3 tasks (Q3).
- Round 3: M IDs (M1 First build, M2) (Q1), and items name their area with a short word (Q2).

## Summary
- There are now 5 areas, one file each in `.planner/areas/`: triage, branches, bugs, features and other ("Everything else"). Each has a name and a short "What's in it".
- An item names its area with a short word (`area: bugs`). Triage suggests one (`suggest_area`), the inbox card and triage table show it, and **Accept** copies it over like links and priority.
- The edit form has an **Area** menu, and cards show the area as a small tag.
- `planner.py init` makes the `areas/` folder, `failure --area` drafts a test-failure bug with an area suggestion, and `tracker.md` documents all of it. FEAT-017 in your inbox now has an area suggestion (features).

## Evidence
- Headless Chrome on a scratch copy of this project's `.planner`, with a test bug in the inbox suggesting `area: bugs`:
  - The page loaded all 5 areas, in order, with their names.
  - The inbox card's "Claude suggests" showed "area Bugs + proof (bugs)" above links and priority, and the button read **Accept**.
  - The edit form's Area menu listed — and the 5 areas, with "Bugs + proof" preselected from the suggestion.
  - **Accept** wrote `area: bugs`, `links: T3`, `priority: low`, cleared `suggest_area` with the other suggestions, and added the history line "you accepted Claude's triage: area → bugs, links → T3, priority → low".
  - The roadmap card showed the tag `bugs` (tooltip "Area: Bugs + proof").
  - No script errors.
- `planner.py` compiles. `.planner/planner.html` is byte-for-byte the same as `assets/tracker.html`.
- Not in this task: giving every existing item an area, and the roadmap grouped by area. Those are TASK-032 and TASK-031.

**To check:** open FEAT-017 in the inbox. Its suggestion should show the area "Features".

## History
- 2026-12-02 08:18 created from plan change PC-006 (you approved it)
- 2026-12-02 08:19 you pressed Start
- 2026-12-02 08:20 Claude started it on item/TASK-030-areas
- 2026-12-02 08:23 Claude finished it: done, waiting for your review
- 2026-12-02 08:24 you verified it
- 2026-12-02 08:25 merged to main by Claude (you pressed Merge & done)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): area → other (nothing more specific)
