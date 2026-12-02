---
id: TASK-008
type: task
title: Seeding from plan milestones and TODO / FIXME
links: M1
source: plan
created: 2026-11-29
seed: plan:T1:Seeding from plan milestones and TODO / FIXME
status: verified
area: triage
---

## What it is
`planner.py seed` turns each milestone's "What gets built" into planned tasks and real TODO / FIXME comments into inbox items. Rerunning it adds nothing twice.

## Evidence
- `planner.py seed`: milestones' builds -> planned tasks, real TODO / FIXME comments -> inbox; safe to rerun (this repo: 23 planned, 0 TODOs)

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-29 21:32 Claude marked it done; waiting for you to verify
- 2026-11-30 07:34 you verified it
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T1 → M1; area → triage (it was in T1)
