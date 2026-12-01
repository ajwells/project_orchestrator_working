---
id: FEAT-006
type: feature
title: if claude is using a visual verification it should show it during the validation
status: doing
source: you
created: 2026-11-30
suggest_links: T3
suggest_priority: medium
suggest_why: Most of my checks are visual (headless screenshots of the page), but today you only read my description of them in Evidence; the pictures stay in my scratch folder. T3 (Bugs and proof) is about evidence you can trust, and TASK-013 noted that inline screenshots were left out. Related to FEAT-004 (the live panel, in progress now), which is where it would show during the work.
approved: Proposed fix · 2026-11-30 18:24
rank: 24
branch: item/FEAT-006-screenshots
---

## Proposed fix · 2026-11-30 18:24
- **I save every screenshot I check into the task.** A new command, `serve_board.py shot --planner .planner --item <ID> --file x.png --caption "what this shows"`, copies the picture to `.planner/shots/<ID>/` and adds it to the task's step log (FEAT-004's timeline) at the moment I take it.
- **You see them while I work.** The live panel on the task's page (FEAT-004) shows each screenshot as a thumbnail next to the step it belongs to, with its caption. Click it for full size. New ones appear by themselves, so you watch the check as it happens.
- **They stay as evidence.** When the task is done, an Evidence point can name its screenshot (`![caption](shots/<ID>/x.png)`), and the review shows the picture inline, so **✓** means you saw it too. "How it went" keeps the thumbnails as well.
- **What the page needs:** today the page can only read `.md` and `.json` files from `.planner`. Both the server and the folder mode would also read `.png` files from `shots/`, and nothing else new. The page only reads them; only my command writes them.
- Files: `scripts/serve_board.py` (the `shot` command, `.png` reads from `shots/`), `assets/tracker.html` (thumbnails in the panel, images in Evidence and "How it went"), `references/tracker.md` (when to save a screenshot, captions, Evidence links).

**Why this way:** it builds on FEAT-004's step log, so the pictures line up with what I was doing, and on TASK-013's Evidence list, so they end up where you decide.

**Risks:** disk use. A screenshot is ~50–300 KB, so a task with 10 checks adds a few MB to `.planner`. It's in git, so I'd add `shots/` to `.gitignore` by default (`shots: commit` in project.md keeps them). Large pictures are shown scaled down.

**How I'd test it:** a run that takes three screenshots while the page is open: check that each appears in the panel next to its step within a few seconds, opens full size, and shows inline in Evidence after it's done, in both server and folder mode.

## History
- 2026-11-30 18:21 created by you (quick-add)
- 2026-11-30 18:22 Claude suggested triage: links T3, priority medium (related to FEAT-004 and TASK-013)
- 2026-11-30 18:24 Claude proposed a fix (screenshots saved per task, shown live in the panel and inline in Evidence); waiting for your approval
- 2026-11-30 18:24 you approved Claude's fix (Proposed fix · 2026-11-30 18:24) and it's queued after BUG-003, FEAT-004
- 2026-11-30 18:25 you started it now, in parallel with BUG-003
- 2026-11-30 18:26 Claude started it on branch item/FEAT-006-screenshots, in parallel with BUG-003 (which a helper is doing in its own worktree), building the approved fix
