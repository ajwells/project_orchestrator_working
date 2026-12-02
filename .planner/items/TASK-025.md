---
id: TASK-025
type: task
title: Four early round pages have no Send button
status: verified
source: Claude
created: 2026-11-29
area: other
---

## Details
- message-parser-discover/plan/whiteboard and msgdef-discover-r2 predate Send and still use copy-paste.

## Evidence
- Checked every page in `mockups/` for links from other pages, `project.md` files and the skill
- Removed the two that nothing uses: `message-parser-plan.html`, `message-parser-whiteboard.html` (still in git history)
- Kept 23 pages: each is linked from a project's round timeline or is a project's plan page

## History
- 2026-11-29 21:31 created by Claude
- 2026-11-30 07:39 Claude explained it (level 1, saved in explain/TASK-025.md): only 2 pages lack Send, not 4
- 2026-11-30 07:46 you asked in chat to remove unused old pages; Claude removed 2 and marked it done; waiting for you to verify
- 2026-11-30 07:46 you verified it
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): area → other (nothing more specific)
