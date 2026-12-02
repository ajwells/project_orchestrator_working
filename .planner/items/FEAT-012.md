---
id: FEAT-012
type: feature
title: show both usage values (weekly and 5 hour)
status: verified
source: you
created: 2026-12-01
round: FEAT-012-discover-4.html
suggest_links: M1
suggest_priority: low
suggest_type: feature
suggest_why: The strip shows only the higher of the two usage limits (usageNow, tracker.html:890, from BUG-011). Both values are already saved in usage.json and listed in its tooltip, so this changes only how the strip shows them. It sits next to the context meter from TASK-028 in T6 (Sessions). Low priority, because the warning that matters (amber from 80%, the limit-reached strip) already works off the higher value. A short discovery round could settle the layout (both always, or the second only when it's close).
links: M1
tasks: TASK-029
area: other
---

## Summary
Built as TASK-029, which you verified and which is merged into main: the strip shows 5h and weekly usage as two small bars, plus a third bar for context, with Wrap up next to it. Nothing else to build here. Press Verify to close the feature.

## History
- 2026-12-01 17:11 created by you (quick-add)
- 2026-12-01 17:15 Claude suggested triage: T6, low
- 2026-12-01 17:20 Claude built the discovery round FEAT-012-discover.html (playback + 3 questions: layout, when it turns amber, reset times)
- 2026-12-01 17:28 round 1 sent (bars; each amber on its own from 80%; reset time once amber; keep asking): Claude built round 2, FEAT-012-discover-2.html (percentages, context meter as a bar?)
- 2026-12-01 17:32 round 2 sent (numbers once amber; context meter becomes a third bar; keep asking): Claude built round 3, FEAT-012-discover-3.html (context bar's number, done when)
- 2026-12-01 17:38 round 3 sent (context bar shows its number once amber; asked whether Wrap up is always available; 'done when' skipped; keep asking): Claude built round 4, FEAT-012-discover-4.html (where Wrap up sits, done when again)
- 2026-12-01 17:42 round 4 sent (Wrap up always next to the ctx bar; propose the plan change): Claude wrote PC-002, waiting on the Plan tab
- 2026-12-01 17:24 planned through PC-002 (you approved it): links T6, tasks TASK-029
- 2026-12-01 17:27 you pressed Start
- 2026-12-01 17:50 its work is TASK-029, which Claude has started; the feature finishes when TASK-029 is verified
- 2026-12-01 17:58 you pressed Start
- 2026-12-01 18:14 Claude didn't start anything: its only task TASK-029 is verified and merged (explained in the chat; see BUG-018)
- 2026-12-01 20:14 you pressed Start
- 2026-12-01 20:14 you pressed Start
- 2026-12-01 20:15 Claude didn't start anything again: TASK-029 is already merged (answered in the chat)
- 2026-12-01 20:22 Claude moved it to review: its only task TASK-029 is verified and merged, so you can Verify it (the planned feature had no Verify button)
- 2026-12-01 20:23 you verified it
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T6 → M1; suggest_links T6 → M1; area → other (it was in T6)
