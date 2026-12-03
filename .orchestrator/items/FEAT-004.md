---
id: FEAT-004
type: feature
title: add the ability to see status of claude working on tasks
status: verified
source: you
created: 2026-11-30
suggest_links: M1
suggest_priority: high
suggest_why: Today you only get one line in the strip at the top ("Claude · TASK-015 · <step>"), which is replaced at every step and gone once I finish. This would add a live panel on the task in doing (its steps so far with times, how long it's been running, and what's next or blocked, taken from its Progress note), plus the current step under the task's row on the roadmap. It sits next to FEAT-003 (Stop, Up next), so it could share that pass.
approved: Proposed fix · 2026-11-30 18:09
branch: item/FEAT-004-work-status
base: main
area: branches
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

## Summary
- **A live panel on the task I'm working on**, as in the mockup you OK'd. It's at the top of the task's page and shows:
  - **Claude is working on this**, when it started, how long it's been going and when I last reported;
  - **Now**, my current step;
  - **Steps so far**, a timeline with each step's start time and how long it took;
  - **Next** and **Blocked on** from my Progress note (Blocked on turns red when it isn't "nothing");
  - **■ Stop**.
- **On the roadmap**, each running task shows one line under its row: the current step, the step number and the time so far. Click it to open the panel. With parallel work, each running task has its own line.
- **After 15 minutes with no update**, the dot turns grey and the panel says "No update for N min", so a stuck task is visible.
- **A finished task keeps a "How it went" fold** listing the steps it took and how long each one lasted.

## Evidence
- `serve_board.py progress --item … --step …` now also appends to `status/steps/<ID>.json`. On a scratch copy, four calls, one of them repeated, gave three steps: the repeat was recorded once. `--done` added a done marker, and the next step started a new run.
- Folder-mode test with a task in progress (four steps over 14 minutes, plus an older run): the panel showed "started 18:09 · 14 min · last update 1 min ago", "Now", the four steps with times and durations (3, 6 and 4 min, then now), and Next and Blocked on from the Progress note. The old run was left out (screenshot checked).
- On the roadmap: "Testing worktree add / remove on a scratch repo · step 4 · 14 min" under the task, and a second, stale task in grey: "no update for 40 min".
- A done task's review has "How it went · 3 steps · 38 min" with each step's duration.
- A bug caught in testing: the first version read the step logs before a variable it uses was set, which made the page report "folder unavailable". Fixed and retested.
- The rules now tell me to report each real step and to write the Progress note as `**Now/Next/Blocked on:**` lines.

**To check:** while I work on the next task (BUG-003's merge, or FEAT-006), open that task's page and watch the panel update. The roadmap line under it updates too.

## History
- 2026-11-30 18:06 created by you (quick-add)
- 2026-11-30 18:07 Claude suggested triage: links T2, priority high (next to FEAT-003)
- 2026-11-30 18:08 Claude replied in the chat with a mockup (task panel + roadmap line)
- 2026-11-30 18:09 Claude wrote up the mockup as the proposed fix, as you asked in the chat
- 2026-11-30 18:14 you approved Claude's fix (Proposed fix · 2026-11-30 18:09) and it's queued after FEAT-002
- 2026-11-30 18:14 Claude queued it after BUG-002 (in the order you pressed Start: FEAT-003 and BUG-002 were earlier)
- 2026-11-30 18:20 Claude started it on branch item/FEAT-004-work-status, stacked on BUG-002 (done, not merged yet), building the approved fix
- 2026-11-30 18:25 Claude marked it done on branch item/FEAT-004-work-status; waiting for you to review
- 2026-11-30 18:25 you verified it
- 2026-11-30 18:26 Claude merged item/FEAT-004-work-status into main and deleted the branch
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): suggest_links T2 → M1; area → branches (triage suggested T2)
