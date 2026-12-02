---
id: FEAT-013
type: feature
title: update the triage displays with sections similar to claude suggests but different color for each type of query (investigate, propose a fix, etc.)
status: verified
source: you
created: 2026-12-01
round: FEAT-013-discover-3.html
suggest_links: M1
suggest_priority: low
suggest_type: feature
suggest_why: On an inbox item, Claude's answers to Investigate, Propose a fix and Gather evidence (the `## Findings`, `## Proposed fix` and `## Evidence gathered` sections) show as plain text in the item body. Only the triage suggestion has its own box ("Claude suggests", suggestBox in tracker.html ~1027). That's T3 (Investigate, Propose a fix, Gather evidence). It matters more as items collect several answers: BUG-018 now has two proposals and a chat, and BUG-019 has findings, and they're hard to tell apart. Low: it's about readability, and nothing is wrong or missing. It's a page-only change and could go with BUG-019's fix, which touches the same item page.
links: M1
branch: item/FEAT-013-update-the-triage-displays-wit
worktree: D:\claude\planning_skill-worktrees\FEAT-013
area: bugs
---

## What gets built
From PC-003:
- [x] Claude's answers as coloured boxes (FEAT-013): Findings blue, Proposed fix purple, Evidence gathered teal, 'Claude suggests' gold; tinted boxes that fold to their first line, the newest of each kind open and older ones folded ('replaced by …' when a newer one of the same kind exists); an approved proposal shows an 'approved <time>' badge; everywhere the answers show (item page and Needs you)

## Summary
- **Claude's answers are now coloured boxes on the item page and in Needs you:** Findings blue, Proposed fix purple, Evidence gathered teal, and "Claude suggests · triage" gold.
- The newest answer of each kind starts open. Older ones start folded to their first line and say "replaced by …" with the newer one's time. Click a box to open or fold it, and the page keeps your choice while it refreshes.
- The proposal you approved carries an "approved <time>" badge.
- Nothing changes in the files: the sections are still `## Findings · time` and so on. The same boxes show in the "Details" part of a review.

## Evidence
- The done-when check, on a copy of the real BUG-018 (headless): two purple boxes. **Proposed fix · 20:28 is open with "approved 20:26"**, and Proposed fix · 18:08 is folded with "replaced by Proposed fix · 2026-12-01 20:28". The border colour is rgb(155, 111, 208), the purple. No script errors.
- On BUG-019: Findings 20:50 folded (replaced by 21:05), Findings 21:05 open, Proposed fix 21:18 folded (replaced by 22:25), Evidence gathered 21:58 open, and Proposed fix 22:25 open with no badge. That's correct, because that one was started from your chat, not approved with the button.
  ![BUG-019's page with the boxes](shots/FEAT-013/205419-bug018.png)
- Needs you, with BUG-023 in the inbox: the "Claude suggests · triage" box has a gold left border (rgb(201, 162, 39)).
- An item without any of these sections is drawn exactly as before (`bodyHtml` falls back to the old rendering).

**To check:** dark theme only. The tints are 8% of each colour over the page background, so the light theme should work, but I didn't look at it.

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
- 2026-12-01 23:58 Claude finished it: ready for your review on its worktree branch
- 2026-12-01 21:58 you verified it
- 2026-12-01 21:59 merged to main by Claude (you pressed Merge & done)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T3 → M1; suggest_links T3 → M1; area → bugs (it was in T3)
