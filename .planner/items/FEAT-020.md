---
id: FEAT-020
type: feature
title: current task is unselectable in claude status bar if only one task is occuring
status: inbox
source: you
created: 2026-12-02
suggest_area: triage
suggest_priority: low
suggest_type: bug
suggest_why: It's the Claude strip at the top of the Tracker, which goes with Needs you and triage. It's really a bug: with 2+ tasks each one opens on click, with 1 it doesn't. Low: the item is one click away in the Board or Needs you, so it's an inconvenience, not a blocker.
round: FEAT-020-discover.html
---

## Findings
- The strip at the top has two ways of showing Claude at work (`skill/planner/assets/tracker.html`, the `strip()` function, around lines 1709–1718):
  - **2 or more tasks** (BUG-009): "Claude on 2 tasks · …" with **▾ all 2**. Each row in that list is a button carrying the item's ID, so clicking it opens the task.
  - **1 task:** a plain line, "Claude FEAT-018 · rebuilding the round pages", written as text. There's no button and no item ID on it, so clicking does nothing.
- So the ID is shown but isn't a link only in the one-task case. When BUG-009 made the many-task list clickable, the single line was left as it was.
- I'd call it a bug, not a feature: the same thing works with 2 tasks and not with 1. The type is your call.
- No fix made.

## History
- 2026-12-02 18:34 created by you (quick-add)
- 2026-12-02 18:34 Claude triaged it (cause found; no fix made)
- 2026-12-02 18:36 Claude made discovery round 1 (FEAT-020-discover): what's clickable, done-when
