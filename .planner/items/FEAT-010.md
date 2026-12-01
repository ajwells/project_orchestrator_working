---
id: FEAT-010
type: feature
title: clear claude context
status: doing
round: FEAT-010-discover-3.html
suggest_links: T6
suggest_priority: medium
suggest_why: A long session fills my context, and when it compacts I lose detail; a fresh one starts clean. What the page can do is limited: a web page can't type /clear or /compact into the terminal, and a session can't clear its own context. What already helps: the SessionStart hook means a new session reads what's in progress and queued, and the queue keeps your button presses while no session is listening. Worth deciding what you want the button to do before anything is proposed.
source: you
created: 2026-12-01
links: T6
tasks: TASK-027, TASK-028
---

## Progress
- **Now:** built through its two tasks, TASK-027 (Wrap up, then /clear) and TASK-028 (the context meter), running in parallel
- **Next:** when both are done, check the feature works end to end (T6's "done when") and mark it done
- **Blocked on:** TASK-027 and TASK-028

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
