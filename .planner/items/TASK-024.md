---
id: TASK-024
type: task
title: Test folder mode (no server) with a real folder picker
status: doing
source: Claude
created: 2026-11-29
links: T0
priority: high
branch: item/TASK-024-folder-mode
---

## Details
- Decision 1 is browser first, but folder mode has only been checked in code: headless Edge can't click the folder picker.
- Open `.planner/planner.html` in Chrome or Edge, pick the folder, quick-add, reload, reconnect.

## Progress
- **Now:** reading the folder-mode code and testing it with a stand-in folder in a headless browser
- **Next:** list what only a real folder picker can prove, for you to try
- **Blocked on:** nothing yet

## History
- 2026-11-29 21:31 created by Claude
- 2026-11-30 07:38 you accepted Claude's triage: links → T0, priority → high
- 2026-11-30 07:48 you pressed Start
- 2026-11-30 08:24 Claude started it on branch item/TASK-024-folder-mode
