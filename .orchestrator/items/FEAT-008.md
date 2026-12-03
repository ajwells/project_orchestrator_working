---
id: FEAT-008
type: feature
title: add the ability to paste pictures when reporting a feature of bug
status: verified
source: you
created: 2026-11-30
suggest_links: M1
suggest_priority: medium
suggest_why: A screenshot often says more than a one-line quick add, especially for layout bugs like BUG-002 and BUG-009. Today a report can only be text. It fits T3 (Bugs and proof) and sits next to FEAT-006 (screenshots in a task, merged), which made the page able to show images from .planner/shots/; this is the other direction, pictures coming from you.
approved: Proposed fix · 2026-11-30 19:03
branch: item/FEAT-008-add-the-ability-to-paste-pictu (merged)
area: bugs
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

## Summary
- You can now paste (Ctrl+V) or drag a picture onto the quick-add box. It shows as a thumbnail with a ✕, and Add files the item with the picture under `## From you`.
- The chat box takes pasted or dropped pictures the same way, so you can add a screenshot to an item later.
- Pictures are saved in `.planner/shots/<ID>/you-<time>.png` and show on the triage card, the item page and in the chat, like Claude's screenshots. Pictures over 5 MB, or that aren't PNG or JPEG, get a message instead.
- In server mode they go through a new `/__fs/upload` route that takes only PNG/JPEG images, only into `shots/<ID>/`, up to 5 MB.

## Evidence
- Folder mode (stand-in folder, headless Edge): pasting a 6 MB image into quick add was refused with "huge.png is 6.0 MB: pictures up to 5 MB can be attached. Crop it or save it smaller.", and nothing was attached. One picture pasted and one dropped on the box show as two thumbnails with ✕.
  ![Quick add with two pasted or dropped pictures waiting, each with a remove button](shots/FEAT-008/224956-shot_pending.png)
- Clicking Add created BUG-001 with both pictures saved as `shots/BUG-001/you-20261130-224746-1.png` and `-2.png` (same bytes as the pasted pictures). The item has `## From you` with `![your screenshot](shots/BUG-001/…)` lines, and its history says "created by you (quick-add, 2 pictures)". Both pictures load on the triage card.
  ![Triage card of the new bug, showing both pictures under From you](shots/FEAT-008/224957-shot_triage.png)
- On the item page, both pictures show. A picture pasted into the chat was saved as `shots/BUG-001/you-<time>.png`. The message in `chat/BUG-001.md` links it, the chat bubble shows it, and a chat event was sent. A 6 MB picture dropped on the chat box shows the refusal message under the box (the item page has no flash line).
  ![Item page: pictures under From you, a chat message with a pasted picture, and the 6 MB refusal message](shots/FEAT-008/224957-shot_all.png)
- Server mode (scratch server, port 56992), `POST /__fs/upload`: a PNG into `shots/BUG-001/` → 200, the file was written byte for byte and `/__fs/raw` serves it back. Exactly 5 MB → 200. 6 MB → 413 "pictures up to 5 MB". Text bytes named .png → 400 "PNG or JPEG images only". A path in `items/`, `shots/../items/`, a deeper `shots/BUG-001/a/b.png`, an absolute path, or a `.md` name → 400 "only into shots/<ID>/". `/__fs/write` still works.
- Server mode, the real page served by that server: pasting into quick add and into the chat wrote both pictures through `/__fs/upload`. The item and the chat link them, and they load from `/__fs/raw`.
- `references/tracker.md` now says pictures from the user are part of the report and that Claude opens them when it triages, investigates or answers.

**To check:** open the Tracker, take a screenshot (Win+Shift+S), click the quick-add box, press Ctrl+V, type a title and click Add. Then open the item and paste another picture into the chat.

## History
- 2026-11-30 19:01 created by you (quick-add)
- 2026-11-30 19:02 Claude suggested triage: links T3, priority medium (related to FEAT-006)
- 2026-11-30 19:03 Claude proposed a fix (paste or drop pictures into quick add and chat, saved in shots/); waiting for your approval
- 2026-11-30 19:07 you approved Claude's fix (Proposed fix · 2026-11-30 19:03) and it's queued after TASK-016
- 2026-11-30 20:48 you started it now, in parallel with TASK-016
- 2026-11-30 22:42 Claude started it in parallel with TASK-016 and the others you started, in its own worktree on branch item/FEAT-008-add-the-ability-to-paste-pictu
- 2026-11-30 22:50 Claude marked it done on branch item/FEAT-008-add-the-ability-to-paste-pictu (worked in parallel, in its own worktree); waiting for you to review
- 2026-12-01 07:40 you verified it
- 2026-12-01 07:42 Claude merged item/FEAT-008-add-the-ability-to-paste-pictu into main
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): suggest_links T3 → M1; area → bugs (triage suggested T3)
