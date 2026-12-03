---
id: TASK-028
type: task
title: Context meter in the status strip
status: verified
links: M1
part_of: FEAT-010
source: PC-001
created: 2026-12-01
seed: plan:T6:Context meter in the status strip (FEAT-010): amber "wrap up soon" at 75%, red "wrap up now" at 85%; Wrap up is suggested between tasks when nothing runs
branch: item/TASK-028-context-meter-in-the-status-st
worktree: D:\claude\planning_skill-worktrees\TASK-028
area: other
---

## What it is
Context meter in the status strip (FEAT-010): amber "wrap up soon" at 75%, red "wrap up now" at 85%; Wrap up is suggested between tasks when nothing runs.

From PC-001's rounds (feature FEAT-010):
- Round 1, Q1: "Wrap up, then you /clear" (my pick), with your note "and add warn, leave fresh to look into more later": so the Wrap up button and the context meter, and a fresh session per task only as a later idea.
- Round 1, Q2: when you press the button, suggested when my context is getting full, and between tasks when nothing is running.
- Round 2, Q1: if tasks are running, they finish first and no new task starts.
- Round 2, Q3: it worked when "after /clear, the new session picks up the queue by itself, the strip says connected, and nothing I'd started is lost". That's T6's first "done when".

## Summary
- The status strip now shows how full my context is, after the usage %: grey below 75%, amber "wrap up soon" from 75%, red "wrap up now" from 85%.
- From 75% a small Wrap up button sits next to it. When nothing is running its tip says it's a good moment; otherwise that running tasks finish first. The click itself is TASK-027's, so until that merges it does nothing.
- The status line (`planner.py usage`) saves the context % next to the usage % and adds "context N%" to its terminal line.
- The meter only shows while a session is connected.

## Evidence
- `planner.py usage` saves the context %: piping `{"rate_limits":{"five_hour":{"used_percentage":42,...}},"context_window":{"used_percentage":78.4,...}}` printed `5h 42% · context 78%` and wrote `"context": {"pct": 78.4}` to `status/usage.json`; with only `remaining_percentage: 10` it saved 90; with the percentages missing or null, non-JSON or empty input, it saved no context and exited 0 (tested in a scratch repo, not this one).
- Strip at 50% (listening): "context 50%" in grey, no Wrap up button.
- Strip at 78% with nothing running: amber "context 78% · wrap up soon" and a Wrap up button (`data-wrapup`) titled "Nothing is running: a good moment to wrap up, then type /clear".
  ![Context 78%: amber 'wrap up soon' with a Wrap up button, nothing running](shots/TASK-028/083906-listening.png)
- Strip at 90% while a task runs: red "context 90% · wrap up now" and a red Wrap up button titled "Running tasks finish first and no new task starts; then Claude wraps up and you type /clear". 85% exactly turns red too; 78% while working stays amber.
  ![Context 90% while a task runs: red 'wrap up now'](shots/TASK-028/083906-working.png)
- With no session connected, or no context % saved, the meter and button don't show; the usage % still does.
- A new number from the status line redraws the strip by itself: 50% then 80% went from grey to amber with the button, without reloading.
- `references/tracker.md` has a paragraph on it after the usage paragraph; `examples/msgdef/.planner/planner.html` is the new page. Commit 6006a8b on item/TASK-028-context-meter-in-the-status-st.

**To check:** after merging, open the Tracker while a session runs and look at the right end of the strip: "context N%" appears once the status line has run after a reply. To see the colours, wait for a long session, or write `{"context": {"pct": 80}, "at": 0}` to `.planner/status/usage.json` by hand.

## History
- 2026-12-01 08:32 created from plan change PC-001 (you approved it)
- 2026-12-01 08:34 you pressed Start
- 2026-12-01 08:34 queued after TASK-027 (Claude is working on TASK-027)
- 2026-12-01 08:34 you started it now, in parallel with TASK-027
- 2026-12-01 08:35 Claude started it on branch item/TASK-028-context-meter-in-the-status-st, in parallel with TASK-027 (own worktree, a helper builds it)
- 2026-12-01 08:39 Claude marked it done on branch item/TASK-028-context-meter-in-the-status-st (worked in parallel, in its own worktree); waiting for you to review
- 2026-12-01 16:52 you verified it
- 2026-12-01 16:55 Claude merged it into main (with FEAT-010's other task); worktree and branch removed
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T6 → M1; area → other (it was in T6)
