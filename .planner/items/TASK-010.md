---
id: TASK-010
type: task
title: Queue + session-start prompt when Claude isn't running
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T2:Queue + session-start prompt when Claude isn't running
branch: item/TASK-010-queue
area: branches
---

## What it is
When no Claude session is running, the buttons you press are saved in `.planner/queue`. A session-start hook shows them when the next session opens, so nothing you asked for is lost.

## Evidence
- **Queue:** with no session listening, the page's requests go to `.planner/queue/` (server and folder mode). The next session's `wait` hands them over first, oldest first. Once a session is connected they go straight through. Tested on a scratch copy: two requests queued, then delivered on `wait`.
- **The strip counts both kinds of queue:** requests waiting for a session, and tasks you started while Claude was busy (`queued: after X` on the item, so the button reads **Queued · after X**). Your report: "queued tasks indicate starting but the queue number is still 0". Hover the count to see what's in it.
- **Session start:** `planner.py session-start` prints what a new session should know: how to start the server and waiter, what's queued, what's in progress with its progress note, and what waits on you. `planner.py hook --repo .` installs it as a SessionStart hook in `.claude/settings.local.json` (kept out of git, since the command holds this machine's paths). It's installed for this repo, and the hook command was run once to check it.
- `project.md` can name where round pages and feedback live (`pages:`, `feedback:`), so the printed commands match this repo.

**To check:** in a new Claude session in this folder, the first thing it should know is this project, its queue and what's in progress. Then press ✓ Verify (merges the branch) or Reopen.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 07:45 you merged FEAT-001 (“Claude's heartbeat for more than one project at a time”) into this
- 2026-11-30 07:52 you pressed Start (queued after TASK-024)
- 2026-11-30 08:44 Claude queued it after TASK-024: it starts once you verify TASK-024 (that merges its branch, so this builds on it)
- 2026-11-30 09:02 Claude started it on branch item/TASK-010-queue (TASK-024 is merged)
- 2026-11-30 09:20 Claude marked it done on branch item/TASK-010-queue; waiting for you to verify
- 2026-11-30 17:43 you verified it
- 2026-11-30 17:45 Claude merged item/TASK-010-queue into main and deleted the branch
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T2 → M1; area → branches (it was in T2)
