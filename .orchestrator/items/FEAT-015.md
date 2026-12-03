---
id: FEAT-015
type: feature
title: Run a discovery round on a later feature too
status: verified
branch: item/FEAT-015-discover-later
related: FEAT-014
source: you
created: 2026-12-02
suggest_links: M1
suggest_priority: medium
suggest_type: feature
suggest_why: It's part of T5's feature flow (discovery round → plan page). Today a later feature like FEAT-014 has to be edited back to inbox before its round can start, which is an extra step you just hit. It's one small change to the item page's buttons, so it would be one piece in T5.
approved: Proposed fix · 2026-12-02 08:03
area: features
---

## What it is
Show **Run a discovery round** on features in **later** as well as inbox and planned. Pressing it on a later feature moves the feature to the inbox and starts the round, so you don't have to change its status by hand first. You asked for it in FEAT-014's chat (2026-12-02 07:59).

## Summary
- **Run a discovery round** now shows on features in **later** too. Its tooltip says it moves the feature to the inbox first.
- Pressing it on a later feature moves the feature to the inbox (with a history line) and asks me for the round in one go. The message reads "FEAT-014 moved to the inbox; asked Claude for a discovery round on FEAT-014".
- Inbox and planned features work as before, and bugs never get the button.

## Evidence
- Headless Chrome on a scratch copy of this project's `.planner`, served by the edited page (your real FEAT-014 is untouched):
  - FEAT-016 (inbox): the button shows with the old tooltip.
  - FEAT-014 (later): the button shows; its tooltip starts "Moves it from later to the inbox first."
  - BUG-099 (a test bug in later): no button.
- Pressing it on FEAT-014 in that copy:
  - `status: inbox`, with the history line "you ran a discovery round, so it moved from later to the inbox".
  - A `planner-discover-FEAT-014` request was written (to `queue/`, since no waiter was running on the copy).
  - The page showed "FEAT-014 moved to the inbox; the discovery round on FEAT-014 is queued until a Claude session connects" and the "Asked. Claude makes it when a session connects" note.
- `.planner/planner.html` is byte-for-byte the same as `skill/planner/assets/tracker.html`.
- `references/tracker.md`: the `planner-discover` row says a later feature arrives already in the inbox.

**To check:** press **Run a discovery round** on FEAT-014. It should move to the inbox, and I'll build its round.

## Proposed fix · 2026-12-02 08:03
```html
<svg viewBox="0 0 640 120" xmlns="http://www.w3.org/2000/svg" font-size="13">
<defs><marker id="a15" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>
<rect x="5" y="40" width="120" height="40" rx="6" fill="none" stroke="currentColor" stroke-dasharray="4 3"/><text x="65" y="65" text-anchor="middle" fill="currentColor">later</text>
<rect x="180" y="40" width="140" height="40" rx="6" fill="none" stroke="currentColor"/><text x="250" y="58" text-anchor="middle" fill="currentColor">you press Run a</text><text x="250" y="73" text-anchor="middle" fill="currentColor">discovery round</text>
<rect x="375" y="40" width="110" height="40" rx="6" fill="none" stroke="currentColor"/><text x="430" y="65" text-anchor="middle" fill="currentColor">inbox</text>
<rect x="530" y="40" width="105" height="40" rx="6" fill="none" stroke="currentColor"/><text x="582" y="65" text-anchor="middle" fill="currentColor">round made</text>
<path d="M125,60 L178,60" stroke="currentColor" fill="none" marker-end="url(#a15)"/>
<path d="M320,60 L373,60" stroke="currentColor" fill="none" marker-end="url(#a15)"/>
<path d="M485,60 L528,60" stroke="currentColor" fill="none" marker-end="url(#a15)"/>
<text x="347" y="30" text-anchor="middle" fill="currentColor" font-size="11">page moves it, history line</text>
<text x="507" y="30" text-anchor="middle" fill="currentColor" font-size="11">planner-discover</text>
</svg>
```
- **Show the button on later features too:** in `skill/planner/assets/tracker.html:869` (`discoverBit`), allow `later` as well as `inbox` and `planned`. On a later feature, the tooltip adds "moves it to the inbox first".
- **Move it to the inbox on press:** in the click handler at `tracker.html:2171`, when the item is `later`, first call `change(id, {status: "inbox"}, "you ran a discovery round, so it moved from later to the inbox")`, then `askClaude("discover", id)` as today, both inside the same `run(...)`. The toast says "FEAT-014 moved to the inbox; asked Claude for a discovery round".
- **The repo's copy:** make the same edit in `.planner/planner.html`, the copy the Tracker serves.
- **Docs:** one line in `references/tracker.md` (the `planner-discover` row): on a later feature, the page has already moved it to the inbox, so the round handles it like any inbox feature.

**Why this one:** you never have to make a separate status edit, and the move is visible: a history line on the item, plus the item turns up in the inbox while the round is pending. Nothing changes on my side, because a discover event on an inbox feature already works.

**Risks:** pressing it by mistake takes a feature out of later. That's undone by pressing **Later** on its inbox card. It also gets triaged once it's in the inbox, which is normal for any inbox feature.

**How I'd test it:** open FEAT-014 (later, no round yet) in the Tracker. Check that the button shows, press it, then check: status is inbox, there's a history line, an event `planner-discover-FEAT-014` arrives, and the "Claude is making a discovery round" note shows. Also check that inbox and planned features look the same as before, and that a later bug shows no button.

## History
- 2026-12-02 08:00 created by Claude at your request, from FEAT-014's chat
- 2026-12-02 08:00 Claude proposed a fix (you pressed Propose a fix)
- 2026-12-02 08:01 you approved Claude's fix (Proposed fix · 2026-12-02 08:03)
- 2026-12-02 08:01 Claude started it on item/FEAT-015-discover-later (the approved fix)
- 2026-12-02 08:03 Claude finished it: done, waiting for your review
- 2026-12-02 08:03 you verified it
- 2026-12-02 08:04 merged to main by Claude (you pressed Merge & done)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): suggest_links T5 → M1; area → features (triage suggested T5)
