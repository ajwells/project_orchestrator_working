---
id: TASK-010
type: task
title: Queue + session-start prompt when Claude isn't running
status: planned
links: T2
source: plan
created: 2026-11-29
seed: plan:T2:Queue + session-start prompt when Claude isn't running
rank: 10
---

## What it is
When no Claude session is running, the buttons you press are saved in `.planner/queue`. A session-start hook shows them when the next session opens, so nothing you asked for is lost.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 07:45 you merged FEAT-001 (“Claude's heartbeat for more than one project at a time”) into this
- 2026-11-30 07:52 you pressed Start (queued after TASK-024)
- 2026-11-30 08:44 Claude queued it after TASK-024: it starts once you verify TASK-024 (that merges its branch, so this builds on it)
