---
id: FEAT-009
type: feature
title: add a location to talk to claude outside of a specific task
status: doing
source: you
created: 2026-11-30
suggest_links: T5
suggest_priority: medium
suggest_why: Every chat today belongs to an item, so a question about the project as a whole ("what's next?", "why is T4 split this way?") has nowhere to go except a made-up item or the terminal. It fits T5 (Features + the rest), and it reuses the item chat as it is.
approved: Proposed fix · 2026-12-01 07:30
branch: item/FEAT-009-add-a-location-to-talk-to-clau
worktree: D:\claude\planning_skill-worktrees\FEAT-009
---

## Progress
- **Now:** starting, in its own worktree alongside BUG-007
- **Next:** build the approved fix

## Proposed fix · 2026-12-01 07:30
- **A fourth tab, "Ask Claude"**, next to Plan, Tracker and Decisions. It holds one running conversation about the project as a whole, using the same chat box as an item: Enter sends, Shift+Enter for a new line, "Claude is replying…" while I write. Pasted pictures (FEAT-008) work here too.
- **Where it's saved:** `.planner/chat/project.md`, in the same format as item chats, so it's kept in the repo and a new session can read it.
- **What I do with it:** the message arrives as a `chat` event for `project`. I answer from the whole plan: the roadmap, what's in progress and queued, decisions and recent activity. I can point to items as links (TASK-016 opens the item).
- **Turning a message into work:** each of your messages gets a small **"Make it an item"** button. It fills the quick-add box with your text, so you decide the title and it goes through triage as usual. I won't create items from this chat myself.
- **A long conversation:** the newest messages are at the bottom with the box under them. Older ones fold behind "Show N earlier" after 30.
- Files: `assets/tracker.html` (the tab, reusing `chatBox()`/`sendChat()` for the id `project`), `references/tracker.md` (the `chat` event for `project` and what I read to answer), `SKILL.md` (one line in the event list).

**Why this way:** it reuses the item chat completely, so it looks and behaves the same, and the event and file format I already handle stay the same. A tab rather than a box on the Roadmap keeps it reachable from anywhere without crowding the Roadmap.

**Risks:**
- `project` can't be used as an item ID. Item IDs always look like `BUG-012`, so that can't clash.
- If you ask for a change here, I'll answer and suggest making it an item rather than building it, so the usual review and the "no fixes unless asked" rule still apply.

**How I'd test it:** a folder-mode run that opens the tab, sends a message, and checks that `chat/project.md` is written and the event is sent. Then it adds a reply to the file and checks that it shows, and that "Make it an item" fills the quick-add box. A server-mode run checks the same through the server. Screenshots go in the evidence.

## History
- 2026-11-30 19:07 created by you (quick-add)
- 2026-11-30 22:42 Claude suggested triage: links T5, priority medium
- 2026-12-01 07:30 Claude proposed a fix (an Ask Claude tab with a project-wide chat); waiting for your approval
- 2026-12-01 07:34 you approved Claude's fix (Proposed fix · 2026-12-01 07:30)
- 2026-12-01 07:34 queued after BUG-007 (Claude is working on that); starts when it's done
- 2026-12-01 07:35 you started it now, in parallel with BUG-007
- 2026-12-01 07:36 Claude started it on branch item/FEAT-009-add-a-location-to-talk-to-clau, in parallel with BUG-007 (own worktree, a helper builds it)
