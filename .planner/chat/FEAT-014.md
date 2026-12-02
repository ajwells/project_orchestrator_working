---
id: FEAT-014
---

## you · 2026-12-02 07:58
why can't I start a discovery round

## Claude · 2026-12-02 07:59
It's because FEAT-014 is in **later**. The **Run a discovery round** button only shows on features that are in the inbox or planned (`planner.html:869`). Later items are kept out of the way on purpose: they aren't counted on a milestone and they're never started.

To run a round on it, open the item's edit form and set **Status** to **inbox**. The button then shows up. Press it and I'll build the round, starting from your words in FEAT-013's round 3: Explain more should explain one particular finding, piece of gathered data or proposal, not the whole item.

If you'd rather the button also showed on later features, so that pressing it moves the item to the inbox for you, say so and I'll make that an item.
