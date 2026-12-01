---
id: FEAT-004
type: feature
title: add the ability to see status of claude working on tasks
status: doing
source: you
created: 2026-11-30
suggest_links: T2
suggest_priority: high
suggest_why: Today you only get one line in the strip at the top ("Claude · TASK-015 · <step>"), which is replaced at every step and gone once I finish. This would add a live panel on the task in doing (its steps so far with times, how long it's been running, and what's next or blocked, taken from its Progress note), plus the current step under the task's row on the roadmap. It sits next to FEAT-003 (Stop, Up next), so it could share that pass.
approved: Proposed fix · 2026-11-30 18:09
rank: 29
branch: item/FEAT-004-work-status
base: item/BUG-002-row-overflow
---

## Proposed fix · 2026-11-30 18:09
The mockup you OK'd in this task's chat (2026-11-30), built as follows:
- **Live panel on the task in progress**, at the top of its page: a pulsing dot, "Claude is working on this", when it started, how long it's been going and when I last reported. Under that, **Now** (the current step), a **Steps so far** timeline with each step's start time and duration, then **Next** and **Blocked on** (red unless it's "nothing"). It also holds **■ Stop** once FEAT-003 adds it. After 15 minutes with no update, the dot turns grey and the panel says "no update for 15 min".
- **One line on the roadmap** under each task in progress: the current step, which step it is, and the time so far. Clicking it opens the task's panel. With parallel work (TASK-022), each running task gets its own line.
- **Where the steps come from:** every `serve_board.py progress --item <ID> --step …` call also appends the step to `.planner/status/steps/<ID>.json`, so the timeline stays with the task after I finish. Next and Blocked on are read from the task's existing `## Progress` note.
- Files: `scripts/serve_board.py` (step log), `assets/tracker.html` (panel, roadmap line), `references/tracker.md`.

**Why this way:** it builds on what I already report (the progress command and the Progress note), so there's nothing new for me to remember, and the record survives the end of the task.

**Risks:** small. The step log grows by one line per step, a few KB per task. If I forget to report, the panel shows a stale step, which the grey "no update" state makes visible.

**How I'd test it:** a folder-mode run with a stand-in step log of five steps: check the timeline, the durations, the grey state after 15 minutes, and the roadmap line. Then a real task of mine, watched in the page while I work.

## History
- 2026-11-30 18:06 created by you (quick-add)
- 2026-11-30 18:07 Claude suggested triage: links T2, priority high (next to FEAT-003)
- 2026-11-30 18:08 Claude replied in the chat with a mockup (task panel + roadmap line)
- 2026-11-30 18:09 Claude wrote up the mockup as the proposed fix, as you asked in the chat
- 2026-11-30 18:14 you approved Claude's fix (Proposed fix · 2026-11-30 18:09) and it's queued after FEAT-002
- 2026-11-30 18:14 Claude queued it after BUG-002 (in the order you pressed Start: FEAT-003 and BUG-002 were earlier)
- 2026-11-30 18:20 Claude started it on branch item/FEAT-004-work-status, stacked on BUG-002 (done, not merged yet), building the approved fix
