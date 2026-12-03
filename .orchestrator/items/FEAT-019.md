---
id: FEAT-019
type: feature
title: The Plan tab shows one living plan
status: verified
source: you
created: 2026-12-02
round: FEAT-019-plan.html
area: features
branch: item/FEAT-019-living-plan
---

## What it is
The Tracker's **Plan** tab mostly shows history today:
- a link to `/track-plan-2.html`, a round page from the first T0–T6 planning, now out of date;
- the plan changes, all 6 already approved;
- the read-order setting;
- the milestones in brief, with nothing about the areas.

Make it **the plan as it stands now**, in one view:
- the open milestones, with their goal ("Done when") and progress;
- each area, with what's open and what's next;
- a plan change on top only while one is waiting for your approval;
- approved changes and closed milestones folded under "History";
- the stale link replaced by this view, and the read-order setting moved to a small settings corner.

From your project chat (2026-12-02 17:25: "should the plan page just show the final approved plan? It doesn't really seem useful currently", then "make an item" at 18:32).

Open questions for a discovery round: what "next" means per area (ranked planned items?), whether milestones and areas sit side by side or stacked, and where the settings go.

## What gets built
From round FEAT-019-plan.html:
- [ ] Approving a plan page also saves what it shows (its decisions, result and tickets) to .planner/plans/<ID>.json, so the Tracker can show it; the project's own plan (vision, defaults, risks) is saved the same way
- [ ] The Plan tab: the project's plan on top (vision, defaults, risks), then each area with its approved feature plans, each shown as its plan page shows it (decisions, result, ticket), folded except the newest
- [ ] Built features stay in the plan, marked built ✓; no progress ticks
- [ ] History at the bottom: the first build (M1, T0–T6), the approved plan changes and the old project plan pages; the stale track-plan-2 link goes
- [ ] This project's existing approved plans (FEAT-017, FEAT-018, and the first project plan's vision, defaults and risks) are saved once so the tab isn't empty
- [ ] Done when (Claude's picks; you skipped this question): the tab shows the project's plan then each area's approved plans; approving a plan adds it by itself; each plan shows as its plan page does; built features stay, marked ✓; the old plan and plan changes are under History

## Summary
- The Plan tab is now one living plan. The project's own plan is on top: the vision, the defaults and risks (3 shown, the rest behind "more"), and the 32 requirements folded. Under it, every area lists its approved feature plans, each shown the way its plan page showed it: design decisions, the result, what approving wrote, and the ticket.
- The newest plan is open and the others are folded. Built features stay, marked **built ✓**, with no progress ticks.
- Approving a plan page now also saves it (`planner.py save-plan` writes `plans/<ID>.json`), so it shows up by itself. I saved this project's 7 approved plans and the first project plan once.
- The first plan page, the 2 milestones and the 6 plan changes are under **History** at the bottom. Removing milestones elsewhere is FEAT-022's job.

## Evidence
- Headless test on a copy of this project's data: 8 plans loaded (7 features and the project), sorted into their areas (Bugs + proof 1, Features 5, Everything else 1, the rest "No plans here yet"). The newest, FEAT-022, is open. 4 are marked built (FEAT-014, -016, -017, -018). Clicking a folded one opens it. History reads "the first plan page, 2 milestones, 6 plan changes". 0 script errors.
  ![The Plan tab: the project's plan, then each area's approved plans](shots/FEAT-019/222418-plan.png)
- `save-plan` read every plan page, including the hand-written first project plan (unquoted keys, backtick strings), through its JS-literal reader.
- Older plan pages without decisions or tickets (FEAT-014, -016, -017) show what they settled, the lines, and the item's checklist instead.

**To check:** open the Plan tab. The project's plan should be on top, then the areas, with FEAT-022 open under Features and History folded at the bottom.

## History
- 2026-12-02 18:32 made from your project chat ("make an item"); in the inbox
- 2026-12-02 18:36 Claude made discovery round 1 (FEAT-019-discover): layout, what 'next' means, what happens to today's parts, done-when
- 2026-12-02 20:33 you sent round 1 with no choices and asked "are milestones really needed?"; Claude made round 2 (FEAT-019-discover-2) starting from that
- 2026-12-02 20:37 you answered round 2: drop milestones (D-125); Claude made round 3 (FEAT-019-discover-3): one item or two, what a big feature's plan writes
- 2026-12-02 20:39 you answered round 3: two items, so dropping milestones is now FEAT-022 and this one builds on it; parent items (D-126..D-128); Keep asking
- 2026-12-02 20:40 Claude made round 4 (FEAT-019-discover-4): Plan tab vs Roadmap, requirements, parent items
- 2026-12-02 20:46 you answered round 4: keep the Plan tab as a summary showing the final approved plan (your note), requirements optional, parent items nested (D-129..D-131); Claude made round 5 (FEAT-019-discover-5)
- 2026-12-02 20:53 you answered round 5 with two notes (project plan vs feature plans; show the whole plan, no progress); Claude made round 6 (FEAT-019-discover-6)
- 2026-12-02 20:56 you answered round 6: one living plan, finished parts stay (D-140, D-141), and asked for a mockup; Claude made round 7 with it (FEAT-019-discover-7, FEAT-019-mock-living)
- 2026-12-02 21:00 you confirmed the mockup (D-143) and chose Propose the plan; Claude made the plan page FEAT-019-plan (done-when: Claude's picks, the question was skipped)
- 2026-12-02 21:01 planned through round FEAT-019-plan.html (you approved the plan): area features, 6 build line(s) as its checklist; no milestone change
- 2026-12-02 21:01 you pressed Start
- 2026-12-02 21:02 Claude started it on item/FEAT-019-living-plan (before FEAT-022: the Plan tab work doesn't need milestones gone first)
- 2026-12-02 22:24 Claude built it; done, waiting for your review
- 2026-12-03 05:53 you verified it
- 2026-12-03 05:54 merged to main by Claude (you pressed Merge & done), on top of FEAT-022
