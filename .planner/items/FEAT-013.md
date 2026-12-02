---
id: FEAT-013
type: feature
title: update the triage displays with sections similar to claude suggests but different color for each type of query (investigate, propose a fix, etc.)
status: doing
source: you
created: 2026-12-01
round: FEAT-013-discover-3.html
suggest_links: T3
suggest_priority: low
suggest_type: feature
suggest_why: On an inbox item, Claude's answers to Investigate, Propose a fix and Gather evidence (the `## Findings`, `## Proposed fix` and `## Evidence gathered` sections) show as plain text in the item body. Only the triage suggestion has its own box ("Claude suggests", suggestBox in tracker.html ~1027). That's T3 (Investigate, Propose a fix, Gather evidence). It matters more as items collect several answers: BUG-018 now has two proposals and a chat, and BUG-019 has findings, and they're hard to tell apart. Low: it's about readability, and nothing is wrong or missing. It's a page-only change and could go with BUG-019's fix, which touches the same item page.
links: T3
branch: item/FEAT-013-update-the-triage-displays-wit
worktree: D:\claude\planning_skill-worktrees\FEAT-013
---

## What gets built
From PC-003:
- [ ] Claude's answers as coloured boxes (FEAT-013): Findings blue, Proposed fix purple, Evidence gathered teal, 'Claude suggests' gold; tinted boxes that fold to their first line, the newest of each kind open and older ones folded ('replaced by …' when a newer one of the same kind exists); an approved proposal shows an 'approved <time>' badge; everywhere the answers show (item page and Needs you)

## Progress
- **Now:** reading how the item page and Needs you draw Claude's answers
- **Next:** boxes, folding, badge; headless test on BUG-018 / BUG-019
- **Blocked on:** nothing

## History
- 2026-12-01 20:29 created by you (quick-add)
- 2026-12-01 20:58 Claude suggested triage: T3, low
- 2026-12-01 21:12 Claude made discovery round FEAT-013-discover (4 questions: look, colours, several of a kind, where)
- 2026-12-01 21:30 round 1 answered (folded tinted boxes, newest open; blue / purple / teal; replaced ones folded; everywhere). You chose Keep asking: round FEAT-013-discover-2 asks about the other answers, an approved badge and done-when
- 2026-12-01 22:15 round 2 answered (approved badge; done-when on BUG-018; Explain to be reworked later, and a question about 'Claude suggests'). You chose Keep asking: round FEAT-013-discover-3 answers that question and asks whether 'Claude suggests' becomes a box
- 2026-12-01 22:55 round 3 answered ('Claude suggests' becomes a gold box; Explain to be reworked per answer). Claude proposed plan change PC-003 (one piece, no task), waiting on the Plan tab
- 2026-12-01 20:51 planned through PC-003 (you approved it): links T3, 1 build line(s) as its checklist, later FEAT-014
- 2026-12-01 20:51 you pressed Start
- 2026-12-01 23:40 Claude started it in a worktree
