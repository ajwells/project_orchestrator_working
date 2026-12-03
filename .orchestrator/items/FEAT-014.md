---
id: FEAT-014
type: feature
title: Rework Explain so it explains one answer
status: verified
related: FEAT-013
round: FEAT-014-plan.html
source: PC-003
created: 2026-12-01
seed: pc:PC-003:later:1
links: M1
branch: item/FEAT-014-rework-explain-so-it-explains
worktree: D:\claude\planning_skill-worktrees\FEAT-014
area: bugs
---

## What it is
Rework Explain so it explains one answer: your words in round 3, "it does them all at the same time, explain more should be linked to a response to explain further a finding, data gathered, or proposal". Today Explain more adds a level about the whole item.

Raised in PC-003's rounds for FEAT-013 as something to look into later. Kept in the backlog: not planned, never started until you plan it.

## What gets built
From round FEAT-014-plan:
- [x] An Explain button on each answer box (Findings, Proposed fix, Evidence gathered, Claude suggests, Summary + Evidence) and on each of my chat replies
- [x] The explanation shows inside that box or reply, and pressing again goes one step deeper on the same answer
- [x] The whole-item Explain more only on inbox and planned items
- [x] The saved whole-item explanations folded under "Earlier explanation"
- [x] Done when: on BUG-018, Explain on the 20:28 proposal explains that proposal, under it
- [x] references/tracker.md describes the new request (which answer it's about), and how Claude answers it

## Summary
- Every answer Claude gives on an item now has its own **Explain** button: the Findings, Proposed fix and Evidence gathered boxes, the Claude suggests (triage) box, a done item's Summary + Evidence, and each of Claude's chat replies.
- The explanation appears inside that box (or under that reply), under the answer. Pressing **Explain further** goes one step deeper on the same answer.
- The whole-item **Explain more** stays on items that haven't started (inbox, planned, and later). Once an item starts, its old whole-item explanations fold under "Earlier explanation".
- To check: open BUG-018, press Explain on the 20:28 proposal, and the answer appears in that purple box when Claude writes it.

## Evidence
- Storage: a per-answer explanation is a `## On <answer> · Level N · time` section in `explain/<ID>.md`. `<answer>` is the answer's own heading (`Proposed fix · 2026-12-01 20:28`), `Claude · <time>` for a chat reply, `suggest` for triage or `Summary` for Summary + Evidence. The old `## Level N` sections are the whole-item ones. Both are documented in `references/tracker.md` (the `planner-explain-<ID>` row and the folder list) and in SKILL.md.
- On a test copy of `.planner`, the buttons showed on every kind of answer: BUG-018 had 2 proposal boxes and 5 chat replies, BUG-002 had Findings and Proposed fix, BUG-007 had Evidence gathered, FEAT-017 (inbox) had Claude suggests, and TASK-031 (done) had Summary in the review panel.
- Pressing them queued `planner-explain-<ID>` events with these notes: `answer: Proposed fix · 2026-12-01 20:28; level 2` (that box already had a level 1), `answer: Claude · 2026-12-01 20:20; level 2`, `answer: Proposed fix · 2026-12-01 18:08; level 1`, `answer: suggest; level 1`, `answer: Summary; level 1`. The whole-item Explain more still sends `level 1`. The server writes `note` unchanged (it only cuts it at 2000 characters). Folder mode writes it unchanged too.
- A test `## On Proposed fix · 2026-12-01 20:28 · Level 1` section (with an SVG diagram) showed only inside the 20:28 proposal box, under the proposal, not in the 18:08 one. After pressing, that box showed the waiting line in place of the button.
  ![BUG-018: the explanation inside the 20:28 proposal box](shots/FEAT-014/083117-shot-BUG-018.png)
- A test section for the chat reply `Claude · 2026-12-01 20:20` showed under that reply.
  ![BUG-018: the explanation under the 20:20 chat reply](shots/FEAT-014/083118-shot-chat.png)
- Whole-item Explain more showed on inbox (FEAT-017), planned (FEAT-011, set to planned in the copy, with its old level shown as before) and later items. It did not show on doing, done or verified items. On TASK-011 and BUG-020 (and TASK-011 set to doing), the saved levels sat folded under "Earlier explanation".
  ![FEAT-017 (inbox): Explain in Claude suggests, Explain more kept](shots/FEAT-014/083118-shot-FEAT-017.png)
  ![TASK-011 as doing: Earlier explanation folded](shots/FEAT-014/083118-shot-TASK-011.png)
- No `Uncaught` errors in headless Chrome's log.

## History
- 2026-12-01 20:51 created from plan change PC-003 (you approved it)
- 2026-12-02 08:04 you ran a discovery round, so it moved from later to the inbox
- 2026-12-02 08:05 Claude made discovery round FEAT-014-discover (you pressed Run a discovery round)
- 2026-12-02 08:11 you answered round 1 (Keep asking); Claude made round FEAT-014-discover-2
- 2026-12-02 08:16 you answered round 2 (Propose the plan); Claude made the plan page FEAT-014-plan
- 2026-12-02 08:18 planned through round FEAT-014-plan (you approved the plan): links T3, 6 build line(s) as its checklist; no milestone change
- 2026-12-02 08:19 you pressed Start
- 2026-12-02 08:20 Claude queued it after TASK-032: you pressed Start on 4 items at once and work goes one at a time
- 2026-12-02 08:22 the task in front (TASK-032) started in parallel; now after TASK-030
- 2026-12-02 08:22 you started it now, in parallel with TASK-030
- 2026-12-02 08:23 Claude started it in parallel (you pressed Start now, in parallel), in its own worktree
- 2026-12-02 08:31 Claude finished it: done, waiting for your review
- 2026-12-02 08:31 you verified it
- 2026-12-02 08:32 merged to main by Claude (you pressed Merge & done)
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T3 → M1; area → bugs (it was in T3)
