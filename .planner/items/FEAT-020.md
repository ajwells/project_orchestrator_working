---
id: FEAT-020
type: feature
title: current task is unselectable in claude status bar if only one task is occuring
status: doing
source: you
created: 2026-12-02
suggest_area: triage
suggest_priority: low
suggest_type: bug
suggest_why: It's the Claude strip at the top of the Tracker, which goes with Needs you and triage. It's really a bug: with 2+ tasks each one opens on click, with 1 it doesn't. Low: the item is one click away in the Board or Needs you, so it's an inconvenience, not a blocker.
round: FEAT-020-discover.html
approved: Proposed fix · 2026-12-02 18:36
rank: 1
branch: item/FEAT-020-strip-one-task-link
base: item/FEAT-018-no-build-stage
---

## Findings
- The strip at the top has two ways of showing Claude at work (`skill/planner/assets/tracker.html`, the `strip()` function, around lines 1709–1718):
  - **2 or more tasks** (BUG-009): "Claude on 2 tasks · …" with **▾ all 2**. Each row in that list is a button carrying the item's ID, so clicking it opens the task.
  - **1 task:** a plain line, "Claude FEAT-018 · rebuilding the round pages", written as text. There's no button and no item ID on it, so clicking does nothing.
- So the ID is shown but isn't a link only in the one-task case. When BUG-009 made the many-task list clickable, the single line was left as it was.
- I'd call it a bug, not a feature: the same thing works with 2 tasks and not with 1. The type is your call.
- No fix made.

## Proposed fix · 2026-12-02 18:36
- **Where:** one line in `skill/planner/assets/tracker.html`, the one-task case of `strip()` (around line 1717). Plus the copy in `.planner/planner.html`.
- **What changes:** the item ID in "Claude FEAT-018 · rebuilding the round pages" becomes a link-style button, `<button class="lnk" data-item="FEAT-018" title="Open FEAT-018">`. That's the same kind of button the Tracker uses for item links elsewhere (Up next, the Board, chat replies), so clicking it opens the item through the existing handler. The step text after it stays plain text.
- This is Claude's pick in the discovery round (FEAT-020-discover, question 1: "the item ID, as a link"). If you answer that round differently, I'll follow your answer instead.
- **Not changed:** the 2+ task list (BUG-009) works as now. When the strip has no item (Claude working on something that isn't an item), there's no link.
- **Risks:** very small. The strip is redrawn every 2 s, but a button's click is handled at the page level, so a redraw doesn't break it.
- **How I'd test it:** headless, on a scratch copy of the Tracker.
  - Make the status show one task (FEAT-018), click the ID, and check that the FEAT-018 item page opens.
  - With two tasks, check that "▾ all 2" and its rows work as before.
  - With no item, check there's no link.
  - No script errors.

```diff
-      return `<div class="strip live">…<b>Claude</b>&nbsp;${c.item ? esc(c.item) + " · " : ""}${esc(c.step || "working")}…
+      return `<div class="strip live">…<b>Claude</b>&nbsp;${c.item ? `<button class="lnk" data-item="${esc(c.item)}" title="Open ${esc(c.item)}">${esc(c.item)}</button> · ` : ""}${esc(c.step || "working")}…
```

## History
- 2026-12-02 18:34 created by you (quick-add)
- 2026-12-02 18:34 Claude triaged it (cause found; no fix made)
- 2026-12-02 18:36 Claude made discovery round 1 (FEAT-020-discover): what's clickable, done-when
- 2026-12-02 18:36 Claude proposed a fix (you pressed Propose a fix); waiting for Approve & start
- 2026-12-02 20:33 you approved Claude's fix (Proposed fix · 2026-12-02 18:36)
- 2026-12-02 20:34 Claude started it (you approved the fix) on item/FEAT-020-strip-one-task-link, built on FEAT-018 (not merged yet)
