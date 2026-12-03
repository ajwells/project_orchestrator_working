---
id: FEAT-017
type: feature
title: on the new discovery plan page, there should be an overview of the entire plan on it as well from all the decisions and questions before showing what it will look like etc.
status: verified
source: you
round: FEAT-017-plan.html
created: 2026-12-02
area: features
branch: item/FEAT-017-plan-page-overview
---

## What it is
The plan page should open with an overview of the whole plan: every question asked in the discovery rounds with your answer and the decision it became, then what the result will look like (sketches where it's UI), and only then what Approve the plan writes. Today it shows a short "What I heard" playback and the plan lines.

## What gets built
From round FEAT-017-plan:
- [ ] Plan pages open with the design decisions: one list, not round by round, each linked to its decision (or to the note or chat where it was decided); only what decided something, not every chat
- [ ] Then the result: one final example, a drawn sketch for screen work and a flow diagram for the rest
- [ ] Then the tickets, twice for now: a tree (the feature and its tickets, each tagged with its milestone and area) and a board (the milestone and areas, with the new tickets highlighted where they land)
- [ ] The milestone diff, when there is one, folded under the tickets as "Exact file changes"
- [ ] Done when: the next plan page covers every decision with links, has a sketch or diagram of the result, can be approved without opening earlier rounds, and a plan after one round still looks right (not padded out)
- [ ] references/rounds.md and tracker.md describe the new plan page fields, and how Claude fills them

## Summary
- Plan pages now open with an overview of the whole plan, so you can approve without reopening earlier rounds. In order:
  - **Design decisions**: one list, not round by round. Each line has its ref (D-NNN, or the note or chat it came from), and clicking a D-NNN shows that decision under the line.
  - **The result**: one example, a drawn sketch for screen work or a flow diagram for the rest.
  - **The tickets** in the "What next?" box, drawn twice: a tree (the feature with its tickets, each tagged with milestone and area, checklists under them) and a board ("Where they land", each milestone and area with the new tickets highlighted).
  - The milestone diff, when there is one, folded under the tickets as "Exact file changes".
- The sent text repeats the decisions and tickets under "The plan (as shown on the page)".
- Old plan pages (only lines and a diff) look exactly as before.
- references/tracker.md (step 2 of a feature's discovery round) and references/rounds.md describe the new fields and how I fill them: only what decided something, every decision covered, no padding for a one-round plan.

## Evidence
- Headless Chrome on 3 test pages, no script errors:
  - A split (FEAT-016's shape, a head with 3 tasks in M2, two areas, a diff): the tree shows the head as "heading only" with its tasks under it; the board highlights M2 (+3), features (+2), other (+1); the diff sits folded under "Exact file changes".
  - One ticket with a flow diagram: a single tree row with its checklist and one board box; nothing padded out.
  - FEAT-014-plan rebuilt with the new page: unchanged from before.
- Served by the Tracker: clicking D-086 opened "What happens to T0–T6 … · accepted" and its Why under the line, and clicking again closed it.
- The real check: **FEAT-017-plan-demo.html** is FEAT-017's own plan redrawn the new way: all 10 of its decisions (D-102–D-105, D-107–D-113), each linked, then the sketch, then the ticket with its 6 checklist lines.

**To check:** open http://127.0.0.1:56893/FEAT-017-plan-demo.html, click a D-NNN, and see whether you could approve from that page alone.

## History
- 2026-12-02 08:17 created by you (quick-add)
- 2026-12-02 08:18 Claude triaged it: T5, medium
- 2026-12-02 08:20 Claude made discovery round FEAT-017-discover (you pressed Run a discovery round)
- 2026-12-02 08:23 Claude added an area to its triage: features (areas came with TASK-030)
- 2026-12-02 08:26 you answered round 1 (Keep asking); Claude made round FEAT-017-discover-2
- 2026-12-02 08:29 you answered round 2 (Keep asking); Claude made a short round FEAT-017-discover-3 (where it goes)
- 2026-12-02 08:32 you answered round 3 (Keep asking); Claude made round FEAT-017-discover-4 (the example, where decisions come from)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): suggest_links T5 → none (M1 is closed; its area holds it); area → features (triage's suggestion)
- 2026-12-02 08:35 you answered round 4 (Propose the plan); Claude made the plan page FEAT-017-plan
- 2026-12-02 08:35 planned through round FEAT-017-plan (you approved the plan): area features, 6 build line(s) as its checklist; no milestone change
- 2026-12-02 08:36 you pressed Start
- 2026-12-02 08:36 Claude started it on item/FEAT-017-plan-page-overview
- 2026-12-02 08:41 Claude finished it: done, waiting for your review
- 2026-12-02 08:42 you verified it
- 2026-12-02 08:42 merged to main by Claude (you pressed Merge & done)
