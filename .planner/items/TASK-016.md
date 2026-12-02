---
id: TASK-016
type: task
title: Decision files; round answers logged automatically
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T4:Decision files; round answers logged automatically
branch: item/TASK-016-decision-files-round-answers-l (merged)
area: other
---

## What it is
Each decision gets its own file in `.planner/decisions/`: what was decided, why, the alternatives and when. Your answers on round pages are logged this way automatically.

## Summary
- `planner.py decide` writes a decision file (`.planner/decisions/D-NNN.md`, next free ID) and prints its ID; `--supersedes D-xxx` also marks the old one superseded.
- `planner.py log-round` turns a sent round's answers into accepted decisions: skipped questions and playback checks are left out (except a WRONG check with an "actually:" correction), and rerunning it adds nothing.
- When a round is sent to a server started with `--planner`, its answers are logged automatically; if logging fails, the send still works.
- This repo's 21 past rounds were backfilled: 58 decisions (D-001 … D-058), which the Decisions tab and session start now show.

## Evidence
- `decide` without and with `--supersedes` (scratch repo): D-001 then D-002 `--supersedes D-001`; D-001 became `status: superseded`, `superseded_by: D-002`, with History line `superseded by D-002`. `--supersedes D-099` exits 1 with "no decision D-099".
- `log-round` on a scratch copy of all 21 feedback files: 58 decisions; a second run: "0 new decision(s) in all"; the same answers resent under a new file name: 0 new; a changed answer (track-d5 #2 B -> C) made D-059 with `supersedes: D-036`, and D-036 became superseded.
- Automatic path, scratch server on port 56991: POSTing track-d5's answers to `/__feedback` wrote D-001 and D-002 and the event listed `"decisions": ["D-001", "D-002"]`; resending added none; with `decisions/` made unwritable the send still returned `{"ok": true}`, wrote the feedback file, and the server only printed a note.
- Backfill of the main repo: 58 decisions in `.planner/decisions/`; msgdef-discover-v1 (older format), msgdef-q6 and msgdef-x1 (no answers given) produced none. One of them:
    title: When a new feature idea comes in mid-project, what should happen: A mini discovery round first
    area: planning · status: accepted · source: round:track-d1#3 · made: 2026-11-29 18:29
    Decision: Asked: When a new feature idea comes in mid-project, what should happen? Chosen: B · A mini discovery round first
    Alternatives: A · Quick add to a backlog; C · Depends on size: triage decides
- `planner.py session-start --repo D:/claude/planning_skill` (branch version) now lists "Recent decisions (newest first; 48 older …)" with D-058 down to D-049.
- Merge with main: the conflict in `planner.py` kept both main's `attention` command and `decide` / `log-round`.
- Docs: `### Decisions` section in `references/tracker.md` (before "6. Rules"); one line in SKILL.md's "Handling a sent round".
- **To check:** open the Decisions tab and read a few of D-001 … D-058; titles are "question: answer", so some are long and cut at 160 characters.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 18:56 you pressed Start (in parallel with BUG-008)
- 2026-11-30 18:57 Claude started it in parallel with BUG-008, in its own worktree on branch item/TASK-016-decision-files-round-answers-l
- 2026-11-30 22:42 Claude resumed it after the session limit: its unfinished work is committed on the branch and brought up to date with main
- 2026-11-30 22:47 Claude marked it done on branch item/TASK-016-decision-files-round-answers-l (worked in parallel, in its own worktree); waiting for you to review
- 2026-12-01 07:40 you verified it
- 2026-12-01 07:42 Claude merged item/TASK-016-decision-files-round-answers-l into main
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T4 → M1; area → other (it was in T4)
