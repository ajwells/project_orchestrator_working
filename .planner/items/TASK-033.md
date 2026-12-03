---
id: TASK-033
type: task
title: remove the board page its not currently useful
status: planned
source: you
created: 2026-12-02
suggest_area: other
suggest_priority: low
suggest_why: The Board is one of the five views beside the roadmap (Roadmap, Needs you, Board, Requirements, Activity); removing it is a small cleanup of the Tracker and nothing else depends on it, so it's low. It overlaps FEAT-022, which is reworking the roadmap right now, so it's best done after FEAT-022 merges.
approved: Proposed fix · 2026-12-02 21:08
queued: after FEAT-019, FEAT-021, FEAT-022
rank: 1
---

## Proposed fix · 2026-12-02 21:08
- Remove the **Board** view: its button beside the roadmap, `board()`, and its styles in tracker.html. Requirements and Activity stay.
- Nothing is lost: later items already show in the roadmap's Later section, planned order is dragged on the roadmap, and status changes through the item page's buttons.
- A saved view of "board" opens the roadmap instead. The docs' mention of the Board view goes.
- Tested headless: the four views render, a saved "board" view falls back to the roadmap, 0 script errors.
- Build it after FEAT-022 merges: FEAT-022 is changing the roadmap right now.

## History
- 2026-12-02 21:06 created by you (quick-add)
- 2026-12-02 21:06 Claude triaged it: suggests Everything else, low (after FEAT-022)
- 2026-12-02 21:08 Claude proposed a fix (Proposed fix · 2026-12-02 21:08)
- 2026-12-02 21:08 you approved Claude's fix (Proposed fix · 2026-12-02 21:08) and it's queued after FEAT-019, FEAT-021, FEAT-022
