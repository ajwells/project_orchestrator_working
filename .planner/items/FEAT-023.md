---
id: FEAT-023
type: feature
title: move the settings to a settings menu in the top right of the page
status: verified
source: you
created: 2026-12-03
round: FEAT-023-plan.html
area: other
branch: item/FEAT-023-settings-menu
---

## What gets built
From round FEAT-023-plan.html:
- [ ] A ⚙ Settings button at the top right of the page, on every tab; it opens a panel under it and closes on a click outside or Esc
- [ ] In it, Files: where the page reads from (the local server or a folder), with the change button; the pill in the top bar goes
- [ ] In it, What a new Claude session reads first: the drag-to-order list and Reset, moved from the bottom of the Plan tab
- [ ] Done when: both settings work from the menu as they did before, they're gone from their old places, and the Plan tab ends with History

## Summary
- A **⚙ Settings** button sits at the top right of every tab. It opens a panel that closes on a click outside or Esc.
- **Files** (local server or a folder, with the switch) moved into it, and the "files: server" pill in the top bar is gone.
- **What a new Claude session reads first** (the drag-to-order list and Reset) moved into it from the bottom of the Plan tab. The Plan tab now ends with History.
- Wrap up, the usage bars and Needs you stay where they were.

## Evidence
- Headless, on a copy of this project's data: ⚙ Settings is on all four tabs, and the old pill is on none. The Plan tab no longer has the reading-order list. Opening the menu shows "Through the local server · Use a folder instead…" and the 5 reading-order rows. Esc closes it, and so does a click outside. 0 script errors.
  ![The Settings menu open on the Plan tab](shots/FEAT-023/074522-menu.png)

**To check:** click ⚙ Settings at the top right. Drag a row in "What a new Claude session reads first" and it should save, as it did on the Plan tab.

## History
- 2026-12-03 07:40 created by you (quick-add)
- 2026-12-03 07:41 Claude triaged it: suggests Everything else, low
- 2026-12-03 07:43 you pressed Propose a plan; Claude drafted the plan page FEAT-023-plan (no questions)
- 2026-12-03 07:43 planned through round FEAT-023-plan.html (you approved the plan): area other, 4 build line(s) as its checklist
- 2026-12-03 07:43 you pressed Start
- 2026-12-03 07:44 Claude started it on item/FEAT-023-settings-menu
- 2026-12-03 07:52 Claude built it; done, waiting for your review
- 2026-12-03 07:45 you verified it
- 2026-12-03 07:46 merged to main by Claude (you pressed Merge & done)
