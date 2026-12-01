---
id: FEAT-008
type: feature
title: add the ability to paste pictures when reporting a feature of bug
status: doing
source: you
created: 2026-11-30
suggest_links: T3
suggest_priority: medium
suggest_why: A screenshot often says more than a one-line quick add, especially for layout bugs like BUG-002 and BUG-009. Today a report can only be text. It fits T3 (Bugs and proof) and sits next to FEAT-006 (screenshots in a task, merged), which made the page able to show images from .planner/shots/; this is the other direction, pictures coming from you.
approved: Proposed fix · 2026-11-30 19:03
rank: 25
branch: item/FEAT-008-add-the-ability-to-paste-pictu
worktree: D:\claude\planning_skill-worktrees\FEAT-008
---

## Proposed fix · 2026-11-30 19:03
- **Paste or drop a picture into the quick-add box.** Ctrl+V with a screenshot on the clipboard, or dragging an image file onto the box, attaches it. A thumbnail appears next to the box with a ✕ to remove it. Add files the item with the picture. Several pictures are fine.
- **Also on an existing item:** the chat box takes pasted pictures the same way, so you can add one to a bug later or show me something mid-conversation.
- **Where the pictures go:** `.planner/shots/<ID>/you-<time>.png`. That's the folder FEAT-006 set up, so they're shown with the same thumbnails and opened full size the same way. In the item, the picture is written as `![your screenshot](shots/<ID>/…)` under a `## From you` section, or in your chat message. It shows on the triage card, the item page and in the chat.
- **What the page needs:** today it only reads images from `shots/` and never writes them. It would also write images into `shots/<ID>/` and nowhere else: in server mode through a new upload route limited to images and that folder, in folder mode straight to the folder. Pictures up to 5 MB; bigger ones get a message.
- **I read the pictures** when triaging, investigating or answering. The rules would say so.
- Files: `assets/tracker.html` (paste and drop on the quick-add and chat boxes, thumbnails, writing the image), `scripts/serve_board.py` (the image upload route), `references/tracker.md` (pictures from the user are part of the report).

**Why this way:** it reuses FEAT-006's folder and display, so a picture from you and a screenshot from me look and work the same.

**Risks:**
- `.planner/shots/` is kept out of git (FEAT-006), so your pictures stay on this machine and don't travel with the repo. If you want them in git, a `shots: commit` line in `project.md` could change that, as FEAT-006 noted.
- A picture pasted from the clipboard has no file name, so it gets a time-based one.

**How I'd test it:** folder-mode and server-mode runs that paste an image into quick add and into a chat. Check that the file lands in `shots/<ID>/`, that the item or chat text links it, that the thumbnail shows on the triage card and the item page, and that a 6 MB image is refused with a message.

## History
- 2026-11-30 19:01 created by you (quick-add)
- 2026-11-30 19:02 Claude suggested triage: links T3, priority medium (related to FEAT-006)
- 2026-11-30 19:03 Claude proposed a fix (paste or drop pictures into quick add and chat, saved in shots/); waiting for your approval
- 2026-11-30 19:07 you approved Claude's fix (Proposed fix · 2026-11-30 19:03) and it's queued after TASK-016
- 2026-11-30 20:48 you started it now, in parallel with TASK-016
- 2026-11-30 22:42 Claude started it in parallel with TASK-016 and the others you started, in its own worktree on branch item/FEAT-008-add-the-ability-to-paste-pictu
