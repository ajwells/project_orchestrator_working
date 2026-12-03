---
id: FEAT-018
type: feature
title: Remove the Build stage from the rounds
status: verified
source: you
created: 2026-12-02
round: FEAT-018-plan.html
area: features
branch: item/FEAT-018-no-build-stage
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

## Summary
- **No round has a Build stage any more.** Item rounds go Discover → Plan; project rounds go Discover → Explore → Plan.
- **The docs:** `rounds.md` (the timeline example), `tracker.md` (feature rounds) and `SKILL.md` (the stages list) no longer mention a Build stage. They say building is tracked in the Tracker instead.
- **39 round pages were rebuilt** from the data inside each one, with only the Build stage taken out. You were told 36; the extra three are FEAT-018's own rounds 1–3, the FEAT-017 plan demo and the BUG-031 mockup. Each page keeps its round ID, so the answers you saved on it are still there.
- **The 2 hand-made pages** (`message-parser-discover`, `msgdef-discover-r2`): I removed the "4 · Build" step from their stepper, made the stepper 3 columns, and changed the toolbar to "Stage 1 of 3". That last line also said "of 4", which I only caught in the screenshot.
- **Parallel work:** BUG-031 (running alongside in its own worktree) changes round.html, the template these pages are built from. When it merges, rebuild the pages again so they pick up its fix. This branch doesn't touch round.html, so the two won't conflict.

## Evidence
- **Every page, rendered headless** through the Tracker's server (54 pages): no Build stage in any timeline strip and no script errors. The only "Build" text left is in round topics or questions, such as "What Build shows" on FEAT-018's own rounds and "Build order" in msgdef.
- **Saved answers:** each of the 39 rebuilt pages has the same round ID as on main (0 changed), and saved answers are kept under that ID.
- **Before → after**, FEAT-017's round 1:
  ![FEAT-017-discover on main](shots/FEAT-018/claude-FEAT-017-discover-before.png)
  ![FEAT-017-discover after](shots/FEAT-018/claude-FEAT-017-discover-after.png)
- **Hand-made page:**
  ![message-parser-discover before](shots/FEAT-018/claude-message-parser-discover-before.png)
  ![message-parser-discover after](shots/FEAT-018/claude-message-parser-discover-after.png)
- **The docs:** a search for a `Build` stage in `rounds.md`, `tracker.md` and `SKILL.md` finds nothing.

**To check:** open any older round, for example http://127.0.0.1:56893/FEAT-017-discover.html. The strip should show only Discover and Plan, and the answers you gave there should still be filled in. Then open http://127.0.0.1:56893/message-parser-discover.html: the stepper shows 3 steps, and the toolbar says "Stage 1 of 3".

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
- 2026-12-02 18:31 Claude started it on item/FEAT-018-no-build-stage
- 2026-12-02 18:37 Claude built it: docs, 39 pages rebuilt, 2 edited by hand; done, waiting for your review
- 2026-12-02 20:34 you verified it
- 2026-12-02 20:35 merged to main by Claude (you pressed Merge & done)
