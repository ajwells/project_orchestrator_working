---
id: FEAT-016
type: feature
title: Areas that never close, milestones that close once
status: verified
source: you
round: FEAT-016-plan.html
created: 2026-12-02
suggest_links: M1
suggest_priority: medium
suggest_type: feature
suggest_why: It changes how the whole plan is shaped (the roadmap, triage's links, seed and plan-change), so it's big and will likely split into parts. It sits closest to T5's plan-change flow until the round decides where it lives, possibly as a new milestone. Medium because it's friction rather than a break: small work keeps reopening closed milestones (FEAT-013 → T3, BUG-023 → T5), but nothing fails.
links: M2
tasks: TASK-030, TASK-031, TASK-032
area: features
---

## What it is
Split the two jobs milestones do now. **Areas** are the stable parts of the product: they never close, and every item links to one. **Milestones** are goals with an end and a "Done when": they hold only big work, and they close once and stay closed. Plan changes then happen only at milestone level. From your Ask Claude chat (2026-12-01 22:13–22:15): "is there a better way of planning milestones?"

Open questions for the discovery round: what the areas are, whether T0–T6 become one closed "first build" milestone or stay as they are, and how the roadmap, triage, `seed` and `plan-change` change.

## History
- 2026-12-02 08:01 created by Claude at your request, from the Ask Claude chat
- 2026-12-02 08:04 Claude made discovery round FEAT-016-discover (you pressed Run a discovery round)
- 2026-12-02 08:09 you answered round 1 (Keep asking); Claude made round FEAT-016-discover-2
- 2026-12-02 08:13 you answered round 2 (no next step picked); Claude made a short round FEAT-016-discover-3 (IDs), then the plan
- 2026-12-02 08:17 you answered round 3 (Propose the plan); Claude made the plan page FEAT-016-plan (new milestone M2, 3 tasks)
- 2026-12-02 08:18 split into tasks through PC-006 (you approved it): links M2, tasks TASK-030, TASK-031, TASK-032
- 2026-12-02 08:33 all its tasks verified (TASK-030, TASK-031, TASK-032)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): suggest_links T5 → M1; area → features (triage suggested T5)
