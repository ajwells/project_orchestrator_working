---
id: TASK-024
type: task
title: Test folder mode (no server) with a real folder picker
status: verified
source: Claude
created: 2026-11-29
links: M1
priority: high
branch: item/TASK-024-folder-mode
area: other
---

## Details
- Decision 1 is browser first, but folder mode has only been checked in code: headless Edge can't click the folder picker.
- Open `.planner/planner.html` in Chrome or Edge, pick the folder, quick-add, reload, reconnect.

## Evidence
Tested with a stand-in folder (same API as the browser's real one) on the page opened from disk, in headless Edge:
- Connect screen → Choose folder → Tracker loads the files (pill: `files: .planner`)
- Quick-add writes `items/BUG-…md` and a triage request in `events/`
- ▶ Start writes the history line and a start request ("queue after TASK-024" while this was in doing)
- Explain more and ✓ Verify write their requests; Verify on an item with a branch asks for the merge
- `wait --planner` picks up requests from `.planner/events` and wakes Claude

**Two bugs found and fixed:**
- On a page opened from disk, the browser's storage could hang, leaving the page blank. It now gives up after 1.5 s and shows Choose folder.
- Choosing a folder waited on that same storage. Remembering the folder no longer blocks opening it.

Also fixed while on this: `wait` reset Claude's "working on X" status to "listening" every 5 s, so the strip never showed the live step. New `serve_board.py progress` command; `wait` keeps a fresh step.

- You asked (chat): change the connected folder later. The pill at the top right is now a button that reopens the picker, with Cancel; tested with the stand-in folder

**Only you can check (2 minutes, in Edge or Chrome):**
1. Open `D:\claude\planning_skill\.planner\planner.html` from File Explorer
2. Choose folder → pick `planning_skill` (or its `.planner`), allow access
3. Quick-add a test bug; it should appear in `.planner/items/`
4. Reload: it should open without asking again (or with one "Open .planner" click)
5. If all good, press ✓ Verify on this item (that also merges its branch); otherwise Reopen with what happened

## History
- 2026-11-29 21:31 created by Claude
- 2026-11-30 07:38 you accepted Claude's triage: links → T0, priority → high
- 2026-11-30 07:48 you pressed Start
- 2026-11-30 08:24 Claude started it on branch item/TASK-024-folder-mode
- 2026-11-30 08:40 Claude marked it done on branch item/TASK-024-folder-mode; needs your 2-minute check with a real folder
- 2026-11-30 08:58 Claude added Change folder (from your chat message)
- 2026-11-30 07:56 you verified it
- 2026-11-30 07:56 Claude merged item/TASK-024-folder-mode into main
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T0 → M1; area → other (it was in T0)
