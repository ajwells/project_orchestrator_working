---
id: FEAT-018
type: feature
title: Remove the Build stage from the rounds
status: planned
source: you
created: 2026-12-02
round: FEAT-018-plan.html
area: features
rank: 1
---

## What it is
Round pages show a timeline strip, and its last stage, **Build**, was never used: building happens in the Tracker (▶ Start, live steps, review). So it always said "not started", even on merged items. Remove it from every round, item and project. Item rounds go Discover → Plan; project rounds go Discover → Explore → Plan. The 36 pages already made get rebuilt without it, and the 2 older hand-made pages are edited by hand.

Restarted in round 3 (your note: "lets restart this and just remove build from the rounds"). Rounds 1–3 had worked on showing the build inside round pages; that idea was dropped, and its decisions (D-114 to D-119) are superseded by D-122. From your project chat (2026-12-02 08:37–08:38).

## What gets built
From round FEAT-018-plan:
- [ ] rounds.md and tracker.md: a round's timeline ends at Plan (an item: Discover → Plan; the project: Discover → Explore → Plan), and neither mentions a Build stage any more
- [ ] The 36 round pages made from data are rebuilt without Build, from the data inside each page; answers you saved on them stay, because a page keeps them under its round ID
- [ ] message-parser-discover and msgdef-discover-r2: the fixed "4 · Build" step removed by hand
- [ ] Done when: no round page shows a Build stage; new timelines end at Plan; answers saved on old pages are still there after rebuilding; rounds.md and tracker.md no longer mention Build

## History
- 2026-12-02 08:39 made from your project chat ("add an item to make it real"); in the inbox
- 2026-12-02 08:43 you ran a discovery round; Claude made FEAT-018-discover (4 questions)
- 2026-12-02 17:22 you answered round 1 (Keep asking); Claude made FEAT-018-discover-2 (2 questions, from your Q2 note)
- 2026-12-02 17:29 you answered round 2 (Keep asking: show it side by side); Claude made FEAT-018-discover-3 with screenshots of today's item page and the embedded prototype
- 2026-12-02 18:25 you answered round 3 with "lets restart this and just remove build from the rounds"; Claude made the restart round FEAT-018-discover-4
- 2026-12-02 18:26 you answered round 4 (Keep asking); Claude made FEAT-018-discover-5 (one question: the two hand-made pages)
- 2026-12-02 18:28 you answered round 5 (Propose the plan); Claude made the plan page FEAT-018-plan
- 2026-12-02 18:30 renamed from "The Build stage on round pages shows the item's real progress" (the restart, as the plan page showed)
- 2026-12-02 18:30 planned through round FEAT-018-plan (you approved the plan): area features, 4 build line(s) as its checklist; no milestone change
- 2026-12-02 18:31 you pressed Start
