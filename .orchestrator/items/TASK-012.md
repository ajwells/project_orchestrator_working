---
id: TASK-012
type: task
title: Investigate, Propose a fix, Gather evidence
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T3:Investigate, Propose a fix, Gather evidence
branch: item/TASK-012-investigate
area: bugs
---

## What it is
Lighter buttons for when you're not ready for a fix: **Investigate** (find the cause), **Propose a fix** (you approve it before any code changes), **Gather evidence** (prove something works or doesn't).

## Summary
- Items now have three buttons for when you're not ready for a fix: **Investigate**, **Propose a fix** and **Gather evidence**. They're on the item page, in the roadmap's ▸ More panel and on the triage card.
- None of them change code. Claude writes the result into the item as a **Findings**, **Proposed fix** or **Evidence gathered** section, dated, so you can see it later.
- A proposed fix gets **▶ Approve & start** (Claude builds exactly that fix, queued behind whatever it's working on) and **Not this…**, which starts a chat reply so you can say what to change.
- On done and verified items, only **Gather evidence** shows: extra proof before or after you merge.

## Evidence
- Folder-mode test with the real items: TASK-013 shows the three buttons, and Propose a fix writes `planner-propose-TASK-013` and shows "Claude is writing a fix proposal". On BUG-001, with a stand-in proposal, Approve & start set `approved:` and `queued: after TASK-012` and sent `start` with `note: approved fix: …`. Not this… filled the chat box. TASK-012 (in doing) shows no buttons.
- Rendered the item page with a proposal (screenshot checked): the proposal bar sits under the item's sections, above Claude's explanation.
- The skill's docs (tracker.md events table, SKILL.md) tell Claude how to answer each one, and to build only the approved proposal.

**To check:** open BUG-001 (planned) and press **Propose a fix**. I'll write a proposal, then you can try Approve & start or Not this…

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 17:44 you pressed Start (queued after TASK-011)
- 2026-11-30 17:49 Claude started it on branch item/TASK-012-investigate (TASK-011 is merged)
- 2026-11-30 17:49 Claude marked it done on branch item/TASK-012-investigate; waiting for you to review
- 2026-11-30 17:51 you verified it
- 2026-11-30 17:52 Claude merged item/TASK-012-investigate into main and deleted the branch
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T3 → M1; area → bugs (it was in T3)
