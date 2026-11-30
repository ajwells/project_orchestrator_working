---
id: TASK-024
type: task
title: Test folder mode (no server) with a real folder picker
status: inbox
source: Claude
created: 2026-11-29
suggest_links: T0
suggest_priority: high
suggest_why: Browser-first is the decision you chose, and it's the one path nobody has run. T0 isn't really done until it works.
---

## Details
- Decision 1 is browser first, but folder mode has only been checked in code: headless Edge can't click the folder picker.
- Open `.planner/planner.html` in Chrome or Edge, pick the folder, quick-add, reload, reconnect.

## History
- 2026-11-29 21:31 created by Claude
