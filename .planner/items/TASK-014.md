---
id: TASK-014
type: task
title: Draft items from a dropped log / capture
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T3:Draft items from a dropped log / capture
branch: item/TASK-014-drop-log
area: bugs
---

## What it is
Drop a log file or capture on the page and Claude drafts inbox items from what it finds (errors, failing frames), each pointing at the lines it came from.

## Summary
- **Needs you** now has a drop area above Triage: drag a log or capture file onto it, or use "choose a file". The page saves it in `.planner/drops/` and asks Claude to read it.
- Claude drafts one inbox item per distinct problem, grouping repeats of the same error and skipping noise. Each item points at the exact lines it came from.
- On the triage card and the item page, a **From app.log · lines 5-6, 30-31** box shows those lines highlighted, with three lines of context either side.
- The drop area lists recent files with their state: "Claude is reading it…", then "Claude drafted BUG-004, BUG-005" and a "what Claude found" note that says what was skipped.
- Limits: text files of any size (past 3 MB, the page keeps the first 0.5 MB and the last 2.5 MB, with their real line numbers). Binary captures up to 3 MB; bigger ones get a message to put them in the repo instead.

## Evidence
- Folder-mode test, dropping two files at once (`app.log`, 40 lines; `capture-0412.bin`, 6 bytes): both were saved as `drops/<id>.json` (text with 1 part from line 1; binary as base64 `AAEC/wAH`), and two `planner-drop-<id>` events went out with the file names.
- Playing my own part, I wrote BUG-900 (`drop:`, `lines: 5-6, 30-31`) and the note. The drop area switched to "Claude drafted BUG-900", the note opened, and the excerpt showed lines 2–9 and 27–34 with 5–6 and 30–31 highlighted (screenshot checked).
- The skill's docs tell Claude what to draft from a drop: one item per problem, `lines:`, triage suggestions, a duplicate check, and the `drops/<id>.md` note.

**To check:** open Needs you and drag any log onto the drop area (one of the msgdef example's logs, or any text file). I'll draft items from it here, for real.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 17:44 you pressed Start (queued after TASK-011)
- 2026-11-30 17:49 Claude queued it after TASK-013: one task at a time, in the order you pressed Start
- 2026-11-30 17:56 Claude started it on branch item/TASK-014-drop-log (TASK-013 is merged)
- 2026-11-30 18:01 Claude marked it done on branch item/TASK-014-drop-log; waiting for you to review
- 2026-11-30 18:03 you verified it
- 2026-11-30 18:03 Claude merged item/TASK-014-drop-log into main and deleted the branch
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T3 → M1; area → bugs (it was in T3)
