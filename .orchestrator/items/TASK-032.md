---
id: TASK-032
type: task
title: Planning commands use areas
status: verified
links: M2
part_of: FEAT-016
source: PC-006
created: 2026-12-02
seed: plan:M2:Planning commands use areas (FEAT-016): seed, plan-feature, plan-change and the session summary work with areas; T0–T6 become one closed milestone M1 First build (their names kept inside it) and every existing item is given an area
branch: item/TASK-032-planning-commands-use-areas
worktree: D:\claude\planning_skill-worktrees\TASK-032
base: main
area: other
---

## What it is
Planning commands use areas (FEAT-016): seed, plan-feature, plan-change and the session summary work with areas; T0–T6 become one closed milestone M1 First build (their names kept inside it) and every existing item is given an area.

From PC-006's rounds (feature FEAT-016):
- Round 1, Q1: T0–T6 become one closed milestone, and their names seed the areas. Q3: the current milestone on top, the areas below. Q4: all 5 Done when lines.
- Round 2: they're called Areas (Q1), a fifth area "Everything else" (Q2), and a new milestone with 3 tasks (Q3).
- Round 3: M IDs (M1 First build, M2) (Q1), and items name their area with a short word (Q2).

## Summary
- Planning commands now work with areas: `plan-feature --area <word>` plans small work in an area with no milestone (a closed milestone is refused), `plan-change --apply` gives the tasks and backlog items it makes the feature's area, and `seed` gives every new item an area and skips closed milestones.
- A new session's summary shows the open milestone (M2) with closed / total, the closed ones on one line ("Closed: M1 First build (T0–T6)") and each area with its open work, instead of seven T counts.
- New one-off `planner.py areas-migrate`: T0–T6 become one closed milestone M1 First build that keeps their names, Done when and What got built; their files move to `milestones/archive/` (the page and seed don't read it); links T* become M1; every item gets an area with a history line. It hasn't been run on the real .planner yet.
- The area for each item: triage's suggestion, else the T milestone it was in (T1 triage, T2 branches, T3 bugs, T5 features, T0/T4/T6 other), else its title, else bugs for a bug, else other. Open work (FEAT-014) drops its T3 link rather than reopening M1.

## Evidence
- `py -m py_compile skill/planner/scripts/planner.py` → no errors (commit 88197f2 on item/TASK-032-planning-commands-use-areas)
- On a scratch copy of .planner: `planner.py areas-migrate --repo . --dry-run` → 83 lines (write M1.md, 7 moves to archive/, one line per item), "dry run: nothing written"; `git status` showed no change
- Same copy, `areas-migrate --repo .` → "83 change(s)", "areas given: triage 9, branches 16, bugs 10, features 15, other 25"; milestones/ holds M1.md, M2.md and archive/T0–T6.md; `grep -L "^area:" items/*.md` → 0 files; no item `links:`/`suggest_links:` still names T0–T6
- Rerun → "nothing to do: already moved", and `git write-tree` was the same before and after (0ee857e…)
- `session-start` before: seven T lines + "M2 … 2/3 closed", areas all "0 open", "no area yet: 69 item(s)"; after: "M2 Areas and milestones: 2/3 closed (current)", "Closed: M1 First build (T0–T6)", then the 5 areas with open counts (e.g. "bugs Bugs + proof: 2 open (1 doing, 1 inbox)")
- `plan-feature --item FEAT-090 --area branches --build "one line"` on a test inbox feature → status planned, `area: branches`, no links, checklist written; rerun → "kept"; `--milestone M1` → "M1 is closed: link the work to an area…"; `--area nope` → "no area nope (areas: …)"; `--milestone M2` alone → old behaviour, plus `area:` from triage's suggest_area
- `plan-change --apply PC-090` (split, new milestone M3, feature with `area: features`) → TASK-033, TASK-034 and backlog FEAT-093 all `area: features`; PC-091 with `area: triage` in its header and a feature without area → TASK-035 and the feature get `area: triage`
- `seed` with M3 carrying `area: bugs` → new task `area: bugs`; without it → `area: other`; nothing seeded from closed M1
- A proposed plan change linking T5 with a diff on milestones/T5.md → links rewritten to M1 and a note printed that its diff targets a folded file
- Tracker page served from the migrated copy loads: M1 First build 29 / 29 closed and folded, M2 open with its 3 tasks, FEAT-014 under "Not on a milestone" with its bugs area
  ![Tracker on the migrated copy](shots/TASK-032/083121-roadmap.png)

**To check:** after merging, the coordinator runs the migration on the real .planner: `py skill/planner/scripts/planner.py areas-migrate --repo . --dry-run`, then without `--dry-run`, and commits .planner.

## History
- 2026-12-02 08:18 created from plan change PC-006 (you approved it)
- 2026-12-02 08:19 you pressed Start
- 2026-12-02 08:20 Claude queued it after TASK-031: you pressed Start on 4 items at once and work goes one at a time
- 2026-12-02 08:22 the task in front (TASK-031) started in parallel; now after TASK-030
- 2026-12-02 08:22 you started it now, in parallel with TASK-030
- 2026-12-02 08:23 Claude started it in parallel (you pressed Start now, in parallel), in its own worktree, stacked on TASK-030 (it needs the areas)
- 2026-12-02 08:25 TASK-030 is merged, so it builds on main now
- 2026-12-02 08:32 Claude finished it: done, waiting for your review
- 2026-12-02 08:33 you verified it
- 2026-12-02 08:33 merged to main by Claude (you pressed Merge & done)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): area → other (nothing more specific)
