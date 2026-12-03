---
id: FEAT-010
type: feature
title: clear claude context
status: verified
round: FEAT-010-discover-3.html
suggest_links: M1
suggest_priority: medium
suggest_why: A long session fills my context, and when it compacts I lose detail; a fresh one starts clean. What the page can do is limited: a web page can't type /clear or /compact into the terminal, and a session can't clear its own context. What already helps: the SessionStart hook means a new session reads what's in progress and queued, and the queue keeps your button presses while no session is listening. Worth deciding what you want the button to do before anything is proposed.
source: you
created: 2026-12-01
links: M1
tasks: TASK-027, TASK-028
area: other
---

## Summary
- FEAT-010 is built by its two tasks, both waiting for your review:
  - **TASK-027:** a Wrap up button and the stages in the strip, ending in "Ready for /clear", and the next session picking up;
  - **TASK-028:** the context meter, amber at 75% and red at 85%, with a Wrap up suggestion.
- Merged together, they work as one: the meter's Wrap up button starts the wrap-up.

## Evidence
- **Merged together:** TASK-027's and TASK-028's branches merge with no conflicts (tried in a temporary worktree, since removed).
- **The suggestion starts the wrap-up:** at 86% the strip shows "context 86% · wrap up now" with one Wrap up button (the plain one hides). Clicking it sends the `planner-wrapup-project` request and the strip says "Wrap up asked…".
  ![TASK-027 and TASK-028 together](shots/FEAT-010/084047-e2e.png)
- **One rough edge:** during a wrap-up, the meter's Wrap up button still shows next to "Wrap up asked…". Pressing it again just repeats the request.
- **Not checked live:** the round trip with a real `/clear` and a new session (see TASK-027's evidence).
- **To check:** merge TASK-027 and TASK-028, then verify this.

## History
- 2026-12-01 07:45 created by you (quick-add)
- 2026-12-01 07:46 Claude suggested triage: links T5, priority medium
- 2026-12-01 07:47 Claude made a discovery round for it: FEAT-010-discover.html (what the button should do, when, and how you'd know it worked)
- 2026-12-01 07:58 you answered the discovery round (wrap up then /clear, plus a context warning; you asked for another round); Claude made round 2: FEAT-010-discover-2.html
- 2026-12-01 08:01 you answered round 2 (finish running tasks, then wrap up; warn around 85%; what 'it worked' means); Claude made round 3: FEAT-010-discover-3.html
- 2026-12-01 08:19 you answered round 3 (amber at 75%, red at 85%; a new milestone T6); Claude proposed plan change PC-001 (a new milestone T6, Sessions), waiting for your approval on the Plan tab
- 2026-12-01 08:20 you approved plan change PC-001; milestone T6 (Sessions) now holds this feature. Claude suggests linking it to T6
- 2026-12-01 08:32 planned through PC-001 (you approved it): links T6, tasks TASK-027, TASK-028, later FEAT-011
- 2026-12-01 08:34 you pressed Start
- 2026-12-01 08:34 queued after TASK-028 (its two tasks come first; when they're done, Claude checks FEAT-010 is covered and marks it done)
- 2026-12-01 08:34 the task in front (TASK-028) started in parallel; now after TASK-027
- 2026-12-01 08:34 you started it now, in parallel with TASK-027
- 2026-12-01 08:35 you started it in parallel; its work is TASK-027 and TASK-028, so Claude isn't building it separately (that would do the same work twice). It's done when both are, after an end-to-end check
- 2026-12-01 08:40 Claude marked it done: its work is TASK-027 and TASK-028 (checked together); waiting for you to review
- 2026-12-01 16:52 you verified it
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T6 → M1; suggest_links T6 → M1; area → other (it was in T6)
