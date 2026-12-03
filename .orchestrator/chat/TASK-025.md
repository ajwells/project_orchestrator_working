---
id: TASK-025
---

## you · 2026-11-30 07:43
clean up all old pages, if they are not used anymore then they should be removed

## Claude · 2026-11-30 07:46
Done. I checked every page in `mockups/` for links from other pages, the two `project.md` files and the skill.

**Removed** (nothing uses them): `message-parser-plan.html` and `message-parser-whiteboard.html`. They're still in git history if you ever want them back.

**Kept, because they're still in use:**
- `message-parser-discover.html` and `msgdef-discover-r2.html`: rounds 1–2 on the msgdef project's timeline, linked from its later pages.
- `msgdef-*`: the msgdef project, whose plan is still waiting for your approval.
- `track-*`: this project's rounds. Every page's timeline links back to them, and `track-plan-2.html` is the approved plan.

I moved this item to **review**, so it's in your To review list now. One more thing you could clean up: `scripts/` holds four old build helpers (`patch_drag.py`, `patch_thinking.py`, `sleek.css`, `explain.css`) that are now built into the skill's round template. They aren't pages, so I left them. Say the word and I'll remove them too.

