---
id: TASK-002
type: task
title: Server: items API that reads and writes item files
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T0:Server: items API that reads and writes item files
area: other
---

## What it is
The local server reads and writes those files for the page (only `.md` / `.json`, only inside `.planner`), so you change items by clicking instead of editing files.

## Evidence
- `serve --planner` serves /__fs/list, read, write; path-escape and non-.md writes refused (tested)

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-29 21:31 Claude marked it done; waiting for you to verify
- 2026-11-30 07:33 you verified it
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T0 → M1; area → other (it was in T0)
