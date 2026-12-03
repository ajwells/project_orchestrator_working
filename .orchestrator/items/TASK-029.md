---
id: TASK-029
type: task
title: Usage and context as bars in the status strip
status: verified
links: M1
part_of: FEAT-012
source: PC-002
created: 2026-12-01
branch: item/TASK-029-usage-context-bars
seed: plan:T6:Usage and context as bars in the status strip (FEAT-012): 5h, wk and ctx as three tiny bars at the right of the strip; each turns amber on its own (usage 80%, context 75%, red 85%) and only then shows its % plus the reset time (usage) or 'wrap up soon / now' (context), otherwise the numbers are in the tooltip; Wrap up always sits next to the ctx bar; the 'limit reached' strip and 'waits for the limit' stay as they are
area: other
---

## What it is
The status strip shows three tiny bars at its right: **5h** and **wk** (the usage limits) and **ctx** (how full Claude's context is). Today it shows one usage number (the higher one) and a text context meter. Each bar is grey until it gets close, then turns amber on its own: usage from 80%, context from 75%, and context red from 85%. Only then does it show its number, with the reset time for usage or "wrap up soon / now" for context. Below that, the numbers are in the tooltip. Wrap up always sits next to the ctx bar instead of moving from left to right at 75%.

What stays the same: the "limit reached" strip, "waits for the limit" in Up next, and how the numbers are collected (`usage.json`, page change only).

From PC-002's rounds (feature FEAT-012):
- Round 1: two tiny bars; each turns amber on its own from 80%; reset time next to it once amber.
- Round 2: the percentage shows only once amber; the context meter becomes a third bar, keeping its words and Wrap up button.
- Round 3: the ctx bar shows its number once amber (75%), like the usage bars.
- Round 4: Wrap up always next to the ctx bar.

## Why
So you can see the weekly limit coming even while the 5-hour one is low (today only the higher number shows), and so Wrap up stays in one place.

## Summary
- The strip now shows three tiny bars at its right, **5h**, **wk** and **ctx**, in place of the single higher usage number and the text context meter.
- Each bar turns amber on its own: usage from 80%, context from 75% (red from 85%). Only then does it show its % with the reset time, or "wrap up soon / now". The tooltip always has the exact numbers.
- Wrap up always sits right after the ctx bar while I'm connected (plain, then amber or red). It no longer starts on the left and jumps right at 75%. It's hidden while a wrap-up is asked or under way, when the strip has Cancel instead.
- Unchanged: the "limit reached" strip, "waits for the limit", and how the numbers are collected.

## Evidence
- **Nine strip states, rendered headless from a test page with a fake `.planner`** (`scratchpad/task-029/make_t029.py`). No script errors in any of them.
  - All low (5h 62, wk 31, ctx 40): three grey bars, no numbers, a plain Wrap up right after the ctx bar. The tooltips read "5-hour usage 62% · resets 19:29 / as of … / turns amber from 80%", and the same for weekly and context.
    ![grey](shots/TASK-029/173025-grey.png)
  - 5h 84%: only 5h is amber, "5h 84% · resets 19:29". wk and ctx stay grey.
  - **Weekly close while the 5-hour is low** (5h 30, wk 86, ctx 78): "wk 86% · resets Thu 19:29" in amber and 5h grey, so you see the weekly limit without hovering. ctx is amber "78% · wrap up soon" with the amber Wrap up after it.
    ![wk amber](shots/TASK-029/173025-wk-amber.png)
  - ctx 90%: red "ctx 90% · wrap up now" with the red Wrap up.
    ![ctx red](shots/TASK-029/173025-ctx-red.png)
  - No context number yet (early in a session): 5h and wk bars, with Wrap up still at the right.
  - Not connected: 5h and wk bars only. No ctx bar and no Wrap up, as before.
  - The 5-hour limit is reached (100%): the "Claude reached the usage limit · back at 19:29" strip still shows, with "5h 100% · resets 19:29".
  - A window whose reset time has passed is left out (only wk and ctx), as before.
- **Wrap up is in one place only:** in every connected state there is exactly one Wrap up button, and it comes right after a bar. The old one on the left is gone.
- **During a wrap-up** ("Wrapping up · finishing TASK-500 first"): no Wrap up button, only Cancel.
  ![wrapping](shots/TASK-029/173025-wrapping.png)
- **Not from this task:** in the wrap-up state the strip's long text wraps onto two lines. Main does the same, and there it also shows a Wrap up button during the wrap-up. This task makes it a little narrower but doesn't fix the wrapping. File it if it bothers you.
  ![main, for comparison](shots/TASK-029/173025-main-wrapping.png)
- **To check:** open the Tracker after the merge and hover each bar. The numbers come from your real `usage.json`: 5h 24%, wk 47% and context 25% at the last update, so all three should be grey.

## History
- 2026-12-01 17:24 created from plan change PC-002 (you approved it)
- 2026-12-01 17:46 Claude filled in What it is and Why from all four rounds
- 2026-12-01 17:27 you pressed Start
- 2026-12-01 17:48 Claude started it on item/TASK-029-usage-context-bars
- 2026-12-01 18:02 Claude finished it on its branch; waiting for your review
- 2026-12-01 17:36 you verified it
- 2026-12-01 18:10 Claude merged item/TASK-029-usage-context-bars into main and deleted the branch; page copied to .planner/planner.html
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T6 → M1; area → other (it was in T6)
