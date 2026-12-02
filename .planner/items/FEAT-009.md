---
id: FEAT-009
type: feature
title: add a location to talk to claude outside of a specific task
status: verified
source: you
created: 2026-11-30
suggest_links: M1
suggest_priority: medium
suggest_why: Every chat today belongs to an item, so a question about the project as a whole ("what's next?", "why is T4 split this way?") has nowhere to go except a made-up item or the terminal. It fits T5 (Features + the rest), and it reuses the item chat as it is.
approved: Proposed fix · 2026-12-01 07:30
branch: item/FEAT-009-add-a-location-to-talk-to-clau (merged)
area: features
---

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

## Summary
- A fourth tab, **Ask Claude**, holds one running conversation about the whole project. It uses the same chat box as an item (Enter sends, Shift+Enter for a new line, "Claude is replying…").
- Messages are saved in `.planner/chat/project.md` and reach Claude as a `chat` event for `project`. Item and decision IDs in Claude's replies become links.
- Each of your messages has a **Make it an item** button: it opens Tracker › Roadmap with the text in the quick-add box, focused, so you choose the type and add it.
- After 30 messages the older ones fold behind "Show N earlier". The reference and SKILL.md say how Claude answers here: from the whole plan, and it never creates items or changes code from this chat.

## Evidence
- The tab bar shows Plan | Tracker | Decisions | Ask Claude. The Ask Claude tab shows the chat and no quick-add box (folder-mode test run).
  ![The Ask Claude tab: your message with Make it an item, Claude's reply with TASK-016 and D-001 as links](shots/FEAT-009/074131-ask_tab.png)
- Sending writes `chat/project.md` (`id: project`, then `## you · <time>` and the text). It also sends a `chat` event with item `project`: it was queued as `planner-chat-project.json` because no session was listening (folder-mode run).
- A reply appended to the file shows by itself. `TASK-016` became an item link and `D-001` a decision link, and `FOO-999` (not an item) stayed plain text. Clicking `TASK-016` opened the item page.
- Item chats are unchanged. TASK-016's chat still says "Talk it through with Claude" and "saved with the item", with no Make it an item buttons.
- Make it an item switched to Tracker › Roadmap and put the message (newlines turned into spaces) in the quick-add box. The box was focused, the type was left as it was, and no item was created.
- With 40 messages, 30 show and "Show 10 earlier" sits above them. The list is scrolled to the newest at the bottom, and Show earlier shows all 40. Make it an item on the oldest message still filled the box with the right text.
- Server mode (scratch server on port 56994): the tab sent through `/__fs/write` and `/__planner_event`. The event was queued in `.planner/queue/` while no session was listening, and went to the waiter's `events/` once a session was listening. A reply added to the file showed on reload. `serve_board.py` needed no change, because `project` passes its ID and path checks.
- `references/tracker.md` has a `planner-chat-project` row: what Claude reads to answer, and the rule to suggest an item instead of creating one or changing code. `SKILL.md`'s `chat` line now mentions `project`.

**To check:** open the page, click **Ask Claude**, send a question, and see it appear (and that Claude answers here). Then press **Make it an item** under your message and check the Tracker's quick-add box holds the text.

## History
- 2026-11-30 19:07 created by you (quick-add)
- 2026-11-30 22:42 Claude suggested triage: links T5, priority medium
- 2026-12-01 07:30 Claude proposed a fix (an Ask Claude tab with a project-wide chat); waiting for your approval
- 2026-12-01 07:34 you approved Claude's fix (Proposed fix · 2026-12-01 07:30)
- 2026-12-01 07:34 queued after BUG-007 (Claude is working on that); starts when it's done
- 2026-12-01 07:35 you started it now, in parallel with BUG-007
- 2026-12-01 07:36 Claude started it on branch item/FEAT-009-add-a-location-to-talk-to-clau, in parallel with BUG-007 (own worktree, a helper builds it)
- 2026-12-01 07:42 Claude marked it done on branch item/FEAT-009-add-a-location-to-talk-to-clau (worked in parallel, in its own worktree); waiting for you to review
- 2026-12-01 07:42 you verified it
- 2026-12-01 07:44 Claude merged item/FEAT-009-add-a-location-to-talk-to-clau into main (on merging, the tab title now says "Ask Claude", and pasted pictures from FEAT-008 work in this chat)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): suggest_links T5 → M1; area → features (triage suggested T5)
