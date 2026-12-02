---
id: FEAT-017
type: feature
title: on the new discovery plan page, there should be an overview of the entire plan on it as well from all the decisions and questions before showing what it will look like etc.
status: planned
source: you
round: FEAT-017-plan.html
created: 2026-12-02
area: features
rank: 1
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
