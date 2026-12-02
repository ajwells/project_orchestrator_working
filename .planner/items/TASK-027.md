---
id: TASK-027
type: task
title: Wrap up, then /clear
status: verified
links: M1
part_of: FEAT-010
source: PC-001
created: 2026-12-01
seed: plan:T6:Wrap up, then /clear (FEAT-010): a Wrap up button; running tasks finish first and no new task starts; Claude writes a progress note on everything in flight; the page then says it's safe to type /clear
branch: item/TASK-027-wrap-up-then-clear
worktree: D:\claude\planning_skill-worktrees\TASK-027
area: other
---

## What it is
Wrap up, then /clear (FEAT-010): a Wrap up button; running tasks finish first and no new task starts; Claude writes a progress note on everything in flight; the page then says it's safe to type /clear.

From PC-001's rounds (feature FEAT-010):
- Round 1, Q1: "Wrap up, then you /clear" (my pick), with your note "and add warn, leave fresh to look into more later": so the Wrap up button and the context meter, and a fresh session per task only as a later idea.
- Round 1, Q2: when you press the button, suggested when my context is getting full, and between tasks when nothing is running.
- Round 2, Q1: if tasks are running, they finish first and no new task starts.
- Round 2, Q3: it worked when "after /clear, the new session picks up the queue by itself, the strip says connected, and nothing I'd started is lost". That's T6's first "done when".

## Summary
- **The button:** the status strip has a **Wrap up** button while a session is connected. Pressing it, after a confirm, asks me to get ready for `/clear`.
- **What the strip shows:**
  - "Wrapping up · finishing TASK-x first. No new task starts…", with a Cancel button;
  - then "writing progress notes";
  - then a green **"Ready for /clear · type /clear in the terminal"**.
- **What I do on Wrap up:** the steps are now in the reference.
  - Let running tasks finish or reach a safe point, queuing any new start as `after wrap-up`.
  - Write a Progress note on everything in flight and commit.
  - Stop the waiter, so your presses wait in the queue, and say it's safe.
- **The next session:** its start-up hook says the last session wrapped up, clears the "Ready for /clear" state and lists the queue, starting with what waited for it.

## Evidence
- **The page, in folder mode** (`scratchpad/task-027/make_t027.py`):
  - While working: Wrap up button shown.
  - After pressing it: "Wrap up asked…" with Cancel; a `planner-wrapup-project` request is written.
  - `finishing`: "Wrapping up · finishing TASK-500 first. No new task starts; anything you start waits for the next session", with Cancel.
    ![finishing](shots/TASK-027/083958-finishing.png)
  - `notes`: "writing progress notes on everything in flight".
  - `ready`: green "Ready for /clear · type /clear in the terminal…", no Cancel.
    ![ready](shots/TASK-027/083958-ready.png)
  - Cancel: a second request with `note: cancel` is written.
  - Wrap-up cleared: back to "connected · listening", with the button. No script errors.
- **`serve_board.py wrapup`:** each `--state` (finishing, notes, ready) is saved in `status/claude.json` with its message and time, and `--state off` removes it. (scratch `.planner`)
- **`planner.py session-start` after a wrap-up:** it prints "The last session wrapped up for /clear (ready at …)" with how to pick up, and lists `TASK-001 … (after wrap-up)` under Up next. It removes `wrapup` (and `waiting`) from `claude.json`.
- **Not yet checked live:** a real Wrap up → /clear → new session round trip. That needs you to press it and type /clear, so it's left for when you try it. Whether Claude Code keeps the page server running through /clear isn't known. If it doesn't, the page says "server offline" until the new session starts it, as its start-up hook tells it to.
- **Works with TASK-028 (the context meter), on its branch:** its amber/red "Wrap up" suggestion uses the same `data-wrapup` button, so once both are merged, pressing it does the same thing. When the suggestion shows, the plain button hides. After /clear the meter keeps the old context % until the new session's first reply, as TASK-028's helper noted; `session-start` doesn't clear it. That's a small follow-up if you want it.
- **To check:** press **Wrap up** in the strip while I'm idle. I should walk through the stages and say it's safe to /clear; then type `/clear` and see the new session pick up.

## History
- 2026-12-01 08:32 created from plan change PC-001 (you approved it)
- 2026-12-01 08:34 you pressed Start
- 2026-12-01 08:34 Claude started it on branch item/TASK-027-wrap-up-then-clear
- 2026-12-01 08:40 Claude marked it done on branch item/TASK-027-wrap-up-then-clear; waiting for you to review
- 2026-12-01 16:52 you verified it
- 2026-12-01 16:55 Claude merged it into main (with FEAT-010's other task); worktree and branch removed
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T6 → M1; area → other (it was in T6)
